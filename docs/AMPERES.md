# AMPERES integration plan

[Home](../README.md) · [Model](MODEL.md) · [Experiment workflow](EXPERIMENTS.md)

## First handoff

The example produces synthetic amounts in CSV. A future Atlas importer should check the exact header, increasing seconds, finite nonnegative quantities and the expected conserved sum within a declared rounding tolerance. The example rounds to nine decimal places. Preserve the original output and attach the run identifier. Import support is pending.

| AMPERES asset | Appropriate use | Missing for a physical forecast |
|---|---|---|
| 494 quinone records and static geometries | Explore molecular descriptors and calculated potentials | Verified chemical identity, environment, concentration and rate laws |
| Rest voltage traces | Test relaxation after disconnecting a load | Independent discharge data at the target service |
| DHFL and 27S4CFL evidence | Define alternative reaction paths and controls | Both half-cell inventories, mediator charge, reset work and matched traces |
| Synthetic hybrid experiments | Regression cases for dispatch and coupled uncertainty | Joint measurements of retention, available power and overhead |

The current Rust function only models A ⇌ B. It does not import these assets. Its populations have no assigned electrochemical identity.

## First physical comparison

AMPERES defines a proposed service of 2.16 W at nominal ambient 25 °C in an external cylinder 18.6 mm in diameter and 65.2 mm high. Five hours would require 10.8 Wh at the output. This is a target derived from nominal ratings. Measured reference performance remains open under R03.

For a future electrical model, record the terminal boundary and sign convention. With discharge current positive, integrate V(t) I(t) over seconds and divide by 3600 for Wh. Count conversion losses, auxiliary draw, external supplies and reset once at their actual boundaries. Stop at the first unmet service or cutoff. Report energy and sustained power separately.

For mediation, compare no mediator, mediator alone, continuous mediation and timed mediation at a matched charging budget. Track charge carried by the mediator, the counter-reaction and restoration of all reservoirs. A voltage increase alone cannot establish a net work advantage.

## Visual interpretation

Animate population fractions from recorded amounts. Label illustrative particle motion as schematic. Use a separate measured series for observations. Do not infer spatial diffusion from the two-population model. Preserve measured, calculated, predicted, hypothetical and unknown as distinct provenance labels.

## A question AMPERES could send back

The archived synthetic [I-0013 comparison](https://github.com/clickbytes/AMPERES/blob/3c70de41f113b75216e6a784890a46d7c20329a7/experiments/R03/I-0013/RESULT.md) is an example of a successful computation exposing a limit on inference. Two models matched all 101 evaluated states under 0.60 A. At 2.16 W they disagreed by about 214.65 s, equivalent to about 463.65 J. The time and work differences are two views of the same discrepancy.

For the simplified law V = U − IR, changing R by δ and U by I₀δ preserves V at I₀. More measurements at the same current and state need not break this ambiguity.

| Step | Illustrative local handoff |
|---|---|
| AMPERES | Preserve both model definitions, their common-current trace and the two cutoff forecasts. Mark their provenance as synthetic. |
| HARMONY | Check that the input current, state coordinate, clock and terminal boundary match. Retain the rival solutions. |
| PRISM | Ask how precise a second same-state observation must be to distinguish the two models. |
| TRUTH or ASAP | Ask whether timing, common calibration or aggregation would invalidate that separation. |
| Independent check | At the archived state z = 0.5 and 1.20 A, predicted voltages differ by 0.06 V. Equal symmetric uncertainty bands with half-width below 0.03 V are disjoint. At exactly 0.03 V they touch. At 0.04 V they overlap. |
| AMPERES review | Record a conditional test design for these two models. Keep the matched physical reference and unmodelled polarization questions open. |

This is a retrospective reading of an existing AMPERES result. It is not a new experiment, a HARMONY execution or an actual referral. Before proposing a live question, search existing decisions for the analytical answer and isolate the remaining empirical uncertainty.

## Acceptance

HARMONY software tests do not advance AMPERES research stages. Keep calibration specimens separate from evaluation specimens. AMPERES owns the R03 reference decision and the R04 search gate. The original benchmark, evidence records and protocols remain authoritative.
