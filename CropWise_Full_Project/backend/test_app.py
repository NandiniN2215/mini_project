import unittest
from app import app

class CropWiseApiTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_health(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["status"], "ok")

    def test_weather(self):
        # This verifies the endpoint contract; network-dependent success is tested manually.
        response = self.client.get("/api/weather?lat=15.85&lon=75.72")
        self.assertIn(response.status_code, (200, 502))
        self.assertIn(response.json["status"], ("ok", "error"))

    def test_recommendations(self):
        response = self.client.post("/api/recommend", json={
            "ph": 6.5, "nitrogen": 70, "phosphorus": 45, "potassium": 40,
            "rainfall": 120, "temperature": 25
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json["recommendations"]), 3)

    def test_recommendation_validation(self):
        response = self.client.post("/api/recommend", json={"ph": 20})
        self.assertEqual(response.status_code, 400)

    def test_soil_and_irrigation_change_recommendation_context(self):
        black = self.client.post("/api/recommend", json={
            "soilType":"Black soil", "irrigationType":"Canal", "acres":2,
            "ph":7.0, "rainfall":120, "temperature":28
        })
        sandy = self.client.post("/api/recommend", json={
            "soilType":"Sandy soil", "irrigationType":"Rain-fed", "acres":5,
            "ph":6.0, "rainfall":60, "temperature":25
        })
        self.assertEqual(black.status_code, 200)
        self.assertEqual(sandy.status_code, 200)
        self.assertNotEqual(
            [x["name"] for x in black.json["recommendations"]],
            [x["name"] for x in sandy.json["recommendations"]]
        )
        self.assertEqual(black.json["recommendations"][0]["farm_acres"], 2.0)
        self.assertEqual(sandy.json["recommendations"][0]["farm_acres"], 5.0)

    def test_acreage_validation(self):
        response = self.client.post("/api/recommend", json={"acres":0})
        self.assertEqual(response.status_code, 400)

    def test_crops(self):
        response = self.client.get("/api/crops")
        self.assertEqual(response.status_code, 200)
        self.assertGreaterEqual(len(response.json["crops"]), 5)

    def test_report_save_and_list(self):
        with app.app_context():
            from app import db, Report
            db.drop_all()
            db.create_all()
        response = self.client.post("/api/reports", json={"title":"Test report","kind":"test","details":"{}"})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(self.client.get("/api/reports").status_code, 200)

if __name__ == "__main__":
    unittest.main()
