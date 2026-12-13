# A spin in a fixed effective field

HARMONY owns `harmony-quantum` 0.1.0, a CPU reference for closed, two-level unitary dynamics. See the [physical contract](../../../research/protocols/quantum.md) and [independent checks](../../../tests/quantum/README.md).

```rust
use harmony_quantum::{DRIVES, Spin, preparations};
let z = Spin::new(DRIVES[0], 4096).unwrap();
let series = z.trajectory(preparations()[2], 4).unwrap();
let probability_y_plus = series[4].probabilities[1][0];
assert!((probability_y_plus - 1.0).abs() < 1e-6);
```

Supply one of five angular rate vectors or its negative in rad/s, one of five step counts per second and an ordered pair of complex amplitudes. Return both propagator columns in row-major U, state, X/Y/Z probabilities in (+,−) order and energy relative to the spectral midpoint in joules. The CLI takes no arguments. It rejects extra arguments with exit 2 and no observations. A successful invocation emits one JSON array per preparation, ordered by drive, rate, preparation. Each array holds the drive, rate, initial state and frames. Complex numbers are [real, imaginary]. Tick k denotes k/16 s.

For B = ω·σ Δt / 4 we use B² = |ω|² Δt² I / 16 to simplify the Cayley step (I+iB)⁻¹(I−iB). Its eigenvalues have magnitude one in exact arithmetic. Its half rotation angle is 2 atan(|ω| Δt / 4), which explains the accumulated phase lag. The model uses num-complex for binary64 arithmetic and the SHA-checked SI-2019 library for h. There is no adaptive step, filtering, renormalization or probability clipping. Small roundoff excursions outside [0,1] are retained for diagnosis. Do not feed them directly to a sampler.

The checked region is the seven stated preparations, five drives, 0 to 2 s and one inverse trip. The API accepts finite spinors with squared norm error up to 3e−12 to allow the computed endpoint to be reversed. Repeated chaining, arbitrary preparations and the interpretation of a real device are outside this evidence. Only 4096 steps/s passed the full accuracy grid. Physical uncertainty is unquantified.
