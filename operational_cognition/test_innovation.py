from datetime import datetime, timezone

from operational_cognition.innovation import (
    FrontierCandidate,
    FrontierMaturity,
    GainVector,
    InnovationAction,
    InnovationPolicy,
    MaximumCoherentAdvanceEngine,
    frontier_age_days,
)


def candidate(
    candidate_id: str,
    *,
    gain: GainVector,
    maturity: FrontierMaturity = FrontierMaturity.STABLE,
    confidence: float = 0.95,
    fit: float = 0.95,
    cost: float = 0.5,
    risk: float = 0.15,
    reversibility: float = 0.9,
    novelty: float = 0.7,
) -> FrontierCandidate:
    return FrontierCandidate(
        candidate_id=candidate_id,
        technology=candidate_id,
        target_boundary="frontier-runtime",
        primary_source="https://example.org/release",
        published_at="2026-08-15T00:00:00+00:00",
        summary="Evidence-backed technology candidate for the runtime boundary.",
        gain=gain,
        maturity=maturity,
        evidence_confidence=confidence,
        boundary_fit=fit,
        implementation_cost=cost,
        regression_risk=risk,
        reversibility=reversibility,
        novelty=novelty,
    )


def test_powerful_candidate_beats_cheaper_smaller_candidate():
    engine = MaximumCoherentAdvanceEngine()
    powerful = candidate(
        "powerful",
        gain=GainVector(
            capability=0.95,
            performance=0.85,
            reliability=0.75,
            security=0.80,
            composability=0.90,
            reach=0.85,
            developer_velocity=0.65,
            observability=0.70,
        ),
        cost=0.90,
    )
    cheap = candidate(
        "cheap",
        gain=GainVector(
            capability=0.25,
            performance=0.20,
            reliability=0.20,
            security=0.20,
            composability=0.15,
            reach=0.10,
            developer_velocity=0.35,
            observability=0.10,
        ),
        cost=0.05,
    )
    decision = engine.decide([cheap, powerful])
    assert decision.action is InnovationAction.IMPLEMENT
    assert decision.selected is not None
    assert decision.selected.candidate.candidate_id == "powerful"


def test_incoherent_high_gain_candidate_is_not_selected():
    engine = MaximumCoherentAdvanceEngine()
    unsafe = candidate(
        "unsafe",
        gain=GainVector(capability=1.0, performance=1.0, security=-0.8),
        risk=0.95,
    )
    safe = candidate(
        "safe",
        gain=GainVector(capability=0.65, reliability=0.7, security=0.8),
        risk=0.1,
    )
    decision = engine.decide([unsafe, safe])
    assert decision.selected is not None
    assert decision.selected.candidate.candidate_id == "safe"
    assert any(
        "regression_risk_above_limit" in ranked.blockers
        for ranked in decision.ranked
        if ranked.candidate.candidate_id == "unsafe"
    )


def test_preview_is_experiment_not_false_stable_implementation():
    engine = MaximumCoherentAdvanceEngine()
    preview = candidate(
        "preview",
        maturity=FrontierMaturity.PREVIEW,
        gain=GainVector(capability=0.9, composability=0.9, reach=0.8),
    )
    decision = engine.decide([preview])
    assert decision.action is InnovationAction.EXPERIMENT


def test_preview_requires_reversible_path():
    engine = MaximumCoherentAdvanceEngine()
    preview = candidate(
        "irreversible-preview",
        maturity=FrontierMaturity.PREVIEW,
        gain=GainVector(capability=1.0),
        reversibility=0.1,
    )
    ranked = engine.rank(preview)
    assert ranked.coherent is False
    assert "experimental_path_not_reversible_enough" in ranked.blockers


def test_policy_forbids_cost_from_dominating_innovation_value():
    try:
        InnovationPolicy(cost_penalty=0.20, novelty_bonus=0.10).validate()
    except ValueError as exc:
        assert "cost must not dominate" in str(exc)
    else:
        raise AssertionError("cost-dominant policy must be rejected")


def test_frontier_age_is_deterministic():
    item = candidate("age", gain=GainVector(capability=0.5))
    now = datetime(2026, 8, 16, tzinfo=timezone.utc)
    assert frontier_age_days(item, now=now) == 1.0
