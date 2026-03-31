# Safe Dormant-Address Analyzer in Python
**Folder Structure**

## 1. Proposed Repository Layout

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
├── tests/
│   ├── __init__.py
│   ├── test_cli.py
│   ├── test_config.py
│   ├── test_validator.py
│   ├── test_loader.py
│   ├── test_classifier.py
│   ├── test_analyzer.py
│   ├── test_exporter.py
│   └── api/
│       ├── __init__.py
│       └── test_blockchain_info.py
├── sample_data/
│   ├── addresses.txt
│   └── addresses.csv
├── docs/
│   ├── design.md
│   ├── implementation-plan.md
│   └── folder-structure.md
├── requirements.txt
├── pyproject.toml
├── README.md
└── .gitignore
```

## 2. Directory Responsibilities

### `app/`
Contains all runtime application code.

### `app/api/`
Contains provider abstractions and concrete blockchain API clients.

### `tests/`
Contains automated tests organized roughly in parallel with the application modules.

### `tests/api/`
Contains provider-specific tests for response parsing, retries, and normalization.

### `sample_data/`
Contains example input files for manual testing and demos.

### `docs/`
Contains project documentation and design material.

## 3. Module Responsibilities

### `main.py`
Entry point that orchestrates CLI parsing, analysis execution, and export.

### `cli.py`
Defines command-line arguments and input validation rules.

### `config.py`
Loads runtime configuration from CLI values, defaults, and optional environment variables.

### `logger.py`
Configures logging format, levels, and structured messages.

### `models.py`
Defines internal dataclasses and normalized data contracts.

### `validator.py`
Validates Bitcoin address syntax and checksum rules.

### `loader.py`
Loads addresses from text or CSV sources.

### `analyzer.py`
Coordinates provider calls, extracts activity timestamps, and builds result objects.

### `classifier.py`
Applies dormancy rules based on cutoff dates and available activity data.

### `exporter.py`
Exports results to console, CSV, or JSON.

### `api/base.py`
Defines shared provider interfaces and common provider utilities.

### `api/blockchain_info.py`
Implements the first real data provider adapter.

### `api/mock_provider.py`
Provides deterministic fake responses for tests and local development.

## 4. Why This Structure Works

- separates domain logic from API integration
- keeps CLI concerns isolated from analysis logic
- makes testing straightforward
- supports future provider backends without major refactoring
- allows packaging as a reusable Python module

## 5. Future Optional Additions

You may later add:

```text
├── app/cache/
│   └── response_cache.py
├── app/db/
│   └── sqlite_store.py
├── app/reporting/
│   └── html_report.py
├── scripts/
│   └── run_sample.sh
└── .github/
    └── workflows/
        └── ci.yml
```

## 6. Recommended Naming Convention

- keep modules singular when each file represents one concern
- use snake_case for files
- keep provider names explicit and adapter-focused
- mirror application modules in the `tests/` directory where practical
