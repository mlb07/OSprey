"""Stable public export contract for reviewed pricing comps."""

from __future__ import annotations

import csv
from decimal import Decimal
from pathlib import Path

from .models import DealRecord
from .validation import validate_deal


FIELDNAMES = (
    "Project / Issuer",
    "Date",
    "Par",
    "Mat.",
    "CPN",
    "Price",
    "Yield",
    "MMD",
    "Spread",
    "Description",
    "Debt/Lot",
    "PFF",
    "DSRF",
)


def _money(value: Decimal | int) -> str:
    return f"${Decimal(value):,.2f}"


def _pct(value: Decimal) -> str:
    return f"{value:.3f}%"


def build_export_rows(deal: DealRecord) -> list[dict[str, str]]:
    """Build rows only after all validation gates pass."""

    validate_deal(deal)
    identity = " | ".join((deal.project, deal.issuer, deal.location, deal.developer))
    description = " | ".join(deal.description)
    if deal.no_paydown:
        description = f"{description} | NO PAYDOWN"

    rows: list[dict[str, str]] = []
    for bond in deal.bonds:
        rows.append(
            {
                "Project / Issuer": identity,
                # Pricing date is deliberate: delivery/settlement is a separate field.
                "Date": deal.pricing_date.isoformat(),
                "Par": _money(bond.par),
                "Mat.": bond.maturity.isoformat(),
                "CPN": _pct(bond.coupon_pct),
                "Price": f"{bond.price:.2f}",
                "Yield": _pct(bond.yield_pct),
                "MMD": _pct(bond.mmd_pct),
                "Spread": _pct(bond.spread_pct),
                "Description": description,
                "Debt/Lot": _money(deal.debt_per_lot),
                "PFF": _money(deal.pff_per_lot),
                "DSRF": _money(deal.dsrf),
            }
        )
    return rows


def write_csv(deal: DealRecord, output_path: str | Path) -> Path:
    output = Path(output_path)
    with output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDNAMES, lineterminator="\n")
        writer.writeheader()
        writer.writerows(build_export_rows(deal))
    return output
