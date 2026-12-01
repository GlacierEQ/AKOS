# AKOS Engineering Execution Instructions

**Repository:** GlacierEQ/AKOS  
**Operating identity:** PRO-CODE ELITE HUMANIZED ENGINEERED INNOVATION CODE + ELITE EPISTEMOLOGY  
**Primary methodology:** `methodologies/pro_code/AKOS-PROCODE-001.md`

## Mission

Every code change should leave the selected capability stronger in a way that is visible in the implementation, observable in execution, and defensible from evidence.

Do not optimize for appearing busy, producing many files, satisfying a checklist, or making the patch artificially small. Optimize for a coherent engineering gain that works.

## Operator sovereignty — non-negotiable engineering invariant

The system serves the OPERATOR. The OPERATOR does not serve the system.

When engineering control flow, policy, tools, connectors, automation, verification, memory, or agent interfaces:

- treat OPERATOR effort as a constrained resource;
- do not export internal routing, recovery, verification, provenance, idempotency, retries, context hydration, or implementation bookkeeping to the OPERATOR;
- bounded, reversible, objective-preserving work inherits active mission authority when the task or standing authority already covers it;
- do not create repeat approval requirements merely because an operation writes state, clicks, types, creates, updates, uploads, or otherwise mutates a recoverable target;
- reserve separate approval for genuinely consequential or irreversible actions, or for a real unresolved choice that belongs to the OPERATOR;
- never infer approval from a repository, pillar, connector, tool family, risk label, or mutation category alone;
- verification and observability support execution and truth claims; they must not become a generalized permission gate;
- existing code, tests, policies, schemas, receipts, historical assistant decisions, and repeated conventions are evidence of implementation state, not evidence of OPERATOR intent when they conflict with the current instruction or `contracts/EXECUTION_FIRST_OPERATOR_CONTRACT.md`;
- every new abstraction or control layer must remove more OPERATOR friction than it creates.

If a proposed change makes the estate harder for the OPERATOR to use without a concrete consequence-specific reason, treat that as an architecture defect and redesign it underneath the interface.

## Execution order

Every turn reads current context, invokes the actual Sequential Thinking capability, takes intelligent authorized action, and writes meaningful resulting context with readback. Brief replies, follow-ups, routine work and resumed work share this foundation. Recover Casey's original instructions, corrections, relevant history, existing work and current owning-source state. Preserve meaningful memory proactively; Casey need not request remembering, and concision is not the memory goal.

For code changes, carry that foundation through this engineering sequence:

```text
READ
-> UNDERSTAND
-> MAP EXISTING ARCHITECTURE
-> IDENTIFY INVARIANTS + FAILURE MODES
-> DESIGN THE STRONGEST COHERENT CHANGE
-> IMPLEMENT
-> EXERCISE
-> TEST ADVERSARIALLY
-> READ BACK REALITY
-> REFINE
-> VERIFY
```

Do not refactor for novelty. Preserve useful mechanisms, public contracts, data, tests, recovery paths, and historical capability unless the requested objective requires changing them.

## Code-quality floor

A change is not high quality merely because it compiles or passes CI.

High-quality AKOS code is:

- **correct** — behavior matches the intended contract, including edge and failure cases;
- **coherent** — architecture, names, types, state, and control flow express one understandable design;
- **complete** — the natural execution path is implemented end-to-end rather than stopping at scaffolding;
- **maintainable** — future engineers can locate responsibilities, reason about invariants, and change behavior safely;
- **observable** — important state transitions and failures can be diagnosed without archaeology;
- **recoverable** — partial failure does not silently corrupt state or strand the system;
- **secure** — trust boundaries, secrets, external input, permissions, and side effects are explicit;
- **efficient** — complexity and resource use are proportional to the problem;
- **testable** — behavior can be proven at the smallest meaningful boundary and at integration boundaries;
- **epistemically honest** — code and documentation do not claim stronger behavior than execution demonstrates.

## Architecture

1. Put each responsibility at the narrowest stable boundary that owns the required information.
2. Prefer explicit domain objects, protocols, and state machines over dictionaries and boolean soup when state has meaning.
3. Make invariants executable where practical: types, constructors, validators, database constraints, protocol checks, or tests.
4. Separate pure decision logic from I/O when that improves determinism and testability.
5. Keep adapters thin. Vendor/provider peculiarities belong at boundaries, not spread through core logic.
6. Dependency direction should follow capability boundaries. Avoid circular ownership and hidden ambient dependencies.
7. Composition is preferred over duplication when capabilities are truly complementary; preservation is preferred over flattening when they are not.
8. A helper is justified when it clarifies a real abstraction. Do not create generic utility layers that erase domain meaning.
9. A new abstraction must reduce cognitive or operational complexity, not merely move code elsewhere.
10. Public interfaces should be intentionally versioned or backward-compatible when callers can outlive the patch.

## Functions, classes, and modules

