from __future__ import annotations

import json
from pathlib import Path

import operational_cognition as cognition

ROOT = Path(__file__).resolve().parents[1]


def test_progress_excellence_types_are_public_package_api() -> None:
    expected = {
        "AdvanceReceipt",
        "OperatorIntentBinding",
        "ProgressDelta",
        "QualityCriterionAssessment",
        "QualityDisposition",
        "QualityLevel",
        "TOP_TIER_QUALITY_CRITERIA",
    }
    for name in expected:
        assert hasattr(cognition, name), f"missing public operational cognition API: {name}"
        assert name in cognition.__all__


def test_schema_models_structured_progress_and_quality_rationale() -> None:
    schema_path = ROOT / "schemas" / "operational_cognition.schema.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))

    definitions = schema["definitions"]
    assert "operatorIntentBinding" in definitions
    assert "progressDelta" in definitions
    assert "qualityCriterionAssessment" in definitions
    assert "advanceReceipt" in definitions

    assessment = definitions["qualityCriterionAssessment"]
    assert "rationale" in assessment["properties"]
    assert assessment["properties"]["evidence_refs"]["minItems"] == 1
    assert assessment["allOf"], "not_applicable rationale must be schema-enforced"


def test_manifest_declares_revisioned_receipt_history_and_verification_floor() -> None:
    manifest_path = ROOT / "manifests" / "runtime" / "AKOS_OPERATIONAL_COGNITION.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    lifecycle = manifest["advance_receipt_lifecycle"]
    assert lifecycle["revisioned"] is True
    assert lifecycle["superseded_receipts_preserved"] is True
    assert lifecycle["history_may_be_discarded_for_repair"] is False
    assert manifest["mutation_gates"]["mutation_verification_bypass"] == "forbidden"
