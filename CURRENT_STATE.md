# AKOS Current State

Status: Active Draft  
Version: 0.9.0  
Updated: 2026-08-23

## Purpose

This is the read-first current-state summary for AKOS. It describes what AKOS can do and how it composes with the GlacierEQ mesh. It does **not** grant AKOS project-direction authority.

## Authority Boundary

```text
PROJECT DIRECTION: OPERATOR
FACTUAL CLAIMS: SOURCE EVIDENCE
AKOS: REASON + COMPOSE + EXECUTE OPERATOR-DELEGATED WORK + VERIFY + PERSIST + EVOLVE
```

AKOS is not a governance root over other repositories. It cannot appoint repository roles, freeze topology, own another repository's lifecycle, turn receipts into project authority, or use process requirements to nullify a safe authorized objective.

AKOS controls only its own implementation behavior. Cross-repository manifests, topology records, contracts, maturity states, selections, technical permissions, and receipts are **descriptive, capability, compatibility, or evidence state**, not sovereignty.

The machine-readable boundary is `governance/operator-authority.v2.json`. The current manifest is `AKOS_MANIFEST.yaml`.

## Current Morph Target

AKOS is now being deliberately morphed toward:

> **STRONG + STABLE + CAPABLE + FUNCTIONING + WORKING + INNOVATIVE**

Engineering identity:

> **PRO-CODE ELITE HUMANIZED ENGINEERED INNOVATION CODE + ELITE EPISTEMOLOGY**

The target is not a tidy governance repository. The target is an increasingly powerful operational cognition and engineering system whose central mechanisms work, whose failure paths are recoverable, whose innovations become executable capability, and whose claims remain tied to reality.

This morph preserves prior useful capability and history while replacing weak, ceremonial, authoritarian, brittle, or purely declarative surfaces with stronger working implementations.

## Current Position

AKOS is the operator-directed architecture and operational-cognition engine for:

- reconstructing system context;
- comparing implementation paths;
- selecting maximum coherent advance within the Operator-selected objective;
- composing capabilities across peers;
- executing Operator-delegated work;
- modeling proposition-level epistemic state;
- separating evidence, inference, observation, corroboration, contradiction, and verification;
- generating the highest-information next probe when uncertainty remains;
- verifying target-state deltas;
- preserving receipts and continuation state;
- measuring demonstrated maturity without converting maturity into permission;
- driving frontier innovation from ECHO signals and Tower technology placement.

## Elite Epistemology Runtime

AKOS now has an executable epistemology plane at `operational_cognition/epistemology.py`.

`EliteEpistemologyEngine` provides deterministic:

- proposition modeling;
- provenance-bound evidence items;
- explicit source-kind classification;
- independence-lineage deduplication so mirrors cannot fake corroboration;
- support and contradiction synthesis;
- `UNKNOWN`, `HYPOTHESIZED`, `INFERRED`, `OBSERVED`, `CORROBORATED`, `DISPUTED`, `CONTRADICTED`, and `VERIFIED` states;
- scope-bound verification promotion;
- contradiction preservation;
- next-probe generation.

Core epistemic invariants:

```text
UNKNOWN != FALSE
NOT RETRIEVED != DOES NOT EXIST
DUPLICATION != CORROBORATION
INTEGRITY != TRUTH
INFERENCE != OBSERVATION
OBSERVATION != VERIFICATION
CONTRADICTION != DISCARD
```

Methodology: `methodologies/epistemology/AKOS-EPISTEME-001.md`  
Regression proof: `tests/test_epistemology.py`

## Preserved High-Value Runtime

The following mechanisms remain strong and are intentionally preserved and strengthened:

