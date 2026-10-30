"""Regression proof for source-preserving APEX evolution receipt validation.

Execute the actual Python embedded in the reusable workflow, rather than a
separate approximation of its behavior. No network or third-party YAML parser.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import textwrap

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github/workflows/apex-capability-evolution-reusable.yml"
GRAPH = "machine/capability-planes.json"
TARGET = "machine/target-contract.json"


def workflow_validator() -> str:
    contents = WORKFLOW.read_text(encoding="utf-8")
    start = "          python - <<'PY'\n"
    end = "          PY\n"
    assert contents.count(start) == 1, "expected exactly one receipt validator"
    python_source = contents.split(start, 1)[1].split(end, 1)[0]
    source = textwrap.dedent(python_source)
    compile(source, str(WORKFLOW), "exec")
    return source


def write_json(root: Path, name: str, value: dict) -> None:
    target = root / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def fixture(root: Path) -> tuple[dict, dict, dict, dict]:
    repository = "GlacierEQ/source-preservation-fixture"
    graph = {
        "repository": repository,
        "selection": {"mode": "CURRENT_BEST_REVISABLE", "capabilities": []},
        "challengers": [], "capability_donors": [], "target": {"items": []},
        # Original source location must remain literal, not become a
        # non-existent sovereign replacement merely to pass a terminology gate.
        "source_paths": ["src/pipecat/services/canonical.py"],
    }
    target = {
        "repository": repository,
        "schema": "glaciereq.repo-target-contract.v4",
        "apex": {"capability_graph": GRAPH, "selection_mode": "CURRENT_BEST_REVISABLE"},
        "historical_status_literal": "CANONICAL_POSITION_RESOLVED",
    }
    excellence = {
        "schema": "glaciereq.repo-excellence-state.v3",
        "selection_state": "CURRENT_BEST_REVISABLE",
        "selection_challengeable": True,
        "capability_donor_preservation": True,
        "target_state": "ACTIVE_FRONTIER",
    }
    scores = {
        "schema": "glaciereq.repo-excellence-scores.v2",
        "scoring_mode": "OBJECTIVE_RELATIVE_MULTIDIMENSIONAL",
        "selection_mode": "CURRENT_BEST_REVISABLE",
        "selection": {"challengeable": True},
    }
    write_json(root, GRAPH, graph)
    write_json(root, TARGET, target)
    write_json(root, "machine/excellence-state.json", excellence)
    write_json(root, "machine/excellence-scores.json", scores)
    for name in ("scripts/verify_public_surface.py", "scripts/operate.py",
                 "README.md", "AKOS.md"):
        file = root / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(
            "Historical path: examples/canonical-metrics/README.md\n"
            "Prior status: TARGET_CONTRACT_FROZEN and PROMOTED_LEAF\n"
            "Retired contract reference: projection_non_interference.v1\n",
            encoding="utf-8",
        )
    return graph, target, excellence, scores


def run_workflow_validator(root: Path) -> tuple[subprocess.CompletedProcess[str], dict]:
    env = {
        **os.environ,
        "GRAPH_PATH": GRAPH,
        "TARGET_PATH": TARGET,
        "REPOSITORY": "GlacierEQ/source-preservation-fixture",
        "HEAD_SHA": "fixture-commit-sha",
    }
    execution = subprocess.run(
        [sys.executable, "-c", workflow_validator()],
        cwd=root, env=env, capture_output=True, text=True, check=False,
    )
    receipt = root / "artifacts/apex-capability-evolution-receipt.json"
    assert receipt.exists(), execution.stderr
    return execution, json.loads(receipt.read_text(encoding="utf-8"))


def test_literal_historical_names_are_preserved_and_receipted(tmp_path: Path) -> None:
    fixture(tmp_path)
    execution, receipt = run_workflow_validator(tmp_path)
    assert execution.returncode == 0, execution.stderr + execution.stdout
    assert receipt["status"] == "PASS", receipt["errors"]
    assert receipt["errors"] == []
    for name, recorded_hash in receipt["active_surface_sha256"].items():
        assert hashlib.sha256((tmp_path / name).read_bytes()).hexdigest() == recorded_hash
    assert "canonical.py" in (tmp_path / GRAPH).read_text(encoding="utf-8")
    assert "canonical-metrics" in (tmp_path / "README.md").read_text(encoding="utf-8")


def test_nested_machine_governance_key_fails_without_rewriting_history(tmp_path: Path) -> None:
    graph, _, _, _ = fixture(tmp_path)
    graph["lineage"] = {"history": [{"governance_authority": "invalid"}]}
    write_json(tmp_path, GRAPH, graph)
    before = (tmp_path / GRAPH).read_bytes()
    execution, receipt = run_workflow_validator(tmp_path)
    assert execution.returncode == 1
    assert receipt["status"] == "FAIL"
    assert any(
        "project-governance authority key" in error
        and "lineage.history[0].governance_authority" in error
        for error in receipt["errors"]
    )
    assert (tmp_path / GRAPH).read_bytes() == before


def test_actual_evolution_invariant_is_still_enforced(tmp_path: Path) -> None:
    _, _, _, scores = fixture(tmp_path)
    scores["selection"]["challengeable"] = False
    write_json(tmp_path, "machine/excellence-scores.json", scores)
    execution, receipt = run_workflow_validator(tmp_path)
    assert execution.returncode == 1
    assert receipt["status"] == "FAIL"
    assert "fitness selection must remain challengeable" in receipt["errors"]
