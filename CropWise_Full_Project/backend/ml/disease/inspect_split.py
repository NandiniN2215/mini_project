
import pandas as pd
from pathlib import Path

ROOT=Path(__file__).resolve().parent
FILE=ROOT/"prepared"/"split_manifest.csv"

if not FILE.exists():
    raise FileNotFoundError(f"File not found: {FILE}")

df=pd.read_csv(FILE)

print("\nSPLIT MANIFEST INSPECTION")
print("========================")
print("Columns:")
for column in df.columns:
    print("-",column)

print("\nTotal rows:",len(df))

print("\nFirst 3 records:")
print(df.head(3).to_string(index=False))

print("\nData types:")
print(df.dtypes.to_string())
