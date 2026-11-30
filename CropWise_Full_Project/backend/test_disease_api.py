
import mimetypes
from pathlib import Path

from cropwise import create_app
from cropwise.extensions import db
from cropwise.models import Farm
from flask_jwt_extended import create_access_token

app=create_app()

with app.app_context():
    farms=Farm.query.order_by(Farm.id).all()

    if not farms:
        print("No farms found. Create a farm before testing.")
        raise SystemExit(1)

    print("\nAVAILABLE FARMS")
    print("================")

    for farm in farms:
        print(
            f"Farm ID: {farm.id} | "
            f"Name: {farm.farm_name} | "
            f"Owner ID: {farm.user_id}"
        )

    try:
        farm_id=int(input("\nEnter the farm ID to test: "))
    except ValueError:
        print("Invalid farm ID.")
        raise SystemExit(1)

    farm=db.session.get(Farm,farm_id)

    if not farm:
        print("Farm not found.")
        raise SystemExit(1)

    token=create_access_token(identity=str(farm.user_id))

    image_input=input(
        "\nEnter the full path of a leaf image: "
    ).strip().strip('"')

    image_path=Path(image_input)

    if not image_path.is_file():
        print("Image file not found.")
        raise SystemExit(1)

    content_type=mimetypes.guess_type(image_path.name)[0]

    if not content_type:
        content_type="application/octet-stream"

    print("\nTesting disease prediction API...")

    client=app.test_client()

    with image_path.open("rb") as image:
        response=client.post(
            "/api/disease/predict",
            headers={
                "Authorization":f"Bearer {token}"
            },
            data={
                "farm_id":str(farm_id),
                "image":(
                    image,
                    image_path.name,
                    content_type
                )
            },
            content_type="multipart/form-data"
        )

    print("\nPREDICTION API RESPONSE")
    print("=======================")
    print("HTTP status:",response.status_code)
    print(response.get_json())

    if response.status_code!=201:
        print("\nPrediction API test failed.")
        raise SystemExit(1)

    result=response.get_json()
    report_id=result["report"]["id"]

    print("\nTesting disease history API...")

    history_response=client.get(
        "/api/disease/history",
        headers={"Authorization":f"Bearer {token}"}
    )

    print("History status:",history_response.status_code)
    print(history_response.get_json())

    print("\nTesting individual report API...")

    detail_response=client.get(
        f"/api/disease/history/{report_id}",
        headers={"Authorization":f"Bearer {token}"}
    )

    print("Report details status:",detail_response.status_code)
    print(detail_response.get_json())

    if history_response.status_code!=200:
        raise SystemExit("History API test failed.")

    if detail_response.status_code!=200:
        raise SystemExit("Report details API test failed.")

    print("\nALL DISEASE API TESTS PASSED.")
