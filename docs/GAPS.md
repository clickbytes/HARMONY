# From a simulation gap to a research decision

[Home](../README.md) · [Worked investigation](GAP_EXAMPLE.md) · [Hypotheses](../HYPOTHESIS.md) · [Proposed CLI](CLI.md#research-commands)

**Proposed workflow.** A gap is a documented limit on answering a particular question. It names the decision at risk, the evidence for the limit and a test that could settle it. A human can use this workflow today with files. HARMONY has no automated detector, registry, router or issue publisher.

## Keep three outcomes separate

| Record | Question | Example |
|---|---|---|
| Run | Did the computation execute correctly? | The solver finished and preserved the balance. |
| Comparison | Did the observable meet the declared criterion? | The coarse prediction exceeded the error allowance. |
| Gap | What prevents a supported decision? | Two initial preparations look identical to the coarse model. |

A successful run can expose a research gap. A software crash can prevent a comparison altogether. Neither result determines whether a scientific hypothesis is true.

## Before referring a question

1. **Identify the affected decision.** Record the target, units, range of preparations, observable, time window, metric, reference, threshold and resource limits from the original protocol. If no criterion existed, label the observation exploratory. Freeze a prospective test before evaluating a proposed fix.
2. **Reproduce and reduce.** Capture the original evidence, versions and command. Construct the smallest example that preserves the discrepancy. Link both cases. If reproduction fails, retain the attempt and identify what is missing.
3. **Rule out ordinary errors.** Check input identity, units, signs, timestamps, initial and boundary conditions, data joins, machine precision and missing values. Check solver convergence separately from spatial refinement. Recompute at least one result without calling the production solver.
4. **Check the reference.** Match observations to the same quantity and preparation. Inspect calibration leakage, instrument uncertainty, sampling and shared sources. A more expensive calculation may also be wrong.
5. **Compare explanations.** List at least two plausible causes and the observation or control that separates them. If a local bug explains the symptom, keep it in engineering triage and add a regression case. The [extreme input failures](AUDIT.md#counterexamples) are an example.
6. **Search before opening.** Check previous gaps and the receiving project's records by observable, model revision, preparation, unit, metric and test. Link a duplicate to its earlier record and preserve the new evidence. Two matching labels alone do not prove equivalence.

A gap may block a target decision, limit a particular regime or be an advisory issue. The severity refers to that decision. An unrelated experiment can proceed when its inputs and validity do not depend on the unresolved question.

## Classification and routing

Choose one primary category for the next discriminating check. Separate multiple independent questions into linked records. Candidate projects are suggestions derived from [inspected sources](../REFERENCES.md). They have no automatic responsibilities.

| Category | Ask first | Candidate expertise |
|---|---|---|
| `representation` | Can the model express the missing state, context or dependency? | MATTER, SEED-G |
| `knowledge` | Which value or law lacks evidence in this regime? | Domain owner, MATTER |
| `scale` | Which information disappears on aggregation or reconstruction? | FRACTALS, origins-of-organization |
| `identifiability` | Can two distinct explanations give the same allowed observations? | PRISM |
| `observation` | Would sampling, aperture, aggregation or calibration explain the discrepancy? | ASAP, TRUTH |
| `numerical` | Does the error survive precision, convergence and independent arithmetic checks? | HARMONY first |
| `computational` | Can we meet the same criterion with less time, memory or data movement? | NOVA-X, NOVA, MOSAIC |
| `physical` | Is there an uncounted transfer, invalid constitutive law or domain violation? | Domain owner, HARMONY |
| `validation` | What independent observation or implementation could disconfirm the result? | TRUTH, domain reviewer |

Read the local [capability directory](spec/feedback/capabilities.json) for possible matches. Filter by category, check the project scope and source revision, then choose a primary recipient and optional advisers. If none fits, retain the question locally. Consult the [ecosystem map](ECOSYSTEM_MAP.md) for provisional source roles. GERG is a historical reference only: never suggest it as a primary recipient or adviser, assign work to it, or mutate it. The directory describes HARMONY's assessment of possible expertise. It does not declare support by another team.

For the [triaged example](spec/feedback/gap-0001.json), the primary category is `scale`. FRACTALS can assess the projection. PRISM can advise on a later measurement, and SEED-G can check dependency leakage. Advisers may cover a different category when their specific role is recorded. Keep the primary question narrow enough to admit one decision.

## A useful request

> Under **these conditions**, the **specified model** produces **this observation**, while the **independent reference** implies **this difference**. We have checked **these alternatives**. Can you provide **one missing quantity, derivation, counterexample or measurement design** that would meet or rule out **this criterion**?

Include a minimal reproducible input, reference output and uncertainty, the exact versioned question and the reason it matters. For a live computational case, attach the protocol, source revision or snapshot, input and output digests, environment, seed if applicable, and diagnostic logs. For an analytical obstruction, attach the assumptions and derivation. If a required artifact cannot be shared, give a synthetic reproduction and state which claims it cannot settle.

## Record lifecycle

The [research interface](RESEARCH_INTERFACE.md#lifecycle) defines the allowed transitions. Reserve a qualified ID when opening a case. Keep the triage snapshot unchanged and append proposals, checks and decisions as new records. If an attempted remedy fails, retain the attempt and return to triage. If a counterexample independently establishes that the requested model class cannot work, refer that bounded conclusion for review.

An unmatched quantitative question stays local with a null primary recipient, no advisers and local-only disclosure. A purely qualitative question stays in the manual record until the comparison is defined. Never invent missing values to satisfy a schema.

## Exchange between repositories

A proposed workspace can keep two projects' records with the same local ID without merging them.

```text
workspace/
  capabilities.json
  research/
    HARMONY/GAP-0001/
      report.json
      evidence/
      events/
      proposals/
      checks/
    AMPERES/GAP-0001/
  example/
    HARMONY/GAP-0001/
  outgoing/
  incoming/
```

The outer directory is the user-selected workspace. The next level selects a namespace. A local package may contain only approved evidence. Follow the [exchange and replay procedure](RESEARCH_INTERFACE.md#local-exchange-and-replay) before using a response. Each project retains authority over its own claims.

## Automation and AI

Rules can flag a discrepancy, find likely duplicates and check completeness. A model may rank possible causes, suggest relevant projects, draft a question or propose a low-cost discriminating observation. Preserve its sources, model revision, input boundaries and uncertainty. Keep held-out answers and hidden simulation state away from the assistant when they would invalidate a test.

The investigator owns the question. A separate calculation or observation supplies verification. An independent reviewer owns closure. Test whether assistance improves these decisions under [H4](../HYPOTHESIS.md#h4--research-feedback). Count false leads and premature closures alongside successes.
