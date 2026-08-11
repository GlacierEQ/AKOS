# GlacierEQ/computer-user — Governed Computer Execution Kernel

`GlacierEQ/computer-user` is the GlacierEQ **computer execution kernel**: the governed piston that converts authorized intent into computer, browser, native-application, file, and external-UI action, then returns observation, **verification**, and a durable execution **receipt**.

This document is the public AKOS-side nervous-system map for that role. It describes responsibility and acceptance boundaries only; it does not expose private kernel source or claim production connectivity.

## Relationship map

| System | Relationship | Boundary |
|---|---|---|
| `GlacierEQ/AKOS` | `GOVERNS` | identity, provenance, authority, maturity, completion, and receipt acceptance |
| `GlacierEQ/monolith` | `MAPS_AND_ROUTES` | estate topology and classification; never runtime ownership |
| `GlacierEQ/pro-code` | `ENGINEERING_OPERATOR_CLIENT` | may originate governed engineering intent and consume receipts |
| `GlacierEQ/Pro_Code` | `DOCTRINE_REFERENCE` | private standards/playbooks influence the kernel only through explicit adoption and repository-local proof |
| `GlacierEQ/computer-user` | `EXECUTES` | authoritative governed computer/browser/native action boundary |

## Execution contract

```text
AKOS authority
    ↓
computer-user execution kernel
    ↓
computer / browser / native action
    ↓
observation
    ↓
verification
    ↓
hash-bound receipt
```

AKOS does not accept HTTP submission as completion. Its client must poll the durable task, fetch the terminal kernel receipt, require the expected caller/executor identities and successful verification result, and independently recompute the receipt SHA-256.

## Truth boundary

- A nervous-system registration is not proof of a live integration.
- A declared connector is not proof of provider health.
- A running kernel is not proof that a requested action completed.
- Completion requires an exact action result, target-state readback, and receipt accepted under the AKOS contract.
- Production deployment of `GlacierEQ/computer-user` is not claimed by this document.
