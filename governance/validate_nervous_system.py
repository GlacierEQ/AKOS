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
AUTHORITY_CONTRACT = Path("governance/operator-authority.v2.json")
README = Path("README.md")

REQUIRED_OPERATOR_AUTHORITY = {
    "authority_holder": "OPERATOR",
    "operator_project_direction_authority": True,
    "machine_project_direction_authority": False,
    "machine_asset_disposition_authority": False,
    "machine_estate_hierarchy_authority": False,
    "repository_project_sovereignty": False,
    "maintainer_project_sovereignty": False,
    "contract_project_sovereignty": False,
    "composition_project_sovereignty": False,
    "receipt_project_sovereignty": False,
    "validator_project_sovereignty": False,
    "manifest_project_sovereignty": False,
    "routing_project_sovereignty": False,
    "observation_expands_authority": False,
    "execution_ranking_creates_project_primacy": False,
    "historical_receipt_creates_current_authority": False,
    "delegation_required_for_project_level_mutation": True,
    "nearest_competent_execution_layer_creates_authority": False,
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
    print(json.dumps({
        "schema": "glaciereq.nervous-system.validation.v2.2",
        "status": "failed",
        "errors": errors,
        "notices": notices,
    }, indent=2))
    return 1


def main() -> int:
    errors: list[str] = []
    notices: list[str] = []

    try:
        manifest = load_manifest()
        authority = load_json(AUTHORITY_CONTRACT)
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        return fail([f"unable to load authority/manifest state: {exc}"], notices)

    if manifest.get("schema_id") != "glaciereq.nervous-system.v2":
        errors.append("APEX nervous-system schema_id drift")
    if authority.get("schema_id") != "glaciereq.operator-authority.v2":
        errors.append("Operator authority schema drift")

    for field, expected in REQUIRED_OPERATOR_AUTHORITY.items():
        if authority.get(field) != expected:
            errors.append(f"Operator authority invariant drift: {field}")

    # The older manifest authority block remains compatibility metadata. It must still
    # preserve the core Operator boundary, while the dedicated authority contract is
    # the complete machine-readable invariant set.
    manifest_authority = manifest.get("operator_authority", {})
    for field in (
        "authority_holder",
        "operator_project_direction_authority",
        "machine_project_direction_authority",
        "machine_asset_disposition_authority",
        "machine_estate_hierarchy_authority",
        "observation_expands_authority",
        "execution_ranking_creates_project_primacy",
        "historical_receipt_creates_current_authority",
    ):
        expected = REQUIRED_OPERATOR_AUTHORITY[field]
        if manifest_authority.get(field) != expected:
            errors.append(f"Manifest Operator authority invariant drift: {field}")

    apex = manifest.get("apex_logic", {})
    if apex.get("selection_scope") != "OPERATOR_AUTHORIZED_EXECUTION_OPTIONS_ONLY":
        errors.append("execution selection must remain inside Operator-authorized scope")
    if apex.get("selection_confers_project_authority") is not False:
        errors.append("execution selection must not confer project authority")
    if apex.get("operator_objective_precedence") is not True:
        errors.append("Operator objective precedence must remain enabled")
    if apex.get("capability_donor_preservation") is not True:
        errors.append("capability donor preservation must remain enabled")

    anti_minimum = authority.get("anti_minimum", {})
    if anti_minimum.get("mode") != "EXPENSIVE":
        errors.append("anti-minimum mode must remain EXPENSIVE")
    genius = authority.get("genius", {})
    if genius.get("replaces_project_control_canonicalization") is not True:
        errors.append("GENIUS transformation must replace project-control canonicalization")
    if genius.get("creates_project_authority") is not False:
        errors.append("GENIUS must never create project authority")

    repository = os.getenv("GITHUB_REPOSITORY")
    if not repository:
        try:
            repository = load_json(LOCAL_CONTRACT).get("repository") if LOCAL_CONTRACT.exists() else None
        except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
            return fail(errors + [f"unable to load local contract: {exc}"], notices)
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

    # role/apex_role are descriptive metadata only. Drift is observable, never a
    # project-authority failure and never a basis for hierarchy or disposition.
    if expected:
        if contract.get("role") != expected.get("role"):
            notices.append(
                f"Descriptive role differs from capability map: manifest={expected.get('role')!r}, local={contract.get('role')!r}."
            )
        if contract.get("apex_role") != expected.get("apex_role"):
            notices.append(
                f"Descriptive apex_role differs from capability map: manifest={expected.get('apex_role')!r}, local={contract.get('apex_role')!r}."
            )

    # Repository-local authority fields may only strengthen the Operator boundary,
    # never create a competing sovereign. AKOS itself must carry the local boundary.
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
        "schema": "glaciereq.nervous-system.validation.v2.2",
        "status": "verified",
        "repository": repository,
        "manifest_version": manifest.get("version"),
        "authority_contract_version": authority.get("version"),
        "authority_holder": "OPERATOR",
        "operator_authority": "VERIFIED",
        "machine_project_authority": False,
        "repository_project_sovereignty": False,
        "maintainer_project_sovereignty": False,
        "contract_project_sovereignty": False,
        "composition_project_sovereignty": False,
        "receipt_project_sovereignty": False,
        "descriptive_topology_enforced": enforce_descriptive_topology,
        "role": contract.get("role"),
        "apex_role": contract.get("apex_role"),
        "role_semantics": "DESCRIPTIVE_CAPABILITY_METADATA_ONLY",
        "selection_mode": apex.get("selection_mode"),
        "selection_scope": apex.get("selection_scope"),
        "selection_confers_project_authority": False,
        "anti_minimum_mode": anti_minimum.get("mode"),
        "genius_creates_project_authority": False,
        "notices": notices,
        "checks": [
            "identity",
            "manifest_binding",
            "operator_project_direction_authority",
            "machine_project_direction_authority_false",
            "machine_asset_disposition_authority_false",
            "machine_estate_hierarchy_authority_false",
            "repository_project_sovereignty_false",
            "maintainer_project_sovereignty_false",
            "contract_project_sovereignty_false",
            "composition_project_sovereignty_false",
            "receipt_project_sovereignty_false",
            "execution_selection_scope",
            "historical_receipt_non_authority",
            "EXPENSIVE_anti_minimum_mode",
            "GENIUS_non_sovereign_composition",
        ],
    }
    print(json.dumps(receipt, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
