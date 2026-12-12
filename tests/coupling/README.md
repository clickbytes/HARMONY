# G05.02 · Transfer accuracy and independent clocks

[Explore the results](../../research/evidence/G05.02/clocks.html) · [Frozen cases](protocol.md) · [Method and API](../../crates/harmony-coupling/README.md) · [Corrected results](../../research/evidence/G05.02/verified.json) · [Review](../../research/reviews/G05.02.md)

A small balance residual can coexist with a poor forecast. For example, on the rising-input case with two left and four right substeps, a one-second explicit window gives a peak error of about 0.0271 mol. Using 128 windows per second reduces that error to 0.000194 mol. Both conserve material to within the 2e−12 mol balance tolerance.

## Repeat the comparison

Run from the root with a local Cargo cache, Python, NumPy, SciPy and mpmath. Windows may require `.exe` on the executable paths. The optional [display check](browser.py) uses Selenium and an installed ChromeDriver.

```sh
cargo test --manifest-path crates/harmony-coupling/Cargo.toml --offline --locked
cargo build --manifest-path crates/harmony-coupling/Cargo.toml --offline --locked --release
cargo build --manifest-path crates/harmony-coupling/Cargo.toml --release --example residuals --offline --locked
python -B tests/coupling/audit.py crates/harmony-coupling/target/release/harmony-coupling
python -B tests/coupling/controls.py crates/harmony-coupling/target/release/harmony-coupling
python -B tests/coupling/residuals.py crates/harmony-coupling/target/release/examples/residuals
```

The [Python audit](audit.py) runs the complete suite twice and checks individual runs, balances, work, event timing and convergence. The [reference calculations](oracle.py) reuse the [G03.02 oracle](../network/reference.py) for the unchanged pair and ramp. A separate 90-digit piecewise solution covers the rate switch. An augmented matrix exponential covers the stiff diagnostic. The [fraction audit](residuals.py) checks every implicit transfer against the endpoint states. All three checks above are needed for a full replay. The [negative checks](controls.py) challenge the audit with 14 altered outputs.

## Accuracy at the observation times

Each row below covers 96 primary runs. The peak is the maximum absolute discrepancy over stocks and signed cumulative transfers, including input, at integer seconds and at the switch. Different schemes have different required tolerances.

| Scheme | Runs inside the limit | Limit in mol | Worst error at 128/s in mol | Largest 128/s to 64/s error ratio |
|---|---:|---:|---:|---:|
| Explicit | 36 / 96 | 1e−3 | 2.157e−4 | 0.49968 |
| Implicit | 33 / 96 | 1e−6 | 7.178e−8 | 0.25002 |

The frozen gate applies at 128 windows/s with a required improvement over 64/s. All 24 finest cases meet both criteria. Keep the 123 other settings that miss their respective limits. No global trajectory bound between observations follows. The maximum measured ledger residual across all primary windows was 2.621e−14 mol or less. The 153,008 primary windows required 423,044 trials and 5,056 sampled frames. Counts include subiterations from the restored state. Timing and distinct work counts are in the [iteration record](../../research/iterations/2026-12-12-G05.02.md) and numerical evidence.

The independent right-domain control starts at zero and receives 0.15 mol/s. With C in mol, dC/dt = 0.12 × 0.15 t − 0.15 C. At one second the analytical value is about 0.00856638114 mol. One, two, four and eight local steps give absolute errors of 4.3362e−4, 1.0245e−4, 2.4899e−5 and 6.1377e−6 mol, respectively. In the coupled problem, finer local stepping alone can increase the net error when discretization errors compensate. For the implicit one-second ramp window it rises from about 0.000994 mol for (1,1) to 0.001184 mol for (8,8). Check both time scales.

## The initial implementation failed its residual gate

The [first comparison](../../research/evidence/G05.02/audit.json) accepted rounded residuals. Independent review identified four false passes in the pair and switched cases. The [exact reconstruction](../../research/evidence/G05.02/initial-residuals.json) confirms residuals of about 2.000483e−15 and 2.001524e−15 mol at end ticks 7168 and 5632 respectively. The [original mutation checks](../../research/evidence/G05.02/controls.json) alone did not catch them. The [reverse patch](../../research/evidence/G05.02/initial.diff) reconstructs the original library source from this revision using zero context. Use a disposable copy for historical inspection. The original LF SHA-256 was `a717f9580c2789a0fa2bfd805c7b90074678eb3f93ce66ea23b33d944340b0a0`.

The corrected implementation makes the decision using exact integer arithmetic with the original 2e−15 mol criterion. The four windows take another iteration. The [final fraction audit](../../research/evidence/G05.02/residuals.json) checked 80,344 implicit commits, including 3,840 stress windows. The maximum was 1.9999843794971105e−15 mol, with no violations. [Altered outputs](../../research/evidence/G05.02/verified-controls.json) remain rejected. The independent recheck used a separate integer scale.

## Stiffness and rollback

Increasing the AB coefficients one hundredfold gives two nonzero decay rates near 0.119819 and 20.030181 s⁻¹, a ratio of about 167.17. At one window/s the first proposal would overdraw A. Both schemes decline before commit, including the implicit method because its first trial is inadmissible. At 128 windows/s the observed stress errors are about 3.145e−4 and 6.737e−8 mol for explicit and implicit respectively. Both completed the sample grid. In the 128/s implicit stress case the corrected calculation used 30,245 trials, one fewer than before, with unchanged peak error. These are diagnostics. They establish no general stability result or resolution of the initial transient between samples.

Rollback tests cover a mismatched posting, failure to converge, a negative stock, and restoration across a switch. Replay checks compare complete serialized steps, including work counters. The two-domain algorithm is deterministic and local. No material parameters were measured and no partner solver ran.
