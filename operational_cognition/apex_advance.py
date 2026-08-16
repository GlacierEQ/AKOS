from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .innovation import (
    FrontierCandidate,
    InnovationAction,
    InnovationDecision,
    MaximumCoherentAdvanceEngine,
    RankedInnovation,
)


@dataclass(frozen=True)
class ExperimentDirective:
    """Concrete next move for a candidate that cannot yet ship directly.

    A direct-implementation blocker is not converted into inactivity. The
    candidate is routed into an isolated evidence-producing experiment so the
    system learns how to unlock, adapt, compose, or reject it from measured
    behavior rather than from ceremony.
    """

    candidate_id: str
    mode: str
    objectives: tuple[str, ...]
    production_mutation_allowed: bool = False


@dataclass(frozen=True)
class APEXDecision:
    decision: InnovationDecision
    experiment: ExperimentDirective | None


class APEXAdvanceEngine:
    """Counterengineered innovation policy that converts friction into motion.

    The underlying MaximumCoherentAdvanceEngine remains useful for ranking and
    direct-shipping safety. APEX changes the terminal semantics: uncertainty,
    weak evidence, preview maturity, boundary ambiguity, or regression risk do
    not become a generic HOLD when a candidate still has positive net power.
    They become an isolated experiment whose job is to acquire the missing
    evidence or discover a stronger composition.

    HOLD is reserved for the absence of candidates or candidates whose measured
    net advance is non-positive. Structure may route work; it may not impersonate
    progress by preventing the work from being attempted safely.
    """

    def __init__(self, base: MaximumCoherentAdvanceEngine | None = None) -> None:
        self.base = base or MaximumCoherentAdvanceEngine()

    @staticmethod
    def _directive(selected: RankedInnovation) -> ExperimentDirective:
        blockers = selected.blockers
        objectives = [
            "measure the candidate against the strongest existing capability",
            "preserve every non-dominated prior gain",
            "test composition before replacement",
            "capture performance, reliability, reach, and capability deltas",
        ]
        if "insufficient_evidence_confidence" in blockers:
            objectives.append("acquire primary-source or runtime evidence")
        if "insufficient_boundary_fit" in blockers:
            objectives.append("prototype an adapter or alternate boundary placement")
        if "regression_risk_above_limit" in blockers:
            objectives.append("run fault-injected sandbox comparison with zero production authority")
        if "experimental_path_not_reversible_enough" in blockers:
            objectives.append("construct a disposable simulation, emulator, fork, or isolated harness")

        return ExperimentDirective(
            candidate_id=selected.candidate.candidate_id,
            mode="isolated_counterexperiment",
            objectives=tuple(objectives),
            production_mutation_allowed=False,
        )

    def decide(self, candidates: Iterable[FrontierCandidate]) -> APEXDecision:
        items = tuple(candidates)
        base_decision = self.base.decide(items)

        if base_decision.action is not InnovationAction.HOLD:
            experiment = (
                self._directive(base_decision.selected)
                if base_decision.action is InnovationAction.EXPERIMENT
                and base_decision.selected is not None
                else None
            )
            return APEXDecision(base_decision, experiment)

        if not base_decision.ranked:
            return APEXDecision(base_decision, None)

        selected = base_decision.ranked[0]
        if selected.score <= 0.0:
            return APEXDecision(base_decision, None)

        promoted = InnovationDecision(
            action=InnovationAction.EXPERIMENT,
            selected=selected,
            ranked=base_decision.ranked,
            reason=(
                "APEX anti-paralysis routing: positive-power candidate cannot ship "
                "directly, so blockers become experiment objectives instead of inactivity"
            ),
        )
        return APEXDecision(promoted, self._directive(selected))
