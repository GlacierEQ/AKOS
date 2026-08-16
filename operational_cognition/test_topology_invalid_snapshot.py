from operational_cognition.engine import OperationClass, SourceKind, WorkItem
from operational_cognition.topology import (
    ArchitectureSnapshot,
    InfrastructureMode,
    ProposalKind,
    SystemFirstOrchestrator,
    SystemNode,
    SystemRole,
)


def test_invalid_topology_cannot_authorize_new_execution_plane():
    work = WorkItem(
        work_id="AKOS-TOPOLOGY-INVALID-001",
        goal="exercise invalid topology handling",
        target_system="example.target",
        operation=OperationClass.ANALYZE,
        source_kind=SourceKind.PRIVATE_CONNECTED,
        expected_outcome="no architecture mutation authorization",
    )
    duplicate = SystemNode(
        name="duplicate",
        roles=frozenset({SystemRole.SOURCE}),
        systems=frozenset({"example.target"}),
        operations=frozenset(OperationClass),
    )
    snapshot = ArchitectureSnapshot(
        snapshot_id="invalid-duplicate-nodes",
        source_refs=("test://topology",),
        nodes=(duplicate, duplicate),
        verified=True,
    )

    decision = SystemFirstOrchestrator().evaluate_proposal(
        work,
        snapshot,
        ProposalKind.NEW_RUNNER,
    )

    assert decision.allowed is False
    assert decision.reason == "invalid_architecture_snapshot"
    assert decision.mode is InfrastructureMode.BLOCKED
    assert decision.production_cutover_allowed is False
    assert "unique" in decision.required_action
