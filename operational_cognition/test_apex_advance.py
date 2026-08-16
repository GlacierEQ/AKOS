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
) -> FrontierCandidate:
    return FrontierCandidate(
        candidate_id=candidate_id,
        technology=candidate_id,
        target_boundary="frontier-runtime",
        primary_source="https://example.org/release",
        published_at="2026-08-15T00:00:00+00:00",
        summary="candidate",
        gain=GainVector(capability=capability, composability=0.8, reach=0.7),
        maturity=maturity,
        evidence_confidence=confidence,
        boundary_fit=fit,
        regression_risk=risk,
        reversibility=reversibility,
        novelty=0.8,
    )


def test_uncertainty_routes_to_experiment_instead_of_hold():
    engine = APEXAdvanceEngine()
    uncertain = candidate("uncertain", confidence=0.2, fit=0.3)

    result = engine.decide([uncertain])

    assert result.decision.action is InnovationAction.EXPERIMENT
    assert result.experiment is not None
    assert result.experiment.production_mutation_allowed is False
    assert "acquire primary-source or runtime evidence" in result.experiment.objectives
    assert "prototype an adapter or alternate boundary placement" in result.experiment.objectives


def test_irreversible_preview_routes_to_disposable_harness():
    engine = APEXAdvanceEngine()
    preview = candidate(
        "preview",
        maturity=FrontierMaturity.PREVIEW,
        reversibility=0.1,
    )

    result = engine.decide([preview])

    assert result.decision.action is InnovationAction.EXPERIMENT
    assert result.experiment is not None
    assert any("disposable" in objective for objective in result.experiment.objectives)


def test_negative_power_can_still_hold():
    engine = APEXAdvanceEngine()
    regression = candidate("regression", capability=-1.0, fit=0.0, confidence=0.1, risk=1.0)

    result = engine.decide([regression])

    assert result.decision.action is InnovationAction.HOLD
    assert result.experiment is None
