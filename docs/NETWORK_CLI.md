# Run a three-compartment network

How much material reaches C while an external source feeds A? In [ramp.json](../knowledge/models/networks/ramp.json), A starts with 1 mol. A and B exchange material, as do B and C. Over 30 seconds the source adds 0.75 mol. The total must reach 1.75 mol. Checking the total alone would miss a transfer sent to the wrong compartment.

## Run locally

Use a checkout with the [offline Rust dependencies](RELEASE.md) available. Run from the repository root. Add `.exe` to executable paths on Windows.

```sh
cargo build --locked --offline --release --bin harmony
target/release/harmony validate knowledge/models/networks/ramp.json --json
target/release/harmony run knowledge/models/networks/ramp.json --steps-per-second 32 --json
```

Look at the last entry in `trajectory.samples`. The two signed quantities in `transfer_mol` are cumulative net transfers A → B and B → C. Check that C gained the second amount and B gained the first less the second. Replace `ramp.json` with [pair.json](../knowledge/models/networks/pair.json) to disconnect C and turn off the source. C should stay empty and the total should stay at 1 mol.

| Operation | Output |
|---|---|
| `validate` | With `--json`, a `harmony.network-validation/1` receipt with status, ID, model, unit, row count and end time. Without it, a one-line summary. Validation checks the input contract only. |
| `run` | One `harmony.network-comparison/1` JSON document on stdout, including the original input byte hash, method, frame, incidence matrix, evaluation count and 31 observations at whole seconds. No files are created. |
| Invalid input | Exit 2 and a diagnostic on stderr. Add `--json` for the standard error record on stdout. I/O failures use 3 and calculation failures use 4. |

Use exactly 1, 2, 4, 8, 16 or 32 steps per second. The step size changes the internal integration, while the observation clock stays fixed. The [closed-pair commands](CLI.md) retain their separate `--out` and `verify` workflow. A network comparison has no run archive.

## What the result supports

The [input contract](../knowledge/models/networks/README.md) covers synthetic linear transport with three stocks in mol, laboratory seconds, two reversible edges and a linear inflow into A. Files are limited to 64 KiB. The CLI passes the original bytes to the strict parser. Duplicate fields, unknown versions and underflowing nonzero coefficients are rejected.

The main CLI and the dedicated program compile the same Rust integration and interaction sources. Byte equality checks the integration of the two programs. The numerical references come from SciPy DOP853 and a separate 70-digit augmented matrix exponential. At 32 steps/s the largest stock or transfer difference over both fixtures was about 1 × 10⁻¹¹ mol. The [higher-rate control](../tests/network/independent.py) reaches about 1.93 × 10⁻⁸ mol, above the 5 × 10⁻¹⁰ mol target. That target applies only to the two tested fixtures. No measured rates or real device predictions are established.

## Reproduce the comparison

With the [reference environment](../research/protocols/network.md) and cached solver dependencies available, build both executables and run the comparison. The script checks two runs per case and resolution, the dedicated program, all observations, balances and convergence. It prints a JSON report. Rebuilding the binaries or changing line endings can change the byte hashes.

```sh
cargo build --locked --offline --release --manifest-path crates/harmony-solvers/Cargo.toml
python -I -B research/evidence/G15.01/replay.py target/release/harmony crates/harmony-solvers/target/release/harmony-network
```

[Measured errors](../research/evidence/G15.01/results.json) · [Frozen criteria and run log](../research/iterations/2026-12-13-G15.01.md) · [Interactive comparison](../research/evidence/G03.02/network.html)
