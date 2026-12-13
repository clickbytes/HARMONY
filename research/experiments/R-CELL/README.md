# R-CELL · What does resolving diffusion change?

[Open the offline comparison](../../evidence/G07.01/cell.html) or read the [model and input ledger](../../../applications/amperes/reference/README.md). [Frozen protocol and references](protocol.md) · [Supplemental work identity](work-check.md) · [Matched and transfer results](../../evidence/G07.01/audit.json) · [External traces](../../evidence/G07.01/pybamm.json).

## Two separate questions

**Same equations.** The Rust model and a separately installed PyBaMM single-particle model with spatially uniform particles agreed on all 18 cases and resolutions, all 954 samples and every cutoff type. This verifies a restricted implementation against another solver and independent identities. Both solvers use the same material fits.

**Different representation.** In all five loaded cases, the peak sampled voltage discrepancy exceeded 10 mV when PyBaMM resolved radial diffusion. Energy also missed 1% at 5 A and 10 W. A single uniform concentration forces the surface to equal the mean. The resolved model allows the two concentrations to differ, affecting both equilibrium potential and kinetic loss at the interface. Even a small energy discrepancy does not guarantee a good voltage trace.

| Duty | Stop at 3 s resolution, s | Terminal T, K | Rust Wh | 80 shells Wh | Difference relative to diffusion | Largest common voltage gap, mV | Time of gap, s |
|---|---:|---:|---:|---:|---:|---:|---:|
| slow | 35365.224 | 298.3599 | 18.356168 | 18.272275 | 0.4591% | 16.977 | 35100 |
| fast | 3486.585 | 306.4136 | 17.799182 | 16.944001 | 5.0471% | 118.770 | 3300 |
| service | 30541.659 | 298.5271 | 18.324995 | 18.216190 | 0.5973% | 44.663 | 30300 |
| reserve | 16503.451 | 298.3032 | 9.902070 | 9.875934 | 0.2646% | 16.595 | 600 |
| power | 6467.004 | 302.3171 | 17.963901 | 17.447293 | 2.9610% | 113.710 | 6000 |

All five comparisons have the same stop category in both representations. Reserve stopped at 2.5 Ah and the other loaded cases at 3 V. Rest remained at 4.18095279 V with zero charge and energy transfer for 600 s. There are 308 shared, regular loaded samples. Each integrated Wh value includes the model's own partial final step. The 40 to 80 shell change stayed below 0.152 mV and 0.00302% in every case. This is a refinement check on these samples. It does not bound continuous-time error or establish physical truth.

## Numerical checks

| Step, s | Peak Δt, s | Peak ΔV, V | Peak ΔI, A | Peak ΔT, K | Peak ΔAh | Peak ΔWh | Primitive error, J |
|---|---:|---:|---:|---:|---:|---:|---:|
| 60 | 5.3730e-5 | 1.1890e-8 | 1.1860e-8 | 2.2295e-6 | 1.8997e-8 | 7.2855e-7 | 2.7255e-3 |
| 15 | 3.2064e-5 | 6.6322e-9 | 1.5730e-9 | 1.8992e-7 | 5.9110e-9 | 4.0692e-8 | 1.0730e-5 |
| 3 | 3.2068e-5 | 6.6327e-9 | 1.6255e-9 | 1.8994e-7 | 5.9115e-9 | 4.1240e-8 | 1.7797e-8 |

The table compares common regular samples and each uniform solver's own endpoint. The primitive compares reversible work against direct integration in stoichiometry. Peaks over all resolutions for mobile lithium, charge, power and ledger closure were below 5.56e−17 mol, 3.64e−12 C, 1.05e−14 W and 1.46e−8 J. The ledger residual measures arithmetic closure. It gives no bound on absolute work error. Refinement of the primitive is clearer than the last two solver comparisons, which reach a numerical floor.

The audit checks 535 refusals, including 7 CLI controls. A separate [exact replay](confirm.py) preserves a reviewer counterexample. Adding 0.25 J after the first reading to delivered work, adjusting Wh and subtracting the same energy from loss and removed heat preserves closure. The constant-current cases stay within the predeclared 0.0001 Wh (0.36 J) allowance. The constant-power cases fail the elapsed-time identity. Exact archived output hashes distinguish altered records on this build. No claim of platform-independent byte equality or tamper resistance follows.

## Reproduce from the repository root

The first two commands use the cached offline Rust dependencies and standard-library Python. The third checks exact Windows output hashes separately. Substitute the corresponding executable path for other systems when doing numerical checks.

```text
cargo build --manifest-path applications/amperes/reference/Cargo.toml --offline --locked --release
python -I -B research/experiments/R-CELL/audit.py applications/amperes/reference/target/release/harmony-cell.exe
python -I -B research/experiments/R-CELL/confirm.py applications/amperes/reference/target/release/harmony-cell.exe
```

The optional display test uses Selenium and a locally installed compatible ChromeDriver. Run `python -B research/experiments/R-CELL/browser.py PATH_TO_CHROMEDRIVER PATH_TO_HARMONY_CELL`. It compares embedded records and plotted sample counts, slider readouts and summary values at 1280 and 375 pixels. The standalone page contains the archived readings. It performs no live simulation or network access.

For a separate live comparison, manually provision a disposable Python 3.12.10 environment with the 29 exact versions in [environment.txt](environment.txt). This run used uv 0.13.4, binary wheels from PyPI, resolution in 0.649 s and installation in 3.258 s. No installation runs from a manifest. Set `HARMONY_PYBAMM_PYTHON` to the trusted absolute interpreter path and run `python -B research/experiments/R-CELL/external.py`. The launcher uses isolated mode, a single numerical thread and disabled telemetry. It checks distributions by version and [eleven module hashes](pybamm-files.json) before solving. This pins selected scientific sources, without authenticating every binary in the environment. Compare parsed JSON with the external traces. PyBaMM's finite-volume matrices emitted SciPy future warnings about integer-to-float conversion. The archived results use the listed versions.

The [check log](../../evidence/G07.01/checks.jsonl) includes an expected scope refusal, a first harness failure and the successful rerun. The original control tried to read a primitive error from an earlier stationarity refusal at rest. The correction handles that refusal and still requires the primitive failure for every loaded +1 J balanced control. The [reverse patch](../../evidence/G07.01/rest-control.diff) reconstructs the original audit, LF SHA-256 `51612d2c831e07208079d8402edac8250c363a28ed5899adf17b187891e4d742`. No physical threshold changed.

## Evidence still needed

An independent matched cell identity, preparation, load, voltage and current time series, thermal boundary, sensor placement, cutoff rule and measurement uncertainties are missing. Temperature here is a volume mean, which cannot be equated to an arbitrary surface reading. AMPERES supplies a useful 2.16 W load question under a different device envelope. No AMPERES benchmark acceptance, empirical validation, mass-specific performance, material cost, aging, safety qualification or manufacturing claim follows. Treat the observed discrepancy as a reason to require a more resolved comparison for future computational candidates.
