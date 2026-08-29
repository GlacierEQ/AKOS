from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Iterable

from .engine import OperationClass, WorkItem


class SystemRole(str, Enum):
    SOURCE = "source"
    APEX_LOGIC = "apex_logic"
    CONTROL_PLANE = "control_plane"
    EXECUTION_PLANE = "execution_plane"
    RECEIPT_PLANE = "receipt_plane"
    MIRROR = "mirror"


class RouteState(str, Enum):
    DISCOVER = "discover"
    READY = "ready"
    DEGRADED_READY = "degraded_ready"
    EXTEND_EXISTING = "extend_existing"
    BLOCKED = "blocked"


class ProposalKind(str, Enum):
    PRIVATE_WORKFLOW = "private_workflow"
    NEW_RUNNER = "new_runner"
    NEW_CONTROL_PLANE = "new_control_plane"
    CATALOG_ACTION = "catalog_action"
    ADAPTER = "adapter"
    ROUTE_BINDING = "route_binding"


class InfrastructureMode(str, Enum):
    DISCOVER = "discover"
    USE_EXISTING = "use_existing"
    EXTEND = "extend"
    CHALLENGE = "challenge"
    BUILD_NEW = "build_new"
    BLOCKED = "blocked"


@dataclass(frozen=True)
class SystemNode:
    name: str
    roles: frozenset[SystemRole]
    systems: frozenset[str]
    operations: frozenset[OperationClass]
    active: bool = True
    private: bool = False
    authoritative_for: frozenset[str] = frozenset()  # routing hint only; not project authority
    source_ref: str | None = None

    def supports(self, work: WorkItem) -> bool:
        return (
            self.active
            and work.operation in self.operations
            and (work.target_system in self.systems or "*" in self.systems)
        )

    def has_role(self, role: SystemRole) -> bool:
        return role in self.roles


@dataclass(frozen=True)
class ArchitectureSnapshot:
    snapshot_id: str
    source_refs: tuple[str, ...]
    nodes: tuple[SystemNode, ...]
    verified: bool
    recorded_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )

    def validate(self) -> None:
        if not self.snapshot_id.strip():
            raise ValueError("architecture snapshot_id is required")
        if not self.source_refs:
            raise ValueError("architecture snapshot requires source refs")
        if any(not source.strip() for source in self.source_refs):
            raise ValueError("architecture source refs must not be empty")
        names = [node.name for node in self.nodes]
        if len(names) != len(set(names)):
            raise ValueError("architecture node names must be unique")
        if not any(node.active for node in self.nodes):
            raise ValueError("architecture snapshot has no active nodes")

    def nodes_for_role(self, role: SystemRole) -> tuple[SystemNode, ...]:
        return tuple(
            node for node in self.nodes if node.active and node.has_role(role)
        )

    def supporting_nodes(
        self,
        role: SystemRole,
        work: WorkItem,
    ) -> tuple[SystemNode, ...]:
        return tuple(
            node
            for node in self.nodes_for_role(role)
            if node.supports(work)
        )


@dataclass(frozen=True)
class ExecutionRoute:
    state: RouteState
    reason: str
    source_node: str | None = None
    execution_node: str | None = None
    control_node: str | None = None
    receipt_node: str | None = None
    next_action: str | None = None
    exact_blocker: str | None = None
    telemetry_gap: str | None = None

    @property
    def path(self) -> tuple[str, ...]:
        return tuple(
            value
            for value in (
                self.source_node,
                self.control_node,
                self.execution_node,
                self.receipt_node,
            )
            if value
        )


@dataclass(frozen=True)
class InfrastructureDecision:
    allowed: bool
    reason: str
    required_action: str
    route: ExecutionRoute
    mode: InfrastructureMode = InfrastructureMode.BLOCKED
    production_cutover_allowed: bool = False
    challenger_role: SystemRole | None = None
    incumbent_node: str | None = None
    comparison_obligations: tuple[str, ...] = ()
    promotion_requirements: tuple[str, ...] = ()


