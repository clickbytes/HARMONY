# Mathematical foundation

[Home](../README.md) · [Executable model contract](MODEL_CONTRACT.md) · [Validation](VALIDATION.md)

**Design specification.** This is the notation authority for HARMONY. Only the [closed pair](MODEL.md) has a Rust implementation. Every proposed family needs a domain law, an independent reference and a declared range of validity.

## One description, different laws

Write a model as **M = (G, X, 𝓕, 𝓒, 𝓢, 𝓞)**. A study supplies the question, preparations, interventions, admissible information, tolerances and budget. A run instantiates both at a particular revision.

| Symbol | Meaning | Required interpretation |
|---|---|---|
| G | Entities and typed relations | Names, units, context, source and dependencies. A correlation does not imply a causal update. |
| X | State space, with x(t) an element of X | Continuous variables, integer counts, hidden state and any memory needed to advance the model |
| 𝓕 | Evolution laws | Continuous dynamics, event transitions, algebraic constraints or stochastic rules and their valid regimes |
| 𝓒 | Admissibility and checks | Domain restrictions, invariants, boundary conditions and termination rules |
| 𝓢 | Changes of representation | Which quantities are preserved, discarded or reconstructed, and with what uncertainty |
| 𝓞 | Observation operators | Channels, sampling times, latency, aggregation order, noise and access rights |

Use t for physical time, θ for parameters and u for prescribed inputs or allowed controls. The following symbols have narrower meanings.

| Symbol | Reserved meaning |
|---|---|
| N | Signed stoichiometric or transfer matrix |
| r | Vector of process rates |
| J | A signed transfer rate. In a unit label, J denotes joules. |
| b | External rate of change of each stock |
| P | Projection from fine to coarse state |
| R | Reconstruction from coarse state, possibly conditional on preparation and a seed |

Keep domain notation local. For example, electrical resistance in a device equation and reconstruction in a scale equation serve different roles. Use distinct names such as `resistance_ohm` and `reconstruct` in an adapter.

## Evolution and balances

A continuous law may use `dx/dt = f(x,t,u,θ)`. For a transfer network,

```text
dx/dt = N r(x,t,u,θ) + b(x,t,u,θ)
```

Read all rates from a common state for each evaluation. The contribution in each row has the units of its state per unit time. When the states have different dimensions, provide the conversion law, its parameters and the accounting boundary. For a closed pair A ⇌ B, a single net transfer J = k₊ A − k₋ B gives N = [−1, +1]ᵀ and r = [J]. A positive J leaves A and enters B. This convention also defines the reverse direction for negative J.

If w is a fixed weighting with wᵀN = 0, the weighted stock is invariant under internal transfers. For external rates and instantaneous external increments Δx at events, check

```text
residual(t) = wᵀ[x(t) − x(0)] − ∫₀ᵗ wᵀb(τ) dτ − Σ wᵀΔx
```

Count an impulse once. Internal event updates must preserve the relevant weighted sum. For the closed 1:1 pair, w = [1, 1]ᵀ and no external terms exist. A different stoichiometry may conserve mass without conserving total moles. A mechanical energy check can require a nonlinear function of state rather than a fixed w.

For an event e at time t use a transition `x(t⁺) = T_e(x(t⁻),u,θ)`. Record order when events coincide. A hybrid model advances continuously up to the event, applies the transition and checks the new state. An algebraic network must also satisfy the declared residual equations at initialization and after interventions. Stochastic transitions require a probability law, random stream and distributional comparison. A seed alone does not establish accuracy.

## Resolution and information

For a fine state x, let z = P(x). An admissible reconstruction should satisfy P(R(z)) ≈ z on retained quantities. Several incompatible fine states may have the same z. A round trip cannot establish that R recovered the actual preparation.

Compare a coarse evolution starting at P(x₀) with the projection of a fine evolution starting at x₀. Match boundary inputs, physical times and observation operators. State agreement is necessary only for quantities the protocol requires. An observation can depend on a history, for example an exposure integrating a signal over time.

For a scalar output in a fixed unit, let d be the largest absolute discrepancy over the declared preparations and observation times. Report the sample set and any basis for extending a bound beyond it. If two admissible preparations produce the same predictor input but their target outputs differ by Δ, every deterministic common point prediction incurs error at least |Δ|/2 on one of them. This follows from the triangle inequality. [Worked derivation](GAP_EXAMPLE.md)

## Choice under a budget

For each candidate representation evaluate the same observable under the same information restrictions. Admit a candidate only if its domain applies, required checks pass, output error is within the frozen tolerance and each hard budget is met. Among those tested, choose the least expensive under the primary metric or retain the declared trade-off set. Charge costs for conversion, selection, rejected trials and verification according to the study protocol.

An empty feasible set among tested candidates establishes no universal impossibility. Missing evidence, an exceeded resource limit and a proven lower bound support different decisions. Record which occurred using the [research interface](RESEARCH_INTERFACE.md).
