# What an observer can learn from a conserved amount

[Interactive comparison](evidence/G04.03/observation.html) · [Run the experiment](../tests/observability/README.md) · [Protocol](protocols/observation.md) · [Observed values](evidence/G04.03/audit.json)

## One total, three preparations

Each synthetic system starts with 1 mol shared by A and B. C is empty and isolated. The forward and reverse rates are 0.15 and 0.05 per second. There is no inflow. In the ideal solution the sum T = A + B stays constant. A follows

```text
A(t) = T/4 + (A(0) − T/4) exp(−0.2 t)
```

With t in seconds, two different initial values of A remain separated by their original difference times exp(−0.2 t). The separation shrinks. Waiting for more data can reduce the contrast of an individual local reading.

| Starting amount in A | Total available at 2 s | A sampled at 5 s and available at 7 s |
|---:|---:|---:|
| 1 mol | 1.000000 mol | 0.525910 mol |
| 0.5 mol | 1.000000 mol | 0.341970 mol |
| 0 mol | 1.000000 mol | 0.158030 mol |

The controller cannot distinguish these preparations from the total alone, even at the last deadline. No readings arrive before 2 s. A reading of A first separates all three at 7 s. The [comparison API](../crates/harmony-observe/src/lib.rs) compares histories only under the same channel policy and deadline. It distinguishes missing observations, identical histories, different histories and incompatible requests. Agreement on a finite set of sensor ticks cannot prove unique recovery of a continuous state.

### Which total is reported

For this network each internal transfer cancels in the sum. The observable total is the checked initial aggregate plus the analytical integral of the specified inflow. This assumes a known boundary. The solver still checks each stock and its accounting separately. The reported aggregate is derived from the conservation law and cannot independently validate that law.

The initial implementation digitized the sum of the simulated stocks at each time. With exactly 5/128 mol initially in A, the first tick read 39,062 µmol and later samples read 39,063. Starting in B instead gave 39,062 throughout. This apparent information about the preparation came from integration drift next to a rounding boundary. [Replay the counterexample](../tests/observability/edge.py). The corrected histories agree whenever the initial binary64 aggregate and boundary history agree, for successful runs using the same clock.

The micromole digitizer rounds the scaled binary64 value to the nearest integer, ties to even. For instance, 0.0001255 mol scales to 125.49999999999999 in binary64, giving 125 µmol. Exact decimal tie rounding would give 126. A future requirement for decimal inputs at such boundaries would need a separate precision contract.

## Detector order

Consider a detector that reports the excess above 0.6 mol, or zero below threshold. Pooling 0.5 and 0.5 mol first gives a 0.4 mol response. Thresholding each amount before summing gives zero. With the whole mole in A, both orders give 0.4 mol. With a zero threshold both methods return the same total for every nonnegative preparation here. Changing the measurement process changes the question.

## Five different sources of uncertainty

| Source | Treatment for this experiment |
|---|---|
| Numerical | The largest sampled stock discrepancy against 80-digit arithmetic is below 3.527e−12 mol. This is a measured test discrepancy over 93 time points across three runs. |
| Parameter | In a separate sensitivity calculation the two initial amounts have supplied standard uncertainties of 0.003 and 0.004 mol. Their correlation is an explicit input. |
| Model form | Unassessed. No laboratory data were used to test the first-order law. |
| Boundary | Zero inflow is fixed by the study design. The ramp regression separately exercises known inflow. |
| Measurement | The ideal rounding half-width is 0.5 µmol. Conversion and integration errors are separate. No random sensor noise was simulated. |

These entries answer different questions. In particular, treating the half-width as a standard deviation would need a measurement model. The reported inputs cannot justify an overall confidence interval.

### Why the correlation is needed

The sensitivity calculation allows both initial amounts to vary. It does not impose an exactly known total. For a linear output with sensitivities a and b, marginal standard uncertainties s and u, and correlation ρ, the variance is

```text
(a s)² + (b u)² + 2 ρ (a s)(b u)
```

This is the linear case of [NIST Technical Note 1297, Appendix A, equation A-3](https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-appendix-law-propagation-uncertainty). The total has weights (1, 1). For A(t), the weights are (0.25 + 0.75 exp(−0.2 t), 0.25 − 0.25 exp(−0.2 t)). The rates are assumed exact. [Rust](../crates/harmony-observe/src/uncertainty.rs) evaluates a nonnegative form with product residuals to reduce cancellation. The [independent calculation](../tests/observability/audit.py) evaluates the expanded expression directly.

| Correlation | Standard uncertainty of total | Standard uncertainty of A at 5 s |
|---:|---:|---:|
| −1 | 1.0000 mmol | 0.9456 mmol |
| 0 | 5.0000 mmol | 1.6996 mmol |
| +1 | 7.0000 mmol | 2.2098 mmol |
| Unknown | Unresolved | Unresolved |

The two-input routine admits finite nonzero magnitudes from 1e−12 to 1 for sensitivities and marginal uncertainties, plus exact zeros. Standard uncertainties must be nonnegative and correlation must lie in [−1, 1]. If either contribution is zero, correlation drops out. Otherwise missing correlation stays unresolved. Repeated readings inherit the same initial conditions. Treating them as independent measurements would require additional justification.
