from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from validate_apex_capability_evolution import REQUIRED_FITNESS, validate_contract
from build_apex_capability_estate_graph import build_graph, compare_graphs


def contract(repository: str, *, family_id: str = "family-x", role: str = "HEAD", head_repository: str | None = None):
    head_repository = head_repository or repository
    return {
        "schema": "glaciereq.repository-capability-evolution.v2",
        "repository": repository,
        "intent": {},
        "implementation": {},
        "evidence": {
            "verified_checkpoint_head": "test-sha",
            "proof_receipts": [],
        },
        "selection": {
            "mode": "COMPOSE_AND_EVOLVE",
            "challengeable": True,
            "capabilities": [],
            "fitness_dimensions": sorted(REQUIRED_FITNESS),
            "reevaluate_on": ["new_evidence", "new_capability"],
        },
        "challengers": [],
        "capability_donors": [],
        "projection": {
            "projection_may_overwrite_intent_or_target": False,
        },
        "target": {"items": []},
        "lineage": {
            "verified_checkpoints": [],
            "migration": {},
            "recovery_rule": "preserve_reconcile_continue",
        },
        "apex": {
            "selection_mode": "COMPOSE_AND_EVOLVE",
            "operator_objective_precedence": True,
            "capability_donor_preservation": True,
        },
        "family_routing": {
            "family_id": family_id,
            "role": role,
            "head_repository": head_repository,
            "mastered_capabilities": [],
            "routable_capabilities": [],
            "invocation_surfaces": [],
            "routing_privilege": "ROUTING_COMPOSITION_ONLY",
            "capability_truth_privilege": False,
            "head_implementation_revisable": True,
        },
    }


class UpwardCapabilitySemanticsTests(unittest.TestCase):
    def test_head_label_does_not_require_self_designation_or_fixed_mastery_bundle(self):
        payload = contract("GlacierEQ/a", head_repository="GlacierEQ/b")
        self.assertEqual(validate_contract(payload), [])

    def test_empty_current_selection_is_valid_discovery_state(self):
        payload = contract("GlacierEQ/a")
        payload["evidence"].pop("verified_checkpoint_head")
        self.assertEqual(validate_contract(payload), [])

    def test_multiple_routing_candidates_become_composition_telemetry(self):
        graph = build_graph([
            contract("GlacierEQ/a"),
            contract("GlacierEQ/b"),
        ])
        family = graph["families"]["family-x"]
        self.assertEqual(set(family["routing_candidates"]), {"GlacierEQ/a", "GlacierEQ/b"})
        self.assertFalse(graph["invariants"]["global_veto"])
        self.assertTrue(graph["invariants"]["routing_conflicts_create_composition_work_not_global_veto"])

    def test_semantic_loss_is_review_coordinate_not_erasure(self):
        before = {
            "capabilities": {
                "memory": {
                    "selections": [{"repository": "GlacierEQ/a"}],
                    "donors": [{"repository": "GlacierEQ/b", "source": "old"}],
                }
            },
            "families": {},
        }
        after = {
            "capabilities": {
                "memory": {
                    "selections": [],
                    "donors": [],
                }
            },
            "families": {},
        }
        result = compare_graphs(before, after)
        self.assertTrue(result["requires_review"])
        self.assertEqual(result["lost_selected_routes"][0]["repository"], "GlacierEQ/a")
        self.assertEqual(result["lost_donors"][0]["repository"], "GlacierEQ/b")


if __name__ == "__main__":
    unittest.main()
