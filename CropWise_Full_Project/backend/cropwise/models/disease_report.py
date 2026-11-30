
from datetime import datetime,timezone
from cropwise.extensions import db

class DiseaseReport(db.Model):
    __tablename__="disease_reports"

    id=db.Column(db.Integer,primary_key=True)
    farm_id=db.Column(db.Integer,db.ForeignKey("farms.id"),nullable=False,index=True)

    image_path=db.Column(db.String(255),nullable=False)
    crop_name=db.Column(db.String(100))
    predicted_disease=db.Column(db.String(150),nullable=False)
    confidence=db.Column(db.Float)
    severity=db.Column(db.String(50))
    treatment_advice=db.Column(db.Text)

    model_version=db.Column(db.String(50))

    created_at=db.Column(db.DateTime,nullable=False,default=lambda:datetime.now(timezone.utc))

    farm=db.relationship("Farm",back_populates="disease_reports")

    def to_dict(self):
        return {
            "id":self.id,
            "farm_id":self.farm_id,
            "image_path":self.image_path,
            "crop_name":self.crop_name,
            "predicted_disease":self.predicted_disease,
            "confidence":self.confidence,
            "severity":self.severity,
            "treatment_advice":self.treatment_advice,
            "model_version":self.model_version,
            "created_at":self.created_at.isoformat() if self.created_at else None
        }
