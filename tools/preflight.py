"""Read-only comparison of local output scope and task readiness."""

import argparse
import json
from pathlib import Path, PureWindowsPath
import sys

from engine_plan import OUTPUTS, active_queue
from graph_plan import load_json, ready

ROOT = Path(__file__).resolve().parents[1]


def path_in_scope(path, outputs, root):
    """Match a relative POSIX file label and reject traversal through links."""
    parts = path.split("/")
    if any(p in {"", ".", ".."} or p.endswith((" ", "."))
           or any(c in p for c in '\\:*?"<>|\0') for p in parts):
        return False
    if PureWindowsPath(path).is_absolute():
        return False
    candidate = root.joinpath(*parts)
    if candidate.resolve() != candidate or candidate.is_dir():
        return False
    return any(path == item or (item.endswith("/") and path.startswith(item))
               for item in outputs)


def load_queue(root, repo):
    base, graph, tasks, order, state = active_queue(root)
    scope = load_json(root / "research/authority.json")
    eligible = ready(tasks, order, state)
    if (scope["format"] != "harmony.local-scope/1"
            or scope["graph_revision"] != base["revision"]
            or scope["workspace"] != "HARMONY"
            or scope["writer_limit"] != 1
            or scope["independent_review_required"] is not True
            or scope["external_writes"] != []
            or not isinstance(scope["local_output_paths"], dict)
            or scope["local_output_paths"].keys() & OUTPUTS.keys()
            or "GERG" not in scope["historical_only"]):
        raise ValueError("unrecognized or incompatible local scope")
    if repo.strip().casefold() in {r.casefold() for r in scope["historical_only"]}:
        raise ValueError("historical reference only")
    return tasks, eligible, dict(scope, graph_revision=graph["revision"],
                                 local_output_paths={**scope["local_output_paths"], **OUTPUTS})


def scope_group(task, scope):
    if task["owner"] != "HARMONY" or task["external_authorization_required"]:
        return "external"
    outputs = scope["local_output_paths"].get(task["id"])
    if not outputs or outputs != task["outputs"]:
        return "scope_review"
    return "scope_matches"


def summary(root=ROOT):
    """Classify the dependency-ready queue from one reviewed ledger replay."""
    tasks, eligible, scope = load_queue(root, "HARMONY")
    groups = {"scope_matches": [], "scope_review": [], "external": []}
    for task_id in eligible:
        groups[scope_group(tasks[task_id], scope)].append(task_id)
    return {"graph_revision": scope["graph_revision"], **groups, "permission_granted": False}


def inspect(task_id, repo="HARMONY", paths=(), root=ROOT):
    tasks, eligible, scope = load_queue(root, repo)
    task = tasks[task_id]
    group = scope_group(task, scope)
    if repo != "HARMONY" or group == "external":
        raise ValueError("external write outside local scope")
    if task_id not in eligible:
        raise ValueError(f"{task_id} is not ready. Dependency-ready tasks: {eligible}")
    if group != "scope_matches":
        raise ValueError("missing or inconsistent output scope")
    outputs = scope["local_output_paths"][task_id]
    for path in paths:
        if not path_in_scope(path, outputs, root):
            raise ValueError("path outside declared outputs")
    return {
        "task": task_id, "ready": eligible, "owner": repo,
        "outputs": outputs, "stop": task["stop_rule"],
        "permission_granted": False,
        "still_required": "Check actual artifacts, independent review, lease and user authority.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", nargs="?")
    parser.add_argument("--summary", action="store_true",
                        help="group ready IDs by local scope without checking individual paths")
    parser.add_argument("--repo")
    parser.add_argument("--path", action="append", default=[])
    args = parser.parse_args()
    if args.summary and (args.task is not None or args.repo is not None or args.path):
        parser.error("--summary cannot check a task, repository or path")
    if not args.summary and args.task is None:
        parser.error("provide a task ID or --summary")
    try:
        if args.summary:
            print(json.dumps(summary(), separators=(",", ":")))
        else:
            repo = args.repo if args.repo is not None else "HARMONY"
            print(json.dumps(inspect(args.task, repo, args.path), indent=2))
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(f"DECLINED: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
