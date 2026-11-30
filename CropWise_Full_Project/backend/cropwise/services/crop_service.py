
from cropwise.models import Farm,Recommendation
from cropwise.extensions import db
from ml.crop.predict import predict_crop


def generate_recommendation(user_id,farm_id,values):
    farm=Farm.query.filter_by(
        id=farm_id,
        user_id=user_id
    ).first()

    if not farm:
        raise LookupError("Farm not found")

    result=predict_crop(values)

    recommendation=Recommendation(
        farm_id=farm.id,
        nitrogen=float(values["N"]),
        phosphorus=float(values["P"]),
        potassium=float(values["K"]),
        ph=float(values["ph"]),
        temperature=float(values["temperature"]),
        humidity=float(values["humidity"]),
        rainfall=float(values["rainfall"]),
        recommended_crop=result["recommended_crop"],
        confidence=result["predictions"][0]["confidence"],
        model_version=result["model_version"]
    )

    try:
        db.session.add(recommendation)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return {
        "recommendation_id":recommendation.id,
        "farm_id":farm.id,
        "farm_name":farm.farm_name,
        "recommended_crop":result["recommended_crop"],
        "predictions":result["predictions"],
        "model_version":result["model_version"],
        "created_at":recommendation.created_at.isoformat()
    }
