#!/usr/bin/env python3
"""Verify the PR evidence template exists and contains mandatory evidence fields."""

import sys
from pathlib import Path


template = Path(".github/pull_request_template.md")
required = (
    "Acceptance criteria evidence",
    "Command",
    "Exit code",
    "Result / blocker",
    "Security and architecture impact",
    "Risk acceptance",
)

if not template.is_file():
    print("ERROR: missing .github/pull_request_template.md", file=sys.stderr)
    raise SystemExit(1)

text = template.read_text(encoding="utf-8")
missing = [label for label in required if label not in text]
if missing:
    print("ERROR: PR template missing fields: " + ", ".join(missing), file=sys.stderr)
    raise SystemExit(1)

print("PASS: PR template contains mandatory evidence fields")
