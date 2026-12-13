# Replaying the spin experiment

[Move the measurement axis](../../research/evidence/G10.01/phase.html) after downloading the standalone page. Under Z drive the two preparations (1,±1)/√2 give the same Z probabilities throughout. At a quarter second their Y+ probabilities are 1 and 0 in the ideal solution. Multiplying both amplitudes by i changes no predicted probability. Even the sign inversion of the whole spinor at one second leaves populations unchanged.

From the root with a populated Cargo cache, NumPy and mpmath run

```text
cargo fmt --manifest-path knowledge/models/quantum/Cargo.toml -- --check
cargo test --manifest-path knowledge/models/quantum/Cargo.toml --offline --locked
cargo test --manifest-path knowledge/models/quantum/Cargo.toml --offline --locked --release
cargo build --manifest-path knowledge/models/quantum/Cargo.toml --offline --locked --release
cargo clippy --manifest-path knowledge/models/quantum/Cargo.toml --offline --locked --all-targets -- -D warnings
python -I -B tests/quantum/audit.py knowledge/models/quantum/target/release/harmony-quantum.exe
python -B tests/quantum/browser.py PATH_TO_CHROMEDRIVER
```

Drop .exe for Unix. The last check optionally uses local Selenium and compatible Chrome. It compares all 990 desktop and mobile views against audit.json, including the coordinates, sizes and time cursor. The audit runs the executable twice, checks exact axis and preparation order, parses complex numbers, evaluates a 70-digit spectral solution rounded to binary64 for comparison and separately rotates the Bloch vector by Rodrigues' formula. It checks every resolution again using the discrete angle. Four intentionally damaged streams must fail. Same-build replay is byte exact. Compare numerical gates across builds.

| Steps/s | Peak U error | Peak state error | Peak probability error | Cases missing probability goal / 35 |
|---:|---:|---:|---:|---:|
| 16 | 2.548431e-2 | 2.560987e-2 | 2.510392e-2 | 21 |
| 64 | 1.606744e-3 | 1.609246e-3 | 1.586028e-3 | 21 |
| 256 | 1.004764e-4 | 1.006113e-4 | 9.919099e-5 | 21 |
| 1024 | 6.279992e-6 | 6.288338e-6 | 6.199687e-6 | 21 |
| 4096 | 3.925003e-7 | 3.930216e-7 | 3.874816e-7 | 0 |

All deviations are absolute. Across 5,775 frames, the largest unitarity defect was 2.381e−12, the largest sum error was 2.381e−12 and the largest energy deviation was 7.480e−12 in units of ħ × 1 rad/s (rounded up). U error shrank by factors 15.86 to 16.00. The [full record](../../research/evidence/G10.01/recheck.json) shows that the conservation gates alone would have admitted every resolution.

## Reproduced defects

The first audit referred to an unavailable mpmath attribute `mp.tau` and exited 1 before evaluation. Use 2π explicitly and validate numeric types before NumPy conversion. The independent reviewer found 91 of 175 endpoint states and 2,555 of 5,775 frames failed direct re-entry at the original 1e−14 input guard. The Rust regression reproduced the rejection (exit 101). The 3e−12 guard allocates room for one reverse trip within the unchanged 2e−11 conservation budget. The regression checks every frame for re-entry, every endpoint for full reversal and malformed inputs just beyond the guard. Both audits produced identical forward bytes. An early mobile view also showed the slider touching the time label. Flex sizing and an overlap check address this.

The [evidence folder](../../research/evidence/G10.01/) includes command digests and two reverse patches. The [CLI supplement](../../research/evidence/G10.01-cli/) addresses a separate review finding. Originally `--steps 0` succeeded by ignoring the options. Three invalid invocations must now exit 2 without emitting a frame. In a disposable source copy first apply arguments.diff with `git apply --unidiff-zero` to recover the prior CLI and audit. Apply either earlier patch there to recreate the respective pre-fix file. LF SHA-256 for initial.diff restores audit.py e44ddd1eb5a44063755fff4f22facb2d1751c9a202af34b112038545d7797c0a. reentry.diff restores src/lib.rs a555342fdc9dd94a223f05e08c55e4d87ebc72df295770202b1428b644d3e3d1 with the failing regression.
