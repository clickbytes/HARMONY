# From molecular displacement to a diffusion forecast

[Open the offline comparison](../../evidence/G06.04/dimer.html) after downloading the repository. Select the short wave to see where the approximation fails. The [frozen protocol](protocol.md) gives the physical assumptions, references and acceptance limits. Four cohorts used 48 distinct seeds. The [forecast lock](forecast-lock.json) records 18 input and output hashes before any logged test trajectory. This documents local ordering without external timestamp certification.

## Held-out observation

The molecular observable is the mean cosine of a center-of-mass displacement multiplied by a wave number. It estimates the attenuation that a hypothetical density perturbation would experience under independent, translation-invariant displacement. The initial regular grid has no fundamental wave amplitude to measure directly. No fitted density histogram or independent material experiment was used.

| Time | Wavelength | Molecular mean ± one seed-based standard error | Inertial reference | Diffusion | Absolute diffusion error | Persistence error |
|---|---|---:|---:|---:|---:|---:|
| 4 ps | 2 nm | 0.630276 ± 0.002734 | 0.626413 | 0.612261 | 0.018015 | 0.369724 |
| 8 ps | 2 nm | 0.380391 ± 0.004824 | 0.382852 | 0.374863 | 0.005528 | 0.619609 |
| 16 ps | 2 nm | 0.140023 ± 0.003221 | 0.143011 | 0.140522 | 0.000499 | 0.859977 |
| 0.2 ps | 0.5 nm | 0.864969 ± 0.001691 | 0.865105 | 0.675328 | 0.189641 | excluded |

All three assigned long-wave errors meet the frozen 0.04 limit. The mean at 4 ps exceeds the projected coefficient-only band [0.607433, 0.617126]. Sampling uncertainty in a coefficient does not cover the delay as motion becomes diffusive. Even with the exact coefficient the long-time model omits that delay. At one velocity relaxation time the short-wave extrapolation fails. Including inertia reduces that discrepancy to 0.000137. A separate finite-step calculation sums the covariance of the trapezoidally weighted velocities. Its largest shift from the continuous inertial reference was below 0.000075, far smaller than the short-wave failure. See the [complete comparison](../../evidence/G06.04/audit.json), [held-out runs](../../evidence/G06.04/holdout.json) and [sealed Rust predictions](../../evidence/G06.04/forecast.json).

## Calibration and sensitivity

| Cohort | Pairs | Step, ps | Mean D, nm²/ps | SE, nm²/ps | Production kinetic T, K | Spring energy, kJ/mol |
|---|---:|---:|---:|---:|---:|---:|
| [Training](../../evidence/G06.04/train.json) | 512 | 0.01 | 0.01242946 | 0.00009112 | 301.88 | 3.7123 |
| [Small](../../evidence/G06.04/small.json) | 64 | 0.01 | 0.01242505 | 0.00031083 | 296.47 | 3.7542 |
| [Fine](../../evidence/G06.04/fine.json) | 512 | 0.005 | 0.01240512 | 0.00014185 | 301.20 | 3.7354 |
| Test | 512 | 0.01 | withheld | — | 300.16 | 3.7468 |

Training started from rest, reached 214.48 K at 0.2 ps, 300.00 K at 2 ps and 301.68 K at 4 ps. All cohorts met the temperature and spring-energy moment criteria at the end of warm-up and over the seven production snapshots. This check leaves higher distribution moments untested. The [calibration](../../evidence/G06.04/calibration.json) preserves both estimates for every seed. The two training windows gave 0.01237267 and 0.01248625 nm²/ps. Averaging at the seed level avoids counting the two windows as independent replicates.

Training error was −0.3386% relative to the analytical value 0.01247169 nm²/ps. The approximate 95% Student interval [0.01222892, 0.01263001] includes that reference. Reducing the population or halving the step changed the mean by −0.0355% or −0.1958%, respectively. Each comparison also changes the random seeds. The smaller population has a larger standard error. Inter-dimer interactions and finite-volume image effects are absent by construction. The experiment cannot quantify those effects for an interacting fluid.

## Replay from the repository root

```sh
cargo build --manifest-path knowledge/closures/Cargo.toml --release --offline --locked
python -I -B research/experiments/R-MD/fit.py
python -I -B research/experiments/R-MD/forecast.py
python -I -B research/experiments/R-MD/audit.py
```

These commands check the archived summaries against the [Rust closure](../../../knowledge/closures/README.md) with the default Windows release target. For a live replay first provide the [pinned local wheel](../../../adapters/md/README.md) and run these additional commands.

```sh
python -I -B research/experiments/R-MD/audit.py --live
python -I -B research/experiments/R-MD/controls.py
```

The [ledger](../../evidence/G06.04/checks.jsonl) records the first training, small, fine and test invocations at 1.407, 0.641, 2.304 and 1.398 s wall time including startup. Together they span 120,000 molecular integration steps. All four repeated byte for byte. The live audit with full replay took 5.485 s and agreed with the 0.132 s archived audit. This comparison excludes the separately recorded build and dependency preparation. The controls rejected 456 cohort changes including coordinated substitutions, 14 invalid commands, three wrong wheels and one timeout. With Selenium and a compatible local ChromeDriver, run `python -B research/experiments/R-MD/browser.py DRIVER_PATH` to check the display.
