# Agent Instructions

Read the relevant repository skill before changing code.

For a larger requirement, workflow change, permission change, route/API/data-model change, or cross-module refactor, use the Wiki lifecycle:

- `write the requirement`: create or update one `devDoc/requirements/<domain>/` anchor and pause before code changes.
- `implement from requirements`: update that same anchor with implementation details, then change code and tests.
- `close`: reconcile the anchor against code and tests, promote stable behavior to `devDoc/baseline/`, update the Agent Wiki and indexes, and archive replaced material.

The user does not need to repeat the internal checklist. Ask only about material product, permission, data-retention, compatibility, or irreversible workflow decisions.

Current behavior follows code, routes, configuration, and tests. Product plans and unfinished requirements are not proof that a behavior exists.

Do not maintain separate PRD, technical-design, final-standard, and Wiki copies for the same change. Use one active requirements anchor, then one current baseline plus the relevant Agent Wiki.
