# HARMONY

**A research-driven multiscale scientific modeling, executable knowledge and discovery framework.**

> Build the ability to simulate physical interactions across scales. Let the limits of each simulation determine the next useful research question. Turn independently supported answers into reusable knowledge, and test that knowledge in other domains.

HARMONY is a long-term application and research ecosystem, not a finished universal simulator. Its mission is to accumulate the most general, economical and independently adequate descriptions of matter and interactions available, to execute and compose them within declared regimes, and to expose what still prevents reliable predictions. It draws on established external science and the independent clickbytes programmes; their existing names and repository boundaries are not a fixed software module tree.

**Working snapshot, 13 December 2026.** The Rust tools cover exchange networks, time integration, thermal and chemical balances, diffusion and steady ion transport in controlled examples. Empirical validation, cross-family generality, multiscale predictions and a universal generator remain open. See [current status](STATUS.md) and [iteration records](research/iterations/).

**[Open the offline research cockpit](apps/cockpit/index.html)** from a checkout. Compare synthetic runs, explore all 84 tasks and trace a failed check to its evidence. For a current terminal report run `python -I -B apps/cockpit/report.py`. [Reader and verification guide](apps/cockpit/README.md).

[Investigate two failed checks](research/gaps/README.md) with the local Rust gap registry. Reproduce an accuracy limit and a corrected schema defect, inspect the evidence and see why both research records still await decisions.

**[Explore the changing inflow](research/evidence/G03.02/network.html)** by opening the file locally. Track three compartments, compare with the closed pair and choose a time step to see the cost and accuracy. [Model and commands](knowledge/models/networks/README.md) · [Independent review](research/reviews/G03.02.md)

**[Explore the two simulations offline](research/runs/report.html)** by opening the file locally in a browser. Move the time slider to see the amounts and temperatures side by side. The [run index](research/runs/manifest-index.json) and [comparison code](tools/compare_consumers.py) provide the data and numerical checks.

[Run the two-process example](docs/COMPOSITION.md) to see why moving an additional 0.3 mol over 30 seconds changes the final amount in the receiving store by only 0.049876 mol. The [review](research/reviews/G03.01.md) records the independent tests and numerical limits.

[Compare delayed sensor readings](research/evidence/G04.03/observation.html) at 6 and 7 seconds. Switch between the total and an additional local reading. Explore the effect of correlated initial amounts in the [uncertainty study](research/uncertainty.md).

[Replay a cutoff between samples](research/evidence/G03.03/events.html) and switch the priority of two simultaneous queue actions. The [event model](knowledge/models/queue/README.md) separates physical time, sampling and playback.

**[Test the spring clock and circuit signs](research/evidence/G03.04/families.html)** offline. Compare six step sizes and reverse the voltage source. See [the Rust runner and independent checks](tests/families/README.md) for reproduction.

[Plan an exchange run](tests/budgets/README.md) with explicit limits on model memory, computation, elapsed time and trace size. [See the measured costs](research/benchmarks/README.md) including verification and failed attempts.

**[Remove a diffusion premise](research/evidence/G02.06/premises.html)** and inspect the resulting decision. The [SEED-G adapter](adapters/seed_g/README.md) preserves the graph and shows which values the Rust programs still need.

**[See how evidence changes what is known](research/evidence/G02.07/context.html)** in a finite particle model. Try conflicting observations and trace shared sources with [the pinned MATTER adapter](adapters/matter/README.md).

**[Compare five model classes in one experimental runner](research/evidence/G03.06/pilot.html)**. Inspect errors against two references and the [limits of the H1 pilot](research/results/H1.md).

**[Check a research handoff offline](research/handoffs/README.md)**. The two examples show why measuring an extra quantity changes the question. [Read the evidence and permission boundaries](docs/EXCHANGE.md).

[Change the hidden split](research/evidence/G04.04/split.html) and inspect why a conserved total cannot always predict the amount left. [See the proof and replay](research/ecosystem/EI-0001/README.md).

[Run the scale bridge](sdk/scale_bridge/README.md) to compare a chemical forecast with the temperature of two insulated bodies. The same sum can represent many different preparations.

