# HARMONY coordination study

[Engine roadmap](../../ROADMAP.md) · [Graph proposal](graph-plan.json) · [Trial specification](trial.json) · [First replies](first-answers.json) · [Review and measurements](../iterations/2026-12-13-engine-plan.md)

**Use the host for known decisions.** A coordinator can classify every current task with one local command. Spend model calls on the uncertainty that remains, such as whether a solver comparison supports a narrower claim. For several decisions with the same fields, a single table is worth testing. A single record gets no benefit here.

## Two queues with different meanings

| Question | Run from the repository root | Decision |
|---|---|---|
| Which tasks have matching scope? | `python -B tools/preflight.py --summary` | Read the live [state](../task-state.json) and verify each proposed path before assignment. |
| Which engine steps have accepted prerequisites? | `python -B tools/engine_plan.py --next` | Review a proposal. No implementation permission follows. |
| What evidence does one step need? | `python -B tools/engine_plan.py --packet G15.01` | Check the named sources, hashes, gates and stop rule. |
| Did the two readers agree with the key? | `python -B tools/handoff_trial.py` | Replay first answers locally, with no inference. |

The [canonical graph](../graph-plan.json) and its [review log](../task-events.jsonl) cover 84 tasks and 166 edges. The full proposal adds eight tasks and 21 edges. The [active extension](ACTIVE.md) includes 4 additions. Use `--active` for the 88-task baseline with 175 edges and `--export` for the 92-task proposal.

The [reader](../../tools/engine_plan.py) checks headers, sequence numbers, timestamps and task ownership before combining the histories in memory by UTC time. Ties follow graph revision order. One replay checks the combined snapshot using the original dependency, lease and review rules. The [first header](task-events.jsonl) pins the [original adoption](adoption.json). The [second header](task-events-v2.jsonl) pins the [migration](adoption-v2.json), including hashes of the prior adoption, events and state. Each revision has a separate scope decision. [Preflight](../../tools/preflight.py) uses the combined replay and grants no permission.

Starting with [engine-3](adoption-v3.json), each new task packet lists the frozen scientific inputs and the pre-change hashes of living files separately. The former are checked against the checkout. Compare the latter with the recorded baseline commit. A new task needs an explicit registration, approved output set, local state and ledger header, previous record hashes and an independent scope decision.

```mermaid
flowchart TD
    A["G15.01 · Network dispatch"] --> B["G15.02 · Composition"]
    A --> C["G15.03 · Decoder inputs"]
    A --> D["G15.05 · Failed checks"]
    B --> E["G15.04 · Workbench"]
    C --> E
    B --> F["G15.06 · Compartment replay"]
    D --> F
    X["G08.01 · Pending history model"] --> F
    F --> G["G15.07 · Held-out regime"]
    E --> H["G15.08 · Matched-cost comparison"]
    G --> H
```

This diagram omits already accepted prerequisites. The [machine-readable proposal](graph-plan.json) includes them. At the study revision the accepted **G01.03** CLI and **G03.02** network are separate. On the same ramp input the dedicated solver reaches 1.75 mol at 30 s. The CLI rejects the frame field. G15.01 asks for one compatible entry point and the original numerical controls. No solver rewrite is proposed.

After dispatch, the writer can take composition, provenance and diagnostics separately. A reviewer can examine the next reference while the writer works, provided they have independent inputs. The workbench needs composition and provenance. The compartment path also needs diagnostic controls and the pending G08.01 history model. Rejoin the branches only for an equal-accuracy cost comparison.

