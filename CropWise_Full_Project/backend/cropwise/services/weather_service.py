
import requests

OPEN_METEO_URL="https://api.open-meteo.com/v1/forecast"

def get_current_weather(latitude,longitude):
    try:
        latitude=float(latitude)
        longitude=float(longitude)

        if not -90<=latitude<=90:
            raise ValueError("Invalid latitude")
        if not -180<=longitude<=180:
            raise ValueError("Invalid longitude")

        params={
            "latitude":latitude,
            "longitude":longitude,
            "current":"temperature_2m,relative_humidity_2m,precipitation,rain,wind_speed_10m,weather_code",
            "daily":"precipitation_sum",
            "timezone":"auto",
            "forecast_days":1
        }

        response=requests.get(
            OPEN_METEO_URL,
            params=params,
            timeout=15
        )
        response.raise_for_status()
        data=response.json()

        current=data.get("current",{})
        daily=data.get("daily",{})

        return {
            "temperature":current.get("temperature_2m"),
            "humidity":current.get("relative_humidity_2m"),
            "precipitation":current.get("precipitation"),
            "rain":current.get("rain"),
            "wind_speed":current.get("wind_speed_10m"),
            "weather_code":current.get("weather_code"),
            "daily_rainfall":daily.get("precipitation_sum",[None])[0],
            "time":current.get("time"),
            "timezone":data.get("timezone")
        }

    except requests.RequestException as error:
        raise RuntimeError("Unable to fetch live weather") from error


def get_weather_forecast(latitude,longitude):
    try:
        latitude=float(latitude)
        longitude=float(longitude)

        if not -90<=latitude<=90:
            raise ValueError("Invalid latitude")
        if not -180<=longitude<=180:
            raise ValueError("Invalid longitude")

        params={
            "latitude":latitude,
            "longitude":longitude,
            "daily":"temperature_2m_max,temperature_2m_min,precipitation_sum,rain_sum,precipitation_probability_max,wind_speed_10m_max",
            "timezone":"auto",
            "forecast_days":7
        }

        response=requests.get(
            OPEN_METEO_URL,
            params=params,
            timeout=15
        )

        response.raise_for_status()
        data=response.json()

        daily=data.get("daily",{})

        forecast=[]

        for i,date in enumerate(daily.get("time",[])):
            forecast.append({
                "date":date,
                "temperature_max":daily["temperature_2m_max"][i],
                "temperature_min":daily["temperature_2m_min"][i],
                "rainfall":daily["precipitation_sum"][i],
                "rain":daily["rain_sum"][i],
                "rain_probability":daily["precipitation_probability_max"][i],
                "max_wind_speed":daily["wind_speed_10m_max"][i]
            })

        return {
            "timezone":data.get("timezone"),
            "forecast_days":len(forecast),
            "forecast":forecast
        }

    except requests.RequestException as error:
        raise RuntimeError("Unable to fetch weather forecast") from error
