
from flask import Blueprint,request,jsonify
from flask_jwt_extended import jwt_required,get_jwt_identity
from cropwise.services.crop_service import generate_recommendation

crops_bp=Blueprint("crops",__name__,url_prefix="/api/crops")

REQUIRED_FIELDS=[
    "N","P","K","temperature","humidity","ph","rainfall"
]

@crops_bp.post("/recommend")
@jwt_required()
def recommend_crop():
    data=request.get_json(silent=True)

    if not isinstance(data,dict):
        return jsonify({"error":"Valid JSON data is required"}),400

    farm_id=data.get("farm_id")

    if isinstance(farm_id,bool) or not isinstance(farm_id,int) or farm_id<=0:
        return jsonify({"error":"A valid farm_id is required"}),400

    missing=[field for field in REQUIRED_FIELDS if field not in data]

    if missing:
        return jsonify({
            "error":"Missing required inputs",
            "missing_fields":missing
        }),400

    values={}

    try:
        for field in REQUIRED_FIELDS:
            value=data[field]

            if isinstance(value,bool):
                raise ValueError(f"{field} must be numeric")

            values[field]=float(value)

            if not __import__("math").isfinite(values[field]):
                raise ValueError(f"{field} must be finite")

        if not all(0<=values[field]<=300 for field in ["N","P","K"]):
            raise ValueError("NPK values must be between 0 and 300")

        if not -10<=values["temperature"]<=60:
            raise ValueError("Temperature is outside the supported range")

        if not 0<=values["humidity"]<=100:
            raise ValueError("Humidity must be between 0 and 100")

        if not 0<=values["ph"]<=14:
            raise ValueError("pH must be between 0 and 14")

        if not 0<=values["rainfall"]<=5000:
            raise ValueError("Rainfall must be between 0 and 5000")

    except (ValueError,TypeError):
        return jsonify({"error":"Invalid input values"}),400

    try:
        result=generate_recommendation(
            user_id=int(get_jwt_identity()),
            farm_id=farm_id,
            values=values
        )

        return jsonify({
            "message":"Crop recommendation generated successfully",
            "result":result
        }),200

    except LookupError as error:
        return jsonify({"error":str(error)}),404

    except Exception:
        crops_bp.logger.exception("Crop recommendation failed")
        return jsonify({"error":"Could not generate crop recommendation"}),500


from cropwise.models import Recommendation,Farm
from sqlalchemy import desc


@crops_bp.get("/history")
@jwt_required()
def recommendation_history():
    user_id=int(get_jwt_identity())

    farm_id=request.args.get("farm_id",type=int)

    query=Recommendation.query.join(Farm).filter(
        Farm.user_id==user_id
    )

    if farm_id is not None:
        if farm_id<=0:
            return jsonify({"error":"Invalid farm_id"}),400

        query=query.filter(Recommendation.farm_id==farm_id)

    records=query.order_by(
        desc(Recommendation.created_at)
    ).limit(100).all()

    return jsonify({
        "count":len(records),
        "recommendations":[record.to_dict() for record in records]
    }),200


@crops_bp.get("/history/<int:recommendation_id>")
@jwt_required()
def recommendation_details(recommendation_id):
    user_id=int(get_jwt_identity())

    record=Recommendation.query.join(Farm).filter(
        Recommendation.id==recommendation_id,
        Farm.user_id==user_id
    ).first()

    if not record:
        return jsonify({"error":"Recommendation not found"}),404

    return jsonify({
        "recommendation":record.to_dict()
    }),200
