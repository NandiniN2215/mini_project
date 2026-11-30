
from flask import Blueprint,jsonify
from flask_jwt_extended import jwt_required,get_jwt_identity
from cropwise.models import Farm
from cropwise.services.weather_service import get_current_weather,get_weather_forecast
from cropwise.services.weather_alert_service import generate_weather_alerts

weather_bp=Blueprint("weather",__name__,url_prefix="/api/weather")

@weather_bp.get("/current/<int:farm_id>")
@jwt_required()
def current_weather(farm_id):
    user_id=int(get_jwt_identity())

    farm=Farm.query.filter_by(
        id=farm_id,
        user_id=user_id
    ).first()

    if not farm:
        return jsonify({"error":"Farm not found"}),404

    if farm.latitude is None or farm.longitude is None:
        return jsonify({
            "error":"Farm coordinates are missing. Update the farm location first."
        }),400

    try:
        weather=get_current_weather(
            farm.latitude,
            farm.longitude
        )

        return jsonify({
            "farm_id":farm.id,
            "farm_name":farm.farm_name,
            "weather":weather
        }),200

    except RuntimeError as error:
        return jsonify({"error":str(error)}),503


from flask import request

@weather_bp.post("/current")
@jwt_required()
def current_weather_by_coordinates():
    data=request.get_json(silent=True) or {}

    try:
        latitude=float(data.get("latitude"))
        longitude=float(data.get("longitude"))

        if not -90<=latitude<=90 or not -180<=longitude<=180:
            return jsonify({"error":"Invalid coordinates"}),400

        weather=get_current_weather(latitude,longitude)

        return jsonify({
            "latitude":latitude,
            "longitude":longitude,
            "weather":weather
        }),200

    except (TypeError,ValueError):
        return jsonify({"error":"Valid latitude and longitude are required"}),400
    except RuntimeError as error:
        return jsonify({"error":str(error)}),503


@weather_bp.post("/forecast")
@jwt_required()
def weather_forecast():
    data=request.get_json(silent=True) or {}

    try:
        latitude=float(data.get("latitude"))
        longitude=float(data.get("longitude"))

        if not -90<=latitude<=90 or not -180<=longitude<=180:
            return jsonify({"error":"Invalid coordinates"}),400

        forecast=get_weather_forecast(latitude,longitude)

        return jsonify({
            "latitude":latitude,
            "longitude":longitude,
            "forecast":forecast
        }),200

    except (TypeError,ValueError):
        return jsonify({"error":"Valid coordinates are required"}),400

    except RuntimeError as error:
        return jsonify({"error":str(error)}),503


@weather_bp.post("/alerts")
@jwt_required()
def weather_alerts():
    data=request.get_json(silent=True) or {}

    try:
        latitude=float(data.get("latitude"))
        longitude=float(data.get("longitude"))

        if not -90<=latitude<=90 or not -180<=longitude<=180:
            return jsonify({"error":"Invalid coordinates"}),400

        forecast_data=get_weather_forecast(latitude,longitude)

        alerts=generate_weather_alerts(
            forecast_data["forecast"]
        )

        return jsonify({
            "latitude":latitude,
            "longitude":longitude,
            "forecast_days":forecast_data["forecast_days"],
            "alert_count":alerts["alert_count"],
            "alerts":alerts["alerts"]
        }),200

    except (TypeError,ValueError):
        return jsonify({
            "error":"Valid latitude and longitude are required"
        }),400

    except RuntimeError as error:
        return jsonify({"error":str(error)}),503
