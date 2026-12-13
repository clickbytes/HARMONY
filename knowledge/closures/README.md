# A molecular coefficient for one diffusion mode

[The record](dimer.json) binds a center-of-mass diffusion coefficient to its training data, units, bath, composition, geometry, observable and supported times. It applies to a synthetic noninteracting population of Gaussian dimers at 300 K. The friction sets the long-time mobility. This coefficient cannot be used for a real ion, a liquid or another temperature.

| Quantity | Value |
|---|---:|
| Fitted D in m²/s | 1.24294638 × 10⁻⁸ |
| Approximate 95% sampling interval in m²/s | [1.22289196, 1.26300081] × 10⁻⁸ |
| Analytical D in m²/s | 1.24716939 × 10⁻⁸ |

[Calibration and uncertainty](../../research/experiments/R-MD/README.md) use twelve seed means. The bounds only describe random variation in the estimate. They exclude model error, the sampling noise of a new experiment and uncertainty in physical inputs.

## Rust API

`Closure::load(RECORD, PILOT)` checks the complete LF record digest and exact requested domain before executing the [G06.02 sealed column](../models/transport/) twice. `predict(time_ps)` supports 4, 8 and 16 ps. `report()` returns all three estimates and diagnostics. The CLI has one operation.

```sh
cargo test --manifest-path knowledge/closures/Cargo.toml --offline --locked
cargo run --manifest-path knowledge/closures/Cargo.toml --offline --locked --release -- suite
```

The measured ratio of first cosine amplitudes after 2 s in the dimensionless mapping is 0.820901251696 for the diffusion profile and 1 for the static control. For one eigenmode with fixed material properties and geometry, time evolution reduces to powers of that scalar. The Rust code matches D t divided by the squared half-wavelength in each system. The mapping uses 1 nm in the experiment and 1 m in the reference column. The original column keeps its own parameters. Only the normalized amplitude is transferred.

This is a numerical approximation to a diffusion semigroup. Its largest discrepancy from the corresponding continuum exponential over three predictions and six interval endpoints is 0.000073872. There is no arbitrary molecular field reconstruction. The [short-wave counterexample](../../research/evidence/G06.04/dimer.html) uses a separate analytical extrapolation, outside the Rust API.
