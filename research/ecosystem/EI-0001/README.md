# EI-0001 · How much can a pooled measurement tell us?

[Try the offline experiment](../../evidence/G04.04/split.html) · [Protocol and source pins](protocol.md) · [Rust implementation](../../../knowledge/scale/reduction-pair/) · [Evidence](../../evidence/G04.04/audit.json) · [Replay index](../../replay-index.json) · [Technical review](../../reviews/G04.04.md)

**A single number fails for the pooled prediction.** Two preparations with the same reported initial total of 1 mol leave different amounts of A after one second. The smallest possible worst error is 0.1590461864 mol. The allowed error is 0.01 mol. Both preparations conserve A plus B.

| What is known | What can be reported at one second | Decision |
|---|---|---|
| P · total, rates 1 and 3 s⁻¹ | Even the optimal midpoint of about 0.208833255 mol misses each extreme by 0.159046186 mol | Exclude a uniform point |
| I · same inputs, interval output | [0.049787068367863, 0.367879441171443] mol, rounded outward | Covers all splits |
| M · add a hypothetical central reading of 0.5 ± 0.03 | Worst error about 0.009542771 mol | Conditional point |
| M · reading of 0.5 ± 0.04 | Worst error about 0.012723695 mol | Exclude a uniform point |
| Control · both rates 1 s⁻¹ | Every split leaves exp(−1) mol | Point supported |

## Why the ambiguity survives exact integration

Let the initial cell amounts in mol be x and y, with x + y = 1. Their pooled observation is [1,1] applied to (x,y). Moving one mole along (1,−1) leaves that observation unchanged. Under the assumed [first-order law](https://openstax.org/books/chemistry-2e/pages/12-4-integrated-rate-laws), the target row at 1 s is [exp(−1), exp(−3)]. It changes along the same direction by Δ = exp(−1) − exp(−3) per mole. The equal-rate control gives zero change. These statements follow directly from the rows. The [nullspace](https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/resources/lecture-6-column-space-and-nullspace/) calculation is also checked with an independent numerical rank test.

**P.** Any common forecast p must have at least one endpoint error of Δ/2 mol or more by the triangle inequality. The midpoint attains that value since the target is affine over every real fraction from 0 through 1. The endpoint acceptance bands of radius 0.01 mol are disjoint. Refining a time grid or testing only the equal split does not change this argument.

**I.** The exact image is the interval from exp(−3) to exp(−1) mol. For k = 1,3 the terms of the exponential series decrease in magnitude beyond order 3. The [alternating series remainder](https://openstax.org/books/calculus-volume-2/pages/5-5-alternating-series) bounds each value strictly between the sums through orders 31 and 32. Rust evaluates the two rational sums by recurrence and extracts digits by long division. Multiplying the integer endpoint bounds by nonnegative complementary weights preserves order. Rounding interpolation outward adds less than one further femtomole per side. The two extreme inputs prove the interval without a probability model.

**M.** For reading g and absolute error δ let l = max(0,g−δ) and h = min(1,g+δ). The minimax error is Δ(h−l)/2 mol. At g = 0.5, the critical δ is 0.01/Δ ≈ 0.03143740893. A larger declared radius may work at the edge because the physically possible interval clips there. No reading was supplied, so there is no experimental support for this accuracy.

## Reproduction and limits

Run from the root with a local Rust toolchain, locked crate cache, Python, NumPy and jsonschema. On Windows append `.exe` to the final executable path if needed.

```sh
cargo build --manifest-path knowledge/scale/reduction-pair/Cargo.toml --release --locked --offline
python -B research/ecosystem/EI-0001/audit.py knowledge/scale/reduction-pair/target/release/harmony-reduction-pair
python -B -m unittest discover -s research/ecosystem/EI-0001 -v
```

The independent 90-digit reference uses decimal exponentials and direct exact rational sums. Across 2,002 preparations it found maximum absolute A or B error below 1.63e−16 mol and reported residuals below 2.23e−16 mol. The largest outward excess in the 36 selected readings and two pooled cases was below 1.79e−15 mol. All 1,000,001 central integer radii were checked for monotone decisions. The measured transition matched the analytical threshold. The original CLI replay matched byte for byte after the alternatives. Optional display verification uses Selenium and a locally installed compatible ChromeDriver with `python -B research/ecosystem/EI-0001/browser.py DRIVER_PATH`.

## Research routing and impact

[Two local questions](routing.json) distinguish the loss of spatial information from the information required to resolve it. The [prior inspection](protocol.md#partner-inspection) covers FRACTALS, PRISM, MATTER and SEED-G. HARMONY derived the answer locally. No external task, correspondence, response, partner endorsement or additional live gap was created. The original example stays triaged and excluded from study counts. Both routing and export of its ID remain refused.

An implementation that discards the split and forecasts remaining A with these unequal rates must retain an interval, acquire a sufficiently accurate observation or decline. The conservation account and the known-state single-cell law remain valid in their scopes. G05.01 can use this as a rejection control. Treat a change in rates, timing, admissible preparations, coupling, measurement guarantee or output as a new study. Preserve this negative result. General multiscale adequacy, empirical performance and H2 remain open.
