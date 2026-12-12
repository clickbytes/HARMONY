"""Deterministic differential test for the G01.01 scalar implementation.

Only Python, rustc and the local module are needed. The oracle computes
transition probabilities in decimal, independently of Rust's evaluation.
"""

import argparse
from decimal import Decimal as D, localcontext
import hashlib
import json
import math
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
MIN = D.from_float(sys.float_info.min)
MAX = sys.float_info.max
TINY = math.ulp(0.0)

# Keep the adapter fixed. Feed only numbers to its stdin.
PROBE = """
mod exchange;
fn main() {
    for row in std::io::stdin().lines() {
        let line = row.unwrap();
        let data: Vec<f64> = line.split_whitespace().map(|x| x.parse().unwrap()).collect();
        let [a,b,k,r,t] = data[..] else { panic!("wrong input shape") };
        match exchange::exchange(a,b,k,r,t) {
            Some([a,b]) => println!("{a:?} {b:?}"),
            None => println!("refused"),
        }
    }
}
"""


def cases():
    fixed = [
        (MAX, 0., 0., 1., 0.086),
        (1e250, 0., 1e-200, 1e200, 1.),
        (1e300, 0., 1e-200, 0., 1e-200),
        (1e300, 0., 1., 0., 800.),
        (1e300, 0., TINY, 1e200, 1.),
        (1., 3., 1e300, 1e300, 1e300),
        (1., 0., 1., 0., 800.),
        (1., 0., 1e-200, 0., 1e-200),
        (1., 0., 1., 0., 709.),
        (TINY, 1., 0., 1., 0.),
        (TINY, TINY, 0., 0., 1.),
    ]
    for a, b, k, r, t in fixed:
        yield a, b, k, r, t
        yield b, a, r, k, t
    for stock in (1e-300, 1., 1e100, 1e300):
        for t in (TINY, 1e-310, 1e-15, 0.05, 0.5, 1., 699., 708., 744., 745.,
                  750., 800., 1000., 1200., 1400., 1500., MAX):
            yield stock, 0., 1., 0., t
    rng = random.Random(20261212)

    def positive():
        return math.ldexp(0.5 + rng.random() / 2, rng.randint(-1073, 1022))

    for i in range(4096):
        a, b, k, r, t = (positive() for _ in range(5))
        if i % 2 == 0:
            b = 0.
        if i % 3 == 0:
            r = 0.
        if i % 5 == 0:
            # Exercise the exponential region even at very different rates.
            candidate = rng.uniform(0., 1450.) / max(k, r)
            if math.isfinite(candidate):
                t = candidate
        yield a, b, k, r, t


def oracle(row):
    a, b, k, r, t = map(D.from_float, row)
    rate = k + r
    z = rate * t
    if not z:
        return a, b
    if z > 2000:
        survival, moved = D(0), D(1)
    else:
        survival = (-z).exp()
        if z < D("1e-3"):
            moved = term = z
            for n in range(2, 60):
                term *= -z / n
                updated = moved + term
                if updated == moved:
                    break
                moved = updated
        else:
            moved = 1 - survival
    ab = moved * k / rate
    ba = moved * r / rate
    return (a * (survival + ba) + b * ba,
            b * (survival + ab) + a * ab)


def measure(row, result):
    a, b, k, r, t = row
    expected = oracle(row)
    # A finite duration with positive initial stock always retains a positive
    # mathematical transient, including when Decimal truncates it above.
    identity = t == 0 or (not a and not b) or (not k and not r) or (not a and not r) or (not b and not k)
    below = not identity and any(x < MIN for x in expected)
    if result == "refused":
        if below:
            return "below_domain", D(0), D(0)
        return "unexpected_refusal", D(0), D(0)
    actual = tuple(map(D.from_float, map(float, result.split())))
    if len(actual) != 2 or not all(x.is_finite() and x >= 0 for x in actual):
        return "invalid_result", D(0), D(0)
    if below:
        return "unsupported_accepted", D(0), D(0)
    if identity and actual != (D.from_float(a), D.from_float(b)):
        return "identity_error", D(0), D(0)
    err = max(abs(x - y) / y if y else D(int(x != 0))
              for x, y in zip(actual, expected))
    total = D.from_float(a) + D.from_float(b)
    residual = abs(sum(actual) - total) / total if total else abs(sum(actual))
    ok = err <= D("1e-12") and residual <= D("2e-15")
    return "pass" if ok else "tolerance", err, residual


def run(release):
    corpus = list(cases())
    data = "".join(" ".join(map(repr, row)) + "\n" for row in corpus).encode("ascii")
    source = ROOT / "src/exchange.rs"
    with tempfile.TemporaryDirectory(prefix="harmony-exchange-") as tmp:
        tmp = Path(tmp)
        shutil.copyfile(source, tmp / "exchange.rs")
        (tmp / "probe.rs").write_text(PROBE, encoding="utf-8")
        exe = tmp / ("probe.exe" if sys.platform == "win32" else "probe")
        subprocess.run(["rustc", "--edition=2024", *(["-O"] if release else []),
                        "probe.rs", "-o", str(exe)], cwd=tmp, check=True, timeout=60)
        output = subprocess.run([str(exe)], cwd=tmp, input=data, capture_output=True,
                                check=True, timeout=30).stdout
    counts, examples = {}, {}
    worst, balance = D(0), D(0)
    with localcontext() as ctx:
        ctx.prec = 130
        for row, result in zip(corpus, output.decode("ascii").splitlines(), strict=True):
            kind, error, residual = measure(row, result)
            counts[kind] = counts.get(kind, 0) + 1
            if kind not in ("pass", "below_domain"):
                examples.setdefault(kind, {"input": row, "actual": result})
            worst, balance = max(worst, error), max(balance, residual)
    return {
        "cases": len(corpus), "optimized": release,
        "source_sha256_lf": hashlib.sha256(source.read_text(encoding="utf-8").encode()).hexdigest(),
        "corpus_sha256": hashlib.sha256(data).hexdigest(),
        "results_sha256": hashlib.sha256(output).hexdigest(),
        "counts": counts, "first_failure_by_category": examples,
        "max_relative_component_error": str(+worst),
        "max_relative_balance_residual": str(+balance),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", action="store_true")
    args = parser.parse_args()
    report = run(args.release)
    print(json.dumps(report, indent=2, sort_keys=True))
    sys.exit(1 if report["first_failure_by_category"] else 0)
