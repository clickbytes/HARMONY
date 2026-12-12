# Reproduce the G03.02 checks

[Model and limits](../../knowledge/models/networks/README.md) · [Comparison](../../research/evidence/G03.02/comparison.json) · [Browser view](../../research/evidence/G03.02/network.html) · [Frozen criteria](../../research/protocols/network.md)

Use the checkout root and cached Rust dependencies. The reference checks were run with Python 3.14.7, NumPy 2.5.4, SciPy 1.18.1, mpmath 1.3.0 and jsonschema. The independent Decimal check uses only the Python standard library. The optional display test uses Selenium and a local ChromeDriver. No script installs packages or downloads a solver.

```sh
python -B tests/network/reference.py
cargo test --manifest-path crates/harmony-solvers/Cargo.toml --offline --locked
cargo test --manifest-path crates/harmony-solvers/Cargo.toml --offline --locked --release
cargo build --manifest-path crates/harmony-solvers/Cargo.toml --offline --locked --release
python -B tests/network/audit.py crates/harmony-solvers/target/release/harmony-network.exe
python -B tests/network/independent.py crates/harmony-solvers/target/release/harmony-network.exe
python -B tests/network/schema_check.py crates/harmony-solvers/target/release/harmony-network.exe
python -B tests/network/browser.py PATH_TO_LOCAL_CHROMEDRIVER
```

Omit `.exe` where appropriate. Run Python with assertions enabled. Pass only a trusted local executable. The audit prints JSON with elapsed times, so compare numerical fields and per-run hashes instead of comparing entire timed reports. Input file hashes inside Rust reports identify the bytes in the working tree. A CRLF checkout can therefore give different report hashes from an LF checkout. The reference fixture hashes normalize CRLF to LF.

## Independent comparisons

1. [reference.py](reference.py) verifies both input digests. It integrates six variables with [SciPy DOP853](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html). It separately evaluates the exponential of a five-state augmented matrix at 70 digits. The latter reconstructs the integrated edges from stocks, with no numerical quadrature for the imposed input. The isolated pair is compared with the analytical exponential before using either reference.
2. [contract.rs](contract.rs) compares with the original Rust pair, checks all resolution choices, a reversed gradient, a declining source, invalid inputs and damaged records. The library tests both single-sign and double-sign matrix changes. A double reversal still conserves the total.
3. [audit.py](audit.py) calls each CLI case twice from outside the checkout. It checks all component errors, integrated transfers, analytical boundary input, actual evaluations, observed improvement, step settings, metadata and ten refusal cases. Rate evaluation counts include four full stage evaluations per step. Timings cover process launch, reading input, computation, formatting and stdout capture. The archived audit also includes separate measurements for the two reference calculations.
4. [independent.py](independent.py) adapts the independent reviewer's 85-digit Taylor calculation. It solves directly for both cumulative transfers using 180 coefficients and reconstructs the three stocks. It includes six additional workloads, 24 CLI refusals and a decimal endpoint counterexample. An improved integrator that removes the documented high-rate failure needs a new review of that regression expectation.
5. [browser.py](browser.py) checks 31 time points at each resolution and in both modes against the saved audit, as well as chart clicks, playback and width at 375 pixels. The standalone page embeds the corresponding numerical subset. It reads no external data at runtime.
6. [schema_check.py](schema_check.py) tests the JSON schema and the actual CLI together on 20 structure and identifier controls, including a trailing newline.

The comparisons do not give an error bound for arbitrary inputs or a hardware speed comparison. Sampling more often and integrating with smaller steps are separate decisions.
