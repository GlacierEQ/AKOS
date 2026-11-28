from __future__ import annotations

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS_DIR = ROOT / ".github" / "workflows"
SHA_PINNED_USES_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_./-]+@[0-9a-f]{40}$")

HARDENED_WORKFLOWS = (
    "ci.yml",
    "codeql.yml",
    "security-scan.yml",
    "akos-runtime-ci.yml",
)


def _load_workflow(name: str) -> dict:
    payload = yaml.safe_load((WORKFLOWS_DIR / name).read_text(encoding="utf-8"))
    assert isinstance(payload, dict)
    return payload


def test_no_workflow_executes_on_self_hosted_runner() -> None:
    for workflow_path in sorted(WORKFLOWS_DIR.glob("*.y*ml")):
        payload = yaml.safe_load(workflow_path.read_text(encoding="utf-8"))
        assert isinstance(payload, dict)
        jobs = payload.get("jobs") or {}
        for job_id, job in jobs.items():
            if not isinstance(job, dict):
                continue
            runs_on = job.get("runs-on")
            labels = [runs_on] if isinstance(runs_on, str) else list(runs_on or [])
            lowered = {str(label).lower() for label in labels}
            assert "self-hosted" not in lowered, (
                f"{workflow_path.name}:{job_id} must not use a reusable self-hosted runner"
            )
            assert "glaciereq-box" not in lowered, (
                f"{workflow_path.name}:{job_id} must not target glaciereq-box"
            )


def test_hardened_workflows_pin_actions_to_full_commit_shas() -> None:
    for workflow_name in HARDENED_WORKFLOWS:
        payload = _load_workflow(workflow_name)
        jobs = payload.get("jobs") or {}
        assert jobs, f"{workflow_name} must define jobs"
        for job_id, job in jobs.items():
            assert job.get("runs-on") == "ubuntu-latest", (
                f"{workflow_name}:{job_id} must run on ubuntu-latest"
            )
            steps = job.get("steps") or []
            for step in steps:
                if not isinstance(step, dict) or "uses" not in step:
                    continue
                uses_ref = str(step["uses"]).strip()
                assert SHA_PINNED_USES_RE.fullmatch(uses_ref), (
                    f"{workflow_name}:{job_id} action must pin 40-hex commit SHA, got {uses_ref!r}"
                )


def test_security_scan_runs_gitleaks_and_bandit_on_hosted_runner() -> None:
    raw_text = (WORKFLOWS_DIR / "security-scan.yml").read_text(encoding="utf-8")
    assert "(self-hosted)" not in raw_text
    payload = _load_workflow("security-scan.yml")
    jobs = payload["jobs"]
    assert set(jobs) == {"gitleaks", "bandit"}
    for job_id, job in jobs.items():
        assert job["runs-on"] == "ubuntu-latest", f"{job_id} must run on ubuntu-latest"
    bandit_steps = jobs["bandit"]["steps"]
    assert any(
        str(step.get("uses", "")).startswith("actions/setup-python@")
        for step in bandit_steps
        if isinstance(step, dict)
    ), "bandit job must provision Python via actions/setup-python"


def test_codeql_analyzes_python_and_typescript_on_hosted_runner() -> None:
    payload = _load_workflow("codeql.yml")
    analyze_job = payload["jobs"]["analyze"]
    assert analyze_job["runs-on"] == "ubuntu-latest"
    languages = analyze_job["strategy"]["matrix"]["language"]
    assert "python" in languages
    assert "javascript-typescript" in languages
