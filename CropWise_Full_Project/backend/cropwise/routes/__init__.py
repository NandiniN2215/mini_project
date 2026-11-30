
from cropwise.routes.auth import auth_bp
from cropwise.routes.farms import farms_bp
from cropwise.routes.soil_tests import soil_bp
from cropwise.routes.crops import crops_bp
from cropwise.routes.weather import weather_bp
from cropwise.routes.disease import disease_bp
from cropwise.routes.market import market_bp
from cropwise.routes.reports import reports_bp

__all__=[
    "auth_bp",
    "farms_bp",
    "soil_bp",
    "crops_bp",
    "weather_bp",
    "disease_bp",
    "market_bp",
    "reports_bp"
]
