from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(name: str, rel: str):
    path = ROOT / rel
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


planner = load("plan_apex_objective", "tools/plan_apex_objective.py")
frontier = load("extract_apex_frontier_work", "tools/extract_apex_frontier_work.py")
reviewer = load("review_apex_challenger", "tools/review_apex_challenger.py")


def estate_graph() -> dict:
    return {
        "schema": "glaciereq.apex-capability-estate-graph.v1",
        "selection_mode": "CURRENT_BEST_REVISABLE",
        "graph_sha256": "g" * 64,
        "capabilities": {
            "cap-a": {
                "selections": [{
                    "repository": "GlacierEQ/a",
                    "implementation_refs": ["src/a.py"],
                    "evidence_refs": ["proof:a"],
                    "reason": "verified route",
                    "known_limits": ["bounded fixture"],
                }],
                "challengers": [{
                    "repository": "GlacierEQ/a",
                    "capability": "cap-a",
                    "state": "RESEARCH_CHALLENGER",
                    "source_refs": ["src/challenger.py"],
                    "promotion_requires": ["benchmark", "adversarial tests"],
                }],
                "donors": [{
                    "repository": "GlacierEQ/b",
                    "source": "src/donor.py",
                    "unique_value": ["cap-a"],
                    "preserve": True,
                }],
                "targets": [],
            },
            "cap-frontier": {
                "selections": [],
                "challengers": [],
                "donors": [],
                "targets": [{
                    "repository": "GlacierEQ/c",
                    "capability": "cap-frontier",
                    "state": "UNVERIFIED_TARGET",
                    "origin": "design",
                    "note": "future work",
                }],
            },
        },
    }


def test_objective_planner_uses_selected_route_and_exposes_composition_pressure() -> None:
    objective = {
        "schema": "glaciereq.apex-objective.v1",
        "objective_id": "o1",
        "required_capabilities": [{"capability": "cap-a", "priority": "P0", "required": True}],
    }
    plan = planner.plan_objective(estate_graph(), objective)
    assert plan["ready_for_execution"] is True
    assert plan["required_gaps"] == []
    assert plan["capabilities"][0]["state"] == "SELECTED_ROUTE_AVAILABLE"
    assert plan["capabilities"][0]["fitness_indicators"]["challenger_count"] == 1
    assert plan["composition_candidates"][0]["donor_repositories"] == ["GlacierEQ/b"]
    assert len(plan["plan_sha256"]) == 64


def test_objective_planner_blocks_required_frontier_gap() -> None:
    objective = {
        "schema": "glaciereq.apex-objective.v1",
        "objective_id": "o2",
        "required_capabilities": [{"capability": "cap-frontier", "priority": "P0", "required": True}],
    }
    plan = planner.plan_objective(estate_graph(), objective)
    assert plan["ready_for_execution"] is False
    assert plan["required_gaps"] == ["cap-frontier"]
    assert plan["capabilities"][0]["state"] == "TARGET_FRONTIER_GAP"


def frontier_objective() -> dict:
    return {
        "schema": "glaciereq.apex-objective.v1",
        "objective_id": "o-frontier",
        "required_capabilities": [
            {"capability": "cap-a", "priority": "P0", "required": True},
            {"capability": "cap-frontier", "priority": "P1", "required": True},
        ],
        "constraints": ["retain donor mechanisms"],
    }


def test_frontier_extractor_prioritizes_challenger_and_target_work() -> None:
    work = frontier.extract_work(estate_graph(), frontier_objective())
    kinds = {row["kind"] for row in work["items"]}
    assert kinds == {"CHALLENGER_ADVANCEMENT", "TARGET_FRONTIER_ADVANCEMENT"}
    assert any(row["capability"] == "cap-a" and row["proof_required"] for row in work["items"])
    assert any(row["capability"] == "cap-frontier" for row in work["items"])
    assert len(work["work_queue_sha256"]) == 64


def challenger_contract() -> dict:
    return {
        "repository": "GlacierEQ/a",
        "selection": {"capabilities": [{"capability": "cap-a", "implementation_refs": ["src/a.py"]}]},
        "challengers": [{
            "capability": "cap-a",
            "state": "RESEARCH_CHALLENGER",
            "source_refs": ["src/challenger.py"],
            "promotion_requires": ["benchmark", "adversarial tests"],
        }],
    }


def test_challenger_not_ready_when_declared_proof_missing() -> None:
    evidence = {
        "schema": "glaciereq.apex-challenger-evidence.v1",
        "challenger_head_sha": "c1",
        "current_selection_head_sha": "s1",
        "satisfied_requirements": ["benchmark"],
        "proof_refs": ["proof:1"],
        "benchmark_refs": ["bench:1"],
        "semantic_loss_review": {"requires_review": False},
    }
    result = reviewer.review(challenger_contract(), "cap-a", evidence)
    assert result["status"] == "NOT_READY"
    assert result["missing_requirements"] == ["adversarial tests"]


def test_challenger_eligible_only_with_proof_and_clean_loss_review() -> None:
    evidence = {
        "schema": "glaciereq.apex-challenger-evidence.v1",
        "challenger_head_sha": "c1",
        "current_selection_head_sha": "s1",
        "satisfied_requirements": ["benchmark", "adversarial tests"],
        "proof_refs": ["proof:1"],
        "benchmark_refs": ["bench:1"],
        "semantic_loss_review": {
            "requires_review": False,
            "lost_capabilities": [],
            "lost_selected_routes": [],
            "lost_donors": [],
        },
    }
    result = reviewer.review(challenger_contract(), "cap-a", evidence)
    assert result["status"] == "ELIGIBLE_FOR_PROMOTION_REVIEW"
    assert result["errors"] == []
    assert len(result["review_sha256"]) == 64


