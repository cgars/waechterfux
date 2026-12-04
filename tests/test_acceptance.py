import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = ROOT / "scripts" / "verify_evidence.py"
FIXTURES = ROOT / "tests" / "fixtures"


def run_validator(path):
    return subprocess.run(
        [sys.executable, str(VALIDATOR), str(path)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


class EvidenceAcceptanceTests(unittest.TestCase):
    def test_positive_fixture_passes(self):
        result = run_validator(FIXTURES / "positive-evidence.json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("PASS:", result.stdout)

    def test_deliberately_failing_fixture_is_rejected(self):
        result = run_validator(FIXTURES / "failing-evidence.json")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("failed mandatory command", result.stderr)

    def test_missing_evidence_file_is_rejected(self):
        result = run_validator(FIXTURES / "does-not-exist.json")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("missing required evidence file", result.stderr)

    def test_missing_required_criterion_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            evidence_path = Path(directory) / "missing-criterion.json"
            evidence = json.loads(
                (FIXTURES / "positive-evidence.json").read_text(encoding="utf-8")
            )
            evidence["criteria"] = evidence["criteria"][:-1]
            evidence_path.write_text(json.dumps(evidence), encoding="utf-8")

            result = run_validator(evidence_path)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("missing required evidence criterion ids", result.stderr)

    def test_failed_mandatory_command_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            evidence_path = Path(directory) / "failed-command.json"
            evidence = json.loads(
                (FIXTURES / "positive-evidence.json").read_text(encoding="utf-8")
            )
            evidence["criteria"][0]["commands"][0]["exit_code"] = 1
            evidence_path.write_text(json.dumps(evidence), encoding="utf-8")

            result = run_validator(evidence_path)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("failed mandatory command", result.stderr)


if __name__ == "__main__":
    unittest.main()
