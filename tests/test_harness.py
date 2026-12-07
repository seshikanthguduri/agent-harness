"""Tests for the guards and the verifier. Run: python3 -m pytest tests/ -q
(or the standalone runner at the bottom: python3 tests/test_harness.py)"""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(*args):
    return subprocess.run([sys.executable, *args], capture_output=True, text=True)


def test_manifests_pass_fixture_is_clean():
    result = run(str(ROOT / "guards/check_manifests.py"), str(ROOT / "guards/fixtures/pass.yaml"))
    assert result.returncode == 0, result.stdout + result.stderr


def test_manifests_fail_fixture_trips_every_rule():
    result = run(str(ROOT / "guards/check_manifests.py"), str(ROOT / "guards/fixtures/fail.yaml"))
    assert result.returncode == 1
    for rule in ("K8S001", "K8S002", "K8S003", "K8S004"):
        assert rule in result.stdout, f"{rule} missing from:\n{result.stdout}"
    for failure_line in result.stdout.strip().splitlines():
        assert "Fix:" in failure_line and "Source:" in failure_line


def test_terraform_pass_plan_is_clean():
    result = run(str(ROOT / "guards/check_terraform.py"), str(ROOT / "guards/fixtures/plan-pass.json"),
                 "--allowlist", str(ROOT / "guards/destroy-allowlist.txt"))
    assert result.returncode == 0, result.stdout + result.stderr


def test_terraform_fail_plan_trips_destroy_and_tags():
    result = run(str(ROOT / "guards/check_terraform.py"), str(ROOT / "guards/fixtures/plan-fail.json"),
                 "--allowlist", str(ROOT / "guards/destroy-allowlist.txt"))
    assert result.returncode == 1
    assert "TF001" in result.stdout and "TF002" in result.stdout


def test_terraform_allowlist_admits_the_destroy(tmp_path=None):
    allow = ROOT / "guards/fixtures/allowlist-test.txt"
    allow.write_text("aws_db_instance.orders\n")
    try:
        result = run(str(ROOT / "guards/check_terraform.py"), str(ROOT / "guards/fixtures/plan-fail.json"),
                     "--allowlist", str(allow))
        assert "TF001" not in result.stdout
        assert "TF002" in result.stdout  # the unrelated failure still fires
    finally:
        allow.unlink(missing_ok=True)


def test_verify_reports_three_states():
    result = run(str(ROOT / "verify/verify.py"), str(ROOT / "verify/run-sheet.example.json"))
    assert result.returncode == 1  # one FAIL criterion
    assert "1 passed, 1 failed, 1 unchecked" in result.stdout


def test_verify_unchecked_is_never_a_pass():
    sheet = {"steps": [{"name": "s", "done_when": [
        {"check": "cannot run", "command": "definitely-not-a-real-command-xyz"}]}]}
    sheet_path = ROOT / "verify/run-sheet.tmp.json"
    sheet_path.write_text(json.dumps(sheet))
    try:
        result = run(str(ROOT / "verify/verify.py"), str(sheet_path))
        assert result.returncode == 0  # unchecked does not fail the run
        assert "0 passed, 0 failed, 1 unchecked" in result.stdout
    finally:
        sheet_path.unlink(missing_ok=True)


if __name__ == "__main__":
    failures = 0
    for name, fn in sorted({k: v for k, v in globals().items() if k.startswith("test_")}.items()):
        try:
            fn()
            print(f"PASS {name}")
        except AssertionError as exc:
            failures += 1
            print(f"FAIL {name}: {exc}")
    raise SystemExit(1 if failures else 0)
