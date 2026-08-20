# APEX Capability Evolution Graph

## Mission

Turn the GlacierEQ estate into a continuously improving capability network.

Repositories are containers of mechanisms, evidence, experiments, interfaces, and history. They are not permanent winners. Selection occurs at the capability level for the current objective, and every selection remains challengeable.

The system must preserve ambition without pretending it is implemented, preserve evidence without turning it into a ceiling, preserve donors without forcing them to become the selected route, and preserve recovery paths while allowing aggressive verified improvement.

## End state

For every capability the estate can answer:

1. What is the operator objective?
2. Which implementations currently provide the capability?
3. Which implementation or composition is selected now, and why?
4. Which challengers could replace or augment it?
5. Which donors contain unique mechanisms worth preserving?
6. What evidence supports each implementation?
7. What fitness dimensions distinguish the contenders?
8. What would trigger re-evaluation?
9. What target capability remains unrealized?
10. What lineage and recovery information prevents semantic loss?

## Core graph

```text
operator objective
      |
      v
capability node
      |
      +-- implementation A -- evidence -- fitness
      +-- implementation B -- evidence -- fitness
      +-- implementation C -- evidence -- fitness
      |
      +-- current selection
      +-- challengers
      +-- capability donors
      +-- composition candidates
      +-- target frontier
      +-- lineage / recovery
```

Selection is per capability. A repository may be selected for one capability, a donor for another, a challenger for a third, and irrelevant to a fourth.

## Required state planes

### Intent
Preserved mission, identity, historical ambitions, constraints, and non-affiliation boundaries. Intent is not implementation proof.

### Implementation
Operative mechanisms and source paths, including partial and experimental work.

### Evidence
Tests, workflow runs, benchmarks, receipts, observed behavior, and verified checkpoints. Evidence proves propositions about specific states; it does not permanently elevate an implementation.

### Capability selections
Each selected capability records:
- capability id;
- selected implementation or composition;
- evidence references;
- selection reason;
- fitness dimensions;
- known limits;
- selected-at checkpoint;
- re-evaluation triggers.

### Challengers
Alternative implementations or compositions eligible to displace or augment the selected route.

### Capability donors
Mechanisms with unique reusable value even when they are not selected.

### Projection
Audience-facing claims derived from evidence. Projection may qualify or omit, but may not erase richer implementation, intent, target, donor, or lineage state.

### Target frontier
Future capabilities, research objectives, performance targets, integration targets, and unresolved architecture.

### Lineage and recovery
Prior selected routes, migrations, proof checkpoints, semantic-equivalence comparisons, compatibility obligations, and recovery instructions.

## Fitness model

Fitness is multi-dimensional. Do not collapse every decision into one universal score.

Required dimensions:
- correctness;
- capability depth;
- evidence strength;
- interoperability;
- performance where measurable;
- reliability and failure semantics;
- maintainability;
- human legibility;
- recency and relevance;
- innovation leverage;
- composition value;
- recovery cost.

A selection reason must state which dimensions mattered for the current objective.

## Re-evaluation triggers

A selected implementation must be reconsidered when any of these occur:
- a challenger gains materially stronger evidence;
- the selected implementation regresses;
- dependencies or external interfaces change;
- a benchmark changes materially;
- the operator objective changes;
- a target capability becomes implementable;
- a donor reveals unique capability not present in the selection;
- a new composition dominates the existing route;
- evidence becomes stale or contradictory;
- compatibility obligations materially change.

## Allowed evolution actions

- select challenger;
- compose implementations;
- absorb a donor mechanism;
- keep a specialist separate;
- refactor implementation;
- replace implementation;
- extend implementation;
- extract a reusable library;
- preserve as experiment;
- retire only after capability-loss accounting and recovery evidence.

## Capability-loss protection

Before any replacement, consolidation, or retirement:

1. inventory behaviors and interfaces in the outgoing state;
2. compare them with the proposed state;
3. identify unique mechanisms, outputs, evidence, and target commitments;
4. migrate or deliberately preserve each valuable difference;
5. record any intentional retirement explicitly;
6. verify the new composition;
7. preserve rollback or recovery information.

A smaller proof surface is never sufficient reason to delete richer capability.

## Execution loop

```text
DISCOVER
  -> UNDERSTAND
  -> MAP CAPABILITIES
  -> FIND IMPLEMENTATIONS
  -> BIND EVIDENCE
  -> COMPARE FITNESS
  -> PRESERVE UNIQUE VALUE
  -> COMPOSE OR SELECT
  -> INNOVATE
  -> IMPLEMENT
  -> BREAK / BENCHMARK
  -> VERIFY
  -> PERSIST RECEIPTS
  -> OPERATE
  -> RE-EVALUATE
  -> EVOLVE
```

## Machine contract

Every participating repository should expose `machine/capability-planes.json` using the APEX capability-evolution schema. The contract must include intent, implementation, evidence, selection, challengers, capability donors, projection, target, and lineage.

The selected route must declare `CURRENT_BEST_REVISABLE`. A non-challengeable selected route is invalid.

## Estate aggregation

AKOS should aggregate repository capability contracts into an estate graph keyed by capability id. Aggregation must not elect a permanent repository winner. It should answer:
- all implementations for capability X;
- current selected route for X;
- challengers and donors for X;
- evidence freshness and proof class;
- missing target capability;
- potential compositions;
- capability-loss risk during proposed migration.

## Automation phases

### Phase 1: contract migration
Move active repositories from frozen-source control contracts to capability-evolution contracts while preserving proof receipts, historical intent, target state, and implementation detail.

### Phase 2: validation
Add schema validation and invariants: selection challengeability, evidence binding, donor preservation, target preservation, and no retired freeze-contract dependencies.

### Phase 3: graph construction
Build the estate-wide capability graph from repository contracts.

### Phase 4: comparison and composition
Add challenger comparison, fitness vectors, semantic-equivalence matrices, and composition proposals.

### Phase 5: active evolution
Use CI and runtime evidence to trigger re-evaluation automatically when a challenger improves, evidence becomes stale, or the current route regresses.

### Phase 6: continuous frontier improvement
Connect target frontiers to engineering work so unimplemented ambitions become discoverable implementation opportunities rather than forgotten prose.

## Definition of success

The system is successful when it can improve a capability without asking which repository must permanently own it; preserve unique mechanisms during replacement; distinguish ambition from proof; prove exactly what is currently working; surface stronger challengers automatically; and evolve without rebuilding a frozen hierarchy under APEX terminology.
