
import os
import time
from urllib.parse import urlencode
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
import json

from dotenv import load_dotenv

load_dotenv()

API_KEY=os.getenv("DATA_GOV_IN_API_KEY")
RESOURCE_ID=os.getenv("DATA_GOV_IN_RESOURCE_ID")

BASE_URL="https://api.data.gov.in/resource"
CACHE_SECONDS=600

_cache={}


class MarketDataError(Exception):
    pass


def get_market_prices(
    commodity=None,
    district=None,
    market=None,
    limit=100,
    offset=0
):
    if not API_KEY or not RESOURCE_ID:
        raise MarketDataError("Market API credentials are not configured")

    limit=max(1,min(int(limit),1000))
    offset=max(0,int(offset))

    filters={
        "state":"Karnataka"
    }

    if commodity:
        filters["commodity"]=commodity.strip()

    if district:
        filters["district"]=district.strip()

    if market:
        filters["market"]=market.strip()

    cache_key=(
        tuple(sorted(filters.items())),
        limit,
        offset
    )

    now=time.time()
    cached=_cache.get(cache_key)

    if cached and now-cached["time"]<CACHE_SECONDS:
        return cached["data"]

    params={
        "api-key":API_KEY,
        "format":"json",
        "limit":limit,
        "offset":offset
    }

    for field,value in filters.items():
        params[f"filters[{field}]"]=value

    url=(
        f"{BASE_URL}/{RESOURCE_ID}?"
        f"{urlencode(params)}"
    )

    request=Request(
        url,
        headers={"User-Agent":"CropWise/1.0"}
    )

    try:
        with urlopen(request,timeout=30) as response:
            data=json.loads(
                response.read().decode("utf-8")
            )

    except HTTPError as error:
        details=error.read().decode(
            "utf-8",
            errors="replace"
        )
        raise MarketDataError(
            f"Government market API returned HTTP {error.code}: {details}"
        )

    except (URLError,TimeoutError) as error:
        raise MarketDataError(
            f"Could not connect to government market API: {error}"
        )

    except (json.JSONDecodeError,UnicodeDecodeError):
        raise MarketDataError(
            "Government market API returned invalid data"
        )

    records=data.get("records",[])

    result={
        "state":"Karnataka",
        "total_records":int(data.get("total",len(records))),
        "returned_records":len(records),
        "limit":limit,
        "offset":offset,
        "price_unit":"INR per quintal",
        "filters":filters,
        "prices":records
    }

    _cache[cache_key]={
        "time":now,
        "data":result
    }

    return result


def get_market_commodities():
    result=get_market_prices(limit=1000)

    commodities=sorted({
        record.get("commodity","").strip()
        for record in result["prices"]
        if record.get("commodity")
    })

    return commodities
