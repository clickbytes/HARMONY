# Composing two transfer processes

[Protocol](../research/protocols/composition.md) · [Interfaces](../crates/harmony-core/src/lib.rs) · [Compiler](../crates/harmony-composer/src/lib.rs) · [Evolution](../crates/harmony-composer/src/evolution.rs) · [Controls](../crates/harmony-composer/tests/contract.rs)

A closed pair contains 1 mol in A and none in B. Reversible exchange alone puts about **0.748141 mol** in B after 30 seconds. Add an independently specified transfer of 0.01 mol/s from A to B for the whole interval. B now contains **0.798017 mol**. Why does adding 0.3 mol of throughput change the final amount by only about 0.05 mol?

As the additional transfer fills B, the reverse flow increases and the forward flow falls. Both processes act on the same state. At 30 seconds the new ledger assigns 0.498017 mol to net exchange and 0.300000 mol to the prescribed transfer. Adding the prescribed amount to the original trajectory at the end would give an impossible 1.048141 mol in B.

## Reproduce the comparison

Run from the checkout root with Rust 2024 and cached dependencies. These read-only examples write one JSON object per invocation to stdout. Exit 2 reports a rejected case on stderr. Supply a trusted checkout root after the case when using the built executable outside the repository.

```sh
cargo run --manifest-path crates/harmony-composer/Cargo.toml --locked --offline --example compose -- exchange
cargo run --manifest-path crates/harmony-composer/Cargo.toml --locked --offline --example compose -- metered
cargo run --manifest-path crates/harmony-composer/Cargo.toml --locked --offline --example compose -- thermal
```

Look at `samples[30].stocks` and `samples[30].postings`. Values are in the top-level `unit`. Each ledger row contains changes in A, B order, integrated from zero to the listed second. **Do not sum rows over time.** Each sample is a fresh solution from the original state. A null temperature means temperature is inapplicable to the amount case.

| Case | What is supplied | Independent check |
|---|---|---|
| exchange | [Scenario](spec/exchange.json), first-order rates 0.15 and 0.05 per second | Original scalar implementation, locked endpoint, [archived trace](../research/runs/exchange/trace.csv) and Decimal solution |
| metered | Same amount scenario plus a synthetic 0.01 mol/s internal transfer | Shifted equilibrium and separate integrated flows. The original registry provides the base inputs only |
| thermal | [Scenario](spec/thermal.json), [capacities and reference temperature](../examples/thermal/context.json) | Same scalar controls, [archived energies](../research/runs/thermal/trace.csv), SDK temperature decoder and independent calculation |

The [example](../crates/harmony-composer/examples/compose.rs) invokes the G02.05 resolver for a pinned reference calculation. It rechecks the digest of each input it parses. The resolver computes its own reference endpoint. It never supplies the stocks being tested to the composer. The extra flow is explicitly declared by the metered example and does not change any registry entry. All data are synthetic.

## What runs

The [interface crate](../crates/harmony-core/Cargo.toml) uses the private package name `harmony-interactions`. The existing root package retains `harmony-core` and its scenario unit type. The [composer](../crates/harmony-composer/Cargo.toml) accepts typed Rust requests. This snippet is for a Rust consumer of that crate.

```rust
use harmony_composer::*;

fn sample() -> Result<Observation, Error> {
    let pair = State { unit: Unit::Moles, stocks: [1., 0.] };
    let request = Request::laboratory(pair, 30., vec![
        Binding::new(Parameters::Exchange {
            forward_per_s: 0.15,
            reverse_per_s: 0.05,
        }),
        Binding::new(Parameters::Meter { mol_per_s: 0.01 }),
    ]);
    let plan = compile(&request)?;
    let result = plan.evolve()?;
    plan.check(&result)?;
    Ok(result)
}
```

1. The caller supplies laws explicitly. Each binding must match a versioned built-in identifier and its parameter type. The two ports must agree with the state, orientation, laboratory frame and interval. The compiler checks all required claims exactly once. It refuses missing, duplicate and extra owners. The plan holds a copy of the validated inputs.
2. Stores A and B own their own state and reservoir. Each process owns one flux. There is no external reservoir, event or spatial field in this profile. Event and field claims are rejected. The engine alone posts the signed changes. The observer sees the before and after stocks, interval, contributions and residual.
3. Both processes read the same initial conditions. Let x(t) be the net amount transferred from A to B. The two stocks are A₀ − x and B₀ + x. Exchange contributes j₀ − s x, with j₀ = k₊A₀ − k₋B₀ and s = k₊ + k₋. The meter contributes a signed constant p. An omitted law contributes no term.
4. Integration with x(0) = 0 gives x(t) = (j₀ + p) d, where d = (1 − exp(−s t))/s for s > 0 and d = t at s = 0. The implementation uses `exp_m1` for the exponential difference. The exchange contribution is j₀ d + p(d − t), and the meter contributes p t. Each signed contribution appears once with opposite changes in A and B.
5. The invariant check compares the ledger, both final stocks, interval and residual with the plan. A duplicated transfer can conserve the total while moving the wrong amount. The Rust controls include that counterexample. Checking a ledger against the same implementation detects corruption. The separate Decimal solution tests the calculation itself.

## Boundaries and verification

One interval begins at 0 s and lasts at most 30 s. Each initial stock is in [0, 32] mol or J. First-order rates are in [0, 1] s⁻¹. Only amounts admit the signed meter, with magnitude at most 1 mol/s. The minimum nonzero input magnitude is 2⁻²⁰ in its declared unit. Both endpoints must stay nonnegative. For the affine solution the sign of dx/dt stays fixed or zero, so interior values lie between the endpoints. Negative stocks, undetectable nonzero updates at a store and invalid ledgers cause refusal.

A decimal literal can represent a value slightly above or below the intended input after conversion to binary64. For a pure meter, one fused multiply-add tests the remaining stock before accepting depletion. For coupled dynamics, the engine uses the discarded parts of the products and subtraction to detect uncertain cancellation. It refuses ambiguous near-empty results using a margin for arithmetic error and the difference between the two calculated net transfers. This conservative guard can also reject legitimate cases. It does not certify interval bounds for the transcendental function. The original reviewer counterexamples are [regression tests](../crates/harmony-composer/tests/contract.rs).

The specified tolerance of 2e−12 in each observable's unit applies to the [frozen controls](../research/protocols/composition.md). The input box is an admission check and carries no uniform relative accuracy guarantee. Neither the work needed to drive the imposed flow nor additional physical reservoirs are modelled. Events, spatial transport, changes of scale, empirical validation and the H1 comparison need separate evidence.

```sh
cargo test --manifest-path crates/harmony-core/Cargo.toml --locked --offline
cargo test --manifest-path crates/harmony-composer/Cargo.toml --locked --offline
cargo build --manifest-path crates/harmony-composer/Cargo.toml --example compose --release --locked --offline
python -B crates/harmony-composer/tests/audit.py crates/harmony-composer/target/release/examples/compose.exe
```

Omit `.exe` on platforms without that suffix. The [audit](../crates/harmony-composer/tests/audit.py) uses 80-digit arithmetic and checks all 93 samples, individual transfers, thermal readouts, archived controls, repeatability and refusal of missing or changed inputs. See the [source review](../research/protocols/composition.md#source-decisions) for the comparison with BABE, Modelica and FMI.
