# APEX Capability Evolution First Deployment

Date: 2026-08-20
Status: ACTIVE FIRST DEPLOYMENT

## Objective

Replace freeze-oriented repository control with capability-scoped, evidence-bound, challengeable APEX evolution while preserving verified checkpoints, ambitious target state, unique mechanisms, donor value, and recovery information.

## Foundation landed in AKOS

- Blueprint: `docs/APEX_CAPABILITY_EVOLUTION_GRAPH_BLUEPRINT.md` — commit `9bd0ad41e0f97deb2a66f3c1b113c0cc90fd256c`
- Machine schema: `schemas/apex_logic/capability-evolution.schema.json` — commit `cc79488239ba34b143a802790a8a18399bd322bc`
- Validator: `tools/validate_apex_capability_evolution.py` — commit `eb3c8e7bf5469f565af8f3871a1020b02bdb9827`
- Validator adversarial tests: `tests/test_apex_capability_evolution.py` — commit `3ee68b8160855c54de8ede31018c76973465d3aa`
- Reusable repository verifier: `.github/workflows/apex-capability-evolution-reusable.yml` — commit `a60887f264226393391ef1808fbc808060b2b601`
- Estate graph builder and semantic-loss detector: `tools/build_apex_capability_estate_graph.py` — commit `3547c0247364183ea66b29ba384b8fb15841d86e`
- First estate source registry: `manifests/apex_capability_estate_sources.v1.json` — commit `5be326657fe3ff6420a6f778243a488be57feb6a`
- Estate graph tests: `tests/test_apex_capability_estate_graph.py` — commit `c1797403ae93a65a88903df0086705274970664b`
- Scheduled/on-demand estate graph workflow: `.github/workflows/apex-capability-estate-graph.yml` — commit `ba5fde9689778d9bdccf36f9ce09cc0185297ed6`

## First four repository deployments

### GlacierEQ/spacex-propulsion-monitor

- Capability graph v2: `d7c0fb904a85d80846e912d9730ab4e7ce1307d7`
- Thin target router v4: `ff84b06f59f5ee8c88b0f57d39cc70719dced479`
- Reusable APEX verifier binding: `9ee77f66bf4e84a8d7567e9605f1d47d2116450a`
- Evolvable excellence state v3: `c933e89e14c153140a5363df63471735b9c5621e`
- Public truth gate aligned with capability graph: `ef37c2bdc1816639f07481685b5a0a614edb2b06`
- Operate entrypoint wording aligned with selected route: `27fb14efb252ff7c4b121e2c76a74a625f7845ee`

Preserved: exact CI receipts, deterministic health evaluation, threshold/outlier logic, trend/degradation mechanisms, cross-sensor correlation, vibration-spectrum analysis, controller donor mechanisms, public nonclaims, and predictive/service/anomaly target frontiers.

### GlacierEQ/spacex-pad-weather-gate

- Capability graph v2: `c07b0ddffee339597ce3d142ea5ab3919a68669e`
- Thin target router v4: `d0adae834e5df2d522ddcdea82d327911c4acf01`
- Reusable APEX verifier binding: `520890bbf946f91047417968f084f0f86f886dd3`
- Evolvable excellence state v3: `cea38e0f150835113018199fd15bdd60502689e0`
- Public truth gate aligned with capability graph: `a7040e335a464474994b63c5a0acf89f0f268c9d`

Preserved: Python deterministic rule evaluation, Go electric-field aggregation, exact CI receipts, public scope boundaries, broader rule composition, probabilistic forecasting, operating-window optimization, service, and event-publication frontiers.

### GlacierEQ/spacex-launch-sequencer

- Capability graph v2: `4dd151ef4e8955a1b83dd063df04410afe447694`
- Thin target router v4: `05508c1798aa4a8cbd05e0471a5548e4d6064843`
- Reusable APEX verifier binding: `9d8418d464cf6b0c13463b3d9acb8a79b3c70809`
- Evolvable excellence state v3: `494380b352e3eb4139edd22d59e64f7bbfa5a113`
- Public truth gate aligned with capability graph: `dd1a2162e227b920188d58c28e994a10464798d6`

