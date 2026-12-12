# Which quantities survive pooling?

[Run the SDK](../../sdk/scale_bridge/README.md) · [Inspect the chemical interval](reduction-pair/README.md) · [Check the evidence](../../tests/scale/README.md)

HARMONY local reference candidate `knowledge:HARMONY/two-cell-bridge`, version 0.1.0, kind bridge, unspecified licence for local use. The [implementation](../../sdk/scale_bridge/src/lib.rs) uses [observable-specific closures](../../sdk/scale_bridge/src/closure.rs). See the [frozen inputs](../../tests/scale/protocol.md) and [implementation digests](../../research/reviews/G05.01.md). This is an engineering check on two synthetic models. Neither has a measured uncertainty distribution or an independent empirical prediction.

## The round trip

A projection P sums each integrated stock over cells. Reconstruction R returns a set of grid states. For first-cell amount i and total n, the second cell holds n−i. A and B allocations vary independently because this model specifies no local capacity constraints. Without observations there are (nA+1)(nB+1) ordered chemical allocations or nE+1 energy allocations. A constraint shortens the appropriate integer range. The sum of each pair is the declared total by construction, so every member x of R(z) satisfies P(x) = z. This identity does not tell us which member was observed.

The units are whole µmol or mJ at initialization. No input below the reference temperature, fractional grid count or interpolation is supported. The time evolution used in the test is continuous and never rounds back onto the initial grid. This example does not model spatial flux or a transition across an energy spectrum.

## Chemical amounts

For two isolated cells initially containing 1 mol of A and no B, the same restriction supports three different conclusions.

1. Total A+B is conserved irrespective of the two rates. The code also accepts other representable nonnegative A and B totals for this observable alone.
2. With both forward rates equal to 1 s⁻¹, the pooled A obeys the same first-order equation and loses no predictive accuracy in exact arithmetic.
3. At 1 and 3 s⁻¹ the sum row [1,1] of the A subsystem becomes [−1,−3] s⁻¹ on multiplication by the generator. It is no longer proportional to [1,1]. This is the two-dimensional case of the [linear lumping test](https://academic.oup.com/bioinformatics/article/37/12/1732/6126795). The [separate finite-time argument](../../research/ecosystem/EI-0001/README.md) rules out a pooled 0.01 mol point at 1 s and supplies a closed interval. An optional first-cell fraction reading comes with its own maximum absolute error in millionths. The bound uses the whole continuous interval, including splits between grid points.

## Insulated bodies

Reuse the [archived pair](../../examples/thermal/context.json) with capacities 2 and 6 J/K, common reference 300 K and 0.30 W/K conductance. Treat each body as uniform with constant heat capacity and no external work, loss or phase change. For total excess E = 20 J the capacity-weighted mean is 300 K + E/(8 J/K) = 302.5 K at all times. This follows from [energy balance](https://openstax.org/books/university-physics-volume-2/pages/1-4-heat-transfer-specific-heat-and-calorimetry). A 20 J and 0 J allocation gives initial temperatures 310 and 300 K. A 5 J and 15 J allocation gives two temperatures of 302.5 K. Both represent the very same pooled state.

For the comparison, the temperature difference decays with rate 0.30(1/2+1/6) = 0.20 s⁻¹. Add three quarters of that difference to the mean for the first temperature and subtract one quarter for the second. These independent analytical values check the projected numerical solution. The SDK declines the individual temperature. Observation constraints may narrow an ensemble, but no local temperature solver is exposed by this closure.
