#!/usr/bin/env python3
"""Validate GlacierEQ nervous-system contracts without laundering topology into authority."""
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

REQUIRED_OPERATOR_AUTHORITY = {
    "authority_holder": "OPERATOR",
    "operator_project_direction_authority": True,
    "machine_project_direction_authority": False,
    "machine_asset_disposition_authority": False,
    "machine_estate_hierarchy_authority": False,
    "observation_expands_authority": False,
    "execution_ranking_creates_project_primacy": False,
    "historical_receipt_creates_current_authority": False,
}


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def load_manifest() -> dict:
    if LOCAL_MANIFEST.exists():
        return load_json(LOCAL_MANIFEST)
    with urlopen(APEX_URL, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))


def fail(errors: list[str], notices: list[str]) -> int:
    for notice in notices:
        print(f"::notice::{notice}")
    for error in errors:
        print(f"::error::{error}")
    print(json.dumps({
        "schema": "glaciereq.nervous-system.validation.v2.1",
        "status": "failed",
        "errors": errors,
        "notices": notices,
    }, indent=2))
    return 1


def main() -> int:
    errors: list[str] = []
    notices: list[str] = []
    manifest = load_manifest()

    if manifest.get("schema_id") != "glaciereq.nervous-system.v2":
        errors.append("APEX nervous-system schema_id drift")

    operator_authority = manifest.get("operator_authority", {})
    for field, expected in REQUIRED_OPERATOR_AUTHORITY.items():
        if operator_authority.get(field) != expected:
            errors.append(f"Operator authority invariant drift: {field}")

    apex = manifest.get("apex_logic", {})
    if apex.get("selection_scope") != "OPERATOR_AUTHORIZED_EXECUTION_OPTIONS_ONLY":
        errors.append("execution selection must remain inside Operator-authorized scope")
    if apex.get("selection_confers_project_authority") is not False:
        errors.append("execution selection must not confer project authority")
    if apex.get("operator_objective_precedence") is not True:
        errors.append("Operator objective precedence must remain enabled")
    if apex.get("capability_donor_preservation") is not True:
        errors.append("capability donor preservation must remain enabled")

    repository = os.getenv("GITHUB_REPOSITORY")
    if not repository:
        repository = load_json(LOCAL_CONTRACT).get("repository") if LOCAL_CONTRACT.exists() else None
    if not repository:
        return fail(errors + ["Repository identity unavailable: set GITHUB_REPOSITORY or add local node contract."], notices)

    expected = manifest.get("nodes", {}).get(repository)
    if expected is None:
        notices.append(
            f"Repository {repository} is not described in the current APEX capability map; absence creates no authority or disposition inference."
        )
        expected = {}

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
    if contract.get("apex_manifest") != APEX_URL:
        errors.append("Local APEX manifest pointer is missing or incorrect.")

    # role/apex_role are descriptive metadata only. Drift is observable, never project-authority failure.
    if expected:
        if contract.get("role") != expected.get("role"):
            notices.append(
                f"Descriptive role differs from capability map: manifest={expected.get('role')!r}, local={contract.get('role')!r}."
            )
        if contract.get("apex_role") != expected.get("apex_role"):
            notices.append(
                f"Descriptive apex_role differs from capability map: manifest={expected.get('apex_role')!r}, local={contract.get('apex_role')!r}."
            )

    contract_authority = contract.get("operator_authority", {})
    if repository == "GlacierEQ/AKOS":
        for field in (
            "authority_holder",
            "operator_project_direction_authority",
            "machine_project_direction_authority",
            "machine_asset_disposition_authority",
            "machine_estate_hierarchy_authority",
            "historical_receipt_creates_current_authority",
        ):
            expected_value = REQUIRED_OPERATOR_AUTHORITY[field]
            if contract_authority.get(field) != expected_value:
                errors.append(f"AKOS local Operator authority invariant drift: {field}")

    # Documentation topology is advisory by default. Operator may opt into strict descriptive-map checking.
    enforce_descriptive_topology = os.getenv("APEX_OPERATOR_ENFORCE_DESCRIPTIVE_TOPOLOGY") == "1"
    if expected and README.exists():
        readme = README.read_text(encoding="utf-8").lower()
        for term in expected.get("required_terms", []):
            if term.lower() not in readme:
                message = f"README missing descriptive capability term: {term}"
                (errors if enforce_descriptive_topology else notices).append(message)
        for link in expected.get("required_links", []):
            if link.lower() not in readme:
                message = f"README missing interoperability link: {link}"
                (errors if enforce_descriptive_topology else notices).append(message)

    if errors:
        return fail(errors, notices)

    for notice in notices:
        print(f"::notice::{notice}")

    receipt = {
        "schema": "glaciereq.nervous-system.validation.v2.1",
        "status": "verified",
        "repository": repository,
        "manifest_version": manifest.get("version"),
        "operator_authority": "VERIFIED",
        "machine_project_authority": False,
        "descriptive_topology_enforced": enforce_descriptive_topology,
        "role": contract.get("role"),
        "apex_role": contract.get("apex_role"),
        "role_semantics": "DESCRIPTIVE_CAPABILITY_METADATA_ONLY",
        "selection_mode": apex.get("selection_mode"),
        "selection_scope": apex.get("selection_scope"),
        "selection_confers_project_authority": False,
        "notices": notices,
        "checks": [
            "identity",
            "manifest_binding",
            "operator_project_direction_authority",
            "machine_project_direction_authority_false",
            "machine_asset_disposition_authority_false",
            "machine_estate_hierarchy_authority_false",
            "execution_selection_scope",
            "historical_receipt_non_authority",
        ],
    }
    print(json.dumps(receipt, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