Preserved: countdown FSM, hold/resume accounting, milestone ordering, readiness voting, fail-closed abort handling, callback failure isolation, Go timing donor, probabilistic research donor, integration scaffold, exact proof receipts, and timing/policy/service/event frontiers.

### GlacierEQ/spacex-orbital-mechanics

- Capability graph v2: `262eb00ad39f2a19f35269cb715319349d98856c`
- Thin target router v4: `88e5029014fca5d969ccd13055fb582250d112b2`
- Reusable APEX verifier binding: `177ee194cd026aedb64df17c720aff9422496386`
- Evolvable excellence state v3: `196803ad5d1243b1b3dc7e27afbd4776c4d0a5f0`
- Public truth gate aligned with capability graph: `5aa49f937a342dce1b10ff278423cd446d0ee2db`

Preserved and elevated: repository-native Lambert two-body implementation as selected research capability, prior exact CI receipts, Kepler/state conversion, transfer and J2 mechanisms, C++ transfer reference donor, Julia propagation donor, restored-capability recovery record, and higher-order/N-body/rendezvous/service/benchmark frontiers.

## Cross-repository graph behavior

Selection is per capability, not per repository. A repository may simultaneously provide selected mechanisms, challengers, donors, and target frontiers.

The source registry records first composition opportunities:

1. environmental status + countdown readiness policy;
2. equipment-health events + constrained workflow;
3. orbital research outputs + milestone-event orchestration;
4. a shared programmatic query/event interface extracted without collapsing domain implementations.

## Semantic-loss protection

The estate graph builder compares previous and current graphs and reports:

- lost capabilities;
- lost selected routes;
- lost donor mechanisms.

Any such loss returns a review-required result instead of silently declaring consolidation success.

## Verified readback

Current `main` readback confirmed all four repository capability graphs use:

- `glaciereq.repository-capability-evolution.v2`;
- `CURRENT_BEST_REVISABLE`;
- operator-objective precedence;
- capability-donor preservation;
- explicit selected capability lists;
- explicit challengers;
- explicit donors;
- active target frontiers;
- lineage and recovery rules.

Current `main` readback also confirmed all four target contracts use `glaciereq.repo-target-contract.v4` and route into `machine/capability-planes.json` rather than duplicating a frozen control plane.

## Verification limitation recorded, not hidden

The connected GitHub surface used in this run does not expose workflow dispatch or general push-run discovery. A clean local network fetch was also blocked by runtime network isolation. Therefore this run does not claim that the newly added push-triggered reusable workflows have completed successfully yet.

Source readback verifies the committed machine state. The next execution should inspect the first APEX Capability Evolution workflow runs and repair any concrete failure without weakening the invariants.

## Remaining cleanup frontier

The old search index still exposes older-SHA residue in README, bridge, operation-probe, excellence-score, and historical machine surfaces. Current files must be fetched before mutation because indexed hits are not reliable evidence of current state.

Known live residue already identified:

- generic operation probes contain a technical `canonical_uri` compatibility field in some repositories;
- additional README/AKOS/excellence-score surfaces may still carry retired vocabulary and require current-main inspection;
- evidence tokens containing `AUTHORITY` are scope/nonclaim markers and are not the retired repository-selection model, but should remain clearly separated from APEX selection semantics.

## Next execution sequence

1. Inspect and repair the first reusable-workflow runs.
2. Sweep current-main README, AKOS bridge, excellence-score, operation-probe, and generated surfaces across the four repositories.
3. Remove remaining retired vocabulary from active APEX-owned surfaces while preserving external compatibility at isolated boundaries.
4. Expand the source registry to the next high-value repository families.
5. Materialize the estate graph as an inspectable generated artifact and compare it against the prior graph on every migration.
6. Add evidence freshness and objective-scoped fitness comparison.
7. Add composition proposals and challenger promotion receipts.
8. Connect active target frontiers to engineering tasks so ambitions become implementation opportunities.

## Completion principle

The goal is not a renamed hierarchy. The goal is an estate that can discover stronger mechanisms, preserve unique value, compose across repositories, prove what works, retain ambitious frontiers, detect semantic loss, and continuously evolve toward the operator objective.
