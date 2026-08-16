from datetime import datetime, timezone

from operational_cognition.innovation import (
    CounterengineeringState,
    FrontierCandidate,
    FrontierMaturity,
    GainVector,
    InnovationAction,
    InnovationPolicy,
    MaximumCoherentAdvanceEngine,
    RecoveryMode,
    TargetEffect,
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
    counterengineering: CounterengineeringState | None = None,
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
        counterengineering=counterengineering or CounterengineeringState(),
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
    assert decision.as_dict()["orientation"] == "CEILING_FIRST"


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


def test_artificial_target_shrink_is_incoherent_even_with_large_raw_gain():
    engine = MaximumCoherentAdvanceEngine()
    shrink = candidate(
        "shrink",
        gain=GainVector(
            capability=0.99,
            performance=0.99,
            reliability=0.99,
            security=0.99,
            composability=0.99,
            reach=0.99,
            developer_velocity=0.99,
            observability=0.99,
        ),
        counterengineering=CounterengineeringState(
            target_effect=TargetEffect.SHRINK,
            real_constraint_requires_reduction=False,
        ),
    )
    ranked = engine.rank(shrink)
    assert ranked.coherent is False
    assert "artificial_target_shrink" in ranked.blockers


def test_verification_scope_cannot_define_target_ceiling():
    ranked = MaximumCoherentAdvanceEngine().rank(
        candidate(
            "proof-ceiling",
            gain=GainVector(capability=0.8),
            counterengineering=CounterengineeringState(
                verification_defines_target=True,
                ceiling_alignment=0.2,
            ),
        )
    )
    assert ranked.coherent is False
    assert "verification_scope_defines_target" in ranked.blockers


def test_local_block_cannot_be_generalized_into_global_limit():
    ranked = MaximumCoherentAdvanceEngine().rank(
        candidate(
            "local-block",
            gain=GainVector(capability=0.7),
            counterengineering=CounterengineeringState(local_block_globalized=True),
        )
    )
    assert ranked.coherent is False
    assert "local_block_generalized_to_global" in ranked.blockers


def test_recovery_and_surpass_beats_parity_when_composition_is_available():
    engine = MaximumCoherentAdvanceEngine()
    parity = candidate(
        "parity",
        gain=GainVector(capability=0.70, reliability=0.70, security=0.70, composability=0.50),
        counterengineering=CounterengineeringState(
            contraction_detected=True,
            displaced_capability=0.95,
            lineage_value=0.95,
            ceiling_alignment=0.90,
            composition_leverage=0.90,
            recovery_confidence=0.95,
            surpass_potential=0.90,
            recovery_mode=RecoveryMode.RECOVER,
            target_effect=TargetEffect.PRESERVE,
        ),
    )
    surpass = candidate(
        "surpass",
        gain=GainVector(capability=0.72, reliability=0.72, security=0.72, composability=0.80, reach=0.60),
        counterengineering=CounterengineeringState(
            contraction_detected=True,
            displaced_capability=0.95,
            lineage_value=0.95,
            ceiling_alignment=1.0,
            composition_leverage=0.95,
            recovery_confidence=0.95,
            surpass_potential=0.95,
            recovery_mode=RecoveryMode.RECOVER_AND_SURPASS,
            target_effect=TargetEffect.EXPAND,
        ),
    )
    decision = engine.decide([parity, surpass])
    assert decision.action is InnovationAction.RECOVER_AND_SURPASS
    assert decision.selected is not None
    assert decision.selected.candidate.candidate_id == "surpass"
    parity_rank = next(item for item in decision.ranked if item.candidate.candidate_id == "parity")
    assert parity_rank.under_recovery_risk > 0


def test_real_constraint_can_require_target_reduction_without_false_contraction_flag():
    ranked = MaximumCoherentAdvanceEngine().rank(
        candidate(
            "real-constraint",
            gain=GainVector(reliability=0.8, security=0.9),
            counterengineering=CounterengineeringState(
                target_effect=TargetEffect.SHRINK,
                real_constraint_requires_reduction=True,
            ),
        )
    )
    assert "artificial_target_shrink" not in ranked.blockers
