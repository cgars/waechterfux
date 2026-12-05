## Summary

Describe the smallest change and issue scope.

## Acceptance criteria evidence

| Criterion | Command | Exit code | Result / blocker |
|---|---|---:|---|
| Clean checkout | `python -m unittest discover -s tests -v` |  |  |
| Positive fixture | `python scripts/generate_evidence.py --config tests/fixtures/w01-config.json --evidence evidence.json` |  |  |
| Negative/missing evidence | `python -m unittest discover -s tests -v` |  |  |
| CI uses same tests | GitHub Actions `acceptance-tests` job |  |  |
| PR evidence complete | This template |  |  |

## Security and architecture impact

- Components/trust boundaries changed:
- Threats mitigated or newly introduced:
- Known limitations and remaining gaps:

## Risk acceptance

No automated control is a substitute for human review. List any risk exception only if a maintainer has reviewed it. Include rationale, scope, and expiration.

- [ ] I documented actual commands and exit codes.
- [ ] I reported environment blockers explicitly.
- [ ] I left failed tests and unresolved findings visible.
- [ ] I did not claim unimplemented controls are active.
