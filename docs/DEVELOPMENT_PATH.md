# Development path — capabilities before breadth

The canonical [84-node graph](../research/graph-plan.json) defines exact prerequisites, owners, outputs and stop rules. This document explains why and how to traverse it. It adds no new mandatory graph edges, task completions or hidden release criteria. The [master plan](MASTER_GRAPH_PLAN.md) is the original detailed snapshot. At the direction clarification, all tasks remain unaccepted and G00.01 is the only dependency-ready task. A ready task still needs local preflight and, where applicable, external authorization.

## A. Start from the present, not the target architecture

| Slice | Existing task IDs | Demonstration and decision |
|---|---|---|
| Reconcile and protect | G00.01, then G00.02/G00.03/G01.01 | Inspect the actual checkout, licence and tests. Preserve numerical audit cases, native release rules and old specifications. Do not mark the baseline reviewed yourself. |
| Minimal usable runtime | G01.02–G01.04 | Strict JSON inputs and status/error outputs; independent sampling, atomic run artifacts, CLI outside the checkout; one closed pair with two interpretations is one mathematical family only. |
| Executable knowledge vertical slice | G02.01–G02.07 | Source registry, typed manifests, decoder SDK, reference decoders, dependency resolution, SEED-G and MATTER interchange. Build the first working chain, not every future knowledge package. |
| Composable interactions | G03.01–G03.06 | Continuous network, open boundary flux, discrete event and integer state, mechanical oscillator and algebraic electrical control; solver and budget evidence. Freeze H1 test vocabulary before evaluation. |
| Research feedback | G04.01–G04.05 | Local gap records and minimal cases, observation/error decomposition, actual equal/unequal-rate replay, independent disposition and impact analysis. Local completion is possible without partner write permission. |
| Multiscale physics | G05.01–G05.04 | Conservative restriction/prolongation, time synchronization, error-aware selection and independent solver interfaces; measure information loss and full cost. |
| Shared physicochemistry | G06.01–G06.05 | Thermodynamic and transport kernels, reaction-diffusion, ion transport and molecular closure. Demonstrate transfer to two distinct cases with unchanged shared semantics or record a failure. |
| Usable reference release | G12.01, G13.01/G13.02 | Read-only cockpit on immutable records, replay/migration safety, independent release review. Optional fundamental, cell, battery design and partner branches never block this release. |

The table is a conceptual traversal, not a sequential barrier. Follow the exact DAG to run independent ready tasks concurrently with a single writer per repo. For example G04.01 can start when its own prerequisites are met; do not wait for all G03 tasks. G02.04 can be developed while other graph-ready work continues. Do not prematurely open a large speculative branch.

## B. First decoder-to-simulation-to-research slice

The first target is a well-defined scientific computation, not a new physics language:

```mermaid
flowchart LR
  A[Source law and regime] --> B[Typed parameters and inputs]
  B --> C[Reference decoder]
  C --> D[Versioned manifest and dependency graph]
  D --> E[State evolution and observation]
  E --> F[Independent reference and negative control]
  F -->|supported| G[Scoped library artifact]
  F -->|blocked| H[Minimal gap packet]
  H --> I[Authorized study or local bound]
  I --> J[Independent replay]
  J --> G
```

Use the known exchange law for the first runtime; add independent scalar decoders (e.g. the nonrelativistic hydrogen energy level, with explicit reduced mass, fine structure constant, units and model discrepancy) per G02.04. A static decoder produces a derived value, not a time-evolution solver. The SEED-G bridge maps typed premises and model dependencies, not all equations to runnable code automatically.

The first ecosystem demonstrator (G04.04) is the hidden two-compartment preparation in [GAP_EXAMPLE](GAP_EXAMPLE.md). Different local rates 1 and 3 s^-1, same total stock, produce different amounts of A after 1 s. The worst-case common point prediction incurs at least half the separation (about 0.159046 mol). Equal rates give an exact positive control. Reproduce the counterexample and classify it as representation/identifiability, not new physics. Propose FRACTALS and PRISM requests if appropriate; verify or retain pending if external participation is not authorized. Keep the original metric and inputs fixed through replay. This small loop is the prototype for later inter-repository science.

## C. Independent application/research branches

| Branch | Graph | First defensible milestone | Do not claim |
|---|---|---|---|
| AMPERES | G07.01–G07.03 | Reference cell and bounded inverse design with explicit device-level constraints and measured-data limitations | Optimal universal battery, manufacturable or safe candidate without tests |
| Matter organization | G08.01–G08.06 | Nonliving compartments, matched nulls, prospective organization threshold audit, independent cell-scale interoperability | Life created, universal spark, complete cell atomistic simulation |
| BABE/nuclear/astro | G09.01–G09.06 | Isotope registry and weighted population controls, then thermal/fluid/gravity and an observer | Exact primordial history, remote present observation, validated cosmology from synthetic cases |
| Quantum and candidate generators | G10.01–G10.06 | Scoped reference models, SEED decoder audit, matched alternative-generator comparisons | All constants derived from one parameter, speculative profile as default |
| Performance | G11.01–G11.03 | CPU profiling and deterministic replay; compare optional C++/CUDA/NOVA-X at matched error and full cost | Speedup from kernel-only timings, GPU necessity |
| Orchestration | G12.02–G12.04 | LINKZ compatibility, bounded agent launcher, H4 matched research comparison | Autonomous scientific truth or permission to write all repos |
| Consolidation | G13.03 | Evidence-based duplication review and next graph revision | Automatic repo rename, archival, deletion or compulsory unification |
| Partner research | G14.01–G14.18 | Authorized native research/export, separate replay and disposition per request | Live dependencies or mandatory upstream work from a roadmap entry |

External models, measured data and existing libraries can be introduced early when needed by an eligible task, with scope, licence and independent controls. An external solver wrapper demonstrates interoperability, not that HARMONY implements that solver's physics itself. Do not create a repository or a new numerical backend just to match the conceptual component tree.

## D. How the plan changes

New gaps can generate task proposals at any layer. The coordinator links each proposal to the frozen capability and smallest reproduction, records owner, scope, cost, alternative, dependencies, expected artifact, acceptance and stop rule. Check duplication in the lab index and native records. Rank hard blockers first, then cheap discriminating tests and reusable validated artifacts; expensive speculation must have a separate budget. Compare priorities qualitatively unless calibrated costs and uncertainties justify a quantitative metric.

A graph extension is a reviewed decision, not an automatic mutation from an application failure. Preserve existing IDs and dispositions, add new identifiers, review DAG acyclicity and optional/core dependency policy, regenerate Mermaid/Markdown views and migrate state. A feedback cycle creates a new iteration/version, never a cycle in the task prerequisite DAG. If no path is supported, leave the question open and choose another eligible branch.

## E. Stop and hand off

Read [AGENT_HANDOFF](AGENT_HANDOFF.md) for executable commands. Before reporting any accepted milestone, retain exact revisions, tested artifacts, independent review, failures and limitations. Track core, extension and partner scopes separately. An accepted negative disposition can resolve a task without adding a supported capability. Never mark accepted because the documentation is detailed.
