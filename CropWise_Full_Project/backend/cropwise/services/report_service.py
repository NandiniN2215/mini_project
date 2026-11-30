
from datetime import datetime,timezone

def format_report(report_type,report_data):
    if not isinstance(report_data,dict):
        raise ValueError("Report data must be a dictionary")

    if report_type=="crop_recommendation":
        crop=report_data.get("recommended_crop")or report_data.get("crop")
        if not crop:
            raise ValueError("Recommended crop is missing")

        return {
            "heading":"Crop Recommendation Report",
            "summary":f"Recommended crop: {crop}",
            "sections":[
                {
                    "title":"Soil Parameters",
                    "items":[
                        {"label":"Nitrogen","value":report_data.get("nitrogen",report_data.get("N"))},
                        {"label":"Phosphorus","value":report_data.get("phosphorus",report_data.get("P"))},
                        {"label":"Potassium","value":report_data.get("potassium",report_data.get("K"))},
                        {"label":"Soil pH","value":report_data.get("ph", "Not available")}
                    ]
                },
                {
                    "title":"Weather Parameters",
                    "items":[
                        {"label":"Temperature","value":report_data.get("temperature")},
                        {"label":"Humidity","value":report_data.get("humidity")},
                        {"label":"Rainfall","value":report_data.get("rainfall")}
                    ]
                },
                {
                    "title":"Prediction Details",
                    "items":[
                        {"label":"Confidence","value":report_data.get("confidence")},
                        {"label":"Model Version","value":report_data.get("model_version")}
                    ]
                }
            ],
            "generated_at":datetime.now(timezone.utc).isoformat()
        }

    if report_type=="disease_detection":
        condition=report_data.get("predicted_disease")
        if not condition:
            raise ValueError("Disease prediction is missing")

        uncertain="uncertain" in condition.lower()

        return {
            "heading":"Crop Disease Screening Report",
            "summary":condition,
            "sections":[
                {
                    "title":"Screening Details",
                    "items":[
                        {"label":"Crop","value":report_data.get("crop_name")},
                        {"label":"Confidence","value":report_data.get("confidence")},
                        {"label":"Severity","value":report_data.get("severity")},
                        {"label":"Model Version","value":report_data.get("model_version")}
                    ]
                },
                {
                    "title":"Treatment Information",
                    "items":[
                        {"label":"Advice","value":report_data.get("treatment_advice")}
                    ]
                }
            ],
            "warning":(
                "The AI result is inconclusive. Do not treat this as a confirmed diagnosis."
                if uncertain else
                "AI screening is not a confirmed diagnosis. Consult an agricultural expert before treatment."
            ),
            "generated_at":datetime.now(timezone.utc).isoformat()
        }

    if report_type=="soil_test":
        return {
            "heading":"Soil Test Report",
            "summary":"Recorded soil laboratory measurements",
            "sections":[
                {
                    "title":"Nutrient Measurements",
                    "items":[
                        {"label":"Nitrogen","value":report_data.get("nitrogen")},
                        {"label":"Phosphorus","value":report_data.get("phosphorus")},
                        {"label":"Potassium","value":report_data.get("potassium")},
                        {"label":"Soil pH","value":report_data.get("ph")}
                    ]
                },
                {
                    "title":"Additional Measurements",
                    "items":[
                        {"label":"Organic Carbon","value":report_data.get("organic_carbon")},
                        {"label":"Electrical Conductivity","value":report_data.get("electrical_conductivity")},
                        {"label":"Laboratory","value":report_data.get("laboratory_name")},
                        {"label":"Test Date","value":report_data.get("test_date")}
                    ]
                }
            ],
            "generated_at":datetime.now(timezone.utc).isoformat()
        }

    if report_type=="weather":
        weather=report_data.get("weather",report_data)
        if not isinstance(weather,dict):
            raise ValueError("Weather data must be an object")

        return {
            "heading":"Weather Report",
            "summary":"Weather observations and forecast information",
            "sections":[
                {
                    "title":"Weather Information",
                    "items":[
                        {"label":key.replace("_"," ").title(),"value":value}
                        for key,value in weather.items()
                        if not isinstance(value,(dict,list))
                    ]
                }
            ],
            "generated_at":datetime.now(timezone.utc).isoformat()
        }

    raise ValueError("Unsupported report type")
