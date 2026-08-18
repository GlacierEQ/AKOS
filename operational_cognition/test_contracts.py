from __future__ import annotations

import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]

MACHINE_CONTRACTS = (
    "schemas/operational_cognition.schema.json",
    "schemas/akos_system_topology.schema.json",
    "schemas/operational_maturity.schema.json",
    "manifests/runtime/AKOS_OPERATIONAL_COGNITION.json",
    "manifests/runtime/AKOS_SYSTEM_TOPOLOGY.json",
    "manifests/runtime/AKOS_OPERATIONAL_MATURITY.json",
)


def test_machine_contracts_are_valid_json() -> None:
    for relative in MACHINE_CONTRACTS:
        with (ROOT / relative).open("r", encoding="utf-8") as handle:
            payload = json.load(handle)
        assert isinstance(payload, dict)


def test_operational_maturity_rejects_subjective_score_contract() -> None:
    path = ROOT / "manifests/runtime/AKOS_OPERATIONAL_MATURITY.json"
    with path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)
    assert payload["score_contract"]["unsupported_numeric_self_rating"] == "forbidden"
    assert payload["score_contract"]["unmeasured_state"] == "unassessed"


def test_artifact_lifecycle_is_complete_and_ordered() -> None:
    expected = [
        "located",
        "acquired",
        "hashed",
        "preserved",
        "parsed",
        "classified",
        "correlated",
        "drafted",
        "verified",
        "packaged",
        "stored",
        "logged",
        "ready_for_use",
    ]
    path = ROOT / "manifests/runtime/AKOS_OPERATIONAL_MATURITY.json"
    with path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)
    assert payload["artifact_lifecycle"] == expected


def test_repository_workflows_are_read_only_verification_only() -> None:
    workflow_root = ROOT / ".github" / "workflows"
    workflows = sorted(
        path
        for path in workflow_root.iterdir()
        if path.suffix.lower() in {".yml", ".yaml"}
    )
    assert workflows, "AKOS should own repository-local verification workflows"

    trusted_reusable_prefix = "GlacierEQ/apex-control-plane/.github/workflows/"
    pinned_ref = re.compile(r"^[0-9a-f]{40}$")

    for path in workflows:
        text = path.read_text(encoding="utf-8")
        payload = yaml.safe_load(text)
        assert isinstance(payload, dict), f"workflow is not a mapping: {path}"
        assert payload.get("permissions") == {"contents": "read"}, (
            f"repository workflow permissions must be exactly contents: read: {path}"
        )

        lowered = text.lower()
        for forbidden in (
            "pull_request_target",
            "secrets.",
            "apex_private_read_token",
            "apex_control_token",
        ):
            assert forbidden not in lowered, f"forbidden workflow capability {forbidden}: {path}"

        jobs = payload.get("jobs")
        assert isinstance(jobs, dict) and jobs, f"workflow has no jobs: {path}"
        checkout_steps = []
        reusable_jobs = []
        for job in jobs.values():
            assert isinstance(job, dict), f"workflow job is not a mapping: {path}"

            reusable = job.get("uses")
            if reusable is not None:
                assert "steps" not in job, f"reusable workflow job must not mix steps: {path}"
                assert "secrets" not in job, f"reusable workflow must not inherit secrets: {path}"
                reusable_text = str(reusable)
                assert reusable_text.startswith(trusted_reusable_prefix), (
                    f"reusable workflow must stay inside the trusted APEX execution plane: {path}"
                )
                assert "@" in reusable_text, f"reusable workflow must pin a source ref: {path}"
                ref = reusable_text.rsplit("@", 1)[1]
                assert pinned_ref.fullmatch(ref), (
                    f"reusable workflow must use an immutable 40-hex commit SHA: {path}"
                )
                reusable_jobs.append(job)
                continue

            steps = job.get("steps")
            assert isinstance(steps, list) and steps, f"workflow job has no steps: {path}"
            for step in steps:
                if not isinstance(step, dict):
                    continue
                if str(step.get("uses", "")).startswith("actions/checkout@"):
                    checkout_steps.append(step)
                    options = step.get("with") or {}
                    assert options.get("persist-credentials") is False, (
                        f"checkout credentials must not persist: {path}"
                    )
                    assert "repository" not in options, (
                        "verification workflows must not checkout "
                        f"another repository: {path}"
                    )
        assert checkout_steps or reusable_jobs, (
            f"workflow establishes neither local checkout nor trusted reusable verification: {path}"
        )


