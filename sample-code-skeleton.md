# Safe Dormant-Address Analyzer in Python
**Sample Code Skeleton**

## 1. Minimal Repository Skeleton

```text
dormant-address-analyzer/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── cli.py
│   ├── config.py
│   ├── logger.py
│   ├── models.py
│   ├── validator.py
│   ├── loader.py
│   ├── analyzer.py
│   ├── classifier.py
│   ├── exporter.py
│   └── api/
│       ├── __init__.py
│       ├── base.py
│       ├── blockchain_info.py
│       └── mock_provider.py
└── tests/
    ├── test_validator.py
    ├── test_classifier.py
    └── test_loader.py
```

## 2. `app/models.py`

```python
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class NormalizedAddressSummary:
    address: str
    n_tx: Optional[int]
    total_received: Optional[int]
    total_sent: Optional[int]
    final_balance: Optional[int]
    tx_timestamps: list[datetime]
    partial_history: bool
    provider: str


@dataclass
class AddressAnalysisResult:
    address: str
    is_valid: bool
    validation_error: Optional[str]
    n_tx: Optional[int]
    total_received: Optional[int]
    total_sent: Optional[int]
    final_balance: Optional[int]
    first_seen: Optional[datetime]
    last_activity: Optional[datetime]
    dormant: Optional[bool]
    cutoff_date: datetime
    provider: str
    notes: Optional[str]
    error: Optional[str]
```

## 3. `app/classifier.py`

```python
from datetime import datetime
from typing import Optional


def classify_dormancy(last_activity: Optional[datetime], cutoff: datetime) -> Optional[bool]:
    if last_activity is None:
        return None
    return last_activity < cutoff
```

## 4. `app/validator.py`

```python
import hashlib

BASE58_ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def b58decode(value: str) -> bytes:
    num = 0
    for char in value:
        if char not in BASE58_ALPHABET:
            raise ValueError(f"Invalid Base58 character: {char}")
        num = num * 58 + BASE58_ALPHABET.index(char)

    combined = num.to_bytes((num.bit_length() + 7) // 8, byteorder="big")

    leading_zeros = 0
    for char in value:
        if char == "1":
            leading_zeros += 1
        else:
            break

    return b"\x00" * leading_zeros + combined


def validate_address(address: str) -> tuple[bool, str | None]:
    if not address:
        return False, "Address is empty"

    if address[0] not in {"1", "3"}:
        return False, "Unsupported legacy address prefix"

    try:
        decoded = b58decode(address)
    except ValueError as exc:
        return False, str(exc)

    if len(decoded) != 25:
        return False, "Invalid decoded address length"

    payload = decoded[:-4]
    checksum = decoded[-4:]
    expected = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]

    if checksum != expected:
        return False, "Checksum mismatch"

    return True, None
```

## 5. `app/loader.py`

```python
import csv
from pathlib import Path


def load_addresses(source: str, column: str | None = None, deduplicate: bool = True) -> list[str]:
    path = Path(source)
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {source}")

    if path.suffix.lower() == ".csv":
        if not column:
            raise ValueError("CSV input requires a column name")
        with path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            values = [row[column].strip() for row in reader if row.get(column) and row[column].strip()]
    else:
        with path.open("r", encoding="utf-8") as handle:
            values = [line.strip() for line in handle if line.strip()]

    if deduplicate:
        seen = set()
        unique_values = []
        for value in values:
            if value not in seen:
                seen.add(value)
                unique_values.append(value)
        return unique_values

    return values
```

## 6. `app/api/base.py`

```python
from typing import Protocol

from app.models import NormalizedAddressSummary


class AddressDataProvider(Protocol):
    name: str

    def get_address_summary(self, address: str) -> NormalizedAddressSummary:
        ...
```

## 7. `app/api/blockchain_info.py`