def test_challenger_cannot_bypass_semantic_loss_review() -> None:
    evidence = {
        "schema": "glaciereq.apex-challenger-evidence.v1",
        "challenger_head_sha": "c1",
        "current_selection_head_sha": "s1",
        "satisfied_requirements": ["benchmark", "adversarial tests"],
        "proof_refs": ["proof:1"],
        "benchmark_refs": [],
        "semantic_loss_review": {"requires_review": True, "lost_donors": [{"source": "src/donor.py"}]},
    }
    result = reviewer.review(challenger_contract(), "cap-a", evidence)
    assert result["status"] == "NOT_READY"
    assert "semantic-loss review requires human resolution" in result["errors"]

def test_frontier_generator_keeps_lineage_and_uses_outcome_driven_continuation() -> None:
    graph = estate_graph()
    first = frontier.extract_work(graph, frontier_objective())
    second = frontier.extract_work(graph, frontier_objective())
    assert first == second
    assert first["estate_graph_sha256"] == graph["graph_sha256"]
    target = next(row for row in first["items"] if row["kind"] == "TARGET_FRONTIER_ADVANCEMENT")
    assert target["repository"] == "GlacierEQ/c"
    assert target["origin"] == "design"
    assert target["note"] == "future work"
    assert target["state"] == "UNVERIFIED_TARGET"
    assert "smallest complete" not in target["next_action"]
    assert "verified capability gain" in target["next_action"]
    assert "objective-bound" in target["next_action"]
    assert target["objective_id"] == "o-frontier"
    assert first["requested_capabilities"] == ["cap-a", "cap-frontier"]
    assert first["objective_constraints"] == ["retain donor mechanisms"]


def test_frontier_plan_binding_limits_work_to_explicit_capabilities() -> None:
    graph = estate_graph()
    objective = {
        "schema": planner.OBJECTIVE_SCHEMA,
        "objective_id": "mission-exact",
        "description": "Complete every authorized capability of the composed mission.",
        "required_capabilities": [
            {"capability": "cap-frontier", "priority": "P0", "required": True},
        ],
    }
    plan = planner.plan_objective(graph, objective)
    work = frontier.extract_work(graph, objective_plan=plan)
    assert work["objective_id"] == "mission-exact"
    assert work["objective_bound"] is True
    assert work["item_count"] == 1
    assert {item["capability"] for item in work["items"]} == {"cap-frontier"}
    assert "mission-exact" in work["items"][0]["next_action"]
    assert "operator objective" not in work["items"][0]["next_action"].lower()


def test_unbound_frontier_is_capability_discovery_not_invented_operator_mission() -> None:
    graph = estate_graph()
    work = frontier.extract_work(graph)
    assert work["objective_bound"] is False
    assert work["item_count"] == 2
    for item in work["items"]:
        assert "Operator outcome" not in item["next_action"]
        assert item["capability"] in item["next_action"]


def test_frontier_rejects_plan_from_different_estate_revision() -> None:
    graph = estate_graph()
    objective = {
        "schema": planner.OBJECTIVE_SCHEMA,
        "objective_id": "mission-exact",
        "required_capabilities": [
            {"capability": "cap-frontier", "priority": "P0", "required": True}
        ],
    }
    plan = planner.plan_objective(graph, objective)
    plan["estate_graph_sha256"] = "mismatched"
    try:
        frontier.extract_work(graph, objective_plan=plan)
    except ValueError as exc:
        assert "estate graph" in str(exc)
    else:
        raise AssertionError("mismatched objective graph was accepted")


def test_frontier_preserves_objective_source_hash_and_deterministic_replay() -> None:
    graph = estate_graph()
    objective = {
        "schema": planner.OBJECTIVE_SCHEMA,
        "objective_id": "mission-exact",
        "required_capabilities": [
            {"capability": "cap-frontier", "priority": "P0", "required": True}
        ],
    }
    plan = planner.plan_objective(graph, objective)
    first = frontier.extract_work(graph, objective_plan=plan)
    second = frontier.extract_work(graph, objective_plan=plan)
    assert first == second
    assert first["objective_plan_sha256"] == plan["plan_sha256"]
    assert first["estate_graph_sha256"] == graph["graph_sha256"]


def test_frontier_does_not_emit_unrequested_graph_targets() -> None:
    objective = frontier_objective()
    objective["required_capabilities"] = [{"capability": "cap-a", "priority": "P0"}]
    work = frontier.extract_work(estate_graph(), objective)
    assert work["requested_capabilities"] == ["cap-a"]
    assert all(item["capability"] == "cap-a" for item in work["items"])
    assert not any(item["capability"] == "cap-frontier" for item in work["items"])


def test_frontier_fails_closed_without_real_objective() -> None:
    import pytest
    with pytest.raises(ValueError, match="bound Operator objective"):
        frontier.extract_work(estate_graph(), {})
    with pytest.raises(ValueError, match="required_capabilities"):
        frontier.extract_work(estate_graph(), {
            "schema": "glaciereq.apex-objective.v1", "objective_id": "empty"
        })


def test_frontier_retains_unmapped_required_capability_as_gap() -> None:
    objective = frontier_objective()
    objective["required_capabilities"].append({
        "capability": "missing-capability", "priority": "P0", "required": True
    })
    work = frontier.extract_work(estate_graph(), objective)
    assert work["unmapped_required_capabilities"] == ["missing-capability"]
    assert work["objective_id"] == "o-frontier"
