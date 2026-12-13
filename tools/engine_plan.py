"""Validate the active engine extension and inspect the remaining proposals."""

import argparse
import json
from pathlib import Path
import re
import sys

from graph_plan import (check_events, file_digest, ledger_header, load_json,
                        parse_json, validate_graph, validate_state)

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "research/graph-plan.json"
DELTA = ROOT / "research/coordination/graph-plan.json"
FIELDS = {"id", "title", "depends_on", "inputs", "outputs", "action", "acceptance", "stop_rule"}
NETWORK = {"G15.01": ["src/bin/harmony.rs", "tests/cli_network.rs", "docs/NETWORK_CLI.md"]}
COMPOSITION = {"G15.02": ["src/runner/composition.rs", "tests/cli_composition.rs",
                          "src/bin/harmony.rs", "docs/COMPOSITION_CLI.md"]}
OUTPUTS = {**NETWORK, **COMPOSITION}


def combine(base, proposal, root=ROOT):
    """Expand only G15. Never attach the reviewed ledger to a different graph."""
    if (proposal["format"] != "harmony.graph-extension/1-proposal"
            or proposal["base_sha256_lf"] != file_digest(root / "research/graph-plan.json")
            or proposal["base_revision"] != base["revision"]
            or proposal["revision"] == base["revision"]
            or proposal["phase"]["id"] != "G15" or not proposal["tasks"]):
        raise ValueError("unrecognized extension or stale base")
    additions = []
    for task in proposal["tasks"]:
        if (set(task) != FIELDS or not re.fullmatch(r"G15\.[0-9]{2}", task["id"])
                or not task["depends_on"] or not isinstance(task["inputs"], list)
                or not task["inputs"] or len(set(task["inputs"])) != len(task["inputs"])):
            raise ValueError("invalid proposed node")
        for name in task["inputs"] + task["outputs"]:
            parts = name.removesuffix("/").split("/")
            if any(not re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_.-]*", p) for p in parts):
                raise ValueError("invalid relative file label")
            path = root / name
            if (path.resolve() != path or parts[0] == "related"
                    or (name in task["inputs"] and not path.is_file())):
                raise ValueError(f"unavailable or redirected path: {name}")
        additions.append(dict(task, phase="G15", scope="extension", owner="HARMONY",
                              advisers=[], status="planned", external_authorization_required=False))
    result = dict(base, revision=proposal["revision"], date="2026-12-13",
                  baseline_commit="b76a4c7a71572a05eba2a7315975ec97408fe7a6",
                  meaning="Review projection only. No disposition, lease, permission or migration.",
                  phases=[*base["phases"], proposal["phase"]], tasks=[*base["tasks"], *additions])
    validate_graph(result)
    return result


def active_graph(root=ROOT):
    directory = root / "research/coordination"
    prior = directory / "adoption.json"
    adoption = load_json(prior)
    migration = load_json(directory / "adoption-v2.json")
    delta = directory / "graph-plan.json"
    if (adoption["revision"] != "engine-1" or adoption["local_output_paths"] != NETWORK
            or adoption["proposal_sha256_lf"] != file_digest(delta)
            or adoption["scope_review_sha256_lf"] != file_digest(root / "research/reviews/G15.01-scope.md")):
        raise ValueError("unreviewed engine scope or proposal drift")
    if (migration["revision"] != "engine-2" or migration["local_output_paths"] != COMPOSITION
            or migration["previous_adoption_sha256_lf"] != file_digest(prior)
            or migration["previous_events_sha256_lf"] != file_digest(directory / "task-events.jsonl")
            or migration["previous_state_sha256_lf"] != file_digest(directory / "task-state.json")
            or migration["scope_review_sha256_lf"] != file_digest(root / "research/reviews/G15.02-scope.md")):
        raise ValueError("unreviewed composition scope or migration drift")
    base = load_json(root / "research/graph-plan.json")
    proposal = load_json(delta)
    selected = [dict(t, outputs=OUTPUTS[t["id"]]) for t in proposal["tasks"] if t["id"] in OUTPUTS]
    graph = combine(base, dict(proposal, tasks=selected), root)
    graph.update(revision=migration["revision"], baseline_commit=migration["baseline_commit"],
                 meaning="Reviewed additive engine scope. Read dispositions from the joint replay.")
    return base, graph


