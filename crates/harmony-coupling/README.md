# Coupling two clocks on a material balance

[Open the offline comparison](../../research/evidence/G05.02/clocks.html) · [Frozen cases](../../tests/coupling/protocol.md) · [Tests and limits](../../tests/coupling/README.md)

HARMONY local CPU implementation `harmony-coupling` 0.1.0, Rust 2024. The example runs the existing three-compartment experiment on two clocks. Domain A gets the external inflow. B and C share a second domain. The AB boundary is owned by the coupling algorithm. No other component posts that transfer. All amounts are mol, rates per second, time in laboratory seconds from the initial preparation.

From the HARMONY root run the following to simulate the ramp at 64 exchange windows per second with two A substeps and four BC substeps per window.

```sh
cargo run --manifest-path crates/harmony-coupling/Cargo.toml --release --locked --offline -- ramp implicit 64 2 4
```

| Argument | Options |
|---|---|
| Case | `pair`, `ramp`, `switch`, `stiff` |
| Method | `explicit` or `implicit` |
| Windows per second | 1, 2, 4, 8, 16, 32, 64, 128 |
| Left and right substeps | 1 1, 2 4, 4 2, 8 8 |

Output is one JSON record. Exit 2 means invalid arguments. Exit 3 preserves a failed single plan with the last committed checkpoint and rejected work. Exit 0 for one plan means the integration finished. Use the independent comparison for absolute accuracy. The separate `suite` argument emits all assigned reports, including stress failures, for automated inspection. It does not assert that every run succeeded. Only the stress combinations in the protocol were assessed.

## How a window commits

1. Select the next scheduled boundary using integer ticks of 1/1024 s. Stop earlier for the 7.5 s switch when necessary. Use the old rates up to the event, record the approaching state, change the rate pair and resume the original calendar. No amount jumps and no exchange spans the switch.
2. Calculate the AB rate k₁ A − k₂ B using the [existing interaction](../harmony-core/src/lib.rs). The explicit proposal for a window of duration h is h times that rate. Negative transfer represents return flow. The [local solvers](src/domains.rs) receive equal and opposite shares of the proposed transfer. A uses the midpoint of the prescribed inflow. B and C use an explicit midpoint step with the shared input and their local reaction-free transfer. Over the whole trial each side accumulates its own signed record from its actual substeps.
3. Reconcile ownership, duration and the exact sum of the signed shares with the proposed amount. Each substep gets the same power-of-two fraction on its side. A balanced summation tree doubles equal values, avoiding order-dependent addition. This exact check on boundary records is distinct from roundoff in stocks and their cumulative ledgers.
4. For implicit coupling update the proposal to h times the average initial and final AB rates. Start each iteration from the same checkpoint. Commit only when the exact residual for the current endpoint states is at most 2e−15 mol. No more than 24 trials. The explicit method uses one trial and reports no implicit residual.
5. Check every stock and its balance, including cumulative input, AB and BC. Any invalid intermediate state, incompatible posting, unresolved residual or failed balance leaves the last committed checkpoint unchanged. Work counters include all attempted iterations of committed windows. The separate failure object accounts for any uncommitted attempt. A negative trial is declined even if a different nonlinear iteration might succeed.

## Exact residual gate

The rates are integer multiples of 1/20 s⁻¹. For forward and reverse numerators p and q, ticks d, and a proposed signed amount F, the absolute residual is

```text
|d (p (A₀ + A₁) − q (B₀ + B₁)) − 40 × 1024 × F| / (40 × 1024)
```

For this fixed domain each represented stock and transfer is encoded exactly as an integer times 2⁻⁸⁸ mol. Magnitudes above 64 mol or nonintegral encodings return `ResidualResolution`. Intermediate magnitudes fit signed 128-bit integers. Compare the absolute integer numerator with floor(2 × 40 × 1024 × 2⁸⁸ / 10¹⁵). The reported residual is rounded to binary64 only for output. No small quantity is set to zero to force acceptance. This certifies the inequality for the computed binary64 endpoints and specified decimal coefficients. Errors in the evolved states still require independent trajectory comparison.

## Using checkpoints

`Plan::start` validates the fixed grid. Copy a `Simulation` before advancing a window. Its private fields include the full plan, cumulative ledgers, rates via the switch flag, clock, counters and peaks. `advance` commits one window or returns a failure. Restoring the copy restores all committed fields. `run` consumes a copy and returns the starting frame, integer-second samples plus any switch, and the final checkpoint. There is no filesystem checkpoint importer, distributed clock service or adaptive solver. The in-memory deterministic replay tests apply to the same executable.
