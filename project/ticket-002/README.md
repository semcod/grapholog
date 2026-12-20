# Ticket 002: Expose bounded Grapholog extraction plan and ticket status in PL/EN via ApiFit

- **ID**: ticket-002
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-20

## Goal and scope

SESSION_EXECUTION_AUTHORIZATION under `PLF-004` (GitHub #7, stage B1 / `semcod/gitev` `PLF-019` & `PLF-042`).
Implement bounded PL/EN and optional ApiFit (`wellmanifest.api-registry/v1`, `apifit.ask`, `apifit.context.ask_context`)
support for Grapholog's inert extraction-plan preview (`grapholog tickets plan`) and read-only ticket status
(`grapholog tickets status`, strictly `reconcile=False`), reusing existing `query(..., 'extraction_plan', ...)` and
`planfile_bridge.status(..., reconcile=False)` while rejecting write flags, `materialize`, `dispatch`, `run`, `sync`,
`reconcile`, and ambiguous/compound intents.

## Acceptance criteria

- [x] AC-01: Allocate the exact native application ticket on current Grapholog main after verifying its owner lease and work-start admission. Implement bounded PL/EN and ApiFit profile for inert extraction-plan preview and ticket status read.
- [x] AC-02: Reuse grapholog tickets plan and tickets status. Validate typed db/config/state parameters and exact operation; status uses reconcile=false and preview leaves execution false. Reject ambiguous instructions, write flags, materialize/dispatch/run/sync effects and arbitrary extra commands.
- [x] AC-03: Verify direct CLI and optional ApiFit/native parity, malformed input, missing optional package and unchanged write-path behavior through focused tests and the locked product suite.
- [ ] AC-04: Publish only through the protected exact-head process. OneDev repository-profile correction subactor/onedev-agent#1411 / central PLF-38211 remains the independent verification dependency; record local evidence while awaiting it.

## Verification and use

- Focused `tests/test_ask.py` (without `apifit`): `31 passed, 14 skipped` via `wellman run`.
- Focused `tests/test_ask.py` (with real `apifit==0.4.1`): `45 passed` (0 skipped) confirming `apifit.ask` and `apifit.context.ask_context` parity.
- Full locked `tests/` suite (`uv sync --frozen --all-extras --python 3.12`, `pytest==9.2.0`): `89 passed, 33 skipped` via `wellman run`.
- Governance check: `./project/governance-check.sh --base main` passed (`GOV-PASS`, 0 errors).

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 56/100 |
| Complexity | M |
| Estimated effort | 57 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
