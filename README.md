# FXLedger

**Multi-Currency Market & Portfolio CLI** — a Python command-line application for foreign-exchange conversion, market-price lookup, portfolio valuation, allocation analysis, risk/reward calculations, price alerts, and local history.

> FXLedger is an analytical and educational tool. It does not execute trades, provide personalized investment advice, or guarantee third-party market data accuracy or availability.

## Features

- Convert fiat currencies using live rates from [Frankfurter](https://www.frankfurter.dev/) or explicit offline fixtures.
- Retrieve supported crypto-asset prices through CoinGecko's public API.
- Store portfolio positions and price snapshots in SQLite.
- Calculate portfolio value, asset allocation, concentration, and unrealized P/L when cost basis is supplied.
- Calculate position risk, potential reward, and risk/reward ratio.
- Configure price alerts and check them on demand.
- Inspect stored price history.
- Use deterministic offline mode for network-free workflows and tests.

## Requirements

Python 3.10+ (3.12 recommended) and pip. Internet access is needed only for live provider requests.

## Installation

```bash
git clone https://github.com/posturefixlabs-afk/fxledger.git
cd fxledger
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\\Scripts\\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

No API key is required for the default Frankfurter and CoinGecko public endpoints. Provider limits and availability are controlled by those services.

## Quick start

```bash
python project.py --help
python project.py convert 1000 KES USD
python project.py --offline convert 1000 KES USD
python project.py price bitcoin --quote usd
python project.py portfolio add bitcoin 0.01 --currency USD --cost-basis 60000
python project.py portfolio summary --base USD
python project.py risk --entry 100 --stop 95 --target 115 --quantity 2
python project.py alert add bitcoin 70000 --direction above --quote usd
python project.py alert-check
python project.py history --symbol bitcoin
```

The default database is `data/fxledger.sqlite3`. Override it with `FXLEDGER_DB_PATH`. Fixture data is read from `data/fixtures/`.

## Commands

| Command | Purpose |
|---|---|
| `price SYMBOL --quote USD` | Fetch a supported asset price |
| `convert AMOUNT FROM TO` | Convert between supported fiat currencies |
| `portfolio add SYMBOL QUANTITY` | Add or update a position |
| `portfolio remove SYMBOL` | Remove a position |
| `portfolio list` | List stored positions |
| `portfolio summary --base USD` | Value and analyze the portfolio |
| `risk --entry E --stop S --target T --quantity Q` | Calculate planned trade risk/reward |
| `alert add SYMBOL THRESHOLD` | Create a price threshold alert |
| `alert list` | List configured alerts |
| `alert-check` | Check alerts against current prices |
| `history --symbol SYMBOL` | Show stored price observations |

Use `--help` on any command for options. Put global `--offline` before the command to disable network requests and use bundled fixtures.

## Providers and limitations

- **Fiat FX:** Frankfurter reference rates. These are not executable broker quotes and may not be intraday.
- **Crypto prices:** CoinGecko public API. Supply CoinGecko IDs (for example `bitcoin`, `ethereum`), not ticker symbols. Public API limits can change.
- **Offline mode:** Bundled illustrative fixture values, never current quotes.
- Every saved price observation records its source and UTC retrieval timestamp. Stale observations are not presented as live prices.

## Configuration

| Variable | Default | Description |
|---|---|---|
| `FXLEDGER_DB_PATH` | `data/fxledger.sqlite3` | SQLite database path |
| `FXLEDGER_TIMEOUT` | `10` | HTTP timeout in seconds |
| `FXLEDGER_RETRIES` | `2` | Retries for transient failures |
| `FXLEDGER_BACKOFF` | `0.5` | Initial retry delay |
| `FXLEDGER_FIXTURES` | `data/fixtures` | Offline fixture directory |

See `.env.example` for a configuration template. Environment variables are read directly; dotenv is not required.

## Testing

```bash
python -m pytest
```

Tests use temporary databases, deterministic fixtures, and mocked HTTP responses. They do not require network access or API credentials.

## Financial conventions

- Monetary values and quantities use Python `Decimal`, never binary floating-point arithmetic.
- Currency codes are normalized to uppercase.
- FX conversion respects the provider's base/quote convention.
- Portfolio allocation uses marked position values in the selected base currency.
- Cost basis and unrealized P/L are shown only when sufficient data exists.
- Risk/reward is a scenario calculation, not a probability estimate or forecast.
- Missing prices remain unavailable; they are never silently treated as zero.

## Project documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Financial formulas](docs/FINANCIAL_FORMULAS.md)
- [Development roadmap](docs/DEVELOPMENT_ROADMAP.md)

## Project video

[Watch the FXLedger demonstration](https://youtu.be/iUbWRbjqmU8)

## License

MIT. See [LICENSE](LICENSE).
