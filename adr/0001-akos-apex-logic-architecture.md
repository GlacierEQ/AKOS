# ADR-0001 — AKOS APEX LOGIC Architecture

Date: 2026-07-04
Revised: 2026-08-18
Status: Accepted

## Decision

`GlacierEQ/AKOS` is the current architecture source for the Apex Knowledge Operating System because it presently carries the strongest verified architecture responsibility under APEX LOGIC.

This designation is **dynamic**, not permanent. It remains active only while evidence, interfaces, operational fitness, lineage, and OPERATOR objective support it.

## Context

Earlier AKOS scaffolding existed inside `GlacierEQ/mastermind`. That work remains useful build history and a capability donor. APEX LOGIC forbids treating either repository as permanently privileged merely because of age, naming, or prior designation.

## Selection rule

Architecture responsibility is resolved by:

```text
operator_objective
+ observed_state
+ verified_correctness
+ operational_effectiveness
+ capability
+ compatibility
+ recoverability
+ lineage_integrity
+ maintainability
+ freshness
- regression_risk
- unsupported_assumption
```

A challenger may replace the current selection when it proves superior fitness without unacceptable regression. Valuable mechanisms from non-selected repositories remain available for composition.

## Consequences

- Core AKOS specs currently live here because this repository is the active APEX LOGIC selection for that responsibility.
- `mastermind` and other repositories may mirror, reference, challenge, extend, or donate capabilities.
- Divergence is evaluated, not automatically rejected. Better divergence should be tested and, if superior, adopted.
- Architecture decisions record evidence and lineage rather than relying on a permanent-master label.
- Selection is re-evaluated after material changes in objectives, evidence, interfaces, runtime behavior, or capability.

## Pro-Code Check

- Naming: explicit
- Architecture: dynamic and evidence-driven
- Maintainability: preserves lineage without freezing evolution
- Operational test: the selected architecture must work in the real execution path
