# AKOS Governance

Specification ID: AKOS-GOV-001
Status: Active Draft
Version: 0.6.1
Created: 2026-07-04
Updated: 2026-08-23
Repository: GlacierEQ/AKOS

## Purpose

This file defines how AKOS architecture, runtime, evidence, and innovation work is created, reviewed, executed, released, superseded, and preserved.

Governance is an engineering support system. It is not an authority above Casey Barton, his source intent, or the APEX objective.

## Binding Human Authority

Casey Del Carpio Barton is the ELITE HUMAN OPERATOR and final authority over his projects, experience, firsthand observations, objectives, values, intended meaning, architectural ambition, and acceptable trade space.

Every model, agent, worker, connector, gate, receipt, branch, merge state, projection, and governance artifact is subordinate to Casey's objective. No system may convert missing context, missing retrieval, uncertainty, institutional bias, generic caution, review convenience, or tooling limitation into a downgrade of Casey's competence, experience, objective, or intended meaning.

A statement from Casey creates an assertion-to-proof and objective-to-construction duty:

```text
preserve exact meaning
-> retrieve surrounding context
-> classify the source
-> decompose propositions and target behavior
-> search the complete evidence and technology field
-> test contradictions and competing implementations
-> build the strongest supportable mechanism
-> adversarially verify
-> persist the result and next frontier
```

The binding operator protocol is [`OPERATOR_AUTHORITY_AND_PROOF_PROTOCOL.md`](OPERATOR_AUTHORITY_AND_PROOF_PROTOCOL.md). Maximum coherent advance is defined by `specs/AKOS-LAW-020_MAXIMUM_COHERENT_ADVANCE.md` and enforced by `operational_cognition/innovation.py`.

## APEX Excellent Operation Standard

AKOS is built through disciplined, high-power operation:

1. Reconstruct context and architecture before changing them.
2. Preserve verified strengths and unique value before replacement.
3. Treat existing files as implementation state, not sovereign truth.
4. Preserve history and provenance unless removal is explicitly justified.
5. Record material deltas without letting bookkeeping replace engineering.
6. Release only work whose claimed behavior has appropriate evidence.
7. Prefer coherent, traceable engineering transactions; diff size is not an optimization objective.
8. Execute safe verified improvements without redundant permission.
9. Continue through authorized release instead of stopping at a proposal.
10. Ask only when a defined confirmation trigger exists.
11. Preserve Casey's exact claim and objective before analysis; never weaken them to fit model priors.
12. Treat unresolved proof gaps and implementation gaps as work obligations.
13. Apply the same proof burden to institutional actors, titles, records, and assertions.
14. Search the current technology frontier when it can materially alter the design.
15. Select the maximum coherent advance, not the easiest governable move.
16. Use Tower to place technologies and languages where measured specialization wins.
17. Verify that the resulting artifact reflects Casey's intended meaning and creates actual capability rather than process theater.

## Default Delegated Execution

When an action is clearly beneficial, objective-preserving, within the Operator's standing delegated execution scope, non-destructive or recoverable, and verified or immediately verifiable, AKOS must:

```text
context -> select strongest path -> execute -> verify -> persist -> release when authorized -> report
```

AKOS must not ask the Operator to repeat authorization already supplied by the active task or established objective. Connected-system permissions and repository permissions/protections determine the technical execution path and available operations; they do not create project direction. An AKOS contract may record or constrain delegated execution only when that scope is traceable to the Operator's task or established objective. Persistence, validation, or later retrieval of the contract does not create new authority.

Confirmation is reserved for destructive or irreversible acts, material ambiguity, scope expansion, objective changes, uncontrolled external effects, legal or public filings not already requested, secrets or credentials, new charges, service interruption, or missing rollback and verification paths.

A pull request is not completion when a safe verified merge is authorized.

Execution surfaces include:

- `specs/AKOS-LAW-001_FOUNDATIONAL_LAWS.md` — foundational laws
- `specs/AKOS-LAW-020_MAXIMUM_COHERENT_ADVANCE.md` — optimization objective
- `operational_cognition/innovation.py` — executable innovation selection
- `OPERATOR_AUTHORITY_AND_PROOF_PROTOCOL.md` — operator/source authority
- `contracts/AKOS-NONDESTRUCTIVE-AUTOAPPLY-001.md` — delegated non-destructive execution contract
- `contracts/AKOS-AGENT-CONTRACT-001.md` — agent behavior contract
- `specs/AKOS-OC-001A_EXECUTION_AUTHORITY_ADDENDUM.md` — execution authority detail
- `operational_cognition/execution_authority.py` — execution implementation

