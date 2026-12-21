"""Pure financial calculations using Decimal."""
from decimal import Decimal

from fxledger.models.money import decimal_value
from fxledger.exceptions import ValidationError


def portfolio_allocation(values):
    """Return {key: percentage} for positive total market value."""
    normalized = {key: decimal_value(value, "position value") for key, value in values.items()}
    if any(value < 0 for value in normalized.values()):
        raise ValidationError("position values cannot be negative")
    total = sum(normalized.values(), Decimal("0"))
    if total <= 0:
        raise ValidationError("portfolio total must be greater than zero")
    return {key: value / total * Decimal("100") for key, value in normalized.items()}


def risk_reward(entry, stop, target, quantity=1):
    entry = decimal_value(entry, "entry")
    stop = decimal_value(stop, "stop")
    target = decimal_value(target, "target")
    quantity = decimal_value(quantity, "quantity")
    if entry <= 0 or stop <= 0 or target <= 0:
        raise ValidationError("entry, stop and target must be greater than zero")
    if quantity <= 0:
        raise ValidationError("quantity must be greater than zero")
    risk_per_unit = abs(entry - stop)
    reward_per_unit = abs(target - entry)
    if risk_per_unit == 0:
        raise ValidationError("stop must differ from entry")
    if reward_per_unit == 0:
        raise ValidationError("target must differ from entry")
    return {
        "risk_per_unit": risk_per_unit,
        "reward_per_unit": reward_per_unit,
        "total_risk": risk_per_unit * quantity,
        "potential_reward": reward_per_unit * quantity,
        "ratio": reward_per_unit / risk_per_unit,
    }
