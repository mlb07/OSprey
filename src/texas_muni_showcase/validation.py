"""Fail-closed data-quality gates for extracted deal records."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from .models import DealRecord


@dataclass(frozen=True)
class ValidationIssue:
    field: str
    message: str


class ValidationError(ValueError):
    def __init__(self, issues: tuple[ValidationIssue, ...]):
        self.issues = issues
        detail = "; ".join(f"{issue.field}: {issue.message}" for issue in issues)
        super().__init__(detail)


def collect_issues(deal: DealRecord) -> tuple[ValidationIssue, ...]:
    issues: list[ValidationIssue] = []

    required_evidence = {
        "project",
        "issuer",
        "location",
        "developer",
        "pricing_date",
        "delivery_date",
        "lots",
        "pff_per_lot",
        "dsrf",
        "no_paydown",
    }
    missing_evidence = sorted(required_evidence - deal.evidence.keys())
    for field in missing_evidence:
        issues.append(ValidationIssue(field, "missing source evidence"))

    if deal.delivery_date < deal.pricing_date:
        issues.append(ValidationIssue("delivery_date", "cannot precede pricing_date"))
    if deal.lots <= 0:
        issues.append(ValidationIssue("lots", "must be positive"))
    if deal.total_par <= 0:
        issues.append(ValidationIssue("par", "total par must be positive"))
    if deal.pff_per_lot < 0 or deal.dsrf < 0:
        issues.append(ValidationIssue("financials", "PFF and DSRF cannot be negative"))

    maturities = [row.maturity for row in deal.bonds]
    if maturities != sorted(maturities):
        issues.append(ValidationIssue("maturity", "rows must be ordered by maturity"))
    if len(maturities) != len(set(maturities)):
        issues.append(ValidationIssue("maturity", "duplicate maturities require review"))

    for index, row in enumerate(deal.bonds, start=1):
        field = f"bonds[{index}]"
        if row.par <= 0:
            issues.append(ValidationIssue(field, "par must be positive"))
        if not Decimal("50") <= row.price <= Decimal("150"):
            issues.append(ValidationIssue(field, "price is outside the review range"))
        for label, value in (
            ("coupon", row.coupon_pct),
            ("yield", row.yield_pct),
            ("mmd", row.mmd_pct),
        ):
            if not Decimal("0") <= value <= Decimal("20"):
                issues.append(ValidationIssue(field, f"{label} is outside the review range"))

    return tuple(issues)


def validate_deal(deal: DealRecord) -> DealRecord:
    """Return the deal if valid; otherwise raise one complete issue report."""

    issues = collect_issues(deal)
    if issues:
        raise ValidationError(issues)
    return deal
