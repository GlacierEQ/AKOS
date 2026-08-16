from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Mapping

from .innovation import (
    FrontierCandidate,
    InnovationAction,
    InnovationDecision,
    MaximumCoherentAdvanceEngine,
    RankedInnovation,
)


@dataclass(frozen=True)
class ExperimentDirective:
    """Isolated evidence-producing motion for a frontier candidate."""

    candidate_id: str
    score: float
    potential_power: float
    blockers: tuple[str, ...]
    mode: str
    objectives: tuple[str, ...]
    production_mutation_allowed: bool = False

    def as_dict(self) -> Mapping[str, object]:
        return {
            "candidate_id": self.candidate_id,
            "score": self.score,
            "potential_power": self.potential_power,
            "blockers": list(self.blockers),
            "mode": self.mode,
            "objectives": list(self.objectives),
            "production_mutation_allowed": self.production_mutation_allowed,
        }


@dataclass(frozen=True)
class APEXDecision:
    """Primary frontier decision plus challenger experiments kept in motion."""

    decision: InnovationDecision
    experiments: tuple[ExperimentDirective, ...]

    @property
    def experiment(self) -> ExperimentDirective | None:
        """Compatibility view for callers that previously expected one experiment."""

        return self.experiments[0] if self.experiments else None

    def as_dict(self) -> Mapping[str, object]:
        return {
            "schema": "glaciereq.akos.apex-frontier-motion.v1",
            "decision": self.decision.as_dict(),
            "experiments": [item.as_dict() for item in self.experiments],
        }


class APEXAdvanceEngine:
    """Keep positive frontier potential moving instead of collapsing it to HOLD.

    ``MaximumCoherentAdvanceEngine`` remains useful as the direct-shipping
    decision surface. This adapter changes what happens around that decision:

    * a candidate that is safe and strongest may still ship directly;
    * other positive-potential candidates remain alive as isolated challengers;
    * blockers become experiment objectives, not terminal semantics;
    * large upside is not discarded merely because risk penalties make the
      current shipping score negative;
    * production mutation authority is never implied by experiment permission.

    This deliberately maintains a small frontier portfolio rather than turning
    a scalar ranking into a declaration that every non-winner is worthless.
    """

    def __init__(
        self,
        base: MaximumCoherentAdvanceEngine | None = None,
        *,
        experiment_limit: int = 3,
    ) -> None:
        if experiment_limit <= 0:
            raise ValueError("experiment_limit must be positive")
        self.base = base or MaximumCoherentAdvanceEngine()
        self.experiment_limit = experiment_limit

    def decide(self, candidates: Iterable[FrontierCandidate]) -> APEXDecision:
        items = tuple(candidates)
        candidate_ids = [item.candidate_id for item in items]
        if len(candidate_ids) != len(set(candidate_ids)):
            raise ValueError("frontier candidate IDs must be unique")

        base_decision = self.base.decide(items)
        direct_id = (
            base_decision.selected.candidate.candidate_id
            if base_decision.action is InnovationAction.IMPLEMENT
            and base_decision.selected is not None
            else None
        )

        experiment_ranked = [
            ranked
            for ranked in base_decision.ranked
            if ranked.candidate.candidate_id != direct_id
            and self._potential_power(ranked) > 0.0
        ]
        experiments = tuple(
            self._directive(ranked)
            for ranked in experiment_ranked[: self.experiment_limit]
        )

        if base_decision.action is InnovationAction.HOLD and experiments:
            selected_id = experiments[0].candidate_id
            selected = next(
                ranked
                for ranked in base_decision.ranked
                if ranked.candidate.candidate_id == selected_id
            )
            promoted = InnovationDecision(
                action=InnovationAction.EXPERIMENT,
                selected=selected,
                ranked=base_decision.ranked,
                reason=(
                    "APEX frontier motion: positive potential remains, so shipping "
                    "blockers or score thresholds become isolated experiments"
                ),
            )
            return APEXDecision(promoted, experiments)

        return APEXDecision(base_decision, experiments)

    def _potential_power(self, ranked: RankedInnovation) -> float:
        weighted_gain = sum(
            ranked.candidate.gain.as_dict()[name] * weight
            for name, weight in self.base.policy.gain_weights.items()
        )
        return round(max(weighted_gain, ranked.score), 6)

    def _directive(self, ranked: RankedInnovation) -> ExperimentDirective:
        blockers = ranked.blockers
        objectives = [
            "benchmark against the strongest current implementation",
            "preserve every non-dominated prior capability",
            "measure capability, performance, reliability, reach, and composability deltas",
            "test composition before replacement",
        ]
        if "insufficient_evidence_confidence" in blockers:
            objectives.append("acquire primary-source or runtime evidence")
        if "insufficient_boundary_fit" in blockers:
            objectives.append("prototype alternate adapters and boundary placements")
        if "regression_risk_above_limit" in blockers:
            objectives.append(
                "run fault-injected shadow comparison with zero production authority"
            )
        if "experimental_path_not_reversible_enough" in blockers:
            objectives.append(
                "construct a disposable simulator, fork, emulator, or isolated harness"
            )
        if not blockers:
            objectives.append(
                "probe for non-dominated strengths that the scalar primary ranking hides"
            )

        return ExperimentDirective(
            candidate_id=ranked.candidate.candidate_id,
            score=ranked.score,
            potential_power=self._potential_power(ranked),
            blockers=blockers,
            mode="isolated_frontier_challenger",
            objectives=tuple(objectives),
            production_mutation_allowed=False,
        )
