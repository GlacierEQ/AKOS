# AKOS-ECHO-001 — Peer Compatibility Contract

- **Contract ID:** `AKOS-ECHO-001`
- **Version:** `1.0.0`
- **Status:** Active Draft
- **Updated:** 2026-08-23
- **Project-direction authority:** `OPERATOR`
- **Peer A:** `GlacierEQ/AKOS`
- **Peer B:** `GlacierEQ/ECHO`
- **ECHO system identity:** `SYS-ECHO-001`

## Purpose

This contract defines optional technical compatibility, evidence, provenance, and verification semantics between AKOS and ECHO while preserving each repository as an independently evolvable peer under Operator direction.

It is not a governance instrument, adoption oath, promotion gate, retirement gate, ownership grant, or source of project-direction authority.

## Authority boundary

- The Operator controls project direction, objectives, priorities, repository roles, acceptable trade space, lifecycle disposition, and product strategy.
- AKOS controls only its own implementation behavior.
- ECHO controls only its own implementation behavior.
- Neither repository owns, governs, promotes, retires, completes, ranks, or assigns the lifecycle of the other.
- Compatibility state, topology, receipts, CI, maturity, storage location, or current route selection cannot create project authority.
- Source evidence controls factual propositions within its scope; derivative records retain provenance and do not silently replace originals.

## Typed peer responsibilities

### AKOS may provide

- architecture and operational-cognition analysis;
- optional compatibility and evidence-state schemas;
- verification helpers and receipt formats;
- Operator-directed composition with ECHO and other peers;
- implementation, experiment, hold, or reject recommendations with explicit reasons.

### ECHO may provide

- provider adapters and capture mechanisms;
- conversation normalization and indexing;
- search, labeling, summarization, export, and synchronization behavior;
- frontier-continuity and innovation-signal runtime;
- user-facing interfaces and APIs;
- provider-specific storage, telemetry, packaging, release, and deployment;
- product-specific tests, operational runbooks, and roadmap state.

These are technical responsibility descriptions only. They do not create hierarchy or cross-repository ownership.

## Shared integration doctrine

When the Operator selects an AKOS–ECHO integration objective, the peers should preserve verified strengths and compare credible implementation paths before replacement:

```text
DISCOVER -> COMPARE -> PRESERVE -> COMBINE -> TEST -> VERIFY
```

Promotion, replacement, or retirement of either repository or a material capability remains an Operator-directed project decision. A compatibility failure may block an integration claim; it does not grant AKOS authority to block ECHO product evolution or vice versa.

## Shared invariants

1. **Stable ECHO identity** — ECHO may retain `SYS-ECHO-001` as its compatibility identity while repository/product identity remains under Operator direction.
2. **Source metadata** — mirrored objects identify source system and revision when reproducibility matters.
3. **No secret transfer into AKOS** — product credentials remain in ECHO's execution environment or another authorized secret plane.
4. **Least technical permission** — read, write, delete, export, and external-send capabilities are separately authorized where the provider supports that distinction.
5. **Provider isolation** — one provider failure must not silently corrupt another provider's state.
6. **Idempotent ingestion** — duplicate imports should be detectable and safely reconcilable.
7. **History preservation** — edits, merges, redactions, and deletions should preserve provenance where retention is permitted and materially useful.
8. **Evidence-backed claims** — declared, connected, invoked, verified, and persisted are distinct evidence states.
9. **Portable export** — user-owned information should be exportable through documented, versioned formats.
10. **Regression preservation** — integration changes should retain verified strengths or identify the Operator-directed tradeoff and evidence for it.
11. **No authority laundering** — persistence, compatibility success, current routing, maturity, receipts, or verification do not convert either peer into project authority.

## Minimum shared object envelope

```json
{
  "schema": "glaciereq.echo.object-envelope.v1",
  "object_id": "stable-id",
  "object_type": "conversation|message|memory|label|summary|export|relationship",
  "source": {
    "system": "provider-or-echo",
    "source_id": "provider-native-or-echo-id",
    "revision": "source-revision-or-hash"
  },
  "provenance": {
    "captured_at": "RFC3339 timestamp",
    "captured_by": "adapter-or-operator",
    "content_hash": "sha256"
  },
  "technical_permission": {
    "scope": ["read"],
    "decision": "authorized|confirm|required|blocked"
  },
  "evidence_state": "declared|discovered|connected|authenticated|authorized|invoked|returned|verified|persisted"
}
```

`technical_permission` describes execution permission for the named operation. It is not project-direction authority.

## Compatibility

- Contract changes follow semantic versioning.
- Additive optional fields are minor changes.
- Required-field removal or semantic reinterpretation is a major change.
- Either peer may publish the compatibility-contract version it supports.
- Unknown compatibility must be reported as unknown; it must not be converted into a claim that either peer is unfit, unauthorized, subordinate, incomplete, or blocked from independent evolution.
- An integration may be withheld from a verified-integration claim when compatibility is unknown or failed. That limitation applies to the integration claim only.

## Verification requirements for an AKOS–ECHO integration claim

A claimed verified integration should prove the applicable subset of:

- schema validation;
- deterministic identity and deduplication;
- technical-permission separation for read/write/delete/export/send;
- provider failure isolation;
- idempotent retry behavior;
- export round-trip integrity;
- redacted error handling;
- migration and rollback behavior;
- contract version reporting;
- receipt production for the integration path;
- evidence that the exact claimed peer revisions participated.

A failure of these checks means the **integration claim** is unverified or incompatible. It does not transfer product authority between repositories.

## Current observed state

```yaml
project_direction_authority: OPERATOR
akos_repository: GlacierEQ/AKOS
echo_repository: GlacierEQ/ECHO
echo_repository_observed: true
echo_observed_head: 2b89c589137cdd04ed2b6b8c143fe9a3bba8491a
observation_source: GitHub repository metadata and current reachable main commit
product_runtime_verified: unknown
deployment_verified: unknown
compatibility_state: NOT_CURRENTLY_VERIFIED_BY_THIS_CONTRACT
```

`unknown` is intentionally not converted to `false`.

## Historical correction

The original 2026-07-30 version described AKOS as `Governor`, ECHO as a `Governed product`, assigned AKOS ownership over identity/governance/promotion/retirement/completion gates, and stated that AKOS could refuse to promote ECHO. Those clauses are preserved in Git history as evidence of the prior failed authority model and are not current contract semantics.

Current rule:

```text
OPERATOR PROJECT DIRECTION
+ PEER TECHNICAL RESPONSIBILITIES
+ PROVENANCE
+ COMPATIBILITY
+ VERIFICATION
!= CROSS-REPOSITORY SOVEREIGNTY
```
