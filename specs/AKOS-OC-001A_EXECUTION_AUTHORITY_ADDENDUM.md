# AKOS-OC-001A — Execution Delegation Addendum

APEX LOGIC ID: AKOS-OC-001A
Version: 0.2.0
Status: Active
Effective: 2026-08-23
Parent: `AKOS-OC-001`
Supporting law: `AKOS-LAW-001 / LAW-011`
Supporting contract: `AKOS-NONDESTRUCTIVE-AUTOAPPLY-001`

## Purpose

This addendum binds Operational Cognition to execution without redundant permission while preventing technical permissions, repository state, or persisted AKOS contracts from becoming sources of project authority.

It clarifies operator delegation, reversible mutation, review, release, and completion wherever the parent specification predates the current non-displacement boundary.

## Standing delegated execution scope

Standing delegated execution scope originates in the Operator's current task, established objective, or a prior explicit Operator authorization that remains applicable.

Technical surfaces may constrain or prove execution but do not originate project direction:

- connected-system permissions describe available operations;
- repository/environment permissions and protections constrain how authorized work lands;
- an AKOS contract may record, narrow, or operationalize delegation only when traceable to Operator intent;
- CI, receipts, review state, topology, maturity, or persistence may prove state but do not create authority.

AKOS must not ask the Operator to repeat authorization already established by the active task or established objective. It also must not infer a new project objective merely because a technical permission exists.

## Automatic execution gate

Operational Cognition returns `execute` when all five gates are satisfied:

1. the action is clearly beneficial;
2. the action preserves the established Operator objective;
3. the action is within standing delegated execution scope traceable to Operator intent;
4. the action is non-destructive or recoverable; and
5. the action is verified or immediately verifiable.

The required continuation is:

```text
EXECUTE -> VALIDATE -> REVIEW -> RELEASE -> LEDGER -> HANDOFF
```

A green review gate is evidence that continuation through release is technically ready when release is already within Operator delegation and no confirmation trigger exists. A green gate does not create release authority by itself.

## Confirmation gate

Operational Cognition returns `confirm` only when at least one defined trigger exists:

- destructive or materially irreversible effect;
- material ambiguity;
- scope expansion;
- objective change;
- uncontrolled external effect;
- legal or public filing not already requested;
- secrets, credentials, or privilege change;
- new cost;
- service-interruption risk;
- rollback unavailable or unverified.

## Blocking gate

Operational Cognition returns `block` when the action lacks a material benefit or lacks any usable verification path.

A block is not a permission request. It identifies the failed gate and the nearest condition-changing next action. It may not be used to substitute process for an available safe execution path.

## Release rule

A verified branch, patch, or pull request is an intermediate state when:

- release is within Operator-delegated scope;
- repository protections or equivalent technical gates are satisfied;
- rollback exists; and
- release preserves the established objective.

In that state, AKOS releases or merges and reports the result. It does not ask whether the already delegated improvement should be completed.

Repository permissions, merge permissions, branch protection, or a green CI run establish technical feasibility/eligibility only. They do not independently authorize a different objective, repository disposition, or cross-repository promotion.

## Supersession note

Where `AKOS-OC-001` says a reversible write requires operator authorization, this addendum clarifies that a current task, established objective, or still-applicable prior Operator authorization may supply standing delegated execution scope without repeated confirmation.

Where `AKOS-OC-001` groups publication with uncontrolled external communication, this addendum distinguishes:

- a repository/environment release already within the Operator-delegated objective and technical permissions; and
- a separate third-party message, filing, service, or representation, which follows the applicable confirmation policy.

Where `AKOS-OC-001` requires review before release, this addendum clarifies that review may be automated and does not itself require a redundant human permission event. Review proves readiness; it does not originate project authority.

## Runtime binding

- Runtime: `operational_cognition/execution_authority.py`
- Tests: `operational_cognition/test_execution_authority.py`
- Manifest: `manifests/runtime/AKOS_OPERATIONAL_COGNITION.json`
- Contract guard: `operational_cognition/test_contracts.py`

The runtime field `within_standing_authority` is a compatibility name. Its current semantic meaning is `within_operator_delegated_execution_scope`; callers must not derive it solely from repository permissions, connector permissions, AKOS contracts, CI, receipts, or topology.

## Completion condition

The execution-delegation correction is durable only when law, contract, agent behavior, operating model, runtime policy, executable decision logic, regression tests, and ledger receipt agree that:

```text
OPERATOR INTENT -> DELEGATED EXECUTION SCOPE
TECHNICAL PERMISSION -> HOW/WHERE EXECUTION MAY OCCUR
VERIFICATION -> WHAT WAS PROVED
PERSISTENCE -> WHAT CAN BE RECOVERED
```

None of the latter three may silently become project-direction authority.


## Verification non-sovereignty

This document is governed by [AKOS-LAW-022](./AKOS-LAW-022_VERIFICATION_NON_SOVEREIGNTY.md): verification and completion predicates constrain truth labels, not all forward execution. A failed optional provider, receipt, projection, or checkpoint creates scoped degraded/repair state unless the specific operation has no valid route. Machine-generated proof state has no global veto authority.
