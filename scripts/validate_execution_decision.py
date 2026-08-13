#!/usr/bin/env python3
"""Strict, dependency-free enforcement for AKOS decisive execution records."""
from __future__ import annotations
import json
import re
import sys
from pathlib import Path

VERBS = {"change", "commit", "repair", "organize", "verify", "send", "explain"}
STATES = {"planned", "blocked", "executed", "verified", "failed"}
VERIFY = {"verified", "not_run", "blocked", "failed"}
PERSISTENCE = {"detailed_record", "machine_record", "append_only_record", "source_or_backlog"}
PLACEHOLDER = re.compile(r"(?:Name the actual|State the |What this supports|path-or-id|YYYY(?:MMDD|)|Choose one evidence-supported|none\.)", re.I)
PASSIVE_SUBSTITUTES = re.compile(r"(?:inventory only|review only|status report|backlog item|create a note|will consider|propose(?:d)? only|prepare(?:d)? only)", re.I)
BLOCKER_LABELS = ("constraint=", "nearest_workable_path=", "unchanged_state=", "next_action=")

def invalid(path: Path, message: str) -> None:
    raise ValueError(f"{path}: {message}")

def required_text(path: Path, value: object, field: str, reject_placeholder: bool = True) -> str:
    if not isinstance(value, str) or not value.strip():
        invalid(path, f"{field} must be a non-empty string")
    if reject_placeholder and PLACEHOLDER.search(value):
        invalid(path, f"{field} still contains template or placeholder language")
    return value.strip()

def validate(path: Path) -> None:
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        invalid(path, f"cannot read JSON: {exc}")
    if not isinstance(record, dict): invalid(path, "top-level value must be an object")
    required = {"record_id", "updated_at", "operative_verb", "target", "authority", "constraints", "decision", "rationale", "action_status", "actual_work", "evidence", "verification", "next_action", "persistence"}
    missing = sorted(required - record.keys())
    if missing: invalid(path, "missing required fields: " + ", ".join(missing))
    for field in ("record_id", "updated_at", "target", "authority", "decision", "rationale", "actual_work", "next_action"):
        required_text(path, record[field], field)
    if record["operative_verb"] not in VERBS: invalid(path, "operative_verb is invalid")
    if record["action_status"] not in STATES: invalid(path, "action_status is invalid")
    constraints = record["constraints"]#!/usr/bin/env python3
