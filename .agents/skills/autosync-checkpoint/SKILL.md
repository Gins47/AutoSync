---
name: autosync-checkpoint
description: Implement a selected AutoSync iteration checkpoint with focused verification and reviewable scope.
---

# AutoSync checkpoint implementation

Read the repository AGENTS.md, selected iteration and its acceptance criteria, plus the project documents relevant to the change. Identify the requested checkpoint and explain its business rule and acceptance criteria before implementation. Preserve existing user changes and stay within the selected checkpoint; discuss changes to an agreed checkpoint before implementing them. Do not scaffold future iterations.

Implement the smallest complete slice that meets the criteria, respecting independent projects and provider contracts. When persistence or synchronization is involved, check relevant listing identity, operation idempotency, stale update, transaction and reconciliation rules. Add focused feature tests and appropriate integration or unit coverage per docs/Coding-standard.md; run relevant checks and report actual results. Keep documentation and migrations current when applicable. Update checkpoint status only when its criteria are met and verified. Summarize changed files, tests, trade-offs and remaining risks.
