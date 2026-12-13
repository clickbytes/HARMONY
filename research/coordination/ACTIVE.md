# Active engine extension

Graph `engine-1` builds on [the 84 base tasks](../graph-plan.json). The active graph has 85 tasks and 168 edges. The following table covers the addition only.

| Task | Prerequisites | Approved implementation outputs |
|---|---|---|
| G15.01 Dispatch a network through the main CLI | G01.03, G03.02 | `src/bin/harmony.rs`, `tests/cli_network.rs`, `docs/NETWORK_CLI.md` |

At 32 steps/s compare all 31 observations of pair and ramp against both independent references. Require at most 5e-10 mol absolute error per stock and internal transfer and every original network gate. Preserve exchange and thermal replay. Reject unknown formats.

Stop on ambiguous dispatch, changed pair output, missing oracle or changed numerical limits.

[Dependency diagram](active.mmd) · [Scope decision](../reviews/G15.01-scope.md) · [Network guide](../../docs/NETWORK_CLI.md) · [Run log](../iterations/2026-12-13-G15.01.md)

Use `python -B tools/engine_plan.py --active` for the full graph with planned baseline statuses. Use `--next` to see the reviewed dispositions and pending proposals. [Preflight](../../tools/preflight.py) replays both histories together.
