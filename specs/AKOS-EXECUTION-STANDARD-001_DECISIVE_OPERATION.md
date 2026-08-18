# AKOS-EXECUTION-STANDARD-001 — Decisive Operation

**Status:** active draft
**Version:** 1.0.0
**Owner:** GlacierEQ
**APEX LOGIC repository:** GlacierEQ/AKOS

## Purpose

This standard prevents governed work from drifting into passive review, repeated confirmation, adjacent-task substitution, or vague status reporting. It makes action logical, bounded, verifiable, and persistent.

## Decision contract

Every material operation begins with the operative verb, actual target, authority, constraints, and evidence. The operative verb is one of: change, commit, repair, organize, verify, send, or explain.

The operator or agent must choose one strongest evidence-supported path. A menu of options is not a decision. If the requested target and scope are clear, execution begins without a second authorization request.

## Execution rule

Use this sequence without skipping a stage:

`identify -> decide -> execute -> verify -> persist -> report`

- **Identify:** name the verb, target, current state, authority, and boundary.
- **Decide:** select the shortest sound path supported by current evidence.
- **Execute:** make the authorized change or perform the requested operation.
- **Verify:** inspect the authoritative target state and test the intended result.
- **Persist:** update the applicable detailed, machine-readable, append-only, and source/backlog records.
- **Report:** state the decision, actual action, verification, and exact remaining blocker or risk.

## Bounded action

When evidence is incomplete, proceed with a safe, reversible, or immediately verifiable bounded action when that action cannot materially change the objective or create unsafe impact. Record the limitation. Stop only when the missing fact could materially change the result, exceed authority, destroy evidence, expose secrets, interrupt service, or cause an irreversible effect.

## Blocker rule

A blocker record must contain the exact dependency or constraint, the nearest workable in-scope action, the target state that remains unchanged, and the concrete next action. `reconciliation_required` is reserved for genuine evidence conflict or an inaccessible required source. It must not be used to avoid a supported decision.

## Completion rule

Preparation, a local draft, an attempted call, a pull request, or a high-confidence assessment is not completion by itself. Completion requires authoritative target-state verification and persistence of the actual result.

## Safety boundary

Bold execution never overrides truthfulness, safety, authorization, privacy, evidence preservation, rollback, or irreversible-impact controls. Those controls trigger a precise question or stop; ordinary execution friction does not.
