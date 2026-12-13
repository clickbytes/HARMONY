# Windows CPU release rehearsal

**G13.01 remains open.** No distribution is approved. The owner has not chosen a HARMONY license. No hosted CI run has been recorded. No tag or registry reservation exists as part of this exercise.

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

Before acceptance obtain the owner decision, review the package and notices, demonstrate hosted CI on the declared platform and submit migration evidence for independent release review. [Local protocol](../research/evidence/G13.01/protocol.md) · [Local results](../research/evidence/G13.01/rehearsal.json)
