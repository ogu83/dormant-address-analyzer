# Safe Dormant-Address Analyzer in Python
**Design Document**  
**Version:** 0.1  
**Date:** 2026-03-31

---

## 1. Purpose

This document defines the design of a **safe dormant-address analyzer** written in Python.

The system will analyze Bitcoin addresses and label them as **dormant** based on observable on-chain activity, such as no outgoing or incoming transactions after a configurable cutoff date. The analyzer is intended for:

- blockchain research
- wallet analytics
- compliance-style monitoring
- historical dormant address studies
- academic/statistical analysis

The system is **not** intended to:

- derive private keys
- reverse Bitcoin addresses
- exploit wallets
- access funds belonging to others
- bypass Bitcoin security

---

## 2. Goals

### 2.1 Functional Goals

The analyzer should:

- Accept one or more Bitcoin addresses as input
- Query public blockchain data APIs
- Determine the latest known activity date for each address
- Classify addresses as dormant or active
- Return balances, transaction counts, and dormancy metadata
- Export results in machine-readable and human-readable formats

### 2.2 Non-Functional Goals

The analyzer should be:

- safe and non-invasive
- read-only
- modular
- testable
- API-provider agnostic
- easy to extend
- suitable for batch processing

---

## 3. Scope

### In Scope

- Single-address analysis
- Batch analysis of many addresses
- Dormancy scoring based on last activity
- Support for configurable inactivity thresholds
- Use of blockchain explorer APIs
- Result export to JSON and CSV
- Logging and error handling
- Rate limiting and retry logic

### Out of Scope

- Wallet recovery
- Private key generation
- Brute force or pattern analysis for key discovery
- Reverse engineering Bitcoin cryptography
- Full Bitcoin node operation in version 1
- Real-time mempool monitoring
- Address clustering heuristics for deanonymization

---

## 4. Definitions

### Dormant Address
An address whose latest observed blockchain activity occurred before a configured cutoff date.

### Activity
Any on-chain transaction involving the address, including:

- receiving funds
- spending funds

### Last Activity Date
The timestamp of the most recent transaction involving the address.

### Dormancy Threshold
A duration such as:

- 5 years
- 10 years
- specific date cutoff, such as `2016-03-31`

---

## 5. High-Level Requirements

### 5.1 Input Requirements

The system shall support:

- a single Bitcoin address from CLI
- a text file containing addresses
- CSV input containing an address column

### 5.2 Output Requirements

For each analyzed address, the system shall provide:

- address
- valid/invalid status
- total received
- total sent
- final balance
- transaction count
- first seen date
- last activity date
- dormancy threshold
- dormant status
- notes/errors if applicable

### 5.3 Operational Requirements

The system shall:

- avoid sending unsafe or write operations
- honor API rate limits
- support retries for transient network failures
- continue processing if one address fails

---

## 6. Assumptions

- Blockchain explorer APIs provide enough data to infer last known activity.
- “Dormant” means **observationally inactive**, not “provably lost.”
- Some addresses may belong to active owners using long-term cold storage.
- API completeness and historical depth depend on the provider.
- Address-level activity may not fully represent wallet-level ownership.

---

## 7. Constraints

- The analyzer depends on external API availability in version 1.
- Public APIs may enforce:
  - rate limits
  - quotas
  - incomplete pagination
  - downtime
- Different providers may return slightly different schemas.
- Address history can be large and require pagination.

---

## 8. Safety and Ethical Requirements

The project must remain strictly read-only and analytics-only.

### Required Safety Principles

- No code for private key guessing
- No code for brute-force key search
- No cryptographic attacks
- No use of dormant status as a basis for fund access attempts
- No user workflows that imply abandoned funds are collectible

### User Messaging

The system documentation shall clearly state:

- dormant does not mean abandoned
- dormant does not mean ownerless
- dormant does not imply legal right to access funds
- Bitcoin addresses cannot be reversed into private keys

---

## 9. System Overview

The system consists of the following main components:

1. **Input Loader**
2. **Address Validator**
3. **API Client**
4. **Transaction Activity Analyzer**
5. **Dormancy Classifier**
6. **Exporter**
7. **CLI Interface**
8. **Logger**

### Data Flow

```text
Input Source
   -> Address Validator
   -> API Client
   -> Activity Analyzer
   -> Dormancy Classifier
   -> Result Model
   -> Exporter / Console Output
```

---

## 10. Architecture

### 10.1 Proposed Module Structure

```text
dormant_address_analyzer/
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
├── tests/
│   ├── test_validator.py
│   ├── test_classifier.py
│   ├── test_loader.py
│   ├── test_analyzer.py
│   └── test_exporter.py
├── requirements.txt
├── README.md
└── pyproject.toml
```

