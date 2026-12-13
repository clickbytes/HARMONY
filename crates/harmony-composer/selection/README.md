# Selecting a representation for one observable

This separate Rust crate uses [the reviewed two-cell experiment](../../../knowledge/scale/reduction-pair/README.md). The elapsed physical time is always one second. Stocks are in mol. A price is a positive integer in calibrated picoseconds per checked kernel call. The quote limit is a scheduling constraint. Actual elapsed time also includes selection, verification and I/O.

## API

1. Construct `Query::new(rates, target, tolerance, reading_ppm)`. The rates are 1 and 1 or 1 and 3 s⁻¹. Ask for the conserved total or remaining A. The tolerances are 10⁻¹² and 0.01 mol. A missing reading leaves the fraction of A initially in the first cell unknown. A reading gives a center and absolute radius in parts per million. Only the [assigned cases](../../../research/experiments/R-H2-H3/protocol.md) are admitted.
2. Call `Prices::new([invariant, grouped, enclosure, resolved])` with the price table. The [measured table](../../../research/evidence/G05.03/calibration.json) is specific to one release build. Synthetic tables exercise ties and ranking reversals.
3. `Selector::default()` prepares two sets of certified retention endpoints. `decide` exposes eligibility and the choice, `answer` also evaluates the winner. `evaluate` checks the method's own preconditions even for a direct call. No method receives the hidden true split unless an exact reading was provided.

| Method | When it can answer | Balance checked |
|---|---|---|
| Invariant | Total at either rate pair | Exact closed-system total |
| Grouped | Equal rates | One pooled exchange |
| Enclosure | Total or certified midpoint within tolerance | Paired complementary amounts |
| Resolved | Exact assigned split | Both individual cells and pooled state |

The lowest affordable quote wins. Bits 0 through 3 in `tied_mask` mark all equal minima in table order. The first minimum is returned. `OverBudget` means a tested method was eligible but too expensive. `NoSupportedPoint` means no tested method passed. Only `information_excludes_point` records a certified lower bound above the requested tolerance. This proof applies to a single point valid across all states consistent with the reading. The interval remains meaningful.

## Reproduction

From the repository root, use a cached Rust toolchain and dependencies. These commands exercise the tests and all 624 cases with the original prices. The matrix prints roughly 1.5 MB. The [study scripts](../../../research/experiments/R-H2-H3/README.md) instead summarize and verify the full output.

```sh
cargo test --manifest-path crates/harmony-composer/selection/Cargo.toml --offline --locked
cargo run --manifest-path crates/harmony-composer/selection/Cargo.toml --offline --locked --release -- matrix 3344 21807 16051 45928
```

The timing runner also exposes `calibrate`, then `adaptive`, `full`, `fixed` and `planned` with four prices. For comparisons use the campaign driver to preserve the input split, record process startup and external checks, and balance execution order. On the reviewed workload, repeated selection cost more than one eligible fixed representation. No default runtime selection policy has been changed.
