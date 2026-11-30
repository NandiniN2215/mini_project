
import os
import uuid
from pathlib import Path

from flask import Blueprint,request,jsonify,current_app
from flask_jwt_extended import jwt_required,get_jwt_identity
from PIL import Image,UnidentifiedImageError
from sqlalchemy import desc

from cropwise.extensions import db
from cropwise.models import DiseaseReport,Farm
from cropwise.services.disease_service import predict_disease

disease_bp=Blueprint(
    "disease",
    __name__,
    url_prefix="/api/disease"
)

ALLOWED_EXTENSIONS={".jpg",".jpeg",".png",".webp"}
MAX_IMAGE_SIZE=8*1024*1024


def validate_image(file):
    if not file or not file.filename:
        raise ValueError("Please upload a leaf image")

    extension=Path(file.filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError("Only JPG, JPEG, PNG and WEBP images are supported")

    file.stream.seek(0,os.SEEK_END)
    size=file.stream.tell()
    file.stream.seek(0)

    if size<=0:
        raise ValueError("Uploaded image is empty")

    if size>MAX_IMAGE_SIZE:
        raise ValueError("Image must be smaller than 8 MB")

    try:
        with Image.open(file.stream) as image:
            image.verify()

        file.stream.seek(0)

        with Image.open(file.stream) as image:
            image.load()
            if image.width<32 or image.height<32:
                raise ValueError("Image dimensions are too small")

    except (UnidentifiedImageError,OSError):
        raise ValueError("Uploaded file is not a valid image")

    file.stream.seek(0)


@disease_bp.post("/predict")
@jwt_required()
def predict_leaf_condition():
    user_id=int(get_jwt_identity())

    farm_id=request.form.get("farm_id",type=int)

    if not farm_id or farm_id<=0:
        return jsonify({"error":"A valid farm_id is required"}),400

    farm=Farm.query.filter_by(
        id=farm_id,
        user_id=user_id
    ).first()

    if not farm:
        return jsonify({"error":"Farm not found"}),404

    image_file=request.files.get("image")

    try:
        validate_image(image_file)
    except ValueError as error:
        return jsonify({"error":str(error)}),400

    upload_directory=Path(current_app.instance_path)/"disease_uploads"
    upload_directory.mkdir(parents=True,exist_ok=True)

    extension=Path(image_file.filename).suffix.lower()
    filename=f"{uuid.uuid4().hex}{extension}"
    image_path=upload_directory/filename

    try:
        image_file.save(image_path)

        result=predict_disease(image_path)

        primary=result["primary_prediction"]

        if primary:
            predicted_disease=primary["condition"]
            confidence=primary["confidence"]
            detected_conditions=result["detected_conditions"]
        else:
            predicted_disease="Uncertain - no condition crossed its threshold"
            confidence=max(
                item["confidence"]
                for item in result["predictions"]
            )
            detected_conditions=[]

        report=DiseaseReport(
            farm_id=farm.id,
            image_path=f"disease_uploads/{filename}",
            crop_name=request.form.get("crop_name") or None,
            predicted_disease=predicted_disease,
            confidence=confidence,
            severity="Unassessed",
            treatment_advice=(
                "AI screening result only. Confirm the condition "
                "with a qualified agricultural expert before treatment."
            ),
            model_version=result["model_version"]
        )

        db.session.add(report)
        db.session.commit()

        return jsonify({
            "message":"Disease image analyzed successfully",
            "report":report.to_dict(),
            "detected_conditions":detected_conditions,
            "all_predictions":result["predictions"]
        }),201

    except Exception:
        db.session.rollback()

        if image_path.exists():
            image_path.unlink()

        current_app.logger.exception("Disease prediction failed")

        return jsonify({
            "error":"Could not analyze the uploaded image"
        }),500


@disease_bp.get("/history")
@jwt_required()
def disease_history():
    user_id=int(get_jwt_identity())

    farm_id=request.args.get("farm_id",type=int)

    query=DiseaseReport.query.join(Farm).filter(
        Farm.user_id==user_id
    )

    if farm_id is not None:
        if farm_id<=0:
            return jsonify({"error":"Invalid farm_id"}),400

        query=query.filter(DiseaseReport.farm_id==farm_id)

    records=query.order_by(
        desc(DiseaseReport.created_at)
    ).limit(100).all()

    return jsonify({
        "count":len(records),
        "reports":[record.to_dict() for record in records]
    }),200


@disease_bp.get("/history/<int:report_id>")
@jwt_required()
def disease_report_details(report_id):
    user_id=int(get_jwt_identity())

    report=DiseaseReport.query.join(Farm).filter(
        DiseaseReport.id==report_id,
        Farm.user_id==user_id
    ).first()

    if not report:
        return jsonify({"error":"Disease report not found"}),404

    return jsonify({
        "report":report.to_dict()
    }),200
