# MyHealth Wiki Lifecycle Installation

<!-- devdoc-lifecycle-meta -->
> Status: active
> Evidence: current `MyHealth` repository layout and the installed Project Wiki Lifecycle template.
> Maintenance: update this document while the lifecycle structure is being installed and adapted.

## Goal

Install the Project Wiki Lifecycle structure into `MyHealth` so future work can use
one active requirements anchor, a current baseline, and a short agent routing wiki.

## Scope

- Add root `AGENTS.md`.
- Add `devDoc/` lifecycle documentation.
- Add an agent-facing wiki skill under `agentSkills/`.
- Keep the installation lightweight and specific to `MyHealth`.

## Non-goals

- Do not change health reminder behavior.
- Do not change ECS, OSS, or Weixin delivery logic.
- Do not add new runtime dependencies.

## Current Behavior

`MyHealth` has application code, deployment scripts, and README notes, but no
project wiki lifecycle structure yet.

## Desired Behavior

The repository should expose the lifecycle layout directly so an agent can find:

- current instructions in `AGENTS.md`
- active change anchors in `devDoc/requirements/`
- current baselines in `devDoc/baseline/`
- a short routing wiki in `agentSkills/`

## User Or Operational Flow

1. A future change starts as one requirements anchor.
2. The same anchor is updated during implementation.
3. Stable behavior is promoted into baseline and wiki material when closed.

## Rules And Boundaries

- Current behavior must still be verified against code and tests.
- Unfinished notes are not proof of implemented behavior.
- The wiki should route, not duplicate, large design documents.

## Implementation Context

Source lifecycle template:
`D:\\Workspace.Taihe\\project-wiki-lifecycle`

Target repository:
`D:\\Workspace.Mine\\MyHealth`

## Risks And Compatibility

- Installing the lifecycle should not disturb existing health bot code.
- README wording should stay aligned with the actual repo layout.

## Test Plan

- Verify the new documentation files exist.
- Keep the existing repository checks passing.

## Implementation Status

- [x] Active
- [ ] Implemented
- [ ] Partial
- [ ] Deferred
- [ ] Cancelled
- [ ] Pending confirmation

## Open Decisions

- Whether to add a starter baseline wiki for the health bot area now or later.