---

## 11. Component Design

### 11.1 Input Loader

Responsible for reading addresses from:

- CLI argument
- `.txt` file
- `.csv` file

#### Responsibilities

- normalize whitespace
- ignore empty lines
- deduplicate addresses if requested
- detect CSV column name or accept explicit column configuration

#### Example Interface

```python
def load_addresses(source: str, column: str | None = None) -> list[str]:
    ...
```

---

### 11.2 Address Validator

Responsible for validating Bitcoin address format.

#### Supported Initially

- Base58 legacy addresses (`1...`, `3...`)
- optional later support for Bech32 (`bc1...`)

#### Responsibilities

- syntax validation
- checksum validation where applicable
- reject malformed input
- return validation status and reason

#### Example Interface

```python
def validate_address(address: str) -> tuple[bool, str | None]:
    ...
```

---

### 11.3 API Client

Abstracts blockchain data providers.

#### Initial Provider

- Blockchain.com Explorer API

#### Future Providers

- Blockstream
- mempool.space
- custom full-node-backed provider

#### Responsibilities

- fetch address summary
- parse provider response
- normalize to internal data model
- handle retries, timeouts, and rate limits

#### Example Interface

```python
class AddressDataProvider(Protocol):
    def get_address_summary(self, address: str) -> dict:
        ...
```

---

### 11.4 Transaction Activity Analyzer

Uses provider data to compute activity information.

#### Responsibilities

- determine first seen date if available
- determine last activity date
- detect whether address has ever spent
- compute observed inactivity duration
- map provider fields to a normalized result object

#### Notes

If provider returns only recent transactions, the analyzer should mark fields as:

- partial
- estimated
- unknown

rather than pretending completeness.

---

### 11.5 Dormancy Classifier

Applies dormancy rules.

#### Rule v1

An address is dormant if:

- it is valid
- it has at least one known transaction
- its last activity date is earlier than the configured cutoff date

#### Example

If cutoff date is `2016-03-31`, and an address last moved on `2014-11-20`, then:

- dormant = `True`

If an address last moved on `2023-08-17`, then:

- dormant = `False`

#### Example Interface

```python
def classify_dormancy(last_activity: datetime | None, cutoff: datetime) -> bool | None:
    ...
```

`None` may be used when the system cannot determine a reliable answer.

---

### 11.6 Exporter

Exports results to:

- console table
- JSON
- CSV

#### Responsibilities

- serialize result objects
- preserve error metadata
- avoid data loss on partial failures

---

### 11.7 CLI Interface

Provides a command-line interface.

#### Example Commands

```bash
python -m app.main --address 1ExampleAddress...
python -m app.main --file addresses.txt --cutoff 2016-03-31
python -m app.main --file addresses.csv --column address --output results.csv
python -m app.main --file addresses.txt --json results.json
```

---

## 12. Data Model

### 12.1 AddressAnalysisResult

```python
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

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

### 12.2 Internal Normalized Address Summary

```python
@dataclass
class NormalizedAddressSummary:
    address: str
    n_tx: int | None
    total_received: int | None
    total_sent: int | None
    final_balance: int | None
    tx_timestamps: list[datetime]
    partial_history: bool
    provider: str