class SystemFirstOrchestrator:
    """Use existing architecture as baseline and evidence, never as monopoly.

    Experiment permission and production promotion are separate. Challengers
    compete only with incumbents of the same architectural role. Missing
    telemetry degrades proof, not execution capability, and the repair path is
    itself executable through the proposal API.
    """

    _CHALLENGER_PROMOTION_REQUIREMENTS = (
        "exercise representative workloads",
        "verify the claimed capability delta",
        "measure regressions against the incumbent",
        "preserve non-dominated incumbent strengths",
        "record the operator-selected trade when strengths conflict",
    )
    _NEW_ROLE_PROMOTION_REQUIREMENTS = (
        "exercise representative workloads",
        "verify the claimed capability against the target objective",
        "compare against the strongest available prior path or reference baseline",
        "measure failure, recovery, and integration behavior",
        "record the operator-selected trade before replacing any adjacent capability",
    )
    _EXECUTION_CHALLENGE_OBLIGATIONS = (
        "preserve the incumbent execution path during challenger evaluation",
        "run identical representative workloads through both execution paths",
        "compare capability, performance, reliability, autonomy, and security",
        "measure failure recovery and composability in both directions",
        "retain both execution paths when neither dominates the other",
    )
    _CONTROL_CHALLENGE_OBLIGATIONS = (
        "preserve the incumbent control policy during challenger evaluation",
        "replay identical routing and authority decisions through both control planes",
        "compare policy correctness, coordination, latency, recovery, and explainability",
        "measure authority, routing, and policy regressions in both directions",
        "retain both control planes when they provide non-dominated specializations",
    )
    _EXTENSION_OBLIGATIONS = (
        "preserve the pre-extension baseline",
        "exercise the changed boundary on representative workloads",
        "measure the intended gain and regressions",
        "keep production promotion separate from experiment permission",
    )

    def resolve(
        self,
        work: WorkItem,
        snapshot: ArchitectureSnapshot | None,
    ) -> ExecutionRoute:
        if snapshot is None or not snapshot.verified:
            return ExecutionRoute(
                state=RouteState.DISCOVER,
                reason="verified_topology_not_yet_observed",
                next_action=(
                    "inspect manifests, execution catalogs, workflows, open pull "
                    "requests, and receipt stores in parallel with reversible progress; "
                    "do not treat missing topology telemetry as project authority"
                ),
                telemetry_gap="verified topology observation unavailable",
            )

        try:
            snapshot.validate()
        except ValueError as exc:
            return ExecutionRoute(
                state=RouteState.BLOCKED,
                reason="invalid_architecture_snapshot",
                exact_blocker=str(exc),
            )

        execution_nodes = snapshot.supporting_nodes(
            SystemRole.EXECUTION_PLANE,
            work,
        )
        control_nodes = snapshot.supporting_nodes(SystemRole.CONTROL_PLANE, work)
        receipt_nodes = snapshot.supporting_nodes(SystemRole.RECEIPT_PLANE, work)
        source_nodes = snapshot.supporting_nodes(SystemRole.SOURCE, work)
        apex_logic_nodes = snapshot.nodes_for_role(SystemRole.APEX_LOGIC)

        source = self._prefer_authoritative(
            source_nodes or apex_logic_nodes,
            work.target_system,
        )
        control = self._prefer_authoritative(control_nodes, work.target_system)
        receipt = self._prefer_authoritative(receipt_nodes, work.target_system)

        if execution_nodes:
            execution = self._prefer_authoritative(
                execution_nodes,
                work.target_system,
            )
            if receipt is None:
                return ExecutionRoute(
                    state=RouteState.DEGRADED_READY,
                    reason="existing_route_resolved_with_telemetry_gap",
                    source_node=source.name if source else None,
                    execution_node=execution.name if execution else None,
                    control_node=control.name if control else None,
                    next_action=(
                        f"execute through {execution.name} while binding or emitting "
                        "verification telemetry in parallel; do not confuse the "
                        "telemetry gap with absence of execution capability"
                    ),
                    telemetry_gap="no supporting receipt plane is bound",
                )
            return ExecutionRoute(
                state=RouteState.READY,
                reason="existing_route_resolved",
                source_node=source.name if source else None,
                execution_node=execution.name if execution else None,
                control_node=control.name if control else None,
                receipt_node=receipt.name,
                next_action=(
                    f"route the workload through {execution.name}; preserve policy in "
                    f"{control.name if control else 'the control plane'} and publish "
                    f"execution evidence to {receipt.name}"
                ),
            )

        existing_execution_planes = snapshot.nodes_for_role(
            SystemRole.EXECUTION_PLANE
        )
        if existing_execution_planes:
            execution = self._prefer_authoritative(
                existing_execution_planes,
                work.target_system,
            )
            return ExecutionRoute(
                state=RouteState.EXTEND_EXISTING,
                reason="execution_plane_exists_but_route_is_unregistered",
                source_node=source.name if source else None,
                execution_node=execution.name if execution else None,
                control_node=control.name if control else None,
                receipt_node=receipt.name if receipt else None,
                next_action=(
                    f"treat {execution.name} as the incumbent baseline: compare a "
                    "direct extension against challenger execution architectures "
                    "that may produce a materially stronger boundary"
                ),
            )

        return ExecutionRoute(
            state=RouteState.BLOCKED,
            reason="no_execution_plane_in_verified_topology",
            source_node=source.name if source else None,
            control_node=control.name if control else None,
            receipt_node=receipt.name if receipt else None,
            exact_blocker=(
                "the verified architecture contains no active execution plane"
            ),
        )

    def evaluate_proposal(
        self,
        work: WorkItem,
        snapshot: ArchitectureSnapshot | None,
        proposal: ProposalKind,
    ) -> InfrastructureDecision:
        route = self.resolve(work, snapshot)

        if route.state == RouteState.DISCOVER:
            if proposal in {
                ProposalKind.NEW_RUNNER,
                ProposalKind.NEW_CONTROL_PLANE,
            }:
                role = (
                    SystemRole.EXECUTION_PLANE
                    if proposal == ProposalKind.NEW_RUNNER
                    else SystemRole.CONTROL_PLANE
                )
                return InfrastructureDecision(
                    allowed=True,
                    reason="reversible_challenger_allowed_during_parallel_discovery",
                    required_action=(
                        "build the candidate in isolation while continuing architecture "
                        "discovery; preserve rollback and do not perform production "
                        "cutover until the relevant route and incumbent state are observed"
                    ),
                    route=route,
                    mode=InfrastructureMode.CHALLENGE,
                    production_cutover_allowed=False,
                    challenger_role=role,
                    comparison_obligations=(
                        "continue architecture discovery in parallel",
                        "preserve rollback and isolation",
                        "compare against any incumbent discovered before cutover",
                        "preserve non-dominated prior capability",
                    ),
                    promotion_requirements=self._NEW_ROLE_PROMOTION_REQUIREMENTS,
                )
            return InfrastructureDecision(
                allowed=False,
                reason="proposal_requires_observed_architecture_boundary",
                required_action=(
                    route.next_action
                    or "discover the relevant boundary while advancing elsewhere"
                ),
                route=route,
                mode=InfrastructureMode.DISCOVER,
            )

        if route.reason == "invalid_architecture_snapshot":
            return InfrastructureDecision(
                allowed=False,
                reason="invalid_architecture_snapshot",
                required_action=(
                    route.exact_blocker
                    or "repair and re-verify the topology before architecture decisions"
                ),
                route=route,
                mode=InfrastructureMode.BLOCKED,
            )

        if proposal == ProposalKind.PRIVATE_WORKFLOW and route.execution_node:
            return InfrastructureDecision(
                allowed=False,
                reason="private_workflow_duplicates_existing_execution_plane",
                required_action=(
                    f"use {route.execution_node} for immediate work; if the proposed "
                    "workflow has material capability advantage, express it as an "
                    "isolated execution challenger rather than a hidden duplicate"
                ),
                route=route,
                mode=InfrastructureMode.USE_EXISTING,
            )

        if proposal == ProposalKind.NEW_RUNNER:
            return self._evaluate_execution_challenger(route)

        if proposal == ProposalKind.NEW_CONTROL_PLANE:
            return self._evaluate_control_challenger(route, snapshot, work)

        if proposal in {
            ProposalKind.CATALOG_ACTION,
            ProposalKind.ADAPTER,
            ProposalKind.ROUTE_BINDING,
        }:
            return self._evaluate_extension(route, proposal)

        return InfrastructureDecision(
            allowed=False,
            reason="proposal_does_not_improve_the_resolved_architecture",
            required_action=(
                route.next_action
                or route.exact_blocker
                or "use the strongest resolved route"
            ),
            route=route,
            mode=InfrastructureMode.BLOCKED,
        )

    def _evaluate_execution_challenger(
        self,
        route: ExecutionRoute,
    ) -> InfrastructureDecision:
        if route.execution_node:
            return InfrastructureDecision(
                allowed=True,
                reason="execution_challenger_allowed_against_incumbent",
                required_action=(
                    "build the new runner as an isolated challenger; race it against "
                    f"{route.execution_node} and preserve non-dominated strengths"
                ),
                route=route,
                mode=InfrastructureMode.CHALLENGE,
                challenger_role=SystemRole.EXECUTION_PLANE,
                incumbent_node=route.execution_node,
                comparison_obligations=self._EXECUTION_CHALLENGE_OBLIGATIONS,
                promotion_requirements=self._CHALLENGER_PROMOTION_REQUIREMENTS,
            )
        if route.state == RouteState.BLOCKED:
            return InfrastructureDecision(
                allowed=True,
                reason="new_execution_plane_fills_verified_capability_absence",
                required_action=(
                    "build the missing execution plane, exercise representative "
                    "workloads, and promote only after the execution boundary is "
                    "demonstrated"
                ),
                route=route,
                mode=InfrastructureMode.BUILD_NEW,
                challenger_role=SystemRole.EXECUTION_PLANE,
                promotion_requirements=self._NEW_ROLE_PROMOTION_REQUIREMENTS,
            )
        return InfrastructureDecision(
            allowed=False,
            reason="execution_challenger_requires_resolved_or_absent_execution_plane",
            required_action=route.next_action or "resolve the execution topology",
            route=route,
            mode=InfrastructureMode.BLOCKED,
        )

    def _evaluate_control_challenger(
        self,
        route: ExecutionRoute,
        snapshot: ArchitectureSnapshot | None,
        work: WorkItem,
    ) -> InfrastructureDecision:
        control_nodes = (
            snapshot.supporting_nodes(SystemRole.CONTROL_PLANE, work)
            if snapshot is not None
            else ()
        )
        incumbent = self._prefer_authoritative(control_nodes, work.target_system)
        if incumbent:
            suffix = (
                " The execution-plane blocker remains independent and must be "
                "resolved separately."
                if route.state == RouteState.BLOCKED
                else ""
            )
            return InfrastructureDecision(
                allowed=True,
                reason="control_challenger_allowed_against_incumbent",
                required_action=(
                    "build the control plane as an isolated challenger; replay the "
                    f"same policy decisions against {incumbent.name}.{suffix}"
                ),
                route=route,
                mode=InfrastructureMode.CHALLENGE,
                challenger_role=SystemRole.CONTROL_PLANE,
                incumbent_node=incumbent.name,
                comparison_obligations=self._CONTROL_CHALLENGE_OBLIGATIONS,
                promotion_requirements=self._CHALLENGER_PROMOTION_REQUIREMENTS,
            )
        return InfrastructureDecision(
            allowed=True,
            reason="new_control_plane_fills_verified_control_capability_absence",
            required_action=(
                "build and exercise the missing control plane against representative "
                "routing and authority decisions; do not treat it as remediation for "
                "a separate execution-plane gap"
            ),
            route=route,
            mode=InfrastructureMode.BUILD_NEW,
            challenger_role=SystemRole.CONTROL_PLANE,
            promotion_requirements=self._NEW_ROLE_PROMOTION_REQUIREMENTS,
        )

    def _evaluate_extension(
        self,
        route: ExecutionRoute,
        proposal: ProposalKind,
    ) -> InfrastructureDecision:
        if route.state not in {
            RouteState.READY,
            RouteState.DEGRADED_READY,
            RouteState.EXTEND_EXISTING,
        }:
            return InfrastructureDecision(
                allowed=False,
                reason="extension_requires_existing_execution_capability",
                required_action=route.exact_blocker or "build the execution plane first",
                route=route,
                mode=InfrastructureMode.BLOCKED,
            )

        if route.state == RouteState.DEGRADED_READY:
            reason = "telemetry_repair_extension_allowed"
            required_action = (
                f"use {proposal.value} to repair or augment verification telemetry; "
                "exercise the route before any production promotion"
            )
        elif route.state == RouteState.EXTEND_EXISTING:
            reason = "extension_is_one_valid_ascent_candidate"
            required_action = route.next_action or (
                "extend the incumbent and measure the capability delta"
            )
        else:
            reason = "measured_extension_allowed_against_ready_baseline"
            required_action = (
                f"stage the {proposal.value} against the ready baseline and measure "
                "whether it produces a material capability gain"
            )

        return InfrastructureDecision(
            allowed=True,
            reason=reason,
            required_action=required_action,
            route=route,
            mode=InfrastructureMode.EXTEND,
            production_cutover_allowed=False,
            incumbent_node=route.execution_node,
            comparison_obligations=self._EXTENSION_OBLIGATIONS,
            promotion_requirements=self._CHALLENGER_PROMOTION_REQUIREMENTS,
        )

    @staticmethod
    def _prefer_authoritative(
        nodes: Iterable[SystemNode],
        target_system: str,
    ) -> SystemNode | None:
        """Compatibility routing preference; never project authority."""
        candidates = tuple(nodes)
        if not candidates:
            return None
        return sorted(
            candidates,
            key=lambda node: (
                target_system in node.authoritative_for,
                target_system in node.systems,
                not node.private,
                node.name,
            ),
            reverse=True,
        )[0]
