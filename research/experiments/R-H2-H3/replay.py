"""Audit the immutable pilot without repeating the timed campaign."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import benchmark as b  # noqa: E402
import oracle  # noqa: E402
import study as s  # noqa: E402

H2 = "b225d0166ee67cd9110713836478ffe80e5e694d4c29c73776a5223760763c8c"
H3 = "47b5c6eaf8e03560904758a651e9413966e4c164e5083ed3cf75c0caf53b3287"
require = s.require


def archived(name, pin):
    raw = (s.EVIDENCE / name).read_bytes()
    require(s.digest(raw.replace(b"\r\n", b"\n")) == pin, "archive changed")
    return s.strict(raw)


def timing(h3, meta):
    require(h3["setup"] == meta and h3["replication"] is False, "wrong campaign")
    cal = meta["calibration"]
    references = [s.reference(*x) for x in b.workload()]
    decisions = [b.expected(x, cal["prices"]) for x in b.workload()]
    totals = dict(calls=0, decisions=0, rejections=0, ties=0)
    errors, balances, outputs, memory = [], [], [], []
    tags = {}
    for i, (block, recorded) in enumerate(zip(h3["blocks"], h3["order"], strict=True)):
        order = b.ORDER[i % 4:] + b.ORDER[:i % 4]
        require(recorded == order and set(block) == set(order), "changed block order")
        for key in recorded:
            run = block[key]
            row = run["result"]
            error = b.verify(row, key, cal, references, decisions)
            require(error == run["max_error_mol"], "changed error")
            wall = run["wall_ns"]
            capture = run["launch_through_capture_ns"]
            require(row["setup_ns"] + row["loop_ns"] <= capture <= wall <= b.LIMIT_NS and
                    wall == capture + run["external_checks_ns"], "changed timing")
            tag = s.digest(s.encode(row["answers_mol"]))
            require(tags.setdefault(key, tag) == run["answers_sha256"] == tag, "changed answers")
            errors.append(s.D(error))
            balances.append(row["max_balance_mol"])
            outputs.append(run["stdout_bytes"])
            if run["sampled_rss_bytes"] is not None:
                memory.append(run["sampled_rss_bytes"])
            totals["calls"] += row["calls"]
            totals["decisions"] += row["decisions"]
            totals["rejections"] += row["rejected_by_gate"]
            totals["ties"] += row["selectors_tied"]
    require(tags["Adaptive"] == tags["Planned"], "different planned solutions")
    derived = b.summarize(h3["blocks"], meta["calibration_ns"])
    require(s.encode(derived) == s.encode(h3["summary"]), "changed ratios")
    return dict(**totals, peak_error_mol=str(max(errors)), peak_balance_mol=max(balances),
                returned_bytes=[min(outputs), max(outputs)], measured_children=len(memory),
                sampled_child_peak=max(memory, default=None), useful_saving=derived["useful_saving"])


def verify(path):
    meta = oracle.locked()
    h2 = archived("h2.json", H2)
    h3 = archived("h3.json", H3)
    prices = meta["calibration"]["prices"]
    data, cost = s.invoke(path, "matrix", prices)
    require(cost["stdout_sha256"] == h2["cost"]["stdout_sha256"] and
            cost["stdout_bytes"] == h2["cost"]["stdout_bytes"], "matrix replay")
    report = oracle.audit(data, prices)
    require(all(s.encode(h2[k]) == s.encode(v) for k, v in report.items()), "H2 replay")
    return dict(matrix_sha256=cost["stdout_sha256"], decisions=report["counts"],
                campaign=timing(h3, meta))


if __name__ == "__main__":
    sys.stdout.buffer.write(s.encode(verify(s.executable()))+b"\n")
