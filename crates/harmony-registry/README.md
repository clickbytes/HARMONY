# Resolve an offline calculation

Run these commands from the HARMONY root with a Rust 2024 toolchain and the locked crates cached. Append .exe to the executable name on Windows when invoking it from Python. The three targets consume only repository files. Nothing is installed, fetched or written by the resolver.

```sh
cargo build --manifest-path crates/harmony-registry/Cargo.toml --release --locked --offline
crates/harmony-registry/target/release/harmony-resolve exchange
crates/harmony-registry/target/release/harmony-resolve thermal --require unit=J
crates/harmony-registry/target/release/harmony-resolve hydrogen --require calibration=CODATA-2022
```

From another working directory, give the executable an explicit `--root PATH` to a trusted checkout. Repeat `--require KEY=VALUE` for up to 16 distinct exact matches. These assertions constrain the request. They never supply missing data. For example, asking for `thermal --require unit=mol` or `hydrogen --require uncertainty=joint` fails. Exit 0 produces one JSON report on stdout. Exit 2 produces a JSON diagnostic with reasons on stderr and leaves stdout empty.

| Target | Calculation | Required context |
|---|---|---|
| exchange | Two amounts at 30 s using the existing scalar solver | Synthetic, mol, constant first-order rates |
| thermal | Two excess energies at 30 s, two rates and two final temperatures | Synthetic, J, constant capacities, 300 K reference |
| hydrogen | Reduced mass, ground-state energy and positive ionization magnitude | Nonrelativistic isolated hydrogen, n = 1, SI-2019 and CODATA-2022 central values |

## Read the report

Start at `values`. Each item records a unit, an exact producer ID and input references. A plain name refers to an earlier quantity. A file followed by # and a JSON pointer selects the source field. A fact reference such as `fact:n` reads the exact value from `plan.facts`. The two stock results consume the scenario's own rates. In the thermal case the SDK independently reconstructs both rates from the capacities and conductance and checks them against those inputs. The SDK then converts the two energies to temperatures.

Follow the producer to `plan.steps` for selected dependencies, implementation and source files. Each selected file occurs once in `sources` with its LF SHA-256. The proton mass comes from the explicit second input of the retained G02.04 calculation. Neither a stored energy nor a published reference supplies the answer. The shared CODATA source is one dependency. Joint uncertainty is unavailable. The [G02.01 records](../../docs/KNOWLEDGE_CONTRACT.md) are context evidence for the two fixtures and retain candidate status. Reference eligibility is limited to these engineering checks.

## Selection and boundaries

The compiled digest pins [models.lock.json](../../registry/models.lock.json). Each identity includes an exact version. All requirements have to be satisfied. Within a requirement the listed alternatives are tried in order, and all users of the same capability share a provider. The search revisits earlier choices on a later conflict. `plan.rejected` contains unsuccessful trials and their reasons. Untried providers are not failures. Failed branches cannot leak their facts into the selected plan.

Validate the entire derivation graph first, including unselected edges, capability matches and cycles. Only the reference profile is enabled. Resolve at most 64 nodes, 128 requirement groups and 1,024 provider trials. The selected files must be ordinary files within the root, each at most 1 MiB. Check the original UTF-8 bytes with only CRLF normalized to LF and evaluate from those checked contents. If a selected file is missing or stale, stop. A changed unselected data file cannot block an unrelated target. A changed lock always requires review. Changing an input, implementation or meaning requires a new affected artifact version, lock revision, reviewed digests and consumer replay. Preserve earlier evidence in Git.

The Rust executable calls three fixed consumers. It cannot run commands encoded in data, load arbitrary models or prove that a supplied binary is trustworthy. Use a trusted build and stable checkout. Checksums guard consistency. They provide no authentication against coordinated changes to code and pins. The registry does not compose models or propagate uncertainty. The scenarios and reference arithmetic retain their [original limits](../../research/protocols/resolver.md).

## Replay

```sh
cargo test --manifest-path crates/harmony-registry/Cargo.toml --locked --offline
python -B tests/resolver/audit.py crates/harmony-registry/target/release/harmony-resolve
```

The Python audit runs in temporary directories, tests line endings and changed files and compares the numerical results with independent 80-digit formulas. It needs Python 3.10+ and the standard library only.
