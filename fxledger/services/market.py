"""Market and FX service with explicit offline fixture mode."""
import json
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from decimal import Decimal

from fxledger.api.client import ApiClient
from fxledger.api.providers import CoinGeckoProvider, FrankfurterProvider
from fxledger.exceptions import ProviderError
from fxledger.models.money import decimal_value


@dataclass(frozen=True)
class PriceSnapshot:
    symbol: str
    price: Decimal
    currency: str
    source: str
    retrieved_at: str


class MarketService:
    def __init__(self, offline=False, fixture_dir=None, client=None):
        self.offline = offline
        self.fixture_dir = Path(fixture_dir or os.getenv("FXLEDGER_FIXTURES", "data/fixtures"))
        client = client or ApiClient()
        self.fx_provider = FrankfurterProvider(client)
        self.asset_provider = CoinGeckoProvider(client)

    def _fixture(self, filename):
        path = self.fixture_dir / filename
        try:
            with path.open(encoding="utf-8") as handle:
                payload = json.load(handle)
        except (OSError, json.JSONDecodeError) as exc:
            raise ProviderError(f"cannot load offline fixture {path}: {exc}") from exc
        if not isinstance(payload, dict):
            raise ProviderError(f"offline fixture {filename} must contain an object")
        return payload

    @staticmethod
    def _timestamp():
        return datetime.now(timezone.utc).isoformat(timespec="seconds")

    def get_rate(self, base, quote):
        base, quote = base.upper(), quote.upper()
        if base == quote:
            return Decimal("1")
        if self.offline:
            payload = self._fixture("exchange_rates.json")
            try:
                rate = decimal_value(payload[base][quote], "fixture exchange rate")
            except (KeyError, TypeError) as exc:
                raise ProviderError(f"no offline FX fixture for {base}/{quote}") from exc
            if rate <= 0:
                raise ProviderError("fixture exchange rate must be positive")
            return rate
        return self.fx_provider.get_rate(base, quote)

    def convert(self, amount, base, quote):
        amount = decimal_value(amount, "amount")
        if amount < 0:
            raise ValueError("amount cannot be negative")
        return amount * self.get_rate(base, quote)

    def get_price(self, symbol, quote="USD"):
        symbol = symbol.strip().lower()
        quote = quote.upper()
        if self.offline:
            payload = self._fixture("prices.json")
            try:
                price = decimal_value(payload[symbol][quote], "fixture price")
            except (KeyError, TypeError) as exc:
                raise ProviderError(f"no offline price fixture for {symbol}/{quote}") from exc
            source = "offline-fixture"
        else:
            price = self.asset_provider.get_price(symbol, quote.lower())
            source = "coingecko"
        if price <= 0:
            raise ProviderError("market price must be positive")
        return PriceSnapshot(symbol, price, quote, source, self._timestamp())
