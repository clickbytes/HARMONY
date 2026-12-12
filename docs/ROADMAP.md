# Delivery plan — original prototype milestones

**Strategic reading:** [VISION](VISION.md) and [DEVELOPMENT_PATH](DEVELOPMENT_PATH.md) explain the working DAG's vertical slices, independent optional domains and research feedback; the original acceptance conditions below remain preserved. See [DIR-0001](../research/decisions/DIR-0001.md). No task ID, prerequisite or acceptance gate is changed by the strategic update.

**Coordination note (2026-12-12):** this document is retained as the original engineering roadmap and acceptance context. The working task ordering is now [MASTER_GRAPH_PLAN.md](MASTER_GRAPH_PLAN.md) and its [canonical JSON](../research/graph-plan.json). See [MIGRATION.md](MIGRATION.md) for a provisional crosswalk. Do not silently drop a previous acceptance condition or treat an unreviewed task as accepted. G00.01 reconciles any differences; the mathematical, model, research and validation specifications remain authoritative within their present scope.

[Project brief](DESIGN.md) · [CLI proposal](CLI.md) · [Research cases](PROJECTS.md) · [Experiment workflow](EXPERIMENTS.md) · [Hypotheses](../HYPOTHESIS.md)

The Rust library, analytical pair, tests and fixed CSV example exist today. The stages below are proposals. Documentation and example inputs do not establish that a feature works.

## First milestone — a CLI usable outside this checkout

