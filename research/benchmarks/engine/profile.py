"""Measure the reviewed CPU workflows, including validation and refusal."""
import hashlib
import json
from pathlib import Path
import platform
import statistics
import subprocess
import sys
import tempfile
import threading
import time

import psutil

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "apps/workbench"))
from session import Session, parameters, source


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def measure(action):
    stop = threading.Event()
    sampler = psutil.Process()
    peak = 0

    def sample():
        nonlocal peak
        while not stop.is_set():
            total = 0
            for proc in [sampler, *sampler.children(recursive=True)]:
                try:
                    total += proc.memory_info().rss
                except psutil.NoSuchProcess:
                    continue
            peak = max(peak, total)
            stop.wait(0.002)

    thread = threading.Thread(target=sample)
    thread.start()
    start = time.perf_counter_ns()
    try:
        row = action()
        row["total_ns"] = time.perf_counter_ns() - start
    finally:
        stop.set()
        thread.join()
    return dict(sampled_peak_rss_bytes=peak, **row)



def timed(stages, name, action):
    start = time.perf_counter_ns()
    try:
        return action()
    finally:
        stages.setdefault(name, []).append(time.perf_counter_ns() - start)


def run(cli, producer):
    expected = json.loads((ROOT / "research/evidence/G15.06/results.json").read_bytes())
    closed = json.loads((ROOT / "research/evidence/G15.04/results.json").read_bytes())["baseline"]

    def exchange():
        stages = {}

        class MeasuredSession(Session):
            def _cli(self, status, *args):
                return timed(stages, args[0], lambda: super(MeasuredSession, self)._cli(status, *args))

        with tempfile.TemporaryDirectory() as work:
            fields = timed(stages, "load_template", lambda: parameters(source()))
            record = MeasuredSession(cli, Path(work) / "session").submit(fields)
            assert sha(record.raw.replace(b"\r\n", b"\n")) == closed["input_sha256_lf"]
            assert sha(record.trace) == closed["trace_sha256"] and len(record.rows) == 31
            return dict(stages_ns=stages, trace_sha256=sha(record.trace))

    def history():
        stages = {}

        def command(name, argv, payload=None):
            return timed(stages, name, lambda: subprocess.run(
                argv, input=payload, capture_output=True, timeout=10))

        produced = command("produce", [producer])
        assert produced.returncode == 0 and not produced.stderr
        assert sha(produced.stdout) == expected["producer_sha256"]
        args = [cli, "history", "pooled", "--json"]
        observed = command("pipe_and_observe", args, produced.stdout)
        assert observed.returncode == 0 and not observed.stderr
        assert sha(observed.stdout) == expected["views"]["pooled"]["stdout_sha256"]
        bad = produced.stdout.replace(b'"pooled_mol":1e-18', b'"pooled_mol":2e-18', 1)
        assert bad != produced.stdout
        refused = command("refusal", args, bad)
        error = json.loads(refused.stdout)
        assert refused.returncode == 2 and refused.stderr
        assert error["error_code"] == "history_input" and "observations" not in error
        return dict(stages_ns=stages, transferred_bytes=len(produced.stdout), refusal_exit=2,
                    stdout_sha256=sha(observed.stdout))

    binaries = [sha(p.read_bytes()) for p in (cli, producer)]
    assert binaries == ["ef59393ce778ec142ccd834da14216272c5b7a93a29613e99f1508a5a2e970bc","cc13979d54a9328ca276f783a6ee323b9593c7ea88186eeb9b95ed73d0e805eb"], "benchmark binary pin changed"
    meta = dict(platform=platform.platform(), cpu=platform.processor(), logical=psutil.cpu_count(),
                python=platform.python_version(), psutil=psutil.__version__,
                binary_sha256=binaries)
    print(json.dumps({"environment": meta}), flush=True)
    records = {name: [] for name in ("exchange", "history")}
    for index in range(14):
        for name, action in (("exchange", exchange), ("history", history)):
            try:
                row = measure(action)
            except Exception:
                print(json.dumps(dict(workflow=name, repetition=index, status="failed")), flush=True)
                raise
            print(json.dumps(dict(workflow=name, repetition=index, warmup=index < 2, **row)), flush=True)
            if index >= 2:
                records[name].append(row)
    summary = {}
    for name, rows in records.items():
        median = lambda stage: statistics.median(
            sum(row["stages_ns"].get(stage, [])) / 1e6 for row in rows)
        summary[name] = dict(
            median_ms=statistics.median(r["total_ns"] / 1e6 for r in rows),
            peak_sampled_rss_bytes=max(r["sampled_peak_rss_bytes"] for r in rows),
            stages_ms={stage: median(stage) for stage in rows[0]["stages_ns"]},
        )
    print(json.dumps(dict(summary=summary)), flush=True)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 3:
        raise SystemExit("Supply the local harmony and harmony-compartment binaries.")
    run(*(Path(path).resolve(strict=True) for path in sys.argv[1:]))
