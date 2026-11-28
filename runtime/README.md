# AKOS Runtime Core v0.3.0

The runtime is the executable trust pipeline beneath the AKOS governance repository. It converts raw inputs into deterministic AKOS objects while preserving provenance, verification status, quarantine boundaries, hashes, and review state.

## Boundary

The repository root remains the APEX LOGIC architecture and governance layer. `runtime/` is an implementation layer governed by those contracts.

The runtime does **not** decide that a claim is true merely because a caller labels it verified or supplies a syntactically immutable pointer. Promotion to `verified_record` (`PROMOTE` / `L3`) requires:

1. An eligible `sourceClass` (`authenticated_repository` or `primary_record`) with an immutable source pointer, **and**
2. Cryptographic or authoritative verification proof via either:
   - a server-configured **Trusted Source Adapter (`SourceVerificationAdapter`)** confirming source identity and exact normalized content SHA-256 (plus `#sha256:` byte/content digest match on `primary_record` pointers), or
   - an **Authenticated Verification Receipt (`verificationReceipt`)** verified in constant time via HMAC-SHA256 against a server-held `AKOS_VERIFICATION_SECRET` (`options.verificationSecret`).

Caller-supplied `verificationStatus: "verified_record"` without trusted adapter or HMAC receipt proof is downgraded to `user_assertion` (or `unresolved` when the pointer is mutable/malformed), routed to `MANUAL_REVIEW` (`L2`), recorded with `G4_verification_authority` in `gatesFailed`, and denied court-facing artifact generation.

## Active Pistons

| Piston | Responsibility |
|---|---|
| M2 | Recursive secret detection, allowlisted metadata redaction, and quarantine |
| M3 | Unicode/text normalization and deterministic identity |
| M4 | Verification authority enforcement and provenance gates |
| M6 | Atomic contradiction-edge generation |
| M7 | Deterministic evidence-manifest roots |
| M8 | Markdown/JSON artifact twins with court-facing guard |
| M11 | Health surface and structured runtime status |

## Requirements

- Node.js 24 LTS
- npm 11

## Local Validation

```bash
npm ci --ignore-scripts --no-audit --no-fund
npm run ci
```

`npm run ci` executes strict type checking, the Node-native integration suite, and the production build.

## Start

```bash
AKOS_RUNTIME_API_KEY="<token>" npm --workspace @glaciereq/akos-runtime start
```

Development mode:

```bash
AKOS_RUNTIME_API_KEY="<token>" npm --workspace @glaciereq/akos-runtime run dev
```

Default bind address: `127.0.0.1` (`HOST` overrides; `runtime/Dockerfile` sets `ENV HOST=0.0.0.0` explicitly for container networking).  
Default port: `8787` (`PORT` overrides).

## HTTP API

### `GET /health`

Public readiness probe returning runtime identity, version, and active-piston count.

### `GET /pistons`

Returns the executable piston registry.

### `POST /execute`

Requires constant-time API key authentication via `Authorization: Bearer <token>` or `x-akos-api-key: <token>` matched against `AKOS_RUNTIME_API_KEY` (or `createAkosServer({ apiKey })`).

- Returns `503 Service Unavailable` (`{ "error": "runtime_auth_unconfigured" }`) if no runtime API key is configured.
- Returns `401 Unauthorized` (`{ "error": "unauthorized" }`) before parsing the request body when credentials are missing or invalid.
- Returns `422 Unprocessable Entity` (`{ "error": "court_facing_requires_verified_record", ... }`) when `courtFacing: true` is requested without verified source authority.
- Maximum request body: 1 MiB (`413` on overflow).

## Input & Verification Receipt Contract

```json
{
  "title": "Committed source",
  "content": "Repository-backed content",
  "sourcePointer": "github:GlacierEQ/AKOS@0123456789abcdef0123456789abcdef01234567:runtime/src/index.ts",
  "sourceClass": "authenticated_repository",
  "verificationStatus": "verified_record",
  "verificationReceipt": {
    "verifierId": "akos-ci-verifier",
    "sourceClass": "authenticated_repository",
    "sourcePointer": "github:GlacierEQ/AKOS@0123456789abcdef0123456789abcdef01234567:runtime/src/index.ts",
    "contentSha256": "<64-hex-sha256-of-normalized-content>",
    "issuedAt": "2026-11-28T00:00:00Z",
    "signature": "<64-hex-hmac-sha256>"
  },
  "objectType": "system_architecture",
  "actors": ["GlacierEQ"],
  "tags": ["runtime"],
  "courtFacing": false
}
```

### Recursive Secret Quarantine

Every string across `PipelineInput` (including `title`, `content`, `sourcePointer`, `objectType`, `caseId`, `eventDate`, `actors`, `tags`, and `verificationReceipt`) is recursively scanned for credentials and key material. Quarantined inputs return a redacted envelope (`actors: []`, `tags: []`, `caseId`/`eventDate` omitted, `objectType` restricted to safe allowlisted tokens or `quarantined_object`, and hashed `secretFingerprints` only).

### Immutable source-pointer formats

Authenticated repository object:

```text
github:<owner>/<repo>@<40-character-commit-sha>:<path>
```

Primary record object:

```text
court:<case-or-record-pointer>#sha256:<64-character-sha256>
evidence:<evidence-pointer>#sha256:<64-character-sha256>
sha256:<64-character-sha256>
```

## Dispositions

| Disposition | Meaning |
|---|---|
| `PROMOTE` | Immutable source + cryptographic/adapter verification authority passed |
| `MANUAL_REVIEW` | Classified or unverified assertion held for review (`artifactTwin: null` on `/execute`) |
| `QUARANTINE` | Secret-bearing input isolated with redacted metadata envelope |
| `DEDUPLICATE` | Reserved for storage-layer duplicate reconciliation |
| `READ_ONLY_ALIAS` | Reserved for legacy-source preservation |

## Docker

```bash
docker build -f runtime/Dockerfile -t akos-runtime:0.3.0 .
docker run --rm -e AKOS_RUNTIME_API_KEY="<token>" -p 8787:8787 akos-runtime:0.3.0
```

## Current Scope & License Note

Package metadata in `pyproject.toml` declares `MIT` for the Python `akos-operational-cognition` package, while repository-wide root licensing remains governed by the machine-mesh provenance notice in `README.md`. External GitHub, Supabase, Notion, and memory connectors remain separate adapters and must not be reported as live until configured and directly observed.
