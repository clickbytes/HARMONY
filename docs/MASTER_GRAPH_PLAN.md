# HARMONY — Ecosystem Master Graph Plan

**Revision:** proposed v0.2 / 2026-12-12  
**Target:** [clickbytes/HARMONY](https://github.com/clickbytes/HARMONY)  
**Audience:** maintainers and local coding/research agents, including low-context/low-effort models.  
**Status:** implementation and research proposal. No repository has been changed by preparing this packet. No new physical discovery, validated solver, upstream agreement or measured speedup is claimed.  
**Language:** English, consistent with the existing repository.  
**Canonical proposed task graph:** `graph-plan.json` in this packet; adopt into `research/graph-plan.json` after review. The graph is a dependency DAG, not the physical interaction graph. The task catalog at the end of this document is generated from that JSON.

## 0. Executive decision and project identity

HARMONY should become a **research-driven, multiscale scientific modeling and knowledge engineering framework**: a local-first application, a model development kit, a reusable scientific knowledge library, and a feedback loop between research programs. Its long-term ambition is to express matter and its interactions in the most general, economical, empirically adequate representation available, then use it to predict, explain, design, and discover phenomena over overlapping regimes. Its scientific value includes determining precisely where present descriptions fail. No assumption of one ultimate formula, one spatial dimension hierarchy, one simulator algorithm or guaranteed emergence is required.

Applications such as batteries, material transformations, nonliving organization, cell-scale models, stars and galactic environments are **independent workloads and discriminating tests**; they must not dictate the fundamental vocabulary. They can provide effective models when needed and become a source of generalization evidence only when tested. A common mathematical shape is not proof of a common mechanism. A physically consistent result in one domain does not validate it in another. The broad program has no fixed completion percentage; each released capability and research campaign has a frozen, finite acceptance scope.

The central direction is to let development expose **the next most useful research gap** and route a bounded question to whichever project owns the knowledge. A research repository is not necessarily a runtime module. Some contain counterexamples, measurements, candidate laws or historical artifacts; some contain executable code; some may eventually be reorganized. HARMONY must not force their original questions into a new ontology or silently change their hypotheses. It is an integration surface, not a new umbrella theory or the owner of all claims.

The recommended path is **reference decoders + knowledge contract + runtime developed together in vertical slices**, not waiting for SEED, not developing a giant knowledge graph without execution, and not rewriting all domain solvers. SEED-G already describes typed relations and decoder accounting; use it as a graph/provenance interface. Start with known physics and multiple independent roots. A future SEED/FOUNDATION candidate is a swappable experimental provider, not a prerequisite for the ordinary reference physics stack. No requirement to rename or create many repositories in advance.

### 0.1 Four products and two scientific tracks

| Product | Owns | Does not own |
|---|---|---|
| Runtime and CLI | validated model composition, solvers/adapters, execution, observations, accounting, resource limits, replay | universal theory, arbitrary new physical laws |
| Model SDK | typed authoring contracts, testing, provenance, scale bridges, model packaging | scientific approval solely from a schema pass |
| Shared knowledge library | versioned reference constants, quantities, decoders, interaction laws, effective models, closures, datasets, benchmark fixtures | unrelated research prose or a duplicate source of truth for upstream claims |
| Research interface and cockpit | gaps, reproducible requests, dependency/impact views, status and cross-repo iteration tracking | unauthorized agent actions, second LINKZ orchestrator, self-approved scientific decisions |

Engineering track: implement/replay specific capabilities. Scientific track: test H1 representation, H2 scale, H3 cost, H4 research feedback from the existing HARMONY hypotheses; separately test optional generator transfer, model reduction, emergence and domain-specific claims. Progress of one track never establishes the other. The **same framework can orchestrate different engines**; shared execution versus wrapping external solvers must be reported separately. Use the smallest useful core and allow multiple independent model families to remain independent.

## 1. Baseline, sources and migration guard

The currently inspected HARMONY source snapshot is `d787d48d7c0f656a07cf613f056a0eb1e09d1561`. The Rust 2024 library exposes a closed reversible pair, an example and three test functions; the README describes the prospective CLI, network solver, scale selection and gap workflow as proposals. The existing audit records extreme floating-point failures. No upstream Git submodule is installed according to REFERENCES. Recheck HEAD and working tree before any implementation: the reviewed snapshot is not a permanent branch pin. No Cargo test was run while preparing this plan. No hidden file or future branch is assumed. The user expressly stated that GERG must never be developed further; treat it as immutable, reference-only even if technically writable or not flagged archived in GitHub metadata.

Read these source documents before changing their respective contracts; cited URLs identify actual reviewed documents (default branch links may move; task G00.03 records exact pins):

| Source | Reuse / reconcile |
|---|---|
| [HARMONY README](https://github.com/clickbytes/HARMONY/blob/d787d48d7c0f656a07cf613f056a0eb1e09d1561/README.md), [HYPOTHESIS](https://github.com/clickbytes/HARMONY/blob/d787d48d7c0f656a07cf613f056a0eb1e09d1561/HYPOTHESIS.md) | Preserve four open claims, offline first, analytical control and honest status |
| [Mathematical foundation](https://github.com/clickbytes/HARMONY/blob/main/docs/MATHEMATICAL_FOUNDATION.md), [Model contract](https://github.com/clickbytes/HARMONY/blob/main/docs/MODEL_CONTRACT.md), [Validation](https://github.com/clickbytes/HARMONY/blob/main/docs/VALIDATION.md) | Extend current notation, state/units, run artifacts and independent checks; resolve contradictions by recorded decision |
| [Audit](https://github.com/clickbytes/HARMONY/blob/main/docs/AUDIT.md), [Roadmap](https://github.com/clickbytes/HARMONY/blob/main/docs/ROADMAP.md), [CLI](https://github.com/clickbytes/HARMONY/blob/main/docs/CLI.md) | Fix numerical range before exposing input; first CLI; preserve prior controls |
| [Research interface](https://github.com/clickbytes/HARMONY/blob/main/docs/RESEARCH_INTERFACE.md), [Gap example](https://github.com/clickbytes/HARMONY/blob/main/docs/GAP_EXAMPLE.md), [References](https://github.com/clickbytes/HARMONY/blob/main/REFERENCES.md) | Retain qualified identities, local routing, evidence, replay, independent review and no automatic export |
| [SEED-G architecture](https://github.com/clickbytes/SEED-G/blob/c0584e7f0e127f667127c2bdbb1712d8582d86e6/docs/ARCHITECTURE.md), [Data model](https://github.com/clickbytes/SEED-G/blob/main/docs/DATA_MODEL.md) | Graph typed laws, quantities, conditions, observations; audit decoder inputs; do not make unsupported relations executable |
| [MATTER semantics](https://github.com/clickbytes/MATTER/blob/main/docs/SEMANTICS.md) | Context, provenance, unknown/absent/inapplicable/contradictory, no hidden host work |
| [FRACTALS scale bridges](https://github.com/clickbytes/FRACTALS/blob/f59bb59a7b71c535f92929d85f6b4ef9fb8d7293/docs/SCALE_BRIDGES.md) | Regime-aware restriction/prolongation, conservation, uncertainty, time separation |
| [BABE hypothesis](https://github.com/clickbytes/BABE/blob/main/HYPOTHESIS.md), [NICEIL](https://github.com/clickbytes/NICEIL) | Weighted matter populations and nuclear reference comparisons; maintain speculative cosmology boundary |
| [ORIGINS simulation framework](https://github.com/clickbytes/origins-of-organization/blob/main/docs/SIMULATION_FRAMEWORK.md), [LIFE](https://github.com/clickbytes/lifeform-wannabies), [FORMULA OF LIFE](https://github.com/clickbytes/FORMULA-OF-LIFE/blob/main/HYPOTHESIS.md) | Existing transport, compartment models and scoped organization hypothesis; not proof of abiogenesis |
| [Lab master graph](https://github.com/clickbytes/clickbytes/blob/main/physics/MASTER_GRAPH_PLAN.md), [research-boilerplate](https://github.com/clickbytes/research-boilerplate/blob/main/AGENTS.md), [LINKZ](https://github.com/clickbytes/LINKZ) | Reuse governance, task DAG, local agent contracts, exchange roles; no second lab-wide authority |

**Migration decision:** preserve the existing public README status, mathematical foundation, model contract, research interface and validation specifications until changes are reviewed together. Replace neither the README nor the original roadmap wholesale. Add `docs/ECOSYSTEM_PROTOCOL.md`, `docs/KNOWLEDGE_CONTRACT.md`, `docs/MASTER_GRAPH_PLAN.md` and mapping of old milestones to graph IDs. G00.01 must check old instructions and versions, and record any conflicts. Do not copy all upstream AGENTS into one file; local instructions remain authoritative inside each repository. Check license and redistribution before importing third-party code or data. No repository writes are authorized by this document itself.

## 2. Target architecture: knowledge acquisition, compilation, execution, feedback

```mermaid
flowchart TD
  SRC[Primary literature and reference datasets] --> IN[Curate and audit artifacts]
  RES[Independent clickbytes research repos] --> IN
  IN --> REG[Versioned executable knowledge registry]
  SG[SEED-G typed graph] <--> REG
  MA[MATTER context and provenance] <--> REG
  Q[Question / scenario / observable / tolerance / budget] --> CMP[Model resolver and composer]
  REG --> CMP
  CMP --> PLAN[Validated execution plan]
  PLAN --> RT[HARMONY runtime and solvers]
  FRA[FRACTALS scale bridges] --> RT
  RT --> OBS[Observer and conservation ledger]
  OBS --> VAL[Independent reference and validation]
  VAL -->|supported| REC[Scoped result and capability manifest]
  VAL -->|failed or missing| GAP[Diagnose and classify gap]
  GAP -->|local implementation defect| FIX[Local regression and repair]
  FIX --> RT
  GAP -->|scientific gap| ROUTE[Capability-aware research routing]
  ROUTE -->|authorized packet| RES
  RES -->|versioned response| REV[Independent replay and review]
  REV -->|accepted artifact| IN
  REV -->|negative or unresolved| GAP
  REC --> UI[Read-only cockpit and applications]
```

Arrows indicate intended data/evidence flow, not current integrations or assertions of physical causality. A route is a recommendation, not permission. Execution uses a frozen model set; research updates create a new run instead of mutating an existing run. A single failed run can reveal a software issue, a missing datum, insufficient measurement information or an untested regime; the system must not confuse these with an undiscovered law.

### 2.1 Vocabulary and contracts

A **law** is a stated mathematical/physical relationship; its conditions, context and evidence are part of its identity. A **decoder** is a reusable typed function from declared inputs to quantities or model parameters; unlike a solver, it need not advance time. A **generator provider** proposes a set of parameters, rules or states (reference constants, a candidate compressed representation, a set of independent roots). An **interaction kernel** evaluates a declared physical rate/force/transfer; an **evolution operator** advances the selected state, potentially including events or stochastic transitions. A **solver** executes a mathematical problem under specified numerical settings. A **closure** approximates eliminated degrees of freedom under stated conditions and error. A **scale bridge** restricts, reconstructs conditionally, or transfers closure information and flux. An **observer** maps a state or history to what an instrument or protocol can measure. A **validator** checks independent reference, balances and numerical convergence. An **adapter** translates formats and can call an external solver; that work remains visible and counted. A **model compiler/composer** validates dependency/units/regime/ownership and builds a typed execution plan from trusted registered components, not arbitrary generated physical code. A **research artifact** may be a proof, result, counterexample, source, rejected model, dataset or executable package; only eligible executable artifacts enter reference execution.

General abstract contract (not a new physical theory):

```
Model M = (G, X, F, C, S, O)  # existing notation authority
G = typed physical entities and relations, not necessarily causal edges
X = state space and required memory
F = continuous, discrete, algebraic, stochastic evolution laws
C = constraints, admissibility, invariants, boundary conditions
S = representation/scale mappings and closure errors
O = observation operators and access restrictions

reference profile: X(t+dt) = Evolve(X(t), parameters, boundary, law, dt)
experimental profile: same contract; explicit alternative provider/version
```

For transfer systems use `dx/dt = N r + b` with stoichiometric/transfer matrix N, shared rates r from one common state and explicit external rates b. Conserved weighted stock requires `w^T N = 0`, and external sources/events are counted once. Other invariants may be nonlinear; energy bookkeeping must include interactions, work, heat, fields and reservoirs where relevant. In open systems, conservation applies to the declared balance including ports, not necessarily the inside stock. In general relativity use scoped local covariant conservation and a defined global quantity only where it exists; no universal conserved total energy imposed on arbitrary spacetimes. A common data representation is not a common physical mechanism. Physical coupling can be cyclic and requires a specified coupled solve/synchronization policy; proof/derivation and task prerequisite graphs must not contain unresolved cycles.

### 2.2 Knowledge artifact record (proposed, not implemented)

```yaml
format: harmony.knowledge/1-draft
id: physics.atomic.hydrogen.energy
version: 0.1.0
kind: decoder
profile: reference
status: candidate
owner: HARMONY
source_refs: []  # fill with reviewed, pinned locators; empty blocks admission
implementation:
  entry: builtin:hydrogen_energy
  revision: null  # required exact commit/digest on publication
inputs:
  - {id: reduced_mass, unit: kg, role: derived, context: hydrogen_isolated}
  - {id: fine_structure_constant, unit: '1', role: measured}
  - {id: speed_of_light, unit: 'm/s', role: defined}
  - {id: principal_quantum_number, unit: '1', role: scenario, type: positive_integer}
outputs:
  - {id: bound_energy, unit: J, convention: relative_to_ionization_limit}
assumptions: [nonrelativistic, isolated_hydrogen_like_two_body, no_external_fields]
applicability: {predicate_id: hydrogen_nonrelativistic_v1, out_of_domain: reject}
uncertainty: {parameter: pending, model_form: pending, numerical: pending}
validation: {analytic: pending, independent_numerical: pending, empirical: pending}
license: pending
supersedes: null
```

This is deliberately incomplete illustrative metadata; cannot be admitted until source, version, tests and scope are filled. Treat evidence status as a vector, not one misleading green flag. Suggested independent dimensions: `source_read`, `structural_check`, `symbolic_check`, `numerical_verification`, `empirical_validation`, `independent_prediction`, `scientific_claim_status`. Use upstream native claim statuses (assumed/derived/computed/reproduced/refuted etc.) without silently translating `computed` into physical validation. Each record also declares resource cost, hidden parameter accounting, dependencies, units, conventions, coordinate/time frame, numerical precision, reference, valid domain, restrictions, failure modes, review and distribution terms. No code download, uncontrolled expressions, shell commands from manifests, or automatic remote execution. Schemas alone cannot validate dimensions, truth, time synchronization or science.

### 2.3 Decoder and provider accounting

Implement reference decoders first (reduced mass, hydrogen level, unit conversion, diffusion characteristic time, thermal-capacity mapping). For each output preserve the complete transitive inputs and choices, including dataset/table precision, model family, fitted parameters, calibration, solver and context. Count shared sources once, not as independent evidence. For optional generator comparison use a frozen description grammar, common targets, error and compute budget, full generator+decoder+auxiliary-data+precision cost and held-out predictions. A lookup table encoded into a single high-precision scalar is not free information. Accept multiple roots, a forest or failure to improve; a single SEED is not a required outcome. SEED-G records dependencies; it does not certify every relation as a law. Do not change reference constants when an experimental provider is selected; profile and versions must be explicit in every run.

### 2.4 Scale and geometry

Scale is a **multi-axis context**, not a single slider: characteristic lengths, resolved spatial partition, time horizon and timestep, frequency/energy, temperature/pressure/density, concentration, field strength, observation resolution, and requested error. The appropriate regime depends on dimensionless groups and constitutive assumptions, not only meters. Keep camera zoom, geometry levels, hypothesis genealogy and physics scales separate. For reduction `z=P(x)`, compare `P(E_fine(x))` with `E_coarse(P(x))` at common forcing and times; reconstruction is a conditional ensemble consistent with retained observables, never recovery of the original hidden microstate. Use additional state/memory/stochastic terms when required; do not force Markov closure. Coarse and fine boundary fluxes must match over synchronized intervals; use corrected flux accounting, positive stocks and error checks. An adaptive representation must meet observable-specific error and resource budget including selection, rejected trials, conversions, verification and data movement.

### 2.5 Data and execution layout (proposed; start small)

```
HARMONY/
  AGENTS.md                  # local authority/operating protocol
  CLAUDE.md                  # pointer; not duplicated rules
  docs/                      # keep existing docs; add reconciled specs
  src/                       # current pure Rust core retained initially
  crates/                    # split only after boundaries justified
    harmony-knowledge/       # typed quantities, decoder and registry interfaces
    harmony-core/            # state, ports, interactions, invariants
    harmony-composer/        # validated execution plan
    harmony-runtime/         # time, events, budgets, replay
    harmony-solvers/         # bounded native algorithms / wrapper adapters
    harmony-research/        # gaps, review and impact tracking
  sdk/                       # contracts, templates, examples
  knowledge/                 # independently versioned model packages
    constants/ decoders/ models/ closures/ scale/ observables/
  registry/                  # source locks, capability index, consumer lineage
  schemas/                   # versioned exchange/semantic contracts
  adapters/                  # pinned domain/solver interchange (not mirrored repos)
  applications/              # thin workload scenarios, not copies of laws
  apps/cockpit/              # offline view, no numerical authority
  backends/                  # optional CPU and CUDA implementations
  research/                  # protocols, tasks, gaps, immutable runs, reviews
  tools/                     # read-only graph/packet tooling plus tested validators
  tests/ benchmarks/ examples/
```

Avoid premature crate splitting: initially use modules of the current Rust package; map proposed paths into actual layout in G00.01. Every listed path is a proposed output, not proof it exists. Prefer versioned file interchange and pinned artifacts to direct Git submodules; use submodules only for a named reproducible source dependency, with non-recursive checkout and no upstream modification without permission. External Python scripts, C++/CUDA kernels and solver adapters may coexist; Rust handles contracts and local runtime; CPU FP64 reference first, high precision where needed for oracles. No new general DSL, hardware redesign, database/server, neural surrogate or GPU backend until a measured case justifies it.

## 3. Research portfolio: capabilities, not repository names

This registry is a starting hypothesis for routing, based on the previous GitHub review of 70 accessible repositories and selected trees/READMEs. It is not a full audit of every file or certification of code. Treat the following as suggested artifact owners/advisers. Every actual export requires source pin, license, local validation and review. Projects may contribute to several packages; a library may use multiple projects and external sources. No project is forced to participate; new projects can be proposed only after a capability search.

| Repository / stream | Candidate transferable artifacts | Initial HARMONY request | Boundary |
|---|---|---|---|
| [SEED](https://github.com/clickbytes/SEED) | parameter accounting, candidate generators, scoped physics calculations | declare real decoder inputs and reference baselines | no confirmed common seed |
| [SEED-G](https://github.com/clickbytes/SEED-G) | typed law/quantity/condition/observation graph, relations | export one executable dependency graph | preserve joint premises, do not claim new laws |
| [AVED](https://github.com/clickbytes/AVED), [dessert](https://github.com/clickbytes/dessert) | high-energy RG, threshold models, experimental provider | scoped parameter matching and independent reference | experimental, never chemistry default |
| [SPECIAL-THEORY-OF-OBJECTIVITY](https://github.com/clickbytes/SPECIAL-THEORY-OF-OBJECTIVITY), [time-matters](https://github.com/clickbytes/time-matters) | invariant checks, scoped clock/quantum model comparisons, no-go results | one falsifiable observable, preserve counterexamples | do not imply established new theory |
| [mass-confusion](https://github.com/clickbytes/mass-confusion), [time-will-tell](https://github.com/clickbytes/time-will-tell), [time-matters-paradox-studies](https://github.com/clickbytes/time-matters-paradox-studies) | candidate alternatives, timing/calibration controls | use only concrete testable cases | proposals and nulls remain distinct |
| [MATTER](https://github.com/clickbytes/MATTER) | semantic context, state, provenance, lineage and reduction contracts | map unknowns and two conflicting contexts | do not make ledger the numerical solver |
| [BABE](https://github.com/clickbytes/BABE) | weighted population dynamics, nuclear/thermal/gravity controls | export bounded transformation and balance | distinguish instrument from primordial hypothesis |
| [NICEIL](https://github.com/clickbytes/NICEIL) | nuclear mass/separation-energy comparisons and limits | provide source-aware isotope fixtures | shared fitted data are not independent validation |
| [FRACTALS](https://github.com/clickbytes/FRACTALS) | scale bridge theory, conservative adaptive design and planned C++/CUDA | equal/unequal reduction and flux check | do not implement two overlapping general engines; reuse external backend if measured |
| [PRISM](https://github.com/clickbytes/PRISM) | sensitivity, identifiability, information and experimental design | determine if hidden split can be observed | no invented Fisher/information score |
| [ASAP](https://github.com/clickbytes/ASAP), [TRUTH](https://github.com/clickbytes/TRUTH) | observation operators, aggregation, independent instrumentation checks | preserve hidden state vs measurement, compare aggregation | no unsupported faster-than-light claim |
| [DFID](https://github.com/clickbytes/DFID), [quasars](https://github.com/clickbytes/quasars) | synthetic/archival reconstruction, observation epochs, catalogues | validate observer vs forecast | no observed remote present claim |
| [GERG](https://github.com/clickbytes/GERG) | historical reference only | NONE: read-only local citation if needed | absolute no commits, PRs, issues, edits, renames, pins written into GERG or delegated work |
| [AMPERES](https://github.com/clickbytes/AMPERES) | energy storage, work/capacity constraints, candidate data | shared transport and reference device workload | no empirical claims from synthetic material data |
| [origins-of-organization](https://github.com/clickbytes/origins-of-organization) | pulse/wash, transport, compartment/history controls | shared reaction/transport and loss of resolution | nonliving controls first |
| [lifeform-wannabies](https://github.com/clickbytes/lifeform-wannabies) | simulation fixtures, microgel and observation cases | bounded reference playback, assess applicable evidence | no unproven origin claim |
| [FORMULA-OF-LIFE](https://github.com/clickbytes/FORMULA-OF-LIFE) | scoped birth/death/fidelity threshold hypothesis | test against independently generated observations | threshold not hardcoded as universal life law |
| [fate-of-carbon](https://github.com/clickbytes/fate-of-carbon), [half-life-3](https://github.com/clickbytes/half-life-3) | lineage, isotope provenance, material turnover | supply isotope/organization observations | isotope age is not proof of life |
| [recurrent-abiogenesis](https://github.com/clickbytes/recurrent-abiogenesis), [supplement](https://github.com/clickbytes/recurrent-abiogenesis-supplement) | discriminating evidence and counterexamples | map relevant observables and measurement gaps | no assumption contemporary origin established |
| [NOVA](https://github.com/clickbytes/NOVA), [NOVA-X](https://github.com/clickbytes/NOVA-X), [MOSAIC](https://github.com/clickbytes/MOSAIC) | relational execution, representation search, partition cost | matched-error benchmark | keep CPU baseline, no architectural winner assumed |
| [LINKZ](https://github.com/clickbytes/LINKZ), [omnithreads](https://github.com/clickbytes/omnithreads), [LAMB](https://github.com/clickbytes/LAMB) | scoped knowledge exchange, project/work references, optional agent task DSL | map handoff protocol after file baseline | do not duplicate orchestration platform |
| [clickbytes](https://github.com/clickbytes/clickbytes), [research-boilerplate](https://github.com/clickbytes/research-boilerplate) | lab index, task DAG, claims and evidence rules | reconcile existing graph and local release conventions | upstream rules remain authoritative |
| FEVER or any new/unavailable repo | unknown until inspected | no task until verified capability | don't infer role from acronym; previous review found FEVER empty |

Candidate external references (not dependencies, not certified): the HARMONY audit lists Diffsol, NeXosim, Vivarium, MOOSE, OMSimulator, COPASI and SED-ML; FRACTALS and ORIGINS list LAMMPS, FiPy, ReaDDy and other specialized solvers. Review exact supported versions, inputs, licenses, and reference behavior on the required workload at G05.04. For model exchange consider established formats only if they fit (e.g. FMI for co-simulation, SBML/SED-ML for appropriate biological models). Use authoritative constants and nuclear databases, publicly documented force fields and reproducible external references, not only clickbytes publications. Record external sources and reading level before adopting values. No automatically pulled remote code or unlicensed data.

## 4. Ecosystem iteration protocol (EI)

A local iteration solves one bounded question using the host repository's native AGENTS, ID and release conventions. An **ecosystem iteration** binds several local questions to an originating HARMONY capability and its original frozen acceptance criterion. It is not a cross-repo atomic commit or authority to rewrite upstream. Separate global planning/task graph (DAG), knowledge derivation graph (typed premise dependencies), physical interaction graph (may contain cycles), and communication graph (may have feedback). Reopen by creating a new record/version linked to prior decision; do not create a circular evidence dependency.

### 4.1 Standard lifecycle

```
question + observable + scenario + tolerance + budget
 -> pin inputs and references -> preflight and execute -> compare
 -> minimize reproduction and triage -> local repair OR gap
 -> read-only prior-art + registry lookup -> propose route
 -> permission review -> local export packet -> recipient accepts/declines
 -> recipient native iteration and versioned response
 -> independent replay of original and control cases
 -> review/disposition -> scoped artifact admission or unresolved gap
 -> consumer impact and replay queue -> next iteration
```

Keep the original `research:HARMONY/GAP-0001` naming convention; example IDs use `example:`. Do not conflate an EI ID, a graph task ID, a scientific claim ID, a local upstream question ID and a run ID. All foreign records carry repository + exact revision + local ID. One responsible writer per repository, explicit task lease, bounded context, no concurrent mutation of same branch; check HEAD again before applying work. Local branch and release policies take precedence; if different, handoff as patch/proposal. No force pushes, autonomous merges or automatic propagation of changed hypotheses. Permission for GitHub read does not grant writes. No change to GERG under any circumstance in this program. If permission missing, stop external mutation and save a local packet; do not pretend recipient acted. Work may continue on independent local tasks.

### 4.2 Gap classification and triage

| Gap class | Diagnostic before routing | Typical route |
|---|---|---|
| `implementation_defect` | reproduce small case; test invariant and input parser | local HARMONY; do not refer science for coding error |
| `numerical` | step/precision/solver refinement, independent oracle | HARMONY solver, FRACTALS if coupling |
| `missing_decoder` / `missing_model` | search registry and published models; identify precise outputs | HARMONY SDK, SEED-G, domain owner |
| `unknown_parameter` / `missing_data` | distinguish unknown from absent and measured from fitted | PRISM + domain owner; data request |
| `representation` / `scale` | compare projection and history; construct counterexample | MATTER, FRACTALS |
| `identifiability` / `observation` | distinguish candidate observables under allowed measurements | PRISM, TRUTH, ASAP |
| `conflicting_knowledge` | match units, conventions, contexts and shared evidence | SEED-G, MATTER, source owner |
| `budget` | cost profile, stronger baseline and lower bound if justified | NOVA-X, MOSAIC, FRACTALS |
| `law_or_mechanism` | only after implementation/data/regime checks; specify discriminating prediction | relevant research owner; SEED/AVED when truly relevant |
| `unmatched` / `unresolved` | no eligible evidence, reference, permission or method | retain locally; propose a bounded study, not fabricate a solution |

A discrepancy is not proof of new physics. A timeout is a resource result, not a physical impossibility. Missing input is unknown, not zero. Agreement of two implementations that share code, data or calibration is not independent confirmation. A successful software run is not empirical validation. An explicit bounded negative result can be a correct disposition; only an independently reviewed verified capability may be marketed as supported.

### 4.3 Minimal cross-repo packet (illustrative, not a live assignment)

```yaml
format: harmony.handoff/1-draft
id: example:HARMONY/EI-0001/PACKET-01
origin: HARMONY
origin_revision: REQUIRED_PIN
question: example:HARMONY/GAP-0001
protocol_revision: REQUIRED_PIN
recipient_candidate: PRISM
mode: propose_only
permission: not_granted
allowed_writes: []
observable: {id: A_at_1s, unit: mol, absolute_error_target: 0.01}
inputs: {total_initial_A_mol: 1.0, rates_per_s: [1.0, 3.0], hidden_split: unknown}
controls: [equal_rates, unequal_rates_left, unequal_rates_right]
request: determine_identifiability_and_smallest_discriminating_measurement
expected_response: [source_refs, assumptions, derivation_or_code, limitations, disposition]
stop: original_threshold_met_or_bounded_exclusion_or_insufficient_evidence
review: independent_of_proposer
```

Recipient response must echo immutable packet identity and revision, list exact input hashes and outputs, tests and controls, cost, changes in assumptions, source and uncertainty, competing explanations and falsifier. Native claims/tasks remain native. HARMONY independently checks the response and replays original fixture with frozen criteria; a revised threshold requires a new protocol, not a retroactive pass. Rejection, duplicate, unavailable data, no authority and inconclusive response are all explicit states. For an accepted artifact, update consumer pins after review and reopen only affected runs; old runs stay replayable. LINKZ can later transport the same packets with permissions and idempotent retractions; G12.02 must compare its overhead to the file baseline. Never send local/private materials by default.

### 4.4 Priority and bounded scheduling

Maintain separate scientific and engineering queues. First prioritize safety/validity regressions and blockers to the current vertical slice, then cheap discriminating tests, then reusable high-impact models, then expensive speculative expansion. For well-defined probabilistic problems PRISM may estimate expected information gain per total cost; otherwise use transparent ordinal tiers and a justification rather than invented numeric scores. Deduplicate by normalized question, observable, regime, source lineage and failure signature. A suggested policy is at most three active workstreams, one writer per repository, no more than five bounded packets per wave, one explicit owner and independent reviewer, one or two diagnostic attempts before escalating the specific blocker. Time/resource budgets are task-specific and frozen in the run protocol, not silently increased. Leave some independent fundamental research capacity outside HARMONY; a simulator gap does not own all scientific agendas.

Every task has a **disposition gate**, not a demand for a positive result. An accepted task means the declared deliverables and checks were reviewed (may include an explicitly permitted bounded negative/inconclusive disposition). It does not imply the modeled capability exists or passed. Downstream execution must preflight the concrete artifacts/capabilities and their profiles; if a predecessor was a negative result, a dependent evaluation may be blocked or become a review rather than simulation. Do not treat an `accepted` graph state as permission to edit upstream, or as proof of physical correctness. The included graph helper checks structure and recorded acceptance references only; it cannot attest evidence quality, permissions or actual repository state.

## 5. Initial vertical slices and independent research tracks

### Slice A: prove the system can carry a law to a result

Keep the current analytical pair; repair its numeric domain, create a strict CLI and replay, add reference constants and several simple pure decoders. Use an independent high-precision or analytical oracle. Closed exchange and thermal interpretation share one equation and therefore test interchange, not H1. Add independent oscillator, electrical algebraic network and discrete capacity-one queue. Use different native references and negative controls. First deliver a tiny useful framework, not 20 empty crates.

### Slice B: prove the feedback loop

Two cells contain A, with independent irreversible rates 1 and 3 s^-1 and no transport. Only the total initial A=1 mol is exposed. With all initial A in cell 1, A(1s)=e^-1 mol; in cell 2 A(1s)=e^-3 mol. Both coarse initial inputs equal. For any deterministic common prediction z, max absolute error across the two preparations is at least `(e^-1-e^-3)/2 ≈ 0.159046 mol`. At tolerance 0.01 mol, no such point predictor can meet both. Equal rates provide a positive control. This is a known analytical counterexample, not discovery or evidence against a fundamental law. A valid disposition is an interval under stated admissible splits, or measurement of split; a finer grid cannot recover hidden information by itself. Use the existing GAP_EXAMPLE and PRISM/FRACTALS/MATTER inputs. In G04.04 first exercise local routing and replay; actual external participation is G14.03–G14.05 only with separate authorization. This is the first essential end-to-end loop.

### Slice C: common chemistry and physics with two independent consumers

Build a single bounded mass-action/transport kernel and a separate electrochemical transport model; validate diffusion and flux under explicit boundary conditions, units, charge and energy accounts. First applications use a reference electrolyte system and a nonliving semipermeable compartment. Same interaction *interface* and reusable implementation when valid, not identical geometry or fitted parameters. Compare independent solver/analytical references. Fail transfer explicitly if needed. Derive and validate a molecular-to-continuum closure only in its declared regime, not every atom at every scale. The two consumer workloads test real generalization beyond a shared syntax. Battery and organization paths then progress in parallel.

### Track D: inverse materials design (AMPERES)

The objective is a bounded physical device, not a theoretical isolated material: recoverable electrical work `E = ∫ V I dt` with sign convention, volume, mass, power, cycle life and uncertainty, availability, cost, safety and manufacturability. Start with independently measured reference data or mark empirical gate blocked. Explore candidates with a fixed objective/constraints and Pareto trade-offs. Do not infer usable Wh from fraction converted, or treat charge capacity (Ah) as energy (Wh). No automatic experimental protocol for hazardous chemistry; results are model-conditioned candidates. Independent domain owners decide device claims.

### Track E: organization and cell-scale science

Use existing ORIGINS/LIFE nonliving transport, history and compartment scenarios; define observables independently of simulation update. FORMULA-OF-LIFE proposes an effective threshold `R = r q τ` in a scoped stochastic/birth-death context. Use it as a prediction or observer for abstract nonliving models, not as a rule that forces life to emerge. Above-threshold mean growth does not guarantee survival of an individual finite lineage; distinguish persistent structure, energy throughput, replication, heritable variation and biological classification. Compare passive carry-over, driven steady states, null networks and hidden preparation; no claim that a single threshold proves life or abiogenesis. The cell-scale branch is optional, initially conceptual and retrospective: use vetted benign public references, bounded noninterventional observable reproduction, explicit imported biological assumptions; no de novo cell engineering or pathogen design. A whole-cell effective simulation and a fully atomistic origin-of-life simulation are distinct goals. No atomistic whole cell life-cycle claim on the target workstation.

### Track F: nuclear, gravitational and astrophysical physics

Use BABE weighted population transformations, NICEIL source-aware mass comparisons, isotope data and scoped rates. Add a Newtonian weak-field orbital reference, then conservative coupling of a small hydro/thermal/gravitational model. Import established solvers when necessary rather than write all physics. Keep cosmological expansion, GR and local static regime distinct. An observation/forecast bridge using DFID/ASAP/TRUTH must explicitly model acquisition epoch, light propagation, selection and uncertainty. GERG is read-only reference, never a work recipient. No claim to derive galaxies from a speculative model or to reconstruct unique remote present.

### Track G: SEED/FOUNDATION alternatives

Reference physics remains usable if all alternatives fail. Use known atomic/quantum checks and a candidate-provider interface; freeze parameter targets, held-out tests and description cost before comparing compact generators. Review AVED/DESSERT RG results under mass scheme, matching scales, applicability and uncertainties; preserve open/no-go outcomes from time-matters and Objectivity. Do not extrapolate high-energy results into low-energy chemistry by analogy. A model that matches known constants using hidden rules or calibration is reconstruction, not an independent prediction. New effects enter a reference profile only after reviewed independent evidence and scoped physical matching.

## 6. Graph conventions, release gates and progress

The canonical graph separates ordinary roadmap tasks (`core` and `extension`) from conditional partner actions (`partner`). IDs never change; append new tasks and record a new graph version. All nodes in this packet are `planned`; no task is marked accepted. Core gates are engineering milestones, not truth percentages. Domain extensions may remain unsupported indefinitely; partner tasks require external authorization. The suggested phase DAG below summarizes major pathways; JSON contains exact dependencies. Mermaid arrows are dependency directions, not simulation causality. HARMONY core release does not wait for biological, fundamental, astronomical or partner branches.

```mermaid
flowchart LR
  G00[00 Governance / inventory] --> G01[01 Numerical repair / CLI]
  G00 --> G02[02 Knowledge SDK / graph]
  G01 --> G02
  G01 --> G03[03 Runtime / model families]
  G02 --> G03
  G00 --> G04[04 Gap / replay]
  G02 --> G04
  G03 --> G04
  G04 --> G05[05 Multiscale / closure]
  G03 --> G05
  G05 --> G06[06 Shared physicochemistry]
  G06 --> G07[07 Battery]
  G06 --> G08[08 Organization / cell references]
  G02 --> G09[09 Matter / astronomy]
  G05 --> G09
  G02 --> G10[10 Quantum / SEED alternatives]
  G04 --> G10
  G03 --> G11[11 Profiling / optional GPU]
  G04 --> G12[12 Cockpit / LINKZ / H4]
  G05 --> G13[13 Release / portfolio]
  G06 --> G13
  G12 --> G13
  G02 -.-> G14[14 Optional authorized partner work]
  G04 -.-> G14
  G06 -.-> G14
  G08 -.-> G14
  G09 -.-> G14
  G10 -.-> G14
  G12 -.-> G14
```

### Acceptance policy for every task

- Before work: confirm source pin, native instructions, permissions, clean/known working state, task dependency dispositions and concrete required capabilities, freeze scenario, observable, units, metric, tolerance, budget, controls, independent reference and stopping rule. Do not pick a convenient threshold after seeing results.
- Implement the smallest artifact; avoid unrelated refactors. Record exact commands and return codes, environment, solver/precision, input/output SHA-256, random stream and replicates as applicable, wall time, memory, evaluations, error and balance residuals. Record failed, partial and missing cases; do not discard them from denominator.
- Review: structural/software verification, analytical/numerical check, empirical evidence and independent prediction are distinct. Reviewer must be independent of proposer; an agent using same solver cannot supply independent physical evidence. Check permission and repository native release rules before any change, commit or merge. Preserve negative results and reproducibility.
- Progress: `accepted / fixed total` for core, extensions and partner separately; each reports actual supported capabilities and open gaps. Do not report planned as implemented or use one percentage for unknown physics. Every scope change creates a new denominator and graph revision. The packet graph tool only checks dependency consistency and presence of review/evidence identifiers; external reviewers determine actual validity.

### Release gate overview

| Gate | Required endpoint | Meaning |
|---|---|---|
| R0 | G01.04 | numerical repair and offline CLI replay, two interpretations one family |
| R1 | G03.06 | independent family pilot disposition; supported scope limited to passed cases |
| R2 | G04.04 | local end-to-end reproducible gap loop; not yet external collaboration |
| R3 | G05.03 | multiscale selection tested against fixed/strong baselines |
| R4 | G06.05 | common physicochemical package tested across two independent workloads |
| R5 | G13.02 | first capability release review, independent evidence and known limitations |
| Extension | G07.03 / G08.06 / G09.06 / G10.06 | separate domain/scientific dispositions, not release blockers |
| Partner | G14.02 etc. | actual authorized cross-repository response and original replay |
| Workflow | G12.04 | controlled H4 comparison, distinct from scientific validation |

For numerical tolerances freeze per test, not one universal epsilon. Candidate starting examples for ordinary-scale pair: absolute/relative error based on independent high-precision oracle, zero conservation residual up to declared rounding; for extreme cases require either justified correct result or explicit rejection. The analytic two-cell lower bound uses the already specified 0.01 mol target. For empirical comparisons incorporate measurement uncertainty, model-form discrepancy and correlations, and distinguish calibrated versus held-out observations. For stochastic comparisons freeze seeds/streams, sample count, observable distribution and confidence criterion. For performance match error/output and include overhead. For H4 compare correct dispositions over *all* assigned cases, false closure and time under equal evidence/tools/budget. Never choose favorable denominators after results.

## 7. Immediate work order: start here, not with a global rewrite

1. G00.01: inspect current HARMONY source/working tree, replay the existing example if Rust is available, reconcile existing roadmap, record explicit tool blockers. No upstream writes.
2. G00.02, G00.03 and G01.01 may proceed independently after baseline, within one writer per repo. Adopt local AGENTS template only after reviewing native rules. Inventory only first slice dependencies in detail; add further projects as needed.
3. G01.02–G01.04: minimal strict CLI and numerical checks. Do not create the entire future workspace or GUI first.
4. G02.01–G02.06: implement first actual reference decoders and audited dependency interchange; G02.07 maps state semantics. This is a concrete vertical slice, not abstract ontology work.
5. G03.01 onward: shared execution across genuinely different model families, then G04.01–G04.04 gap/replay. G04.01–02 can progress in parallel when dependencies met.
6. G05/G06: shared transport/scale contracts and independent application cases. After first slice, request authorized partner contributions (G14) only where actual gaps or compatibility checks warrant them.

**Stop condition for first agent run:** G00.01 baseline report complete or a precise blocker recorded. Print the graph packet and next eligible IDs. Do not open 84 tasks simultaneously. No GPU/GUI/AI orchestration, new language or whole-cell model before its dependency gates. The included local graph tool makes ready tasks discoverable; do not treat it as an autonomous agent scheduler.

## 8. Proposed repository adoption steps

Copy the approved plan to `docs/MASTER_GRAPH_PLAN.md`, JSON to `research/graph-plan.json`, the helper to `tools/graph_plan.py`, and tests to an appropriate test directory (resolve file paths accordingly). Review the proposed AGENTS/CLAUDE templates against repository rules before adopting; do not overwrite existing upstream rules. Keep `graph-plan.json` as canonical and regenerate the task catalog when updating it. Use a separate optional state ledger for reviewed dispositions and real evidence references; never edit dependency or scientific status merely to unblock a task. Initial `state.example.json` intentionally contains no accepted tasks. Graph script is a supplied planning utility, not yet integrated with repository release tools. It has no network or write actions.

```sh
# In the downloaded packet directory (works offline with Python 3.10+)
python graph_plan.py --validate
python graph_plan.py --ready
python graph_plan.py --packet G00.01
python graph_plan.py --ancestors G13.02
python graph_plan.py --summary
python -m unittest -v test_graph_plan.py
```

After adoption, pass `--graph research/graph-plan.json --state research/task-state.json` or use the agreed paths. The helper is deliberately read-only. External owners appear in conditional tasks; it labels them permission-required and never grants authorization. A reported next-ready task still needs local preflight and human/maintainer policies. Treat the graph as a proposed dependency plan, not a mandatory instruction to change other repositories. 

## 9. Complete task catalog

The following task packets define owner, advisers, dependency IDs, action, acceptance and expected outputs. Proposed paths can be reconciled in G00.01; upstream native record paths are chosen by the authorized owner. All task states are **planned**. No output listed here is evidence of implementation.

**Frozen proposal denominator:** 84 tasks across 15 phases (38 core, 28 extensions, 18 conditional partner tasks). No execution tasks accepted.

### G00 — Governance, baseline and inventory

#### G00.01 — Baseline and repository reconciliation

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** none

**Advisers:** HARMONY

**Action:** Inspect HEAD, status, tree, existing specs and toolchains; save baseline commit, license inventory, actual test commands and results. Compare every old milestone to this plan; preserve previous docs and mark superseded clauses explicitly.

**Acceptance:** Baseline report with exact SHA and actual command exit status or documented blocker; no claims of new capability; old milestones mapped; GERG read-only policy recorded.

**Outputs:** `research/baseline.md`; `docs/MIGRATION.md`

#### G00.02 — Ecosystem operating agreement

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G00.01`

**Advisers:** clickbytes, research-boilerplate, LINKZ

**Action:** Create local AGENTS and thin CLAUDE reference; define scope, approved workspace, write owner, bounded agent packets, stop limits and permission registry. Compare lab master graph and local release conventions; use them rather than overwrite.

**Acceptance:** Agent cold-start dry-run identifies allowed files, next task and stop reason; simulated unauthorized upstream edit and GERG write both denied; local rules remain authoritative.

**Outputs:** `AGENTS.md`; `CLAUDE.md`; `docs/ECOSYSTEM_PROTOCOL.md`; `research/authority.json`

#### G00.03 — Repository capability inventory

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G00.01`

**Advisers:** MATTER, SEED-G, BABE, FRACTALS, PRISM, origins-of-organization, AMPERES

**Action:** Inventory relevant repositories by artifact, not name: exact commits, source paths, claim/evidence status, license, interfaces, run command, missing data and costs. Start with slice dependencies; add others on demand. Record read level; distinguish archived, candidate, unavailable and usable.

**Acceptance:** Each first-slice requirement has existing artifact, external reference or typed gap. No untested code is listed as verified. GERG reference-only; private content excluded without explicit permission.

**Outputs:** `registry/sources.lock.json`; `registry/capabilities.json`; `research/inventory.md`

#### G00.04 — Canonical graph and task ledger

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G00.02`

**Advisers:** clickbytes, LINKZ

**Action:** Adopt or map this DAG into existing lab graph with stable IDs, task owner, dependencies and independent gates. Define status events, lease, retry budget and immutable baseline denominator. Do not duplicate lab-wide claims.

**Acceptance:** Validator rejects cycles, missing prerequisites, fake accepted task without review reference, duplicate IDs and stale leases; cold-start ready queue works offline.

**Outputs:** `research/graph-plan.json`; `research/task-events.jsonl`; `tools/graph_plan.py`


### G01 — Numerical repair and offline CLI

#### G01.01 — Repair analytical exchange numerical domain

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G00.01`

**Advisers:** none

**Action:** Fix or explicitly reject extreme valid finite inputs causing output overflow or underflow; document supported domain and error. Retain pure API and exact baseline case; use a high-precision independent oracle for extremes.

**Acceptance:** Audit cases f64::MAX stationary, tiny rate ratio and tiny rate-time product reproduced and either correct within frozen bounds or explicit unsupported range. Test semigroup, zero rates/time, equilibrium, nonnegative finite outputs and mass conservation.

**Outputs:** `src/exchange.rs`; `tests/exchange_extremes.rs`; `research/protocols/exchange.md`

#### G01.02 — Strict scenario and run contracts

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G01.01`, `G00.02`

**Advisers:** MATTER

**Action:** Extend draft scenario schema minimally; define duplicate-key policy, typed units, finite numeric domain, parameter context, input provenance, result and error formats. Specify semantic validation beyond JSON Schema.

**Acceptance:** Valid pair and thermal examples accepted; missing, duplicate, nonfinite, incompatible unit and out-of-range values rejected. Contract migration preserves old fixtures; output format version explicit.

**Outputs:** `docs/spec/`; `docs/MODEL_CONTRACT.md`; `tests/fixtures/`

#### G01.03 — Offline CLI and atomic replay

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G01.02`

**Advisers:** none

**Action:** Implement validate, run and verify using shared Rust library; atomically finalize run directory, snapshot exact bytes, hash input/output and build, record statuses and diagnostics. Do not overwrite existing output.

**Acceptance:** Run example from outside checkout; independent solution agrees under frozen tolerance; interrupted/truncated/tampered run fails verify; invalid inputs produce distinct error and no successful manifest.

**Outputs:** `src/bin/harmony.rs`; `src/runner/`; `tests/cli.rs`

#### G01.04 — Two interpretations and honest scope gate

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G01.03`

**Advisers:** AMPERES, origins-of-organization

**Action:** Use closed exchange and two-body heat transfer with preserved heat capacities, conductance and temperature reference. Run from two consuming directories with pinned local inputs.

**Acceptance:** Analytical references for amount and temperature agree; balance residual reported; explicitly one mathematical family, not evidence for H1 cross-family generality.

**Outputs:** `examples/exchange/`; `examples/thermal/`; `research/runs/manifest-index.json`


### G02 — Knowledge contract, reference decoders and graph interchange

#### G02.01 — Executable knowledge contract

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G00.02`, `G00.03`, `G01.02`

**Advisers:** MATTER, SEED-G

**Action:** Specify artifact types, stable qualified ID, version, units/frame/context, inputs/outputs, provenance, validity predicates, error, evidence levels, assumptions and executable entry point. Separate measured, fitted, derived, assumed, unknown, absent and inapplicable. Define supersession and invalidation.

**Acceptance:** Schema and semantic checker reject hidden required input, incompatible dimensions, unknown-as-zero, evidence promotion and ambiguous identities. Positive and negative fixtures use same rules.

**Outputs:** `docs/KNOWLEDGE_CONTRACT.md`; `schemas/knowledge/`; `tests/knowledge/`

#### G02.02 — Reference source and constant registry

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G02.01`

**Advisers:** SEED, SEED-G

**Action:** Select authoritative sources for first quantities (SI definitions, CODATA edition, measured data); store units, uncertainty/covariance and citations, distinguish exact definitions from measured quantities. Derive only with audited transformations; keep source precision.

**Acceptance:** Constant lookup is versioned and offline; exact vs measured clear; reference revision conflict cannot silently override; no circular derivation or double count of shared calibration.

**Outputs:** `knowledge/constants/`; `registry/source-index.json`; `tests/constants/`

#### G02.03 — Decoder SDK minimal ABI

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G02.01`, `G01.03`

**Advisers:** SEED-G, MATTER

**Action:** Implement typed pure decoder interface with declared inputs/outputs, provenance, domain check, typed errors, scalar/vector and uncertainty hooks. Use trusted built-ins initially; no arbitrary code execution or new DSL. Record rule and dependency cost.

**Acceptance:** Two decoders execute via same interface; missing parameter and domain violation are explicit; no filesystem/network/hidden state read in pure decoders; tests cover dimension conversion and numerical limits.

**Outputs:** `sdk/decoder/`; `crates/harmony-knowledge/`; `tests/decoders/`

#### G02.04 — First reference decoders

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G02.02`, `G02.03`

**Advisers:** SEED-G, BABE

**Action:** Implement reduced mass, nonrelativistic isolated hydrogen level, diffusion timescale with stated geometry convention, thermal capacity mapping and conversion between eV and J. Keep static mapping distinct from time evolution.

**Acceptance:** Independent formula tests and invalid domains; hydrogen comparison to reference with scoped model discrepancy, not false exact physical claim; shared constants not hardcoded in each model.

**Outputs:** `knowledge/decoders/reference/`; `research/protocols/decoder-reference.md`

#### G02.05 — Registry and dependency resolver

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G02.03`, `G02.02`

**Advisers:** SEED-G, MATTER

**Action:** Register immutable model versions, artifact digests, prerequisites, source lineage, alternatives, constraints and capability tags. Resolve AND prerequisites and OR alternatives explicitly; record candidate rejection; reject unresolved references and derivation cycles.

**Acceptance:** Pinned offline resolution deterministic; stale or contradictory inputs produce explicit report; derived values show complete lineage; candidate hypotheses disabled in reference profile.

**Outputs:** `crates/harmony-registry/`; `registry/models.lock.json`; `tests/resolver/`

#### G02.06 — SEED-G graph interchange

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G02.04`, `G02.05`

**Advisers:** SEED-G

**Action:** Build adapter to the existing typed graph schema; map law, quantity, condition, observation and relation types without claiming all are executable. Preserve joint premises and context; audit declared versus actual decoder inputs.

**Acceptance:** Round-trip selected diffusion/oscillator fixture with semantic mapping and loss report; analogy/correlation/hypothesis cannot execute as a derivation; incompatible context and unresolved premises rejected.

**Outputs:** `adapters/seed_g/`; `tests/seed_g/`; `research/interop/seed-g.md`

#### G02.07 — MATTER context and provenance interchange

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G02.05`

**Advisers:** MATTER

**Action:** Map selected REL-CTX records to knowledge context and lineage; retain unknown/absent/inapplicable/contradictory distinctions and shared-source lineage. Keep numerical solver work outside MATTER ledger visible.

**Acceptance:** Round-trip two contexts with same numeric value but different physical meaning; detect shared lineage and unit mismatch; compare native and adapter semantics; report unsupported fields.

**Outputs:** `adapters/matter/`; `tests/matter/`; `research/interop/matter.md`


### G03 — Composition, runtime and independent model families

#### G03.01 — First model composition contract

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G02.03`, `G02.05`, `G01.04`

**Advisers:** FRACTALS, BABE

**Action:** Implement state/port/interaction/evolution/observation/invariant interfaces; declare ownership of every flux, state, event, field and reservoir. Assemble a typed intermediate plan from registered built-ins with units and applicability checks.

**Acceptance:** Two independent kernels compose; single transfer applied once with opposite signs; mismatch in units, frames, time or ownership fails before running; no automatic law invention.

**Outputs:** `crates/harmony-core/`; `crates/harmony-composer/`; `docs/COMPOSITION.md`

#### G03.02 — Conservative continuous network

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G03.01`

**Advisers:** BABE

**Action:** Implement signed stoichiometric/transfer matrix, three compartments, external inflow and time-varying input. Begin with reference integration and compare existing ODE library before adopting new solver.

**Acceptance:** Analytical pair limit and independent 3-node trajectory agree under frozen criteria; integrated boundary flux closes; manufactured sign error fails; step refinement demonstrated.

**Outputs:** `knowledge/models/networks/`; `crates/harmony-solvers/`; `tests/network/`

#### G03.03 — Event scheduler and integer state

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G03.01`

**Advisers:** none

**Action:** Implement deterministic event ordering, scheduled forcing, state transition and event log; capacity-one queue as independent discrete family. Separate simulation time, observer sampling, viewer playback.

**Acceptance:** Both queue orderings produce known different final states; same event ordering replays; scheduled rate change agrees with two analytic intervals; no missed cutoff between samples.

**Outputs:** `crates/harmony-runtime/`; `tests/events/`; `knowledge/models/queue/`

#### G03.04 — Oscillation and electrical algebraic model

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G03.02`, `G03.03`

**Advisers:** AMPERES, SEED-G

**Action:** Add harmonic oscillator with phase/energy checks and two-resistor circuit with current, voltage and power balance. Distinguish ODE and algebraic constraint, solve initialization and validate state.

**Acceptance:** Analytical independent oscillator and circuit baselines; energy drift and phase errors quantified under refinement; sign error caught; no hidden external simulator claimed as native.

**Outputs:** `knowledge/models/mechanics/`; `knowledge/models/electrical/`; `tests/families/`

#### G03.05 — Resource budget and execution plan

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G03.02`, `G03.03`

**Advisers:** NOVA-X, MOSAIC

**Action:** Preflight state sizes, interactions, memory and output; enforce explicit step/evaluation/time/byte limits; stream artifacts; capture actual costs and last valid state. Stop safe on exceeded budget.

**Acceptance:** Limits tested before and mid-run; partial output never verified as complete; cost accounting covers adapters, conversion, selection and failed attempts; same observable benchmark defined.

**Outputs:** `crates/harmony-runtime/budget/`; `tests/budgets/`; `research/benchmarks/`

#### G03.06 — H1 independent family pilot

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G03.04`, `G03.05`, `G02.06`, `G02.07`

**Advisers:** SEED-G, MATTER

**Action:** Freeze core vocabulary and model-family corpus before evaluation; use exchange/transport, oscillator, circuit and queue; compare against independent implementations and simpler per-family scripts. Log adapter work.

**Acceptance:** Report all assigned cases including unsupported; H1 only supported within frozen scope if declared families pass without hidden bespoke simulator; tie/fail accepted as disposition.

**Outputs:** `research/experiments/R-H1/`; `research/results/H1.md`


### G04 — Gap diagnosis, research feedback and replay

#### G04.01 — Gap registry and typed diagnosis

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G01.03`, `G00.04`, `G02.01`

**Advisers:** PRISM, LINKZ

**Action:** Extend existing research interface, preserving qualified IDs and lifecycle; implement open, triage, propose, verify, review and reopen as append-only events. Distinguish local defect, missing implementation, inputs, data, law, scale, inference and budget.

**Acceptance:** Existing GAP-0001 fixture passes; malformed transition, fake evidence, private path export and unauthorized route fail; candidate cannot independently approve own closure.

**Outputs:** `crates/harmony-research/`; `schemas/gap/`; `research/gaps/`

#### G04.02 — Manual cross-repository task packets

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G04.01`, `G00.03`

**Advisers:** LINKZ, research-boilerplate

**Action:** Create local export/import manifest referencing exact source commit, question, minimal reproducible case, acceptance metric, permissions and requested artifact. Route by capabilities not names. Prefer read-only investigation; use local fixtures if no authorization.

**Acceptance:** A handoff to an eligible repo can be reviewed offline; unmatched and denied cases stay local; duplicate question linked; exported packet sends nothing automatically; recipient cannot silently change origin criterion.

**Outputs:** `research/handoffs/`; `docs/EXCHANGE.md`; `tools/packet.py`

#### G04.03 — Observation and error decomposition

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G03.02`, `G02.05`, `G04.01`

**Advisers:** PRISM, ASAP, TRUTH

**Action:** Implement observation operator and separate hidden truth from allowed observations; numerical, parameter, model-form, boundary and measurement uncertainty categories; include correlated inputs and identifiability diagnostics.

**Acceptance:** Two hidden states with same measurement distinguished only when a permitted observable changes; aggregation-order control; uncertainty labels not blindly summed; no hidden truth leakage.

**Outputs:** `crates/harmony-observe/`; `tests/observability/`; `research/uncertainty.md`

#### G04.04 — First real ecosystem iteration: equal/unequal rates

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G04.02`, `G04.03`, `G03.06`

**Advisers:** FRACTALS, PRISM, MATTER, SEED-G

**Action:** Replay existing two-cell counterexample: same pooled 1 mol, rates 1 and 3 s^-1, output A(1 s). Route representation and identifiability gaps; use existing pinned docs/code first; external changes only if separately approved. Close via interval or measured split, not invention.

**Acceptance:** Exact endpoints e^-1 and e^-3, worst-case point error >= half difference; equal-rate positive control; rerun original immutable case and report reviewer disposition, external handoff status and affected models.

**Outputs:** `research/ecosystem/EI-0001/`; `knowledge/scale/reduction-pair/`; `research/replay-index.json`

#### G04.05 — Impact and invalidation engine

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G04.04`, `G02.05`

**Advisers:** LINKZ, MATTER

**Action:** Maintain consumers of each artifact version; detect retractions, changed context or calibration; invalidate only affected claims/runs and create new replay tasks. Keep old evidence and independent support.

**Acceptance:** Mock withdrawal opens dependent tasks, leaves unrelated controls unchanged, rejects unreviewed pin update; provenance traces to exact source and reason.

**Outputs:** `crates/harmony-research/impact/`; `tests/invalidation/`; `registry/consumers.json`


### G05 — Multiscale bridges, closures and adaptive selection

#### G05.01 — Multiscale bridge SDK

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G03.06`, `G04.04`

**Advisers:** FRACTALS, MATTER

**Action:** Implement restriction, conditional prolongation, closure and error contracts; separate spatial, temporal, energy, observation and model granularity. Represent reconstruction as ensemble, not recovered truth.

**Acceptance:** Restriction preserves additive stocks and scoped invariants; round trip preserves only declared outputs; unequal-rate counterexample fails inappropriate closure; unsupported reconstruction explicit.

**Outputs:** `sdk/scale_bridge/`; `knowledge/scale/`; `tests/scale/`

#### G05.02 — Coupled clocks and conservative interfaces

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G05.01`, `G03.05`

**Advisers:** FRACTALS, BABE

**Action:** Implement local timesteps, exchange intervals, accumulated flux, boundary ownership and event synchronization; distinguish explicit/implicit coupling and avoid double counting. Require interface convergence.

**Acceptance:** Two-domain transport agrees under step and coupling refinement; intentionally mismatched flux fails; exact rollback/replay or declared stochastic equivalence; report instability and stiffness.

**Outputs:** `crates/harmony-coupling/`; `tests/coupling/`

#### G05.03 — Adaptive model selection

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G05.02`, `G04.03`

**Advisers:** FRACTALS, NOVA-X, PRISM

**Action:** Choose least-cost tested valid representation for fixed observable/tolerance/budget; reject if required state unknown. Compare fixed strongest eligible baseline and exhaustive small search; log full selection and verification cost.

**Acceptance:** H2/H3 protocols frozen; equal-rate reduction succeeds, unequal fails or bounds; no-feasible-model distinguished from proof of impossibility; report ties and selection overhead.

**Outputs:** `crates/harmony-composer/selection/`; `research/experiments/R-H2-H3/`

#### G05.04 — Independent external solver adapters

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G03.05`, `G05.02`

**Advisers:** FRACTALS, origins-of-organization

**Action:** Define local process/file interface, explicit version pin, license, units, safe allowlist, timeouts and artifact hashing. Evaluate suitable existing ODE, PDE or MD reference on a small case before new native solver. No automatic download of executables.

**Acceptance:** Independent reference comparison passes or inconclusive with cause; adapter replay and timeout tested; unsupported capability not marketed as native execution.

**Outputs:** `adapters/external/`; `docs/EXTERNAL_SOLVERS.md`; `tests/external/`


### G06 — Shared physical chemistry and cross-domain reuse

#### G06.01 — Reference physical chemistry kernel set

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G05.02`, `G02.04`, `G04.03`

**Advisers:** AMPERES, origins-of-organization, SEED-G

**Action:** Implement mass-action kinetics, reaction stoichiometry, conservation, thermodynamic state and simple energy/chemical potential conventions. Scope ideal dilute/isothermal first; preserve reaction energetics and detailed-balance conditions where applicable.

**Acceptance:** Analytic kinetics, equilibrium and mass/charge balance independently checked; wrong stoichiometry, thermodynamic incompatibility and out-of-domain concentrations rejected; no claim all reactions emerge.

**Outputs:** `knowledge/models/chemistry/`; `knowledge/thermo/`; `tests/chemistry/`

#### G06.02 — Diffusion and reaction-diffusion

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G06.01`, `G05.04`

**Advisers:** origins-of-organization, FRACTALS

**Action:** Use one-dimensional finite-volume diffusion with explicit boundary flux and reaction coupling; compare analytical diffusion and independent FiPy or other reviewed reference. Then evaluate 2D only if needed.

**Acceptance:** Manufactured solution and analytic diffusion convergence; positivity, mass conservation, boundary terms and reaction stiffness tested; compare fixed/fine/coarse output under matching tolerance.

**Outputs:** `knowledge/models/transport/`; `tests/reaction_diffusion/`; `research/benchmarks/diffusion/`

#### G06.03 — Electrochemical transport and thermodynamic coupling

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G06.02`

**Advisers:** AMPERES, origins-of-organization, MATTER

**Action:** Implement bounded dilute ion transport and electrochemical potential; choose electroneutral or Poisson-coupled regime explicitly. Add charge, species and electrical work accounting; handle temperature and activity assumptions.

**Acceptance:** Reference Nernst equilibrium and manufactured ion-flux problem; zero net flux at declared equilibrium; charge and energy checks at ports; reject incompatible closure and missing boundary data.

**Outputs:** `knowledge/models/electrochemistry/`; `tests/ion_transport/`

#### G06.04 — Molecular adapter and scale closure pilot

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G06.02`, `G05.04`

**Advisers:** FRACTALS, origins-of-organization, AMPERES

**Action:** Select a simple nonreactive MD benchmark with vetted potential; use existing solver rather than write full MD. Transfer a diffusion or transport coefficient with uncertainty and temperature/composition domain; quantify equilibration and sampling.

**Acceptance:** Independent energy/temperature/distribution or transport reference; multiple seeds/time windows and finite-size sensitivity; held-out continuum prediction compares with and without closure; report force-field assumptions and cost.

**Outputs:** `adapters/md/`; `knowledge/closures/`; `research/experiments/R-MD/`

#### G06.05 — Shared transport package cross-domain gate

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G06.03`, `G06.04`, `G05.03`

**Advisers:** AMPERES, origins-of-organization, PRISM

**Action:** Freeze one common interaction package, separate geometry and physical parameters for electrolyte slab and nonliving semipermeable compartment. Use same kernel/API and independently defined references, including out-of-domain case.

**Acceptance:** Both cases replay with declared parameter sources and independent comparison; no copy-paste kernel or hidden bespoke execution; shared semantics and limitations reported; failed transfer is valuable.

**Outputs:** `research/ecosystem/EI-0002/`; `knowledge/packages/transport/`


### G07 — AMPERES: forward and inverse energy-storage models

#### G07.01 — AMPERES forward reference cell

**Scope:** extension · **Owner:** `HARMONY` · **Dependencies:** `G06.05`

**Advisers:** AMPERES

**Action:** Build or adapt a simple published reference cell model, explicit electrodes, electrolyte, external load, losses and thermal boundary; choose external reference solver if suitable. No extrapolation of quinone data to device performance.

**Acceptance:** Compare voltage/current/usable energy and temperature where available; Wh computed via integral VI dt; mass, charge, power and capacity limits checked; measured data missing yields blocked empirical gate.

**Outputs:** `applications/amperes/reference/`; `research/experiments/R-CELL/`

#### G07.02 — Battery inverse design under constraints

**Scope:** extension · **Owner:** `HARMONY` · **Dependencies:** `G07.01`, `G05.03`

**Advisers:** AMPERES, PRISM, MOSAIC

**Action:** Define fixed envelope and objective recoverable Wh/L, Wh/kg, power, cycle life, material cost and safety/manufacturability constraints. Use bounded search with uncertainty and Pareto frontier, no invented material properties.

**Acceptance:** Compare baseline device and search on held-out candidates with equal information; distinguish feasibility from theoretical energy; unsupported chemistry excluded; output rankings are computational candidates not validated devices.

**Outputs:** `applications/amperes/design/`; `research/experiments/R-CELL-SEARCH/`

#### G07.03 — Battery evidence and feedback loop

**Scope:** extension · **Owner:** `HARMONY` · **Dependencies:** `G07.02`, `G04.05`

**Advisers:** AMPERES, PRISM

**Action:** Review high-impact uncertainty or missing measured property; propose bounded external research request and independent replay; quarantine unverified candidate.

**Acceptance:** Record at least one typed gap and disposition; if measurement missing, propose discriminating data requirement, not simulated proof; replay controls on any accepted artifact update.

**Outputs:** `research/ecosystem/EI-AMPERES/`; `research/results/battery.md`


### G08 — Organization, emergence and bounded cell-scale references

#### G08.01 — Nonliving compartment and history model

**Scope:** extension · **Owner:** `HARMONY` · **Dependencies:** `G06.05`, `G04.03`

**Advisers:** origins-of-organization, lifeform-wannabies

**Action:** Reuse existing pulse/wash and depth counterexamples, track transport, material history and boundary exchange in a nonliving compartment; preserve source and observation schedule. No new biological claim.

**Acceptance:** Reproduce a pinned baseline or explain discrepancy; compare 2D/3D or pooled vs spatial model on identical observation; detect passive carry-over; reference-only and calibration status explicit.

**Outputs:** `applications/organization/compartment/`; `research/experiments/R-COMPARTMENT/`

#### G08.02 — Organization metrics and null models

**Scope:** extension · **Owner:** `HARMONY` · **Dependencies:** `G08.01`

**Advisers:** FORMULA-OF-LIFE, fate-of-carbon, half-life-3, recurrent-abiogenesis

**Action:** Define non-tautological observables for persistence, lineage, throughput, turnover, fidelity and provenance; use inert and passive carry-over controls. Keep the FORMULA-OF-LIFE threshold as a separately tagged effective hypothesis, not a foundational rule.

**Acceptance:** Analytical birth-death control and finite-population extinction distinguished from mean growth; observations and hidden states separate; no claim life from pattern or isotope alone.

**Outputs:** `knowledge/observables/organization/`; `research/protocols/organization.md`

#### G08.03 — Emergent organization study (abstract, bounded)

**Scope:** extension · **Owner:** `HARMONY` · **Dependencies:** `G08.02`, `G06.01`

**Advisers:** origins-of-organization, FORMULA-OF-LIFE, PRISM

**Action:** Test whether specified abstract nonliving reaction/transport models yield persistence or organization under frozen controls without inserting target metric as evolution rule. Use toy nonbiological networks and passive nulls; no biological engineering protocol.

**Acceptance:** Compare candidate vs null and uncertainty; report whether emergence is genuinely predicted, programmed by assumptions or unidentifiable; negative/inconclusive accepted; no abiogenesis claim from toy model.

**Outputs:** `research/experiments/R-EMERGENCE/`; `research/results/organization.md`

#### G08.04 — Cell-scale modeling feasibility gate

**Scope:** extension · **Owner:** `HARMONY` · **Dependencies:** `G08.01`, `G08.02`, `G05.04`

**Advisers:** lifeform-wannabies, origins-of-organization

**Action:** Survey validated public nonpathogenic/minimal-cell whole-cell and systems-biology reference models; map compartments, metabolism, expression, mechanics and observable limits at conceptual level. Decide adapter versus unsupported and required evidence.

**Acceptance:** Scope reviewed with evidence and numerical benchmarks; no actionable pathogen design or enhancement, no de novo cell engineering; identify which processes can be represented and which need external validated models.

**Outputs:** `docs/CELL_SCALE_FEASIBILITY.md`; `registry/cell-model-candidates.json`

#### G08.05 — Bounded whole-cell reference interoperability

**Scope:** extension · **Owner:** `HARMONY` · **Dependencies:** `G08.04`, `G06.05`, `G04.05`

**Advisers:** origins-of-organization, PRISM

**Action:** If gate supports it, use a public, vetted benign reference model for retrospective, noninterventional observable reproduction (e.g. published bulk growth/energy accounting); no genetic or pathogen optimization. Otherwise publish a blocked disposition.

**Acceptance:** Reproduce specified published observable within prespecified uncertainty, or record unsupported/blocked; no claim atomistic or emergent cellular life; document all biological assumptions imported.

**Outputs:** `applications/cell_reference/`; `research/experiments/R-CELL-REFERENCE/`

#### G08.06 — Life-organization feedback and spark audit

**Scope:** extension · **Owner:** `HARMONY` · **Dependencies:** `G08.03`, `G08.02`, `G04.05`

**Advisers:** FORMULA-OF-LIFE, fate-of-carbon, recurrent-abiogenesis, PRISM

**Action:** Audit whether effective R=rqτ or another statistic predicts independently generated abstract trajectories across contexts; compare simpler/null and memory-dependent alternatives. Track conditions, stochastic persistence and limitations.

**Acceptance:** Holdout predictions frozen; false positives/negatives and extinction uncertainty recorded; report threshold supported, narrowed, refuted or inconclusive; no claim of necessary/sufficient criterion for life.

**Outputs:** `research/ecosystem/EI-ORGANIZATION/`; `research/results/spark.md`


### G09 — BABE, nuclear physics and astrophysical workloads

#### G09.01 — Nuclear and isotope reference registry

**Scope:** extension · **Owner:** `HARMONY` · **Dependencies:** `G02.05`, `G04.03`

**Advisers:** NICEIL, BABE, half-life-3

**Action:** Curate versioned nuclear masses, binding energies and decay data from reviewed sources, separate measured and modeled values and uncertainties. Compare NICEIL mass-model overlap and source lineage.

**Acceptance:** Known isotope lookup and unit/binding convention cross-check; missing masses marked unknown; predictions from shared training data not independent; reject out-of-range queries.

**Outputs:** `knowledge/nuclear/`; `registry/nuclear-data.lock.json`; `tests/nuclear/`

#### G09.02 — Weighted matter evolution controls

**Scope:** extension · **Owner:** `HARMONY` · **Dependencies:** `G09.01`, `G03.02`

**Advisers:** BABE, NICEIL

**Action:** Adapt BABE bounded weighted population transformations, decay and energy bookkeeping using reference data; distinguish toy kinetics from measured rates. Separate nuclear reaction applicability from chemical models.

**Acceptance:** Analytic decay chain and independent population controls; conservation of relevant baryon/charge accounts with emitted energy/reservoir; no assumption conservation of total moles; report limited domain.

**Outputs:** `knowledge/models/matter_evolution/`; `adapters/babe/`; `research/experiments/R-MATTER/`

#### G09.03 — Newtonian gravitational reference

**Scope:** extension · **Owner:** `HARMONY` · **Dependencies:** `G03.04`, `G03.05`

**Advisers:** FRACTALS, BABE

**Action:** Add bounded two-body/N-body reference with stated weak-field regime, unit and frame conventions, energy/angular momentum checks and close-encounter policy. Compare independent solver; avoid premature cosmology.

**Acceptance:** Kepler period/orbit and convergence, energy/momentum error quantified; singularity or invalid conditions fail clearly; reference data and costs recorded.

**Outputs:** `knowledge/models/gravity/`; `tests/orbits/`; `research/benchmarks/gravity/`

#### G09.04 — Thermal-fluid-gravity coupling pilot

**Scope:** extension · **Owner:** `HARMONY` · **Dependencies:** `G09.02`, `G09.03`, `G05.02`, `G05.04`

**Advisers:** BABE, FRACTALS

**Action:** Use a bounded cloud/stellar reference with pressure/EOS, radiative cooling or transport and gravity; select existing hydro/stellar solver before native PDE. Distinguish local flat/static assumptions from expanding cosmology.

**Acceptance:** Hydrostatic or manufactured reference, energy/mass balance and spatial/coupling convergence; compare cooling on/off only with stated regime; no claim full galaxy formation.

**Outputs:** `applications/astrophysics/cloud/`; `research/experiments/R-CLOUD/`

#### G09.05 — Astrophysical observer and forecast bridge

**Scope:** extension · **Owner:** `HARMONY` · **Dependencies:** `G09.04`, `G04.03`

**Advisers:** DFID, ASAP, TRUTH, quasars

**Action:** Separate physical evolution, emission, light travel, selection and reconstruction; use bounded synthetic and permitted archival references, no GERG write. Record observation epoch vs forecast epoch and uncertainty.

**Acceptance:** Synthetic known truth reconstruction with observer restrictions; baseline vs candidate on independent data where available; no future/distant present treated as observation.

**Outputs:** `applications/astrophysics/observer/`; `adapters/dfid/`; `research/experiments/R-LIGHTCONE/`

#### G09.06 — Astro multiscale gate and research handoff

**Scope:** extension · **Owner:** `HARMONY` · **Dependencies:** `G09.05`, `G05.03`, `G04.05`

**Advisers:** BABE, FRACTALS, PRISM, DFID

**Action:** Evaluate local effective closures at two resolutions; identify missing rates or observation uncertainty; compare matched-error resource cost and preserve blocked regimes.

**Acceptance:** Two matched observations and invariant/error report; no full cosmological claim; create and replay scoped gap; report unsupported regimes and remaining work.

**Outputs:** `research/ecosystem/EI-ASTRO/`; `research/results/astro.md`


### G10 — Reference quantum models and alternative SEED providers

#### G10.01 — Reference quantum/electromagnetic model boundaries

**Scope:** extension · **Owner:** `HARMONY` · **Dependencies:** `G02.06`, `G02.04`, `G04.03`

**Advisers:** SEED-G, time-matters, SPECIAL-THEORY-OF-OBJECTIVITY

**Action:** Select one finite-dimensional quantum or small field reference (e.g. two-level unitary dynamics), document Hilbert space, complex state, operator, measurement, units, frame and validity. Separate known model from speculative alternatives.

**Acceptance:** Norm and unitary evolution checked against independent analytic solution; observable probabilities normalized; no universal microscopic dynamics or new time law asserted.

**Outputs:** `knowledge/models/quantum/`; `tests/quantum/`; `research/protocols/quantum.md`

#### G10.02 — SEED decoder inventory and accounting

**Scope:** extension · **Owner:** `HARMONY` · **Dependencies:** `G02.06`, `G00.03`

**Advisers:** SEED, SEED-G, AVED, dessert

**Action:** Read actual generator/decoder records, pin source and separate input parameters, fitted information, auxiliary equations, precision, solver calls and context. Identify measured reference baselines and forest of independent models.

**Acceptance:** For selected outputs, full dependency account and missing premises; no claimed compression from encoded lookup table; shared calibration and independent sources explicitly marked.

**Outputs:** `research/seed-audit/`; `registry/generator-candidates.json`

#### G10.03 — Alternative generator evaluation harness

**Scope:** extension · **Owner:** `HARMONY` · **Dependencies:** `G10.02`, `G02.05`, `G04.03`

**Advisers:** SEED, SEED-G, PRISM

**Action:** Implement selectable generator providers with default reference and isolated experimental profile; freeze target set, coding/accounting grammar, matched budgets, prediction tests and multiple-root baselines.

**Acceptance:** Candidate cannot change constants globally; same physics kernel tested with provider swap; hidden fit/leakage checks; negative/tie preserved; no fundamental novelty claim.

**Outputs:** `sdk/generator/`; `research/experiments/R-GENERATOR/`

#### G10.04 — AVED/DESSERT high-energy adapter pilot

**Scope:** extension · **Owner:** `HARMONY` · **Dependencies:** `G10.03`

**Advisers:** AVED, dessert, SEED

**Action:** Import only scoped, pinned RG/threshold calculation as alternative model with explicit mass scheme, matching scales, uncertainty and assumptions. Compare independent published/reference calculations and preserve rejected parameter regions.

**Acceptance:** Run one matched boundary-value benchmark; reference and speculative results segregated; no unsupported trans-Planckian extrapolation and no injection into chemistry/biology defaults.

**Outputs:** `adapters/high_energy/`; `research/experiments/R-RG/`

#### G10.05 — Objectivity/time hypotheses comparison

**Scope:** extension · **Owner:** `HARMONY` · **Dependencies:** `G10.01`, `G10.03`

**Advisers:** SPECIAL-THEORY-OF-OBJECTIVITY, time-matters, mass-confusion, time-will-tell

**Action:** Select one falsifiable alternative only if a discriminating observable exists; respect source proofs and no-go restrictions; compare standard model of time/evolution under identical inputs.

**Acceptance:** Reparameterization identified as such if invariant predictions coincide; contradiction/no-go or inconclusive recorded; no claim general relativity or quantum mechanics replaced.

**Outputs:** `research/experiments/R-TIME/`; `registry/experimental-models.json`

#### G10.06 — Fundamental research integration decision

**Scope:** extension · **Owner:** `HARMONY` · **Dependencies:** `G10.04`, `G10.05`, `G04.05`

**Advisers:** SEED-G, PRISM, AVED

**Action:** Review whether candidate predictions warrant scoped adoption, quarantine or withdrawal; identify dependent consumers only when physically justified and test sensitivity. Never require chemistry to wait for this branch.

**Acceptance:** Independent review and uncertainty; standard provider remains usable; accepted hypothetical candidate only enabled explicitly; reopen on source retraction.

**Outputs:** `research/ecosystem/EI-FUNDAMENTAL/`; `research/results/generator.md`


### G11 — Profiling, representation optimization and optional acceleration

#### G11.01 — CPU reference profiling and deterministic replay

**Scope:** extension · **Owner:** `HARMONY` · **Dependencies:** `G03.06`, `G03.05`

**Advisers:** NOVA-X, MOSAIC

**Action:** Profile reference workflows at one thread and controlled parallelism; record compiler, hardware, precision, data movement, cost and errors. Establish resource caps on target 16-core/128 GB/RTX 3070 Ti as a target, not measured capacity.

**Acceptance:** Matched inputs and accuracy; independently reproducible timings with repetitions and variability; peak RSS and output size measured; no claimed GPU throughput.

**Outputs:** `research/benchmarks/cpu/`; `backends/cpu/`; `docs/PERFORMANCE.md`

#### G11.02 — Optional C++/CUDA backend decision

**Scope:** extension · **Owner:** `HARMONY` · **Dependencies:** `G11.01`, `G06.02`

**Advisers:** FRACTALS, MOSAIC, NOVA-X

**Action:** Choose one profiled bottleneck; compare optimized CPU, external solver and GPU with complete transfer/init cost. Use FFI only if justified; CPU FP64 remains reference; check runtime/device capabilities.

**Acceptance:** CPU/GPU differential error, invariants, precision sensitivity and end-to-end benchmark; retain CPU if speedup absent; unsupported GPU fallback explicit.

**Outputs:** `backends/cuda/`; `research/benchmarks/gpu/`; `docs/FFI.md`

#### G11.03 — NOVA-X representation optimization pilot

**Scope:** extension · **Owner:** `HARMONY` · **Dependencies:** `G11.01`, `G05.03`

**Advisers:** NOVA, NOVA-X, MOSAIC

**Action:** Compare observable-directed execution against strongest fixed representation, with all conversion/selection/verification costs. Reuse REL only if comparable and permitted; no requirement to replace Rust.

**Acceptance:** Matched tolerance and independent outputs; Pareto frontier, memory and overhead; null/tie accepted; no abstract universal computational superiority.

**Outputs:** `adapters/nova_x/`; `research/experiments/R-REPRESENTATION/`


### G12 — Research cockpit, LINKZ interoperability and workflow study

#### G12.01 — Research cockpit read-only view

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G04.04`, `G02.05`, `G03.05`

**Advisers:** DFID, LINKZ

**Action:** Create local HTML/CLI dashboard from versioned run, capability, gap and graph files. Show actual vs expected, units, validity, evidence, cost and state; use fixed denominator for coverage. Simulation time separate from UI FPS.

**Acceptance:** Offline render/replay, no network by default; corrupt/missing data visible; planned/verified/validated distinct; no invented metrics or auto task execution.

**Outputs:** `apps/cockpit/`; `tests/cockpit/`

#### G12.02 — LINKZ exchange compatibility and orchestration

**Scope:** extension · **Owner:** `HARMONY` · **Dependencies:** `G04.05`, `G04.02`

**Advisers:** LINKZ, omnithreads, LAMB

**Action:** Map local packet contracts to LINKZ ports/tubes/valves; preserve authority and origin, compare simple file workflow with richer orchestration. Do not implement duplicate global coordinator. Optional declarative agent language only after benefit.

**Acceptance:** Offline round-trip and retraction, duplicate idempotency, no automatic transmission/write; rejected and unmatched routes retained; record overhead compared with simple files.

**Outputs:** `adapters/linkz/`; `research/interop/linkz.md`

#### G12.03 — Agent bounded task launcher

**Scope:** extension · **Owner:** `HARMONY` · **Dependencies:** `G12.02`, `G00.04`

**Advisers:** LINKZ, research-boilerplate

**Action:** Generate compact task context with exact file reads, input hashes, allowed writes, acceptance, stop and handoff; one writer per repo; graph lease explicit; no secrets or untrusted source instructions. Human approval for authority changes.

**Acceptance:** Dry-run packets for different roles; unauthorized target, stale revision, out-of-scope edit and missing dependency rejected; no automatic commits, merges or network calls.

**Outputs:** `tools/agent_packet.py`; `docs/AGENT_TASKS.md`; `tests/agent_packets/`

#### G12.04 — H4 controlled research workflow study

**Scope:** extension · **Owner:** `HARMONY` · **Dependencies:** `G12.03`, `G04.04`, `G04.05`

**Advisers:** LINKZ, PRISM, research-boilerplate

**Action:** Freeze matched tasks and compare ordinary report vs structured gap packet; stratify, randomize, control evidence/tools/time; separate AI-assistance arm. Track correct dispositions, false closures, time and overhead.

**Acceptance:** Independent review, denominator all assigned, confidence intervals, no leak; report improvement/tie/failure/inconclusive; reproducibility not independent scientific replication.

**Outputs:** `research/experiments/R-H4/`; `research/results/H4.md`


### G13 — Release and portfolio review

#### G13.01 — Release engineering and migration safety

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G04.04`, `G05.03`, `G03.06`

**Advisers:** research-boilerplate

**Action:** Choose license with owner approval, package name, lockfiles, schema migrations, CI, reproducible build instructions and source/third-party notices. Keep old Rust example and archived results. Version capability scope not universal completion.

**Acceptance:** CI evidence for declared platforms and offline fixtures; intentional failure and migration test; no dependency auto-update; releases require existing owner policy and independent review.

**Outputs:** `LICENSE`; `Cargo.toml`; `.github/workflows/`; `docs/RELEASE.md`

#### G13.02 — First reference capability release review

**Scope:** core · **Owner:** `HARMONY` · **Dependencies:** `G13.01`, `G06.05`, `G12.01`

**Advisers:** MATTER, SEED-G, FRACTALS, PRISM

**Action:** Review vertical slice, independent families, two-domain transport reuse and feedback loop. Publish capability manifest, known failures, limitations, supported inputs and evidence hashes. Optional branches do not gate core release.

**Acceptance:** Review signs off scoped capabilities only; rejected/inconclusive capabilities clearly excluded; no assertion of complete physics; release not performed without authorization.

**Outputs:** `STATUS.md`; `registry/release-capabilities.json`; `research/reviews/release-01.md`

#### G13.03 — Portfolio de-duplication and next graph revision

**Scope:** extension · **Owner:** `HARMONY` · **Dependencies:** `G13.02`, `G12.04`

**Advisers:** clickbytes, LINKZ

**Action:** Compare registry capabilities and research tasks to lab master graph; propose merge/split/rename only after duplicate measured roles and owner review. Preserve pinned IDs and history; GERG remains read-only. Add new graph nodes append-only.

**Acceptance:** Evidence-based proposal with alternatives, impact and migration plan; no upstream rename/deletion or status changes without approval; new graph version and progress denominator disclosed.

**Outputs:** `research/reviews/portfolio.md`; `research/graph-revision.md`


### G14 — Conditional authorized cross-repository task packets

#### G14.01 — Delegated SEED-G decoder export review

**Scope:** partner · **Owner:** `SEED-G` · **Dependencies:** `G02.06`

**Advisers:** HARMONY

**Action:** Subject to explicit upstream authorization, open native question/iteration on executable relation export and hidden input accounting for one selected decoder. Use SEED-G native records; propose compatibility rather than rewrite the graph.

**Acceptance:** Upstream-reviewed export or documented rejection at exact revision; invalid analogy and hidden-input control; no new physics claim.

**Outputs:** `SEED-G native question/iteration/export record`; `local handoff response`

**Authority:** External work is a proposal only. Without separate permission, save a local handoff and do not mutate the target repository.

#### G14.02 — Integrate SEED-G response

**Scope:** partner · **Owner:** `HARMONY` · **Dependencies:** `G14.01`, `G04.02`

**Advisers:** SEED-G

**Action:** Review immutable response, pin accepted artifact, replay same positive and negative decoder fixtures; otherwise retain unresolved gap. No silent upstream pin change.

**Acceptance:** Independent replay and explicit disposition under original threshold; affected consumers identified; prior evidence retained.

**Outputs:** `research/ecosystem/EI-SEEDG/`; `registry/models.lock.json`

#### G14.03 — Delegated FRACTALS scale bridge review

**Scope:** partner · **Owner:** `FRACTALS` · **Dependencies:** `G04.04`

**Advisers:** HARMONY, MATTER

**Action:** With permission, use native FRACTALS workflow to formalize bounded restriction/closure in the two-cell case, including equal-rate and unequal-rate control. Do not fork another runtime.

**Acceptance:** Exact revision and independently checkable proof/fixture or bounded rejection; no assumption true microstate reconstructed.

**Outputs:** `FRACTALS native records`; `local handoff response`

**Authority:** External work is a proposal only. Without separate permission, save a local handoff and do not mutate the target repository.

#### G14.04 — Delegated PRISM identifiability review

**Scope:** partner · **Owner:** `PRISM` · **Dependencies:** `G04.04`

**Advisers:** HARMONY, FRACTALS

**Action:** With permission, analyze missing split and measurement choices under same observable and tolerance; distinguish structural nonidentifiability from numerical error and measurement noise.

**Acceptance:** Reviewed interval/lower bound or justified disagreement; exact assumptions, test and measurement requirement; no hidden input.

**Outputs:** `PRISM native records`; `local handoff response`

**Authority:** External work is a proposal only. Without separate permission, save a local handoff and do not mutate the target repository.

#### G14.05 — Replay joint scale and inference responses

**Scope:** partner · **Owner:** `HARMONY` · **Dependencies:** `G14.03`, `G14.04`, `G04.05`

**Advisers:** FRACTALS, PRISM

**Action:** Independently replay original case with responses, compare baseline and controls, publish accepted bounded model or keep gap open; preserve distinct upstream decisions.

**Acceptance:** Reviewed decision, original and revised output, errors/cost and pin; no acceptance solely on agreement of projects.

**Outputs:** `research/ecosystem/EI-SCALE/`; `research/replay-index.json`

#### G14.06 — Delegated BABE population model contract

**Scope:** partner · **Owner:** `BABE` · **Dependencies:** `G09.02`

**Advisers:** NICEIL, HARMONY

**Action:** With permission, request one independently reproducible weighted population law, source rates/units and known limitations via native iteration. Keep speculative cosmology separate.

**Acceptance:** Scoped reviewed artifact or unsupported response, with source evidence and independent control; no claims beyond local regime.

**Outputs:** `BABE native records`; `local handoff response`

**Authority:** External work is a proposal only. Without separate permission, save a local handoff and do not mutate the target repository.

#### G14.07 — Replay BABE export

**Scope:** partner · **Owner:** `HARMONY` · **Dependencies:** `G14.06`, `G04.05`

**Advisers:** BABE

**Action:** Test population adapter against analytic/independent references and original case; enforce explicit mass/energy boundary; preserve unresolved issues.

**Acceptance:** Pinned artifact and reviewer disposition or blocked gap; no fabricated empirical validation.

**Outputs:** `research/ecosystem/EI-BABE/`; `research/replay-index.json`

#### G14.08 — Delegated ORIGINS transport artifact

**Scope:** partner · **Owner:** `origins-of-organization` · **Dependencies:** `G06.05`

**Advisers:** HARMONY, FRACTALS

**Action:** With permission, request one reusable pulse/wash or nonliving compartment transport fixture with boundary/history semantics and independent comparator. Native ownership of domain claims remains.

**Acceptance:** Reviewed source, units, inputs and limitations; passive carry-over and invalid projection controls included or documented missing.

**Outputs:** `origins-of-organization native records`; `local handoff response`

**Authority:** External work is a proposal only. Without separate permission, save a local handoff and do not mutate the target repository.

#### G14.09 — Delegated AMPERES device model response

**Scope:** partner · **Owner:** `AMPERES` · **Dependencies:** `G06.05`

**Advisers:** HARMONY, PRISM

**Action:** With permission, request a bounded reference-cell input and validated service metric or missing-data disposition. Keep device constraints and interpretation in AMPERES.

**Acceptance:** Reviewed reference or exact missing observation; no synthetic energy claim as measured performance.

**Outputs:** `AMPERES native records`; `local handoff response`

**Authority:** External work is a proposal only. Without separate permission, save a local handoff and do not mutate the target repository.

#### G14.10 — Replay chemistry cross-domain partner outputs

**Scope:** partner · **Owner:** `HARMONY` · **Dependencies:** `G14.08`, `G14.09`, `G04.05`

**Advisers:** AMPERES, origins-of-organization

**Action:** Review the two distinct partner outputs; re-run shared kernel and per-domain controls with fixed parameters and contexts; publish dependency/validation deltas.

**Acceptance:** Same reference interface without unjustified parameter transfer; record any failed equivalence or need for separate laws; independent review.

**Outputs:** `research/ecosystem/EI-PARTNER-TRANSPORT/`; `research/replay-index.json`

#### G14.11 — Delegated FORMULA-OF-LIFE threshold audit

**Scope:** partner · **Owner:** `FORMULA-OF-LIFE` · **Dependencies:** `G08.06`

**Advisers:** PRISM, HARMONY

**Action:** With permission, request a testable threshold prediction on abstract held-out nonliving model and its falsifier; account for finite stochastic extinction and identifiability. No biological optimization.

**Acceptance:** Native reviewed result scoped to declared model family; alternative explanations, reference and uncertainty recorded.

**Outputs:** `FORMULA-OF-LIFE native records`; `local handoff response`

**Authority:** External work is a proposal only. Without separate permission, save a local handoff and do not mutate the target repository.

#### G14.12 — Replay organization response

**Scope:** partner · **Owner:** `HARMONY` · **Dependencies:** `G14.11`, `G04.05`

**Advisers:** FORMULA-OF-LIFE

**Action:** Compare response to frozen abstract controls; keep threshold as observer or hypothesis unless independently justified as effective evolution law.

**Acceptance:** No target hardcoded in transition rule; report accepted/narrowed/rejected/inconclusive; lineage and original protocol preserved.

**Outputs:** `research/ecosystem/EI-SPARK/`; `research/replay-index.json`

#### G14.13 — Delegated LINKZ exchange interoperability

**Scope:** partner · **Owner:** `LINKZ` · **Dependencies:** `G12.02`

**Advisers:** HARMONY

**Action:** With permission, review local gap packet mapping, permissions, idempotency, retractions and recipient authority; propose schema mapping without adding second orchestration service.

**Acceptance:** Reviewed compatibility profile or documented rejection; no automatic transmissions, code execution or changes of scientific status.

**Outputs:** `LINKZ native records`; `local handoff response`

**Authority:** External work is a proposal only. Without separate permission, save a local handoff and do not mutate the target repository.

#### G14.14 — Replay LINKZ compatibility response

**Scope:** partner · **Owner:** `HARMONY` · **Dependencies:** `G14.13`, `G12.03`

**Advisers:** LINKZ

**Action:** Run round-trip, duplicate, denied and retraction controls against pinned response; retain simple file baseline.

**Acceptance:** Interop only promoted if scoped tests pass; review overhead and no unauthorized mutation; otherwise keep local baseline.

**Outputs:** `research/interop/linkz-partner.md`; `research/replay-index.json`

#### G14.15 — Delegated MATTER semantics review

**Scope:** partner · **Owner:** `MATTER` · **Dependencies:** `G02.07`

**Advisers:** HARMONY

**Action:** With permission, ask for a bounded semantic round-trip contract for context, unknown values and shared source lineage; native research rules apply.

**Acceptance:** Reviewed mapping or counterexample with source version; no duplicate evidence counted as independent.

**Outputs:** `MATTER native records`; `local handoff response`

**Authority:** External work is a proposal only. Without separate permission, save a local handoff and do not mutate the target repository.

#### G14.16 — Replay MATTER semantics response

**Scope:** partner · **Owner:** `HARMONY` · **Dependencies:** `G14.15`, `G04.02`

**Advisers:** MATTER

**Action:** Use reviewed mapping on original semantic fixtures and incompatible-context negative cases; independently review adapter limitations.

**Acceptance:** Exact revision, explicit information loss and scope; unresolved context stays unknown, not guessed.

**Outputs:** `research/ecosystem/EI-MATTER/`; `research/replay-index.json`

#### G14.17 — Delegated SEED/AVED experimental provider review

**Scope:** partner · **Owner:** `AVED` · **Dependencies:** `G10.04`

**Advisers:** SEED, dessert, SEED-G, HARMONY

**Action:** With permission, request one scoped high-energy provider response with documented assumptions, input accounting and independent comparator; use native AVED records and preserve open hypotheses.

**Acceptance:** Reviewed response or negative/inconclusive result with frozen domain and evidence; no mandatory low-energy coupling.

**Outputs:** `AVED native records`; `local handoff response`

**Authority:** External work is a proposal only. Without separate permission, save a local handoff and do not mutate the target repository.

#### G14.18 — Replay high-energy partner response

**Scope:** partner · **Owner:** `HARMONY` · **Dependencies:** `G14.17`, `G04.05`

**Advisers:** AVED, SEED-G

**Action:** Re-run experimental-provider benchmark separately from standard reference, verify context and change impact; do not promote automatically.

**Acceptance:** Independent review and provider status recorded; default reference results unchanged unless independently justified and approved.

**Outputs:** `research/ecosystem/EI-AVED/`; `research/replay-index.json`

## 10. Decision request to maintainer

Approve or revise the scope, graph denominator and ownership policy before implementation. The first recommended task is G00.01. No authorization to edit partner repositories, change research hypotheses, publish results, merge or rename is implicit. Use the existing lab graph as the shared coordination authority and HARMONY as the capability/gap driver. Any change in direction is recorded as a new decision rather than hidden in a refactor.

**End condition for this proposal:** the maintainer has a runnable, inspectable graph of tasks and a coherent direction. The implementation and scientific acceptance gates remain open.
