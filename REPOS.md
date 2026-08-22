# APEX Repos — Portfolio and visibility map

**Updated:** 2026-08-22  
**Project-direction authority:** OPERATOR

This file is an inventory and visibility-safety guide. It is not a source of project sovereignty, repository disposition authority, or automatic public/private decisions.

## Visibility operating rule

Private-by-default remains a useful safety posture for sensitive or unfinished originals, but visibility changes follow the Operator objective and the actual repository/data sensitivity. No AKOS score, registry row, pipeline state, or agent ranking may make a repository public, private, retired, merged, or deleted on its own.

For any visibility change, distinguish:

1. **technical permission** — the connected GitHub identity can perform the change;
2. **content readiness** — secrets, restricted evidence, private data, and licensing are understood;
3. **Operator direction** — the requested objective includes or delegates that visibility change.

All three are different facts.

## High-sensitivity repositories

Legal, case, PII-bearing, credential-bearing, or otherwise restricted repositories should remain private unless the Operator explicitly directs a visibility change after the relevant privacy/evidence/security consequences are understood.

A machine rule may recommend against publication. It may not convert that recommendation into project authority.

## Engineering portfolio publication path

A strong publication path is:

```text
inspect source
  -> preserve valuable private context
  -> scan for secrets/restricted material
  -> verify README / license / provenance / claim boundaries
  -> execute the Operator-authorized visibility change
  -> read back provider state
  -> record the receipt
```

The path may be shortened or expanded when the actual repository warrants it. A checklist exists to prevent accidental disclosure, not to create a governance obstacle course.

## Suggested readiness checks

- repository is not unintentionally exposing legal/case/PII material;
- provenance and licensing are understood;
- secrets and credentials are absent or rotated;
- public-facing claims match executable evidence;
- README and usage boundaries are sufficient for the intended audience;
- visibility change is part of the Operator-directed task or standing delegation;
- provider state is read back after mutation.

## Repository families

The GlacierEQ estate includes distinct systems that must not be collapsed merely because their names or functions overlap. Examples include:

- AKOS architecture/cognition/execution-support surfaces;
- Aspen Grove specializations;
- ECHO frontier/product surfaces;
- Tower of Babel polyglot engineering;
- `Pro_Code` doctrine and `pro-code` executable engineering as distinct assets;
- job-application / Helix portfolio systems;
- company and hardware engineering families;
- legal/case systems and evidence repositories;
- boot/runtime systems.

Current repository value and role must be established from current source evidence and the Operator objective, not from this inventory.

## Historical promotion tooling

Historical local automation such as `repo-public-promotion-flipper.py` may remain useful when present, but its commands are implementation tools only. The existence of `--promote`, `--reprivatize-portfolio`, or similar flags grants no permission to change visibility.

If such a tool is used, the resulting GitHub provider state must be read back before the visibility change is reported complete.

## Legal and case handling

Case repositories and original evidence deserve heightened privacy and provenance discipline. Preserve originals, source pointers, chain-of-custody information where relevant, and restricted access. Do not treat “portfolio eligibility” as a reason to expose them.

The Operator may still direct legitimate export, filing-package generation, sharing, or visibility changes within the actual legal/privacy/security boundary of the requested action.

## Architecture relationships

Relationships such as Double Helix, Mastermind, AKOS, Aspen, ECHO, Tower, Pro-Code, and APEX runtime describe capabilities and interoperability. They do not create an estate hierarchy by being listed here.

## Machine-safe rule

```text
inventory != authority
technical_permission != project_direction
visibility_readiness != visibility_authorization
current_selection != ownership
provider_readback == evidence_of_provider_state
```

This document should be updated when it materially helps humans navigate the estate. It must never be used to dispose of, publish, suppress, or subordinate an asset against the Operator objective.
