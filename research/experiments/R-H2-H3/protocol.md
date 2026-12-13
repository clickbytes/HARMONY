# G05.03 · When does model selection pay for itself?

Frozen 13 December 2026 at 00:34 UTC before calibration or evaluation. Base HARMONY main `d086fec1969807dc764dc47e04e1dcafb878b550`, tree `8e41089a21e932c062738fdd2ce98b796cf13f70`. Graph 0.2-proposed. Local lease to /root as sole writer on crates/harmony-composer/selection, research/experiments/R-H2-H3, their evidence and local scope, handoff and review records. Leave the previously reviewed parent composer untouched. /root/review_scope checks scope and prerequisite evidence, /root/review_numeric and /root/review_baseline review independent numerical and implementation evidence. Stop at a blocker, independent disposition or 02:00 UTC. CPU, serial measurements, two offline Cargo build jobs. Limit each research driver to 120 seconds and 2 GiB sampled process-tree RSS. No partner actions, automatic retraining, fallback on unsupported state or changes to criteria after the first measurement.

## Question and sources

Test [H2 and H3](../../../HYPOTHESIS.md) separately. At one physical second, can a representation chosen for a scalar observable preserve a closed two-cell experiment? On a separate repeated workload with exact preparations, can choosing that representation at each request reduce end-to-end cost by at least 10% against both full and strongest eligible fixed execution?

Use [G04.04](../../ecosystem/EI-0001/README.md) for the analytical experiment, existing outward-rounded integer endpoints and Rust fine solution. [G04.03](../../uncertainty.md) shows why a total can hide a preparation. [G05.02](../../../tests/coupling/README.md) demonstrates why a global balance cannot replace local checks. The present disconnected cells need no coupling iteration. Retain the two separate cell balances for fine execution. Use only a projected balance for reduced models. No change of rates, intervention or observable during a call.

