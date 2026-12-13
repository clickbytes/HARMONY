# R-COMPARTMENT · Synthetic passive transport

The [pre-evaluation question, tolerances, input hashes and stop rule](../../iterations/2026-12-13-G08.01.md#protocol-before-evaluation) control this comparison. The [measured cases](comparison.json) and [audit](audit.py) provide the record. [Build and read the results](../../../applications/organization/compartment/README.md).

## Provenance and reuse

[Source fixture](source.json) is a byte copy of the CC0 1.0 [open chamber](https://github.com/clickbytes/origins-of-organization/blob/d70736dcb35847bbc6f27a1c825be9a5d55b1ef1/simulations/pulse-wash/scenario.json). The [upstream protocol](https://github.com/clickbytes/origins-of-organization/blob/d70736dcb35847bbc6f27a1c825be9a5d55b1ef1/simulations/pulse-wash/PROTOCOL.md) specifies pure transport with two neutral labels, no chemistry and no fitted terms. The [original comparison](https://github.com/clickbytes/origins-of-organization/blob/d70736dcb35847bbc6f27a1c825be9a5d55b1ef1/simulations/pulse-wash/README.md) supplies rounded baselines. No upstream executable, data download or solver installation is required.

The [existing HARMONY column](../../../knowledge/models/transport/README.md) lacks this prescribed advective outlet. The [passive package](../../../knowledge/packages/transport/README.md) describes a closed interface. It supplies the second control unchanged. Its unequal volumes and prescribed barrier belong only to the closed case. The [measurement model](../../../crates/harmony-observe/src/lib.rs) supplies the zero-threshold amount detector. The open case calls for cell means and signed fluxes. NIST describes [cell-centered finite volumes](https://pages.nist.gov/fipy/en/stable/numerical/discret.html) and [upwind interpolation](https://pages.nist.gov/fipy/en/stable/numerical/scheme.html).

## Open chamber

In each transverse plane the data are uniform. Each interior face therefore moves the same amount in every parallel column. A transverse face moves zero. The axial stencil below is sufficient for these data. A mesh of N cells uses Δx = 10/N µm. For positive velocity u = 1 µm/s and D = 0.1 µm²/s the flux between neighboring cell means is

```text
J(i→i+1) = u c(i) + D [c(i) − c(i+1)] / Δx
c(i,t+Δt) = c(i,t) + Δt [J(in) − J(out)] / Δx
```

All fluxes use the old state. At the two end faces use only the prescribed incoming or local outgoing convective flux. The explicit diagonal is nonnegative when u Δt / Δx + 2 D Δt / Δx² ≤ 1. The clock uses integer step indices. The last feeding step ends at 10 s. The next step uses zero inlet concentration. The source and outlet terms are recorded separately for each label. The concentration in µmol/L times volume in µm³ times 10⁻³ gives the amount in amol.

The pooled and spatial readouts both use total retained amount divided by the same 1,000 µm³ volume. The independent Python calculation powers a discrete transition matrix with extra rows for inlet, outlet and source switch. It reverses the label assignments in a second calculation. Equal totals need not reveal which history a label followed. Matrix agreement verifies the discrete calculation. Grid sensitivity still limits any interpretation of the spatial profile.

## Closed interface and depth

For the tracer only, the independent check uses L(t) = T/3 + [L(0) − T/3] exp(−0.015 t) with stocks in mol and time in s. The right stock is T − L. A positive signed transfer is L(0) − L(t). The immobile marker stays at the left. It contributes nothing to the tracer reading. The detector's third slot is structurally empty.

For the separate [depth control](https://github.com/clickbytes/origins-of-organization/blob/d70736dcb35847bbc6f27a1c825be9a5d55b1ef1/docs/SIMULATION_FRAMEWORK.md) take two dimensionless cosine profiles with unit means and amplitude 0.9. Their mean product is 1 ± 0.9²/2. A 128-point midpoint check preserves both unit means and distinguishes the two signs. This is a geometric counterexample to reconstructing a second moment from two averages.

No empirical calibration, material identification, continuum resolution guarantee or biological conclusion is part of this experiment.