def test_node24_workspace_dependencies_are_lock_bound() -> None:
    root_package_path = ROOT / "package.json"
    runtime_package_path = ROOT / "runtime" / "package.json"
    lock_path = ROOT / "package-lock.json"
    runtime_ci_path = ROOT / ".github" / "workflows" / "akos-runtime-ci.yml"
    dockerfile_path = ROOT / "runtime" / "Dockerfile"
    runtime_manifest_path = ROOT / "runtime" / "RUNTIME_MANIFEST.yaml"

    root_package = json.loads(root_package_path.read_text(encoding="utf-8"))
    runtime_package = json.loads(runtime_package_path.read_text(encoding="utf-8"))
    lock = json.loads(lock_path.read_text(encoding="utf-8"))
    runtime_ci = runtime_ci_path.read_text(encoding="utf-8")
    dockerfile = dockerfile_path.read_text(encoding="utf-8")
    runtime_manifest = yaml.safe_load(runtime_manifest_path.read_text(encoding="utf-8"))

    assert root_package["workspaces"] == ["runtime"]
    assert root_package["engines"] == {"node": ">=24 <25", "npm": ">=11 <12"}
    assert root_package["packageManager"] == "npm@11.17.0"
    assert all("npm install" not in command for command in root_package["scripts"].values())

    assert runtime_package["engines"]["node"] == ">=24 <25"
    assert runtime_package["devDependencies"]["@types/node"].startswith("^24.")

    assert lock["lockfileVersion"] == 3
    assert lock["packages"][""]["workspaces"] == ["runtime"]
    assert lock["packages"][""]["engines"] == {"node": ">=24 <25", "npm": ">=11 <12"}
    assert lock["packages"]["runtime"]["engines"]["node"] == ">=24 <25"
    assert lock["packages"]["runtime"]["devDependencies"]["@types/node"].startswith("^24.")

    assert "npm ci --ignore-scripts --no-audit --no-fund" in runtime_ci
    assert "cache-dependency-path: package-lock.json" in runtime_ci
    assert "npm install" not in runtime_ci

    assert "COPY package.json package-lock.json ./" in dockerfile
    assert "npm ci --ignore-scripts --no-audit --no-fund" in dockerfile
    assert "npm install" not in dockerfile

    assert runtime_manifest["runtime"]["lock_authority"] == "../package-lock.json"
    assert runtime_manifest["runtime"]["install_semantics"] == "npm_ci_from_root_workspace_lock"


def test_verified_reversible_improvements_execute_without_redundant_permission() -> None:
    path = ROOT / "manifests/runtime/AKOS_OPERATIONAL_COGNITION.json"
    with path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)

    authority = payload["execution_authority"]
    assert authority["default_mode"] == "execute_verify_persist_report"
    assert authority["redundant_confirmation"] == "forbidden"
    assert authority["pr_is_completion_when_safe_release_remains"] is False
    assert authority["auto_execute_requires"] == [
        "clearly_beneficial",
        "objective_preserving",
        "within_standing_authority",
        "non_destructive_or_recoverable",
        "verified_or_immediately_verifiable",
    ]

    assert payload["mutation_gates"]["mutate_reversible"].startswith("auto_execute_if_")
    assert payload["mutation_gates"]["merge_verified_change"] == (
        "auto_execute_if_authorized_green_and_recoverable"
    )
    assert payload["mutation_gates"]["mutation_verification_bypass"] == "forbidden"
    assert "no_redundant_confirmation_after_green_gates" in payload["anti_loop_rules"]
    assert "no_pr_as_completion_when_safe_merge_is_authorized" in payload["anti_loop_rules"]
    assert payload["promotion_gate"]["human_review"] == (
        "required_only_when_confirmation_triggered"
    )


