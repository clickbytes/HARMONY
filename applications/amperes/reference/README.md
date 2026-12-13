# Uniform-particle discharge reference

[Explore the comparison](../../../research/evidence/G07.01/cell.html) in a browser from a local checkout. The important limitation is visible even at the 2.16 W service point. Replacing uniform particles with radial diffusion changes integrated energy by about 0.6% and changes one sampled voltage by about 45 mV. A close energy integral can hide an inaccurate discharge curve.

## Run

From the repository root with Rust 2024 and cached locked dependencies, run the following commands. The first executes the model. The second runs the crate tests.

```text
cargo run --offline --locked --release --manifest-path applications/amperes/reference/Cargo.toml -- service 3
cargo test --offline --locked --manifest-path applications/amperes/reference/Cargo.toml
```

Choose exactly one case and one step from 3, 15 or 60 seconds. The public Rust function is `harmony_cell::run(case, step_s)`. The CLI returns one JSON record on success and refuses unsupported inputs with exit 2. Initial state, every intervening 300 s reading and the first cut are included. Each `s` is elapsed cell-frame time. The `v`, `a`, `k`, `ah`, `wh` fields are terminal V, discharge A, mean K, delivered Ah and delivered Wh. The remaining fields expose both solid and liquid lithium stocks, equilibrium voltage, individual positive loss magnitudes, thermal powers and cumulative SI ledgers.

| Case | Terminal demand | Additional limit |
|---|---|---|
| rest | 0 A | 600 s |
| slow, fast | 0.5 A, 5 A respectively | — |
| service, power | 2.16 W, 10 W respectively | — |
| reserve | 2.16 W | 2.5 Ah |

Loaded runs stop at the first 3 V or capacity crossing. Nominal capacity is 5 Ah. The service threshold is a study assumption inside the source voltage bounds. The 40000 s horizon is a refusal boundary for an unfinished load. This is a fixed menu of mathematical scenarios. It gives no operating or safety advice.

## What produces the result

HARMONY owns `knowledge:HARMONY/cell-uniform/0.1.0`. The [parameter file](parameters.json) and [upstream attribution](NOTICE.md) identify fitted Chen2020 functions, their numerical coefficients, geometry, material inputs and thermal defaults as implemented in PyBaMM 25.10.2. The [experiment](../../../research/experiments/R-CELL/README.md) lists external references, tests, independent integration and exact applicability. The same parameterization is shared between implementations. Published characterization data contributed to these functions. No independent matched measurement enters the evaluation.

- The SI library supplies defined constants. Use F = e N_A and R = k_B N_A. Discharged charge q in C grows at terminal current I. For each electrode take active volume B = area × coating thickness × active fraction. The negative graphite and positive NMC inventories are initial concentration times B minus and plus q/F, respectively. Fixed liquid stock equals 1000 mol/m³ times total pore volume. The closed mobile Li count checks species mass conservation because the species molar mass cancels. Inactive matter is unchanged by assumption. No assembled-cell mass follows from this balance.
- For each electrode let c be its uniform active concentration and x = c/c_max. The open-circuit fit in volts is offset + slope × x + a exp(bx) + Σ u tanh(m(x−d)) + 10⁻⁶ (1/x + 1/(x−1)). The arrays `exp_v` and `steps` store (a,b) and (u,m,d). The last term follows the upstream endpoint regularization. Reject x outside the open interval (10⁻⁶, 1−10⁻⁶). No clipping or endpoint extrapolation.
- Exchange density j₀ in A/m² is prefactor × sqrt(c_liq c (c_max−c)) × exp[(E_a/R)(1/298.15−1/T)]. The prefactor includes the concentration units (mol/m³)⁻³ᐟ² times A/m². Surface area is 3B/radius. The drop is 2RT/F × asinh[I/(2 j₀ area_surface)]. Subtract both drops from positive minus negative equilibrium potential U to get V. For power demand, solve VI = P with 55 bisections on [0,5] A after checking the bracket and a positive derivative bound. Each drop has I times its current derivative bounded by 2RT/F.
- The effective heat capacity is cell volume times the thickness-weighted mean of layer density × specific heat. Heat generation is I(U−V) and rejection is h A_cool (T−T_bath). The existing temperature decoder converts stored heat relative to 298.15 K into T. No entropy heat, side reactions, contact resistance, electrolyte gradients or aging. Nominal Chen2020 thermal parameters are model inputs. Their uncertainty for a particular apparatus is unknown.
- Classical RK4 advances q, delivered work ∫IV dt, reversible electrical work ∫IU dt, integrated kinetic loss, removed heat and stored heat together. Event probes reintegrate from the last accepted state for 50 bisections. Cumulative Wh is delivered joules divided by 3600. All state values are binary64. Cutoff bracketing is evaluated for the registered duties only. No claim is made for undetected recrossings under a different forcing.

## Scope of use

Use this implementation for reproducing the **uniform-profile equations** and testing bookkeeping. The diffusion comparison fails the joint transfer criterion on all loaded cases. Source parameter uncertainties, heat transfer in another enclosure, loaded voltage at unobserved times, aging and empirical performance remain unknown. No AMPERES benchmark score, device endorsement, material ranking, life or design feasibility follows.
