# CPU profiling and deterministic replay

[Protocol](protocol.md) · [Hardware and interpretation](../../../docs/PERFORMANCE.md) · [Raw campaign](../../evidence/G11.01/campaign.json) · [Runner](../../../backends/cpu/README.md)

From the repository root use a populated Cargo cache, Rust 1.99, Python 3.14 and psutil 7.2.2. Use Windows for the peak working set campaign. The frozen archive check needs only Python's standard library. Append `-j 2` to Cargo commands to match the writer's two-job build limit.

```sh
cargo build --manifest-path knowledge/models/gravity/Cargo.toml --offline --locked --release
cargo build --manifest-path knowledge/models/quantum/Cargo.toml --offline --locked --release
cargo build --manifest-path backends/cpu/Cargo.toml --offline --locked --release
cargo test --manifest-path backends/cpu/Cargo.toml --offline --locked --release
python -I -B research/benchmarks/cpu/archive.py
python -I -B research/benchmarks/cpu/profile.py backends/cpu/target/release/harmony-cpu.exe knowledge/models/gravity/target/release/harmony-gravity.exe knowledge/models/quantum/target/release/harmony-quantum.exe --check
python -I -B research/benchmarks/cpu/profile.py backends/cpu/target/release/harmony-cpu.exe knowledge/models/gravity/target/release/harmony-gravity.exe knowledge/models/quantum/target/release/harmony-quantum.exe --measure
```

The archive checker verifies exact LF campaign and driver digests, independently recomputes all summary fields and tests 144 corrupted trials. The check mode authenticates the two original full output streams, extracts the finest records without reformatting their floating-point text and compares all six batch combinations. It rejects nine invalid commands and eight altered outputs. The measurement command repeats that input validation and those negative controls, then runs the full schedule. Output goes to stdout only. Preserve new trials separately. The driver accepts only trusted local executables and assumes a matching compiler in PATH. The exact-byte check can refuse a legitimate build from a different target or compiler.

The experiment compares work on already available inputs. Reference preparation, model builds, warm-ups and harness startup are separate costs. Each timed launch includes child startup through verification. Windows reports peak working set when the parent starts consuming a pipe larger than a single pipe buffer. The process must still be alive at that point. The measured value includes completed calculation and serialization. Later writes may raise it. Output memory, exact trajectory equivalence and peak child working set do not quantify cache traffic or device transfers.

Replay the underlying scientific checks separately with the commands in [gravity](../../../tests/orbits/README.md) and [spin](../../../tests/quantum/README.md). No tolerance relaxation is permitted by a faster result.
