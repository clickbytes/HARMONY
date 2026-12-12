# R-H1 · Frozen representation pilot

**G03.06**, graph 0.2-proposed, 12 December 2026 at 21:59 UTC. HARMONY main `22420029a011c6ce71e35ffe694a1924f7cb1bca`, tree `80a5e66cb8d022bf59491be2003dbc2441b39bf5`. Local lease by Codex (/root). Independent implementation reviewer /root/review_baseline, scientific controls /root/review_numeric. /root/review_scope checked prerequisites and the two-path map addition from `77ac25a4218886663aa743c09416b18c18c892493546285b2ec8c63405b6314e`. Stop at review, irreproducible reference, compromised freeze, blocked prerequisite or 23:40 UTC. No upstream or release work. Only research/experiments/R-H1, research/results/H1.md and the local task records.

## Question and prediction

Can one finite representation and one executable run the five assigned model classes with unchanged semantics, explicit local laws and independent accuracy checks? A shell that merely calls five solvers fails. So does one successful representation repaired after seeing evaluation data. This is a feasibility pilot for [H1](../../../HYPOTHESIS.md). These model classes are publicly known. Existing examples are development controls. New parameter combinations exercise transfer inside the classes. Neither set tests an unseen model class, empirical accuracy, H2, H3 or H4.

## Vocabulary fixed before authoring the model adapters

Use a private Rust experiment. Keep the existing production models intact. A model has named state slots with units and an initial state, a declared relation and mechanism, a laboratory clock with integer ticks per second, horizon and observation stride, a finite projection to named readings and unit-bearing residuals with absolute limits. Serialize every observed slot, time, derived reading, residual, operation count and event order. Default numerical representation is binary64. Counts are unsigned integers. Use one sample loop, common checks, stopping, reporting and replay. No untyped expression language. No external solvers in the candidate.

