
import os
from flask import Flask,jsonify
from flask_cors import CORS
from config import Config
from cropwise.extensions import db,migrate,jwt

def create_app():
    app=Flask(__name__,instance_relative_config=True)
    app.config.from_object(Config)

    os.makedirs(app.instance_path,exist_ok=True)

    db.init_app(app)
    jwt.init_app(app)

    from cropwise import models
    from cropwise.routes import auth_bp,farms_bp,soil_bp,crops_bp,weather_bp,disease_bp,market_bp,reports_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(farms_bp)
    app.register_blueprint(soil_bp)
    app.register_blueprint(crops_bp)
    app.register_blueprint(weather_bp)
    app.register_blueprint(disease_bp)
    app.register_blueprint(market_bp)
    app.register_blueprint(reports_bp)

    migrate.init_app(app,db)

    allowed_origins=[
        origin.strip()
        for origin in os.getenv("FRONTEND_ORIGIN","http://localhost:5173").split(",")
        if origin.strip()
    ]

    CORS(app,resources={r"/api/*":{"origins":allowed_origins}})

    @app.get("/api/health")
    def health():
        return jsonify({
            "status":"ok",
            "service":"CropWise API",
            "version":"2.0"
        }),200

    @app.get("/api/db-health")
    def database_health():
        try:
            from sqlalchemy import text
            db.session.execute(text("SELECT 1"))
            return jsonify({
                "status":"ok",
                "database":"connected"
            }),200
        except Exception:
            app.logger.exception("Database health check failed")
            return jsonify({
                "status":"error",
                "database":"unavailable"
            }),503

    return app
