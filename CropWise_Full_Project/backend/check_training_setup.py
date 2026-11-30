
import torch
import torchvision
from pathlib import Path

print("PyTorch:",torch.__version__)
print("Torchvision:",torchvision.__version__)
print("CUDA available:",torch.cuda.is_available())
print("Training device:","CUDA" if torch.cuda.is_available() else "CPU")

print("\nChecking disease dataset files...")

base=Path("ml/disease")

files=[
    base/"prepared"/"image_manifest.csv",
    base/"prepared"/"split_manifest.csv",
    base/"prepared"/"supported_labels.json",
    base/"dataset"/"image_dataset"/"annotations.csv"
]

for file in files:
    print(f"{file}:","FOUND" if file.exists() else "MISSING")

print("\nTraining setup check completed.")
