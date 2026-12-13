# A one-dimensional diffusion column

HARMONY owns `harmony-transport` 0.1.0, a native CPU implementation for seven synthetic profiles. The [frozen protocol](../../../research/benchmarks/diffusion/protocol.md) specifies all inputs and acceptance limits. The [results](../../../research/benchmarks/diffusion/README.md) include failures of coarse spatial grids and the work per run. [Explore the saved profiles](../../../research/benchmarks/diffusion/column.html) by opening the file locally.

```sh
cargo run --manifest-path knowledge/models/transport/Cargo.toml --release --offline --locked -- coupled 64 800
cargo run --manifest-path knowledge/models/transport/Cargo.toml --release --offline --locked -- boundary 16 100
```

Choose `static`, `exchange`, `diffusion`, `coupled`, `boundary`, `stiff` or `impulse`. Supply 4, 8, 16, 32 or 64 cells and 20, 100, 200, 400 or 800 steps/s in canonical decimal notation. The Rust API is `Plan::new(profile, cells, steps_per_s)?.run()?`. Invalid requests produce no partial trajectory. The CLI exits 2 on refusal. The separate `suite` command runs all admitted combinations and lists declined plans.

## State and transfer convention

The column has length 1 m and area 1 m². Its equal cells hold amounts of P and Q in mol. Each frame uses increasing cell order with species P then Q. `concentration_mol_m3` holds cell averages. Divide a value by N to get the corresponding amount in mol for this volume. `through_faces_mol` has N+1 pairs, one per face, integrated over time. Positive is to the right, so a cell gains its left entry and loses its right entry. The first face is the inlet, the last the outlet. Total reaction extent in a cell is positive for P → Q. For cell i,

```text
P(t) = P(0) + face_P[i] − face_P[i+1] − extent[i]
Q(t) = Q(0) + face_Q[i] − face_Q[i+1] + extent[i]
```

The solver evaluates each face once per stage for both solutes. It uses two Euler stages followed by a half-average of the initial and twice-advanced amounts. Face totals use the same weights. The exact integer comparison 2N² ≤ 100f enforces the explicit step bound for D = 0.01 m²/s and step frequency f. A violated bound stops planning. It checks every stage for concentrations in [0,1] mol/m³ and checks local and column balances after each full step. It does not repair negative stocks. Frames include the initial state, first step and five more observations through 2 s.

For reacting cases the [existing exact pair](../../../src/exchange.rs) runs on each cell after diffusion with coefficients from the checked [isomer](../chemistry/README.md). The artificial fast case accelerates both by 10,000. The operations commute for these equal-diffusivity, sealed, linear systems. The open case has no reaction. The two solutes are neutral with equal assumed molar mass of 10 g/mol. An equal mass total alone could conceal a wrong local composition. A separate [independent comparison](../../../tests/reaction_diffusion/README.md) checks both fields directly.

The profiles have assigned values and no measured physical uncertainties. No heat balance, material calibration, concentration-dependent coefficients, unequal diffusivities, arbitrary time-dependent inputs, 2D fields or electrostatics are supported. The time-step restriction alone cannot certify accuracy, especially for the sharp pulse.
