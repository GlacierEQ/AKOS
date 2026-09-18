"""Verify the apex_logic stone registry and emit atomic receipts.

PSYSOC-X rules (Finding 4 / CORE_TRIO restore):
- Parent TARGET docs are allowed (Observation … Perspective Simulation).
- Present-tense VERIFIED runtime claims attach to Calibration child only.
- calibrate() cases remain the VERIFIED child gate.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from infinity_stones.composition import compose_loadout
from infinity_stones.models import AudienceContext
from infinity_stones.projections import ProjectionLayer, build_projection_bundle
from infinity_stones.psysoc_x import (
    REQUIRED_PARENT_CAPABILITIES,
    calibrate,
    parent_module_map,
)
from infinity_stones.receipts import digest, write_atomic_json
from infinity_stones.registry import StoneRegistry

# Present-tense runtime claims that may only describe Calibration (not parent TARGET modules).
_PARENT_RUNTIME_FALSE_CLAIM = re.compile(
    r"(?i)\b("
    r"Observation|Psychosocial Analysis|Hypothesis/?Inference|Counter-Hypothesis|"
    r"Scenario Simulation|Temporal Impact Modeling|Perspective Simulation"
    r")\b.{0,80}\b(is verified|are verified|VERIFIED runtime|fully implemented|production ready)\b"
)


def _projection_receipt(registry: StoneRegistry) -> dict[str, object]:
    bundles = [
        build_projection_bundle(registry.stones[stone_id])
        for stone_id in sorted(registry.stones)
    ]
    receipt: dict[str, object] = {
        "schema": "glaciereq.infinity-stone-projection-receipt.v1",
        "layers": [layer.value for layer in ProjectionLayer],
        "stone_count": len(bundles),
        "projection_count": len(bundles) * len(ProjectionLayer),
        "bundles": bundles,
        "conclusion": "VERIFIED",
    }
    receipt["digest"] = digest(receipt)
    return receipt


def _verify_psysoc_parent_docs(root: Path) -> dict[str, object]:
    """Allow parent TARGET docs; reject present-tense VERIFIED claims on parent modules."""
    stone_md = (root / "stones" / "psysoc-x" / "STONE.md").read_text(encoding="utf-8")
    stone_json = json.loads(
        (root / "stones" / "psysoc-x" / "stone.json").read_text(encoding="utf-8")
    )
    module_map = parent_module_map()

    missing_docs = [
        name for name in REQUIRED_PARENT_CAPABILITIES if name not in stone_md
    ]
    parent_tree = stone_json.get("parent_tree", {})
    caps = parent_tree.get("capabilities", []) if isinstance(parent_tree, dict) else []
    cap_names = {
        item.get("name")
        for item in caps
        if isinstance(item, dict) and isinstance(item.get("name"), str)
    }
    missing_json = [
        name for name in REQUIRED_PARENT_CAPABILITIES if name not in cap_names
    ]

    calibration = module_map.get("calibration", {})
    calibration_ok = (
        calibration.get("status") == "VERIFIED"
        and calibration.get("entry") == "calibrate"
        and calibration.get("runtime") == "IMPLEMENTED"
    )

    parent_targets = [
        key
        for key, meta in module_map.items()
        if key != "calibration" and meta.get("status") == "TARGET"
    ]
    fake_runtime = [
        key
        for key, meta in module_map.items()
        if key != "calibration" and meta.get("entry") is not None
    ]

    false_claim_hits = [
        match.group(0)
        for match in _PARENT_RUNTIME_FALSE_CLAIM.finditer(stone_md)
    ]

    failures: list[str] = []
    if missing_docs:
        failures.append(f"STONE.md missing parent capabilities: {missing_docs!r}")
    if missing_json:
        failures.append(f"stone.json parent_tree missing: {missing_json!r}")
    if not calibration_ok:
        failures.append("Calibration child must remain VERIFIED with calibrate() entry")
    if len(parent_targets) < 7:
        failures.append("parent module map must list 7 TARGET capabilities")
    if fake_runtime:
        failures.append(f"parent TARGET modules must not claim runtime entry: {fake_runtime!r}")
    if false_claim_hits:
        failures.append(
            "present-tense VERIFIED runtime language on parent modules: "
            f"{false_claim_hits!r}"
        )

    return {
        "schema": "glaciereq.psysoc-x-parent-doc-receipt.v1",
        "parent_capabilities_required": list(REQUIRED_PARENT_CAPABILITIES),
        "parent_targets_present": parent_targets,
        "calibration_child_verified": calibration_ok,
        "parent_target_docs_allowed": True,
        "present_tense_verified_scope": "calibration_only",
        "failures": failures,
        "conclusion": "VERIFIED" if not failures else "FAILED",
    }


def verify(root: Path) -> dict[str, object]:
    registry = StoneRegistry.load(root)
    loadout = compose_loadout(
        registry,
        stones=["stone-psysoc-x"],
        upgrades=["upgrade-do-it-again"],
    )
    cases_path = root / "stones" / "psysoc-x" / "tests" / "cases.json"
    cases = json.loads(cases_path.read_text(encoding="utf-8"))
    results: list[dict[str, object]] = []
    failures: list[str] = []

    for case in cases["cases"]:
        profile = calibrate(AudienceContext(**case["context"]))
        actual = {
            "humor_mode": profile.humor_mode,
            "tone": profile.tone,
            "density": profile.density,
            "confidence": profile.confidence,
        }
        expected = case["expect"]
        passed = all(actual[key] == value for key, value in expected.items())
        if not passed:
            failures.append(case["id"])
        results.append({"id": case["id"], "passed": passed, "actual": actual})

    parent_doc_receipt = _verify_psysoc_parent_docs(root)
    if parent_doc_receipt["conclusion"] != "VERIFIED":
        failures.extend(
            f"parent_docs:{item}" for item in parent_doc_receipt["failures"]  # type: ignore[union-attr]
        )

    projection_receipt = _projection_receipt(registry)
    receipt = {
        "schema": "glaciereq.infinity-stone-verification-receipt.v3",
        "registry": {
            "stones": sorted(registry.stones),
            "upgrades": sorted(registry.upgrades),
        },
        "loadout": {
            "stones": loadout.stones,
            "upgrades": loadout.upgrades,
            "digest": loadout.digest,
        },
        "cases": results,
        "case_count": len(results),
        "passed": len(results) - len([f for f in failures if not str(f).startswith("parent_docs:")]),
        "failed": len(failures),
        "failures": failures,
        "calibration_scope": "VERIFIED_CHILD_PRESENT_TENSE_ONLY",
        "parent_doc_receipt": parent_doc_receipt,
        "projection_receipt": projection_receipt,
        "conclusion": "VERIFIED" if not failures else "FAILED",
    }
    receipt["digest"] = digest(receipt)
    return receipt


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("artifacts/ci/infinity-stone-receipt.json"),
    )
    parser.add_argument(
        "--projection-output",
        type=Path,
        default=Path("artifacts/ci/infinity-stone-projections.json"),
    )
    args = parser.parse_args(argv)
    receipt = verify(args.root.resolve())
    write_atomic_json(args.output, receipt)
    write_atomic_json(args.projection_output, receipt["projection_receipt"])
    print(json.dumps(receipt, indent=2, sort_keys=True))
    return 0 if receipt["conclusion"] == "VERIFIED" else 1


if __name__ == "__main__":
    sys.exit(main())
