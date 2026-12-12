# Experiment protocol template

Status — draft. Copy this file for each new experiment. Use English throughout.

[Hypotheses](../HYPOTHESIS.md) · [Experiment workflow](EXPERIMENTS.md) · [Gap workflow](GAPS.md)

## Before execution

- ID, date, owner, reviewer and parent iteration
- Namespace, originating project, affected decision and any prior qualified gap, response or claim IDs
- Question, competing hypotheses, predictions and falsifiers
- Model version, equations, system boundary, units and assumptions
- Partition, aggregation rule, time horizon and intended range of validity
- Compared representations, permitted information, primary cost metric and hard resource limits
- Integration settings, event order and observation schedule
- Observable channels, hidden states and information available to the controller
- Input sources, reading level, licenses, revisions and SHA-256 hashes
- Inclusion and exclusion rules, calibration set and held-out set
- Parameter ranges, correlations, missing data and provenance labels
- Commands, environment, random seeds or deterministic designation
- Independent comparator, metrics, tolerance units and acceptance thresholds
- Expected failures, numerical convergence checks and stop conditions
- Trigger for a gap report, diagnostic controls, known duplicates and cases that must stay local
- Frozen protocol revision, UTC timestamp and SHA-256 digest of the archived bytes

## Separate result record

- Protocol ID and immutable source snapshot
- Output paths, hashes, logs, exit status and failed cases
- Conservation residuals, time refinement and scale comparison where applicable
- Measured or computed results with uncertainty and units
- Independent comparison and deviations from protocol
- Decision, scope, unresolved questions and next action
- Review evidence and correction history

## If a question remains

Copy this section into a separate record linked to the original result. Preserve the frozen protocol. Use the [research interface](RESEARCH_INTERFACE.md) for identity and lifecycle. Quantitative triage uses [snapshot draft 1 revision 2](spec/feedback/gap-v1.schema.json). A missing recipient keeps the question local.

| Field | Fill in |
|---|---|
| Identity | Origin, local ID, date, owner, category and affected decision |
| Source | Run and manifest digest or a versioned derivation, minimum reproducible case and known limitations |
| Comparison | Allowed information, expected and obtained values, units, metric, uncertainty and original criterion |
| Alternatives | At least two explanations, separating controls, checks already attempted and their outcomes |
| Prior work | Existing records inspected, duplicate or related IDs and the remaining difference |
| Question | One answerable request, suggested expertise and why it fits |
| Closure | Observation, construction or exclusion that would settle the question, plus a negative control |
| Disclosure | Evidence approved for sharing, omitted fields and consequences of omission |

## Response and verification record

Record the original question ID, proposal revision and author, source evidence, changed assumptions, supported regimes and prediction. Give each check its own ID and include its input hashes, commands or derivation, control results, uncertainty, costs and failed attempts. Record the reviewer's name, decision, rationale and date, applicable scope, prior decision being superseded and downstream conclusions to revisit. A different question needs a linked protocol.
