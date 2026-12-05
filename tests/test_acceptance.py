import json
import os
import subprocess
import sys
import tempfile
import unittest
import importlib.util
from unittest import mock
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = ROOT / "scripts" / "verify_evidence.py"
GENERATOR = ROOT / "scripts" / "generate_evidence.py"
FIXTURES = ROOT / "tests" / "fixtures"
CONFIG = FIXTURES / "w01-config.json"

spec = importlib.util.spec_from_file_location("generate_evidence", GENERATOR)
generate_evidence = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generate_evidence)


def run_validator(path):
    return subprocess.run(
        [sys.executable, str(VALIDATOR), "--config", str(CONFIG), "--evidence", str(path)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def run_generator(config, evidence, commit=None):
    command = [
        sys.executable,
        str(GENERATOR),
        "--config",
        str(config),
        "--evidence",
        str(evidence),
    ]
    if commit:
        command.extend(["--commit", commit])
    environment = os.environ.copy()
    environment["W01_GENERATING_EVIDENCE"] = "1"
    return subprocess.run(
        command,
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
        env=environment,
    )


class WorkflowConfigTests(unittest.TestCase):
    def test_supported_runtime_and_action_pins_are_consistent(self):
        workflow = (ROOT / ".github" / "workflows" / "acceptance.yml").read_text(
            encoding="utf-8"
        )
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        adr = (
            ROOT / "docs" / "adr" / "0001-python-standard-library.md"
        ).read_text(encoding="utf-8")

        self.assertIn('python-version: "3.14.10"', workflow)
        self.assertIn("Python 3.14.10", readme)
        self.assertIn("Python 3.14.10", adr)
        self.assertNotIn("3.12.8", workflow)
        self.assertNotIn("3.12.8", readme)
        self.assertNotIn("3.12.8", adr)
        self.assertIn(
            "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1",
            workflow,
        )
        self.assertIn(
            "actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0",
            workflow,
        )
        self.assertIn("persist-credentials: false", workflow)
        self.assertIn("name: acceptance-tests", workflow)


class EvidenceAcceptanceTests(unittest.TestCase):
    def setUp(self):
        if os.environ.get("W01_GENERATING_EVIDENCE") == "1":
            if self._testMethodName != "test_baseline_smoke_noop":
                self.skipTest("nested evidence-generation discovery")

    def test_baseline_smoke_noop(self):
        self.assertTrue(True)

    def test_generated_positive_evidence_passes(self):
        with tempfile.TemporaryDirectory() as directory:
            evidence_path = Path(directory) / "evidence.json"
            result = run_generator(CONFIG, evidence_path)
            self.assertEqual(result.returncode, 0, result.stderr)
            result = run_validator(evidence_path)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("PASS:", result.stdout)

    def test_deliberately_failing_fixture_is_rejected(self):
        result = run_validator(FIXTURES / "failing-evidence.json")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("unsupported evidence schema_version", result.stderr)

    def test_missing_evidence_file_is_rejected(self):
        result = run_validator(FIXTURES / "does-not-exist.json")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("missing required evidence file", result.stderr)

    def test_missing_required_criterion_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            evidence_path = Path(directory) / "missing-criterion.json"
            result = run_generator(CONFIG, evidence_path)
            self.assertEqual(result.returncode, 0, result.stderr)
            evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
            evidence["criteria"] = evidence["criteria"][:-1]
            evidence_path.write_text(json.dumps(evidence), encoding="utf-8")

            result = run_validator(evidence_path)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("missing required evidence criterion ids", result.stderr)

    def test_failed_mandatory_command_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            evidence_path = Path(directory) / "failed-command.json"
            result = run_generator(CONFIG, evidence_path)
            self.assertEqual(result.returncode, 0, result.stderr)
            evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
            evidence["criteria"][0]["commands"][0]["exit_code"] = 1
            evidence["criteria"][0]["commands"][0]["result"] = "failed"
            evidence_path.write_text(json.dumps(evidence), encoding="utf-8")

            result = run_validator(evidence_path)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("failed mandatory command", result.stderr)

    def test_stale_commit_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            evidence_path = Path(directory) / "stale.json"
            result = run_generator(CONFIG, evidence_path)
            self.assertEqual(result.returncode, 0, result.stderr)
            evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
            evidence["commit_sha"] = "0" * 40
            evidence_path.write_text(json.dumps(evidence), encoding="utf-8")
            result = run_validator(evidence_path)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("commit_sha mismatch", result.stderr)

    def test_expected_command_mismatch_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            evidence_path = Path(directory) / "mismatch.json"
            result = run_generator(CONFIG, evidence_path)
            self.assertEqual(result.returncode, 0, result.stderr)
            evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
            evidence["criteria"][0]["commands"][0]["command"] = "false"
            evidence_path.write_text(json.dumps(evidence), encoding="utf-8")
            result = run_validator(evidence_path)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("command mismatch", result.stderr)

    def test_zero_discovered_tests_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            evidence_path = Path(directory) / "zero-tests.json"
            result = run_generator(CONFIG, evidence_path)
            self.assertEqual(result.returncode, 0, result.stderr)
            evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
            evidence["criteria"][0]["commands"][0]["discovered_tests"] = 0
            evidence_path.write_text(json.dumps(evidence), encoding="utf-8")
            result = run_validator(evidence_path)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("zero or too few tests", result.stderr)

    def test_boolean_exit_code_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            evidence_path = Path(directory) / "boolean.json"
            result = run_generator(CONFIG, evidence_path)
            self.assertEqual(result.returncode, 0, result.stderr)
            evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
            evidence["criteria"][0]["commands"][0]["exit_code"] = False
            evidence_path.write_text(json.dumps(evidence), encoding="utf-8")
            result = run_validator(evidence_path)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("exit_code must be an integer", result.stderr)

    def test_float_exit_code_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            evidence_path = Path(directory) / "float.json"
            result = run_generator(CONFIG, evidence_path)
            self.assertEqual(result.returncode, 0, result.stderr)
            evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
            evidence["criteria"][0]["commands"][0]["exit_code"] = 0.0
            evidence_path.write_text(json.dumps(evidence), encoding="utf-8")
            result = run_validator(evidence_path)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("exit_code must be an integer", result.stderr)

    def test_duplicate_and_unknown_criteria_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            evidence_path = Path(directory) / "duplicate.json"
            result = run_generator(CONFIG, evidence_path)
            self.assertEqual(result.returncode, 0, result.stderr)
            evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
            evidence["criteria"].append(evidence["criteria"][0].copy())
            evidence_path.write_text(json.dumps(evidence), encoding="utf-8")
            result = run_validator(evidence_path)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("duplicate criterion id", result.stderr)

            evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
            evidence["criteria"][0]["id"] = "unexpected"
            evidence_path.write_text(json.dumps(evidence), encoding="utf-8")
            result = run_validator(evidence_path)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("unknown criterion id", result.stderr)

    def test_duplicate_configured_criterion_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            config_path = Path(directory) / "duplicate-config.json"
            config = json.loads(CONFIG.read_text(encoding="utf-8"))
            config["criteria"].append(config["criteria"][0].copy())
            config_path.write_text(json.dumps(config), encoding="utf-8")
            evidence_path = Path(directory) / "evidence.json"
            result = run_generator(config_path, evidence_path)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("duplicate configured criterion id", result.stderr)

    def test_unresolved_blocker_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            evidence_path = Path(directory) / "blocker.json"
            result = run_generator(CONFIG, evidence_path)
            self.assertEqual(result.returncode, 0, result.stderr)
            evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
            evidence["environment"]["blockers"] = ["tool unavailable"]
            evidence_path.write_text(json.dumps(evidence), encoding="utf-8")
            result = run_validator(evidence_path)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("unresolved mandatory blocker", result.stderr)

    def test_launch_oserror_invalidates_previous_success(self):
        for launch_error in (
            FileNotFoundError("configured executable unavailable"),
            PermissionError("configured executable cannot be launched"),
        ):
            with self.subTest(error=launch_error.__class__.__name__):
                with tempfile.TemporaryDirectory() as directory:
                    evidence_path = Path(directory) / "evidence.json"
                    consumer_config = FIXTURES / "consumer-config.json"
                    commit = subprocess.run(
                        ["git", "rev-parse", "HEAD"],
                        cwd=ROOT,
                        capture_output=True,
                        text=True,
                        check=True,
                    ).stdout.strip()

                    result = run_generator(consumer_config, evidence_path, commit)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    validator = subprocess.run(
                        [
                            sys.executable,
                            str(VALIDATOR),
                            "--config",
                            str(consumer_config),
                            "--evidence",
                            str(evidence_path),
                        ],
                        cwd=ROOT,
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    self.assertEqual(validator.returncode, 0, validator.stderr)

                    with mock.patch.object(
                        generate_evidence.subprocess,
                        "run",
                        side_effect=launch_error,
                    ):
                        rerun = generate_evidence.main([
                            "--config",
                            str(consumer_config),
                            "--evidence",
                            str(evidence_path),
                            "--commit",
                            commit,
                        ])
                    self.assertNotEqual(rerun, 0)
                    self.assertTrue(evidence_path.is_file())

                    remaining = subprocess.run(
                        [
                            sys.executable,
                            str(VALIDATOR),
                            "--config",
                            str(consumer_config),
                            "--evidence",
                            str(evidence_path),
                        ],
                        cwd=ROOT,
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    self.assertNotEqual(remaining.returncode, 0)

    def test_config_error_invalidates_previous_success(self):
        with tempfile.TemporaryDirectory() as directory:
            evidence_path = Path(directory) / "evidence.json"
            evidence_path.write_text(
                json.dumps({"schema_version": 1, "generator": "old-success"}),
                encoding="utf-8",
            )
            result = generate_evidence.main([
                "--config",
                str(Path(directory) / "missing-config.json"),
                "--evidence",
                str(evidence_path),
            ])
            self.assertNotEqual(result, 0)
            if evidence_path.is_file():
                remaining = json.loads(evidence_path.read_text(encoding="utf-8"))
                self.assertNotEqual(remaining.get("generator"), "old-success")

    def test_interruption_is_recorded_as_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            evidence_path = Path(directory) / "evidence.json"
            commit = subprocess.run(
                ["git", "rev-parse", "HEAD"],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=True,
            ).stdout.strip()
            with mock.patch.object(
                generate_evidence.subprocess,
                "run",
                side_effect=KeyboardInterrupt(),
            ):
                result = generate_evidence.main([
                    "--config",
                    str(FIXTURES / "consumer-config.json"),
                    "--evidence",
                    str(evidence_path),
                    "--commit",
                    commit,
                ])
            self.assertNotEqual(result, 0)
            self.assertTrue(evidence_path.is_file())
            evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
            self.assertTrue(evidence["environment"]["blockers"])

    def test_output_directory_write_error_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            evidence_path = Path(directory) / "evidence"
            evidence_path.mkdir()
            result = generate_evidence.main([
                "--config",
                str(FIXTURES / "consumer-config.json"),
                "--evidence",
                str(evidence_path),
                "--commit",
                "1" * 40,
            ])
            self.assertNotEqual(result, 0)

    def test_unrelated_consumer_config_is_supported(self):
        consumer_config = FIXTURES / "consumer-config.json"
        with tempfile.TemporaryDirectory() as directory:
            evidence_path = Path(directory) / "consumer-evidence.json"
            result = run_generator(consumer_config, evidence_path)
            self.assertEqual(result.returncode, 0, result.stderr)
            evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
            self.assertEqual(evidence["project"], "example/consumer")
            consumer_validator = subprocess.run(
                [
                    sys.executable,
                    str(VALIDATOR),
                    "--config",
                    str(consumer_config),
                    "--evidence",
                    str(evidence_path),
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(consumer_validator.returncode, 0, consumer_validator.stderr)


if __name__ == "__main__":
    unittest.main()