[Compare two transport clocks](research/evidence/G05.02/clocks.html) and inspect how exchange frequency changes accuracy and work. [Replay the controls](tests/coupling/README.md).

**[Explore equilibrium](research/evidence/G06.01/equilibrium.html)** in two synthetic reactions. Compare forward and reverse rates, heat into the solution and the bath, and the changes in composition. [Model and commands](knowledge/models/chemistry/README.md) · [Independent review](research/reviews/G06.01.md)

**[Replay an external solver result](adapters/external/README.md)** for a sealed column. The [comparison table](tests/external/README.md) shows how a nearly exact global inventory hid local errors.

**[Inspect a diffusion column](research/benchmarks/diffusion/column.html)** by opening the file locally. Choose a cell to compare its two face transfers with its reaction. [Accuracy and cost](research/benchmarks/diffusion/README.md) · [Rust commands](knowledge/models/transport/README.md)

[When does zero current mean equilibrium?](tests/ion_transport/) Compare a single carrier with two mobile ions in the [offline ion experiment](research/evidence/G06.03/ions.html).

[Where does diffusion work?](research/experiments/R-MD/) The [offline replay](research/evidence/G06.04/dimer.html) compares molecular displacement, the Rust diffusion forecast and a reference with inertia.

[When is a simpler model enough?](research/experiments/R-H2-H3/) Explore the [offline model selector](research/evidence/G05.03/choice.html) and the cost of choosing again on every call.

[Watch salt move at zero net current](research/evidence/G06.05/ports.html) and compare the same law with a neutral barrier. [Methods and limitations](research/ecosystem/EI-0002/).

[Preview which experiments need replay](crates/harmony-research/impact/) after a source changes or a calibration is withdrawn.

[Explore the cell comparison](research/evidence/G07.01/cell.html) offline. Compare predicted energy and voltage at equal discharge times. [Model](applications/amperes/reference/README.md) · [Results and controls](research/experiments/R-CELL/README.md)

[Inspect the held-out policy search](research/evidence/G07.02/design.html) for a fixed cell. Compare two predictors with direct simulations and see which limits exclude a candidate. [Results and replay](research/experiments/R-CELL-SEARCH/README.md)

[Check model voltage against three measured cells](research/evidence/G07.03/evidence.html) and vary the hypothetical thermal offset that changes the 9 W decision. [Evidence, limits and request](research/results/battery.md)

[Can you see the phase?](research/evidence/G10.01/phase.html) Explore the two-level [Rust model](knowledge/models/quantum/README.md) and see what one axis can hide.

[Where did the numbers come from?](research/seed-audit/README.md) Follow the measurements and formula choices behind the atomic and diffusion examples.

[The missing measurement](research/evidence/G10.03/measure.html) shows why a match on four hydrogen energy levels can hide an error. [Try six isolated input routes](sdk/generator/README.md).

[Explore the cancellation between two mass corrections](research/evidence/G10.04/mass.html) · [Check all 128 conversions](research/experiments/R-RG/README.md)

[Can one shared rate explain three clocks?](research/evidence/G10.05/clocks.html) · [Check the assumptions](research/experiments/R-TIME/README.md)

[Which predictions qualify for adoption?](research/results/generator.md) · [Test a source withdrawal](research/ecosystem/EI-FUNDAMENTAL/README.md)

[Explore orbit accuracy](research/benchmarks/gravity/orbits.html) · [See the gravity benchmark](research/benchmarks/gravity/README.md)

[CPU performance at identical output](docs/PERFORMANCE.md) · [Reproduce the trials](research/benchmarks/cpu/README.md)

