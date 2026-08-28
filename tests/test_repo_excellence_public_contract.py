import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "governance" / "glaciereq.repo-excellence-public-contract.v1.json"


def load_contract() -> dict:
    return json.loads(CONTRACT.read_text(encoding="utf-8"))


def test_projection_is_explicitly_non_secret_and_source_bound() -> None:
    contract = load_contract()
    source = contract["source_authority"]
    assert contract["projection_role"] == "public_non_secret_governance_projection"
    assert source["repository"] == "GlacierEQ/monolith"
    assert len(source["head_sha"]) == 40
    assert source["state_machine_path"] == "catalog/repo_excellence_state_machine.json"
    assert source["disposition_policy_path"] == "catalog/repo_excellence_disposition_policy.json"
    assert any(
        "Monolith remains the source authority" in item for item in contract["truth_boundary"]
    )


def test_state_machine_requires_monotonic_prerequisites() -> None:
    machine = load_contract()["state_machine"]
    states = machine["principal_states"]
    gates = machine["stage_gates"]
    assert states[0] == "DISCOVERED"
    assert states[-1] == "EVOLVING"
    assert gates["TARGET_CONTRACTED"] == "TARGET_CONTRACT_FROZEN"
    assert gates["SEEDED"] == "DONOR_PLAN_RESOLVED"
    assert gates["PROMOTED"] == "AUTHORITY_BOUND"
    assert gates["APEX_LOGIC"] == "APEX_LOGIC_POSITION_RESOLVED"
    assert gates["EVOLVING"] == "EVOLUTION_CURSOR_DEFINED"
    assert any("every prior stage gate" in item for item in machine["validation_invariants"])


def test_presentation_and_size_cannot_drive_disposition() -> None:
    policy = load_contract()["disposition_policy"]
    forbidden = set(policy["forbidden_reason_codes"])
    assert {
        "SMALL_REPO",
        "LOW_LOC",
        "LOW_FILE_COUNT",
        "THIN_REPO",
        "PRESENTATION_SIMPLIFICATION",
        "RECRUITER_SIMPLICITY",
        "REDUCE_REPO_COUNT",
        "CLEANUP_ONLY",
        "PORTFOLIO_TIDINESS",
    } <= forbidden
    assert "presentation_independent" in policy["required_true_fields"]
    assert "size_or_loc_not_dispositive" in policy["required_true_fields"]


def test_absorption_requires_equivalence_and_preserved_value() -> None:
    policy = load_contract()["disposition_policy"]
    assert {"DONOR_ONLY", "SUPERSEDE"} <= set(policy["equivalence_required_actions"])
    assert set(policy["equivalence_fields"]) == {
        "functional_equivalence_verified",
        "proof_equivalence_verified",
    }
    required = set(policy["required_true_fields"])
    assert {"unique_value_assessed", "unique_value_preserved", "lineage_preserved"} <= required


def test_young_repositories_default_to_maturation() -> None:
    rules = load_contract()["disposition_policy"]["rules"]
    assert any("default to maturation, not disposal" in rule for rule in rules)
