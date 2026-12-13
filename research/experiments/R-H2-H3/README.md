# Does choosing a model save time?

[Open the offline comparison](../../evidence/G05.03/choice.html) from a local checkout. Switch between a known and an unknown split or reduce the quote limit. The controls explore the assigned one-second problem. The timing panel always shows the original fixed workload.

**Result.** The [Rust selector](../../../crates/harmony-composer/selection/README.md) preserved the assigned accuracy and chose the cheapest eligible quote in every tested decision. Repeating the selection on every request failed the [preregistered speed criterion](protocol.md). The general H2 and H3 questions remain open.

## H2 · Accuracy and available information

The 624 cases cover 78 information states, two rate pairs, two target quantities and two tolerances. The independent Python audit evaluates both endpoints of the allowed hidden interval using 110-digit exponential values. It enumerates candidate eligibility and sorts the surviving prices. A separate sixth-degree Taylor propagation at 8, 32 and 128 steps reduced the maximum endpoint error from 1.1452e−7 to 2.1842e−11 and then 5.0140e−15 mol at a fixed partition.

| Observation | Result |
|---|---|
| A + B, both rate pairs | 1 mol for all splits |
| A, equal rates | One pooled exchange suffices even without the split |
| A, unequal rates, unknown split | The smallest possible worst error is about 0.15904619 mol |
| A, unequal rates, 50% ± 3.1437 percentage points | A midpoint fits 0.01 mol with worst error about 0.00999987 mol |
| A, unequal rates, 50% ± 3.1438 percentage points | Even an optimal point misses by about 0.01000019 mol |

Of 2,496 method evaluations, 1,769 were eligible. The [accuracy report](../../evidence/G05.03/h2.json) retains 56 illustrated queries and the full matrix digest. Four price tables and five quote limits per table produced 12,480 decisions including repeated equal-price limits. The selector returned 9,077 answers, 3,103 budget refusals and 300 certified information exclusions. There were 2,408 ties. Maximum absolute error on exact answers was below 9.423e−16 mol and maximum balance error below 1.111e−16 mol. The largest error requiring a bounded reading was 0.009999869924 mol. No event-time or stochastic comparison applies.

## H3 · Full cost on a workload held out from calibration

[Calibration](../../evidence/G05.03/calibration.json) used 17 exact splits. The [lock](calibration-lock.json) predates evaluation of the other 32 splits. H2 checked all 128 H3 requests for correctness after calibration and before timing. Prices in method order were 3344, 21807, 16051 and 45928 ps per checked kernel call. Calibration selected Enclosure, the cheaper of the two methods eligible for every training case. The one-time calibration charge was 18.3295 ms. The repeated comparison assigns a twelfth of that to each invocation of every strategy using the prices.

| Strategy | Median amortized ms | Range ms | First run with setup, ms | Median inner loop, ms |
|---|---:|---:|---:|---:|
| Full two-cell evaluation | 54.38 | 53.85–67.85 | 54.49 | 50.85 |
| Fixed Enclosure | 22.82 | 22.52–23.21 | 39.75 | 18.07 |
| Adaptive on each request | 29.81 | 29.54–48.51 | 50.37 | 25.01 |
| Planned once per distinct request | 15.67 | 15.48–20.29 | 32.57 | 10.85 |

Each child made 1,048,576 calls. Adaptive chose Invariant and Enclosure 524,288 times each. Planned used exactly the same choices, with only 128 decisions. The median paired difference in loop duration was 14.18 ms, about 13.53 ns per request, including branching and plan lookup. This is a diagnostic comparison. The repeated pattern strongly favors reuse. A different sequence, changed information, rates, observations or prices could require new decisions.

Adaptive beat Full in 12 of 12 pairs, median cost ratio 0.5512. It beat Fixed in 0 of 12, median ratio 1.3123. Against Planned the ratio was 1.9171 with 0 wins. Ratios are computed within pairs before taking medians. Against both primary baselines the required ratio was at most 0.9 with at least ten wins each. The [raw campaign](../../evidence/G05.03/h3.json) retains timings, quartiles, startup and validation costs, all 128 returned answers per child and the method counts. The [replay](../../evidence/G05.03/replay.json) checks 50,331,648 calls and 12,584,448 selection decisions across 48 processes. No budget overruns or numerical failures. Maximum point error below 8.537e−16 mol.

The measurements include constructing the selector and cases, rejected eligibility checks, execution, conversion, balances, comparison with an analytical target and the first block, serialization, process startup, transfer and external checks. There was no fallback or retraining. JSON sizes ranged from 1,632 to 1,799 bytes for the same 128 binary64 answers and strategy-specific counters. The [driver](benchmark.py) sampled each child about every 2 ms, with a highest observed RSS of 3,772,416 bytes. Short-lived peaks can be missed. One computational thread was used per strategy, with a separate sampling thread. CPU affinity was not pinned. The release build took 11.653 s, calibration driver 0.129 s, H2 driver 0.225 s and H3 driver 1.625 s. Build, common reference preparation, scientific audit, tests and review are separate from the repeated-use ratios. See the [complete writer ledger](../../evidence/G05.03/checks.jsonl).

## Replay and replication

From the repository root in PowerShell, with cached Rust dependencies and Python with psutil, run the following.

```powershell
cargo build --manifest-path crates/harmony-composer/selection/Cargo.toml --release --offline --locked
$exe = 'crates/harmony-composer/selection/target/release/harmony-selection.exe'
python -I -B research/experiments/R-H2-H3/replay.py $exe
python -I -B research/experiments/R-H2-H3/controls.py $exe
```

Replay verifies the calibration lock and regenerates the entire H2 matrix. It checks the original timing records without retiming. The controls reject 49 invalid CLI requests and 42 altered results. For an independent campaign run `python -I -B research/experiments/R-H2-H3/benchmark.py $exe --replicate` once and retain stdout separately. This recalibrates the current build before using the fixed test set. Preserve the earlier files. A separate browser check uses `python -B research/experiments/R-H2-H3/browser.py DRIVER_PATH` with Selenium and an installed ChromeDriver.
