# A total cannot predict which side will drain

**The pooled predictor failed all four mathematical challenges. The Rust simulation comparison remains inconclusive.** These are separate results for a synthetic, linear model. No empirical measurements were used.

## The prediction

Start with 1 amol entirely on the left or entirely on the right. The total is the same. Preserve the two exchange rates from the [closed reference](../../applications/organization/compartment/README.md) and collect material only from the right in a third stock. A pooled predictor sees the starting total and the outlet rate. It assumes rapid mixing maintains the equilibrium right fraction of two thirds. The target is the collector amount after 30 seconds.

The [prospective protocol](../experiments/engine-transfer/protocol.md) specifies a maximum absolute prediction error of 0.01 amol. All amounts below are in amol. The full-state reference uses two independent calculations of the same mathematical model.

| Outlet rate in s⁻¹ | Initially occupied side | Pooled prediction | Analytical reference | Absolute error | Verdict |
| ---: | --- | ---: | ---: | ---: | --- |
| 0 | Left | 0 | 0 | 0 | Control passed |
| 0 | Right | 0 | 0 | 0 | Control passed |
| 0.02 | Left | 0.329680 | 0.064395 | 0.265285 | Failed |
| 0.02 | Right | 0.329680 | 0.425012 | 0.095332 | Failed |
| 0.15 | Left | 0.950213 | 0.202514 | 0.747699 | Failed |
| 0.15 | Right | 0.950213 | 0.963428 | 0.013215 | Failed |

There is a stronger result. For two targets x and y, every common prediction p has maximum absolute error at least |x − y|/2 by the triangle inequality. These lower bounds are 0.180309 and 0.380457 amol for the two outlet rates. Both exceed 0.01 amol. Adjusting the pooled formula cannot recover the missing initial split at this tolerance. Knowing the initial side would supply extra information.

The modal solution and matrix exponential agreed to within 10⁻⁵⁰ mol for every stock at 31 times in each of the six mathematical cases. Two independent computations of one set of equations cannot establish its empirical accuracy.

## Why the runtime comparison stopped

The [network input reader](../../crates/harmony-solvers/src/input.rs) enforces a lower bound of 2⁻²⁰ in each nonzero scalar's own units, as recorded in the [network protocol](../protocols/network.md). One amol is 10⁻¹⁸ mol. The earlier closed comparison uses a different, dedicated interface that supports this scale.

Each of the eight assignments returned exit 2 at both 16 and 32 steps/s. The runner rejected the initial magnitude before integration. There are **zero trajectories** and no stock errors, time refinement results or numerical balance verdicts. The 0.26 s⁻¹ controls also encountered the magnitude limit first. Their refusals cannot verify the rate gate independently.

No units, thresholds or test cases were changed. A subsequent study could freeze a dimensionless representation and verify its conversion back to mol, with a separate within-scale control for the rate limit. That would be a different experiment.

## Reproduce the evidence

With a locked local Rust build and Python with mpmath installed, run from the repository root. On Windows append `.exe` to the binary path.

```sh
cargo build --offline --locked --release --bin harmony
python -I -B research/experiments/engine-transfer/score.py target/release/harmony
```

A successful audit means the scripts accounted for all results, including the negative controls. Check the separate `pooled_transfer` and `numerical_transfer` fields. The [frozen assignments](../experiments/engine-transfer/cases.json), [scores and command hashes](../experiments/engine-transfer/scores.json) and [iteration record](../iterations/2026-12-13-G15.07.md) retain the failed prediction and unavailable runtime evidence.
