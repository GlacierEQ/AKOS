# Monolith Estate Intelligence Skills

## Purpose

These skills define the operating discipline for working across repository estates at 100-repository scale and beyond **without turning estate management into a suppression engine**.

The objective is maximum coherent capability, relevant truth, recoverable lineage, powerful composition, and verified execution under the Operator's intent.

Monolith is an estate intelligence map. It is not the owner of repositories, branches, specialists, or project direction.

## 1. Mission-to-Capability Resolution

Translate the Operator's mission into:

- full intended outcome;
- affected domains and systems;
- candidate repositories and branches;
- prior gains and capability donors;
- shared schemas, interfaces, services, and deployment surfaces;
- security/privacy boundaries;
- evidence required for present-tense claims;
- opportunities for cross-repository compounding;
- real blockers and alternate execution routes.

Do not begin with repository reduction. Begin with the mission and resolve the **strongest relevant capability graph**. A small subgraph may be sufficient for one diagnostic question, but it may not silently redefine the larger mission.

## 2. Live Estate Discovery

Discover repositories through current connected sources. Capture source system, repository ID/name, visibility, default branch, current revision where available, updated time, pagination/coverage limits, observation time, and source hash/cursor where available.

Never label a bounded result estate-complete when pagination, permissions, connectors, local-only sources, archived copies, private surfaces, or unindexed branches may exclude records.

## 3. Identity and Lineage Resolution

Resolve casing, hyphen/underscore variants, renames, forks, mirrors, backups, generated children, predecessor/successor chains, public/private projections, and concept-name versus actual-repository relationships.

Identity resolution is descriptive. **It does not grant destructive authority.** Similarity, common ancestry, shared names, or conceptual overlap are comparison triggers—not proof that one system should absorb or retire another.

Maintain reversible alias and lineage maps.

## 4. Multi-Axis Classification Without Suppression

Keep separate:

- domain;
- whole / component / peer / donor relationships;
- implementation responsibility;
- visibility;
- provenance/authorship;
- activity;
- maturity;
- evidence level;
- deployment/projection state;
- privacy class;
- freshness;
- release relevance;
- unique capability;
- interface role;
- experimental value.

Classification describes state. It does **not** authorize merge, archive, retirement, demotion, deletion, or loss of independent identity.

## 5. Capability Donor Analysis

For every relevant repository or branch ask:

- What unique mechanism exists here?
- Is it implemented, documented, experimental, inferred, or merely named?
- Which systems consume it or could compound with it?
- What implementation/interface boundary can be reused?
- What license/provenance constraints apply?
- What prior or alternate behavior would be lost if it disappeared?
- Could this remain an independently valuable specialist even if another system overlaps part of its role?

A small repository can be a high-value donor or specialist. Size, public prominence, recent activity, or evidence maturity do not determine survival value by themselves.

## 6. Dependency, Interface, and Impact Mapping

Build typed edges for imports/packages, APIs, schemas, databases, connectors, environment contracts, deployments, generated artifacts, workflows, documentation, evidence/receipt dependencies, and capability exchange.

Before changing a shared primitive, identify downstream consumers, alternate implementations, migration/recovery paths, and verification required in each affected system.

## 7. Prior-Work Recovery

Before planning or building:

1. locate current working states plus relevant prior checkpoints;
2. identify audits, registries, matrices, packages, branches, archives, and predecessor implementations;
3. reconcile conflicts without erasing them;
4. preserve verified and uniquely useful gains;
5. recover displaced mechanisms;
6. compute the delta between the strongest prior/current capability set and the Operator's target;
7. extend or reconstruct forward rather than restarting from a smaller baseline.

## 8. Native Proof-Path Discovery

For each mission repository, discover its real stack and commands: install, lint/format, type/static checks, unit/integration/system tests, build, security checks, packaging, deployment verification, benchmarks, and runtime observation where relevant.

Proof calibrates present-tense claims. It does not reduce the target capability or make unverified systems disposable.

## 9. Wave Composition

Partition work by dependency, concurrency, and write-conflict—not by a desire to minimize scope.

Illustrative waves:

- estate discovery and state capture;
- identity/lineage reconciliation;
- independent repository inspection and verification;
- capability-donor recovery;
- shared dependency/interface analysis;
- parallel implementation or repair;
- cross-repository composition;
- integration/adversarial verification;
- deployment/projection reconciliation;
- continuation into the next bottleneck.

Independent repositories may run concurrently. Shared writes should use explicit coordination and merge/recovery strategy.

## 10. Resource-Budget Engineering

Time, context windows, rate limits, concurrency, memory, network quotas, mutation budgets, and provider limits are real engineering constraints.

Respond through:

- batching and pagination;
- staged retrieval;
- parallel workers;
- durable intermediate state;
- pointer-based loss-aware compression;
- anomaly-driven deeper inspection;
- resumable checkpoints;
- prioritization by expected capability gain.

**Resource bounds constrain execution mechanics; they do not authorize suppression of the mission, repositories, specialists, evidence, or target capability.**

## 11. Loss-Aware Compression

Use layered representations when scale requires them:

```text
estate observations
→ normalized registry
→ lineage + capability graph
→ domain/role aggregates
→ contradictions/anomalies
→ mission-relevant capability sets
→ native proof summaries
→ execution/composition decisions
```

