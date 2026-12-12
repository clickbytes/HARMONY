# Research programme

[Home](README.md) · [Design](docs/DESIGN.md) · [Protocol template](docs/PROTOCOL.md) · [Gap workflow](docs/GAPS.md)

**Status — four open hypotheses.** These are study designs. None has a frozen evaluation set or a reported result. The examples already described in this repository are development controls. They cannot serve as unseen evidence.

## Central question

Can a shared representation of interactions support useful predictions at different scales and help researchers determine which missing information would improve those predictions?

For a declared system, let a **model** include its representation, laws and valid regime. A **protocol** defines the observable, preparations, interventions, cost budget, comparison and decision threshold. A **run** records what happened. A **gap** captures a limitation that matters to that decision. Keep these records separate so that another project can reuse a model without inheriting somebody else's conclusion.

## H1 — Representation

**Prediction.** A fixed common description of entities, state, relationships, time, observations and checks can support several independent model families. Domain adapters may supply laws through declared interfaces.

**Comparison.** Freeze the core vocabulary, allowed extensions and test suite before introducing held-out models. Compare with independent domain implementations. Include continuous exchange, transport between regions, mechanical oscillation, a discrete queue and an electrical network. The thermal pair and reversible conversion count as one mathematical family.

**Record.** Per family, report unsupported operations, changes to shared semantics, adapter responsibilities, discrepancies at named times, invariant errors and event ordering. Count work hidden in preprocessing and external solvers. Verify that a single runner can reproduce the cases from separate consuming directories.

**Against H1.** A required case cannot meet the frozen checks without an undeclared extension, changing the core vocabulary or embedding a bespoke simulator inside an adapter. Report which subset still works. Shared file formats alone cannot establish H1.

## H2 — Scale

**Prediction.** For specified regimes and observables, a reduced representation preserves the required answer within tolerance. The same representation may fail for another observable.

**Comparison.** Hold boundary inputs, initial preparations, units and observation times fixed. Compare fine trajectories projected onto the output space with independently evolved coarse states. Use analytical controls where possible. Refine numerical settings separately from the partition. Include known failures such as [hidden preparation](docs/INTERACTIONS.md#when-aggregation-changes-the-answer).

**Record.** Worst output error, event-time error, balances, uncertainty and excluded regimes. For stochastic cases declare distributions, seeds, replication counts and interval coverage in advance.

**Against H2.** A required preparation violates the bound or a conserved quantity. If the fine reference itself is unresolved, record an inconclusive comparison. Agreement between models supports a reduction only within the tested regime.

## H3 — Computational complexity

**Prediction.** Choosing a representation for the requested observable can reduce total computational cost while meeting the same accuracy and conservation criteria.

**Comparison.** On frozen workloads, compare adaptive selection with a full reference and the strongest eligible fixed representation chosen using calibration cases only. Include a small exhaustive search to expose avoidable selection mistakes. Hold hardware, precision, output volume and information access constant.

**Record.** Preselect the primary cost metric and minimum useful saving. Charge for selection, conversion, failed candidates, retraining, verification and data movement. Record peak memory, execution time, evaluations, rejected steps and accuracy. Separate one-time preparation from repeated use and disclose the assumed reuse count.

**Against H3.** Savings disappear after overhead, the adaptive procedure exceeds the budget or it loses required accuracy. A faster wrong answer fails. An unresolved cost comparison cannot support a speedup claim.

## H4 — Research feedback

**Prediction.** A reproducible gap report with targeted routing helps an independent team reach more correct, reviewable decisions under the same research budget.

**Comparison.** Prepare matched tasks with known reference outcomes or blinded independent adjudication. Include local coding defects, missing observations, scale failures, genuinely unresolved cases and duplicates. Compare ordinary reports with structured reports using the same evidence, tools, expertise and time limit. Randomize assignment within difficulty groups. Do not let a participant see the same case in both arms. Reserve separate cases for developing the routing rules.

**Primary outcome.** For each arm, divide independently accepted correct dispositions by all assigned cases at the deadline. A correct bounded exclusion or justified unresolved outcome may count when specified by the reference rubric. An unsupported closure never counts. Record time spent preparing and reviewing reports, false closures, missed defects, unnecessary referrals, duplicate investigations and reopened decisions.

**Against H4.** The experiment rules out the prespecified improvement or false closures exceed the frozen limit. If uncertainty permits both useful improvement and no benefit, report an inconclusive outcome. Measure the effect of AI assistance in a separate arm so it cannot be confused with the value of the report itself.

## Decisions before evaluation

The [validation matrix](docs/VALIDATION.md#coverage-of-the-four-research-hypotheses) connects each hypothesis to concrete controls. H4 scores the correctness of a disposition. A justified decision to leave a question open may earn credit without closing the gap in the [research lifecycle](docs/RESEARCH_INTERFACE.md#lifecycle).

For each hypothesis fix a versioned protocol, scope, comparator, unit of analysis, thresholds, uncertainty rule, stopping criterion and reviewer. Explain how missing or failed cases affect the denominator. Preserve the protocol before seeing evaluation results. Changing the population or threshold creates a new iteration.

H1 concerns portability, H2 concerns predictive fidelity, H3 concerns cost and H4 concerns research practice. Evidence for one cannot substitute for evidence for another. These hypotheses make no claim of a universal physical law, automatic discovery or scientific priority.
