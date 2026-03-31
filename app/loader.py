from __future__ import annotations

import csv
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def load_addresses(
    source: str,
    column: str | None = None,
    deduplicate: bool = True,
) -> list[str]:
    """Load Bitcoin addresses from a .txt or .csv file.

    For CSV files, ``column`` must be provided to identify the address field.
    Blank lines and surrounding whitespace are ignored.
    Duplicate addresses are removed by default while preserving order.
    """
    path = Path(source)
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {source}")

    if path.suffix.lower() == ".csv":
        if not column:
            raise ValueError("CSV input requires --column to be specified")
        with path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames and column not in reader.fieldnames:
                raise ValueError(
                    f"Column {column!r} not found in CSV. "
                    f"Available columns: {list(reader.fieldnames)}"
                )
            values = [
                row[column].strip()
                for row in reader
                if row.get(column) and row[column].strip()
            ]
    else:
        with path.open("r", encoding="utf-8") as handle:
            values = [line.strip() for line in handle if line.strip()]

    logger.debug("Loaded %d address(es) from %s", len(values), source)

    if deduplicate:
        seen: set[str] = set()
        unique: list[str] = []
        for value in values:
            if value not in seen:
                seen.add(value)
                unique.append(value)
        removed = len(values) - len(unique)
        if removed:
            logger.debug("Removed %d duplicate address(es)", removed)
        return unique

    return values
