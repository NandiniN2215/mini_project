
import json
from pathlib import Path

import torch
import torch.nn as nn
from PIL import Image
from torchvision import models,transforms

ROOT=Path(__file__).resolve().parents[2]
MODEL_DIR=ROOT/"ml"/"disease"/"models"
MODEL_PATH=MODEL_DIR/"best_model.pth"
THRESHOLD_PATH=MODEL_DIR/"thresholds.json"

DEVICE=torch.device("cpu")

_model=None
_labels=None
_thresholds=None
_transform=None
_model_version=None


def load_disease_model():
    global _model,_labels,_thresholds,_transform,_model_version

    if _model is not None:
        return

    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Disease model not found: {MODEL_PATH}")

    checkpoint=torch.load(
        MODEL_PATH,
        map_location=DEVICE,
        weights_only=True
    )

    labels=checkpoint["labels"]
    image_size=checkpoint["image_size"]

    model=models.mobilenet_v2(weights=None)
    model.classifier[1]=nn.Linear(
        model.classifier[1].in_features,
        len(labels)
    )

    model.load_state_dict(checkpoint["model_state_dict"])
    model.to(DEVICE)
    model.eval()

    if THRESHOLD_PATH.exists():
        with open(THRESHOLD_PATH,"r",encoding="utf-8") as file:
            thresholds=json.load(file)
    else:
        thresholds={label:0.5 for label in labels}

    _model=model
    _labels=labels
    _thresholds=thresholds
    _model_version=checkpoint.get(
        "model_version",
        "cropwise-disease-v1"
    )

    _transform=transforms.Compose([
        transforms.Resize((image_size,image_size)),
        transforms.ToTensor(),
        transforms.Normalize(
            mean=[0.485,0.456,0.406],
            std=[0.229,0.224,0.225]
        )
    ])


def predict_disease(image_path):
    load_disease_model()

    with Image.open(image_path) as image:
        image=image.convert("RGB")
        tensor=_transform(image).unsqueeze(0)

    with torch.no_grad():
        logits=_model(tensor)
        probabilities=torch.sigmoid(logits)[0].cpu().tolist()

    predictions=[]

    for label,probability in zip(_labels,probabilities):
        threshold=float(_thresholds.get(label,0.5))

        predictions.append({
            "condition":label,
            "confidence":round(float(probability),4),
            "threshold":round(threshold,4),
            "detected":bool(probability>=threshold)
        })

    predictions.sort(
        key=lambda item:item["confidence"],
        reverse=True
    )

    detected=[
        item for item in predictions
        if item["detected"]
    ]

    return {
        "predictions":predictions,
        "detected_conditions":detected,
        "primary_prediction":detected[0] if detected else None,
        "model_version":_model_version
    }
