# Reversible exchange A ⇌ B

[Source](../src/exchange.rs) · [Example](../examples/exchange.rs) · [Home](../README.md)

## Assumptions

Each conversion consumes one unit of one species and produces one unit of the other. The system is closed and well mixed. Both first-order rates remain constant during a call. Conservation of total moles follows from this particular 1:1 stoichiometry. Other reactions may change total moles while conserving mass and charge.

## Rust API

```rust
use harmony_core::exchange;
let [a, b] = exchange(1.0, 0.0, 0.15, 0.05, 30.0).unwrap();
assert!((a + b - 1.0).abs() < 1e-12);
```

| Argument in call order | Unit | Meaning |
|---|---|---|
| a, b | mol | Initial amounts |
| forward | s⁻¹ | Rate constant for A → B |
| reverse | s⁻¹ | Rate constant for B → A |
| seconds | s | Elapsed time since the supplied state |

All inputs are f64. The return value is `Some([a, b])` in mol. Negative or nonfinite arguments and nonfinite sums of amounts or rates yield `None`. Handle that case explicitly for user data. Zero time or two zero rates preserve the initial state for valid inputs.

## Exact solution

Let k₊ be forward, k₋ reverse, N = A₀ + B₀ and K = k₊ + k₋.

```text
dA/dt = −k₊ A + k₋ B
dB/dt =  k₊ A − k₋ B
A(t) = A₀ exp(−Kt) + N (k₋/K) [1 − exp(−Kt)]
B(t) = B₀ exp(−Kt) + N (k₊/K) [1 − exp(−Kt)]
```

The final two lines apply when K > 0. Kt is dimensionless. The implementation uses `exp_m1` to avoid subtracting nearly equal numbers for short steps. At very large Kt the transient can underflow to zero. Accuracy at extreme scales remains uncharacterized.

## Reading the example

The CSV has 31 samples at integer seconds from 0 to 30. Each row starts from the same initial condition. With K = 0.20 s⁻¹, the characteristic time is 5 s. Equilibrium is 0.25 mol A and 0.75 mol B. At 30 s the output is still slightly displaced from equilibrium.

```csv
seconds,a_mol,b_mol
0,1.000000000,0.000000000
```

To switch rates after 10 s, run the first interval, then pass its final amounts to the second call with the new rates. To reach 30 s the second duration is 20 s.

## Verification limits

The [readiness audit](AUDIT.md) reproduces a nonfinite output and loss of a representable small population for extreme finite inputs. The documented input checks alone do not guarantee a finite, accurate result.

Tests cover irreversible half-life, nonnegativity and conservation at five times, the long-time limit, stationary rates and invalid forward rates and times. The source tolerances apply only to those fixtures. Further tests should cover overflow, extreme rate ratios and equivalence of one step and two substeps. No electrode potential, counter-reaction, temperature response or work law is present. A fraction of B alone cannot determine Wh.
