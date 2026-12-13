# G04.05 · Selective replay controls

The [planner](../../crates/harmony-research/impact/) distinguishes a failure to reproduce a calculation from the loss of all support for its conclusion. In [EI-0001](../../research/ecosystem/EI-0001/), two preparations give the same pooled observation but different amounts after one second. The paper calculation of their separation still excludes a uniform 0.01 mol prediction if the numerical implementation is withdrawn. Both arguments require the same frozen inputs. Losing those inputs suspends the conclusion.

## Recorded examples

| Hypothetical withdrawal | Replay or review | What survives |
|---|---|---|
| Thermal context | Thermal | Amount exchange and hydrogen |
| CODATA adjustment | Hydrogen | Both paired cases and the two studies |
| SI definitions | Hydrogen, EI-0002 and its figure | Thermal and amount exchange |
| Exchange implementation | Both paired cases, EI-0001, EI-0002 and both figures | Hydrogen and the EI-0001 analytical exclusion |
| Analytical exclusion alone | No execution required | The numerical counterexample |
| Both EI-0001 supports or their shared fixture | EI-0001, its figure and the conclusion review | EI-0002 and the three resolver cases |

See [all cases](../../research/evidence/G04.05/audit.json), the [frozen protocol](protocol.md) and [command measurements](../../research/evidence/G04.05/checks.jsonl). No source has actually been withdrawn. The versioned table covers 26 records including selected provider bindings. The two archived studies are each treated as a complete audit. A slab change reopens the shared comparison, with no inference about the validity of individual neutral observations. The resolver targets each depend on their selected providers plus the common resolver evidence. This inventory does not enumerate every experiment, runtime library, build input or possible implicit dependency in HARMONY.

## Verify

Use the repository root with a local Rust cache and Python 3.10 or later. Omit the executable suffix on Unix.

```sh
cargo build --manifest-path crates/harmony-registry/Cargo.toml --release --offline --locked
cargo test --manifest-path crates/harmony-research/impact/Cargo.toml --offline --locked
cargo test --manifest-path crates/harmony-research/impact/Cargo.toml --offline --locked --release
cargo build --manifest-path crates/harmony-research/impact/Cargo.toml --offline --locked --release
python -I -B tests/invalidation/derive.py crates/harmony-registry/target/release/harmony-resolve.exe
python -I -B tests/invalidation/audit.py crates/harmony-research/impact/target/release/harmony-impact.exe
```

[derive.py](derive.py) compares the whole table with three real G02.05 plans, the signed-off EI-0001 replay inputs and the EI-0002 package and evidence. It checks all three prior stdout fingerprints and refuses disagreement. Run this research reconstruction only with the trusted protocol and resolver. It cannot update the table.

[The Rust tests](impact.rs) independently expand sufficient groups into sets of file leaves. They check all 82 single withdrawals and 3,321 unordered pairs. [The command audit](audit.py) constructs a temporary CRLF copy, alters and removes each source, injects a revised reference temperature and mock calibration, and verifies that replacing the table alongside a changed source is refused. It compares all original files after recovery. In 300 calls it recorded two clean plans, 267 incident plans and 31 refusals. The archived transcript digest hashes the ordered LF SHA-256 values of each response stream, one per line. No partner actions, automatic replay or graph changes result.