- [Exact reduction of reaction networks](https://academic.oup.com/bioinformatics/article/37/15/2175/6126804) motivates checking aggregate closure. Here the deterministic first-order identities below give a direct proof. The broader stochastic result is outside this test.
- [ASlib](https://arxiv.org/abs/1506.02465) motivates including feature costs and comparing with a single fixed choice. [Interleaving benchmark repetitions](https://github.com/google/benchmark/blob/main/docs/random_interleaving.md) motivates spreading strategy order across blocks. Use a fixed balanced schedule so the run order is replayable.
- Read-only local HEADs FRACTALS `f59bb59a7b71c535f92929d85f6b4ef9fb8d7293` on cost at equal error and scale transfer, PRISM `0e1f9429df6359a77e59238c7598cd3512f067af` on information limits and withheld outputs, NOVA-X `f2c50b3fffe6aeeb2ae7e6bfbdfccd20eefacfac` on repeated timings and host work. Their inspected code covers a graph validator, a different parameterization and a native VM harness, respectively. Neither that VM nor a new backend is needed. No code copied or run. Root licenses for FRACTALS and PRISM unconfirmed, NOVA-X has a CC0 file and per-file terms. Use the existing HARMONY exchange and interval implementations.

## H2 · State, observation and proof

One mol of A, zero B. No forcing, no events, no flow between cells. At zero seconds a fraction p of A is in cell one. Both cells follow irreversible A → B, rate k₁ = 1 s⁻¹, k₂ = 1 or 3 s⁻¹. At one second

```text
A = p exp(−1) + (1−p) exp(−k₂)
B = 1−A
T = A+B = 1 mol.
```

Ask for one scalar in mol, either T or A. Absolute point tolerance is 10⁻¹² or 0.01 mol, expressed as 1000 or 10¹³ fmol. Require any represented balance error ≤ 10⁻¹² mol, nonnegative finite amounts, and numerical point errors for exact preparations ≤ 10⁻¹² mol even at the loose tolerance. If p is missing, test all real allocations consistent with the information by the two endpoints of this affine map. A midpoint's best worst-case error is half the exact width. Use the integer lower bound from G04.04 to prove exclusion only when it strictly exceeds tolerance. Use its upper bound to certify a point and never supply a hidden preparation to a predictor.

Represent information as a pooled total, a reading with absolute radius in parts per million (ppm) clipped to [0,1], or a reading with radius zero. The assigned exact centers are 15625 i ppm for i = 0…64, plus 1 and 999999 ppm. Bounded readings are 500000 ppm with radius 1, 30000, 31437, 31438, 40000 or 500000 ppm, and centers 0 or 1000000 ppm with radius 1 or 60000 ppm. Cross all 78 information states with both rates, observables and tolerances. The finite pilot refuses unassigned readings. The analytical interval itself covers the full continuum of preparations per assigned reading.

Test four methods in this fixed tie order.

1. Invariant returns the exact total. It has no species output.
2. Grouped evolves a single pooled state with the original Rust exchange law only at equal rates.
3. Enclosure uses the current G04.04 certified range. For A it returns the integer midpoint only when the outward error bound fits the requested tolerance. For T, each A has its complementary B. Preserve that dependence and report only the conserved total.
4. Resolved advances both original cells using G04.04 fine. Require an exact split even when only a total is requested from this method.

Check each candidate independently at 90 decimal digits or more. Check the fine dynamics at fixed partition by a separate sixth-degree Taylor step repeated 8, 32 and 128 times. Require decreasing maximum endpoint error and final error below 10⁻¹² mol. Only then assess partition changes. Equal rates must close for A, unequal pooled A must have an excluded point at both tolerances, and the total must remain available at sufficient budget. Keep the 31437 / 31438 ppm transition at 0.01 mol. A budget refusal establishes only that no tested option was affordable. Never call it a scientific impossibility.

## Selection and H3 · Cost at matched accuracy

The scheduling objective is the minimum tested **quoted** kernel cost among eligible methods. One quote unit is a picosecond of average measured calibration time, rounded up. This is a fixed price table. A query budget limits its selected quote, with no promise about wall-clock latency. All prices must be positive integers. Include eligibility, rejection, selection and verification in measured end-to-end comparisons. Keep a separate runtime cap. If an affordable candidate fails a required invariant, fail the run without choosing a replacement.

Calibrate in one release process before inspecting the evaluation data. Use the 17 exact splits i = 0, 4, …, 64, both rate pairs and both observables, tight tolerance. For each method prepare its eligible cases once. Run one warm-up and nine timed passes, each repeating all its eligible cases 256 times. Cycle the method order across passes. Record every pass and number of evaluated calls. Price equals the ceiling of median elapsed nanoseconds × 1000 divided by calls per pass. Include kernel setup shared across requests in process cost. Resolve price ties by the declared order and report all ties. The strongest fixed method is the cheapest of the methods covering **all** calibration cases using only these calibration prices. The full method is always Resolved. Freeze calibration output before measuring the test workloads. Do not recalibrate in response to an unfavorable comparison.

Independently enumerate all four candidates, retaining rejection reasons, values and residuals. Compare the selector with exhaustive search for every H2 query at the calibrated prices and three synthetic tables [1,1,1,1], [4,3,2,1], [4,1,2,3]. For each table test budgets zero and every quoted price, including repeated ties. Check reporting of unobservable state, supported bounds, tie masks and budget exhaustion. Count every rejection. Use no-feasible results only within this set. A proved information limit is separately attached even if the budget also fails.

For H3 use only the 32 exact splits with odd i. Cross both rate pairs and both outputs at 10⁻¹² mol tolerance. Each process runs 8192 blocks of the same 128 requests in the same order, 1,048,576 calls per invocation. Give all strategies the same input access, maximum quote budget, CPU thread, binary64 outputs and checks. Compare four strategies.

- Adaptive recomputes eligibility and chooses a method for every request.
- Full always runs both cells.
- Fixed always runs the strongest universal method selected during calibration.
- Planned computes the same choices as Adaptive once per distinct request and stores them. The difference is a diagnostic of repeated selection cost, without assuming that reuse is always available.

Each run constructs and transfers inputs, validates outputs and balances, and compares each response against the analytical reference. Transfer the first 128 binary64 scalar answers plus counts and timing as JSON. Enforce identical values on every repetition, without writing redundant copies. A Python driver checks every distinct returned value against the independent reference, checks repetitions and counts, and records process costs. Use the same fixed-size numeric solution array for all strategies. Report serialized byte counts separately. No suppressed failures or extra timing runs. Use a single local release build for all methods, record build, oracle preparation, protocol validation and regression costs separately from repeated runtime. No hardware tuning or concurrent simulation loads by the writer during measurement.

Run twelve paired blocks in fresh processes. Rotate [Adaptive, Full, Fixed, Planned] by one each block, giving three appearances per position. Include process startup, plan construction, validation, serialization, data transfer and per-process external checks in parent wall timings. Record component times where measurable. Charge the complete one-time measured calibration invocation equally to each of Adaptive, Fixed and Planned over twelve uses, and none to Full. Record cold and amortized times. Record the peak sampled subprocess-tree RSS for the driver and individual child peaks where available. Require each measured child within 3 s, all results within the assigned accuracy and no balance failure. Report the two median paired cost ratios with range and quartiles. For a useful local H3 saving require Adaptive at most 90% of each baseline's amortized wall time by median ratio and strictly faster in at least ten of twelve pairs against each. Also disclose Planned and the cost of choosing. A failed speed criterion is a negative pilot result. H2 fidelity, H3 cost and engineering acceptance remain separate. No claim about all computations or the general hypotheses.

## Input SHA-256 with LF normalization

Pre-evaluation local state and scope, followed by pinned partner blobs.

```text
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
95d03538b38554e116d76cc8b939f885aadd6447e6a1d234d9c22eb143b88b37  research/task-state.json
6e2951e7ed5c82ab6acba4dac99abf03af907354a681bcdbf1cf7b239c9a5d54  research/authority.json
80d23b1a02dd01b2065e51262ae857ec957208ef197622774e59e46b35b5af06  research/reviews/G05.02.md
1e40042cb505aeeb8e5de71af6e13809d4a2775076a284b6d22fc9710a0395cc  research/reviews/G04.03.md
29af6d3db82c1dbb6e00156b69f2a2af90bf6df8fc70aa0975648c018df42713  research/reviews/G04.04.md
1e3ee820ee4f8258de5f604c29791edf3a74c5b3bce0c0309618f4c4ed214d11  research/evidence/G05.02/verified.json
7b324a11cf9a67259415e7ecdd9ca99957a92d3a71c98c5ef90086bae1c8283d  research/evidence/G04.03/audit.json
2af8d3157cf51a1b3431b63a34893ab939fb052a65177b17e89764fea940f130  research/evidence/G04.04/audit.json
5484edf8d1c7d554df38a595ceb6f8c4a389cc4b026e6dd44dbfbff41cd40e82  research/uncertainty.md
83778f4cba652c3c3b3ec6fb978cd7f57c4dd15560e6453c2ec36c2b9fe57329  research/ecosystem/EI-0001/protocol.md
db94bf4489788072b8d7a49799859736ed4166919ae9d4025264f38d3567f654  HYPOTHESIS.md
8c74e6772546778ace55f5f528c30cdabc808a5339c5b40e37a9c4607e769d85  docs/COMPOSITION.md
6074bc820ee740f9d4499328d1e47b23ad95658f45804bc1991eaadee873ff17  docs/MATHEMATICAL_FOUNDATION.md
2bb86b63d14a1fbb56065891891bd691169d3c9a47b1752e631d5287d6d19a83  docs/INTERACTIONS.md
06ef012d7e5e2c5f0d21201029b454323fe25cb7eb9cd2d996c826f969e5690a  docs/VALIDATION.md
8c39a5de680f84aa74e940845cde9831b58afc24ddd02c979c6afe4a61216a0b  docs/RESEARCH_INTERFACE.md
0dfd1e630a584ef0b3db38a0d6814aa24945df6da669f2a5ad07ee371d4ca4d2  docs/RESEARCH_STRATEGY.md
82b2fff7eb948d596a47654029d27ebf6c34f4ff2fc31a5c449ac036e1b8afdc  docs/ECOSYSTEM_MAP.md
fe4758e594638af29b3c1613f294d3533ef5f7f0dfa6de1d9358087ec7a6964f  registry/sources.lock.json
98c8cd651613142a5f7e011f3e043adcff29e1f2c588cfa3c496b8574c1a9fba  crates/harmony-coupling/src/lib.rs
d48ac6ad6da7093376fc18eb41c1900dfa4e7fa0767e7af26e10e5d286d28608  crates/harmony-observe/src/lib.rs
59dd6ff0b3db3818b1f62486e7b0dfcce6291acea0a50ab321ddedd36886c2da  crates/harmony-composer/src/lib.rs
e356c0ddfcbd23d67595b4c3039535d99b5040c51be91c72af211c27924159c6  crates/harmony-composer/Cargo.toml
c60e5737b61e532a19dfc5fd6360cb06e333348274c27d5360d0592da90a5d2d  knowledge/scale/reduction-pair/src/lib.rs
58ce0818e8f342adda0e5e7d27853109c621c21fc012e65b97575a30a0e89f66  knowledge/scale/reduction-pair/Cargo.toml
648f9acb27a04cf94e6f8fad59b19589be9e2eca9cd96beb05dd7c3736902f75  knowledge/scale/reduction-pair/interval.json
70228121fa69488de10d50cf9befab5297580ca12d0a423f0df387b027e56ca5  src/exchange.rs
823ec5e3dd55133a7499254f7ba413c034d3e4e8e40f8f18eec4d9499b262596  src/lib.rs
eeddebdb35931d516f1796dcc8a70703431862c6de7ea8c9f4fe42d818b4f1cb  Cargo.toml
79abee04a715c4cefdc51872069a1f4a06b1f68198e0489fccc82f83d63d3c5f  FRACTALS/AGENTS.md
c4c8d5ff47688c5114a26ac3da7286e4387b615a1145dfbba5ce76394906d5f9  FRACTALS/docs/SCALE_BRIDGES.md
dc683e0ab2e00da884fe0a48237f7efe510b68a502e2b6be01540b0d0c4aa3e5  FRACTALS/docs/BENCHMARKS.md
cada4c02d7b8f89bb76b6b75db6f6a2a31d19115b7f8f7761e6a46f32b917245  FRACTALS/tools/validate_graph.py
164c802cec2bd9d696e0cba70e8ba171ea008a0398ae27ecb7a63007e02ae12b  PRISM/AGENTS.md
52f2da1ee1415684739634d9515b0d05482744600b0da09e19176b7b3583c2d4  PRISM/docs/MATHEMATICS.md
89dec177b722affb69feb5edfbaa3b77780b75585a656da19bc2c95a7ae56c15  PRISM/research/R01-qcd/analytic.py
26d12206e3a697303c883b8c2c4f8ac815c48c7e9c068f22a9e233889a71f0a1  PRISM/research/R01-qcd/FREEZE.md
60f07d3b3bf382048caf54e32676e0c7dc54e1abf19c2061b2fc042ceff46167  NOVA-X/AGENTS.md
a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499  NOVA-X/LICENSE
31c2dec7dd9348bb5f548b1ff015ca297b66691b332afdc41efbf925d00df6f2  NOVA-X/REUSE.toml
554fc063c742eb26df895905754aa4eec3693b1eb5214974d35b84069fbee9e8  NOVA-X/native/harness.c
163b69e24f74cf7af330260f41727d2e9150139cce45dccf2d53082bb792d832  NOVA-X/analysis/ASM002_REPORT.md
```
