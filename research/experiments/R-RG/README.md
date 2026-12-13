# How two threshold corrections nearly cancel

At pole mass 173.34 GeV and αₛ⁽⁵⁾(91.1876 GeV) = 0.1181, matching five to six active flavors changes the inferred MS-bar mass by **+2.541 MeV**. Updating a mass coefficient then changes it by **−2.701 MeV**. Comparing only the endpoints would show **−0.160 MeV**. The corrections exceed the 1 MeV reporting threshold separately in all 16 cases. The net change never reaches it.

[Try the 16 boundaries](../../evidence/G10.04/mass.html) · [Frozen tests](protocol.md) · [Numerical methods](../../../adapters/high_energy/README.md) · [Audit](../../evidence/G10.04/audit.json) · [External values](../../evidence/G10.04/crundec.json)

## Rerun

From the root with a populated Cargo cache, NumPy and Python, omit .exe on Unix.

```text
cargo fmt --manifest-path adapters/high_energy/Cargo.toml -- --check
cargo test --manifest-path adapters/high_energy/Cargo.toml --offline --locked
cargo test --manifest-path adapters/high_energy/Cargo.toml --offline --locked --release
cargo build --manifest-path adapters/high_energy/Cargo.toml --offline --locked --release
cargo clippy --manifest-path adapters/high_energy/Cargo.toml --offline --locked --all-targets -- -D warnings
python -I -B research/experiments/R-RG/audit.py adapters/high_energy/target/release/harmony-threshold.exe
```

The audit compares a repeated Rust stream against committed external results and the historical code. For optional verification use a trusted sibling SEED checkout, a compatible Windows 64-bit Python with SciPy and the [pinned rundec wheel](https://pypi.org/project/rundec/0.7/#files), or Selenium with installed Chrome and ChromeDriver, respectively.

```text
python -I -B research/experiments/R-RG/source.py ../SEED
python -I -B research/experiments/R-RG/crundec.py PATH_TO_RUNDEC_WHEEL
python -B research/experiments/R-RG/browser.py PATH_TO_CHROMEDRIVER
```

The wheel name is rundec-0.7-cp310-abi3-win_amd64.whl. The optional comparator checks the SHA-256 of the entire 227,367-byte wheel and both fixed member files, loads the wrapper in an isolated child process using temporary storage and emits JSON. It never searches for a substitute or contacts a package index. If the wheel is unavailable, the archived check remains a comparison against earlier values only. Direct Git blob reads for SEED succeeded despite a local commit-graph warning.

## Three checks with different inputs

1. [Marquard et al. 2015](https://arxiv.org/pdf/1502.01030) display 173.34 GeV as a pole input. Adding their displayed masses and corrections in the four-loop example yields 173.513 GeV. SEED's G1 uses that sum with fixed α₆ = 0.1088. The inverse gives 163.644960 GeV, within the original 0.003 GeV of 163.643. Substituting 173.34 with the same fixed coupling gives 163.481799 GeV and **fails** the same criterion. We do not infer a cause for the different numbers.
2. The other G1 control runs α₅ from 0.1185 at M_Z to 0.1088545931 at 163.643 GeV. It passes the original 0.0003 gate. These are separate checks. The paper describes a different decoupling scale. This reproduction does not validate continuous matching.
3. [Marquard et al. 2016](https://arxiv.org/pdf/1606.06754) supply a revised fourth-order coefficient and a different coupling. At their displayed 163.508 GeV and fixed α₆ = 0.1085, the printed coefficients yield 173.334638 GeV, within 0.000639 GeV of the sum of the displayed terms. The coupled results below solve at μ = m and run the coupling afresh for each root.

## Coupled comparison

For the opening case, the inferred mass with continuous coupling and the older coefficient is 163.512299 GeV. Including decoupling gives 163.514840 GeV. With the updated coefficient it becomes 163.512139 GeV. The external package with its own mass coefficients yields 163.511877 GeV. All 16 updated results lie within 0.268 MeV of that last method. Treat displayed digits as diagnostic.

| Check | Largest absolute discrepancy |
|---|---:|
| Rust versus SEED, three- and four-term continuous inverse | 9.10e−13 GeV |
| Rust versus SEED, running at all 128 roots | 2.36e−16 |
| Rust versus CRunDec, same printed mass coefficients | 1.28e−10 GeV |
| Couplings in matched calculations, same convention | 1.11e−12 |
| Rust forward pole residual | 9.95e−13 GeV |

The two couplings were compared separately. There are 128 Rust roots from eight schemes, 32 historical inverses and 80 separate external inverses, plus fixed-coupling controls. The historical method is shared with dessert. Agreement between those repositories would reuse the same source. Only the separate numerical paths test the implementation independently.

## Uncertainty and limits

At 173.34 GeV the updated mass ranges from 163.415922 to 163.608085 GeV over the coupling grid. Across all cases adding the fourth pole term with continuity lowers the result by 176.57 to 190.64 MeV. Varying the older coefficient by ±0.25 moves the matched roots by up to 5.607 MeV. Varying the updated coefficient by ±0.017 moves them by up to 0.382 MeV. These are separate conditional sensitivities. They do not form a total uncertainty. Grid width is a design choice.

The comparison leaves higher orders, the mass definition's physical limitations, scale variation, lighter-mass effects and the relationship to experimental mass estimates unresolved. No electroweak matching, high-scale hypothesis, change to a sealed prediction or change to a default provider is licensed by these results.
