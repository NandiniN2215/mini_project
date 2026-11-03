import os
from datetime import datetime, timezone
from io import BytesIO

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from PIL import Image, UnidentifiedImageError

load_dotenv()
app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite:///cropwise.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

origins = [x.strip() for x in os.getenv("FRONTEND_ORIGIN", "http://localhost:5173,http://localhost:5174,http://localhost:5175").split(",") if x.strip()]
# Local-development origins only; set FRONTEND_ORIGIN explicitly when deploying.
CORS(app, resources={r"/api/*": {"origins": origins}})

class Report(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    kind = db.Column(db.String(40), nullable=False)
    title = db.Column(db.String(180), nullable=False)
    details = db.Column(db.Text, nullable=False, default="")
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

with app.app_context():
    db.create_all()

def error(message, status=400, **extra):
    return jsonify({"status": "error", "error": message, **extra}), status

@app.get("/api/health")
def health():
    return jsonify({"service": "CropWise API", "status": "ok",
                    "time": datetime.now(timezone.utc).isoformat()})

@app.get("/api/dashboard")
def dashboard():
    return jsonify({
        "status": "ok",
        "features": ["weather", "crop_recommendation", "soil_health", "crop_library", "reports", "voice_assistant"],
        "integrations": {
            "weather": "ready",
            "market": "configured" if os.getenv("DATA_GOV_IN_API_KEY") and os.getenv("DATA_GOV_IN_RESOURCE_ID") else "credentials_required",
            "disease_ai": "configured" if os.getenv("HF_API_TOKEN") and os.getenv("HF_IMAGE_MODEL") else "model_credentials_required"
        }
    })

@app.get("/api/weather")
def weather():
    try:
        lat = float(request.args.get("lat", "15.85"))
        lon = float(request.args.get("lon", "75.72"))
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            return error("Latitude or longitude is outside the valid range.", 400)
        resp = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": lat, "longitude": lon,
                "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
                "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
                "timezone": "auto", "forecast_days": 3
            }, timeout=12
        )
        resp.raise_for_status()
        data = resp.json()
        return jsonify({"status": "ok", "source": "Open-Meteo", "data": data})
    except (requests.RequestException, ValueError) as exc:
        return error("Weather service is temporarily unavailable.", 502, detail=str(exc))

CROPS = [
    {"name":"Rice","kn":"ಭತ್ತ","season":"Kharif","ph":[5.0,7.0],"rain":[100,300],"temp":[20,35],"water":"High","note":"Best where reliable rainfall or irrigation is available."},
    {"name":"Maize","kn":"ಮೆಕ್ಕೆಜೋಳ","season":"Kharif/Rabi","ph":[5.5,7.5],"rain":[50,150],"temp":[18,32],"water":"Medium","note":"Needs well-drained soil; avoid waterlogging."},
    {"name":"Ragi","kn":"ರಾಗಿ","season":"Kharif","ph":[5.0,7.5],"rain":[30,100],"temp":[20,32],"water":"Low","note":"Often suited to drier parts of Karnataka."},
    {"name":"Groundnut","kn":"ಶೇಂಗಾ","season":"Kharif","ph":[5.5,7.0],"rain":[50,125],"temp":[22,30],"water":"Medium","note":"Loose, well-drained soil is helpful."},
    {"name":"Cotton","kn":"ಹತ್ತಿ","season":"Kharif","ph":[5.5,8.0],"rain":[50,150],"temp":[21,35],"water":"Medium","note":"Requires a suitable season and pest monitoring."},
    {"name":"Chickpea","kn":"ಕಡಲೆ","season":"Rabi","ph":[6.0,8.0],"rain":[20,80],"temp":[15,30],"water":"Low","note":"Usually grown in cooler, drier conditions."},
    {"name":"Sugarcane","kn":"ಕಬ್ಬು","season":"Long duration","ph":[6.0,8.0],"rain":[100,250],"temp":[20,35],"water":"High","note":"Long-duration crop with high water demand."}
]

