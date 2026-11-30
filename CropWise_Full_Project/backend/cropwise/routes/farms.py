
from flask import Blueprint,request,jsonify
from flask_jwt_extended import jwt_required,get_jwt_identity
from cropwise.extensions import db
from cropwise.models import Farm

farms_bp=Blueprint("farms",__name__,url_prefix="/api/farms")

ALLOWED_FIELDS={
    "farm_name",
    "location",
    "state",
    "district",
    "latitude",
    "longitude",
    "acres",
    "soil_type",
    "irrigation_type"
}

def get_farm_data(data,partial=False):
    result={}

    for field in ALLOWED_FIELDS:
        if field not in data:
            continue

        value=data[field]

        if field in {"farm_name","location","state","district","soil_type","irrigation_type"}:
            if value is not None and not isinstance(value,str):
                raise ValueError(f"{field} must be text")
            result[field]=value.strip() if isinstance(value,str) else value

        elif field in {"acres","latitude","longitude"}:
            if value is None and field!="acres":
                result[field]=None
                continue

            if isinstance(value,bool) or not isinstance(value,(int,float)):
                raise ValueError(f"{field} must be a number")

            if field=="acres" and value<=0:
                raise ValueError("Acres must be greater than zero")

            if field=="latitude" and not -90<=value<=90:
                raise ValueError("Latitude must be between -90 and 90")

            if field=="longitude" and not -180<=value<=180:
                raise ValueError("Longitude must be between -180 and 180")

            result[field]=value

    if not partial:
        required=["farm_name","location","acres"]
        for field in required:
            if field not in result or not result[field]:
                raise ValueError(f"{field} is required")

    return result


@farms_bp.post("/")
@jwt_required()
def create_farm():
    data=request.get_json(silent=True)

    if not isinstance(data,dict):
        return jsonify({"error":"A valid JSON object is required"}),400

    try:
        farm_data=get_farm_data(data)
    except ValueError as error:
        return jsonify({"error":str(error)}),400

    farm=Farm(
        user_id=int(get_jwt_identity()),
        **farm_data
    )

    try:
        db.session.add(farm)
        db.session.commit()
        return jsonify({
            "message":"Farm created successfully",
            "farm":farm.to_dict()
        }),201
    except Exception:
        db.session.rollback()
        return jsonify({"error":"Could not create farm"}),500


@farms_bp.get("/")
@jwt_required()
def get_farms():
    user_id=int(get_jwt_identity())

    farms=Farm.query.filter_by(user_id=user_id).order_by(Farm.id.desc()).all()

    return jsonify({
        "count":len(farms),
        "farms":[farm.to_dict() for farm in farms]
    }),200


@farms_bp.get("/<int:farm_id>")
@jwt_required()
def get_farm(farm_id):
    user_id=int(get_jwt_identity())

    farm=Farm.query.filter_by(
        id=farm_id,
        user_id=user_id
    ).first()

    if not farm:
        return jsonify({"error":"Farm not found"}),404

    return jsonify({"farm":farm.to_dict()}),200


@farms_bp.put("/<int:farm_id>")
@jwt_required()
def update_farm(farm_id):
    user_id=int(get_jwt_identity())

    farm=Farm.query.filter_by(
        id=farm_id,
        user_id=user_id
    ).first()

    if not farm:
        return jsonify({"error":"Farm not found"}),404

    data=request.get_json(silent=True)

    if not isinstance(data,dict):
        return jsonify({"error":"A valid JSON object is required"}),400

    try:
        farm_data=get_farm_data(data,partial=True)
    except ValueError as error:
        return jsonify({"error":str(error)}),400

    for field,value in farm_data.items():
        setattr(farm,field,value)

    try:
        db.session.commit()
        return jsonify({
            "message":"Farm updated successfully",
            "farm":farm.to_dict()
        }),200
    except Exception:
        db.session.rollback()
        return jsonify({"error":"Could not update farm"}),500


@farms_bp.delete("/<int:farm_id>")
@jwt_required()
def delete_farm(farm_id):
    user_id=int(get_jwt_identity())

    farm=Farm.query.filter_by(
        id=farm_id,
        user_id=user_id
    ).first()

    if not farm:
        return jsonify({"error":"Farm not found"}),404

    try:
        db.session.delete(farm)
        db.session.commit()
        return jsonify({"message":"Farm deleted successfully"}),200
    except Exception:
        db.session.rollback()
        return jsonify({"error":"Could not delete farm"}),500
