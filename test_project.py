"""Tests for the required public functions in project.py."""
from decimal import Decimal

import pytest

from fxledger.exceptions import ValidationError
from project import calculate_risk_reward, convert_amount, parse_args


def test_parse_args():
    args = parse_args(["--offline", "convert", "1000", "KES", "USD"])
    assert args.command == "convert"
    assert args.amount == "1000"
    assert args.base == "KES"
    assert args.quote == "USD"
    assert args.offline is True


def test_convert_amount():
    assert convert_amount("1000", "0.0065") == Decimal("6.5000")


def test_convert_amount_rejects_negative_amount():
    with pytest.raises(ValueError, match="amount cannot be negative"):
        convert_amount("-1", "0.5")


def test_convert_amount_rejects_non_positive_rate():
    with pytest.raises(ValueError, match="rate must be greater than zero"):
        convert_amount("10", "0")


def test_calculate_risk_reward():
    result = calculate_risk_reward("100", "95", "115", "2")
    assert result["total_risk"] == Decimal("10")
    assert result["potential_reward"] == Decimal("30")
    assert result["ratio"] == Decimal("3")


def test_calculate_risk_reward_rejects_zero_stop_distance():
    with pytest.raises(ValidationError, match="stop must differ from entry"):
        calculate_risk_reward("100", "100", "115", "2")
