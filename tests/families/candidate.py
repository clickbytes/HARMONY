"""Adversarial circuit states found during technical and numerical review."""

from pathlib import Path
import tempfile
import json
import subprocess
import sys

if len(sys.argv) != 2 or not __debug__:
    raise SystemExit("use Python without -O and supply harmony-families")
fixture = (
    Path(__file__).resolve().parents[2] / "knowledge/models/electrical/divider.json"
)
valid = dict(
    current_a=2,
    junction_v=8,
    drops_v=[4, 8],
    resistor_absorption_w=[8, 16],
    source_absorption_w=-24,
)
zero = dict(
    current_a=0,
    junction_v=0,
    drops_v=[0, 0],
    resistor_absorption_w=[0, 0],
    source_absorption_w=0,
)
with tempfile.TemporaryDirectory() as work:
    src = Path(work) / "source.json"
    state = Path(work) / "state.json"
    unexpected = []
    controls = []

    def test(name, raw, ok=False):
        controls.append(name)
        state.write_bytes(raw)
        run = subprocess.run(
            [sys.argv[1], "check", src, state], capture_output=True, timeout=10
        )
        if (
            run.returncode != (0 if ok else 2)
            or bool(run.stdout) != ok
            or bool(run.stderr) == ok
        ):
            unexpected.append(name)

    src.write_bytes(fixture.read_bytes())
    test("exact", json.dumps(valid).encode(), True)
    test(
        "small error",
        json.dumps(valid | dict(junction_v=8.000000000001)).encode(),
        True,
    )
    test(
        "chained drops",
        json.dumps(
            valid | dict(drops_v=[4, 8.000000000016], junction_v=8.000000000033)
        ).encode(),
    )
    test(
        "chained powers",
        json.dumps(
            dict(
                current_a=2.0000000000035,
                junction_v=8.000000000028,
                drops_v=[4.000000000007, 8.000000000014],
                resistor_absorption_w=[8.000000000027999, 16.000000000055998],
                source_absorption_w=-24.000000000042,
            )
        ).encode(),
    )
    doc = json.loads(fixture.read_bytes())
    doc["parameters"]["source_mv"] = 0
    src.write_bytes(json.dumps(doc).encode())
    test("zero", json.dumps(zero).encode(), True)
    test(
        "signed exact zero",
        json.dumps(zero).encode().replace(b": 0", b": -0.0e-500"),
        True,
    )
    for field in zero:
        for literal in [b"-1e-500", b"1e-500", b"1e500", b"1E-320", b"-5e-324"]:
            change = 999 if isinstance(zero[field], int) else [0, 999]
            data = json.dumps(zero | {field: change}).encode().replace(b"999", literal)
            test(field + " " + literal.decode(), data)
    print(json.dumps({"controls": len(controls), "unexpected": unexpected}))
    assert not unexpected