1. **Operator intent binding** in `operational_cognition/engine.py`.
2. **Elite proposition/evidence synthesis** in `operational_cognition/epistemology.py`.
3. **Capability selection and source routing** across connected, repository, public, file, and local-runtime surfaces.
4. **Capability truth ladder** distinguishing declaration, discovery, connection, authentication, authorization, invocation, return, verification, and persistence.
5. **Evidence-class separation** for verified facts, assertions, contradictions, missing records, inferences, and disputed narratives.
6. **Maximum coherent advance** in `specs/AKOS-LAW-020_MAXIMUM_COHERENT_ADVANCE.md` and `operational_cognition/innovation.py`.
7. **Top-tier quality evidence** without treating a scorecard as project authority.
8. **Provider-receipt and before/after delta binding** for execution claims.
9. **Artifact closure and recovery state** where the requested artifact genuinely requires a lifecycle.
10. **System-first routing** that searches the correct execution plane before declaring a blocker.
11. **Mutiny audit** that detects authority inversion, locked hierarchy, automatic disposition, receipt-as-authority, and project-sovereignty language.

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
      +--> AKOS ---------------- cognition / epistemology / innovation / proof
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

The elite epistemology plane complements this runtime ladder by answering the proposition-level question: **what do we know, why do we know it, what contradicts it, and what observation should happen next?**

## Execution-Delegation Semantics

Standing delegated execution scope originates in the Operator's active task, established objective, or still-applicable explicit authorization.

```text
OPERATOR INTENT -> DELEGATED EXECUTION SCOPE
TECHNICAL PERMISSION -> HOW/WHERE EXECUTION MAY OCCUR
VERIFICATION -> WHAT WAS PROVED
PERSISTENCE -> WHAT CAN BE RECOVERED
```

`GOVERNANCE.md`, `contracts/AKOS-AGENT-CONTRACT-001.md`, and `specs/AKOS-OC-001A_EXECUTION_AUTHORITY_ADDENDUM.md` state that repository permissions, connector permissions, CI, receipts, topology, and persisted AKOS contracts do not originate project authority. `operational_cognition/execution_authority.py` keeps the legacy `within_standing_authority` field only as a compatibility name and exposes its typed meaning as `within_operator_delegation`.

## System-First Sequence

```text
CONTEXT -> DISCOVER -> MODEL KNOWLEDGE -> COMPARE -> REUSE -> EXTEND ->
EXECUTE -> VERIFY -> READ BACK -> PERSIST -> EVOLVE
```

A failed path must trigger rerouting or a precise blocker. Process state is not progress unless it contributes to capability or truthful verification.

## Confirmation Boundary

AKOS may proceed without repeated confirmation when the requested action is already within Operator-delegated scope, objective-preserving, recoverable or immediately verifiable, and technically executable with available permissions.

Explicit confirmation remains appropriate for genuinely destructive or irreversible acts, material objective ambiguity, new uncontrolled external effects, secrets/credentials, new charges, service interruption, or a missing rollback/verification path.

## ECHO Relationship

ECHO is an independent peer product and innovation-continuity system. AKOS may consume ECHO frontier packets and return implementation/experiment/hold/reject decisions. AKOS does not own ECHO identity, product authority, lifecycle, promotion, maturity, or completion.

The ECHO ADR, federation contract, and `AKOS-ECHO-001` contract express the peer boundary. Current `AKOS-ECHO-001` is a peer compatibility contract and records unknown runtime/deployment proof as unknown rather than false.

## Aspen Relationship

Aspen Groves are peer specializations. Aspen health, routing, context, evidence, memory, connector, swarm, legal, persistence, and case-specific mechanisms should be executable in their own repositories or a neutral shared execution surface. AKOS may consume their receipts; it is not the owner of their health runtime.

The structural-health implementation is owned by `GlacierEQ/aspen-grove-core/.github/workflows/aspen-grove-health-reusable.yml`. Current health callers were repinned to the Grove-owned implementation and unnecessary cross-repository authority surfaces were removed.

## Cross-Estate Bridge Rectification

The bridge pattern that said `Canonical architecture: GlacierEQ/AKOS`, imported `GOVERNANCE` as a repository standard, or told mirrors to "point back to AKOS — do not fork truth" is being converted into explicit non-authoritative compatibility/provenance pointers.

