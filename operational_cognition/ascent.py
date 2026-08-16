from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Mapping

from .ceiling import (
    AscentTarget,
    CeilingEngine,
    CeilingObservation,
    CeilingPlan,
    PowerDimension,
)
from .possibility_graph import (
    CompositionCandidate,
    PossibilityGraph,
    PossibilityObjective,
)


@dataclass(frozen=True)
class AscentExperiment:
    target: PowerDimension
    target_priority: float
    composition: CompositionCandidate
    exploration_priority: float
    obligations: tuple[str, ...]

    def as_dict(self) -> Mapping[str, object]:
        return {
            "target": self.target.value,
            "target_priority": self.target_priority,
            "exploration_priority": self.exploration_priority,
            "composition": {
                "node_ids": list(self.composition.node_ids),
                "score": self.composition.score,
                "objective_coverage": self.composition.objective_coverage,
                "objective_capabilities": list(
                    self.composition.objective_capabilities
                ),
                "strength_vector": dict(self.composition.strength_vector),
                "boundary_match": self.composition.boundary_match,
                "synergy": self.composition.synergy,
                "unlocked_capabilities": list(
                    self.composition.unlocked_capabilities
                ),
                "capability_union": list(self.composition.capability_union),
                "source_refs": list(self.composition.source_refs),
            },
            "obligations": list(self.obligations),
        }


@dataclass(frozen=True)
class UnresolvedAscentTarget:
    dimension: PowerDimension
    reason: str
    next_action: str


@dataclass(frozen=True)
class AscentPortfolio:
    ceiling: CeilingPlan
    experiments: tuple[AscentExperiment, ...]
    unresolved_targets: tuple[UnresolvedAscentTarget, ...]

    @property
    def active(self) -> bool:
        return bool(self.experiments or self.unresolved_targets)

    @property
    def dimensions_in_motion(self) -> tuple[PowerDimension, ...]:
        return tuple(dict.fromkeys(item.target for item in self.experiments))

    def as_dict(self) -> Mapping[str, object]:
        return {
            "schema": "glaciereq.akos.apex-ascent-portfolio.v1",
            "ceiling": self.ceiling.as_dict(),
            "dimensions_in_motion": [
                item.value for item in self.dimensions_in_motion
            ],
            "experiments": [item.as_dict() for item in self.experiments],
            "unresolved_targets": [
                {
                    "dimension": item.dimension.value,
                    "reason": item.reason,
                    "next_action": item.next_action,
                }
                for item in self.unresolved_targets
            ],
        }


@dataclass(frozen=True)
class AscentPolicy:
    candidates_per_target: int = 3
    max_composition_size: int = 4
    search_node_limit: int = 20
    baseline_obligation: str = (
        "benchmark the candidate against the strongest current implementation"
    )
    composition_obligation: str = (
        "measure emergent gain against each component in isolation"
    )
    preservation_obligation: str = (
        "preserve every non-dominated prior capability during the experiment"
    )

    def validate(self) -> None:
        for name in (
            "candidates_per_target",
            "max_composition_size",
            "search_node_limit",
        ):
            if getattr(self, name) <= 0:
                raise ValueError(f"{name} must be positive")
        for name in (
            "baseline_obligation",
            "composition_obligation",
            "preservation_obligation",
        ):
            if not getattr(self, name).strip():
                raise ValueError(f"{name} must not be empty")


