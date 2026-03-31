from __future__ import annotations

import csv
import json
import logging
from dataclasses import asdict
from pathlib import Path

from app.models import AddressAnalysisResult

logger = logging.getLogger(__name__)

_COLUMNS = [
    "address",
    "is_valid",
    "validation_error",
    "n_tx",
    "total_received",
    "total_sent",
    "final_balance",
    "first_seen",
    "last_activity",
    "dormant",
    "cutoff_date",
    "provider",
    "notes",
    "error",
]


def export_json(results: list[AddressAnalysisResult], output_path: str) -> None:
    path = Path(output_path)
    payload = [asdict(r) for r in results]
    path.write_text(json.dumps(payload, default=str, indent=2), encoding="utf-8")
    logger.info("JSON results written to %s", output_path)


def export_csv(results: list[AddressAnalysisResult], output_path: str) -> None:
    path = Path(output_path)
    rows = [asdict(r) for r in results]
    if not rows:
        path.write_text("", encoding="utf-8")
        logger.info("No results to write to %s", output_path)
        return

    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    logger.info("CSV results written to %s (%d rows)", output_path, len(rows))


def print_table(results: list[AddressAnalysisResult]) -> None:
    """Print a human-readable summary table to stdout."""
    if not results:
        print("No results.")
        return

    header = f"{'ADDRESS':<36} {'VALID':<6} {'TXS':>6} {'BALANCE':>12} {'LAST ACTIVITY':<22} {'DORMANT':<8} NOTES"
    print(header)
    print("-" * len(header))

    for r in results:
        addr = r.address[:34]
        valid = "yes" if r.is_valid else "no"
        txs = str(r.n_tx) if r.n_tx is not None else "-"
        balance = str(r.final_balance) if r.final_balance is not None else "-"
        last = r.last_activity.strftime("%Y-%m-%d %H:%M UTC") if r.last_activity else "-"

        if r.dormant is True:
            dormant = "DORMANT"
        elif r.dormant is False:
            dormant = "active"
        else:
            dormant = "unknown"

        notes = r.notes or r.validation_error or r.error or ""
        print(f"{addr:<36} {valid:<6} {txs:>6} {balance:>12} {last:<22} {dormant:<8} {notes}")
