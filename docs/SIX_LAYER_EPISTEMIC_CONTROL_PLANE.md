# AKOS Six-Layer Epistemic Control Plane

AKOS is the HOW-TO-KNOW layer of the GlacierEQ control plane.

It does not select the Operator's mission. It provides the shape by which information becomes knowledge, knowledge becomes a model, models are attacked, and surviving claims become verified operating state.

## Six layers

1. **Perception / Acquisition** — what can actually be retrieved, observed, measured, or supplied firsthand?
2. **Provenance / Authority** — where did it come from, what lineage does it have, and is that source authoritative for this question?
3. **Classification / Truth State** — unknown, hypothesized, inferred, observed, corroborated, disputed, contradicted, or verified.
4. **Inference / Model Construction** — what dependency, causal, architectural, chronological, or strategic model best explains the observations?
5. **Adversarial Falsification** — what is the strongest competing explanation, contradiction, hidden assumption, or failure condition?
6. **Operational Verification / Learning** — what safe experiment, execution, readback, benchmark, or primary source can resolve the model, and what did reality teach us?

```text
PERCEIVE -> PROVENANCE -> CLASSIFY -> MODEL -> FALSIFY -> VERIFY -> LEARN -> REENTER
```

## Shared-state binding

AKOS emits/consumes epistemic records through:
- `public.control_plane_epistemic_state_v1`
- estate boot view: `public.control_plane_continuity_spine_v1`

The owning implementation remains `operational_cognition/epistemology.py`. The database is a durable interoperability surface, not a replacement for the AKOS engine.

## Authority boundary

```text
OPERATOR: what are we trying to accomplish?
AKOS: what do we actually know and how strongly?
LIVE SOURCE: what is factually true at this scope and time?
ORCHESTRATOR: what path best advances the objective?
EXECUTOR: what actually happened?
READBACK: did reality reach the target state?
```

AKOS can mark a proposition disputed, unknown, contradicted, or unverified. It cannot silently replace the Operator's objective with its own.

## Firsthand knowledge

Operator firsthand knowledge is a first-class source kind. Preserve it as such. When independent proof matters, distinguish:
- operator firsthand observation;
- independent external corroboration;
- live provider/runtime readback;
- model inference.

Do not erase firsthand knowledge because corroboration has not yet been retrieved. Do not promote it to an unrelated external fact without evidence.

## Contradiction handling

```text
CONFLICT
 -> PRESERVE BOTH CLAIMS
 -> COMPARE PROVENANCE / INDEPENDENCE
 -> RE-READ STRONGEST SOURCE
 -> GENERATE STRONGEST ALTERNATIVE
 -> RUN DECISIVE PROBE WHEN AVAILABLE
 -> RESOLVE OR KEEP DISPUTED
```

## Execution as knowledge acquisition

Execution is an epistemic instrument. CI, tests, benchmarks, connector probes, deployments, and post-action readback can falsify models.

Failure should produce:
- failed assumption;
- source or model that supported it;
- corrected proposition state;
- new test/probe;
- architecture or routing improvement;
- durable receipt/frontier update.

## Estate constellation

AKOS is intended to interoperate with:
- Monolith for cartography;
- Aspen Grove for memory/continuity/provenance;
- Tower of Babel for technology selection/proof;
- Make-It-Heavy for independent perspectives;
- Mega Skills for capability composition;
- Genius-Mastery for learning/teaching;
- Job App Helix for evidence-bound iterative application;
- Mastermind for mission routing;
- computer-user for execution/readback;
- Omni Engine for ingestion/observability;
- apex-control-plane and Supabase for continuous shared state.

AKOS is the epistemic lattice running through those systems, not a repository that absorbs them.
