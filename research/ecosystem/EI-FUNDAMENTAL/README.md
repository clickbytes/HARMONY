# EI-FUNDAMENTAL · Review a withdrawal

[Disposition](../../results/generator.md) · [Frozen tests](protocol.md) · [Decision table](decisions.json) · [Sensitivity results](../../evidence/G10.06/sensitivity-rechecked.json) · [Control results](../../evidence/G10.06/controls-rechecked.json)

Local HARMONY review only. Use Python 3.14 from the repository root with a stable, trusted checkout. Ordinary replay uses the standard library. No software or upstream data are downloaded.

```sh
python -I -B research/ecosystem/EI-FUNDAMENTAL/decision.py
python -I -B research/ecosystem/EI-FUNDAMENTAL/sensitivity.py
```

The first command reports the supported review decisions. The second verifies input bytes before scoring the archived tests and solving 1,911 clock fits. To preview simultaneous retractions of the SEED search and the time-matters frequency table in PowerShell, run

```powershell
Get-Content -Raw research/ecosystem/EI-FUNDAMENTAL/preview.json | python -I -B research/ecosystem/EI-FUNDAMENTAL/decision.py --preview
```

On a POSIX shell redirect the example into `decision.py --preview`. Inspect the JSON even on exit 3. No files are modified. The example reopens moment, pair, compensated and clock. Affected decisions remain pending until independent review and replay. No alternative is automatically promoted.

| Exit from decision.py | Interpretation |
|---|---|
| 0 | All local pins match, no notice supplied. |
| 3 | At least one change, missing input or explicit withdrawal. A withdrawn context can have no affected decision. |
| 2 | Invalid input or unauthenticated decision table. No plan issued. |

The supplied notice must identify this exact manifest and each source by its full key and LF SHA-256. The keys are labels. Only the authenticated table defines local file reads. The foreign entries identify reviewed Git blobs. A notice means an operator has separately verified the withdrawal. The checker validates its structure and version and cannot establish the sender's authority. It does not poll remotes, persist retractions, inspect moving branches or edit historical events. Keep the notice in a reviewed record and include all active withdrawals together on each replay.

The 29 fixed local inputs include the experiment protocol, common reference artifacts, previous reviews and exact archived calculations. Treat an unavailable local input or changed digest like a withdrawal for review. Eight foreign source labels cover specific scientific or contextual claims. For example, the D5-013 archive and code affect only the clock study. The SEED-G diffusion fixture and AVED closure are inspected but unused. AVED's related running-method comparison is context for the threshold decision. PRISM methodology affects the atomic and clock interpretation. A change to a shared result file conservatively reopens all comparisons in it. The table covers decision evidence, without asserting that all these files are runtime imports. Neither the global registry nor any ordinary calculation imports this table.

## Rust controls

Build both executables with cached dependencies. On POSIX remove .exe.

```sh
cargo build --manifest-path sdk/generator/Cargo.toml --release --locked --offline
cargo build --manifest-path crates/harmony-research/impact/Cargo.toml --release --locked --offline
python -I -B research/ecosystem/EI-FUNDAMENTAL/controls.py sdk/generator/target/release/harmony-generator.exe crates/harmony-research/impact/target/release/harmony-impact.exe
```

The control script checks routing with an independent classification of the 37 sources, all singles and pairs, each local pin changed and missing, a valid CLI notice and 21 invalid CLI invocations. It calls the existing Rust impact engine for two inputs in its historical registry. It runs the atomic generator before and after each opt-in, comparing raw direct output bytes. The [command ledger](../../evidence/G10.06/checks.jsonl) also records the separate chemistry test and replay of G10.03–05. The ledger contains Windows build paths and measured costs. Rebuild the relevant Rust binaries before those optional checks.

### Shared inputs and the isolation test

The first table missed five dependencies of the isolation test. The SI table supplies the gas constant through [thermodynamics](../../../knowledge/thermo/src/lib.rs). Both SI and CODATA enter the legacy registry check. The reference decoder and both generator source files support the executable checks. Their withdrawal, alteration or absence now reopens isolation as well as the six atomic decisions. No speculative route enters the chemistry model. A [reverse patch](../../evidence/G10.06/initial.diff) recovers the first table and checks in a disposable copy. The first JSON records remain beside the rechecked versions. Only the manifest digest changed in the results.
