# G10.06 · Retain the direct reference

**No new generator qualifies for adoption.** The atomic exercise gives two perfect scores under the original joint criterion. One route receives the reference parameters directly. The other receives the Rydberg scale that already encodes the energy. Neither demonstrates a reduction in independent information. The experimental routes remain explicit opt-ins. Chemistry continues with its existing thermodynamic inputs.

[Reproduce or preview a withdrawal](../ecosystem/EI-FUNDAMENTAL/README.md) · [Decision table](../ecosystem/EI-FUNDAMENTAL/decisions.json) · [Numerical results](../evidence/G10.06/sensitivity-rechecked.json)

## When a pass stops being informative

Each row counts successes among the same 65 synthetic evaluations, including the repeated challenge. Joint success requires all four energy levels and the radius to meet the tolerance. The first joint column is the frozen gate. Later columns are sensitivity tests only.

| Atomic route | Energy at 10⁻⁸ | Joint at 10⁻⁸ | 10⁻⁶ | 10⁻⁴ | 10⁻³ | 10⁻² | Decision |
|---|---:|---:|---:|---:|---:|---:|---|
| Direct | 65 | 65 | 65 | 65 | 65 | 65 | Preserve reference |
| Spectral | 65 | 65 | 65 | 65 | 65 | 65 | Change of variables |
| Moment | 17 | 17 | 17 | 17 | 38 | 65 | Quarantine historical fit |
| Pair | 33 | 33 | 33 | 33 | 46 | 65 | Quarantine historical fit |
| Lookup | 33 | 33 | 33 | 33 | 46 | 65 | Retain copy control |
| Compensated | 65 | 33 | 33 | 33 | 65 | 65 | Quarantine encoded energy |

[Changing the mass](../evidence/G10.03/measure.html) compensates for an error in α when only mα² is observed. The radius breaks that degeneracy. At 1% relative tolerance even a stored copy passes everything. This shows why the research question needs a fixed resolution, independent targets and complete selection histories. A short arithmetic expression cannot establish its own independence.

## What changes with probe calibration?

[The clock study](../evidence/G10.05/clocks.html) fixed probe gaps exactly. Here the defect stays fixed and the common-rate comparator gets independent fractional calibration allowances ±δ on probes 0 and 2. At each time only X is read. There are 91 times from 0 to 0.90. Every angle remains below π, so a probability interval gives an interval of possible phase rates. A larger calibration range broadens each interval. The paired test asks whether the two ranges admit a shared rate between 0.90 and 1.

| Calibration allowance | 1/64, ε=0.001 | 1/16, ε=0.001 | 1/16, ε=0.005 |
|---|---:|---:|---:|
| Exact | 15 | 54 | 2 |
| 0.1% | 5 | 53 | 0 |
| 0.5% | 0 | 49 | 0 |
| 1% | 0 | 41 | 0 |
| 2% | 0 | 0 | 0 |
| 2.5% | 0 | 0 | 0 |
| 3% | 0 | 0 | 0 |

Counts above are separated times per 91. Even with perfect probability readings, distinct calibrated gaps can erase the signal. Write u = 1 − 1.4λ and v = 1 − 0.7λ. A positive-time exact fit requires r ≥ v/(1+δ) and r ≤ u/(1−δ). The endpoints first coincide at δ = (v−u)/(v+u), with r = (u+v)/2 inside the admitted range. At 1/64 this gives 7/1259, first integer allowance 5,560 ppm. At 1/16 it gives 7/299, first integer allowance 23,412 ppm. A shared calibration multiplier preserves the rate ratio, so it cannot hide this nonzero mismatch exactly. These are deterministic bounds on assigned models. There is no measured covariance, clock calibration or inference about the origin of time.

## Two corrections, one small residual

In the [mass study](../evidence/G10.04/mass.html) the matching term and updated coefficient shift each exceed 1 MeV in all 16 cases. Their sum exceeds 0.1 MeV in all 16 and exceeds 0.2 MeV in none. At 3 MeV even the individual shifts are unresolved. Retain the matched calculation for the frozen numerical comparison only. No high-scale prediction, decision about an upstream hypothesis or uncertainty on a physical mass follows.

## What would reopen the decision?

The [withdrawal tests](../evidence/G10.06/controls-rechecked.json) separate decision evidence from physical dependence. The historical Rust registry queues a hydrogen replay if the CODATA file or the reference decoder is withdrawn. The new local review table covers the later experiments. A SEED selection retraction directly affects the three fitted routes. A D5-013 archive retraction affects the clock comparison. Both leave the direct CLI available. No tested connection carries these speculative choices into the chemical laws. The existing chemistry audit still passes.

To reconsider a candidate, obtain independent input provenance, measurement access, uncertainties including shared calibration and a predeclared discriminating test. PRISM could examine calibration correlations, SEED-G could export a complete derivation, and AVED could independently test propagation through a specified downstream calculation. No external work requested. Retain the current records for replay and require a new review before changing any pin or admission.

### Shared inputs and the isolation test

The first table missed five dependencies of the isolation test. The SI table supplies the gas constant through [thermodynamics](../../knowledge/thermo/src/lib.rs). Both SI and CODATA enter the legacy registry check. The reference decoder and both generator source files support the executable checks. Their withdrawal, alteration or absence now reopens isolation as well as the six atomic decisions. No speculative route enters the chemistry model. A [reverse patch](../evidence/G10.06/initial.diff) recovers the first table and checks in a disposable copy. The first JSON records remain beside the rechecked versions. Only the manifest digest changed in the results.
