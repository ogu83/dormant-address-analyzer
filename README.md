# Safe Dormant-Address Analyzer

A read-only Python CLI tool that analyzes public Bitcoin addresses and classifies them as dormant based on a configurable inactivity cutoff date.

> **Important:** Dormant does not mean abandoned, ownerless, or accessible. Bitcoin addresses cannot be reversed into private keys. This tool is strictly for research and analytics.

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
# Single address
python -m app.main --address 1BoatSLRHtKNngkdXEeobR76b53LETtpyT --cutoff 2016-03-31

# Batch from text file, export CSV
python -m app.main --file sample_data/addresses.txt --cutoff 2016-03-31 --output results.csv

# Batch from CSV file, export JSON
python -m app.main --file sample_data/addresses.csv --column btc_address --cutoff 2016-03-31 --json results.json

# Verbose logging
python -m app.main --address 1BoatSLRHtKNngkdXEeobR76b53LETtpyT --cutoff 2016-03-31 --verbose
```

## Running Tests

```bash
pytest
pytest tests/test_validator.py
pytest tests/test_classifier.py::test_classify_dormancy_true
```

## Output Fields

| Field | Description |
|---|---|
| `address` | The analyzed Bitcoin address |
| `is_valid` | Whether the address passes Base58Check validation |
| `n_tx` | Total transaction count |
| `total_received` | Total received in satoshis |
| `total_sent` | Total sent in satoshis |
| `final_balance` | Current balance in satoshis |
| `first_seen` | Timestamp of earliest known transaction |
| `last_activity` | Timestamp of most recent known transaction |
| `dormant` | `true` / `false` / `null` (null = cannot determine) |
| `cutoff_date` | The cutoff date used for classification |
| `provider` | Data source used |
| `notes` | Warnings such as partial history |
| `error` | API or processing error message if any |

## Design

See [docs/design.md](docs/design.md) for the full design document.
