from operational_cognition.checkpoints import (
    CheckpointDecision,
    DependencyObservation,
    ExecutionState,
    classify_checkpoint_dependencies,
)


def test_optional_provider_failure_degrades_without_veto() -> None:
    decision = classify_checkpoint_dependencies(
        [
            DependencyObservation("mem0", True),
            DependencyObservation("supermemory", False),
            DependencyObservation("memoryplugin", True),
        ]
    )
    assert decision.execution_state is ExecutionState.DEGRADED
    assert decision.can_continue is True
    assert decision.global_veto is False
    assert decision.failed_dependencies == ("supermemory",)


def test_required_provider_with_alternate_route_degrades_not_blocks() -> None:
    decision = classify_checkpoint_dependencies(
        [
            DependencyObservation(
                "primary-provider",
                False,
                required_for_operation=True,
                alternate_route_available=True,
            )
        ]
    )
    assert decision.execution_state is ExecutionState.DEGRADED
    assert decision.can_continue is True


def test_specific_operation_blocks_only_without_required_route() -> None:
    decision = classify_checkpoint_dependencies(
        [
            DependencyObservation(
                "required-signing-service",
                False,
                required_for_operation=True,
                alternate_route_available=False,
                repair_action="restore_signing_service",
            )
        ]
    )
    assert decision.execution_state is ExecutionState.BLOCKED
    assert decision.can_continue is False
    assert decision.global_veto is False
    assert "required-signing-service" in (decision.exact_blocker or "")
    assert decision.repair_actions == (
        "required-signing-service:restore_signing_service",
    )


def test_healthy_dependencies_are_active() -> None:
    decision = classify_checkpoint_dependencies(
        [DependencyObservation("canonical-store", True)]
    )
    assert decision.execution_state is ExecutionState.ACTIVE
    assert decision.failed_dependencies == ()
