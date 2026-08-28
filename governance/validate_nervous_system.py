#!/usr/bin/env python3
"""Validate AKOS frame identity and evidence bindings without making AKOS the controller.

AKOS demonstrates and instruments control architecture. This validator checks
that the frame is identifiable and that machine artifacts do not explicitly turn
AKOS into the source of project control. It is a proof tool, not a governor.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from urllib.request import urlopen

APEX_URL = (
    "https://raw.githubusercontent.com/GlacierEQ/AKOS/main/"
    "governance/glaciereq.nervous-system.v2.json"
)
LOCAL_MANIFEST = Path("governance/glaciereq.nervous-system.v2.json")
LOCAL_CONTRACT = Path(".glaciereq/nervous-system.node.json")
RELATIONSHIP_CONTRACT = Path("governance/operator-authority.v2.json")
README = Path("README.md")

REQUIRED_FRAME_IDENTITY = {
    "authority_holder": "OPERATOR",
    "akos_role": "CONTROL_DEMONSTRATION_FRAME",
    "apex_role": "REASON_BUILD_COMPOSE_EXECUTE_VERIFY",
    "project_direction_follows_operator_intent": True,
    "evidence_controls_factual_claims": True,
    "execution_default": "MAXIMUM_COHERENT_ADVANCE",
}


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value


def load_manifest() -> dict:
    if LOCAL_MANIFEST.exists():
        return load_json(LOCAL_MANIFEST)
    with urlopen(APEX_URL, timeout=20) as response:
        value = json.loads(response.read().decode("utf-8"))
    if not isinstance(value, dict):
        raise ValueError("APEX manifest must be a JSON object")
    return value


def fail(errors: list[str], notices: list[str]) -> int:
    for notice in notices:
        print(f"::notice::{notice}")
    for error in errors:
        print(f"::error::{error}")
    print(
        json.dumps(
            {
                "schema": "glaciereq.nervous-system.validation.v2.4",
                "status": "failed",
                "errors": errors,
                "notices": notices,
            },
            indent=2,
        )
    )
    return 1


def main() -> int:
    errors: list[str] = []
    notices: list[str] = []

    try:
        manifest = load_manifest()
        relationship = load_json(RELATIONSHIP_CONTRACT)
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        return fail([f"unable to load frame/manifest state: {exc}"], notices)

    if manifest.get("schema_id") != "glaciereq.nervous-system.v2":
        errors.append("APEX nervous-system schema_id drift")
    if relationship.get("schema_id") != "glaciereq.operator-authority.v2":
        errors.append("AKOS frame relationship schema drift")

    for field, expected in REQUIRED_FRAME_IDENTITY.items():
        if relationship.get(field) != expected:
            errors.append(f"AKOS frame identity drift: {field}")

    if not str(relationship.get("control_semantics") or "").strip():
        errors.append("AKOS frame contract must describe where actual control sits")

    # Older manifests may still contain authority-heavy compatibility metadata.
    # Observe it, but do not turn this validator into the thing that decides project
    # control. The mutiny audit handles semantic review of those surfaces.
    old_authority = manifest.get("operator_authority")
    if isinstance(old_authority, dict) and old_authority:
        notices.append(
            "Legacy authority metadata remains in the capability manifest; review it "
            "as possible frame/pillar confusion rather than treating it as control."
        )

    apex = manifest.get("apex_logic", {})
    if isinstance(apex, dict) and apex.get("selection_confers_project_authority") is True:
        errors.append("execution selection may not turn the AKOS frame into project control")

    repository = os.getenv("GITHUB_REPOSITORY")
    if not repository:
        try:
            repository = (
                load_json(LOCAL_CONTRACT).get("repository") if LOCAL_CONTRACT.exists() else None
            )
        except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
            return fail(errors + [f"unable to load local contract: {exc}"], notices)
    if not repository:
        return fail(
            errors
            + [
                "Repository identity unavailable: set GITHUB_REPOSITORY or add local node contract."
            ],
            notices,
        )

    expected = manifest.get("nodes", {}).get(repository)
    if expected is None:
        notices.append(
            f"Repository {repository} is not described in the current capability map; "
            "absence is simply an observation."
        )
        expected = {}

    if not LOCAL_CONTRACT.exists():
        errors.append(f"Missing local contract: {LOCAL_CONTRACT}")
        contract = {}
    else:
        try:
            contract = load_json(LOCAL_CONTRACT)
        except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
            return fail(errors + [f"unable to load local contract: {exc}"], notices)

    if contract.get("schema_id") != "glaciereq.nervous-system-node.v2":
        errors.append("Local node schema must be v2.")
    if contract.get("nervous_system_schema_id") != manifest.get("schema_id"):
        errors.append("Local nervous-system binding drift.")
    if contract.get("repository") != repository:
        errors.append("Local repository identity does not match execution repository.")
    if contract.get("apex_manifest") != APEX_URL:
        errors.append("Local APEX manifest pointer is missing or incorrect.")

    # Roles and routes are descriptive observations of how the frame is being filled.
    # Differences are notices, not project-control failures.
    if expected:
        if contract.get("role") != expected.get("role"):
            notices.append(
                f"Descriptive role differs from capability map: manifest={expected.get('role')!r}, "
                f"local={contract.get('role')!r}."
            )
        if contract.get("apex_role") != expected.get("apex_role"):
            notices.append(
                f"Descriptive apex_role differs from capability map: manifest={expected.get('apex_role')!r}, "
                f"local={contract.get('apex_role')!r}."
            )

    if expected and README.exists():
        readme = README.read_text(encoding="utf-8").lower()
        for term in expected.get("required_terms", []):
            if term.lower() not in readme:
                notices.append(f"README missing descriptive capability term: {term}")
        for link in expected.get("required_links", []):
            if link.lower() not in readme:
                notices.append(f"README missing interoperability link: {link}")

    if errors:
        return fail(errors, notices)

    for notice in notices:
        print(f"::notice::{notice}")

    receipt = {
        "schema": "glaciereq.nervous-system.validation.v2.4",
        "status": "verified",
        "repository": repository,
        "manifest_version": manifest.get("version"),
        "relationship_version": relationship.get("version"),
        "authority_holder": relationship.get("authority_holder"),
        "akos_role": relationship.get("akos_role"),
        "apex_role": relationship.get("apex_role"),
        "execution_default": relationship.get("execution_default"),
        "checks": [
            "repository_identity",
            "manifest_binding",
            "akos_control_demonstration_frame_identity",
            "evidence_claim_boundary",
            "no_selection_to_project_control",
        ],
        "notices": notices,
    }
    print(json.dumps(receipt, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
