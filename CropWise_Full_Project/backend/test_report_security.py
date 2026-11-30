
import uuid

from run import app
from cropwise.extensions import db
from cropwise.models import User,SavedReport
from flask_jwt_extended import create_access_token


def run_tests():
    app.config["TESTING"]=True

    client=app.test_client()

    report_id=None
    second_user_id=None

    with app.app_context():
        try:
            print("\n1. Preparing two users...")

            user_a=User.query.first()

            if not user_a:
                raise RuntimeError("Register your first user before testing.")

            user_b=User(
                name="Temporary Security Tester",
                email=f"security_test_{uuid.uuid4().hex}@example.com"
            )
            user_b.set_password("TemporaryTestPassword123!")

            db.session.add(user_b)
            db.session.commit()

            second_user_id=user_b.id

            token_a=create_access_token(identity=str(user_a.id))
            token_b=create_access_token(identity=str(user_b.id))

            headers_a={"Authorization":f"Bearer {token_a}"}
            headers_b={"Authorization":f"Bearer {token_b}"}

            print("PASS: Two test users prepared.")

            print("\n2. User A creates a private report...")

            response=client.post(
                "/api/reports",
                json={
                    "title":"Private Security Test Report",
                    "report_type":"crop_recommendation",
                    "report_data":{
                        "recommended_crop":"Rice",
                        "nitrogen":90,
                        "phosphorus":42,
                        "potassium":43,
                        "ph":6.5,
                        "temperature":25,
                        "humidity":80,
                        "rainfall":200
                    }
                },
                headers=headers_a
            )

            assert response.status_code==201,response.get_json()

            report_id=response.get_json()["report"]["id"]

            print("PASS: User A created report.")

            print("\n3. User B tries to view User A's report...")

            response=client.get(
                f"/api/reports/{report_id}",
                headers=headers_b
            )

            assert response.status_code==404,response.get_json()

            print("PASS: User B cannot view User A's report.")

            print("\n4. User B tries to delete User A's report...")

            response=client.delete(
                f"/api/reports/{report_id}",
                headers=headers_b
            )

            assert response.status_code==404,response.get_json()

            print("PASS: User B cannot delete User A's report.")

            print("\n5. Verify User A still owns the report...")

            response=client.get(
                f"/api/reports/{report_id}",
                headers=headers_a
            )

            assert response.status_code==200,response.get_json()

            print("PASS: User A can still access the report.")

            print("\n6. Test unauthenticated access...")

            response=client.get(f"/api/reports/{report_id}")

            assert response.status_code==401,response.get_json()

            response=client.delete(f"/api/reports/{report_id}")

            assert response.status_code==401,response.get_json()

            print("PASS: Unauthenticated access and deletion rejected.")

            print("\nALL REPORT SECURITY TESTS PASSED.")

        finally:
            if report_id is not None:
                report=SavedReport.query.filter_by(id=report_id).first()

                if report:
                    db.session.delete(report)

            if second_user_id is not None:
                user=db.session.get(User,second_user_id)
                if user:
                    db.session.delete(user)

            db.session.commit()
            print("\nTemporary test data cleaned up.")


if __name__=="__main__":
    run_tests()
