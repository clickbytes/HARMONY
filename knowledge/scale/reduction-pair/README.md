# Two-cell reduction at one second

Local HARMONY reference candidate `knowledge:HARMONY/reduction-pair` 0.1.0. [Interval record](interval.json) · [Frozen study](../../../research/ecosystem/EI-0001/protocol.md) · [Results and controls](../../../research/ecosystem/EI-0001/README.md)

Use the fixed Rust implementation from the repository root.

```sh
cargo test --manifest-path knowledge/scale/reduction-pair/Cargo.toml --offline --locked
cargo run --manifest-path knowledge/scale/reduction-pair/Cargo.toml --offline --locked --release -- pooled
cargo run --manifest-path knowledge/scale/reduction-pair/Cargo.toml --offline --locked --release -- reading-ppm 500000 30000
```

The two closed cells contain 1 mol A in total and no B initially. The clock starts at preparation. Independent irreversible first-order laws with constant rates 1 and 3 s⁻¹ act for exactly 1 s. The control uses 1 and 1 s⁻¹. Cell 1 holds an unknown fraction of the original A. The exact model is assumed. The test contains no calibration, empirical input or rate uncertainty.

- `Experiment::new(Rates::Unequal).assess(Information::Pooled)` computes a closed range across every admissible allocation. Return values for A and minimax error are integer femtomoles. Divide by 10¹⁵ for mol. The endpoint bound in the manifest limits excess due to rounding. It does not measure uncertainty in the chemistry or promise a 0.01 mol point.
- `Information::Additional(Reading::new(center_ppm, radius_ppm)?)` requires two integers from 0 to 1,000,000. Each is a dimensionless absolute fraction in millionths. The radius bounds absolute error in the fraction. Intersect the interval with [0,1]. Any supported point is conditional on that bound. The CLI accepts only canonical decimal integers and returns 2 on rejected input.
- `Decision::PointWithinLimit` supplies an explicit integer midpoint whose worst error is at most 10¹³ fmol. `PointExcluded` requires the certified lower bound to exceed the limit. `Unresolved` covers an inconclusive bound. Neither of the latter two supplies a point.
- `fine` is a separate evaluator that accepts a known preparation for testing, calls the pinned single-cell exchange twice and returns binary64 mol. `replay` also invokes the G04.01 tutorial reader on both sides of the comparison. The ensuing resolution grid is solely for numerical checks. The prediction sees no preparation label.

The [knowledge schema](../../../schemas/knowledge/artifact-v1.schema.json) supports the pooled interval I as two endpoints in mol. It lacks a fraction unit and the decision type, so the linked measurement M and the point decision P are documented here and in the replay record. The existing semantic checker admits only two named evolution records. Its refusal of this new candidate is expected. No generic binding, registry publication, upstream licence, release or change to a previous pin is implied. Source licence remains unspecified for local use. All executable bindings are fixed in the crate, with Cargo dependencies locked locally.
