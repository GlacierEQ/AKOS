from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "manifests" / "runtime" / "AKOS_PROJECTION_CONTAMINATION_RECOVERY.json"
RECEIPTS = ROOT / "manifests" / "runtime" / "recovery_receipts"


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_recovery_index_requires_five_planes_and_freezes_old_repair_loop() -> None:
    payload = load(INDEX)
    assert payload["version"] == "0.6.0"
    for plane in ("implementation", "evidence", "projection", "target"):
        assert plane in payload["required_repo_planes"]
    assert "Missing proof or projection risk" in payload["preservation_rule"]
    compiler = payload["compiler_migration"]
    assert compiler["status"] == "ACTIVE"
    assert "evidence plus projection" in compiler["rule"]


def test_recovered_repositories_have_source_bound_receipts() -> None:
    payload = load(INDEX)
    entries = payload["recovery_receipts"]
    assert len(entries) == 4
    for entry in entries:
        assert entry["status"] == "RECOVERED"
        receipt = load(ROOT / entry["receipt"])
        assert receipt["repository"] == entry["repository"]
        assert receipt["recovery_head"] == entry["recovery_head"]
        assert receipt["classification"] == "MIXED"
        assert receipt["post_recovery_proof"]
        for proof in receipt["post_recovery_proof"]:
            assert proof["head_sha"] == entry["recovery_head"]
            assert proof["conclusion"] == "success"


def test_recovery_never_treats_public_truth_as_source_replacement() -> None:
    payload = load(INDEX)
    policies = payload["change_policy"]
    assert "repair evidence first" in policies["PROOF_DEFECT"]
    assert "repair the projection" in policies["PROJECTION_DEFECT"]
    assert "preserve corrected behavior" in policies["SOURCE_DEFECT"]
    assert payload["active_audit"]["repository"] == "GlacierEQ/spacex-telemetry"
