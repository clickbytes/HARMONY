# R-CELL-SEARCH · can a small grid predict a service policy?

[Explore all policies offline](../../evidence/G07.02/design.html) · [Study protocol](protocol.md) · [Forecast checkpoint](prediction.md) · [Rust decisions and commands](../../../applications/amperes/design/README.md) · [Scores](../../evidence/G07.02/evaluation/score.json)

The study tests service settings for one fixed M50 model cell. The highest passing power among the 12 unseen combinations was **9 W with a 3 V cutoff**. Interpolation and the nearest-power control both selected it in advance. Interpolation predicted the lower energy more accurately. Both methods made the same decisions. **No device is qualified.**

## What changed with the representation?

[R-CELL](../R-CELL/README.md) found that uniform particle concentrations missed the voltage target under every load. Both models here therefore resolve particle diffusion. SPM keeps the electrolyte fixed. SPMe also resolves electrolyte transport and includes electrical corrections. Their differences cannot be attributed solely to one transport constant.

At 10 W to 3 V, the SPM development comparison passed at 302.326 K after outward rounding. Including SPMe raised the upper sampled mean to 304.006 K, above the 303.150 K study limit. The combined lower energy still cleared both energy density thresholds. A ranking that checked energy alone would miss this change. The development choice dropped to 8 W. Both model families made the same classifications on the held-out grid.

## Direct observations of the simulators

All five direct computational passes in the test partition lie on its Pareto frontier. The 2.16 W reference is shown for comparison and excluded from this test frontier. Columns report the adverse scenario for each objective. Their extremes can occur in different scenarios. Charge is the amount delivered through cutoff. Lower nominal use does not establish a rechargeable reserve.

| Power, W | Cutoff, V | Lower Wh | Lower Wh/L | Lower Wh/kg | Max Ah used | Sampled peak, K |
|---:|---:|---:|---:|---:|---:|---:|
| 2.16 | 3 | 18.168027 | 740.67 | 261.41 | 4.886534 | 298.621 |
| 3 | 3 | 18.053898 | 736.02 | 259.77 | 4.871362 | 298.984 |
| 3 | 3.2 | 17.324526 | 706.28 | 249.27 | 4.643666 | 298.842 |
| 5 | 3 | 17.795996 | 725.50 | 256.06 | 4.837606 | 300.105 |
| 7 | 3 | 17.553425 | 715.61 | 252.57 | 4.806313 | 301.504 |
| 9 | 3 | 17.321209 | 706.15 | 249.23 | 4.776594 | 303.124 |

The 9 W policy gives up 0.846818 Wh of lower energy relative to the 2.16 W reference. It wins on sustained power under the stated constraints. Its computed energy spans 17.321209–17.533555 Wh. Model volume for thermal storage is 24.2 mL. The **external** cylinder for density is 24.529148 mL. The two secondary mass ranges yield 251.03–261.69 Wh/kg and 249.23–259.76 Wh/kg respectively. The most adverse mass is 69.5 g. These are scenario calculations using the [two source ranges](protocol.md). The mass of a particular cell and ancillary hardware remains unknown.

## Predeclared test

The [published prediction](https://github.com/clickbytes/HARMONY/commit/61ce015b148b5a38f573c5ae45638845e9066743) contains the 60 development solves and both predictions. The [evaluation log](../../evidence/G07.02/evaluation/checks.jsonl) checked local and remote main against the checkpoint before generating the 48 held-out runs. The [lock](forecast-lock.json) ties the method and its input bytes to that revision. No test cases were used to fit either method.

| Error against direct lower energy at 12 unseen policies | Linear | Nearest |
|---|---:|---:|
| Mean absolute, Wh | 0.00452292 | 0.17425850 |
| Maximum absolute, Wh | 0.011120 | 0.301512 |
| False passes / false exclusions | 0 / 0 | 0 / 0 |
| Pareto membership disagreements | 0 | 0 |
| Lost power relative to best direct pass, W | 0 | 0 |

All three interpolation success criteria passed. The lower energy estimates are predictions. For instance, the 9 W prediction of 17.322033 Wh exceeds the direct lower value by 0.000824 Wh. It offers no conservative guarantee at unseen settings. The interpolated peak was 303.148 K, vs the direct upper value of 303.124 K. The **0.026 K** margin is too small to support extrapolation without thermal evidence. An independent supplementary review checked this case at 1 s output spacing with SPMe on both grids. The maxima remained at the same endpoints. That check leaves other loads and unobserved continuous maxima open.

## Costs and replay

[Development data](../../evidence/G07.02/development.json) and [test data](../../evidence/G07.02/evaluation/holdout.json) contain rows of seconds, terminal V, A, mean K, Ah and Wh. The 108 solves yielded 4,778 samples. Across both partitions, the largest VI discrepancy was below 3.89e−8 W and the largest integrated energy discrepancy against elapsed time times power was below 2.28e−13 Wh. The mesh checks stayed below 0.00321% Wh and 0.000130 K. The solver reused the same material fits. Agreement here verifies numerical consistency within this study.

Follow the [offline commands](../../../applications/amperes/design/README.md) to score all policies, including 463 negative mutations. To reproduce the live traces, use the [G07.01 environment](../R-CELL/README.md) and its trusted absolute interpreter variable. Run each partition explicitly from the root with `python -B research/experiments/R-CELL-SEARCH/live.py development` and `python -B research/experiments/R-CELL-SEARCH/live.py holdout`. The latter requires the existing forecast lock. Compare parsed JSON with the two archives. [Four additional SPMe modules](spme-files.json) supplement the 11 module pins. The live solves used 38.731 and 31.846 seconds respectively. The second returned the same sparse matrix conversion warnings as the first. [Initial checks](../../evidence/G07.02/checks.jsonl) and the separate evaluation log preserve exit status and digests. With Selenium and a trusted installed ChromeDriver, `python -B research/experiments/R-CELL-SEARCH/browser.py PATH_TO_CHROMEDRIVER` checks 150 selections at two viewport widths.

## Next evidence

All six qualification gates remain unresolved. The high-impact question is whether independent, matched terminal power, voltage, energy and temperature observations under a specified thermal boundary would support the 9 W result. The surface temperature of a cell is a different observable from the model's volume mean. Resolving that difference requires a justified observation model and uncertainty statement. Cost, supply, safety qualification, repeatable manufacture and matched cycle retention require separate evidence.
