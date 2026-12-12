# From a failed check to a research question

The [network solver](../../knowledge/models/networks/README.md) provides two different reasons a check can fail. The [live ledger](research/HARMONY/) keeps the cause, alternatives, comparison and next check attached to each original observation. The [worked example](../../docs/GAP_EXAMPLE.md) remains separate.

| Local case | Result | What to check next |
|---|---|---|
| [GAP-0002](research/HARMONY/GAP-0002/protocol.md) · numerical | B at 1 s missed the target by a factor of 38.68 even at 32 steps/s. The largest balance residual stayed below 1e−13 mol. | Retain both original controls. Independently test a narrower accuracy claim or a better method on the same inputs. |
| [GAP-0003](research/HARMONY/GAP-0003/protocol.md) · implementation defect | A trailing line feed passed the original schema. The CLI rejected it. The corrected schema agrees on the 20 paired cases. | Retain the old failure and corrected comparison. Separate verification and review are required before closing this record. |
| [Example GAP-0001](../../docs/spec/feedback/gap-0001.json) · unresolved information | The smallest possible worst error for a common point estimate is about 0.159 mol. The limit is 0.01 mol. | A measurement that distinguishes the preparations could change the result. |

Both live cases remain **triaged**. They have no decisions. No routing suggestion grants transmission rights.

## Reproduce

Run from the root with the locked Rust dependencies available locally. Commands below use Windows paths. Omit the .exe suffix on Unix. The Python controls require jsonschema.

```sh
cargo build --manifest-path crates/harmony-research/Cargo.toml --release --locked --offline
cargo build --manifest-path crates/harmony-solvers/Cargo.toml --release --locked --offline
crates/harmony-research/target/release/harmony-gaps.exe tutorial .
crates/harmony-research/target/release/harmony-gaps.exe replay . research/gaps/research/HARMONY/GAP-0002/events.jsonl
crates/harmony-research/target/release/harmony-gaps.exe replay . research/gaps/research/HARMONY/GAP-0003/events.jsonl
cargo test --manifest-path crates/harmony-research/Cargo.toml --locked --offline
python -B research/gaps/audit.py crates/harmony-research/target/release/harmony-gaps.exe crates/harmony-solvers/target/release/harmony-network.exe
python -B tests/network/independent.py crates/harmony-solvers/target/release/harmony-network.exe
python -B tests/network/schema_check.py crates/harmony-solvers/target/release/harmony-network.exe
```

[Audit output](../evidence/G04.01/audit.json) · [Event contract](../../schemas/gap/README.md) · [Frozen question](../protocols/gap-registry.md)

The audit rebuilds the two histories in temporary storage, verifies every accepted prefix and checks that refusals leave it intact. It recreates the old identifier rule in memory at the archived digest. The final two commands rerun the independent recurrence, the original pair and ramp, and the paired identifier controls.

### Why checking the total is insufficient

For this high-rate case only, take T = A + B + C, U = A − C and V = A − 2B + C. With amounts in mol and time in s, the four equal rates of 0.25 per second and constant inflow of 0.1 mol per second give

```text
T' = 0.1              T(0) = 64
U' = 0.1 − U/4        U(0) = 0
V' = 0.1 − 3V/4       V(0) = 64
B  = (T − V)/3        A,C = (2T + V ± 3U)/6
```

The inflow fixes T exactly in the mathematical solution. It leaves the decay of V to be computed separately. An error in V changes B while preserving T. The [audit](audit.py) evaluates the closed form at 80 decimal digits and compares each stock with the actual Rust result. The [independent recurrence](../../tests/network/independent.py) solves for signed transfers instead. The agreement diagnoses a limitation of the numerical method for this input. No measured transport data were used.
