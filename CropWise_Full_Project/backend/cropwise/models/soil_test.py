
from datetime import datetime,timezone
from cropwise.extensions import db

class SoilTest(db.Model):
    __tablename__="soil_tests"

    id=db.Column(db.Integer,primary_key=True)
    farm_id=db.Column(db.Integer,db.ForeignKey("farms.id"),nullable=False,index=True)

    nitrogen=db.Column(db.Float,nullable=False)
    phosphorus=db.Column(db.Float,nullable=False)
    potassium=db.Column(db.Float,nullable=False)
    ph=db.Column(db.Float,nullable=False)

    organic_carbon=db.Column(db.Float)
    electrical_conductivity=db.Column(db.Float)

    test_date=db.Column(db.Date,nullable=False)
    laboratory_name=db.Column(db.String(150))
    report_file=db.Column(db.String(255))

    created_at=db.Column(db.DateTime,nullable=False,default=lambda:datetime.now(timezone.utc))

    farm=db.relationship("Farm",back_populates="soil_tests")

    def to_dict(self):
        return {
            "id":self.id,
            "farm_id":self.farm_id,
            "nitrogen":self.nitrogen,
            "phosphorus":self.phosphorus,
            "potassium":self.potassium,
            "ph":self.ph,
            "organic_carbon":self.organic_carbon,
            "electrical_conductivity":self.electrical_conductivity,
            "test_date":self.test_date.isoformat() if self.test_date else None,
            "laboratory_name":self.laboratory_name,
            "report_file":self.report_file,
            "created_at":self.created_at.isoformat() if self.created_at else None
        }