class ApexAscentEngine:
    """Convert measured unrealized power into a diversified experiment portfolio.

    The engine attacks multiple ceiling gaps, computes the true Pareto frontier
    of each bounded possibility search, and samples that frontier for distinct
    capability/unlock vectors rather than collapsing immediately to one winner.
    """

    def __init__(
        self,
        *,
        ceiling_engine: CeilingEngine | None = None,
        policy: AscentPolicy | None = None,
    ) -> None:
        self.ceiling_engine = ceiling_engine or CeilingEngine()
        self.policy = policy or AscentPolicy()
        self.policy.validate()

    def plan(
        self,
        observations: Iterable[CeilingObservation],
        graph: PossibilityGraph,
        objectives: Mapping[PowerDimension, PossibilityObjective],
    ) -> AscentPortfolio:
        ceiling = self.ceiling_engine.plan(observations)
        experiments: list[AscentExperiment] = []
        unresolved: list[UnresolvedAscentTarget] = []

        for target in ceiling.targets:
            objective = objectives.get(target.dimension)
            if objective is None:
                unresolved.append(
                    UnresolvedAscentTarget(
                        dimension=target.dimension,
                        reason="possibility_objective_missing",
                        next_action=(
                            "define the target capability/strength objective, then "
                            "search the estate and frontier for ascent candidates"
                        ),
                    )
                )
                continue

            candidates = graph.search_compositions(
                objective,
                max_size=self.policy.max_composition_size,
                node_limit=self.policy.search_node_limit,
            )
            frontier = tuple(
                candidate
                for candidate in graph.pareto_frontier(candidates)
                if candidate.objective_coverage > 0.0
            )
            if not frontier:
                unresolved.append(
                    UnresolvedAscentTarget(
                        dimension=target.dimension,
                        reason="no_estate_candidate_covers_target",
                        next_action=(
                            "search the external frontier, create challenger nodes, "
                            "and feed them back into the possibility graph"
                        ),
                    )
                )
                continue

            selected = self._diversify_frontier(frontier, objective)
            for candidate in selected:
                experiments.append(self._experiment(target, candidate))

        experiments.sort(
            key=lambda item: (
                -item.exploration_priority,
                item.target.value,
                len(item.composition.node_ids),
                item.composition.node_ids,
            )
        )
        return AscentPortfolio(
            ceiling=ceiling,
            experiments=tuple(experiments),
            unresolved_targets=tuple(unresolved),
        )

    def _diversify_frontier(
        self,
        frontier: tuple[CompositionCandidate, ...],
        objective: PossibilityObjective,
    ) -> tuple[CompositionCandidate, ...]:
        remaining = list(frontier)
        selected: list[CompositionCandidate] = []
        covered: set[str] = set()
        unlocked: set[str] = set()

        while remaining and len(selected) < self.policy.candidates_per_target:
            def diversity_key(
                candidate: CompositionCandidate,
            ) -> tuple[float, float, float, int, tuple[str, ...]]:
                new_capability_power = sum(
                    objective.capability_weights[capability]
                    for capability in candidate.objective_capabilities
                    if capability not in covered
                )
                new_unlocks = len(
                    set(candidate.unlocked_capabilities) - unlocked
                )
                novelty = (
                    new_capability_power
                    + objective.unlock_weight * new_unlocks
                )
                return (
                    novelty,
                    candidate.score,
                    candidate.objective_coverage,
                    -len(candidate.node_ids),
                    tuple(reversed(candidate.node_ids)),
                )

            winner = max(remaining, key=diversity_key)
            selected.append(winner)
            covered.update(winner.objective_capabilities)
            unlocked.update(winner.unlocked_capabilities)
            remaining.remove(winner)

        return tuple(selected)

    def _experiment(
        self,
        target: AscentTarget,
        candidate: CompositionCandidate,
    ) -> AscentExperiment:
        obligations = [
            self.policy.baseline_obligation,
            self.policy.preservation_obligation,
            *target.experiment_obligations,
        ]
        if len(candidate.node_ids) > 1:
            obligations.append(self.policy.composition_obligation)
        obligations = list(dict.fromkeys(obligations))

        exploration_priority = round(
            target.priority
            * (1.0 + candidate.objective_coverage)
            * (1.0 + max(0.0, candidate.synergy)),
            6,
        )
        return AscentExperiment(
            target=target.dimension,
            target_priority=target.priority,
            composition=candidate,
            exploration_priority=exploration_priority,
            obligations=tuple(obligations),
        )
