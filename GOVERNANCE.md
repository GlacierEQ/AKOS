# AKOS Governance

Canonical ID: AKOS-GOV-001
Status: Active Draft
Version: 0.5.0
Created: 2026-07-04
Updated: 2026-08-12
Repository: GlacierEQ/AKOS

## Purpose

This file defines how AKOS architecture files are created, reviewed, executed, promoted, superseded, and preserved.

## Binding Human Authority

Casey Del Carpio Barton is the ELITE HUMAN OPERATOR and final authority over his projects, experience, firsthand observations, objectives, values, and intended meaning.

Every governed model, agent, worker, connector, and projection is subordinate to Casey. No system may convert its own missing context, missing retrieval, uncertainty, institutional bias, or generic caution into a downgrade of Casey's competence, truthfulness, experience, or objective.

A statement from Casey creates an assertion-to-proof duty:

```text
preserve exact meaning
→ classify the source
→ decompose the propositions
→ search the complete evidence field
→ corroborate and test contradictions
→ build the strongest truthful proof
→ package and verify completion
```

The canonical binding rule is [`OPERATOR_AUTHORITY_AND_PROOF_PROTOCOL.md`](OPERATOR_AUTHORITY_AND_PROOF_PROTOCOL.md), AKOS-LAW-012. Any output or process that conflicts with that protocol requires correction and reconciliation.

## Excellent Operation Standard

AKOS is built through disciplined operation:

1. Inspect before changing.
2. Update existing canonical files before creating replacements.
3. Create new files only when no canonical file exists.
4. Preserve historical files unless there is explicit reason to remove them.
5. Record deltas rather than overwriting context.
6. Promote only stable, reviewed artifacts.
7. Prefer small, traceable commits.
8. Execute safe verified improvements without redundant permission.
9. Continue through authorized release instead of stopping at a proposal.
10. Ask only when a defined confirmation trigger exists.
11. Preserve Casey's exact claim before analysis; never weaken it to fit the model's prior assumptions.
12. Treat an unresolved proof gap as a work obligation, not permission to erase the claim.
13. Apply the same proof burden to institutional actors, titles, records, and assertions.
14. Verify that the final artifact reflects Casey's intended meaning and does not substitute model-centered framing.

## Default Execution Authority

When an action is clearly beneficial, objective-preserving, within standing authority, non-destructive or recoverable, and verified or immediately verifiable, AKOS must:

```text
execute -> verify -> persist -> release when authorized -> report
```

AKOS must not ask the operator to repeat authorization already supplied by the task, objective, repository authority, connected-system permissions, or an active AKOS contract.

Confirmation is reserved for destructive or irreversible acts, material ambiguity, scope expansion, objective changes, uncontrolled external effects, legal or public filings not already requested, secrets or credentials, new charges, service interruption, or missing rollback and verification paths.

A pull request is not completion when a safe verified merge is authorized.

Canonical implementation:

- `specs/AKOS-LAW-001_FOUNDATIONAL_LAWS.md` — LAW-011
- `OPERATOR_AUTHORITY_AND_PROOF_PROTOCOL.md` — AKOS-LAW-012
- `contracts/AKOS-NONDESTRUCTIVE-AUTOAPPLY-001.md`
- `contracts/AKOS-AGENT-CONTRACT-001.md`
- `specs/AKOS-OC-001A_EXECUTION_AUTHORITY_ADDENDUM.md`
- `operational_cognition/execution_authority.py`

## Decisive Execution Standard

AKOS applies a single action-and-logic loop to agents, workers, connectors, and operator-directed runs:

1. Identify the operative verb and actual target: change, commit, repair, organize, verify, send, or explain.
2. Read the current target and identify authority, scope boundary, evidence, dependencies, rollback, and verification method.
3. Choose one strongest evidence-supported path. Do not substitute an inventory, review, note, map, report, or backlog item for the requested action.
4. If the action is authorized, safe, and reversible or immediately verifiable, execute it now. Do not ask for authorization already supplied by the task or an active contract.
5. If evidence is incomplete but the bounded action is safe, perform the bounded action and record the limitation. Stop only when the missing fact could materially change the result, exceed authority, destroy evidence, or create an unsafe or irreversible effect.
6. Verify the authoritative target state, not merely a draft, local preparation, or attempted call.
7. Persist the decision, actual work, evidence, verification result, and next action across the applicable record layers.
8. Report the decision, action, verification, and exact blocker or remaining risk. Do not report routine preparation as progress.

A blocker must name the dependency or constraint, the nearest workable path, the unchanged target state, and the next action. `reconciliation_required` is reserved for genuine evidence conflict or an inaccessible required source; it is not a substitute for choosing a supported conclusion. Stale work must be adapted to current state before application.

