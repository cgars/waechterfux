# Governance and branch rules

## Pull-request workflow

Every PR must use `.github/pull_request_template.md`, map each acceptance criterion to actual commands and results, and report environment blockers.

## Required GitHub branch rules to configure

A repository maintainer must configure protection for the default branch with:

- require a pull request before merging;
- require at least one human approver;
- require the `acceptance-tests` status check to pass;
- require branches to be up to date before merging;
- dismiss stale approvals when new commits are pushed;
- prohibit direct pushes and force-pushes;
- prohibit merging while an unresolved human review or required check remains.

Signed commits and administrator bypass restrictions should be enabled if the organization supports them.

## Maintainer configuration not performed here

The repository cannot configure its own branch-protection rules from W01 code. A maintainer must enable these settings in GitHub. The branch rules, CODEOWNERS ownership, secret settings, and required reviewer identities still require maintainer configuration. CI is least privilege and does not receive write permissions.
