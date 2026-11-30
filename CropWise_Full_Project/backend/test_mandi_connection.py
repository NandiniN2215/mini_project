
import os
import json
from urllib.parse import urlencode
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError

from dotenv import load_dotenv

load_dotenv()

API_KEY=os.getenv("DATA_GOV_IN_API_KEY")
RESOURCE_ID=os.getenv("DATA_GOV_IN_RESOURCE_ID")

if not API_KEY:
    raise RuntimeError("DATA_GOV_IN_API_KEY is missing from .env")

if not RESOURCE_ID:
    raise RuntimeError("DATA_GOV_IN_RESOURCE_ID is missing from .env")

BASE_URL=f"https://api.data.gov.in/resource/{RESOURCE_ID}"

params={
    "api-key":API_KEY,
    "format":"json",
    "limit":5,
    "filters[state]":"Karnataka"
}

url=f"{BASE_URL}?{urlencode(params)}"

request=Request(
    url,
    headers={"User-Agent":"CropWise/1.0"}
)

print("Connecting to Data.gov.in...")
print("Resource ID:",RESOURCE_ID)

try:
    with urlopen(request,timeout=30) as response:
        data=json.loads(response.read().decode("utf-8"))

    records=data.get("records",[])

    print("\nAPI CONNECTION SUCCESSFUL")
    print("Total records reported:",data.get("total"))
    print("Records received:",len(records))

    if records:
        print("\nSAMPLE KARNATAKA MARKET RECORDS")
        print("===============================")

        for record in records:
            print(json.dumps(record,indent=2))

    else:
        print("\nNo Karnataka records returned.")
        print("Check the resource, filters and dataset availability.")

except HTTPError as error:
    print("HTTP error:",error.code)
    print(error.read().decode("utf-8",errors="replace"))

except URLError as error:
    print("Connection error:",error.reason)

except Exception as error:
    print("Unexpected error:",str(error))
