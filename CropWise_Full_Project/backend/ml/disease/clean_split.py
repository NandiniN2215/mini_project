
import pandas as pd
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
MANIFEST=ROOT/"prepared"/"split_manifest.csv"
OUTPUT=ROOT/"prepared"/"clean_split_manifest.csv"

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

def clean_labels(value):
    labels=parse_labels(value)
    has_healthy=any(x.lower()=="healthy" for x in labels)
    other=[x for x in labels if x.lower()!="healthy"]

    if has_healthy and other:
        return other

    return labels

df["diagnoses"]=df["diagnoses"].apply(
    lambda labels: json.dumps(clean_labels(labels))
)

OUTPUT.parent.mkdir(parents=True,exist_ok=True)
df.to_csv(OUTPUT,index=False)

print("CLEAN SPLIT COMPLETED")
print("---------------------")
print("Images retained:",len(df))
print("\nSplit distribution:")
print(df["split"].value_counts().to_string())
print("\nConflicting crop images retained:",int(df["crop_conflict"].sum()))
print("Healthy removed only from contradictory multi-label records.")
print("\nSaved:",OUTPUT)
