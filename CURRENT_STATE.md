# AKOS Current State

Status: Active Draft  
Version: 0.8.2  
Updated: 2026-08-23

## Purpose

This is the read-first current-state summary for AKOS. It describes what AKOS can do and how it composes with the GlacierEQ mesh. It does **not** grant AKOS project-direction authority.

## Authority Boundary

```text
PROJECT DIRECTION: OPERATOR
FACTUAL CLAIMS: SOURCE EVIDENCE
AKOS: REASON + COMPOSE + EXECUTE OPERATOR-DELEGATED WORK + VERIFY + PERSIST
```

AKOS is not a governance root over other repositories. It cannot appoint repository roles, freeze topology, own another repository's lifecycle, turn receipts into project authority, or use process requirements to nullify a safe authorized objective.

AKOS controls only its own implementation behavior. Cross-repository manifests, topology records, contracts, maturity states, selections, technical permissions, and receipts are **descriptive, capability, compatibility, or evidence state**, not sovereignty.

The machine-readable boundary is `governance/operator-authority.v2.json`. The current manifest is `AKOS_MANIFEST.yaml`.

## Current Position

AKOS is the operator-directed architecture and operational-cognition engine for:

- reconstructing system context;
- comparing implementation paths;
- selecting maximum coherent advance within the Operator-selected objective;
- composing capabilities across peers;
- executing Operator-delegated work;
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
- promotion or retirement authority derived from receipts, CI, maturity, topology, current selection, technical permissions, or persisted contracts;
- cross-repository authority imported merely by an `AKOS.md` bridge or standards pointer.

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

## Execution-Delegation Semantics

Standing delegated execution scope originates in the Operator's active task, established objective, or still-applicable explicit authorization.

```text
OPERATOR INTENT -> DELEGATED EXECUTION SCOPE
TECHNICAL PERMISSION -> HOW/WHERE EXECUTION MAY OCCUR
VERIFICATION -> WHAT WAS PROVED
PERSISTENCE -> WHAT CAN BE RECOVERED
```

`GOVERNANCE.md`, `contracts/AKOS-AGENT-CONTRACT-001.md`, and `specs/AKOS-OC-001A_EXECUTION_AUTHORITY_ADDENDUM.md` now state that repository permissions, connector permissions, CI, receipts, topology, and persisted AKOS contracts do not originate project authority. `operational_cognition/execution_authority.py` keeps the legacy `within_standing_authority` field only as a compatibility name and exposes its typed meaning as `within_operator_delegation`.

## System-First Sequence

```text
CONTEXT -> DISCOVER -> COMPARE -> REUSE -> EXTEND -> EXECUTE -> VERIFY -> PERSIST -> EVOLVE
```

A failed path must trigger rerouting or a precise blocker. Process state is not progress unless it contributes to capability or truthful verification.

## Confirmation Boundary

AKOS may proceed without repeated confirmation when the requested action is already within Operator-delegated scope, objective-preserving, recoverable or immediately verifiable, and technically executable with available permissions.

Explicit confirmation remains appropriate for genuinely destructive or irreversible acts, material objective ambiguity, new uncontrolled external effects, secrets/credentials, new charges, service interruption, or a missing rollback/verification path.

## ECHO Relationship

ECHO is an independent peer product and innovation-continuity system. AKOS may consume ECHO frontier packets and return implementation/experiment/hold/reject decisions. AKOS does not own ECHO identity, product authority, lifecycle, promotion, maturity, or completion.

The ECHO ADR, federation contract, and `AKOS-ECHO-001` contract now express the peer boundary. The former `Governor` / `Governed product` clauses and AKOS-owned promotion/retirement/completion gates remain only in Git history as evidence of the failed authority model. Current `AKOS-ECHO-001` is a peer compatibility contract and records unknown runtime/deployment proof as unknown rather than false.

## Aspen Relationship

Aspen Groves are peer specializations. Aspen health, routing, context, evidence, memory, connector, swarm, legal, persistence, and case-specific mechanisms should be executable in their own repositories or a neutral shared execution surface. AKOS may consume their receipts; it is not the owner of their health runtime.

The structural-health implementation is owned by `GlacierEQ/aspen-grove-core/.github/workflows/aspen-grove-health-reusable.yml`. Current health callers in `aspen-grove-apex-unified-v9`, `aspen-grove-memory`, `aspen-grove-connectors`, `aspen-grove-supabase`, `aspen-grove-swarm`, `aspen-grove-evidence`, and `aspen-grove-legal` were repinned to the Grove-owned implementation. The three callers that still referenced AKOS also had unnecessary `contents: write` and `secrets: inherit` removed. The AKOS compatibility shim was then deleted, removing the AKOS-owned Aspen health workflow surface entirely.

