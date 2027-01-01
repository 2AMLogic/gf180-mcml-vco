# spec/

The target specification is [`target-spec.md`](target-spec.md). Every row that
needs a justification has a decision record under
[`decision-records/`](decision-records/), and the table in `target-spec.md`
names the record beside its row.

## Rules

- **A change to a row or a bound goes through a decision record.** A pull
  request that edits `target-spec.md` adds or changes a record that says what
  changed and why. A record is never rewritten once it is binding; a later
  record supersedes it and says so.
- **Every row traces to a recorded result or is marked as not yet
  evidenced.** A number with no recorded result and no written derivation
  behind it does not go in the table.
- **No bound without a check.** Each row names the bench and the issue that
  check it. A bound no bench can measure is not set.
- **A row is a target, not a result.** That the design meets a row is claimed
  only by an evidence record under `sim/` or `layout/` that states its
  corner, supply, tail current, coarse code, measurement window and maximum
  time step.
- **A binding row is not relaxed to make a result pass.** A row the design
  misses stays in the table with the shortfall recorded against it; changing
  it needs a new record.

## Status of a row

- `proposed` — written down with its justification; not yet binding.
- `RATIFIED` — binding on design work; changing it needs a new record.
- `superseded` — replaced by a later record and kept for history.

A row stops being proposed through the route the repository's `CLAUDE.md`
describes: a separate EE review and a separate market review of the pull
request that marks the rows, each recorded against that pull request's
current head, then the operator's ratification. A push to that pull request
after a review starts the reviews over.

## Decision records

[`decision-records/TEMPLATE.md`](decision-records/TEMPLATE.md) is the
pattern: one decision per record, numbered `DR-NNN` in the order they are
opened. A record's number is its stable identifier; issues and evidence
records cite it as `DR-NNN`, never by its title.

| Record | Subject | Row |
|---|---|---|
| [DR-001](decision-records/DR-001-process-and-device-set.md) | Process and device set | 0 |
| [DR-002](decision-records/DR-002-supply-range-from-corner-evidence.md) | Supply range, set from corner evidence | 1 |
| [DR-003](decision-records/DR-003-temperature-envelope-and-corner-set.md) | Temperature envelope and corner set | 2 |
| [DR-004](decision-records/DR-004-top-oscillation-frequency.md) | Top oscillation frequency | 3 |
| [DR-005](decision-records/DR-005-tuning-continuity.md) | Tuning continuity | 4 |
| [DR-006](decision-records/DR-006-tuning-slope.md) | Tuning slope | 5 |
| [DR-007](decision-records/DR-007-outputs.md) | Outputs | 6 |
| [DR-008](decision-records/DR-008-device-stress.md) | Device stress | 7 |
| [DR-009](decision-records/DR-009-area.md) | Area | 8 |
| [DR-010](decision-records/DR-010-no-jitter-or-phase-noise-row.md) | No period-jitter or phase-noise row | none |
| [DR-011](decision-records/DR-011-evidence-read-into-the-rows.md) | Evidence of record and qualification checks | 0–8 |
| [DR-012](decision-records/DR-012-start-up-row-owed.md) | A start-up row is owed | none |
| [DR-013](decision-records/DR-013-temperature-and-stress-evidence.md) | Device temperature ratings and stress at the extracted row 3 settings | 2, 7 |

## Evidence

Recorded results live with the bench that produced them: simulation records
under `sim/`, layout reports under `layout/`. They are append-only. A result
is not superseded by deletion; it is superseded by a later record that says
why.
