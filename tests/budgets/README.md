# Reproducing G03.05

[Plan and format](../../crates/harmony-runtime/budget/README.md) · [Frozen cases](../../research/benchmarks/protocol.md) · [Observed costs](../../research/benchmarks/README.md)

From the repository root with the locked Rust dependencies in the local cache, use the commands below. The scripts use only Python’s standard library. The recorded environment was Windows with Python 3.14.7 and the Rust 2024 edition.

```powershell
$env:CARGO_BUILD_JOBS = "2"
$manifest = "crates/harmony-runtime/budget/Cargo.toml"
cargo test --manifest-path $manifest --offline --locked
cargo test --manifest-path $manifest --offline --locked --release
cargo build --manifest-path $manifest --offline --locked --release
cargo build --manifest-path crates/harmony-solvers/Cargo.toml --offline --locked --release
cargo build --manifest-path crates/harmony-runtime/Cargo.toml --offline --locked --release
$budget = "crates/harmony-runtime/budget/target/release/harmony-budget.exe"
$network = "crates/harmony-solvers/target/release/harmony-network.exe"
$events = "crates/harmony-runtime/target/release/harmony-events.exe"
$job = "research/benchmarks/switch.json"
$out = Join-Path $env:TEMP ("harmony-budget-" + [guid]::NewGuid())
& $budget plan $job
& $budget run $job $out
& $budget verify $job $out
python -B tests/budgets/audit.py $budget
python -B tests/budgets/benchmark.py $budget $network $events
```

Omit .exe where appropriate. Keep Python assertions enabled. Use trusted executable paths. Leave the original request unchanged and use a new directory for each run. To test altered limits edit a separate copy. The test scripts use isolated temporary directories.

- [Rust guards](guards.rs) exercise step and call quotas, a deterministic deadline during a short write, digest timing, all 660 insufficient payload limits and both zero-progress writes and I/O errors at each of 661 positions. Internal tests tighten the limits after planning. Normal requests with insufficient deterministic limits are refused in preflight.
- [CLI audit](audit.py) checks exact-fit and insufficient limits, input handling, refusal to overwrite, a real deadline and all publication controls. A deliberately falsified state preserves total amount and includes a recomputed hash. Full replay must reject it. Failed subprocess times include startup and diagnostic capture. The real deadline may fire at different points or permit a complete run on another machine.
- [Benchmark](benchmark.py) checks LF-normalized input pins, runs G03.02 and G03.03, independently parses the streamed records and compares every sample with 80-digit Decimal arithmetic. Command reports use SHA-256 over the actual request bytes, including line endings. A separate verification repeats simulation work. Scripts emit timed JSON. Compare numerical, structural and count fields across machines. The digest of a binary64 trace can depend on the target and math library.

The output directory in the PowerShell example contains only trace.bin and complete. Keep the report separately to preserve measured run history. The caller must retain diagnostics for refusals before any directory exists.
