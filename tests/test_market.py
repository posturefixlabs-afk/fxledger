import pytest
from decimal import Decimal
from fxledger.exceptions import ProviderError
from fxledger.services.market import MarketService


def test_offline_fx_conversion():
    service = MarketService(offline=True)
    assert service.convert("1000", "KES", "USD") == Decimal("6.5000")


def test_offline_price_fixture():
    snapshot = MarketService(offline=True).get_price("bitcoin", "USD")
    assert snapshot.price == Decimal("65000")
    assert snapshot.source == "offline-fixture"
    assert snapshot.currency == "USD"


def test_missing_fixture_is_explicit(tmp_path):
    with pytest.raises(ProviderError):
        MarketService(offline=True, fixture_dir=tmp_path).get_price("unknown")


def test_malformed_fixture_is_explicit(tmp_path):
    (tmp_path / "prices.json").write_text("[]", encoding="utf-8")
    with pytest.raises(ProviderError):
        MarketService(offline=True, fixture_dir=tmp_path).get_price("bitcoin")


def test_same_currency_rate_is_one():
    assert MarketService(offline=True).get_rate("USD", "USD") == Decimal("1")
