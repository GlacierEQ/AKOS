from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from itertools import combinations
from typing import Iterable, Mapping


class CapabilityNodeKind(str, Enum):
    REPOSITORY = "repository"
    MECHANISM = "mechanism"
    MODEL = "model"
    CONNECTOR = "connector"
    RUNTIME = "runtime"
    EXPERIMENT = "experiment"
    DATA_SOURCE = "data_source"


class PossibilityRelation(str, Enum):
    COMPOSES_WITH = "composes_with"
    AMPLIFIES = "amplifies"
    ACCELERATES = "accelerates"
    SPECIALIZES = "specializes"
    SUPPLIES = "supplies"
    LEARNS_FROM = "learns_from"
    CAN_FEDERATE = "can_federate"
    UNLOCKS = "unlocks"
    OUTPERFORMS = "outperforms"
    TRANSPLANTS_TO = "transplants_to"


@dataclass(frozen=True)
class CapabilityNode:
    node_id: str
    kind: CapabilityNodeKind
    capabilities: frozenset[str]
    strengths: Mapping[str, float] = field(default_factory=dict)
    boundaries: frozenset[str] = frozenset()
    source_ref: str | None = None
    active: bool = True

    def validate(self) -> None:
        if not self.node_id.strip():
            raise ValueError("node_id is required")
        if not self.capabilities:
            raise ValueError("capability nodes require at least one capability")
        if any(not item.strip() for item in self.capabilities):
            raise ValueError("capabilities cannot contain empty values")
        for name, value in self.strengths.items():
            if not name.strip():
                raise ValueError("strength names cannot be empty")
            if not 0.0 <= value <= 1.0:
                raise ValueError("strength values must be between 0.0 and 1.0")


@dataclass(frozen=True)
class PossibilityEdge:
    source: str
    target: str
    relation: PossibilityRelation
    synergy: float = 0.0
    unlocked_capabilities: frozenset[str] = frozenset()

    def validate(self) -> None:
        if not self.source.strip() or not self.target.strip():
            raise ValueError("edge endpoints are required")
        if self.source == self.target:
            raise ValueError("self-edges are not supported")
        if not -1.0 <= self.synergy <= 1.0:
            raise ValueError("synergy must be between -1.0 and 1.0")
        if any(not item.strip() for item in self.unlocked_capabilities):
            raise ValueError("unlocked capabilities cannot contain empty values")


@dataclass(frozen=True)
class PossibilityObjective:
    capability_weights: Mapping[str, float]
    strength_weights: Mapping[str, float] = field(default_factory=dict)
    boundary: str | None = None
    synergy_weight: float = 0.55
    unlock_weight: float = 0.35

    def validate(self) -> None:
        if not self.capability_weights:
            raise ValueError("objective requires capability weights")
        dimensions = (*self.capability_weights.items(), *self.strength_weights.items())
        for name, value in dimensions:
            if not name.strip():
                raise ValueError("objective dimensions cannot be empty")
            if value < 0:
                raise ValueError("objective weights must be non-negative")
        for value in (self.synergy_weight, self.unlock_weight):
            if value < 0:
                raise ValueError("composition weights must be non-negative")


@dataclass(frozen=True)
class CompositionCandidate:
    node_ids: tuple[str, ...]
    score: float
    objective_coverage: float
    synergy: float
    unlocked_capabilities: tuple[str, ...]
    capability_union: tuple[str, ...]
    source_refs: tuple[str, ...]


