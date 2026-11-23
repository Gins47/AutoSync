# Iteration 003 — Mock Provider APIs

**Status: Complete.** Both providers serve their full inventories through their respective pagination mechanisms. The simulated concurrency and schema-validation limitations are tracked in [project status](../STATUS.md).

- [x] Implement Provider A's page-based API.
- [x] Implement Provider B's cursor-based API.
- [x] Load the generated datasets.
- [x] Implement the documented response schemas.
- [x] Add simulated rate limiting and configurable error responses.
- [x] Add pagination and contract tests.

**Acceptance criteria:** Both provider APIs independently serve all their listings through their respective pagination mechanisms.

Use the existing [provider contracts](../provider-contracts.md); controlled inventory mutations are introduced in later iterations.
