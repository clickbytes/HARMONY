# Test the SEED-G bridge

[Adapter](../../adapters/seed_g/README.md) · [Frozen cases](../../research/protocols/seed-g.md) · [Archived audit](../../research/evidence/G02.06/audit.json)

Use Python with assertions enabled from the checkout root and cached Rust dependencies. The recorded run used Python 3.14.7, jsonschema 4.26.0 and mpmath 1.3.0. The optional display check uses local Chrome, a compatible ChromeDriver and Selenium 4.45.0.

```powershell
$env:CARGO_BUILD_JOBS = "2"
$probe = "tests/seed_g/target/release/harmony-graph-probe.exe"
$families = "tests/families/target/release/harmony-families.exe"
cargo build --manifest-path tests/seed_g/Cargo.toml --release --locked --offline
cargo build --manifest-path tests/families/Cargo.toml --release --locked --offline
python -B -m unittest discover -s tests/seed_g -v
python -B tests/seed_g/audit.py $probe $families
python -B tests/families/audit.py $families
python -B tests/seed_g/browser.py PATH_TO_CHROMEDRIVER
```

Omit executable suffixes where appropriate. No upstream clone is needed.

- [Interchange tests](test_interchange.py) exercise all relation types and quantity roles, both native graphs, synthetic controls, duplicate keys, identity, contexts, premise subsets, mutations and caller isolation. A native validator and a separate Draft 2020-12 engine check round trips. Both see the same schema.
- The [audit](audit.py) drives the public CLI. It compares all 32 diffusion premise selections, including no premises. It also constructs explicit call records. The test process passes only the selected typed scalar arguments to the [Rust probe](src/main.rs), with its own fixed choice of operation and an explicit trusted executable path. The probe links to the existing reference and mechanics crates and echoes the actual values alongside results. It has no graph interpreter and no separate Rust unit tests.
- Decimal arithmetic independently checks diffusion. The spring probe and family CLI share a numerical kernel. Their exact endpoint agreement tests the mapping. The independent [analytical audit](../families/audit.py) separately checks the original moving examples across all integration ticks.
- The [browser test](browser.py) checks every stored decision and displayed value at two widths, including removal and restoration of the flux premise. The page uses fixed local data and does no arbitrary graph calculation.

The command ledger covers compilation, testing and refused trials. The CLI audit records per-invocation exit status, duration and stream hashes. Timing and local executable hashes vary across builds.
