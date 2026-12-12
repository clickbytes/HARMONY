# G03.05 · Bounded streaming of exchange trajectories

## Reservation

12 December 2026 at 21:24 UTC. Codex (/root), sole HARMONY main writer at clean base `980d99c3f516babe1f3430b3a196cf6b14142758`, tree `55dbefd4e1834c3ee774a5a74ac0a692d9e32d4f`. Graph 0.2-proposed. Stop at independent review, a blocker or 22:55 UTC. Only the budget subcrate, tests/budgets and research/benchmarks plus local map, evidence, status and handoff. No change to the parent runtime. /root/review_scope checked both prerequisites and the amendment from authority digest `31d1e60b9e7733e4e70ed248be4a1c8f1467182a9f85ac005c678f2d54971bd8`.

## Question and reuse

Can an execution plan predict the work and bytes of a physical trajectory, fail safely at a resource boundary and still reproduce the requested observable when all limits permit it?

The [network solver](../../crates/harmony-solvers/src/lib.rs) and [event runner](../../crates/harmony-runtime/src/lib.rs) both return complete trajectories. Their public APIs lack a checkpoint between successive states. Keep them intact as comparison engines. Call the reviewed [exchange function](../../src/exchange.rs) directly between physical clock boundaries. Reuse the laboratory conventions, law, two numerical fixtures and the prior [stream and publication principles](../../docs/CLI.md). The root runner assumes constant rates and full trajectory preflight. This task needs explicit quotas and a mid-interval rate change. No new physical law, integrator, third-party solver, alternative hardware or digital signature is proposed. The [ecosystem map](../../docs/ECOSYSTEM_MAP.md) places NOVA-X and MOSAIC in measured alternatives at G11. This CPU baseline needs no partner software.

