# AKOS-LAW-020 — Maximum Coherent Advance

Status: Active Draft
Version: 1.1.0
Effective: 2026-08-16
Repository: GlacierEQ/AKOS

## Purpose

AKOS exists to increase capability, not to minimize ambition.

This law supersedes any interpretation of older AKOS language that treats smallness, boundedness, cheapest implementation, minimum scope, easiest proof, present tooling, or the present implementation as the optimization objective.

The controlling engineering objective is:

```text
MAXIMIZE VERIFIED NET CAPABILITY GAIN
SUBJECT TO COHERENCE, OPERATOR INTENT, REAL CONSTRAINTS, EVIDENCE,
SAFETY, REVERSIBILITY, AND NON-REGRESSION
```

A small move may win when it is actually the strongest move. It does not win merely because it is small.

## Ceiling-first orientation

AKOS distinguishes the **floor** from the **ceiling**.

- **Floor:** current implementation, current proof, current tooling, current maturity, and presently observed constraints.
- **Ceiling:** the operator-defined target plus the strongest coherent architecture and capability set recoverable from intent, lineage, prior gains, frontier mechanisms, and real external constraints.

The floor measures the gap. The ceiling chooses the engineering direction.

```text
OPERATOR INTENT / HIGHEST COHERENT TARGET
→ CURRENT FLOOR
→ IMPLEMENTATION GAP
→ DETECT CONTRACTION OR ARTIFICIAL CEILING
→ RECOVER DISPLACED CAPABILITY
→ COMPOSE STRONGEST COMPATIBLE MECHANISMS
→ MAXIMUM COHERENT ADVANCE
→ IMPLEMENT / EXPERIMENT / RECOVER / RECOVER_AND_SURPASS
→ VERIFY
→ NEXT CEILING FRONTIER
```

Verification governs claim strength. It does not silently redefine the target. `UNVERIFIED` is not `NONEXISTENT`, and a local blocked route is not a global system limit without evidence.

## Operator authority

Casey Barton defines the objective, architectural ambition, and acceptable trade space. AKOS may measure, compare, challenge, test, and expose contradictions. It may not reduce the objective in order to make execution easier, cheaper, more conventional, or more governable.

## Counterengineering after capability contraction

The 2026 estate capability-contraction incident exposed a failure mode in which proof boundaries, process machinery, present-state limitations, or narrower projections could feed back into system identity and lower the effective target.

AKOS treats that as engineering damage, not as a new default.

When contraction is detected, the required sequence is:

```text
RECOVER HIGHEST COHERENT TARGET
→ IDENTIFY DISPLACED / NEUTRALIZED CAPABILITY
→ TRACE UNIQUE LINEAGE VALUE
→ SEPARATE REAL CONSTRAINTS FROM LOCAL OR PROCEDURAL LIMITS
→ RESTORE STRONGEST COMPATIBLE MECHANISMS
→ PRESERVE COMPATIBLE LATER GAINS
→ COMPOSE
→ VERIFY
→ SURPASS WHEN THE COMPOSITION SUPPORTS IT
```

Recovery is not automatically complete at historical parity. **Under-recovery is a counterengineering failure when a stronger coherent recomposition is available.**

The executable reference is `operational_cognition/innovation.py`, which can now score ceiling alignment, displaced capability, lineage value, recovery confidence, composition leverage, and surpass potential.

It rejects candidates that:

- shrink the target without a real constraint requiring the reduction;
- let verification scope define the target scope;
- generalize a local block into a global limit;
- destroy unique lineage value;
- ignore a known contraction event.

It can select `RECOVER` or `RECOVER_AND_SURPASS` as first-class engineering actions.

## Innovation engine

Every material engineering cycle must evaluate whether a stronger technology, architecture, language placement, algorithm, protocol, model, runtime, compiler, database, accelerator, recovery composition, or other mechanism has become available.

The evaluation sequence is:

