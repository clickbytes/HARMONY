# A second measurement exposes the error

All four hydrogenic levels can agree when the inferred electron mass and fine-structure constant are wrong. The most striking example is case 1. We reduced α by 912 parts per million in the synthetic inputs. The compensated route held α almost at its nominal value and changed the mass to match the supplied Rydberg scale. Its largest relative energy error was below 6e−18. Its Bohr radius missed by about 913 parts per million.

[Inspect all 65 cases](../../evidence/G10.03/measure.html) · [Frozen hypotheses](protocol.md) · [Prediction checkpoint](https://github.com/clickbytes/HARMONY/commit/3fc0929af2ad6d3c504a448cf48f877b1188b5d5) · [Observation record](../../evidence/G10.03/evaluation/observations.json) · [Rust API](../../../sdk/generator/README.md)

## Why it happens

With n fixed, the magnitude of the energy depends on the product mα². If α increases by a factor k and m decreases by k², the product stays the same. Adding another n samples the same product. The length scale varies as 1/(mα) and changes by a factor k. In this ideal model, energy and length together determine both positive parameters.

Four logarithmic energy rows give singular values 4.47214 and 0. Adding the radius gives 4.67083 and 0.42819. The ranks are 1 and 2 at all three prescribed cutoffs. The 16 finite changes along the null direction reproduced the energy ratios and radius scaling to 4.45e−16. These are structural checks on synthetic ratios. PRISM's distinction between structural rank and statistical sensitivity matters here. Noise, covariance, real measurement access and model discrepancy are separate issues.

## Results

All forecast counts matched. Each score is out of 65. Energy requires all four levels to meet the 1e−8 relative gate. Joint success also requires the radius. Peak errors are absolute relative discrepancies against independently calculated synthetic truth. The draw repeats +923 ppm in mass at zero-based challenge indices 30 and 38. Both trials remain in all counts and costs under the frozen rule. There are 64 distinct (m, α, p) triples including nominal. These trials share inputs and have no statistical independence claim.

| Route | Energy | Joint | Peak energy | Peak radius | Partial bits | Process ms, first / replay |
|---|---:|---:|---:|---:|---:|---:|
| direct | 65 | 65 | 3.2450e-16 | 1.9013e-16 | 8333 | 3.3489 / 2.6990 |
| spectral | 65 | 65 | 3.7746e-16 | 2.8135e-16 | 8378 | 3.0878 / 2.8273 |
| moment | 17 | 17 | 1.9811e-3 | 9.9200e-4 | 8531 | 2.5486 / 2.5206 |
| pair | 33 | 33 | 1.9811e-3 | 9.9200e-4 | 4426 | 2.9095 / 2.5975 |
| lookup | 33 | 33 | 1.9811e-3 | 9.9200e-4 | 4301 | 3.1176 / 2.6836 |
| compensated | 65 | 33 | 2.4659e-16 | 9.9102e-4 | 4601 | 2.6502 / 2.7612 |

* The direct and spectral routes tie. Spectral has access to R∞, so the scale of every energy is supplied to it. Compensated exploits the same dependence. The count of correct energy levels is a poor criterion for choosing a provider here.
* Moment passes only the nominal and mass-change cases. The proton ratio intervention breaks its inferred α even when the true α is fixed. Pair and lookup tie on joint counts and fail all changed-α and null-direction cases. Compensated also fails on those cases once radius is included. The G10.02 selection inputs remain charged.
* The prefix grammar charges one profile selection, two expanded expressions, any stored literal, historical fitted roots and the inference slots used for all 65 cases. It charges repeated inputs each time. The partial totals exclude the common physical calculation, archive and historical search costs. See [the prior inventory](../../seed-audit/README.md) for the recorded 51.1 GPU seconds and incomplete search accounting. A lower total with fewer correct cases establishes no equal-accuracy compression. The archived bytes_lf table itemizes 23 shared and experiment files, including 10,473 Rust provider and CLI source bytes, a 2,854-byte lock, 3,910 reference source bytes and a 10,201-byte protocol.
* CPU process intervals include startup, pipes, parsing, computation, serialization and shutdown for each batch. The outer command ledger also includes Python preparation, independent checks and replays. The timing sample does not establish a performance ranking. Numeric discrepancies against each route's own equations stayed below 5.61e−16 relative. Much larger errors against synthetic truth come from the supplied model inputs.

## Replay

From the repository root, use locked Cargo, NumPy and mpmath. Omit .exe on Unix.

```text
cargo build --manifest-path sdk/generator/Cargo.toml --offline --locked --release
python -I -B research/experiments/R-GENERATOR/controls.py sdk/generator/target/release/harmony-generator.exe
python -I -B research/experiments/R-GENERATOR/audit.py sdk/generator/target/release/harmony-generator.exe
python -B research/experiments/R-GENERATOR/browser.py PATH_TO_CHROMEDRIVER
```

Append `--timed` to the audit to include machine-dependent process times. For each of six modes the audit checks the 65-row stream twice, compares input echoes, profile flags and selection dependencies, and computes an 80-digit Decimal oracle with 90-digit π. Each alternative is followed by a direct run. The profile matrix also checks the default inside the same process. Verify the checkpoint ID with `git log --diff-filter=A --format=%H -- research/experiments/R-GENERATOR/checkpoint.md`. A Git checkout is unnecessary to replay the deterministic draw from the recorded ID. Optional local Chrome and Selenium check both widths against the archived measurements.

The seed fixes reproducibility. The sign and scale of each intervention were unknown before the checkpoint. The score classes follow from the known equations and intervention types. This forecast tests implementation behavior. It supplies no independent measurement, physical mechanism or justification to admit a hypothetical provider. The earlier G02.04 hydrogen discrepancy remains unresolved by this exercise.
