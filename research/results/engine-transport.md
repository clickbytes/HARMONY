# Which history does a measurement reveal?

Use two local Rust commands. The first runs the [reviewed synthetic experiment](../../applications/organization/compartment/README.md). The second presents only the requested observation from its output. The programs exchange JSON on a pipe. Neither needs an upstream checkout.

## Replay from the repository root

Build both executables with their locked dependencies cached. These commands use PowerShell. On Unix omit the `.exe` suffixes and keep the pipe.

```sh
cargo build --release --locked --offline --bin harmony
cargo build --release --locked --offline --manifest-path applications/organization/compartment/Cargo.toml
applications/organization/compartment/target/release/harmony-compartment.exe | target/release/harmony.exe history pooled --at 60
applications/organization/compartment/target/release/harmony-compartment.exe | target/release/harmony.exe history resolved --at 60
applications/organization/compartment/target/release/harmony-compartment.exe | target/release/harmony.exe history carry-over --at 15
```

Omit `--at` for all observations. The only available times are 0, 10, 15, 20, 30 and 60 seconds. A single time selection returns one row. The original solver still runs the entire fixed experiment.

| View | What is observable | Interpretation |
| --- | --- | --- |
| `pooled` | One common total of 10⁻¹⁸ mol across the two closed preparations | Both agree within 2 × 10⁻³¹ mol. The split is unidentifiable. |
| `resolved` | At 60 s the two left amounts differ by 4.0657 × 10⁻¹⁹ mol | The extra measurement distinguishes the preparations. |
| `carry-over` | The open chamber still holds 0.3834–0.4976 amol of the entering label at 15 s | Each case exceeds the 10⁻⁶ amol threshold after feed stops. No post-switch judgment is made at 0 or 10 s. |

The closed barrier has no through-flow. The carry-over view uses a separate open chamber. The experiment is synthetic with no empirical calibration. A retained amount can follow from passive transport alone. The table covers these cases and observation times only.

## Limits of this interface

The observer accepts only the 35,049-byte report from the [checked comparison](../experiments/R-COMPARTMENT/comparison.json), with an optional Windows CRLF in place of its final LF. It checks the full SHA-256 before decoding any fields and reads at most 64 KiB plus one overflow byte. A build producing even slightly different bytes requires an independent comparison before use. A matching digest does not authenticate who produced it. The caller has access to the full input stream. Use the projected JSON alone as input to any restricted controller.

The pooled view emits a single nominal value after checking both original totals. The separate binary64 residuals could otherwise reveal the preparation. The resolved view reports the detector readings and their absolute difference. Its limit is the numerical comparison tolerance, with no experimentally established detector precision. The carry-over view reports each grid, step rate, remaining stock and cumulative discharge in amol.

The commands print JSON on success. Invalid inputs return 2 with diagnostics on standard error. Add `--json` for structured errors. To repeat the original independent audit, test all 18 time selections and check the refusals, use Python with mpmath installed.

```sh
python -I -B tests/engine_transport/replay.py target/release/harmony.exe applications/organization/compartment/target/release/harmony-compartment.exe
```

[Measured projections](../evidence/G15.06/results.json) · [Frozen protocol and costs](../iterations/2026-12-13-G15.06.md) · [Original numerical methods](../experiments/R-COMPARTMENT/protocol.md)
