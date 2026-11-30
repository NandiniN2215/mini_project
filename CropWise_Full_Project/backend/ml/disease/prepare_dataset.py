
from pathlib import Path
import pandas as pd
import json

ROOT=Path(__file__).resolve().parent
DATASET=ROOT/"dataset"/"image_dataset"
IMAGE_ROOT=DATASET/"images"
OUTPUT=ROOT/"prepared"

OUTPUT.mkdir(parents=True,exist_ok=True)

df=pd.read_csv(DATASET/"annotations.csv")

required=["image_file","crop","diagnosis","details","country","state"]

if not all(column in df.columns for column in required):
    raise ValueError("Dataset is missing required columns")

df=df.dropna(subset=["image_file","crop","diagnosis"]).copy()

records=[]

for image_file,group in df.groupby("image_file"):
    image_path=DATASET/image_file

    if not image_path.is_file():
        continue

    crops=sorted(set(group["crop"].astype(str).str.strip()))

    diagnoses=set()

    for value in group["diagnosis"].dropna():
        for diagnosis in str(value).split(";"):
            diagnosis=diagnosis.strip()
            if diagnosis:
                diagnoses.add(diagnosis)

    records.append({
        "image_file":image_file,
        "image_path":str(image_path.resolve()),
        "crop":json.dumps(crops),
        "diagnoses":json.dumps(sorted(diagnoses)),
        "annotation_count":len(group),
        "crop_conflict":len(crops)>1
    })

prepared=pd.DataFrame(records)

if prepared.empty:
    raise ValueError("No valid images found")

prepared.to_csv(OUTPUT/"image_manifest.csv",index=False)

diagnosis_counts={}

for value in prepared["diagnoses"]:
    for diagnosis in json.loads(value):
        diagnosis_counts[diagnosis]=diagnosis_counts.get(diagnosis,0)+1

crop_counts={}

for value in prepared["crop"]:
    for crop in json.loads(value):
        crop_counts[crop]=crop_counts.get(crop,0)+1

with open(OUTPUT/"class_counts.json","w",encoding="utf-8") as file:
    json.dump({
        "unique_images":len(prepared),
        "diagnosis_counts":diagnosis_counts,
        "crop_counts":crop_counts
    },file,indent=2)

print("\n===== DATASET PREPARATION COMPLETE =====")
print("Unique images:",len(prepared))
print("Diagnosis classes:",len(diagnosis_counts))
print("Crop classes:",len(crop_counts))
print("Images with multiple annotations:",
      int((prepared["annotation_count"]>1).sum()))
print("Images with conflicting crop labels:",
      int(prepared["crop_conflict"].sum()))

print("\nTOP 20 DIAGNOSES")

for name,count in sorted(
    diagnosis_counts.items(),
    key=lambda item:item[1],
    reverse=True
)[:20]:
    print(f"{name}: {count}")

print("\nOutput folder:",OUTPUT)
