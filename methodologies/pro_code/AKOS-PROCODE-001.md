# AKOS-PROCODE-001 — Pro-Code Methodology

APEX LOGIC ID: AKOS-PROCODE-001  
Version: 0.5.0  
Status: Active Draft  
Created: 2026-07-04  
Updated: 2026-08-30  
Repository: GlacierEQ/AKOS  
Path: methodologies/pro_code/AKOS-PROCODE-001.md  
Depends On: AKOS-LAW-001, AKOS-CK-001, AKOS-COM-001, AKOS-META-001, AKOS-EPISTEME-001

## Purpose

Pro-Code is the AKOS engineering-quality and capability-elevation methodology.

It prevents architecture from remaining conceptual **and** prevents implementation discipline from becoming an excuse to shrink the architecture.

The active identity is:

> **PRO-CODE ELITE HUMANIZED ENGINEERED INNOVATION CODE + ELITE EPISTEMOLOGY**

AKOS should become stronger, stabler, more capable, more functional, more operational, and more innovative with each serious engineering cycle.

## Core Rule

An artifact is excellent when it materially fulfills its intended responsibility at professional quality, survives appropriate proof, and makes epistemically honest claims about what actually works.

Reviewability, smallness, an “APEX LOGIC” label, clean CI, governance conformance, documentation polish, or a confidence score are not substitutes for capability.

## Gates

| Gate | Review Question |
|---|---|
| Naming | Is the artifact named clearly enough for its real role? |
| Architecture | Do boundaries and interfaces support the intended capability? |
| Capability | Does the central mechanism actually exist and materially advance the goal? |
| Epistemic Integrity | Are claims tied to the right source, truth state, independence lineage, contradiction state, and verification boundary? |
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
8. Claims preserve proposition-level epistemic state; `UNKNOWN`, `INFERRED`, `OBSERVED`, `CORROBORATED`, `DISPUTED`, `CONTRADICTED`, and `VERIFIED` are not interchangeable.
9. Duplicate source lineages do not count as independent corroboration.
10. Contradictions remain live until resolved rather than being averaged away.
11. Authorized integration/release/deployment is completed rather than left as a plan.
12. The next frontier points toward a higher ceiling, not merely another small task.

## Active Lifecycle

```text
Bind Intent
→ Reconstruct
→ Recover
→ Model Knowledge
→ Architect
→ Compose
→ Build
→ Exercise
→ Adversarially Verify
→ Integrate / Release / Deploy
→ Read Back Reality
→ Record Capability Delta
→ Expand Frontier
```

`Model Knowledge` and `Read Back Reality` bind Pro-Code to `AKOS-EPISTEME-001` and the executable `EliteEpistemologyEngine`.

## Work Types

| Type | Purpose |
|---|---|
| architecture | define/strengthen real system boundaries and interfaces |
| implementation | complete material system behavior |
| recovery | restore useful historical or displaced capability |
| composition | connect complementary specialist systems |
| integration | establish exercised cross-system boundaries |
| proof | deterministic/adversarial/runtime validation of real behavior |
| epistemology | improve source identity, proposition state, contradiction handling, independence, and next-probe quality |
| deployment | deliver operational/package/release state |
| projection | derive recruiter/expert/AI/public views from real capability |
| research | resolve a material technical uncertainty and feed implementation |

`cleanup` is not a standalone excellence objective. Cleanup is justified only when it increases function, reliability, maintainability, security, performance, epistemic clarity, or future evolution leverage without losing useful capability.

## Implementation Quality Contract

The repository-level implementation instructions are `AGENTS.md`. They are part of Pro-Code execution for coding work in AKOS.

Pro-Code does not accept “tests passed” as a complete quality argument. For every material code change, evaluate the implementation against these dimensions:

| Dimension | Required evidence |
|---|---|
| Correctness | Behavior and edge cases match the intended contract. |
| State integrity | Invalid or ambiguous states are prevented, typed, rejected, or explicitly represented. |
| Failure semantics | Retry, degrade, recover, compensate, or terminate behavior is intentional. |
| Architecture | Responsibilities, dependencies, and boundaries remain understandable and evolvable. |
| Test strength | Tests exercise the mechanism, boundaries, regressions, and meaningful failures. |
| Security | Trust boundaries, permissions, secrets, input, paths, and side effects are handled deliberately. |
| Observability | Material execution and failure state can be diagnosed without guesswork. |
| Performance | Hot/unbounded paths avoid accidental algorithmic or remote-call waste; claims are measured when material. |
| Maintainability | Names, types, modules, and comments expose intent rather than hide it. |
| Operational completeness | The natural integration/build/run path is actually usable. |
| Epistemic integrity | Claims about behavior do not exceed what execution, readback, and source evidence establish. |
| Innovation delta | The change improves the ceiling when a stronger feasible design is available inside scope. |

### Hard implementation rules

1. **No placeholder completion.** A claimed execution path may not terminate in stubs, fake success, decorative adapters, `pass`, or required-function `TODO` behavior.
2. **No suppression-as-repair.** Do not solve defects by broad lint/type/test ignores, weakened assertions, swallowed exceptions, or disabling validation.
3. **No hidden state.** Meaningful state transitions must be represented where engineers can reason about them.
4. **No accidental contracts.** Stable cross-module/provider boundaries require intentional types, schemas, protocols, or validation.
5. **No fake corroboration.** Duplicate tests, mirrors, generated summaries, or repeated wrappers do not create independent proof.
6. **No generic abstraction tax.** Helpers and layers must add domain meaning, reuse, isolation, testability, or composition leverage.
7. **No unbounded failure loops.** Remote retries require timeout, bound, idempotency, and terminal behavior.
8. **No destructive convenience.** Migrations, overwrite paths, cleanup, and replacement must preserve required state or provide an explicit recovery path.
9. **No claim ahead of runtime.** Documentation and completion language follow demonstrated behavior.
10. **No refactor for novelty.** Change structure when it materially improves the selected capability, not merely because another style is preferred.

