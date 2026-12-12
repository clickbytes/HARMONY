# Architecture and ownership

**Direction note:** see [VISION](VISION.md), [APPLICATION](APPLICATION.md), [KNOWLEDGE_CONTRACT](KNOWLEDGE_CONTRACT.md) and [ECOSYSTEM_MAP](ECOSYSTEM_MAP.md) for the extended framework. Research repositories are candidate sources, not mandatory software modules; the runtime and knowledge library co-evolve through bounded vertical slices. Keep reference and experimental providers separate. This specification preserves the existing runtime boundaries and is not superseded by a conceptual component diagram.

[Home](../README.md) · [Interaction model](INTERACTIONS.md) · [CLI proposal](CLI.md) · [AMPERES integration](AMPERES.md)

## Current implementation

One Rust 2024 library exposes one pure function. The native example owns the sampling clock and CSV formatting. No service, database, network call, GPU or third-party crate is required.

## How the research projects fit together

The [mathematical foundation](MATHEMATICAL_FOUNDATION.md) provides a common vocabulary for different laws. The following mapping describes proposed responsibilities, with [sources and pinned revisions](../REFERENCES.md). These are design influences rather than live integrations.

| Question | Input from related work | What HARMONY would keep |
|---|---|---|
| What does a quantity mean? | MATTER | Entity, units, context, uncertainty and evidence source |
| Which facts depend on which inputs? | SEED and SEED-G | A typed graph with explicit assumptions, derived quantities and independent inputs |
| Which relationships can change the state? | Domain adapters and the HARMONY solver | A reviewed law, its valid regime and its transfers across the system boundary |
| Can this region be simplified? | FRACTALS and origins-of-organization | A projection, lost state, conserved quantities and a test at matched observation times |
| Is the simplification worth its cost? | NOVA, NOVA-X and MOSAIC | Comparable alternatives with total work, memory and error for the requested output |
| Can we tell the alternatives apart? | PRISM, ASAP and TRUTH | A measurement protocol, uncertainty and an independent comparison |

For example, the two-cell case uses MATTER-style context to distinguish **where** a stock resides. A dependency graph exposes whether the calculation depends on its initial split. A scale map removes that split. The solver can still preserve total amount, while an observer of remaining A can expose the missing information. This chain identifies the precise question to return to a researcher.

## CLI first, library underneath

The [executable model contract](MODEL_CONTRACT.md) governs the runner and files. The [validation specification](VALIDATION.md) defines what their checks can establish.

The proposed binary is a thin caller of the library. It resolves paths, maps errors to process exit codes and writes the result. The library should accept validated values without inspecting the working directory, environment, argument list or network. A project implemented in any language can launch the CLI and read files. Rust clients may later call the same library directly.

| Boundary | Input | Output | Reason to keep it separate |
|---|---|---|---|
| Project adapter | Domain records and assumptions | Scenario and provenance | A change of catalogue or instrument affects one project |
| Reader | Exact input bytes | Validated typed parameters or a field error | CLI and library callers need consistent semantic checks |
| Model | Initial state, elapsed time and parameters | State or numerical failure | Science tests should run without filesystem setup |
| Runner | Validated scenario and output clock | Samples and diagnostics | Large traces can stream without storing every row in memory |
| Writer | Samples and run metadata | Versioned files and final status | A consumer can reject incomplete work |

Use built-in model identifiers for the first CLI. A genuinely new interaction initially requires reviewed Rust code and a test. Keep input files declarative. Defer a general expression language, dynamically loaded code and server APIs until a specific consumer requires them.

## Longer-term execution flow

```mermaid
flowchart LR
  A[Domain model] --> V[Validate inputs]
  V --> S[Initial state]
  S --> K[Evolve state]
  K --> B[Check balances]
  B --> O[Observe and record]
  B -->|next step| K
  O --> U[Atlas or CLI]
  O --> C[Controller]
  C -->|admissible action| K
```

| Layer | Responsibility | Boundary |
|---|---|---|
| Domain model | Quantities, units, stoichiometry, rates and valid ranges | Domain projects own evidence and interpretation |
| Integrator | Time evolution, events and error estimates | Never infer missing parameters implicitly |
| Balance checker | Count external transfers and residuals | Record violations and stop invalid runs |
| Observer | Sampling, noise and latency | Expose only declared measurements |
| Controller | Select actions from observation history | Reserve privileged state access for explicit oracle controls |
| Experiment runner | Capture inputs, versions, diagnostics and outcomes | Retain failures |
| Viewer | Render trajectories using simulation timestamps | Keep frame rate independent of numerical steps |

Physical transition graphs may contain cycles. Evidence dependencies must form a directed acyclic graph. Use distinct identifiers and validation rules for the two.

## Research feedback outside the solver

The simulation runs on physical time. Research progresses through versioned decisions. The feedback process reads completed artifacts or retained failure evidence. It never edits a running model or a frozen protocol.

```mermaid
flowchart TD
    P[Protocol and model revision] --> R[Run and evidence]
    R --> C[Independent comparison]
    C -->|Decision supported| D[Scoped conclusion]
    C -->|Decision blocked| T[Reproduce and triage]
    T -->|Implementation defect| B[Local regression case]
    T -->|Research question| Q[Versioned gap report]
    Q --> A[Candidate answer with source]
    A --> V[New replay and control results]
    B --> V
    P --> V
    V --> I[Independent review]
    I --> D
    I --> U[Unresolved or superseding question]
```

| Responsibility | Proposed input and output | Independence rule |
|---|---|---|
| Comparator | Run, reference and protocol → discrepancy with units and uncertainty | Check evidence from outside the production code when possible |
| Investigator | Discrepancy and counterchecks → minimal example and question | Identify local defects before routing |
| Directory | Category and context → candidate projects with reasons | An unmatched case stays local. A suggested route grants no permission. |
| Responding project | Question and approved inputs → bounded answer or request for evidence | Its claim status stays under its own review rules |
| Verifier | Archived inputs and candidate → separate replay and control records | Original metric, threshold and failed cases remain visible |
| Reviewer | Evidence history → scoped decision and affected consumers | Proposing a change cannot count as independently accepting it |

Keep three kinds of links distinct. The **interaction graph** can contain cycles. The **evidence graph** points from existing artifacts to later results. Reopening creates a new revision. The **project directory** can contain mutual referrals without making the projects build dependencies of each other. A gap does not trigger a clone, a GitHub write or a solver installation.

See the [question lifecycle](RESEARCH_INTERFACE.md#lifecycle) and the [analytical handoff](GAP_EXAMPLE.md). The design works with local files before any service or AI assistant is introduced.

## Implementation decisions

- Keep the CPU reference in Rust and f64. Introduce an ODE solver when a named network exceeds the analytical model. Check convergence against known solutions and tighter tolerances. Test stiffness separately.
- Split time steps at changes of forcing. Locate cutoff crossings between samples and report timing error. Screen refreshes do not determine event times.
- Start Atlas integration with files. Consider WebAssembly in a Web Worker for interactive browser control after comparing native and browser trajectories.
- Profile one CPU thread before introducing parallel independent runs. Require an end-to-end benchmark including transfers and precision checks before adopting a GPU backend.
- Split crates when a second consumer needs an independent interface or a heavy dependency needs isolation.

## Proposed failure handling

Distinguish invalid inputs, missing evidence, solver failure, balance violation and physical termination. Retain the last valid state and termination reason. A missing result cannot establish zero energy or physical infeasibility.
