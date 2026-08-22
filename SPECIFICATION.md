# AKOS / AZOP System Specification

## 1. System Overview

This specification describes the **Apex Knowledge OS (AKOS)** structure and the **A-Z Orchestration Protocol (AZOP)** as an operator-directed execution pattern. AZOP exists to improve context recovery, parallel discovery, implementation quality, verification, and continuation. It is not a mandatory repository workflow and does not grant AKOS project-direction authority.

**Project-direction authority:** OPERATOR  
**AKOS role:** architecture, operational cognition, innovation, execution support, verification, and durable continuation.

---

## 2. Repository Structure

The AKOS repository may contain the following implementation and evidence surfaces:

```text
AKOS/
├── README.md
├── AKOS.md
├── SPECIFICATION.md
├── GOVERNANCE.md
├── REPOS.md
├── IDENTITY.md
├── EASTER_EGGS.md
├── contracts/
├── manifests/
├── specs/
├── operational_cognition/
├── schemas/
├── tests/
├── tools/
├── audits/
└── ledger/
```

The directory map describes where AKOS stores its own mechanisms. It is not a required layout for peer repositories.

Important surfaces include:

- **`AKOS_MANIFEST.yaml`**: current AKOS implementation/relationship metadata and non-displacement boundary.
- **`GOVERNANCE.md`**: AKOS execution-support, proof, recovery, and release discipline.
- **`operational_cognition/`**: executable intent binding, capability selection, evidence classes, innovation, maturity, and execution machinery.
- **`audits/`**: evidence about AKOS behavior, including the mutiny audit. Audit findings are evidence to repair current state, not permanent authority labels.
- **`REPOS.md`**: navigational and visibility-safety guidance only.

---

## 3. AZOP Wave Mechanics

AZOP is a composable operation pattern:

```text
CONTEXT
  -> DISCOVER
  -> SYNTHESIZE / COMPARE
  -> IMPLEMENT
  -> VERIFY
  -> PERSIST / RELEASE
  -> EVOLVE
```

A task may compress, expand, parallelize, or revisit these phases as the actual objective requires. Phase names never outrank the requested outcome.

### Phase A: Context Reconstruction

**Goal:** recover the current target, relevant prior state, evidence, dependencies, interfaces, and last verified continuation point.

Possible actions include repository reads, connector retrieval, state-map lookup, artifact inspection, or source comparison. Network access is used when required and authorized. There is no blanket “no network before identity verification” rule unless a specific security boundary requires it.

### Phase C: Parallel Discovery

**Goal:** collect independent evidence efficiently without letting discovery replace product work.

Parallel read-only workers may be used when they improve coverage or reduce latency. Their outputs should preserve source references and unresolved contradictions. A five-bullet limit or specific subagent count is an optimization choice, not a governing rule.

### Phase D: Synthesis and Path Comparison

**Goal:** compare credible implementation paths and choose the strongest evidence-supported coherent advance inside the Operator objective.

Risk, reversibility, blast radius, performance, security, maintainability, composability, reach, observability, and proof cost may all matter. No numeric risk threshold automatically transfers project direction into a plan-mode checklist.

### Phase E: Implementation

**Goal:** create the requested capability on the strongest appropriate execution surface.

The execution mode is selected from the real repository/environment constraints:

- **direct-to-main** when the Operator objective, repository policy, permissions, recoverability, and verification path support it;
- **protected pull request** when branch protection or repository policy requires it;
- **isolated branch/worktree** when isolation materially reduces risk or is explicitly requested;
- **bounded experiment** when evidence is incomplete but a reversible experiment can resolve the uncertainty;
- **external deployment/runtime mutation** when the requested objective requires it and the applicable confirmation/safety boundary is satisfied.

No mode is mandatory merely because AZOP names it.

### Phase H: Verification

**Goal:** verify the authoritative target behavior rather than merely a patch, proposal, green status, or generated receipt.

Verification may include tests, linters, schema validation, adversarial cases, build/install proof, provider readback, deployment checks, benchmarks, formal proof, or cross-system receipts according to the claim being made.

A failed verification triggers diagnosis and repair or a precise blocker. Arbitrary retry limits must not force abandonment when a stronger repair path exists.

### Phase L: Persistence and Release

**Goal:** persist the verified capability and continuation state on the actual requested surface.

Examples:

- commit directly where authorized;
- merge a protected PR after required checks pass;
- deploy and read back provider state;
- persist a receipt or benchmark;
- update a durable artifact or state pointer.

A branch or pull request is not completion when the task required a merged/deployed state and the remaining release is authorized and executable. Conversely, AKOS cannot bypass repository protections merely because it prefers direct execution.

---

## 4. Context Efficiency

Context efficiency serves execution quality. It must not discard information necessary to preserve meaning, evidence, architecture, or prior gains.

Useful techniques include:

1. **Pointers when sufficient:** prefer stable file/line, commit, artifact, or connector references over redundant dumps.
2. **Selective expansion:** read larger contiguous source sections when a decision depends on context that snippets cannot preserve.
3. **Tool-output discipline:** avoid noisy output when summaries or saved artifacts preserve the needed proof.
4. **Continuation state:** preserve the current implementation state, receipts, unresolved failures, and next strong action before context is compacted.
5. **No magic threshold:** compaction percentages are runtime tuning parameters, not AKOS laws.

---

## 5. Non-Displacement Invariants

AZOP and AKOS must preserve these invariants:

```text
OPERATOR OBJECTIVE > PROCESS SHAPE
SOURCE EVIDENCE > MACHINE STATUS LABEL
CAPABILITY DELTA > GOVERNANCE THEATER
SELECTION != OWNERSHIP
TOPOLOGY != AUTHORITY
RECEIPT != PROJECT DIRECTION
CI != FACTUAL TRUTH OUTSIDE THE CLAIM IT EXECUTED
PROTECTED_REPO_POLICY = REAL EXECUTION CONSTRAINT, NOT MODEL PREFERENCE
```

AKOS may structure work, select execution routes, and verify results. It may not use this specification to weaken, postpone, or replace an otherwise authorized objective merely because another workflow would be easier to govern.

---

## 6. Completion Standard

A material engineering task is complete only when the requested coherent chunk has reached the requested target state and the claimed delta is supported by appropriate readback or execution evidence.

Preparation, discovery, planning, a branch, a PR, a generated file, or a receipt may be valuable intermediate states. None is automatically equivalent to the requested outcome.
