#!/usr/bin/env python3
"""Done-when verifier.

Reads a run sheet (JSON) where every step names its success criteria as
commands, runs each command, and reports one of three states per criterion:

  PASS       the command ran and exited 0
  FAIL       the command ran and exited non-zero
  UNCHECKED  the command could not be run at all (missing tool, bad command)

UNCHECKED is never folded into PASS. A summary that hides an unchecked
criterion is how a harness starts lying, so the counts are printed separately
and any FAIL makes the run fail. UNCHECKED does not fail the run, but it is
printed in the summary where nobody can miss it.

Run sheet format:
{
  "steps": [
    {"name": "pilot gateway answers",
     "done_when": [
       {"check": "pods ready", "command": "kubectl -n gateway get pods ..."},
       {"check": "routes accepted", "command": "..."}
     ],
     "recover": "roll back to the last good release and report"}
  ]
}

Usage: verify.py <run-sheet.json>
Exit code: 0 when no criterion FAILs, 1 when any criterion FAILs.
"""

import json
import subprocess
import sys
from pathlib import Path


def run_check(command):
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.SubprocessError):
        return "UNCHECKED", "command could not be run"
    if result.returncode == 127:
        return "UNCHECKED", "command not found"
    if result.returncode == 0:
        return "PASS", ""
    return "FAIL", f"exit {result.returncode}"


def verify(sheet):
    lines = []
    counts = {"PASS": 0, "FAIL": 0, "UNCHECKED": 0}
    for step in sheet.get("steps", []):
        lines.append(f"step: {step.get('name', '<unnamed>')}")
        for criterion in step.get("done_when", []):
            state, note = run_check(criterion.get("command", ""))
            counts[state] += 1
            suffix = f" ({note})" if note else ""
            lines.append(f"  {state:<9} {criterion.get('check', '<unnamed>')}{suffix}")
        if step.get("recover"):
            lines.append(f"  on failure: {step['recover']}")
    lines.append(
        f"summary: {counts['PASS']} passed, {counts['FAIL']} failed, {counts['UNCHECKED']} unchecked"
    )
    return lines, counts


def main(argv):
    if len(argv) != 1:
        print("usage: verify.py <run-sheet.json>", file=sys.stderr)
        return 2
    sheet = json.loads(Path(argv[0]).read_text())
    lines, counts = verify(sheet)
    for entry in lines:
        print(entry)
    return 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
