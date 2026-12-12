# Two reversible reactions

HARMONY owns `harmony-chemistry` 0.1.0, a CPU Rust library and JSON command line program. The [source definitions](src/lib.rs) specify two manufactured mixtures in a closed, well-mixed 1 m³ cell at 298.15 K. The solvent is implicit. Each initial composition is specified by the fraction of a one-mole X inventory already present as product. The examples share a [thermodynamic convention](../../thermo/README.md) and the [frozen protocol](../../../tests/chemistry/protocol.md). No measurements or predictions about real species are implied.

```sh
cargo run --manifest-path knowledge/models/chemistry/Cargo.toml --offline --locked --release -- association 500000 5000
cargo run --manifest-path knowledge/models/chemistry/Cargo.toml --offline --locked --release -- isomer 0 1000
```

Supply `association` or `isomer`, initial product in whole parts per million (0…1000000) and elapsed milliseconds (0…60000). Each call starts at the given preparation. `suite` emits the 206 preassigned trajectories. Invalid requests exit 2 with no simulation output. The [offline replay](../../../research/evidence/G06.01/equilibrium.html) displays six of these trajectories.

| Profile | Isomerization | Association |
|---|---|---|
| Species order | P, Q | X⁺, Y⁻, XY |
| Signed stoichiometry | −1, +1 | −1, −1, +1 |
| Conserved units in mol | P + Q = 1 | X⁺ + XY = Y⁻ + XY = 1 |
| Synthetic solute mass | 10 g | 30 g |
| Forward and reverse rates in mol m⁻³ s⁻¹ | 0.15[P], 0.05[Q] | 0.25[X⁺][Y⁻], 0.125[XY] |
| Equilibrium product | 0.75 mol | 0.5 mol |
| Standard equilibrium constant | 3 | 2000 |
| Standard reaction enthalpy | +RT | −2RT |

`Definition::compile` checks shape, integer composition, mass and charge, standard state, rate compatibility and identity with the assigned law. A scaled stoichiometric vector can conserve everything while describing the wrong law. Only compiled models provide `rates` and `sample`. The library checks concentrations in mol/m³, equal free concentrations for association and the rounded binary64 sum against the fixed unit total to eight machine epsilons. This is a floating-point guard. For example, 1 + 8.5 epsilons can round to the accepted 1 + 8 epsilons. The independent inventory limit is 10⁻¹² mol. It refuses loss of a nonzero reaction rate to subnormal precision.

## What evolves

The first-order profile reuses the [exchange solution](../../../src/exchange.rs). For association, in the chosen numerical units, x = [X⁺] = [Y⁻], [XY] = 1 − x and x′ = 0.125(1−x) − 0.25x². With d = x − 0.5, d′ = −0.375d − 0.25d². The implementation uses the integrated change with expm1 for short times. The independent solution uses the ratio of distances to both roots. [Tests](../../../tests/chemistry/README.md) also integrate each species with a separate solver.

Signed extent is the change in product moles. The reported heat into the solution equals extent times standard enthalpy, with the opposite heat into the bath under the fixed-pressure assumptions. Standard product Gibbs energy is constructed from the chosen K°, with zero standard chemical potentials for reactants. Actual reaction Gibbs energy is the signed sum of chemical potentials in J/mol. At a pure endpoint, it has an explicit infinite limit even though the rates remain finite. The equilibrium controls have two nonzero opposing rates. A small numerical residual can remain.

The invented molar masses, rate coefficients and enthalpies define these fixtures. No distribution or empirical uncertainty is available for them. The work checks consistency and numerical accuracy within these constraints. A different inventory, spatial gradient, electric field, nonideal activity or new material requires a separate model and evidence.
