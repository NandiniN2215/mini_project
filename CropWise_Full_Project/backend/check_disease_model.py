
import torch
import torch.nn as nn
from torchvision import models
from pathlib import Path

MODEL_PATH=Path("ml/disease/models/best_model.pth")

print("Loading disease model...")

checkpoint=torch.load(
    MODEL_PATH,
    map_location="cpu",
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
model.eval()

print("\nMODEL LOADED SUCCESSFULLY")
print("Architecture:",checkpoint["architecture"])
print("Version:",checkpoint["model_version"])
print("Image size:",image_size)
print("Number of conditions:",len(labels))
print("Conditions:",labels)
