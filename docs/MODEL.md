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

All inputs are f64. The return value is `Some([a, b])` in mol. Negative or nonfinite arguments and nonfinite sums of amounts or rates yield `None`. Valid zero duration, both zero rates, an empty system and a stationary one-way endpoint preserve the initial state exactly. These identity paths can retain subnormal inputs.

Otherwise both analytical stocks are strictly positive. The implementation returns `None` if either computed value is nonfinite or smaller than `f64::MIN_POSITIVE` (about 2.22507e−308 mol), or if the relative total residual exceeds eight binary64 epsilons. This rule deliberately declines some representable subnormal results. Treat refusal as unsupported and never substitute zero. The [numerical protocol](../research/protocols/exchange.md) specifies test error limits and separate controls for each component.

## Exact solution

Let k₊ be forward, k₋ reverse, N = A₀ + B₀ and K = k₊ + k₋.

```text
dA/dt = −k₊ A + k₋ B
dB/dt =  k₊ A − k₋ B
A(t) = A₀ exp(−Kt) + N (k₋/K) [1 − exp(−Kt)]
B(t) = B₀ exp(−Kt) + N (k₊/K) [1 − exp(−Kt)]
```

The final two lines apply when K > 0. Kt is dimensionless. The implementation uses `exp_m1` for short steps. It scales a tiny rate fraction by a power of two before multiplying by the total, then scales back. When Kt is subnormal the first-order moved amount is N times the incoming rate times t, with a relative truncation error far below binary64 precision. For Kt above 700 the implementation applies two half-decays so that a very large initial stock can retain a representable tail.

When a stock and its equilibrium value are within a factor of two, interpolate between them using a fused multiply-add. This reduces rounding loss when two small terms would separately become subnormal. Farther from equilibrium the implementation adds nonnegative contributions to avoid cancellation. Very close to a floating-point boundary a rounded value can still trigger refusal. In particular a finite total near f64::MAX can produce individually rounded stocks whose sum overflows.

## Reading the example

The CSV has 31 samples at integer seconds from 0 to 30. Each row starts from the same initial condition. With K = 0.20 s⁻¹, the characteristic time is 5 s. Equilibrium is 0.25 mol A and 0.75 mol B. At 30 s the output is still slightly displaced from equilibrium.

```csv
seconds,a_mol,b_mol
0,1.000000000,0.000000000
```

To switch rates after 10 s, run the first interval, then pass its final amounts to the second call with the new rates. To reach 30 s the second duration is 20 s.

## Verification limits

Reproduce the [historical failures](../research/baseline.md#four-local-arithmetic-failures) from the archive via `python tools/replay_baseline.py`. Check the current source with `cargo test --locked --offline --test exchange_extremes` and `python tools/check_exchange.py --release`. A fixed Decimal corpus tests the candidate repair against component and balance bounds. The sample does not prove a global relative-error bound for all f64 inputs.

The scalar law contains no electrode potential, counter-reaction, temperature response or work law. A fraction of B alone cannot determine Wh.