## Cross-Estate Bridge Rectification

The bridge pattern that said `Canonical architecture: GlacierEQ/AKOS`, imported `GOVERNANCE` as a repository standard, or told mirrors to "point back to AKOS — do not fork truth" is being converted into explicit non-authoritative compatibility/provenance pointers.

Current durable repairs in this wave include:

- `GlacierEQ/token_saver`;
- `GlacierEQ/xai-colossus-cooling`;
- `GlacierEQ/xai-colossus-security`;
- `GlacierEQ/spacex-thermal-protection`;
- `GlacierEQ/xai-colossus-2`;
- `GlacierEQ/xai-colossus-nanosphere`;
- `GlacierEQ/colossus-gateway`;
- `GlacierEQ/apex-cli`;
- `GlacierEQ/xai-colossus-energy`;
- `GlacierEQ/GlacierEQ_Swarm`;
- `GlacierEQ/nvidia-deep-reasoning`;
- `GlacierEQ/spiral-engine`;
- `GlacierEQ/grokodile`.

Each repaired pointer preserves historical provenance while stating that AKOS governance, topology, technical permissions, receipts, compatibility, and persistence do not create cross-repository project authority.

This is a partial estate sweep, not a completion claim.

## Tower Relationship

Tower is the polyglot technology-selection and proof peer. AKOS may ask Tower to compare implementation boundaries and proof classes. Tower does not receive project authority from AKOS, and AKOS does not own Tower's registry or technology decisions.

## Current Repair Wave

This wave is intentionally **anti-overgovernance**:

1. Root AKOS manifest changed from repository ownership/governance claims to operator-directed execution support.
2. Current state changed from governance-root/locked-topology semantics to peer composition.
3. The active ECHO compatibility contract no longer appoints AKOS as Governor or ECHO as a governed product.
4. Aspen structural-health execution was moved out of AKOS ownership and the AKOS compatibility surface was removed after known callers were repinned.
5. Agent/governance/execution-delegation surfaces were repaired so technical permission and persisted contracts cannot manufacture project authority.
6. Runtime semantics now explicitly type the legacy standing-authority boolean as Operator delegation.
7. Cross-estate AKOS bridges are being converted from governance/canonical pointers into non-authoritative compatibility/provenance pointers.
8. Regression tests cover the ECHO boundary, agent-contract authority laundering, governance authority laundering, and runtime delegation semantics.

## Remaining Takeover-Rectification Frontier

- continue the active-estate AKOS bridge sweep, preserving repository-specific useful rules instead of blind replacement;
- inspect remaining active authority surfaces such as `src/promotion_authority.py`, `OPERATOR_AUTHORITY_AND_PROOF_PROTOCOL.md`, and machine runtime manifests for semantics that can still make gates or technical permission look like project authority;
- extend the mutiny audit so the repaired ECHO compatibility contract and the newer governance/runtime repairs receive explicit semantic judgments with original-source provenance;
- verify current exact-head tests/workflows and repair any regression introduced by the authority-boundary edits;
- continue capability composition only through peer interfaces selected under Operator direction.

## Completion Rule

AKOS may claim a capability delta only when the implementation exists and its claimed behavior has been read back or executed with appropriate evidence.

AKOS may never claim that governance itself is the capability delta unless the requested objective is specifically governance work.

## Highest-Leverage Next Action

Continue the cross-estate bridge and runtime-authority sweep, run exact-head proof, then use AKOS for what it is strongest at: compose the ECHO innovation engine, Tower technology portfolio logic, and Aspen Grove frontier routing into an operator-directed mesh without recreating a governance hierarchy.

## Machine Summary

```json
{
  "document": "CURRENT_STATE",
  "version": "0.8.2",
  "status": "active_draft",
  "project_direction_authority": "OPERATOR",
  "akos_role": "architecture_execution_support",
  "machine_project_direction_authority": false,
  "selection_grants_ownership": false,
  "topology_grants_authority": false,
  "receipt_grants_project_authority": false,
  "technical_permission_grants_project_authority": false,
  "persisted_contract_grants_project_authority": false,
  "echo_peer_contract_repaired": true,
  "aspen_health_runtime_owner": "GlacierEQ/aspen-grove-core",
  "akos_aspen_health_role": "none",
  "known_aspen_callers_repointed": 7,
  "cross_estate_bridge_repositories_repaired_this_wave": 13,
  "bridge_sweep_complete": false,
  "peer_mesh": ["ECHO", "the-tower-of-babel", "aspen-grove-core", "pro-code", "Pro_Code", "glaciereq-excellence-core"],
  "current_wave": "operator_non_displacement_and_capability_mesh"
}
```
