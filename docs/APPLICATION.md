# HARMONY application and SDK — product requirements

Design target, not a shipped UI, service or executable. The reference runner and contracts come first (G01–G06); the initial cockpit is G12.01, and optional orchestration is G12.02–G12.04. Do not implement all views before their underlying evidence contracts exist.

## Intended users

Researchers define questions and compare models; model developers contribute decoders, interactions, closures and validators; agents work on bounded research tasks; reviewers inspect evidence and replay; engineers run bounded parameter search or inverse design. The same runtime should support local CLI clients in several languages and a later interactive workbench.

## Workbench modes

| Mode | Input | Output | Boundary |
|---|---|---|---|
| Model explorer | Versioned library | Laws, typed parameters, units, provenance, dependency graph and validation scope | No automatic scientific claim from graph connectivity |
| Scenario composer | Initial state, environment, interactions, observable, horizon and budget | Validated execution plan or named gap | Reject dimension/assumption conflicts and unsupported model coupling |
| Forward simulation | Frozen scenario, resolved packages and solver | Trajectory, observations, invariant/error logs, run manifest | Model and physical time fixed during run |
| Scale inspector | Fine/coarse pair and observable | Error/cost/uncertainty, lost information, conditional ensemble where justified | Camera zoom is not physical refinement |
| Inverse design | Objective, search space, constraints and uncertainty | Candidate tradeoffs, cost and uncertainty | No unvalidated guarantee of feasibility or global optimality |
| Validation/replay | Original run and reference | Reproduction, independently checked discrepancy or refusal | Separate reference from simulation and review from acceptance |
| Research cockpit | Gap/task/evidence records | Reviewable queue, local packet, dependencies and impacts | No automatic upstream actions or invented progress |

A 3D view, when relevant, should show units, real spatial scale, time coordinate and resolution. A model cannot recover microscopic history merely by zooming. Show unsupported regions explicitly. Animation frame rate is independent of solver steps and sampling. No fabricated numerical results or visually plausible synthetic structures represented as observations.

## Typical workflow

1. Ask a physical question with target observable and allowed information. Choose reference or experimental profile.
2. Inspect required and available knowledge, validity conditions and uncertainty. Resolve versioned models and dependencies, or produce a missing-input/model error.
3. Run under frozen controls, capture immutable traces, boundary accounting, seed, errors and resource cost. Let the observer see only permitted information.
4. Compare a reference or alternative at matched settings; isolate gaps and propose bounded next steps.
5. Reuse validated artifacts in a new question, or export an authorized research request and replay its reviewed response.

## Implementation and delivery constraints

Rust remains the CPU-first host for contracts, runner and local CLI. Python is useful for source analysis, independent references, experimentation and task tooling. C/C++/CUDA and other backends are optional after profiling, with versioned process or ABI boundaries. Use a simple local file exchange first; no mandatory database, network service, LLM or recursive submodule checkout. The target workstation is 16 CPU cores, 128 GB host RAM and RTX 3070 Ti (nominal 8 GB VRAM); benchmark actual hardware and preserve CPU fallback. A larger run must state allocation, accuracy, work and output limits; do not claim throughput without measurement.

Adopt existing domain standards and solver formats when they solve a real compatibility problem. Examples to review include FMI for coupled models, SBML/SED-ML for applicable biochemical models and experiments, and established simulation packages for particular regimes. These are candidates, not installed dependencies. Keep a domain adapter thin enough to expose what it imports and computes.

The SDK must permit independent contributors to develop a minimal model package locally, validate its contract, run positive/negative controls and publish a reviewed immutable version. Do not allow arbitrary manifest-specified commands or remote code download during a simulation. Provide deterministic replay where appropriate and explicit stochastic streams otherwise. Treat untrusted source data as data.

## Readiness signals

Expose named supported capabilities and excluded regimes, model validation levels, reproducibility, observed error, peak memory and elapsed cost. Track reviewed task dispositions against frozen graph denominators, not an alleged percentage of complete knowledge. Do not conflate an accepted negative study with a supported capability. Show separate engineering, research and optional partner status.

[Knowledge contract](KNOWLEDGE_CONTRACT.md) · [Model contract](MODEL_CONTRACT.md) · [Development path](DEVELOPMENT_PATH.md) · [CLI](CLI.md).
