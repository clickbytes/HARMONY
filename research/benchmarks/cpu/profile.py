"""Matched end-to-end Windows CPU trials. Use the fixed, trusted release binaries."""

import hashlib
from itertools import permutations
import json
from pathlib import Path
import platform
from statistics import median
import subprocess
import sys
import time

import psutil

ROOT = Path(__file__).resolve().parents[3]
PINS = {
    "research/graph-plan.json": "49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8",
    "research/reviews/G03.05.md": "ae0a681330231506acb348896bde153e251b3db539fe1f93ce35b0c508d9a648",
    "research/reviews/G03.06.md": "0fba088b40c0afce53bdc8bd7a284b9c87eef35d7ed6f5ca79cd3f3c9f436845",
    "research/reviews/G09.03.md": "acd4d5b993296d8480fb4f0095a521c0dbc3eb0713cbfc23f881b3f8a42ff16a",
    "research/reviews/G10.01.md": "1e169814af1ffd62ed6c1d5cc067bac9871cfb08ac491feeed9caac5588cd311",
    "research/evidence/G09.03/audit.json": "9e9afbc6d69f5c9c6d9d3d316d4c1c667b10088f15b88389b0c5190dea4ab965",
    "research/evidence/G10.01/audit.json": "93644350680e4714b8fdc2cd8b6437871c1645e2081c87a01a10980420a3addd",
    "knowledge/constants/si.json": "86b45aa14f0362d6dc1b872d59fc8b2dd212b3526b816de5a57c34aab068da19",
    "research/experiments/R-H1/criteria.md": "c7c25cbd0bb9be2ff7922e93d6e8ec5b73e46150001f6ce24a628dbead3075e2",
    "research/benchmarks/protocol.md": "02050b6e9ce47db6cc22c61fad87417077240d2f2912a09cb24c8ad40916f4b2",
    "knowledge/models/gravity/src/lib.rs": "2da182552ad3046ddcdc766d52446f9256acc003c444a691101da83fe99c431e",
    "knowledge/models/gravity/src/main.rs": "203a23aff9834e94345e41aa14e60f112d5424663873d5d0527cba35033d8a68",
    "knowledge/models/gravity/Cargo.toml": "87b06c852bb148015d7308796dff505f0b52f0be9af9b22d1b87112613ca8ad3",
    "knowledge/models/gravity/Cargo.lock": "99ebde7cfff2f287937d6397a6d23dc8925900541081b883468bc4b680e05b27",
    "knowledge/models/quantum/src/lib.rs": "8ad8a134f64a5f34c9f12460a59347813b4db156bd35b9a42214b1e33b7f0367",
    "knowledge/models/quantum/src/main.rs": "e7d4375bb554e5844e310299b7f19ab4e44c935285023c19bddd6ca6078e4eb0",
    "knowledge/models/quantum/Cargo.toml": "0b9ad9b59cca47d9f3fb170f9bb746bd5a1805911e85e8dd59de201e8cea8b1e",
    "knowledge/models/quantum/Cargo.lock": "6ac7c3b9995ad9c7e330701a244a5d33bdf504ed2453b6950a7b1ca7d0edb5f4",
    "research/benchmarks/cpu/protocol.md": "6c72b53366883736572f71405beb2888f3fc18f4ca3e5152d8bcbc7dc5c96809",
    "backends/cpu/Cargo.toml": "0e84609430cc482aa875073697d151ac07366c4374ef3e83b7f6e8c9c7765a4e",
    "backends/cpu/Cargo.lock": "613f5f09676c1ae4df5ecb5168029ef59d6be4b38b909c21216bd50055db389f",
    "backends/cpu/src/main.rs": "485760851dd3fd2f14654a73f02e514d3c747f39992898a55c105f1f5963820a",
}
PROFILES = ("gravity", "spin")
WORKERS = (1, 2, 4)
ORDERS = list(permutations(WORKERS)) * 2


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def verify_files():
    for path, expected in PINS.items():
        raw = (ROOT / path).read_bytes().replace(b"\r\n", b"\n")
        if sha(raw) != expected:
            raise ValueError(f"pin mismatch {path}")


def select_gravity(raw):
    # Preserve the exact float text of each selected object.
    text = raw.decode("ascii")
    decoder = json.JSONDecoder()
    selected = []
    start = 1
    for i in range(40):
        obj, end = decoder.raw_decode(text, start)
        if obj["steps"] == 131072:
            assert obj["case"] == len(selected) and len(obj["frames"]) == 257
            selected.append(text[start:end].encode() + b"\n")
        start = end + 1
    assert start == len(raw) and len(selected) == 8
    return b"".join(selected)


def prepare(gravity, spin):
    start = time.perf_counter_ns()
    full = subprocess.check_output([gravity, "--grid"], timeout=10)
    q = subprocess.check_output([spin], timeout=10)
    gstats = json.loads((ROOT / "research/evidence/G09.03/audit.json").read_bytes())
    qstats = json.loads((ROOT / "research/evidence/G10.01/audit.json").read_bytes())
    assert sha(full) == gstats["sha256"] and gstats["finest"] == 8
    assert (
        sha(q) == qstats["stream_sha256"] and qstats["probability_misses"]["4096"] == 0
    )
    lines = [
        line for line in q.splitlines(keepends=True) if json.loads(line)[1] == 4096
    ]
    assert len(lines) == 35 and all(len(json.loads(x)[3]) == 33 for x in lines)
    streams = dict(gravity=select_gravity(full), spin=b"".join(lines))
    descriptors = {}
    for name, b in streams.items():
        assert 65536 < len(b) <= 2**21
        descriptors[name] = dict(
            bytes=len(b), sha256=sha(b), records=len(b.splitlines())
        )
    elapsed = time.perf_counter_ns() - start
    return streams, descriptors, dict(ns=elapsed, source_bytes=[len(full), len(q)])


