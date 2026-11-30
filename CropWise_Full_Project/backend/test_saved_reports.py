
from run import app
from cropwise.extensions import db
from cropwise.models import User,SavedReport
from flask_jwt_extended import create_access_token

def run_tests():
    app.config["TESTING"]=True

    with app.app_context():
        user=User.query.first()

        if not user:
            print("ERROR: No user found. Register a user first.")
            return

        token=create_access_token(identity=str(user.id))
        headers={"Authorization":f"Bearer {token}"}

        client=app.test_client()

        print("\n1. Testing unauthenticated access...")
        response=client.get("/api/reports")
        assert response.status_code==401,response.get_json()
        print("PASS: Authentication required.")

        print("\n2. Testing report creation...")
        payload={
            "title":"Test Crop Recommendation",
            "report_type":"crop_recommendation",
            "report_data":{
                "crop":"Rice",
                "nitrogen":90,
                "phosphorus":42,
                "potassium":43,
                "temperature":25.5,
                "humidity":80,
                "ph":6.5,
                "rainfall":200
            }
        }

        response=client.post(
            "/api/reports",
            json=payload,
            headers=headers
        )

        assert response.status_code==201,response.get_json()
        report_id=response.get_json()["report"]["id"]
        print("PASS: Report created. ID:",report_id)

        print("\n3. Testing report listing...")
        response=client.get("/api/reports",headers=headers)
        assert response.status_code==200,response.get_json()
        assert any(
            item["id"]==report_id
            for item in response.get_json()["reports"]
        )
        print("PASS: Saved report appears in the list.")

        print("\n4. Testing report details...")
        response=client.get(
            f"/api/reports/{report_id}",
            headers=headers
        )
        assert response.status_code==200,response.get_json()
        assert response.get_json()["report"]["report_data"]["crop"]=="Rice"
        print("PASS: Report details retrieved correctly.")

        print("\n5. Testing invalid report type...")
        response=client.post(
            "/api/reports",
            json={
                "title":"Invalid Test",
                "report_type":"invalid_type",
                "report_data":{"example":"test"}
            },
            headers=headers
        )
        assert response.status_code==400,response.get_json()
        print("PASS: Invalid report type rejected.")

        print("\n6. Testing deletion...")
        response=client.delete(
            f"/api/reports/{report_id}",
            headers=headers
        )
        assert response.status_code==200,response.get_json()

        response=client.get(
            f"/api/reports/{report_id}",
            headers=headers
        )
        assert response.status_code==404,response.get_json()
        print("PASS: Report deleted successfully.")

        print("\nALL SAVED REPORT TESTS PASSED.")

if __name__=="__main__":
    run_tests()
