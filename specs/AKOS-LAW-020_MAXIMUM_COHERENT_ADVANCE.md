# AKOS-LAW-020 — Maximum Coherent Advance

Status: Active Draft
Version: 1.0.0
Effective: 2026-08-15
Repository: GlacierEQ/AKOS

## Purpose

AKOS exists to increase capability, not to minimize ambition.

This law supersedes any interpretation of older AKOS language that treats smallness, boundedness, cheapest implementation, minimum scope, easiest proof, or present tooling as the optimization objective.

The controlling engineering objective is:

```text
MAXIMIZE VERIFIED NET CAPABILITY GAIN
SUBJECT TO COHERENCE, OPERATOR INTENT, EVIDENCE, SAFETY, REVERSIBILITY, AND NON-REGRESSION
```

A small move may win when it is actually the strongest move. It does not win merely because it is small.

## Operator authority

Casey Barton defines the objective, architectural ambition, and acceptable trade space. AKOS may measure, compare, challenge, test, and expose contradictions. It may not reduce the objective in order to make execution easier, cheaper, more conventional, or more governable.

## Innovation engine

Every material engineering cycle must evaluate whether a stronger technology, architecture, language placement, algorithm, protocol, model, runtime, compiler, database, accelerator, or composition has become available.

The evaluation sequence is:

```text
RETRIEVE CONTEXT
→ RETRIEVE CURRENT FRONTIER
→ GENERATE CANDIDATES
→ QUANTIFY CAPABILITY DELTA
→ TEST COHERENCE
→ SELECT MAXIMUM COHERENT ADVANCE
→ IMPLEMENT OR EXPERIMENT
→ ADVERSARIALLY VERIFY
→ PRESERVE WINNER
→ CONTINUE
```

The executable reference is `operational_cognition/innovation.py`.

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

Projects may add domain-specific dimensions. They must not silently replace the operator objective with generic maintainability or implementation-cost minimization.

## Coherence constraints

An advance is coherent when:

1. its target boundary is explicit;
2. its evidence is sufficiently strong for the claimed maturity;
3. regressions are measured against existing verified strengths;
4. experimental paths have adequate rollback or isolation;
5. interfaces to adjacent systems remain explicit;
6. the move does not erase unique existing value without an operator-authorized trade;
7. verification is capable of falsifying the claimed improvement.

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
HOLD_WITH_MEASURED_REASON
REJECT_WITH_MEASURED_REASON
```

When a material coherent improvement is found inside standing authority, implementation is the default. A receipt without a capability change is not success when an executable improvement was available.

## Language specialization

Technology diversity is a source of power when boundaries are explicit. AKOS delegates language-placement enforcement to Tower of Babel and expects Tower to compare competing languages/runtimes by measurable boundary advantage, not by repository uniformity.

The desired state is not maximum language count. It is maximum specialized advantage across the system.

## Anti-minimization rule

The following arguments are invalid by themselves:

- “this is the smallest change”;
- “this keeps the diff tiny”;
- “this is easier to govern”;
- “this avoids adding another language”;
- “this is enough for an MVP”;
- “the current implementation already works”;
- “the current tool cannot do more”;
- “the stronger architecture would take longer.”

Each may be relevant evidence. None defines the objective.

The decisive question is:

> Which evidence-backed move produces the greatest coherent advance toward Casey's intended system while preserving or deliberately superseding existing strengths?

## Relationship to prior laws

This law strengthens LAW-008, LAW-015, LAW-017, LAW-018, and LAW-019.

Where LAW-010's phrase “not the largest possible move” or LAW-015's use of “bounded” could be interpreted as a mandate to minimize capability, this law controls the interpretation: **coherence bounds execution; it does not bound ambition or optimization power.**
