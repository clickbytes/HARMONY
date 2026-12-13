# Follow two transfers on one ledger

The meter moves 0.3 mol from A to B in 30 seconds. Why does B end up only 0.049876 mol higher? Reversible exchange acts on the changing stocks. As B fills, more material flows back toward A.

## Run the comparison

Use a trusted checkout with the [offline Rust dependencies](RELEASE.md) available. Run from the repository root. Add `.exe` to executable paths on Windows.

```sh
cargo build --locked --offline --release --bin harmony
target/release/harmony compose exchange
target/release/harmony compose metered
target/release/harmony compose thermal
```

From another directory, pass `--root PATH` to select the trusted checkout. Keep it stable during the calculation. Each command prints one `harmony.composition/1` JSON document to stdout. No output directory is created. Add `--json` to receive structured errors too. Unknown cases, extra options and missing or changed selected inputs exit 2 without a partial trajectory.

Read `samples[30]` for the final stocks and `postings`. Each signed pair gives the cumulative change in A and B since time zero. Read one row at a time. Summing rows across time counts earlier transfers repeatedly.

| Synthetic case | Net exchange A → B | Meter A → B | B after 30 s | Conserved total |
|---|---:|---:|---:|---:|
| [Exchange](spec/exchange.json) | 0.748141 mol | Absent | 0.748141 mol | 1 mol |
| Metered exchange | 0.498017 mol | 0.300000 mol | 0.798017 mol | 1 mol |
| [Thermal](spec/thermal.json) | 14.962819 J | Inapplicable | 14.962819 J | 20 J |

The metered case explicitly adds a synthetic 0.01 mol/s internal flow to the exchange inputs. Its energy cost is unknown. Temperature is available only for the thermal case and uses the [supplied capacities and reference temperature](../examples/thermal/context.json). A [network with boundary inflow](NETWORK_CLI.md) has different accounting.

## What is checked

The CLI uses the [typed planner](../crates/harmony-registry/src/plan.rs) with the pinned [model lock](../registry/models.lock.json). It verifies each selected file by LF-normalized SHA-256 before using its contents. The [composer](../crates/harmony-composer/src/lib.rs) checks resource ownership and each signed posting. A duplicate meter would conserve the total but violate the one-entry-per-flux rule.

The output lists the sources, input rates and prescribed flow. `scalar_comparison` applies to exchange and thermal only. `registry_endpoint_comparison` is false in the main CLI. The dedicated G03.01 example runs the full resolver and checks registered endpoints for the two unforced cases.

## Replay all 93 observations

After building the main CLI, run the following from the repository root.

```sh
cargo build --locked --offline --release --manifest-path crates/harmony-composer/Cargo.toml --example compose
python -I -B research/evidence/G15.02/replay.py target/release/harmony crates/harmony-composer/target/release/examples/compose
```

The [replay](../research/evidence/G15.02/replay.py) checks the original program against the archived controls and 80-digit Decimal calculation, then requires identical physical results and source records in the main CLI. It injects a balanced duplicate posting and tests each selected source missing and modified. The absolute limit of 2 × 10⁻¹² in mol, J or K applies to these three synthetic controls. The CLI accepts only these named cases. The underlying composer can refuse ambiguous near-depletion calculations. No empirical rates, arbitrary process combinations or energy model for the meter have been validated.

[Equations and limitations](COMPOSITION.md) · [Measured errors](../research/evidence/G15.02/results.json) · [Iteration record](../research/iterations/2026-12-13-G15.02.md)
