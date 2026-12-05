# W02 independent acceptance-test plan (draft)

Status: **proposed; no executable W02 tests or implementation yet**.
Scope: #6 (test design only); requirements: #4; W01 baseline: cb56924c61c2fcdb34541f57245e77373cd9e0a8.

## Acceptance matrix to turn into executable black-box tests

| ID | Observable requirement | Required test coverage |
|---|---|---|
| A01 | Versioned architecture model | Valid self and unrelated consumer models; malformed and unsupported versions |
| A02 | Semantic consistency | Duplicate IDs, dangling endpoints, missing trust zones, undeclared trust-boundary crossings |
| A03 | Safe diagram rendering | Ordinary labels, adversarial labels, unsafe Mermaid directives; no execution of model text |
| A04 | Deterministic output | Golden diagrams and inventory; repeat generation; stable output across platforms |
| A05 | Model/document drift | Altered, missing and stale generated artifacts fail; valid regeneration restores success |
| A06 | Bounded implementation drift | Missing or mismatched implementation evidence; define what is not covered |
| A07 | Read-only check semantics | Failure does not rewrite files; missing model and command failures produce nonzero exits |
| A08 | Evidence and test integrity | Clean checkout, nonzero discovered-test count, no vacuous pass, stale success invalidated, portable commands |

## Test designer's work

Define a minimal public CLI/data contract (paths, schema version, semantics, stable diagnostics and rendering rules) for human review, and implement independent fixtures and tests for the matrix. Raise consequential ambiguities explicitly. Keep W02 acceptance tests in a separate suite until the implementation exists. Existing W01 gates must remain green; document the intentional red baseline separately and distinguish unmet requirements from harness/setup errors.

Do not implement production architecture generators or drift checks. Do not change W01 checks to make the new tests pass. Do not merge this PR. Once the maintainer accepts the contract and tests, pin the accepted SHA and protected test/fixture paths in #4; the implementation agent may add unit tests but may not alter or bypass the accepted suite.

This plan is a starting point, not execution evidence or an accepted architecture decision.
