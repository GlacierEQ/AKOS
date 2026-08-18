# AKOS Operational Readiness Review

Status: Active Draft  
Version: 0.2.0  
Created: 2026-07-07  
Updated: 2026-08-17

## Purpose

This document defines how AKOS determines whether a connector, automation, schema, runtime process, or composed capability is ready for its **intended operating envelope**.

Readiness is evidence about operation. It is not a reason to reduce the intended system to whatever was easiest to test.

## Review Rule

Operational readiness is a recorded state supported by real use, validation, failure handling, recovery, integration, and appropriate review.

A system may have an ambitious target and incomplete readiness. The response is to close the readiness gaps—not to redefine the target downward.

## Required Review Sections

Each readiness review should include as relevant:

- artifact/system name;
- purpose and expected outcome;
- owner or actor;
- source and lineage;
- target system and consumers;
- intended operating envelope;
- current demonstrated envelope;
- capability delta still required;
- test/integration/runtime history;
- known limitations;
- failure modes;
- rollback or recovery path;
- security/authority boundaries;
- observability;
- next strongest readiness checkpoint.

## Readiness Questions

1. What problem or outcome does this system own?
2. What complete operating envelope is intended?
3. Which current and historical capabilities contribute to that envelope?
4. What end-to-end behavior has actually been exercised?
5. Which boundaries/integrations have been proven?
6. What has not yet been proven?
7. What could fail silently or partially?
8. How would failure be detected and recovered?
9. What user/system consumers depend on the result?
10. Where are material receipts or observations recorded?
11. What capability must be added before the next operating level?
12. Is there a stronger feasible architecture or technology that should be incorporated now?

## Operational Use Requirements

The required evidence depends on the system's real risk and role. Typical requirements include:

- end-to-end execution of the intended path;
- validation of material outputs/state changes;
- known limitation record;
- material failure/recovery behavior;
- authorization/security checks where relevant;
- observability appropriate to operation;
- durable state/receipt where the claim depends on it.

Do not require ceremonial artifacts that provide no useful operational evidence.

## Automation Use Requirements

Automation should additionally demonstrate the mechanisms its operating envelope requires, such as:

- repeatable execution;
- idempotency or duplicate handling where relevant;
- stale-state/concurrency handling where relevant;
- explicit source/target synchronization semantics where relevant;
- stop/recovery behavior;
- monitoring/observability;
- safe authority boundaries;
- real integration with the systems it claims to automate.

## Scope Rule

The old question **“What is the smallest tested action?” is retired.**

Ask instead:

> **What meaningful portion of the intended operating envelope has been exercised, and what strongest coherent checkpoint closes the most important remaining readiness gap?**

A narrow probe is still useful when it isolates a failure or uncertainty. It does not become the product target.

## Machine Summary

```json
{
  "document": "operational-readiness-review",
  "version": "0.2.0",
  "direction": "MAXIMUM_COHERENT_ADVANCE",
  "readiness_is_worth_score": false,
  "smallest_tested_action_as_target": false,
  "review_focus": [
    "intended operating envelope",
    "demonstrated envelope",
    "end-to-end behavior",
    "failure and recovery",
    "integration",
    "authority",
    "observability",
    "next strongest checkpoint"
  ]
}
```
