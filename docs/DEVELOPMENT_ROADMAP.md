# Development roadmap

## MVP 1.0

- [x] CLI entry point and commands
- [x] Decimal-based domain models
- [x] Frankfurter FX and CoinGecko asset-price adapters
- [x] Explicit offline fixtures
- [x] SQLite persistence
- [x] Portfolio valuation and allocation
- [x] Risk/reward scenario calculation
- [x] On-demand threshold alerts
- [x] Automated tests and documentation

## Future work

- Additional asset providers and equities/ETF coverage.
- Currency metadata and stricter ISO-4217 validation.
- Historical FX/asset charting and performance analytics.
- Transaction ledger, realized P/L, fees, and tax-lot accounting.
- CSV export and notification integrations.

Future features must preserve exact decimal arithmetic, explicit data provenance, and deterministic offline tests.
