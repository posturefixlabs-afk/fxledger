from decimal import Decimal
from fxledger.models.position import Position
from fxledger.services.market import PriceSnapshot


def test_position_round_trip(repository):
    repository.save_position(Position("bitcoin", "0.25", "USD", "40000"))
    positions = repository.list_positions()
    assert len(positions) == 1
    assert positions[0].quantity == Decimal("0.25")
    assert positions[0].cost_basis == Decimal("40000")


def test_remove_position(repository):
    repository.save_position(Position("ethereum", "1"))
    assert repository.remove_position("ethereum") is True
    assert repository.remove_position("ethereum") is False


def test_price_history_and_alerts(repository):
    snapshot = PriceSnapshot("bitcoin", Decimal("65000"), "USD", "test", "2026-01-01T00:00:00+00:00")
    repository.save_price(snapshot)
    rows = repository.price_history("bitcoin")
    assert rows[0]["price"] == "65000"
    alert_id = repository.add_alert("bitcoin", Decimal("70000"), "above", "USD")
    assert alert_id == 1
    assert repository.list_alerts()[0]["direction"] == "above"
