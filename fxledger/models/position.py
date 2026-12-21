"""Portfolio position model."""
from dataclasses import dataclass
from decimal import Decimal

from fxledger.exceptions import ValidationError
from .money import decimal_value


@dataclass(frozen=True)
class Position:
    symbol: str
    quantity: Decimal
    currency: str = "USD"
    cost_basis: Decimal | None = None

    def __post_init__(self):
        symbol = str(self.symbol).strip().lower()
        if not symbol or len(symbol) > 80:
            raise ValidationError("symbol must contain 1 to 80 characters")
        quantity = decimal_value(self.quantity, "quantity")
        if quantity <= 0:
            raise ValidationError("quantity must be greater than zero")
        currency = str(self.currency).strip().upper()
        if len(currency) != 3 or not currency.isalpha():
            raise ValidationError("currency must be a three-letter code")
        cost = None if self.cost_basis is None else decimal_value(self.cost_basis, "cost basis")
        if cost is not None and cost < 0:
            raise ValidationError("cost basis cannot be negative")
        object.__setattr__(self, "symbol", symbol)
        object.__setattr__(self, "quantity", quantity)
        object.__setattr__(self, "currency", currency)
        object.__setattr__(self, "cost_basis", cost)
