from decimal import Decimal
import pytest

from fxledger.exceptions import ValidationError
from fxledger.models.money import Money
from fxledger.models.position import Position
from fxledger.models.portfolio import Portfolio


def test_money_normalizes_currency_and_decimal():
    money = Money("12.30", "kes")
    assert money.amount == Decimal("12.30")
    assert money.currency == "KES"


@pytest.mark.parametrize("amount", ["NaN", "Infinity", "-Infinity", "bad"])
def test_money_rejects_invalid_amount(amount):
    with pytest.raises(ValidationError):
        Money(amount, "USD")


def test_money_rejects_invalid_currency():
    with pytest.raises(ValidationError):
        Money("10", "US")


def test_position_validation_and_normalization():
    position = Position(" Bitcoin ", "0.5", "usd", "40000")
    assert position.symbol == "bitcoin"
    assert position.quantity == Decimal("0.5")
    assert position.currency == "USD"


@pytest.mark.parametrize("quantity", ["0", "-1", "NaN"])
def test_position_rejects_bad_quantity(quantity):
    with pytest.raises(ValidationError):
        Position("bitcoin", quantity)


def test_portfolio_add_replaces_same_symbol():
    portfolio = Portfolio()
    portfolio.add(Position("bitcoin", "1"))
    portfolio.add(Position("bitcoin", "2"))
    assert len(portfolio.positions) == 1
    assert portfolio.quantity_for("bitcoin") == Decimal("2")
