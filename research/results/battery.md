# Battery evidence · the 26 mK margin

[Explore the measured voltages and hypothetical temperature offset](../evidence/G07.03/evidence.html) from a local checkout. [Protocol](../ecosystem/EI-AMPERES/protocol.md) · [Evidence and replay](../ecosystem/EI-AMPERES/README.md) · [Machine-readable results](../evidence/G07.03/assessment.json)

**The 9 W policy remains unverified.** Its largest simulated sampled mean temperature was 303.123021 K, rounded upward to 303.124 K for screening. The [previous policy search](../experiments/R-CELL-SEARCH/README.md) allowed up to 303.150 K. Independent numerical checks including one-second output for this case support the calculated endpoint. Establishing physical performance still requires an appropriate observation.

## What the real measurements say

[Chen et al. (2020), Zenodo v1](https://doi.org/10.5281/zenodo.4032561) report three LG M50 cells under constant current. These measurements share provenance with the [parameter study](https://doi.org/10.1149/1945-7111/ab9050). The [transformation and attribution](../ecosystem/EI-AMPERES/SOURCES.md) cover the following derived comparison under CC BY 4.0. All three raw publisher checksums matched. We screened 18,935 records including 5,647 discharge readings in 15 groups. No group followed a 9 W constant terminal load. Even the group with the smallest maximum power departure missed by 2.74915 W at its worst sample.

At two nominal currents we compared voltage with the earlier [80-shell SPM](../experiments/R-CELL/README.md). Absolute currents stayed within 2% of their nominal values on all six selected traces. Linear interpolation in step time uses adjacent measurements at 300, 600, 900 and 1200 s. The crossing time uses the first descending bracket at 3 V. Differences below are measurement minus simulation. Extra digits in the archive aid replay and carry no claim of measurement precision.

| Cell | Current, A | ΔV at 300 s, mV | 600 s | 900 s | 1200 s | Δt to 3 V, s |
|---|---:|---:|---:|---:|---:|---:|
| 02 | 0.5 | 3.84 | 0.07 | -2.90 | -4.72 | -772.37 |
| 02 | 5 | -91.32 | -70.65 | -103.44 | -96.93 | -105.02 |
| 03 | 0.5 | 3.94 | 0.07 | -2.70 | -4.92 | -755.12 |
| 03 | 5 | -83.33 | -63.03 | -96.03 | -90.01 | -97.51 |
| 04 | 0.5 | 3.64 | 0.07 | -2.70 | -4.72 | -800.89 |
| 04 | 5 | -83.60 | -63.02 | -95.61 | -88.89 | -97.14 |

Mean absolute voltage differences were **2.86 mV at 0.5 A and 85.49 mV at 5 A**. At 0.5 A, early voltage agreement coexisted with a measured crossing 755–801 s earlier than the model. At 5 A all 12 voltages were lower, and all three cells reached 3 V about 97–105 s earlier. Across both groups the mean and maximum absolute differences were 44.17 and 103.44 mV.

These are descriptive comparisons at preselected times. Initial preparation, current variations, chamber history, sensor transfer and model assumptions can all affect them. The chamber channel was not held at the exact simulated 298.15 K throughout. These traces cannot isolate one error mechanism or decide constant-power performance. The cell-temperature channel is treated as surface temperature per the dataset description. [A study of M50T cells](https://pure.coventry.ac.uk/ws/portalfiles/portal/94810489/Amietszajew2024VoR.pdf) also distinguishes surface and internal temperatures. It supplies no M50 observation map here.

## What information would change the decision?

Consider two equal volumes and a hypothetical observation of the outer one at 303.100 K. If the hidden inner volume is at 303.150 or 303.250 K, the means are 303.125 and 303.175 K. The same reading permits opposite classifications without an additional constraint. This algebraic example establishes ambiguity for the stated observation. It makes no claim that either profile occurred.

For each of 2,001 common upward allowances applied to the modeled sampled maxima, we recomputed the highest passing power with the original energy constraints and tie rules. All selections below stop at 3 V.

| Added allowance, mK | Selected power, W |
|---|---:|
| 0–26 | 9 |
| 27–1646 | 7 |
| 1647–2000 | 5 |

The 26 mK margin concerns the rounded simulation. To test the same objective with evidence, an independent archive must bound the volume-mean maximum on the original schedule through cutoff. The upper endpoint must be at most 303.150 K to support the temperature criterion. A bound that straddles the threshold leaves the decision unresolved. No measured correction or uncertainty distribution has been supplied.

## Feedback disposition

`research:HARMONY/GAP-0004` is triaged as missing data. `research:HARMONY/EI-AMPERES` v1 retains the [local request](../ecosystem/EI-AMPERES/request.json). AMPERES is the proposed validation owner, with PRISM advising on the missing observation and correlated uncertainty. No issue, message or partner change was made. A future response needs independent review and replay before any accepted version changes. All six physical qualification requirements remain open. No operating or safety recommendation follows.
