# Can a balanced simulation be wrong?

Yes. In the high-rate example the simulator accounts for all material within the balance tolerance, yet predicts too little in compartment B after one second.

Build the CPU executable from the repository root with `cargo build --release --locked --bin harmony`. On Windows use `harmony.exe`. Run these commands from the checkout.

```sh
target/release/harmony diagnose knowledge/models/networks/pair.json --reference research/evidence/G15.05/reference.json
target/release/harmony diagnose knowledge/models/networks/ramp.json --reference research/evidence/G15.05/reference.json
target/release/harmony diagnose research/evidence/G15.05/upper.json --reference research/evidence/G15.05/reference.json
target/release/harmony diagnose research/evidence/G15.05/upper.json
```

## Read the two verdicts

The command runs the existing three-compartment RK4 solver at 32 steps per second. It evaluates derivatives 3,840 times and checks 31 observations from 0 to 30 seconds. Each row describes a synthetic input. All errors are maximum absolute errors in mol.

| Input | Balance, limit 2 × 10⁻¹² | Stock accuracy, limit 5 × 10⁻¹⁰ | Worst stock |
| --- | ---: | ---: | --- |
| Pair | 8.88 × 10⁻¹⁶, pass | 3.53 × 10⁻¹², pass | B at 5 s |
| Ramp | 1.72 × 10⁻¹⁵, pass | 1.00 × 10⁻¹¹, pass | B at 4 s |
| High rates | 9.37 × 10⁻¹⁴, pass | 1.93 × 10⁻⁸, fail | B at 1 s |
| High rates without the table | 9.37 × 10⁻¹⁴, pass | unknown | unavailable |

`balance` checks each compartment against its signed transfers, the total and the integrated supply. `stock_accuracy` compares each of the 93 sampled stocks to a pinned independent calculation. The high-rate case keeps [GAP-0002](../research/gaps/research/HARMONY/GAP-0002/protocol.md) visible. Neither test establishes experimental validity or a bound between samples.

Read **both** fields in the JSON report. Exit 0 means the diagnostic ran, including when a criterion failed. Omit the table, supply a missing file or change an input and the accuracy verdict becomes `unknown` with a reason and a null error. The case key hashes the full UTF-8 input after CRLF normalization, so even reformatting can invalidate the match. A readable table with an unrecognized digest is rejected with exit 2. Add `--json` for structured command errors.

## Reproduce the reference

The [reference check](../research/evidence/G15.05/oracle.py) regenerates the table with the independent decimal recurrence. The [replay](../research/evidence/G15.05/replay.py) compares it with archived matrix exponentials for the pair and ramp and a closed-form solution for the high-rate case. Use the local Python research environment with `jsonschema` installed.

```sh
cargo build --manifest-path crates/harmony-solvers/Cargo.toml --release --locked --bin harmony-network
python -I -B research/evidence/G15.05/replay.py target/release/harmony crates/harmony-solvers/target/release/harmony-network
```

[Measured outputs](../research/evidence/G15.05/results.json) · [Frozen protocol and costs](../research/iterations/2026-12-13-G15.05.md)
