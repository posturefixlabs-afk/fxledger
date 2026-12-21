"""Provider adapters for Frankfurter FX and CoinGecko asset prices."""
from decimal import Decimal

from fxledger.exceptions import ProviderError
from fxledger.models.money import decimal_value


class FrankfurterProvider:
    BASE_URL = "https://api.frankfurter.dev/v2/rate"

    def __init__(self, client):
        self.client = client

    def get_rate(self, base, quote):
        base, quote = base.upper(), quote.upper()
        if base == quote:
            return Decimal("1")

        url = f"{self.BASE_URL}/{base}/{quote}"
        payload = self.client.get_json(url)

        returned_base = payload.get("base")
        returned_quote = payload.get("quote")
        if returned_base != base or returned_quote != quote:
            raise ProviderError(
                "provider returned an unexpected currency pair"
            )

        if "rate" not in payload:
            raise ProviderError(
                f"Frankfurter response has no {base}/{quote} rate"
            )

        rate = decimal_value(payload["rate"], "exchange rate")
        if rate <= 0:
            raise ProviderError("exchange rate must be positive")
        return rate


class CoinGeckoProvider:
    BASE_URL = "https://api.coingecko.com/api/v3/simple/price"

    def __init__(self, client):
        self.client = client

    def get_price(self, asset_id, quote="usd"):
        asset_id = asset_id.strip().lower()
        quote = quote.strip().lower()
        if not asset_id or not quote:
            raise ValueError("asset ID and quote currency are required")
        payload = self.client.get_json(
            self.BASE_URL,
            {"ids": asset_id, "vs_currencies": quote},
        )
        asset = payload.get(asset_id)
        if not isinstance(asset, dict) or quote not in asset:
            raise ProviderError(f"CoinGecko has no {asset_id}/{quote} price")
        price = decimal_value(asset[quote], "market price")
        if price <= 0:
            raise ProviderError("market price must be positive")
        return price