For a full inspection, redirect `python -B tools/engine_plan.py --export` to a new UTF-8 file and pass it to `python -B tools/graph_plan.py --graph FILE --validate` or `--mermaid`. The exported graph has planned baseline statuses. Never use its stateless ready list to assign work. [Adoption](../../docs/DEVELOPMENT_PATH.md#d-how-the-plan-changes) requires separate review, a ledger migration preserving historical checksums, regenerated views and reviewed local output mappings. The release gates and G12.02 → G12.03 → G12.04 remain separate.

## A low-cost assignment

1. **Check locally.** Read current HEAD, the ledger, the scope summary and competing leases. For an exact lookup, use the tool result directly. Preserve the full result locally and pass only its reference.
2. **Choose one decision.** Use the [five-line assignment](../../ROADMAP.md#dispatch-one-task). Give a writer only the relevant packet and input paths. Request another read-only investigation only for a named uncertainty. Use [CodeGraph and RTK](../../docs/AGENT_HANDOFF.md#choosing-context) under the host's rules.
3. **Keep one writer.** Freeze observable, units, controls, budget and stop condition. Avoid sending the full graph, repeating unchanged observations or retrying a failed case without a diagnosis.
4. **Review independently.** Check the diff, original evidence and at least one refusal. Return the failing example or a scoped disposition. Stop on stale input, scope drift or budget exhaustion. A compressed response cannot waive independent review.

## Did the handoff work?

**Two fresh GPT-6 Luna readers each correctly routed all 16 rows on their first reply.** Each reader saw one rendering and the same complete rule. Neither received tools, the answer key or the other reply. This was a small read-only technical review. One shared batch per arm cannot establish a population accuracy rate.

The [frozen trial](trial.json) lists six positions drawn from four public task states, including two repeats, and ten synthetic changes. The flags describe revision match, external ownership or authorization, dependency readiness and output scope. A null is unknown. A stale revision must stop before any lower-priority decision. Each row asks for a route. Even REVIEW grants no permission.

The control repeats field names in every JSON record. The MCL-style table moves them to a single header. The instruction, field order, facts, row order and return contract are constant. All 11 overlapping pairs were correct in both arms. These pairs check changes and invariance. They are not independent samples. No row incorrectly advanced to REVIEW.

| Reference encoding | Records, input + reply | Table, input + reply | Difference |
|---|---:|---:|---:|
| o200k_base | 476 + 43 = 519 | 338 + 43 = 381 | 138 fewer tokens (26.59%) |
| cl100k_base | 476 + 40 = 516 | 337 + 40 = 377 | 139 fewer tokens (26.94%) |

**The cost decision stays open.** With o200k_base, just 34 extra tokens of identical overhead per arm would lower the percentage below the proposed 25% threshold. We lack client envelopes, cache, reasoning, latency and independent review costs for these calls. We cannot infer billing savings. The stronger alternative for these deterministic routing rules is the local preflight with zero model calls.

A post-hoc prefix check counted only the input. It used the same instruction with the first 1, 2, 4, 8 or 16 rows. Under o200k_base the record/table pairs were 131/132, 154/146, 200/174, 292/229 and 476/338 tokens. Under cl100k_base the single-row comparison tied at 131. No additional reader trials ran on these prefixes.

### Reproduce the comparison

```sh
python -B tools/handoff_trial.py --show records
python -B tools/handoff_trial.py --show table
python -B tools/handoff_trial.py
python -B -m unittest discover -s tools -p 'test_engine_plan.py'
```

The [replay](../../tools/handoff_trial.py) rebuilds the exact UTF-8 requests from the frozen records, verifies both prompt hashes, checks a deterministic routing key, rejects malformed replies and scores both [first answers](first-answers.json). Default replay uses archived counts. An optional recount uses [tiktoken](https://github.com/openai/tiktoken) 0.12.0. With packages and encoding tables cached, run `uv run --no-project --offline --with tiktoken==0.12.0 python -B tools/handoff_trial.py --recount`. On an uncached machine tiktoken itself may fetch encoding tables. Use default replay for a strictly offline check.

## Research basis and remaining tests

| Evidence | Implication for HARMONY |
|---|---|
| [Kapoor et al., AI Agents That Matter](https://arxiv.org/abs/2407.01502) examine agent cost, reproducibility and inadequate holdouts. | Record accuracy, all attempts and total cost together. Keep a fresh transfer set separate. |
| [Liu et al., Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/) found sensitivity to information position in long inputs. | Move the decisive fact between early, middle and late positions in a follow-up. Two repeated rows here provide limited evidence. |
| [Cemri et al., Why Do Multi-Agent LLM Systems Fail?](https://arxiv.org/abs/2503.13657) distinguish system design, agent alignment and verification failures. | Score routing, reply format and evidence review separately. A syntactically valid reply may still advance the wrong task. |
| [Anthropic's workflow patterns](https://www.anthropic.com/engineering/building-effective-agents) and [multi-agent implementation report](https://www.anthropic.com/engineering/multi-agent-research-system) describe selective parallel work and token tradeoffs. | Keep one writer, split only independent questions and measure overhead. These engineering observations supply no HARMONY savings estimate. |
| [MCL S27 and S28](https://github.com/clickbytes/model-context-language/blob/ae08369681fa5c73a3a38e933371fa1dd8eba28e/results/input-gates.pl.md) found missed stop codes in short graph instructions and fewer calls when reviewing changed owner notes. | Keep the full rule. Compress repeated facts. Skip redundant interpretation and retain the mandatory final review. |
| [MCL H7 replay](../interop/mcl.md) found that fewer application tokens could coincide with more uncached input. | Separate message counts from client use. Preserve raw first replies and track retries. |

**Next experiment.** Reserve new cases before generating messages. Use different changes of source, task order, missing evidence and numeric thresholds. Compare a labeled English assignment, short keyed JSON, the table and deterministic checks where applicable. Rotate readers across different cases and keep each case unseen by that reader in the other arms. Stratify by difficulty and include a second model family. Record all scheduled jobs, failures, retries, tool results, cached and uncached input, output, review effort and elapsed time. Reject any false advancement. Keep the existing format unless every required decision is preserved and total tokens per correct job fall by at least 25% on the reserved comparison. [H4](../../HYPOTHESIS.md) requires its own separate controlled study.
