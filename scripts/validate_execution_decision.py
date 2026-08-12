#!/usr/bin/env python3
"""Validate AKOS decisive execution records without external dependencies."""
from __future__ import annotations
import json
import sys
from pathlib import Path
VERBS = {"change", "commit", "repair", "organize", "verify", "send", "explain"}
STATES = {"planned", "blocked", "executed", "verified", "failed"}
VERIFY = {"verified", "not_run", "blocked", "failed"}
def invalid(path: Path, message: str) -> None: raise ValueError(f"{path}: {message}")
def validate(path: Path) -> None:
    try: record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc: invalid(path, f"cannot read JSON: {exc}")
    if not isinstance(record, dict): invalid(path, "top-level value must be an object")
    required = {"record_id", "updated_at", "operative_verb", "target", "authority", "constraints", "decision", "rationale", "action_status", "actual_work", "evidence", "verification", "next_action"}
    missing = sorted(required - record.keys())
    if missing: invalid(path, "missing required fields: " + ", ".join(missing))
    for field in ("record_id", "updated_at", "target", "authority", "decision", "rationale", "actual_work", "next_action"):
        if not isinstance(record[field], str) or not record[field].strip(): invalid(path, f"{field} must be a non-empty string")
    if record["operative_verb"] not in VERBS: invalid(path, "operative_verb is invalid")
    if record["action_status"] not in STATES: invalid(path, "action_status is invalid")
    if not isinstance(record["constraints"], list): invalid(path, "constraints must be a list")
    if not isinstance(record["evidence"], list) or not record["evidence"]: invalid(path, "evidence must be a non-empty list")
    verification = record["verification"]
    if not isinstance(verification, dict) or verification.get("status") not in VERIFY: invalid(path, "verification.status is invalid")
    if not isinstance(verification.get("method"), str) or not isinstance(verification.get("result"), str): invalid(path, "verification method/result must be strings")
    if record["action_status"] == "verified" and verification["status"] != "verified": invalid(path, "verified action requires verified verification")
    if record["action_status"] == "blocked":
        if not isinstance(record.get("blocker"), str) or not record["blocker"].strip(): invalid(path, "blocked action requires blocker")
        if record["next_action"].strip().lower() == "none": invalid(path, "blocked action requires a concrete next_action")
    if record["action_status"] in {"executed", "verified"} and not record["actual_work"].strip(): invalid(path, "executed/verified action requires actual_work")
def main(argv: list[str]) -> int:
    if len(argv) < 2: print("usage: validate_execution_decision.py RECORD.json [...]"); return 2
    try:
        for raw in argv[1:]: validate(Path(raw)); print(f"VALID {raw}")
    except ValueError as exc: print(f"INVALID: {exc}", file=sys.stderr); return 1
    return 0
if __name__ == "__main__": raise SystemExit(main(sys.argv))
