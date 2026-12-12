# Interactions across scales

[Project brief](DESIGN.md) · [Current equations](MODEL.md) · [Worked examples](PROJECTS.md)

**Proposed modelling rules.** Only the two-state analytical solution exists in code. The notation here explains how that solution can grow into a small network model without embedding a particular discipline in the runner.

## Building blocks

| Concept | Meaning | Example |
|---|---|---|
| Entity | Identified component at a specified resolution | A compartment, thermal body or queue |
| Relation | Typed statement about two or more quantities, with its source and context | A derivation, approximation, correlation or physical coupling |
| State | Quantities required to advance time | Amounts of A and B in each compartment |
| Parameter | Input fixed on a declared interval | A rate in s⁻¹ or a conductance in W/K |
| Interaction | A law reading one or more states and changing specified quantities | One A becomes one B, or heat crosses a boundary |
| Port | A named exchange with the surroundings | Electrical work delivered to a load |
| Event | A change of law, input or termination condition at a defined time | A rate switch or voltage cutoff |
| Observation | A function of the state and measurement history | A detector reading averaged over an exposure |
| Invariant | A relationship to check, with units and a tolerance | Total amount in a closed 1:1 conversion |
| Resolution map | Rules for translating between descriptions | Four cells represented by two regions |

## A common description

The [mathematical foundation](MATHEMATICAL_FOUNDATION.md) defines **M = (G, X, 𝓕, 𝓒, 𝓢, 𝓞)**. G records what a relation means. Only a reviewed law in 𝓕 may change the state. Ambiguity introduced by the observer 𝓞 calls for a measurement or identifiability check. A variable discarded by a scale map in 𝓢 calls for a scale check. These distinctions guide [gap triage](GAPS.md).

## One interaction, one account

For the analytical pair the signed flow is J = k₊ A − k₋ B. Use that single value for both contributions, −J and +J. Updating one stock before calculating the other contribution can create artificial gains or losses. With stocks in mol, the flow has units of mol/s. With the [thermal mapping](PROJECTS.md#two-bodies-exchanging-heat), energy stocks in joules yield a flow in watts.

For more than two states use [the network balance](MATHEMATICAL_FOUNDATION.md#evolution-and-balances) with transfer matrix N. Check balance residuals on unrounded states. When a transfer crosses a system boundary, account for it exactly once.

## When aggregation changes the answer

Consider two fine cells, each holding A and B. In cell 1, A converts irreversibly to B at 1 s⁻¹. In cell 2 the rate is 3 s⁻¹. No material crosses between cells. Both preparations begin with 1 mol of A in total and zero B.

| Preparation | A₁ at 0 s | A₂ at 0 s | Coarse A at 0 s | Initial dA/dt | Coarse A at 1 s |
|---|---:|---:|---:|---:|---:|
| Left | 1 mol | 0 mol | 1 mol | −1 mol/s | exp(−1) mol ≈ 0.367879 mol |
| Right | 0 mol | 1 mol | 1 mol | −3 mol/s | exp(−3) mol ≈ 0.049787 mol |

Both preserve total A + B. A coarse model receiving only the initial totals and the same inputs must give the same answer for both. It cannot reproduce both futures. Retain the hidden split, bound the answer over allowed splits, or restrict the coarse model to one preparation. With equal rates the summed equation closes exactly, which gives a positive control.

## Proposed resolution test

1. Define the map P from fine to coarse state, which outputs matter and a time window. Sum amounts. For concentration use total amount divided by total volume. For temperature derive a rule from heat capacities and the thermal assumptions.
2. Run the fine model and project its trajectory. Independently run the coarse model initialized from the projected state under matching boundary inputs.
3. At common observation times compare P x_fine(t) with x_coarse(t), including boundary transfers, event times and peak deviations. Report the worst error over the declared preparation set.
4. Refine integration at fixed partition before changing the partition. Then change spatial resolution at fixed measurement settings. This separates solver error from information lost through aggregation.
5. For two-way coupling, count a shared interface transfer once with opposite signs. Synchronize at explicit exchange times. If one side takes many short steps, accumulate its integrated transfer before crediting the other side. Refine the synchronization interval and check the same outputs.

Passing a resolution test applies only to the tested observable, inputs and tolerance. Do not infer a unique fine state from a coarse average.

## Time and observation

Keep three calendars separate. The solver advances physical time, the observer samples it, and the viewer plays a recording. The initial pair is analytical, so it has no integration step. Adding more output rows samples the same curve more densely.

For future scheduled changes, advance under the previous law to the event, record the approaching state, apply a deterministic update and start the next interval with the new law. At a simultaneous cutoff and scheduled action, test the physical cutoff first. The regular trace contains at most one row per timestamp. An event record preserves before and after values. Reject conflicting updates without a defined order.

A controller may access only measurements available by its decision time. A diagnostic export may contain hidden state for an independent reviewer. Keep it separate from controller inputs.
