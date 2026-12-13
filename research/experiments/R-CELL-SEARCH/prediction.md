# G07.02 · forecast before evaluating unseen powers

13 December 2026 UTC. This is a prediction checkpoint on the path from main 1530bdf7c20d3e01791454d83b4a79c2e27477c9. The [assignment and decision rule](protocol.md) were frozen before the development simulations. The [prediction lock](forecast-lock.json) ties the [predictions](../../evidence/G07.02/forecast.json) to their development data, algorithm, solver script and protocol. No result at 3, 5, 7 or 9 W had been generated for the search at this point. No gate acceptance or measured result is recorded here.

The 60 development solves at 15 policies produced 2,786 samples. Solver power discrepancy was at most 3.89e−8 W and integrated work disagreement with P t at most 1.78e−13 Wh. Mesh changes were below 0.00321% Wh and 0.000130 K. The common fine SPM endpoints at 2.16 and 10 W reproduce G07.01 exactly in time and Wh. Computational passes number seven with SPM, five with SPMe and five taking adverse values across both. The highest passing power changes from 10 W for SPM to 8 W for SPMe and for the combined comparison, all at 3 V.

Both estimators predict five computational passes among the 12 unseen policies. Each selects **9 W to 3 V**. The interpolation predicts lower energy 17.322033 Wh and an upper sampled mean temperature of 303.148 K, only 0.002 K below the screen. The nearest-power rule predicts 17.436285 Wh and 302.289 K. Neither spread nor numerical rounding constitutes a physical uncertainty bound. No device qualifies.

From a checkout with the dependencies cached, reproduce the forecast with the following commands. The Python check uses rational arithmetic on the binary64 observations, tests the archived development traces and prints the verified Rust forecast. The executable suffix is platform specific.

```text
cargo build --manifest-path applications/amperes/design/Cargo.toml --offline --locked --release
python -I -B research/experiments/R-CELL-SEARCH/check.py applications/amperes/design/target/release/forecast.exe
```

[Check log](../../evidence/G07.02/checks.jsonl) records 25 writer checks at this checkpoint, 59.653 cumulative seconds, 459,481,088 B largest sampled tree RSS. The original missing-scope probe exited 2. All other checks exited 0 after the path map amendment. The external development solve used 38.731 seconds, 368,771,072 B sampled RSS. The upstream solver emitted the same SciPy sparse integer conversion future warnings as the preceding study. No change to source versions, supplied thresholds or upstream repositories.
