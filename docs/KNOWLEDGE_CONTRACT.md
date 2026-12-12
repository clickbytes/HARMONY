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
