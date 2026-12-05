# DR-000: <short title>

<!--
Copy this file to spec/decision-records/DR-NNN-<slug>.md and fill it in.

NNN is zero-padded to three digits (DR-001, DR-002, ...). Take the next
unused number when the pull request is opened, and re-check after a rebase:
two records must never share a number. DR-NNN is the record's stable
identifier. Cite it from issues and from evidence records as "DR-NNN", never
by the title, so the reference survives a reworded title.

One decision per record. Keep it to one page. A record is required for every
change to ../target-spec.md (see ../README.md).

Lifecycle of the Status field. The record that replaces a decision updates the field of the record it replaces:
  - `proposed`              drafted; not yet binding on design work.
  - `ratified`              binding; design and simulation work may rely on it.
  - `superseded by DR-NNN`  no longer binding; DR-NNN replaces it.

Never rewrite a record that has become binding, not even to correct it.
Write a new record whose Context says what it revises, and point the old
record's Status field at the new one.
-->

- **Status: proposed**
- **Date**: YYYY-MM-DD
- **Decided by**: <name / role>
- **Supersedes**: none, or DR-NNN
- **Row**: <the row number and parameter in ../target-spec.md, or "none">

## Context

What forced the decision: the constraint, the measurement or the open
question. Link the issue, and the evidence records under `sim/` or
`layout/` that the decision rests on. A fact that can change (a count, a
version, the state of a file) carries the date and the commit it was
checked at.

## Decision

The decision, stated as the exact wording a row carries or as the approach
now fixed. Specific enough that design work can lock to it without asking.

## Alternatives considered

- **<alternative>** — why it was not chosen.

## Consequences

What follows, good and bad: which benches and corner sets change, what work
is invalidated, what remains open.
