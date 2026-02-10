# Age Resolution Rules

This file is the single source of truth for age-range semantics and milestone
filename rules.

## Boundary Semantics
- Age ranges use **inclusive lower bound** and **exclusive upper bound**.
- Formal rule: a document with range `min-max` applies when `min <= age_months < max`.

Boundary examples with existing ranges:
- `2` months maps to `2-4` (not `0-2`)
- `4` months maps to `4-6` (not `2-4`)
- `6` months maps to `6-9` (not `4-6`)

## Canonical Filename Format
- Milestone documents must use this pattern:
  - `<sequence>_<slug>_<min>-<max>_months.txt`
- Example:
  - `02_early_infancy_2-4_months.txt`

Field rules:
- `sequence`: integer (zero-padded allowed), used for deterministic ordering.
- `slug`: lowercase words joined by underscores.
- `min` / `max`: integer month bounds, where `max` must be strictly greater than `min`.

## Parser Contract
- Parser accepts either a full path or a basename.
- Parser validates the full filename shape and bound ordering.
- Invalid filenames raise `ValueError` with a clear message.

## How To Add A New Milestone Document
- Use filename format: `<sequence>_<slug>_<min>-<max>_months.txt`.
- Keep `slug` lowercase with underscores only.
- Use integer month bounds and ensure `max > min`.
- Ensure ranges do not overlap existing ranges unintentionally.
- Add/adjust tests for boundary behavior when introducing a new boundary.
