"""Reproduce the reviewed scenario and recurrence table with the original references."""
import contextlib
from decimal import Decimal as D, localcontext
import io
import json
from pathlib import Path
import runpy
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "research/gaps"))
from audit import high_rate, lf, sha


def controls(network):
    original = json.loads(lf("research/evidence/G04.01/audit.json"))["high_rate"]
    with tempfile.TemporaryDirectory() as work:
        analytical = high_rate(Path(work), network)
        upper = (Path(work) / "upper.json").read_bytes()
    assert sha(upper) == original["input_sha256"] == analytical["input_sha256"]
    assert abs(analytical["curve"][-1]["error_mol"] - original["curve"][-1]["error_mol"]) <= 1e-13
    # The reviewed standalone script requires its executable path and runs all
    # controls on load. Execute that local test unmodified, without modifying the test module.
    args = sys.argv
    try:
        sys.argv = ["independent.py", str(network)]
        with contextlib.redirect_stdout(io.StringIO()):
            recurrence = runpy.run_path(str(ROOT / "tests/network/independent.py"))["solution"]
    finally:
        sys.argv = args
    matrices = json.loads(lf("research/evidence/G03.02/comparison.json"))["cases"]
    records = {}
    for case in ("pair", "ramp", "upper"):
        data = upper if case == "upper" else lf(f"knowledge/models/networks/{case}.json")
        scenario = json.loads(data, parse_int=D, parse_float=D)
        stocks = [list(map(float, r[:3])) for r in recurrence(scenario)]
        assert len(stocks) == 31
        if case in matrices:
            basis = matrices[case]["matrix_points"]
            assert max(abs(x - y) for row, m in zip(stocks, basis, strict=True)
                       for x, y in zip(row, m[:3], strict=True)) <= 1e-13
        records[sha(data)] = {"id": case, "stock_mol": stocks}
    reference = {"format": "harmony.network-reference/1", "method": "decimal85-recurrence180",
                 "seconds": list(range(31)), "cases": records}
    return upper, (json.dumps(reference, sort_keys=True, separators=(",", ":"))+"\n").encode()


def verify(network):
    with localcontext() as ctx:
        ctx.prec = 85
        data = controls(network)
    for name, raw in zip(("upper.json", "reference.json"), data, strict=True):
        assert (HERE / name).read_bytes().replace(b"\r\n", b"\n") == raw, name
    return json.loads(data[1])


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Supply the local harmony-network executable using unoptimized Python")
    print("Verified three controls and", len(verify(Path(sys.argv[1]).resolve(strict=True))["seconds"]), "times")
