# Numerical controls for material history and clock comparisons

**Research proposal · 16 December 2026.** This note records a question and proposed checks. It does not change the active hypothesis, register an experiment, advance a milestone or certify a result. H1–H8 and R01–R15 below are local discussion labels. Existing project IDs retain their meanings.

Extend [R-TIME](../research/experiments/R-TIME/README.md) and the [calorimeter proposal](moving-calorimeter.md). No task or solver is registered here.

## Model and inputs

Use dimensionless x₀ = 0, dx/du = k − x and unit intervals. Exact update x ← k + (x − k) exp(−1). Inputs [1,3] and [3,1] yield 2.1289058344205025 and 1.3297530326330467. A further common interval h multiplies the difference by exp(−h).

## Proposed checks

1. R-TIME-HISTORY. Compare ordered input, summed input and exponentially weighted input. Include [2,2] and repeated identical paths.
2. R-TIME-MATERIAL. Double both rates in a reversible two-state system. Equilibrium stays fixed and relaxation time halves.
3. R-TIME-TRAJECTORY. Compare ten reference years with six at 0.8c, then normalize local durations. Change coordinates without changing events.
4. R-TIME-INVERSE. Request an interval when initial population is unknown.
5. R-TIME-COUPLING. Inject common and unequal factors with blind labels. Vary probe pairs and noise.

## Decision and handoff

Freeze protocol, model, controls and tolerances before scoring. For the analytic recurrence propose absolute error ≤1e−12 in binary64. For numerical integration require refinement and an independent analytic check. Report missed injections and false positives. A 100000 × 16 × 1024 binary64 array costs 13,107,200,000 bytes before overhead. Start with small CPU cases and stream larger runs. Do not mark the graph complete.

Record the source revision, units, initial conditions, uncertainty, control outcomes and unresolved alternatives with any future run. Keep synthetic examples separate from measurements.

[Full derivation, H1–H8 and R01–R15](https://github.com/clickbytes/SPECIAL-THEORY-OF-OBJECTIVITY/blob/b6afc6585b7673bc3b98d76ac459cf52f4e7e346/docs/material-evolution.md) · [Integration review](https://github.com/clickbytes/SPECIAL-THEORY-OF-OBJECTIVITY/pull/15).
