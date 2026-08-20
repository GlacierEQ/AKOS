# AKOS-AFR-001 — APEX Family Routing

**Status:** Active architecture contract  
**Scope:** Repository families, domain constellations, agent families, connector families, capability clusters, and estate-level composition

## Core distinction

APEX supports **heads of family**.

A family head is not a permanent winner for every capability contained in the family. It is the family’s **routing, composition, coordination, and leverage master**.

The head exists so the system can address one stable entrypoint and obtain the combined power of the family without flattening specialists into one implementation.

```text
operator objective
      ↓
family head
      ↓
route / compose / coordinate
  ├─ specialist A
  ├─ specialist B
  ├─ specialist C
  ├─ challenger D
  └─ donor E
      ↓
combined family capability
```

## Family-head mastery

A family head should itself master the capabilities required to leverage its family:

- family topology discovery;
- capability inventory and matching;
- objective decomposition;
- specialist routing;
- multi-member composition;
- interface normalization;
- dependency ordering;
- parallel invocation where safe and useful;
- evidence and receipt aggregation;
- conflict and incompatibility detection;
- fallback routing;
- challenger discovery;
- donor preservation;
- semantic-loss detection;
- recovery and lineage routing;
- family-level observability;
- exposure of one coherent family entrypoint.

This is a real specialization. The head may therefore be the strongest implementation for the **family-orchestration capability** while individual members remain strongest for their own domain capabilities.

## Routing privilege is not truth privilege

A family head may be privileged for:

- default ingress;
- routing;
- composition;
- family topology;
- coordination;
- shared interface exposure;
- aggregate receipts;
- family-level recovery.

A family head may not, merely because it is the head:

- overwrite a specialist’s stronger implementation;
- demote a member’s verified capability;
- erase challengers or capability donors;
- substitute routing status for evidence;
- convert a family-wide projection into implementation truth;
- force every capability through one internal implementation;
- collapse the family into the head repository;
- treat members as disposable mirrors.

## Two simultaneous selection layers

APEX therefore has two different selection questions.

### 1. Family routing selection

```text
Which head should receive this family-level objective and coordinate the family?
```

A family can have a designated current routing head because stable ingress and topology awareness create leverage.

### 2. Capability implementation selection

```text
Which implementation or composition is strongest for each required capability?
```

That selection remains capability-scoped, evidence-bound, and revisable.

These layers must not be collapsed.

## Family contract

A family is represented as:

```yaml
family_id:
head:
head_role: ROUTING_COMPOSITION_MASTER
entrypoint:
mastered_routing_capabilities: []
members: []
specialists: []
challengers: []
capability_donors: []
routing_rules: []
composition_rules: []
fallbacks: []
proof_aggregation:
recovery:
```

Each member may independently declare:

```yaml
family_routing:
  family_id:
  role: HEAD | SPECIALIST | MEMBER | CHALLENGER | DONOR
  head_repository:
  mastered_capabilities: []
  routable_capabilities: []
  invocation_surfaces: []
```

## Family-head invariant

The head should make the family **more powerful together than its repositories are separately**.

A valid head must be able to answer:

1. What capabilities exist anywhere in my family?
2. Which member is strongest for each part of the current objective?
3. Which capabilities should execute in parallel?
4. Which must execute sequentially?
5. Which interfaces require translation?
6. Which challenger should be tested against the current route?
7. Which donor contains unique mechanisms worth composing?
8. What proof supports each component?
9. What capability would be lost if a member were replaced or retired?
10. What single coherent result can the family expose upstream?

## Composition rule

The head should prefer composition when:

```text
fitness(A + B + C, objective) > fitness(any single member, objective)
```

The head is specifically responsible for discovering those leverage gains.

A family head that merely forwards every request to one repository is weak. A strong head understands complementary strengths and can marshal the family as a coordinated system.

## Head evolution

The routing head itself is not metaphysically permanent. If another implementation becomes materially better at family topology, routing, composition, evidence aggregation, recovery, and objective execution, APEX may migrate the head role with preserved compatibility and lineage.

That does not mean family heads are ephemeral. Stable routing is valuable. The correct model is:

```text
STABLE ROUTING ROLE + REVISABLE IMPLEMENTATION OF THAT ROLE
```

## Estate relationship

Family heads form a higher-level routing mesh.

```text
estate / operator objective
        ↓
appropriate family heads
  ├─ legal family head
  ├─ coding family head
  ├─ evidence family head
  ├─ retrieval family head
  ├─ deployment family head
  └─ domain family heads
        ↓
family specialists and donors
```

The estate should route to heads first when the objective spans multiple capabilities inside a known family. Direct specialist invocation remains valid when the required capability is already known and composition is unnecessary.

## Success condition

A family head succeeds when it provides:

```text
one coherent ingress
+ correct specialist routing
+ simultaneous leverage of complementary capabilities
+ preserved specialist strength
+ evidence-bound composition
+ no semantic loss
+ recoverable family topology
+ stronger aggregate output than isolated execution
```

The head is the **conductor**, not the only instrument.
