import pytest
from decimal import Decimal
from fxledger.api.providers import CoinGeckoProvider, FrankfurterProvider
from fxledger.exceptions import ProviderError


class FakeClient:
    def __init__(self, payload):
        self.payload = payload
    def get_json(self, url, params=None):
        return self.payload


def test_frankfurter_rate():
    provider = FrankfurterProvider(FakeClient({"base": "USD", "rates": {"KES": 153.2}}))
    assert provider.get_rate("USD", "KES") == Decimal("153.2")


def test_frankfurter_rejects_missing_rate():
    provider = FrankfurterProvider(FakeClient({"base": "USD", "rates": {}}))
    with pytest.raises(ProviderError):
        provider.get_rate("USD", "KES")


def test_coingecko_price():
    provider = CoinGeckoProvider(FakeClient({"bitcoin": {"usd": 65000}}))
    assert provider.get_price("bitcoin", "usd") == Decimal("65000")


def test_coingecko_rejects_malformed_payload():
    provider = CoinGeckoProvider(FakeClient({"bitcoin": []}))
    with pytest.raises(ProviderError):
        provider.get_price("bitcoin", "usd")