```python
from datetime import datetime, timezone
from typing import Any

import requests

from app.models import NormalizedAddressSummary


class BlockchainInfoProvider:
    name = "blockchain.com"

    def __init__(self, base_url: str, timeout_seconds: int = 15):
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds

    def get_address_summary(self, address: str) -> NormalizedAddressSummary:
        url = f"{self.base_url}/rawaddr/{address}"
        response = requests.get(url, timeout=self.timeout_seconds)
        response.raise_for_status()
        payload: dict[str, Any] = response.json()

        tx_timestamps = []
        for tx in payload.get("txs", []):
            ts = tx.get("time")
            if ts is not None:
                tx_timestamps.append(datetime.fromtimestamp(ts, tz=timezone.utc))

        return NormalizedAddressSummary(
            address=address,
            n_tx=payload.get("n_tx"),
            total_received=payload.get("total_received"),
            total_sent=payload.get("total_sent"),
            final_balance=payload.get("final_balance"),
            tx_timestamps=sorted(tx_timestamps),
            partial_history=False,
            provider=self.name,
        )
```

## 8. `app/analyzer.py`

```python
from app.classifier import classify_dormancy
from app.models import AddressAnalysisResult
from app.validator import validate_address


class AddressAnalyzer:
    def __init__(self, provider):
        self.provider = provider

    def analyze(self, address: str, cutoff_date):
        is_valid, validation_error = validate_address(address)
        if not is_valid:
            return AddressAnalysisResult(
                address=address,
                is_valid=False,
                validation_error=validation_error,
                n_tx=None,
                total_received=None,
                total_sent=None,
                final_balance=None,
                first_seen=None,
                last_activity=None,
                dormant=None,
                cutoff_date=cutoff_date,
                provider=self.provider.name,
                notes=None,
                error=None,
            )

        try:
            summary = self.provider.get_address_summary(address)
            first_seen = summary.tx_timestamps[0] if summary.tx_timestamps else None
            last_activity = summary.tx_timestamps[-1] if summary.tx_timestamps else None
            notes = "Partial transaction history" if summary.partial_history else None

            return AddressAnalysisResult(
                address=address,
                is_valid=True,
                validation_error=None,
                n_tx=summary.n_tx,
                total_received=summary.total_received,
                total_sent=summary.total_sent,
                final_balance=summary.final_balance,
                first_seen=first_seen,
                last_activity=last_activity,
                dormant=classify_dormancy(last_activity, cutoff_date),
                cutoff_date=cutoff_date,
                provider=summary.provider,
                notes=notes,
                error=None,
            )
        except Exception as exc:
            return AddressAnalysisResult(
                address=address,
                is_valid=True,
                validation_error=None,
                n_tx=None,
                total_received=None,
                total_sent=None,
                final_balance=None,
                first_seen=None,
                last_activity=None,
                dormant=None,
                cutoff_date=cutoff_date,
                provider=self.provider.name,
                notes=None,
                error=str(exc),
            )
```

## 9. `app/exporter.py`

```python
import csv
import json
from dataclasses import asdict
from pathlib import Path


def export_json(results, output_path: str) -> None:
    path = Path(output_path)
    payload = [asdict(result) for result in results]
    path.write_text(json.dumps(payload, default=str, indent=2), encoding="utf-8")


def export_csv(results, output_path: str) -> None:
    path = Path(output_path)
    rows = [asdict(result) for result in results]
    if not rows:
        path.write_text("", encoding="utf-8")
        return

    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
```

## 10. `app/cli.py`

```python
import argparse


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Safe dormant Bitcoin address analyzer")
    parser.add_argument("--address", help="Single Bitcoin address to analyze")
    parser.add_argument("--file", help="Path to txt or csv file containing addresses")
    parser.add_argument("--column", help="CSV column name for address input")
    parser.add_argument("--cutoff", required=True, help="Dormancy cutoff date in YYYY-MM-DD format")
    parser.add_argument("--json", help="Optional JSON output path")
    parser.add_argument("--output", help="Optional CSV output path")
    return parser
```

