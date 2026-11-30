
def generate_weather_alerts(forecast):
    alerts=[]

    for day in forecast:
        date=day["date"]
        maximum=day.get("temperature_max")
        minimum=day.get("temperature_min")
        rainfall=day.get("rainfall")
        rain_probability=day.get("rain_probability")
        wind=day.get("max_wind_speed")

        if maximum is not None and maximum>=35:
            alerts.append({
                "date":date,
                "type":"high_temperature",
                "severity":"warning",
                "message":"High temperature expected. Monitor crop water requirements."
            })

        if minimum is not None and minimum<=10:
            alerts.append({
                "date":date,
                "type":"low_temperature",
                "severity":"warning",
                "message":"Low temperature expected. Monitor temperature-sensitive crops."
            })

        if rain_probability is not None and rain_probability>=70:
            alerts.append({
                "date":date,
                "type":"rain_expected",
                "severity":"info",
                "message":"High probability of rain. Review irrigation plans."
            })

        if rainfall is not None and rainfall>=20:
            alerts.append({
                "date":date,
                "type":"heavy_rainfall",
                "severity":"warning",
                "message":"Heavy rainfall expected. Check field drainage."
            })

        if wind is not None and wind>=30:
            alerts.append({
                "date":date,
                "type":"strong_wind",
                "severity":"warning",
                "message":"Strong winds expected. Check support for vulnerable crops."
            })

    return {
        "alert_count":len(alerts),
        "alerts":alerts
    }
