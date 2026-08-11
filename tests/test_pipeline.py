from __future__ import annotations

import csv
from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest

from texas_muni_showcase.exporter import FIELDNAMES, build_export_rows, write_csv
from texas_muni_showcase.parser import parse_official_statement
from texas_muni_showcase.validation import ValidationError, validate_deal


ROOT = Path(__file__).parents[1]
SOURCE = ROOT / "examples" / "synthetic_official_statement.txt"
EXPECTED = ROOT / "examples" / "synthetic_pricing_comps.csv"


def test_parser_keeps_pricing_and_delivery_dates_distinct() -> None:
    deal = parse_official_statement(SOURCE)

    assert deal.pricing_date == date(2026, 3, 12)
    assert deal.delivery_date == date(2026, 4, 2)
    assert deal.evidence["pricing_date"].excerpt == "PRICING DATE: 2026-03-12"
    assert deal.evidence["delivery_date"].excerpt == "DELIVERY DATE: 2026-04-02"


def test_calculations_and_export_date() -> None:
    deal = validate_deal(parse_official_statement(SOURCE))
    rows = build_export_rows(deal)

    assert deal.total_par == 17_400_000
    assert str(deal.debt_per_lot) == "72500.00"
    assert [row["Spread"] for row in rows] == ["1.480%", "1.460%", "1.510%"]
    assert {row["Date"] for row in rows} == {"2026-03-12"}
    assert tuple(rows[0]) == FIELDNAMES


def test_export_matches_reviewed_fictional_fixture(tmp_path: Path) -> None:
    deal = parse_official_statement(SOURCE)
    actual = write_csv(deal, tmp_path / "actual.csv")

    assert actual.read_bytes() == EXPECTED.read_bytes()
    with actual.open(newline="", encoding="utf-8") as handle:
        assert len(list(csv.DictReader(handle))) == 3


def test_invalid_chronology_fails_closed() -> None:
    deal = parse_official_statement(SOURCE)
    invalid = replace(deal, delivery_date=date(2026, 3, 1))

    with pytest.raises(ValidationError, match="cannot precede pricing_date"):
        validate_deal(invalid)