Start by resolving the [numerical and contract findings](AUDIT.md#consistency-review) and specifying the allowed numerical range. Follow the [model contract](MODEL_CONTRACT.md) for files and execution order. The first CLI tests transport of data and analytical results. It cannot establish generality on its own. Use the [independent model cases](SCOPE.md#evidence-required-for-a-general-purpose-claim) before making a broader claim.

Deliver a local executable that accepts the two [draft inputs](CLI.md#scenario-contract) with no source edits. Keep the existing function and example available as controls. A script should be able to run the binary from another repository without a checkout of AMPERES, a running server or knowledge of Cargo.

| Sequence | Work | Evidence for completion |
|---|---|---|
| 1 | Agree the scenario, result and error formats. Build a strict reader. | Valid fixtures accepted. Negative cases for malformed structure, nonfinite sums, missing data and duplicate keys. |
| 2 | Expose validation and trace generation through the same library used by the binary. | A script can parse stdout, capture diagnostics and distinguish invalid inputs from a failed calculation. |
| 3 | Capture inputs, hashes, units, solver version, run status and output atomically where possible. | Interrupted runs cannot pass for complete records. Existing output directories remain untouched. |
| 4 | Exercise both physical interpretations from an unrelated directory. | Compare the first trace with the Cargo example and the second with the independent temperature law. Archive a replay and a deliberate failure. |

Before implementation tests, specify numerical thresholds for each comparison, including the example's CSV rounding. Record observations after those criteria are frozen. Review the interface against both consumers before tagging a release.

## Subsequent milestones

| Stage | Question | Deliverable and check |
|---|---|---|
| Scheduled events | Can inputs change without losing state? | Piecewise rates, a switch between samples and an event log. Compare with two analytical intervals and an unchanged-rate split. |
| Small networks | Can multiple interactions share a state? | Signed flows, explicit boundary ports and a solver. Match the analytical pair, catch an intentionally broken balance and retain convergence failures. |
| Transport between regions | Can an open network account for material crossing its boundary? | Use three compartments with an external inflow. Check the integrated transfer and each local trajectory. |
| Mechanical oscillation | Can the runner capture reversible motion without artificial drift? | Compare position and velocity to the independent harmonic solution. Check phase and energy over several periods and refine time steps. |
| Electrical network | Can the same workflow check algebraic relations? | Use a source and two series resistors. Verify current, voltage and power balance including a deliberate sign error. This control is independent of the later storage adapter. |
| Cost and resolution limits | Can the runner say when a requested run exceeds its budget? | Test preflight limits and a mid-run stop. Record estimated and actual work, incomplete output and termination reason. |
| Independent event model | Does the same workflow support a different family of interactions? | Check both orders of simultaneous events in a finite-capacity queue, using the common status and replay conventions. |
| Scale comparison | When can several regions be combined? | Project fine states to coarse observables. Demonstrate the equal-rate success and unequal-rate failure in the [reduction test](INTERACTIONS.md#when-aggregation-changes-the-answer). |
| Observation and inference | Which differences are observable? | Run the PRISM and TRUTH controls. Verify that hidden states never reach an estimator. Test aggregation order with the ASAP example. |
| Domain integration | Can a research project consume a run without forking the engine? | Import a synthetic series into a viewer. Add a domain-owned electrical adapter only when its work and charge controls are specified. |
| Search and control | Which method improves a declared decision? | Compare limited search to an exhaustive small case. Evaluate fixed, adaptive and learned policies at equal information and cost. Preserve ties and failures. |

The milestones describe engineering dependencies. A file importer can start once the trace format stabilizes. AMPERES still applies its own scientific gates to measured comparisons and searches.

## Research feedback milestones

Start with the manual workflow alongside the first CLI work. A gap must remain inspectable without a live service, an AI model or access to another repository.

| Step | Prerequisite | Acceptance evidence |
|---|---|---|
| Manual study | The [example question](GAP_EXAMPLE.md) and [protocol](PROTOCOL.md) | An independent reader can reproduce the bound, distinguish the changed-input question and identify a local numerical defect that should stay local. |
| Local records | Stable run manifests and versioned study evidence | Link a failed comparison and its minimal case. Reject missing digests, mismatched units and invalid status transitions. Keep the original result intact. |
| Routing and export | Reviewed capability directory and local records | Suggest a suitable recipient with a reason, keep unmatched records local, flag a duplicate and produce a redacted offline package. Demonstrate that export sends nothing. |
| Replay and review | Reviewed candidate answer, original evidence and control set | Retain a failed proposal, verify a bounded exclusion, reject a relaxed threshold, reopen a contradicted verdict and trace affected consumers. |
| Cross-project trial | Consenting participants and a frozen H4 comparison | Compare ordinary and structured reporting under the same evidence, time and review budgets. Count false closures, missed cases and overhead. Keep null results. |

The [acceptance matrix](VALIDATION.md#coverage-of-the-four-research-hypotheses) maps H1 to five mathematical families. H2 needs both a valid reduction and a failed reduction, H3 needs measured cost at the same accuracy, and H4 needs independent adjudication under the [research interface](RESEARCH_INTERFACE.md). Passing a development fixture cannot establish any of these hypotheses.

## When to add machine learning

Keep the research assistant separate from learned simulation or control. First establish a manual baseline for finding duplicate questions, assigning expertise and proposing discriminating checks. Evaluate suggestions on unseen cases and disclose how much review they required. AI may prepare a draft. The local user controls sharing, and an independent reviewer decides whether the evidence closes the question.

Use a surrogate only when direct simulations consume a material share of the search budget. Split evaluation by family or specimen to prevent leakage. Report errors near feasibility boundaries and rerun finalists in the original simulator.

For active learning, compare the cost of reaching a decision against fixed and random measurement schedules. Include the cost of failed queries. For control, compare passive operation, fixed splits, schedules and model predictive control against an exact small-case oracle. Attempt reinforcement learning only when a useful gap remains. Give competing controllers the same observations and account for switching, sensing and reset costs.

## Release evidence

Apply the [distribution checklist](VALIDATION.md#distribution-checks) before sharing any package. The unresolved numeric range, distribution terms and registry name conflict remain release concerns. Verify archive contents for every release candidate.

For each candidate version, preserve build instructions, supported input and output versions, exact test commands, deterministic fixtures, known failure modes and a change log for users of older files. Test at least one independent consumer before claiming compatibility. A performance claim needs a workload, reference hardware, memory use, wall time and error comparison.
