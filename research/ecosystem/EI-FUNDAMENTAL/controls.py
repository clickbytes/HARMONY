"""Independent consequences, mutation controls and live Rust control paths."""

from collections import Counter
import hashlib
import importlib.util
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SEED = "SEED/experiments/2026-12-07-iter107/results-k6.json"
CLOCK = "time-matters/directions/d5-subsystems/clock-agreement/quantum.csv"
DECODER = "knowledge/decoders/reference/src/lib.rs"
CODATA = "knowledge/constants/codata.json"
ATOMIC = set("direct spectral moment pair lookup compensated".split())
ALL = ATOMIC | {"isolation", "threshold", "clock"}


def oracle(key):
    if key in (
        "research/graph-plan.json",
        "research/ecosystem/EI-FUNDAMENTAL/protocol.md",
    ):
        return ALL
    if key in ("SEED-G/data/graphs/diffusion.json", "AVED/analysis/closure.py"):
        return set()
    if key == SEED:
        return {"moment", "pair", "compensated"}
    if key.startswith("PRISM/"):
        return ATOMIC | {"clock"}
    if key in ("research/reviews/G10.02.md", "research/seed-audit/sources.json"):
        return ATOMIC - {"direct", "spectral"}
    if any(
        s in key for s in ("G10.05", "R-TIME/", "experimental-models", "time-matters/")
    ):
        return {"clock"}
    if any(s in key for s in ("G10.04", "high_energy/", "iter164", "fastrun.py")):
        return {"threshold"}
    if any(
        s in key
        for s in ("impact/", "models.lock", "chemistry/", "G04.05", "consumers.json")
    ):
        return {"isolation"}
    assert any(
        s in key
        for s in ("G10.03", "generator", "GENERATOR", "constants/", "decoders/")
    )
    if key in (CODATA, DECODER, "knowledge/constants/si.json") or key.startswith(
        "sdk/generator/"
    ):
        return ATOMIC | {"isolation"}
    return ATOMIC


def execute(args, code, raw=b""):
    result = subprocess.run(args, input=raw, capture_output=True, timeout=20, cwd=ROOT)
    assert result.returncode == code, (args, result.returncode, result.stderr[:150])
    if code == 2:
        assert not result.stdout
    return result.stdout


def probe(cli, entries, pin):
    payload = dict(manifest=pin, withdraw=entries)
    raw = json.dumps(payload).encode()
    report = json.loads(execute(cli, 3, raw))
    assert set(report["reopen"]) == set().union(*(oracle(x["source"]) for x in entries))
    return report


