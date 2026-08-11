# Architecture

The public showcase condenses the production-inspired workflow into four auditable stages:

1. **Parse** — deterministically read known labels and pricing rows.
2. **Retain evidence** — store a line number and excerpt beside every extracted source value.
3. **Validate** — collect all data-quality issues and fail closed before export.
4. **Export** — calculate derived values and write a stable, reviewable schema.

```mermaid
flowchart TD
    S["Synthetic source text"] --> P["Parser"]
    P --> R["Typed deal record"]
    P --> E["Line evidence"]
    R --> V["Validation gates"]
    E --> V
    V -->|pass| C["Calculated fields"]
    V -->|fail| Q["Review queue"]
    C --> X["13-column CSV export"]
```

## Public/private boundary

The private project handled PDFs, OCR, a review application, databases, AI-assisted narrative fields, historical answer keys, and exact Excel formatting. Those systems and their source material are not copied here. This repository keeps only a compact example of the design principles that made the delivery auditable.

## Why deterministic first
Pricing tables and explicit cover fields are structured enough to parse with deterministic rules. That produces repeatable results, clearer failure modes, and exact source pointers. Ambiguous narrative fields belong behind review gates rather than being silently accepted.
