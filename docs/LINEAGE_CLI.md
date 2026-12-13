# Trace a decoder result

Where did 2 milliseconds come from? The [SEED-G diffusion graph](../adapters/seed_g/upstream/data/graphs/diffusion.json) specifies a conditional equation for density. It supplies **zero numerical values**. The [binding](../adapters/seed_g/examples/diffusion.json) supplies both numbers and the interpretation of the observable.

## Run locally

Use the [offline Rust build](RELEASE.md) from a trusted checkout. On Windows append `.exe` to the executable path.

```sh
cargo build --locked --offline --release --bin harmony
target/release/harmony trace diffusion
target/release/harmony trace diffusion --without law.fick
target/release/harmony trace hartree
target/release/harmony trace alpha-pair
target/release/harmony trace alpha-copy
```

The command prints one `harmony.lineage/1` document. Use `--root PATH` outside the checkout. The registry and source inventory are pinned. A missing file, altered digest, unsupported case or invalid option exits 2. Add `--json` to receive the error on stdout.

| Status | Meaning | What to inspect |
|---|---|---|
| `derived` | All premises of the named reference calculation are present. | `result`, `nodes`, `path`, `context` and `files_sha256_lf` |
| `unresolved` | The requested omission removed a required premise. | `missing` names it and `result` is null. A successful diagnostic exits 0. |
| `isolated` | A retrospective control is shown for inspection. | Compare `path.online` with `path.selection`. Neither candidate is evaluated. |

## Separate laws, observations and inputs

| Layer | What the diffusion case requires |
|---|---|
| Graph | Continuity, Fick’s law, constant diffusivity, a smooth field and no sources |
| Observable | One unbounded coordinate, no drift, displacement from the initial position and the second moment relation ⟨Δx²⟩ = 2Dt |
| Supplied values | RMS displacement 2,000 nm and diffusivity 1,000 µm²/s, both synthetic |
| Derived result | Convert to metres and m²/s, then invert the moment relation to obtain 0.002 s |

Withholding Fick’s law invalidates the combined graph explanation. Withholding the RMS distance leaves the conditional field equation intact but prevents this numerical observation. Use `--without` with one ID from `required` to test the difference. It simulates an omission in memory after verifying the complete input files. This is a fixed dependency check. It cannot infer an unknown diffusivity, solve a density field or estimate a first-passage time.

## Audit target leakage

The Hartree case evaluates Eₕ = mₑ(αc)² in joules. Electron mass and the fine-structure constant share the CODATA 2022 adjustment. The speed of light comes from the SI definition. The source standard uncertainties are preserved, with no propagated result uncertainty or independence claim.

In the [SEED search audit](../research/seed-audit/README.md), two formulas can be evaluated without a measured input at run time. Choosing them already used α and the proton magnetic moment ratio. The stored-copy control also used α. Both report `target_leakage=true` from the reviewed selection history. An empty evaluation input list alone cannot support an independent prediction. The CLI uses the fixed [inventory](../registry/generator-candidates.json) and never interprets equation text.

## Reproduce the checks

```sh
python -I -B research/seed-audit/audit.py
python -I -B research/evidence/G15.03/replay.py target/release/harmony
```

The replay checks all 14 omissions, both leakage controls, altered files, source selection and 80-digit arithmetic. The time also matches the [archived reference decoder](../research/evidence/G02.06/audit.json). [Measured differences](../research/evidence/G15.03/results.json) · [Research record](../research/iterations/2026-12-13-G15.03.md) · [Graph semantics](../research/interop/seed-g.md)
