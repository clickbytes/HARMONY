"""Read-only projection of the proposed engine steps onto the reviewed HARMONY DAG."""

import argparse
import json
from pathlib import Path
import re
import sys

from graph_plan import file_digest, load_json, reviewed_state, validate_graph

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "research/graph-plan.json"
DELTA = ROOT / "research/coordination/graph-plan.json"
FIELDS = {"id", "title", "depends_on", "inputs", "outputs", "action", "acceptance", "stop_rule"}


def combine(base, proposal):
    """Expand only G15. Never attach the reviewed ledger to a different graph."""
    if (proposal["format"] != "harmony.graph-extension/1-proposal"
            or proposal["base_sha256_lf"] != file_digest(BASE)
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
            path = ROOT / name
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


def view(packet=None, export=False):
    base = load_json(BASE)
    tasks, _ = validate_graph(base)
    state = reviewed_state(BASE, ROOT / "research/task-state.json", base, tasks)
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
        task = additions[packet]
        hashes = {name: file_digest(ROOT / name) for name in task["inputs"]}
        return {**common, **task, "missing_acceptance": blockers[packet],
                "input_sha256_lf": hashes, "owner": "HARMONY",
                "review": "One writer and one independent reviewer after adoption and scope review."}
    return {**common, "base_revision": base["revision"], "nodes": len(combined["tasks"]),
            "edges": sum(len(t["depends_on"]) for t in combined["tasks"]),
            "proposed": len(additions),
            "prerequisites_accepted": [i for i, pending in blockers.items() if not pending],
            "stop": "Proposal review only. No implementation lease."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--next", action="store_true", help="validate and show the proposal frontier")
    mode.add_argument("--packet", metavar="ID", help="inspect one proposal and missing acceptances")
    mode.add_argument("--export", action="store_true", help="print the combined proposal for validation")
    args = parser.parse_args()
    try:
        print(json.dumps(view(args.packet, args.export), ensure_ascii=False, separators=(",", ":")))
    except (OSError, KeyError, TypeError, ValueError, AttributeError) as exc:
        print(f"Plan refused: {exc}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
