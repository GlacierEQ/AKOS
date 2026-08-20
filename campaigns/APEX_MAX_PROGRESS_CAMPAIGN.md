# APEX Maximum Progress Campaign

**Status:** ACTIVE PREPARED CAMPAIGN  
**Mode:** mission-first, family-routed, capability-composed, receipt-driven  
**Objective:** produce the largest coherent verified capability gain per run while preserving every useful mechanism, proof path, family topology, and restart point.

## Operating equation

```text
MAX_PROGRESS =
  mission_impact
+ capability_gain
+ dependency_unlock
+ family_leverage
+ evidence_gain
+ automation_gain
+ recovery_gain
- semantic_loss
- duplicated_work
- unverifiable_claims
- paralysis
```

The run does not optimize for number of edits. It optimizes for **verified state change that unlocks stronger subsequent work**.

## Core execution loop

```text
RECONSTRUCT
→ BIND OBJECTIVE
→ DISCOVER HEADS + SPECIALISTS + DONORS
→ RANK LEVERAGE
→ EXECUTE THE STRONGEST UNLOCK
→ COMPOSE FAMILY POWER
→ BREAK / TEST / BENCHMARK
→ VERIFY DOWNSTREAM EFFECT
→ PERSIST RECEIPT + RECOVERY
→ RE-RANK
→ CONTINUE
```

Do not stop after a successful API write. A material action is complete only after the strongest available downstream verification has been attempted.

## Run architecture

### Plane 1 — Mission and priority binding

At run start, record:

- operator objective;
- time-critical outcomes;
- current P0/P1/P2 priorities;
- known blockers;
- assets already available;
- explicit constraints;
- desired end state.

Priority is recomputed during the run. A lower-priority item that unlocks several P1 items may outrank an isolated P1 edit.

### Plane 2 — Family topology and routing

Recover real families before broad mutation.

For every family determine:

- stable head / ingress;
- specialists and what each masters;
- challengers;
- capability donors;
- invocation surfaces;
- shared interfaces;
- fallback routes;
- evidence sources;
- composition opportunities.

**Family head = routing/composition master.** It must make the family stronger together than its members are separately. Specialist mastery is preserved beneath the head.

### Plane 3 — Estate capability graph

Map every material capability to:

```yaml
capability:
family:
head:
selected_implementation:
selected_evidence:
challengers: []
donors: []
interfaces: []
dependencies: []
known_limits: []
target_frontier: []
next_proof:
```

Selection remains `CURRENT_BEST_REVISABLE`. Family routing and capability truth are separate layers.

### Plane 4 — Data and evidence lake

Treat files, archives, exports, legal records, source repositories, memory projections, databases, connector data, receipts, logs, and generated artifacts as one provenance-aware evidence lake.

For each source capture:

- source identity;
- current location;
- content class;
- hash/version when available;
- date coverage;
- authority/provenance;
- parsed/indexed status;
- duplicates/derivatives;
- links to claims, capabilities, matters, or projects;
- preservation requirement;
- next processing action.

Never destroy a source because a derived representation is cleaner. Original evidence and high-value historical snapshots remain recoverable.

### Plane 5 — Highest-leverage implementation

Prefer work in this order when fitness is otherwise similar:

1. unblock execution paths affecting multiple priorities;
2. restore lost unique capability;
3. wire family heads to specialists so one invocation yields combined power;
4. convert dormant mechanisms into executable interfaces;
5. close proof gaps on already-implemented strong capability;
6. automate repeated forensic/retrieval/verification work;
7. remove stale control surfaces that can regress the estate;
8. advance frontier targets with real code and tests.

A stronger architecture upgrade does not require first proving the incumbent is defective.

### Plane 6 — Adversarial verification

For every material implementation ask:

