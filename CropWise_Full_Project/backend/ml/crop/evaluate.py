
from predict import predict_crop

sample={
    "N":90,
    "P":42,
    "K":43,
    "temperature":25,
    "humidity":80,
    "ph":6.5,
    "rainfall":200
}

result=predict_crop(sample)

print("PREDICTION SUCCESSFUL")
print("Recommended crop:",result["recommended_crop"])
print("Top predictions:")

for item in result["predictions"]:
    print(item["crop"],"-",item["confidence"],"%")
