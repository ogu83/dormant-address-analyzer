from __future__ import annotations

import logging
import sys
from datetime import datetime, timezone

from app.analyzer import AddressAnalyzer
from app.api.blockchain_info import BlockchainInfoProvider
from app.cli import build_parser
from app.config import AppConfig
from app.exporter import export_csv, export_json, print_table
from app.loader import load_addresses
from app.logger import configure_logging

logger = logging.getLogger(__name__)


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    configure_logging(verbose=args.verbose)

    try:
        cutoff_date = datetime.strptime(args.cutoff, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except ValueError:
        parser.error(f"Invalid cutoff date {args.cutoff!r}. Expected YYYY-MM-DD.")

    config = AppConfig()
    provider = BlockchainInfoProvider(
        base_url=config.api_base_url,
        timeout_seconds=config.timeout_seconds,
        retry_count=config.retry_count,
        retry_backoff_seconds=config.retry_backoff_seconds,
    )
    analyzer = AddressAnalyzer(provider)

    if args.address:
        addresses = [args.address]
    else:
        try:
            addresses = load_addresses(
                args.file,
                column=args.column,
                deduplicate=not args.no_dedup,
            )
        except (FileNotFoundError, ValueError) as exc:
            logger.error("%s", exc)
            sys.exit(1)

    if not addresses:
        logger.warning("No addresses to analyze.")
        sys.exit(0)

    logger.info("Analyzing %d address(es) with cutoff %s…", len(addresses), args.cutoff)

    results = []
    for address in addresses:
        result = analyzer.analyze(address, cutoff_date)
        results.append(result)

    print_table(results)

    if args.json:
        try:
            export_json(results, args.json)
        except OSError as exc:
            logger.error("Failed to write JSON: %s", exc)
            sys.exit(1)

    if args.output:
        try:
            export_csv(results, args.output)
        except OSError as exc:
            logger.error("Failed to write CSV: %s", exc)
            sys.exit(1)

    dormant_count = sum(1 for r in results if r.dormant is True)
    active_count = sum(1 for r in results if r.dormant is False)
    unknown_count = sum(1 for r in results if r.dormant is None)
    invalid_count = sum(1 for r in results if not r.is_valid)

    logger.info(
        "Done. dormant=%d active=%d unknown=%d invalid=%d",
        dormant_count, active_count, unknown_count, invalid_count,
    )


if __name__ == "__main__":
    main()