- Does it execute?
- Does it preserve unique capability?
- Does it fail closed where correctness demands it?
- Can stale metadata override live state?
- Can a family head accidentally erase a specialist?
- Can a projection become mistaken for implementation truth?
- Are receipts bound to the actual source/head used?
- Can the run resume after partial failure?
- Does the new path improve the next run as well as this one?

### Plane 7 — Durable checkpoint

Every significant work packet ends with a checkpoint containing:

```yaml
objective:
priority:
completed_changes: []
verified_receipts: []
source_heads: []
family_topology_changes: []
capability_gains: []
capability_preserved: []
remaining_failures: []
new_discoveries: []
next_ranked_actions: []
restart_cursor:
```

The checkpoint must distinguish:

- confirmed state;
- source-derived claims;
- inference;
- unverified remembered context.

## Campaign workstreams

### A. Family recovery and leverage

Recover existing repository families and identify their true routing heads from source/history. Do not invent heads from naming alone. Then strengthen each head until it can discover, invoke, compose, and receipt its family.

**Acceptance:** a family-level objective can enter one head and use multiple specialists without flattening or duplicating them.

### B. Estate/data-lake organization

Inventory repositories, uploaded/exported archives, cloud stores, evidence packs, indexes, memory projections, and status artifacts. Normalize naming and provenance while retaining originals and rollback paths.

**Acceptance:** important material is discoverable by identity, date, project/matter, source, and processing state; duplicate derivatives cannot masquerade as independent corroboration.

### C. Capability evolution deployment

Propagate APEX capability graphs, family routing, challenger/donor preservation, target frontiers, and semantic-loss checks to the remaining high-value repositories.

**Acceptance:** each migrated family exposes current selections, specialists, donors, challengers, proof, frontier, and recovery state.

### D. Cross-family composition

Build receipt-level interfaces between family heads. Prefer composition over repository merging.

**Acceptance:** an estate objective can route through multiple family heads and return one evidence-bearing composed result.

### E. Proof acceleration

Target strong implementations that are already present but under-proven. Add deterministic/adversarial tests, benchmarks where material, exact-source receipts, and public/internal claim separation.

**Acceptance:** current strong capability can be promoted by proof rather than weakened by lack of proof.

### F. Automation and self-repair

Automate recurring source audits, stale-control detection, graph rebuilds, semantic-loss checks, family topology drift checks, evidence freshness checks, and restart checkpoint generation.

**Acceptance:** future runs spend less time rediscovering state and more time advancing capability.

## Run packet sizing

A packet should be large enough to deliver a meaningful end-to-end outcome. Preferred packet:

```text
reconstruct → modify → test → integrate → verify → receipt
```

Avoid isolated edits that leave downstream dependents knowingly broken.

## Stop conditions

Do not stop merely because one task succeeded. Stop only when one of these is true:

1. the bounded mission objective is verified complete;
2. all remaining high-value work requires unavailable external authority/resource;
3. continued mutation without new evidence would create unacceptable uncertainty;
4. the operator redirects priority.

Before stopping, persist the restart cursor and strongest next actions.

## First prepared execution sequence

1. Recover current family topology and real heads across the highest-value GlacierEQ repos.
2. Bind the estate capability graph to those families and expose head-level routing metadata.
3. Inventory the active data/evidence lake and mark originals, derivatives, indexes, and unprocessed assets.
4. Select the top three dependency-unlocking engineering packets using the campaign fitness model.
5. Execute the strongest packet end to end, including tests and downstream readback.
6. Build/strengthen family-head invocation surfaces for any family touched.
7. Generate a checkpoint receipt and immediately re-rank the next packet.
8. Continue until a real blocker remains.

## Success condition

The campaign succeeds when each run leaves:

```text
more executable capability
+ stronger family leverage
+ cleaner evidence provenance
+ fewer hidden regression surfaces
+ more automation
+ better proof
+ preserved recovery
+ an exact restart point
```

The result should not merely be a cleaner estate. It should be a **more powerful estate that knows how to use itself**.
