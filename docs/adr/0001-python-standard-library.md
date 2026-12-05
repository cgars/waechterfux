# ADR 0001: Python standard library baseline

- Status: Proposed
- Date: 2026-12-04
- Deciders: maintainers

## Context

W01 needs one reproducible local and CI test command, cross-platform behavior, positive fixtures, deliberately failing fixtures, and evidence validation. The repository has no existing build or package-management infrastructure.

## Decision

Use Python 3 with the standard library (`unittest` and `json`) as the initial baseline. The runnable command is:

```text
python -m unittest discover -s tests -v
```

CI and local contributors execute the same command. CI pins Python 3.14.10; local documentation requires Python 3.14.10. The official `actions/python-versions` manifest lists stable cross-platform artifacts for Linux 26.04, macOS, and Windows x64. No third-party package installation or paid service is required.

## Consequences

This is easy to run on the current Linux, macOS, and Windows runners. Python is an external runtime and must be available; CI provisions it explicitly. A future language-specific scanner or generator must document its own toolchain and version, but W01 does not introduce one.

## Validation

The command executes `tests/test_acceptance.py` against `tests/fixtures/positive-evidence.json` and deliberately failing/missing evidence cases. This ADR is not evidence that future scanners or generation are implemented.
