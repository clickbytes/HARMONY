# From the original milestones to the task graph

**G00.01 · review pending · graph `0.2-proposed`**

[Baseline and test evidence](../research/baseline.md) · [Original milestones](ROADMAP.md) · [Task graph](../research/graph-plan.json) · [Development path](DEVELOPMENT_PATH.md)

The [original roadmap](ROADMAP.md) supplies the acceptance checks. The graph supersedes its ordering for task selection. The change from `d787d48d7c0f656a07cf613f056a0eb1e09d1561` to `b4123c6abd8fa2eb746b839aa903013ecef026f1` added a title and coordination notes to that document while retaining the milestones. This mapping changes no acceptance condition, dependency or [hypothesis](../HYPOTHESIS.md).

## First development sequence

Use the graph to decide readiness. The rows below describe deliverables that can overlap once their actual dependencies pass review.

| Step | Work and evidence needed to advance |
|---|---|
| 1. Protect the reference | After G00.01 acceptance, prioritize G01.01 for the numerical failures. G00.02 can reconcile the installed operating rules and G00.03 can inventory just the sources needed for the first examples. G00.04 follows G00.02 and covers ledger and validation gaps. |
| 2. Run one case outside the checkout | G01.02 needs G01.01 and G00.02. G01.03 then supplies validate, run and verify. G01.04 compares the exchange and heat interpretations. A second consumer must be able to reproduce the result and detect a damaged run. |
| 3. Make the inputs explicit | G02.01 can start once G00.02, G00.03 and G01.02 pass. G02.02–G02.05 supply sources, a small SDK, reference decoders and dependency resolution. Start with quantities such as thermal capacity and diffusion time. G02.06 and G02.07 check SEED-G and MATTER interchange. Keep measured inputs distinct from computed outputs. |
| 4. Test representation and missing information | G03.01–G03.06 exercise independent model families. The local gap record in G04.01 can begin after G01.03, G00.04 and G02.01. G04.02–G04.04 culminate in an independently reviewed replay of the hidden preparation. G04.05 traces affected consumers. |
| 5. Test physical transfer | G05.01–G05.04 separate scale loss from solver error and cost. G06.01–G06.04 establish physical chemistry and transport checks. At G06.05, freeze one transport implementation for an electrolyte slab and a nonliving semipermeable compartment. Give each its own geometry, parameter sources and independent reference. Include an invalid regime and retain any failed transfer. |
| 6. Expose reviewed results | G12.01 gives the application a read-only view of runs and limitations. G13.01 and G13.02 cover reproducible distribution and independent release review. The domain studies remain separate. |

The scientific question at step 5 is whether one law with unchanged meaning predicts both observables within their respective error budgets. This is a bounded test on the way to more complex chemistry. Claims about living systems or a universal generator require separate evidence. Computational optimization in G11 and coordination through LINKZ in G12.02 remain optional. A shared submodule alone supplies no evidence for adopting a scientific dependency.

## Reconciliation of each original milestone

### First executable

