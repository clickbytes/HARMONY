# HARMONY

**A research-driven multiscale scientific modeling, executable knowledge and discovery framework.**

> Build the ability to simulate physical interactions across scales. Let the limits of each simulation determine the next useful research question. Turn independently supported answers into reusable knowledge, and test that knowledge in other domains.

HARMONY is a long-term application and research ecosystem, not a finished universal simulator. Its mission is to accumulate the most general, economical and independently adequate descriptions of matter and interactions available, to execute and compose them within declared regimes, and to expose what still prevents reliable predictions. It draws on established external science and the independent clickbytes programmes; their existing names and repository boundaries are not a fixed software module tree.

**Status (2026-12-12):** strategic direction and graph roadmap installed. The implemented simulation is still the closed reversible two-state Rust example. The SDK, knowledge registry, model composer, multiscale execution, research routing and workbench are targets, not shipped capabilities. No fundamental generator, whole-cell simulation, optimized battery or new physical law is established.

## One framework, three connected products

```mermaid
flowchart TD
  A[Established science and measurements] --> K[Executable knowledge library]
  B[Independent research programmes] --> K
  K --> R[HARMONY runtime and SDK]
  R --> S[Simulation, observation, inverse design]
  S --> V[Independent validation and gap diagnosis]
  V --> D[Scoped supported capabilities]
  V --> Q[Bounded research requests]
  Q --> B
  V --> K
```

| Product | Responsibility |
|---|---|
| Knowledge library | Versioned reference data, decoders, interaction laws, effective models, scale bridges, observations and validators; explicit premises, uncertainty, source lineage and validity |
| Runtime and SDK | Typed model composition, reproducible simulation, measured error and cost, later interactive exploration and optimization |
| Research-feedback framework | Diagnose implementation, information, model, scale and observation gaps; route authorized bounded questions, review answers and replay original cases |

Known reference models work independently of experimental generators. SEED seeks more fundamental parameter descriptions; FOUNDATION is a family of candidate constraints; SEED-G exposes law/decoder dependencies. MATTER contributes contextual representation; FRACTALS investigates scale bridges; BABE/NICEIL contribute candidate matter models; PRISM helps determine which missing inputs matter; LINKZ is a candidate exchange mechanism. A shared package can have multiple sources and a repository can supply multiple packages. No research repository is automatically a runtime dependency.

## Independent tests of generality

- **Materials and energy:** independently reproduce a reference battery, then search within device-level volume, energy, cost, safety, supply and lifecycle constraints (AMPERES).
- **Organization and life:** study nonliving physical/chemical organization and shared transport; test the FORMULA-OF-LIFE threshold as a hypothesis, not a rule that creates life. Later, compare scoped cell-process models with independent references.
- **Matter and cosmology:** test nuclear populations, thermal/fluid/gravity models and observations (BABE, NICEIL, DFID and related programmes).
- **Fundamental models:** compare candidate generators against reference physics with full decoder, data and independent-input accounting. A single generator is not required.

A common mathematical shape does not establish a common physical mechanism. Each capability must state what is preserved, approximated, unknown or unsupported. The overall universe has no meaningful fixed completion percentage.

## Start here — maintainers and agents

