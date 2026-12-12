# Agent handoff — start here

**Task of the next session:** continue the HARMONY roadmap adopted on 2026-12-12. This is a local framework-building project with demand-driven cross-project scientific research, not a claim that the universe has been decoded. No conversation history is required.

## Why this project exists

The canonical strategic reading is [VISION](VISION.md), [DEVELOPMENT_PATH](DEVELOPMENT_PATH.md) and [DIR-0001](../research/decisions/DIR-0001.md). HARMONY should be developed through small working decoder-to-execution-to-validation slices. Do not wait for SEED to solve fundamental physics, and do not assume project names define module ownership. Established external science, existing local evidence, independent tests and alternative providers coexist in the library. Every simulation gap should be classified before turning it into research. An inability to predict is a valid bounded result. The application and SDK should remain useful even if no universal generator is discovered.

The lab's research programs were created around different questions and often overlap. Build a reusable execution layer, SDK and versioned knowledge library; use actual simulation needs to determine which laws, parameters, representations, evidence and scale bridges are missing. Reuse verified external science as well as local research. Let independent research programs supply evidence and candidate artifacts, then independently replay the original scenario. Their names and boundaries are provisional, not the software module architecture. Do not reorganize them before evidence warrants it.

The long-term question is whether a compact set of physically adequate, general interaction rules can describe or predict more phenomena across regimes. Do not assume one true generator, one scalar SEED, exact microstate recovery, or automatic emergence. Known physics runs regardless of alternative generator results. Biology, AMPERES materials design, nuclear/astro and observations are independent tests. Use effective domain models and existing solvers when necessary; track which information was imported.

## Cold start and first task

1. Read [AGENTS](../AGENTS.md), [README](../README.md), [STATUS](../STATUS.md), [HYPOTHESIS](../HYPOTHESIS.md) and this handoff. Inspect `git status --short`, `git rev-parse HEAD`, branch and pending local work. No reset or overwrite. The historical inspected baseline is `d787d48d7c0f656a07cf613f056a0eb1e09d1561`; current HEAD will differ after adoption.
2. Run the exact commands below from the root and record results. If a toolchain is missing, record the blocker, not a passed result.

```sh
python tools/graph_plan.py --validate
python -m unittest discover -s tools -p 'test_graph_plan.py' -v
python tools/graph_plan.py --state research/task-state.json --ready
python tools/graph_plan.py --state research/task-state.json --packet G00.01
cargo test --locked --offline
cargo run --locked --offline --example exchange
```

3. Read [AUDIT](AUDIT.md), [original roadmap](ROADMAP.md), [migration draft](MIGRATION.md), [master plan](MASTER_GRAPH_PLAN.md) relevant sections and the G00.01 packet. Inspect Cargo/source/tests and exact licence status. Write `research/baseline.md` with actual environment, exact SHA, commands, exit codes, findings, old-to-new milestones and any conflicts. Update migration map only with verified facts.
4. Stop at review/disposition or precise blocker; do not mark accepted merely because docs exist. No upstream mutation, new solver, GUI, GPU, speculative model or mass repo rewrite in G00.01. If independently reviewed and accepted under the protocol, next eligible local tasks are G00.02 (governance), G00.03 (inventory) and G01.01 (numerical repair). Verify actual artifacts and permissions before relying on statuses.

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

The canonical plan is `research/graph-plan.json`; the full supplied Markdown snapshot is `docs/MASTER_GRAPH_PLAN.md` (historical proposal wording retained). `research/graph.mmd` is generated from JSON. When changing the plan, record the decision and new revision, regenerate views, migrate state explicitly and preserve original IDs/evidence. `research/task-state.json` is a reviewed-disposition snapshot; not a substitute for evidence, independent reviewer or external authorization. The current helper is read-only.

Report task ID, graph and commit revision, actual changed files, commands/exit codes, artifact hashes, independent references, numerical/physical status, what failed or is unknown, resources, next ready task and blocker. A negative scientific result can resolve a question without granting a supported capability. Never claim background execution. No automatic upstream changes or merges. GERG is immutable, including issues and PRs. Owner authorization is required for external mutation; when absent, produce local request packets only.

## Strategic source selection

Use [ECOSYSTEM_MAP](ECOSYSTEM_MAP.md) to identify candidate knowledge owners and [RESEARCH_STRATEGY](RESEARCH_STRATEGY.md) to choose tests; check exact revisions and native rules before importing anything. [APPLICATION](APPLICATION.md) is the intended product, not an instruction to implement the UI now. The routing directory now includes more candidate projects but no confirmed integrations. GERG is excluded from active routing. This update did not close G00.01 or amend the graph; next agent must perform the actual baseline reconciliation.
