# HARMONY status — roadmap and direction adoption, 2026-12-12

## Actual baseline

- Pre-adoption main: `d787d48d7c0f656a07cf613f056a0eb1e09d1561`. Repository tree inspected through GitHub; no open PR at inspection.
- Existing code: Rust edition 2024, `src/exchange.rs`, `src/lib.rs`, fixed `examples/exchange.rs`, three Rust test functions. Closed reversible constant-rate pair only. No executable CLI, network solver, SDK, runtime composer, CUDA backend, working cross-repo router, installed submodules or cell/galaxy simulator in this snapshot.
- Numerical audit: finite input can overflow output or underflow a representable small stock. Preserve [AUDIT](docs/AUDIT.md) counterexamples. Fix or reject unsupported numeric domains before public scenario ingestion.
- Licence: no LICENSE file in the inspected pre-adoption tree. Do not import or distribute third-party material before terms and compatibility review.
- This change installs the roadmap and local graph tooling, not physical capabilities. Source code, Cargo files, original HYPOTHESIS and normative specs are unchanged.

## Plan baseline

| Scope | Accepted | Total |
|---|---:|---:|
| Core | 0 | 38 |
| Extension | 0 | 28 |
| Partner (conditional) | 0 | 18 |

84 tasks, 166 dependency edges. `research/task-state.json` starts with no accepted dispositions. This is not a percentage of known physics. Graph revision: `0.2-proposed` (original supplied identifier). No task is closed by installing the plan.

## Checked in the adoption preparation

The supplied graph and full master plan were compared by Git blob hash to their local source artifacts. Local staged repository layout: graph validation passed (84/166); 10/10 Python unit tests passed; generated Mermaid output matched the supplied graph byte-for-byte; only G00.01 was ready. These are structural checks, not scientific validation or CI results. Cargo is unavailable in the preparation environment; no Rust run/test is claimed. Next agent must rerun the checks on its actual checkout, run Cargo where available, and record command outputs/exit codes.

## Direction clarification

The prior roadmap adoption is at `0aec8d7a39cdc0edb249d8f716005cc941d267c9`. The new [direction decision](research/decisions/DIR-0001.md), [charter](docs/VISION.md), [development path](docs/DEVELOPMENT_PATH.md), [research strategy](docs/RESEARCH_STRATEGY.md), [product requirements](docs/APPLICATION.md) and [ecosystem map](docs/ECOSYSTEM_MAP.md) explain the intended framework without changing H1–H4 or any graph acceptance condition. The expanded candidate routing directory excludes GERG from active suggestions. Candidate references are not integrated models. No task is accepted by this clarification.

Rechecked the existing graph and test files against Git blob hashes: 84 nodes, 166 edges; all 10 Python graph tests passed again in the local copy; G00.01 remains the only ready task. These are structural checks. Cargo is not installed here and no physical simulation or independent scientific review was performed.

## Next bounded task

G00.01 — Baseline and repository reconciliation. Produce `research/baseline.md` and refine `docs/MIGRATION.md`; include actual HEAD, toolchains, license inventory, tests and a reviewed mapping of old milestones. Stop at reviewed disposition or explicit blocker. Only then consider G00.02, G00.03 and G01.01. No upstream writes are authorized by adoption. GERG is reference-only and must never be modified.

See [handoff](docs/AGENT_HANDOFF.md), [agent contract](AGENTS.md), and [master plan](docs/MASTER_GRAPH_PLAN.md).
