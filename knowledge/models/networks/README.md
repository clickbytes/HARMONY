# Transport between three compartments

[Explore the saved simulations offline](../../../research/evidence/G03.02/network.html) · [Numerical data](../../../research/evidence/G03.02/comparison.json) · [Protocol](../../../research/protocols/network.md) · [Reproduce the tests](../../../tests/network/README.md)

A changing inflow enters A. Material can move in either direction between A and B, and between B and C. After 30 seconds the system contains **1.75 mol**. About **0.932 mol** is in C, even though no material entered C directly from the outside.

Open the HTML file locally, switch to **Closed pair** and play the same 30 seconds. C stays empty and the total stays at 1 mol. Try one step per second, then 16. The curves look very similar at this scale. The displayed peak error measures differences too small to see on the graph.

## Run a case

Use a trusted local checkout with cached dependencies and Rust 2024. From the repository root run

```sh
cargo run --manifest-path crates/harmony-solvers/Cargo.toml --release --offline --locked --bin harmony-network -- knowledge/models/networks/ramp.json 32
```

Replace [ramp.json](ramp.json) with [pair.json](pair.json) to disconnect C and turn off the inflow. The last argument selects 1, 2, 4, 8, 16 or 32 integration steps per simulated second. The read-only command prints a complete JSON comparison on stdout. Errors exit 2 with diagnostics on stderr. No run directory is created. The earlier closed-pair CLI retains its own contract.

## Model record

| Field | Definition |
|---|---|
| Kind and owner | HARMONY synthetic interaction model and CPU reference calculation, G03.02 |
| Identity | `linear_transport_3/1` under `harmony.network/1`, with [input schema](network.schema.json) |
| Entry | [Network::parse](../../../crates/harmony-solvers/src/input.rs), then [Network::simulate](../../../crates/harmony-solvers/src/lib.rs) |
| Scope | A single conserved material, three well-mixed stores, constant rates, linear inflow, laboratory frame. No external outflow or other sources |
| Inputs | A, B and C at zero in mol, four nonnegative rate constants in s⁻¹, starting inflow in mol/s and its slope in mol/s². All are assumptions. Rate data are synthetic |
| Outputs | Seconds, stocks in A/B/C order, cumulative signed AB/BC transfers, cumulative input, total and residual in mol. Initial conditions are included. Each run also gives the input byte hash, method, step count, rate evaluations and signed matrix |
| Lineage | [Common stage rule](../../../docs/MATHEMATICAL_FOUNDATION.md#evolution-and-balances), [G03.01 rate calculation](../../../crates/harmony-core/src/lib.rs), [scenario and dependency digests](../../../research/protocols/network.md#frozen-input-hashes) and [locked build](../../../crates/harmony-solvers/Cargo.lock) |
| Evidence and uncertainty | Numerical comparisons on two fixed fixtures. No measured parameter uncertainty or physical validation. Executable versions and evidence live in the [technical review](../../../research/reviews/G03.02.md) |

Use the same stock snapshot for both rates at each stage. The first signed rate is J₁ = kAB A − kBA B. The second is J₂ = kBC B − kCB C. Multiplying by the two columns of the transfer matrix gives the interior changes. With input u(t) = u₀ + m t the three equations are

```text
dA/dt = −J₁ + u(t)
dB/dt =  J₁ − J₂
dC/dt =       J₂

A + B + C − (A₀ + B₀ + C₀) = u₀ t + m t² / 2
```

The implementation integrates the three fluxes at the same four [classical Runge–Kutta stages](https://people.math.ethz.ch/~grsam/SS19/NAII/resources/lecture1.pdf#page=53) used to advance the stocks. Each edge has one owner. A negative signed transfer means material moved back along the indicated edge. Ledger entries are cumulative from zero. Summing them across observations would count a transfer repeatedly.

## Limits

The clock is fixed to integer observations from 0 to 30 s. Only the internal step varies. Each initial stock is in [0, 32] mol and each rate in [0, 0.25] s⁻¹. Nonzero input magnitudes must reach 2⁻²⁰ in their own units. Input stays within [0, 0.1] mol/s at both endpoints, with slope magnitude at most 0.001 mol/s². The reader enforces the 64 KiB cap, UTF-8, numeric conversion, duplicate rejection and the combined endpoint test in addition to the structural schema. Use integer JSON tokens for both sampling fields. The implementation declines negative stage stocks or a nonzero increment that cannot move its stock.

**Admission and accuracy are separate decisions.** The 5e−10 mol target is supported only for the two fixed fixtures at the tested fine resolution. With initial stocks (32, 0, 32) mol, four rates of 0.25 s⁻¹ and constant inflow of 0.1 mol/s, the 32-step run balances to within 1e−13 mol yet its worst stock error is about 1.93e−8 mol. A decimal inflow starting at 0.03 mol/s with slope −0.001 mol/s² would end at zero in decimal arithmetic. The fused binary64 endpoint is slightly negative, so the reader refuses it. Both cases are preserved in [independent.py](../../../tests/network/independent.py).

A completed calculation reports a numerical trajectory, with no promise that an arbitrary scenario meets the reference target. Total conservation alone cannot verify the direction, rate or distribution of transfer. This implementation provides no event handling, variable topology, spatial diffusion or empirical model of a real substance.
