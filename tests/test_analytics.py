from decimal import Decimal
import pytest

from fxledger.exceptions import ValidationError
from fxledger.services.analytics import portfolio_allocation, risk_reward


def test_allocation_sums_to_one_hundred():
    result = portfolio_allocation({"btc": Decimal("75"), "eth": Decimal("25")})
    assert result["btc"] == Decimal("75")
    assert result["eth"] == Decimal("25")


def test_allocation_rejects_zero_total():
    with pytest.raises(ValidationError):
        portfolio_allocation({"btc": 0})


def test_allocation_rejects_negative_value():
    with pytest.raises(ValidationError):
        portfolio_allocation({"btc": -1, "eth": 2})


def test_risk_reward_calculation():
    result = risk_reward("100", "95", "115", "2")
    assert result["total_risk"] == Decimal("10")
    assert result["potential_reward"] == Decimal("30")
    assert result["ratio"] == Decimal("3")


def test_risk_reward_rejects_zero_stop_distance():
    with pytest.raises(ValidationError):
        risk_reward("100", "100", "120")


def test_risk_reward_rejects_zero_target_distance():
    with pytest.raises(ValidationError):
        risk_reward("100", "90", "100")
