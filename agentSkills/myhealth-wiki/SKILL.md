---
name: myhealth-wiki
description: Code-verified routing for the MyHealth health bot. Use when locating current entry points, behavior, boundaries, source documents, tests, or known gaps.
---

# MyHealth Wiki

Use this skill as a short routing map for the current codebase. Verify claims against code before treating them as implemented.

## Current Scope

## Code Entry Points

- `src/myhealth/local_agent.py`
- `src/myhealth/health_check.py`
- `src/myhealth/health_confirm.py`
- `src/myhealth/clawbot_agent.py`
- `src/myhealth/openai_assistant.py`
- `scripts/`

## Source Docs

- `devDoc/requirements/`
- `devDoc/baseline/`
- `AGENTS.md`

## Related Rules

- Silence is never completion.
- Explicit confirmations are the only completion signal.
- Current behavior follows code, routes, configuration, and tests.

## Status And Boundaries

Use explicit labels:

- Implemented
- Not implemented
- Partial
- Outdated
- Pending confirmation

## Tests

## Verification Shortcuts

Do not copy full product plans, endpoint catalogs, database designs, or implementation diaries into this skill.
