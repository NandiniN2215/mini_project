
from datetime import datetime,timezone
from cropwise.extensions import db

class SavedReport(db.Model):
    __tablename__="saved_reports"

    id=db.Column(db.Integer,primary_key=True)
    user_id=db.Column(db.Integer,db.ForeignKey("users.id"),nullable=False,index=True)

    title=db.Column(db.String(150),nullable=False)
    report_type=db.Column(db.String(50),nullable=False)
    report_data=db.Column(db.JSON,nullable=False)

    created_at=db.Column(db.DateTime,nullable=False,default=lambda:datetime.now(timezone.utc))

    user=db.relationship("User",back_populates="saved_reports")

    def to_dict(self):
        return {
            "id":self.id,
            "user_id":self.user_id,
            "title":self.title,
            "report_type":self.report_type,
            "report_data":self.report_data,
            "created_at":self.created_at.isoformat() if self.created_at else None
        }
