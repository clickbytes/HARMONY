# What HARMONY should be able to simulate

**Direction note:** the long-term aspiration is open-ended coverage of interactions across regimes, with finite validation boundaries per capability. Generality of the workflow alone is not generality of physics; test shared models and scale bridges across independent families. See [VISION](VISION.md), [RESEARCH_STRATEGY](RESEARCH_STRATEGY.md) and [DEVELOPMENT_PATH](DEVELOPMENT_PATH.md). The present scope below is the original minimal implementation target, not a limit on future research.

[Home](../README.md) · [Interactions](INTERACTIONS.md) · [Audit](AUDIT.md)

**Design proposal.** HARMONY should let different projects simulate a selected set of interactions at a stated scale and level of complexity. The user chooses a question, a model and a budget. A result should say what the model resolved, what it left out and whether those omissions could change the answer.

The general-purpose part is the experiment workflow. Each model still needs its own laws, assumptions and independent checks. AMPERES is one consumer. A small input file should be enough to run a supported model without editing Rust.

## What the researcher specifies

| Choice | Example | Why it matters |
|---|---|---|
| Question and observable | Amount remaining at 1 s, with maximum error 0.01 mol | Defines what must survive simplification |
| System boundary | Two regions, no transfer to the surroundings | Determines which balances apply |
| Interactions | Local conversion and optional transport | Defines what can change the state |
| Physical scale | Region sizes, time horizon and fastest relevant process | Determines where the model laws apply |
| Representation | One pooled stock, two compartments or a spatial field | Defines what information can be discarded |
| Observation | Local readings, a combined signal or a time average | Separates measured quantities from hidden state |
| Complexity budget | Limits on state variables, active interactions, evaluations, memory and output | Determines which runs are affordable |
| Evidence | Independent solution or measured series, uncertainty and tolerances | Defines when an accuracy claim is justified |

These are separate choices. A simulation of a very large region may need only two variables. A tiny interface may need thousands. Changing the number of exported rows changes neither the physical scale nor the number of interacting components.

## What a budget means

First count structural work. For N regions, S quantities per region, R local processes per region and E interfaces, a direct representation stores N × S stock values and evaluates N × R local processes per full evaluation. Add E interface evaluations if each interface carries one scalar flux. A vector flux, implicit solve, event queue or dense interaction law has different costs.

For example, 100 regions with two stocks, one local conversion per region and one scalar flux on each of 99 adjacent interfaces give 200 stocks and 199 flux evaluations per full evaluation. An all-pairs version with one undirected scalar flux per pair has 4,950 interfaces. Neither number predicts wall time on its own.

Before a future run, report declared dimensions, conservative allocation checks and estimated output size. During execution, count actual steps, rejected steps, evaluations, events, elapsed time and bytes written. Define which budgets are hard limits and which are estimates. A timeout is a resource outcome. It says nothing about whether the model was physically possible.

The current scenario draft limits **output intervals only**. It has no budget mechanism for networks, solver work, memory or runtime. Keep those fields out of the closed-pair schema until the corresponding runner can enforce them.

## The same system can need two levels of detail

Use the [two-cell example](INTERACTIONS.md#when-aggregation-changes-the-answer) with 1 mol initially. A total-only model sees identical input in both preparations.

- If the output is **total A + B**, one conserved value gives the exact answer for all times in this closed model.
- If the output is **A at 1 s**, the two valid answers are about 0.367879 and 0.049787 mol. Any single prediction based only on the common input has worst-case absolute error at least half the separation, about 0.159046 mol. A target of 0.01 mol is impossible for that representation across both preparations.
- If the hidden split is known, retain it and evolve both cells. If it is unknown, refining a grid cannot recover it. Return an interval or identify a measurement that would narrow it.

This is an analytical design example. It does not show that HARMONY already selects the right model or has validated the laws against nature.

## How to choose a representation

1. List supported representations with their required inputs, units and valid regimes. Start with the simplest candidate justified by the question.
2. Reject a candidate if essential evidence is missing, a law is inapplicable or the declared limits rule it out. Keep the reason.
3. Compare remaining candidates on the same initial conditions, forcing, observation times and independent reference. Check invariants and the requested output separately.
4. Among candidates that meet the frozen error criteria, report the least expensive **tested** candidate for the chosen cost metric. Keep ties and uncertainty. A finer calculation can test numerical consistency without validating physical accuracy.
5. If none qualifies, report which limit was reached. Never silently loosen accuracy, change the observable or spend a larger budget. If the limitation affects a decision, follow the [gap workflow](GAPS.md). The [worked example](GAP_EXAMPLE.md) turns the two-cell bound into a question that another project could investigate.

Execution and scientific interpretation need separate records. A run can finish correctly while a model comparison remains unresolved. A future study report should distinguish missing information, an unsupported model, an exhausted budget, a numerical failure and failure to meet the accuracy target.

## Evidence required for a general-purpose claim

| Demonstration | What it tests | Present status |
|---|---|---|
| Exchange and heat transfer | One law interpreted with different units | Same mathematical form. A useful mapping check only. |
| A three-node chain with unequal rates and an external input | More than two states, shared flows, schedule changes and an open balance | Proposed continuous network test |
| Two fine cells and their pooled description | A valid reduction and a counterexample under different observables | Analytical example above |
| A finite-capacity queue | Integer state, discrete events, simultaneous actions and rejected arrivals | Proposed independent model family |
| Two external project scripts using the same binary | Reuse without changing the engine or leaking private project assumptions | Pending a CLI |

For the queue control, start with capacity one and an empty system. Admit one item at t = 0. At t = 1 a departure and an arrival coincide. Departure first leaves one item and zero rejected arrivals. Arrival first leaves zero items and one rejection. This fixture forces an explicit ordering rule. It cannot be obtained by changing the units of the pair equation.

The initial CLI should stay small. Add another model family only after the common input, result, error and replay conventions have been exercised. Reserve domain-specific fields for separate model schemas.
