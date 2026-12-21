"""FXLedger command-line entry point.

Run with: python project.py --help
"""
from fxledger.cli.commands import build_parser, dispatch


def parse_args(argv=None):
    """Parse command-line arguments; exposed for tests and reuse."""
    return build_parser().parse_args(argv)


def main(argv=None):
    """Run the CLI and return a process exit code."""
    args = parse_args(argv)
    try:
        return dispatch(args)
    except (ValueError, RuntimeError, OSError) as exc:
        print(f"error: {exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
