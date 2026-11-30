
from flask import Blueprint,request,jsonify,current_app
from flask_jwt_extended import jwt_required,get_jwt_identity
from cropwise.extensions import db
from cropwise.models import SavedReport
from cropwise.services.report_service import format_report

reports_bp=Blueprint("reports",__name__,url_prefix="/api/reports")

ALLOWED_TYPES={"crop_recommendation","disease_detection","soil_test","weather"}


@reports_bp.route("",methods=["POST"])
@jwt_required()
def create_report():
    user_id=int(get_jwt_identity())
    data=request.get_json(silent=True)or{}

    title=data.get("title")
    report_type=data.get("report_type")
    report_data=data.get("report_data")

    if not isinstance(title,str)or not title.strip():
        return jsonify({"error":"A valid report title is required"}),400

    if report_type not in ALLOWED_TYPES:
        return jsonify({"error":"Invalid report type"}),400

    if not isinstance(report_data,dict)or not report_data:
        return jsonify({"error":"Report data must be a non-empty JSON object"}),400

    try:
        formatted_report=format_report(report_type,report_data)

        report=SavedReport(
            user_id=user_id,
            title=title.strip(),
            report_type=report_type,
            report_data=report_data
        )

        db.session.add(report)
        db.session.commit()

        saved_report=report.to_dict()
        saved_report["formatted_report"]=formatted_report

        return jsonify({
            "message":"Report saved successfully",
            "report":saved_report
        }),201

    except ValueError as error:
        db.session.rollback()
        return jsonify({"error":str(error)}),400

    except Exception:
        db.session.rollback()
        current_app.logger.exception("Could not save report")
        return jsonify({"error":"Could not save report"}),500


@reports_bp.route("",methods=["GET"])
@jwt_required()
def get_reports():
    user_id=int(get_jwt_identity())

    reports=SavedReport.query.filter_by(
        user_id=user_id
    ).order_by(SavedReport.created_at.desc()).all()

    try:
        formatted_reports=[]

        for report in reports:
            report_data=report.to_dict()
            report_data["formatted_report"]=format_report(
                report.report_type,
                report.report_data
            )
            formatted_reports.append(report_data)

        return jsonify({
            "count":len(formatted_reports),
            "reports":formatted_reports
        }),200

    except Exception:
        current_app.logger.exception("Could not retrieve saved reports")
        return jsonify({"error":"Could not retrieve saved reports"}),500


@reports_bp.route("/<int:report_id>",methods=["GET"])
@jwt_required()
def get_report(report_id):
    user_id=int(get_jwt_identity())

    report=SavedReport.query.filter_by(
        id=report_id,
        user_id=user_id
    ).first()

    if not report:
        return jsonify({"error":"Report not found"}),404

    try:
        report_data=report.to_dict()
        report_data["formatted_report"]=format_report(
            report.report_type,
            report.report_data
        )

        return jsonify({"report":report_data}),200

    except Exception:
        current_app.logger.exception("Could not retrieve report details")
        return jsonify({"error":"Could not retrieve report details"}),500


@reports_bp.route("/<int:report_id>",methods=["DELETE"])
@jwt_required()
def delete_report(report_id):
    user_id=int(get_jwt_identity())

    report=SavedReport.query.filter_by(
        id=report_id,
        user_id=user_id
    ).first()

    if not report:
        return jsonify({"error":"Report not found"}),404

    try:
        db.session.delete(report)
        db.session.commit()

        return jsonify({"message":"Report deleted successfully"}),200

    except Exception:
        db.session.rollback()
        current_app.logger.exception("Could not delete report")
        return jsonify({"error":"Could not delete report"}),500
