#!/usr/bin/env python3
"""Validate W01 evidence records before they can be treated as success."""

import json
import sys
from pathlib import Path


REQUIRED_CRITERIA = (
    "clean-checkout",
    "positive-fixture",
    "negative-fixtures",
    "ci-same-tests",
    "pr-evidence",
)


def fail(message):
    print(f"ERROR: {message}", file=sys.stderr)
    return 1


def validate(path):
    evidence_path = Path(path)
    if not evidence_path.is_file():
        return fail(f"missing required evidence file: {evidence_path}")

    try:
        evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return fail(f"invalid JSON in {evidence_path}: {exc}")
    except OSError as exc:
        return fail(f"cannot read {evidence_path}: {exc}")

    if not isinstance(evidence, dict):
        return fail("evidence root must be a JSON object")
    if evidence.get("issue") != "cgars/waechterfux#2":
        return fail("evidence issue must be cgars/waechterfux#2")

    criteria = evidence.get("criteria")
    if not isinstance(criteria, list):
        return fail("criteria must be a JSON array")

    criterion_ids = set()
    for criterion in criteria:
        if not isinstance(criterion, dict):
            return fail("each criterion must be a JSON object")
        criterion_id = criterion.get("id")
        if not isinstance(criterion_id, str) or not criterion_id:
            return fail("each criterion requires a non-empty id")
        if criterion_id in criterion_ids:
            return fail(f"duplicate criterion id: {criterion_id}")
        criterion_ids.add(criterion_id)

        if criterion.get("status") != "passed":
            return fail(f"criterion {criterion_id} is not passed")
        commands = criterion.get("commands")
        if not isinstance(commands, list) or not commands:
            return fail(f"criterion {criterion_id} requires at least one command")
        for command in commands:
            if not isinstance(command, dict):
                return fail(f"criterion {criterion_id} command must be an object")
            if not isinstance(command.get("command"), str) or not command["command"]:
                return fail(f"criterion {criterion_id} command text is required")
            if command.get("exit_code") != 0:
                return fail(
                    f"criterion {criterion_id} has a failed mandatory command "
                    f"(exit_code={command.get('exit_code')!r})"
                )
            if command.get("result") != "passed":
                return fail(f"criterion {criterion_id} has no passed command result")

    missing = set(REQUIRED_CRITERIA) - criterion_ids
    if missing:
        return fail("missing required evidence criterion ids: " + ", ".join(sorted(missing)))

    environment = evidence.get("environment")
    if not isinstance(environment, dict):
        return fail("environment must be a JSON object")
    if not isinstance(environment.get("blockers"), list):
        return fail("environment.blockers must be a JSON array")

    print(f"PASS: evidence validated: {evidence_path}")
    return 0


def main(argv):
    if len(argv) != 2:
        return fail("usage: verify_evidence.py <evidence.json>")
    return validate(argv[1])


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
