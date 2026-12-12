# Observe a transport model

[Offline reviewer view](../../research/evidence/G04.03/observation.html) · [Uncertainty and limits](../../research/uncertainty.md) · [Protocol](../../research/protocols/observation.md) · [Audit](../../research/evidence/G04.03/audit.json)

Run in the repository root with the locked dependencies cached. The observer uses the existing network solver with 32 steps per second. It needs no device, server or partner checkout.

```sh
cargo test --manifest-path crates/harmony-observe/Cargo.toml --locked --offline
cargo build --manifest-path crates/harmony-observe/Cargo.toml --release --locked --offline
cargo build --manifest-path crates/harmony-observe/Cargo.toml --release --example assess --locked --offline
```

## Trusted operator

The operator selects a policy and a decision time. Pipe a private [scenario](../../knowledge/models/networks/pair.json) into the producer. Supply only successful stdout to the controller. An unavailable observation returns 2, empty stdout and a fixed diagnostic on stderr. These examples use PowerShell.

```powershell
$scenario = Get-Content -Raw knowledge/models/networks/pair.json
$observer = "crates/harmony-observe/target/release/harmony-observe.exe"
$scenario | & $observer total 7
$scenario | & $observer with-a 6
$scenario | & $observer with-a 7
```

In a POSIX shell, omit .exe and use input redirection.

```sh
crates/harmony-observe/target/release/harmony-observe with-a 7 < knowledge/models/networks/pair.json
```

The clock is a canonical whole number from 0 to 32 s. The total is sampled every 5 s starting at 0. With `with-a`, the additional A channel starts at 5 s. Each measurement arrives 2 s later. Integer values are micromoles. At decision time 6 only the initial total is available. At 7, the original preparation produces the following second row.

```json
{"sampled_s":5,"available_s":7,"total_umol":1000000,"a_umol":525910}
```

A missing channel is omitted. Before the first delivery the list is empty. The [library](../../crates/harmony-observe/src/lib.rs) accepts just the required prefix of a one-second trajectory. Unreleased rows are ignored. The offline CLI first solves the whole scenario, so successful-message isolation does not guarantee request availability or constant timing. The controller must never have access to the private input, policy selector or reviewer output.

## Independent checks

The reviewer example is built separately. It reveals the complete synthetic stocks for audit only. It also checks the historical resolver lock from the repository root. Leave the .exe suffix off both paths on Unix.

```sh
python -B tests/observability/audit.py crates/harmony-observe/target/release/harmony-observe.exe crates/harmony-observe/target/release/examples/assess.exe
python -B tests/observability/edge.py crates/harmony-observe/target/release/harmony-observe.exe
```

The first command compares 198 histories against 80-digit decimal arithmetic, checks the locked endpoint, and recomputes propagated standard uncertainties. The second keeps the rounding regressions separate. The [browser check](browser.py) is optional. It requires Selenium 4, local Chrome and an explicit path to a compatible ChromeDriver.

```sh
python -B tests/observability/browser.py PATH_TO_CHROMEDRIVER
```

The [reviewer page](../../research/evidence/G04.03/observation.html) contains all three prerecorded traces. The browser test checks its embedded data against the saved audit, switches both policies across every decision time and checks the six correlation choices on two viewport widths.
