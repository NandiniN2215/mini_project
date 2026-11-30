
from run import app
from cropwise.models import User
from flask_jwt_extended import create_access_token

def run_tests():
    app.config["TESTING"]=True
    client=app.test_client()
    created_ids=[]

    test_reports=[
        {
            "title":"Rice Crop Recommendation",
            "report_type":"crop_recommendation",
            "report_data":{
                "recommended_crop":"Rice",
                "nitrogen":90,
                "phosphorus":42,
                "potassium":43,
                "ph":6.5,
                "temperature":25.5,
                "humidity":80,
                "rainfall":200,
                "confidence":0.95,
                "model_version":"crop-v1"
            },
            "expected_heading":"Crop Recommendation Report"
        },
        {
            "title":"Tomato Disease Screening",
            "report_type":"disease_detection",
            "report_data":{
                "predicted_disease":"Leaf Curl Virus",
                "crop_name":"Tomato",
                "confidence":0.85,
                "severity":"Unassessed",
                "treatment_advice":"Consult an agricultural expert.",
                "model_version":"disease-v1"
            },
            "expected_heading":"Crop Disease Screening Report"
        },
        {
            "title":"Farm Soil Test",
            "report_type":"soil_test",
            "report_data":{
                "nitrogen":90,
                "phosphorus":42,
                "potassium":43,
                "ph":6.5,
                "organic_carbon":0.8,
                "electrical_conductivity":0.4,
                "laboratory_name":"Government Soil Testing Lab",
                "test_date":"2026-11-22"
            },
            "expected_heading":"Soil Test Report"
        },
        {
            "title":"Farm Weather Report",
            "report_type":"weather",
            "report_data":{
                "weather":{
                    "temperature":28,
                    "humidity":75,
                    "rainfall":12
                }
            },
            "expected_heading":"Weather Report"
        }
    ]

    with app.app_context():
        users=User.query.order_by(User.id).limit(2).all()

        if not users:
            print("ERROR: Register a user before running this test.")
            return

        token=create_access_token(identity=str(users[0].id))
        headers={"Authorization":f"Bearer {token}"}

        other_headers=None
        if len(users)>1:
            other_token=create_access_token(identity=str(users[1].id))
            other_headers={"Authorization":f"Bearer {other_token}"}

        try:
            print("\n1. Testing all four report types...")

            for item in test_reports:
                response=client.post(
                    "/api/reports",
                    json={
                        "title":item["title"],
                        "report_type":item["report_type"],
                        "report_data":item["report_data"]
                    },
                    headers=headers
                )

                assert response.status_code==201,response.get_json()

                saved=response.get_json()["report"]
                report_id=saved["id"]
                created_ids.append(report_id)

                formatted=saved["formatted_report"]

                assert formatted["heading"]==item["expected_heading"]
                assert formatted["summary"]
                assert formatted["sections"]

                print("PASS:",item["report_type"],"saved and formatted. ID:",report_id)

            print("\n2. Testing saved report listing...")

            response=client.get("/api/reports",headers=headers)
            assert response.status_code==200,response.get_json()

            listed_ids=[
                item["id"]
                for item in response.get_json()["reports"]
            ]

            for report_id in created_ids:
                assert report_id in listed_ids

            print("PASS: All four reports appear in the list.")

            print("\n3. Testing individual report retrieval...")

            for report_id,item in zip(created_ids,test_reports):
                response=client.get(
                    f"/api/reports/{report_id}",
                    headers=headers
                )

                assert response.status_code==200,response.get_json()

                formatted=response.get_json()["report"]["formatted_report"]
                assert formatted["heading"]==item["expected_heading"]

            print("PASS: All four report details retrieved.")

            if other_headers:
                print("\n4. Testing report ownership...")

                response=client.get(
                    f"/api/reports/{created_ids[0]}",
                    headers=other_headers
                )

                assert response.status_code==404,response.get_json()
                print("PASS: Another user cannot access the report.")
            else:
                print("\n4. Ownership test skipped: only one user exists.")

            print("\n5. Testing report deletion...")

            for report_id in created_ids:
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

            created_ids.clear()
            print("PASS: All test reports deleted.")

            print("\nALL SAVED REPORT INTEGRATION TESTS PASSED.")

        finally:
            if created_ids:
                from cropwise.models import SavedReport
                for report_id in created_ids:
                    report=SavedReport.query.filter_by(
                        id=report_id,
                        user_id=users[0].id
                    ).first()

                    if report:
                        from cropwise.extensions import db
                        db.session.delete(report)

                db.session.commit()

if __name__=="__main__":
    run_tests()