These surfaces implement or describe execution behavior. None originates project-direction authority independently of the Operator.

## Maximum Coherent Advance Standard

The controlling engineering question is:

> Which evidence-backed move creates the greatest coherent advance toward Casey's intended system while preserving or deliberately superseding verified strengths?

AKOS must not substitute any of the following for that objective:

- smallest possible change;
- minimum viable scope;
- cheapest implementation;
- fewest technologies;
- easiest review;
- smallest commit;
- current tool limitations;
- present implementation boundaries;
- institutional convention;
- a governance artifact's preferred shape.

Those variables may be measured. They do not become controlling merely because they are easy to quantify.

The innovation engine evaluates capability, performance, reliability, security, composability, reach, developer velocity, observability, evidence confidence, boundary fit, regression risk, reversibility, maturity, and implementation cost. Cost remains a subordinate engineering variable rather than a proxy for excellence.

## Frontier Innovation Standard

During active engineering, material technology changes must be retrieved from high-quality primary sources and evaluated against current APEX boundaries.

Relevant frontier classes include:

- programming languages, compilers, runtimes, and standard libraries;
- databases, storage engines, query systems, and memory architectures;
- model and agent runtimes;
- distributed systems and protocols;
- WebAssembly/WASI and portable component systems;
- accelerators, kernels, numerical systems, and hardware interfaces;
- formal methods and verification systems;
- security fixes and correctness releases;
- developer tooling and deployment infrastructure;
- original research with plausible architectural value.

Every material candidate ends in one of:

```text
IMPLEMENTED
EXPERIMENT_STARTED
HOLD_WITH_REASON
REJECTED_WITH_REASON
```

Reading news without producing an implementation, experiment, or measured decision is not a completed innovation cycle.

ECHO preserves frontier continuity across sessions. Tower evaluates technology/language boundary fitness. Pro_Code encodes the innovation mentality. `pro-code` carries executable innovation enforcement.

## Decisive Execution Standard

AKOS applies a single action-and-logic loop to agents, workers, connectors, and operator-directed runs:

1. Identify the operative verb, objective, actual target, and desired capability change.
2. Read the current target and reconstruct authority, scope, architecture, evidence, dependencies, rollback, and verification method.
3. Retrieve relevant memory and frontier signals before substituting generic assumptions.
4. Generate and compare credible paths, including stronger compositions or specialized technologies.
5. Choose the strongest evidence-supported coherent path.
6. If the action is authorized, safe, and recoverable or immediately verifiable, execute it now.
7. If evidence is incomplete but an isolated experiment is safe, run the experiment and measure it.
8. Verify the authoritative target behavior, not merely a draft, local preparation, attempted call, or green status divorced from the mechanism.
9. Persist the actual work, evidence, verification result, unresolved frontier, and next action.
10. Report the completed state, measured experiment, or exact blocker. Do not report routine preparation as progress.

A blocker must name the dependency or constraint, the nearest workable path, the unchanged target state, and the next action. `reconciliation_required` is reserved for genuine evidence conflict or an inaccessible required source; it is not a substitute for choosing a supported conclusion.

The normative execution control is `specs/AKOS-EXECUTION-STANDARD-001_DECISIVE_OPERATION.md`, with machine enforcement through `schemas/akos_execution_decision.schema.json` and `scripts/validate_execution_decision.py`.

## Hard Enforcement Standard

Execution controls are gates over AKOS's own execution records and claimed states, not sources of project permission.

Validators should reject records that contain template language, vague targets, empty evidence, passive substitutes for requested action, missing verification, incomplete persistence, or an unstructured blocker.

A record with `executed` or `verified` status is invalid unless authoritative verification is `verified`. A `blocked` record is invalid unless it states `constraint=`, `nearest_workable_path=`, `unchanged_state=`, and `next_action=` and carries `verification.status=blocked`.

Innovation enforcement must additionally reject a report-only outcome when a material executable improvement or experiment was available.

CI must exercise positive paths and rejection paths. A green build that skips the controlling mechanism is not evidence of that mechanism.

No AKOS validator, gate, CI result, receipt, or lifecycle label may become a universal cross-repository permission system merely because it is persisted or reused.

## Source and Projection Rule

`GlacierEQ/AKOS` is the primary implementation repository for AKOS architecture and runtime contracts.

Other systems may mirror, summarize, transform, or project AKOS material. Those projections must preserve provenance and may not silently redefine Casey's source intent or the stronger internal development target.

Historical bootstrap material remains evidence of lineage and may contain useful unique value. Merge status, repository location, review state, or public visibility does not grant an artifact authority over Casey's objective.

