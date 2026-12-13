# HARMONY status · 13 December 2026

## Reviewed local implementation

Branch main, graph `0.2-proposed`. The [initial cycle](research/iterations/2026-12-12.md) started at `b4123c6`. The [registry iteration](research/iterations/2026-12-12-G02.05.md) started at `7b6a947`. See [the individual reviews](research/reviews/) for corrections, numerical controls, evidence and limits.

| Scope | Accepted | Frozen total | Meaning |
|---|---:|---:|---|
| Core | 36 | 38 | G00.01–04, G01.01–04, G02.01–07, G03.01–06, G04.01–05, G05.01–04, G06.01–05 and G12.01, engineering only |
| Extension | 11 | 28 | G07.01–03, G09.03, G10.01–06 and G11.01, engineering only |
| Partner | 0 | 18 | No upstream modification or permission |

The [reviewed state](research/task-state.json) replays against [task events](research/task-events.jsonl) and the original graph of 84 tasks and 166 edges. Records reflect independent technical agent reviews. No H1–H4 claim is accepted. No publication or empirical validation is implied.

**Active engineering extension** — [G15.01](research/reviews/G15.01.md) connects the network solver to the CLI. [G15.02](research/reviews/G15.02.md) adds two processes with a shared transfer ledger. The [joint replay](research/coordination/ACTIVE.md) now records 13 of 30 extension tasks, 36 of 38 core tasks and 0 of 18 partner tasks accepted. The frozen table above and cockpit retain the original graph. G15.03 and G15.05 have accepted prerequisites and require scope review.

### Working capabilities

