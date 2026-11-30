
from flask import Blueprint,request,jsonify,current_app

from cropwise.services.market_service import (
    get_market_prices,
    get_market_commodities,
    MarketDataError
)

market_bp=Blueprint(
    "market",
    __name__,
    url_prefix="/api/market"
)


@market_bp.get("/prices")
def market_prices():
    commodity=request.args.get("commodity")
    district=request.args.get("district")
    market=request.args.get("market")

    try:
        limit=int(request.args.get("limit",100))
        offset=int(request.args.get("offset",0))

        if limit<1 or limit>1000:
            return jsonify({
                "error":"Limit must be between 1 and 1000"
            }),400

        if offset<0:
            return jsonify({
                "error":"Offset cannot be negative"
            }),400

    except ValueError:
        return jsonify({
            "error":"Limit and offset must be integers"
        }),400

    try:
        result=get_market_prices(
            commodity=commodity,
            district=district,
            market=market,
            limit=limit,
            offset=offset
        )

        return jsonify(result),200

    except MarketDataError as error:
        current_app.logger.exception("Market data request failed")
        return jsonify({
            "error":"Market data is currently unavailable",
            "details":str(error)
        }),502

    except Exception:
       current_app.logger.exception("Unexpected market route error")
    return jsonify({
            "error":"Could not retrieve market prices"
        }),500


@market_bp.get("/commodities")
def market_commodities():
    try:
        commodities=get_market_commodities()

        return jsonify({
            "state":"Karnataka",
            "count":len(commodities),
            "commodities":commodities
        }),200

    except MarketDataError as error:
        current_app.logger.exception("Commodity request failed")
        return jsonify({
            "error":"Could not retrieve commodities",
            "details":str(error)
        }),502

    except Exception:
        current_app.logger.exception("Unexpected commodity route error")
        return jsonify({
            "error":"Could not retrieve commodities"
        }),500
