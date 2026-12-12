# Ideal thermodynamic state

HARMONY owns `harmony-thermo` 0.1.0, a CPU Rust library for the two [G06.01 fixtures](../models/chemistry/README.md). The [protocol](../../tests/chemistry/protocol.md) specifies the units, references, equations and tests. No empirical properties are supplied. This ideal convention omits excess chemical potentials, electrical potential, pressure corrections, heat capacity and temperature dependence.

`Ideal::new(298.15, 1000.)` fixes the temperature in kelvin and the standard concentration in mol/m³. The library verifies the LF SHA-256, units and edition of the compiled [SI table](../constants/si.json) before using its defining constants to compute R and RT. The [independent calculation](../../tests/chemistry/oracle.py) uses the decimal SI definitions. Floating-point error is separate from measurement uncertainty. The inputs have no assigned empirical uncertainty.

## Potentials

Supply standard chemical potential in J/mol and a concentration in [0, 1] mol/m³. The activity a = c/c° is dimensionless. For c > 0 the library evaluates μ° + RT (ln c − ln c°) with both concentrations expressed in the same units. At zero activity the result has the explicit negative-infinity variant. Missing inputs and infinities cannot supply a finite chemical potential. `log_k` gives −ΔᵣG°/(RT) and refuses a nonzero result lost to underflow or subnormal precision.

## Kinetic compatibility

`check_rates` takes strictly positive normal binary64 coefficients, the forward order and standard reaction Gibbs energy in J/mol. Reverse rates are in s⁻¹. Use s⁻¹ for the first-order forward rate and m³ mol⁻¹ s⁻¹ for association. The dimensionless ratio is kf/kr or kf c°/kr respectively. Success returns an **upper bound** on the absolute discrepancy between the log ratio and log K°, using the stored inputs and RT. The returned bound must lie below the decimal tolerance of 10⁻¹². Definite incompatibility and numerical ambiguity are different errors.

Each normal coefficient is m·2ᵉ with 1 ≤ m < 2. Combine the signed exponents exactly. For m in [1,2], m−1 is exactly representable and z = (m−1)/(m+1) is in [0,1/3]. Evaluate the first 18 terms of 2 atanh(z) through z³⁵ using Horner's method with outward rounding. The positive remainder is bounded by 2·(1/3)³⁷·(9/8)/37 < 2·10⁻¹⁸. The same calculation at m = 2 gives the interval for ln 2. Enclose the rounded Gibbs quotient by its two neighboring floats. The decision assumes ordinary binary64 operations with round to nearest and gradual underflow. Chemical-potential values use standard library logarithms and have a separate sampled accuracy check.

The [original public API failures](../../research/evidence/G06.01/initial-edges.json) illustrate why subtracting two rounded logarithms can cross a threshold. The [corrected controls](../../research/evidence/G06.01/edges.json) show two refusals and two certified compatible cases. Some compatible inputs remain inconclusive. See the [replay instructions](../../tests/chemistry/README.md).
