# MIDDLE GROUND P01–P12 — historical external evidence

2026-12-15, static exploratory synthetic tests. [Original archive](MIDDLE_GROUND_P.zip). PRESSURE_R10.zip SHA-256 0134941a510d6dbee998ddd28ac36511f6c859979b4c8d7130f85ae9d74d4ab3; MIDDLE_GROUND_P.zip SHA-256 d366aab08f3ea59b7506e2dc84619d513a57707538687c62b16f769ab4f2156b.

Extract in a scratch directory; run `cd MG_P && python -m pip install -r requirements.txt && python verify.py`. Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 in original run. Rewrites data; preserve original. Source PDF, README, seeds in code, summary.json and CSV values included. P01 topological max-min; P02–03 cap/catenoid; P04–07 TOV constant density, variable profile inversions and twins; P08–12 radial charge stress and centre geometry, one/two planes, quadratic fit and multi-centre resolution. Data include levels, mesh, noise, caps, catenoids, constant, profiles, mismatch, multistart, twins, centre, replicas, plane, two_planes, quadratic, resolution, resolution_summary. No time input; radial steps and indices do not denote time. See [R-PRESSURE](../R-PRESSURE/README.md) for all comparative results, positive and negative.

# OBJECTIVITY / MIDDLE GROUND — research intake (2026-12-15)

