# Dependabot triage — urllib3 alerts #2, #3, #4 (2026-10-25)

Source: `gh api repos/GlacierEQ/AKOS/dependabot/alerts`, queried 2026-10-25.
Repo HEAD at triage time: `51f975d` (`test(akos): reconcile 9 stale tests …`).
Fix landed in: branch `fix/dependabot-urllib3-2.8.0`, fast-forward merged to main
after green local verification (merge commit: `git log --oneline --grep=dependabot`).

## Alerts

| # | Package | Severity | CVE | GHSA | Vulnerable range | Fixed in |
|---|---------|----------|-----|------|------------------|----------|
| 2 | urllib3 (pip) | medium | CVE-2026-97688 | GHSA-gh4c-6fx4-qh6g | >= 2.6.2, < 2.8.0 | 2.8.0 |
| 3 | urllib3 (pip) | high | CVE-2026-97687 | GHSA-8988-9cw3-xx77 | >= 1.26.0, < 2.8.0 | 2.8.0 |
| 4 | urllib3 (pip) | high | CVE-2026-97689 | GHSA-vxq7-64xx-v4gw | >= 1.10.3, < 2.8.0 | 2.8.0 |

Summaries:

- **CVE-2026-97689 (high):** `HTTPResponse.stream()` / `read_chunked()` buffers an
  unbounded chunk-size line into memory (memory exhaustion via malicious server).
- **CVE-2026-97687 (high):** HTTPS proxy TLS configuration may be ignored or overridden.
- **CVE-2026-97688 (medium):** Chunked Deflate streaming can enter an infinite loop.

A fourth alert, #1 (pytest, CVE-2025-71176, medium, tmpdir handling), was already
in state `fixed` at triage time — no action needed.

## Exploitability verdict: NOT EXPLOITABLE in this repo's code paths

Evidence (all verified against the tree at `51f975d`):

1. **No code imports `requests` or `urllib3`.** A repo-wide grep over `src/`,
   `scripts/`, `tools/`, `career_intelligence/`, `operational_cognition/`,
   `finisher/`, `tests/` finds zero `import requests` / `import urllib3`
   statements. The only `requests` hits are local variable names
   (`tools/extract_apex_frontier_work.py`) and English prose.
2. **urllib3 is present only as a transitive dependency** of the declared direct
   dependency `requests>=2.32,<3` (see `uv.lock`: `requests 2.34.2` →
   `urllib3 2.7.0`).
3. **All HTTP in the repo uses the standard library.** `urllib.request.urlopen`
   is the only HTTP client in the execution path:
   `operational_cognition/computer_kernel_client.py`,
   `operational_cognition/connectors/live_memory.py`, `finisher/finisher.py`.
   Stdlib `urllib` does not use urllib3, so none of the three vulnerable
   urllib3 code paths (chunked streaming, proxy TLS, chunked deflate) is
   reachable from this repo's code.
4. No chunked-response streaming, no HTTPS-proxy configuration, and no
   deflate-stream decoding exist anywhere in the repo.

So: the vulnerable package is installed (via the lock) but its vulnerable code
is never executed by anything in this repo. Risk was latent/supply-chain only,
not reachable.

## Fix applied anyway (defense in depth)

Even though not exploitable, the fix is cheap and removes the latent exposure:

- `pyproject.toml`: added a direct security floor `"urllib3>=2.8.0,<3"` with a
  comment pointing at this note, so the lock cannot regress below the patched
  version while `requests` still pulls urllib3 in.
- `uv.lock`: regenerated with `uv lock` — only change is
  `urllib3 2.7.0 -> 2.8.0` (PyPI hashes recorded in the lock). `requests`
  stays at 2.34.2; all other pins unchanged.

## Local verification (CI billing is blocked — no Actions runs since Aug 26)

Repo-prescribed proof commands (`AGENTS.md`), run locally on the fix branch
before merge:

- `python -m pytest` → 160 passed (baseline on `51f975d` was also 160 passed;
  no delta).
- `python -m ruff check .` → 361 pre-existing errors, identical before and
  after the change (this diff touches only `pyproject.toml`, `uv.lock`, and
  this note — none of which ruff lints).
- `uv lock --check` → clean after regeneration.
- `uv sync` + `uv run python -c "import urllib3"` → resolves urllib3 2.8.0
  in the synced environment.

No test, lint, or lock regression was introduced by this change.
