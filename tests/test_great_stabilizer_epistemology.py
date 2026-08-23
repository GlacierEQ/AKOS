from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "tools" / "validate_great_stabilizer_epistemology.py"
spec = importlib.util.spec_from_file_location("great_stabilizer_validator", MODULE_PATH)
assert spec and spec.loader
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
validate_snapshot = module.validate_snapshot


def snapshot() -> dict:
    return {
        "schema": "glaciereq.great-stabilizer-epistemic-snapshot.v1",
        "system_identity": "AKOS_GREAT_STABILIZER",
        "intent": {
            "intent_id": "intent-1",
            "source_ref": "operator:turn-1",
            "goal": "build the ambitious system",
            "expected_outcome": "verified working system",
            "content_hash": "a" * 64,
        },
        "claims": [
            {
                "claim_id": "claim-1",
                "proposition": "provider A is currently reachable",
                "state": "OBSERVED",
                "scope": "provider A reachability at observation time",
                "evidence_refs": ["evidence-1"],
                "contradiction_refs": [],
            }
        ],
        "evidence": [
            {
                "evidence_id": "evidence-1",
                "source_ref": "provider:A/status",
                "source_revision": "receipt-1",
                "observed_at": "2026-08-23T11:00:00-10:00",
                "directness": "DIRECT_SOURCE_OBSERVATION",
                "independence_group": "provider-A",
                "scope": "provider A reachability at observation time",
                "known_limits": ["does not prove future availability"],
                "supports_claim_refs": ["claim-1"],
                "contradicts_claim_refs": [],
            }
        ],
        "contradictions": [],
        "uncertainties": [
            {
                "uncertainty_id": "uncertainty-1",
                "question": "will provider A remain reachable during deployment?",
                "why_material": "deployment depends on provider A",
                "claim_refs": ["claim-1"],
                "missing_evidence": ["deployment-window observation"],
                "possible_observations": ["probe provider before deployment"],
                "possible_experiments": [],
                "reversible_forward_actions": ["continue local build"],
                "next_action": "continue local build and re-probe before deployment",
                "information_gain_priority": 8,
            }
        ],
        "execution": {
            "state": "PLANNED",
            "objective_preserved": True,
            "execution_receipt_refs": [],
            "verification_refs": [],
            "readback_state": "PENDING",
            "recovery_ref": None,
            "next_action": "continue local build",
        },
    }


def test_valid_snapshot_passes() -> None:
    assert validate_snapshot(snapshot()) == []


def test_observed_claim_requires_evidence() -> None:
    payload = snapshot()
    payload["claims"][0]["evidence_refs"] = []
    errors = validate_snapshot(payload)
    assert "claim claim-1 state OBSERVED requires evidence" in errors


def test_corroboration_requires_independent_evidence_groups() -> None:
    payload = snapshot()
    payload["claims"][0]["state"] = "CORROBORATED"
    payload["evidence"].append(
        {
            **payload["evidence"][0],
            "evidence_id": "evidence-2",
            "source_ref": "projection:provider-A-status-copy",
        }
    )
    payload["claims"][0]["evidence_refs"].append("evidence-2")
    errors = validate_snapshot(payload)
    assert "claim claim-1 CORROBORATED requires at least two independent evidence groups" in errors


def test_independent_corroboration_passes() -> None:
    payload = snapshot()
    payload["claims"][0]["state"] = "CORROBORATED"
    payload["evidence"].append(
        {
            **payload["evidence"][0],
            "evidence_id": "evidence-2",
            "source_ref": "independent-monitor:provider-A",
            "independence_group": "independent-monitor",
        }
    )
    payload["claims"][0]["evidence_refs"].append("evidence-2")
    assert validate_snapshot(payload) == []


def test_contradiction_requires_decisive_observation_and_real_claims() -> None:
    payload = snapshot()
    payload["claims"].append(
        {
            "claim_id": "claim-2",
            "proposition": "provider A is unreachable",
            "state": "PROVIDED",
            "scope": "provider A reachability at observation time",
            "evidence_refs": [],
            "contradiction_refs": ["contradiction-1"],
        }
    )
    payload["claims"][0]["state"] = "CONTRADICTED"
    payload["claims"][0]["contradiction_refs"] = ["contradiction-1"]
    payload["contradictions"] = [
        {
            "contradiction_id": "contradiction-1",
            "proposition": "provider A reachability",
            "claim_refs": ["claim-1", "claim-2"],
            "scope_overlap": "same provider and time window",
            "shared_upstream_dependencies": [],
            "resolution_hypotheses": ["transient provider failure"],
            "next_decisive_observation": "probe provider directly again",
            "safe_forward_actions": ["continue local build"],
        }
    ]
    assert validate_snapshot(payload) == []


def test_operating_claim_requires_observed_readback() -> None:
    payload = snapshot()
    payload["execution"]["state"] = "OBSERVED_IN_OPERATION"
    payload["execution"]["readback_state"] = "PENDING"
    errors = validate_snapshot(payload)
    assert "OBSERVED_IN_OPERATION requires readback_state=OBSERVED" in errors


def test_failed_execution_requires_next_action_not_objective_reduction() -> None:
    payload = snapshot()
    payload["execution"]["state"] = "FAILED"
    payload["execution"]["next_action"] = None
    errors = validate_snapshot(payload)
    assert "FAILED or ROLLED_BACK execution requires next_action" in errors
