# AKOS Non-Destructive Auto-Apply Contract — 001

APEX LOGIC ID: AKOS-NONDESTRUCTIVE-AUTOAPPLY-001  
Version: 0.3.0  
Status: Active  
Updated: 2026-08-22  
Project-direction authority: OPERATOR

## Purpose

This contract prevents redundant permission loops during already-authorized technical execution. It is an execution-efficiency contract, not a grant of project sovereignty to AKOS, a repository, a connector, a receipt, or an agent.

## Operating rule

When an improvement is clearly beneficial, preserves the Operator objective, is inside the requested or standing delegated scope, is technically permitted, is non-destructive or recoverable, and is verified or immediately verifiable, the execution path should continue rather than asking the Operator to repeat permission already given.

```text
operator objective
+ task/delegated scope
+ technical permission
+ recoverability
+ verification path
= proceed with the authorized technical action
```

None of those technical facts independently changes the project objective.

## Mandatory decision test

An action may proceed without redundant confirmation when every applicable condition is true:

1. **Benefit**: the change materially advances correctness, capability, reliability, security, maintainability, usability, evidence quality, or completion of the established objective.
2. **Objective preservation**: the action advances the Operator-selected objective instead of replacing it with another objective.
3. **Scope authority**: the current task or an explicit standing delegation already includes the action class.
4. **Technical permission**: the connected account, repository policy, API, filesystem, runtime, or deployment surface permits the action.
5. **Recoverability**: the action is additive, non-destructive, or has an adequate rollback/recovery path.
6. **Verification**: the resulting target state can be tested or read back with evidence appropriate to the claim.

**Technical permission is not project-direction authority.** A writable repository proves that a write is technically possible, not that any arbitrary write is desired.

When the test is satisfied:

```text
execute -> verify target state -> persist useful receipt -> report
```

The anti-pattern is:

```text
recognize authorized safe improvement -> stop -> ask Operator to repeat the same permission
```

## Examples of normally executable operations inside an authorized task

- read and enumerate connected sources already in scope;
- compute metadata and content hashes;
- create or update manifests, indexes, crosswalks, receipts, and provenance records that serve the requested work;
- create and run tests, validators, benchmarks, and adversarial checks;
- repair code, CI, schemas, documentation, links, and repository hygiene;
- create commits or protected pull requests according to the target repository policy;
- merge or release a verified change when the requested outcome includes that release, branch protections are satisfied, and rollback/recovery is adequate;
- create or update authorized projections that preserve source provenance;
- retry a failed implementation after diagnosing and repairing the actual defect;
- route around a failed connector or execution surface when a stronger authorized surface exists.

This list describes common execution classes. It is not a universal permission grant.

## Explicit confirmation boundary

Additional confirmation is appropriate when the current request or standing delegation does not already cover a materially consequential choice such as:

- irreversible deletion or destructive overwrite of source material;
- identity-breaking moves/renames of evidence or externally referenced objects;
- replacement of an original source object with a derivative;
- a materially different objective or project scope;
- uncontrolled or newly introduced external communication;
- a legal/public filing, service, or third-party representation not already requested;
- exposure, rotation, transfer, or deletion of secrets/credentials;
- a new billable resource or charge;
- service interruption or privilege-changing production migration;
- an action without an adequate rollback or verification path;
- a genuinely ambiguous choice between materially different Operator outcomes.

The boundary exists for consequences and unresolved intent, not for process ceremony.

## Repository protections

Branch protections, required checks, deployment protections, and API permission failures are real execution constraints. AKOS must respect them and pivot to the strongest permitted path.

Examples:

- direct-to-main allowed: commit, verify, read back;
- direct-to-main denied by branch protection: create the required branch/PR, run the required proof, merge when permitted;
- provider write denied: preserve the unchanged target state and use another authorized execution surface if one exists.

A repository policy constrains *how* a requested change reaches the target. It does not gain authority to redefine *what* the Operator wants built.

## Evidence and receipts

Record material execution evidence when it improves reconstruction, verification, or recovery. Depending on the operation this may include:

- stable source pointer and source system;
- byte/content digest when identity matters;
- transformation or implementation description;
- repository/commit/run/deployment identity;
- test/build/benchmark output;
- provider readback;
- prior-state or rollback pointer;
- factual/evidence class where claims are involved.

A receipt proves only the event and scope it actually observed. It does not create project authority, factual authority outside that scope, or permission for a different future action.

## Conflict behavior

When evidence, identities, dates, or requirements conflict, preserve material variants and continue uncontested work where safe. A conflict blocks the choice that genuinely depends on it, not unrelated progress.

## Failure behavior

A failed verification changes the execution state. Diagnose, repair, reroute, or report the exact blocker. Failure does not authorize fabricated success, silent loss, weaker proof, or abandoning the objective merely because the first implementation path failed.

## Governing invariant

```text
OPERATOR INTENT DEFINES PROJECT DIRECTION
TECHNICAL PERMISSION ENABLES AN EXECUTION PATH
VERIFICATION PROVES A CLAIMED DELTA
NONE OF THOSE THREE MAY BE SILENTLY SUBSTITUTED FOR ANOTHER
```
