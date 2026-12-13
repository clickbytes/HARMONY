# Replay the 40 orbit rows

Use a trusted checkout, Rust 1.99 with cached dependencies and Python 3.14 with NumPy 2.5.4 and SciPy 1.18.1. From the repository root, remove .exe on POSIX.

```sh
cargo test --manifest-path knowledge/models/gravity/Cargo.toml --offline --locked
cargo test --manifest-path knowledge/models/gravity/Cargo.toml --offline --locked --release
cargo build --manifest-path knowledge/models/gravity/Cargo.toml --offline --locked --release
python -I -B tests/orbits/audit.py knowledge/models/gravity/target/release/harmony-gravity.exe
python -I -B tests/orbits/reduced.py knowledge/models/gravity/target/release/harmony-gravity.exe
python -I -B tests/orbits/report.py knowledge/models/gravity/target/release/harmony-gravity.exe --check
```

All three checks matter. The numerical audit uses analytic geometry and independent DOP853 evolution, checks field values and reports per-row misses. Require convergence true, eight qualifying finest rows and inspect the qualifying count over the whole grid. A scientific miss is reported as a result. An audit failure exits nonzero. The reduced replay checks a different formulation of the same discrete update, including the return period and energy. It rejects 40 altered frames with all position, velocity and acceleration vectors rotated by π. Local balance and force checks alone cannot detect this. The final command verifies the exact archived grid SHA-256, audit evidence and display. Compiler or platform changes may require new review even when the numerical tests pass. No untrusted binary is safe to supply as a replay.

The [CC0-1.0 excerpt](https://github.com/clickbytes/BABE/blob/fe30eb20a5b51e5de2923928cfb40b16d6d9b906/engine/plugins/gravity_newton.py#L65-L136) in [_babe.py](_babe.py) uses a local return record. The function itself matches the original lines including the final LF. BABE [license](https://github.com/clickbytes/BABE/blob/fe30eb20a5b51e5de2923928cfb40b16d6d9b906/LICENSE) and [REUSE terms](https://github.com/clickbytes/BABE/blob/fe30eb20a5b51e5de2923928cfb40b16d6d9b906/REUSE.toml). Use every particle with zero support and softening at G=1 in scaled units. Its force loop counts ordered pairs. The Rust loop counts unordered pairs. No external checkout required.

The [display template](../../research/benchmarks/gravity/orbits.html.in) embeds sampled trajectories rounded to eight decimals in normalized coordinates. The numerical results retain full binary64 precision. The optional `--create` flag in place of `--check` requires the destination to be absent in a new copy. `python -I -B tests/orbits/browser.py PATH_TO_CHROMEDRIVER` with local Selenium and compatible Chrome checks 400 views across desktop and phone layouts.
