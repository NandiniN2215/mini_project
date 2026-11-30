
import numbers
from pathlib import Path
from xml.parsers.expat import model
import joblib
import numpy as np
import pandas as pd

BASE_DIR=Path(__file__).resolve().parent
MODEL_PATH=BASE_DIR/"models"/"crop_model.joblib"

FEATURES=[
    "N",
    "P",
    "K",
    "temperature",
    "humidity",
    "ph",
    "rainfall"
]

_model=None

def load_model():
    global _model

    if _model is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError("Crop ML model is not trained")

        _model=joblib.load(MODEL_PATH)

    return _model


def predict_crop(values):
    if not isinstance(values,dict):
        raise ValueError("Input must be a dictionary")

    missing=[key for key in FEATURES if key not in values]

    if missing:
        raise ValueError(f"Missing input fields: {missing}")

    try:
        numbers=[float(values[key]) for key in FEATURES]
    except (ValueError,TypeError):
        raise ValueError("All crop inputs must be numeric")

    if not np.isfinite(numbers).all():
        raise ValueError("Input values must be finite numbers")

    if not 0<=numbers[5]<=14:
        raise ValueError("Soil pH must be between 0 and 14")

    model=load_model()

    input_data=pd.DataFrame([dict(zip(FEATURES,numbers))],columns=FEATURES)
    probabilities=model.predict_proba(input_data)[0]
    ranked=np.argsort(probabilities)[::-1][:3]

    results=[]

    for index in ranked:
        results.append({
            "crop":str(model.classes_[index]),
            "confidence":round(float(probabilities[index])*100,2)
        })

    return {
        "recommended_crop":results[0]["crop"],
        "model_version":"1.0.0",
        "predictions":results
    }
