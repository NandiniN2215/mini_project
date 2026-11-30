
from flask import Blueprint,request,jsonify
from flask_jwt_extended import create_access_token,jwt_required,get_jwt_identity
from email_validator import validate_email,EmailNotValidError
from cropwise.extensions import db
from cropwise.models import User

auth_bp=Blueprint("auth",__name__,url_prefix="/api/auth")


@auth_bp.post("/register")
def register():
    data=request.get_json(silent=True) or {}

    name=str(data.get("name","")).strip()
    email=str(data.get("email","")).strip().lower()
    password=data.get("password","")

    if not name or not email or not password:
        return jsonify({"error":"Name,email and password are required"}),400

    if not isinstance(password,str) or len(password)<8:
        return jsonify({"error":"Password must contain at least 8 characters"}),400

    try:
        email=validate_email(email,check_deliverability=False).normalized
    except EmailNotValidError:
        return jsonify({"error":"Invalid email address"}),400

    if User.query.filter_by(email=email).first():
        return jsonify({"error":"Email already registered"}),409

    user=User(name=name,email=email,language="en")
    user.set_password(password)

    try:
        db.session.add(user)
        db.session.commit()

        return jsonify({
            "message":"Registration successful",
            "user":user.to_dict()
        }),201

    except Exception:
        db.session.rollback()
        return jsonify({"error":"Registration failed"}),500


@auth_bp.post("/login")
def login():
    data=request.get_json(silent=True) or {}

    email=str(data.get("email","")).strip().lower()
    password=data.get("password","")

    if not email or not password:
        return jsonify({"error":"Email and password are required"}),400

    user=User.query.filter_by(email=email).first()

    if not user or not isinstance(password,str) or not user.check_password(password):
        return jsonify({"error":"Invalid email or password"}),401

    access_token=create_access_token(identity=str(user.id))

    return jsonify({
        "message":"Login successful",
        "access_token":access_token,
        "user":user.to_dict()
    }),200


@auth_bp.get("/profile")
@jwt_required()
def profile():
    user_id=get_jwt_identity()
    user=db.session.get(User,int(user_id))

    if not user:
        return jsonify({"error":"User not found"}),404

    return jsonify({"user":user.to_dict()}),200
