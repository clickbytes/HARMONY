# Planar gravity reference 0.1.0

HARMONY local CPU model for [eight synthetic configurations](../../../research/benchmarks/gravity/protocol.md). [Renderer and benchmark](../../../research/benchmarks/gravity/README.md) · [Independent replay](../../../tests/orbits/README.md)

Call `harmony_gravity::simulate(case, steps)` or use the executable with exactly `--grid` for all 40 rows. Cases 0–2 are equal-mass binaries with eccentricity 0, 0.5 or 0.75. Cases 3–5 keep these eccentricities with mass ratio 7 to 1. Cases 6 and 7 are equilateral triples at 1 to 1 to 1 and 3 to 2 to 1. Accepted steps per period are 512, 2048, 8192, 32768 and 131072. Resolution is an input to the test. A completed calculation can fail the required accuracy.

## Model, units and exclusions

Each normalized mass fraction wᵢ contributes acceleration wᵢ (xᵢ − xⱼ) / |xᵢ − xⱼ|³ to j. Sum over pairs, apply both contributions from the same separation, kick velocities for half a step, drift once, then kick with the new force. The next step reuses this acceleration. Pair work counts unordered force evaluations. Encounter checks and output work cost time separately.

| Output | Convert to SI |
|---|---|
| x, center | × 10⁸ m |
| v, momentum per total mass | × 2,000 m/s |
| acceleration | × 0.04 m/s² |
| potential and energy per total mass | × 4×10⁶ J/kg |
| signed planar angular momentum per total mass | × 2×10¹¹ m²/s |
| frame time | step × 2π × 50,000 / steps in s |
| period_s | already in s |

The inertial origin is the barycenter. Energy is ½Σwᵢ|vᵢ|² − Σᵢ<ⱼ wᵢwⱼ/rᵢⱼ. Potential is negative with zero at infinity. Angular momentum is Σwᵢ(xᵢvᵧᵢ − yᵢvₓᵢ). Their peak changes are relative to the initial values. Momentum and center use the maximum absolute component across both axes and every full step.

The assigned gravitational parameter fixes the time scale. There is no inferred total mass or measured observational uncertainty. The field and speed guards are domain limits for these test systems. The distance veto at 10⁷ m already implies the weak-field guard at the chosen scale. The segment check rejects a close approach inside a discrete drift. It cannot certify a continuous unobserved trajectory. No force regularization or continuation past rejection. The CLI emits no grid on internal refusal. It returns 2 on invalid arguments and 3 on a simulation refusal. No general initial-state parser, 3D dynamics, stability guarantee, strong-field physics or cosmology.
