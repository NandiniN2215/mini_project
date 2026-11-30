
import json
import copy
import random
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

import torch
import torch.nn as nn
from torch.utils.data import Dataset,DataLoader
from torchvision import models,transforms

ROOT=Path(__file__).resolve().parent
MANIFEST=ROOT/"prepared"/"clean_split_manifest.csv"
LABEL_FILE=ROOT/"prepared"/"supported_labels.json"
MODEL_DIR=ROOT/"models"
MODEL_DIR.mkdir(parents=True,exist_ok=True)

IMAGE_SIZE=160
BATCH_SIZE=4
EPOCHS=15
LEARNING_RATE=0.001
PATIENCE=4
SEED=42

random.seed(SEED)
np.random.seed(SEED)
torch.manual_seed(SEED)

DEVICE=torch.device("cpu")
print("Training device:",DEVICE)

if not MANIFEST.exists():
    raise FileNotFoundError(f"Missing: {MANIFEST}")

df=pd.read_csv(MANIFEST)

required={"image_path","diagnoses","split"}
missing=required-set(df.columns)
if missing:
    raise ValueError(f"Missing columns: {missing}. Found: {list(df.columns)}")

with open(LABEL_FILE,"r",encoding="utf-8") as f:
    label_data=json.load(f)

if isinstance(label_data,list):
    LABELS=label_data
elif isinstance(label_data,dict):
    if isinstance(label_data.get("labels"),list):
        LABELS=label_data["labels"]
    else:
        LABELS=list(label_data.keys())
else:
    raise ValueError("Unsupported supported_labels.json format.")

LABELS=[str(label) for label in LABELS]
NUM_CLASSES=len(LABELS)

if NUM_CLASSES==0:
    raise ValueError("No supported labels found.")

def parse_labels(value):
    if pd.isna(value):
        return []
    try:
        parsed=json.loads(value)
        if isinstance(parsed,list):
            return [str(x) for x in parsed]
    except (json.JSONDecodeError,TypeError):
        pass
    return [x.strip() for x in str(value).split(";") if x.strip()]

class DiseaseDataset(Dataset):
    def __init__(self,frame,transform):
        self.frame=frame.reset_index(drop=True)
        self.transform=transform

    def __len__(self):
        return len(self.frame)

    def __getitem__(self,index):
        row=self.frame.iloc[index]
        image_path=Path(row["image_path"])

        if not image_path.is_absolute():
            image_path=(ROOT/image_path).resolve()

        image=Image.open(image_path).convert("RGB")
        image=self.transform(image)

        labels=parse_labels(row["diagnoses"])
        target=torch.zeros(NUM_CLASSES,dtype=torch.float32)

        for label in labels:
            if label in LABELS:
                target[LABELS.index(label)]=1.0

        return image,target

train_transform=transforms.Compose([
    transforms.Resize((IMAGE_SIZE,IMAGE_SIZE)),
    transforms.RandomHorizontalFlip(p=0.5),
    transforms.RandomRotation(10),
    transforms.ColorJitter(
        brightness=0.15,
        contrast=0.15,
        saturation=0.15
    ),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485,0.456,0.406],
        std=[0.229,0.224,0.225]
    )
])

eval_transform=transforms.Compose([
    transforms.Resize((IMAGE_SIZE,IMAGE_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485,0.456,0.406],
        std=[0.229,0.224,0.225]
    )
])

train_df=df[df["split"].astype(str).str.lower()=="train"]
val_df=df[df["split"].astype(str).str.lower().isin(["validation","val"])]

if train_df.empty or val_df.empty:
    raise ValueError("Train or validation split is empty. Check split values.")

train_data=DiseaseDataset(train_df,train_transform)
val_data=DiseaseDataset(val_df,eval_transform)

train_loader=DataLoader(
    train_data,
    batch_size=BATCH_SIZE,
    shuffle=True,
    num_workers=0
)

val_loader=DataLoader(
    val_data,
    batch_size=BATCH_SIZE,
    shuffle=False,
    num_workers=0
)

print("Training images:",len(train_data))
print("Validation images:",len(val_data))
print("Condition labels:",NUM_CLASSES)
print("Labels:",LABELS)

print("\nLoading pretrained MobileNetV2 weights...")
weights=models.MobileNet_V2_Weights.DEFAULT
model=models.mobilenet_v2(weights=weights)

for parameter in model.features.parameters():
    parameter.requires_grad=False

in_features=model.classifier[1].in_features
model.classifier[1]=nn.Linear(in_features,NUM_CLASSES)
model=model.to(DEVICE)

criterion=nn.BCEWithLogitsLoss()
optimizer=torch.optim.Adam(
    model.classifier.parameters(),
    lr=LEARNING_RATE
)

best_val_loss=float("inf")
best_state=None
epochs_without_improvement=0

for epoch in range(EPOCHS):
    model.train()
    train_loss=0.0

    for images,targets in train_loader:
        images=images.to(DEVICE)
        targets=targets.to(DEVICE)

        optimizer.zero_grad()
        outputs=model(images)
        loss=criterion(outputs,targets)
        loss.backward()
        optimizer.step()

        train_loss+=loss.item()*images.size(0)

    train_loss/=len(train_data)

    model.eval()
    val_loss=0.0

    with torch.no_grad():
        for images,targets in val_loader:
            images=images.to(DEVICE)
            targets=targets.to(DEVICE)
            outputs=model(images)
            loss=criterion(outputs,targets)
            val_loss+=loss.item()*images.size(0)

    val_loss/=len(val_data)

    print(
        f"Epoch {epoch+1}/{EPOCHS} | "
        f"Train loss: {train_loss:.4f} | "
        f"Validation loss: {val_loss:.4f}"
    )

    if val_loss<best_val_loss:
        best_val_loss=val_loss
        best_state=copy.deepcopy(model.state_dict())
        epochs_without_improvement=0

        checkpoint={
            "model_state_dict":best_state,
            "labels":LABELS,
            "image_size":IMAGE_SIZE,
            "architecture":"mobilenet_v2",
            "model_version":"cropwise-disease-v1"
        }

        torch.save(checkpoint,MODEL_DIR/"best_model.pth")
        print("Best model saved.")
    else:
        epochs_without_improvement+=1

    if epochs_without_improvement>=PATIENCE:
        print("Early stopping: validation loss did not improve.")
        break

if best_state is None:
    raise RuntimeError("Training did not produce a valid model.")

print("\nTRAINING COMPLETED")
print("Best validation loss:",round(best_val_loss,4))
print("Model saved at:",MODEL_DIR/"best_model.pth")
