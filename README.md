# Wächterfux

Reusable architecture and security governance for Fux projects.

## Repository layout

- `.github/`: pull-request template and CI workflow.
- `docs/`: architecture, ADRs, governance, evidence format, and threat inventory.
- `scripts/`: local executable governance controls.
- `tests/`: baseline unittest suite and positive/negative evidence fixtures.

## Local commands

W01 uses Python 3 and the standard library only. From a clean checkout:

```text
python -m unittest discover -s tests -v
python scripts/verify_evidence.py tests/fixtures/positive-evidence.json
```

The second command is expected to print `PASS`. Deliberately negative fixtures are exercised by the unittest suite.

## Test strategy

The baseline suite verifies that positive evidence passes and that failed commands, missing evidence files, missing criterion entries, and missing evidence fields are rejected. Tests are written in `tests/test_acceptance.py`; fixtures are in `tests/fixtures/`. A failing test or missing mandatory evidence must produce a nonzero exit and must not be reported as success.

## Contributor workflow

1. Read `.github/copilot-instructions.md`.
2. Add or update executable acceptance tests before implementation.
3. Make the smallest scoped change; do not edit Cockpitfux.
4. Run the documented local command and record exact output and exit code.
5. Open a pull request using the provided template and link every acceptance criterion to commands and results.
6. Explicitly report environment blockers. Human maintainers decide whether any risk is acceptable.

## Scope and status

Issue [cgars/waechterfux#1](https://github.com/cgars/waechterfux/issues/1) remains the v0.1 release gate. W01 bootstraps governance and executable acceptance checks only. Machine-readable generation and validation, drift detection, SAST, dependency and secret scanning, SBOM, license scanning, and reusable CI workflows are not yet active unless this repository's code explicitly demonstrates otherwise.
