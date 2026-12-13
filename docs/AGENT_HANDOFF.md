# Agent handoff — start here

**Task of the next session:** continue the HARMONY roadmap adopted on 2026-12-12. This is a local framework-building project with demand-driven cross-project scientific research, not a claim that the universe has been decoded. No conversation history is required.

## Why this project exists

The canonical strategic reading is [VISION](VISION.md), [DEVELOPMENT_PATH](DEVELOPMENT_PATH.md) and [DIR-0001](../research/decisions/DIR-0001.md). HARMONY should be developed through small working decoder-to-execution-to-validation slices. Do not wait for SEED to solve fundamental physics, and do not assume project names define module ownership. Established external science, existing local evidence, independent tests and alternative providers coexist in the library. Every simulation gap should be classified before turning it into research. An inability to predict is a valid bounded result. The application and SDK should remain useful even if no universal generator is discovered.

The lab's research programs were created around different questions and often overlap. Build a reusable execution layer, SDK and versioned knowledge library; use actual simulation needs to determine which laws, parameters, representations, evidence and scale bridges are missing. Reuse verified external science as well as local research. Let independent research programs supply evidence and candidate artifacts, then independently replay the original scenario. Their names and boundaries are provisional, not the software module architecture. Do not reorganize them before evidence warrants it.

The long-term question is whether a compact set of physically adequate, general interaction rules can describe or predict more phenomena across regimes. Do not assume one true generator, one scalar SEED, exact microstate recovery, or automatic emergence. Known physics runs regardless of alternative generator results. Biology, AMPERES materials design, nuclear/astro and observations are independent tests. Use effective domain models and existing solvers when necessary; track which information was imported.

## Choosing context