class PossibilityGraph:
    """Search the estate for latent compound capability, not one 'correct' node.

    Structure has no intrinsic score. A larger composition beats a smaller one
    only when it adds objective coverage, stronger demonstrated capability,
    measured synergy, or newly unlocked capability.
    """

    def __init__(
        self,
        nodes: Iterable[CapabilityNode] = (),
        edges: Iterable[PossibilityEdge] = (),
    ) -> None:
        self._nodes: dict[str, CapabilityNode] = {}
        self._edges: dict[tuple[str, str, PossibilityRelation], PossibilityEdge] = {}
        for node in nodes:
            self.add_node(node)
        for edge in edges:
            self.add_edge(edge)

    @property
    def nodes(self) -> tuple[CapabilityNode, ...]:
        return tuple(self._nodes.values())

    @property
    def edges(self) -> tuple[PossibilityEdge, ...]:
        return tuple(self._edges.values())

    def add_node(self, node: CapabilityNode) -> None:
        node.validate()
        if node.node_id in self._nodes:
            raise ValueError(f"duplicate possibility node: {node.node_id}")
        self._nodes[node.node_id] = node

    def add_edge(self, edge: PossibilityEdge) -> None:
        edge.validate()
        if edge.source not in self._nodes or edge.target not in self._nodes:
            raise ValueError("edge endpoints must exist before the edge is added")
        key = (edge.source, edge.target, edge.relation)
        if key in self._edges:
            raise ValueError("duplicate possibility edge")
        self._edges[key] = edge

    def search_compositions(
        self,
        objective: PossibilityObjective,
        *,
        max_size: int = 4,
        candidate_limit: int = 12,
        node_limit: int = 16,
    ) -> tuple[CompositionCandidate, ...]:
        objective.validate()
        if max_size <= 0:
            raise ValueError("max_size must be positive")
        if candidate_limit <= 0 or node_limit <= 0:
            raise ValueError("candidate_limit and node_limit must be positive")

        active = [node for node in self._nodes.values() if node.active]
        ranked_nodes = sorted(
            active,
            key=lambda node: (-self._node_score(node, objective), node.node_id),
        )[:node_limit]

        candidates: list[CompositionCandidate] = []
        upper = min(max_size, len(ranked_nodes))
        for size in range(1, upper + 1):
            for group in combinations(ranked_nodes, size):
                candidates.append(self._composition(group, objective))

        candidates.sort(
            key=lambda item: (
                -item.score,
                -item.objective_coverage,
                len(item.node_ids),
                item.node_ids,
            )
        )
        return tuple(candidates[:candidate_limit])

    def pareto_frontier(
        self,
        candidates: Iterable[CompositionCandidate],
    ) -> tuple[CompositionCandidate, ...]:
        items = tuple(candidates)
        frontier: list[CompositionCandidate] = []
        for candidate in items:
            dominated = False
            for other in items:
                if other is candidate:
                    continue
                no_worse = (
                    other.objective_coverage >= candidate.objective_coverage
                    and other.synergy >= candidate.synergy
                    and len(other.unlocked_capabilities)
                    >= len(candidate.unlocked_capabilities)
                )
                strictly_better = (
                    other.objective_coverage > candidate.objective_coverage
                    or other.synergy > candidate.synergy
                    or len(other.unlocked_capabilities)
                    > len(candidate.unlocked_capabilities)
                )
                same_power_less_structure = (
                    other.objective_coverage == candidate.objective_coverage
                    and other.synergy == candidate.synergy
                    and len(other.unlocked_capabilities)
                    == len(candidate.unlocked_capabilities)
                    and other.score >= candidate.score
                    and len(other.node_ids) < len(candidate.node_ids)
                )
                if no_worse and (strictly_better or same_power_less_structure):
                    dominated = True
                    break
            if not dominated:
                frontier.append(candidate)
        frontier.sort(
            key=lambda item: (-item.score, len(item.node_ids), item.node_ids)
        )
        return tuple(frontier)

    def _composition(
        self,
        nodes: tuple[CapabilityNode, ...],
        objective: PossibilityObjective,
    ) -> CompositionCandidate:
        capability_union = frozenset().union(*(node.capabilities for node in nodes))
        objective_total = sum(objective.capability_weights.values()) or 1.0
        covered_power = sum(
            weight
            for capability, weight in objective.capability_weights.items()
            if capability in capability_union
        )
        objective_coverage = covered_power / objective_total

        strength_power = sum(
            weight * max(node.strengths.get(name, 0.0) for node in nodes)
            for name, weight in objective.strength_weights.items()
        )
        boundary_power = (
            0.15
            if objective.boundary
            and any(objective.boundary in node.boundaries for node in nodes)
            else 0.0
        )

        synergy = 0.0
        unlocked: set[str] = set()
        ids = {node.node_id for node in nodes}
        for edge in self._edges.values():
            if edge.source in ids and edge.target in ids:
                synergy += edge.synergy
                unlocked.update(edge.unlocked_capabilities)

        score = (
            covered_power
            + strength_power
            + boundary_power
            + objective.synergy_weight * synergy
            + objective.unlock_weight * len(unlocked)
        )
        return CompositionCandidate(
            node_ids=tuple(sorted(ids)),
            score=round(score, 6),
            objective_coverage=round(objective_coverage, 6),
            synergy=round(synergy, 6),
            unlocked_capabilities=tuple(sorted(unlocked)),
            capability_union=tuple(sorted(capability_union)),
            source_refs=tuple(
                sorted({node.source_ref for node in nodes if node.source_ref})
            ),
        )

    @staticmethod
    def _node_score(node: CapabilityNode, objective: PossibilityObjective) -> float:
        capability_score = sum(
            weight
            for capability, weight in objective.capability_weights.items()
            if capability in node.capabilities
        )
        strength_score = sum(
            weight * node.strengths.get(name, 0.0)
            for name, weight in objective.strength_weights.items()
        )
        boundary_bonus = (
            0.15
            if objective.boundary and objective.boundary in node.boundaries
            else 0.0
        )
        return capability_score + strength_score + boundary_bonus
