"""Verify HARMONY's optional research sources offline. Never fetch or run source code."""

import argparse
import os
from pathlib import Path
import re
import subprocess
import sys

from graph_plan import load_json

ROOT = Path(__file__).resolve().parents[1]
CATALOG = "registry/research-submodules.json"
GUIDE = "docs/RESEARCH_SOURCES.md"
FIELDS = {"project", "use", "commit", "file", "blob", "record"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def git(root, *args):
    result = subprocess.run(
        ["git", "--no-replace-objects", *args], cwd=root,
        env={**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0",
             "GIT_TERMINAL_PROMPT": "0"},
        capture_output=True, timeout=15, check=True,
    )
    return result.stdout


def validate_sources(root, data):
    require(set(data) == {"format", "sources"} and
            data["format"] == "harmony.research-submodules/1", "unknown source catalog")
    guide = (root / GUIDE).read_text(encoding="utf-8")
    entries = {}
    seen = set()
    for item in data["sources"]:
        require(set(item) == FIELDS and all(isinstance(v, str) for v in item.values()),
                "invalid source fields")
        name, commit = item["project"], item["commit"]
        require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", name) and
                name.casefold() not in seen | {"gerg", "harmony", "amperes"},
                f"duplicate or excluded source {name}")
        seen.add(name.casefold())
        require(item["use"] in {"adapter", "comparison", "method", "provenance", "case"},
                f"missing or unknown use for {name}")
        for key in ("commit", "blob"):
            require(re.fullmatch("[0-9a-f]{40}", item[key]), f"invalid {key} for {name}")
        for key in ("file", "record"):
            require(all(re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_.-]*", part)
                        for part in item[key].split("/")), f"unsafe {key} for {name}")
        record = (root / item["record"]).resolve(strict=True)
        require(record.is_relative_to(root) and item["record"].startswith(("docs/", "research/"))
                and record.suffix == ".md", f"invalid study for {name}")
        study = record.read_text(encoding="utf-8")
        require(commit in study and item["file"] in study and name in study,
                f"check the existing study citation for {name}")
        source = f"https://github.com/clickbytes/{name}/blob/{commit}/{item['file']}"
        tree = f"https://github.com/clickbytes/{name}/tree/{commit}"
        citation = f"[{item['use'].title()}](../{item['record']})"
        rows = [line for line in guide.splitlines() if line.startswith("| ")
                and f"]({tree})" in line]
        require(len(rows) == 1 and f"]({source})" in rows[0] and citation in rows[0],
                f"guide citation differs for {name}")
        entries[name] = item
    require(entries, "empty source catalog")
    return entries


def check_index(root, entries):
    # Canonical, minimal entries. No branch tracking, custom updates or nested fetch options.
    expected = "".join(
        f'[submodule "related/{n}"]\n\tpath = related/{n}\n'
        f'\turl = https://github.com/clickbytes/{n}.git\n' for n in sorted(entries)
    )
    require((root / ".gitmodules").read_text(encoding="utf-8") == expected,
            "unexpected path, URL or option in .gitmodules")
    require(git(root, "show", ":.gitmodules").decode().replace("\r\n", "\n") == expected,
            "staged .gitmodules differs from catalog")
    rows = git(root, "ls-files", "--stage", "-z").split(b"\0")
    actual = sorted(line for line in rows if line.startswith(b"160000 "))
    wanted = sorted(f"160000 {e['commit']} 0\trelated/{n}".encode() for n, e in entries.items())
    require(actual == wanted, "Git index and research revisions differ")


def check_checkout(root, item, required):
    name = item["project"]
    path = root / "related" / name
    require(path.resolve() == path, f"redirected checkout {name}")
    if not (path / ".git").exists():
        require(not required and (not path.exists() or not any(path.iterdir())),
                f"missing checkout for {name}")
        return False
    require(git(path, "rev-parse", "--verify", "HEAD").decode().strip() == item["commit"],
            f"checkout revision differs for {name}")
    oid = git(path, "rev-parse", "--verify", "HEAD:" + item["file"]).decode().strip()
    require(oid == item["blob"], f"source blob differs for {name}")
    file = path / item["file"]
    require(file.resolve() == file and file.is_file(), f"missing or redirected file for {name}")
    require(file.read_bytes().replace(b"\r\n", b"\n") ==
            git(path, "cat-file", "blob", oid).replace(b"\r\n", b"\n"),
            f"local changes to cited file for {name}")
    return True


def check(root, required=()):
    entries = validate_sources(root, load_json(root / CATALOG))
    check_index(root, entries)
    require(set(required) <= entries.keys(), "unknown required source")
    present = [name for name, item in entries.items()
               if check_checkout(root, item, name in required)]
    return len(entries), present


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require", nargs="+", default=[], metavar="PROJECT",
                        help="fail if any named checkout is missing")
    try:
        count, present = check(ROOT, parser.parse_args().require)
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as error:
        sys.exit(f"Source check failed: {error}")
    print(f"{count} source pins match the index. Verified {len(present)} local checkouts.")
    if present:
        print(", ".join(present))
