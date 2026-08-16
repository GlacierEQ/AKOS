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
        if sum(self.capability_weights.values()) <= 0:
            raise ValueError("objective requires positive capability power")
        for value in (self.synergy_weight, self.unlock_weight):
            if value < 0:
                raise ValueError("composition weights must be non-negative")


@dataclass(frozen=True)
class CompositionCandidate:
    node_ids: tuple[str, ...]
    score: float
    objective_coverage: float
    objective_capabilities: tuple[str, ...]
    strength_vector: tuple[tuple[str, float], ...]
    boundary_match: bool
    synergy: float
    unlocked_capabilities: tuple[str, ...]
    capability_union: tuple[str, ...]
    source_refs: tuple[str, ...]


class PossibilityGraph:
    """Search the estate for latent compound capability, not one 'correct' node.

    Structure has no intrinsic score. Emergent edge capabilities count as real
    candidate capability, bounded node selection includes relational potential,
    and search never truncates candidates before a caller can compute the true
    Pareto frontier of the bounded search space.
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
        node_limit: int = 16,
    ) -> tuple[CompositionCandidate, ...]:
        """Return every ranked composition in the bounded node search space."""
        objective.validate()
        if max_size <= 0:
            raise ValueError("max_size must be positive")
        if node_limit <= 0:
            raise ValueError("node_limit must be positive")

        ranked_nodes = self._select_nodes(objective, node_limit=node_limit)
        candidates: list[CompositionCandidate] = []
        upper = min(max_size, len(ranked_nodes))
        for size in range(1, upper + 1):
            for group in combinations(ranked_nodes, size):
                candidates.append(self._composition(group, objective))

        candidates.sort(key=self._candidate_sort_key)
        return tuple(candidates)

    def pareto_frontier(
        self,
        candidates: Iterable[CompositionCandidate],
    ) -> tuple[CompositionCandidate, ...]:
        items = tuple(candidates)
        frontier: list[CompositionCandidate] = []
        for candidate in items:
            if not any(
                self._dominates(other, candidate)
                for other in items
                if other is not candidate
            ):
                frontier.append(candidate)
        frontier.sort(key=self._candidate_sort_key)
        return tuple(frontier)

    def _select_nodes(
        self,
        objective: PossibilityObjective,
        *,
        node_limit: int,
    ) -> tuple[CapabilityNode, ...]:
        active = tuple(node for node in self._nodes.values() if node.active)
        if len(active) <= node_limit:
            return tuple(
                sorted(
                    active,
                    key=lambda node: (
                        -self._node_potential(node, objective),
                        node.node_id,
                    ),
                )
            )
        return tuple(
            sorted(
                active,
                key=lambda node: (
                    -self._node_potential(node, objective),
                    -self._node_score(node, objective),
                    node.node_id,
                ),
            )[:node_limit]
        )

    def _node_potential(
        self,
        node: CapabilityNode,
        objective: PossibilityObjective,
    ) -> float:
        relational = max(
            (
                self._edge_potential(edge, objective)
                for edge in self._edges.values()
                if edge.source == node.node_id or edge.target == node.node_id
            ),
            default=0.0,
        )
        return self._node_score(node, objective) + relational

    @staticmethod
    def _edge_potential(
        edge: PossibilityEdge,
        objective: PossibilityObjective,
    ) -> float:
        target_unlock_power = sum(
            objective.capability_weights.get(capability, 0.0)
            for capability in edge.unlocked_capabilities
        )
        return (
            objective.synergy_weight * max(0.0, edge.synergy)
            + target_unlock_power
            + objective.unlock_weight * len(edge.unlocked_capabilities)
        )

    def _composition(
        self,
        nodes: tuple[CapabilityNode, ...],
        objective: PossibilityObjective,
    ) -> CompositionCandidate:
        ids = {node.node_id for node in nodes}
        synergy = 0.0
        unlocked: set[str] = set()
        for edge in self._edges.values():
            if edge.source in ids and edge.target in ids:
                synergy += edge.synergy
                unlocked.update(edge.unlocked_capabilities)

        base_capabilities = frozenset().union(
            *(node.capabilities for node in nodes)
        )
        capability_union = base_capabilities | frozenset(unlocked)
        objective_capabilities = tuple(
            sorted(set(objective.capability_weights) & capability_union)
        )
        objective_total = sum(objective.capability_weights.values())
        covered_power = sum(
            objective.capability_weights[capability]
            for capability in objective_capabilities
        )
        objective_coverage = covered_power / objective_total

        strengths = {
            name: max(node.strengths.get(name, 0.0) for node in nodes)
            for name in objective.strength_weights
        }
        strength_power = sum(
            objective.strength_weights[name] * value
            for name, value in strengths.items()
        )
        boundary_match = bool(
            objective.boundary
            and any(objective.boundary in node.boundaries for node in nodes)
        )
        boundary_power = 0.15 if boundary_match else 0.0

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
            objective_capabilities=objective_capabilities,
            strength_vector=tuple(sorted(strengths.items())),
            boundary_match=boundary_match,
            synergy=round(synergy, 6),
            unlocked_capabilities=tuple(sorted(unlocked)),
            capability_union=tuple(sorted(capability_union)),
            source_refs=tuple(
                sorted({node.source_ref for node in nodes if node.source_ref})
            ),
        )

    @staticmethod
    def _dominates(
        other: CompositionCandidate,
        candidate: CompositionCandidate,
    ) -> bool:
        other_caps = set(other.objective_capabilities)
        candidate_caps = set(candidate.objective_capabilities)
        other_unlocks = set(other.unlocked_capabilities)
        candidate_unlocks = set(candidate.unlocked_capabilities)
        other_strengths = dict(other.strength_vector)
        candidate_strengths = dict(candidate.strength_vector)

        strengths_no_worse = all(
            other_strengths.get(name, 0.0) >= value
            for name, value in candidate_strengths.items()
        )
        no_worse = (
            other_caps.issuperset(candidate_caps)
            and other_unlocks.issuperset(candidate_unlocks)
            and strengths_no_worse
            and other.synergy >= candidate.synergy
            and (other.boundary_match or not candidate.boundary_match)
        )
        if not no_worse:
            return False

        strictly_better = (
            other_caps > candidate_caps
            or other_unlocks > candidate_unlocks
            or any(
                other_strengths.get(name, 0.0) > value
                for name, value in candidate_strengths.items()
            )
            or other.synergy > candidate.synergy
            or (other.boundary_match and not candidate.boundary_match)
        )
        same_power_less_structure = (
            other_caps == candidate_caps
            and other_unlocks == candidate_unlocks
            and other.strength_vector == candidate.strength_vector
            and other.synergy == candidate.synergy
            and other.boundary_match == candidate.boundary_match
            and len(other.node_ids) < len(candidate.node_ids)
        )
        return strictly_better or same_power_less_structure

    @staticmethod
    def _candidate_sort_key(
        item: CompositionCandidate,
    ) -> tuple[float, float, int, tuple[str, ...]]:
        return (
            -item.score,
            -item.objective_coverage,
            len(item.node_ids),
            item.node_ids,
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
