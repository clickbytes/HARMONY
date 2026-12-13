"""Optional, offline check of already-present Git blobs. Never imports other projects."""

from decimal import Decimal
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys

repo = runpy.run_path(str(Path(__file__).with_name("account.py")))
require = repo["require"]


def check(root):
    frozen, local = repo["load_sources"]()
    # Commit and path strings are behind the hard-coded source digest in account.py.
    dirs = {
        name: (root / name).resolve(strict=True)
        for name in ("SEED", "SEED-G", "AVED", "dessert")
    }

    def git(name, *args):
        path = dirs[name]
        require((path / ".git").exists(), name + " must be a Git checkout")
        p = subprocess.run(
            ["git", "--no-replace-objects", "-C", str(path), *args],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=10,
            env={
                **os.environ,
                "GIT_NO_LAZY_FETCH": "1",
                "GIT_OPTIONAL_LOCKS": "0",
                "GIT_TERMINAL_PROMPT": "0",
            },
        )
        if p.returncode:
            raise ValueError(f"{name} git read failed, exit {p.returncode}")
        return p.stdout

    blobs = {}
    for full, digest in frozen["sha256_lf"].items():
        name, path = full.split("/", 1)
        revision = frozen["repositories"][name]
        data = git(name, "cat-file", "blob", revision + ":" + path).replace(
            b"\r\n", b"\n"
        )
        require(hashlib.sha256(data).hexdigest() == digest, full)
        blobs[full] = data
    for full, oid in frozen["gitlinks"].items():
        name, path = full.split("/", 1)
        row = (
            git(name, "ls-tree", frozen["repositories"][name], "--", path)
            .decode()
            .strip()
        )
        require(row == f"160000 commit {oid}\t{path}", full)
    triples = dict(frozen["codata2022"])
    for item in json.loads(local["knowledge/constants/codata.json"])["values"]:
        triples[item["id"]] = [
            item["value"],
            item["standard_uncertainty"],
            item["unit"],
        ]
    names = {
        "fine-structure constant": "alpha",
        "electron mass": "m_e",
        "electron mass energy equivalent in MeV": "me_energy",
        "proton mag. mom. to nuclear magneton ratio": "p",
        "Rydberg constant": "R_inf",
        "Hartree energy": "E_h",
        "Hartree energy in eV": "E_h_eV",
    }
    seen = set()
    for line in (
        blobs["SEED/data/codata-2022/allascii.txt"].decode("ascii").splitlines()
    ):
        fields = re.split(r"\s{2,}", line.strip())
        if fields[0] not in names:
            continue
        key = names[fields[0]]
        require(key not in seen and len(fields) in (3, 4), key)
        seen.add(key)
        expected = triples[key]
        for field, value in zip(fields[1:3], expected[:2], strict=True):
            require(
                Decimal(field.replace(" ", "")).as_tuple() == Decimal(value).as_tuple(),
                key + " digits",
            )
        require((fields[3] if len(fields) == 4 else "1") == expected[2], key + " unit")
    require(seen == set(triples), "incomplete table")
    folder = "SEED/experiments/2026-12-07-iter107/"
    entries = json.loads(blobs[folder + "results-k6.json"], parse_float=Decimal)
    require(len(entries) == frozen["search"]["targets"], "target count")
    for entry in frozen["search"]["comparisons"]:
        (row,) = [r for r in entries if r[0] == entry["name"]]
        values = [row[1], row[2], row[3]["6"], row[5]]
        keys = [
            "target",
            "u_relative_native",
            "error_relative_native",
            "native_corrected_p",
        ]
        require(values == [Decimal(entry[k]) for k in keys], "archived fit")
        (line,) = [
            v
            for v in blobs[folder + "output-decode.txt"].decode().splitlines()
            if v.startswith(row[0] + ":")
        ]
        require(line.endswith(entry["display"]), "decoded display")
    print(
        f"{len(blobs)} source hashes, two Git links, seven decimal triples and two archived matches verified"
    )


if __name__ == "__main__":
    require(
        len(sys.argv) == 2, "provide directory containing four trusted local checkouts"
    )
    check(Path(sys.argv[1]))
