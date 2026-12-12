# G06.01 verification

The [protocol](protocol.md) fixes the questions, cases and error limits. The local Rust crates are the implementations under test. Python independently calculates trajectories, thermodynamic observables and invariant errors. From the repository root with the locked crates cached, Python, SciPy and a Rust toolchain installed, run the following. Omit the .exe suffix on Unix.

```sh
cargo test --manifest-path knowledge/thermo/Cargo.toml --offline --locked
cargo test --manifest-path knowledge/thermo/Cargo.toml --offline --locked --release
cargo test --manifest-path knowledge/models/chemistry/Cargo.toml --offline --locked
cargo test --manifest-path knowledge/models/chemistry/Cargo.toml --offline --locked --release
cargo build --manifest-path knowledge/models/chemistry/Cargo.toml --offline --locked --release
cargo build --manifest-path knowledge/thermo/Cargo.toml --offline --locked --release --example edge
python -B tests/chemistry/edges.py knowledge/thermo/target/release/examples/edge.exe
python -B tests/chemistry/audit.py knowledge/models/chemistry/target/release/harmony-chemistry.exe
python -B tests/chemistry/controls.py knowledge/models/chemistry/target/release/harmony-chemistry.exe
```

[Audit](audit.py) checks all 2,266 assigned samples, two byte-identical suites, 18 single queries and 25 malformed requests. [Oracle](oracle.py) uses 90-digit decimals, SI definitions, a first-order exponential and the association cross-ratio (x−1/2)/(x+1), which decays at 3/8 s⁻¹. It also integrates the two or three separate concentrations for five preparations per case using SciPy DOP853. These reference equations and analytical solutions provide numerical checks. The species data are synthetic.

| Observable | Maximum discrepancy, rounded up | Limit |
|---|---:|---:|
| Concentration, mol/m³ | 2.061e−16 | 1e−12 |
| One-way or signed rate, mol m⁻³ s⁻¹ | 6.446e−17 | 1e−12 |
| Inventory, mol | 2.221e−16 | 1e−12 |
| Signed extent, mol | 2.514e−16 | 1e−12 |
| Solute mass, g | 7.106e−15 | 1e−10 |
| Charge, mol of elementary charges | 0 | 1e−12 |
| Heat, J | 1.021e−12 | 1e−8 |
| Finite chemical potential, J/mol | 1.417e−11 | 1e−6 |
| Finite reaction Gibbs energy, J/mol | 2.817e−11 | 1e−6 |
| Independent ODE vs analytical, mol/m³ | 9.459e−13 | 1e−10 |

[Saved results](../../research/evidence/G06.01/audit.json) include the two replay timings, the six example trajectories and all raw maxima. The independent solver took 4,874 right-hand-side evaluations for 110 sampled states. The maximum finite rate times reaction Gibbs energy was zero. Five zero-activity chemical potentials and four signed endpoint limits were checked separately. [Controls](controls.py) mutate 28 fields or samples per case. The unaltered case must pass both before and after the mutations. The [Rust tests](contract.rs) exercise invalid inputs and law changes directly.

## Negative evidence and replay

[Initial public helper failures](../../research/evidence/G06.01/initial-edges.json) include two residuals beyond the log tolerance and underflow to a zero result. The diagnostic option records an observation even if it fails. The [reverse patch](../../research/evidence/G06.01/initial.diff) recovers the earlier sources for inspection. Use `git apply --check --unidiff-zero research/evidence/G06.01/initial.diff` to check applicability without applying it. [Corrected results](../../research/evidence/G06.01/edges.json) use a bounded logarithm and an explicit underflow refusal. A numerical refusal alone cannot establish incompatible physics.

To check the [offline replay](../../research/evidence/G06.01/equilibrium.html), run `python -B tests/chemistry/browser.py PATH_TO_CHROMEDRIVER` with local Chrome, a compatible driver and Selenium. The checker compares embedded values with the saved observations, tests all 132 desktop and mobile settings, validates 1,056 readouts and checks the rendered bar lengths. The original percentage representation rounded a tiny width near 0.0000015623% to 0.0000015% on readback. The revised display scales a full-width bar and checks both its factor and its pixel width. The measured values remain visible even below pixel resolution.