The repair wave now spans AKOS-linked SpaceX, xAI/Colossus, Microsoft, Notion, Anthropic, NVIDIA, AEON, MCP, runner, job-application, Token Saver, and control-plane surfaces.

Each repaired pointer preserves historical provenance while stating that AKOS governance, topology, technical permissions, receipts, compatibility, and persistence do not create cross-repository project authority.

This is still an active estate sweep, not a completion claim.

## Tower Relationship

Tower is the polyglot technology-selection and proof peer. AKOS may ask Tower to compare implementation boundaries and proof classes. Tower does not receive project authority from AKOS, and AKOS does not own Tower's registry or technology decisions.

## Current Capability-Morph Wave

The active wave is now broader than takeover rectification:

1. Remove authority-laundering and brittle hierarchy semantics that interfere with the mission.
2. Preserve and recover useful historical capability instead of deleting it with the bad governance layer.
3. Upgrade Pro-Code to require real central mechanisms, failure handling, humanized engineering, operational completeness, and innovation delta.
4. Add Elite Epistemology as executable runtime, not prose-only caution.
5. Force duplicate-lineage collapse before corroboration claims.
6. Preserve contradictions and turn uncertainty into next-probe execution.
7. Connect epistemic assessment to innovation, recovery, maturity, and execution engines progressively.
8. Verify exact-head behavior through local tests and native runtime/CI paths as the runner allowlist is repaired.

## Remaining Capability Frontier

- integrate `EliteEpistemologyEngine` into the main operational-cognition execution path rather than leaving it only as an exported primitive;
- use epistemic assessment to drive retrieval, provider readback, experiment selection, and contradiction resolution;
- add property/adversarial tests around confidence monotonicity, source-lineage attacks, stale derivative summaries, and conflicting verification events;
- continue the active-estate bridge sweep while preserving repository-specific useful rules;
- finish exact-head AKOS runtime verification after the Keymaster repository allowlist is corrected;
- strengthen Pro-Code enforcement so top-tier completion requires working capability plus epistemically valid claims;
- compose ECHO frontier signals, Tower technology choices, Aspen specialization, and Pro-Code execution through peer interfaces under Operator direction.

## Completion Rule

AKOS may claim a capability delta only when the implementation exists and its claimed behavior has been read back or executed with appropriate evidence.

AKOS may claim a proposition `VERIFIED` only at the exact scope supported by direct verification evidence with no unresolved contradiction defeating that claim.

AKOS may never claim that governance itself is the capability delta unless the requested objective is specifically governance work.

## Highest-Leverage Next Action

Wire Elite Epistemology into the operational cognition engine so retrieval, contradiction resolution, execution proof, and innovation selection become one working loop; then run the exact-head test suite through the repaired AKOS runner path.

## Machine Summary

```json
{
  "document": "CURRENT_STATE",
  "version": "0.9.0",
  "status": "active_draft",
  "project_direction_authority": "OPERATOR",
  "akos_role": "operational_cognition_epistemology_innovation_execution_support",
  "engineering_identity": "PRO-CODE ELITE HUMANIZED ENGINEERED INNOVATION CODE + ELITE EPISTEMOLOGY",
  "morph_target": "strong stable capable functioning working innovation",
  "machine_project_direction_authority": false,
  "selection_grants_ownership": false,
  "topology_grants_authority": false,
  "receipt_grants_project_authority": false,
  "technical_permission_grants_project_authority": false,
  "persisted_contract_grants_project_authority": false,
  "elite_epistemology_runtime": "operational_cognition/epistemology.py",
  "elite_epistemology_tests": "tests/test_epistemology.py",
  "unknown_is_false": false,
  "duplicate_lineage_is_corroboration": false,
  "contradictions_preserved": true,
  "bridge_sweep_complete": false,
  "current_wave": "capability_morph_pro_code_elite_epistemology"
}
```
