from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Iterable


class ExecutionState(str, Enum):
    ACTIVE = "ACTIVE"
    DEGRADED = "DEGRADED"
    BLOCKED = "BLOCKED"


@dataclass(frozen=True, slots=True)
class DependencyObservation:
    name: str
    healthy: bool
    required_for_operation: bool = False
    alternate_route_available: bool = True
    repair_action: str = "repair_and_reverify"


@dataclass(frozen=True, slots=True)
class CheckpointDecision:
    execution_state: ExecutionState
    failed_dependencies: tuple[str, ...]
    repair_actions: tuple[str, ...]
    global_veto: bool
    exact_blocker: str | None = None

    @property
    def can_continue(self) -> bool:
        return self.execution_state is not ExecutionState.BLOCKED


def classify_checkpoint_dependencies(
    observations: Iterable[DependencyObservation],
) -> CheckpointDecision:
    """Apply AKOS-LAW-022.

    A failed observation becomes a global stop only when it is required for the
    specific requested operation AND no alternate route exists. Optional or
    bypassable failures are repair work, not project authority.
    """
    items = tuple(observations)
    failed = tuple(item for item in items if not item.healthy)
    if not failed:
        return CheckpointDecision(
            execution_state=ExecutionState.ACTIVE,
            failed_dependencies=(),
            repair_actions=(),
            global_veto=False,
        )

    hard = tuple(
        item
        for item in failed
        if item.required_for_operation and not item.alternate_route_available
    )
    repairs = tuple(
        f"{item.name}:{item.repair_action}"
        for item in failed
    )

    if hard:
        names = ", ".join(item.name for item in hard)
        return CheckpointDecision(
            execution_state=ExecutionState.BLOCKED,
            failed_dependencies=tuple(item.name for item in failed),
            repair_actions=repairs,
            global_veto=False,
            exact_blocker=(
                "specific operation has no valid route because required "
                f"dependency is unavailable: {names}"
            ),
        )

    return CheckpointDecision(
        execution_state=ExecutionState.DEGRADED,
        failed_dependencies=tuple(item.name for item in failed),
        repair_actions=repairs,
        global_veto=False,
    )
