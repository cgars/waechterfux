# Initial STRIDE threat inventory

This inventory is initial and not machine-readable. W02/W03 will add generation and validation. “Mitigation” means the repository currently contains a stated control; “evidence” identifies whether it has been tested.

| ID | Asset/component | Threat (STRIDE) | Scenario | Current mitigation | Status/evidence |
|---|---|---|---|---|---|
| TR-01 | Repository source | Tampering | Contributor pushes malicious or accidental code | PR review and planned branch protection | Unverified: GitHub settings require maintainer configuration |
| TR-02 | Repository history | Repudiation | Change lacks attributable review | PR template and human approval | Unverified: approval configuration required |
| TR-03 | GitHub Actions runner | Elevation of privilege | PR code obtains repository write or secret access | `contents: read` workflow permission; no `pull_request_target` | Implemented in W01 workflow; host trust unverified |
| TR-04 | External CI actions | Supply-chain tampering | Mutable or compromised action changes behavior | Full-SHA pinning for checkout and setup-python | Pin presence testable in repository; action revisions not independently audited |
| TR-05 | Python runtime | Dependency/tampering | Compromised runtime or interpreter | Setup runtime action and no third-party packages | Unverified: runner/runtime supply chain |
| TR-06 | Test fixtures/evidence | Tampering / elevation | False pass evidence is accepted | Config-bound execution, commit SHA check, strict JSON/type/command validation, stale-output invalidation, atomic replacement, and negative tests | Verified for stale, mismatched, launch-error, interruption, missing, duplicate, unknown, zero-test, output-error, and blocker cases |
| TR-07 | Artifacts/logs | Information disclosure | Logs expose credentials or personal data | No secrets are requested or written | Unverified: future workflows and runner logs |
| TR-08 | Maintainers | Repudiation / elevation | Human risk acceptance is skipped or assumed automated | PR template requires human-only acceptance; no auto-merge control | Human process unverified |
| TR-09 | Scanner and drift results (future) | Spoofing / tampering | Green result hides missing or altered evidence | Explicitly not implemented in W01 | Gap: W02/W03 |
| TR-10 | Evidence generator | Spoofing / tampering | PR-controlled code fabricates or alters evidence | Identity/schema/commit/command validation; launch/config/commit/output failures invalidate prior success | Residual: no independent attestation or cross-process lock; untrusted PR code remains a trust boundary |

## Remaining work for cgars/waechterfux#1

- Machine-readable architecture and threat-register generation and validation.
- Drift detection and deterministic generated artifacts.
- SAST, dependency, secret, SBOM, and license controls.
- Enforced branch rules and approved required-check configuration.
- Immutable v0.1 release reference and maintainer acceptance.

None of the remaining controls should be described as active before evidence exists.
