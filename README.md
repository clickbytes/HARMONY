# HARMONY

**A research-driven multiscale scientific modeling and executable knowledge framework.**

HARMONY's development direction is to accumulate reusable, verified scientific knowledge and turn simulation limitations into bounded research questions that can be investigated across the clickbytes ecosystem. Known reference physics, alternative hypotheses, effective models and observations are kept distinct. Chemistry, materials, living systems and astrophysics are independent workloads, not hardcoded assumptions about a single universal generator.

**Current status (2026-12-12):** roadmap and agent onboarding adoption only. The existing Rust analytical two-state prototype remains the only implemented simulation in this checkout. No new physical model, upstream integration, GPU speedup, whole-cell simulation or fundamental generator is established by this change.

## Start here — humans and agents

| Entry point | Purpose |
|---|---|
| [AGENTS.md](AGENTS.md) / [CLAUDE.md](CLAUDE.md) | Local operating instructions and cross-repository boundaries |
| [STATUS.md](STATUS.md) | Verified baseline, planned work, blockers and next action |
| [Agent handoff](docs/AGENT_HANDOFF.md) | Cold-start instructions; first task and scope |
| [Master graph plan](docs/MASTER_GRAPH_PLAN.md) | Full architecture, migration proposal and 84 task packets |
| [Canonical task DAG](research/graph-plan.json) / [Mermaid graph](research/graph.mmd) | Exact task dependencies; not the physical graph |
| [Reviewed task state](research/task-state.json) | Empty baseline of task dispositions; no accepted tasks yet |
| [Ecosystem protocol](docs/ECOSYSTEM_PROTOCOL.md) | Knowledge exchange, gap routing and review |
| [Knowledge contract](docs/KNOWLEDGE_CONTRACT.md) | Initial contract design, pending implementation and review |
| [Migration map](docs/MIGRATION.md) | Old roadmap to new graph; provisional until G00.01 |

From the repository root (Python 3, standard library only):

```sh
python tools/graph_plan.py --validate
python tools/graph_plan.py --state research/task-state.json --ready
python tools/graph_plan.py --state research/task-state.json --packet G00.01
python tools/graph_plan.py --state research/task-state.json --summary
python -m unittest discover -s tools -p 'test_graph_plan.py' -v
```

The first task is **G00.01 — Baseline and repository reconciliation**. Read its bounded packet; verify the checkout and actual commands before any implementation. The graph is a read-only planning instrument; it does not grant authorization or validate scientific evidence. The graph's original revision identifier is retained as `0.2-proposed` to preserve the supplied artifact; the maintainer-requested adoption makes it the working roadmap, not a confirmed scientific formulation. The original H1–H4 hypotheses and normative specifications remain unchanged. Review contradictions explicitly before changing them.

## Long-term direction

```mermaid
flowchart TD
  A[Established scientific knowledge] --> K[Versioned executable knowledge]
  B[Independent research projects] --> K
  K --> R[HARMONY SDK and runtime]
  R --> V[Independent validation and gap detection]
  V --> Q[Bounded research requests]
  Q --> B
  V --> D[Scoped supported capabilities]
```

SEED-G supplies the graph of premises and laws; MATTER supplies context and provenance; FRACTALS supplies scale transitions; BABE and other domain projects can contribute effective models. PRISM, TRUTH and ASAP support uncertainty and observation checks. LINKZ may carry reviewed exchanges when interoperability is demonstrated. AMPERES, ORIGINS and other applications test model transfer. SEED, FOUNDATION, AVED and other alternatives do not gate the ordinary reference stack. GERG is permanently reference-only.

---

## Original prototype and technical specifications

The following baseline documentation is retained for engineering continuity. Its original status statements describe the prototype, not completion of the new plan.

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
