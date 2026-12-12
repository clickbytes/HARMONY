# Executable scientific knowledge — initial contract design

**Current scope.** Two local candidate records implement a narrow profile of this design. The [mathematical foundation](MATHEMATICAL_FOUNDATION.md) and [model contract](MODEL_CONTRACT.md) remain authoritative. The [master plan](MASTER_GRAPH_PLAN.md) describes the broader target. Scientific admission and publication remain separate decisions.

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

## G02.01 local candidate profile

Use Python 3.10+ and jsonschema (tested with 4.26.0). Run the following at the project root.

```sh
python tools/check_knowledge.py tests/knowledge/exchange.json tests/knowledge/thermal.json
python -m unittest discover -s tools -p test_knowledge.py
```

[Shape](../schemas/knowledge/artifact-v1.schema.json) · [Semantic checker](../tools/check_knowledge.py) · [Exchange record](../tests/knowledge/exchange.json) · [Thermal record](../tests/knowledge/thermal.json) · [Negative cases](../tests/knowledge/invalid.json)

The schema labels kinds and information states. The checker implements only two evolution records at 0.1.0, using a local qualified ID with an explicit owner and a separate version. IDs are ASCII, exact and case sensitive. A single batch cannot contain two records under one ID and version. Both remain candidates. The executable is the reviewed Rust scalar called by the scenario reader. Binding names are fixed labels. The checker never interprets expressions or opens paths supplied by a manifest. Its bind function returns five ordered arguments for one integer sample from 0 to 30. The same source pins and [consumer mapping](../tools/compare_consumers.py) determine the input stocks and rates.

The amount fixture assumes both initial stocks and rates. In the thermal fixture use the explicitly pinned capacities, reference, initial temperatures and conductance to derive excess energies and rates. The implementation uses binary64 arithmetic and exponential functions. No measured quantity is inferred. Each candidate references its source files and context by LF SHA-256, with local-only license status. The dependency list covers other executable knowledge packages only. Neither candidate has one. Their fixed source and evidence dependencies remain mandatory.

A defined, measured, fitted, derived, assumed or approximated value needs a binding. Unknown means unresolved, absent means explicitly missing, inapplicable means the attribute has no role, and contradictory means sources disagree. None may carry a value. None can fill a required argument, even if a fixture happens to contain zero. Unsupported contexts, units, code digests, dependencies, permissions and claims fail closed. Error thresholds concern the [frozen synthetic grid](../research/protocols/closed-pair-cli.md). No empirical uncertainty is available. The checker can enforce the declared signature of this reviewed implementation. It cannot discover undeclared dependencies inside arbitrary external code.

**Version lifecycle.** A change to meaning, units, source, executable, error criterion or validation scope requires a new version and fresh review. Preserve old records. A successor identifies a previous version of the same ID in supersedes. Mark the older version superseded only after review. Evidence withdrawal or an incompatible pin invalidates affected bindings until dependants have been reviewed and replayed. This first checker only admits original candidates with null supersedes and no package dependencies. It rejects every attempted successor or invalidation for execution. A general resolver and release workflow are outside this slice.
