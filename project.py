"""FXLedger command-line entry point.

Run with: python project.py --help
"""
from fxledger.cli.commands import build_parser, dispatch
from fxledger.exceptions import FXLedgerError


def parse_args(argv=None):
    """Parse command-line arguments; exposed for tests and reuse."""
    return build_parser().parse_args(argv)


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