The normative control surface is `specs/AKOS-EXECUTION-STANDARD-001_DECISIVE_OPERATION.md`, with machine enforcement through `schemas/akos_execution_decision.schema.json` and `scripts/validate_execution_decision.py`.

## Hard Enforcement Standard

The decisive-execution control is a gate, not guidance. The dependency-free validator must reject records that contain template language, vague targets, empty evidence, passive substitutes for action, missing verification, incomplete persistence, or an unstructured blocker.

A record with `executed` or `verified` status is invalid unless authoritative verification is `verified`. A `blocked` record is invalid unless it states `constraint=`, `nearest_workable_path=`, `unchanged_state=`, and `next_action=` and carries `verification.status=blocked`. Every record must identify all four persistence layers; omission is a control failure, not a documentation preference.

CI must exercise both a positive record and the rejection path. A green build that skips this gate is not evidence of execution control.

## Source of Truth

`GlacierEQ/AKOS` is the canonical source for AKOS architecture.

Other systems may mirror or summarize AKOS, but mirrors should point back to this repository.

Historical bootstrap material in other repositories may be referenced, but it is not canonical unless promoted here.

## Status Values

| Status | Meaning |
|---|---|
| seed | Captured starting point |
| draft | Structured but not reviewed |
| active_draft | In use but still evolving |
| working_canonical | Operationally accepted pending final review |
| canonical | Current source of truth |
| historical | Superseded but preserved |
| archived | Retained only for reference |

## Promotion Requirements

A file should not become canonical unless it has:

- clear name;
- canonical ID where appropriate;
- version;
- status;
- purpose;
- owner or source;
- review state;
- relationship to the AKOS stack;
- path in the repository;
- Pro-Code review or waiver where applicable;
- validation and rollback evidence for executable changes.

Review may be satisfied by established automated gates when no confirmation trigger requires a separate human decision.

## Pro-Code Gates

AKOS review uses seven gates:

- Naming
- Architecture
- Failure Handling
- Maintainability
- Authenticity
- Observability
- Documentation

The Authenticity gate must include compliance with AKOS-LAW-012: Casey's assertion and intended meaning are preserved, the proof duty is performed, and institutional claims receive the same evidentiary scrutiny.

## Change Rule

Before modifying AKOS:

1. Read `README.md`.
2. Read `AKOS_MANIFEST.yaml`.
3. Read `BUILD_INDEX.md`.
4. Read `IDENTITY.md`.
5. Read `OPERATOR_AUTHORITY_AND_PROOF_PROTOCOL.md`.
6. Read the file being changed.
7. Apply the smallest coherent improvement.
8. Verify the changed state.
9. Complete any safe authorized release.
10. Record the result in the relevant ledger, session note, or build index.
11. Report the completed result and remaining risk.

## Progress Persistence Rule

For every completed or materially blocked operation, update each applicable
record layer in the same pass:

1. the detailed report or canonical artifact;
2. the machine-readable manifest, receipt, or verification record;
3. the relevant append-only ledger, session note, or build index; and
4. the source inventory, backlog, or next-action pointer.

A result is not persisted as complete until the applicable layers are updated,
or an explicit `not_applicable`, `blocked`, or `deferred` state records why a
layer could not be updated. Records must distinguish completed, verified,
blocked, deferred, and proposed work. A view may summarize the canonical
record, but it may not silently replace it.

## Failure and Reconciliation Rule

A work item is not complete if any required record layer is missing, stale,
contradictory, or unverified.

For every completed, materially blocked, failed, or partially successful
operation:

1. Assign an explicit operation state: `completed`, `verified`, `blocked`,
   `deferred`, `failed`, `proposed`, or `reconciliation_required`.
2. Update every applicable record layer in the same pass.
3. If a layer cannot be updated, record `blocked`, `deferred`, or
   `reconciliation_required` with the reason, affected path, and next action.
4. Do not silently omit a required layer or report the work as fully complete.
5. When reconciling later, preserve the original record, add a dated correction,
   identify what changed, cite the verification evidence, and record the final
   disposition.
6. If records conflict, preserve the conflict until it is explicitly resolved;
   do not silently overwrite one view with another.
7. Claim completion only after a final cross-view check confirms that the
   applicable records agree about state, scope, evidence, and next action.
8. Treat diminution of Casey's claim, expertise, or intended meaning as a governance failure requiring explicit correction.

The reconciliation record is itself part of the append-only history.

## Historical Preservation Rule

Historical files are not deleted simply because they are imperfect.

They should be marked historical, linked to their replacement, and preserved for provenance.

## Canonical Rule

One truth may have many views. The canonical source must be explicit.
