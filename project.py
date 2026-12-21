"""FXLedger command-line entry point and public calculation helpers.

Run with: python project.py --help
"""
from decimal import Decimal

from fxledger.cli.commands import build_parser, dispatch
from fxledger.exceptions import FXLedgerError
from fxledger.models.money import decimal_value
from fxledger.services.analytics import risk_reward


def parse_args(argv=None):
    """Parse command-line arguments; exposed for tests and reuse."""
    return build_parser().parse_args(argv)


def convert_amount(amount, rate):
    """Convert a non-negative amount using a positive exchange rate.

    Decimal arithmetic is used to avoid binary floating-point inaccuracies.
    """
    normalized_amount = decimal_value(amount, "amount")
    normalized_rate = decimal_value(rate, "rate")
    if normalized_amount < 0:
        raise ValueError("amount cannot be negative")
    if normalized_rate <= 0:
        raise ValueError("rate must be greater than zero")
    return normalized_amount * normalized_rate


def calculate_risk_reward(entry, stop, target, quantity=1):
    """Calculate position risk and potential reward using validated inputs."""
    return risk_reward(entry, stop, target, quantity)


def main(argv=None):
    """Run the CLI and return a process exit code."""
    args = parse_args(argv)
    try:
        return dispatch(args)
    except (FXLedgerError, ValueError, ArithmeticError, RuntimeError, OSError) as exc:
        print(f"error: {exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
