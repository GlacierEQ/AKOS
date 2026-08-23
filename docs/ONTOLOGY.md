# AKOS Epistemic Ontology

AKOS models **knowledge, uncertainty, evidence, execution, and recovery** before it models architecture labels.

The ontology exists to help ambitious systems remain truthful and stable while they move.

## Core epistemic objects

```text
INTENT
  the Operator-bound objective, desired meaning, constraints, and terminal condition

PROPOSITION
  one falsifiable or inspectable claim about reality, capability, state, relationship, or outcome

CLAIM_STATE
  the proposition's current epistemic classification
  = UNEXAMINED | PROVIDED | OBSERVED | CORROBORATED | INFERRED |
    HYPOTHESIZED | PROPOSED | CONTRADICTED | REFUTED | STALE

EVIDENCE
  a source-grounded observation or artifact that supports, limits, or contradicts a proposition
  = source + revision + directness + independence + scope + freshness + integrity + known_limits

CONTRADICTION
  two or more evidence-bearing propositions that cannot currently all be true within overlapping scope

UNCERTAINTY
  a material unresolved question with a proposed next observation, experiment, or comparison

EXECUTION
  an attempted real-world or repository state transition

EXECUTION_STATE
  = PLANNED | ATTEMPTED | EXECUTED | VERIFIED | COMMITTED | DEPLOYED |
    OBSERVED_IN_OPERATION | PARTIAL | FAILED | ROLLED_BACK

RECEIPT
  evidence describing an execution, observation, validation, or provider result
  receipts prove only their exact scope

CHECKPOINT
  a recoverable observed state with enough provenance to restore verified capability

RECOVERY
  objective-preserving restoration of verified capability after failure or regression

CAPABILITY
  a demonstrated ability with implementation and evidence references

INTERFACE
  a boundary through which capabilities compose or are invoked

PROJECTION
  a derived view of source knowledge for a consumer
  projection may reorganize or compress, but may never increase epistemic state

LINEAGE
  provenance chain connecting current knowledge and capability to prior observations, implementations, and transformations
```

## State separation

Epistemic and execution state are orthogonal.

```text
A commit may be OBSERVED as committed
without being VERIFIED as correct.

A deployment may be OBSERVED as deployed
without being OBSERVED_IN_OPERATION.

A test may be VERIFIED for its tested proposition
without proving broader production behavior.

A model inference may be strong
while remaining INFERRED rather than OBSERVED.
```

No label in one state space silently promotes another.

## Evidence relation

```text
PROPOSITION
  <- supports ---- EVIDENCE
  <- limits ------ EVIDENCE
  <- contradicts - EVIDENCE
  <- derived_from - PROPOSITION
  <- tested_by --- EXECUTION
  <- observed_at -- SOURCE_REVISION
```

Corroboration requires materially independent support. Copies, mirrors, memories, generated projections, repeated receipts from one upstream source, and duplicated manifests do not create independent evidence merely by multiplying.

## Contradiction object

A contradiction should preserve both sides until resolved:

```yaml
proposition:
left:
  claim:
  evidence: []
right:
  claim:
  evidence: []
scope_overlap:
freshness:
shared_upstream_dependencies: []
resolution_hypotheses: []
next_decisive_observation:
safe_forward_actions: []
```

Architectural status, repository role, or prior selection never wins a contradiction by itself.

## Uncertainty as work

An uncertainty object should answer:

```yaml
question:
why_material:
current_claim_states: []
missing_evidence: []
possible_observations: []
possible_experiments: []
reversible_forward_actions: []
information_gain_priority:
```

Unknown is not false. Unknown becomes an evidence-acquisition queue.

## Capability composition ontology

Architecture objects remain useful, but they are subordinate to the epistemic layer:

```text
STONE
  versioned reversible specialization package
  = domain + skills + protocols + judgment + interfaces + boundaries + tests

UPGRADE
  cross-stone modifier that changes execution method without owning a domain

INVOCATION
  sentence, alias, tool call, route, or interface that selects a capability surface

GAUNTLET
  deterministic or explicitly planned composition of stones and upgrades for a mission

FAMILY / ROUTE / HEAD / SELECTED / CHALLENGER / DONOR
  relationship metadata describing observed or Operator-declared composition/routing state
  never self-creating project authority
```

A sentence may summon a stone. A skill may inhabit a stone. A protocol may shape a stone. A graph may describe relations among stones. None of those facts, alone or together, creates ownership or project hierarchy.

## The Great Stabilizer invariant

All ontology objects ultimately serve one loop:

```text
INTENT
-> PROPOSITIONS
-> EVIDENCE
-> CONTRADICTIONS + UNCERTAINTY
-> AMBITION-PRESERVING ACTION
-> EXECUTION
-> RECEIPTS + READBACK
-> UPDATED CLAIM STATES
-> VERIFIED CAPABILITY
-> CHECKPOINT / LINEAGE
-> CONTINUE
```

The ontology is successful when it makes strong action more truthful, recoverable, and durable without shrinking the Operator's objective.
