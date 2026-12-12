# Project brief

**Direction note:** the broader project charter is [VISION](VISION.md) and the [application requirements](APPLICATION.md). This brief retains the original minimal practical target. HARMONY is intended to co-develop a runtime, SDK, executable scientific knowledge library and reviewed research-feedback loop through the [capability path](DEVELOPMENT_PATH.md). It is not limited to the initial two-state example; equally, the larger intent is not a current capability.

[Home](../README.md) · [Hypotheses](../HYPOTHESIS.md) · [Interaction model](INTERACTIONS.md) · [Delivery plan](ROADMAP.md)

**Design proposal.** The current implementation is described in the [exchange model](MODEL.md). This document defines the intended tool and the choices that should guide its development.

## The problem we want to solve

Research projects repeatedly build small programs that evolve a state, sample it, perturb an assumption and compare the results. Each program makes choices about time, units, what crosses the boundary and what gets observed. A silent difference in any of those choices can change a conclusion. Reuse starts with making the choices visible.

Our first practical goal is for a researcher to change a rate, run two models locally and explain the difference from the saved files without editing Rust. A second project should be able to repeat the workflow with different quantities and an independent physical interpretation.

## Four questions for every simulation

1. **What changes?** Name the state, the interactions, their units, the surroundings and the initial conditions. State the range in which the laws apply.
2. **What can be seen?** Separate the evolving state from sampled, blurred, delayed or incomplete observations. Declare which measurements an inference method or controller receives.
3. **What survives a change of description?** Compare a fine model against a coarser one using the same observables. Report what is preserved, what changes and whether the difference matters for the decision.
4. **What would change the decision?** If the result is ambiguous, isolate the smallest missing piece of evidence. Say which control would distinguish the explanations, who could assess it and how to verify the answer.

A useful outcome can be two indistinguishable explanations, a failed approximation or a measurement that would separate them. Store these outcomes alongside successful predictions.

## Who uses it

| User | Starting point | Useful product |
|---|---|---|
| Researcher at a terminal | A question and a small input file | A checked trajectory, a balance report and the exact inputs |
| Project maintainer | A versioned model and a set of controls | A repeatable regression check with a process exit code |
| Measurement team | Candidate states and an observation budget | Observations generated under matched conditions and a separate truth record |
| Atlas or other viewer | A recorded run | Plots tied to timestamps, units, assumptions and a run ID |
| Independent reviewer | Input snapshot and a reference calculation | A replay and a discrepancy report, even when the comparison fails |
| Collaborating project | A scoped question with a minimal reproduction | A proposed answer, its limits and a check the originator can repeat |

## What should be shared

**Engine.** A stable way to specify state, time, interactions, observations and checks. Start with one analytical model. Generalize only when a second case exposes a missing capability.

**Domain model.** The physical interpretation, constitutive laws, boundary conditions and evidence. Domain projects can translate to a supported model or later supply a reviewed Rust implementation. Do not copy their entire repositories into the core.

**Experiment.** The question, comparator, allowed inputs, uncertainty, run budget and decision threshold. A single model can support many experiments. Keep the experiment record separate from the model definition.

**Research feedback.** The originating project records a gap when evidence cannot support a decision. A receiving project can supply a counterexample, another model, a parameter bound or a measurement design. Link the response to a new check against the unchanged question. Keep the original result, including failures, available for independent review.

**Presentation.** CLI output and durable files come first. A viewer can replay those files later. Pausing an animation or opening another chart must never change a numerical result.

## Meaning of scale

The [scope proposal](SCOPE.md) separates physical extent, representation, computational work and the accuracy required of a specific observable. Each model family needs evidence for its own limits.

Scale has four independent controls. A two-state system can have fast and slow processes, a large network can be observed through a single channel, and a million independent trials still describe an ensemble of separate systems.

| Change | Example question | Check |
|---|---|---|
| Physical extent and partition | Can two regions be represented as one? | Sum extensive quantities and compare boundary flows |
| Time resolution | Did a brief event occur between samples? | Refine integration or locate the event while holding observation times fixed |
| Measurement resolution | Can an instrument distinguish the two histories? | Apply the same observation rule to both histories |
| Number of scenarios | Are results robust over a joint uncertainty set? | Preserve parameter correlations and count failed runs |

No scale transformation is automatic. A new spatial or temporal regime may require a new law, parameterization or solver. The [worked reduction](INTERACTIONS.md#when-aggregation-changes-the-answer) shows how a correct total can coexist with an incorrect forecast.

## First shared workflow

1. A consuming project prepares a synthetic scenario with explicit units. The first reader supports only the closed pair in the [CLI proposal](CLI.md).
2. A local command validates the input, then runs the named model without network access or executing user expressions.
3. The caller reads a machine-readable status and a trajectory. Human diagnostics stay on a separate stream.
4. An independent check tests an invariant and at least one time-dependent prediction. A constant, incorrect trajectory could pass conservation alone.
5. The consuming project decides whether the result answers its question and archives the run with its protocol. When it cannot decide, follow the [gap workflow](GAPS.md) and retain any unresolved alternatives.
6. Recheck a proposed answer against the original inputs and controls. Record the decision, independent review and any downstream conclusions that now need revision.
7. Repeat with a second physical interpretation and later a different model family. Any project-specific branch in the common runner needs an explanation.

The [four hypotheses](../HYPOTHESIS.md) evaluate these goals independently. One engine may run many models while losing information during reduction. A correct reduction may cost more than the original. A well-structured report may still fail to help another researcher.

## Success and limits

The first reusable release should accept both documented examples through one binary, work from a directory outside this repository, reject malformed or ambiguous inputs and preserve enough evidence to reproduce its output. A clean offline replay must be possible with the recorded executable or a reproducible build and local inputs.

A later network release should reproduce the pair and demonstrate a case where aggregation fails. An observation release should expose a case where two different states produce the same reading. These are stronger tests than counting supported equations.

General molecular dynamics, quantum chemistry, continuum fields, discovery campaigns and autonomous control each require a separate validation case. They are outside the first release. A specialized solver can eventually supply a rate or trajectory if its scope, uncertainty and provenance are recorded. The core cannot determine physical validity from numerical convergence alone.

## Open decisions

- Which second research team will consume the first files? The thermal case tests portability before any team commits to an integration.
- Which first network requires a numerical solver? Choose from a documented stiffness, accuracy and event profile.
- Which measurements may leave the consuming project? Default to local files and synthetic examples until rights and boundaries are clear.
- What workload justifies parallel execution? Measure end-to-end wall time, memory, output volume and error against the single-thread reference first.
