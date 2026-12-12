# How different projects could use HARMONY

**Direction note:** these examples are first bounded workload controls, not a fixed list of modules. See [ECOSYSTEM_MAP](ECOSYSTEM_MAP.md) for a wider candidate inventory and [DEVELOPMENT_PATH](DEVELOPMENT_PATH.md) for the application branches (AMPERES, organization/cell processes, matter/astro and alternative generators). Test cross-domain shared artifacts under explicit validity conditions rather than inferring a universal mechanism from matching equations.

[Home](../README.md) · [CLI proposal](CLI.md) · [Reference map](../REFERENCES.md)

These are proposed, synthetic checks. Only the fixed [exchange example](../examples/exchange.rs) runs today. None of the named projects depends on a HARMONY release. The calculations below give future implementers independent expectations before a scenario runner exists.

## One binary, two interpretations

### Reversible populations

[Exchange fixture](spec/exchange.json) · [AMPERES plan](AMPERES.md)

Start with 1 mol of A and no B. Use rates 0.15 s⁻¹ forward and 0.05 s⁻¹ in reverse. The equilibrium fraction of B is 0.75. Its approach to equilibrium follows

```text
B(t) = 0.75 [1 − exp(−0.20 t)] mol
```

With t in seconds, B at 5 s is about 0.474090419 mol. A and B should sum to 1 mol at every sample. These checks cover direction, elapsed time and conservation. This is a population control for a future AMPERES adapter. A chemical interpretation still needs identified species, a reaction and evidence for the rates.

### Two bodies exchanging heat

[Thermal fixture](spec/thermal.json)

Two uniform bodies with constant heat capacities C₁ = 2 J/K and C₂ = 6 J/K exchange heat through a conductance g = 0.30 W/K. They are insulated from the environment. Both temperatures start at or above a fixed 300 K reference. Their initial temperatures are 310 K and 300 K.

Represent only energy above that reference. A = C₁(T₁ − 300 K) and B = C₂(T₂ − 300 K) initially hold 20 J and 0 J. The heat flow from body 1 to body 2 is

```text
J = g(T₁ − T₂) = (g/C₁) A − (g/C₂) B
```

The corresponding rates are 0.15 s⁻¹ and 0.05 s⁻¹. The consuming project computes these inputs and recovers temperatures from the returned energies. It must preserve the capacities, conductance and reference temperature with the scenario. The JSON file alone cannot reconstruct their physical meaning.

An independent check uses the capacity-weighted mean temperature and temperature difference. The mean stays at 302.5 K, and the difference is 10 exp(−0.20 t) K. Thus

```text
T₁(t) = 302.5 + 7.5 exp(−0.20 t) K
T₂(t) = 302.5 − 2.5 exp(−0.20 t) K
```

At 30 s the predicted temperatures are approximately 302.518591 K and 302.493803 K. At equilibrium A and B hold 5 J and 15 J. Equal temperatures do not require equal stored energies. Below-reference temperatures, varying heat capacities or exchanges with a third body exceed this fixture's assumptions.

**Portability check.** For these two chosen scenarios only, the numerical energy columns in J should be 20 times the corresponding amount columns in mol at every matching timestamp. This checks linear scaling with the initial state. It is not a physical conversion between J and mol. Use the independent temperature calculation as well, since both traces could share a solver error.

## Research workflows

### PRISM — which parameters can a measurement distinguish?

Compare the exchange case with a second run using 0.30 and 0.10 s⁻¹. The equilibrium fraction of B remains 0.75, so equilibrium alone cannot determine the common rate scale. At 5 s the second B is about 0.648498538 mol. An intermediate observation separates the two noiseless predictions by about 0.174408118 mol.

**Handoff.** HARMONY returns two traces at the same timestamps. PRISM defines noise, measurement resolution and a decision rule. Include a negative control where only the equilibrium ratio is provided. If the readout cannot resolve the transient, report the ambiguity.

### ASAP — does combining measurements change the inference?

Suppose two equal-weight regions have synthetic positive signals 1 and 9 in the same unit, divided by a unit reference before taking a logarithm. Taking log₁₀ of the mean yields log₁₀(5) ≈ 0.6990. Averaging the two log₁₀ readings yields log₁₀(3) ≈ 0.4771. Equal signals provide a control where the two procedures agree.

**Handoff.** A future observer layer supplies the same region signals to both procedures. The project specifies the estimator, weights and holdout groups. This checks the order of observation and aggregation. It makes no claim about an astronomical abundance calibration.

### TRUTH — can the readout distinguish two histories?

Use the two PRISM trajectories. An ideal sensor measuring A + B sees exactly 1 mol in both histories. A sensor measuring B at 5 s sees a difference. Give both sensors the same sampling budget. Introduce finite precision or saturation only after the noiseless controls pass.

**Handoff.** Export separate ground-truth and observation records. The estimator receives the observation record only. An independent checker recomputes the quantity from the retained states. Report unresolved pairs rather than selecting a model arbitrarily.

### FRACTALS and origins-of-organization — when is a smaller model valid?

Use the [two-cell reduction](INTERACTIONS.md#when-aggregation-changes-the-answer). Keep the same coarse initial totals and vary the hidden preparation. Compare fine and coarse predictions first for equal local rate constants, then for unequal constants. A successful coarse approximation must declare its preparation set, observable, time window and error tolerance.

**Handoff.** The domain team supplies the partition and aggregation law. HARMONY should report projection errors and conservation residuals separately. A plot that looks similar cannot establish transfer across scales.

## Bringing an additional project

The interface works in both directions. A consumer supplies a model and a decision. A research partner can instead supply a missing law, a measurement bound or a counterexample to an existing model. Follow the [question workflow](GAPS.md) and [AMPERES example](AMPERES.md#a-question-amperes-could-send-back) for this second role.

Keep its model definitions, evidence and acceptance protocols in its own repository. A minimal proposed layout there is

```text
simulation/
  README.md               question, units and model assumptions
  scenarios/              versioned inputs for supported laws
  controls/               analytical or independently measured expectations
  protocols/              run budgets, comparators and criteria
  adapters/               optional conversion to and from domain quantities
  questions/              local links to gaps and responses, using the project's own IDs
```

1. Choose one decision the output must change. Specify at least one success case and a counterexample.
2. Check that the existing law applies. Similar-looking equations alone do not justify mapping an unknown interaction to the closed pair.
3. Translate with units and provenance. Record the HARMONY executable version and digest. Keep inputs in the consuming repository and write runs to a separate, fresh directory.
4. Read the status and verify the output contract before doing domain analysis. Publish any scientific interpretation under that project's review rules.
5. If the case needs a new law, submit a small synthetic example, an independent comparator and an explanation of what belongs in the shared engine. Keep source-specific parsing in the adapter.
