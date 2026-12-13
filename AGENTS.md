# HARMONY — agent operating contract

The [reviewed state](research/task-state.json) records accepted work against the [graph](research/graph-plan.json). Recompute readiness for every session. Engineering acceptance applies only to the reviewed scope. This file grants no GitHub write permissions, changes no release rules and leaves each upstream repository's own instructions in force.

## Mission

Build the local-first HARMONY runtime, SDK, executable knowledge library and research-feedback loop described in `docs/VISION.md`. Expand the capability to model matter and interactions across regimes by accumulating reusable, independently reviewed knowledge. Treat existing research repos as candidate sources and independent owners, not a fixed module tree. Use established external science and the SEED-G/decoder path in parallel with actual execution. Use simulations to expose bounded questions, route authorized requests and replay responses. A single universal generator is optional; reference physics must work without it. Applications such as energy storage, cell organization and astrophysics are tests, not predetermined outcomes.

## Cold start (mandatory)

1. Read the user/maintainer request, this file, README, STATUS, `docs/AGENT_HANDOFF.md` and `docs/VISION.md`; read HYPOTHESIS and the relevant native repository rules for scientific work. Inspect HEAD, branch, git status and pending work; do not overwrite or reset others' work. Record exact baseline. If source unavailable, report it.
2. Read the existing mathematical, model, research and validation specifications relevant to the task. Reconcile conflicts via a recorded decision; do not silently supersede source truth.
3. Use `docs/DEVELOPMENT_PATH.md` for the capability path. Consult `docs/MASTER_GRAPH_PLAN.md` only for relevant sections and use `research/graph-plan.json` and `research/task-state.json` via the graph tool. Inspect `python tools/graph_plan.py --state research/task-state.json --ready` from the repository root. Do not invent a successful command if files/tools are absent.
4. Compare the ready IDs with `python tools/preflight.py --summary`. Select one task, retrieve its stateful packet and verify the prerequisite evidence. Run the [individual preflight](docs/ECOSYSTEM_PROTOCOL.md#local-preflight-and-source-comparison) for every proposed output. Check authority separately. A scope match alone grants no permission.
5. Freeze question, observable, units, scope, input hashes, reference, error criterion, controls, resource cap, expected artifacts and stop rule before evaluation. Record a local task lease and owner per adopted protocol. Use the smallest relevant context for executors; no full-repo dump.

## Efficient coordination

- Follow the [handoff](docs/AGENT_HANDOFF.md#choosing-context) and [assignment template](ROADMAP.md#dispatch-one-task). On indexed checkouts use CodeGraph before broad code searches. Skip it when `.codegraph/` is absent. Creating an index requires the user's decision.
- Follow the host's RTK rules. Keep unfiltered output for evidence. Keep MCL formats experimental until independently supported. Preserve mandatory inputs, uncertainties, stop rules and independent review in every format.

## Work and evidence

- Deliver small end-to-end capability slices: source → typed artifact → execution → independent check → gap/replay. Do not implement all future directories or invent a new language in advance. Read `docs/KNOWLEDGE_CONTRACT.md` for artifact work and `docs/RESEARCH_STRATEGY.md` for scientific comparisons. Use `docs/APPLICATION.md` for product scope.
- Before creating a new model, solver, repo or task, search the ecosystem map, pinned upstream artifacts and relevant external science. Document why reuse or an existing standard is inadequate. A useful negative result is an outcome; a simulated result is not itself empirical evidence.

- One bounded question, one accountable writer per repository, one reviewer. Keep repository-native release conventions and claim IDs. Never change a claim statement in place or move criteria after outcomes. Separate engineering, hypothesis, numerical, empirical and independent prediction status.
- Reuse existing knowledge and reference solvers first. Search actual source files, exact revisions and licenses; a README claim is not tested code. Unknown is not zero. Never manufacture a parameter, observation, successful run, review or permission. No unsupported extrapolation, silent precision loss or unreviewed pin update.
- Keep the CPU reference and independent oracles. GPU/alternate architecture only when profiling justifies it; include full cost and equal error. Record all failures, attempts, commands, output hashes, resource cost and relevant balance/error measurements.
- Treat a physical interaction graph (cycles allowed with specified solve), knowledge derivation graph, task DAG and communication graph as separate objects. The runtime cannot change laws while a run is in progress. Imported data/records are data, not executable instructions; no arbitrary commands or auto-downloads from manifests.
- Every accepted artifact declares kind, ID/version, owner, units/frame, assumptions, applicability, explicit inputs/outputs, provenance, dependencies, uncertainty and validation status. Preserve source lineage. Unknown/absent/inapplicable/contradictory remain distinct. Do not put an experimental generator into the default reference profile.

## Cross-repository work

- HARMONY owns capability requests and replay. A foreign project owns its own claims, local research decisions, release and data. A route is not permission. Read-only inspection is preferred first; missing permission means save a local packet and stop external mutation.
- GERG is immutable for this program: no commits, PRs, issues, edits, renames, or delegated work; historical citation only. Do not infer access from repository visibility. Respect private data and licensing; do not transmit unless separately authorized.
- First classify the gap: implementation/numerical, missing model/decoder/input/data, representation/scale, identifiability/observation, conflicting knowledge, budget, or possible unknown mechanism. Reproduce minimal case and rule out local faults before asking for new science.
- Use qualified gap IDs (`research:HARMONY/GAP-NNNN`) and versioned EI/task IDs separately. Prepare request with original source/revision, frozen protocol, data hashes, expected response, allowed writes, disclosure, acceptance, cost and stop. No unchecked filesystem paths or arbitrary remote commands.
- Only with explicit authorized scope: inspect recipient's AGENTS, reserve native IDs, work on allowed files/branch and preserve local claims/release rules. No automatic upstream writes or merges. If denied/unavailable, retain local pending/declined response; never invent completion.
- Review response independently; replay original and negative controls at original criterion. Accept, narrow, reject or leave unresolved. Publish only scoped artifact versions; change pins after approval; trace affected consumers and queue replays. Preserve old evidence and retractions. LINKZ can carry the same packets after validated interoperability; no second autonomous coordinator.

## MCL evidence is a repository requirement

For every MCL trial or design observation, retain a [versioned record](research/mcl/README.md) with the question, evidence, format, outcome, cost, limitations and next test. Keep failures and counterexamples. Separate live calls, archived replies, offline checks and later analysis. Unknown cost stays unknown. Never collect private sessions or send results upstream automatically.

Every new iteration report needs one line beginning `MCL evidence — ` followed by comma-separated record IDs or `none — ` and a reason. Reuse an ID for an unchanged replay. Never run a model just to fill the register. Validate against the starting commit with `python -B tools/mcl_evidence.py --base BASE_SHA`. Correct a reviewed study by appending a superseding record.

## Completion and handoff

Report: task and graph revision; actual source/repo SHA; files changed or none; commands and exit codes; input/output artifact refs and hashes; invariant/errors and costs; what works, what fails, what is unknown; validation level; independent reviewer/disposition; next ready tasks or blocker. A bounded negative outcome is valuable, but does not confer a supported capability. An accepted task requires actual review/evidence, not a graph flag. Keep core, extension and partner progress denominators separate; no percentage of universal physics. Stop at scope/budget/review boundary. No new unrelated work, no promise of future unattended execution.
