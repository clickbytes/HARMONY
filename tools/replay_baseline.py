"""Recheck G00.01 observations with only the Python standard library.

The committed CSV represents the supplied decimal scenario. The raw readings
are outputs of the separate Rust caller documented in research/baseline.md.
This never evaluates code from a run record or changes the review registry.
"""

import argparse
from decimal import Decimal as D, localcontext
import hashlib
from pathlib import Path
import sys

EVIDENCE = Path(__file__).resolve().parents[1] / "research/evidence/G00.01"
DIGESTS = {
    "exchange.csv": "80da7583a31fd6a7a50695f0424309c9e067856102e0fee34a77e152b06114fe",
    "probe.txt": "80c74b01382fd7de6ba864a1714521afe29417bfdf3b4b651ace2b935468edda",
    "lease.json": "4884e3200f2444a70692cf582aa11fe597a9a5af90fdee6e8dbd47d3009d8560",
    "handoff.json": "72dbee89872f0c7135bd48d62c246f7add1aa66985b8e70039b73b1ff81ece77",
    "commands.jsonl": "ab6a26f00c6fe94ecca3d2062db4131224767e13d82ea6986e9c63aa330e182b",
}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def trajectory(rows, raw=False):
    check(len(rows) == 31, "expected 31 samples")
    tolerance = D("1e-14") if raw else D("5.0001e-10")
    balance = D("1e-14") if raw else D("1.00002e-9")
    worst = [D(0)] * 3
    with localcontext() as ctx:
        ctx.prec = 80
        for t, row in enumerate(rows):
            timestamp, left, right = row.split(",")
            check(timestamp == str(t), "wrong sample clock")
            number = (lambda s: D.from_float(float(s))) if raw else D
            a, b = number(left), number(right)
            check(all(x.is_finite() and x >= 0 for x in (a, b)), "invalid stock")
            # Relaxation of A about its equilibrium, with B by conservation.
            ref = D("0.25") + D("0.75") * (-D(t) / 5).exp()
            errors = abs(a - ref), abs(b - (1 - ref)), abs(a + b - 1)
            check(max(errors[:2]) <= tolerance and errors[2] <= balance,
                  f"sample {t} violates the component or balance tolerance")
            worst = list(map(max, worst, errors))
    return worst


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, default=EVIDENCE)
    parser.add_argument("--compare-csv", type=Path,
                        help="also check a new example CSV against the frozen oracle")
    args = parser.parse_args()
    for name, digest in DIGESTS.items():
        data = (args.evidence / name).read_bytes()
        check(hashlib.sha256(data).hexdigest() == digest, f"changed evidence: {name}")
    samples = (args.evidence / "exchange.csv").read_text(encoding="ascii").splitlines()
    probe = (args.evidence / "probe.txt").read_text(encoding="ascii").splitlines()
    check(samples[0] == "seconds,a_mol,b_mol", "wrong units or columns")
    results = {"printed": trajectory(samples[1:]), "raw": trajectory(probe[:31], True)}
    if args.compare_csv is not None:
        rows = args.compare_csv.read_text(encoding="ascii").splitlines()
        check(rows and rows[0] == samples[0], "wrong comparison header")
        results["comparison"] = trajectory(rows[1:])
    for name, errors in results.items():
        print(name, "max errors A, B and balance (mol)", *(f"{v:.10g}" for v in errors))
    check(probe[31:] == [
        "max = Some([inf, 0.0])", "fraction = Some([1e250, 0.0])",
        "product = Some([1e300, 0.0])", "tail = Some([0.0, 1e300])",
        "ordinary controls passed",
    ], "baseline failure log mismatch")
    with localcontext() as ctx:
        ctx.prec = 480
        # The missing transient for the large rate ratio is below the
        # displayed precision. Avoid exponentiation of -1e200.
        tiny = D("1e-200")
        ratio = D("1e250") * tiny / (tiny + D("1e200"))
        early = D("1e300") * (1 - (-(tiny * tiny)).exp())
        late = D("1e300") * D(-800).exp()
        print("Lost components in the original run (mol)",
              *(f"{x:.12g}" for x in (ratio, early, late)))
    print("G00.01 reproduced. The original run has four numerical failures.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, ArithmeticError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(2)
