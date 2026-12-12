# G05.02 · Does one shared transfer survive two clocks?

12 December 2026, 22:55 UTC. HARMONY main `2e232975d6090faaac707cb337188ed81efa18b3`, tree `217f0d82a3f98df85d795d4995d72550e7bfca03`, graph 0.2-proposed. Sole local writer /root. Lease on crates/harmony-coupling and tests/coupling, associated local scope, evidence, status, handoff and review records. Read-only technical reviewers /root/review_numeric and /root/review_baseline. No external actions or partner writes. Stop after review, a blocker or 00:20 UTC on 13 December. CPU, two offline Cargo jobs, 120 s and 2 GiB sampled process tree per command. Use fixed finite input grids. No speed claim, adaptive selection or external adapter.

## Physical question

Take one material in A, B and C in mol, laboratory seconds. Left domain A receives prescribed input. Right domain B exchanges with C locally. Exactly one interface owns AB with opposite postings. Compare the projected trajectories and signed accumulated flows with independently evolved global solutions. A change to a finer local clock cannot by itself repair an outdated boundary flux.

Use [G03.02 pair and ramp](../../knowledge/models/networks/README.md) at the native 31 integer seconds including zero. Start at (1,0,0) mol. Forward and reverse AB rates are 0.15 and 0.05 s⁻¹. Pair has no BC or input. Ramp has BC rates 0.12 and 0.03 s⁻¹ with input (0.01 + 0.001 t) mol/s for t in s. Use the existing [G03.03 switch](../../knowledge/models/queue/switch.json) and [G03.05 workload](../../research/benchmarks/switch.json) as a third case. Stop at 15 s, BC and input absent. Swap AB rates once at 7.5 s, comparing all integer samples and the event itself. No mass jump. Preserve signed reverse transfer and process the event before using the next rates. Every parameter is a synthetic assumption. No fitted or measured input.

## Method and acceptance

- Use fixed exchange windows at 1, 2, 4, 8, 16, 32, 64 and 128 per second. Split at an event before resuming the original calendar. Represent the finest local substeps on integer ticks at 1024/s. Compare local step counts (left,right) of (1,1), (2,4), (4,2) and (8,8) in each window. Run each combination with both coupling schemes, 192 assigned primary cases. No post hoc removal of failures.
- Hold the signed interface rate constant within a trial. Explicit uses the initial flux. Implicit uses the trapezoid of the initial and trial final fluxes, from the same start checkpoint each time. Require absolute fixed point residual in transferred amount ≤ 2e−15 mol before implicit commit, at most 24 trials. Record residuals, discarded work, substeps, boundary evaluations, checks, failed windows and costs. The explicit estimate has no implicit convergence claim. Reject a premature implicit stop.
- Use midpoint input quadrature on the left. On the right use an explicit midpoint step for BC with the prescribed interface contribution. Compute the integrated AB once and distribute it exactly in binary subdivisions. Reconcile opposite accumulated postings and ownership before advancing the shared state. Require no negative or nonfinite stocks at checked stages, exact agreement of the two AB books with their signed expected transfer, per-stock ledger and total residuals ≤ 2e−12 mol throughout. An exact interface book is separate from the accuracy check.
- For each original case and each scheme compare all stocks, signed AB and BC transfers and cumulative external input at common times. Use the maximum absolute discrepancy in mol. At 128 windows/s require ≤ 1e−3 mol for explicit and ≤ 1e−6 mol for implicit on every local schedule. For each schedule require error there below 0.7 of the 64/s error for explicit and 0.4 for implicit. Retain all coarser errors, including any above the fine-grid criteria. For a separate local check prescribe 0.15 mol/s entering zero B and C for 1 s with the ramp BC rates. Compare 1, 2, 4 and 8 right substeps against the forced linear solution. Require each halving to give less than 0.4 of the previous C error. The left midpoint rule is exact in real arithmetic for the linear ramp. Verify the input integral throughout within 2e−12 mol.
- Reuse the [G03.02 SciPy and 70-digit references](../network/reference.py) for pair and ramp, requiring agreement ≤ 1e−11 mol. Compare the switch with an 80-digit or higher two-segment analytical solution. Check the switch clock and state continuity exactly and a single record at a sampled boundary. Check reproducible output bytes for identical runs. Restore a checkpoint containing clock, switch state, ledgers, working stocks and counters. Require identical subsequent rows and work, including replay across the switch.
- Reject misdirected, missing, duplicate and altered postings, unsupported clock settings, a forced failed implicit iteration and intentionally mismatched transfer. Verify that failed windows leave the last committed checkpoint unchanged. Probe stiffness with ramp AB coefficients multiplied by 100. Report modal rates, behavior at 1 and 128 windows/s, both schemes with (2,4) local counts, and discrepancy against a matrix exponential for completed samples. Require refusal of the negative-stock coarse trial. The stress case is diagnostic and outside the accuracy gate. No general stability claim.

## Existing sources

The [interaction contract](../../docs/INTERACTIONS.md) and [G03.01 rate calculation](../../crates/harmony-core/src/lib.rs) supply the signed law and one-writer accounting. The prior [BABE inspection](../../research/protocols/composition.md) at `fe30eb20a5b51e5de2923928cfb40b16d6d9b906` covers the contribution and ledger distinction. The prior [FRACTALS inspection](../../research/ecosystem/EI-0001/protocol.md) at `f59bb59a7b71c535f92929d85f6b4ef9fb8d7293` covers synchronized accumulated flux. No partner code ran. The earlier G05.01 static closure does not advance two clocks. G03.05 handles one exchange and its scheduled change. G03.02 has a single global step. Preserve these implementations as separate references.