| Entry point | Authority and purpose |
|---|---|
| [VISION.md](docs/VISION.md) | Project charter, intent and boundaries |
| [DEVELOPMENT_PATH.md](docs/DEVELOPMENT_PATH.md) | Capability slices and reading of the task DAG |
| [AGENTS.md](AGENTS.md) / [CLAUDE.md](CLAUDE.md) | Agent operating rules, task selection and authority |
| [STATUS.md](STATUS.md) / [Agent handoff](docs/AGENT_HANDOFF.md) | Current verified state and next bounded task |
| [Master graph plan](docs/MASTER_GRAPH_PLAN.md) | Original comprehensive roadmap and task packets |
| [Canonical task DAG](research/graph-plan.json) / [Mermaid](research/graph.mmd) / [Task state](research/task-state.json) | Exact dependencies, task disposition; not a physics graph |
| [Research strategy](docs/RESEARCH_STRATEGY.md) / [Hypotheses](HYPOTHESIS.md) | Scientific tests and existing H1–H4 |
| [Knowledge contract](docs/KNOWLEDGE_CONTRACT.md) / [Application](docs/APPLICATION.md) | Proposed SDK/library and product requirements |
| [Ecosystem map](docs/ECOSYSTEM_MAP.md) / [References](REFERENCES.md) | Candidate sources and audited reference links |
| [Ecosystem protocol](docs/ECOSYSTEM_PROTOCOL.md) / [Research interface](docs/RESEARCH_INTERFACE.md) | Gap routing, review, permission and replay |
| [Direction decision](research/decisions/DIR-0001.md) / [Migration map](docs/MIGRATION.md) | Why the roadmap was adopted; previous milestones |

Read these documents according to the active task, not all at once. The graph is canonical for task IDs, dependencies and acceptance; the original specifications remain authoritative for their technical scope. Resolve conflicts in a reviewed record. This project uses English for code, documentation and research records.

From the repository root, using Python 3 (standard library only):

```sh
python tools/graph_plan.py --validate
python -m unittest discover -s tools -p 'test_graph_plan.py' -v
python tools/graph_plan.py --state research/task-state.json --ready
python tools/graph_plan.py --state research/task-state.json --packet G00.01
python tools/graph_plan.py --state research/task-state.json --summary
```

**Next task: G00.01 — Baseline and repository reconciliation.** Inspect the actual checkout and toolchains; record exact commands/results or blockers. No future capability is accepted by installing these plans. Partner tasks need separate authorization; GERG is permanently reference-only.

## What runs today

With a stable Rust toolchain supporting edition 2024:

```sh
cargo test --locked --offline
cargo run --locked --offline --example exchange
```

The example prints 31 samples of two synthetic stocks in mol, from 0 to 30 s. The expected final amounts are about 0.252 and 0.748 mol. See [model](docs/MODEL.md), [source](src/exchange.rs), [example](examples/exchange.rs) and [audit](docs/AUDIT.md). Extreme finite inputs have documented numerical limitations; repair or constrain them before public ingestion. The CLI, schema-based reader, general network solver, automatic scale selection, live integrations and GPU backend are not implemented. The Rust example requires no Python runtime, GPU, third-party crate or submodule.

## Technical specifications and original engineering controls

| Document | Responsibility |
|---|---|
| [Design](docs/DESIGN.md) · [Architecture](docs/ARCHITECTURE.md) · [Scope](docs/SCOPE.md) | Engineering choices, ownership and regimes |
| [Mathematical foundation](docs/MATHEMATICAL_FOUNDATION.md) · [Interactions](docs/INTERACTIONS.md) | Evolution, conservation, projection and error |
| [Model contract](docs/MODEL_CONTRACT.md) · [CLI](docs/CLI.md) | Executable boundary, schemas and result files |
| [Validation](docs/VALIDATION.md) · [Audit](docs/AUDIT.md) | Controls, regressions and readiness |
| [Gap workflow](docs/GAPS.md) · [Worked gap](docs/GAP_EXAMPLE.md) | Minimal counterexample and research request |
| [Project cases](docs/PROJECTS.md) · [AMPERES](docs/AMPERES.md) | Synthetic application examples and intended consumers |
| [Experiments](docs/EXPERIMENTS.md) · [Protocol](docs/PROTOCOL.md) · [Original roadmap](docs/ROADMAP.md) | Existing study procedures and preserved milestones |

HARMONY owns execution and reproducibility. Each contributing programme owns its scientific claims, sources, research decisions and release authority. Knowledge exchange is explicit, versioned and reviewable. The reference profile remains usable when speculative research fails.
