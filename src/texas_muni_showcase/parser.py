"""Deterministic parser for the repository's synthetic OS-like fixture."""

from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

from .models import BondRow, DealRecord, Evidence


class ParseError(ValueError):
    """Raised when a required source value cannot be parsed safely."""


_LABELS = {
    "PROJECT": "project",
    "ISSUER": "issuer",
    "LOCATION": "location",
    "DEVELOPER": "developer",
    "PRICING DATE": "pricing_date",
    "DELIVERY DATE": "delivery_date",
    "LOTS": "lots",
    "PFF PER LOT": "pff_per_lot",
    "DSRF": "dsrf",
    "NO PAYDOWN": "no_paydown",
}


def _decimal(value: str, field: str) -> Decimal:
    cleaned = value.replace("$", "").replace(",", "").replace("%", "").strip()
    try:
        return Decimal(cleaned)
    except InvalidOperation as exc:
        raise ParseError(f"Invalid numeric value for {field}: {value!r}") from exc


def _parse_date(value: str, field: str) -> date:
    try:
        return date.fromisoformat(value.strip())
    except ValueError as exc:
        raise ParseError(f"Invalid ISO date for {field}: {value!r}") from exc


def _parse_bool(value: str, field: str) -> bool:
    normalized = value.strip().lower()
    if normalized in {"yes", "true"}:
        return True
    if normalized in {"no", "false"}:
        return False
    raise ParseError(f"Invalid boolean for {field}: {value!r}")


def parse_official_statement(path: str | Path) -> DealRecord:
    """Parse a synthetic text document and retain evidence for every field."""

    source_path = Path(path)
    lines = source_path.read_text(encoding="utf-8").splitlines()
    values: dict[str, object] = {}
    evidence: dict[str, Evidence] = {}
    description: list[str] = []
    bonds: list[BondRow] = []
    section = "metadata"

    for line_number, raw_line in enumerate(lines, start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line == "[DESCRIPTION]":
            section = "description"
            continue
        if line == "[PRICING]":
            section = "pricing"
            continue

        item_evidence = Evidence(line_number=line_number, excerpt=line)
        if section == "metadata":
            if ":" not in line:
                raise ParseError(f"Expected LABEL: value on line {line_number}")
            label, raw_value = (part.strip() for part in line.split(":", 1))
            field = _LABELS.get(label)
            if field is None:
                raise ParseError(f"Unknown label {label!r} on line {line_number}")
            values[field] = raw_value
            evidence[field] = item_evidence
        elif section == "description":
            if not line.startswith("-"):
                raise ParseError(f"Expected a description bullet on line {line_number}")
            description.append(line.removeprefix("-").strip())
        else:
            if line.lower().startswith("par|"):
                continue
            parts = [part.strip() for part in line.split("|")]
            if len(parts) != 6:
                raise ParseError(f"Expected six pricing columns on line {line_number}")
            par, maturity, coupon, price, bond_yield, mmd = parts
            bonds.append(
                BondRow(
                    par=int(_decimal(par, "par")),
                    maturity=_parse_date(maturity, "maturity"),
                    coupon_pct=_decimal(coupon, "coupon"),
                    price=_decimal(price, "price"),
                    yield_pct=_decimal(bond_yield, "yield"),
                    mmd_pct=_decimal(mmd, "mmd"),
                    evidence=item_evidence,
                )
            )

    missing = sorted(set(_LABELS.values()) - values.keys())
    if missing:
        raise ParseError(f"Missing required fields: {', '.join(missing)}")
    if not description:
        raise ParseError("Missing description bullets")
    if not bonds:
        raise ParseError("Missing pricing rows")

    return DealRecord(
        project=str(values["project"]),
        issuer=str(values["issuer"]),
        location=str(values["location"]),
        developer=str(values["developer"]),
        pricing_date=_parse_date(str(values["pricing_date"]), "pricing_date"),
        delivery_date=_parse_date(str(values["delivery_date"]), "delivery_date"),
        lots=int(_decimal(str(values["lots"]), "lots")),
        pff_per_lot=_decimal(str(values["pff_per_lot"]), "pff_per_lot"),
        dsrf=_decimal(str(values["dsrf"]), "dsrf"),
        description=tuple(description),
        no_paydown=_parse_bool(str(values["no_paydown"]), "no_paydown"),
        bonds=tuple(bonds),
        evidence=evidence,
    )
