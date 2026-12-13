# EI-0002 · Zero current can hide a salt flux

Open [What crosses the barrier?](../../evidence/G06.05/ports.html) locally. Set the slab to 1 and 0.125 mol/m³. After a day **5.149985 µmol of salt** have moved right. Each ion carries a charge of opposite sign with magnitude 0.496898 C. The net charge stays exactly zero while the free energy decreases by 32.3572 mJ. Equal concentrations give the same current and no salt movement. A charge measurement alone cannot distinguish the two histories.

Switch to the neutral barrier with 1 µM on the left and zero on the right. After 60 s the model gives **0.395620 amol of tracer** transferred and a free-energy decrease of 2.34365 fJ. The marker stays on its starting side even across a gradient. Its zero permeability is assigned. Both input records are idealized, with unknown empirical accuracy.

## Reproduce the comparison

Use [the package instructions](../../../knowledge/packages/transport/) to build the common law. Build its separate electrochemical reference and run these checks from the repository root using Python with mpmath installed. On Unix omit the executable suffix.

```sh
cargo build --manifest-path knowledge/models/electrochemistry/Cargo.toml --release --offline --locked
python -I -B research/ecosystem/EI-0002/audit.py knowledge/packages/transport/target/release/harmony-passive-interface.exe knowledge/models/electrochemistry/target/release/harmony-electrochemistry.exe
python -I -B research/ecosystem/EI-0002/controls.py knowledge/packages/transport/target/release/harmony-passive-interface.exe
```

The optional display check uses Selenium and a locally installed compatible Chrome and ChromeDriver. Pass the driver path as the single argument to `python -B research/ecosystem/EI-0002/browser.py`. No browser or Rust executable is needed to read the [final data](../../evidence/G06.05/final.json).

The [protocol](protocol.md) freezes input origins, limits, signs, comparison methods and counterexamples. The [Python reference](reference.py) independently evolves slab amounts by a matrix exponential and neutral concentrations by scalar decay. Compare both endpoint free energy and the integrated dissipation at 90 decimal digits. The [audit](audit.py) also compares 32 initial ion rates with G06.03. Their largest deviation was below 1.953e−26 mol/s. A finite bath changes over time, so that comparison applies only at the initial boundaries.

| Maximum absolute error or closure, rounded up | Slab | Compartment |
|---|---:|---:|
| Concentration, mol/m³ | 1.309e−16 | 1.230e−19 |
| Amount or integrated transfer, mol | 2.944e−21 | 2.781e−34 |
| Signed local balance, mol | 3.360e−21 | 2.408e−34 |
| Total inventory, mol | 3.740e−21 | 2.876e−34 |
| Rate, mol/s | 1.613e−26 | 3.093e−36 |
| Individual charge, C | 2.403e−16 | 0 |
| Free-energy loss, J | 1.692e−17 | 1.194e−30 |

**Failed transfer.** Imposing zero voltage instead of zero current gave 1.206 to 8.443 µA in magnitude in the twelve unequal cases. The reduced law cannot represent this constraint. The [local questions](routing.json) also record the missing evidence for barrier permeability. No partner task was opened.

## Which evidence to use

[Final results](../../evidence/G06.05/final.json) use the revised package. The [input review](input-review.md) explains the Boolean substitutions and raw decimal rounding issue. The [reply review](reply-review.md) covers individual responses and aggregate energy. The [confirmation](../../evidence/G06.05/confirmation.json) with all checks enabled differs from final.json only in timings. All 1,108 negative checks were refused.

To inspect the historical checkers, use a disposable copy. Apply each reverse patch with `git apply --unidiff-zero` from the root, using the files in `research/evidence/G06.05/`. Apply `before-reply.diff` first for the original final.json run, then `before-precision.diff` for the intermediate version. Apply `initial.diff` last to inspect the first checker. The suite bytes agree across all four runs. Only the revised boundary is supported. The [command ledger](../../evidence/G06.05/checks.jsonl) includes unsuccessful checks.
