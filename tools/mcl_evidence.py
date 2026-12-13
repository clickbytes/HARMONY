"""Read the HARMONY MCL evidence register without collecting client or session data."""

import argparse
from datetime import date
import json
from pathlib import Path
import re
import subprocess
import sys

from check_submodules import git, require
from graph_plan import file_digest, load_json

ROOT = Path(__file__).resolve().parents[1]
FOLDER = "research/mcl"
REPORTS = "research/iterations"
FIELDS = set("format id recorded kind revision unit model question evidence arms finding limit next supersedes".split())
ARM = set("layout assigned completed correct false_review calls retries metrics client".split())
MEASURES = {"input_bytes", "output_bytes", "o200k_input", "o200k_output", "cl100k_input",
            "cl100k_output", "elapsed_ms", "review_ms", "tool_calls"}


def count(value):
    return type(value) is int and value >= 0


def text(value):
    return isinstance(value, str) and bool(value.strip())


def validate_arm(arm):
    require(set(arm) == ARM and text(arm["layout"]), "invalid arm fields")
    n, done, correct, false, calls, retries = (
        arm[k] for k in ("assigned", "completed", "correct", "false_review", "calls", "retries"))
    require(count(n) and count(done) and done <= n, "invalid denominator")
    require(correct is None or count(correct) and correct <= done, "invalid correct count")
    require(false is None or count(false) and false + (correct or 0) <= done, "invalid false review")
    require(calls is None or count(calls), "invalid call count")
    require(retries is None or count(retries) and (calls is None or retries <= calls), "invalid retries")
    metrics = arm["metrics"]
    require(isinstance(metrics, dict) and metrics.keys() <= MEASURES
            and all(count(v) for v in metrics.values()), "invalid measurements")
    client = arm["client"]
    if client is not None:
        require(isinstance(client, dict) and set(client) == {"input", "cached_input", "output"}
                and count(client["input"]) and count(client["output"])
                and (client["cached_input"] is None or count(client["cached_input"])
                     and client["cached_input"] <= client["input"]), "invalid client usage")


def validate(record, name, prior, root):
    require(set(record) == FIELDS and record["format"] == "harmony.mcl-evidence/1",
            "unexpected study fields or format")
    require(record["id"] == name and re.fullmatch(r"MCL-[0-9]{4,}", name), "study ID mismatch")
    require(record["kind"] in {"live", "archive", "offline", "analysis"}, "unknown evidence kind")
    require(all(text(record[k]) for k in ("question", "unit", "finding", "limit", "next")),
            "missing design question, finding or limits")
    require(record["model"] is None or text(record["model"]), "invalid model")
    require(re.fullmatch("[0-9a-f]{40}", record["revision"]), "invalid revision")
    date.fromisoformat(record["recorded"])
    require(record["supersedes"] is None or record["supersedes"] in prior,
            "correction must point to an earlier study")
    evidence = record["evidence"]
    require(isinstance(evidence, dict) and evidence, "missing evidence")
    for label, digest in evidence.items():
        parts = label.split("/")
        require(parts[0] == "research" and all(re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_.-]*", p)
                                                for p in parts), "unsafe evidence path")
        path = root / label
        require(path.resolve() == path and path.is_file() and file_digest(path) == digest,
                f"evidence missing or changed: {label}")
    arms = record["arms"]
    require(isinstance(arms, list) and arms, "missing observations")
    for arm in arms:
        validate_arm(arm)
        if record["kind"] in {"analysis", "offline"}:
            require(arm["calls"] == 0 and arm["client"] is None, "non-live analysis claims usage")
    require(len({arm["layout"] for arm in arms}) == len(arms), "duplicate layout")


def read_register(root=ROOT):
    records = {}
    folder = root / FOLDER
    require(folder.resolve() == folder, "redirected register")
    for path in sorted(folder.glob("*.json"), key=lambda p: (len(p.stem), p.stem)):
        require(path.resolve() == path and path.is_file(), "redirected study")
        record = load_json(path)
        validate(record, path.stem, records, root)
        records[path.stem] = record
    require(records, "empty register")
    return records


def report_links(content, known):
    lines = [s for s in content.splitlines() if s.startswith("MCL evidence — ")]
    require(len(lines) == 1, "expected one MCL evidence line")
    value = lines[0].removeprefix("MCL evidence — ")
    if value.startswith("none — "):
        require(text(value.removeprefix("none — ")), "give a reason for no evidence")
        return set()
    ids = set(value.split(", "))
    require(ids and ids <= known, "unknown MCL evidence ID")
    return ids


def compare_base(root, base, records):
    require(re.fullmatch("[0-9a-f]{40}", base) and base != "0" * 40, "expected base commit SHA")
    names = git(root, "ls-tree", "-r", "--name-only", "-z", base, "--", FOLDER, REPORTS)
    old = set(names.decode("utf-8").split("\0"))
    previous = {Path(p).stem for p in old if p.startswith(FOLDER + "/") and p.endswith(".json")}
    changed = git(root, "diff", "--no-ext-diff", "--no-textconv", "--no-renames", "--name-only",
                  "-z", base, "--", FOLDER, REPORTS).decode("utf-8").split("\0")
    require(previous <= records.keys() and not any(
        p in old and p.startswith(FOLDER + "/") and p.endswith(".json") for p in changed
    ), "historical study changed or removed")
    for path in old.intersection(changed):
        if path.startswith(REPORTS + "/") and path.endswith(".md"):
            original = git(root, "show", base + ":" + path).decode("utf-8")
            require(not any(s.startswith("MCL evidence — ") for s in original.splitlines()),
                    f"historical MCL report changed or removed: {path}")
    linked = set()
    for report in (root / REPORTS).rglob("*.md"):
        if report.relative_to(root).as_posix() not in old:
            require(report.resolve() == report, "redirected iteration")
            linked.update(report_links(report.read_text(encoding="utf-8"), records.keys()))
    require(records.keys() - previous <= linked, "new study missing from iteration report")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="compare studies and new iteration reports to a full commit SHA")
    parser.add_argument("--summary", action="store_true", help="list findings without pooling unlike studies")
    parser.add_argument("--template", action="store_true", help="print a blank draft to stdout")
    args = parser.parse_args()
    records = read_register()
    if args.base is not None:
        compare_base(ROOT, args.base, records)
    if args.template:
        draft = dict.fromkeys(FIELDS)
        draft.update(format="harmony.mcl-evidence/1", id=f"MCL-{1+max(int(i[4:]) for i in records):04}",
                     evidence={}, arms=[dict.fromkeys(ARM)])
        print(json.dumps(draft, sort_keys=True, indent=2))
    elif args.summary:
        replaced = {r["supersedes"] for r in records.values()}
        for name, row in records.items():
            status = "superseded" if name in replaced else row["kind"]
            print(f"{name} [{status}] {row['finding']}")
    else:
        print(f"{len(records)} MCL records verified. History comparison: {bool(args.base)}.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as error:
        sys.exit(f"MCL evidence refused: {error}")
