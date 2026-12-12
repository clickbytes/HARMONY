# Two-cell scale bridge SDK

[Model assumptions](../../knowledge/scale/README.md) · [Executable example](examples/interpret.rs) · [Comparison](../../tests/scale/README.md) · [Review](../../research/reviews/G05.01.md)

Use the local Rust crate `harmony-scale-bridge` 0.1.0 via a Cargo path dependency. Run this example from the HARMONY root.

```sh
cargo run --manifest-path sdk/scale_bridge/Cargo.toml --locked --offline --release --example interpret
```

The example reduces a chemical preparation to its amounts and a thermal preparation to its excess energy. It asks for several outputs from each reduced state. It has no access to the original split during prediction.

## State conversion

- `Cells::restrict()` sums the two ordered cells for each extensive stock separately. In `Cells::Chemical`, A and B use integer micromoles. In `Cells::Thermal`, excess above the shared reference uses integer millijoules. There is no implicit float conversion. The result is a `Total`. Any sum above `u32::MAX` returns `Overflow`.
- `Total::prolong(constraint)` returns an unweighted `Ensemble` with the total and an optional independent observation. Use `Constraint::Unobserved` for the whole grid. A fraction reading applies only to initial A of 1 mol and no B. Its allowed span is clipped to [0,1] under the EI-0001 convention. A thermal constraint is a closed range inside [0,total] mJ. Invalid or incompatible bounds fail. A constraint asserts new information. The API cannot verify a sensor or infer that the observations are truthful.
- `cardinality()` is a `u128` count. `member(i)` returns the ordered cells at zero-based index i or `OutsideEnsemble`. Both require constant storage. Increasing first-cell A is the outer index and increasing first-cell B the inner index. The thermal index enumerates increasing first-cell energy. Enumeration order conveys no probability. Even a one-member set identifies a preparation only under its grid and constraints.
- `forecast(request)` uses the full set and the stated observable. It never picks a member. Unsupported precision or a finer spatial request cannot silently activate a more detailed model.

## Request fields

| Axis | Supported | Boundary |
|---|---|---|
| Space | Two cells reduced to one pool | Individual output space declined |
| Time | Elapsed integer seconds from the initial state | Chemistry 0 and 1 s, thermal 0 through 30 s |
| Energy | Absent from the amount model, explicit common-reference excess for the thermal model | No conversion between amount and energy |
| Observable | Remaining A point or range, combined A+B, capacity-weighted temperature | A missing local temperature is not supplied by a pooled mean |
| Model | First-order irreversible conversion with one of two rate pairs, or constant-capacity insulated pair | No substitution between profiles |

The `Forecast` variant gives the relevant units and error contract. A point has a certified absolute error bound and limit in femtomoles. An interval carries a per-endpoint rounding tolerance in femtomoles. A+B is an exact conserved count of micromoles in a widened integer. The mean specifies a numerical comparison tolerance in K. `PointExcluded` carries a lower and upper bound on the minimax error. `Unresolved` makes no exclusion claim. The output of `forecast` is an observable, never an updated fine state.

## Implementation boundary

The prior [reduction crate](../../knowledge/scale/reduction-pair/README.md) owns the fraction reading, clipping convention and continuous chemical bound. Its public API exposes the span via an assessment. Prolongation asks for that span using the equal-rate control and discards all kinetic outputs. This incurs an extra fixed assessment for a constrained chemical set. The requested forecast uses its actual rates. Thermal prediction uses the [temperature decoder](../decoder/README.md) with exact synthetic assumptions. The comparison executable separately calls the closed-pair CPU evolution law. The local Rust API has no foreign ABI, loader or registry admission and uses no remote input.
