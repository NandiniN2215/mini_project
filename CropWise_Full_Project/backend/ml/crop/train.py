
from pathlib import Path
import json
import joblib
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score,classification_report

BASE_DIR=Path(__file__).resolve().parent
DATASET_PATH=BASE_DIR/"dataset"/"Crop_recommendation.csv"
MODEL_DIR=BASE_DIR/"models"

FEATURES=[
    "N",
    "P",
    "K",
    "temperature",
    "humidity",
    "ph",
    "rainfall"
]

def train_model():
    if not DATASET_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATASET_PATH}")

    MODEL_DIR.mkdir(parents=True,exist_ok=True)

    df=pd.read_csv(DATASET_PATH)

    required=FEATURES+["label"]

    missing=[column for column in required if column not in df.columns]

    if missing:
        raise ValueError(f"Missing dataset columns: {missing}")

    df=df.dropna(subset=required)

    X=df[FEATURES]
    y=df["label"]

    if y.nunique()<2:
        raise ValueError("Dataset must contain at least two crop classes")

    X_train,X_test,y_train,y_test=train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y
    )

    model=RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        class_weight="balanced",
        n_jobs=-1
    )

    model.fit(X_train,y_train)

    predictions=model.predict(X_test)

    accuracy=accuracy_score(y_test,predictions)

    joblib.dump(model,MODEL_DIR/"crop_model.joblib")

    metadata={
        "model_version":"1.0.0",
        "algorithm":"RandomForestClassifier",
        "features":FEATURES,
        "dataset_rows":int(len(df)),
        "crop_classes":sorted(y.unique().tolist()),
        "accuracy":float(accuracy)
    }

    with open(MODEL_DIR/"metadata.json","w",encoding="utf-8") as file:
        json.dump(metadata,file,indent=4)

    print("MODEL TRAINING SUCCESSFUL")
    print("Dataset rows:",len(df))
    print("Crop classes:",y.nunique())
    print("Accuracy:",round(accuracy*100,2),"%")
    print("\nClassification Report:")
    print(classification_report(y_test,predictions))

if __name__=="__main__":
    train_model()
