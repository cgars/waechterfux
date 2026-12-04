# Wächterfux development instructions

## Scope and release order
Wächterfux is a reusable, self-hosting architecture and security baseline. Issue #1 is the v0.1 release gate. Cockpitfux implementation is blocked until maintainer acceptance and an immutable release reference. Work only on the assigned issue; never edit consumer repositories without separate authorization.

## Required delivery workflow
1. Read the issue and existing ADRs, architecture model, threat register and tests. If an artifact does not exist yet, record that fact and bootstrap it only within scope.
2. Define executable acceptance tests, including negative cases, before implementing behavior. Record the expected failing test result where feasible.
3. Implement the smallest complete change. Keep tooling reproducible and usable locally and in CI. Prefer open-source, language-agnostic controls; document any language-specific dependency.
4. Update affected architecture/data flows, trust boundaries, ADRs, threat register and generated artifacts in the same PR. Deterministic generation and validation are mandatory once tooling exists. Never silently accept new risks or mark mitigations verified without evidence.
5. Run all relevant tests and available quality/security checks, including negative tests. Record exact commands, exit codes, and remaining gaps. Scanner errors, missing evidence and skipped mandatory checks must not be reported as a pass.
6. Open a PR with acceptance criteria mapped to test evidence, security and architecture impact, and known limitations. Leave incomplete work explicitly incomplete. Do not merge, approve risk exceptions or publish releases on behalf of the maintainer.

## Security defaults
Least privilege; no secrets or personal data in source control, fixtures, logs or generated reports. No untrusted PR code with privileged credentials; avoid pull_request_target for executing contributor code. Pin third-party CI actions to verified full commit SHAs. Treat external input and scanner output as untrusted. Exceptions need explicit maintainer approval, rationale, scope and expiration. A clean scan is not proof of absence of vulnerabilities.

## Definition of done
All issue acceptance criteria have evidence; relevant tests pass; mandatory checks actually ran or are explicitly blocked; architecture/security changes are reviewed; no critical unresolved finding is waived automatically. Report any unavailable CI or permissions. Human review remains mandatory for v0.1. These instructions express policy, not proof of technical enforcement.
