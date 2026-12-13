# Windows CPU release rehearsal

**Handoff, 13 December 2026.** The maintainer paused active work and requested a Git handoff. The handoff baseline is `2c002a070b441061707b6f5582025a86cf4b3ff6` on `main`, active graph `engine-8` over base `0.2-proposed`. The handoff scope is documentation and the recorded G13.01 evidence. The maintainer authorized the handoff push to `origin/main`.

**G13.01 remains open.** No distribution is approved. The owner has not chosen a HARMONY license. No tag or registry reservation exists as part of this exercise.

The [hosted Windows rehearsal](https://github.com/clickbytes/HARMONY/actions/runs/49110037534) passed on `windows-2022` at `2c002a070b441061707b6f5582025a86cf4b3ff6` with Rust 1.99.0 and the runner's Python 3.12.10. The job took 48 seconds. All 37 Rust tests passed, the archived and current error summaries matched, and the migration check matched 31 rows. The rehearsal reported binary SHA-256 `70258c0e15443c22a4d0eac99b284e2826ce5343108082d3e00377133a8d8393`. The local rehearsal below used Python 3.14.7.

## Reproduce the local check

Use Windows x64, Rust 1.99.0 MSVC, Python 3.14.7 and the root Cargo.lock. Prepare the dependency cache once with [cargo fetch --locked](https://doc.rust-lang.org/cargo/commands/cargo-fetch.html) on a connected machine. Run from the repository root.

```powershell
cargo test --locked --offline --release -j 2
cargo build --locked --offline --release -j 2 --bin harmony --example exchange
python -I -B .github/workflows/rehearsal.py target/release/harmony.exe target/release/examples/exchange.exe
```

The [manual workflow](../.github/workflows/rehearsal.yml) uses a hosted Windows image and reports its Python version. Toolchain installation and cache preparation need network access. The tests and replay use local files. Only run trusted builds. Environment variation can change executable hashes. Retain the original binary for exact historical verification.

## Migration boundary

The [rehearsal](../.github/workflows/rehearsal.py) checks the initial exchange example against the retained CSV, then compares all 31 displayed samples with the [CLI](CLI.md) scenario. Keep both original run directories intact. The arithmetic audit reads both archives without executing their contents. Fresh runs use the new binary and verify against their inputs. Reusing an output path must fail and leave the first run verifiable. A changed trace and an unsupported scenario version must fail. Use new paths for every conversion. There is no general schema upgrader. Preserve drafts and obtain missing protocol identity, prior work and disclosure from the owner before migrating incomplete research records.

## Package and notice inventory

Keep the internal root package harmony-core 0.1.0 and binary harmony. The separate crates/harmony-core manifest declares harmony-interactions. This rehearsal covers only the root package. The manifest is frozen in the H1 evidence. A future packaging change needs a separate reviewed version preserving those inputs.

Reproduce the 21 third-party entries with `cargo metadata --format-version 1 --offline --locked`. The lockfile fixes versions. Sixteen entries declare MIT OR Apache-2.0. generic-array and zmij declare MIT, memchr declares Unlicense OR MIT, version_check declares MIT/Apache-2.0 and unicode-ident declares (MIT OR Apache-2.0) AND Unicode-3.0. These are metadata observations. Collect and review actual notices for each intended bundle before distribution. Keep [SEED-G](../adapters/seed_g/upstream/LICENSE), [MATTER](../adapters/matter/upstream/LICENSE) and [cell model notices](../applications/amperes/reference/NOTICE.md) with their separate sources. This check excludes adapters, partner datasets, research applications and external solver environments.

## Package scope check

At `2c002a0`, `cargo package --list --allow-dirty --locked --offline` listed 1,369 paths from this checkout, including 594 under `research/`, 448 under `related/` and 34 under `adapters/`. This source package inventory exceeds the root CPU rehearsal scope. A source distribution needs a reviewed file list and a build and replay from the resulting package. The narrower candidate is a Windows x64 archive with `harmony.exe`, its usage instructions, the HARMONY license and the reviewed notices for the included files. The exchange example remains part of the migration check. Review the exact archive contents before distribution.

The local Cargo cache contained top-level license or copying files for all 21 locked third-party packages, including `LICENSE-UNICODE` for `unicode-ident` and `COPYING` plus `LICENSE-MIT` for `memchr`. The cache inventory establishes availability. Review which texts and notices belong with the selected bundle and retain them with that bundle.

An independent evidence check by `/root/ci_evidence` verified the hosted log against the rehearsal protocol and G13.01 acceptance criteria. The criteria require hosted evidence for the declared platform and offline fixtures. They allow the hosted and local Python versions observed here. The check supports the Windows rehearsal and the recorded migration result.

Before acceptance obtain the owner decision, review the package and notices, and submit the local migration evidence and hosted run for independent release review. [Local protocol](../research/evidence/G13.01/protocol.md) · [Local results](../research/evidence/G13.01/rehearsal.json)

## Resume from this handoff

- **Release.** G13.01 is the only dependency-ready task that matches the current local scope. Use the hosted run above and the preserved local rehearsal. Obtain the license decision, confirm a file list for the chosen bundle, review accompanying notices and obtain an independent release disposition. G13.02 depends on accepted release prerequisites. The handbook approval covers the documented snapshot. [Release rehearsal review](../research/reviews/G13.01-rehearsal.md)
- **Engine.** The active projection records 36 of 38 core, 20 of 36 extension and 0 of 18 partner tasks with accepted dispositions. G15.07 found four failures for the pooled analytical prediction. The Rust CLI rejected the 1 amol inputs before integration, leaving numerical transfer inconclusive. G15.08 independently reviewed CPU baseline medians of 137.85 ms for the exchange workbench and 18.02 ms for the history pipeline. Normalizing the three stocks is the next proposed experiment. It needs a reviewed graph addition and a frozen comparison, including the separate invalid-rate control. [Active graph](../research/coordination/ACTIVE.md) · [Transfer findings](../research/results/engine-transfer.md) · [CPU findings](../research/results/engine-performance.md) · [Engine proposals](../ROADMAP.md#proposed-next-engineering-slices)
- **Queue and authority.** Recompute readiness with `python -B tools/graph_plan.py --state research/task-state.json --ready` and `python -B tools/preflight.py --summary`. At handoff, G08.02, G09.01, G11.02, G11.03 and G12.02 require scope review. Seven partner tasks require external authorization. The project is paused and the handoff task ends at verified delivery. [Agent handoff](AGENT_HANDOFF.md)
- **Coordination cost.** The two bounded Luna reviews covered the missing CI proof and then the successful hosted evidence. Client token and billing data were unavailable. The 16-row MCL routing trial achieved 16/16 in each format and the table saved about 27% of application tokens. The single-row analysis tied or used one more token. The archived H7 comparison saved 17 total tokens while using 11,218 more uncached input tokens. Use a short assignment for one reviewer and consider tabular input for batches of repeated decisions. A production cost advantage remains unmeasured. [MCL register](../research/mcl/README.md)

The handoff checks use the recorded G13.01 run and offline repository tools. Hosted evidence is run `49110037534`, job `151067431964`, one 48-second attempt with 37 tests, 31 migrated rows and three groups of 3, 4 and 2 controls. The binary digest is recorded above. The package inventory is a read-only listing, and the dependency inventory comes from the existing locked Cargo cache. MCL register validation compares against the full baseline commit above.

MCL evidence — MCL-0002, MCL-0003, MCL-0004
