# Architecture

FXLedger uses a layered architecture:

- `project.py`: executable entry point and importable `main()`.
- `fxledger/cli`: argument parsing and orchestration.
- `fxledger/models`: validated, provider-independent financial types.
- `fxledger/services`: market coordination and pure financial calculations.
- `fxledger/api`: HTTP transport and provider-specific validation.
- `fxledger/storage`: SQLite schema and repository operations.
- `data/fixtures`: deterministic offline data.

## Data flow

CLI input → validated domain values → service → provider or fixture → domain snapshot → repository → CLI output.

Provider payloads do not leak into portfolio models. Tests select offline fixtures or inject a fake HTTP client.

## Reliability boundaries

- `--offline` never calls external providers.
- HTTP retries are bounded and restricted to transient failures.
- Provider payloads are validated before use.
- Decimal values are stored as text in SQLite.
- No broker credentials, trading execution, or background daemon are included.
