
from datetime import datetime,timezone
from cropwise.extensions import db

class Farm(db.Model):
    __tablename__="farms"

    id=db.Column(db.Integer,primary_key=True)
    user_id=db.Column(db.Integer,db.ForeignKey("users.id"),nullable=False,index=True)

    farm_name=db.Column(db.String(100),nullable=False)
    location=db.Column(db.String(255),nullable=False)
    state=db.Column(db.String(100),default="Karnataka")
    district=db.Column(db.String(100))

    latitude=db.Column(db.Float)
    longitude=db.Column(db.Float)

    acres=db.Column(db.Float,nullable=False)
    soil_type=db.Column(db.String(100))
    irrigation_type=db.Column(db.String(100))

    created_at=db.Column(db.DateTime,nullable=False,default=lambda:datetime.now(timezone.utc))

    user=db.relationship("User",back_populates="farms")
    soil_tests=db.relationship("SoilTest",back_populates="farm",cascade="all,delete-orphan")
    recommendations=db.relationship("Recommendation",back_populates="farm",cascade="all,delete-orphan")
    disease_reports=db.relationship("DiseaseReport",back_populates="farm",cascade="all,delete-orphan")
    
    def to_dict(self):
        return {
            "id":self.id,
            "user_id":self.user_id,
            "farm_name":self.farm_name,
            "location":self.location,
            "state":self.state,
            "district":self.district,
            "latitude":self.latitude,
            "longitude":self.longitude,
            "acres":self.acres,
            "soil_type":self.soil_type,
            "irrigation_type":self.irrigation_type,
            "created_at":self.created_at.isoformat() if self.created_at else None
        }
