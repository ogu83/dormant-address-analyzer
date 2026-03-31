# Copilot Instructions

## Project Overview

A **read-only Bitcoin dormant-address analyzer** written in Python. It queries public blockchain APIs to classify addresses as dormant based on a configurable inactivity cutoff date. Strictly analytics-only — no private key derivation, no fund access, no cryptographic attacks.

## Build, Test, and Lint

```bash
# Install dependencies
pip install -r requirements.txt

# Run all tests
pytest

# Run a single test file
pytest tests/test_validator.py

# Run a single test by name
pytest tests/test_classifier.py::test_classify_dormancy_true

# Run the analyzer
python -m app.main --address 1BoatSLRHtKNngkdXEeobR76b53LETtpyT --cutoff 2016-03-31
python -m app.main --file addresses.txt --cutoff 2016-03-31 --output results.csv
python -m app.main --file addresses.csv --column btc_address --json results.json
```

## Architecture

The pipeline is linear: **Input → Validate → Fetch → Analyze → Classify → Export**

```
app/
├── main.py          # Entry point; orchestrates the full pipeline
├── cli.py           # argparse definitions only; no logic
├── config.py        # AppConfig dataclass; CLI args + env var overrides
├── loader.py        # Reads .txt or .csv address files
├── validator.py     # Base58Check for legacy addresses (1…, 3…)
├── analyzer.py      # Calls provider, builds AddressAnalysisResult
├── classifier.py    # Applies cutoff-date dormancy rule
├── exporter.py      # CSV / JSON / console output
├── logger.py        # Logging config (INFO default, DEBUG with --verbose)
├── models.py        # All shared dataclasses
└── api/
    ├── base.py              # AddressDataProvider Protocol
    ├── blockchain_info.py   # Blockchain.com adapter
    └── mock_provider.py     # Deterministic fake for tests
```

`loader` → `validator` → `api/blockchain_info` → `analyzer` → `classifier` → `exporter`. `main.py` wires these together; each module has no knowledge of the others except through the data models in `models.py`.

## Key Conventions

### Data model
- All monetary values are **satoshis** (integers). Never floats.
- `AddressAnalysisResult.dormant` is `Optional[bool]`: `True` = dormant, `False` = active, `None` = cannot determine (no transactions or incomplete history).
- `NormalizedAddressSummary.partial_history = True` means the provider returned truncated data. Downstream code must propagate this as a `notes` string on the result — never silently ignore it.
- `dataclasses.asdict()` is used for serialization in exporters.

### Provider abstraction
- All blockchain API calls go through the `AddressDataProvider` Protocol defined in `api/base.py`. Never call `requests` directly from outside the `api/` package.
- Providers normalize raw API responses into `NormalizedAddressSummary` before returning — the rest of the app never sees raw payloads.
- `api/mock_provider.py` must be used in all unit tests. No live network calls in tests.

### Address validation
- Only **legacy Base58Check** addresses (`1…`, `3…`) are supported in v1.
- **Bech32 (`bc1…`) is explicitly out of scope for v1** — return invalid with a note, not a crash.
- `validate_address()` returns `(bool, str | None)`. Always unpack and check both values.

### Error handling
- Invalid address → populate `AddressAnalysisResult` with `is_valid=False`, continue batch. Do not raise.
- Transient API error → retry with exponential backoff; record final error in `result.error`; continue batch.
- A single address failure must never abort the whole run.

### Testing
- Use `pytest` with `tmp_path` for file I/O fixtures.
- Mirror `app/` layout in `tests/` (e.g., `tests/api/test_blockchain_info.py`).
- Test files are named `test_<module>.py`.

### Ethical constraints (non-negotiable)
- No code for private key guessing, brute-force search, or cryptographic attacks — ever.
- Output must never imply dormant = ownerless or that funds are accessible.
- All operations are strictly read-only.
