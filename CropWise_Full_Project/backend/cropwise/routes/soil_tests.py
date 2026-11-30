
from datetime import date
from flask import Blueprint,request,jsonify
from flask_jwt_extended import jwt_required,get_jwt_identity
from cropwise.extensions import db
from cropwise.models import Farm,SoilTest

soil_bp=Blueprint("soil_tests",__name__,url_prefix="/api/soil-tests")


def get_owned_farm(farm_id,user_id):
    return Farm.query.filter_by(
        id=farm_id,
        user_id=user_id
    ).first()


@soil_bp.post("/")
@jwt_required()
def create_soil_test():
    data=request.get_json(silent=True)

    if not isinstance(data,dict):
        return jsonify({"error":"Valid JSON data is required"}),400

    required=[
        "farm_id",
        "nitrogen",
        "phosphorus",
        "potassium",
        "ph",
        "test_date"
    ]

    for field in required:
        if field not in data:
            return jsonify({"error":f"{field} is required"}),400

    try:
        farm_id=data["farm_id"]

        if isinstance(farm_id,bool) or not isinstance(farm_id,int):
            raise ValueError("farm_id must be an integer")

        values={}
        for field in ["nitrogen","phosphorus","potassium","ph"]:
            value=data[field]
            if isinstance(value,bool) or not isinstance(value,(int,float)):
                raise ValueError(f"{field} must be a number")
            values[field]=float(value)

        if not 0<=values["ph"]<=14:
            raise ValueError("pH must be between 0 and 14")

        test_date=date.fromisoformat(data["test_date"])

        for field in ["organic_carbon","electrical_conductivity"]:
            value=data.get(field)
            if value is not None:
                if isinstance(value,bool) or not isinstance(value,(int,float)):
                    raise ValueError(f"{field} must be a number")
                values[field]=float(value)
            else:
                values[field]=None

        laboratory_name=data.get("laboratory_name")
        if laboratory_name is not None and not isinstance(laboratory_name,str):
            raise ValueError("laboratory_name must be text")

    except (ValueError,TypeError):
        return jsonify({"error":"Invalid soil test values or date format"}),400
    except Exception:
        return jsonify({"error":"Invalid soil test data"}),400

    user_id=int(get_jwt_identity())
    farm=get_owned_farm(farm_id,user_id)

    if not farm:
        return jsonify({"error":"Farm not found"}),404

    soil_test=SoilTest(
        farm_id=farm_id,
        nitrogen=values["nitrogen"],
        phosphorus=values["phosphorus"],
        potassium=values["potassium"],
        ph=values["ph"],
        organic_carbon=values["organic_carbon"],
        electrical_conductivity=values["electrical_conductivity"],
        test_date=test_date,
        laboratory_name=laboratory_name.strip() if laboratory_name else None
    )

    try:
        db.session.add(soil_test)
        db.session.commit()

        return jsonify({
            "message":"Soil test saved successfully",
            "soil_test":soil_test.to_dict()
        }),201

    except Exception:
        db.session.rollback()
        return jsonify({"error":"Could not save soil test"}),500


@soil_bp.get("/farm/<int:farm_id>")
@jwt_required()
def get_farm_soil_tests(farm_id):
    user_id=int(get_jwt_identity())

    farm=get_owned_farm(farm_id,user_id)

    if not farm:
        return jsonify({"error":"Farm not found"}),404

    tests=SoilTest.query.filter_by(
        farm_id=farm_id
    ).order_by(SoilTest.test_date.desc()).all()

    return jsonify({
        "count":len(tests),
        "soil_tests":[test.to_dict() for test in tests]
    }),200


@soil_bp.get("/<int:test_id>")
@jwt_required()
def get_soil_test(test_id):
    user_id=int(get_jwt_identity())

    test=SoilTest.query.join(Farm).filter(
        SoilTest.id==test_id,
        Farm.user_id==user_id
    ).first()

    if not test:
        return jsonify({"error":"Soil test not found"}),404

    return jsonify({"soil_test":test.to_dict()}),200


@soil_bp.delete("/<int:test_id>")
@jwt_required()
def delete_soil_test(test_id):
    user_id=int(get_jwt_identity())

    test=SoilTest.query.join(Farm).filter(
        SoilTest.id==test_id,
        Farm.user_id==user_id
    ).first()

    if not test:
        return jsonify({"error":"Soil test not found"}),404

    try:
        db.session.delete(test)
        db.session.commit()
        return jsonify({"message":"Soil test deleted successfully"}),200
    except Exception:
        db.session.rollback()
        return jsonify({"error":"Could not delete soil test"}),500
