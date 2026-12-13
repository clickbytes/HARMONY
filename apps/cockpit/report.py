"""Produce a read-only local evidence snapshot. No simulation or task execution."""
import argparse
from decimal import Decimal as D, localcontext
from hashlib import sha256
import json
from pathlib import Path
import statistics
import sys

APP = Path(__file__).resolve().parent
ROOT = APP.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import graph_plan as graph  # noqa: E402
import compare_consumers as pair  # noqa: E402

PIN = "6dc6c2144c07f37bebba5dccdcba1cc37addda29b3614cebb640b18765df23ee"
TOTALS = {"core": 38, "extension": 28, "partner": 18}
MAX_FILE = 4 << 20
ERRORS = (OSError, ValueError, UnicodeError, KeyError, TypeError, ArithmeticError, IndexError,
          AttributeError, RecursionError, RuntimeError)


def require(ok, label):
    if not ok:
        raise ValueError(label)


def raw(name):
    file = graph.evidence_path(ROOT, name)
    require(file.stat().st_size <= MAX_FILE, "oversize "+name)
    return file.read_bytes().replace(b"\r\n", b"\n")


def digest(buf):
    return sha256(buf).hexdigest()


def read(name):
    return graph.parse_json(raw(name).decode("utf-8"))


def roadmap(seal):
    file = ROOT/"research/graph-plan.json"
    dag = graph.load_json(file)
    tasks, order = graph.validate_graph(dag)
    data = raw("research/task-events.jsonl")
    frozen = seal["ledger_prefix"]
    require(data.endswith(b"\n") and digest(b"".join(data.splitlines(True)[:frozen["lines"]]))
            == frozen["sha256_lf"], "task ledger prefix changed")
    events = [graph.parse_json(line.decode("utf-8")) for line in data.splitlines()]
    state = graph.validate_state(read("research/task-state.json"), dag, tasks)
    graph.check_events(events, dag, file, tasks, state, ROOT)
    require(events[0]["denominators"] == TOTALS, "changed graph denominators")
    ready = graph.ready(tasks, order, state)
    counts = dict.fromkeys(TOTALS, 0)
    rows = []
    for key in sorted(tasks):
        task = tasks[key]
        row = {k: task[k] for k in ("id", "title", "scope", "owner", "depends_on", "action",
                                     "acceptance", "outputs", "external_authorization_required")}
        record = state.get(key, {"status": "planned"})
        row["status"] = record["status"]
        row["ready"] = key in ready
        if row["status"] == "accepted":
            counts[row["scope"]] += 1
            row.update({name: record[name] for name in ("review_ref", "outcome", "reviewer", "reviewed_revision")})
        rows.append(row)
    return dict(graph=dag["revision"], events=len(events)-1, utc=events[-1]["recorded_utc"],
                events_sha256_lf=digest(data), totals=TOTALS, counts=counts, tasks=rows,
                edges=sum(len(t["depends_on"]) for t in rows))


def runs(_):
    index = pair.check_archive(pair.ARCHIVE)
    result = {}
    with localcontext() as ctx:
        ctx.prec = 80
        for name, unit in pair.CASES.items():
            parent = pair.ARCHIVE/name
            trace = pair.read_trace((parent/"trace.csv").read_bytes(), unit)
            source = graph.load_json(parent/"scenario.json")
            info = graph.load_json(parent/"run.json")
            rates = source["rates_per_s"]
            a, b = (D(str(source["initial"][key])) for key in ("a", "b"))
            forward, reverse = (D(str(rates[key])) for key in ("a_to_b", "b_to_a"))
            total = a+b
            steady = total*reverse/(forward+reverse)
            tolerance = D("1e-14" if unit == "mol" else "1e-12")
            frames = []
            for t, actual in enumerate(trace):
                first = steady+(a-steady)*(-(forward+reverse)*t).exp()
                expected = (first, total-first)
                errors = [abs(x-y) for x, y in zip(actual, expected, strict=True)]
                balance = abs(sum(actual)-total)
                require(max(*errors, balance) <= tolerance, "outside stock limit")
                frames.append(dict(t=t, actual=list(map(str, actual)), expected=list(map(str, expected)),
                                   errors=list(map(str, errors)), balance=str(balance)))
            result[name] = dict(unit=unit, t_unit="s", frames=frames, threshold=str(tolerance),
                                assumptions=graph.load_json(parent/"context.json")["assumptions"],
                                run_id=info["run_id"], platform=info["platform"], solver=info["solver"],
                                trace_sha256=info["trace_sha256"], binary=info["executable_sha256"],
                                manifest=f"research/runs/{name}/run.json",
                                trace=f"research/runs/{name}/trace.csv")
    return dict(cases=result, peaks=index["max_absolute_errors"])


