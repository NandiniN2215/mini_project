
from pathlib import Path
import pandas as pd
from collections import Counter

ROOT=Path("ml/disease/dataset/image_dataset")
CSV_PATH=ROOT/"annotations.csv"
IMAGE_ROOT=ROOT/"images"

print("\n===== CROPSWISE DISEASE DATASET AUDIT =====")

if not CSV_PATH.exists():
    raise FileNotFoundError("annotations.csv not found")

if not IMAGE_ROOT.exists():
    raise FileNotFoundError("images folder not found")

df=pd.read_csv(CSV_PATH)

print("\n1. ANNOTATION INFORMATION")
print("Total annotation rows:",len(df))
print("Unique image references:",df["image_file"].nunique())

print("\n2. IMAGE INFORMATION")
image_files=list(IMAGE_ROOT.glob("*.jpg"))
print("Downloaded JPG images:",len(image_files))

referenced=set(df["image_file"].dropna())
existing={
    "images/"+path.name
    for path in image_files
}

missing=referenced-existing

print("Referenced images:",len(referenced))
print("Missing images:",len(missing))

if missing:
    print("Missing examples:",list(missing)[:10])

print("\n3. CROP DISTRIBUTION")
print(df["crop"].value_counts().head(20).to_string())

print("\n4. DIAGNOSIS DISTRIBUTION")
diagnoses=Counter()

for value in df["diagnosis"].dropna():
    for diagnosis in str(value).split(";"):
        diagnosis=diagnosis.strip()
        if diagnosis:
            diagnoses[diagnosis]+=1

for name,count in diagnoses.most_common(20):
    print(f"{name}: {count}")

print("\n5. DUPLICATE IMAGE ANNOTATIONS")
duplicates=df["image_file"].value_counts()
duplicates=duplicates[duplicates>1]

print("Images with multiple annotations:",len(duplicates))

print("\n6. DATASET AUDIT SUMMARY")
print("Total crops:",df["crop"].nunique())
print("Unique diagnosis labels:",len(diagnoses))
print("Images available:",len(image_files))
print("Dataset audit completed.")