def recommend(payload):
    ph = float(payload.get("ph", 6.5))
    rain = float(payload.get("rainfall", 100))
    temp = float(payload.get("temperature", 25))
    n, p, k = (float(payload.get(key, default)) for key, default in [("nitrogen", 60),("phosphorus",40),("potassium",40)])
    ranked = []
    for crop in CROPS:
        score = 0
        score += 2 if crop["ph"][0] <= ph <= crop["ph"][1] else (1 if abs(ph - max(crop["ph"][0], min(ph, crop["ph"][1]))) <= 0.7 else 0)
        score += 2 if crop["rain"][0] <= rain <= crop["rain"][1] else (1 if abs(rain - max(crop["rain"][0], min(rain, crop["rain"][1]))) <= 30 else 0)
        score += 2 if crop["temp"][0] <= temp <= crop["temp"][1] else (1 if abs(temp - max(crop["temp"][0], min(temp, crop["temp"][1]))) <= 4 else 0)
        # NPK affects crop suitability continuously rather than giving the same
        # point to every field above a threshold. These are broad screening rules.
        # They are not fertilizer prescriptions and cannot replace a soil test.
        nutrient_balance = (max(0, 1 - abs(n - 70) / 100) +
                            max(0, 1 - abs(p - 45) / 80) +
                            max(0, 1 - abs(k - 45) / 80)) / 3
        score += round(nutrient_balance * 2)
        if n < 20 or p < 10 or k < 10:
            score -= 1
        # Coarse, transparent adjustments from the user's selected field context.
        soil = str(payload.get("soilType", "")).lower()
        irrigation = str(payload.get("irrigationType", "")).lower()
        if "black" in soil and crop["name"] in ("Cotton", "Chickpea", "Sorghum"):
            score += 1
        if ("sandy" in soil or "red" in soil) and crop["name"] in ("Groundnut", "Ragi"):
            score += 1
        if ("clay" in soil or "alluvial" in soil) and crop["name"] in ("Rice", "Sugarcane"):
            score += 1
        if any(x in irrigation for x in ("drip", "sprinkler", "borewell", "canal", "flood")):
            if crop["water"] == "High": score += 1
        elif "rain-fed" in irrigation:
            if crop["water"] == "Low": score += 2
            elif crop["water"] == "High": score -= 2
        elif "mixed" in irrigation:
            if crop["water"] == "Medium": score += 1
        # Soil texture and drainage affect suitability in addition to pH.
        if "black" in soil and crop["name"] in ("Cotton", "Chickpea"):
            score += 2
        if "red" in soil and crop["name"] in ("Groundnut", "Ragi"):
            score += 2
        if "sandy" in soil and crop["name"] in ("Groundnut", "Ragi"):
            score += 2
        if "clay" in soil and crop["name"] in ("Rice", "Sugarcane"):
            score += 2
        if "loamy" in soil and crop["name"] in ("Maize", "Chickpea"):
            score += 2
        if "laterite" in soil and crop["name"] in ("Ragi", "Groundnut"):
            score += 1
        ranked.append((score, crop))
    ranked.sort(key=lambda x: (x[0], x[1]["name"]), reverse=True)
    acres = max(0.1, float(payload.get("acres", 1) or 1))
    # Score is a relative screening score, not a calibrated probability.
    max_score = max((score for score, _ in ranked), default=1) or 1
    return [{
        **crop, "score": score, "match": max(0, min(100, round(score / max_score * 100))),
        "farm_acres": acres,
        "water_demand_note": ("High water demand: confirm reliable irrigation before planting." if crop["water"] == "High" else "Water demand is comparatively " + crop["water"].lower() + "; match irrigation to local rainfall."),
        "reason": f"Compared soil pH {ph:g}, rainfall {rain:g} mm, temperature {temp:g}°C, soil type {payload.get('soilType', 'unspecified')}, irrigation {payload.get('irrigationType', 'unspecified')} and farm area {acres:g} acres with broad crop suitability rules. Place recorded: {payload.get('place', 'not provided') or 'not provided'}."
    } for score, crop in ranked[:3]]

@app.post("/api/recommend")
def crop_recommend():
    payload = request.get_json(silent=True) or {}
    try:
        for key, low, high in [("ph",0,14),("rainfall",0,2000),("temperature",-10,60),
                               ("nitrogen",0,300),("phosphorus",0,300),("potassium",0,300)]:
            if key in payload and not low <= float(payload[key]) <= high:
                return error(f"{key} must be between {low} and {high}.", 400)
        if "acres" in payload and not 0.1 <= float(payload["acres"]) <= 100000:
            return error("acres must be between 0.1 and 100000.", 400)
        results = recommend(payload)
        return jsonify({"status":"ok", "method":"transparent_rule_based_baseline", "recommendations":results,
                        "farm_details": {"place": str(payload.get("place", "")).strip(), "soil_type": str(payload.get("soilType", "")).strip(), "acres": payload.get("acres", 1), "irrigation_type": str(payload.get("irrigationType", "")).strip()},
                        "disclaimer":"This is a transparent rule-based screening guide, not a trained ML prediction or yield guarantee. Soil type and irrigation affect the ranking; farm area is used for context only and place is recorded, not geocoded. Confirm with local agricultural experts and a soil test."})
    except (TypeError, ValueError):
        return error("Please provide numeric soil and weather values.", 400)

