# AKOS-LAW-022 — Verification Non-Sovereignty and Fault-Tolerant Progress

**Status:** Active  
**Effective:** 2026-08-29  
**Scope:** AKOS verification, checkpoints, providers, projections, CI, receipts, memory, topology, and runtime health

## Purpose

Verification exists to tell the truth about state and to improve execution. It does not acquire project authority merely because a check can fail.

This law closes a recurring failure mode:

```text
useful verifier
→ promoted to acceptance gate
→ promoted to global liveness dependency
→ failed optional surface blocks unrelated work
→ proof machinery becomes the mission
```

That inversion is prohibited.

## Core law

```text
CHECKPOINT = OBSERVATION + EVIDENCE + REPAIR SIGNAL
CHECKPOINT != PROJECT AUTHORITY
CHECKPOINT != GLOBAL VETO
```

A failed check may block a **specific operation** only when all of the following are true:

1. the failed dependency is actually required for that specific operation;
2. no valid alternate route exists;
3. meaningful route discovery has been performed;
4. continuing would make the requested operation materially false, unsafe, irreversible, or unverifiable;
5. the exact dependency and a resumable repair action are named.

Otherwise the correct state is `DEGRADED`, not `BLOCKED`.

## Provider law

Independent providers are independent failure domains.

For providers A, B, and C:

```text
A succeeds
B fails
C succeeds
```

the aggregate state is normally:

```text
EXECUTION = ACTIVE or DEGRADED
SUCCESSFUL STATE = PRESERVED
B = REPAIR REQUIRED
GLOBAL VETO = FALSE
```

It is not automatically:

```text
SYSTEM FAILED
DEPLOYMENT PROHIBITED
ALL WORK STOPPED
```

Provider unanimity may be required only when the Operator explicitly makes unanimity part of the specific operation or when the underlying protocol genuinely requires atomic quorum semantics.

A provider must never become a global dependency merely because it appears in a verifier, manifest, topology projection, README, CI workflow, or previous assistant output.

## Canonical and derivative truth

Canonical persistence and derivative indexing are distinct jobs.

Canonical stores may use byte-for-byte content digests and readback to prove preservation.

Semantic systems may legitimately transform input through:

- normalization;
- chunking;
- extraction;
- graph construction;
- embeddings;
- summaries;
- metadata enrichment;
- provider-native serialization.

Therefore exact submitted-byte SHA-256 equality is not a universal semantic-provider success criterion.

Provider verification must be appropriate to the provider's contract.

## Completion versus continuation

Failure to prove `COMPLETE` does not mean execution must stop.

```text
NOT COMPLETE
+ SAFE VALID ADVANCE EXISTS
= CONTINUE EXECUTING
```

A completion predicate is a truth constraint on the completion label. It is not automatically a precondition for every next action.

When proof exposes a deficiency:

```text
OBSERVE
→ CLASSIFY
→ PRESERVE VERIFIED SUCCESS
→ ROUTE
→ REPAIR
→ REVERIFY
→ RECONCILE
→ CONTINUE
```

## Topology and projections

Topology, role maps, manifests, receipts, and architecture snapshots are observations or routing aids unless explicitly grounded in current Operator direction.

Missing or stale topology means:

```text
DISCOVER IN PARALLEL WITH REVERSIBLE PROGRESS
```

not:

```text
NO TOPOLOGY PROJECTION
→ NO ENGINEERING ALLOWED
```

A topology snapshot may constrain a factual claim about what is known. It may not manufacture ownership, hierarchy, disposition, or project authority.

## Runtime contract

AKOS runtime components that evaluate checkpoints SHOULD expose:

- `execution_state`: ACTIVE | DEGRADED | BLOCKED;
- `failed_dependencies`;
- `alternate_route_available`;
- `global_veto: false` unless specifically justified;
- `repair_actions`;
- `evidence`;
- `scope` of the failed proof.

`BLOCKED` must be scoped to the requested operation and must name the exact dependency.

## Anti-regression invariants

The following are forbidden unless explicitly required by the Operator or the real underlying protocol:

- making all configured providers mandatory for every operation;
- treating any-provider failure as global system failure;
- treating missing optional telemetry as absence of execution capability;
- requiring a projection/manifest before reversible work may begin;
- treating a failed completion proof as a command to stop all advancement;
- allowing machine-generated promotion, maturity, or topology state to override Operator direction;
- replacing a capable federated system with a smaller system merely to make proof easier.

## Recovery compatibility

Existing fields named `gate`, `promotion`, `authority`, `canonical`, `selected`, or `verified_complete` may be retained for backward compatibility.

Their names do not define their authority.

Current semantics must be explicit, scoped, and subordinate to Operator intent and real protocol requirements.

## One-line law

**Measure aggressively. Fail truth claims closed. Keep valid execution open. Route around optional failure. Repair what is degraded. Never let the verifier become the ruler.**
