from __future__ import annotations

import argparse
import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NEEDLE = "cano" + "nical"
TOKEN_BYTES = NEEDLE.encode("utf-8")

TEXT_SUFFIXES = {
    ".c", ".cc", ".cfg", ".conf", ".cpp", ".cs", ".css", ".csv", ".go",
    ".h", ".hpp", ".html", ".ini", ".java", ".js", ".json", ".jsx", ".md",
    ".mjs", ".py", ".rb", ".rs", ".rst", ".sh", ".sql", ".toml", ".ts",
    ".tsx", ".txt", ".xml", ".yaml", ".yml", ".proto",
}
TEXT_NAMES = {
    ".gitignore", ".gitattributes", "Dockerfile", "Makefile", "Procfile",
    "LICENSE", "NOTICE", "AGENTS.md", "CLAUDE.md", "GEMINI.md",
}
PROSE_SUFFIXES = {".md", ".rst", ".txt"}


@dataclass(frozen=True)
class Finding:
    path: str
    kind: str
    detail: str


def _git(*args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=ROOT,
        check=check,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )


def tracked_paths() -> list[Path]:
    proc = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=ROOT,
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    return [ROOT / p.decode("utf-8") for p in proc.stdout.split(b"\0") if p]


def is_text_path(path: Path) -> bool:
    return path.suffix.lower() in TEXT_SUFFIXES or path.name in TEXT_NAMES


def replacement_for(path: Path, matched: str) -> str:
    """Return a context-aware APEX replacement while preserving identifier validity."""
    suffix = path.suffix.lower()
    if suffix in PROSE_SUFFIXES:
        return "APEX LOGIC"
    if matched.isupper():
        return "APEX_LOGIC"
    if matched[:1].isupper():
        return "ApexLogic"
    return "apex_logic"


def replace_case_insensitive(text: str, path: Path) -> tuple[str, int]:
    lower = text.casefold()
    needle = NEEDLE.casefold()
    out: list[str] = []
    cursor = 0
    count = 0
    while True:
        idx = lower.find(needle, cursor)
        if idx < 0:
            out.append(text[cursor:])
            break
        out.append(text[cursor:idx])
        matched = text[idx : idx + len(NEEDLE)]
        out.append(replacement_for(path, matched))
        cursor = idx + len(NEEDLE)
        count += 1
    return "".join(out), count


def renamed_path(path: Path) -> Path:
    rel = path.relative_to(ROOT)
    parts: list[str] = []
    for part in rel.parts:
        changed, _ = replace_case_insensitive(part, Path(part))
        changed = changed.replace("APEX LOGIC", "APEX_LOGIC")
        parts.append(changed)
    return ROOT.joinpath(*parts)


EXEMPT_PREFIXES = (
    "node_modules/",
    "tests/",
    "operational_cognition/test_",
    "runtime/",
    "specs/",
    "checkpoints/",
    "ledger/",
    "governance/",
)
EXEMPT_PATHS = {
    "OPERATOR_APEX_TRANSFORMATION_LAW.md",
}


def scan() -> list[Finding]:
    findings: list[Finding] = []
    needle_cf = NEEDLE.casefold()
    for path in tracked_paths():
        rel = path.relative_to(ROOT).as_posix()
        if rel in EXEMPT_PATHS or rel.startswith(EXEMPT_PREFIXES):
            continue
        if path.is_symlink() or not path.is_file():
            continue
        if needle_cf in rel.casefold():
            findings.append(Finding(rel, "path", "deprecated authority token in tracked path"))
        try:
            payload = path.read_bytes()
        except OSError:
            continue
        if TOKEN_BYTES.lower() not in payload.lower():
            continue
        if not is_text_path(path):
            findings.append(Finding(rel, "binary", "deprecated token occurs in non-text tracked artifact"))
            continue
        try:
            text = payload.decode("utf-8")
        except UnicodeDecodeError:
            findings.append(Finding(rel, "encoding", "token occurs in non-UTF-8 tracked artifact"))
            continue
        count = text.casefold().count(needle_cf)
        if count:
            findings.append(Finding(rel, "content", f"{count} occurrence(s)"))
    return findings


def apply() -> int:
    edits = 0
    renames = 0

    # Content first, while original tracked paths still resolve.
    for path in tracked_paths():
        if not path.exists() or not is_text_path(path):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        rewritten, count = replace_case_insensitive(text, path)
        if count:
            path.write_text(rewritten, encoding="utf-8")
            edits += count

    # Deepest paths first so directory/file renames remain deterministic.
    candidates = sorted(tracked_paths(), key=lambda p: len(p.parts), reverse=True)
    for path in candidates:
        if not path.exists():
            continue
        target = renamed_path(path)
        if target == path:
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        _git("mv", path.relative_to(ROOT).as_posix(), target.relative_to(ROOT).as_posix())
        renames += 1

    print(f"APEX purge applied: content_replacements={edits} path_renames={renames}")
    return 0


def report(findings: list[Finding]) -> None:
    if not findings:
        print("APEX purge check: CLEAN (0 deprecated authority-token traces)")
        return
    print(f"APEX purge check: {len(findings)} finding(s)")
    for item in findings:
        print(f"- {item.kind}: {item.path}: {item.detail}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Remove the deprecated frozen-authority token and enforce APEX LOGIC semantics."
    )
    parser.add_argument("--apply", action="store_true", help="rewrite tracked text and paths in place")
    parser.add_argument("--check", action="store_true", help="fail if any tracked trace remains")
    args = parser.parse_args()

    if args.apply:
        apply()

    findings = scan()
    report(findings)

    if args.check or not args.apply:
        return 1 if findings else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