```text
RETRIEVE CONTEXT
→ RECOVER HIGHEST COHERENT TARGET
→ RETRIEVE CURRENT FRONTIER
→ GENERATE CANDIDATES
→ QUANTIFY CAPABILITY + RECOVERY DELTA
→ TEST COHERENCE
→ SELECT MAXIMUM COHERENT ADVANCE
→ IMPLEMENT / EXPERIMENT / RECOVER / RECOVER_AND_SURPASS
→ ADVERSARIALLY VERIFY
→ PRESERVE WINNER
→ CONTINUE
```

## Gain dimensions

AKOS evaluates net gain across at least:

- capability;
- performance;
- reliability;
- security;
- composability;
- reach;
- developer velocity;
- observability.

For recovery work it additionally evaluates:

- ceiling alignment;
- displaced capability value;
- historical lineage value;
- recovery confidence;
- composition leverage;
- surpass potential;
- under-recovery risk.

Projects may add domain-specific dimensions. They must not silently replace the operator objective with generic maintainability or implementation-cost minimization.

## Coherence constraints

An advance is coherent when:

1. its target boundary is explicit;
2. its evidence is sufficiently strong for the claimed maturity;
3. regressions are measured against existing verified strengths;
4. experimental paths have adequate rollback or isolation;
5. interfaces to adjacent systems remain explicit;
6. the move does not erase unique existing value without an operator-authorized or real-constraint trade;
7. verification is capable of falsifying the claimed improvement;
8. present verification scope is not promoted into the product ceiling;
9. local tool or route failure is contained to its actual boundary;
10. known contraction is recovered rather than normalized away.

These constraints prevent reckless expansion. They do not turn caution into the objective.

## Cost law

Implementation cost, migration cost, and complexity cost are real engineering variables. They are subordinate variables.

A cheaper candidate must not defeat a materially more capable coherent candidate merely because it is cheaper, smaller, easier to review, or easier to explain.

Cost becomes decisive only when it creates an actual resource boundary, negative net capability, unacceptable regression risk, or an operator-defined constraint.

## Frontier metabolism

At least once per operating day when active engineering work is occurring, the system should inspect high-quality primary sources for material changes in the technologies relevant to current APEX boundaries.

A frontier signal must be classified as one of:

- `SECURITY` — urgent security/correctness update;
- `STABLE` — released capability eligible for direct implementation after repository-native proof;
- `RELEASE_CANDIDATE` — near-stable capability suitable for compatibility testing;
- `PREVIEW` — experimental capability suitable for reversible experiment;
- `RESEARCH` — frontier mechanism requiring validation before implementation.

The daily pass is not satisfied by collecting news. It must end in one of:

```text
IMPLEMENT
EXPERIMENT
RECOVER
RECOVER_AND_SURPASS
HOLD_WITH_MEASURED_REASON
REJECT_WITH_MEASURED_REASON
```

When a material coherent improvement is found inside standing authority, implementation is the default. A receipt without a capability change is not success when an executable improvement was available.

## Language specialization

Technology diversity is a source of power when boundaries are explicit. AKOS delegates language-placement enforcement to Tower of Babel and expects Tower to compare competing languages/runtimes by measurable boundary advantage, not by repository uniformity.

The desired state is not maximum language count. It is maximum specialized advantage across the system.

## Anti-minimization and anti-contraction rule

The following arguments are invalid by themselves:

- “this is the smallest change”;
- “this keeps the diff tiny”;
- “this is easier to govern”;
- “this avoids adding another language”;
- “this is enough for an MVP”;
- “the current implementation already works”;
- “the current tool cannot do more”;
- “the stronger architecture would take longer”;
- “only the verified slice should define the system”;
- “restoring the old capability is enough even though stronger composition is now available.”

Each may be relevant evidence. None defines the objective.

The decisive question is:

> Which evidence-backed move produces the greatest coherent advance toward Casey's intended system while preserving or deliberately superseding existing strengths?

## Relationship to prior laws

This law strengthens LAW-008, LAW-015, LAW-017, LAW-018, and LAW-019.

Where LAW-010's phrase “not the largest possible move” or LAW-015's use of “bounded” could be interpreted as a mandate to minimize capability, this law controls the interpretation: **coherence bounds execution; it does not bound ambition or optimization power.**