[preCICE coupling schemes](https://precice.org/docs/configuration/basics/coupling/) and [checkpoint guidance](https://precice.org/docs/couple-your-code/step-by-step/implicit-coupling/) motivate the distinction between an explicit transfer and an iterated window with state restoration. [AMRClaw](https://www.clawpack.org/list/_static/flowcharts/AMRClawMonsterFlowchart.pdf) illustrates reconciling integrated fluxes across clocks. These are conceptual references. This small, local fixed interface permits direct checks of both books and rejected trials with existing Rust laws. No distributed solver, acceleration or mesh library is imported or evaluated.

## SHA-256 of local inputs with LF normalization

Pre-evaluation graph state and scope. No manifest supplies paths to the runtime.

```text
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
b6730f0aa55089b92a1a0cf802c792aa4604a154965cab01daa099945d5f32f7  research/task-state.json
8bb5dda169c53bd0663aa3437350fc9452dd37be932e30957ccc9670ba98f9d1  research/authority.json
ae0a681330231506acb348896bde153e251b3db539fe1f93ce35b0c508d9a648  research/reviews/G03.05.md
a7e2e88e99a9e056d7de696454d56665e5a7ca9963c82689237439020265cf0e  research/reviews/G05.01.md
fce4fd6fe5f6be8a4316572bae132aa406c904610f1ec08293c0f5610afdd91e  research/reviews/G03.02.md
1459c3c337325565b44580971e61eb5835c1ebe7ea669ff350a4dffba9b10bd7  research/reviews/G03.03.md
8c74e6772546778ace55f5f528c30cdabc808a5339c5b40e37a9c4607e769d85  docs/COMPOSITION.md
6074bc820ee740f9d4499328d1e47b23ad95658f45804bc1991eaadee873ff17  docs/MATHEMATICAL_FOUNDATION.md
9a92c0ad8c33b7077e26648c287ca6de4a329caaa35d465dc9e5111d4806e89a  docs/MODEL_CONTRACT.md
2bb86b63d14a1fbb56065891891bd691169d3c9a47b1752e631d5287d6d19a83  docs/INTERACTIONS.md
d674affca0abfd9d493bfbfac58442060b8a239e7a657d0d6586e5567278ab3b  docs/KNOWLEDGE_CONTRACT.md
0dfd1e630a584ef0b3db38a0d6814aa24945df6da669f2a5ad07ee371d4ca4d2  docs/RESEARCH_STRATEGY.md
82b2fff7eb948d596a47654029d27ebf6c34f4ff2fc31a5c449ac036e1b8afdc  docs/ECOSYSTEM_MAP.md
db94bf4489788072b8d7a49799859736ed4166919ae9d4025264f38d3567f654  HYPOTHESIS.md
3cc16a804699ed140d334a6e0279e532dd65c7f4fa1cbc8110ac3a8f5388c81e  research/protocols/composition.md
1cd3ba3b0dc4ca3bc8048cf51912feda5939bb153a3222bab2c0be073d94e473  research/protocols/network.md
02050b6e9ce47db6cc22c61fad87417077240d2f2912a09cb24c8ad40916f4b2  research/benchmarks/protocol.md
5894eb6ed4cc5907a4acd1603856e8fd7288533c6a76b7c7eab6a1e33fddc033  research/benchmarks/switch.json
51fb2ce1501c9306bdb35aee7a8c65275da8a6cda296d55b8f0bff1e89262055  research/benchmarks/pair.json
10d31e663ec13dda5863ec0a4d677fed09269070543c50ec70f4468772fbefba  knowledge/models/queue/switch.json
9a8132236f50a55137f8048c3e1ead71329cc4c2f775b07355f28da04d3e4e11  knowledge/models/networks/pair.json
fa5fd8176d73e7c1bbafaaea9aa4311a64233548c2f8ae4ecf82a2cf06fff634  knowledge/models/networks/ramp.json
dc85721491f227542b6bbe9d96f706491498c4333b3e391fc31b41365fe76a1f  tests/network/reference.py
70228121fa69488de10d50cf9befab5297580ca12d0a423f0df387b027e56ca5  src/exchange.rs
5a93e6527fcd37eaeca9c057a7ae6afa08688270b9c348c82d1fcfe26e26a40d  crates/harmony-core/src/lib.rs
d6159de85b5622f2994ec380f00498291296e9dfd10504040ee602ca8e0ee218  crates/harmony-solvers/src/input.rs
c537b3c6d6511e2d644d1f2f304bf6bb064b83f48ef85c38397bd46b1c114fae  crates/harmony-solvers/src/lib.rs
3d2c8703cb97e2ffbf39ee0e3b33fef5785e2836ba7f75a6994fa735b80b3acf  crates/harmony-runtime/budget/src/lib.rs
725cf537f0eb579116c4fec3c772f47116e70118f7bddfd0daacaf7df07919c6  sdk/scale_bridge/src/lib.rs
a889fda16db9022566d3e016558f99cd1ca2e0be84dfb8081a5364a66b793500  sdk/scale_bridge/src/closure.rs
ef15b22da307610f16f2bcd624411708a02acefd86360bf97854c05d714c76f8  crates/harmony-runtime/budget/src/plan.rs
6bfee2eaa47ff27a611c27ddf4b0974a5e30af6a197332a11dabd4a0f4d7e2e1  crates/harmony-runtime/budget/src/engine.rs
69bcb3c46004555fec19e805f159a264ba2d68b26a9d049fa6d49252c5450d00  crates/harmony-core/Cargo.toml
```
