# How much of the previous material is still inside?

A volume average answers how much is present. It can hide both the path the material took and the direction in which it moved. Try these two synthetic controls with the same six observation times.

## Open chamber with through-flow

At 10 s the external supply of the entering label stops. Five seconds later every simulation still contains some of that label. Both the inventory and the discharge are measured in amol. The initial label is tracked separately.

| Axial cells | Step, s | Initial label inside at 10 s | Entering label inside at 15 s | Entering label discharged by 15 s |
| ---: | ---: | ---: | ---: | ---: |
| 1, mixed | 0.020 | 0.367511 | 0.383432 | 0.616568 |
| 8 | 0.050 | 0.145236 | 0.479050 | 0.520950 |
| 16 | 0.050 | 0.108596 | 0.491878 | 0.508122 |
| 32 | 0.050 | 0.084161 | 0.497525 | 0.502475 |
| 32 | 0.025 | 0.086475 | 0.497227 | 0.502773 |

Both right-hand columns add to the incoming 1 amol dose, within numerical roundoff. Passive transport alone produces this residual. The amount depends on mixing and spatial resolution. Compare the [recorded histories](../../../research/experiments/R-COMPARTMENT/comparison.json) before using a single mixed compartment.

At the same 0.05 s step, projecting 32 cells onto 16 changed a local reading by as much as 0.0642191 µmol/L. Halving the time step on 32 cells changed it by up to 0.00707536 µmol/L. Neither test establishes a continuum error bound.

## Closed barrier without through-flow

The two preparations each contain 1 amol of mobile tracer. Initially it is all on the left in one preparation and all on the right in the other. The right volume is twice the left. Both appear identical to a detector that sees only the total.

| At 60 s | Initially left | Initially right |
| --- | ---: | ---: |
| Total tracer, amol | 1 | 1 |
| Left tracer, amol | 0.604380 | 0.197810 |
| Signed transfer to the right, amol | +0.395620 | −0.197810 |

One resolved observation distinguishes these histories. There is no flow across the outer boundary. The interface coefficients and detector are assigned, and the marker is immobile by construction. The [protocol](../../../research/experiments/R-COMPARTMENT/protocol.md) explains why this control has a different boundary from the first and how a depth average can hide a correlation.

## Run locally

From the repository root with the locked dependencies cached, use the CPU build. The audit uses Python 3.10 or later and mpmath (tested with 1.3.0). On Windows append `.exe` to the executable name.

```sh
cargo build --manifest-path applications/organization/compartment/Cargo.toml --release --offline --locked
cargo test --manifest-path applications/organization/compartment/Cargo.toml --release --offline --locked
applications/organization/compartment/target/release/harmony-compartment
python -I -B research/experiments/R-COMPARTMENT/audit.py applications/organization/compartment/target/release/harmony-compartment
```

The executable takes no arguments. It prints a fixed JSON comparison with cell values, amounts, boundary receipts and a two-volume detector trace. The three numerical sensitivity checks reproduce the rounded upstream reference. No calibration data, empirical accuracy, biological application or general purpose flow solver is supplied.

[Source and methods](../../../research/experiments/R-COMPARTMENT/protocol.md) · [Frozen criteria and costs](../../../research/iterations/2026-12-13-G08.01.md) · [Shared barrier](../../../knowledge/packages/transport/README.md)
