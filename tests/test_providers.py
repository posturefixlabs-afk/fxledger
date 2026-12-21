import pytest
from decimal import Decimal

from fxledger.api.providers import CoinGeckoProvider, FrankfurterProvider
from fxledger.exceptions import ProviderError


class FakeClient:
    def __init__(self, payload):
        self.payload = payload
        self.url = None
        self.params = None

    def get_json(self, url, params=None):
        self.url = url
        self.params = params
        return self.payload


def test_frankfurter_rate_uses_v2_pair_endpoint():
    client = FakeClient({
        "date": "2026-12-21",
        "base": "USD",
        "quote": "KES",
        "rate": 129.5,
    })
    provider = FrankfurterProvider(client)

    assert provider.get_rate("usd", "kes") == Decimal("129.5")
    assert client.url == "https://api.frankfurter.dev/v2/rate/USD/KES"
    assert client.params is None


def test_frankfurter_rejects_missing_rate():
    client = FakeClient({
        "date": "2026-12-21",
        "base": "USD",
        "quote": "KES",
    })
    provider = FrankfurterProvider(client)

    with pytest.raises(ProviderError):
        provider.get_rate("USD", "KES")


def test_frankfurter_rejects_wrong_currency_pair():
    client = FakeClient({
        "date": "2026-12-21",
        "base": "EUR",
        "quote": "KES",
        "rate": 150,
    })
    provider = FrankfurterProvider(client)

    with pytest.raises(ProviderError):
        provider.get_rate("USD", "KES")


def test_coingecko_price():
    provider = CoinGeckoProvider(FakeClient({"bitcoin": {"usd": 65000}}))
    assert provider.get_price("bitcoin", "usd") == Decimal("65000")


def test_coingecko_rejects_malformed_payload():
    provider = CoinGeckoProvider(FakeClient({"bitcoin": []}))
    with pytest.raises(ProviderError):
        provider.get_price("bitcoin", "usd")
