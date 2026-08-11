"""Typed records used by the extraction and review pipeline."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class Evidence:
    """A compact source pointer retained with an extracted value."""

    line_number: int
    excerpt: str


@dataclass(frozen=True)
class BondRow:
    par: int
    maturity: date
    coupon_pct: Decimal
    price: Decimal
    yield_pct: Decimal
    mmd_pct: Decimal
    evidence: Evidence

    @property
    def spread_pct(self) -> Decimal:
        """Return yield less MMD, expressed in percentage points."""

        return (self.yield_pct - self.mmd_pct).quantize(Decimal("0.001"))


@dataclass(frozen=True)
class DealRecord:
    project: str
    issuer: str
    location: str
    developer: str
    pricing_date: date
    delivery_date: date
    lots: int
    pff_per_lot: Decimal
    dsrf: Decimal
    description: tuple[str, ...]
    no_paydown: bool
    bonds: tuple[BondRow, ...]
    evidence: dict[str, Evidence]

    @property
    def total_par(self) -> int:
        return sum(row.par for row in self.bonds)

    @property
    def debt_per_lot(self) -> Decimal:
        return (Decimal(self.total_par) / Decimal(self.lots)).quantize(Decimal("0.01"))
