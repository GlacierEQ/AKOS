# AKOS-ECHO-002 — Frame–Pillar–Piston Operating Model

APEX LOGIC ID: AKOS-ECHO-002  
Version: 1.1.0  
Status: Active  
Updated: 2026-08-20

> Path retained for compatibility. The corrected architecture is **Frame–Pillar–Piston**, not AKOS-as-pillar.

## Identity

- **AKOS:** Apex Knowledge Operating System
- **ECHO:** Engine for Continuity, History, and Orchestration
- **AKOS identity:** `SYS-AKOS-001`
- **ECHO identity:** `SYS-ECHO-001`

## Foundational architecture

AKOS is the **frame that demonstrates control**. It is not the source of control and it is not itself the pillar.

The **pillar** is the actual controlling substance for the active objective and system. The frame gives that pillar inspectable structure. ECHO supplies motion through and around the structure.

```text
ACTUAL CONTROL / DIRECTION — THE PILLAR
              │
              ▼
AKOS — THE FRAME / DEMONSTRATOR
identity • provenance • interfaces • evidence surfaces
control-model instrumentation • verification • comparison
              │
              ▼
ECHO — THE PISTON / MOTION
continuity • history • normalization • synchronization
recall • routing • execution flow • retries • receipts
              │
              ▼
OBSERVATION / PROOF / LEARNING
```

AKOS provides the structural geometry and instrumentation needed to demonstrate how control behaves. ECHO provides operational motion. The pillar fills the frame; the frame does not manufacture the pillar.

## Why the distinction matters

A previous formulation called AKOS itself `THE PILLAR` and assigned it control verbs such as `authority`, `governs`, and `promotion`. That collapsed demonstration architecture into controlling authority.

The corrected model separates:

1. **control** — the actual source of direction for the active objective;
2. **frame** — AKOS structures, exposes, instruments, and demonstrates that control relationship;
3. **motion** — ECHO and other runtimes carry continuity and execution through the frame;
4. **proof** — receipts, evidence, and observations establish what actually happened.

## AKOS frame responsibilities

AKOS may provide:

- stable identities and provenance;
- control-interface schemas;
- execution and verification demonstrations;
- reference control-plane implementations;
- observability and receipt models;
- evidence and completion semantics;
- comparison harnesses for alternate control architectures;
- failure and drift instrumentation;
- composable reference patterns;
- learning surfaces for improving future control demonstrations.

These responsibilities make AKOS a stronger demonstrator. They do not make AKOS the owner of the project or the source of the control being demonstrated.

## ECHO piston responsibilities

ECHO remains separately deployable, independently testable, and permission-isolated. It supplies motion:

- continuity;
- history;
- normalization;
- synchronization;
- recall;
- routing;
- execution flow;
- retries;
- operational receipts.

ECHO can move through an AKOS-defined frame without AKOS becoming the authority that created the objective.

## Operating circulation

```text
DIRECTION / CONTROL
        ↓
AKOS FRAMES + INSTRUMENTS
        ↓
ECHO / RUNTIME EXECUTES + CIRCULATES
        ↓
RECEIPTS + OBSERVATION
        ↓
AKOS DEMONSTRATES / VERIFIES BEHAVIOR
        ↓
LEARN / COMPARE / IMPROVE FRAME
```

## Invariants

1. The frame never claims to be the source of the control it demonstrates.
2. Runtime motion does not silently rewrite the controlling objective.
3. Every material execution claim remains tied to evidence or an exact blocker.
4. History is append-preserving; corrections supersede rather than erase.
5. Alternate implementations can fill the frame and be compared without AKOS assigning permanent project primacy.
6. Self-evolution may improve the frame, instrumentation, runtime, or comparison quality without manufacturing new project authority.
7. Stronger demonstration, execution, observability, and learning are preferred over additional permission bureaucracy.

## Dynamic excellence

ECHO can continuously measure continuity coverage, failed jobs, retry exhaustion, stale provider state, contract drift, orphaned history, and unverified capability claims.

AKOS uses those observations to improve the **demonstration frame**: clearer interfaces, better tests, stronger instrumentation, stronger comparison, richer composition, and better recovery.

The desired loop is:

```text
ECHO OBSERVES
    -> AKOS IMPROVES THE FRAME
    -> RUNTIME EXERCISES THE STRONGER FRAME
    -> EVIDENCE SHOWS THE RESULT
```

Not:

```text
AKOS DECLARES ITSELF AUTHORITY
    -> EVERYTHING ELSE OBEYS AKOS
```

## Completion rule

A control architecture demonstration is complete only when:

- the actual control/direction being demonstrated is identifiable;
- AKOS makes its relevant interfaces and boundaries inspectable;
- a runtime or implementation exercises the architecture;
- evidence shows what occurred;
- the demonstrated behavior can be reproduced, challenged, compared, or improved.

Architecture alone is not operation. Motion alone is not proof. And a frame is not the pillar that fills it.
