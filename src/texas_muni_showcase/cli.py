"""Command-line entry point for the synthetic end-to-end demonstration."""

from __future__ import annotations

import argparse
from pathlib import Path

from .exporter import write_csv
from .parser import parse_official_statement
from .validation import validate_deal


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Synthetic OS-like text input")
    parser.add_argument("--output", type=Path, required=True, help="Destination CSV")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    deal = validate_deal(parse_official_statement(args.source))
    output = write_csv(deal, args.output)
    print(f"Validated 1 synthetic deal with {len(deal.bonds)} maturity rows.")
    print(f"Pricing date: {deal.pricing_date} | Delivery date: {deal.delivery_date}")
    print(f"Wrote {output}")


if __name__ == "__main__":
    main()