def journal(directory, allowed, suffix=""):
    """Keep local sequence and timestamp checks before merging the two histories."""
    path = directory / f"task-events{suffix}.jsonl"
    events = [parse_json(line) for line in path.read_text("utf8").splitlines()]
    if not events:
        raise ValueError("missing ledger header")
    previous = ""
    for i, event in enumerate(events[1:], 1):
        if (type(event["sequence"]) is not int or event["sequence"] != i
                or event["task"] not in allowed or event["recorded_utc"] < previous):
            raise ValueError("invalid ledger order or task scope")
        previous = event["recorded_utc"]
    return events[0], events[1:]


def active_queue(root=ROOT):
    """Migrate in memory. Replay once, including cross-scope dependencies and writer leases."""
    base, graph = active_graph(root)
    original, _ = validate_graph(base)
    tasks, order = validate_graph(graph)
    research = root / "research"
    directory = research / "coordination"
    state = validate_state(load_json(research / "task-state.json"), base, original)
    old, history = journal(research, original)
    if old != ledger_header(base, research / "graph-plan.json", original):
        raise ValueError("base ledger mismatch")
    snapshot = dict(state)
    for suffix, allowed in (("", NETWORK), ("-v2", COMPOSITION)):
        extra = load_json(directory / f"task-state{suffix}.json")
        if not isinstance(extra["tasks"], dict) or extra["tasks"].keys() - allowed.keys():
            raise ValueError("engine snapshot outside approved scope")
        revision = load_json(directory / f"adoption{suffix}.json")["revision"]
        current = dict(graph, revision=revision)
        snapshot = validate_state(dict(extra, tasks={**snapshot, **extra["tasks"]}), current, tasks)
        header, additions = journal(directory, allowed, suffix)
        if not suffix and header != ledger_header(current, directory / "adoption.json",
                                                  {**original, **{i: tasks[i] for i in NETWORK}}):
            raise ValueError("engine-1 ledger mismatch")
        history.extend(additions)
    merged = sorted(history, key=lambda e: e["recorded_utc"])
    events = [header, *(dict(e, sequence=i) for i, e in enumerate(merged, 1))]
    check_events(events, graph, directory / "adoption-v2.json", tasks, snapshot, root)
    return base, graph, tasks, order, snapshot


def view(packet=None, export=False, active=False):
    base, graph, tasks, _, state = active_queue()
    if active:
        return graph
    proposal = load_json(DELTA)
    combined = combine(base, proposal)
    if export:
        return combined
    additions = {t["id"]: t for t in proposal["tasks"]}
    blockers = {i: [d for d in t["depends_on"] if state.get(d, {}).get("status") != "accepted"]
                for i, t in additions.items()}
    common = {"revision": proposal["revision"], "proposal_only": True, "permission_granted": False}
    if packet is not None:
        if packet not in additions:
            raise ValueError("use a proposed G15 ID, or tools/graph_plan.py for the live graph")
        task = tasks.get(packet, additions[packet])
        if packet in tasks:
            common.update(proposal_only=False, revision=graph["revision"],
                          recorded_state=state.get(packet, {}).get("status", "planned"))
        hashes = {name: file_digest(ROOT / name) for name in task["inputs"]}
        return {**common, **task, "missing_acceptance": blockers[packet],
                "input_sha256_lf": hashes, "owner": "HARMONY",
                "review": "One writer and one independent reviewer after adoption and scope review."}
    return {**common, "base_revision": base["revision"], "active_revision": graph["revision"],
            "active_nodes": len(tasks), "nodes": len(combined["tasks"]),
            "edges": sum(len(t["depends_on"]) for t in combined["tasks"]),
            "adopted": {i: state.get(i, {}).get("status", "planned") for i in OUTPUTS},
            "proposed": len(additions.keys() - tasks.keys()),
            "prerequisites_accepted": [i for i, pending in blockers.items() if not pending and i not in tasks],
            "stop": "Use preflight for adopted work. Review proposals before adoption."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--next", action="store_true", help="validate and show the proposal frontier")
    mode.add_argument("--packet", metavar="ID", help="inspect one proposal and missing acceptances")
    mode.add_argument("--export", action="store_true", help="print the combined proposal for validation")
    mode.add_argument("--active", action="store_true", help="print the active graph with baseline statuses")
    args = parser.parse_args()
    try:
        print(json.dumps(view(args.packet, args.export, args.active), separators=(",", ":")))
    except (OSError, KeyError, TypeError, ValueError, AttributeError) as exc:
        print(f"Plan refused: {exc}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