```

---

## 13. External API Integration

### 13.1 Provider Selection Strategy

Version 1 will use a provider adapter pattern.

This avoids hard-coding the rest of the application to one API.

### 13.2 API Risks

- schema changes
- endpoint deprecation
- pagination limits
- incomplete history in free tiers
- transient HTTP failures

### 13.3 Mitigations

- centralized provider wrapper
- schema validation
- defensive parsing
- retries with backoff
- provider-specific feature flags

---

## 14. Functional Workflow

### 14.1 Single Address Flow

1. Receive address from CLI
2. Validate address
3. If invalid, emit result with validation error
4. Query provider
5. Parse transaction history metadata
6. Determine last activity date
7. Compare against cutoff
8. Produce result
9. Print/export result

### 14.2 Batch Flow

1. Load addresses from file
2. Normalize and optionally deduplicate
3. For each address:
   - validate
   - query provider
   - analyze activity
   - classify dormancy
   - store result
4. Export aggregate results

---

## 15. Error Handling

### Error Types

- invalid input format
- unsupported address type
- HTTP timeout
- rate limit hit
- malformed provider response
- address not found
- partial history only

### Handling Strategy

- Invalid address -> mark result invalid, continue
- Transient API error -> retry with backoff
- Permanent API error -> record error, continue
- Partial history -> return uncertain result with note
- Output write failure -> fail fast with clear message

---

## 16. Logging

The system shall support structured logging.

### Logged Events

- input source loaded
- address validation result
- API request start/end
- retry attempts
- classification result
- export completion
- failures

### Log Levels

- DEBUG
- INFO
- WARNING
- ERROR

Sensitive information is minimal because the system only handles public addresses, but logs should still avoid storing excessive raw response bodies unless debug mode is enabled.

---

## 17. Configuration

The analyzer should support configuration via:

- CLI arguments
- environment variables
- optional config file in future versions

### Configurable Parameters

- API base URL
- timeout seconds
- retry count
- retry backoff
- dormancy cutoff date
- output format
- input column name
- deduplication flag
- max requests per second

---

## 18. Testing Strategy

### 18.1 Unit Tests

Test:

- address validation
- dormancy classification
- file loading
- CSV parsing
- export formatting
- provider response normalization

### 18.2 Integration Tests

Test:

- real or recorded API responses
- retry behavior
- malformed response handling
- end-to-end single-address analysis

### 18.3 Mocking Strategy

Use a mock provider for deterministic tests.

This allows:

- no live network dependency
- repeatable results
- safe CI execution

---

## 19. Performance Considerations

### Version 1 Expectations

- Suitable for tens to thousands of addresses
- Single-threaded by default
- Optional concurrency can be added later

### Future Performance Improvements

- async HTTP client
- bounded worker pool
- response caching
- incremental checkpointing for large batches

---

## 20. Limitations

- Dormancy is observational, not proof of loss
- Address activity may be incomplete depending on provider
- Large historical scans may be slow with free APIs
- Address-based analysis does not reveal wallet ownership
- Some addresses may be custodial or exchange-controlled

---

## 21. Security Considerations

Even though the tool is read-only, it should still be designed carefully.

### Security Requirements

- validate all input paths and filenames
- avoid arbitrary code execution
- avoid insecure deserialization
- use timeouts for all HTTP requests
- sanitize exported content where needed
- pin dependencies where practical

---

## 22. Privacy Considerations

The analyzer uses public blockchain data, but user-provided address lists may still be sensitive in context.

### Privacy Practices

- do not transmit addresses anywhere except configured provider APIs
- avoid unnecessary persistent storage
- allow local-only exports
- document that address sets may reveal research interests or holdings

---

## 23. Future Enhancements

### Planned Extensions

- Bech32 support
- multiple provider backends
- richer historical pagination
- SQLite result storage
- dashboard UI
- address tagging
- wallet-level aggregation when lawful and appropriate
- full-node integration for self-hosted analysis
- dormancy score instead of binary classification

### Explicitly Excluded Future Enhancements

- private key recovery from third-party addresses
- cryptographic attack tooling
- abandoned-fund acquisition workflows

---

## 24. Example Result

### JSON Example

```json
{
  "address": "1ExampleAddress...",
  "is_valid": true,
  "validation_error": null,
  "n_tx": 12,
  "total_received": 150000000,
  "total_sent": 100000000,
  "final_balance": 50000000,
  "first_seen": "2012-06-10T14:23:00Z",
  "last_activity": "2014-11-20T09:41:00Z",
  "dormant": true,
  "cutoff_date": "2016-03-31T00:00:00Z",
  "provider": "blockchain.com",
  "notes": null,
  "error": null
}
```

---

## 25. Example CLI Usage

```bash
python -m app.main --address 1BoatSLRHtKNngkdXEeobR76b53LETtpyT --cutoff 2016-03-31
```

```bash
python -m app.main --file addresses.txt --cutoff 2016-03-31 --output results.csv
```

```bash
python -m app.main --file addresses.csv --column btc_address --json results.json
```

---

## 26. Acceptance Criteria

The project will be considered acceptable for version 1 if it can:

1. Read a single address from CLI
2. Read multiple addresses from file
3. Validate legacy Bitcoin addresses
4. Query a blockchain data provider
5. Determine last known activity where data exists
6. Classify dormancy using a configurable cutoff date
7. Export results to CSV and JSON
8. Handle invalid addresses and API failures gracefully
9. Remain strictly read-only and analytics-only

---

## 27. Recommended Initial Milestones

### Milestone 1
- project skeleton
- CLI
- address validator
- result model

### Milestone 2
- blockchain API client
- normalization layer
- single-address analysis

### Milestone 3
- batch processing
- CSV/JSON export
- logging and retry support

### Milestone 4
- tests
- documentation
- packaging

---

## 28. Conclusion

The safe dormant-address analyzer is a legitimate blockchain analytics tool for studying inactivity patterns of public Bitcoin addresses. Its design must remain clearly separated from any attempt to derive private keys or access funds. The architecture proposed here emphasizes:

- safety
- correctness
- modularity
- transparency
- extensibility

This makes it appropriate for research and analytics while staying within ethical and technical boundaries.
