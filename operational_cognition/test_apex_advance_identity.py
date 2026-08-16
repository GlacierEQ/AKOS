from operational_cognition.apex_advance import APEXAdvanceEngine
from operational_cognition.innovation import FrontierCandidate, GainVector


def test_duplicate_frontier_candidate_ids_are_rejected():
    candidate = FrontierCandidate(
        candidate_id="same",
        technology="same",
        target_boundary="runtime",
        primary_source="https://example.org/release",
        published_at="2026-08-15T00:00:00+00:00",
        summary="same identity",
        gain=GainVector(capability=0.8),
    )

    try:
        APEXAdvanceEngine().decide([candidate, candidate])
    except ValueError as exc:
        assert "IDs must be unique" in str(exc)
    else:
        raise AssertionError("duplicate candidate identity must not inflate a frontier portfolio")