### Strong-code preference

When multiple implementations are correct, prefer the one that:

```text
makes invariants obvious
+ minimizes illegal states
+ reduces hidden coupling
+ exposes failure clearly
+ preserves useful capability
+ composes cleanly
+ is cheap to test
+ is cheap to operate
+ is easy to extend
- accidental complexity
- semantic ambiguity
- fragile global state
- duplicated responsibility
```

### Test strength ladder

```text
syntax/import
-> unit behavior
-> boundary/invalid input
-> regression
-> failure/recovery
-> integration
-> exact runtime/readback
-> adversarial/property/performance proof where material
```

Not every change needs every level. The proof depth must match the claim and blast radius.

### Review order

Review code in this order:

```text
CORRECTNESS
-> STATE / DATA INTEGRITY
-> FAILURE + RECOVERY
-> SECURITY
-> ARCHITECTURE
-> TEST QUALITY
-> OBSERVABILITY
-> PERFORMANCE
-> MAINTAINABILITY
-> DOCUMENTATION
-> INNOVATION DELTA
```

Formatting and stylistic preference do not outrank correctness, state integrity, or architecture.

### Done means working

A coding tranche is complete only when the intended mechanism exists in the real path, applicable repository checks pass, known high-impact regressions are resolved, and the implementation can be explained and continued without reconstructing hidden assumptions.

## Elite Build Standard

Elite AKOS engineering means:

- bind OPERATOR intent;
- reconstruct current and historical capability;
- preserve unique value;
- recover displaced mechanisms;
- model material propositions and evidence honestly;
- preserve firsthand/source provenance;
- separate inference, observation, corroboration, contradiction, and verification;
- select the strongest coherent architecture;
- exploit fit-for-purpose technology boundaries;
- build real central mechanisms;
- connect complementary systems;
- implement material failure/recovery behavior;
- verify real execution;
- perform native readback where reality can be observed directly;
- ship/package/deploy when appropriate;
- maintain truthful projections;
- preserve a high-quality continuation frontier.

## Humanized Engineering Standard

Humanized does not mean casual or weak. It means intentionally engineered code whose structure communicates why it exists.

Prefer:

- domain language over generic helper soup;
- explicit state machines over hidden boolean combinations;
- typed interfaces over accidental contracts;
- meaningful invariants over ceremonial validation;
- local clarity over clever compression;
- comments that explain consequential WHY;
- failure messages that help the next engineer act;
- tests that prove behavior and failure boundaries rather than merely increasing line coverage.

## Elite Epistemology Standard

Every material claim should be answerable through:

```text
WHAT IS THE PROPOSITION?
WHAT SOURCE SUPPORTS IT?
IS THAT SOURCE PRIMARY, FIRSTHAND, DERIVATIVE, OR INFERENTIAL?
IS THE SUPPORT INDEPENDENT OR A MIRROR OF THE SAME LINEAGE?
WHAT CONTRADICTS IT?
WHAT STATE IS JUSTIFIED NOW?
WHAT DIRECT OBSERVATION WOULD MOST INCREASE CERTAINTY NEXT?
```

The active epistemology contract is `methodologies/epistemology/AKOS-EPISTEME-001.md` and the runtime is `operational_cognition/epistemology.py`.

Epistemic rigor must increase execution quality. It must not become a new parking brake. When uncertainty exists, AKOS should identify and execute the highest-information safe next probe available inside the Operator-directed mission.

## Lifecycle and “APEX LOGIC” Language

Where `APEX LOGIC` is retained for compatibility, it means an exact source or integration anchor for a named capability. It does not make sibling repositories disposable and it does not outrank OPERATOR intent.

Historical `superseded`, `retirement_ready`, or similar lifecycle labels are provenance only. Active engineering routes them to recovery/composition analysis rather than automatic disposal.

Repository/branch retirement is outside Pro-Code automatic execution and requires explicit OPERATOR authority after verified capability preservation.

## Machine Summary

```json
{
  "spec": "AKOS-PROCODE-001",
  "version": "0.5.0",
  "status": "active_draft",
  "identity": "PRO-CODE ELITE HUMANIZED ENGINEERED INNOVATION CODE + ELITE EPISTEMOLOGY",
  "direction": "MAXIMUM_COHERENT_ADVANCE",
  "method": "Pro-Code + Coherent Tranche Power + Elite Epistemology",
  "smallest_change_default": false,
  "minimum_viable_scope_default": false,
  "cleanup_as_primary_objective": false,
  "epistemic_integrity_required": true,
  "implementation_quality_contract": "AGENTS.md",
  "placeholder_completion_allowed": false,
  "suppression_as_repair_allowed": false,
  "refactor_for_novelty_allowed": false,
  "duplicate_lineage_is_corroboration": false,
  "unknown_is_false": false,
  "contradictions_preserved": true,
  "retirement_requires_operator_authorization": true
}
```