def library(_):
    book = read("registry/capabilities.json")
    sources = read("registry/sources.lock.json")
    pins = {row["id"]: row["revision"] for row in sources["candidates"]}
    local = sources["local"]
    return dict(date=sources["as_of"], source_lock="registry/sources.lock.json",
                lock_sha256_lf=digest(raw("registry/sources.lock.json")),
                local_artifacts=local["artifacts"], entries=[
        dict(id=row["id"], source=row["source"], status=row["status"], description=row["description"],
             limit=row["limit"], evidence=row["evidence"],
             **(dict(revision_kind=local["revision_kind"], base_revision=local["base_revision"])
                if row["source"] == local["id"] else dict(revision_kind="commit", revision=pins[row["source"]])))
        for row in book["entries"]])

def gaps(_):
    catalog = read("research/gaps/catalog.json")
    results = []
    for short in ("GAP-0002", "GAP-0003"):
        path = f"research/gaps/research/HARMONY/{short}/events.jsonl"
        events = []
        previous = ""
        for line in raw(path).splitlines():
            item = graph.parse_json(line.decode())
            evidence, = [e for e in catalog if e["grant"]["event_sha256"] == digest(line)]
            require(item["gap_id"] == evidence["grant"]["gap_id"] == "research:HARMONY/"+short
                    and previous == item["previous_sha256"]
                    and digest(raw(evidence["evidence_path"])) == item["evidence_sha256_lf"]
                    and digest(raw(evidence["protocol_path"])) == item["protocol_sha256_lf"],
                    "evidence mismatch "+short)
            events.append(dict(action=item["action"], state=item["to"], evidence=evidence["evidence_path"]))
            previous = digest(line)
        opening, triage = events
        results.append(dict(id=short, status=triage["state"], question=opening["action"]["decision"],
                            symptom=opening["action"]["symptom"], scope=opening["action"]["scope"],
                            diagnosis=triage["action"]["diagnosis"], checks=triage["action"]["checks"],
                            next=triage["action"]["closure_test"], evidence=opening["evidence"],
                            protocol=path.replace("events.jsonl", "protocol.md"), events=path))
    return results


def impact(_):
    data = read("research/evidence/G04.05/audit.json")
    require(digest(raw("registry/consumers.json")) == data["registry_sha256_lf"], "consumer registry")
    return data["snapshots"]


def cost(_):
    bench = read("research/evidence/G03.05/benchmark.json")
    groups = []
    for case in ("pair", "switch"):
        for method in ("anchored", "split"):
            rows = [r for r in bench["matched"] if r["case"] == case and r["method"] == method]
            require([r["repeat"] for r in rows] == [0, 1, 2] and
                    all(r["sample_ms"] == 1000 for r in rows), "incomplete benchmark")
            full = [r["ns"]["total"] for r in rows]
            groups.append(dict(case=case, method=method, sample_ms=rows[0]["sample_ms"], ns=full, median_ns=statistics.median(full),
                               max_error_mol=max(r["peak_stock_mol"] for r in rows),
                               max_workspace_bytes=max(r["workspace_bytes"] for r in rows)))
    return groups