def routing():
    info = importlib.util.spec_from_file_location("decision", HERE / "decision.py")
    app = importlib.util.module_from_spec(info)
    info.loader.exec_module(app)
    spec = app.load()
    assert set(spec["decisions"]) == ALL and not app.inspect(spec)
    keys = spec["inputs"]
    assert len(keys) == 37

    def entry(key):
        return dict(source=key, lf=keys[key]["lf"])

    def payload(items):
        return json.dumps(dict(manifest=app.PIN, withdraw=items)).encode()

    counts = Counter()
    for size in (1, 2):
        for subset in combinations(keys, size):
            lost = app.notice(payload(list(map(entry, subset))), spec)
            assert lost == set(subset)
            out = app.plan(spec, lost, {})
            expected = set.union(*(oracle(k) for k in subset))
            assert (
                set(out["reopen"]) == expected
                and set(out["retained"]) == ALL - expected
            )
            for key, causes in out["reopen"].items():
                assert causes == sorted(k for k in subset if key in oracle(k))
            assert not out["admissions"]
            counts[f"size_{size}"] += 1
    data = {k: app.read(k) for k, v in keys.items() if "revision" not in v}
    for path in data:
        for missing in (True, False):

            def altered(k):
                if k == path:
                    if missing:
                        raise FileNotFoundError(k)
                    return data[k] + b"\n"
                return data[k]

            changed = app.inspect(spec, altered)
            assert changed == {path: "unavailable" if missing else "changed"}
            out = app.plan(spec, {CLOCK}, changed)
            assert set(out["reopen"]) == oracle(CLOCK) | oracle(path)
            counts["file_changes"] += 1
    cli = [sys.executable, "-I", "-B", HERE / "decision.py", "--preview"]
    example = [entry(SEED), entry(CLOCK)]
    combined = probe(cli, example, app.PIN)
    assert json.loads((HERE / "preview.json").read_bytes()) == dict(
        manifest=app.PIN, withdraw=example
    )
    seed = entry(SEED)
    invalid = [
        b"",
        b"null",
        b"[]",
        b"{",
        b"\xff",
        b" " * 16385,
        payload([]),
        payload([seed] * 2),
        payload([dict(seed, lf="0" * 64)]),
        payload([dict(seed, source="../src/lib.rs")]),
        payload([dict(seed, source=False)]),
        payload([dict(seed, source=[])]),
        payload([dict(seed, extra=1)]),
        payload([None]),
        payload([True]),
        payload([[SEED, seed["lf"]]]),
        payload([seed]).replace(app.PIN.encode(), b"x"),
        payload([seed]).replace(b'"manifest":', b'"manifest":"x","manifest":'),
        payload([seed]).replace(b'"source":', b'"source":"x","source":'),
        payload([seed]).replace(b'"withdraw":', b'"run":true,"withdraw":'),
    ]
    for raw in invalid:
        execute(cli, 2, raw)
    execute(cli + ["extra"], 2, payload([seed]))
    counts["cli_refusals"] = len(invalid) + 1
    return dict(checks=dict(counts), paired_example=combined)


def legacy(exe):
    path = "registry/consumers.json"
    raw = (ROOT / path).read_bytes().replace(b"\r\n", b"\n")
    spec = json.loads(raw)
    assert not json.loads(execute([exe, "check"], 0))["changes"]
    results = {}
    for key in (DECODER, CODATA):
        item = dict(
            path=key,
            sha256_lf=spec["sources"][key]["sha256_lf"],
            reason="G10.06 sensitivity only",
        )
        notice = dict(
            registry_sha256_lf=hashlib.sha256(raw).hexdigest(), withdrawals=[item]
        )
        out = json.loads(execute([exe, "preview"], 3, json.dumps(notice).encode()))
        assert set(out["changes"]) == {key}
        assert "run:hydrogen@0.1.0" in out["stale"]
        assert all(x.startswith(("hydrogen/", "run:hydrogen")) for x in out["stale"])
        results[key] = dict(stale=sorted(out["stale"]), pending=out["pending"])
    return results


def main():
    if not __debug__ or len(sys.argv) != 3:
        raise SystemExit(
            "use Python without -O and supply generator and impact executables"
        )
    gen, impact = [Path(p).resolve(strict=True) for p in sys.argv[1:]]
    m, a, p, r = 9.1093837139e-31, 0.0072973525643, 2.79284734463, 10973731.568157

    def packet(name, **kwargs):
        return json.dumps([{name: kwargs}]).encode()

    direct = packet("direct", mass_kg=m, alpha=a)
    before = execute([gen], 0, direct)
    assert json.loads(before)[0]["experimental"] is False
    result = dict(routing=routing(), impact=legacy(impact))
    for mode, data in dict(
        spectral=dict(mass_kg=m, rydberg_per_m=r),
        pair=dict(mass_kg=m),
        lookup=dict(mass_kg=m),
        moment=dict(mass_kg=m, proton_ratio=p),
        compensated=dict(rydberg_per_m=r),
    ).items():
        raw = packet(mode, **data)
        execute([gen], 2, raw)
        run = execute([gen, "--experiment", mode], 0, raw)
        assert json.loads(run)[0]["experimental"] is True
        assert execute([gen], 0, direct) == before
    result.update(
        direct_sha256=hashlib.sha256(before).hexdigest(), opt_ins=5, default_refusals=5
    )
    print(json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()
