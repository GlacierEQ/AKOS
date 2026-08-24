from operational_cognition.epistemology import (
    EliteEpistemologyEngine,
    EpistemicSourceKind,
    EpistemicState,
    EvidenceItem,
    EvidencePolarity,
    Proposition,
)


def evidence(
    evidence_id: str,
    *,
    key: str,
    polarity: EvidencePolarity = EvidencePolarity.SUPPORTS,
    kind: EpistemicSourceKind = EpistemicSourceKind.PRIMARY_ARTIFACT,
    directness: float = 0.9,
    reliability: float = 0.9,
    verification: bool = False,
    integrity: bool = True,
) -> EvidenceItem:
    return EvidenceItem(
        evidence_id=evidence_id,
        source_ref=f"source:{evidence_id}",
        source_kind=kind,
        polarity=polarity,
        independence_key=key,
        directness=directness,
        reliability=reliability,
        verification=verification,
        integrity_verified=integrity,
    )


def test_unknown_is_not_false() -> None:
    result = EliteEpistemologyEngine().assess(Proposition("p1", "X happened"))

    assert result.state is EpistemicState.UNKNOWN
    assert result.confidence == 0
    assert "unknown is not false" in result.reasons[1]


def test_duplicate_mirrors_do_not_fake_corroboration() -> None:
    proposition = Proposition("p2", "Artifact contains capability")

    result = EliteEpistemologyEngine().assess(
        proposition,
        [evidence("a", key="same"), evidence("b", key="same")],
    )

    assert result.independent_support_count == 1
    assert result.state is EpistemicState.OBSERVED
    assert any("duplicate source lineage" in reason for reason in result.reasons)


def test_independent_sources_corroborate() -> None:
    proposition = Proposition("p3", "Two independent sources agree")

    result = EliteEpistemologyEngine().assess(
        proposition,
        [evidence("a", key="one"), evidence("b", key="two")],
    )

    assert result.state is EpistemicState.CORROBORATED
    assert result.independent_support_count == 2


def test_integrity_bound_direct_verification_promotes_to_verified() -> None:
    proposition = Proposition("p4", "Runtime returned expected value")
    item = evidence(
        "run",
        key="runtime",
        kind=EpistemicSourceKind.PROVIDER_READBACK,
        verification=True,
        directness=1.0,
        reliability=1.0,
        integrity=True,
    )

    result = EliteEpistemologyEngine().assess(proposition, [item])

    assert result.state is EpistemicState.VERIFIED
    assert result.can_be_stated_as_verified


def test_live_contradiction_is_preserved_not_averaged_away() -> None:
    proposition = Proposition("p5", "System is deployed")

    result = EliteEpistemologyEngine().assess(
        proposition,
        [
            evidence("support", key="docs"),
            evidence(
                "readback",
                key="provider",
                polarity=EvidencePolarity.CONTRADICTS,
                kind=EpistemicSourceKind.PROVIDER_READBACK,
                verification=True,
                directness=1.0,
                reliability=1.0,
            ),
        ],
    )

    assert result.state is EpistemicState.DISPUTED
    assert result.unresolved_conflicts
    assert result.next_probe


def test_model_inference_stays_inferred() -> None:
    proposition = Proposition("p6", "Likely architectural relation")
    item = evidence(
        "inference",
        key="model",
        kind=EpistemicSourceKind.MODEL_INFERENCE,
        directness=0.2,
        reliability=0.8,
    )

    result = EliteEpistemologyEngine().assess(proposition, [item])

    assert result.state is EpistemicState.INFERRED
    assert not result.can_be_stated_as_verified


def test_hypothesis_without_evidence_stays_hypothesis() -> None:
    result = EliteEpistemologyEngine().assess(
        Proposition("p7", "Possible donor", hypothesis=True)
    )

    assert result.state is EpistemicState.HYPOTHESIZED


def test_context_cannot_claim_verification() -> None:
    try:
        EvidenceItem(
            evidence_id="ctx",
            source_ref="source:ctx",
            source_kind=EpistemicSourceKind.DERIVATIVE_SUMMARY,
            polarity=EvidencePolarity.CONTEXT,
            independence_key="ctx",
            directness=0.5,
            reliability=0.5,
            verification=True,
        )
    except ValueError as exc:
        assert "context-only" in str(exc)
    else:
        raise AssertionError("context-only evidence must not verify")