def studies(seal):
    labels = {
        "report": ("G01.04", "Amount and heat", "Compare two conserved stocks under the same law."),
        "premises": ("G02.06", "Which inputs matter?", "Remove an independent premise from a diffusion calculation."),
        "context": ("G02.07", "Temperature and context", "Separate absolute readings from intervals."),
        "network": ("G03.02", "Three reservoirs", "Follow a signed flow through a network."),
        "events": ("G03.03", "Events between samples", "Locate a cutoff between two reported times."),
        "families": ("G03.04", "Oscillators and circuits", "Compare periodic motion with a steady electrical network."),
        "pilot": ("G03.06", "One engine, five models", "Inspect the limits of the H1 feasibility study."),
        "observation": ("G04.03", "Hidden preparations", "Find when a delayed observation separates two histories."),
        "split": ("G04.04", "The cost of pooling", "See why a point forecast fails for unequal rates."),
        "clocks": ("G05.02", "Two coupled clocks", "Inspect signed receipts and rejected steps."),
        "choice": ("G05.03", "The cost of choosing", "Repeated selection lost to a strong fixed method."),
        "equilibrium": ("G06.01", "Reaction equilibria", "Inspect ideal reaction balances and free energy."),
        "column": ("G06.02", "Diffusion along a column", "Compare grid spacing and time resolution."),
        "ions": ("G06.03", "Ionic transport", "Change an electrical constraint and follow the current."),
        "dimer": ("G06.04", "Molecular motion", "Test a diffusion approximation at short times."),
        "ports": ("G06.05", "Salt and neutral barriers", "Inspect salt transfer at zero net current."),
    }
    rows = []
    for path in seal["sections"]["studies"]:
        task, title, detail = labels[Path(path).stem]
        rows.append(dict(task=task, title=title, detail=detail, path=path))
    return sorted(rows, key=lambda x: x["task"], reverse=True)

SECTIONS = {f.__name__: f for f in (roadmap, runs, library, gaps, impact, cost, studies)}


def collect():
    out = dict(format="harmony.cockpit/1", issues={}, source_sha256_lf=PIN)
    try:
        index = raw("apps/cockpit/sources.json")
        require(digest(index) == PIN, "source table changed")
        seal = graph.parse_json(index.decode())
        out["baseline"] = seal["revision"]
    except ERRORS as error:
        out["issues"]["sources"] = str(error)[:250]
        return out
    for name, load in SECTIONS.items():
        try:
            for path, expected in seal["sections"][name].items():
                require(digest(raw(path)) == expected, "changed file "+path)
            out[name] = load(seal)
        except ERRORS as error:
            out["issues"][name] = str(error)[:250] or "unreadable data"
    return out


def encode(data):
    return json.dumps(data, ensure_ascii=True, separators=(",", ":"), allow_nan=False)


def html(data):
    template = (APP/"view.html").read_text(encoding="utf-8")
    safe = encode(data).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    require(template.count("{{SNAPSHOT}}") == 1, "template")
    return template.replace("{{SNAPSHOT}}", safe)


def summary(data):
    lines = ["HARMONY   /   Research cockpit", "Offline evidence snapshot"]
    for key, reason in data["issues"].items():
        lines.append(f"UNAVAILABLE   {key}   {ascii(reason)}")
    if "roadmap" in data:
        info = data["roadmap"]
        lines.append("Engineering progress as of "+info["utc"])
        lines += [f"{k}   {info['counts'][k]}/{n} reviewed acceptances" for k, n in TOTALS.items()]
        lines.append("Ready locally   "+", ".join(t["id"] for t in info["tasks"]
                                                  if t["ready"] and not t["external_authorization_required"]))
    if "runs" in data:
        lines.append("Synthetic closed pairs at 30 s   /   Numerical checks only")
        for key, case in data["runs"]["cases"].items():
            end = case["frames"][-1]
            for i, side in enumerate("AB"):
                lines.append(f"{key} {side}   {float(end['actual'][i]):.12g} {case['unit']}   "
                             f"expected {float(end['expected'][i]):.12g}   "
                             f"absolute error {float(end['errors'][i]):.4g}   limit {case['threshold']}")
        lines.append("Archived run cost and empirical uncertainty unavailable")
    if "cost" in data:
        lines.append("Separate G03.05 benchmark   /   Median of three complete pipelines")
        for r in data["cost"]:
            lines.append(f"{r['case']} {r['method']}   {r['median_ns']/1e6:.4f} ms   "
                         f"workspace {r['max_workspace_bytes']} B   max error {r['max_error_mol']:.3g} mol")
    for item in data.get("gaps", []):
        lines.append(f"{item['id']}  {item['status']}   {item['question']}")
    for key in ("library", "impact", "studies"):
        if key in data:
            entries = data[key]["entries"] if key == "library" else data[key]
            lines.append(f"{key}   {len(entries)} archived entries")
    lines.append("Use --json for full evidence or --html for a standalone page.")
    return "\n".join(lines)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--json", action="store_true")
    modes.add_argument("--html", action="store_true")
    args = parser.parse_args()
    data = collect()
    output = html(data) if args.html else encode(data)+"\n" if args.json else summary(data)
    sys.stdout.buffer.write(output.encode("utf-8"))
    return 2 if data["issues"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