1. **Coordinator.** Run the queue checks below once per revision. Use the [scope groups](ECOSYSTEM_PROTOCOL.md#local-preflight-and-source-comparison) and [assignment template](../ROADMAP.md#dispatch-one-task). Give each worker a base SHA, one question, named inputs, authority, controls and stop rule. Recheck mutable state, scope and leases before writing.
2. **CodeGraph.** Check for `.codegraph/` at the repository root. If absent, skip CodeGraph and use scoped searches. Only the user decides to index a new checkout. With an index, use `codegraph_explore` over MCP first for code questions. The CLI equivalent is `codegraph explore "path or symbol"`. Use `status`, `query`, `node`, `callers`, `callees`, `impact` and `affected` for narrower questions. Run `sync` only for an existing stale index. Keep indexes local.
3. **RTK.** Follow the host's shell instructions. On RTK-configured machines prefix commands with `rtk`, for example `rtk git status -sb` and `rtk cargo test --locked --offline`. Use `rtk proxy python -B tools/preflight.py --summary` for exact JSON. Preserve raw output and exit codes for replay. Tool savings estimates do not measure total model costs.
4. **MCL.** Use the [offline pilot](../research/interop/mcl.md) to compare handoffs. Only archived H7 replay requires the optional source. Keep model replies separate from verified evidence. A failed gate, unknown input or missing citation must survive summarization. Use [the routing trial](../research/coordination/README.md) for a small paired example. Record any new result, including a failed attempt, under the [evidence requirement](../research/mcl/README.md).

## Cold start and current queue

Use the [engine roadmap](../ROADMAP.md) for task selection, the assignment template and independent review. The live queue below takes precedence over dated examples.

1. Read [AGENTS](../AGENTS.md), [README](../README.md), [STATUS](../STATUS.md), [HYPOTHESIS](../HYPOTHESIS.md) and this handoff. Inspect `git status --short`, `git rev-parse HEAD`, branch and pending local work. No reset or overwrite. Record the actual HEAD with the assignment.
2. Run these queue checks from the root. Record commands, failures and missing tools. Use the repository's [test commands](#local-verification) for the corresponding work.

```sh
python tools/graph_plan.py --validate
python tools/graph_plan.py --state research/task-state.json --ready
python tools/graph_plan.py --state research/task-state.json --events research/task-events.jsonl --validate
python tools/preflight.py --summary
```

3. Check [current status](../STATUS.md), [task history](../research/LEDGER.md) and relevant reviews. The [original audit](AUDIT.md) and [baseline](../research/baseline.md) describe historical snapshots.
4. Select one task. Use `python tools/graph_plan.py --state research/task-state.json --packet TASK_ID` for base work. For engine work use `python -B tools/engine_plan.py --next` followed by `--packet G15.08` or another selected ID. For either path run `python tools/preflight.py TASK_ID --path FILE` for each output. Proposed steps need adoption before implementation. Verify prerequisite evidence, authority and existing leases. Record scope, protocol, input hashes, test budget and writer. Stop at independent review or an explicit blocker. Update events and state together only when a disposition is justified.

## Local verification

The coordinator owns the full integration replay. Record it once and share its evidence path. Each worker runs the checks for their scope. The independent reviewer replays controls. Use the locked dependencies and [handbook build environment](HANDBOOK_BUILD.md) for the full suite.

```sh
python -m unittest discover -s tools -p 'test_graph_plan.py' -v
python -m unittest discover -s tools -p 'test_preflight*.py' -v
python -B tools/check_submodules.py
python -B tools/mcl_pilot.py
python -B tools/mcl_evidence.py
python -m unittest discover -s tools
python tools/compare_consumers.py
cargo test --manifest-path crates/harmony-knowledge/Cargo.toml --locked --offline
cargo test --manifest-path crates/harmony-registry/Cargo.toml --locked --offline
cargo test --manifest-path crates/harmony-core/Cargo.toml --locked --offline
cargo test --manifest-path crates/harmony-composer/Cargo.toml --locked --offline
cargo test --manifest-path crates/harmony-solvers/Cargo.toml --locked --offline
cargo test --manifest-path crates/harmony-research/Cargo.toml --locked --offline
cargo test --manifest-path crates/harmony-observe/Cargo.toml --locked --offline
cargo test --manifest-path crates/harmony-runtime/Cargo.toml --locked --offline
cargo test --manifest-path tests/families/Cargo.toml --locked --offline
cargo test --manifest-path crates/harmony-runtime/budget/Cargo.toml --locked --offline
python -B -m unittest discover -s tests/seed_g -v
python -B -m unittest discover -s tests/matter -v
cargo test --manifest-path tests/matter/Cargo.toml --locked --offline
cargo test --manifest-path research/experiments/R-H1/Cargo.toml --locked --offline
python -B -m unittest discover -s research/handoffs -v
cargo test --manifest-path knowledge/scale/reduction-pair/Cargo.toml --offline --locked
cargo test --manifest-path sdk/scale_bridge/Cargo.toml --offline --locked
cargo test --manifest-path crates/harmony-coupling/Cargo.toml --offline --locked
cargo test --manifest-path knowledge/thermo/Cargo.toml --offline --locked
cargo test --manifest-path knowledge/models/chemistry/Cargo.toml --offline --locked
python -I -B tests/external/test_adapter.py -v
cargo test --manifest-path knowledge/models/transport/Cargo.toml --offline --locked
cargo test --manifest-path knowledge/models/electrochemistry/Cargo.toml --offline --locked
cargo test --manifest-path knowledge/closures/Cargo.toml --offline --locked
cargo test --manifest-path crates/harmony-composer/selection/Cargo.toml --offline --locked
cargo test --manifest-path knowledge/packages/transport/Cargo.toml --offline --locked
cargo test --manifest-path crates/harmony-research/impact/Cargo.toml --offline --locked
python -I -B apps/cockpit/report.py
python -I -B tests/cockpit/audit.py --published
cargo test --manifest-path applications/amperes/reference/Cargo.toml --offline --locked
cargo test --manifest-path applications/amperes/design/Cargo.toml --offline --locked
cargo test --manifest-path research/ecosystem/EI-AMPERES/Cargo.toml --offline --locked
cargo test --manifest-path knowledge/models/quantum/Cargo.toml --offline --locked
python -I -B research/seed-audit/audit.py
cargo test --manifest-path sdk/generator/Cargo.toml --offline --locked
cargo test --manifest-path adapters/high_energy/Cargo.toml --offline --locked
cargo test --manifest-path research/experiments/R-TIME/Cargo.toml --offline --locked
python -I -B research/ecosystem/EI-FUNDAMENTAL/decision.py
cargo test --manifest-path knowledge/models/gravity/Cargo.toml --offline --locked
cargo test --manifest-path backends/cpu/Cargo.toml --offline --locked
cargo test --manifest-path knowledge/decoders/reference/Cargo.toml --locked --offline
cargo test --locked --offline
cargo run --locked --offline --example exchange
```


Reproduce [the two gap diagnoses](../research/gaps/README.md) using the release builds and the separate Python checks. The task ledger governs the roadmap. The local gap histories record scientific and engineering limits. Acceptance in one does not confer closure in the other.

For the full local suite use Python 3.10+ and jsonschema (tested with 4.26.0). Run the SDK, registry and reference crates separately with their locked dependencies cached. The original [clean replay script](../research/evidence/integration-2026-12-12/clean_replay.py.txt) covers the earlier G00.01 through G02.04 snapshot only. Run [the resolver checks](../crates/harmony-registry/README.md#replay) as well. A change to a selected file can invalidate a result even when a formula is unchanged. Check the registry and its embedded digest before changing pinned sources.

## Required reading by task (lazy context)

| Task lane | Source |
|---|---|
| Numerical / CLI | [MODEL](MODEL.md), [AUDIT](AUDIT.md), [CLI](CLI.md), [MODEL_CONTRACT](MODEL_CONTRACT.md), [VALIDATION](VALIDATION.md) |
| Knowledge / SDK | [KNOWLEDGE_CONTRACT](KNOWLEDGE_CONTRACT.md), [SEED-G architecture](https://github.com/clickbytes/SEED-G/blob/c0584e7f0e127f667127c2bdbb1712d8582d86e6/docs/ARCHITECTURE.md), MATTER semantics |
| Coupling / scale | [MATHEMATICAL_FOUNDATION](MATHEMATICAL_FOUNDATION.md), [INTERACTIONS](INTERACTIONS.md), FRACTALS scale bridges |
| Gap and partner routing | [RESEARCH_INTERFACE](RESEARCH_INTERFACE.md), [GAP_EXAMPLE](GAP_EXAMPLE.md), [ECOSYSTEM_PROTOCOL](ECOSYSTEM_PROTOCOL.md), [REFERENCES](../REFERENCES.md), native recipient rules |
| Domain extensions | Master plan task packet, exact pinned domain records and independent sources |

Read only relevant graph nodes and upstream files; do not load all 84 packets for a small task. Global coordination reference: [clickbytes master research plan](https://github.com/clickbytes/clickbytes/blob/main/physics/MASTER_GRAPH_PLAN.md). Do not replace it or the upstream release conventions. Task DAG, physical graph, knowledge derivation graph and feedback graph are distinct.

## Outputs and handoff discipline

Include the [MCL evidence line](../research/mcl/README.md#finish-an-iteration) in the iteration report. Run `python -B tools/mcl_evidence.py --base BASE_SHA` with the full starting commit. A replay links the original record. An unrelated task needs only a short reason.

The canonical plan is `research/graph-plan.json`; the full supplied Markdown snapshot is `docs/MASTER_GRAPH_PLAN.md` (historical proposal wording retained). `research/graph.mmd` is generated from JSON. When changing the plan, record the decision and new revision, regenerate views, migrate state explicitly and preserve original IDs/evidence. `research/task-state.json` is a reviewed-disposition snapshot; not a substitute for evidence, independent reviewer or external authorization. The current helper is read-only.

The [engine-7 migration](../research/coordination/ACTIVE.md) adds G15.07. Its [state](../research/coordination/task-state-v7.json) and [events](../research/coordination/task-events-v7.jsonl) cover only this addition. Keep earlier records intact. Preflight combines all histories in memory. Review the [active packet](../research/coordination/adoption-v7.json), scope and all affected replays before extending the interface.

The [base G08.01 review](../research/reviews/G08.01.md) records synthetic transport only. G15.06 must reuse the [two distinct boundaries and controls](../research/experiments/R-COMPARTMENT/protocol.md).

Report task ID, graph and commit revision, actual changed files, commands/exit codes, artifact hashes, independent references, numerical/physical status, what failed or is unknown, resources, next ready task and blocker. A negative scientific result can resolve a question without granting a supported capability. Never claim background execution. No automatic upstream changes or merges. GERG is immutable, including issues and PRs. Owner authorization is required for external mutation; when absent, produce local request packets only.

## Strategic source selection

Use [ECOSYSTEM_MAP](ECOSYSTEM_MAP.md) to identify candidate knowledge owners and [RESEARCH_STRATEGY](RESEARCH_STRATEGY.md) to choose tests; check exact revisions and native rules before importing anything. [APPLICATION](APPLICATION.md) is the intended product, not an instruction to implement the UI now. The routing directory now includes more candidate projects but no confirmed integrations. GERG is excluded from active routing. This update did not close G00.01 or amend the graph; next agent must perform the actual baseline reconciliation.
