
import pandas as pd
from pathlib import Path

ROOT=Path(__file__).resolve().parent
DATASET=ROOT/"dataset"/"image_dataset"/"annotations.csv"
OUTPUT=ROOT/"prepared"/"label_conflicts.csv"

df=pd.read_csv(DATASET)

required_columns={"image_file","crop","diagnosis"}
missing=required_columns-set(df.columns)

if missing:
    raise ValueError(f"Missing columns: {missing}")

def split_labels(values):
    labels=set()
    for value in values:
        if pd.isna(value):
            continue
        for label in str(value).split(";"):
            label=label.strip()
            if label:
                labels.add(label)
    return labels

conflicts=[]

for image,group in df.groupby("image_file"):
    crops=split_labels(group["crop"])
    diagnoses=split_labels(group["diagnosis"])

    healthy_present=any(
        label.lower()=="healthy"
        for label in diagnoses
    )

    other_diagnoses={
        label for label in diagnoses
        if label.lower()!="healthy"
    }

    crop_conflict=len(crops)>1
    diagnosis_conflict=healthy_present and bool(other_diagnoses)

    if crop_conflict or diagnosis_conflict:
        conflicts.append({
            "image_file":image,
            "crop_labels":"; ".join(sorted(crops)),
            "diagnosis_labels":"; ".join(sorted(diagnoses)),
            "crop_conflict":crop_conflict,
            "healthy_condition_conflict":diagnosis_conflict
        })

result=pd.DataFrame(conflicts)

OUTPUT.parent.mkdir(parents=True,exist_ok=True)
result.to_csv(OUTPUT,index=False)

print("DATASET LABEL AUDIT")
print("-------------------")
print("Total annotation rows:",len(df))
print("Unique images:",df["image_file"].nunique())
print("Images with conflicting labels:",len(result))

if not result.empty:
    print("\nConflict breakdown:")
    print("Crop conflicts:",result["crop_conflict"].sum())
    print(
        "Healthy-condition conflicts:",
        result["healthy_condition_conflict"].sum()
    )

    print("\nConflicting images:")
    print(result.to_string(index=False))

print("\nSaved report:",OUTPUT)
