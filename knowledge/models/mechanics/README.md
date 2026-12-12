# Ideal spring · harmonic_spring/1

HARMONY local model, crate harmony-mechanics 0.1.0. [Displaced](displaced.json) and [moving](moving.json) are synthetic laboratory inputs. See the [schema](spring.schema.json), [execution guide](../../../tests/families/README.md) and [checks](../../../research/protocols/families.md).

## Quantities and assumptions

Take signed displacement x in metres from a fixed equilibrium and velocity v in m/s along the same axis. Time is laboratory seconds. Mass m is constant, k is a constant positive stiffness, and acceleration is −kx/m. There is no forcing, damping, gravity offset, measurement noise or environment exchange. Physical energy is (mv² + kx²)/2 J. Frequency ω = √(k/m) rad/s. These are [standard ideal oscillator relations](https://www.feynmanlectures.caltech.edu/I_21.html). No parameters are fitted.

The [SEED-G source pin](../../../research/protocols/families.md#reuse-and-scope) supplies a vocabulary and a check of the equation. This is a static correspondence. The native binary contains no graph interpreter.

| Pinned graph entry | Local meaning | Conversion |
| --- | --- | --- |
| quantity.displacement | state x | displacement_mm / 1000 → m |
| quantity.mass | parameter m | mass_g / 1000 → kg |
| quantity.stiffness | parameter k | stiffness_n_per_m → kg s⁻² |
| law.mechanical | m x″ + kx = 0 | implement acceleration directly |
| condition.ideal_spring | linear restoring force | assumed for every simulated state |

Initial velocity in mm/s divided by 1000, equilibrium, frame, epoch, elapsed seconds, step size, floating point, integration and diagnostics are additional inputs or choices here. No fundamental generator is invoked. The LC analogy has no role in the companion resistive circuit.

## Implementation boundary

Integer inputs are 1000–5000 g, 1–16 N/m, ±1000 mm, ±1000 mm/s, duration 1–32 s and 8, 16, 32, 64, 128 or 256 steps/s. A fixed step h satisfies hω ≤ 0.5. [Velocity Verlet](https://manual.gromacs.org/current/reference-manual/algorithms/molecular-dynamics.html#the-velocity-verlet-integrator) reuses the last acceleration, so N steps need N + 1 acceleration evaluations. The native step check recomputes displacement and velocity relations, with residual ceilings 5e−13 m and 5e−13 m/s. These checks are internal consistency tests. Each row gives the integer tick, x, v, energy and cumulative phase advance, using local oriented angles in (x, −v/ω). At rest phase and relative energy drift are undefined and represented by null.

Numerical uncertainty is measured against analytical trajectories at the sampled times. The [archive](../../../research/evidence/G03.04/audit.json) contains the worst errors for the two inputs and six resolutions. Both meet the frozen accuracy requirements at 256 steps/s. An [alternative 4 rad/s case](../../../research/evidence/G03.04/limits.json) misses both phase and energy targets. No accuracy guarantee over the entire input box or between sample times follows. Empirical uncertainty, material response and loss mechanisms are unmeasured.
