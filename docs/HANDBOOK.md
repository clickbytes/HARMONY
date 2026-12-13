# The HARMONY research handbook

**How much information do we need to predict a physical phenomenon?** Follow one prediction from an equation to a number, then find a second observation that can change the conclusion.

[Interactive edition](https://clickbytes.github.io/HARMONY/) · [PDF and offline downloads](https://clickbytes.github.io/HARMONY/archive.html) · [Publication record](../research/iterations/2026-12-13-handbook-build.md#handbook-publication)

[Home](../README.md) · [Eight volumes](#eight-volumes) · [Worked chapter](#can-four-correct-energies-hide-a-wrong-mass) · [Build plan](HANDBOOK_BUILD.md) · [Current status](../STATUS.md)

![SEED asks which inputs can be reduced. SEED-G maps dependencies. HARMONY tests a decoder against observations and traces discrepancies back to the inputs.](figures/decoder-map.svg)

**SEED** investigates whether fewer independent inputs suffice. **SEED-G** records how a result depends on laws and assumptions. **HARMONY** selects a version, supplies the missing inputs, executes the calculation and tests what the observations can distinguish. The [source guide](RESEARCH_SOURCES.md) identifies the files each project contributed. The reference calculations remain usable while the generator question is open.

## Choose a starting point

| I want to… | Follow this route |
|---|---|
| Understand a decoder | [Check five premises](../research/interop/seed-g.md#diffusion) → [supply two numbers](../README.md#follow-a-decoder) → [change one assumption](../research/evidence/G02.06/premises.html) |
| Challenge a prediction | [Try the hydrogen example](#can-four-correct-energies-hide-a-wrong-mass) → [inspect one case](../research/evidence/G10.03/measure.html) → [read the decision](../research/results/generator.md) |
| Reproduce a calculation | [Run the CLI](../README.md#run-a-simulation-and-verify-it) → [check the saved traces](../tools/compare_consumers.py) → [inspect numerical limits](MODEL_CONTRACT.md) |
| Find a useful research question | [Read the battery result](../research/results/battery.md) → [inspect the missing observation](../research/ecosystem/EI-AMPERES/request.json) → [check how a response would be reviewed](ECOSYSTEM_PROTOCOL.md) |

Use these links directly in the repository. Open linked HTML experiments from a local checkout. The [build guide](HANDBOOK_BUILD.md) explains how to compile the searchable handbook and short print edition. The numbered chapters below organize existing material. They carry no new scientific dispositions.

## Can four correct energies hide a wrong mass?

Suppose a calculation reproduces four hydrogen energy levels. Would you trust the electron mass it used? First ask how many **different combinations of inputs** the four readings constrain.

### 1. Follow the inputs

The [simplified calculation](../research/experiments/R-GENERATOR/README.md#why-it-happens) assumes a nonrelativistic electron and an infinitely heavy nucleus. At a fixed level number, the energy magnitude depends on the product *mα²*, with other constants held fixed. Here *m* is electron mass in kilograms and *α* is the dimensionless fine-structure constant. The calculation uses the atom’s rest frame and sets zero energy at ionization. Changing the level number changes the coefficient. It leaves the same product to determine.

![Multiplying alpha by k and dividing mass by k squared keeps the energies fixed and multiplies the Bohr radius by k.](figures/hydrogen-decoder.svg)

For any positive factor *k*, divide *m* by *k²* and multiply *α* by *k*. The energy factors cancel. The Bohr radius is proportional to *1/(mα)*, so it changes by *k*. That gives us a discriminating observation. The [Rust decoder](../knowledge/decoders/reference/README.md) belongs to HARMONY. The imported SEED-G examples cover diffusion and oscillators.

### 2. Try to break the explanation

The **compensated** route uses the supplied Rydberg scale to adjust the mass. We compare energies in joules at levels 1, 2, 4 and 8, and a length in metres. Before reading the outcome, choose whether to check just the four levels or also the radius. The [protocol](../research/experiments/R-GENERATOR/protocol.md) requires relative error at most 10⁻⁸ for every quantity tested.

| Check on the same synthetic evaluations | Within tolerance | Outside tolerance |
|---|---:|---:|
| All four energy levels | 65 / 65 | 0 |
| All four levels and the Bohr radius | 33 / 65 | 32 |

![The 65 energy checks pass. Adding the radius exposes 32 failures, marked by diagonal strokes.](figures/hydrogen-test.svg)

Look at **case 1** in the [recorded scores](../research/evidence/G10.03/evaluation/observations.json). This is the row after the nominal control, with *α* reduced by 912 parts per million. The largest relative energy error is about 5.74 × 10⁻¹⁸. The relative radius error is about 9.13 × 10⁻⁴. One extra observable exposes a discrepancy that the other four cannot see. The 65 evaluations include a repeated input, giving 64 distinct input triples.

### 3. Decide what the evidence supports

The [technical review](../research/reviews/G10.03.md) checks the synthetic comparison. The [adoption decision](../research/results/generator.md) retains the direct reference. Supplying the Rydberg scale already supplies energy information. The experiment leaves open whether a more economical generator can predict independent measurements.

**Try a different change.** For [free diffusion along one axis](../research/interop/seed-g.md#diffusion) with no drift, take a root-mean-square spread *L* of 2 µm and a constant diffusivity *D* of 1,000 µm²/s. The same inputs are 2,000 nm and 10⁹ nm²/s. Both give *t = L²/(2D)* = 2 ms. Here the **relative** reading is the number in a chosen unit, the **relation** is the conversion, and the **invariant** is the elapsed time. This is the precise sense of *objective* for this example. In the hydrogen challenge we varied physical inputs. An invariant energy alone could hide that change. [Compare the two kinds of change with clocks](../research/experiments/R-TIME/README.md).

## Eight volumes

Each chapter starts with a question. Follow the linked material to see where the answer stops. A chapter can appear in more than one reading path without duplicating its evidence.

### I. Foundations

1. **Which inputs were supplied?** [Trace eleven decoder outputs](../research/seed-audit/README.md) through measurements, expressions and the data used to choose them.
2. **What does a dependency prove?** [Inspect SEED-G relations](../research/interop/seed-g.md). Separate joint premises from analogy, correlation and observation.
3. **When would a smaller generator qualify?** [Compare six input routes](../sdk/generator/README.md) and [the decision to keep the reference](../research/results/generator.md).

### II. Physical descriptions

4. **What does a reading mean?** [Use MATTER to distinguish temperature from a temperature difference](../research/interop/matter.md). Keep missing and conflicting information visible.
5. **What survives a change of description?** [Convert units](../README.md#what-stays-the-same) and [relabel clock states](../research/experiments/R-TIME/README.md). Name the transformation before claiming invariance.
6. **What can a probe miss?** [Compare spin measurements](../tests/quantum/README.md) along different axes and [check when a delayed observation arrives](../research/uncertainty.md).

### III. Decoders

7. **How long does diffusion take?** [Follow the diffusion calculation](../research/interop/seed-g.md#diffusion) from its conditional law to a one-axis root-mean-square displacement. A first arrival asks a different question.
8. **Can four energies hide a wrong mass?** [Work through the example above](#can-four-correct-energies-hide-a-wrong-mass) and [locate the supplied scale](../research/experiments/R-GENERATOR/README.md).
9. **Can the same equation describe two systems?** Compare [exchanged amount](../examples/exchange/README.md) with [heat transfer](../examples/thermal/README.md). Check how the units and observable change.

### IV. Matter

10. **Where does a continuum model fail?** [Compare molecular motion and diffusion](../research/experiments/R-MD/README.md) at two wavelengths, including the short-wave counterexample.
11. **How does a reaction approach equilibrium?** [Inspect opposing rates and heat transfer](../knowledge/models/chemistry/README.md) in ideal synthetic mixtures.
12. **What changes inside a discharging particle?** [Compare the uniform approximation and a resolved concentration profile](../research/experiments/R-CELL/README.md) before consulting the measured traces.

### V. Emergence and scale

13. **What disappears when we add two amounts?** [Build two preparations with the same total](../research/ecosystem/EI-0001/README.md) and check whether their forecasts agree.
14. **Can salt move at zero current?** [Compare two passive interfaces](../research/ecosystem/EI-0002/README.md). Distinguish shared accounting from assigned material properties.
15. **How far can the analogy with biochemistry go?** [Read the organization research questions](RESEARCH_STRATEGY.md#generality-and-emergence) and [the proposed compartment studies](DEVELOPMENT_PATH.md#c-independent-applicationresearch-branches). Measured biochemical transfer and the proposed emergence threshold remain open.

### VI. Computation

16. **How does a physical quantity reach the solver?** [Inspect the SDK](../sdk/decoder/README.md) and [resolve a versioned calculation](../crates/harmony-registry/README.md).
17. **Which clock governs a run?** [Separate physical events from sampling](../knowledge/models/queue/README.md) and [compare two exchange schedules](../tests/coupling/README.md).
18. **Is a cheaper model good enough?** [Compare selection costs](../research/experiments/R-H2-H3/README.md) and [CPU timings at matched output](PERFORMANCE.md). Include failed attempts and verification.

### VII. Evidence

19. **What can be reproduced without the original executable?** [Audit the saved traces](../examples/exchange/README.md) and [read the replay requirements](CLI.md).
20. **How can a correct total hide a local error?** [Inspect five failed checks](../tests/external/README.md#a-global-inventory-can-conceal-local-errors) and [the independent review](../research/reviews/G05.04.md).
21. **What do measured voltages establish?** [Compare the M50 traces](../research/results/battery.md) with simulated discharge. Constant-current data leave the 9 W thermal decision unresolved.

### VIII. Discovery

22. **Is the discrepancy numerical, physical or informational?** [Diagnose two recorded failures](../research/gaps/README.md) before proposing a mechanism.
23. **Which observation would change the decision?** [Read the retained AMPERES request](../research/ecosystem/EI-AMPERES/request.json) and [the rules for replying](ECOSYSTEM_PROTOCOL.md). Each research owner decides whether to participate.
24. **What survives a withdrawn input?** [Trace dependent results](../crates/harmony-research/impact/README.md) and [compare a hypothetical withdrawal](../research/ecosystem/EI-FUNDAMENTAL/README.md). Prior evidence stays available for inspection.

## Contribute a chapter

Lead with the question a reader can test. Name the system, regime, time and length scales, observable, units and frame. Show the calculation, the information it imports and a change that should preserve its answer. Then give a change that could expose a failure. Link the original protocol, code, observations, review and decision wherever they exist. State what is missing and which observation could reduce the ambiguity.

Keep [historical studies](../research/iterations/) dated. Use the [reviewed ledger](../research/LEDGER.md) for task status and the [research hypotheses](../HYPOTHESIS.md) for the original claims. A reader should always be able to tell which question remains open.
