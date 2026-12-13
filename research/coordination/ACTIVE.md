# Active engine extension

Graph `engine-3` builds on [the 84 base tasks](../graph-plan.json). The active graph has 87 tasks and 173 edges. The following table covers the additions only.

| Task | Prerequisites | Approved implementation outputs |
|---|---|---|
| [G15.01](../iterations/2026-12-13-G15.01.md) Dispatch a network through the main CLI | G01.03, G03.02 | `src/bin/harmony.rs`, `tests/cli_network.rs`, `docs/NETWORK_CLI.md` |
| [G15.02](../iterations/2026-12-13-G15.02.md) Run a composed scenario with one transfer ledger | G15.01, G03.01 | `src/runner/composition.rs`, `tests/cli_composition.rs`, `src/bin/harmony.rs`, `docs/COMPOSITION_CLI.md` |
| [G15.03](../iterations/2026-12-13-G15.03.md) Show each decoder premise | G15.01, G02.06, G10.02 | `src/runner/lineage.rs`, `tests/cli_lineage.rs`, `src/bin/harmony.rs`, `docs/LINEAGE_CLI.md` |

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

[Dependency diagram](active.mmd) · [Engine roadmap](../../ROADMAP.md)

Use `python -B tools/engine_plan.py --active` for the full graph with planned baseline statuses. Use `--next` for the reviewed dispositions and pending proposals. [Preflight](../../tools/preflight.py) replays the histories together.
