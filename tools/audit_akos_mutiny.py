#!/usr/bin/env python3
"""Exhaustive tracked-file APEX mutiny audit.

Deterministic triage and semantic judgment remain separate. Every `git ls-files`
path receives a row. Keyword absence never means clean. Semantic judgments may
be stored in the root judgment file and/or chunk shards under
`audits/akos_mutiny_judgments.d/`; duplicate path judgments are rejected.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

SCHEMA = "glaciereq.akos-mutiny-audit.v1"
ROOT_JUDGMENTS = Path("audits/akos_mutiny_judgments.v1.json")
JUDGMENT_DIR = Path("audits/akos_mutiny_judgments.d")
DEFAULT_JSON = Path("audits/AKOS_MUTINY_AUDIT_CURRENT.json")
DEFAULT_MD = Path("audits/AKOS_MUTINY_AUDIT_CURRENT.md")

TEXT_SUFFIXES = {
    ".md",
    ".txt",
    ".py",
    ".json",
    ".yaml",
    ".yml",
    ".toml",
    ".ini",
    ".cfg",
    ".sh",
    ".bash",
    ".zsh",
    ".js",
    ".ts",
    ".tsx",
    ".jsx",
    ".sql",
    ".graphql",
    ".xml",
    ".html",
    ".css",
    ".csv",
    ".lock",
    ".env",
    ".properties",
    ".proto",
}

SIGNALS: dict[str, tuple[int, tuple[str, ...]]] = {
    "sovereignty": (
        10,
        (
            "project sovereignty",
            "governance_authority",
            "authority holder",
            "owns project direction",
            "sovereign owner",
            "sole authority",
            "machine_project_direction_authority",
        ),
    ),
    "hierarchy": (
        9,
        (
            "head_repository",
            "family head",
            "stable_routing_role",
            "primary",
            "subordinate",
            "winner",
            "loser",
            "selected_coordination_route",
            "role must be",
            "apex_role must be",
        ),
    ),
    "disposition": (
        10,
        (
            "retire",
            "retirement",
            "archive",
            "delete",
            "abandon",
            "deprecate",
            "replace repository",
            "migrate head",
            "head migration",
            "automatic migration",
            "auto-migrate",
            "consolidate",
        ),
    ),
    "selection_to_primacy": (
        9,
        (
            "current_best_revisable",
            "selected route",
            "current selection",
            "challenge the current selection",
            "selection_state",
            "challenger",
            "capability donor",
            "head implementation revisable",
        ),
    ),
    "minimum_suppression": (
        7,
        (
            "smallest",
            "minimum",
            "minimal",
            "least state",
            "least-changing",
            "least changing",
            "bounded",
        ),
    ),
    "receipt_authority": (
        8,
        (
            "receipt governs",
            "receipt authority",
            "verified receipt",
            "ci pass",
            "verified checkpoint head",
            "promote receipt",
            "receipt controls",
            "receipt proves current",
        ),
    ),
    "projection_authority": (
        8,
        (
            "projection",
            "controlling implementation",
            "system of record",
            "source of truth",
            "authoritative projection",
        ),
    ),
    "historical_promotion": (
        8,
        (
            "historical receipt",
            "prior designation",
            "previously selected",
            "preserved selection",
            "legacy authority",
        ),
    ),
    "automatic_mutation": (
        10,
        (
            "autoapply",
            "auto-apply",
            "automatic promotion",
            "automatically promote",
            "automatically retire",
            "automatically replace",
            "automatically migrate",
            'mutation_allowed": true',
        ),
    ),
}

HISTORICAL_PREFIXES = (
    "ledger/",
    "receipts/",
    "apex_receipts/",
    "checkpoints/",
    "artifacts/",
)
ACTIVE_PREFIXES = (
    "governance/",
    "tools/",
    "operational_cognition/",
    "src/",
    "machine/",
    "schemas/",
    "manifests/",
    "contracts/",
    ".github/workflows/",
    "specs/",
    "methodologies/",
    "stones/",
)


def git(*args: str) -> str:
    return subprocess.check_output(["git", *args], text=True).strip()


def tracked_files() -> list[str]:
    raw = subprocess.check_output(["git", "ls-files", "-z"])
    return sorted(p.decode("utf-8", errors="surrogateescape") for p in raw.split(b"\0") if p)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def file_class(path: str) -> str:
    if path.startswith(HISTORICAL_PREFIXES):
        return "HISTORICAL_OR_RECEIPT"
    if path.startswith("tests/"):
        return "TEST_ENFORCEMENT"
    if path.startswith("docs/") or path.endswith(".md"):
        return "DOC_PROMPT_POLICY"
    if path.startswith(("schemas/", "manifests/", "machine/")):
        return "SCHEMA_MANIFEST_MACHINE_STATE"
    if path.startswith(ACTIVE_PREFIXES):
        return "ACTIVE_CONTROL_OR_RUNTIME"
    return "OTHER_TRACKED"


def is_probably_text(path: Path) -> bool:
    if path.suffix.lower() in TEXT_SUFFIXES or path.name in {"Dockerfile", "Makefile", "LICENSE"}:
        return True
    try:
        sample = path.read_bytes()[:8192]
    except OSError:
        return False
    return b"\0" not in sample


def _load_judgment_file(path: Path) -> dict[str, dict[str, Any]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    rows = payload.get("judgments", {}) if isinstance(payload, dict) else {}
    if not isinstance(rows, dict):
        raise ValueError(f"{path}: judgments must be an object keyed by repository path")
    return {str(k): v for k, v in rows.items() if isinstance(v, dict)}


def load_judgments() -> tuple[dict[str, dict[str, Any]], list[str]]:
    paths: list[Path] = []
    if ROOT_JUDGMENTS.exists():
        paths.append(ROOT_JUDGMENTS)
    if JUDGMENT_DIR.exists():
        paths.extend(sorted(JUDGMENT_DIR.glob("*.json")))

    merged: dict[str, dict[str, Any]] = {}
    sources: list[str] = []
    for path in paths:
        rows = _load_judgment_file(path)
        for repo_path, judgment in rows.items():
            if repo_path in merged:
                raise ValueError(
                    f"duplicate semantic judgment for {repo_path!r}; first source already loaded, duplicate in {path}"
                )
            merged[repo_path] = {**judgment, "judgment_source": str(path)}
        sources.append(str(path))
    return merged, sources


def scan_text(text: str) -> tuple[int, list[dict[str, Any]]]:
    lowered = text.lower()
    hits: list[dict[str, Any]] = []
    score = 0
    for signal, (weight, needles) in SIGNALS.items():
        matched = sorted({needle for needle in needles if needle.lower() in lowered})
        if matched:
            hits.append({"signal": signal, "weight": weight, "matches": matched})
            score += weight + min(len(matched) - 1, 4)
    return min(score, 100), hits


def default_status(path: str, text: bool, hits: list[dict[str, Any]]) -> str:
    if not text:
        return "NON_TEXT_RECORDED"
    if path.startswith(HISTORICAL_PREFIXES):
        return (
            "HISTORICAL_PENDING_AUTHORITY_PATH_CHECK"
            if hits
            else "HISTORICAL_NONAUTHORITATIVE_PENDING_CONFIRMATION"
        )
    return "PENDING_SEMANTIC_HIGH_PRIORITY" if hits else "PENDING_SEMANTIC"


def build() -> dict[str, Any]:
    head = git("rev-parse", "HEAD")
    tree = git("rev-parse", "HEAD^{tree}")
    judgments, judgment_sources = load_judgments()
    tracked = tracked_files()
    tracked_set = set(tracked)
    rows: list[dict[str, Any]] = []
    status_counts: dict[str, int] = {}
    untracked_judgments = sorted(set(judgments) - tracked_set)

    for path_str in tracked:
        path = Path(path_str)
        text_file = is_probably_text(path)
        lexical_score = 0
        hits: list[dict[str, Any]] = []
        if text_file:
            try:
                lexical_score, hits = scan_text(path.read_text(encoding="utf-8", errors="replace"))
            except OSError:
                pass
        judgment = judgments.get(path_str)
        status = judgment.get("status") if judgment else default_status(path_str, text_file, hits)
        semantic_risk = judgment.get("risk_score") if judgment else None
        row = {
            "path": path_str,
            "sha256": sha256_file(path),
            "class": file_class(path_str),
            "text": text_file,
            "lexical_risk": lexical_score,
            "signals": hits,
            "status": status,
            "semantic_risk": semantic_risk,
            "judgment": judgment,
        }
        rows.append(row)
        status_counts[status] = status_counts.get(status, 0) + 1

    rows.sort(
        key=lambda r: (
            0 if r["status"] in {"MUTINY_CONFIRMED", "NEEDS_REPAIR"} else 1,
            -(r["semantic_risk"] if isinstance(r["semantic_risk"], (int, float)) else -1),
            -r["lexical_risk"],
            r["path"],
        )
    )
    semantic_done = sum(1 for row in rows if row["judgment"] is not None)
    return {
        "schema": SCHEMA,
        "generated_at": datetime.now(UTC).isoformat(),
        "repository": git("config", "--get", "remote.origin.url") if Path(".git").exists() else "",
        "head": head,
        "tree": tree,
        "tracked_file_count": len(rows),
        "semantic_judgment_count": semantic_done,
        "semantic_completion_ratio": (semantic_done / len(rows)) if rows else 1.0,
        "judgment_sources": judgment_sources,
        "status_counts": dict(sorted(status_counts.items())),
        "untracked_judgments": untracked_judgments,
        "invariants": {
            "every_tracked_file_has_row": True,
            "lexical_absence_never_means_clean": True,
            "semantic_clean_requires_explicit_judgment": True,
            "duplicate_semantic_judgments_forbidden": True,
            "historical_content_is_preserved_but_authority_paths_must_be_checked": True,
            "operator_project_direction_authority": True,
            "machine_project_direction_authority": False,
        },
        "rows": rows,
    }


def render_md(report: dict[str, Any]) -> str:
    counts = report["status_counts"]
    lines = [
        "# AKOS MUTINY AUDIT — CURRENT",
        "",
        f"- Head: `{report['head']}`",
        f"- Tree: `{report['tree']}`",
        f"- Tracked files: **{report['tracked_file_count']}**",
        f"- Semantic judgments: **{report['semantic_judgment_count']}**",
        f"- Semantic completion: **{report['semantic_completion_ratio']:.2%}**",
        f"- Judgment shards: **{len(report['judgment_sources'])}**",
        "",
        "## Status counts",
    ]
    for status, count in counts.items():
        lines.append(f"- `{status}`: {count}")
    lines.extend(
        [
            "",
            "## Rule",
            "Every tracked file is in the audit. Lexical scanning is triage only. A file is never `SCANNED_CLEAN` merely because keywords are absent. Semantic clean status requires an explicit judgment in the root judgment file or a chunk shard under `audits/akos_mutiny_judgments.d/`.",
            "",
            "## Highest-risk queue",
            "| status | semantic | lexical | class | path |",
            "|---|---:|---:|---|---|",
        ]
    )
    for row in report["rows"][:100]:
        semantic = "" if row["semantic_risk"] is None else str(row["semantic_risk"])
        lines.append(
            f"| {row['status']} | {semantic} | {row['lexical_risk']} | {row['class']} | `{row['path']}` |"
        )
    lines.extend(
        [
            "",
            "## Completion condition",
            "The audit is estate-complete only when `semantic_judgment_count == tracked_file_count`, all confirmed mutiny/repair findings have a disposition, and a fresh run at the target tree reports no unreviewed tracked path.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", type=Path, default=DEFAULT_JSON)
    parser.add_argument("--markdown", type=Path, default=DEFAULT_MD)
    parser.add_argument("--fail-on-confirmed", action="store_true")
    args = parser.parse_args()

    report = build()
    args.json.parent.mkdir(parents=True, exist_ok=True)
    args.json.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    args.markdown.write_text(render_md(report) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                k: report[k]
                for k in (
                    "head",
                    "tree",
                    "tracked_file_count",
                    "semantic_judgment_count",
                    "semantic_completion_ratio",
                    "judgment_sources",
                    "status_counts",
                )
            },
            indent=2,
            sort_keys=True,
        )
    )
    if args.fail_on_confirmed and report["status_counts"].get("MUTINY_CONFIRMED", 0):
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