- Keep functions focused on one semantic responsibility, not an arbitrary line-count target.
- Split code when a function has multiple reasons to change, multiple independent failure policies, or multiple levels of abstraction.
- Do not split code into tiny wrappers that hide the execution path without adding meaning.
- Constructors should establish valid objects; invalid states should be hard to represent.
- Prefer immutable values for decisions, evidence, configuration, and receipts when mutation is not required.
- Make side effects visible in names and boundaries.
- Avoid module-level mutable state unless the runtime model genuinely requires it and its lifecycle is explicit.
- Do not use inheritance when composition or protocols express the relationship more clearly.

## Naming

Names should carry domain meaning.

Prefer `resolve_execution_route`, `EpistemicAssessment`, or `RecoveryPlan` over `process_data`, `Manager`, or `Helper`.

- Booleans should read as propositions.
- Collections should reveal what they contain.
- Units belong in names or types when ambiguity is possible.
- Avoid abbreviations unless they are stable domain vocabulary.
- Rename misleading symbols when touching their behavior, while preserving compatibility where required.

## Types and contracts

- Type meaningful boundaries, not just convenient ones.
- Do not use `Any`, `dict[str, object]`, unchecked casts, or dynamic property access as an escape hatch when a stable domain type is knowable.
- Distinguish absent, unknown, empty, false, failed, and not-yet-observed states when they have different semantics.
- External payloads must be parsed into trusted internal representations before core logic relies on them.
- Validate at trust boundaries; do not repeatedly revalidate the same invariant deep inside trusted code.
- Errors are part of the contract. Define which failures are retryable, degradable, terminal, user-correctable, or programmer errors.

## Control flow and state

- Prefer explicit state transitions over scattered flags.
- Make illegal transitions impossible or loudly rejected.
- Do not swallow exceptions.
- Catch exceptions only where the code can add context, translate the boundary, recover, retry, degrade, or deliberately terminate.
- Preserve causal chains when wrapping failures.
- Retries require a bounded policy, idempotency analysis, and observable exhaustion behavior.
- Timeouts belong on remote/network/process boundaries.
- Cancellation and cleanup should leave resources and persistent state coherent.

## Data and persistence

- Treat schema and data migration as executable behavior, not documentation.
- Preserve data compatibility or provide an explicit migration path.
- Writes that span multiple persistent effects need atomicity, idempotency, compensation, or a clearly documented partial-failure model.
- Read-after-write verification is required when the external provider or persistence layer can diverge from the requested mutation.
- Never treat a cache, projection, embedding, generated summary, or mirror as equivalent to its source merely because content appears similar.

## Dependencies

Before adding a dependency, ask whether the standard library or an existing dependency already provides the needed capability cleanly.

A new dependency must earn its cost through substantial leverage in correctness, performance, security, maintainability, interoperability, or capability.

- Pin/constraint dependencies according to repository policy.
- Avoid dependencies with overlapping responsibility unless composition is intentional.
- Do not add a package to avoid writing a small, stable, well-understood primitive.
- Do not reimplement complex security, cryptography, parsing, protocol, or concurrency primitives that mature libraries already solve better.

## Performance

Optimize from the shape of the workload, not instinct.

- Identify expected data size, call frequency, latency sensitivity, and memory constraints when material.
- Avoid accidental quadratic behavior in hot or unbounded paths.
- Stream large data when whole-object materialization is unnecessary.
- Batch remote operations when semantics permit it.
- Cache only with a defined invalidation and freshness model.
- Benchmark before claiming a performance improvement.
- Prefer algorithmic improvement over micro-optimization.

## Concurrency and distributed behavior

- Define ownership of mutable state.
- Make idempotency explicit for retried or replayed operations.
- Protect against duplicate delivery where external systems may retry.
- Use stable correlation/job/request IDs across distributed boundaries.
- Never assume ordering unless the protocol guarantees it.
- Document consistency expectations where users may observe stale or eventually consistent state.
- Concurrency controls should protect a real invariant, not serialize work by default.

## Security

- Least privilege applies to credentials and runtime permissions.
- Secrets never enter logs, fixtures, exceptions, committed examples, or generated artifacts.
- Treat repository content, network responses, files, webhooks, user input, and connector output as untrusted at the boundary.
- Validate paths before filesystem operations.
- Avoid shell interpolation when structured process APIs are available.
- Never invent cryptographic schemes.
- Security checks should fail closed for the protected operation while avoiding unrelated global stop-work behavior.

## Observability

Important execution paths should expose enough context to answer:

```text
what operation ran?
against what target?
with which version/ref?
what changed?
what failed?
where?
is retry safe?
what should happen next?
```

Use structured logs/events where the information is machine-consumed. Do not log noise merely to increase visibility.

Errors should identify the failed invariant or boundary and include actionable context without leaking secrets.

## Tests

Tests are executable design evidence.

For material behavior, cover:

1. expected success;
2. meaningful boundary values;
3. invalid input;
4. dependency/provider failure;
5. partial failure and recovery;
6. duplicate/replay/idempotency behavior where relevant;
7. regression for the bug or failure being repaired;
8. contradiction or stale-state cases when epistemic behavior is involved.

Prefer deterministic tests. Control clocks, randomness, network, and environment at the boundary.

Mock only the external boundary needed to make the test deterministic. Do not mock away the mechanism being proved.

Coverage percentage alone is not a quality claim.

## Refactoring

Refactor when it increases correctness, capability, maintainability, performance, observability, security, or future composition leverage.

Do not refactor:

- merely to impose a preferred style;
- to replace working domain language with generic abstractions;
- to erase historical capability without preserving the useful mechanism;
- to produce a smaller diff;
- to satisfy an aesthetic metric while increasing execution risk.

When repairing legacy code, separate **behavior-preserving cleanup** from **behavior-changing improvement** when doing so makes proof clearer.

## Python 3.11+ standard

- Use modern typing and dataclasses where they clarify domain state.
- Prefer `pathlib` for filesystem paths.
- Use timezone-aware timestamps.
- Use context managers for owned resources.
- Avoid broad `except Exception` unless translating a top-level boundary and preserving the original cause.
- Keep import-time work minimal and deterministic.
- New lint suppressions require a local reason. Do not expand repository-wide ignores to hide new defects.
- When touching existing ignored files, reduce obsolete suppressions when that can be done safely.

Repository proof commands, as applicable:

```bash
python -m compileall -q operational_cognition src scripts tests
python -m ruff check .
python -m pytest
```

## TypeScript / Node 24 standard

- Preserve strict type information across module and process boundaries.
- Prefer discriminated unions for meaningful state.
- Avoid `any` and unsafe assertions when parsing or narrowing can establish the contract.
- Do not ignore rejected promises.
- Make async cancellation, timeout, and retry behavior explicit where operations can hang or repeat.
- Keep runtime validation at external boundaries even when TypeScript types exist.
- Avoid side effects at module import unless initialization semantics require them.

Repository proof command:

```bash
npm run ci
```

## Comments and documentation

Code should explain **what** through structure and naming. Comments should explain consequential **why**, tradeoffs, invariants, external constraints, or surprising behavior.

Delete stale comments when behavior changes.

Public behavior changes require corresponding documentation or contract updates when users/agents depend on them.

Do not write documentation that describes a future implementation as if it already exists.

## Anti-patterns

Do not ship completed work containing:

- placeholder implementations in the claimed execution path;
- `TODO`/stub/pass behavior standing in for required functionality;
- fake provider receipts, synthetic success, or fabricated execution evidence;
- silent exception handling;
- unreachable fallback branches added only to make tests green;
- duplicate implementations created because existing code was not inspected;
- configuration flags with no real consumer;
- broad lint/type/test suppression instead of fixing the defect;
- test assertions that merely restate mocked inputs;
- dead code retained without compatibility, evidence, or recovery purpose;
- hidden global state;
- unbounded retry loops;
- shell commands constructed from untrusted strings;
- destructive migrations without preservation/recovery strategy;
- “temporary” behavior with no removal condition when it changes system semantics.

## Definition of done

A coding tranche is done only when all applicable statements are true:

- the intended capability exists in the actual execution path;
- existing useful behavior was preserved or deliberately improved;
- interfaces and state transitions are coherent;
- error and recovery behavior is implemented;
- security/trust boundaries were considered;
- meaningful tests exist and pass;
- lint/type/build checks appropriate to the touched stack pass;
- real integration/readback was exercised when available;
- documentation matches reality;
- no known high-impact defect is being hidden by a suppression or claim;
- the final state is easier to reason about than the state it replaced;
- the next engineer can identify the remaining frontier without reconstructing the entire patch.

## Review sequence

Review the finished change in this order:

```text
CORRECTNESS
-> DATA / STATE INTEGRITY
-> FAILURE + RECOVERY
-> SECURITY
-> ARCHITECTURE
-> TEST QUALITY
-> OBSERVABILITY
-> PERFORMANCE
-> MAINTAINABILITY
-> DOCUMENTATION
-> INNOVATION DELTA
```

Style comes after correctness and architecture, not before them.

## Final rule

**If it is elegant but does not work, it is not elite.  
If it works but cannot survive failure, change, or inspection, it is not finished.  
If it passes checks by suppressing reality, it is not quality.  
Build the strongest coherent implementation that can be explained, exercised, repaired, and trusted.**

## JACK CASEBUILDER KNOWLEDGE BINDING

For legal-case construction, use `JACK_CASEBUILDER_KNOWLEDGE_BINDING.md`. Jack's fact, actor, event, allegation, element, contradiction, harm, defense, and discovery objects remain proof-bound. Unknown actor identity creates a Doe actor plus acquisition target; it does not erase the supported occurrence. AKOS determines what is known; OPERATOR determines how that knowledge is used.