[Follow the iteration tree](docs/ITERATIONS.md) for the routes from the first transfer test to shared physical chemistry, the application and the independent research branches. The live queue comes from the [reviewed state](research/task-state.json).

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
| [Knowledge contract](docs/KNOWLEDGE_CONTRACT.md) / [Application](docs/APPLICATION.md) | Local candidate profile and product requirements |
| [Ecosystem map](docs/ECOSYSTEM_MAP.md) / [References](REFERENCES.md) | Candidate sources and audited reference links |
| [Ecosystem protocol](docs/ECOSYSTEM_PROTOCOL.md) / [Research interface](docs/RESEARCH_INTERFACE.md) | Gap routing, review, permission and replay |
| [Direction decision](research/decisions/DIR-0001.md) / [Migration map](docs/MIGRATION.md) | Why the roadmap was adopted; previous milestones |

Read these documents according to the active task, not all at once. The graph is canonical for task IDs, dependencies and acceptance; the original specifications remain authoritative for their technical scope. Resolve conflicts in a reviewed record. This project uses English for code, documentation and research records.

From the repository root, using Python 3 (standard library only):

```sh
python tools/graph_plan.py --validate
python -m unittest discover -s tools -p 'test_graph_plan.py' -v
python tools/graph_plan.py --state research/task-state.json --ready
python tools/graph_plan.py --state research/task-state.json --events research/task-events.jsonl --validate
python tools/graph_plan.py --state research/task-state.json --summary
```

Select an ID from the current queue and use `python tools/graph_plan.py --state research/task-state.json --packet TASK_ID`. Check [the ledger](research/LEDGER.md), evidence and local scope. Partner work needs separate authorization. GERG is permanently reference-only.

## What runs today

Use Rust edition 2024 with the dependencies in Cargo.lock already cached for offline operation. The executable runs without Python. On Windows append .exe to the binary path. Choose a new output directory for each run.

```sh
cargo test --locked --offline
cargo build --locked --offline --release --bin harmony
target/release/harmony validate docs/spec/thermal.json --json
target/release/harmony run docs/spec/thermal.json --out runs/thermal-001 --json
target/release/harmony verify runs/thermal-001 --input docs/spec/thermal.json --json
python tools/compare_consumers.py
python tools/compare_consumers.py --binary target/release/harmony
```

[CLI guide](docs/CLI.md) · [Exchange](examples/exchange/README.md) · [Heat transfer](examples/thermal/README.md) · [Known numerical limits](docs/MODEL_CONTRACT.md) · [Knowledge record checks](docs/KNOWLEDGE_CONTRACT.md)

Both fixtures use 31 samples from 0 to 30 s. The Python audit uses 80-digit arithmetic and checks the retained data without running the original binary. Exact replay via the CLI requires the original executable bytes. Rebuilding can change that identity. The earlier `cargo run --locked --offline --example exchange` still prints a nine-place CSV. No general composition, automatic scale selection, live integrations or GPU solver is available.

## Trace a result to its inputs

Use the [offline resolver](crates/harmony-registry/README.md) to check a model and its selected files before calculating. The targets are `exchange`, `thermal` and `hydrogen`. For example, from the project root run

```sh
cargo build --manifest-path crates/harmony-registry/Cargo.toml --release --locked --offline
crates/harmony-registry/target/release/harmony-resolve thermal --require unit=J
```

The report links the two 30-second temperatures to the exact energy inputs, capacities, reference temperature and implementation. It also explains why the amount fixture was rejected. An incompatible request such as `thermal --require unit=mol` exits 2. See [the numerical controls](research/evidence/G02.05/audit.json).

## Reference calculations and tests

The [offline constants](knowledge/constants/README.md) keep SI definitions separate from CODATA adjustments. The [thermal SDK](sdk/decoder/README.md) takes explicit quantities. The [static reference calculations](knowledge/decoders/reference/README.md) compare reduced mass, hydrogen energy, free diffusion, unit conversion and thermal mapping. They do not evolve a coupled system.

Run the remaining tests separately from the root suite. For all Python checks use Python 3.10+ with jsonschema (tested with 4.26.0). Without jsonschema the schema suites are skipped.

```sh
python -m unittest discover -s tools
cargo test --manifest-path crates/harmony-knowledge/Cargo.toml --locked --offline
cargo test --manifest-path crates/harmony-registry/Cargo.toml --locked --offline
cargo test --manifest-path knowledge/decoders/reference/Cargo.toml --locked --offline
```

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