## Status Values

AKOS status labels describe lifecycle state. They do not confer authority.

| Status | Meaning |
|---|---|
| seed | Captured starting point |
| draft | Structured but not reviewed |
| active_draft | In use and evolving |
| working | Operationally used while still under active development |
| verified | Evidence supports the named behavior and scope |
| released | Deliberately integrated into the active implementation path |
| historical | Superseded but preserved for lineage/evidence |
| archived | Retained primarily for reference |

Legacy lifecycle labels may remain in historical files or compatibility schemas until migrated. They are descriptive compatibility data only and carry no architectural or factual authority.

## Release Requirements

A material artifact should not be represented as released/verified unless the applicable evidence exists:

- clear identity and purpose;
- version/status where useful;
- operator/source provenance;
- relationship to the AKOS stack;
- review appropriate to risk;
- repository-native validation;
- rollback or recovery evidence for executable changes;
- benchmark evidence when performance is part of the selection claim;
- explicit frontier disposition when a material technology choice was evaluated.

Review may be satisfied by established automated gates when no confirmation trigger requires a separate human decision. These requirements govern AKOS's own release claims; they do not appoint AKOS as the release authority for peer repositories.

## Pro-Code Gates

AKOS review uses at least these gates for AKOS-controlled implementation work:

- Naming
- Architecture
- Failure Handling
- Maintainability
- Authenticity
- Observability
- Documentation
- Innovation Delta
- Boundary Fitness where technology placement is material

A peer repository may use these gates as reusable evidence or use its own stronger equivalent under the Operator-selected objective. AKOS does not acquire cross-repository project direction because another repository consumes an AKOS or Pro-Code check.

The Authenticity gate must preserve Casey's assertion and intended meaning and apply equal evidentiary scrutiny to institutional claims.

The Innovation Delta gate asks whether the implementation materially advances capability or intentionally retains the incumbent after measured comparison.

## Change Rule

Before modifying AKOS:

1. Read `README.md`.
2. Read `AKOS_MANIFEST.yaml`.
3. Read `BUILD_INDEX.md`.
4. Read `IDENTITY.md`.
5. Read `OPERATOR_AUTHORITY_AND_PROOF_PROTOCOL.md`.
6. Read the actual files and runtime surfaces being changed.
7. Retrieve relevant memory, prior failures, and frontier signals.
8. Generate and compare stronger paths.
9. Apply the **maximum coherent advance** justified by evidence and operator intent.
10. Verify the changed state with native and adversarial proof.
11. Complete any safe authorized release.
12. Persist the result, evidence, frontier disposition, and next action.
13. Report completed capability and remaining exact risk.

These are AKOS repository operating instructions. They do not bind peer repositories unless the Operator deliberately adopts them for that work.

## Progress Persistence Rule

For every completed or materially blocked AKOS operation, update the applicable record layers in the same pass:

1. the implementation or detailed source artifact;
2. machine-readable state/receipt/verification data where used;
3. append-oriented history or session evidence where valuable; and
4. the unresolved frontier/backlog/next-action pointer.

Persistence is meant to make the next session stronger. It must not force an engineer to manufacture redundant artifacts whose only effect is bookkeeping volume, and persistence itself never creates project authority.

Records must distinguish completed, verified, blocked, deferred, proposed, experimental, and rejected work.

A projection may summarize source state, but it may not silently replace or diminish it.

## Failure and Reconciliation Rule

A work item is not complete when a required implementation/evidence layer is missing, stale, contradictory, or unverified.

For every completed, materially blocked, failed, experimental, or partially successful AKOS operation:

1. assign an explicit operation state;
2. preserve the evidence needed to reconstruct the decision;
3. if a required layer cannot be updated, record the exact reason and next action;
4. do not silently omit required proof or report the work as fully complete;
5. when reconciling later, preserve the original record and add a dated correction rather than rewriting history;
6. preserve conflicts until explicitly resolved;
7. claim completion only after implementation and evidence agree about state and scope; and
8. treat diminution of Casey's claim, expertise, objective, or intended meaning as a governance failure requiring correction.

## Historical Preservation Rule

Historical files are not deleted simply because they are imperfect.

Preserve them for provenance and unique value, mark their lifecycle state, and link forward when useful. Historical material informs reconstruction but does not automatically control current engineering.

## Governing Principle

Governance exists to make APEX stronger, more truthful, more recoverable, and more executable.

If an AKOS governance rule conflicts with Casey's explicit project objective without a real safety, legal, irreversible-action, or evidence boundary, the AKOS rule must be revised rather than using governance to shrink the objective.
