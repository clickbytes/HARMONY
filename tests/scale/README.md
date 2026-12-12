# G05.01 · Scale bridge checks

[Preregistered comparison](protocol.md) · [SDK](../../sdk/scale_bridge/README.md) · [Physics](../../knowledge/scale/README.md) · [Numerical results](../../research/evidence/G05.01/audit.json) · [Altered results](../../research/evidence/G05.01/controls.json)

Run offline from the HARMONY root with a local Cargo cache and Python 3.10 or later. No third-party Python packages are needed for these two scripts. Add the executable suffix `.exe` on Windows if needed.

```sh
cargo test --manifest-path sdk/scale_bridge/Cargo.toml --offline --locked
cargo build --manifest-path sdk/scale_bridge/Cargo.toml --offline --locked --release --example compare
python -B tests/scale/audit.py sdk/scale_bridge/target/release/examples/compare
python -B tests/scale/controls.py sdk/scale_bridge/target/release/examples/compare
cargo run --manifest-path sdk/scale_bridge/Cargo.toml --locked --offline --release --example archive
```

The [Rust tests](round_trip.rs) include overflow, a set of 2⁶⁴ allocations and refusal of wrong observables and resolutions. The [comparison program](compare.rs) emits all small allocations and the physical trajectories. [Python](audit.py) checks the source digests, runs the example twice, enumerates integer products, compares each row with independent 90-digit analytic values and confirms that the chemical decisions still match EI-0001. The [negative controls](controls.py) change only in-memory copies.

## Results on the recorded build

| Check | Result | Interpretation |
|---|---|---|
| 4,356 chemical, 231 thermal and 10,626 conditionally allowed thermal allocations | All members present in order, no duplicates per set, exact integer totals | The 1,771 bounded thermal sets include singleton cases |
| 1,001 allocations for each rate pair | Peak absolute stock error below 1.63e−16 mol and reported residual below 2.23e−16 mol | Fine numerical checks pass |
| Equal rates, 1 s | Maximum pooled versus projected A discrepancy below 5.56e−17 mol | A common forecast works |
| Unequal rates, 1 s | Substituting 2 s⁻¹ misses A by up to 0.232545 mol | The full lower bound follows separately from the EI-0001 argument |
| 42 constrained chemical sets | Largest outward excess below 1.34 fmol | Continuous bound retained with the initial grid |
| 651 thermal observations | Peak temperature error below 2.95e−14 K, projected mean discrepancy below 1.43e−14 K | Capacity-weighted mean 302.5 K |
| 21 thermal preparations | Peak energy stock error below 2.44e−15 J, balance residual below 2.67e−15 J | Arithmetic mean for the archived initial state misses by 2.5 K |
| 13 altered outputs | All rejected | Includes falsely narrowed uncertainty and an invented forecast |

## Why the archive can differ by one rounding step

A reviewer traced the thermal trajectory difference to two ways of specifying the same ideal reverse rate. A separate [diagnostic](../../sdk/scale_bridge/examples/archive.rs) compares each parsed binary64 stock against the 31 archived samples on this build. The stored 0.05 s⁻¹ has bits `3fa999999999999a`. With that input all samples match bit for bit. Dividing 0.30 by 6 gives bits `3fa9999999999999`. This changes 28 sample pairs by at most 1.777e−15 J. Both satisfy the frozen 1e−12 J tolerance. The audit’s archive discrepancy also includes comparisons between decimal CSV values and the analytic reference, so it has a different maximum. The diagnostic was added after the initial evaluation. Neither source nor prediction threshold changed.

For full costs, measured errors and review disposition see the [iteration record](../../research/iterations/2026-12-12-G05.01.md). The claims concern the fixed synthetic grids and named observables. The index set carries no probability weights and provides no evidence of an actual preparation.
