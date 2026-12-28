# Ticket 011: Configure pytest testpaths and dev extra for offline verification

- **ID**: ticket-011
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-28

## Goal and scope

Configure `[tool.pytest.ini_options]` with `testpaths = ["tests"]` so bare
`pytest` does not collect `examples/workspace/*/tests/test_keys.py`, add
optional extra `dev = ["pytest>=8.0,<9"]`, and align `planfile>=0.1.131` with
`ticket-008` (`PR #11`), regenerating `uv.lock` hashes so an offline OneDev
verification environment can install and run the complete test suite cleanly.

## Acceptance criteria

- [x] AC-01: `pyproject.toml` sets `testpaths = ["tests"]` under `[tool.pytest.ini_options]`.
- [x] AC-02: `pyproject.toml` declares `dev = ["pytest>=8.0,<9"]` and `uv.lock` locks `pytest==8.4.2` with wheel hashes.
- [x] AC-03: `pyproject.toml` declares `planfile>=0.1.131` and `uv.lock` resolves `planfile>=0.1.131` so `tests/test_extraction.py` passes cleanly.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 32/100 |
| Complexity | S |
| Estimated effort | 30 min |
| Planning budget | 30 min |
| Split recommended | no |

Diagnostics: RADAR-ACCEPTANCE-MISSING.
<!-- ticket-radar:end -->
