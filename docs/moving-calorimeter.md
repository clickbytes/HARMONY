# Moving calorimeter as a candidate cross-regime benchmark

Documentation proposal only. This does not register a task, accept a solver, modify a graph edge or grant a partner permission. The [analytical reference](https://github.com/clickbytes/SPECIAL-THEORY-OF-OBJECTIVITY/blob/main/docs/moving-calorimeter.md) owns the derivation. Use [the clock note](https://github.com/clickbytes/time-matters/blob/main/reviews/moving-calorimeter.md) for phase comparisons.

## Purpose and inputs

Can the same local thermodynamic change be recovered from four laboratory transfers? Start with a flat-spacetime reference implementation. Record units, reference frame, initial mass including containment, signed momentum, source location, transfer mode, retained rest-energy increment Q and all energy or momentum leaving the subsystem. Separate the receiver from the complete apparatus. An external pulse adds four-momentum. An internal ideal battery transfers it between components.

Use c = 299792458 m/s, M = 0.250 kg, Q = 83680 J and β = 0, 0.8, 0.99 and 0.999999. These values are development examples. The Q value approximates warming water to the onset of boiling near atmospheric pressure. Do not equate constant-pressure heat with invariant mass gain without accounting for work, container, radiation and vapor loss.

## Reference and outputs

Write U = Mc², E = γU, pc = βE. Store ΔE and cΔp separately. For β = 0.999999 the reference values are

| Input | ΔE in lab joules | cΔp |
|---|---:|---|
| Equal opposite pulses on board | 59170710.24237 | βΔE |
| Equal opposite pulses in lab | 118.34136 | 0 |
| Head-on pulse | 59.17071 | −ΔE |
| Following pulse | 118341361.31425 | +ΔE |

Use the unrounded reference equations for tests. Verify 2(EΔE − pc·cΔp) + ΔE² − (cΔp)² = Q(2U+Q) with high precision. Avoid subtracting two rounded total energies. Compare against an independent boost of each pulse and against the rest limit. Store precision, absolute and relative residuals, numerical conditioning, source revision and each assumption. Check donor loss and receiver gain on the same pair of slices. Preserve failing cases with inputs.

## Next stages and failure criteria

- For a spatial solver compute the energy centroid X, its velocity V, the RMS energy radius R, the integrated negative trace L and G = ∫(x−X)·g d³x for momentum density g. Check the corrected interval ∫L dt + ΔG = Mc²Δt/γ for a closed apparatus. Opposite free light pulses give L = 0 and nonzero ΔG. Omitting the walls of a confined system must trigger an incomplete-boundary warning.
- For thermodynamics require a validated state relation and explicit pressure path before predicting temperature. At identical local conditions a change of observer alone must not trigger a phase change.
- For phase and relaxation use separate outputs. Multiply both rates of a reversible two-state model by two. Equilibrium should stay unchanged and relaxation time should halve. Reject any inference of a biological age from total heat or spatial spread alone.
- Before a scored run freeze tolerances based on precision, grid refinement and input uncertainty. Reject nonconvergence, frame disagreement or unexplained conservation residuals. Keep worldline time, detector arrival times and local reaction counts separate. Any biological interpretation requires its own calibrated observable and independent evidence.

A future implementation must enter the normal HARMONY review process. The comparison above supplies neither benchmark timings nor a validation of new physics.

### Related external research intake (2026-12-15)

[Middle Ground / Pressure research note](../research/experiments/R-PRESSURE/README.md): exploratory external evidence, constraints, negative results and proposed follow-up; no new native claim or completed gate.