Consulted Rust documentation on 12 December for [monotone clock limitations](https://doc.rust-lang.org/std/time/struct.Instant.html), [in-memory object size](https://doc.rust-lang.org/std/mem/fn.size_of.html), [short writes](https://doc.rust-lang.org/std/io/trait.Write.html#tymethod.write), [fresh directories](https://doc.rust-lang.org/std/fs/fn.create_dir.html), [exclusive file creation](https://doc.rust-lang.org/std/fs/struct.File.html#method.create_new) and [synchronization](https://doc.rust-lang.org/std/fs/struct.File.html#method.sync_all). Use the installed compiler and test the actual filesystem. This is a cooperative wall deadline. An in-flight operation may overrun. Require a final time check after trace synchronization and before the terminal publication operation. Measure outer latency separately, including publication and diagnostic output.

## Frozen development cases and comparisons

- The observable is the ordered pair of amounts (A, B) in mol at every integer laboratory second including zero. Initially (1, 0). [Pair](pair.json) uses the [G03.02 isolated pair](../../knowledge/models/networks/pair.json), forward and reverse rates 0.15 and 0.05 s⁻¹ through 30 s. C and external input are identically zero. [Switch](switch.json) uses [G03.03](../../knowledge/models/queue/switch.json), same rates until 7500 ms and swapped thereafter, horizon 15 s, no meter or cutoff. The one-second sampling override is explicit. Include the switch as an internal step even between samples, without an extra output row.
- Compare a call anchored at the start of the active constant-rate segment with two successive half-duration calls from the preceding state per physical step. Both are evaluations of the same analytical model. The purpose is to detect sensitivity to repeated roundoff and account for work. A physical step ends at a sample or rate change. Count every attempted exchange call. No automatic fallback or adaptive selection.
- Use an independent Decimal reference of at least 70 digits. A at elapsed t in seconds is q + (A₀ − q) exp(−0.2t), with q = 0.25 before reversal and q = 0.75 after reversal. Restart at the exact switch. B = 1 − A. On the two one-second schedules require every sampled stock and total error ≤ 2e−12 mol in each method. Compare to the actual G03.02 executable at 32 steps/s within 5e−10 mol and G03.03 at 1 s sampling within 2e−12 mol. Each reference must also pass its own bound versus Decimal. Include aligned changes and a dense 1 ms cadence as additional diagnostics. Report deterioration or numerical refusal. Do not silently relax the original [network](../protocols/network.md) or [event](../protocols/events.md) gates.
- Freeze integer millisecond cadence dividing the chosen horizon. Accept exactly the two workloads and two methods. Check request shape, raw SHA-256, strict keys and bounds. Preflight two binary64 stocks, one interaction, fixed model workspace, steps, evaluations, payload bytes and wall allowance before reserving output. One trace contains an 8-byte magic, one 20-byte little-endian row per sample (u32 milliseconds, f64 A, f64 B), and a 32-byte digest binding the request and all preceding trace bytes. A separate empty marker is created exclusively after synchronization. On verification regenerate every byte and require a complete marker and exact EOF. The memory quota covers explicit persistent model workspace. Report sampled process RSS separately. File system metadata, process overhead, input parsing and reports are outside the trace and model payload quotas.
- Test exact-fit limits and one-unit-short failures, malformed and stale requests, zero wall allowance, deterministic mid-run expiry, quota guards after work has begun, short writes, failed writes, existing destinations, omitted markers, truncation, extra bytes and altered states with recomputed hashes. Reject every incomplete run, including complete numerical rows without publication. Preserve failed attempts, explicit reason, counters and last fully written state where available. Do not overwrite or resume. Time starts before request reading. Check wall time on both sides of bounded work, including stream completion. Use a fake monotone clock for reproducible deadline tests and a real timed run. No preemptive OS deadline or power-loss durability claim.
- Benchmark on this CPU only. Primary descriptive metric is wall time from preparation through selection, unit conversion, process launch, execution, trace I/O, verification and independent checks. Record failed trials as well as successful runs, operation totals, numerical errors, output bytes and command-level memory samples. Include at least three repeats per method per one-second workload. Report builds separately. No speedup threshold, H1 or H3 decision, empirical claim or extrapolation. Each command has a 120 s cap and a 2 GiB sampled tree memory limit. Use two Cargo jobs and cached dependencies. Produce source, controls, review, archived observations and a reproducible procedure.

## Inputs

LF SHA-256. The two benchmark requests are new, frozen before evaluating any execution.

```text
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
bff53848192db42f3e2dac6845ad91987b5791e3104d62cdae650a71d7fa8b47  research/task-state.json
b0c992f9fc49b36063c7de3dc92c2a3ce16dc4c58ddc392bd650575e9a8e397a  research/authority.json
fce4fd6fe5f6be8a4316572bae132aa406c904610f1ec08293c0f5610afdd91e  research/reviews/G03.02.md
1459c3c337325565b44580971e61eb5835c1ebe7ea669ff350a4dffba9b10bd7  research/reviews/G03.03.md
dccf71c009bd3850a6b77cf0c1ed37a9215dfc330124f36626e3740861ab6bc2  research/reviews/G03.04.md
1cd3ba3b0dc4ca3bc8048cf51912feda5939bb153a3222bab2c0be073d94e473  research/protocols/network.md
65282ccc56e36342e45b21e3d3e0a925703399934ff69631e4f8a0ca2433592b  research/protocols/events.md
a8e4a52801485a8f457cd2fc41dec63bf16989aea4eeb8fdaafabf9a551d8f79  docs/ARCHITECTURE.md
392d968a69d5128212c0b942367c3cc3e55e219967c7f3bc01156444abb5c31a  docs/CLI.md
9a92c0ad8c33b7077e26648c287ca6de4a329caaa35d465dc9e5111d4806e89a  docs/MODEL_CONTRACT.md
06ef012d7e5e2c5f0d21201029b454323fe25cb7eb9cd2d996c826f969e5690a  docs/VALIDATION.md
82b2fff7eb948d596a47654029d27ebf6c34f4ff2fc31a5c449ac036e1b8afdc  docs/ECOSYSTEM_MAP.md
0dfd1e630a584ef0b3db38a0d6814aa24945df6da669f2a5ad07ee371d4ca4d2  docs/RESEARCH_STRATEGY.md
db94bf4489788072b8d7a49799859736ed4166919ae9d4025264f38d3567f654  HYPOTHESIS.md
70228121fa69488de10d50cf9befab5297580ca12d0a423f0df387b027e56ca5  src/exchange.rs
364b651af659accb144cb89aa2ab07e1ed5d467eb8ec5d5aa143cdc11e84885f  src/runner/mod.rs
56ee631a0e4e06a144b595496349749035bde0f36caf965e1aa7f4595e0f0071  src/runner/manifest.rs
eeddebdb35931d516f1796dcc8a70703431862c6de7ea8c9f4fe42d818b4f1cb  Cargo.toml
c537b3c6d6511e2d644d1f2f304bf6bb064b83f48ef85c38397bd46b1c114fae  crates/harmony-solvers/src/lib.rs
d67fbfacdd202463dd87c3acf52c18cafc57751eb480d763be8222fb05c2cf06  crates/harmony-solvers/src/main.rs
d6159de85b5622f2994ec380f00498291296e9dfd10504040ee602ca8e0ee218  crates/harmony-solvers/src/input.rs
1964561e74fcb22ea6503764db9764f6dd4355543365a44f053bb5b9bca2e9eb  crates/harmony-runtime/src/lib.rs
d5ba7cad5937015bd114895c8583bac5c32381aef7da04dd9d4218a688265c2b  crates/harmony-runtime/src/pair.rs
30a463e0edeb4711055643fed93c22620634d487a92f9bda3125d6d8b9d355f1  crates/harmony-runtime/src/main.rs
9a8132236f50a55137f8048c3e1ead71329cc4c2f775b07355f28da04d3e4e11  knowledge/models/networks/pair.json
10d31e663ec13dda5863ec0a4d677fed09269070543c50ec70f4468772fbefba  knowledge/models/queue/switch.json
51fb2ce1501c9306bdb35aee7a8c65275da8a6cda296d55b8f0bff1e89262055  research/benchmarks/pair.json
5894eb6ed4cc5907a4acd1603856e8fd7288533c6a76b7c7eab6a1e33fddc033  research/benchmarks/switch.json
```
