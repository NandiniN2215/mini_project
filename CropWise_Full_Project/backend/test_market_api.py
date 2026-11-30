
from cropwise import create_app

app=create_app()
client=app.test_client()

def test_endpoint(path):
    print("\nTesting:",path)

    response=client.get(path)

    print("HTTP status:",response.status_code)

    data=response.get_json()

    if response.status_code==200:
        print("Response:")
        print(data)

    else:
        print("Error:")
        print(data)

    return response


if __name__=="__main__":
    print("CROPWISE MANDI API TEST")
    print("=======================")

    prices=test_endpoint(
        "/api/market/prices?limit=5"
    )

    commodities=test_endpoint(
        "/api/market/commodities"
    )

    district=test_endpoint(
        "/api/market/prices?district=Koppal&limit=5"
    )

    if (
        prices.status_code==200
        and commodities.status_code==200
        and district.status_code==200
    ):
        print("\nALL MARKET API TESTS PASSED.")
    else:
        print("\nONE OR MORE MARKET API TESTS FAILED.")
