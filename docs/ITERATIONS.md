# HARMONY iteration tree

**Start with G03.01.** The current exchange and heat examples use the same closed-pair equation. Can two independently registered components share one transfer without losing or counting material twice? That is the smallest useful test before moving to reaction networks, multiple scales and transport.

[Core sequence](#order) · [Routes to a result](#routes) · [All levels](#levels) · [Task cards](#cards) · [Prior reviews](#accepted) · [Recompute](#recompute)

This is the planning snapshot at HARMONY `5311dea4728fffb299557c1667ed35a24b2fc198`, 12 December 2026. The [canonical graph](../research/graph-plan.json) at `0.2-proposed` has 84 tasks and 166 direct dependencies. The [reviewed state](../research/task-state.json) and [event history](../research/task-events.jsonl) take precedence as work continues. The 13 accepted tasks cover engineering only. [H1–H4](../HYPOTHESIS.md) remain open.

| Scope | Accepted | Remaining | What the work establishes |
|---|---:|---:|---|
| Core | 13 of 38 | 25 | Composition, diagnostics, scale changes, physical chemistry, the results view and release review |
| Extensions | 0 of 28 | 28 | Independent tests of applications, hypotheses and computing methods |
| Conditional partner work | 0 of 18 | 18 | Ten owner-authorized tasks elsewhere and eight local reviews of responses |

## How the research questions connect

The sketch shows the main branches. Multiple paths share prerequisites. Each task card below lists **all direct requirements**, including those already reviewed.

```text
Working pair, two interpretations, versioned offline registry
├── G03.01  Can two components exchange a quantity just once?
│   ├── G03.02  Continuous flow through three compartments
│   └── G03.03  Discrete events and ordering
│       Both → G03.04 oscillator and circuit + G03.05 execution budgets
├── G02.06  Which inputs and premises survive a SEED-G round trip?
├── G02.07  Does a value keep its physical meaning through MATTER?
│   G03.04 + G03.05 + G02.06 + G02.07 → G03.06 test H1
└── G04.01  How should a failure be diagnosed?
    ├── G04.02  Reproducible, local research requests
    └── G04.03  Hidden state, permitted observations and errors

G03.06 + G04.02 + G04.03 → G04.04  Is the initial total enough?
├── G04.05  Identify affected results when a source changes
├── G12.01  Inspect results, evidence, cost and gaps offline
└── G05.01 → G05.02  Connect scales and different time steps
    ├── G05.03  Pick the least expensive adequate description
    ├── G05.04  Compare against an independent solver
    └── G06.01  Reaction kinetics and thermodynamics
        G06.01 + G05.04 → G06.02  Reaction and diffusion
        ├── G06.03  Ion transport, charge and energy
        └── G06.04  Connect particle motion to bulk transport

G06.03 + G06.04 + G05.03 → G06.05  One transport law in two settings
├── G08.01 → G08.02  Material history and measures of organization
│   ├── G08.03 → G08.06  Test emergence and the proposed “spark”
│   └── G08.04 → G08.05  Can a published observation be reproduced?
├── G07.01 → G07.02 → G07.03  Reference cell, designs, missing measurements
└── G13.02  Review the release with G12.01 and G13.01

Branches with their own entry conditions
├── G09  Matter and gravity → cloud → observer
├── G10  Quantum reference and generator audit → competing predictions
├── G11  CPU profile → optional GPU or NOVA-X evaluation
├── G12.02 → G12.03 → G12.04  LINKZ and a controlled workflow study
├── G13.03  Portfolio review after G13.02 and G12.04
└── G14  Authorized partner responses and separate HARMONY replays
```

**Scientific priority.** After G06.05, prioritize G08.01 and G08.02. Ask whether passive retention alone explains persistence in a nonliving compartment. Compare the same observation under different descriptions of spatial detail. This connects transport physics to questions about organization relevant to biochemistry. A pattern in a toy model cannot establish the origin of life.

**What can wait.** G03.06 needs the local SEED-G and MATTER interchange checks. G06.05, G08 and the first release review can proceed without upstream changes, LINKZ, NOVA-X, CUDA or a speculative generator. GERG remains a historical reference only.

<a id="order"></a>
## Recommended order for the 25 remaining core tasks

This is one possible order for a single writer. Early feedback from running models comes first. Each task has its own review and may take several attempts. Graph readiness at this snapshot permits local preparation for [G03.01](#g0301), [G04.01](#g0401), [G02.06](#g0206) and [G02.07](#g0207). Accepting G03.01 alone would also make G03.02 and G03.03 eligible for preparation.

| Order | ID | Core task | Level |
| --- | --- | --- | --- |
| 1 | [G03.01](#g0301) | First model composition contract | 1 |
| 2 | [G03.02](#g0302) | Conservative continuous network | 2 |
| 3 | [G04.01](#g0401) | Gap registry and typed diagnosis | 1 |
| 4 | [G04.03](#g0403) | Observation and error decomposition | 3 |
| 5 | [G03.03](#g0303) | Event scheduler and integer state | 2 |
| 6 | [G03.04](#g0304) | Oscillation and electrical algebraic model | 3 |
| 7 | [G03.05](#g0305) | Resource budget and execution plan | 3 |
| 8 | [G02.06](#g0206) | SEED-G graph interchange | 1 |
| 9 | [G02.07](#g0207) | MATTER context and provenance interchange | 1 |
| 10 | [G03.06](#g0306) | H1 independent family pilot | 4 |
| 11 | [G04.02](#g0402) | Manual cross-repository task packets | 2 |
| 12 | [G04.04](#g0404) | First real ecosystem iteration: equal/unequal rates | 5 |
| 13 | [G04.05](#g0405) | Impact and invalidation engine | 6 |
| 14 | [G12.01](#g1201) | Research cockpit read-only view | 6 |
| 15 | [G05.01](#g0501) | Multiscale bridge SDK | 6 |
| 16 | [G05.02](#g0502) | Coupled clocks and conservative interfaces | 7 |
| 17 | [G06.01](#g0601) | Reference physical chemistry kernel set | 8 |
| 18 | [G05.04](#g0504) | Independent external solver adapters | 8 |
| 19 | [G06.02](#g0602) | Diffusion and reaction-diffusion | 9 |
| 20 | [G06.03](#g0603) | Electrochemical transport and thermodynamic coupling | 10 |
| 21 | [G06.04](#g0604) | Molecular adapter and scale closure pilot | 10 |
| 22 | [G05.03](#g0503) | Adaptive model selection | 8 |
| 23 | [G06.05](#g0605) | Shared transport package cross-domain gate | 11 |
| 24 | [G13.01](#g1301) | Release engineering and migration safety | 9 |
| 25 | [G13.02](#g1302) | First reference capability release review | 12 |

### A decision after task 12 in this sequence

In the [known G04.04 counterexample](GAP_EXAMPLE.md), two isolated compartments start with a total of 1 mol of A. Their decay rates are 1 and 3 s⁻¹. After one second the two extreme initial splits give about 0.367879 and 0.049787 mol. A single prediction based only on the total must miss at least one case by **at least 0.159046 mol**, well beyond the 0.01 mol tolerance.

With equal rates the total suffices. With unequal rates, report an interval or obtain information about the split. A smaller time step cannot restore that information. Reuse this analytical counterexample to challenge the scale bridge in G05.01 and the model selector in G05.03. Execution and review of this case in the new runtime remain planned.

<a id="routes"></a>
## Routes to a result

Count each still outstanding prerequisite once and include the goal. The rows overlap, so their counts cannot be added. These are structural counts with no estimates of duration or likelihood of success.

| Goal | Tasks including goal | Earliest level |
| --- | --- | --- |
| [G03.02](#g0302) Conservative continuous network | 2 | 2 |
| [G03.06](#g0306) H1 independent family pilot | 8 | 4 |
| [G04.04](#g0404) First real ecosystem iteration: equal/unequal rates | 12 | 5 |
| [G12.01](#g1201) Research cockpit read-only view | 13 | 6 |
| [G06.01](#g0601) Reference physical chemistry kernel set | 15 | 8 |
| [G06.02](#g0602) Diffusion and reaction-diffusion | 17 | 9 |
| [G06.05](#g0605) Shared transport package cross-domain gate | 21 | 11 |
| [G08.01](#g0801) Nonliving compartment and history model | 22 | 12 |
| [G08.03](#g0803) Emergent organization study (abstract, bounded) | 24 | 14 |
| [G08.05](#g0805) Bounded whole-cell reference interoperability | 26 | 15 |
| [G08.06](#g0806) Life-organization feedback and spark audit | 26 | 15 |
| [G07.03](#g0703) Battery evidence and feedback loop | 25 | 14 |
| [G13.02](#g1302) First reference capability release review | 24 | 12 |

G13.02 needs 24 of the 25 remaining core tasks including the review itself. G04.05 is also core, with a separate purpose. I would schedule it early because G07.03, G08.05 and G08.06 all need a way to trace affected results. The offline cockpit G12.01 can follow G04.04 before the scale work begins.

<a id="levels"></a>
## All 71 remaining tasks by dependency level

Accepted tasks are at level zero. Each later level is one plus the highest level of a direct prerequisite. Tasks on a line are independent in the graph. Start a task when its own conditions are met without waiting for unrelated work on earlier lines. Authorization and evidence checks still apply.

| Level | Core | Extensions | Partner approval required | Local partner replay |
| --- | --- | --- | --- | --- |
| 1 | [G02.06](#g0206), [G02.07](#g0207), [G03.01](#g0301), [G04.01](#g0401) | — | — | — |
| 2 | [G03.02](#g0302), [G03.03](#g0303), [G04.02](#g0402) | [G10.02](#g1002) | [G14.01](#g1401), [G14.15](#g1415) | — |
| 3 | [G03.04](#g0304), [G03.05](#g0305), [G04.03](#g0403) | — | — | [G14.02](#g1402), [G14.16](#g1416) |
| 4 | [G03.06](#g0306) | [G09.01](#g0901), [G09.03](#g0903), [G10.01](#g1001), [G10.03](#g1003) | — | — |
| 5 | [G04.04](#g0404) | [G09.02](#g0902), [G10.04](#g1004), [G10.05](#g1005), [G11.01](#g1101) | — | — |
| 6 | [G04.05](#g0405), [G05.01](#g0501), [G12.01](#g1201) | — | [G14.03](#g1403), [G14.04](#g1404), [G14.06](#g1406), [G14.17](#g1417) | — |
| 7 | [G05.02](#g0502) | [G10.06](#g1006), [G12.02](#g1202) | — | [G14.05](#g1405), [G14.07](#g1407), [G14.18](#g1418) |
| 8 | [G05.03](#g0503), [G05.04](#g0504), [G06.01](#g0601) | [G12.03](#g1203) | [G14.13](#g1413) | — |
| 9 | [G06.02](#g0602), [G13.01](#g1301) | [G09.04](#g0904), [G11.03](#g1103), [G12.04](#g1204) | — | [G14.14](#g1414) |
| 10 | [G06.03](#g0603), [G06.04](#g0604) | [G09.05](#g0905), [G11.02](#g1102) | — | — |
| 11 | [G06.05](#g0605) | [G09.06](#g0906) | — | — |
| 12 | [G13.02](#g1302) | [G07.01](#g0701), [G08.01](#g0801) | [G14.08](#g1408), [G14.09](#g1409) | — |
| 13 | — | [G07.02](#g0702), [G08.02](#g0802), [G13.03](#g1303) | — | [G14.10](#g1410) |
| 14 | — | [G07.03](#g0703), [G08.03](#g0803), [G08.04](#g0804) | — | — |
| 15 | — | [G08.05](#g0805), [G08.06](#g0806) | — | — |
| 16 | — | — | [G14.11](#g1411) | — |
| 17 | — | — | — | [G14.12](#g1412) |

<a id="cards"></a>
## Task cards

The cards summarize the [graph entries](../research/graph-plan.json). Each task needs every linked prerequisite. Outputs are planned destinations and may not exist yet. HARMONY owns local work. No outside owner has granted write access through this plan.

- [G02 · Knowledge contract, reference decoders and graph interchange](#g02)
- [G03 · Composition, runtime and independent model families](#g03)
- [G04 · Gap diagnosis, research feedback and replay](#g04)
- [G05 · Multiscale bridges, closures and adaptive selection](#g05)
- [G06 · Shared physical chemistry and cross-domain reuse](#g06)
- [G07 · AMPERES · forward and inverse energy-storage models](#g07)
- [G08 · Organization, emergence and bounded cell-scale references](#g08)
- [G09 · BABE, nuclear physics and astrophysical workloads](#g09)
- [G10 · Reference quantum models and alternative SEED providers](#g10)
- [G11 · Profiling, representation optimization and optional acceleration](#g11)
- [G12 · Research cockpit, LINKZ interoperability and workflow study](#g12)
- [G13 · Release and portfolio review](#g13)
- [G14 · Conditional authorized cross-repository task packets](#g14)

<a id="g02"></a>
## G02 · Knowledge contract, reference decoders and graph interchange

<a id="g0206"></a>
### G02.06 · SEED-G graph interchange

Core · sequence 8 · Level 1 · Requires [G02.04](#g0204), [G02.05](#g0205)

Build adapter to the existing typed graph schema. Map law, quantity, condition, observation and relation types without claiming all are executable. Preserve joint premises and context. Audit declared versus actual decoder inputs.

**Review** — Round-trip selected diffusion/oscillator fixture with semantic mapping and loss report. Analogy/correlation/hypothesis cannot execute as a derivation. Incompatible context and unresolved premises rejected.

**Outputs** — `adapters/seed_g/`, `tests/seed_g/`, `research/interop/seed-g.md`

<a id="g0207"></a>
### G02.07 · MATTER context and provenance interchange

Core · sequence 9 · Level 1 · Requires [G02.05](#g0205)

Map selected REL-CTX records to knowledge context and lineage. Retain unknown/absent/inapplicable/contradictory distinctions and shared-source lineage. Keep numerical solver work outside MATTER ledger visible.

**Review** — Round-trip two contexts with same numeric value but different physical meaning. Detect shared lineage and unit mismatch. Compare native and adapter semantics. Report unsupported fields.

**Outputs** — `adapters/matter/`, `tests/matter/`, `research/interop/matter.md`

<a id="g03"></a>
## G03 · Composition, runtime and independent model families

<a id="g0301"></a>
### G03.01 · First model composition contract

Core · sequence 1 · Level 1 · Requires [G02.03](#g0203), [G02.05](#g0205), [G01.04](#g0104)

Implement state/port/interaction/evolution/observation/invariant interfaces. Declare ownership of every flux, state, event, field and reservoir. Assemble a typed intermediate plan from registered built-ins with units and applicability checks.

**Review** — Two independent kernels compose. Single transfer applied once with opposite signs. Mismatch in units, frames, time or ownership fails before running. No automatic law invention.

**Outputs** — `crates/harmony-core/`, `crates/harmony-composer/`, `docs/COMPOSITION.md`

<a id="g0302"></a>
### G03.02 · Conservative continuous network

Core · sequence 2 · Level 2 · Requires [G03.01](#g0301)

Implement signed stoichiometric/transfer matrix, three compartments, external inflow and time-varying input. Begin with reference integration and compare existing ODE library before adopting new solver.

**Review** — Analytical pair limit and independent 3-node trajectory agree under frozen criteria. Integrated boundary flux closes. Manufactured sign error fails. Step refinement demonstrated.

**Outputs** — `knowledge/models/networks/`, `crates/harmony-solvers/`, `tests/network/`

<a id="g0303"></a>
### G03.03 · Event scheduler and integer state

Core · sequence 5 · Level 2 · Requires [G03.01](#g0301)

Implement deterministic event ordering, scheduled forcing, state transition and event log. Capacity-one queue as independent discrete family. Separate simulation time, observer sampling, viewer playback.

**Review** — Both queue orderings produce known different final states. Same event ordering replays. Scheduled rate change agrees with two analytic intervals. No missed cutoff between samples.

**Outputs** — `crates/harmony-runtime/`, `tests/events/`, `knowledge/models/queue/`

<a id="g0304"></a>
### G03.04 · Oscillation and electrical algebraic model

Core · sequence 6 · Level 3 · Requires [G03.02](#g0302), [G03.03](#g0303)

Add harmonic oscillator with phase/energy checks and two-resistor circuit with current, voltage and power balance. Distinguish ODE and algebraic constraint, solve initialization and validate state.

**Review** — Analytical independent oscillator and circuit baselines. Energy drift and phase errors quantified under refinement. Sign error caught. No hidden external simulator claimed as native.

**Outputs** — `knowledge/models/mechanics/`, `knowledge/models/electrical/`, `tests/families/`

<a id="g0305"></a>
### G03.05 · Resource budget and execution plan

Core · sequence 7 · Level 3 · Requires [G03.02](#g0302), [G03.03](#g0303)

Preflight state sizes, interactions, memory and output. Enforce explicit step/evaluation/time/byte limits. Stream artifacts. Capture actual costs and last valid state. Stop safe on exceeded budget.

**Review** — Limits tested before and mid-run. Partial output never verified as complete. Cost accounting covers adapters, conversion, selection and failed attempts. Same observable benchmark defined.

**Outputs** — `crates/harmony-runtime/budget/`, `tests/budgets/`, `research/benchmarks/`

<a id="g0306"></a>
### G03.06 · H1 independent family pilot

Core · sequence 10 · Level 4 · Requires [G03.04](#g0304), [G03.05](#g0305), [G02.06](#g0206), [G02.07](#g0207)

Freeze core vocabulary and model-family corpus before evaluation. Use exchange/transport, oscillator, circuit and queue. Compare against independent implementations and simpler per-family scripts. Log adapter work.

**Review** — Report all assigned cases including unsupported. H1 only supported within frozen scope if declared families pass without hidden bespoke simulator. Tie/fail accepted as disposition.

**Outputs** — `research/experiments/R-H1/`, `research/results/H1.md`

<a id="g04"></a>
## G04 · Gap diagnosis, research feedback and replay

<a id="g0401"></a>
### G04.01 · Gap registry and typed diagnosis

Core · sequence 3 · Level 1 · Requires [G01.03](#g0103), [G00.04](#g0004), [G02.01](#g0201)

Extend existing research interface, preserving qualified IDs and lifecycle. Implement open, triage, propose, verify, review and reopen as append-only events. Distinguish local defect, missing implementation, inputs, data, law, scale, inference and budget.

**Review** — Existing GAP-0001 fixture passes. Malformed transition, fake evidence, private path export and unauthorized route fail. Candidate cannot independently approve own closure.

**Outputs** — `crates/harmony-research/`, `schemas/gap/`, `research/gaps/`

<a id="g0402"></a>
### G04.02 · Manual cross-repository task packets

Core · sequence 11 · Level 2 · Requires [G04.01](#g0401), [G00.03](#g0003)

Create local export/import manifest referencing exact source commit, question, minimal reproducible case, acceptance metric, permissions and requested artifact. Route by capabilities not names. Prefer read-only investigation. Use local fixtures if no authorization.

**Review** — A handoff to an eligible repo can be reviewed offline. Unmatched and denied cases stay local. Duplicate question linked. Exported packet sends nothing automatically. Recipient cannot silently change origin criterion.

**Outputs** — `research/handoffs/`, `docs/EXCHANGE.md`, `tools/packet.py`

<a id="g0403"></a>
### G04.03 · Observation and error decomposition

Core · sequence 4 · Level 3 · Requires [G03.02](#g0302), [G02.05](#g0205), [G04.01](#g0401)

Implement observation operator and separate hidden truth from allowed observations. Numerical, parameter, model-form, boundary and measurement uncertainty categories. Include correlated inputs and identifiability diagnostics.

**Review** — Two hidden states with same measurement distinguished only when a permitted observable changes. Aggregation-order control. Uncertainty labels not blindly summed. No hidden truth leakage.

**Outputs** — `crates/harmony-observe/`, `tests/observability/`, `research/uncertainty.md`

<a id="g0404"></a>
### G04.04 · First real ecosystem iteration · equal/unequal rates

Core · sequence 12 · Level 5 · Requires [G04.02](#g0402), [G04.03](#g0403), [G03.06](#g0306)

Replay existing two-cell counterexample — same pooled 1 mol, rates 1 and 3 s^-1, output A(1 s). Route representation and identifiability gaps. Use existing pinned docs/code first. External changes only if separately approved. Close via interval or measured split, not invention.

**Review** — Exact endpoints e^-1 and e^-3, worst-case point error >= half difference. Equal-rate positive control. Rerun original immutable case and report reviewer disposition, external handoff status and affected models.

**Outputs** — `research/ecosystem/EI-0001/`, `knowledge/scale/reduction-pair/`, `research/replay-index.json`

<a id="g0405"></a>
### G04.05 · Impact and invalidation engine

Core · sequence 13 · Level 6 · Requires [G04.04](#g0404), [G02.05](#g0205)

Maintain consumers of each artifact version. Detect retractions, changed context or calibration. Invalidate only affected claims/runs and create new replay tasks. Keep old evidence and independent support.

**Review** — Mock withdrawal opens dependent tasks, leaves unrelated controls unchanged, rejects unreviewed pin update. Provenance traces to exact source and reason.

**Outputs** — `crates/harmony-research/impact/`, `tests/invalidation/`, `registry/consumers.json`

<a id="g05"></a>
## G05 · Multiscale bridges, closures and adaptive selection

<a id="g0501"></a>
### G05.01 · Multiscale bridge SDK

Core · sequence 15 · Level 6 · Requires [G03.06](#g0306), [G04.04](#g0404)

Implement restriction, conditional prolongation, closure and error contracts. Separate spatial, temporal, energy, observation and model granularity. Represent reconstruction as ensemble, not recovered truth.

**Review** — Restriction preserves additive stocks and scoped invariants. Round trip preserves only declared outputs. Unequal-rate counterexample fails inappropriate closure. Unsupported reconstruction explicit.

**Outputs** — `sdk/scale_bridge/`, `knowledge/scale/`, `tests/scale/`

<a id="g0502"></a>
### G05.02 · Coupled clocks and conservative interfaces

Core · sequence 16 · Level 7 · Requires [G05.01](#g0501), [G03.05](#g0305)

Implement local timesteps, exchange intervals, accumulated flux, boundary ownership and event synchronization. Distinguish explicit/implicit coupling and avoid double counting. Require interface convergence.

**Review** — Two-domain transport agrees under step and coupling refinement. Intentionally mismatched flux fails. Exact rollback/replay or declared stochastic equivalence. Report instability and stiffness.

**Outputs** — `crates/harmony-coupling/`, `tests/coupling/`

<a id="g0503"></a>
### G05.03 · Adaptive model selection

Core · sequence 22 · Level 8 · Requires [G05.02](#g0502), [G04.03](#g0403)

Choose least-cost tested valid representation for fixed observable/tolerance/budget. Reject if required state unknown. Compare fixed strongest eligible baseline and exhaustive small search. Log full selection and verification cost.

**Review** — H2/H3 protocols frozen. Equal-rate reduction succeeds, unequal fails or bounds. No-feasible-model distinguished from proof of impossibility. Report ties and selection overhead.

**Outputs** — `crates/harmony-composer/selection/`, `research/experiments/R-H2-H3/`

<a id="g0504"></a>
### G05.04 · Independent external solver adapters

Core · sequence 18 · Level 8 · Requires [G03.05](#g0305), [G05.02](#g0502)

Define local process/file interface, explicit version pin, license, units, safe allowlist, timeouts and artifact hashing. Evaluate suitable existing ODE, PDE or MD reference on a small case before new native solver. No automatic download of executables.

**Review** — Independent reference comparison passes or inconclusive with cause. Adapter replay and timeout tested. Unsupported capability not marketed as native execution.

**Outputs** — `adapters/external/`, `docs/EXTERNAL_SOLVERS.md`, `tests/external/`

<a id="g06"></a>
## G06 · Shared physical chemistry and cross-domain reuse

<a id="g0601"></a>
### G06.01 · Reference physical chemistry kernel set

Core · sequence 17 · Level 8 · Requires [G05.02](#g0502), [G02.04](#g0204), [G04.03](#g0403)

Implement mass-action kinetics, reaction stoichiometry, conservation, thermodynamic state and simple energy/chemical potential conventions. Scope ideal dilute/isothermal first. Preserve reaction energetics and detailed-balance conditions where applicable.

**Review** — Analytic kinetics, equilibrium and mass/charge balance independently checked. Wrong stoichiometry, thermodynamic incompatibility and out-of-domain concentrations rejected. No claim all reactions emerge.

**Outputs** — `knowledge/models/chemistry/`, `knowledge/thermo/`, `tests/chemistry/`

<a id="g0602"></a>
### G06.02 · Diffusion and reaction-diffusion

Core · sequence 19 · Level 9 · Requires [G06.01](#g0601), [G05.04](#g0504)

Use one-dimensional finite-volume diffusion with explicit boundary flux and reaction coupling. Compare analytical diffusion and independent FiPy or other reviewed reference. Then evaluate 2D only if needed.

**Review** — Manufactured solution and analytic diffusion convergence. Positivity, mass conservation, boundary terms and reaction stiffness tested. Compare fixed/fine/coarse output under matching tolerance.

**Outputs** — `knowledge/models/transport/`, `tests/reaction_diffusion/`, `research/benchmarks/diffusion/`

<a id="g0603"></a>
### G06.03 · Electrochemical transport and thermodynamic coupling

Core · sequence 20 · Level 10 · Requires [G06.02](#g0602)

Implement bounded dilute ion transport and electrochemical potential. Choose electroneutral or Poisson-coupled regime explicitly. Add charge, species and electrical work accounting. Handle temperature and activity assumptions.

**Review** — Reference Nernst equilibrium and manufactured ion-flux problem. Zero net flux at declared equilibrium. Charge and energy checks at ports. Reject incompatible closure and missing boundary data.

**Outputs** — `knowledge/models/electrochemistry/`, `tests/ion_transport/`

<a id="g0604"></a>
### G06.04 · Molecular adapter and scale closure pilot

Core · sequence 21 · Level 10 · Requires [G06.02](#g0602), [G05.04](#g0504)

Select a simple nonreactive MD benchmark with vetted potential. Use existing solver rather than write full MD. Transfer a diffusion or transport coefficient with uncertainty and temperature/composition domain. Quantify equilibration and sampling.

**Review** — Independent energy/temperature/distribution or transport reference. Multiple seeds/time windows and finite-size sensitivity. Held-out continuum prediction compares with and without closure. Report force-field assumptions and cost.

**Outputs** — `adapters/md/`, `knowledge/closures/`, `research/experiments/R-MD/`

<a id="g0605"></a>
### G06.05 · Shared transport package cross-domain gate

Core · sequence 23 · Level 11 · Requires [G06.03](#g0603), [G06.04](#g0604), [G05.03](#g0503)

Freeze one common interaction package, separate geometry and physical parameters for electrolyte slab and nonliving semipermeable compartment. Use same kernel/API and independently defined references, including out-of-domain case.

**Review** — Both cases replay with declared parameter sources and independent comparison. No copy-paste kernel or hidden bespoke execution. Shared semantics and limitations reported. Failed transfer is valuable.

**Outputs** — `research/ecosystem/EI-0002/`, `knowledge/packages/transport/`

<a id="g07"></a>
## G07 · AMPERES · forward and inverse energy-storage models

<a id="g0701"></a>
### G07.01 · AMPERES forward reference cell

Extension · Level 12 · Requires [G06.05](#g0605)

Build or adapt a simple published reference cell model, explicit electrodes, electrolyte, external load, losses and thermal boundary. Choose external reference solver if suitable. No extrapolation of quinone data to device performance.

**Review** — Compare voltage/current/usable energy and temperature where available. Wh computed via integral VI dt. Mass, charge, power and capacity limits checked. Measured data missing yields blocked empirical gate.

**Outputs** — `applications/amperes/reference/`, `research/experiments/R-CELL/`

<a id="g0702"></a>
### G07.02 · Battery inverse design under constraints

Extension · Level 13 · Requires [G07.01](#g0701), [G05.03](#g0503)

Define fixed envelope and objective recoverable Wh/L, Wh/kg, power, cycle life, material cost and safety/manufacturability constraints. Use bounded search with uncertainty and Pareto frontier, no invented material properties.

**Review** — Compare baseline device and search on held-out candidates with equal information. Distinguish feasibility from theoretical energy. Unsupported chemistry excluded. Output rankings are computational candidates not validated devices.

**Outputs** — `applications/amperes/design/`, `research/experiments/R-CELL-SEARCH/`

<a id="g0703"></a>
### G07.03 · Battery evidence and feedback loop

Extension · Level 14 · Requires [G07.02](#g0702), [G04.05](#g0405)

Review high-impact uncertainty or missing measured property. Propose bounded external research request and independent replay. Quarantine unverified candidate.

**Review** — Record at least one typed gap and disposition. If measurement missing, propose discriminating data requirement, not simulated proof. Replay controls on any accepted artifact update.

**Outputs** — `research/ecosystem/EI-AMPERES/`, `research/results/battery.md`

<a id="g08"></a>
## G08 · Organization, emergence and bounded cell-scale references

After G08.02 the organization and published reference branches diverge. Testing the abstract threshold does not require a cell model.

<a id="g0801"></a>
### G08.01 · Nonliving compartment and history model

Extension · Level 12 · Requires [G06.05](#g0605), [G04.03](#g0403)

Reuse existing pulse/wash and depth counterexamples, track transport, material history and boundary exchange in a nonliving compartment. Preserve source and observation schedule. No new biological claim.

**Review** — Reproduce a pinned baseline or explain discrepancy. Compare 2D/3D or pooled vs spatial model on identical observation. Detect passive carry-over. Reference-only and calibration status explicit.

**Outputs** — `applications/organization/compartment/`, `research/experiments/R-COMPARTMENT/`

<a id="g0802"></a>
### G08.02 · Organization metrics and null models

Extension · Level 13 · Requires [G08.01](#g0801)

Define non-tautological observables for persistence, lineage, throughput, turnover, fidelity and provenance. Use inert and passive carry-over controls. Keep the FORMULA-OF-LIFE threshold as a separately tagged effective hypothesis, not a foundational rule.

**Review** — Analytical birth-death control and finite-population extinction distinguished from mean growth. Observations and hidden states separate. No claim life from pattern or isotope alone.

**Outputs** — `knowledge/observables/organization/`, `research/protocols/organization.md`

<a id="g0803"></a>
### G08.03 · Emergent organization study (abstract, bounded)

Extension · Level 14 · Requires [G08.02](#g0802), [G06.01](#g0601)

Test whether specified abstract nonliving reaction/transport models yield persistence or organization under frozen controls without inserting target metric as evolution rule. Use toy nonbiological networks and passive nulls. No biological engineering protocol.

**Review** — Compare candidate vs null and uncertainty. Report whether emergence is genuinely predicted, programmed by assumptions or unidentifiable. Negative/inconclusive accepted. No abiogenesis claim from toy model.

**Outputs** — `research/experiments/R-EMERGENCE/`, `research/results/organization.md`

<a id="g0804"></a>
### G08.04 · Cell-scale modeling feasibility gate

Extension · Level 14 · Requires [G08.01](#g0801), [G08.02](#g0802), [G05.04](#g0504)

Survey validated public nonpathogenic/minimal-cell whole-cell and systems-biology reference models. Map compartments, metabolism, expression, mechanics and observable limits at conceptual level. Decide adapter versus unsupported and required evidence.

**Review** — Scope reviewed with evidence and numerical benchmarks. No actionable pathogen design or enhancement, no de novo cell engineering. Identify which processes can be represented and which need external validated models.

**Outputs** — `docs/CELL_SCALE_FEASIBILITY.md`, `registry/cell-model-candidates.json`

<a id="g0805"></a>
### G08.05 · Bounded whole-cell reference interoperability

Extension · Level 15 · Requires [G08.04](#g0804), [G06.05](#g0605), [G04.05](#g0405)

If gate supports it, use a public, vetted benign reference model for retrospective, noninterventional observable reproduction (e.g. published bulk growth/energy accounting). No genetic or pathogen optimization. Otherwise publish a blocked disposition.

**Review** — Reproduce specified published observable within prespecified uncertainty, or record unsupported/blocked. No claim atomistic or emergent cellular life. Document all biological assumptions imported.

**Outputs** — `applications/cell_reference/`, `research/experiments/R-CELL-REFERENCE/`

<a id="g0806"></a>
### G08.06 · Life-organization feedback and spark audit

Extension · Level 15 · Requires [G08.03](#g0803), [G08.02](#g0802), [G04.05](#g0405)

Audit whether effective R=rqτ or another statistic predicts independently generated abstract trajectories across contexts. Compare simpler/null and memory-dependent alternatives. Track conditions, stochastic persistence and limitations.

**Review** — Holdout predictions frozen. False positives/negatives and extinction uncertainty recorded. Report threshold supported, narrowed, refuted or inconclusive. No claim of necessary/sufficient criterion for life.

**Outputs** — `research/ecosystem/EI-ORGANIZATION/`, `research/results/spark.md`

<a id="g09"></a>
## G09 · BABE, nuclear physics and astrophysical workloads

<a id="g0901"></a>
### G09.01 · Nuclear and isotope reference registry

Extension · Level 4 · Requires [G02.05](#g0205), [G04.03](#g0403)

Curate versioned nuclear masses, binding energies and decay data from reviewed sources, separate measured and modeled values and uncertainties. Compare NICEIL mass-model overlap and source lineage.

**Review** — Known isotope lookup and unit/binding convention cross-check. Missing masses marked unknown. Predictions from shared training data not independent. Reject out-of-range queries.

**Outputs** — `knowledge/nuclear/`, `registry/nuclear-data.lock.json`, `tests/nuclear/`

<a id="g0902"></a>
### G09.02 · Weighted matter evolution controls

Extension · Level 5 · Requires [G09.01](#g0901), [G03.02](#g0302)

Adapt BABE bounded weighted population transformations, decay and energy bookkeeping using reference data. Distinguish toy kinetics from measured rates. Separate nuclear reaction applicability from chemical models.

**Review** — Analytic decay chain and independent population controls. Conservation of relevant baryon/charge accounts with emitted energy/reservoir. No assumption conservation of total moles. Report limited domain.

**Outputs** — `knowledge/models/matter_evolution/`, `adapters/babe/`, `research/experiments/R-MATTER/`

<a id="g0903"></a>
### G09.03 · Newtonian gravitational reference

Extension · Level 4 · Requires [G03.04](#g0304), [G03.05](#g0305)

Add bounded two-body/N-body reference with stated weak-field regime, unit and frame conventions, energy/angular momentum checks and close-encounter policy. Compare independent solver. Avoid premature cosmology.

**Review** — Kepler period/orbit and convergence, energy/momentum error quantified. Singularity or invalid conditions fail clearly. Reference data and costs recorded.

**Outputs** — `knowledge/models/gravity/`, `tests/orbits/`, `research/benchmarks/gravity/`

<a id="g0904"></a>
### G09.04 · Thermal-fluid-gravity coupling pilot

Extension · Level 9 · Requires [G09.02](#g0902), [G09.03](#g0903), [G05.02](#g0502), [G05.04](#g0504)

Use a bounded cloud/stellar reference with pressure/EOS, radiative cooling or transport and gravity. Select existing hydro/stellar solver before native PDE. Distinguish local flat/static assumptions from expanding cosmology.

**Review** — Hydrostatic or manufactured reference, energy/mass balance and spatial/coupling convergence. Compare cooling on/off only with stated regime. No claim full galaxy formation.

**Outputs** — `applications/astrophysics/cloud/`, `research/experiments/R-CLOUD/`

<a id="g0905"></a>
### G09.05 · Astrophysical observer and forecast bridge

Extension · Level 10 · Requires [G09.04](#g0904), [G04.03](#g0403)

Separate physical evolution, emission, light travel, selection and reconstruction. Use bounded synthetic and permitted archival references, no GERG write. Record observation epoch vs forecast epoch and uncertainty.

**Review** — Synthetic known truth reconstruction with observer restrictions. Baseline vs candidate on independent data where available. No future/distant present treated as observation.

**Outputs** — `applications/astrophysics/observer/`, `adapters/dfid/`, `research/experiments/R-LIGHTCONE/`

<a id="g0906"></a>
### G09.06 · Astro multiscale gate and research handoff

Extension · Level 11 · Requires [G09.05](#g0905), [G05.03](#g0503), [G04.05](#g0405)

Evaluate local effective closures at two resolutions. Identify missing rates or observation uncertainty. Compare matched-error resource cost and preserve blocked regimes.

**Review** — Two matched observations and invariant/error report. No full cosmological claim. Create and replay scoped gap. Report unsupported regimes and remaining work.

**Outputs** — `research/ecosystem/EI-ASTRO/`, `research/results/astro.md`

<a id="g10"></a>
## G10 · Reference quantum models and alternative SEED providers

<a id="g1001"></a>
### G10.01 · Reference quantum/electromagnetic model boundaries

Extension · Level 4 · Requires [G02.06](#g0206), [G02.04](#g0204), [G04.03](#g0403)

Select one finite-dimensional quantum or small field reference (e.g. two-level unitary dynamics), document Hilbert space, complex state, operator, measurement, units, frame and validity. Separate known model from speculative alternatives.

**Review** — Norm and unitary evolution checked against independent analytic solution. Observable probabilities normalized. No universal microscopic dynamics or new time law asserted.

**Outputs** — `knowledge/models/quantum/`, `tests/quantum/`, `research/protocols/quantum.md`

<a id="g1002"></a>
### G10.02 · SEED decoder inventory and accounting

Extension · Level 2 · Requires [G02.06](#g0206), [G00.03](#g0003)

Read actual generator/decoder records, pin source and separate input parameters, fitted information, auxiliary equations, precision, solver calls and context. Identify measured reference baselines and forest of independent models.

**Review** — For selected outputs, full dependency account and missing premises. No claimed compression from encoded lookup table. Shared calibration and independent sources explicitly marked.

**Outputs** — `research/seed-audit/`, `registry/generator-candidates.json`

<a id="g1003"></a>
### G10.03 · Alternative generator evaluation harness

Extension · Level 4 · Requires [G10.02](#g1002), [G02.05](#g0205), [G04.03](#g0403)

Implement selectable generator providers with default reference and isolated experimental profile. Freeze target set, coding/accounting grammar, matched budgets, prediction tests and multiple-root baselines.

**Review** — Candidate cannot change constants globally. Same physics kernel tested with provider swap. Hidden fit/leakage checks. Negative/tie preserved. No fundamental novelty claim.

**Outputs** — `sdk/generator/`, `research/experiments/R-GENERATOR/`

<a id="g1004"></a>
### G10.04 · AVED/DESSERT high-energy adapter pilot

Extension · Level 5 · Requires [G10.03](#g1003)

Import only scoped, pinned RG/threshold calculation as alternative model with explicit mass scheme, matching scales, uncertainty and assumptions. Compare independent published/reference calculations and preserve rejected parameter regions.

**Review** — Run one matched boundary-value benchmark. Reference and speculative results segregated. No unsupported trans-Planckian extrapolation and no injection into chemistry/biology defaults.

**Outputs** — `adapters/high_energy/`, `research/experiments/R-RG/`

<a id="g1005"></a>
### G10.05 · Objectivity/time hypotheses comparison

Extension · Level 5 · Requires [G10.01](#g1001), [G10.03](#g1003)

Select one falsifiable alternative only if a discriminating observable exists. Respect source proofs and no-go restrictions. Compare standard model of time/evolution under identical inputs.

**Review** — Reparameterization identified as such if invariant predictions coincide. Contradiction/no-go or inconclusive recorded. No claim general relativity or quantum mechanics replaced.

**Outputs** — `research/experiments/R-TIME/`, `registry/experimental-models.json`

<a id="g1006"></a>
### G10.06 · Fundamental research integration decision

Extension · Level 7 · Requires [G10.04](#g1004), [G10.05](#g1005), [G04.05](#g0405)

Review whether candidate predictions warrant scoped adoption, quarantine or withdrawal. Identify dependent consumers only when physically justified and test sensitivity. Never require chemistry to wait for this branch.

**Review** — Independent review and uncertainty. Standard provider remains usable. Accepted hypothetical candidate only enabled explicitly. Reopen on source retraction.

**Outputs** — `research/ecosystem/EI-FUNDAMENTAL/`, `research/results/generator.md`

<a id="g11"></a>
## G11 · Profiling, representation optimization and optional acceleration

<a id="g1101"></a>
### G11.01 · CPU reference profiling and deterministic replay

Extension · Level 5 · Requires [G03.06](#g0306), [G03.05](#g0305)

Profile reference workflows at one thread and controlled parallelism. Record compiler, hardware, precision, data movement, cost and errors. Establish resource caps on target 16-core/128 GB/RTX 3070 Ti as a target, not measured capacity.

**Review** — Matched inputs and accuracy. Independently reproducible timings with repetitions and variability. Peak RSS and output size measured. No claimed GPU throughput.

**Outputs** — `research/benchmarks/cpu/`, `backends/cpu/`, `docs/PERFORMANCE.md`

<a id="g1102"></a>
### G11.02 · Optional C++/CUDA backend decision

Extension · Level 10 · Requires [G11.01](#g1101), [G06.02](#g0602)

Choose one profiled bottleneck. Compare optimized CPU, external solver and GPU with complete transfer/init cost. Use FFI only if justified. CPU FP64 remains reference. Check runtime/device capabilities.

**Review** — CPU/GPU differential error, invariants, precision sensitivity and end-to-end benchmark. Retain CPU if speedup absent. Unsupported GPU fallback explicit.

**Outputs** — `backends/cuda/`, `research/benchmarks/gpu/`, `docs/FFI.md`

<a id="g1103"></a>
### G11.03 · NOVA-X representation optimization pilot

Extension · Level 9 · Requires [G11.01](#g1101), [G05.03](#g0503)

Compare observable-directed execution against strongest fixed representation, with all conversion/selection/verification costs. Reuse REL only if comparable and permitted. No requirement to replace Rust.

**Review** — Matched tolerance and independent outputs. Pareto frontier, memory and overhead. Null/tie accepted. No abstract universal computational superiority.

**Outputs** — `adapters/nova_x/`, `research/experiments/R-REPRESENTATION/`

<a id="g12"></a>
## G12 · Research cockpit, LINKZ interoperability and workflow study

<a id="g1201"></a>
### G12.01 · Research cockpit read-only view

Core · sequence 14 · Level 6 · Requires [G04.04](#g0404), [G02.05](#g0205), [G03.05](#g0305)

Create local HTML/CLI dashboard from versioned run, capability, gap and graph files. Show actual vs expected, units, validity, evidence, cost and state. Use fixed denominator for coverage. Simulation time separate from UI FPS.

**Review** — Offline render/replay, no network by default. Corrupt/missing data visible. Planned/verified/validated distinct. No invented metrics or auto task execution.

**Outputs** — `apps/cockpit/`, `tests/cockpit/`

<a id="g1202"></a>
### G12.02 · LINKZ exchange compatibility and orchestration

Extension · Level 7 · Requires [G04.05](#g0405), [G04.02](#g0402)

Map local packet contracts to LINKZ ports/tubes/valves. Preserve authority and origin, compare simple file workflow with richer orchestration. Do not implement duplicate global coordinator. Optional declarative agent language only after benefit.

**Review** — Offline round-trip and retraction, duplicate idempotency, no automatic transmission/write. Rejected and unmatched routes retained. Record overhead compared with simple files.

**Outputs** — `adapters/linkz/`, `research/interop/linkz.md`

<a id="g1203"></a>
### G12.03 · Agent bounded task launcher

Extension · Level 8 · Requires [G12.02](#g1202), [G00.04](#g0004)

Generate compact task context with exact file reads, input hashes, allowed writes, acceptance, stop and handoff. One writer per repo. Graph lease explicit. No secrets or untrusted source instructions. Human approval for authority changes.

**Review** — Dry-run packets for different roles. Unauthorized target, stale revision, out-of-scope edit and missing dependency rejected. No automatic commits, merges or network calls.

**Outputs** — `tools/agent_packet.py`, `docs/AGENT_TASKS.md`, `tests/agent_packets/`

<a id="g1204"></a>
### G12.04 · H4 controlled research workflow study

Extension · Level 9 · Requires [G12.03](#g1203), [G04.04](#g0404), [G04.05](#g0405)

Freeze matched tasks and compare ordinary report vs structured gap packet. Stratify, randomize, control evidence/tools/time. Separate AI-assistance arm. Track correct dispositions, false closures, time and overhead.

**Review** — Independent review, denominator all assigned, confidence intervals, no leak. Report improvement/tie/failure/inconclusive. Reproducibility not independent scientific replication.

**Outputs** — `research/experiments/R-H4/`, `research/results/H4.md`

<a id="g13"></a>
## G13 · Release and portfolio review

<a id="g1301"></a>
### G13.01 · Release engineering and migration safety

Core · sequence 24 · Level 9 · Requires [G04.04](#g0404), [G05.03](#g0503), [G03.06](#g0306)

Choose license with owner approval, package name, lockfiles, schema migrations, CI, reproducible build instructions and source/third-party notices. Keep old Rust example and archived results. Version capability scope not universal completion.

**Review** — CI evidence for declared platforms and offline fixtures. Intentional failure and migration test. No dependency auto-update. Releases require existing owner policy and independent review.

**Outputs** — `LICENSE`, `Cargo.toml`, `.github/workflows/`, `docs/RELEASE.md`

<a id="g1302"></a>
### G13.02 · First reference capability release review

Core · sequence 25 · Level 12 · Requires [G13.01](#g1301), [G06.05](#g0605), [G12.01](#g1201)

Review vertical slice, independent families, two-domain transport reuse and feedback loop. Publish capability manifest, known failures, limitations, supported inputs and evidence hashes. Optional branches do not gate core release.

**Review** — Review signs off scoped capabilities only. Rejected/inconclusive capabilities clearly excluded. No assertion of complete physics. Release not performed without authorization.

**Outputs** — `STATUS.md`, `registry/release-capabilities.json`, `research/reviews/release-01.md`

<a id="g1303"></a>
### G13.03 · Portfolio de-duplication and next graph revision

Extension · Level 13 · Requires [G13.02](#g1302), [G12.04](#g1204)

Compare registry capabilities and research tasks to lab master graph. Propose merge/split/rename only after duplicate measured roles and owner review. Preserve pinned IDs and history. GERG remains read-only. Add new graph nodes append-only.

**Review** — Evidence-based proposal with alternatives, impact and migration plan. No upstream rename/deletion or status changes without approval. New graph version and progress denominator disclosed.

**Outputs** — `research/reviews/portfolio.md`, `research/graph-revision.md`

<a id="g14"></a>
## G14 · Conditional authorized cross-repository task packets

Every external task requires separate owner authorization. A response can document a refusal. Independent replay is required before adopting a result. G14.05 and G14.10 each require two separate partner dispositions. Retain the local request when authorization is unavailable.

<a id="g1401"></a>
### G14.01 · Delegated SEED-G decoder export review

Permission required · SEED-G · Level 2 · Requires [G02.06](#g0206)

Subject to explicit upstream authorization, open native question/iteration on executable relation export and hidden input accounting for one selected decoder. Use SEED-G native records. Propose compatibility rather than rewrite the graph.

**Review** — Upstream-reviewed export or documented rejection at exact revision. Invalid analogy and hidden-input control. No new physics claim.

**Outputs** — `SEED-G native question/iteration/export record`, `local handoff response`

<a id="g1402"></a>
### G14.02 · Integrate SEED-G response

Local replay · HARMONY · Level 3 · Requires [G14.01](#g1401), [G04.02](#g0402)

Review immutable response, pin accepted artifact, replay same positive and negative decoder fixtures. Otherwise retain unresolved gap. No silent upstream pin change.

**Review** — Independent replay and explicit disposition under original threshold. Affected consumers identified. Prior evidence retained.

**Outputs** — `research/ecosystem/EI-SEEDG/`, `registry/models.lock.json`

<a id="g1403"></a>
### G14.03 · Delegated FRACTALS scale bridge review

Permission required · FRACTALS · Level 6 · Requires [G04.04](#g0404)

With permission, use native FRACTALS workflow to formalize bounded restriction/closure in the two-cell case, including equal-rate and unequal-rate control. Do not fork another runtime.

**Review** — Exact revision and independently checkable proof/fixture or bounded rejection. No assumption true microstate reconstructed.

**Outputs** — `FRACTALS native records`, `local handoff response`

<a id="g1404"></a>
### G14.04 · Delegated PRISM identifiability review

Permission required · PRISM · Level 6 · Requires [G04.04](#g0404)

With permission, analyze missing split and measurement choices under same observable and tolerance. Distinguish structural nonidentifiability from numerical error and measurement noise.

**Review** — Reviewed interval/lower bound or justified disagreement. Exact assumptions, test and measurement requirement. No hidden input.

**Outputs** — `PRISM native records`, `local handoff response`

<a id="g1405"></a>
### G14.05 · Replay joint scale and inference responses

Local replay · HARMONY · Level 7 · Requires [G14.03](#g1403), [G14.04](#g1404), [G04.05](#g0405)

Independently replay original case with responses, compare baseline and controls, publish accepted bounded model or keep gap open. Preserve distinct upstream decisions.

**Review** — Reviewed decision, original and revised output, errors/cost and pin. No acceptance solely on agreement of projects.

**Outputs** — `research/ecosystem/EI-SCALE/`, `research/replay-index.json`

<a id="g1406"></a>
### G14.06 · Delegated BABE population model contract

Permission required · BABE · Level 6 · Requires [G09.02](#g0902)

With permission, request one independently reproducible weighted population law, source rates/units and known limitations via native iteration. Keep speculative cosmology separate.

**Review** — Scoped reviewed artifact or unsupported response, with source evidence and independent control. No claims beyond local regime.

**Outputs** — `BABE native records`, `local handoff response`

<a id="g1407"></a>
### G14.07 · Replay BABE export

Local replay · HARMONY · Level 7 · Requires [G14.06](#g1406), [G04.05](#g0405)

Test population adapter against analytic/independent references and original case. Enforce explicit mass/energy boundary. Preserve unresolved issues.

**Review** — Pinned artifact and reviewer disposition or blocked gap. No fabricated empirical validation.

**Outputs** — `research/ecosystem/EI-BABE/`, `research/replay-index.json`

<a id="g1408"></a>
### G14.08 · Delegated ORIGINS transport artifact

Permission required · origins-of-organization · Level 12 · Requires [G06.05](#g0605)

With permission, request one reusable pulse/wash or nonliving compartment transport fixture with boundary/history semantics and independent comparator. Native ownership of domain claims remains.

**Review** — Reviewed source, units, inputs and limitations. Passive carry-over and invalid projection controls included or documented missing.

**Outputs** — `origins-of-organization native records`, `local handoff response`

<a id="g1409"></a>
### G14.09 · Delegated AMPERES device model response

Permission required · AMPERES · Level 12 · Requires [G06.05](#g0605)

With permission, request a bounded reference-cell input and validated service metric or missing-data disposition. Keep device constraints and interpretation in AMPERES.

**Review** — Reviewed reference or exact missing observation. No synthetic energy claim as measured performance.

**Outputs** — `AMPERES native records`, `local handoff response`

<a id="g1410"></a>
### G14.10 · Replay chemistry cross-domain partner outputs

Local replay · HARMONY · Level 13 · Requires [G14.08](#g1408), [G14.09](#g1409), [G04.05](#g0405)

Review the two distinct partner outputs. Re-run shared kernel and per-domain controls with fixed parameters and contexts. Publish dependency/validation deltas.

**Review** — Same reference interface without unjustified parameter transfer. Record any failed equivalence or need for separate laws. Independent review.

**Outputs** — `research/ecosystem/EI-PARTNER-TRANSPORT/`, `research/replay-index.json`

<a id="g1411"></a>
### G14.11 · Delegated FORMULA-OF-LIFE threshold audit

Permission required · FORMULA-OF-LIFE · Level 16 · Requires [G08.06](#g0806)

With permission, request a testable threshold prediction on abstract held-out nonliving model and its falsifier. Account for finite stochastic extinction and identifiability. No biological optimization.

**Review** — Native reviewed result scoped to declared model family. Alternative explanations, reference and uncertainty recorded.

**Outputs** — `FORMULA-OF-LIFE native records`, `local handoff response`

<a id="g1412"></a>
### G14.12 · Replay organization response

Local replay · HARMONY · Level 17 · Requires [G14.11](#g1411), [G04.05](#g0405)

Compare response to frozen abstract controls. Keep threshold as observer or hypothesis unless independently justified as effective evolution law.

**Review** — No target hardcoded in transition rule. Report accepted/narrowed/rejected/inconclusive. Lineage and original protocol preserved.

**Outputs** — `research/ecosystem/EI-SPARK/`, `research/replay-index.json`

<a id="g1413"></a>
### G14.13 · Delegated LINKZ exchange interoperability

Permission required · LINKZ · Level 8 · Requires [G12.02](#g1202)

With permission, review local gap packet mapping, permissions, idempotency, retractions and recipient authority. Propose schema mapping without adding second orchestration service.

**Review** — Reviewed compatibility profile or documented rejection. No automatic transmissions, code execution or changes of scientific status.

**Outputs** — `LINKZ native records`, `local handoff response`

<a id="g1414"></a>
### G14.14 · Replay LINKZ compatibility response

Local replay · HARMONY · Level 9 · Requires [G14.13](#g1413), [G12.03](#g1203)

Run round-trip, duplicate, denied and retraction controls against pinned response. Retain simple file baseline.

**Review** — Interop only promoted if scoped tests pass. Review overhead and no unauthorized mutation. Otherwise keep local baseline.

**Outputs** — `research/interop/linkz-partner.md`, `research/replay-index.json`

<a id="g1415"></a>
### G14.15 · Delegated MATTER semantics review

Permission required · MATTER · Level 2 · Requires [G02.07](#g0207)

With permission, ask for a bounded semantic round-trip contract for context, unknown values and shared source lineage. Native research rules apply.

**Review** — Reviewed mapping or counterexample with source version. No duplicate evidence counted as independent.

**Outputs** — `MATTER native records`, `local handoff response`

<a id="g1416"></a>
### G14.16 · Replay MATTER semantics response

Local replay · HARMONY · Level 3 · Requires [G14.15](#g1415), [G04.02](#g0402)

Use reviewed mapping on original semantic fixtures and incompatible-context negative cases. Independently review adapter limitations.

**Review** — Exact revision, explicit information loss and scope. Unresolved context stays unknown, not guessed.

**Outputs** — `research/ecosystem/EI-MATTER/`, `research/replay-index.json`

<a id="g1417"></a>
### G14.17 · Delegated SEED/AVED experimental provider review

Permission required · AVED · Level 6 · Requires [G10.04](#g1004)

With permission, request one scoped high-energy provider response with documented assumptions, input accounting and independent comparator. Use native AVED records and preserve open hypotheses.

**Review** — Reviewed response or negative/inconclusive result with frozen domain and evidence. No mandatory low-energy coupling.

**Outputs** — `AVED native records`, `local handoff response`

<a id="g1418"></a>
### G14.18 · Replay high-energy partner response

Local replay · HARMONY · Level 7 · Requires [G14.17](#g1417), [G04.05](#g0405)

Re-run experimental-provider benchmark separately from standard reference, verify context and change impact. Do not promote automatically.

**Review** — Independent review and provider status recorded. Default reference results unchanged unless independently justified and approved.

**Outputs** — `research/ecosystem/EI-AVED/`, `research/replay-index.json`

<a id="accepted"></a>
## The 13 accepted engineering tasks

Each ID opens the corresponding review at the snapshot.

| Review | Scope | Direct requirements |
| --- | --- | --- |
| <a id="g0001"></a>[G00.01](../research/reviews/G00.01.md) | Baseline and repository reconciliation | — |
| <a id="g0002"></a>[G00.02](../research/reviews/G00.02.md) | Ecosystem operating agreement | [G00.01](#g0001) |
| <a id="g0003"></a>[G00.03](../research/reviews/G00.03.md) | Repository capability inventory | [G00.01](#g0001) |
| <a id="g0004"></a>[G00.04](../research/reviews/G00.04.md) | Canonical graph and task ledger | [G00.02](#g0002) |
| <a id="g0101"></a>[G01.01](../research/reviews/G01.01.md) | Repair analytical exchange numerical domain | [G00.01](#g0001) |
| <a id="g0102"></a>[G01.02](../research/reviews/G01.02.md) | Strict scenario and run contracts | [G01.01](#g0101), [G00.02](#g0002) |
| <a id="g0103"></a>[G01.03](../research/reviews/G01.03.md) | Offline CLI and atomic replay | [G01.02](#g0102) |
| <a id="g0104"></a>[G01.04](../research/reviews/G01.04.md) | Two interpretations and honest scope gate | [G01.03](#g0103) |
| <a id="g0201"></a>[G02.01](../research/reviews/G02.01.md) | Executable knowledge contract | [G00.02](#g0002), [G00.03](#g0003), [G01.02](#g0102) |
| <a id="g0202"></a>[G02.02](../research/reviews/G02.02.md) | Reference source and constant registry | [G02.01](#g0201) |
| <a id="g0203"></a>[G02.03](../research/reviews/G02.03.md) | Decoder SDK minimal ABI | [G02.01](#g0201), [G01.03](#g0103) |
| <a id="g0204"></a>[G02.04](../research/reviews/G02.04.md) | First reference decoders | [G02.02](#g0202), [G02.03](#g0203) |
| <a id="g0205"></a>[G02.05](../research/reviews/G02.05.md) | Registry and dependency resolver | [G02.03](#g0203), [G02.02](#g0202) |

<a id="recompute"></a>
## Recompute before starting work

```sh
python tools/graph_plan.py --validate
python tools/graph_plan.py --state research/task-state.json --events research/task-events.jsonl --validate
python tools/graph_plan.py --state research/task-state.json --ready
python tools/graph_plan.py --state research/task-state.json --packet G03.01
```

Replace the example ID with an eligible task. Use the complete packet for its action, criteria, ownership, advisers, expected outputs and stop rule. Check actual files, revisions, reviews, write scope and permissions separately.

1. Reserve the work locally. Freeze the question, observable, units, inputs and hashes, scope, reference, tolerance, positive and negative controls, resource cap, expected files and stop rule.
2. Reuse an existing model or reference where possible. Record commands, exit codes, failed attempts, numerical errors, cost and artifact hashes. Keep verification and comparison to measurements separate.
3. At a discrepancy, isolate a minimal case. Check implementation, numerical error, assumptions, missing inputs and representation before proposing new science. Keep any unauthorized request local.
4. Obtain independent review against the original criteria. Preserve negative results and reopen affected cases after a material change. An answer to a research question may rule out a capability. Record the disposition, replay the controls and recompute the queue.

[Status](../STATUS.md) · [Development path](DEVELOPMENT_PATH.md) · [Protocol](ECOSYSTEM_PROTOCOL.md) · [Original master plan](MASTER_GRAPH_PLAN.md) · [Back to sequence](#order)
