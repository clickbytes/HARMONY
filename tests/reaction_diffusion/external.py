"""Run the immutable G05.04 adapter for every previously verified record."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter_ns

from oracle import EXTERNAL, N, require

ROOT = Path(__file__).resolve().parents[2]
ADAPTER = ROOT/"adapters/external/adapter.py"
BASE = ROOT/"research/evidence/G05.04/verified.json"
PIN = "ab0f5e49e216b329a31570679a3f06e7720ce94aaa6b221e30aaec5cd1e8f3d3"


def sha(value):
    return sha256(value).hexdigest()


def external():
    saved = BASE.read_bytes()
    require(sha(saved.replace(b"\r\n", b"\n")) == PIN, "historical audit changed")
    expected = {(c["profile"], c["cells"]): c for c in json.loads(saved)["cases"]}
    cases = {}
    diagnostics = []
    for profile in EXTERNAL:
        for n in N:
            request = dict(format="harmony.external.column/1", profile=profile, cells=n,
                           units={"concentration": "mol/m3", "length": "m", "time": "s"})
            raw = (json.dumps(request, sort_keys=True, separators=(",", ":"))+"\n").encode()
            pin = expected[profile, n]
            require(sha(raw) == pin["request_sha256"], "request digest")
            start = perf_counter_ns()
            proc = subprocess.run([sys.executable, "-I", "-B", ADAPTER, "run"], cwd=ROOT,
                                  input=raw, timeout=25, capture_output=True)
            wall_ns = perf_counter_ns()-start
            require(proc.returncode == 0 and not proc.stderr, ("external", profile, n, proc.stderr))
            require(sha(proc.stdout) == pin["sha256"], ("external digest", profile, n))
            obj = json.loads(proc.stdout)
            require(obj["request"] == request, "request")
            cases[profile, n] = obj["result"]["samples_mol_m3"]
            diagnostics.append(dict(profile=profile, cells=n, wall_ns=wall_ns,
                                    bytes=len(proc.stdout), sha256=sha(proc.stdout),
                                    evaluations=obj["result"]["evaluations"]))
    return cases, diagnostics
