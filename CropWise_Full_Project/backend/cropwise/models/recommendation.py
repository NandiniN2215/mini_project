
from datetime import datetime,timezone
from cropwise.extensions import db

class Recommendation(db.Model):
    __tablename__="recommendations"

    id=db.Column(db.Integer,primary_key=True)
    farm_id=db.Column(db.Integer,db.ForeignKey("farms.id"),nullable=False,index=True)

    # Soil parameters
    nitrogen=db.Column(db.Float,nullable=False)
    phosphorus=db.Column(db.Float,nullable=False)
    potassium=db.Column(db.Float,nullable=False)
    ph=db.Column(db.Float,nullable=False)

    # Weather parameters
    temperature=db.Column(db.Float,nullable=False)
    humidity=db.Column(db.Float,nullable=False)
    rainfall=db.Column(db.Float,nullable=False)

    # ML prediction details
    recommended_crop=db.Column(db.String(100),nullable=False)
    confidence=db.Column(db.Float)
    model_version=db.Column(db.String(50))

    created_at=db.Column(db.DateTime,nullable=False,default=lambda:datetime.now(timezone.utc))

    farm=db.relationship("Farm",back_populates="recommendations")

    def to_dict(self):
        return {
            "id":self.id,
            "farm_id":self.farm_id,
            "nitrogen":self.nitrogen,
            "phosphorus":self.phosphorus,
            "potassium":self.potassium,
            "ph":self.ph,
            "temperature":self.temperature,
            "humidity":self.humidity,
            "rainfall":self.rainfall,
            "recommended_crop":self.recommended_crop,
            "confidence":self.confidence,
            "model_version":self.model_version,
            "created_at":self.created_at.isoformat() if self.created_at else None
        }