"""Strict, dependency-free enforcement for AKOS decisive execution records."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

VERBS = {"change", "commit", "repair", "organize", "verify", "send", "explain"}
STATES = {"planned", "blocked", "executed", "verified", "failed"}
VERIFY = {"verified", "not_run", "blocked", "failed"}
PERSISTENCE = {"detailed_record", "machine_record", "append_only_record", "source_or_backlog"}
PROGRESS_MODES = {"bounded_action", "blocked_with_path", "executed", "verification_only", "failed_with_recovery"}
PLACEHOLDER = re.compile(r"(?:Name the actual|State the |What this supports|path-or-id|YYYY(?:MMDD|)|Choose one evidence-supported|none\.)", re.I)
PASSIVE_SUBSTITUTES = re.compile(r"(?:inventory only|review only|status report|backlog item|create a note|will consider|propose(?:d)? only|prepare(?:d)? only)", re.I)
BLOCKER_LABELS = ("constraint=", "nearest_workable_path=", "unchanged_state=", "next_action=")


def invalid(path: Path, message: str) -> None:
    raise ValueError(f"{path}: {message}")


def required_text(path: Path, value: object, field: str, reject_placeholder: bool = True) -> str:
    if not isinstance(value, str) or not value.strip():
        invalid(path, f"{field} must be a non-empty string")
    if reject_placeholder and PLACEHOLDER.search(value):
        invalid(path, f"{field} still contains template or placeholder language")
    return value.strip()


def validate_progress(path: Path, progress: object, *, status: str, next_action: str) -> None:
    if not isinstance(progress, dict):
        invalid(path, "progress is required and must be an object")
    required = {"mode", "owner", "evidence_target", "next_action", "retry_or_escalation"}
    if set(progress) != required:
        invalid(path, "progress requires exactly mode, owner, evidence_target, next_action, and retry_or_escalation")
    for field in required - {"mode"}:
        required_text(path, progress[field], f"progress.{field}")
    if progress["mode"] not in PROGRESS_MODES:
        invalid(path, "progress.mode is invalid")
    if progress["next_action"].strip() != next_action:
        invalid(path, "progress.next_action must exactly match top-level next_action")
    if status == "blocked" and progress["mode"] != "blocked_with_path":
        invalid(path, "blocked action requires progress.mode=blocked_with_path")
    if status in {"executed", "verified"} and progress["mode"] not in {"executed", "verification_only"}:
        invalid(path, "executed/verified action requires executed or verification_only progress")
    if status == "failed" and progress["mode"] != "failed_with_recovery":
        invalid(path, "failed action requires progress.mode=failed_with_recovery")
    if status == "planned" and progress["mode"] not in {"bounded_action", "blocked_with_path"}:
        invalid(path, "planned action requires a bounded action or explicit path to unblock")
    if progress["retry_or_escalation"].strip().lower() in {"none", "n/a", "na", "not applicable"}:
        invalid(path, "progress.retry_or_escalation must name a bounded retry or escalation path")


def validate(path: Path) -> None:
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        invalid(path, f"cannot read JSON: {exc}")
    if not isinstance(record, dict):
        invalid(path, "top-level value must be an object")
    required = {"record_id", "updated_at", "operative_verb", "target", "authority", "constraints", "decision", "rationale", "action_status", "actual_work", "evidence", "verification", "next_action", "persistence", "progress"}
    missing = sorted(required - record.keys())
    if missing:
        invalid(path, "missing required fields: " + ", ".join(missing))
    for field in ("record_id", "updated_at", "target", "authority", "decision", "rationale", "actual_work", "next_action"):
        required_text(path, record[field], field)
    if record["operative_verb"] not in VERBS:
        invalid(path, "operative_verb is invalid")
    if record["action_status"] not in STATES:
        invalid(path, "action_status is invalid")
    constraints = record["constraints"]
    if not isinstance(constraints, list) or not constraints:
        invalid(path, "constraints must be a non-empty list")
    if any(not isinstance(item, str) or not item.strip() for item in constraints):
        invalid(path, "constraints must contain only non-empty strings")
    evidence = record["evidence"]
    if not isinstance(evidence, list) or not evidence:
        invalid(path, "evidence must be a non-empty list")
    for index, item in enumerate(evidence):
        if not isinstance(item, dict) or not {"type", "ref", "what"} <= item.keys():
            invalid(path, f"evidence[{index}] requires type, ref, and what")
        for field in ("type", "ref", "what"):
            required_text(path, item[field], f"evidence[{index}].{field}")
    for field in ("decision", "rationale", "actual_work"):
        if PASSIVE_SUBSTITUTES.search(record[field]):
            invalid(path, f"{field} substitutes reporting or preparation for execution")
    verification = record["verification"]
    if not isinstance(verification, dict) or verification.get("status") not in VERIFY:
        invalid(path, "verification.status is invalid")
    for field in ("method", "result"):
        required_text(path, verification.get(field), f"verification.{field}")
    persistence = record["persistence"]
    if not isinstance(persistence, dict) or not PERSISTENCE <= persistence.keys():
        invalid(path, "persistence requires detailed_record, machine_record, append_only_record, and source_or_backlog")
    for field in PERSISTENCE:
        required_text(path, persistence[field], f"persistence.{field}")
    status, vstatus = record["action_status"], verification["status"]
    if status == "planned" and vstatus not in {"not_run", "blocked"}:
        invalid(path, "planned action cannot claim completed verification")
    if status == "blocked":
        blocker = record.get("blocker")
        if not isinstance(blocker, str) or not blocker.strip():
            invalid(path, "blocked action requires blocker")
        if any(label not in blocker.lower() for label in BLOCKER_LABELS):
            invalid(path, "blocker must state constraint, nearest_workable_path, unchanged_state, and next_action")
        if vstatus != "blocked":
            invalid(path, "blocked action requires verification.status=blocked")
    if status in {"executed", "verified"} and vstatus != "verified":
        invalid(path, "executed/verified action requires authoritative verified verification")
    if status == "failed" and vstatus not in {"failed", "blocked"}:
        invalid(path, "failed action requires failed or blocked verification")
    if status != "planned" and record["next_action"].strip().lower() in {"none", "n/a", "na"}:
        invalid(path, "non-planned action requires a concrete next_action")
    validate_progress(path, record["progress"], status=status, next_action=record["next_action"].strip())


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("usage: validate_execution_decision.py RECORD.json [...]")
        return 2
    try:
        for raw in argv[1:]:
            validate(Path(raw))
            print(f"VALID {raw}")
    except ValueError as exc:
        print(f"INVALID: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

    if not isinstance(constraints, list) or not constraints: invalid(path, "constraints must be a non-empty list")
    if any(not isinstance(item, str) or not item.strip() for item in constraints): invalid(path, "constraints must contain only non-empty strings")
    evidence = record["evidence"]
    if not isinstance(evidence, list) or not evidence: invalid(path, "evidence must be a non-empty list")
    for index, item in enumerate(evidence):
        if not isinstance(item, dict) or not {"type", "ref", "what"} <= item.keys(): invalid(path, f"evidence[{index}] requires type, ref, and what")
        for field in ("type", "ref", "what"):
            required_text(path, item[field], f"evidence[{index}].{field}")
    for field in ("decision", "rationale", "actual_work"):
        if PASSIVE_SUBSTITUTES.search(record[field]): invalid(path, f"{field} substitutes reporting or preparation for execution")
    verification = record["verification"]
    if not isinstance(verification, dict) or verification.get("status") not in VERIFY: invalid(path, "verification.status is invalid")
    for field in ("method", "result"):
        required_text(path, verification.get(field), f"verification.{field}")
    persistence = record["persistence"]
    if not isinstance(persistence, dict) or not PERSISTENCE <= persistence.keys(): invalid(path, "persistence requires detailed_record, machine_record, append_only_record, and source_or_backlog")
    for field in PERSISTENCE: required_text(path, persistence[field], f"persistence.{field}")
    status, vstatus = record["action_status"], verification["status"]
    if status == "planned" and vstatus not in {"not_run", "blocked"}: invalid(path, "planned action cannot claim completed verification")
    if status == "blocked":
        blocker = record.get("blocker")
        if not isinstance(blocker, str) or not blocker.strip(): invalid(path, "blocked action requires blocker")
        if any(label not in blocker.lower() for label in BLOCKER_LABELS): invalid(path, "blocker must state constraint, nearest_workable_path, unchanged_state, and next_action")
        if vstatus != "blocked": invalid(path, "blocked action requires verification.status=blocked")
    if status in {"executed", "verified"} and vstatus != "verified": invalid(path, "executed/verified action requires authoritative verified verification")
    if status == "failed" and vstatus not in {"failed", "blocked"}: invalid(path, "failed action requires failed or blocked verification")
    if status != "planned" and record["next_action"].strip().lower() in {"none", "n/a", "na"}: invalid(path, "non-planned action requires a concrete next_action")

def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("usage: validate_execution_decision.py RECORD.json [...]")
        return 2
    try:
        for raw in argv[1:]: validate(Path(raw)); print(f"VALID {raw}")
    except ValueError as exc:
        print(f"INVALID: {exc}", file=sys.stderr); return 1
    return 0

if __name__ == "__main__": raise SystemExit(main(sys.argv))
