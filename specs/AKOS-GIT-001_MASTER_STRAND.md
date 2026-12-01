# AKOS-GIT-001 — Master Strand Repository Architecture

**Status:** active draft  
**Version:** 0.2.0  
**Owner:** GlacierEQ / AKOS  
**Effective:** 2026-10-06  
**Project-direction authority:** `OPERATOR`

## Purpose

Master Strand is an inventory, comparison, composition, lineage, and integration discipline. It exists to keep valuable work visible and usable without turning a branch classifier, repository topology, score, receipt, or verification result into project authority.

The default branch is normally the visible working face of a repository. That makes it a strong integration surface, not a machine-created sovereign source. A non-default branch may be temporary, specialized, experimental, upstream-tracking, release-oriented, or independently valuable.

## Core law

Recover before recreating. Continue before reconstructing. Compound before replacing.

A branch or implementation is never disposable merely because it is non-default, old, divergent, hard to merge, or currently unselected. Before any lifecycle retirement, determine its unique capability, purpose, provenance, external references, and strongest destination or coexistence role.

Current selection is revisable. Verification is a checkpoint, not a ceiling. A machine recommendation may guide execution inside delegated scope but cannot create repository-disposition authority.

## Branch states

The useful state model is open rather than extinction-oriented:

1. **ACTIVE** — the repository's current visible working face.
2. **COEXIST** — independently useful or unresolved work remains available as a peer/specialist source.
3. **COMPOSE** — non-dominated capabilities should be combined and verified.
4. **TRANSPLANT** — a capability belongs in another repository or package; preserve the source ref while moving the function.
5. **QUARANTINE** — preserve exact lineage while keeping unsafe, secret-bearing, corrupt, or untrusted content out of the active route.
6. **SUPERSEDED** — lifecycle retirement may be appropriate only after unique value, functional equivalence, lineage preservation, and Operator-delegated retirement scope are established.
7. **BLOCKED** — an unresolved destination, proof gap, or technical constraint prevents the local lifecycle operation while unrelated progress continues.

No state implicitly authorizes provider deletion.

## Master Strand

The visible working face should make accepted, currently selected capability easy to find and operate, while the wider repository preserves the information needed to challenge or improve that selection.

The strand carries both:

### Alpha — Function

- executable logic;
- schemas and interfaces;
- tests and acceptance criteria;
- operational configuration;
- user-visible capability.

### Omega — Continuity

- source commit and origin repository;
- author and timestamp where available;
- provider receipts;
- verification results;
- hashes and artifact locations;
- supersession or coexistence rationale;
- rollback and recovery paths;
- destination or peer-role decision when one has actually been made.

Function without provenance is fragile. Provenance without usable function is archival. Strong engineering keeps both without forcing all value into one physical ref.

## Pillars, pistons, and peers

Repository responsibilities and bounded capabilities are architectural descriptions, not hierarchy.

A capability may be:

- integrated into the current repository when that clearly strengthens its responsibility;
- composed with the current implementation when both hold non-dominated strengths;
- transplanted when another repository is a better technical home;
- retained as a specialist peer when consolidation would destroy useful separation;
- quarantined when execution risk is not yet resolved;
- retired only under explicit Operator-delegated lifecycle scope and evidence that valuable capability and lineage survive.

Repository-count reduction and branch-count reduction are not success metrics.

## Comparison and integration sequence

```text
INVENTORY
→ RECOVER INTENT, LINEAGE, AND UNIQUE CAPABILITY
→ COMPARE CURRENT PRIMARY, SPECIALIST PEERS, AND CREDIBLE CHALLENGERS
→ CLASSIFY COEXIST / COMPOSE / TRANSPLANT / QUARANTINE / SUPERSEDE-CANDIDATE
→ EXECUTE ONLY INSIDE OPERATOR-DELEGATED SCOPE
→ VERIFY CAPABILITY, REGRESSIONS, LINEAGE, AND RECOVERY
→ RECORD RECEIPTS AND CURRENT SELECTION
→ KEEP THE NEXT CHALLENGE / EVOLUTION CURSOR OPEN
```

A local inability to perform one lifecycle action changes route or sequencing. It does not create an organization-wide stop and does not broaden machine authority.

## Conflict rule

A merge conflict is evidence of divergence, not proof that one side should disappear.

When useful work cannot merge cleanly:

1. identify exact files, behavior, tests, interfaces, intent, and provenance on both sides;
2. compare non-dominated strengths;
3. reconstruct or compose the strongest compatible result on an appropriate reversible work surface;
4. verify behavior and regressions;
5. preserve the source refs and lineage regardless of which implementation is currently selected;
6. leave specialist behavior independently available when composition would erase useful separation.

## Repository destination rule

A capability's technical home should be chosen from evidence about responsibility, interfaces, data/security boundaries, execution environment, maintenance cost, reusability, and Operator objective.

Destination analysis may recommend a move. Cross-repository mutation still requires the active Operator objective and delegated execution scope. A repository, contract, topology, score, or prior designation cannot manufacture that delegation.

## Bot, dependency, release, and experimental branches

Automated and generated branches are evaluated by effect, not category.

- A compatible security fix can be integrated after verification.
- A superseded dependency update can remain a historical source while a stronger update is selected.
- Conflicting updates can be compared or composed.
- A major-version experiment can coexist until compatibility is understood.
- Release metadata may be regenerated from the selected implementation without erasing the historical release ref.
- An experimental branch may remain a specialist capability donor even when it is not the current production route.

## Lifecycle retirement gate

Lifecycle retirement is distinct from provider ref deletion.

A branch may be classified as **SUPERSEDED** only when:

- unique value is preserved or proven absent;
- replacement/equivalence is verified for the capabilities being retired;
- lineage remains recoverable;
- the Operator has delegated the retirement decision for that scope.

Even when those conditions pass, **provider ref deletion is a separate exact-target operation**. This specification, its runtime, a CI pass, a receipt, or a classifier does not authorize deletion.

## Pull-request rule

Pull requests and branches are repository-appropriate work surfaces, not forbidden categories.

Use direct integration, a PR, a temporary branch, an isolated worktree, or another reversible path according to the Operator objective, repository protections, collaboration/review needs, and technical constraints. Do not make PR existence or absence a proxy for project authority or completeness.

## Estate objective

The GlacierEQ estate should converge toward:

- clear current working faces;
- recoverable intent and lineage;
- explicit repository responsibilities without hierarchy laundering;
- strong composition across specialized peers;
- no hidden unique progress;
- no stale machine state silently outranking current evidence or Operator direction;
- evidence-backed current selections that remain challengeable;
- safe retirement only where valuable prior capability survives.

It **does not require organization-wide branch extinction** or a disposition for every ref as a condition of forward progress.

## Machine implementation

- Runtime: `operational_cognition/master_strand.py`
- Tests: `operational_cognition/test_master_strand.py`
- Manifest: `manifests/runtime/AKOS_MASTER_STRAND.json`
- Historical consolidation ledger: `ledger/2026-07-24_MASTER_STRAND_CONSOLIDATION.md`

Compatibility names such as historical "extinction" classes may remain only where callers still depend on them. Their current semantics must resolve to non-destructive retirement analysis and may never authorize provider deletion.

## Truth boundary

This specification governs AKOS-local inventory, comparison, composition, lineage, and lifecycle analysis. It does not govern peer repositories, does not make `main` universally mandatory, does not create cross-repository disposition authority, and does not make a successful verification result a project permission.

Only the Operator changes project direction or delegates project-level retirement. Technical evidence may prove facts, expose defects, and constrain what can truthfully be claimed; it does not become a competing project authority.
