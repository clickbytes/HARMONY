"""H3 paired process comparison. Run once per campaign, preserving all samples."""
from collections import Counter
import math
from pathlib import Path
from statistics import median, quantiles
import subprocess
import sys
import threading
import time

import psutil

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import oracle  # noqa: E402
import study as s  # noqa: E402

ORDER = ["Adaptive", "Full", "Fixed", "Planned"]
REPEATS = 8192
LIMIT_NS = 3_000_000_000
clock = time.perf_counter_ns
require = s.require


def workload():
    return [(unequal, total, p*15625) for p in range(1, 64, 2)
            for unequal in [False, True] for total in [True, False]]


def expected(case, prices):
    unequal, total, _ = case
    candidates = [i for i in range(4) if (i != 0 or total) and (i != 1 or not unequal)]
    price = min(prices[i] for i in candidates)
    tied = [i for i in candidates if prices[i] == price]
    return tied[0], int(len(tied) > 1), 4-len(candidates)


def verify(row, strategy, cal, refs, decisions):
    prices = cal["prices"]
    require(row["strategy"] == strategy and s.encode(row["prices"]) == s.encode(prices),
            "strategy or prices")
    require(row["calls"] == len(refs)*REPEATS and 0 <= row["max_balance_mol"] <= 1e-12,
            "call count or balance")
    calls = Counter()
    if strategy in ("Adaptive", "Planned"):
        for i, _, _ in decisions:
            calls[i] += REPEATS
    else:
        calls[3 if strategy == "Full" else s.METHODS.index(cal["fixed"])] = row["calls"]
    factor = {"Adaptive": REPEATS, "Planned": 1}.get(strategy, 0)
    require(row["per_method"] == [calls[i] for i in range(4)] and
            row["decisions"] == len(refs)*factor and
            row["selectors_tied"] == sum(x[1] for x in decisions)*factor and
            row["rejected_by_gate"] == sum(x[2] for x in decisions)*factor, "decision counts")
    require(0 < row["loop_ns"] < LIMIT_NS and 0 <= row["setup_ns"] < LIMIT_NS, "clock")
    answers = row["answers_mol"]
    require(len(answers) == 128 and all(type(y) is float and math.isfinite(y) for y in answers),
            "numeric solution")
    error = max(abs(s.D.from_float(y)-r) for y, r in zip(answers, refs, strict=True))
    require(error <= s.D("1e-12"), "accuracy")
    return str(error)


def measured(path, strategy, cal, refs, decisions):
    start = clock()
    args = [str(path), strategy.lower(), *map(str, cal["prices"])]
    stop = threading.Event()
    memory = []
    with subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as child:
        def monitor():
            try:
                process = psutil.Process(child.pid)
                while not stop.is_set():
                    memory.append(process.memory_info().rss)
                    stop.wait(0.002)
            except psutil.Error:
                return
        watcher = threading.Thread(target=monitor)
        watcher.start()
        try:
            stdout, stderr = child.communicate(timeout=3)
        except subprocess.TimeoutExpired:
            child.kill()
            child.communicate()
            raise
        finally:
            stop.set()
            watcher.join()
        require(child.returncode == 0 and not stderr, "benchmark child")
    child_ns = clock()-start
    row = s.strict(stdout)
    err = verify(row, strategy, cal, refs, decisions)
    # Digest the same number of returned solution values for every strategy.
    tag = s.digest(s.encode(row["answers_mol"]))
    raw_tag = s.digest(stdout)
    wall_ns = clock()-start
    require(child_ns <= LIMIT_NS and wall_ns <= LIMIT_NS, "runtime budget")
    return dict(result=row, wall_ns=wall_ns, launch_through_capture_ns=child_ns,
                external_checks_ns=wall_ns-child_ns, max_error_mol=err, answers_sha256=tag,
                sampled_rss_bytes=max(memory, default=None), samples=len(memory),
                stdout_bytes=len(stdout), stdout_sha256=raw_tag)


def distribution(values):
    q = quantiles(values, n=4, method="inclusive")
    return dict(low=min(values), q1=q[0], median=median(values), q3=q[2], high=max(values))


def summarize(pairs, prep_ns):
    uses = len(pairs)
    require(uses == 12, "campaign length")
    summaries = {}
    ratios = {}
    times = {}
    for key in ORDER:
        rows = [group[key] for group in pairs]
        charge = 0 if key == "Full" else prep_ns
        costs = [r["wall_ns"] for r in rows]
        times[key] = [v+charge/uses for v in costs]
        summaries[key] = dict(cold_first_ns=costs[0]+charge, amortized_ns=distribution(times[key]),
                              wall_ns=distribution(costs),
                              loop_ns=distribution([r["result"]["loop_ns"] for r in rows]),
                              setup_ns=distribution([r["result"]["setup_ns"] for r in rows]),
                              external_checks_ns=distribution([r["external_checks_ns"] for r in rows]))
    for key in ORDER[1:]:
        xs = [a/b for a, b in zip(times["Adaptive"], times[key], strict=True)]
        ratios[key] = dict(ratio=distribution(xs), wins=sum(x < 1 for x in xs))
    overhead = [r["Adaptive"]["result"]["loop_ns"] - r["Planned"]["result"]["loop_ns"]
                for r in pairs]
    passed = all(ratios[k]["wins"] >= 10 and ratios[k]["ratio"]["median"] <= 0.9
                 for k in ("Full", "Fixed"))
    return dict(timing=summaries, adaptive_vs=ratios,
                repeated_selection_loop_difference_ns=distribution(overhead),
                useful_saving=passed)


def campaign(path, replicate=False):
    overall = clock()
    prior = oracle.locked()
    # A separate independent replication must calibrate its own build first.
    meta = s.capture(path) if replicate else prior
    require(s.environment(path) == meta["environment"], "different build or host, use --replicate")
    cal = meta["calibration"]
    start = clock()
    refs = [s.reference(*x) for x in workload()]
    decisions = [expected(x, cal["prices"]) for x in workload()]
    prepare_ns = clock()-start
    pairs = []
    histories = []
    seen = {}
    for n in range(12):
        pair = {}
        order = ORDER[n % 4:] + ORDER[:n % 4]
        histories.append(order)
        for key in order:
            row = measured(path, key, cal, refs, decisions)
            tag = row["answers_sha256"]
            require(seen.setdefault(key, tag) == tag, "changed repeated answers")
            pair[key] = row
        require(seen["Adaptive"] == seen["Planned"], "plan divergence")
        pairs.append(pair)
    summary = summarize(pairs, meta["calibration_ns"])
    return dict(blocks=pairs, order=histories, summary=summary, setup=meta,
                oracle_setup_ns=prepare_ns, campaign_ns=clock()-overall,
                replication=replicate, psutil=psutil.__version__)


if __name__ == "__main__":
    replicate = sys.argv[2:] == ["--replicate"]
    if replicate:
        sys.argv.pop()
    sys.stdout.buffer.write(s.encode(campaign(s.executable(), replicate))+b"\n")
