# Safe Dormant-Address Analyzer in Python
**Implementation Plan**

## 1. Objective

Build a read-only Python command-line tool that analyzes public Bitcoin addresses and classifies them as dormant based on a configurable inactivity cutoff date.

## 2. Guiding Principles

- Strictly read-only analytics
- Modular architecture
- Provider abstraction for future API changes
- Graceful handling of rate limits and partial data
- Deterministic tests with mock providers

## 3. Delivery Phases

### Phase 1: Project Bootstrap

#### Tasks
- Initialize repository structure
- Create `pyproject.toml`
- Add dependency management
- Set up linting and formatting
- Add basic README

#### Deliverables
- runnable project skeleton
- pinned dependencies
- standard developer commands

### Phase 2: Core Domain Models

#### Tasks
- Implement result dataclasses
- Implement normalized provider models
- Add serialization helpers

#### Deliverables
- `models.py`
- initial unit tests for serialization and defaults

### Phase 3: CLI and Configuration

#### Tasks
- Build argument parser
- Support single address mode
- Support file input mode
- Parse cutoff date
- Support output options for CSV and JSON
- Add environment-variable-based config overrides

#### Deliverables
- `cli.py`
- `config.py`
- tests for argument parsing and validation

### Phase 4: Address Validation

#### Tasks
- Implement Base58Check validator
- Support legacy address prefixes (`1`, `3`)
- Return clear validation errors
- Keep Bech32 as a later enhancement unless explicitly added in v1

#### Deliverables
- `validator.py`
- validator unit tests with valid and invalid samples

### Phase 5: Input Loading

#### Tasks
- Add plain text file loader
- Add CSV loader with configurable column name
- Strip whitespace and skip blanks
- Support optional deduplication

#### Deliverables
- `loader.py`
- tests for txt/csv loading behavior

### Phase 6: Provider Abstraction

#### Tasks
- Define provider protocol/base class
- Define normalized provider response model
- Isolate all HTTP logic behind provider adapter

#### Deliverables
- `api/base.py`
- provider contract tests

### Phase 7: Blockchain Provider Integration

#### Tasks
- Implement Blockchain.com-based provider adapter
- Fetch address summary and transactions
- Normalize response into internal model
- Handle pagination or document v1 limitations
- Add timeout, retry, and backoff behavior

#### Deliverables
- `api/blockchain_info.py`
- mocked integration tests

### Phase 8: Analysis Engine

#### Tasks
- Map provider data into analysis results
- Compute first seen date and last activity date when possible
- Mark unknown or partial states explicitly
- Attach notes for incomplete history

#### Deliverables
- `analyzer.py`
- unit and integration tests

### Phase 9: Dormancy Classification

#### Tasks
- Implement cutoff-date-based dormant flag logic
- Support uncertain status when data is incomplete
- Keep rule logic isolated and testable

#### Deliverables
- `classifier.py`
- rule tests

### Phase 10: Exporters

#### Tasks
- Add console rendering
- Add CSV export
- Add JSON export
- Preserve errors and notes in exports

#### Deliverables
- `exporter.py`
- exporter tests

### Phase 11: Logging and Observability

#### Tasks
- Configure structured logging
- Log retries, failures, and summary stats
- Add verbose/debug mode

#### Deliverables
- `logger.py`
- basic runtime diagnostics

### Phase 12: End-to-End Assembly

#### Tasks
- Wire CLI to loader, validator, analyzer, and exporter
- Ensure partial failures do not stop the whole batch
- Add summary counts at the end of a run

#### Deliverables
- `main.py`
- end-to-end smoke tests

### Phase 13: Test Hardening

#### Tasks
- Add coverage for retry logic
- Add malformed provider response cases
- Add snapshot-style output tests where useful
- Add mock provider for deterministic CI runs

#### Deliverables
- stable CI-ready test suite

### Phase 14: Documentation and Packaging

#### Tasks
- Finalize README
- Add examples and usage docs
- Add architecture notes
- Prepare package metadata

#### Deliverables
- installable package
- contributor-ready documentation

## 4. Recommended File-by-File Order

1. `models.py`
2. `classifier.py`
3. `validator.py`
4. `loader.py`
5. `config.py`
6. `cli.py`
7. `api/base.py`
8. `api/blockchain_info.py`
9. `analyzer.py`
10. `exporter.py`
11. `logger.py`
12. `main.py`
13. tests

## 5. Suggested Milestones

### Milestone A: Single Address MVP
- CLI accepts `--address`
- validates address
- queries provider
- computes last activity
- prints result

### Milestone B: Batch Processing
- supports txt and csv input
- exports csv/json
- handles invalid rows gracefully

### Milestone C: Production Readiness
- retries, logging, tests, docs
- provider abstraction finalized
- packaging complete

## 6. Risks and Mitigations

### Risk: Provider schema changes
**Mitigation:** keep all parsing inside a dedicated adapter and validate fields defensively.

### Risk: Free API limitations or rate limiting
**Mitigation:** add backoff, request throttling, and provider abstraction for later swaps.

### Risk: Misleading dormancy conclusions
**Mitigation:** label output as observational, not proof of loss or abandonment.

### Risk: Large batch instability
**Mitigation:** process incrementally, continue on failure, and add checkpoint/export options later.

## 7. Definition of Done for v1

Version 1 is complete when the tool can:

- read a single address or a file of addresses
- validate legacy addresses
- query the configured provider safely
- determine last known activity when data is available
- classify dormancy using a supplied cutoff date
- export CSV and JSON results
- log failures without crashing the whole run
- pass automated unit tests for core logic

## 8. Next Step After This Plan

Start with `models.py`, `validator.py`, and `classifier.py` first, because they define the contract for everything else and are easy to test before integrating any network calls.
