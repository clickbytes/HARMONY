# M50 service policy search

[Explore the policies offline](../../../research/evidence/G07.02/design.html) or read the [scored results](../../../research/experiments/R-CELL-SEARCH/README.md).

The design variable here is a **service policy** for one model cell. Each pair specifies constant power at the cell terminals and a voltage cutoff. Increasing power can reduce usable Wh and increase the peak sampled mean temperature. Raising the cutoff can leave more nominal charge unused. No candidate changes the materials, and no new hardware is proposed.

## Reproduce the comparison

Use an offline Cargo cache from the repository root. The release executables have the Windows suffix below. Omit it on platforms that do not use it.

```text
cargo build --manifest-path applications/amperes/design/Cargo.toml --offline --locked --release
cargo test --manifest-path applications/amperes/design/Cargo.toml --offline --locked
applications/amperes/design/target/release/forecast.exe
applications/amperes/design/target/release/direct.exe
python -I -B research/experiments/R-CELL-SEARCH/score.py applications/amperes/design/target/release/forecast.exe applications/amperes/design/target/release/direct.exe
```

The two Rust programs take no arguments. The first loads only the development observations, which are embedded and checked against a digest before parsing. It emits the primary interpolation and nearest-power control. The second uses a separately pinned archive to report the direct held-out comparison. The scoring program checks both against an independent enumeration and the recorded forecast, then emits JSON. This deterministic path needs no live solver, network or third-party Python packages. Cargo tests include wrong-family, duplicate, assignment, range, thermal, power, tie and rounding controls.

## Scope of the output

HARMONY study `study:HARMONY/cell-policy/0.1.0` uses the [fixed envelope](envelope.json) and [input manifest](../../../research/experiments/R-CELL-SEARCH/protocol.md). The [G07.01 reference](../reference/README.md) supplies the parameter lineage and a negative result on uniform particles. New traces use two externally implemented models with resolved particle diffusion. Provenance, solver versions and procedure are in the study protocol and results. These models share fitted inputs and numerical machinery. Their differences are correlated scenario comparisons.

- `mw` and `mv` are integer milliwatts and millivolts. Neither is a measured condition. The reference is [2160, 3000]. All three model views report eligible cases and a choice within their own partition. A null choice means no pass.
- `low_uwh` and `high_uwh` are the smallest and largest integrated terminal energies across the selected scenarios in micro-Wh. `hot_mk` is the maximum sampled model temperature in mK. `used_uah` is the largest delivered charge in micro-Ah. Exact integer arithmetic on binary64 mantissas rounds lower values down and upper values up. Forecasts linearly blend corresponding outward-rounded values in integer power coordinates and round outwards again. Their intervals describe the interpolant only. They are **not guaranteed enclosures** of the held-out results.
- Convert whole-cell energy to Wh/L using the maximum external cylinder. Convert to Wh/kg for each of the two mass ranges and their hull. The lower estimate divides least energy by greatest mass. The upper estimate divides greatest energy by least mass. These bounds describe the chosen scenarios. The service objective uses the lower densities and upper sampled temperature. It cannot certify actual energy density or bound unobserved peak temperature.
- Eligibility precedes ranking. Compare only eligible points for dominance, maximizing power and lower energy and minimizing charge used. Every weak comparison must hold and one must be strict. The preferred policy takes highest power, highest lower energy, lowest maximum charge used then lowest cutoff in that order. This finite ordering gives no continuous optimum.
- `device_qualified` is always false. `missing` lists unresolved evidence requirements. Changing a qualification flag in a report fails the independent check. The Rust library's lower-level `holdout` method verifies a caller-supplied digest and checks the numerical table. The caller must establish provenance. Use the fixed CLI and scored replay for the reviewed comparison. No external commands are taken from a data file.
