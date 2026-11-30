
from pathlib import Path
import pandas as pd
import json
import numpy as np

from iterstrat.ml_stratifiers import MultilabelStratifiedShuffleSplit

ROOT=Path(__file__).resolve().parent
INPUT=ROOT/"prepared"/"image_manifest.csv"
OUTPUT=ROOT/"prepared"

df=pd.read_csv(INPUT)

# Decode all diagnosis labels
labels=df["diagnoses"].apply(json.loads)

# Count unique images per diagnosis
counts={}

for diagnoses in labels:
    for diagnosis in set(diagnoses):
        counts[diagnosis]=counts.get(diagnosis,0)+1

# Initial minimum support threshold
MIN_IMAGES=20

supported=[
    name for name,count in counts.items()
    if count>=MIN_IMAGES
]

print("Supported diagnosis candidates:",len(supported))
print("Excluded rare diagnoses:",len(counts)-len(supported))

# Build multi-label target matrix
Y=np.array([
    [int(name in diagnoses) for name in supported]
    for diagnoses in labels
])

# Keep images having at least one supported diagnosis
valid=Y.sum(axis=1)>0

df=df.loc[valid].reset_index(drop=True)
Y=Y[valid]

# First split: 85% development, 15% final test
split1=MultilabelStratifiedShuffleSplit(
    n_splits=1,
    test_size=0.15,
    random_state=42
)

development_idx,test_idx=next(
    split1.split(np.zeros(len(Y)),Y)
)

# Second split: 70% train, 15% validation overall
Y_dev=Y[development_idx]

split2=MultilabelStratifiedShuffleSplit(
    n_splits=1,
    test_size=0.15/0.85,
    random_state=42
)

train_local,val_local=next(
    split2.split(np.zeros(len(Y_dev)),Y_dev)
)

train_idx=development_idx[train_local]
val_idx=development_idx[val_local]

df["split"]=""

df.loc[train_idx,"split"]="train"
df.loc[val_idx,"split"]="validation"
df.loc[test_idx,"split"]="test"

df.to_csv(OUTPUT/"split_manifest.csv",index=False)

# Save model label order
with open(OUTPUT/"supported_labels.json","w") as file:
    json.dump(supported,file,indent=2)

print("\n===== SPLIT COMPLETE =====")
print("Training:",len(train_idx))
print("Validation:",len(val_idx))
print("Testing:",len(test_idx))
print("Total:",len(df))
print("\nLabel distribution by split:")

for split in ["train","validation","test"]:
    subset=df[df["split"]==split]
    print(f"\n{split.upper()}")

    for label in supported:
        count=sum(
            label in json.loads(value)
            for value in subset["diagnoses"]
        )
        print(f"{label}: {count}")

print("\nOutput files created:")
print("split_manifest.csv")
print("supported_labels.json")
