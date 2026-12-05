# W01 minimal self architecture

## Components

1. **Maintainer or contributor workstation** creates changes and runs the documented Python unittest command.
2. **GitHub repository** stores source, tests, evidence format, architecture, ADRs, and threat inventory.
3. **GitHub Actions runner** checks out untrusted PR code and runs the same unittest command with read-only repository permissions.
4. **Python runtime and standard library** execute the baseline harness.
5. **Evidence fixtures and PR template** communicate pass/fail and require human review.
6. **Maintainer** approves or rejects a PR and may later configure branch protection.

Machine-generated evidence is created by executing the commands from a validated JSON config. The evidence validator requires the current checkout SHA, exact project and command definitions, integer zero exit codes, passed status, and a minimum discovered-test count. It does not independently attest PR-controlled generator code.
Before generation starts, the generator invalidates the prior output. Launch exceptions, configuration/commit resolution errors, interruption, and output-write errors are recorded as failure evidence or leave no success artifact; successful and failed JSON are atomically replaced in the output directory where supported. This is repository-local protection, not a cross-process lock or independent attestation.

## Data flow and trust boundaries

```text
Contributor -> GitHub PR -> repository diff
                              |
                              v
                        GitHub Actions
                              |
              checkout (read) -> Python unittest
                                      |
                                      v
                              pass/fail status
                                      |
                                      v
Maintainer evidence review <- PR comments/template
                                      |
                                      v
                            merge decision
```

Trust boundaries exist between PR authors and repository maintainers, the runner and repository contents, and automated output and human risk acceptance. External actions are pinned, but their supply-chain behavior remains to be assessed. Third-party dependencies are absent from W01 beyond the Python runtime.

## Explicitly unverified

Branch protection is not verifiable from repository files and requires maintainer configuration. Actions, runtime, host runner, and GitHub itself are not claimed to be fully verified. Scanner and drift-detection controls described for future work are not active.
