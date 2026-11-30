
import json
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

import torch
import torch.nn as nn
from torch.utils.data import Dataset,DataLoader
from torchvision import models,transforms
from sklearn.metrics import classification_report,f1_score

ROOT=Path(__file__).resolve().parent
MANIFEST=ROOT/"prepared"/"clean_split_manifest.csv"
CHECKPOINT=ROOT/"models"/"best_model.pth"
OUTPUT=ROOT/"models"/"evaluation_report.txt"
THRESHOLD_FILE=ROOT/"models"/"thresholds.json"

DEVICE=torch.device("cpu")
BATCH_SIZE=4

if not CHECKPOINT.exists():
    raise FileNotFoundError("Train the model first. best_model.pth is missing.")

checkpoint=torch.load(
    CHECKPOINT,
    map_location=DEVICE,
    weights_only=True
)

LABELS=checkpoint["labels"]
IMAGE_SIZE=checkpoint["image_size"]
NUM_CLASSES=len(LABELS)

df=pd.read_csv(MANIFEST)

def parse_labels(value):
    if pd.isna(value):
        return []
    try:
        result=json.loads(value)
        if isinstance(result,list):
            return [str(x) for x in result]
    except (json.JSONDecodeError,TypeError):
        pass
    return [x.strip() for x in str(value).split(";") if x.strip()]

class EvaluationDataset(Dataset):
    def __init__(self,frame):
        self.frame=frame.reset_index(drop=True)
        self.transform=transforms.Compose([
            transforms.Resize((IMAGE_SIZE,IMAGE_SIZE)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485,0.456,0.406],
                std=[0.229,0.224,0.225]
            )
        ])

    def __len__(self):
        return len(self.frame)

    def __getitem__(self,index):
        row=self.frame.iloc[index]
        path=Path(row["image_path"])

        if not path.is_absolute():
            path=(ROOT/path).resolve()

        image=Image.open(path).convert("RGB")
        image=self.transform(image)

        target=torch.zeros(NUM_CLASSES,dtype=torch.float32)
        for label in parse_labels(row["diagnoses"]):
            if label in LABELS:
                target[LABELS.index(label)]=1.0

        return image,target

def build_model():
    model=models.mobilenet_v2(weights=None)
    model.classifier[1]=nn.Linear(
        model.classifier[1].in_features,
        NUM_CLASSES
    )
    model.load_state_dict(checkpoint["model_state_dict"])
    return model.to(DEVICE)

def get_predictions(model,frame):
    loader=DataLoader(
        EvaluationDataset(frame),
        batch_size=BATCH_SIZE,
        shuffle=False,
        num_workers=0
    )

    all_targets=[]
    all_probabilities=[]

    model.eval()
    with torch.no_grad():
        for images,targets in loader:
            logits=model(images.to(DEVICE))
            probabilities=torch.sigmoid(logits).cpu().numpy()

            all_probabilities.append(probabilities)
            all_targets.append(targets.numpy())

    return (
        np.vstack(all_targets).astype(int),
        np.vstack(all_probabilities)
    )

val_df=df[df["split"].astype(str).str.lower().isin(["validation","val"])]
test_df=df[df["split"].astype(str).str.lower()=="test"]

if val_df.empty or test_df.empty:
    raise ValueError("Validation or test data is missing.")

model=build_model()

print("Tuning decision thresholds on validation data...")
val_y,val_prob=get_predictions(model,val_df)

thresholds={}
for index,label in enumerate(LABELS):
    best_threshold=0.5
    best_f1=-1

    for threshold in np.arange(0.20,0.81,0.05):
        predicted=(val_prob[:,index]>=threshold).astype(int)
        score=f1_score(
            val_y[:,index],
            predicted,
            zero_division=0
        )

        if score>best_f1:
            best_f1=score
            best_threshold=float(threshold)

    thresholds[label]=round(best_threshold,2)

with open(THRESHOLD_FILE,"w",encoding="utf-8") as f:
    json.dump(thresholds,f,indent=4)

print("Thresholds saved:",THRESHOLD_FILE)

print("\nEvaluating on untouched test data...")
test_y,test_prob=get_predictions(model,test_df)

threshold_array=np.array([thresholds[label] for label in LABELS])
test_predictions=(test_prob>=threshold_array).astype(int)

report=classification_report(
    test_y,
    test_predictions,
    target_names=LABELS,
    zero_division=0
)

macro_f1=f1_score(
    test_y,
    test_predictions,
    average="macro",
    zero_division=0
)

micro_f1=f1_score(
    test_y,
    test_predictions,
    average="micro",
    zero_division=0
)

summary=(
    "CROPWISE DISEASE MODEL EVALUATION\n"
    "================================\n"
    f"Test images: {len(test_df)}\n"
    f"Macro F1: {macro_f1:.4f}\n"
    f"Micro F1: {micro_f1:.4f}\n\n"
    f"Per-class report:\n{report}\n\n"
    f"Thresholds:\n{json.dumps(thresholds,indent=4)}\n"
)

print(summary)

OUTPUT.write_text(summary,encoding="utf-8")
print("Evaluation report saved:",OUTPUT)
