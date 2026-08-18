# AKOS-PROCODE-001 — Pro-Code Methodology

APEX LOGIC ID: AKOS-PROCODE-001  
Version: 0.3.0  
Status: Active Draft  
Created: 2026-07-04  
Updated: 2026-08-17  
Repository: GlacierEQ/AKOS  
Path: methodologies/pro_code/AKOS-PROCODE-001.md  
Depends On: AKOS-LAW-001, AKOS-CK-001, AKOS-COM-001, AKOS-META-001

## Purpose

Pro-Code is the AKOS engineering-quality and capability-elevation methodology.

It prevents architecture from remaining conceptual **and** prevents implementation discipline from becoming an excuse to shrink the architecture.

## Core Rule

An artifact is excellent when it materially fulfills its intended responsibility at professional quality and survives appropriate proof.

Reviewability, smallness, a “APEX LOGIC” label, clean CI, or governance conformance are not substitutes for capability.

## Gates

| Gate | Review Question |
|---|---|
| Naming | Is the artifact named clearly enough for its real role? |
| Architecture | Do boundaries and interfaces support the intended capability? |
| Capability | Does the central mechanism actually exist and materially advance the goal? |
| Preservation | Were prior useful gains and lineage preserved or improved? |
| Composition | Were complementary donors/specialists connected where useful without flattening them? |
| Failure Handling | Are material failure and recovery paths implemented? |
| Maintainability | Can a strong future maintainer understand and evolve it? |
| Authenticity | Does it honestly match its stated behavior and scope? |
| Observability | Can material runtime state and health be inspected where appropriate? |
| Documentation | Does documentation match the actual system? |
| Innovation Delta | Was a stronger feasible path ignored without reason? |
| Boundary Fitness | Are languages/runtimes/databases/tools placed where they provide real technical advantage? |
| Operational Completeness | Is the natural package/integration/deployment path complete for the checkpoint? |

## Coherent Tranche Power

The legacy “Chunk Power” name remains part of lineage, but the active method is **Coherent Tranche Power**.

A tranche is the largest coherent executable and verifiable unit justified by the architecture, authority, tools, and available parallelism.

A tranche may be one focused patch. It may also be a multi-file feature, cross-repository integration, polyglot subsystem, recovery-plus-modernization operation, or complete deployable slice. **Scope is determined by functional coherence, not an intrinsic preference for smallness.**

## Tranche Rules

1. Every tranche binds to the full OPERATOR outcome.
2. Every tranche produces a meaningful capability delta.
3. Prior gains and relevant lineage are inspected before replacement.
4. Similar systems are compared for unique and complementary value before any collapse decision.
5. The tranche includes all material functions needed for its named checkpoint.
6. Independent fronts run in parallel when their interfaces are understood.
7. Verification is proportionate to the capability claim.
8. Authorized integration/release/deployment is completed rather than left as a plan.
9. The next frontier points toward a higher ceiling, not merely another small task.

## Active Lifecycle

```text
Bind Intent
→ Reconstruct
→ Recover
→ Architect
→ Compose
→ Build
→ Exercise
→ Adversarially Verify
→ Integrate / Release / Deploy
→ Record Capability Delta
→ Expand Frontier
```

## Work Types

| Type | Purpose |
|---|---|
| architecture | define/strengthen real system boundaries and interfaces |
| implementation | complete material system behavior |
| recovery | restore useful historical or displaced capability |
| composition | connect complementary specialist systems |
| integration | establish exercised cross-system boundaries |
| proof | deterministic/adversarial/runtime validation of real behavior |
| deployment | deliver operational/package/release state |
| projection | derive recruiter/expert/AI/public views from real capability |
| research | resolve a material technical uncertainty and feed implementation |

`cleanup` is not a standalone excellence objective. Cleanup is justified only when it increases function, reliability, maintainability, security, performance, or future evolution leverage without losing useful capability.

## Elite Build Standard

Elite AKOS engineering means:

- bind OPERATOR intent;
- reconstruct current and historical capability;
- preserve unique value;
- recover displaced mechanisms;
- select the strongest coherent architecture;
- exploit fit-for-purpose technology boundaries;
- build real central mechanisms;
- connect complementary systems;
- implement material failure/recovery behavior;
- verify real execution;
- ship/package/deploy when appropriate;
- maintain truthful projections;
- preserve a high-quality continuation frontier.

## Lifecycle and “APEX LOGIC” Language

Where `APEX LOGIC` is retained for compatibility, it means an exact source or integration anchor for a named capability. It does not make sibling repositories disposable and it does not outrank OPERATOR intent.

Historical `superseded`, `retirement_ready`, or similar lifecycle labels are provenance only. Active engineering routes them to recovery/composition analysis rather than automatic disposal.

Repository/branch retirement is outside Pro-Code automatic execution and requires explicit OPERATOR authority after verified capability preservation.

## Machine Summary

```json
{
  "spec": "AKOS-PROCODE-001",
  "version": "0.3.0",
  "status": "active_draft",
  "direction": "MAXIMUM_COHERENT_ADVANCE",
  "method": "Pro-Code plus Coherent Tranche Power",
  "smallest_change_default": false,
  "minimum_viable_scope_default": false,
  "cleanup_as_primary_objective": false,
  "retirement_requires_operator_authorization": true
}
```
