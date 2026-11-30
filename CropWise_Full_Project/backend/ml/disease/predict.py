
import json
import sys
from pathlib import Path

import torch
import torch.nn as nn
from PIL import Image
from torchvision import models,transforms

ROOT=Path(__file__).resolve().parent
MODEL_PATH=ROOT/"models"/"best_model.pth"
THRESHOLD_PATH=ROOT/"models"/"thresholds.json"

DEVICE=torch.device("cpu")

if len(sys.argv)<2:
    print("Usage: python ml/disease/predict.py <image_path>")
    sys.exit(1)

IMAGE_PATH=Path(sys.argv[1]).resolve()

if not IMAGE_PATH.exists():
    raise FileNotFoundError(f"Image not found: {IMAGE_PATH}")

if not MODEL_PATH.exists():
    raise FileNotFoundError("Trained model not found.")

checkpoint=torch.load(
    MODEL_PATH,
    map_location=DEVICE,
    weights_only=True
)

LABELS=checkpoint["labels"]
IMAGE_SIZE=checkpoint["image_size"]
NUM_CLASSES=len(LABELS)

if THRESHOLD_PATH.exists():
    with open(THRESHOLD_PATH,"r",encoding="utf-8") as f:
        thresholds=json.load(f)
else:
    thresholds={label:0.5 for label in LABELS}

model=models.mobilenet_v2(weights=None)
model.classifier[1]=nn.Linear(
    model.classifier[1].in_features,
    NUM_CLASSES
)
model.load_state_dict(checkpoint["model_state_dict"])
model.to(DEVICE)
model.eval()

transform=transforms.Compose([
    transforms.Resize((IMAGE_SIZE,IMAGE_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485,0.456,0.406],
        std=[0.229,0.224,0.225]
    )
])

image=Image.open(IMAGE_PATH).convert("RGB")
tensor=transform(image).unsqueeze(0)

with torch.no_grad():
    logits=model(tensor)
    probabilities=torch.sigmoid(logits)[0].numpy()

results=[]

for label,probability in zip(LABELS,probabilities):
    threshold=float(thresholds.get(label,0.5))

    results.append({
        "condition":label,
        "probability":float(probability),
        "threshold":threshold,
        "detected":bool(probability>=threshold)
    })

results.sort(
    key=lambda item:item["probability"],
    reverse=True
)

print("\nCROPWISE CONDITION ANALYSIS")
print("===========================")
print("Image:",IMAGE_PATH.name)

detected=[item for item in results if item["detected"]]

if detected:
    print("\nConditions detected:")
    for item in detected:
        print(
            f'{item["condition"]}: '
            f'{item["probability"]*100:.2f}%'
        )
else:
    print("\nNo condition crossed its detection threshold.")

print("\nTop predictions:")
for item in results[:5]:
    print(
        f'{item["condition"]}: '
        f'{item["probability"]*100:.2f}%'
    )

print("\nThis is an AI prediction, not a confirmed diagnosis.")
