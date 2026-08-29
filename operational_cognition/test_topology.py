from __future__ import annotations

import unittest

from operational_cognition.engine import (
    OperationClass,
    OperatorIntentBinding,
    SourceKind,
    WorkItem,
)
from operational_cognition.topology import (
    ArchitectureSnapshot,
    InfrastructureMode,
    ProposalKind,
    RouteState,
    SystemFirstOrchestrator,
    SystemNode,
    SystemRole,
)


ALL_OPERATIONS = frozenset(OperationClass)


def work(target_system: str = "github_actions.private_workload_ci") -> WorkItem:
    goal = "Validate a private AKOS workload"
    expected_outcome = "a receipt-backed test result"
    binding = OperatorIntentBinding.bind(
        intent_id="AKOS-TOPOLOGY-INTENT-001",
        source_ref="test://operator/topology-intent",
        goal=goal,
        expected_outcome=expected_outcome,
    )
    return WorkItem(
        work_id="AKOS-TOPOLOGY-001",
        goal=goal,
        target_system=target_system,
        operation=OperationClass.ANALYZE,
        source_kind=SourceKind.PRIVATE_CONNECTED,
        expected_outcome=expected_outcome,
        intent_binding=binding,
    )


def apex_logic_snapshot(
    *,
    execution_systems: frozenset[str] = frozenset(
        {"github_actions.private_workload_ci"}
    ),
    include_control: bool = True,
    include_execution: bool = True,
    include_receipt: bool = True,
    verified: bool = True,
) -> ArchitectureSnapshot:
    nodes = [
        SystemNode(
            name="GlacierEQ/AKOS",
            roles=frozenset({SystemRole.SOURCE, SystemRole.APEX_LOGIC}),
            systems=frozenset({"github_actions.private_workload_ci"}),
            operations=ALL_OPERATIONS,
            private=True,
            authoritative_for=frozenset({"akos_policy"}),
            source_ref="AKOS_MANIFEST.yaml",
        )
    ]
    if include_control:
        nodes.append(
            SystemNode(
                name="GlacierEQ/llm-runner-teams",
                roles=frozenset({SystemRole.CONTROL_PLANE}),
                systems=frozenset({"github_actions.private_workload_ci"}),
                operations=ALL_OPERATIONS,
                private=True,
                source_ref="policy/no-private-actions.json",
            )
        )
    if include_execution:
        nodes.append(
            SystemNode(
                name="GlacierEQ/public-actions-runner-host",
                roles=frozenset({SystemRole.EXECUTION_PLANE}),
                systems=execution_systems,
                operations=ALL_OPERATIONS,
                private=False,
                authoritative_for=frozenset({"github_actions.private_workload_ci"}),
                source_ref="config/action-face-actions.json",
            )
        )
    if include_receipt:
        nodes.append(
            SystemNode(
                name="GlacierEQ/llm-runner-teams/results",
                roles=frozenset({SystemRole.RECEIPT_PLANE}),
                systems=frozenset({"*"}),
                operations=ALL_OPERATIONS,
                private=True,
                source_ref="results/<job_id>.json",
            )
        )
    return ArchitectureSnapshot(
        snapshot_id="AKOS-TOPOLOGY-2026-07-21",
        source_refs=(
            "GlacierEQ/AKOS:AKOS_MANIFEST.yaml",
            "GlacierEQ/public-actions-runner-host:README.md",
            "GlacierEQ/llm-runner-teams:README.md",
        ),
        nodes=tuple(nodes),
        verified=verified,
    )


