from operational_cognition.apex_advance import APEXAdvanceEngine
from operational_cognition.innovation import (
    FrontierCandidate,
    FrontierMaturity,
    GainVector,
    InnovationAction,
)


def candidate(
    candidate_id: str,
    *,
    confidence: float = 0.95,
    fit: float = 0.95,
    risk: float = 0.15,
    reversibility: float = 0.9,
    maturity: FrontierMaturity = FrontierMaturity.STABLE,
    capability: float = 0.9,
    performance: float = 0.4,
    composability: float = 0.8,
    reach: float = 0.7,
) -> FrontierCandidate:
    return FrontierCandidate(
        candidate_id=candidate_id,
        technology=candidate_id,
        target_boundary="frontier-runtime",
        primary_source="https://example.org/release",
        published_at="2026-08-15T00:00:00+00:00",
        summary="candidate",
        gain=GainVector(
            capability=capability,
            performance=performance,
            composability=composability,
            reach=reach,
        ),
        maturity=maturity,
        evidence_confidence=confidence,
        boundary_fit=fit,
        regression_risk=risk,
        reversibility=reversibility,
        novelty=0.8,
    )


def test_uncertainty_routes_to_experiment_instead_of_hold():
    result = APEXAdvanceEngine().decide(
        [candidate("uncertain", confidence=0.2, fit=0.3)]
    )

    assert result.decision.action is InnovationAction.EXPERIMENT
    assert result.experiment is not None
    assert result.experiment.production_mutation_allowed is False
    assert "insufficient_evidence_confidence" in result.experiment.blockers
    assert "acquire primary-source or runtime evidence" in result.experiment.objectives
    assert "prototype alternate adapters and boundary placements" in (
        result.experiment.objectives
    )


def test_irreversible_preview_routes_to_disposable_harness():
    result = APEXAdvanceEngine().decide(
        [
            candidate(
                "preview",
                maturity=FrontierMaturity.PREVIEW,
                reversibility=0.1,
            )
        ]
    )

    assert result.decision.action is InnovationAction.EXPERIMENT
    assert result.experiment is not None
    assert any("disposable" in objective for objective in result.experiment.objectives)


def test_negative_power_can_still_hold():
    result = APEXAdvanceEngine().decide(
        [
            candidate(
                "regression",
                capability=-1.0,
                performance=-1.0,
                composability=-1.0,
                reach=-1.0,
                fit=0.0,
                confidence=0.1,
                risk=1.0,
            )
        ]
    )

    assert result.decision.action is InnovationAction.HOLD
    assert result.experiments == ()


def test_direct_winner_does_not_kill_positive_challenger_search():
    engine = APEXAdvanceEngine(experiment_limit=2)
    winner = candidate(
        "winner",
        capability=1.0,
        performance=0.9,
        composability=0.9,
        reach=0.9,
        risk=0.05,
    )
    challenger = candidate(
        "challenger",
        capability=0.55,
        performance=0.45,
        composability=0.95,
        reach=0.8,
        risk=0.15,
    )

    result = engine.decide([winner, challenger])

    assert result.decision.action is InnovationAction.IMPLEMENT
    assert result.decision.selected is not None
    assert result.decision.selected.candidate.candidate_id == "winner"
    assert [item.candidate_id for item in result.experiments] == ["challenger"]
    assert "scalar primary ranking hides" in result.experiments[0].objectives[-1]


def test_large_upside_is_experimented_even_when_risk_penalty_makes_score_negative():
    risky = candidate(
        "high-upside-risky",
        capability=1.0,
        performance=1.0,
        composability=1.0,
        reach=1.0,
        confidence=0.2,
        fit=0.0,
        risk=1.0,
    )

    result = APEXAdvanceEngine().decide([risky])

    assert result.experiment is not None
    assert result.experiment.potential_power > 0.0
    assert result.experiment.production_mutation_allowed is False
    assert "regression_risk_above_limit" in result.experiment.blockers


def test_experiment_portfolio_is_bounded_and_deterministic():
    engine = APEXAdvanceEngine(experiment_limit=2)
    result = engine.decide(
        [
            candidate("a", confidence=0.2),
            candidate("b", confidence=0.2),
            candidate("c", confidence=0.2),
        ]
    )

    assert len(result.experiments) == 2
    scores = [item.score for item in result.experiments]
    assert scores == sorted(scores, reverse=True)
