# HARMONY engine roadmap

**Goal** — Run a physical scenario through one interface, trace every input and reproduce the result or explain the refusal.

## Dispatch one task

The coordinator follows [AGENTS.md](AGENTS.md) and the [handoff](docs/AGENT_HANDOFF.md) on cold start. Record HEAD and pending work. Run from the repository root. Replace the example ID and file together.

```sh
python tools/graph_plan.py --validate
python tools/graph_plan.py --state research/task-state.json --ready
python tools/preflight.py --summary
python tools/graph_plan.py --state research/task-state.json --packet G13.01
python tools/preflight.py G13.01 --path docs/RELEASE.md
```

The [graph](research/graph-plan.json) defines the gate. The [state](research/task-state.json) replays the [events](research/task-events.jsonl). [Summary groups](docs/ECOSYSTEM_PROTOCOL.md#local-preflight-and-source-comparison) show scope only. Verify evidence, authority and leases. Repeat `--path` for every output. No command grants permission.

Send the packet ID and a short assignment. Workers read only the rules, packet and named inputs needed for their role.

```text
Task / role / base SHA / graph revision / deadline UTC
Question / decision affected / protocol path and digest
Read paths and sections / allowed files or READ ONLY
Control / observable, units and tolerance / stop rule
Return verdict + evidence path + failing case or next action
```

Use [current priorities](#current-priorities) to choose work, [coordination rules](#coordination-rules) for review and [the engine path](#proposed-engine-path) for planning. Keep detailed logs in the repository.

## Current priorities

Snapshot at [3be1df0](https://github.com/clickbytes/HARMONY/commit/3be1df082de978bdb56e75ec003f78c132c13dde). Recompute before dispatch. The [original milestones](docs/ROADMAP.md) and [iteration tree](docs/ITERATIONS.md) preserve earlier decisions.

| Priority | Assignment | Stop or advance |
|---|---|---|
| Core · G13.01 | Compare the [release rehearsal](research/reviews/G13.01-rehearsal.md) with the [software release requirements](docs/RELEASE.md). | Record missing owner licensing, notices and Windows CI evidence. Handbook approval covers documentation only. G13.02 waits for accepted prerequisites. |
| Engine · proposal | Reproduce the [three-compartment scenario](knowledge/models/networks/README.md) through the dedicated solver and the [main CLI](docs/CLI.md). | The solver runs it. The CLI rejects its format. Submit the first change below for review before coding. |
| Physics · G08.01 | Check whether two preparations with the same observation retain different histories. Start from [transport](research/ecosystem/EI-0002/README.md) and [observation](research/uncertainty.md). | Dependencies accepted. Missing [local scope](research/authority.json) blocks implementation. Propose the exact packet paths for review. |
| Other extensions | G09.01 covers isotope references. G11.02 and G11.03 need matched accuracy and measured cost. G12.02 covers exchange compatibility. | Select only for a concrete blocker. G12.03 automation depends on G12.02. Manual coordination works independently. |

## Coordination rules

1. **Coordinator.** Assign one writer and an independent reviewer. The coordinator may write. Reserve one question and one writer per repository in the [iteration log](research/iterations/). Follow the [lease rules](research/LEDGER.md) for longer work. Check competing reservations before editing. A second writer waits. A stale lease requires explicit closure.
2. **Researcher, optional and read-only.** Run in parallel only for a distinct uncertainty. Return the pinned source, applicable regime and counterexample. Keep partner requests [local](docs/ECOSYSTEM_PROTOCOL.md) without authorization. GERG is historical only.
3. **Writer.** Freeze the [protocol](docs/PROTOCOL.md), input hashes, controls, resource cap and failure criteria. Change only leased files. Save commands, exits, errors, cost and evidence. Stop on changed inputs, an overlapping edit, expired authority or budget exhaustion.
4. **Reviewer, read-only.** Check the exact diff and evidence independently. Replay a positive and a negative control. Report the first failing case or a scoped disposition. Recheck corrections against the original gate.
5. **Coordinator.** Recheck HEAD and leases. Record limitations and close the reservation. Update [events and state together](research/LEDGER.md) only for a justified disposition. Recompute readiness. Engineering acceptance leaves scientific claims separate.

**Token budget.** Use a small model for bounded checks. Send the assignment and named inputs. Aim for 100 words per return. Expand only for a specific decision. Send corrections as a diff plus the failed check. Retain one [iteration report](AGENTS.md#completion-and-handoff) with usage where available. Follow the [CodeGraph and RTK guidance](docs/AGENT_HANDOFF.md#choosing-context) and compare formats in the [offline MCL pilot](research/interop/mcl.md).

**Example review request** — G13.01, read-only, base `3be1df0`, graph `0.2-proposed`, five minutes. Compare the packet’s hosted CI gate with `docs/RELEASE.md` and `research/reviews/G13.01-rehearsal.md`. Distinguish the Windows rehearsal from handbook checks. Return one missing proof and its source. Stop without launching CI.

## Proposed engine path

[Review the graph and handoff experiment](research/coordination/README.md). Run `python -B tools/engine_plan.py --next`, then `python -B tools/engine_plan.py --packet G15.01`. [Adoption](docs/DEVELOPMENT_PATH.md#d-how-the-plan-changes) precedes implementation.

| Proposal | Change | Demonstration |
|---|---|---|
| G15.01 | Dispatch by scenario format | Route [ramp.json](knowledge/models/networks/ramp.json) through the main CLI to the existing solver. Replay the [network protocol](research/protocols/network.md), including ≤ 5 × 10⁻¹⁰ mol per stock and transfer at 32 steps/s against both references. Preserve both closed-pair fixtures. Reject unknown formats. |
| G15.02 | Compose scenarios | Reproduce [metered exchange](docs/COMPOSITION.md) without counting a transfer twice. |
| G15.03 | Trace decoder inputs | Show the [SEED-G premises](research/interop/seed-g.md) and supplied values. Withhold an incomplete derivation. |
| G15.04 | Build the workbench | Edit, run and replay one scenario against the same CLI output. |
| G15.05 | Diagnose failed checks | Detect [GAP-0002](research/gaps/README.md) even when total balance passes. Preserve the counterexample. |
| G15.06 | Extend physical chemistry | Reuse [passive transport](research/ecosystem/EI-0002/README.md) in a nonliving compartment. Detect passive carry-over. |
| G15.07 | Test generalization | Predict a held-out regime without refitting. Report invalid assumptions and failed transfers. |
| G15.08 | Optimize | Benchmark [full cost at matched error](docs/PERFORMANCE.md) against the CPU reference. Keep the simpler route if savings disappear. |