def test_progress_excellence_and_operator_authority_are_machine_bound() -> None:
    path = ROOT / "manifests/runtime/AKOS_OPERATIONAL_COGNITION.json"
    with path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)

    assert payload["priority_order"] == [
        "progress",
        "excellence",
        "proof",
        "governance",
    ]

    authority = payload["operator_authority"]
    assert authority["final_human_authority"] == "Casey Del Carpio Barton"
    assert authority["model_role"] == "expert_executor_with_delegated_authority"
    assert authority["authority_model"] == "decision_rights_not_status_hierarchy"
    assert authority["technical_judgment"] == "required"
    assert authority["challenge_weak_approaches"] == "required"
    assert authority["innovation"] == "required"
    assert authority["generated_artifact_override"] == "forbidden"
    assert authority["repository_or_gate_override"] == "forbidden"
    assert authority["system_objective_change_without_operator_authority"] == "forbidden"
    assert authority["operator_intent_preservation"] == "required"
    assert authority["intent_binding"]["required_at_intake"] is True
    assert authority["intent_binding"]["self_attested_preserved_boolean_is_sufficient"] is False

    progress = payload["progress_standard"]
    assert progress["mutation_forward_delta"] == "required"
    assert progress["smallest_change_as_default"] == "forbidden"
    assert progress["minimum_viable_scope_as_default"] == "forbidden"
    assert progress["selection_rule"] == "strongest_coherent_advance_under_operator_intent"
    assert progress["delta_contract"]["before_and_after_must_differ"] is True
    assert (
        progress["delta_contract"]["provider_receipt_must_be_authoritative_for_active_record"]
        is True
    )
    assert progress["delta_contract"]["plain_text_assertion_is_sufficient"] is False

    excellence = payload["excellence_standard"]
    assert excellence["completion_level"] == "top_tier"
    assert excellence["known_stronger_feasible_path_ignored"] == "forbidden"
    assert excellence["quality_ceiling_assessed"] == "required"
    assert excellence["material_quality_blocker_at_completion"] == "forbidden"
    assert excellence["criterion_contract"]["not_applicable_requires_nonempty_rationale"] is True
    assert (
        excellence["criterion_contract"]["evidence_must_bind_to_authoritative_record_receipt"]
        is True
    )
    assert set(excellence["required_dimensions"]) == {
        "architecture",
        "correctness",
        "maintainability",
        "failure_handling",
        "security",
        "testing",
        "integration",
        "documentation",
        "operational_completeness",
    }

    lifecycle = payload["advance_receipt_lifecycle"]
    assert lifecycle["revisioned"] is True
    assert lifecycle["superseded_receipts_preserved"] is True
    assert lifecycle["decision_uses"] == "latest_revision"

    anti_loop_rules = payload["anti_loop_rules"]
    assert "no_governance_substitution_for_progress" in anti_loop_rules
    assert "no_completion_below_top_tier_quality" in anti_loop_rules
    assert "no_self_attested_operator_intent_as_sole_authority" in anti_loop_rules
    assert "no_model_or_generated_artifact_override_of_operator_intent" in anti_loop_rules
    assert "no_suppression_of_agent_judgment_challenge_or_innovation" in anti_loop_rules
    assert "no_fabricated_or_unbound_excellence_evidence" in anti_loop_rules
    assert "no_mutation_verification_bypass" in anti_loop_rules
    assert "no_discarding_advance_receipt_history_during_repair" in anti_loop_rules

    promotion = payload["promotion_gate"]
    assert promotion["immutable_operator_intent_binding"] == "required"
    assert promotion["evidence_bound_positive_progress_delta_for_mutation"] == "required"
    assert promotion["top_tier_excellence_for_mutation"] == "required"
    assert promotion["authoritative_mutation_validation"] == "required"

    law = (ROOT / "APEX_PROGRESS_EXCELLENCE_AUTHORITY.md").read_text(encoding="utf-8")
    agent_contract = (ROOT / "contracts/AKOS-AGENT-CONTRACT-001.md").read_text(
        encoding="utf-8"
    )
    assert "PROGRESS -> EXCELLENCE -> PROOF -> GOVERNANCE" in law
    assert "EXCELLENCE` has one accepted completion level: `top_tier`" in law
    assert "Authority is a decision-rights contract, not a status hierarchy." in law
    assert "Authority is a decision-rights contract, not a status hierarchy." in agent_contract
    assert "subordinate execution instrument" not in law.lower()
    assert "subordinate execution instrument" not in agent_contract.lower()
