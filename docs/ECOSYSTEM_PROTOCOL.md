# Ecosystem protocol — initial operating design

Status: installed planning guidance; formal G00.02 review and executable enforcement remain open. Read [AGENTS](../AGENTS.md), [RESEARCH_INTERFACE](RESEARCH_INTERFACE.md), [master plan](MASTER_GRAPH_PLAN.md) sections 2–6 and [global lab plan](https://github.com/clickbytes/clickbytes/blob/main/physics/MASTER_GRAPH_PLAN.md). Existing local rules and authority remain binding. LINKZ is a candidate exchange mechanism, not a second scheduler or a prerequisite.

## Unit of work

An ecosystem iteration is a bounded capability/question, not a repo-wide rewrite. Freeze observable, domain, tolerance, budget, controls, independent reference, input hashes and stop condition. Search prior work; classify discrepancies and reproduce a minimal case before routing. Use separate task IDs (Gxx.yy), ecosystem iteration IDs and qualified gaps (research:HARMONY/GAP-NNNN); never equate a task with a scientific claim. Local bug fixes stay local. Unknowns, inapplicability, contradictory evidence and budget failures are distinct.

## Handoff sequence

1. HARMONY owns the request, exact original experiment, gap classification, disclosure and closure criterion.
2. Local capability directory suggests primary and advisers; it grants no access. Check exact source pins, native AGENTS, licence, authorization and allowed write scope. GERG is historical citation only. No automatic issue, PR, commit, merge or data transfer; retain a local packet if permission unavailable.
3. An authorized responding project owns its own native question, claim, iteration, release and evidence. Keep its IDs and exact revision. Return typed artifacts, uncertainty, limitations and failed controls; no forced acceptance or threshold change.
4. Independent reviewer checks response and original replay with original thresholds; accept, narrow, reject or leave unresolved. Publish only supported scoped artifacts in the shared knowledge library. Record impact and pin changes as reviewed decisions; trigger replays for affected consumers. Retracted evidence remains in history.
5. Update task disposition only with evidence, reviewer and revision references. Report next local ready work and any unresolved dependencies. Do not claim indefinite autonomous execution.

## Routing inventory

SEED-G (typed law/decoder dependency graph); MATTER (context, provenance and state semantics); FRACTALS (scale bridges); BABE/NICEIL (domain matter/nuclear models); PRISM (identifiability); TRUTH/ASAP/DFID (observation); AMPERES/ORIGINS/LIFE/FORMULA-OF-LIFE (independent application cases); SEED/AVED/DESSERT/Objectivity/time-matters (optional hypotheses); NOVA-X/MOSAIC (measured computational optimizations); LINKZ (exchange); research-boilerplate (record conventions). See master plan and [REFERENCES](../REFERENCES.md) for exact tasks and sources. Verify actual capabilities rather than relying on names. Extend capability directory only after reviewed scope, not assumed membership.

## Demand-driven and exploratory work

A capability request may begin in HARMONY, a domain project, or an independently justified scientific question. Trace it to a decision and expected observable. Prioritize a verified blocker, reusable artifact or inexpensive discriminating control before expensive speculative work; preserve a separate exploration budget. The [research strategy](RESEARCH_STRATEGY.md) and [ecosystem map](ECOSYSTEM_MAP.md) guide selection, not authority. If a local response closes the decision, no partner task is mandatory. If no suitable project or information exists, keep an unmatched gap rather than assigning a fictitious owner.

A cross-repository task proposal includes affected capability and task ID, exact source and target revisions, original gap/protocol, required artifact kind, unresolved alternatives, authorized paths and disclosure, budget, controls, review and stop rule. A response may be a supported model, sourced data, a counterexample, an impossibility bound, a refusal or an unresolved result. Only a reviewed replay can change supported capabilities. A task graph extension follows the [development path](DEVELOPMENT_PATH.md) revision procedure; it must never change existing thresholds after outcomes. The lab index owns global portfolio coordination; LINKZ may carry reviewed exchanges when actually supported. No automatic upstream actions.

## Local preflight and source comparison

From the repository root, `python tools/preflight.py --summary` groups dependency-ready IDs after checking the [graph](../research/graph-plan.json), [reviewed state](../research/task-state.json), events and [local scope](../research/authority.json). A malformed ledger stops the query.

| Group | Coordinator decision |
|---|---|
| `scope_matches` | The declared output list matches. Read the packet and check each proposed path. |
| `scope_review` | Local outputs are missing or inconsistent. Record a proposal for review before assigning edits. |
| `external` | The task has a different owner or requires external authorization. Keep requests local without permission. |

For a single task run `python tools/preflight.py G13.01 --path docs/RELEASE.md`. Replace the example ID and file together and repeat `--path` for every output. Exit 0 means the supplied paths and packet match local planning scope. Exit 2 means the check declined the request. Summary mode rejects task, repository and path arguments. Neither mode grants permission, delegates work or executes a task. Broader documentation, tests or evidence work must have an explicit local scope in the current request and lease.

Before work, verify the current HEAD, pending changes, actual upstream evidence, user intent and named writer. An empty external-write list means no authorization was recorded. No permission follows from a public repository, dependency, advisor or accessible credential. Never route work to GERG. For each experiment retain the frozen protocol, attempts, commands, errors, limitations and review references in `research/`. Link material findings from [STATUS](../STATUS.md). Keep full records local unless separately authorized.

- The [lab plan at the inspected revision](https://github.com/clickbytes/clickbytes/blob/3b995a4b36b843ab2c9d7d479f0bb05d5bde486a/physics/MASTER_GRAPH_PLAN.md) distinguishes a usable prerequisite from a reviewed disposition. In HARMONY check both before relying on a dependency. A reviewed exclusion cannot supply a missing solver. Retain the native Gxx.yy task IDs and separate scientific claim identifiers.
- The [lab record guidance](https://github.com/clickbytes/clickbytes/blob/3b995a4b36b843ab2c9d7d479f0bb05d5bde486a/AGENTS.md) calls for evidence and unresolved findings to stay with their owning project. Keep negative outcomes discoverable.
- The [research template](https://github.com/clickbytes/research-boilerplate/blob/6a4b5c47813bae2562486289996d2f348b4a77fe/AGENTS.md) freezes the prediction before evaluation and reserves release decisions to the owner. Its version branches, release script and claim ledger belong to repositories that adopted them. HARMONY has no such release script at the recorded baseline. Preserve its local procedure, require independent review, and do not infer a release from documentation or a successful build.