**Status:** external exploratory synthetic calculations; neither a new physical theory nor a preregistered or independently replicated native experiment. Novelty unknown. No release, claim status, graph acceptance, or dependency pin changes. Source packages are preserved byte-for-byte in [HARMONY](https://github.com/clickbytes/HARMONY/tree/main/research/experiments); coordination in [clickbytes](https://github.com/clickbytes/clickbytes/blob/main/physics/MIDDLE_GROUND_HANDOFF.md).

## Author's research intent

The original intuition distinguished matter, radiation produced by matter (e.g. accelerated charges), and emergent phenomena. Radiation can propagate independently and transfer energy and momentum back to matter: the hierarchy may work in both directions. Radiation is part of established physics; the proposed distinction is a classification of entities, interactions and inherited properties, not a dismissal of electromagnetism. Pressure bridges domains via momentum transport and stress, but its physical meaning, units and frame must be specified. The author's latest instruction takes precedence: temporarily omit time from the *input static representation*, replacing it by a working scalar P on space, (x,y,z,P), later potentially Ψ. P is a simplification, not a postulated final parameter. Investigate OBJECTIVITY ↔ MIDDLE GROUND ↔ RELATIVITY: what survives clearly identified changes of description, what depends on observer and scale, what information is missing. A field P: R³→R has a three-dimensional graph (where regular); four coordinates in the space of possible local states are not four spacetime dimensions. Replacing t by P(x,y,z) is not an invertible spacetime transformation. No preferred reference frame, universal vacuum pressure, or abolition of time is assumed. The local scalar, the richer underlying state, and observation/decoding context must be separate layers.

## Positive conditional results (handoff IDs, not native claim IDs)

| ID | Observation and scope |
|---|---|
| R-01 | In 4,921 principal-pressure triples, A alone gave 2,670 groups; the third principal-value moment C₃ resolves collisions within that class given ε,w and fixed observer. No eigenvector orientation. |
| R-02 | For known directions μ∈{-1,-1/3,1/3,1}, m₀…m₃ invert weights; 1,000 trials max error 4.45e-16 ε₀, free transport only. |
| R-03 | 16,576 comparisons, zero errors above 0.01 ε₀ with adaptive 2–12 coefficients, up to 36 for two scales; choosing one scale yields 5,923 threshold failures. Separate three-component 2,048 trials: zero failures, max 0.002988 ε₀. Known sinusoidal wave numbers, free transport; cost unmeasured. |
| R-04 | Two radiation states' Pzz difference: point 0.20833 ε₀, L/2 average 0.13263 ε₀, L average zero; specific periodic example. |
| R-05 | 3 J radiation in 1 m³ gives P=1 Pa. Integrated field/wall stresses balance for ideal static closed cavity. Net external 3 J without net momentum increases rest mass 3.338e-17 kg; internal battery transfer does not change complete closed system mass. |
| R-06 | Three hypothetical shell constitutive laws, +1% radius: ΔP balance residual −0.02912, 0, +0.00951 Pa; slow adiabatic radial perturbation only. |
| P-01 | Three-centre max-Gaussian field: merge thresholds AB≈0.606531, BC/AC≈0.324652, 36 masks from four monotone transforms × nine thresholds identical after conversion. Fixed graph and endpoint bottleneck shifts at most δ for sup-norm perturbation δ. |
| P-02 | 999 pressure jumps, 1,998 spherical cap solutions. ΔP=115.2 Pa gives h=0.5 or 2 mm, fixed rim a=1 mm, γ=0.072 N/m, negligible gravity; energy criterion under controlled ΔP selects local branch within tested variations. |
| P-03 | Inverting P(R/2)/P(0) for 791 constant-density Schwarzschild interior spheres recovers compactness u=2GM/(Rc²), max error <2.3e-11; assumed spherical model and surface radius. Not derivation of gravity. |
| P-04 | Centre from gradient line directions, independent of calibration under differentiable strictly monotone re-reading with nonzero derivative. Concentric level sets, nonzero gradients, suitable sampling; not Lorentz invariance. |
| P-05 | Tilt 30°: full quadratic fit on two planes reduces median centre error from 62.556% R (vertical axis assumed) to 0.634% R; fresh 100 random orientations 0.895% R. Synthetic relative readout noise ±0.01%, three-axis gradient samples, R length unit. |
| P-06 | Independent third-plane angular residual >1° detects model mismatch in 77/100 cases at 1.5R centre separation and 100/100 at 1.75R. Threshold exploratory then fresh sample; not proof of source count. |

## Negative results and missing information

| ID | Counterexample and consequence |
|---|---|
| N-01 | Identical initial radiation T^{μν}, after L/(4c) Pzz/ε₀=11/48 vs 21/48. Any common predictor from that input alone has worst absolute error ≥5ε₀/48. Higher angular moments needed. |
| N-02 | 118,755 radiation configurations; 61 sorted principal stress sets admit different invariant masses, 172 distinct mass values in the grid. Stress eigenvalues do not determine total four-momentum. M²c⁴=E²−c²|Σp⃗|². |
| N-03 | Two constant-density star models share local P/ε=0.1 but static clock ratios to respective infinity times are 0.727273 and 0.545455; geometry/reference missing. |
| N-04 | Exterior Schwarzschild vacuum P=0 yet varying curvature. Local P alone cannot uniquely determine geometry or universally source gravity. |
| N-05 | Equal coarse tensor for counterpropagating photon beams at 0.1 vs 1 MeV; different kinematic e⁻e⁺ pair-production eligibility. Spectrum and angle matter; no rates or cross sections calculated. |
| N-06 | Fixed ambient pressure and identical circular boundaries d=R: two catenoids with neck radii 0.84834R and 0.23509R. Extra observation or stability criterion needed. |
| N-07 | Variable-density TOV twins at u=0.36 and 0.237985 match normalized P/Pc at 0.5R and 0.8R below 3e-13 in second method, max grid difference ≈3.87e-5 over 1,001 radii. Not exact identity. Absolute central pressure with known R better distinguishes them. |
| N-08 | Single plane normals of ellipsoid can all point to false common centre. Good local fit does not ensure geometry. |
| N-09 | Two centres at R separation pass all 100 one-centre tests under chosen threshold. Non-rejection is not proof of uniqueness. |
| N-10 | Opposite spherical shell charge signs have identical radial stress magnitude and opposite E. Scalar loses sign and interaction data. |

For metric signature (-,+,+,+), T=-ε+3P is the Lorentz scalar trace if P is observer-frame mean spatial stress. ε and P individually depend on frame in general; χ=-T/ε=1−3w is redundant with w=P/ε. Perfect-fluid rest pressure is defined in its rest frame; an isolated light ray has none. Traceless radiation does not imply zero energy, zero composite system invariant mass, or no time. C₃ is a principal-value moment, not angular m₃.

## Next research, not yet executed

| Test | Decision target | Priority /10 |
|---|---|---:|
| MG-A01 | topology under grid, orientations, range, noise; estimate merge-threshold errors | 10 |
| MG-A02 | blind inversion across shape and multi-centre families; reject misspecified models or quantify uncertainty | 10 |
| MG-A03 | reduction bound: identical M(S), bounded real Y gives minimax absolute error half admissible Y range; extend to noise and vector metrics | 10 |
| MG-A04 | compare P, stress magnitude, ε, trace, tensor invariants, response and potentials as Ψ under matched tasks and explicit units | 9 |
| MG-A05 | admissible configuration relations via conservation, symmetries, boundaries, variational principles; adjacency ≠ chronology | 9 |
| MG-A06 | test order, causal relations and proper-time ratios without hiding a clock; compare established relativity | 8 |
| MG-A07 | speculative autonomous Ψ requires dynamics, coupling, conservation, Lorentz consistency or explicit falsifiable violation, distinct prediction | 5 |

Priorities (not confidence or novelty): minimal information 10; static hierarchy 10; adaptive multiscale representation 10; scoped objectivity 9.5; inheritance/loss 9.5; static response/stability 9; conditional geometry/gravity inversion 9; P as working state coordinate 9; emergence of time 7; autonomous physical Ψ 5; P as fundamental spacetime dimension 4; P alone as universal gravitational or matter-creation source 1 (counterexamples). Preserve all nulls and original protocols. No hindsight preregistration. The earlier series were replayed locally in unpacked archives; native repo validators, independent replication, empirical checks and prior-art review remain pending. The archive scripts and their original-language reports contain full equations, input seeds, raw data, source citations, all trial-level outcomes and limitations.


MCL evidence — none — imported external historical evidence; no MCL trial or native task executed. Native preflight, independent reviewer and replay gates pending; do not accept task or modify graph.
