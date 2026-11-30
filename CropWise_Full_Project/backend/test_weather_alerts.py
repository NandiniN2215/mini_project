
import json
import urllib.request
import urllib.error

token=open("test_token.txt").read().strip()

url="http://127.0.0.1:5000/api/weather/alerts"

data={
    "latitude":16.8302,
    "longitude":75.7100
}

request=urllib.request.Request(
    url,
    data=json.dumps(data).encode("utf-8"),
    headers={
        "Authorization":"Bearer "+token,
        "Content-Type":"application/json"
    },
    method="POST"
)

try:
    response=urllib.request.urlopen(request)
    result=json.loads(response.read())

    print("STATUS:",response.status)
    print(json.dumps(result,indent=2))

except urllib.error.HTTPError as error:
    print("STATUS:",error.code)
    print("RESPONSE:",error.read().decode())

except Exception as error:
    print("ERROR:",error)
