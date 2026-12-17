# Material time — the R-TIME injection study

Proposed work · 2026-12-17 · HARMONY

[Shared protocol and project map](https://github.com/clickbytes/SPECIAL-THEORY-OF-OBJECTIVITY/blob/main/docs/material-time.md)

## R05–R06 and R10 · Extend the synthetic comparison

Use [R-TIME](../research/experiments/R-TIME/README.md) and the [moving calorimeter](moving-calorimeter.md) as starting points. Keep the existing reviewed example intact. Generate paired rates with hidden settings and a separate truth file.

| Injection | Expected behavior |
| --- | --- |
| Common scaling of all channels | Pair ratios cancel it. Independent trajectory calibration can detect it. |
| Channel A only at setting 2 | K shifts by the injected multiplier. |
| Shared gain and temperature drift | Preserve covariance and estimate differential thermal sensitivity. |
| Missing cell or duplicated rest estimate | Block the corresponding inference. |

Freeze random seeds, noise grid, equivalence margin, sample size, false-positive budget and target power before revealing the labels. Compare log contrasts with the full count model. Report coverage, power, false positives and failures by noise level. Three clocks yield only two independent pair contrasts per setting change. Keep all outputs synthetic and leave G10.05 acceptance unchanged.
