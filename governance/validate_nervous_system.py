#!/usr/bin/env python3
"""Validate a GlacierEQ nervous-system node against the dynamic APEX v2 mesh."""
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
README = Path("README.md")


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def load_manifest() -> dict:
    if LOCAL_MANIFEST.exists():
        return load_json(LOCAL_MANIFEST)
    with urlopen(APEX_URL, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))


def fail(errors: list[str]) -> int:
    for error in errors:
        print(f"::error::{error}")
    print(json.dumps({"schema": "glaciereq.nervous-system.validation.v2", "status": "failed", "errors": errors}, indent=2))
    return 1


def main() -> int:
    errors: list[str] = []
    manifest = load_manifest()
    if manifest.get("schema_id") != "glaciereq.nervous-system.v2":
        errors.append("APEX nervous-system schema_id drift")

    apex = manifest.get("apex_logic", {})
    if apex.get("selection_mode") != "CURRENT_BEST_REVISABLE":
        errors.append("selection mode must remain CURRENT_BEST_REVISABLE")
    if apex.get("challengeable") is not True:
        errors.append("mesh selections must remain challengeable")
    if apex.get("capability_donor_preservation") is not True:
        errors.append("capability donor preservation must remain enabled")
    if apex.get("operator_objective_precedence") is not True:
        errors.append("operator objective precedence must remain enabled")

    repository = os.getenv("GITHUB_REPOSITORY")
    if not repository:
        repository = load_json(LOCAL_CONTRACT).get("repository") if LOCAL_CONTRACT.exists() else None
    if not repository:
        return fail(errors + ["Repository identity unavailable: set GITHUB_REPOSITORY or add local node contract."])

    expected = manifest.get("nodes", {}).get(repository)
    if expected is None:
        return fail(errors + [f"Repository {repository} is not registered in {manifest.get('schema_id')}."])

    if not LOCAL_CONTRACT.exists():
        errors.append(f"Missing local contract: {LOCAL_CONTRACT}")
        contract = {}
    else:
        contract = load_json(LOCAL_CONTRACT)

    if contract.get("schema_id") != "glaciereq.nervous-system-node.v2":
        errors.append("Local node schema must be v2.")
    if contract.get("nervous_system_schema_id") != manifest.get("schema_id"):
        errors.append("Local nervous-system binding drift.")
    if contract.get("repository") != repository:
        errors.append("Local repository identity does not match execution repository.")
    if contract.get("role") != expected.get("role"):
        errors.append(f"Role drift: expected {expected.get('role')!r}, got {contract.get('role')!r}.")
    if contract.get("apex_role") != expected.get("apex_role"):
        errors.append(f"APEX role drift: expected {expected.get('apex_role')!r}, got {contract.get('apex_role')!r}.")
    if contract.get("apex_manifest") != APEX_URL:
        errors.append("Local APEX manifest pointer is missing or incorrect.")
    if contract.get("selection_mode") != apex.get("selection_mode"):
        errors.append("Local selection mode drift.")
    if contract.get("challengeable") is not True:
        errors.append("Local route must remain challengeable.")
    if contract.get("capability_donor_preservation") is not True:
        errors.append("Local capability donor preservation drift.")
    if contract.get("operating_sequence") != manifest.get("operating_sequence"):
        errors.append("Local operating sequence drift.")

    if repository == "GlacierEQ/AKOS" and contract.get("operator_objective_precedence") is not True:
        errors.append("AKOS must preserve operator objective precedence.")

    if not README.exists():
        errors.append("README.md is missing.")
        readme = ""
    else:
        readme = README.read_text(encoding="utf-8").lower()

    for term in expected.get("required_terms", []):
        if term.lower() not in readme:
            errors.append(f"README missing required role term: {term}")
    for link in expected.get("required_links", []):
        if link.lower() not in readme:
            errors.append(f"README missing nervous-system link: {link}")

    sequence = manifest.get("operating_sequence", [])
    unicode_sequence = " → ".join(word.upper() for word in sequence).lower()
    ascii_sequence = " -> ".join(word.upper() for word in sequence).lower()
    if unicode_sequence not in readme and ascii_sequence not in readme:
        errors.append("README missing APEX context → discover → compare → cure → innovate → execute → verify → persist → evolve sequence.")

    if errors:
        return fail(errors)

    receipt = {
        "schema": "glaciereq.nervous-system.validation.v2",
        "status": "verified",
        "repository": repository,
        "role": expected["role"],
        "apex_role": expected["apex_role"],
        "selection_mode": apex["selection_mode"],
        "manifest_version": manifest["version"],
        "checks": [
            "identity",
            "role",
            "apex_role",
            "selection_mode",
            "challengeability",
            "capability_donor_preservation",
            "operator_objective_precedence",
            "required_terms",
            "required_links",
            "operating_sequence",
        ],
    }
    print(json.dumps(receipt, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
