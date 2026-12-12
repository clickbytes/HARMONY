# HARMONY

HARMONY is a Rust project for simulating interactions at a chosen scale and turning limitations of a simulation into testable research questions. The first target is a **local command-line tool** that several projects can use with their own models, evidence and computing budgets.

Two questions guide the design.

1. **How much detail does this answer require?** Choose an observable, a time horizon, an error tolerance and a cost limit. Compare simpler and more detailed representations against independent controls.
2. **If the answer is unreliable, what would settle it?** Preserve the smallest example that exposes the problem, identify a missing input or assumption, ask the project best placed to investigate it, then test the response against the original case.

For instance, two regions may hold exactly one mole between them. The total is enough to check conservation. It can still leave the amount of unconverted material after one second uncertain by more than 0.3 mol. The [worked investigation](docs/GAP_EXAMPLE.md) shows why, what to ask FRACTALS and PRISM, and what would justify a decision.

## The intended research cycle

```mermaid
flowchart LR
    Q[Question and budget] --> M[Choose a model and scale]
    M --> S[Simulate and observe]
    S --> T[Check against a reference]
    T -->|Within scope| E[Record result and limits]
    T -->|Discrepancy| D[Reproduce and diagnose]
    D -->|Local defect| F[Correct and retest]
    F --> S
    D -->|Research gap| G[Prepare a focused question]
    G --> R[Review evidence or a proposed change]
    R --> V[Replay original and control cases]
    V -->|Supported decision| E
    V -->|Still unresolved| G
```

An independent reviewer can accept a bounded negative result. A project may learn that its measurements cannot support a requested prediction. That finding can guide a better experiment even if no more precise forecast is available.

## What runs today

The library solves one closed, reversible two-state model analytically. A fixed Cargo example prints a trajectory. Run these commands from the repository root with a stable Rust toolchain supporting edition 2024.

```sh
cargo test --locked --offline
cargo run --locked --offline --example exchange
```

The example prints 31 samples of two synthetic populations in mol. At 30 s their amounts should be close to 0.252 and 0.748 mol. See the [equations and numerical limits](docs/MODEL.md), [example source](examples/exchange.rs) and [readiness audit](docs/AUDIT.md).

**Design status.** The `harmony` executable, JSON reader, network solver, automatic scale selection, gap registry, AI assistance and project integrations are proposals. The examples under `docs/spec` document future formats. The current program does not read them. No Python runtime, GPU, third-party crate, network service or submodule is required for the Rust example.

## Four design specifications

These are the references for future implementation. The guides below give examples and procedures. When a guide disagrees with a specification, resolve the discrepancy before implementing or claiming support. Evidence of current behavior comes from the source and tests.

| Specification | What it defines |
|---|---|
| [Mathematical foundation](docs/MATHEMATICAL_FOUNDATION.md) | Symbols, evolution laws, balances, projections and error |
| [Executable model contract](docs/MODEL_CONTRACT.md) | Model responsibilities, execution order, units and run artifacts |
| [Validation](docs/VALIDATION.md) | Acceptance gates, regression cases and coverage of the four hypotheses |
| [Research interface](docs/RESEARCH_INTERFACE.md) | Qualified IDs, question versions, local routing, evidence and closure |

## Documentation

| If you want to… | Start here |
|---|---|
| Understand the purpose and how it can be tested | [Project brief](docs/DESIGN.md) · [Four research hypotheses](HYPOTHESIS.md) |
| Define entities, interactions and observations | [Architecture](docs/ARCHITECTURE.md) · [Interaction model](docs/INTERACTIONS.md) |
| Compare levels of detail under a resource budget | [Scale and complexity](docs/SCOPE.md) |
| Investigate a failed prediction | [Gap workflow](docs/GAPS.md) · [Worked investigation](docs/GAP_EXAMPLE.md) |
| Ask another project a specific question | [Reference map](REFERENCES.md) · [Routing directory](docs/spec/feedback/capabilities.json) |
| Integrate a project or plan a CLI client | [Project cases](docs/PROJECTS.md) · [AMPERES](docs/AMPERES.md) · [CLI proposal](docs/CLI.md) |
| Design, preserve and review a study | [Experiment workflow](docs/EXPERIMENTS.md) · [Protocol template](docs/PROTOCOL.md) |
| Check outstanding issues | [Readiness audit and similar tools](docs/AUDIT.md) · [Consistency review](docs/AUDIT.md#consistency-review) |
| Decide what to implement next | [Roadmap and acceptance tests](docs/ROADMAP.md) |

HARMONY owns execution and reproducibility. Each consuming project owns the interpretation and validity of its laws and data. A reference is a potential source of expertise. The project keeps questions and evidence local unless an owner authorizes sharing. Documentation, examples and research records use English.
