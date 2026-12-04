# Evidence format

Evidence is a JSON object. It is mandatory for PR acceptance reporting and is validated by `scripts/verify_evidence.py`.

## Required fields

- `issue`: exact issue reference, for example `cgars/waechterfux#2`.
- `environment`: object containing `blockers`, a JSON array. It may contain `os` and `architecture`.
- `criteria`: array with exactly or additionally the W01 criterion IDs below.

Required W01 IDs:

- `clean-checkout`
- `positive-fixture`
- `negative-fixtures`
- `ci-same-tests`
- `pr-evidence`

Every criterion must include `status: "passed"` and at least one command object. Every command object requires `command`, numeric `exit_code`, and `result: "passed"`. Any `exit_code` other than zero rejects the evidence. Missing evidence, malformed JSON, missing fields, duplicate IDs, and failed mandatory commands are nonzero failures.

## Human-only risk acceptance

No model or script may approve an exception. A maintainer must review the evidence, state the risk, its scope and rationale, and set an explicit expiration for any exception. The PR template is the human review record. Until W01 is accepted, no issue in the remaining v0.1 gate is considered closed by an automated green result alone.
