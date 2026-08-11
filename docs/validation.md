# Validation Contract

The exporter refuses to create rows until the complete deal passes these checks:

- required metadata has source evidence;
- delivery does not precede pricing;
- lot count and par values are positive;
- maturities are unique and chronological;
- price, coupon, yield, and MMD fall inside explicit review ranges; and
- PFF and DSRF are nonnegative.

## Date semantics

Municipal bond documents may list both a pricing date and a settlement/delivery date. They are not interchangeable. In this comp format, `Date` maps to `pricing_date`; `delivery_date` remains available for validation and review.

## Calculations

For each maturity row:

```text
spread = yield - MMD
```

For the deal:

```text
debt per lot = total par / lot count
```

Decimal arithmetic is used so financial values do not inherit binary floating-point noise.
