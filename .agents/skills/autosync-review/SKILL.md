---
name: autosync-review
description: Review an AutoSync checkpoint or code change for correctness, project invariants, and meaningful test coverage.
---

# AutoSync checkpoint review

Read AGENTS.md, the relevant iteration checkpoint and applicable architecture, provider contracts and coding standards. Inspect the requested changes and their surrounding behavior; distinguish existing problems from regressions. Evaluate acceptance criteria and, where relevant, listing identity, database constraints, idempotency and concurrency, stale events, partial snapshots, provider rate limits and retries. Check migrations, focused tests and operational instructions when affected.

Report actionable findings first, ordered by severity, with file and line references, concrete failure scenarios and consequences. State what was inspected or tested and any remaining risks or unverified criteria. If no findings are found, say so. Do not edit files unless the user asks for fixes.
