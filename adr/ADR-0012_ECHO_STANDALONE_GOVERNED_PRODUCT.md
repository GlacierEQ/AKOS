# ADR-0012 — ECHO as a Standalone Peer Product

- **Status:** Accepted, authority model revised
- **Original date:** 2026-07-30
- **Revised:** 2026-08-22
- **Project-direction authority:** OPERATOR
- **APEX LOGIC ECHO identity:** `SYS-ECHO-001`
- **Repository:** `GlacierEQ/ECHO`

## Context

ECHO is a standalone product and frontier-continuity system for conversation/memory portability and technology-change continuity. It can search, label, summarize, export, correlate, reconnect, and carry frontier evidence across sessions.

AKOS is a separate architecture, operational-cognition, innovation, execution-support, and verification system.

The original ADR correctly separated ECHO's product runtime from AKOS, but incorrectly made AKOS the decision owner and assigned AKOS ownership of ECHO identity, governance, authority, maturity, promotion, and completion. That authority model is retired.

## Decision

ECHO remains a **standalone peer product repository**.

```text
                         OPERATOR
                            |
             +--------------+--------------+
             |                             |
             v                             v
           AKOS                           ECHO
 architecture / cognition        product runtime / frontier
 innovation / verification       continuity / product evidence
             |                             |
             +---------- contract ----------+
                  compatibility + evidence
```

Neither repository governs the other.

AKOS may:

- consume ECHO frontier packets;
- evaluate ECHO-provided signals against an Operator-selected objective;
- publish optional compatibility/evidence contracts;
- return implementation, experiment, hold, or reject decisions with reasons;
- compose ECHO with Tower, Aspen, Pro-Code, and other peers.

AKOS may not:

- own ECHO identity, lifecycle, product authority, roadmap, promotion, maturity, or completion;
- block ECHO evolution merely because an AKOS process artifact is absent;
- reinterpret ECHO product state as subordinate topology;
- convert compatibility contracts into governance sovereignty.

ECHO owns its own implementation surfaces:

- product code and provider adapters;
- conversation and memory schemas specific to ECHO behavior;
- frontier continuity and innovation-signal runtime;
- user-facing interfaces and APIs;
- release packaging and deployment configuration;
- provider-specific tests and operational telemetry;
- product documentation and product roadmap.

## Best-of-All-Worlds analysis

### Preserved strengths

- ECHO remains independently versioned, testable, deployable, and reusable.
- AKOS remains able to consume ECHO signals and provide deep architecture/innovation reasoning.
- Versioned interfaces preserve interoperability without creating ownership.
- Cross-repository verification can prove an integration without making either repository sovereign.
- Product secrets and provider credentials remain isolated from AKOS.

### Removed weakness

- no repository-as-decision-owner model;
- no cross-repository governance sovereignty;
- no duplicate governance implementation requirement inside ECHO;
- no claim that AKOS maturity or promotion state controls ECHO product evolution;
- no hidden coupling through undocumented shared state.

## Compatibility contract

A versioned AKOS–ECHO contract may define:

- payload schemas;
- evidence-state expectations;
- interface compatibility;
- receipt/digest fields;
- error and failure semantics;
- optional integration tests.

The contract is a technical interface. It does not grant project authority.

## Capability state

ECHO capability claims should remain evidence-bound. A useful sequence is:

```text
DECLARED -> IMPLEMENTED -> TESTED -> CONNECTED ->
INVOKED -> VERIFIED -> PERSISTED
```

The exact states used depend on the capability. A documentation label alone never proves deployment or runtime behavior.

## Consequences

1. ECHO may evolve independently under Operator direction.
2. AKOS may evolve independently under Operator direction.
3. Breaking interface changes should be handled as compatibility transitions, not governance violations.
4. Cross-repository integration claims require evidence from the actual integration path.
5. Current topology, receipts, or maturity scores do not grant either repository authority over the other.
6. Historical versions of this ADR remain provenance for why the authority model changed.

## Rejected alternatives

### Embed ECHO entirely inside AKOS

Rejected because it collapses product/runtime boundaries and weakens independent deployment, testing, permissions, and reuse.

### Make ECHO subordinate to AKOS governance

Rejected because compatibility and shared evidence semantics do not require repository sovereignty, and the prior model created exactly the overgovernance failure AKOS is now designed not to repeat.

### Treat ECHO as documentation only

Rejected because ECHO is an executable product and frontier-continuity system.