## 11. `app/config.py`

```python
from dataclasses import dataclass


@dataclass
class AppConfig:
    api_base_url: str = "https://blockchain.info"
    timeout_seconds: int = 15
    retry_count: int = 3
    retry_backoff_seconds: float = 1.0
```

## 12. `app/logger.py`

```python
import logging


def configure_logging(verbose: bool = False) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
```

## 13. `app/main.py`

```python
from datetime import datetime, timezone

from app.analyzer import AddressAnalyzer
from app.api.blockchain_info import BlockchainInfoProvider
from app.cli import build_parser
from app.config import AppConfig
from app.exporter import export_csv, export_json
from app.loader import load_addresses


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if not args.address and not args.file:
        parser.error("Either --address or --file must be provided")

    cutoff_date = datetime.strptime(args.cutoff, "%Y-%m-%d").replace(tzinfo=timezone.utc)

    config = AppConfig()
    provider = BlockchainInfoProvider(config.api_base_url, config.timeout_seconds)
    analyzer = AddressAnalyzer(provider)

    if args.address:
        addresses = [args.address]
    else:
        addresses = load_addresses(args.file, column=args.column)

    results = [analyzer.analyze(address, cutoff_date) for address in addresses]

    if args.json:
        export_json(results, args.json)
    if args.output:
        export_csv(results, args.output)

    for result in results:
        print(result)


if __name__ == "__main__":
    main()
```

## 14. `app/api/mock_provider.py`

```python
from datetime import datetime, timezone

from app.models import NormalizedAddressSummary


class MockProvider:
    name = "mock"

    def get_address_summary(self, address: str) -> NormalizedAddressSummary:
        return NormalizedAddressSummary(
            address=address,
            n_tx=2,
            total_received=100000,
            total_sent=50000,
            final_balance=50000,
            tx_timestamps=[
                datetime(2012, 1, 1, tzinfo=timezone.utc),
                datetime(2014, 1, 1, tzinfo=timezone.utc),
            ],
            partial_history=False,
            provider=self.name,
        )
```

## 15. `tests/test_classifier.py`

```python
from datetime import datetime, timezone

from app.classifier import classify_dormancy


def test_classify_dormancy_true():
    last_activity = datetime(2014, 1, 1, tzinfo=timezone.utc)
    cutoff = datetime(2016, 3, 31, tzinfo=timezone.utc)
    assert classify_dormancy(last_activity, cutoff) is True


def test_classify_dormancy_false():
    last_activity = datetime(2020, 1, 1, tzinfo=timezone.utc)
    cutoff = datetime(2016, 3, 31, tzinfo=timezone.utc)
    assert classify_dormancy(last_activity, cutoff) is False
```

## 16. `tests/test_loader.py`

```python
from pathlib import Path

from app.loader import load_addresses


def test_load_addresses_from_txt(tmp_path: Path):
    path = tmp_path / "addresses.txt"
    path.write_text("1BoatSLRHtKNngkdXEeobR76b53LETtpyT\n\n1BoatSLRHtKNngkdXEeobR76b53LETtpyT\n", encoding="utf-8")

    addresses = load_addresses(str(path))
    assert len(addresses) == 1
```

## 17. `tests/test_validator.py`

```python
from app.validator import validate_address


def test_validate_known_good_address():
    ok, error = validate_address("1BoatSLRHtKNngkdXEeobR76b53LETtpyT")
    assert ok is True
    assert error is None


def test_validate_bad_address():
    ok, error = validate_address("invalid-address")
    assert ok is False
    assert error is not None
```

## 18. Notes

This skeleton is intentionally minimal. Before production use, add:

- retry and backoff logic
- throttling/rate limiting
- provider response validation
- pagination handling
- richer console output
- stronger test coverage
- optional Bech32 support
```