- [Open the research cockpit](apps/cockpit/index.html) locally. Use [the reader](apps/cockpit/README.md) to check current inputs and regenerate a view from the reviewed ledger. The HTML export reflects its generation time.
- [Discharge at fixed current or power](applications/amperes/reference/README.md) reproduces six uniform-particle cases. [Resolving diffusion](research/evidence/G07.01/cell.html) changes sampled voltage by more than 10 mV in every loaded comparison. Matched independent measurements remain missing.
- [Search the M50 service grid](research/evidence/G07.02/design.html) for energy and power tradeoffs. The [published forecast](research/experiments/R-CELL-SEARCH/prediction.md) selected the same 9 W policy as direct held-out enumeration. No policy qualifies for a physical device.
- [Compare the measured traces](research/evidence/G07.03/evidence.html) and inspect [GAP-0004](research/results/battery.md). Three M50 cells supply constant-current observations. The separate 9 W thermal decision stays unverified.
- [Compare the two spin preparations](research/evidence/G10.01/phase.html) across three measurement axes. The finest time step passed all 35 cases. Coarser steps conserve probability yet miss the phase in 21 cases per resolution. [Reproduce the grid](tests/quantum/README.md).
- [Trace 11 decoder outputs](research/seed-audit/README.md) to their supplied measurements and selection data. Two short expressions retain the target α through their selection history. Both remain isolated.
- [Switch the hydrogen inputs](research/evidence/G10.03/measure.html) and add a radius measurement. A route using the Rydberg scale passes all 65 energy tests but only 33 joint checks. [Replay the forecast](research/experiments/R-GENERATOR/README.md).
- [Compare the two shifts in heavy-quark matching](research/evidence/G10.04/mass.html) or [replay the comparison with CRunDec](research/experiments/R-RG/README.md).
- [Test the clocks](research/evidence/G10.05/clocks.html) or [replay the finite-precision comparison](research/experiments/R-TIME/README.md).
- [Check the fundamental research decision](research/results/generator.md) or [preview retractions](research/ecosystem/EI-FUNDAMENTAL/README.md).
- [Compare the computed and analytic orbits](research/benchmarks/gravity/orbits.html) or [replay the three checks](tests/orbits/README.md).
- [Compare the measured CPU batches](docs/PERFORMANCE.md) or [verify the archived trials](research/benchmarks/cpu/README.md).
- Run [the CLI](docs/CLI.md) to validate, simulate and verify a single closed reversible pair. A verified run requires the exact binary and platform. The CPU reference rejects inputs outside its numerical contract. CLI execution and publication were tested on Windows. The non-Windows publication path received source inspection.
- [Open the offline report](research/runs/report.html) in a browser. Two synthetic scenarios share one law. The [consumer audit](examples/exchange/README.md) checks both traces without the original executable. It cannot authenticate provenance.
- Check two pinned [knowledge candidates](docs/KNOWLEDGE_CONTRACT.md), look up seven [constants](knowledge/constants/README.md) offline and use [two typed Rust mappings](sdk/decoder/README.md). These are separate local tools. Unknown covariance blocks joint uncertainty propagation.
- [Static references](knowledge/decoders/reference/README.md) include hydrogen, reduced mass, 1D diffusion, eV/J and thermal conversion. The ground-state model falls about 0.000147336 eV below [NIST's hydrogen value](https://physics.nist.gov/cgi-bin/Elements/elInfo.pl?element=1). [NIST marks the reference](https://physics.nist.gov/PhysRefData/ASD/Html/iehelp.html) as outside evaluated experimental data. No inference about new physics follows.

- The [offline resolver](crates/harmony-registry/README.md) checks exact versions, all selected inputs and evidence, and explains unsuccessful choices for three targets. [Independent review](research/reviews/G02.05.md) confirmed 11 registry tests per profile and 260 process checks, including 146 expected failures. The previous missing-evidence defect and its correction are retained.

- [Compose two processes](docs/COMPOSITION.md) on a closed pair with shared accounting. Both earlier scenarios and one metered example passed 93 numerical checks of sampled states. The [review](research/reviews/G03.01.md) found and resolved a rounding defect near depletion. The corrected engine can decline valid near-boundary inputs. See the [iteration log](research/iterations/2026-12-12-G03.01.md). [Use the main CLI](docs/COMPOSITION_CLI.md) to reproduce the three cases.

- [Local research records](research/gaps/README.md) distinguish a numerical accuracy limit from a corrected schema defect. Both remain triaged. The [registry review](research/reviews/G04.01.md) covers the event lifecycle and the local evidence controls.
- [Delayed observations](tests/observability/README.md) distinguish three preparations when the A channel first arrives at 7 s. Total-only messages remain identical. [Five uncertainty sources](research/uncertainty.md) stay separate.
- [Scheduled events](knowledge/models/queue/README.md) include an integer queue and a forced pair. [Replay both orders and the cutoff](research/evidence/G03.03/events.html) between regular samples. Some exact depletion and sensitive crossings are refused.
- [Spring and circuit checks](tests/families/README.md) compare peak phase and energy errors across six resolutions and verify a steady two-resistor circuit. Both springs meet the targets at 256 steps/s. A separate 4 rad/s case misses both targets. [Explore the evidence](research/evidence/G03.04/families.html).
- [Bounded exchange runs](crates/harmony-runtime/budget/README.md) stream both constant and switched rates. [Matched observations](research/benchmarks/README.md) show how denser sampling changes roundoff in repeated half steps. A failed or interrupted trajectory cannot pass ordinary replay.
- [SEED-G interchange](adapters/seed_g/README.md) round-trips the two pinned graphs. [Inspect all 32 premise selections](research/evidence/G02.06/premises.html) and the [actual numerical inputs](research/interop/seed-g.md). The oscillator analogy remains descriptive.
- [MATTER context](research/interop/matter.md) preserves equal values with different physical roles, distinguishes five knowledge states and detects shared source identities. [Explore all 16 observation sets](research/evidence/G02.07/context.html). The adapter has no general inference or calibration authority.
- [H1 representation pilot](research/results/H1.md) passed 11 frozen synthetic assignments across five known classes. Three share one time integrator. A circuit needs a scalar solve and the queue needs ordered events. General transfer remains open.
- [Offline handoffs](docs/EXCHANGE.md) bind a question to its original inputs, source and threshold. Two example packets can be checked locally. Unmatched, denied, duplicate and live cases cannot be exported. A receipt does not accept a scientific claim.
- [Two-cell reduction](research/ecosystem/EI-0001/README.md) establishes a 0.159046 mol lower bound for a pooled point forecast. The [interactive experiment](research/evidence/G04.04/split.html) shows when an additional reading suffices. The interval stays a local candidate.
- [Two-cell scale bridge](sdk/scale_bridge/README.md) preserves stock totals, enumerates possible preparations and tests which chemical and thermal outputs remain predictable. The [comparisons](tests/scale/README.md) cover synthetic initial grids only.
- [Two-domain transport](crates/harmony-coupling/README.md) reconciles signed transfers and rolls back failed windows. The [clock comparison](research/evidence/G05.02/clocks.html) shows errors and work. The initial rounded convergence check missed four violations. An [exact replay](tests/coupling/README.md) confirms the repair.
- [Two reversible reactions](knowledge/models/chemistry/README.md) share an ideal standard state. All 2,266 assigned samples passed numerical and balance checks. [Replay equilibrium](research/evidence/G06.01/equilibrium.html) to see opposing rates and heat transfer. [Review](research/reviews/G06.01.md) records the original rate-check failures and conservative correction. These are manufactured examples.
- [External solver adapter](docs/EXTERNAL_SOLVERS.md) reproduced 20 sealed columns through the pinned SciPy process. [Five local failures](tests/external/README.md) survived a global inventory check. A step cap corrected them at higher measured cost. See the [technical review](research/reviews/G05.04.md).
- [Native diffusion and reaction](knowledge/models/transport/README.md) cover 165 admitted plans with ten unstable combinations refused. [Compare the errors](research/benchmarks/diffusion/README.md) or [inspect each cell](research/benchmarks/diffusion/column.html). Only the finest grid met both smooth spatial thresholds. [Review](research/reviews/G06.02.md).
- [Ion transport](knowledge/models/electrochemistry/) distinguishes 112 equilibria from 24 open circuits with salt flow. The [interactive replay](research/evidence/G06.03/ions.html) shows the contributions to flux, current and dissipated free energy for ideal steady profiles.
- [Molecular pilot](research/experiments/R-MD/) transfers an OpenMM estimate to the Rust solver for three times at one wavelength. The [interactive comparison](research/evidence/G06.04/dimer.html) includes a short-wave failure and the limits of sampling uncertainty.
- [Model selection](research/experiments/R-H2-H3/) agreed with exhaustive search for all 12,480 decisions. The [comparison](research/evidence/G05.03/choice.html) records a failed H3 saving against the best fixed representation, reproduced in a separate build.
- [Compare the two passive interfaces](research/evidence/G06.05/ports.html). The same Rust law drives 48 ideal cases. Zero current can coexist with salt transfer. Voltage clamp fails the shared law and neutral permeability is assigned. [Reproduce the comparison](research/ecosystem/EI-0002/).
- [Check the impact of an input change](crates/harmony-research/impact/). The offline planner covers 82 files and 26 records. An analytical argument can survive loss of a numerical check. [Tests and limits](tests/invalidation/).
- [Three-compartment transport](knowledge/models/networks/README.md) includes two internal edges and a changing source. The [offline report](research/evidence/G03.02/network.html) shows six resolutions. Both fixtures meet the stock error target at 16 and 32 steps per second. A larger control fails even at 32. See the [iteration log](research/iterations/2026-12-12-G03.02.md). [Run it through the main CLI](docs/NETWORK_CLI.md) and [check the new comparison](research/evidence/G15.01/results.json).

### Agent coordination and replay

The [scope summary](research/iterations/2026-12-13-coordination.md) groups the live queue in one pass. The [roadmap](ROADMAP.md) gives the assignment template. The [source guide](docs/RESEARCH_SOURCES.md) covers 13 scientific projects and one optional coordination experiment. The [MCL pilot](research/interop/mcl.md) reproduced 20 archived answers. HARMONY's local scoring checks preserve a failed accuracy decision even when balance passes. The effect on live agent cost remains unknown.

The [engine graph](research/coordination/ACTIVE.md) includes G15.01 and G15.02. The other six steps remain proposals. Both readers in the [routing experiment](research/coordination/README.md) matched 16/16 route keys. A table used about 27% fewer application tokens in this one batch. Client cost and transfer to new cases remain unknown.

[Retaining MCL evidence](research/mcl/README.md) is a repository requirement. The first four records cover local message sizes, archived client costs, live routing decisions and a single-row counterexample. They do not establish one preferred language for all tasks.

### Verification and next task

The [integration log](research/evidence/integration-2026-12-12/checks.jsonl) records 24 successful commands. The [clean replay](research/evidence/integration-2026-12-12/clean-replay.jsonl) covered 11 commands in a new directory with cached packages. See [startup](docs/AGENT_HANDOFF.md) and [ledger instructions](research/LEDGER.md).

Recompute readiness with `python tools/graph_plan.py --state research/task-state.json --ready` and compare it with `python tools/preflight.py --summary`. At [3be1df0](https://github.com/clickbytes/HARMONY/commit/3be1df082de978bdb56e75ec003f78c132c13dde), only G13.01 matched local scope. [Software release](docs/RELEASE.md) still needs owner licensing, notices and hosted Windows evidence. G08.01, G09.01, G11.02, G11.03 and G12.02 have accepted prerequisites but need scope review. Seven partner tasks require external authorization. GERG remains immutable.

General composition, cross-family execution, automatic scale changes, measured biochemical systems, prediction of emergence, an interactive scenario editor and accelerator backends remain open. No repository-wide license was found. Check rights before redistribution.

## Historical adoption notes

The text below records the earlier design-only state and its original build limitations. The current evidence above supersedes its queue and capability statements.

### Adoption snapshot

- Pre-adoption main: `d787d48d7c0f656a07cf613f056a0eb1e09d1561`. Repository tree inspected through GitHub; no open PR at inspection.
- Existing code: Rust edition 2024, `src/exchange.rs`, `src/lib.rs`, fixed `examples/exchange.rs`, three Rust test functions. Closed reversible constant-rate pair only. No executable CLI, network solver, SDK, runtime composer, CUDA backend, working cross-repo router, installed submodules or cell/galaxy simulator in this snapshot.
- Numerical audit: finite input can overflow output or underflow a representable small stock. Preserve [AUDIT](docs/AUDIT.md) counterexamples. Fix or reject unsupported numeric domains before public scenario ingestion.
- Licence: no LICENSE file in the inspected pre-adoption tree. Do not import or distribute third-party material before terms and compatibility review.
- This change installs the roadmap and local graph tooling, not physical capabilities. Source code, Cargo files, original HYPOTHESIS and normative specs are unchanged.

### Plan baseline

| Scope | Accepted | Total |
|---|---:|---:|
| Core | 0 | 38 |
| Extension | 0 | 28 |
| Partner (conditional) | 0 | 18 |

84 tasks, 166 dependency edges. `research/task-state.json` starts with no accepted dispositions. This is not a percentage of known physics. Graph revision: `0.2-proposed` (original supplied identifier). No task is closed by installing the plan.

### Checked in the adoption preparation

The supplied graph and full master plan were compared by Git blob hash to their local source artifacts. Local staged repository layout: graph validation passed (84/166); 10/10 Python unit tests passed; generated Mermaid output matched the supplied graph byte-for-byte; only G00.01 was ready. These are structural checks, not scientific validation or CI results. Cargo is unavailable in the preparation environment; no Rust run/test is claimed. Next agent must rerun the checks on its actual checkout, run Cargo where available, and record command outputs/exit codes.

### Direction clarification

The prior roadmap adoption is at `0aec8d7a39cdc0edb249d8f716005cc941d267c9`. The new [direction decision](research/decisions/DIR-0001.md), [charter](docs/VISION.md), [development path](docs/DEVELOPMENT_PATH.md), [research strategy](docs/RESEARCH_STRATEGY.md), [product requirements](docs/APPLICATION.md) and [ecosystem map](docs/ECOSYSTEM_MAP.md) explain the intended framework without changing H1–H4 or any graph acceptance condition. The expanded candidate routing directory excludes GERG from active suggestions. Candidate references are not integrated models. No task is accepted by this clarification.

Rechecked the existing graph and test files against Git blob hashes: 84 nodes, 166 edges; all 10 Python graph tests passed again in the local copy; G00.01 remains the only ready task. These are structural checks. Cargo is not installed here and no physical simulation or independent scientific review was performed.
