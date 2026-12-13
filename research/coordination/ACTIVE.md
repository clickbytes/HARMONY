# Active engine extension

Graph `engine-8` builds on [the 84 base tasks](../graph-plan.json). The active graph has 92 tasks and 187 edges. The following table covers the additions only.

| Task | Prerequisites | Approved implementation outputs |
|---|---|---|
| [G15.01](../iterations/2026-12-13-G15.01.md) Dispatch a network through the main CLI | G01.03, G03.02 | `src/bin/harmony.rs`, `tests/cli_network.rs`, `docs/NETWORK_CLI.md` |
| [G15.02](../iterations/2026-12-13-G15.02.md) Run a composed scenario with one transfer ledger | G15.01, G03.01 | `src/runner/composition.rs`, `tests/cli_composition.rs`, `src/bin/harmony.rs`, `docs/COMPOSITION_CLI.md` |
| [G15.03](../iterations/2026-12-13-G15.03.md) Show each decoder premise | G15.01, G02.06, G10.02 | `src/runner/lineage.rs`, `tests/cli_lineage.rs`, `src/bin/harmony.rs`, `docs/LINEAGE_CLI.md` |
| [G15.05](../iterations/2026-12-13-G15.05.md) Expose a failed accuracy test despite conservation | G15.01, G04.01 | `src/runner/diagnostics.rs`, `tests/cli_diagnostics.rs`, `src/bin/harmony.rs`, `docs/DIAGNOSTICS_CLI.md` |
| [G15.04](../iterations/2026-12-13-G15.04.md) Edit and replay one workbench scenario | G15.02, G15.03, G12.01 | `apps/workbench/session.py`, `apps/workbench/desktop.py`, `apps/workbench/README.md`, `tests/workbench/check.py`, `tests/workbench/desktop.py` |
| [G15.06](../iterations/2026-12-13-G15.06.md) Replay a nonliving compartment with hidden history | G15.02, G15.05, G06.05, G08.01 | `src/bin/harmony.rs`, `src/runner/history.rs`, `tests/cli_history.rs`, `tests/engine_transport/replay.py`, `research/results/engine-transport.md` |
| [G15.07](../iterations/2026-12-13-G15.07.md) Challenge transfer without refitting | G15.06, G04.03 | `research/experiments/engine-transfer/protocol.md`, `research/experiments/engine-transfer/cases.json`, `research/experiments/engine-transfer/score.py`, `research/experiments/engine-transfer/scores.json`, `research/results/engine-transfer.md` |
| [G15.08](../iterations/2026-12-13-G15.08.md) Compare cost at matched accuracy | G15.04, G15.07, G11.01 | `research/benchmarks/engine/profile.py`, `research/benchmarks/engine/trials.jsonl`, `research/results/engine-performance.md` |

## G15.01 acceptance

At 32 steps/s compare all 31 observations of pair and ramp against both independent references. Require at most 5e-10 mol absolute error per stock and internal transfer and every original network gate. Preserve exchange and thermal replay. Reject unknown formats.

Stop on ambiguous dispatch, changed pair output, missing oracle or changed numerical limits.

[Scope decision](../reviews/G15.01-scope.md)

## G15.02 acceptance

Replay all 93 archived sample checks at their original tolerances. The extra 0.3 mol over 30 s must appear exactly once. Detect a duplicated transfer.

Stop on a ledger discrepancy, negative stock or changed fixture.

[Scope decision](../reviews/G15.02-scope.md)

## G15.03 acceptance

Account for every dependency of one reference decoder and one SEED-G example. Remove a required premise and require an explicit unresolved output. Detect target leakage.

Stop if provenance is missing, a candidate enters the reference path or an unknown value is substituted.

[Scope decision](../reviews/G15.03-scope.md)

## G15.05 acceptance

At 32 steps/s retain the high-rate failure above 5e-10 mol and passing balance within 2e-12 mol. Mark an absent reference unknown. Pass both original controls.

Stop on a false pass or an automatic gap closure. A solver change needs a separate protocol.

[Scope decision](../reviews/G15.05-scope.md)

## G15.04 acceptance

Round-trip one valid edit through the CLI with identical scenario identity and sampled values. Reject invalid units and tampered results while preserving the original run.

Stop on hidden parameter changes, evidence mutation or network dependency.

[Scope decision](../reviews/G15.04-scope.md)

## G15.06 acceptance

Replay two preparations with a shared observable. Preserve the controls, units and tolerances accepted under G08.01. Detect carry-over or report unidentifiability.

Wait for G08.01 evidence. Stop before any inference of biological organization.

[Scope decision](../reviews/G15.06-scope.md)

## G15.07 acceptance

Score every assigned case against independent evidence. Report transfer, bounded failure or inconclusive evidence. Include a deliberately invalid regime and require refusal.

Stop on test leakage, post-hoc refitting or an unreviewed domain change.

[Scope decision](../reviews/G15.07-scope.md)

## G15.08 acceptance

Include input preparation, execution, transfer, validation, failures and peak memory. Require matched error and identical refusal decisions. Retain the reference on a tie.

Stop if no supported workload remains, accuracy differs or the budget expires.

[Scope decision](../reviews/G15.08-scope.md)

[Dependency diagram](active.mmd) · [Engine roadmap](../../ROADMAP.md)

Use `python -B tools/engine_plan.py --active` for the full graph with planned baseline statuses. Use `--next` for the reviewed dispositions and pending proposals. [Preflight](../../tools/preflight.py) replays the histories together.
