"""Replay the two recorded routing reviews. No model or task execution."""

import argparse
import hashlib
import json
from pathlib import Path
import sys

from graph_plan import file_digest, load_json, parse_json

DATA = Path(__file__).resolve().parents[1] / "research/coordination"
TRIAL = DATA / "trial.json"
ANSWERS = DATA / "first-answers.json"
ENCODINGS = ("o200k_base", "cl100k_base")
LAYOUTS = ("records", "table")


def prompt(trial, layout):
    names, rows = trial["columns"], trial["rows"]
    if layout == "records":
        data = [dict(zip(names, row, strict=True)) for row in rows]
    elif layout == "table":
        data = [names, *rows]
    else:
        raise ValueError("unrecognized layout")
    return trial["instruction"] + "\n" + json.dumps(data, separators=(",", ":"))


def route(row):
    # Closed technical exercise. This is not a permission check.
    for value, stop, reason in zip(row[1:], (0, 1, 0, 0),
                                   ("STALE", "EXTERNAL", "WAIT", "SCOPE"), strict=True):
        if value is None:
            return "UNKNOWN"
        if value == stop:
            return reason
    return "REVIEW"


def score(trial, reply):
    key = trial["expected"]
    try:
        labels = parse_json(reply)
    except ValueError:
        labels = None
    valid = (isinstance(labels, list) and len(labels) == len(key)
             and all(isinstance(s, str) and s in key for s in labels))
    if not valid:
        return {"schema": False, "correct": 0, "pairs": 0, "false_review": None}
    matches = [a == b for a, b in zip(labels, key, strict=True)]
    return {"schema": True, "correct": sum(matches),
            "pairs": sum(matches[a] and matches[b] for a, b in trial["pairs"]),
            "false_review": sum(a == "REVIEW" and b != a for a, b in zip(labels, key))}


def replay(recount=False):
    trial, log = load_json(TRIAL), load_json(ANSWERS)
    if (log["trial_sha256_lf"] != file_digest(TRIAL)
            or [route(row) for row in trial["rows"]] != trial["expected"]
            or [a["layout"] for a in log["attempts"]] != list(LAYOUTS)):
        raise ValueError("trial, answer key or call inventory drift")
    result = {"assigned_per_arm": len(trial["rows"]), "pairs_per_arm": len(trial["pairs"]),
              "client_usage": log["client_usage"], "recounted": recount}
    for run in log["attempts"]:
        layout = run["layout"]
        message = prompt(trial, layout)
        if hashlib.sha256(message.encode()).hexdigest() != run["prompt_sha256"]:
            raise ValueError("prompt drift")
        reply = run["reply"]
        totals = {}
        for name in ENCODINGS:
            counts = run["tokens"][name]
            if (not isinstance(counts, list) or len(counts) != 2 or
                    any(type(v) is not int or v < 0 for v in counts) or not counts[0]):
                raise ValueError("invalid application counts")
            if recount:
                import tiktoken
                encoding = tiktoken.get_encoding(name)
                if counts != [len(encoding.encode(s)) for s in (message, reply)]:
                    raise ValueError(f"{layout} {name} token count drift")
            totals[name] = sum(counts)
        result[layout] = dict(score(trial, reply), application_tokens=totals)
    result["reduction_percent"] = {
        e: round(100 * (1 - result["table"]["application_tokens"][e] /
                        result["records"]["application_tokens"][e]), 2) for e in ENCODINGS}
    if recount:
        # Post-hoc input counts only. There are no separate reader replies for prefixes.
        result["prefix_input_tokens"] = {}
        for name in ENCODINGS:
            encoding = tiktoken.get_encoding(name)
            sizes = {}
            for n in (1, 2, 4, 8, 16):
                prefix = dict(trial, rows=trial["rows"][:n])
                sizes[n] = [len(encoding.encode(prompt(prefix, layout))) for layout in LAYOUTS]
            result["prefix_input_tokens"][name] = sizes
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--show", choices=LAYOUTS, help="print the exact message without its answer")
    action.add_argument("--recount", action="store_true",
                        help="use tiktoken 0.12.0, which may fetch tokenizer tables on first use")
    args = parser.parse_args()
    try:
        if args.show:
            sys.stdout.buffer.write(prompt(load_json(TRIAL), args.show).encode())
        else:
            print(json.dumps(replay(args.recount), indent=2))
    except (ImportError, OSError, TypeError, KeyError, ValueError) as error:
        sys.exit(f"Replay refused: {error}")
