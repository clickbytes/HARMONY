# Which grids resolve the spatial profile?

[Replay a 16-cell column](column.html) by opening the file locally. Choose a preparation, time and cell to inspect the signed P balance. The saved examples illustrate transport and reaction. Read the [protocol](protocol.md) for all assumptions, the [Rust interface](../../../knowledge/models/transport/README.md) to run another resolution and the [verification instructions](../../../tests/reaction_diffusion/README.md) to reproduce the measurements.

## Spatial error at 800 steps per second

Only the 64-cell grid met the common 10⁻⁵ mol/m³ criterion for both smooth profiles. The table shows maximum absolute errors against exact continuum cell averages over six shared times. The bin columns compare spatial averages over the same four fixed quarters of the column for all resolutions. Work is for one 2 s run, with each face evaluation computing both solutes. The paired reaction calculation is absent for diffusion alone.

| Cells | Diffusion | Four bins | Coupled | Four bins | Face evaluations | Coupled pair evaluations |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 1.8458e-3 | 1.8458e-3 | 1.2372e-3 | 1.2372e-3 | 16000 | 6400 |
| 8 | 5.0533e-4 | 4.6687e-4 | 3.3874e-4 | 3.1295e-4 | 28800 | 12800 |
| 16 | 1.2918e-4 | 1.1706e-4 | 8.6594e-5 | 7.8466e-5 | 54400 | 25600 |
| 32 | 3.2476e-5 | 2.9286e-5 | 2.1769e-5 | 1.9631e-5 | 105600 | 51200 |
| 64 | 8.1303e-6 | 7.3228e-6 | 5.4499e-6 | 4.9086e-6 | 208000 | 102400 |

At 2 s, doubling the number of cells reduced the maximum continuum error by factors of 3.6525 to 3.9945. At fixed resolution, doubling the clock frequency from 100 through 800 steps/s reduced the matched-time maximum error against the discrete solution by factors of 3.9972 to 4.0015. These results are consistent with second-order convergence on the assigned smooth data. They establish no universal resolution requirement.

## Cases that distinguish the checks

- **Open boundaries.** In 2 s, 0.004 mol entered and 0.002 mol left. The manufactured polynomial checks every face, including both ports. Peak face error was below 1.755e−16 mol. The two-solute column gained 0.020 g.
- **Fast exchange.** A first-order reaction Euler step of 0.01 s from equal concentrations would produce −4.5 and 5.5 mol/m³. The total is correct and one concentration is impossible. The exact local reaction step remained nonnegative. No other stiff law is covered.
- **Concentrated pulse.** At 64 cells, the first-step errors were 0.07726545 and 0.01107502 mol/m³ at 100 and 200 steps/s. Both exceed 0.01 despite satisfying the stability bound. At 400 and 800 steps/s the maxima fell to 0.00149033 and 0.000193566 mol/m³. The protocol requires the 0.01 limit at 800 steps/s only. No fixed total is shared between different impulse grids.
- **Refusal before stepping.** For the five profiles with diffusion, 20 steps/s violates the explicit limit at 32 and 64 cells. These ten requests were declined. The other 165 produced 1,155 frames and 54,040 concentration values. Every accepted plan satisfied its assigned criteria.

## Reproducibility and cost

The [original audit](../../evidence/G06.02/audit.json) records the series, peak errors, seven representative trajectories, work and output hashes. The native suite took 59.5092 and 58.1976 ms including startup and output collection on this host. It produced 2,145,880 identical bytes per invocation, 106,000 steps, 5,451,040 face evaluations and 1,123,200 pair evaluations. Twenty complete independent external invocations took 15.962 s with process startup and pin verification. The workloads and accuracy targets differ. These timings do not establish relative performance. Peak external discrepancy was below 1.625e−7 mol/m³ at the coarsest admitted clock. Every comparison met its clock-dependent bound.

A reviewer demonstrated a coordinated false record that preserves both transfers and conversion in the local balance equation while changing each term. The [extended check](extent-check.md) verifies per-cell extent independently. Both signs of this [alteration](../../evidence/G06.02-supplement/extent.json) are now refused. Across 11,676 reacting cell samples the maximum discrepancy was below 3.799e−15 mol. The [extended audit](../../evidence/G06.02-supplement/verified.json) uses the unchanged Rust suite and retains the original criteria.

This is numerical verification on synthetic inputs. Measurements for a real material are absent. One-dimensional tests suffice for the declared question.
