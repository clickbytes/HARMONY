"""Local build and verification entry point for the HARMONY research handbook."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
import time
from handbook_lib.package import ROOT, EDITIONS, build, current, make, verify


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser(
        "check", help="validate the staged inventory and local evidence in memory"
    )
    publish = sub.add_parser(
        "build", help="compile a new bundle from a clean Git checkout"
    )
    choose = publish.add_mutually_exclusive_group()
    choose.add_argument("--chapter", choices=EDITIONS[1:])
    choose.add_argument("--edition", choices=["all"], default="all")
    publish.add_argument("--output", type=Path)
    inspect = sub.add_parser("verify")
    inspect.add_argument("--bundle", type=Path, required=True)
    inspect.add_argument(
        "--expected", help="independently recorded SHA-256 of checksums.sha256"
    )
    args = parser.parse_args()
    start = time.monotonic()
    if args.command == "check":
        _, result = make("all")
    elif args.command == "build":
        choice = args.chapter or args.edition
        out = args.output or ROOT / "target/handbook" / (
            current() + ("-" + choice if args.chapter else "")
        )
        result = build(out.absolute(), choice)
        result["directory"] = str(out)
    else:
        result = verify(args.bundle.absolute(), args.expected)
    result["seconds"] = round(time.monotonic() - start, 3)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except (
        ValueError,
        TypeError,
        KeyError,
        IndexError,
        OSError,
        subprocess.SubprocessError,
        ImportError,
    ) as error:
        sys.exit(f"Handbook refused: {error}")
