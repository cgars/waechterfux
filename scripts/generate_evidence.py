#!/usr/bin/env python3
"""Execute configured mandatory commands and emit commit-bound evidence."""

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path


def fail(message):
    print(f"ERROR: {message}", file=sys.stderr)
    return 1


def invalidate_output(path):
    try:
        if path.is_symlink() or path.is_file():
            path.unlink()
        elif path.exists():
            return f"evidence output path is not a file: {path}"
    except OSError as exc:
        return f"cannot invalidate previous evidence {path}: {exc}"
    return None


def atomic_write_json(path, value):
    temporary = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            prefix=path.name + ".",
            suffix=".tmp",
            delete=False,
        ) as handle:
            temporary = Path(handle.name)
            json.dump(value, handle, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        return None
    except (OSError, TypeError, ValueError) as exc:
        if temporary is not None:
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                pass
        return f"cannot atomically write evidence {path}: {exc}"


def failed_evidence(project, commit, blocker):
    return {
        "schema_version": 1,
        "project": project,
        "commit_sha": commit or ("0" * 40),
        "generator": "waechterfux-generate-evidence/v1",
        "environment": {"blockers": [blocker]},
        "criteria": [],
    }


def load_config(path):
    try:
        config = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return None, f"cannot load config {path}: {exc}"
    if not isinstance(config, dict):
        return None, "config root must be a JSON object"
    if not isinstance(config.get("project"), str) or not config["project"]:
        return None, "config.project must be a non-empty string"
    criteria = config.get("criteria")
    if not isinstance(criteria, list) or not criteria:
        return None, "config.criteria must be a non-empty array"
    ids = set()
    normalized = []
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
            normalized_commands.append({
                "argv": argv,
                "minimum_discovered_tests": minimum,
            })
        normalized.append({"id": criterion_id, "commands": normalized_commands})
    return {"project": config["project"], "criteria": normalized}, None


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
    if not re.fullmatch(r"[0-9a-fA-F]{40}", commit):
        return None
    return commit.lower()


def execute_config(config, generated):
    interrupted = None
    try:
        for criterion in config["criteria"]:
            record = {"id": criterion["id"], "status": "passed", "commands": []}
            for definition in criterion["commands"]:
                try:
                    result = subprocess.run(
                        definition["argv"],
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                except OSError as exc:
                    launch_error = f"{exc.__class__.__name__}: {exc}"
                    record["commands"].append({
                        "command": " ".join(definition["argv"]),
                        "argv": definition["argv"],
                        "exit_code": 127 if isinstance(exc, FileNotFoundError) else 126,
                        "result": "failed",
                        "discovered_tests": 0,
                        "stdout": "",
                        "stderr": launch_error,
                    })
                    record["status"] = "failed"
                    generated["environment"]["blockers"].append(
                        f"configured executable could not be launched: {launch_error}"
                    )
                    continue

                combined = result.stdout + "\n" + result.stderr
                discovered = 0
                match = re.search(r"Ran (\d+) tests?", combined)
                if match:
                    discovered = int(match.group(1))
                minimum = definition["minimum_discovered_tests"]
                if result.returncode == 0 and discovered < minimum:
                    result_status = "failed"
                elif result.returncode == 0:
                    result_status = "passed"
                else:
                    result_status = "failed"

                record["commands"].append({
                    "command": " ".join(definition["argv"]),
                    "argv": definition["argv"],
                    "exit_code": result.returncode,
                    "result": result_status,
                    "discovered_tests": discovered,
                    "stdout": result.stdout[-4000:],
                    "stderr": result.stderr[-4000:],
                })
                if result_status != "passed":
                    record["status"] = "failed"
            generated["criteria"].append(record)
    except KeyboardInterrupt as exc:
        interrupted = f"generation interrupted: {exc.__class__.__name__}"
    return interrupted


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--evidence", required=True)
    parser.add_argument("--commit")
    args = parser.parse_args(argv)

    evidence_path = Path(args.evidence)
    invalidation_error = invalidate_output(evidence_path)
    if invalidation_error:
        return fail(invalidation_error)

    config, error = load_config(args.config)
    if error:
        commit = args.commit or git_commit()
        if isinstance(commit, str) and re.fullmatch(r"[0-9a-fA-F]{40}", commit):
            commit = commit.lower()
        else:
            commit = None
        blocker = f"generation could not start: {error}"
        failure = failed_evidence("", commit, blocker)
        write_error = atomic_write_json(evidence_path, failure)
        if write_error:
            return fail(write_error)
        return fail(error)

    commit = args.commit or git_commit()
    if commit is None:
        blocker = "could not determine a 40-character git commit_sha"
        failure = failed_evidence(config["project"], None, blocker)
        write_error = atomic_write_json(evidence_path, failure)
        if write_error:
            return fail(write_error)
        return fail(blocker)
    if not re.fullmatch(r"[0-9a-fA-F]{40}", commit):
        blocker = "commit must be a 40-character hexadecimal SHA"
        failure = failed_evidence(config["project"], None, blocker)
        write_error = atomic_write_json(evidence_path, failure)
        if write_error:
            return fail(write_error)
        return fail(blocker)

    generated = {
        "schema_version": 1,
        "project": config["project"],
        "commit_sha": commit.lower(),
        "generator": "waechterfux-generate-evidence/v1",
        "environment": {"blockers": []},
        "criteria": [],
    }

    interrupted = execute_config(config, generated)
    if interrupted:
        generated["environment"]["blockers"].append(interrupted)

    write_error = atomic_write_json(evidence_path, generated)
    if write_error:
        return fail(write_error)

    if interrupted or generated["environment"]["blockers"]:
        return fail("one or more mandatory commands or launch steps failed; evidence was recorded")
    if any(criterion["status"] != "passed" for criterion in generated["criteria"]):
        return fail("one or more mandatory commands failed; evidence was recorded")
    print(f"PASS: machine-generated evidence: {evidence_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
