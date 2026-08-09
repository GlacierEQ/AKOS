from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "schemas" / "canonical"
SCHEMA_NAMES = (
    "evidence",
    "system",
    "capability",
    "mechanism",
    "repository",
    "lineage",
)


def _load(name: str) -> dict[str, Any]:
    path = SCHEMA_DIR / f"{name}.schema.json"
    assert path.is_file(), f"missing canonical schema: {path.relative_to(ROOT)}"
    payload = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(payload, dict)
    return payload


def _patterns(value: Any):
    if isinstance(value, dict):
        pattern = value.get("pattern")
        if isinstance(pattern, str):
            yield pattern
        for nested in value.values():
            yield from _patterns(nested)
    elif isinstance(value, list):
        for nested in value:
            yield from _patterns(nested)


def test_canonical_estate_schema_identity_and_fail_closed_shape() -> None:
    schemas = {name: _load(name) for name in SCHEMA_NAMES}
    ids = [schema["$id"] for schema in schemas.values()]

    assert len(ids) == len(set(ids))
    for name, schema in schemas.items():
        assert schema["$schema"] == "http://json-schema.org/draft-07/schema#"
        assert schema["type"] == "object"
        assert schema["additionalProperties"] is False
        assert isinstance(schema["title"], str) and schema["title"].strip()
        assert isinstance(schema["description"], str) and schema["description"].strip()
        assert isinstance(schema["required"], list) and schema["required"]
        assert set(schema["required"]) <= set(schema["properties"])
        assert schema["$id"].endswith(f"/schemas/canonical/{name}.schema.json")


def test_all_declared_regex_contracts_compile() -> None:
    for name in SCHEMA_NAMES:
        patterns = tuple(_patterns(_load(name)))
        assert patterns, f"{name} must expose at least one identity or reference pattern"
        for pattern in patterns:
            re.compile(pattern)


def test_capability_proof_and_resume_gates_remain_explicit() -> None:
    capability = _load("capability")
    properties = capability["properties"]

    proven = properties["proven"]
    assert proven["type"] == "boolean"
    assert "VERIFIED" in proven["description"]

    resume_eligible = properties["resume_eligible"]
    assert resume_eligible["type"] == "boolean"
    description = resume_eligible["description"]
    assert "proven=true" in description
    assert "resume_label" in description

    for field in ("evidence_ids", "system_ids", "mechanism_ids"):
        assert properties[field]["type"] == "array"
        assert properties[field]["items"]["type"] == "string"


def test_cross_schema_foreign_key_surfaces_are_string_identifiers() -> None:
    expected_arrays = {
        "mechanism": ("implements_capability_ids", "system_ids", "evidence_ids"),
        "repository": (
            "capabilities_claimed",
            "capabilities_proven",
            "evidence_ids",
        ),
        "lineage": ("systems", "shared_capabilities"),
    }

    for schema_name, fields in expected_arrays.items():
        properties = _load(schema_name)["properties"]
        for field in fields:
            assert field in properties, f"{schema_name}.{field} is required"
            assert properties[field]["type"] == "array"
            assert properties[field]["items"]["type"] == "string"

    repository = _load("repository")["properties"]
    assert repository["system_id"]["type"] == "string"
    assert repository["lineage_id"]["type"] == "string"

    evidence = _load("evidence")["properties"]
    assert evidence["system_id"]["type"] == "string"
    assert evidence["capability_ids"]["type"] == "array"
    assert evidence["capability_ids"]["items"]["type"] == "string"


def test_system_schema_preserves_embedded_and_denormalized_graph_edges() -> None:
    system = _load("system")["properties"]

    capabilities = system["capabilities"]["items"]["properties"]
    assert capabilities["capability_id"]["type"] == "string"
    assert capabilities["evidence_ids"]["type"] == "array"
    assert capabilities["evidence_ids"]["items"]["type"] == "string"

    mechanisms = system["mechanisms"]["items"]["properties"]
    assert mechanisms["mechanism_id"]["type"] == "string"
    assert mechanisms["implements_capability_ids"]["type"] == "array"
    assert mechanisms["implements_capability_ids"]["items"]["type"] == "string"

    repositories = system["repositories"]["items"]["properties"]
    assert repositories["lineage_id"]["type"] == "string"
    assert repositories["head_sha"]["type"] == "string"

    dependencies = system["dependencies"]["items"]["properties"]
    assert dependencies["system_id"]["type"] == "string"

    assert system["evidence"]["type"] == "array"
    assert system["evidence"]["items"]["type"] == "string"
