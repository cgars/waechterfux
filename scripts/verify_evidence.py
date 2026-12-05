#!/usr/bin/env python3
"""Strictly validate machine-generated evidence against explicit configuration."""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path


def fail(message):
    print(f"ERROR: {message}", file=sys.stderr)
    return 1


def load_json(path, label):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8")), None
    except json.JSONDecodeError as exc:
        return None, f"invalid JSON in {label} {path}: {exc}"
    except OSError as exc:
        return None, f"cannot read {label} {path}: {exc}"


def validate_config(config):
    if not isinstance(config, dict):
        return None, "config root must be a JSON object"
    if not isinstance(config.get("project"), str) or not config["project"]:
        return None, "config.project must be a non-empty string"
    criteria = config.get("criteria")
    if not isinstance(criteria, list) or not criteria:
        return None, "config.criteria must be a non-empty array"
    ids = set()
    normalized = {}
    for criterion in criteria:
        if not isinstance(criterion, dict):
            return None, "each configured criterion must be a JSON object"
        criterion_id = criterion.get("id")
        if not isinstance(criterion_id, str) or not criterion_id:
            return None, "configured criterion id must be a non-empty string"
        if criterion_id in ids:
            return None, f"duplicate configured criterion id: {criterion_id}"
        ids.add(criterion_id)
        commands = criterion.get("commands")
        if not isinstance(commands, list) or not commands:
            return None, f"criterion {criterion_id} requires a non-empty commands array"
        normalized_commands = []
        for command in commands:
            if not isinstance(command, dict):
                return None, f"criterion {criterion_id} command must be a JSON object"
            argv = command.get("argv")
            if not isinstance(argv, list) or not argv:
                return None, f"criterion {criterion_id} command argv must be a non-empty array"
            if not all(isinstance(value, str) and value for value in argv):
                return None, f"criterion {criterion_id} command argv entries must be non-empty strings"
            minimum = command.get("minimum_discovered_tests", 0)
            if isinstance(minimum, bool) or not isinstance(minimum, int) or minimum < 0:
                return None, f"criterion {criterion_id} minimum_discovered_tests must be a non-negative integer"
            normalized_commands.append({"argv": argv, "minimum_discovered_tests": minimum})
        normalized[criterion_id] = normalized_commands
    return (config["project"], normalized), None


def git_commit():
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return None
    if result.returncode != 0:
        return None
    commit = result.stdout.strip()
    return commit if re.fullmatch(r"[0-9a-fA-F]{40}", commit) else None


def validate(config_path, evidence_path):
    if not Path(config_path).is_file():
        return fail(f"missing required config file: {config_path}")
    if not Path(evidence_path).is_file():
        return fail(f"missing required evidence file: {evidence_path}")

    config, error = load_json(config_path, "config")
    if error:
        return fail(error)
    parsed, error = validate_config(config)
    if error:
        return fail(error)
    project, required = parsed

    evidence, error = load_json(evidence_path, "evidence")
    if error:
        return fail(error)
    if not isinstance(evidence, dict):
        return fail("evidence root must be be a JSON object")
    if evidence.get("schema_version") != 1:
        return fail("unsupported evidence schema_version")
    if evidence.get("generator") != "waechterfux-generate-evidence/v1":
        return fail("evidence generator identity mismatch")
    if evidence.get("project") != project:
        return fail("evidence project mismatch")

    commit = evidence.get("commit_sha")
    if isinstance(commit, bool) or not isinstance(commit, str) or not re.fullmatch(r"[0-9a-fA-F]{40}", commit):
        return fail("commit_sha must be a 40-character hexadecimal string")
    actual_commit = git_commit()
    if actual_commit is None:
        return fail("could not determine checked-out commit_sha")
    if commit.lower() != actual_commit.lower():
        return fail("commit_sha mismatch: evidence is stale or from another checkout")

    environment = evidence.get("environment")
    if not isinstance(environment, dict):
        return fail("environment must be a JSON object")
    blockers = environment.get("blockers")
    if not isinstance(blockers, list):
        return fail("environment.blockers must be a JSON array")
    if blockers:
        return fail("unresolved mandatory blocker: " + "; ".join(str(item) for item in blockers))

    criteria = evidence.get("criteria")
    if not isinstance(criteria, list):
        return fail("criteria must be a JSON array")
    ids = set()
    for criterion in criteria:
        if not isinstance(criterion, dict):
            return fail("each criterion must be a JSON object")
        criterion_id = criterion.get("id")
        if not isinstance(criterion_id, str) or not criterion_id:
            return fail("each criterion requires a non-empty id")
        if criterion_id in ids:
            return fail(f"duplicate criterion id: {criterion_id}")
        ids.add(criterion_id)
        if criterion_id not in required:
            return fail(f"unknown criterion id: {criterion_id}")
        if criterion.get("status") != "passed":
            return fail(f"criterion {criterion_id} is not passed")
        commands = criterion.get("commands")
        if not isinstance(commands, list) or len(commands) != len(required[criterion_id]):
            return fail(f"criterion {criterion_id} command count mismatch")
        for index, (command, expected) in enumerate(zip(commands, required[criterion_id])):
            if not isinstance(command, dict):
                return fail(f"criterion {criterion_id} command must be a JSON object")
            argv = command.get("argv")
            if argv != expected["argv"]:
                return fail(f"criterion {criterion_id} command mismatch at index {index}")
            if command.get("command") != " ".join(expected["argv"]):
                return fail(f"criterion {criterion_id} command mismatch at index {index}")
            exit_code = command.get("exit_code")
            if isinstance(exit_code, bool) or not isinstance(exit_code, int):
                return fail(f"criterion {criterion_id} exit_code must be an integer")
            if exit_code != 0:
                return fail(f"criterion {criterion_id} has a failed mandatory command (exit_code={exit_code})")
            if command.get("result") != "passed":
                return fail(f"criterion {criterion_id} has no passed command result")
            discovered = command.get("discovered_tests")
            if isinstance(discovered, bool) or not isinstance(discovered, int) or discovered < 0:
                return fail(f"criterion {criterion_id} discovered_tests must be a non-negative integer")
            if discovered < expected["minimum_discovered_tests"]:
                return fail(f"criterion {criterion_id} discovered zero or too few tests")
    missing = set(required) - ids
    if missing:
        return fail("missing required evidence criterion ids: " + ", ".join(sorted(missing)))

    print(f"PASS: evidence validated against config and commit {commit}: {evidence_path}")
    return 0


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--evidence", required=True)
    args = parser.parse_args(argv)
    return validate(args.config, args.evidence)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
