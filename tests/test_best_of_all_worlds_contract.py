from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
LAW_SPEC = ROOT / "specs" / "AKOS-LAW-001_FOUNDATIONAL_LAWS.md"
MANIFEST = ROOT / "AKOS_MANIFEST.yaml"
ECHO_ADR = ROOT / "adr" / "ADR-0012_ECHO_STANDALONE_GOVERNED_PRODUCT.md"
ECHO_CONTRACT = ROOT / "contracts" / "AKOS-ECHO-001_INTEGRATION_CONTRACT.md"


def test_law_017_declares_apex_integration_sequence_and_objective() -> None:
    text = LAW_SPEC.read_text(encoding="utf-8")

    assert "## LAW-017 — Best-of-All-Worlds Analysis and Operator-Directed Integration" in text
    assert "DISCOVER" in text and "COMPARE" in text and "PRESERVE VERIFIED STRENGTHS" in text
    assert "best_of_all_worlds" in text.lower()
    assert "maximum_coherent_advance" in text


def test_manifest_enforces_best_of_all_worlds_policy() -> None:
    manifest = yaml.safe_load(MANIFEST.read_text(encoding="utf-8"))
    governance = manifest["governance"]
    principles = set(manifest["required_principles"])
    dimensions = set(manifest["quality_dimensions"])

    assert governance["integration_doctrine"] == "best_of_all_worlds"
    assert "best_of_all_worlds_integration" in principles
    assert "no_novelty_only_refactor" in principles
    assert "regression_requires_explicit_evidence_backed_tradeoff" in principles
    assert "best_of_all_worlds_comparison" in dimensions
    assert "regression_preservation" in dimensions


def test_echo_is_standalone_peer_not_subordinate() -> None:
    manifest = yaml.safe_load(MANIFEST.read_text(encoding="utf-8"))
    peers = manifest["relationships"]["peers"]
    echo = next(item for item in peers if item["repository"] == "GlacierEQ/ECHO")

    assert echo["repository"] == "GlacierEQ/ECHO"
    assert echo["relation"] == "FRONTIER_CONTINUITY_AND_INNOVATION_PEER"
    assert echo["authority"] == "OPERATOR"
    assert ECHO_ADR.is_file()
    assert ECHO_CONTRACT.is_file()

    adr = ECHO_ADR.read_text(encoding="utf-8")
    contract = ECHO_CONTRACT.read_text(encoding="utf-8")

    assert "Standalone Peer Product" in adr
    assert "Neither repository governs the other" in adr
    assert "Peer Compatibility Contract" in contract