class SystemFirstTopologyTests(unittest.TestCase):
    def setUp(self):
        self.orchestrator = SystemFirstOrchestrator()

    def test_unverified_or_missing_topology_is_discovery_telemetry_not_authority(self):
        route = self.orchestrator.resolve(work(), None)
        self.assertEqual(route.state, RouteState.DISCOVER)
        self.assertEqual(route.reason, "verified_topology_not_yet_observed")
        self.assertIn("parallel with reversible progress", route.next_action)
        self.assertEqual(
            route.telemetry_gap,
            "verified topology observation unavailable",
        )

        route = self.orchestrator.resolve(
            work(),
            apex_logic_snapshot(verified=False),
        )
        self.assertEqual(route.state, RouteState.DISCOVER)

    def test_reversible_runner_can_advance_while_topology_discovery_continues(self):
        decision = self.orchestrator.evaluate_proposal(
            work(),
            None,
            ProposalKind.NEW_RUNNER,
        )
        self.assertTrue(decision.allowed)
        self.assertEqual(decision.mode, InfrastructureMode.CHALLENGE)
        self.assertEqual(
            decision.reason,
            "reversible_challenger_allowed_during_parallel_discovery",
        )
        self.assertFalse(decision.production_cutover_allowed)
        self.assertIn("continuing architecture discovery", decision.required_action)
        self.assertIn(
            "continue architecture discovery in parallel",
            decision.comparison_obligations,
        )

    def test_existing_public_execution_route_is_resolved(self):
        route = self.orchestrator.resolve(work(), apex_logic_snapshot())
        self.assertEqual(route.state, RouteState.READY)
        self.assertEqual(
            route.execution_node,
            "GlacierEQ/public-actions-runner-host",
        )
        self.assertEqual(route.control_node, "GlacierEQ/llm-runner-teams")
        self.assertEqual(
            route.receipt_node,
            "GlacierEQ/llm-runner-teams/results",
        )
        self.assertNotIn("GlacierEQ/AKOS", [route.execution_node])

    def test_private_duplicate_stays_blocked_but_challenger_path_is_explicit(self):
        decision = self.orchestrator.evaluate_proposal(
            work(),
            apex_logic_snapshot(),
            ProposalKind.PRIVATE_WORKFLOW,
        )
        self.assertFalse(decision.allowed)
        self.assertEqual(
            decision.reason,
            "private_workflow_duplicates_existing_execution_plane",
        )
        self.assertEqual(decision.mode, InfrastructureMode.USE_EXISTING)
        self.assertIn("isolated execution challenger", decision.required_action)

    def test_existing_runner_is_benchmark_not_veto_for_new_runner(self):
        decision = self.orchestrator.evaluate_proposal(
            work(),
            apex_logic_snapshot(),
            ProposalKind.NEW_RUNNER,
        )
        self.assertTrue(decision.allowed)
        self.assertEqual(
            decision.reason,
            "execution_challenger_allowed_against_incumbent",
        )
        self.assertEqual(decision.mode, InfrastructureMode.CHALLENGE)
        self.assertEqual(decision.challenger_role, SystemRole.EXECUTION_PLANE)
        self.assertEqual(
            decision.incumbent_node,
            "GlacierEQ/public-actions-runner-host",
        )
        self.assertFalse(decision.production_cutover_allowed)
        self.assertIn("race it against", decision.required_action)
        self.assertTrue(
            any(
                "representative workloads" in obligation
                for obligation in decision.comparison_obligations
            )
        )
        self.assertTrue(
            any(
                "retain both execution paths" in obligation
                for obligation in decision.comparison_obligations
            )
        )
        self.assertTrue(decision.promotion_requirements)

    def test_control_plane_challenger_competes_with_control_incumbent(self):
        decision = self.orchestrator.evaluate_proposal(
            work(),
            apex_logic_snapshot(),
            ProposalKind.NEW_CONTROL_PLANE,
        )
        self.assertTrue(decision.allowed)
        self.assertEqual(
            decision.reason,
            "control_challenger_allowed_against_incumbent",
        )
        self.assertEqual(decision.challenger_role, SystemRole.CONTROL_PLANE)
        self.assertEqual(decision.incumbent_node, "GlacierEQ/llm-runner-teams")
        self.assertNotEqual(
            decision.incumbent_node,
            "GlacierEQ/public-actions-runner-host",
        )
        self.assertTrue(
            any(
                "routing and authority decisions" in obligation
                for obligation in decision.comparison_obligations
            )
        )
        self.assertFalse(decision.production_cutover_allowed)

    def test_unregistered_route_allows_extension_and_challenger_race(self):
        target = work("document_packaging.private_workload")
        snapshot = apex_logic_snapshot(
            execution_systems=frozenset({"github_actions.private_workload_ci"})
        )
        route = self.orchestrator.resolve(target, snapshot)
        self.assertEqual(route.state, RouteState.EXTEND_EXISTING)
        self.assertIn("incumbent baseline", route.next_action)
        self.assertIn("challenger", route.next_action)

        catalog = self.orchestrator.evaluate_proposal(
            target,
            snapshot,
            ProposalKind.CATALOG_ACTION,
        )
        self.assertTrue(catalog.allowed)
        self.assertEqual(catalog.mode, InfrastructureMode.EXTEND)
        self.assertFalse(catalog.production_cutover_allowed)
        self.assertTrue(catalog.promotion_requirements)

        runner = self.orchestrator.evaluate_proposal(
            target,
            snapshot,
            ProposalKind.NEW_RUNNER,
        )
        self.assertTrue(runner.allowed)
        self.assertEqual(runner.mode, InfrastructureMode.CHALLENGE)
        self.assertFalse(runner.production_cutover_allowed)

    def test_ready_route_can_stage_improvement_without_false_cutover(self):
        decision = self.orchestrator.evaluate_proposal(
            work(),
            apex_logic_snapshot(),
            ProposalKind.ADAPTER,
        )
        self.assertTrue(decision.allowed)
        self.assertEqual(decision.mode, InfrastructureMode.EXTEND)
        self.assertEqual(
            decision.reason,
            "measured_extension_allowed_against_ready_baseline",
        )
        self.assertFalse(decision.production_cutover_allowed)
        self.assertIn("measure", decision.required_action)

    def test_execution_without_receipt_plane_stays_live_and_repairable(self):
        snapshot = apex_logic_snapshot(include_receipt=False)
        route = self.orchestrator.resolve(work(), snapshot)
        self.assertEqual(route.state, RouteState.DEGRADED_READY)
        self.assertEqual(
            route.reason,
            "existing_route_resolved_with_telemetry_gap",
        )
        self.assertEqual(
            route.execution_node,
            "GlacierEQ/public-actions-runner-host",
        )
        self.assertEqual(
            route.telemetry_gap,
            "no supporting receipt plane is bound",
        )
        self.assertIn("do not confuse", route.next_action)

        repair = self.orchestrator.evaluate_proposal(
            work(),
            snapshot,
            ProposalKind.ROUTE_BINDING,
        )
        self.assertTrue(repair.allowed)
        self.assertEqual(repair.mode, InfrastructureMode.EXTEND)
        self.assertEqual(repair.reason, "telemetry_repair_extension_allowed")
        self.assertFalse(repair.production_cutover_allowed)
        self.assertIn("verification telemetry", repair.required_action)

    def test_verified_absence_allows_new_execution_plane_without_false_cutover(self):
        snapshot = apex_logic_snapshot(include_execution=False)
        route = self.orchestrator.resolve(work(), snapshot)
        self.assertEqual(route.state, RouteState.BLOCKED)
        self.assertEqual(route.reason, "no_execution_plane_in_verified_topology")

        decision = self.orchestrator.evaluate_proposal(
            work(),
            snapshot,
            ProposalKind.NEW_RUNNER,
        )
        self.assertTrue(decision.allowed)
        self.assertEqual(decision.mode, InfrastructureMode.BUILD_NEW)
        self.assertEqual(decision.challenger_role, SystemRole.EXECUTION_PLANE)
        self.assertFalse(decision.production_cutover_allowed)
        self.assertIn("missing execution plane", decision.required_action)

    def test_control_challenge_does_not_claim_to_fix_missing_execution(self):
        snapshot = apex_logic_snapshot(include_execution=False)
        decision = self.orchestrator.evaluate_proposal(
            work(),
            snapshot,
            ProposalKind.NEW_CONTROL_PLANE,
        )
        self.assertTrue(decision.allowed)
        self.assertEqual(decision.mode, InfrastructureMode.CHALLENGE)
        self.assertEqual(decision.challenger_role, SystemRole.CONTROL_PLANE)
        self.assertEqual(decision.incumbent_node, "GlacierEQ/llm-runner-teams")
        self.assertIn("execution-plane blocker remains", decision.required_action)
        self.assertFalse(decision.production_cutover_allowed)

    def test_missing_control_plane_gets_role_correct_build_contract(self):
        snapshot = apex_logic_snapshot(include_control=False)
        decision = self.orchestrator.evaluate_proposal(
            work(),
            snapshot,
            ProposalKind.NEW_CONTROL_PLANE,
        )
        self.assertTrue(decision.allowed)
        self.assertEqual(decision.mode, InfrastructureMode.BUILD_NEW)
        self.assertEqual(decision.challenger_role, SystemRole.CONTROL_PLANE)
        self.assertIsNone(decision.incumbent_node)
        self.assertIn("routing and authority decisions", decision.required_action)
        self.assertFalse(decision.production_cutover_allowed)

    def test_duplicate_architecture_nodes_are_rejected(self):
        snapshot = apex_logic_snapshot()
        duplicate = ArchitectureSnapshot(
            snapshot_id=snapshot.snapshot_id,
            source_refs=snapshot.source_refs,
            nodes=snapshot.nodes + (snapshot.nodes[0],),
            verified=True,
        )
        route = self.orchestrator.resolve(work(), duplicate)
        self.assertEqual(route.state, RouteState.BLOCKED)
        self.assertEqual(route.reason, "invalid_architecture_snapshot")


if __name__ == "__main__":
    unittest.main()