def match(payload, target, pin):
    if len(payload) != len(target) or sha(payload) != pin or payload != target:
        raise ValueError("unmatched trajectory bytes")


def controls(exe, streams, ref):
    bad = [
        [],
        ["unknown", "1"],
        ["gravity", "3"],
        ["spin", "0"],
        ["gravity", "4", "extra"],
        ["spin", "8"],
        ["spin", "01"],
        ["gravity", "-1"],
        ["spin"],
    ]
    for args in bad:
        r = subprocess.run([exe, *args], capture_output=True, timeout=10)
        assert r.returncode == 2 and not r.stdout
    refused = 0
    for key, b in streams.items():
        for payload in [b[:-1], b + b"\n", bytes([b[0] ^ 1]) + b[1:], b[::-1]]:
            try:
                match(payload, b, ref[key]["sha256"])
            except ValueError:
                refused += 1
    assert refused == 8
    return {"cli": len(bad), "changed": refused}


def trial(exe, profile, workers, streams, ref):
    args = [exe, profile, str(workers)]
    start = time.perf_counter_ns()
    with subprocess.Popen(
        args,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        bufsize=0,
    ) as proc:
        try:
            # The Rust process computes and encodes the whole batch before the
            # first write. At this point the unread output exceeds the pipe.
            first = proc.stdout.read(1)
            assert first
            memory = psutil.Process(proc.pid).memory_info()
            tail, err = proc.communicate(timeout=10)
            assert not err and proc.returncode == 0
        except BaseException:
            if proc.poll() is None:
                proc.kill()
            raise
    payload = first + tail
    match(payload, streams[profile], ref[profile]["sha256"])
    elapsed = time.perf_counter_ns() - start
    peak = memory.peak_wset
    assert 0 < elapsed <= 10_000_000_000 and 0 < memory.rss <= peak <= 2**28
    return dict(
        workers=workers,
        ns=elapsed,
        rss=memory.rss,
        peak=peak,
        bytes=len(payload),
        sha256=ref[profile]["sha256"],
    )


def summary(blocks):
    assert len(blocks) == 12
    by_worker = {k: [] for k in WORKERS}
    for block, order in zip(blocks, ORDERS, strict=True):
        assert [x["workers"] for x in block] == list(order)
        for sample in block:
            by_worker[sample["workers"]].append(sample["ns"])
    result = {}
    for k, times in by_worker.items():
        ratios = [a / b for a, b in zip(by_worker[1], times, strict=True)]
        wins = sum(x > 1 for x in ratios)
        mid = median(ratios)
        result[str(k)] = dict(
            median_ns=median(times),
            min_ns=min(times),
            max_ns=max(times),
            mad_ns=median(abs(t - median(times)) for t in times),
            wins=wins,
            paired=mid,
            benefit=wins >= 10 and mid > 1.05,
            max_peak=max(
                x["peak"] for block in blocks for x in block if x["workers"] == k
            ),
        )
    return result


def metadata(paths):
    import winreg

    with winreg.OpenKey(
        winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0"
    ) as key:
        name = winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
    return dict(
        cpu=name,
        physical=psutil.cpu_count(logical=False),
        logical=psutil.cpu_count(),
        affinity=psutil.Process().cpu_affinity(),
        ram=psutil.virtual_memory().total,
        system=platform.system(),
        machine=platform.machine(),
        os_version=platform.version(),
        python=platform.python_version(),
        psutil=psutil.__version__,
        rustc=subprocess.check_output(["rustc", "-Vv"], timeout=10, text=True),
        exe_sha256=[sha(x.read_bytes()) for x in paths],
    )


def main():
    if (
        not __debug__
        or len(sys.argv) != 5
        or sys.argv[4] not in ("--measure", "--check")
    ):
        raise SystemExit(
            "use Python without -O, CPU, gravity, quantum executables and --check or --measure"
        )
    verify_files()
    paths = [Path(p).resolve(strict=True) for p in sys.argv[1:4]]
    exe, gravity, spin = paths
    streams, ref, setup = prepare(gravity, spin)
    negative = controls(exe, streams, ref)
    if sys.argv[4] == "--check":
        for key in PROFILES:
            for n in WORKERS:
                match(
                    subprocess.check_output([exe, key, str(n)], timeout=10),
                    streams[key],
                    ref[key]["sha256"],
                )
        print(json.dumps(dict(reference=ref, controls=negative)))
        return
    if sys.platform != "win32":
        raise SystemExit("use Windows for peak working set and --measure")
    meta = metadata(paths)
    out = {}
    for key in PROFILES:
        warm = [trial(exe, key, n, streams, ref) for n in WORKERS]
        blocks = [[trial(exe, key, n, streams, ref) for n in order] for order in ORDERS]
        out[key] = dict(warm=warm, blocks=blocks, summary=summary(blocks))
    print(
        json.dumps(
            dict(meta=meta, reference=ref, setup=setup, controls=negative, results=out),
            allow_nan=False,
        )
    )


if __name__ == "__main__":
    main()
