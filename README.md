# Wächterfux

Reusable architecture and security governance for Fux projects.

## Repository layout

- `.github/`: pull-request template and CI workflow.
- `docs/`: architecture, ADRs, governance, evidence format, and threat inventory.
- `scripts/`: local executable governance controls.
- `tests/`: baseline unittest suite and positive/negative evidence fixtures.

## Local commands

W01 uses Python 3.14.10 and the standard library only. Python 3.14.10 is the documented local runtime and the CI pin. It is listed by the official `actions/python-versions` manifest with Linux 26.04, macOS, and Windows x64 artifacts. From a clean checkout:

```text
python -m unittest discover -s tests -v
python scripts/generate_evidence.py --config tests/fixtures/w01-config.json --evidence evidence.json
python scripts/verify_evidence.py --config tests/fixtures/w01-config.json --evidence evidence.json
```

The final command is expected to print `PASS`. The suite must discover at least one test. Deliberately negative fixtures are exercised by the unittest suite.

## Test strategy

The baseline suite verifies machine-generated commit-bound evidence, positive and consumer configurations, strict types, stale commits, command mismatches, missing evidence, unknown/duplicate criteria, unresolved blockers, zero discovered tests, failed mandatory commands, `FileNotFoundError`/`PermissionError` launch failures, interruption, config errors, and output-write errors. Tests are in `tests/test_acceptance.py`; fixtures are in `tests/fixtures/`. A failing test or missing mandatory evidence produces a nonzero exit.

## Contributor workflow

1. Read `.github/copilot-instructions.md`.
2. Add or update executable acceptance tests before implementation.
3. Make the smallest scoped change; do not edit Cockpitfux.
4. Run the documented local command and record exact output and exit code.
5. Open a pull request using the provided template and link every acceptance criterion to commands and results.
6. Explicitly report environment blockers. Human maintainers decide whether any risk is acceptable.

## Scope and status

Issue [cgars/waechterfux#1](https://github.com/cgars/waechterfux/issues/1) remains the v0.1 release gate. W01 bootstraps governance and executable acceptance checks only. Machine-readable generation and validation, drift detection, SAST, dependency and secret scanning, SBOM, license scanning, and reusable CI workflows are not yet active unless this repository's code explicitly demonstrates otherwise.
