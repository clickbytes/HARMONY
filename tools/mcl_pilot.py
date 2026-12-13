"""Offline HARMONY handoffs and optional replay of MCL's H7 answers."""

import argparse
import hashlib
import json
import subprocess
import sys

import check_submodules as sources
from check_submodules import ROOT, require
from graph_plan import load_json, parse_json

PROJECT = "model-context-language"
AUDIT = "research/evidence/G04.01/audit.json"
PROTOCOL = "research/gaps/research/HARMONY/GAP-0002/protocol.md"
CASES = ("observed", "boundary", "missing")
INSTRUCTION = (
    "Review stock and balance independently in mol. For each, return UNKNOWN "
    "if its error is null, PASS if error <= limit, otherwise FAIL. "
    "Return only a JSON object with keys stock and balance."
)


def pinned_text(path, digest):
    text = (ROOT / path).read_text(encoding="utf-8")
    require(hashlib.sha256(text.encode()).hexdigest() == digest, f"changed evidence: {path}")
    return text


def observation():
    pinned_text(PROTOCOL, "5a3293bb84ad20702dd66676e4ae557f5a1d66906333db5f2275a7b7a1b991af")
    audit = pinned_text(AUDIT, "073cddd7cfb82c37c3d00053985f9ec8358722f2ac08915c518e7b097e68d7fb")
    run = parse_json(audit)["high_rate"]
    row, = (r for r in run["curve"] if r["steps_per_second"] == 32)
    return {
        "stock_error": row["error_mol"], "stock_limit": run["criterion_mol"],
        "balance_error": row["balance_mol"], "balance_limit": 2e-12,  # GAP-0002
    }


def fixture(case):
    data = observation()
    if case == "boundary":
        for key in ("stock", "balance"):
            data[key + "_error"] = data[key + "_limit"]
    elif case == "missing":
        data["stock_error"] = None
    else:
        require(case == "observed", "unknown case")
    return data


def messages(data, layout):
    if layout == "json":
        payload = json.dumps(data, separators=(",", ":"), allow_nan=False)
    else:
        require(layout == "labels", "unknown layout")
        payload = " ".join(f"{k}={json.dumps(v, allow_nan=False)}" for k, v in data.items())
    return {"L0": INSTRUCTION, "L1": payload}


def verdict(data):
    result = {}
    for key in ("stock", "balance"):
        error = data[key + "_error"]
        if error is None:
            result[key] = "UNKNOWN"
        else:
            result[key] = "PASS" if error <= data[key + "_limit"] else "FAIL"
    return result


def score(data, reply):
    require(parse_json(reply) == verdict(data), "reply must match both required decisions")


# Case facts from results/h7.md, independent of the archived answers being scored.
H7 = {
    "theater": ("18:20", "18:55", ["sound"]),
    "theater_closed": ("18:20", "18:55", []),
    "press": (None, "07:40", ["ink"]),
    "press_accepted": ("07:40", "07:40", ["ink"]),
}


def replay(rows):
    remaining = set(H7)
    totals = {layout: {"input": 0, "cached_input": 0, "output": 0}
              for layout in ("json", "dialect")}
    for row in rows:
        case = row["case"]
        require(case in remaining, "unexpected or repeated H7 case")
        remaining.remove(case)
        confirmed, proposed, opened = H7[case]
        prefix = f"h7-{case}-"
        source = prefix + "source"
        expected = {source: {"confirmed": confirmed, "proposed": proposed, "open": opened}}
        for layout in totals:
            expected[prefix + layout + "-dispatch"] = {"time": confirmed, "open": opened}
            expected[prefix + layout + "-proposal"] = {"proposed": proposed}
        for call in row["calls"]:
            name = call["id"]
            require(name in expected, "unexpected or repeated H7 call")
            require(parse_json(call["answer"]) == expected.pop(name), f"H7 mismatch: {name}")
            # Each logical arm shares the same extraction. Never sum the two arms.
            for layout, counts in totals.items():
                if name == source or name.startswith(prefix + layout + "-"):
                    for key in counts:
                        counts[key] += call["usage"][key + "_tokens"]
        require(not expected, f"incomplete H7 case: {case}")
    require(not remaining, "incomplete H7 archive")
    return {"cases": len(H7), "archived_answers": len(H7) * 5, "tokens_per_arm": totals}


def replay_archive():
    sources.check(ROOT, required=[PROJECT])
    item = next(e for e in load_json(ROOT / sources.CATALOG)["sources"] if e["project"] == PROJECT)
    # Inspect the verified Git object. Never import or run code from the checkout.
    raw = sources.git(ROOT / "related" / PROJECT, "cat-file", "blob", item["blob"])
    return replay(parse_json(line) for line in raw.decode("utf-8").splitlines())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--show", choices=("json", "labels"), help="print L0 and L1")
    action.add_argument("--score", action="store_true", help="check one JSON reply from stdin")
    action.add_argument("--replay-h7", action="store_true", help="require the pinned MCL archive")
    parser.add_argument("--case", choices=CASES, help="select one local case")
    args = parser.parse_args()
    if args.replay_h7:
        if args.case:
            parser.error("--case applies only to local handoffs")
        print(json.dumps(replay_archive(), indent=2))
        return
    if args.show or args.score:
        data = fixture(args.case or "observed")
        if args.show:
            print(json.dumps(messages(data, args.show), indent=2))
        else:
            score(data, sys.stdin.read())
            print("Both decisions match the local key.")
        return
    for case in (args.case,) if args.case else CASES:
        data = fixture(case)
        sizes = {layout: sum(len(v.encode()) for v in messages(data, layout).values())
                 for layout in ("json", "labels")}
        print(json.dumps({"case": case, "input_bytes": sizes, "reference": verdict(data)}))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as error:
        sys.exit(f"MCL check failed: {error}")
