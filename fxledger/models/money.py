"""Exact decimal money representation."""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import re

from fxledger.exceptions import ValidationError

_CURRENCY_RE = re.compile(r"^[A-Z]{3}$")


def decimal_value(value, field="value"):
    """Convert a value to a finite Decimal without binary-float arithmetic."""
    try:
        result = value if isinstance(value, Decimal) else Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValidationError(f"{field} must be a valid decimal number") from exc
    if not result.is_finite():
        raise ValidationError(f"{field} must be finite")
    return result


@dataclass(frozen=True)
class Money:
    amount: Decimal
    currency: str

    def __post_init__(self):
        amount = decimal_value(self.amount, "amount")
        currency = str(self.currency).strip().upper()
        if not _CURRENCY_RE.fullmatch(currency):
            raise ValidationError("currency must be a three-letter code")
        object.__setattr__(self, "amount", amount)
        object.__setattr__(self, "currency", currency)

    def __str__(self):
        return f"{self.amount.normalize()} {self.currency}"