| Original work | Tasks | Controls to retain |
|---|---|---|
| Numerical precondition | G01.01 | Preserve the public function and fixed example. Check each stock against a high-precision reference, including the [four observed failures](../research/baseline.md#numerical-findings). Document or reject unsupported ranges. |
| 1. Formats and strict reader | G01.02 | Preserve draft inputs. Reject malformed, missing or duplicate fields, nonfinite sums, incompatible units and unsupported domains. Specify versioned result and failure records. |
| 2. Shared validation and trace | G01.02, G01.03 | Use the same library as the binary. Separate parseable output from diagnostics and distinguish invalid inputs from a failed calculation. |
| 3. Atomic capture | G01.03 | Preserve input bytes, hashes, solver, units and status. Detect interrupted or altered runs and leave earlier outputs untouched. |
| 4. Independent consumers | G01.03, G01.04 | Run from two unrelated directories. Compare to the rounded example and the independent temperature law with adapter inputs. Keep a replay and a deliberate failure. These interpretations count as one mathematical family. |

### Models, cost and applications

| Original milestone | Tasks | Controls to retain |
|---|---|---|
| Scheduled events | G03.03 | Record a rate switch between samples. Compare two analytical intervals and an unchanged-rate split. |
| Small networks | G03.01, G03.02 | Check shared state, signed fluxes, the pair limit, a broken balance, refinement and convergence failures. |
| Transport between regions | G03.02 | Check all three local trajectories and integrated external inflow. |
| Mechanical oscillation | G03.04, G03.06 | Compare position, velocity, phase and energy over several periods with refinement. |
| Electrical network | G03.04, G03.06 | Check source current, both series voltage drops, power and a reversed sign independently of storage models. |
| Cost and resolution limits | G03.05, G05.03, G11.01 | Exercise preflight and mid-run stops. Keep partial state, reason, estimates and full actual cost at equal error. Profiling is an extension. |
| Independent event model | G03.03, G03.06 | Compare both simultaneous orders, final counts and rejected arrivals in the capacity-one queue. |
| Scale comparison | G04.04, G05.01, G05.02, G05.03 | Check equal-rate success and unequal-rate exclusion. Separate projected observables and conserved totals from refinement and coupling error. |
| Observation and inference | G04.03, G04.04 | Retain PRISM, TRUTH and ASAP examples. Test hidden-state access and aggregation order. |
| Domain integration | G12.01, G06.03, G06.05, G07.01 | Preserve synthetic viewer import, independent consumers and the domain-owned adapter with work and charge controls. |
| Search and control | G05.03, G07.02, G11.03 | Compare limited with exhaustive small searches. Retain fixed, adaptive and learned policy comparisons at equal information and cost, including ties and failures. |

### Research feedback, learning and release

| Original milestone | Tasks | Controls to retain |
|---|---|---|
| Manual study | G04.01, G04.04 | Reproduce the bound independently, separate the changed-input question and keep numerical defects local. |
| Local records | G04.01, G04.03 | Link the minimal case to immutable results. Check digests, units, qualified identity and event transitions. |
| Routing and export | G00.03, G04.02 | Check scope, duplicates, unmatched and denied cases. Keep redacted packages offline. GERG remains immutable and excluded from work routes. |
| Replay and review | G04.01, G04.04, G04.05 | Preserve failed proposals, original tolerances, bounded exclusions, reopening and impact on affected consumers. |
| Cross-project trial | G12.04 | Freeze H4 assignments and equal budgets with consenting participants. Require independent adjudication, false closures, missed cases, overhead and null results. G14 participation requires separate authority. |
| Research assistant | G12.03, G12.04 | Compare with manual triage on unseen cases and disclose review effort. The user controls sharing. |
| Surrogates, active learning and control | Partial overlap with G05.03, G07.02, G11.01 | Retain family or specimen splits, boundary errors, direct replay of finalists, random and fixed schedules, failed queries, controller baselines, sensing, reset and switching costs. The graph has no dedicated general learning gate. |
| Release evidence | G13.01, G13.02, G11.01 | Preserve offline builds, exact commands, supported versions, independent consumer, failure cases, migration, changelog, license, package contents and performance at matched error. |

## Decisions to preserve or review

- **Authority and layout.** The installed local [agent rules](../AGENTS.md) and [handoff](AGENT_HANDOFF.md) govern work here. The original adoption instructions in sections 7–8 of the [master plan](MASTER_GRAPH_PLAN.md) describe an earlier snapshot. Use `tools/graph_plan.py` from the root with `research/task-state.json`. Keep the library in `src/` and the example in `examples/`. Proposed crate paths describe future responsibilities. Splitting the package would require a separate justification.
- **Record versions.** Preserve `harmony.scenario/1-draft`, `closed_pair/1` and `harmony.capabilities/1-draft`. The [research interface](RESEARCH_INTERFACE.md#snapshot-and-compatibility) explicitly supersedes `harmony.gap/1-draft` with `harmony.gap/1-draft.2`. Keep older records intact and require missing context before migration. The [run manifest](MODEL_CONTRACT.md#proposed-file-contract) remains a proposal.
- **Meaning of success.** G04.04 must keep the original [0.01 mol point prediction](GAP_EXAMPLE.md) and information restriction. An interval can document a bounded exclusion. Measuring the split defines a linked question. Neither establishes the original point prediction.
- **Release scope.** G04.05 is the only other core task outside G13.02's transitive prerequisites. The R2 endpoint is G04.04. Decide in review whether tracing consumers after a withdrawal must gate the first release or remain separately tracked. The graph is unchanged.
