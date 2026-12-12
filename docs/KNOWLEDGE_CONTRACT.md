# Executable scientific knowledge — initial contract design

Status: design guidance, not an implemented schema or library. Canonical existing [mathematical foundation](MATHEMATICAL_FOUNDATION.md) and [model contract](MODEL_CONTRACT.md) remain authoritative. See [master plan](MASTER_GRAPH_PLAN.md) section 2 and G02 tasks for the complete proposed contract, examples, validation and migration. Resolve disagreements before implementation.

A reusable artifact is a typed, versioned, independently reviewable scientific object. A research repository can provide many artifacts; an artifact can cite multiple independent sources. Keep provenance and licences. Never import all prose as executable truth. Reference and experimental profiles remain separate; established physics must not require successful SEED/FOUNDATION inference.

| Kind | Role |
|---|---|
| Constant / parameter / data | Measured, defined, derived, fitted or unknown values, units and uncertainty |
| Decoder | Explicit derivation from declared inputs; count auxiliary rules, fitted data and imported information |
| Interaction / evolution model | State transitions and constraints; law plus declared valid regime |
| Closure / scale bridge | Restrict, reconstruct or approximate with conservation, information loss and uncertainty |
| Solver | Numerical execution, tolerances, resource and error accounting |
| Observer / validator | Measurement mapping, reference comparisons and independent checks |

Minimum manifest: qualified ID/version, kind/profile/status, owner, source locators and exact revisions, implementation entry/digest, explicit typed inputs/outputs and units/frame, assumptions, domain predicate and out-of-domain behavior, dependencies and provenance, uncertainty, validation level/evidence and licence. Unknown, absent, inapplicable and contradictory are separate. Missing values are never silently zero. A structural/schema check does not establish a correct formula or empirical validity.

Start with bounded reference decoders (reversible exchange and independent physical families as specified by G02/G03), then a shared physicochemical workload. SEED-G graph and MATTER semantics are adapters, not duplicate sources of truth. No arbitrary expressions or manifest-supplied commands; no remote code fetch during a run. External solver wrappers are labelled as such. Parameter accounting must expose the full decoder/rule/data cost. Do not use a generated graph or a plausible simulation as proof of emergence or a universal law.

## Knowledge intake and publication lifecycle

Intake is not admission. First register the source with its exact revision, reading level, licence, original claim status and evidence lineage. Extract candidate semantic records; distinguish a law, a static decoder, a state model, a dynamic kernel, a solver, a scale bridge and an observer. Resolve explicit premises and required information with SEED-G, context with MATTER and validity/scale restrictions with domain references. An analogy cannot be compiled into a physical coupling without evidence.

Develop a package under a stable ID with a reviewed manifest and implementation, independent positive and negative controls and clear unsupported-domain behavior. Record structural, symbolic, numerical, empirical and independent prediction checks separately, not as interchangeable grades. Publish a scoped reviewed version into the reference registry only when its required gate is satisfied; keep experimental candidates in a separate profile. On a retraction or incompatible change, preserve prior evidence, mark affected packages and replay their consumers before promotion. Source projects retain their own claims and release authority.

A decoder is a declared mapping from inputs and explicit rules to outputs. Account for independent supplied inputs, fitted coefficients, imported tables, decoder complexity and external solver calls; a measured quantity is not a derived output simply because a wrapper returns it. A generator is a candidate that supplies parameters, rules or states, and may require several roots. A shared dependency graph is not proof of a shared physical origin. G02 builds the reference path; G10 audits alternatives. Never gate reference execution on experimental hypotheses.

See [VISION](VISION.md), [RESEARCH_STRATEGY](RESEARCH_STRATEGY.md) and [DEVELOPMENT_PATH](DEVELOPMENT_PATH.md) for intent; these are design constraints, not evidence that a package SDK or registry currently exists.
