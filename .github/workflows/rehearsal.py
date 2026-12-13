"""Exercise reviewed fixtures with two trusted, locally built executables."""

import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
PINS = {
    "research/graph-plan.json": "49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8",
    "research/reviews/G03.06.md": "0fba088b40c0afce53bdc8bd7a284b9c87eef35d7ed6f5ca79cd3f3c9f436845",
    "research/reviews/G04.04.md": "29af6d3db82c1dbb6e00156b69f2a2af90bf6df8fc70aa0975648c018df42713",
    "research/reviews/G05.03.md": "f24eb38726d4185e790f71630a6dea1ab2dfdab610aec4d0492b60b1b0ba9605",
    "Cargo.toml": "eeddebdb35931d516f1796dcc8a70703431862c6de7ea8c9f4fe42d818b4f1cb",
    "Cargo.lock": "0906cd93c78fe598e34522ef068f6d4f53e03033cd94f62dbad6e2b92b1fd740",
    "examples/exchange.rs": "373d809772ec68e951749ab8e15ef403d780ca1107efc95c9408d6624e80b34e",
    "docs/spec/exchange.json": "05fca20f1ecfd6aa184d367cdb30d451be01d6bd9c3b55e6d62ae7ec70d5727d",
    "docs/spec/thermal.json": "301b19f7a0b17a4f6b36c3cc2fc49ec6446e47746eab62a919c289960f842e75",
    "research/runs/manifest-index.json": "79c4c46ddc2172fe6973c385f205060139e3838192a2bac31332facd4e76590d",
    "docs/spec/scenario-v1.schema.json": "00bd77083fffd9f6d16aa5be6e71e37767328c04f12bfabe2122fba9d706015b",
    "docs/spec/run-v1.schema.json": "7b3273304e162e67edad48104537e70e0dcd7fd3011dd6640fe166fbd338e15a",
    "docs/CLI.md": "392d968a69d5128212c0b942367c3cc3e55e219967c7f3bc01156444abb5c31a",
    "research/baseline.md": "413da7c0d04437f96eccd782b7c4013a41f21faac23a5d87aaf9b1b734aa5d99",
    "tools/compare_consumers.py": "3277e56dd14d93466286316431d4b65cdfbacca172b3d0fb297380bc3b46000b",
    "tests/cli.rs": "259a7e6abbd55caded3aab5ccce77122cbd5c0a6f4b6a83b043d10ad67863a53",
    "research/evidence/G00.01/exchange.csv": "80da7583a31fd6a7a50695f0424309c9e067856102e0fee34a77e152b06114fe",
    "tools/graph_plan.py": "5ff6dc98ee9bc92e676df6b8be82ae470b07e2922f2310e09f1d34ccec133e2a"
}


def invoke(command, code=0):
    result = subprocess.run(command, cwd=ROOT, capture_output=True, timeout=30)
    if result.returncode != code:
        raise RuntimeError((command, result.returncode, result.stdout, result.stderr))
    return result.stdout


def controls(cli, scratch, name):
    def expect(code, status, *args):
        data = json.loads(invoke([cli, *args, "--json"], code))
        if data["status"] != status:
            raise ValueError(data)

    original = ROOT / "docs/spec" / f"{name}.json"
    out = scratch / name
    expect(0, "completed", "run", original, "--out", out)
    expect(0, "verified", "verify", out, "--input", original)
    expect(3, "io_error", "run", original, "--out", out)
    expect(0, "verified", "verify", out, "--input", original)
    with (out / "trace.csv").open("ab") as trace:
        trace.write(b"altered\n")
    expect(4, "simulation_error", "verify", out, "--input", original)
    future = scratch / f"{name}.json"
    scenario = json.loads(original.read_bytes())
    scenario["format"] = "harmony.scenario/999"
    future.write_bytes(json.dumps(scenario).encode())
    expect(2, "invalid_input", "validate", future)


def main(cli, example):
    for path, digest in PINS.items():
        raw = (ROOT / path).read_bytes().replace(b"\r\n", b"\n")
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError(f"Unreviewed change to {path}")
    old = (ROOT / "research/evidence/G00.01/exchange.csv").read_bytes()
    if invoke([example]).replace(b"\r\n", b"\n") != old.replace(b"\r\n", b"\n"):
        raise ValueError("Original example output changed")
    compare = [sys.executable, "-E", "-s", "-B", ROOT / "tools/compare_consumers.py"]
    archived = json.loads(invoke(compare))
    with tempfile.TemporaryDirectory(prefix="HARMONY migration ") as folder:
        scratch = Path(folder)
        fresh = scratch / "new"
        audit = json.loads(invoke([*compare, "--binary", cli, "--out", fresh]))
        with (fresh / "exchange/trace.csv").open(encoding="ascii", newline="") as stream:
            rows = csv.reader(stream)
            display = [",".join(next(rows))]
            for t, a, b in rows:
                display.append(f"{int(float(t))},{float(a):.9f},{float(b):.9f}")
        if display != old.decode("ascii").splitlines():
            raise ValueError("Nine-decimal migration mismatch")
        for name in ("exchange", "thermal"):
            controls(cli, scratch, name)
    print(json.dumps({"archived_errors": archived["max_absolute_errors"],
                      "current_errors": audit["max_absolute_errors"],
                      "binary_sha256": audit["runs"]["exchange"]["binary_sha256"],
                      "rows_migrated": len(display) - 1, "controls_per_fixture": [3, 4, 2]}))


if __name__ == "__main__":
    main(*(Path(arg).resolve(strict=True) for arg in sys.argv[1:]))
