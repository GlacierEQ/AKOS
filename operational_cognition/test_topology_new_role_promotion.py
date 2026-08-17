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
    SystemFirstOrchestrator,
    SystemNode,
    SystemRole,
)


def _work() -> WorkItem:
    goal = "build a missing execution boundary"
    expected_outcome = "measured new capability"
    return WorkItem(
        work_id="AKOS-TOPOLOGY-NEW-ROLE-001",
        goal=goal,
        target_system="new.target",
        operation=OperationClass.ANALYZE,
        source_kind=SourceKind.PRIVATE_CONNECTED,
        expected_outcome=expected_outcome,
        intent_binding=OperatorIntentBinding.bind(
            intent_id="AKOS-TOPOLOGY-NEW-ROLE-INTENT-001",
            source_ref="test://operator/new-role-intent",
            goal=goal,
            expected_outcome=expected_outcome,
        ),
    )


def test_missing_execution_role_uses_objective_baseline_not_fake_incumbent():
    source = SystemNode(
        name="source",
        roles=frozenset({SystemRole.SOURCE}),
        systems=frozenset({"new.target"}),
        operations=frozenset(OperationClass),
    )
    snapshot = ArchitectureSnapshot(
        snapshot_id="no-execution-role",
        source_refs=("test://topology",),
        nodes=(source,),
        verified=True,
    )

    decision = SystemFirstOrchestrator().evaluate_proposal(
        _work(),
        snapshot,
        ProposalKind.NEW_RUNNER,
    )

    assert decision.allowed is True
    assert decision.mode is InfrastructureMode.BUILD_NEW
    assert decision.incumbent_node is None
    assert all("against the incumbent" not in item for item in decision.promotion_requirements)
    assert any("target objective" in item for item in decision.promotion_requirements)
    assert any("reference baseline" in item for item in decision.promotion_requirements)
