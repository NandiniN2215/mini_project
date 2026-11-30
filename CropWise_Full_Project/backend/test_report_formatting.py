
from cropwise.services.report_service import format_report

test_cases=[
    {
        "type":"crop_recommendation",
        "data":{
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
        }
    },
    {
        "type":"disease_detection",
        "data":{
            "predicted_disease":"Leaf Curl Virus",
            "crop_name":"Tomato",
            "confidence":0.85,
            "severity":"Unassessed",
            "treatment_advice":"Consult an agricultural expert.",
            "model_version":"disease-v1"
        }
    },
    {
        "type":"soil_test",
        "data":{
            "nitrogen":90,
            "phosphorus":42,
            "potassium":43,
            "ph":6.5,
            "organic_carbon":0.8,
            "electrical_conductivity":0.4,
            "laboratory_name":"Government Soil Testing Lab",
            "test_date":"2026-11-22"
        }
    },
    {
        "type":"weather",
        "data":{
            "weather":{
                "temperature":28,
                "humidity":75,
                "rainfall":12
            }
        }
    }
]

for test in test_cases:
    report=format_report(test["type"],test["data"])

    assert report["heading"]
    assert report["summary"]
    assert report["sections"]
    assert report["generated_at"]

    print("\nPASS:",test["type"])
    print("Heading:",report["heading"])
    print("Summary:",report["summary"])
    print("Sections:",len(report["sections"]))

print("\nALL FOUR REPORT FORMATS PASSED.")
