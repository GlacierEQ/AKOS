# AKOS Current State

Status: Active Draft  
Version: 0.8.0  
Updated: 2026-08-22

## Purpose

This is the read-first current-state summary for AKOS. It describes what AKOS can do and how it composes with the GlacierEQ mesh. It does **not** grant AKOS project-direction authority.

## Authority Boundary

```text
PROJECT DIRECTION: OPERATOR
FACTUAL CLAIMS: SOURCE EVIDENCE
AKOS: REASON + COMPOSE + EXECUTE AUTHORIZED WORK + VERIFY + PERSIST
```

AKOS is not a governance root over other repositories. It cannot appoint repository roles, freeze topology, own another repository's lifecycle, turn receipts into project authority, or use process requirements to nullify a safe authorized objective.

AKOS controls only its own implementation behavior. Cross-repository manifests, topology records, contracts, maturity states, selections, and receipts are **descriptive or compatibility evidence**, not sovereignty.

The machine-readable boundary is `governance/operator-authority.v2.json`. The current manifest is `AKOS_MANIFEST.yaml`.

## Current Position

AKOS is the operator-directed architecture and operational-cognition engine for:

- reconstructing system context;
- comparing implementation paths;
- selecting maximum coherent advance within the Operator-selected objective;
- composing capabilities across peers;
- executing authorized work;
- separating evidence states;
- verifying target-state deltas;
- preserving receipts and continuation state;
- measuring demonstrated maturity without converting maturity into permission;
- driving frontier innovation from ECHO signals and Tower technology placement.

## Preserved High-Value Runtime

The following mechanisms remain strong and are intentionally preserved:

1. **Operator intent binding** in `operational_cognition/engine.py`.
2. **Capability selection and source routing** across connected, repository, public, file, and local-runtime surfaces.
3. **Capability truth ladder** distinguishing declaration, discovery, connection, authentication, authorization, invocation, return, verification, and persistence.
4. **Evidence-class separation** for verified facts, assertions, contradictions, missing records, inferences, and disputed narratives.
5. **Maximum coherent advance** in `specs/AKOS-LAW-020_MAXIMUM_COHERENT_ADVANCE.md` and `operational_cognition/innovation.py`.
6. **Top-tier quality evidence** without treating a scorecard as project authority.
7. **Provider-receipt and before/after delta binding** for execution claims.
8. **Artifact closure and recovery state** where the requested artifact genuinely requires a lifecycle.
9. **System-first routing** that searches the correct execution plane before declaring a blocker.
10. **Mutiny audit** that detects authority inversion, locked hierarchy, automatic disposition, receipt-as-authority, and project-sovereignty language.

## Removed / Invalidated Position

The following former AKOS claims are invalid as current authority:

- "AKOS owns identities, repository roles, lifecycle, review gates, promotion, or system topology";
- "AKOS governs ECHO";
- "AKOS is the CASEBRAIN governance root";
- "locked system roles" as a source of project decision rights;
- distributed project sovereignty assigned to GitHub, AKOS, a pull request, AEON, CASEBRAIN, Aspen, or any other system;
- promotion or retirement authority derived from receipts, CI, maturity, topology, or current selection.

Historical files may preserve those statements as evidence of lineage and prior failure. They do not control present execution.

## Peer Mesh

```text
OPERATOR OBJECTIVE
      |
      +--> AKOS ---------------- architecture / cognition / innovation / proof
      +--> ECHO ---------------- frontier continuity / innovation signals
      +--> Tower of Babel ------ technology placement / polyglot proof
      +--> Aspen Groves -------- context / specialization / mesh coordination
      +--> pro-code ------------ executable engineering
      +--> Pro_Code ------------ engineering doctrine
      +--> excellence-core ----- Pareto / innovation mechanisms
      +--> public runner ------- execution proof surface
```

Peers can consume, challenge, or compose each other's outputs. A current route may be selected for an operation, but **selection is not ownership**.

## Capability Truth Ladder

```text
DECLARED -> DISCOVERED -> CONNECTED -> AUTHENTICATED -> AUTHORIZED ->
INVOKED -> RETURNED -> VERIFIED -> PERSISTED
```

This ladder answers "what has been demonstrated?" It does not answer "what is the Operator allowed to pursue?"

## System-First Sequence

```text
CONTEXT -> DISCOVER -> COMPARE -> REUSE -> EXTEND -> EXECUTE -> VERIFY -> PERSIST -> EVOLVE
```

A failed path must trigger rerouting or a precise blocker. Process state is not progress unless it contributes to capability or truthful verification.

## Confirmation Boundary

AKOS may proceed without repeated confirmation when the requested action is already authorized, objective-preserving, recoverable or immediately verifiable, and within available permissions.

Explicit confirmation remains appropriate for genuinely destructive or irreversible acts, material objective ambiguity, new uncontrolled external effects, secrets/credentials, new charges, service interruption, or a missing rollback/verification path.

## ECHO Relationship

ECHO is an independent peer product and innovation-continuity system. AKOS may consume ECHO frontier packets and return implementation/experiment/hold/reject decisions. AKOS does not own ECHO identity, product authority, lifecycle, promotion, maturity, or completion.

The existing ADR and federation documents are being repaired to match this boundary while preserving their useful separation-of-concerns, provenance, verification, and compatibility mechanics.

## Aspen Relationship

Aspen Groves are peer specializations. Aspen health, routing, context, evidence, memory, connector, swarm, legal, persistence, and case-specific mechanisms should be executable in their own repositories or a neutral shared execution surface. AKOS may consume their receipts; it should not be required as the owner of their health runtime.

## Tower Relationship

Tower is the polyglot technology-selection and proof peer. AKOS may ask Tower to compare implementation boundaries and proof classes. Tower does not receive project authority from AKOS, and AKOS does not own Tower's registry or technology decisions.

## Current Repair Wave

This wave is intentionally **anti-overgovernance**:

1. Root AKOS manifest changed from repository ownership/governance claims to operator-directed execution support.
2. Current state changed from governance-root/locked-topology semantics to peer composition.
3. Confirmed mutiny findings in active contracts/ADRs are being repaired without deleting history or strong mechanisms.
4. A regression test will enforce operator non-displacement on current active authority surfaces.
5. ECHO, Tower, and Aspen are being strengthened as independent capability peers rather than AKOS subordinates.

## Completion Rule

AKOS may claim a capability delta only when the implementation exists and its claimed behavior has been read back or executed with appropriate evidence.

AKOS may never claim that governance itself is the capability delta unless the requested objective is specifically governance work.

## Highest-Leverage Next Action

Finish the active authority-boundary repair, then use AKOS for what it is strongest at: compose the new ECHO innovation engine, Tower technology portfolio logic, and Aspen Grove frontier routing into an operator-directed mesh without recreating a governance hierarchy.

## Machine Summary

```json
{
  "document": "CURRENT_STATE",
  "version": "0.8.0",
  "status": "active_draft",
  "project_direction_authority": "OPERATOR",
  "akos_role": "architecture_execution_support",
  "machine_project_direction_authority": false,
  "selection_grants_ownership": false,
  "topology_grants_authority": false,
  "receipt_grants_project_authority": false,
  "peer_mesh": ["ECHO", "the-tower-of-babel", "aspen-grove-core", "pro-code", "Pro_Code", "glaciereq-excellence-core"],
  "current_wave": "operator_non_displacement_and_capability_mesh"
}
```
