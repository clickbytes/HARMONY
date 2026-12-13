"""Read-only, version-bound local disposition. No provider registration or code loading."""

import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PIN = "b8d9b43e372b0c3b045c7bba5718e8f4b3bf013bda0d81a515ee7f7d07c810a9"


def digest(b):
    return hashlib.sha256(b.replace(b"\r\n", b"\n")).hexdigest()


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate key")
    return dict(pairs)


def load():
    raw = (HERE / "decisions.json").read_bytes()
    if digest(raw) != PIN:
        raise ValueError("unreviewed table")
    return json.loads(raw, object_pairs_hook=unique)


def notice(raw, spec):
    if len(raw) > 16384 or raw.startswith(b"\xef\xbb\xbf"):
        raise ValueError("notice size or encoding")
    data = json.loads(raw.decode("utf8"), object_pairs_hook=unique)
    if (
        type(data) is not dict
        or set(data) != {"manifest", "withdraw"}
        or data["manifest"] != PIN
    ):
        raise ValueError("manifest")
    items = data["withdraw"]
    if type(items) is not list or not 1 <= len(items) <= len(spec["inputs"]):
        raise ValueError("withdrawals")
    lost = set()
    for entry in items:
        if type(entry) is not dict or set(entry) != {"source", "lf"}:
            raise ValueError("source notice")
        key = entry["source"]
        if type(key) is not str or key not in spec["inputs"] or key in lost:
            raise ValueError("unknown or repeated source")
        if entry["lf"] != spec["inputs"][key]["lf"]:
            raise ValueError("wrong source revision")
        lost.add(key)
    return lost


def read(name):
    # Only paths from the authenticated local table reach the filesystem.
    path = ROOT
    for part in name.split("/"):
        path = path / part
        if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
            raise ValueError("indirect source")
    with path.open("rb") as stream:
        return stream.read(2**21)


def inspect(spec, reader=read):
    changed = {}
    for key, source in spec["inputs"].items():
        if "revision" in source:
            continue
        try:
            raw = reader(key)
            if len(raw) >= 2**21 or digest(raw) != source["lf"]:
                changed[key] = "changed"
        except (OSError, ValueError):
            changed[key] = "unavailable"
    return changed


def plan(spec, withdrawn, changed):
    causes = {case: [] for case in spec["decisions"]}
    for key in sorted(withdrawn | changed.keys()):
        for case in spec["inputs"][key]["review"]:
            causes[case].append(key)
    return dict(
        manifest=PIN,
        withdrawn=sorted(withdrawn),
        local=changed,
        reopen={k: v for k, v in causes.items() if v},
        retained={k: spec["decisions"][k] for k, v in causes.items() if not v},
        admissions=[],
    )


def main():
    if sys.argv[1:] not in ([], ["--preview"]):
        raise ValueError("expected no arguments or --preview")
    spec = load()
    lost = notice(sys.stdin.buffer.read(16385), spec) if len(sys.argv) > 1 else set()
    out = plan(spec, lost, inspect(spec))
    print(json.dumps(out, sort_keys=True))
    return 3 if out["withdrawn"] or out["local"] else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, RecursionError, OSError) as exc:
        print("Rejected:", exc, file=sys.stderr)
        sys.exit(2)