@app.get("/api/crops")
def crops():
    return jsonify({"status":"ok","crops":CROPS})

@app.get("/api/market")
def market():
    key = os.getenv("DATA_GOV_IN_API_KEY")
    resource = os.getenv("DATA_GOV_IN_RESOURCE_ID")
    if not key or not resource:
        return error("Live mandi prices are not configured. Add DATA_GOV_IN_API_KEY and DATA_GOV_IN_RESOURCE_ID to backend/.env.", 503,
                     integration="data.gov.in", configured=False)
    params = {"api-key":key, "format":"json", "limit":50}
    for arg in ("commodity","state","district","market"):
        val = request.args.get(arg)
        if val:
            params[f"filters[{arg}]"] = val
    try:
        resp = requests.get(f"https://api.data.gov.in/resource/{resource}", params=params, timeout=15)
        if not resp.ok:
            return error("The official market data service returned an error.", 502, upstream_status=resp.status_code)
        data = resp.json()
        records = data.get("records", [])
        return jsonify({"status":"ok","source":"data.gov.in / AGMARKNET resource","count":len(records),
                        "records":records,"note":"Data freshness and available filters depend on the selected official resource."})
    except (requests.RequestException, ValueError) as exc:
        return error("Could not retrieve official market data.", 502, detail=str(exc))

