# Projection Non-Interference Invariant

Authority: APEX LOGIC-source preservation.

## Binding law

Evidence state determines what an audience-specific projection may claim. It does not determine whether APEX LOGIC capability, implemented mechanisms, experimental work, target architecture, original intent, or lineage are allowed to exist.

A public, recruiter, sanitized, generated, machine-readable, or receipt-derived view is a projection. It is never allowed to become the source merely because it is safer, newer, easier to verify, or easier to release.

## The five planes

1. **APEX LOGIC** — identity, lineage, source facts, original intent, architecture, capability definitions, and governing constraints.
2. **Implementation** — mechanisms that exist in code or operative artifacts, including incomplete, experimental, prototype, and integration scaffolding.
3. **Evidence** — observations and receipts that establish what has been asserted, observed, exercised, verified, or persisted.
4. **Projection** — audience-specific output derived from APEX LOGIC + implementation + evidence. It may omit, qualify, or redact. It may not overwrite its source.
5. **Target** — explicit future state: intended capabilities, unbuilt architecture, research direction, integration goals, and performance targets.

These planes are related but not interchangeable.

## Repair classification comes before mutation

Every governance repair must be classified before source changes are allowed:

- `SOURCE_DEFECT` — the source or implementation itself is independently shown to be wrong, broken, contradictory, unsafe, or malformed. Source mutation is allowed.
- `PROOF_DEFECT` — evidence is absent, stale, incomplete, misbound, or non-reproducible. Repair proof. Do not shrink the source to fit the proof.
- `PROJECTION_DEFECT` — a public or derived view overclaims, misstates, leaks, or ambiguously frames APEX LOGIC state. Repair the projection only.
- `METADATA_DEFECT` — About text, topics, homepage, labels, or related metadata drift. Repair metadata only.
- `AUTHORITY_DEFECT` — a projection, generated artifact, receipt, or policy layer has been promoted above its source. Restore authority order; preserve the source.

Only an independently proven `SOURCE_DEFECT` authorizes APEX LOGIC or implementation mutation.

## Forbidden transforms

The following are governance failures:

- replacing a rich APEX LOGIC capability with the currently verified subset;
- deleting or renaming an unverified mechanism merely to make public claims easier to defend;
- converting target architecture into a nonclaim and then discarding the target;
- treating missing CI as evidence that a capability does not exist;
- letting recruiter, privacy, CI, release, or public-surface constraints redefine APEX LOGIC private state;
- promoting a sanitized output, generated summary, receipt, or projection above the source it summarizes;
- collapsing implementation maturity, evidence maturity, projection eligibility, and target-state realization into one status field.

## Correct failure behavior

If verification disappears, the evidence plane may regress and the projection may narrow or become ineligible. APEX LOGIC identity, implemented mechanisms, and target architecture remain intact unless there is separate evidence of a source defect.

If a public claim is unsafe or unsupported, remove or qualify the public claim. Preserve the underlying source and preserve the target state with the correct status.

If experimental code is weak, mark it experimental and improve it. Do not erase it merely because it cannot yet be advertised as production behavior.

## Evolution after verification

`VERIFIED` is a checkpoint, not the end of engineering.

A verified capability may continue into broader testing, integration, adversarial hardening, performance work, deployment, research, and target-state realization. The earlier verified checkpoint remains an immutable evidence record while the APEX LOGIC system continues evolving.

## APEX LOGIC rule

> Sanitized or public output is evidence about a source. It may never overwrite the source it sanitized.

Machine authority: `governance/projection_non_interference.v1.json`.
