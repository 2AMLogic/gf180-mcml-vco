# gf180-mcml-vco — agent instructions

Open-source canary block: an MCML ring VCO on the gf180mcu PDK,
designed and verified by AI agents — an **analog** block.

- **PDK**: gf180mcu (open PDK).
  Schematics in xschem, simulation in ngspice.
  Layout, DRC, and LVS go through klayout-tools (`klt`).
- **Friction protocol (the canary's job)**: every time klayout-tools is
  awkward, missing a capability, or wrong for what you need, file an issue at
  `2AMLogic/klayout-tools` describing the tool gap generically — that tracker is
  scoped to the tool, so keep design-specific detail (spec values, this repo's
  content) out of it and describe the gap, not the design.
- **Verification is the product**: no claim without a testbench. Recorded
  results are append-only evidence; a result is not superseded by deletion, it
  is superseded by a later record that says why.
- Spec changes go through `spec/` with a decision record. Agents do not relax
  the ratified spec to make a result pass.
- **Ratification is a merged PR, and the status line merges with it.**
  Open the record's PR with `Status: proposed`. When ready, set
  `Status: RATIFIED` or mark only the ratified rows for a partial ratification.
  Push the status change in the ratifying PR before requesting any review.
  A change to a spec row or bound needs an EE review and a market review; a
  process record (no spec row or bound) needs only the EE review, and a record
  whose classification is unclear gets both. The reviewers must be distinct,
  and neither may have authored the PR or the design. They follow
  centrally pinned instructions and record their reviews against that head.
  Once the operator ratifies and `2am/ratification` turns green, merge that
  head. If you push again, repeat the reviews that apply on the new head
  before the operator ratifies it. Keep reviewer files out of this repo.

- **Scope discipline: the frequency is only the frequency at the worst corner,
  on the extracted netlist.** The easy mistake here is quoting a
  typical-corner, schematic-level top frequency. Every frequency claim states
  its transistor corner, resistor corner, temperature, supply, tail current,
  load code and whether the netlist is schematic or extracted. A point counts
  as oscillating only with its sustained differential amplitude recorded; a
  decaying ring-down is not an oscillation. Every simulation checks every node
  against its device's rated Vds/Vgs/Vdb, transients included. Frequency is
  measured from averaged zero-crossing periods after start-up, and each record
  states the measurement window and the time-step limit.
- **`upstream/` is vendored and read-only.** It holds the upstream author's
  files at a pinned commit. Never edit them; changes to the design go in
  `design/` and `layout/`, and a newer upstream revision arrives as a new
  pinned copy with its provenance updated. Keep the upstream attribution.
- This repo is public: do not reference private repositories or describe
  downstream product applications. The only framing is the generic one: a
  quadrature clock source for multi-gigabit serial links.

## Harness bootstrap

Copy the analog harness pattern of
[`gf180-pll`](https://github.com/2AMLogic/gf180-pll) (a ring-oscillator PLL
with oscillator-frequency, period-jitter and supply-sensitivity benches over
the PVT corner matrix): it supplies the **oscillator testbench half**.
[`gf180-ldo`](https://github.com/2AMLogic/gf180-ldo) supplies the
**PVT-corner reporting half**. The upstream testbench under `upstream/` was
written for Xyce; the benches here run in ngspice.

## Direction

Where this project is going, and what is next, is in [`ROADMAP.md`](ROADMAP.md).
Read it before proposing or planning work. `WORK_PLAN.md` is a generated
snapshot of the tracker, not direction.

<!-- BEGIN LOOM ORCHESTRATION -->
This repository uses [Loom](https://github.com/2AMLogic/loom) for AI-powered development orchestration — see the Loom repository for the full guide (roles, labels, worktrees, configuration). When installed, Loom also writes a locally-substituted copy of that guide to `.loom/CLAUDE.md`.

Work is coordinated through `loom:` labels on issues and pull requests, and the same roles run either under `loom-daemon` or by hand in an attended session — daemon mode is optional. Create the labels once with `.loom/scripts/sync-labels.sh` (an install ships `.github/labels.yml` but does not create the labels on the forge). A pull request ready for review carries `loom:review-requested`; Judge reviews it and applies `loom:pr` (approved) or `loom:changes-requested`; Doctor fixes a `loom:changes-requested` pull request and returns it to `loom:review-requested`. Only a `loom:pr` pull request gets merged, and always via this repo's merge script (`.loom/scripts/merge-pr.sh`) — never a raw forge merge command such as `gh pr merge`. Full state machine: `.loom/docs/label-state-machine.md`.
<!-- END LOOM ORCHESTRATION -->

<!-- BEGIN REPO-SKILLS -->
This repository has [Repo Skills](https://github.com/2AMLogic/repo) v0.29.20 installed —
general repository hygiene and environment commands invoked as `/repo:<command>`. Run
`/repo:help` for the command list, or see `.claude/skills/repo/SKILL.md` for the full
guide. Hygiene commands apply safe, reversible fixes by default and report each
change; run with `--ask` to review first, and `--prune` to allow irreversible
removals. Managed by `install.sh` — edit outside the markers only.
<!-- END REPO-SKILLS -->
