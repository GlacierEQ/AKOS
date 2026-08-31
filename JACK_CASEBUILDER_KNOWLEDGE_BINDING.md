# JACK THE RIPPER — CASEBUILDER KNOWLEDGE BINDING

## Function

AKOS is how Jack knows what is known.

Jack's Casebuilder / Allegation Forge consumes evidence, event history, memory, and records, but AKOS must preserve source class and proof state before any legal proposition is promoted.

## Knowledge graph

The minimum Jack knowledge graph is:

`SOURCE -> FACT -> EVENT -> ACTOR -> ALLEGATION -> ELEMENT -> CONTRADICTION -> HARM -> REMEDY`

with cross-links for:
- knowledge / notice;
- mental state;
- defenses;
- rebuttals;
- damages;
- discovery;
- accountability paths.

## Epistemic states

Facts use:
`VERIFIED | CORROBORATED | SUPPORTED | REPORTED | INFERRED | HYPOTHESIS | CONTRADICTED | DISPROVEN | QUARANTINED`.

Elements use:
`PROVEN | SUPPORTED | DISPUTED | MISSING`.

Allegations use:
`RAW | STRUCTURED | SOURCED | CORROBORATED | ELEMENT_MAPPED | DEFENSE_TESTED | HARDENED | PLEADING_READY | REFERRAL_READY | TRIAL_READY`.

No transition is permitted merely because:
- the allegation is repeated;
- an AI summary labels it true;
- a page is old or prominent;
- a source sounds official;
- the theory is strategically attractive.

## Source lineage

Every proposition must be able to answer:
- exact source;
- source class;
- source date;
- original vs derivative;
- direct vs inferential;
- authentication state;
- contradictions;
- later refinement;
- supersession state.

If sources conflict, AKOS preserves both and creates a contradiction object. It does not silently select a winner.

## Unknown actors

Unknown identity is a knowledge gap, not disappearance of the event.

Create a stable Doe actor object with:
- actor class;
- organization;
- event;
- observed conduct;
- authority claimed;
- expected identifying records;
- discovery targets.

## Knowledge / intent

Mental state is built only from evidence such as notice, signed documents, communications, system access, direct statements, prior complaints, correction requests, audits, repeated conduct, or subsequent action after notice.

AKOS distinguishes mistake, negligence, recklessness, knowing conduct, and purposeful conduct.

## Pattern

One event proves one event. Pattern objects require verified common mechanisms across multiple events and must identify the shared actor, method, policy, supervisor, record defect, or other connecting feature.

## Prime directive

TURN EVERY MATERIAL EVENT INTO A PROPOSITION THAT CAN BE PROVEN, ATTACKED, STRENGTHENED, AND USED.

AKOS supplies the proof-bound knowledge state. OPERATOR decides how that state is used.


## Jack V3 knowledge binding — 2026-08-30 HST

The active Jack machine is:

- execution state: `GlacierEQ/apex-legal-case/case-master/casebuilder/CASEBUILDER_STATE.json`
- schema: `glaciereq.jack-casebuilder.v3`
- CASEBRAIN bridge: `GlacierEQ/SUPERLUMINAL_CASE_MATRIX/CASEBRAIN_V3/src/adapters/jack-casebuilder-bridge.ts`
- CASEBRAIN schema mirror: `CASEBRAIN_V3/schemas/jack-casebuilder-v3.schema.json`

AKOS recognizes the additional first-class objects:
`KNOWLEDGE_EVIDENCE`, `MENTAL_STATE_EVIDENCE`, `CAUSATION`, `DAMAGE`, `ALLEGATION_SUPPORT_CHAIN`, `ALLEGATION_COLLISION`, and `HARDENING_TARGET`.

### Truth separation

Jack proof tier and lifecycle state are operational metadata, not truth classes.

- `TIER_1_DIRECTLY_PROVEN` does not turn the allegation itself into an established fact.
- `PLEADING_READY` does not establish liability.
- `REFERRAL_READY` does not establish an offense, ethical violation, or administrative violation.
- graph density and cross-source convergence strengthen evidentiary support but do not replace element analysis.

CASEBRAIN truth classes remain the acceptance boundary. The Jack-to-CASEBRAIN adapter maps live allegations to `LEGAL_HYPOTHESIS`, terminally disproved allegations to `REJECTED`, and superseded allegations to `SUPERSEDED`. Facts are classified from their own fact-state evidence.

### Referential integrity

Before Jack state is accepted into the knowledge plane, every allegation reference must resolve to the corresponding first-class fact, element, contradiction, knowledge, causation, harm, defense, rebuttal, discovery, remedy, accountability, and hardening object.

Dangling references fail closed.

### Empty lanes

An empty mental-state lane is valid. AKOS must prefer `0 source-bound mental-state objects` over invented motive or intent.

Acceptance receipt:
`CASEBUILDER_LIFECYCLE_DOES_NOT_PROMOTE_TRUTH_CLASS`.