- **Continuous.** A pure law evaluates a derivative vector at one time and state. Four evaluations per tick with the [classical fourth-order Runge–Kutta method](https://fncbook.com/rk/). A flux integral is an ordinary state slot. Derivatives and time use seconds. Use identical stage and sampling semantics for all continuous systems.
- **Algebraic.** One instantaneous scalar linear relation with positive finite coefficient and finite right side. The runner solves for the scalar. A single time-zero observation. No transient claim.
- **Discrete.** Integer state, priority-ordered calendar, signed event code. Lower priority number runs first. Equal timestamp and priority is an error. For each event, allow exactly one application of a pure state transition, including local capacity checks. Sample after all events at a tick. Record each ordered transition.
- **Adapter work allowed.** Convert specified units, assign slots and constants, define instantaneous derivatives or a one-event transition, give the two coefficients of an algebraic relation, project instantaneous readings and expose invariant residuals. Use only declared parameters, current state and physical time. No integration, solving, table lookup of answers, event sorting, acquisition of outside data or reference calls inside an adapter. Count adapter code and conversions separately. Disclose any extra vocabulary, work in caller code, hidden parameters or external evaluation. Separate compilation and actual execution costs.

## Scope of reuse

Existing [pair solver](../../../src/exchange.rs), [three-store solver](../../../crates/harmony-solvers/src/lib.rs), [event calendar](../../../crates/harmony-runtime/src/lib.rs), [spring](../../../knowledge/models/mechanics/src/lib.rs) and [steady network](../../../knowledge/models/electrical/src/lib.rs) already answer their own cases. Their public calls hide their update loops or restrict the state to one physical family. Dispatching those calls would test orchestration. Use the existing [interaction law](../../../crates/harmony-core/src/lib.rs) for exchange and transport. Generalize the G03.02 fixed-step update inside this experiment only. Keep the G03.03 simultaneous-event convention and G03.04 signed observations. G03.05 informs work limits. Keep SEED-G and MATTER lessons on explicit assumptions, shared ancestry and unit context. Neither adapter is a solver. No new partner input needed.

## Precommitment and decision

1. Hash the domain-independent engine and this protocol before constructing the additional parameter cases. Freeze a second file with all input cases, observation times, units, analytic references, thresholds, matched simpler scripts, rejection controls and exact commands **before any scientific execution**. Commit both records with their digests. The only preliminary execution allowed is package resolution, compilation, formatting and structural review. No tuning on evaluation data.
2. Five classes are closed exchange, open transport, harmonic oscillator, series circuit and capacity-one queue. Include both queue orders. At least one new case per class. Retain all assignments. No calibration, randomness, missing fitted quantities or automatic retries with changed parameters. Do not count chemical and thermal interpretations twice. Run the same release binary from two separate consuming directories and require identical output bytes in this environment.
3. For each assignment compare every scheduled observable against an independent method and a simpler domain-specific implementation. Include refinement and adversarial controls. Primary endpoint is the count of classes passing all assigned cases, including all structural gates. Report named times and worst errors, signed balances, phase, simultaneous order, CPU cost, code responsibilities and limitations. No point or cost credit for wrapping another solver.
4. Support within this pilot requires 5/5, no required extension, every accuracy and replay gate and independent review. An unsupported assigned operation or failed accuracy gate under correct controls counts against the pilot. Preserve the passing subset. Broken instruments, unclear independence or a compromised freeze prevent a positive decision. A tie, bounded negative result or inconclusive disposition remains reportable. Keep the general hypothesis open. Another model class requires a new comparison.
5. CPU only. Offline Cargo with two jobs. At most 120 s and 2 GiB sampled process-tree RSS per command, 32,768 integration ticks, 64 events, 512 observed frames and 1 MiB emitted per candidate call. Include failures, parsing, output and verification. Use wall time and exact structural work. No hardware ranking. Retain experiment, independent scripts, complete local measurement ledger, machine-readable results, human discussion, review and next bounded question.

## Input identity

HARMONY source, specification and review SHA-256 with LF endings. All local fixtures are synthetic.

```text
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
58820065ed6d2c94226e0d42c0854c2378794227fde0eaffacd62ba80769e97f  research/task-state.json
3adf341e6827f419c5485b05d28f9c894d59143920dd9aa8f9fea2267607b43a  research/authority.json
db94bf4489788072b8d7a49799859736ed4166919ae9d4025264f38d3567f654  HYPOTHESIS.md
e6e8e8b61b6c8bb5e6f2ec0b55f718fa564dcad96417aa09585cb50235bac3bd  docs/EXPERIMENTS.md
3132c57b27e9d540d6157467ce1d87db76365836806ae6a6a6ecb7dcc9a61a7f  docs/PROTOCOL.md
6074bc820ee740f9d4499328d1e47b23ad95658f45804bc1991eaadee873ff17  docs/MATHEMATICAL_FOUNDATION.md
9a92c0ad8c33b7077e26648c287ca6de4a329caaa35d465dc9e5111d4806e89a  docs/MODEL_CONTRACT.md
2bb86b63d14a1fbb56065891891bd691169d3c9a47b1752e631d5287d6d19a83  docs/INTERACTIONS.md
06ef012d7e5e2c5f0d21201029b454323fe25cb7eb9cd2d996c826f969e5690a  docs/VALIDATION.md
0dfd1e630a584ef0b3db38a0d6814aa24945df6da669f2a5ad07ee371d4ca4d2  docs/RESEARCH_STRATEGY.md
82b2fff7eb948d596a47654029d27ebf6c34f4ff2fc31a5c449ac036e1b8afdc  docs/ECOSYSTEM_MAP.md
d674affca0abfd9d493bfbfac58442060b8a239e7a657d0d6586e5567278ab3b  docs/KNOWLEDGE_CONTRACT.md
a7b596731442322cc85993615b75d4645b41ce2512db92467048d1a8af340290  docs/ECOSYSTEM_PROTOCOL.md
dccf71c009bd3850a6b77cf0c1ed37a9215dfc330124f36626e3740861ab6bc2  research/reviews/G03.04.md
ae0a681330231506acb348896bde153e251b3db539fe1f93ce35b0c508d9a648  research/reviews/G03.05.md
f83b25664b20f6c881d75c41a4c319704557b3e1f867b1104832b32801081561  research/reviews/G02.06.md
6b9e21151506f3e5a67e442d87fa53eda7727e3212295c27b7d4bdedbf8d2440  research/reviews/G02.07.md
142385019dc86bc640ef9bea7ec79d99a7bdddcb9d065bdbb5404e00ab5bf393  research/protocols/exchange.md
1cd3ba3b0dc4ca3bc8048cf51912feda5939bb153a3222bab2c0be073d94e473  research/protocols/network.md
65282ccc56e36342e45b21e3d3e0a925703399934ff69631e4f8a0ca2433592b  research/protocols/events.md
3e122f4b471f0331211a0ba3ec62ae26fa585b46b473804ef878b1416adb2043  research/protocols/families.md
70228121fa69488de10d50cf9befab5297580ca12d0a423f0df387b027e56ca5  src/exchange.rs
c537b3c6d6511e2d644d1f2f304bf6bb064b83f48ef85c38397bd46b1c114fae  crates/harmony-solvers/src/lib.rs
2e5cf3bae4cb2d6c724792caab0f6343db8aa74bde70899181c7a15e6aa78186  crates/harmony-runtime/src/queue.rs
1964561e74fcb22ea6503764db9764f6dd4355543365a44f053bb5b9bca2e9eb  crates/harmony-runtime/src/lib.rs
bc3e313b1cab28e41119396547ecb9de33248ac503c10533ee09a37f22eba490  knowledge/models/mechanics/src/lib.rs
fec873f9f628e662d03f3355566ab161b97be36bc94cb7adc9ab962bd22ac6dc  knowledge/models/electrical/src/lib.rs
5a93e6527fcd37eaeca9c057a7ae6afa08688270b9c348c82d1fcfe26e26a40d  crates/harmony-core/src/lib.rs
59dd6ff0b3db3818b1f62486e7b0dfcce6291acea0a50ab321ddedd36886c2da  crates/harmony-composer/src/lib.rs
fa5fd8176d73e7c1bbafaaea9aa4311a64233548c2f8ae4ecf82a2cf06fff634  knowledge/models/networks/ramp.json
a2fa63b6210017adb74e7869089ca406f12079cdf26a297f3d4283f5ff64ad06  knowledge/models/queue/departure-first.json
2bffcceb3258e6ccaf94e27555cf6dd476dfb62fe6b72fd978bfe094bd74c6ec  knowledge/models/queue/arrival-first.json
eb6810d4f1207e5ee33d2268cbe1d6af753ad9e16d96cec9ef873d94ff288c3e  knowledge/models/mechanics/displaced.json
cba0180364826bc1b08915c6167897d7bd5226da7bda32a4a4c45de727fc22ae  knowledge/models/electrical/divider.json
301b19f7a0b17a4f6b36c3cc2fc49ec6446e47746eab62a919c289960f842e75  docs/spec/thermal.json
b7593c1a9311bb79f3433b7f8c9624c8ba2b6758a006ae3db9f262ee5220c77a  adapters/matter/__init__.py
b862dfe66ccd66009025c9ba5815aaae8d59bb3112e55286d953746daf5ef51a  adapters/seed_g/__init__.py
6bfee2eaa47ff27a611c27ddf4b0974a5e30af6a197332a11dabd4a0f4d7e2e1  crates/harmony-runtime/budget/src/engine.rs
d6159de85b5622f2994ec380f00498291296e9dfd10504040ee602ca8e0ee218  crates/harmony-solvers/src/input.rs
```
