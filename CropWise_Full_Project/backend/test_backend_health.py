
from run import app
from cropwise.extensions import db
from sqlalchemy import text

def run_tests():
    app.config["TESTING"]=True
    client=app.test_client()

    print("\n1. Testing API health...")
    response=client.get("/api/health")
    assert response.status_code==200,response.get_json()
    print("PASS:",response.get_json())

    print("\n2. Testing database health...")
    response=client.get("/api/db-health")
    assert response.status_code==200,response.get_json()
    print("PASS:",response.get_json())

    print("\n3. Testing registered API routes...")
    required_routes=[
        "/api/auth/register",
        "/api/auth/login",
        "/api/farms/",
        "/api/soil-tests/",
        "/api/crops/recommend",
        "/api/crops/history",
        "/api/weather/current",
        "/api/weather/forecast",
        "/api/weather/alerts",
        "/api/disease/predict",
        "/api/disease/history",
        "/api/market/prices",
        "/api/market/commodities",
        "/api/reports"
    ]

    registered={
        rule.rule
        for rule in app.url_map.iter_rules()
    }

    missing=[route for route in required_routes if route not in registered]

    assert not missing,f"Missing routes: {missing}"
    print("PASS: All required API routes are registered.")

    print("\n4. Testing database tables...")
    with app.app_context():
        expected_tables={
            "users",
            "farms",
            "soil_tests",
            "recommendations",
            "disease_reports",
            "saved_reports"
        }

        existing_tables=set(db.inspect(db.engine).get_table_names())
        missing_tables=expected_tables-existing_tables

        assert not missing_tables,f"Missing tables: {missing_tables}"

        db.session.execute(text("SELECT 1"))
        print("PASS: Required database tables exist.")

    print("\nALL BACKEND HEALTH TESTS PASSED.")

if __name__=="__main__":
    run_tests()
