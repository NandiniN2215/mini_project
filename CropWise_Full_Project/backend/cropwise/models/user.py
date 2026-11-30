
from datetime import datetime,timezone
from werkzeug.security import generate_password_hash,check_password_hash
from cropwise.extensions import db

class User(db.Model):
    __tablename__="users"

    id=db.Column(db.Integer,primary_key=True)
    name=db.Column(db.String(100),nullable=False)
    email=db.Column(db.String(150),unique=True,nullable=False,index=True)
    password_hash=db.Column(db.String(255),nullable=False)
    language=db.Column(db.String(10),nullable=False,default="en")
    created_at=db.Column(db.DateTime,nullable=False,default=lambda:datetime.now(timezone.utc))
    farms=db.relationship("Farm",back_populates="user",cascade="all,delete-orphan")
    saved_reports=db.relationship("SavedReport",back_populates="user",cascade="all,delete-orphan")
    
    def set_password(self,password):
        self.password_hash=generate_password_hash(password)

    def check_password(self,password):
        return check_password_hash(self.password_hash,password)

    def to_dict(self):
        return {
            "id":self.id,
            "name":self.name,
            "email":self.email,
            "language":self.language,
            "created_at":self.created_at.isoformat() if self.created_at else None
        }
