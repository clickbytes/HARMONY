# HARMONY

**How much information does it take to predict a physical phenomenon?**

HARMONY is a scientific workbench for tracing predictions back to their assumptions, from atomic energy levels to battery discharge and orbital motion.

A **physical decoder** is a calculation that turns inputs into a prediction using explicit rules. Follow the rules forward to predict how a system behaves. Work backwards from an observation to find out which explanations still fit.

[Explore diffusion](#follow-a-decoder) · [Test an explanation](#work-backwards-from-observations) · [Compare descriptions](#what-stays-the-same) · [Research projects](#independent-research-shared-experiments) · [Run locally](#what-runs-today) · [Project status](STATUS.md)

![SEED asks which inputs are needed, SEED-G maps dependencies, and HARMONY tests predictions. Observations then constrain the possible inputs.](docs/figures/decoder-map.svg)

[**SEED**](https://github.com/clickbytes/SEED) asks whether fewer independent inputs can explain measured constants. [**SEED-G**](https://github.com/clickbytes/SEED-G) maps which laws, quantities and assumptions a prediction depends on. **HARMONY** runs selected calculations, compares them with references and looks for observations that separate competing explanations.

A short formula can hide a measured constant, a fitted coefficient or an entire table of answers. We [trace those inputs](research/seed-audit/README.md) before claiming any reduction in information. The reference models work independently of the search for a universal generator. That search remains open.

**[Open the interactive handbook](https://clickbytes.github.io/HARMONY/)** · [Print guide](https://clickbytes.github.io/HARMONY/editions/f8dd7fee44badc864bd256c2fc0d4aa1a7a6b311/guide.pdf) · [Download the offline edition](https://clickbytes.github.io/HARMONY/downloads/f8dd7fee44badc864bd256c2fc0d4aa1a7a6b311.zip) · [All editions](https://clickbytes.github.io/HARMONY/archive.html)

Explore [24 questions across eight volumes](docs/HANDBOOK.md). Try [one hydrogen case](https://clickbytes.github.io/HARMONY/#home), [remove a diffusion premise](https://clickbytes.github.io/HARMONY/#diffusion) or [build a handbook from this checkout](docs/HANDBOOK_BUILD.md). The published edition is a [reviewed snapshot](research/iterations/2026-12-13-handbook-build.md#handbook-publication).

> **Try the examples offline.** Open [the research cockpit](apps/cockpit/index.html) or a linked HTML experiment in your browser from a local copy of this repository. The saved views need no server or installation. GitHub displays the HTML source.

[Proposed moving calorimeter benchmark](docs/moving-calorimeter.md) separates bulk motion, local heating and clock rates.

## Follow a decoder

**How long does it take a cloud of freely diffusing particles to spread by 2 micrometres?** We measure spread by the root-mean-square displacement from each particle's starting point along one axis.

1. **Check the laws.** The [SEED-G example](research/interop/seed-g.md) combines conservation with Fick's law under three conditions. The field is smooth, diffusivity is constant and there are no sources. Remove any premise and HARMONY withholds this derivation.
2. **Supply what the graph leaves open.** Choose the target spread *L* and diffusivity *D*. For an unbounded line with no drift, the [Rust decoder](knowledge/decoders/reference/README.md) uses the additional relation *L² = 2Dt*.
3. **Calculate the time.** With *L* = 2 µm and *D* = 1,000 µm²/s, the answer is **2 milliseconds**. This describes the spread of a population. An individual particle can cross 2 µm earlier or later.

![Synthetic diffusion calculations. Doubling the target spread from 2 to 4 µm raises the time from 2 to 8 ms. Doubling only the diffusivity lowers it to 1 ms.](docs/figures/diffusion-time.svg)

[Remove a premise or change an input](research/evidence/G02.06/premises.html) · [Check the recorded numbers](research/evidence/G02.06/audit.json) · [Inspect the adapter](adapters/seed_g/README.md)

## Work backwards from observations

**Can four correct energy predictions hide a wrong electron mass?** Yes. In a simplified hydrogen model, all four levels depend on the same combination of electron mass *m* and fine-structure constant *α*. One error can cancel another.

![For a positive factor k, replace m with m divided by k squared and α with k times α. Each energy depends on mα² and stays fixed. The Bohr radius depends on 1 divided by mα and changes by a factor k.](docs/figures/hydrogen-decoder.svg)

The symbol ∝ means “is proportional to”. If *α* doubles while *m* falls to a quarter of its original value, every energy level stays the same. The **Bohr radius**, a length scale, doubles. This example holds the other constants fixed and assumes a nonrelativistic model with an infinitely heavy nucleus.

We tested [six ways to supply the inputs](sdk/generator/README.md). One, called the *compensated* route, received the energy scale through the Rydberg constant and adjusted the mass to compensate for an error in *α*. It matched all four energies in **65 of 65** synthetic evaluations. Only **33 of 65** also matched the radius.

![Recorded outcomes in case order. The energy test passes in all 65 cases. Adding the radius exposes 32 failures, marked with diagonal strokes.](docs/figures/hydrogen-test.svg)

Each predicted quantity had to fall within a relative error of 10⁻⁸. The 65 evaluations include one repeated input combination. The experiment shows how a second observable can expose hidden errors. It uses synthetic inputs and makes no claim of independently discovering a constant.

[Inspect individual cases](research/evidence/G10.03/measure.html) · [Read the derivation and controls](research/experiments/R-GENERATOR/README.md) · [See why the reference was retained](research/results/generator.md)

## What stays the same?

The hydrogen example changes the **physical inputs**. A change of **description**, such as expressing the same diffusion distance in nanometres, should preserve the physical prediction. Inspired by [Objectivity](https://github.com/clickbytes/SPECIAL-THEORY-OF-OBJECTIVITY), we use three questions to distinguish the two.

| Perspective | Changing the unit of length |
|---|---|
| **Relative** | **What does the reading say?** The spread is 2 µm or 2,000 nm. |
| **Relational** | **How do we convert it?** Going from µm to nm multiplies the number for length by 1,000. For *D*, measured in squared length per second, the factor is 1,000,000. |
| **Objective** | **What survives this change?** The time *L² / (2D)* remains 2 ms. |

In a [simulated clock experiment](research/experiments/R-TIME/README.md), changing all state labels consistently preserved every tested reading. Changing one coupling produced a difference that only some combinations of probes could detect. Increasing the allowed error hid even those differences. [Compare the clock readings](research/evidence/G10.05/clocks.html).

## Eight questions about a phenomenon

A useful description of a phenomenon specifies the system, the law, the conditions and what an observer can measure. To test it, also say which changes should leave the result intact and how large a discrepancy would count against it. Each question below opens a worked example.

| Perspective | A question you can investigate |
|---|---|
| Information | [Which constants were supplied independently?](research/seed-audit/README.md) |
| Mathematics | [Which assumptions let us derive the diffusion equation?](research/interop/seed-g.md) |
| Relationships | [Can two different states give the same reading?](research/evidence/G04.04/split.html) |
| Transformations | [What does relabelling a clock preserve?](research/experiments/R-TIME/README.md) |
| Dynamics | [Can a transfer stop between samples?](research/evidence/G03.03/events.html) |
| Scale | [When does diffusion stop describing molecular motion accurately?](research/experiments/R-MD/) |
| Emergence | [How can salt move when the net current is zero?](research/evidence/G06.05/ports.html) |
| Evidence | [How closely does a battery model match measured voltages?](research/results/battery.md) |

**Where does the diffusion approximation break down?** In the [molecular comparison](research/evidence/G06.04/dimer.html), the absolute error in predicted wave attenuation stayed below 0.04 at all three tested times for a 2 nm wavelength. The [protocol](research/experiments/R-MD/protocol.md) also specified a counterexample at 0.5 nm and 0.2 ps. It predicted a discrepancy greater than 0.10. The simulation gave **0.190**. Varying time and wavelength separately would help locate the boundary.

## Independent research, shared experiments

**HARMONY is where the projects come together.** Each team develops its models, tests and claims in its own repository. HARMONY records the exact version used, checks a specific prediction and documents what the available evidence leaves unresolved.

![Thirteen independent sources grouped by topic feed HARMONY. A gap in a prediction leads back to a scientific question.](docs/figures/research-network.svg)

The [research source guide](docs/RESEARCH_SOURCES.md) connects every project in the figure to a file at a specific commit and to the study that used it. The arrows show how research informs an experiment. A project may contribute a method, a dataset or just a limit on what we can conclude.

For example, [MATTER](research/interop/matter.md) helps distinguish a temperature from a temperature difference. [BABE](research/benchmarks/gravity/README.md) supplies a force calculation for checking orbits. [PRISM](research/ecosystem/EI-0001/README.md) helps us ask what a measurement can actually determine. The same discipline applies downstream. The [AMPERES battery case](research/results/battery.md) remains unresolved because the available measurements do not match the proposed operating conditions.

**All 14 Git submodules are optional.** The 13 sources in the figure inform scientific studies. The [Model Context Language pilot](research/interop/mcl.md) tests how agents communicate results, including a failed accuracy check. The simulator runs without any of these checkouts. [Inspect one source at a time](docs/RESEARCH_SOURCES.md#inspect-an-optional-submodule).

**How should agents share evidence?** HARMONY keeps an [MCL evidence register](research/mcl/README.md) so future language decisions can use successes, failures and measured costs. A table saved tokens for 16 routing decisions but lost its advantage on one row.

## What runs today

**Working snapshot, 13 December 2026.** The Rust tools cover exchange networks, time integration, thermal and chemical balances, diffusion and steady ion transport in controlled examples. Empirical validation, cross-family generality, multiscale predictions and a universal generator remain open. See [current status](STATUS.md) and [iteration records](research/iterations/).

**[Run the desktop workbench](apps/workbench/README.md)** to change one exchange rate, inspect 31 samples and check whether Rust reproduces every value. After building the release CLI, run `python -I -B apps/workbench/desktop.py` from the repository root.

**[Open the offline research cockpit](apps/cockpit/index.html)** from a checkout. Compare synthetic runs, explore the 84 base tasks and trace a failed check to its evidence. For a current terminal report run `python -I -B apps/cockpit/report.py`. [Reader and verification guide](apps/cockpit/README.md).

### Run a simulation and verify it

The main CLI saves and verifies closed-pair exchange and heat transfer. It can also print a three-compartment network run or a [two-process transfer ledger](docs/COMPOSITION_CLI.md) to stdout. Other studies have their own commands in the [experiment guide](#experiment-guide). To check the saved examples without building Rust, run `python tools/compare_consumers.py` from the repository root.

Use Rust edition 2024 with the dependencies in `Cargo.lock` cached for offline operation. See the [build guide](docs/RELEASE.md) for cache preparation. The executable runs without Python. On Windows append `.exe` to the binary path. Choose a new output directory for each closed-pair run.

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

Both closed-pair fixtures use 31 samples from 0 to 30 s. The Python audit uses 80-digit arithmetic and checks the retained data without running the original binary. Exact replay via the CLI requires the original executable bytes. Rebuilding can change that identity. The earlier `cargo run --locked --offline --example exchange` still prints a nine-place CSV. No general composition, automatic scale selection, live integrations or GPU solver is available.

### Can a balanced simulation be wrong?

```sh
target/release/harmony diagnose research/evidence/G15.05/upper.json --reference research/evidence/G15.05/reference.json
```

The total balances, but the error in compartment B at one second exceeds the stock limit by a factor of about 39. [Compare the two verdicts](docs/DIAGNOSTICS_CLI.md) and see what happens without a reference.

### Trace a result back to its premises

```sh
target/release/harmony trace diffusion
target/release/harmony trace diffusion --without law.fick
target/release/harmony trace alpha-pair
```

The first trace explains a 2 ms result. The second withholds the result when one law is missing. The last shows how a formula can depend on its target through the search that selected it. [Read the decoder traces](docs/LINEAGE_CLI.md).

### Follow two processes on a shared pair

A meter moves 0.3 mol from A to B over 30 seconds. The final amount in B increases by only 0.049876 mol because the changing stocks alter the reversible exchange. Compare the last entries in `samples` and inspect each signed transfer under `postings`.

```sh
target/release/harmony compose exchange
target/release/harmony compose metered
```

[Run all three cases and check the ledger](docs/COMPOSITION_CLI.md). Each row measures the change since time zero. Adding rows across time would count earlier transfers more than once.

### Follow a changing inflow

Start with 1 mol in A. The source adds another 0.75 mol over 30 s. How much reaches C? Read the last sample’s third stock and compare it with the signed transfer from B to C.

```sh
target/release/harmony validate knowledge/models/networks/ramp.json --json
target/release/harmony run knowledge/models/networks/ramp.json --steps-per-second 32 --json
```

[Read the network output and reproduce the comparison](docs/NETWORK_CLI.md). At 32 steps/s both fixtures passed the numerical checks. The higher-rate control shows why an accepted input can still miss the error target.

<details>
<summary>Trace a result to its inputs and run the reference tests</summary>

### Trace a result to its inputs

Use the [offline resolver](crates/harmony-registry/README.md) to check a model and its selected files before calculating. The targets are `exchange`, `thermal` and `hydrogen`. For example, from the project root run

```sh
cargo build --manifest-path crates/harmony-registry/Cargo.toml --release --locked --offline
crates/harmony-registry/target/release/harmony-resolve thermal --require unit=J
```

The report links the two 30-second temperatures to the exact energy inputs, capacities, reference temperature and implementation. It also explains why the amount fixture was rejected. An incompatible request such as `thermal --require unit=mol` exits 2. See [the numerical controls](research/evidence/G02.05/audit.json).

### Reference calculations and tests

The [offline constants](knowledge/constants/README.md) keep SI definitions separate from CODATA adjustments. The [thermal SDK](sdk/decoder/README.md) takes explicit quantities. The [static reference calculations](knowledge/decoders/reference/README.md) compare reduced mass, hydrogen energy, free diffusion, unit conversion and thermal mapping. They do not evolve a coupled system.

Run the remaining tests separately from the root suite. For all Python checks use Python 3.10+ with jsonschema (tested with 4.26.0). Without jsonschema the schema suites are skipped.

```sh
python -m unittest discover -s tools
cargo test --manifest-path crates/harmony-knowledge/Cargo.toml --locked --offline
cargo test --manifest-path crates/harmony-registry/Cargo.toml --locked --offline
cargo test --manifest-path knowledge/decoders/reference/Cargo.toml --locked --offline
```

</details>

## Experiment guide

Open the collections below for interactive replays, source code and independent checks. The [iteration records](research/iterations/) and [technical reviews](research/reviews/) document the limits of each result. The [four research hypotheses](HYPOTHESIS.md) remain open.

<details>
<summary>Transport, motion and observation</summary>

- [Explore the two simulations offline](research/runs/report.html) by opening the file locally in a browser. Move the time slider to see the amounts and temperatures side by side. The [run index](research/runs/manifest-index.json) and [comparison code](tools/compare_consumers.py) provide the data and numerical checks.
- [Explore the changing inflow](research/evidence/G03.02/network.html) by opening the file locally. Track three compartments, compare with the closed pair and choose a time step to see the cost and accuracy. [Model and commands](knowledge/models/networks/README.md) · [Independent review](research/reviews/G03.02.md)
- [Run the two-process example](docs/COMPOSITION.md) to see why moving an additional 0.3 mol over 30 seconds changes the final amount in the receiving store by only 0.049876 mol. The [review](research/reviews/G03.01.md) records the independent tests and numerical limits.
- [Compare delayed sensor readings](research/evidence/G04.03/observation.html) at 6 and 7 seconds. Switch between the total and an additional local reading. Explore the effect of correlated initial amounts in the [uncertainty study](research/uncertainty.md).
- [Replay a cutoff between samples](research/evidence/G03.03/events.html) and switch the priority of two simultaneous queue actions. The [event model](knowledge/models/queue/README.md) separates physical time, sampling and playback.
- [Test the spring clock and circuit signs](research/evidence/G03.04/families.html) offline. Compare six step sizes and reverse the voltage source. See [the Rust runner and independent checks](tests/families/README.md) for reproduction.
- [Remove a diffusion premise](research/evidence/G02.06/premises.html) and inspect the resulting decision. The [SEED-G adapter](adapters/seed_g/README.md) preserves the graph and shows which values the Rust programs still need.
- [See how evidence changes what is known](research/evidence/G02.07/context.html) in a finite particle model. Try conflicting observations and trace shared sources with [the pinned MATTER adapter](adapters/matter/README.md).
- [Change the hidden split](research/evidence/G04.04/split.html) and inspect why a conserved total cannot always predict the amount left. [See the proof and replay](research/ecosystem/EI-0001/README.md).
- [Compare mixed and spatial transport](applications/organization/compartment/README.md) after a source stops. Two additional preparations have the same total at every observation and transfer material in opposite directions. [Inspect the reference](research/experiments/R-COMPARTMENT/protocol.md). [Choose a pooled, resolved or carry-over reading](research/results/engine-transport.md) at a single time through the main CLI.
- [Test a prediction using only the total](research/results/engine-transfer.md). Four analytical cases expose a missing input. The numerical comparison stops at the network reader’s lower magnitude limit.
- [Run the scale bridge](sdk/scale_bridge/README.md) to compare a chemical forecast with the temperature of two insulated bodies. The same sum can represent many different preparations.
- [Compare two transport clocks](research/evidence/G05.02/clocks.html) and inspect how exchange frequency changes accuracy and work. [Replay the controls](tests/coupling/README.md).
- [Explore orbit accuracy](research/benchmarks/gravity/orbits.html) · [See the gravity benchmark](research/benchmarks/gravity/README.md)

</details>

<details>
<summary>Chemistry, matter and energy storage</summary>

- [Explore equilibrium](research/evidence/G06.01/equilibrium.html) in two synthetic reactions. Compare forward and reverse rates, heat into the solution and the bath, and the changes in composition. [Model and commands](knowledge/models/chemistry/README.md) · [Independent review](research/reviews/G06.01.md)
- [Replay an external solver result](adapters/external/README.md) for a sealed column. The [comparison table](tests/external/README.md) shows how a nearly exact global inventory hid local errors.
- [Inspect a diffusion column](research/benchmarks/diffusion/column.html) by opening the file locally. Choose a cell to compare its two face transfers with its reaction. [Accuracy and cost](research/benchmarks/diffusion/README.md) · [Rust commands](knowledge/models/transport/README.md)
- [When does zero current mean equilibrium?](tests/ion_transport/) Compare a single carrier with two mobile ions in the [offline ion experiment](research/evidence/G06.03/ions.html).
- [Where does diffusion work?](research/experiments/R-MD/) The [offline replay](research/evidence/G06.04/dimer.html) compares molecular displacement, the Rust diffusion forecast and a reference with inertia.
- [Watch salt move at zero net current](research/evidence/G06.05/ports.html) and compare the same law with a neutral barrier. [Methods and limitations](research/ecosystem/EI-0002/).
- [Explore the cell comparison](research/evidence/G07.01/cell.html) offline. Compare predicted energy and voltage at equal discharge times. [Model](applications/amperes/reference/README.md) · [Results and controls](research/experiments/R-CELL/README.md)
- [Inspect the held-out policy search](research/evidence/G07.02/design.html) for a fixed cell. Compare two predictors with direct simulations and see which limits exclude a candidate. [Results and replay](research/experiments/R-CELL-SEARCH/README.md)
- [Check model voltage against three measured cells](research/evidence/G07.03/evidence.html) and vary the hypothetical thermal offset that changes the 9 W decision. [Evidence, limits and request](research/results/battery.md)

</details>

<details>
<summary>Quantum systems, generators and clocks</summary>

- [Can you see the phase?](research/evidence/G10.01/phase.html) Explore the two-level [Rust model](knowledge/models/quantum/README.md) and see what one axis can hide.
- [Where did the numbers come from?](research/seed-audit/README.md) Follow the measurements and formula choices behind the atomic and diffusion examples.
- [The missing measurement](research/evidence/G10.03/measure.html) shows why a match on four hydrogen energy levels can hide an error. [Try six isolated input routes](sdk/generator/README.md).
- [Explore the cancellation between two mass corrections](research/evidence/G10.04/mass.html) · [Check all 128 conversions](research/experiments/R-RG/README.md)
- [Can one shared rate explain three clocks?](research/evidence/G10.05/clocks.html) · [Check the assumptions](research/experiments/R-TIME/README.md)
- [Which predictions qualify for adoption?](research/results/generator.md) · [Test a source withdrawal](research/ecosystem/EI-FUNDAMENTAL/README.md)

</details>

<details>
<summary>Model choice, performance and research review</summary>

- [Investigate two failed checks](research/gaps/README.md) with the local Rust gap registry. Reproduce an accuracy limit and a corrected schema defect, inspect the evidence and see why both research records still await decisions.
- [Plan an exchange run](tests/budgets/README.md) with explicit limits on model memory, computation, elapsed time and trace size. [See the measured costs](research/benchmarks/README.md) including verification and failed attempts.
- [Compare five model classes in one experimental runner](research/evidence/G03.06/pilot.html). Inspect errors against two references and the [limits of the H1 pilot](research/results/H1.md).
- [Check a research handoff offline](research/handoffs/README.md). The two examples show why measuring an extra quantity changes the question. [Read the evidence and permission boundaries](docs/EXCHANGE.md).
- [When is a simpler model enough?](research/experiments/R-H2-H3/) Explore the [offline model selector](research/evidence/G05.03/choice.html) and the cost of choosing again on every call.
- [Preview which experiments need replay](crates/harmony-research/impact/) after a source changes or a calibration is withdrawn.
- [CPU performance at identical output](docs/PERFORMANCE.md) · [Reproduce the trials](research/benchmarks/cpu/README.md)

</details>

[Follow the iteration tree](docs/ITERATIONS.md) for the routes from the first transfer test to shared physical chemistry, the application and the independent research branches. The live queue comes from the [reviewed state](research/task-state.json).

<a name="one-framework-three-connected-products"></a>

## How the project fits together

Four goals connect the studies. **Compression** asks whether we can remove independent inputs without losing predictive accuracy. **Generation** turns the remaining inputs into predictions. **Reconstruction** asks which explanations fit the observations. **Objectivity** tests what survives a specified change of description.

The **knowledge library** records quantities, laws and decoders with their sources and limits. The **SDK** lets a model declare the inputs it needs. The **Rust runtime** calculates a result. The **application** displays saved runs and their evidence. The **research feedback process** turns a discrepancy into a question that can be tested and replayed.

[Project vision](docs/VISION.md) · [Research strategy](docs/RESEARCH_STRATEGY.md) · [Application design](docs/APPLICATION.md) · [Current sources](docs/RESEARCH_SOURCES.md) · [Wider research map](docs/ECOSYSTEM_MAP.md)

<details>
<summary>Research directions and tests of generality</summary>

### Independent tests of generality

- **Materials and energy.** Independently reproduce a reference battery, then search within device-level volume, energy, cost, safety, supply and lifecycle constraints (AMPERES).
- **Organization and life.** Study nonliving physical and chemical systems through [shared transport](research/ecosystem/EI-0002/). Treat the FORMULA-OF-LIFE threshold as an open hypothesis. Compare future cell models with independent observations.
- **Matter and cosmology.** Test nuclear populations, thermal/fluid/gravity models and observations (BABE, NICEIL, DFID and related programmes).
- **Fundamental models.** Compare candidate generators against reference physics with full decoder, data and independent-input accounting. A single generator is not required.

Similar equations may describe different physical mechanisms. Each capability must state what is preserved, approximated, unknown or unsupported. The overall universe has no meaningful fixed completion percentage.

</details>

## Start here — maintainers and agents

**[Engine roadmap and multi-agent assignments](ROADMAP.md)** · [Dispatch one task](ROADMAP.md#dispatch-one-task) · [Proposed engine path](ROADMAP.md#proposed-engine-path)

[Inspect the active engine steps](research/coordination/ACTIVE.md) and [handoff trial](research/coordination/README.md). Run `python -B tools/engine_plan.py --next` to distinguish adopted tasks from proposals with accepted prerequisites. Check live scope through `python -B tools/preflight.py --summary`.

Use `python tools/preflight.py --summary` to see which dependency-ready tasks have matching local scope. Follow the [handoff](docs/AGENT_HANDOFF.md#choosing-context) for CodeGraph, RTK and MCL. Check the [ledger](research/LEDGER.md), task packet, evidence and individual output paths before assignment. Partner work needs separate authorization. GERG is permanently reference-only.

<details>
<summary>Operating documents and task selection</summary>

| Entry point | Authority and purpose |
|---|---|
| [Vision](docs/VISION.md) | Project charter, intent and boundaries |
| [Development path](docs/DEVELOPMENT_PATH.md) | How to select a capability and read the task graph |
| [Agent rules](AGENTS.md) / [Claude guide](CLAUDE.md) | Operating rules, task selection and authority |
| [Status](STATUS.md) / [Agent handoff](docs/AGENT_HANDOFF.md) | Current verified state and next bounded task |
| [Master graph plan](docs/MASTER_GRAPH_PLAN.md) | Original comprehensive roadmap and task packets |
| [Canonical task DAG](research/graph-plan.json) / [Mermaid](research/graph.mmd) / [Task state](research/task-state.json) | Task dependencies and reviewed dispositions |
| [Research strategy](docs/RESEARCH_STRATEGY.md) / [Hypotheses](HYPOTHESIS.md) | Scientific tests and existing H1–H4 |
| [Knowledge contract](docs/KNOWLEDGE_CONTRACT.md) / [Application](docs/APPLICATION.md) | Local candidate profile and product requirements |
| [Ecosystem map](docs/ECOSYSTEM_MAP.md) / [Original references](REFERENCES.md) | Historical sources and candidates. The [current source guide](docs/RESEARCH_SOURCES.md) records later integrations. |
| [Ecosystem protocol](docs/ECOSYSTEM_PROTOCOL.md) / [Research interface](docs/RESEARCH_INTERFACE.md) | Gap routing, review, permission and replay |
| [Direction decision](research/decisions/DIR-0001.md) / [Migration map](docs/MIGRATION.md) | Roadmap adoption and previous milestones |

Use the graph for task IDs, dependencies and acceptance criteria. The original specifications remain authoritative for their technical scope. Record and review any conflict. Use English for code, documentation and research records.

Check the graph from the repository root with Python 3 and the standard library.

```sh
python tools/graph_plan.py --validate
python -m unittest discover -s tools -p 'test_graph_plan.py' -v
python tools/graph_plan.py --state research/task-state.json --ready
python tools/graph_plan.py --state research/task-state.json --events research/task-events.jsonl --validate
python tools/graph_plan.py --state research/task-state.json --summary
```

</details>

<a name="technical-specifications-and-original-engineering-controls"></a>

<details>
<summary>Technical specifications and original engineering controls</summary>

| Document | Responsibility |
|---|---|
| [Design](docs/DESIGN.md) · [Architecture](docs/ARCHITECTURE.md) · [Scope](docs/SCOPE.md) | Engineering choices, ownership and regimes |
| [Mathematical foundation](docs/MATHEMATICAL_FOUNDATION.md) · [Interactions](docs/INTERACTIONS.md) | Evolution, conservation, projection and error |
| [Model contract](docs/MODEL_CONTRACT.md) · [CLI](docs/CLI.md) | Executable boundary, schemas and result files |
| [Validation](docs/VALIDATION.md) · [Audit](docs/AUDIT.md) | Controls, regressions and readiness |
| [Gap workflow](docs/GAPS.md) · [Worked gap](docs/GAP_EXAMPLE.md) | Minimal counterexample and research request |
| [Project cases](docs/PROJECTS.md) · [AMPERES](docs/AMPERES.md) | Synthetic application examples and intended consumers |
| [Experiments](docs/EXPERIMENTS.md) · [Protocol](docs/PROTOCOL.md) · [Original roadmap](docs/ROADMAP.md) | Existing study procedures and preserved milestones |

</details>

HARMONY owns execution and reproducibility. Each contributing programme owns its scientific claims, sources, research decisions and release authority. Knowledge exchange is explicit, versioned and reviewable. The reference profile remains usable when speculative research fails.

## Related research intake (2026-12-15)

[Middle Ground / Pressure](research/experiments/R-MIDDLE-GROUND/README.md) — external exploratory calculations, static scalar representation and limitations; no accepted theory or capability.

[Physical property inheritance and emergence](research/experiments/R-PROPERTY-INHERITANCE/README.md) includes the external study, reproducible code and limits of the scalar descriptions.

## Related research proposal

[Material time — the R-TIME injection study](docs/material-time.md) describes the proposed comparison and its limits.
