import argparse


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dormant-analyzer",
        description="Read-only Bitcoin dormant-address analyzer.",
        epilog=(
            "DISCLAIMER: Dormant does not mean abandoned or ownerless. "
            "Bitcoin addresses cannot be reversed into private keys."
        ),
    )

    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--address", metavar="ADDR", help="Single Bitcoin address to analyze")
    source.add_argument("--file", metavar="PATH", help="Path to .txt or .csv file of addresses")

    parser.add_argument("--column", metavar="COL", help="CSV column name containing addresses")
    parser.add_argument(
        "--cutoff",
        required=True,
        metavar="YYYY-MM-DD",
        help="Dormancy cutoff date; addresses with no activity after this date are dormant",
    )
    parser.add_argument("--output", metavar="PATH", help="Write results to this CSV file")
    parser.add_argument("--json", metavar="PATH", help="Write results to this JSON file")
    parser.add_argument(
        "--no-dedup",
        action="store_true",
        default=False,
        help="Disable deduplication of addresses from file input",
    )
    parser.add_argument(
        "--verbose", "-v", action="store_true", default=False, help="Enable DEBUG logging"
    )

    return parser