Retain pointers to controlling records and reopen them whenever a summary may omit material context. Compression reduces transport volume, not objective breadth.

## 12. Evidence Monotonicity

Evidence classes do not inherit automatically:

```text
presence < documentation < static analysis < build < test < integration < deployment < observed operation
```

Use this to calibrate claims, not to rank repository worth or justify retirement.

## 13. Aggregate Failure and Recovery Semantics

- A required failure remains visible.
- A required blocker remains visible until repaired or rerouted.
- Missing repositories/sources remain visible as coverage gaps.
- Partial scopes expose denominators and exclusions.
- Do not average away critical failure.
- Do not let one failure collapse unaffected mission fronts.
- A blocked route triggers materially different route search before declaring the mission blocked.

## 14. Contradiction Detection

Detect contradictions among manifests, repository state, websites, source, resumes, evidence ledgers, READMEs, tests, receipts, aliases, deployments, Git revisions, architecture claims, and Operator corrections.

A contradiction is investigated, preserved, repaired, or carried visibly. It is not an excuse to choose the smaller interpretation by default.

## 15. Privacy and Public Projection

Separate public recruiter-safe systems, private operations, sensitive legal/personal material, upstream references, internal doctrine, and access-restricted evidence.

Privacy classification controls exposure. It does not mean the underlying capability, evidence, or system should be destroyed or treated as inferior.

## 16. Multi-Repository Change Planning

For a proposed change, identify:

- Operator target;
- source repositories and capability donors;
- affected peers/dependents;
- dependency/interface evidence;
- change ordering;
- preservation/migration/recovery path;
- per-repository tests;
- cross-system integration proof;
- release/deployment coordination;
- unresolved risks;
- newly unlocked capability.

Prefer shared packages, schemas, adapters, protocols, or peer interfaces where they genuinely compound capability. Do not force consolidation merely because a shared abstraction is possible.

## 17. Reconciliation and Receipts

Each material run should retain enough state to resume accurately: mission, discovery sources, snapshot IDs, repositories/branches considered, deeply inspected surfaces, coverage gaps, identity decisions, capability findings, contradictions, changes, revisions, tests, artifacts, blockers after reroute, and next frontier.

Receipts preserve truth and continuation. **Receipts are not the product.**

## 18. Map Regeneration

After meaningful state or relationship changes:

1. update source-backed descriptive records;
2. run relevant contract/classification checks;
3. regenerate dependent projections;
4. verify counts and scope notes;
5. compare deltas;
6. read back the actual result;
7. continue capability work.

A projection mismatch is a repair target. It does not automatically block unrelated useful capability or grant the map authority over repositories.

## 19. Company and Frontier Mapping

Map:

```text
company/domain
→ consequential bottlenecks
→ required capabilities
→ verified + emerging GlacierEQ capabilities
→ specialist systems + capability donors
→ integration opportunities
→ missing proof / experiments / demonstrations
→ role-specific projection
```

Do not require company-named repositories. Do not collapse reusable systems merely to create a cleaner recruiter story.

## 20. Website / Evaluator Projection

Generate powerful relevant views such as repository constellations, bottleneck maps, donor graphs, evolution timelines, evidence matrices, dependency impact views, and machine-query surfaces.

Public projection selects and explains. It does not acquire lifecycle authority over the estate.

## 21. Large-Scale Review Heuristics

Deep-inspection priority increases when a repository/branch is foundational, on a critical path, publicly relied upon, a shared dependency, recently changed, contradictory, failing, security-sensitive, identity-unresolved, a likely high-value donor, or highly connected.

Lower immediate inspection priority may be appropriate for obvious untouched upstream mirrors or unrelated material **for the current mission**, but that is scheduling—not quarantine, devaluation, or retirement.

No repository is suppressed because it is old, small, experimental, similarly named, unverified, private, non-APEX LOGIC, or currently outside a projection.

## 22. Completion Standard

A repository-scale checkpoint is complete only when:

- the Operator's requested outcome controls the work;
- scope/coverage are explicit;
- current mutable targets came from current discovery;
- relevant lineage and donor capability were inspected;
- material owning/implementing repositories were inspected before runtime claims;
- required proof paths ran or exact blockers survived reroute attempts;
- contradictions remain visible until resolved;
- prior useful capability survives;
- cross-system integration is verified where claimed;
- generated projections agree with the actual state sufficiently for their purpose;
- the achieved capability is durably recoverable;
- the next frontier is explicit while the larger target remains unreached.

## 23. Anti-Minimization / Anti-Suppression Law

Never default to:

- minimum complete subgraph;
- minimum viable scope;
- smallest useful repository set;
- smallest coherent change;
- arbitrary hard repository-count ceilings as project strategy;
- mandatory lineage collapse;
- one APEX LOGIC owner as a reason to demote peers;
- quarantine as routine handling of low-priority systems;
- merge/archive/retire because a repo appears thin, stale, duplicate, or unsupported;
- freeze after a verified checkpoint;
- governance, cleanliness, catalog completeness, or projection consistency as substitutes for real capability.

Use bounded scopes as diagnostic/execution instruments when technically required. Preserve the full target and continue upward.

**Direction: discover -> recover -> understand -> strengthen -> compose -> verify -> deploy/project -> evolve.**