@app.post("/api/disease/analyze")
def disease_analyze():
    file = request.files.get("image")
    if not file:
        return error("Upload a leaf image using the image field.", 400)
    try:
        image = Image.open(BytesIO(file.read()))
        image.verify()
    except (UnidentifiedImageError, OSError):
        return error("The uploaded file is not a valid image. Please use JPG, PNG, or WEBP.", 400)
    token, model = os.getenv("HF_API_TOKEN"), os.getenv("HF_IMAGE_MODEL")
    if not token:
        return jsonify({"status":"not_configured","diagnosis":None,
                        "message":"Image upload is working, but AI diagnosis is not configured. Set HF_API_TOKEN and HF_IMAGE_MODEL in backend/.env. No disease prediction was fabricated."}), 503
    # Hugging Face image-classification inference endpoint.
    try:
        raw = file.stream
        raw.seek(0)
        resp = requests.post(f"https://router.huggingface.co/hf-inference/models/{model}",
            headers={"Authorization":f"Bearer {token}","Content-Type":file.mimetype or "application/octet-stream"},
            data=raw.read(), timeout=45)
        if not resp.ok:
            return error("The configured AI model did not return a diagnosis.", 502,
                         upstream_status=resp.status_code, detail=resp.text[:300])
        predictions = resp.json()
        if not isinstance(predictions, list) or not predictions:
            return error("The configured model returned an unexpected response.", 502)
        top = sorted(predictions, key=lambda p: float(p.get("score",0)), reverse=True)[:3]
        label = str(top[0].get("label", "Unknown"))
        confidence = float(top[0].get("score", 0))
        normalized = label.lower().replace("_", " ").replace("-", " ")
        guidance = []
        if confidence < 0.55:
            guidance = ["The model confidence is low. Retake a sharp photo in natural light and include both healthy and affected tissue.",
                        "Do not choose a pesticide from this result alone; ask a local agricultural extension officer to inspect the plant."]
        elif any(term in normalized for term in ("healthy", "healthy leaf")):
            guidance = ["The model classified the image as healthy; continue regular field scouting.",
                        "Avoid unnecessary pesticide use and keep irrigation and nutrition balanced."]
        elif any(term in normalized for term in ("powdery mildew", "rust", "blight", "leaf spot", "septoria", "mildew", "scab", "anthracnose")):
            guidance = ["Remove heavily affected leaves when practical and avoid handling wet plants to reduce spread.",
                        "Improve airflow and avoid overhead irrigation where practical; disinfect tools between affected plants.",
                        "Confirm the crop and disease with a local agriculture expert before selecting any approved treatment."]
        elif any(term in normalized for term in ("bacterial", "virus", "mosaic")):
            guidance = ["Isolate heavily symptomatic plants where practical and disinfect tools after handling them.",
                        "Control insects only when identified as a vector and according to local extension advice.",
                        "Confirm the diagnosis locally; viral and bacterial symptoms can look similar to nutrient or environmental stress."]
        else:
            guidance = ["Treat this label as a preliminary model result, not a confirmed diagnosis.",
                        "Photograph several affected leaves and the whole plant, then confirm the result with a local agricultural expert before treatment."]
        # General cause/prevention/treatment notes are deliberately cautious and
        # label-based. They are not a crop-specific prescription or pesticide dose.
        if any(term in normalized for term in ("healthy",)):
            cause = "No disease label was detected by the model; this does not rule out early disease or nutrient stress."
            prevention = ["Scout plants regularly and compare new growth with healthy plants.", "Use balanced irrigation and avoid unnecessary pesticide applications."]
            treatment = ["No disease treatment is indicated by this label. If symptoms persist, get a crop-specific inspection."]
        elif any(term in normalized for term in ("powdery mildew", "mildew")):
            cause = "Powdery mildew is caused by fungal pathogens; spread is influenced by susceptible crops and suitable humidity/temperature conditions."
            prevention = ["Improve airflow and spacing where practical.", "Avoid excess nitrogen and monitor nearby plants for early symptoms."]
            treatment = ["Remove severely affected leaves when practical.", "Ask a local agriculture officer to confirm the crop and disease before using a locally registered fungicide; follow its label exactly."]
        elif "rust" in normalized:
            cause = "Rust diseases are caused by rust fungi; spores can spread between plants and crops."
            prevention = ["Use locally recommended resistant varieties where available.", "Scout early and avoid moving infected plant material between fields."]
            treatment = ["Confirm the crop-specific rust first. Use only a locally registered treatment recommended by an agriculture expert and follow its label."]
        elif any(term in normalized for term in ("blight", "leaf spot", "septoria", "anthracnose", "scab")):
            cause = "These labels can describe fungal or, for some blights, bacterial diseases. The exact cause depends on crop, symptoms and local conditions."
            prevention = ["Remove badly affected plant debris where recommended.", "Avoid prolonged leaf wetness and disinfect tools between plants."]
            treatment = ["Do not select a chemical from the image label alone. Confirm the crop and pathogen locally, then follow the official product label."]
        elif any(term in normalized for term in ("bacterial", "virus", "mosaic")):
            cause = "The label suggests a possible bacterial or viral problem, but nutrient deficiency, herbicide injury and environmental stress can look similar."
            prevention = ["Avoid handling plants when wet and disinfect tools.", "Inspect for insect vectors and use clean planting material."]
            treatment = ["Many viral diseases have no curative spray; remove plants only when a local expert confirms it is appropriate. Ask an agriculture officer before treatment."]
        else:
            cause = "The image model's label alone does not establish the biological cause; similar symptoms can result from disease, pests, nutrient deficiency or weather stress."
            prevention = ["Take clear photos of multiple affected leaves and the whole plant.", "Check whether symptoms are spreading and inspect nearby plants."]
            treatment = ["This model label is preliminary. Confirm the crop and diagnosis with a local agricultural extension officer before applying any treatment."]
        return jsonify({"status":"ok","diagnosis":label,"confidence":confidence,
                        "alternatives":top,"model":model,"cause":cause,
                        "prevention":prevention,"treatment":treatment,"guidance":guidance,
                        "message":"AI image classification is a screening aid, not a confirmed diagnosis. Similar symptoms overlap; confirm locally before treatment."})
    except requests.RequestException as exc:
        return error("The AI inference service could not be reached.", 502, detail=str(exc))

@app.get("/api/reports")
def list_reports():
    rows = Report.query.order_by(Report.created_at.desc()).limit(100).all()
    return jsonify({"status":"ok","reports":[{"id":r.id,"kind":r.kind,"title":r.title,"details":r.details,
        "created_at":r.created_at.isoformat()} for r in rows]})

@app.post("/api/reports")
def create_report():
    payload = request.get_json(silent=True) or {}
    title = str(payload.get("title","")).strip()[:180]
    kind = str(payload.get("kind","general")).strip()[:40]
    details = str(payload.get("details","")).strip()[:10000]
    if not title:
        return error("Report title is required.", 400)
    row = Report(title=title, kind=kind or "general", details=details)
    db.session.add(row)
    db.session.commit()
    return jsonify({"status":"ok","report":{"id":row.id,"title":row.title,"kind":row.kind,
        "details":row.details,"created_at":row.created_at.isoformat()}}), 201

@app.errorhandler(404)
def not_found(_):
    return error("API route not found.", 404)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT","5000")), debug=True)
