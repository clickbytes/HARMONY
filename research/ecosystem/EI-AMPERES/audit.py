"""Replay the scoped missing-observation decision. Never imports a response."""

from decimal import Decimal as D
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

from jsonschema import Draft202012Validator

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCORE = "research/evidence/G07.02/evaluation/score.json"
OBS = "research/evidence/G07.03/observations.json"
PINS = {
    "research/ecosystem/EI-AMPERES/grants.json": "cb52a496e148c4528f64d66ff3d93216210917513966b42fc79beac0dc45ceb1",
    "research/ecosystem/EI-AMPERES/events.jsonl": "db085e839bbb370e476d7cc014f5240e6fa5aefa317a86e58eab4d2eade3789b",
    "research/evidence/G07.03/observations.json": "1605145323a42099e855f29dc1d4dd9eb5ef99b8cfa21262e4d6af357628b5cb",
    "research/ecosystem/EI-AMPERES/protocol.md": "a0d3f7639b3c5b8c654c5795e9876f11c286865da61c7ebc0b552ef410e2d645",
    "research/ecosystem/EI-AMPERES/extract.py": "6fe183f861d80c144dbfb3d0e1aadf65e4e98ac1bd370c31a66cc846a513f43a",
    "research/ecosystem/EI-AMPERES/SOURCES.md": "0e235eff62e72f9946b900fb4d3bdeed7e53eec34486fa213bcabf6bcd121d67",
    "research/ecosystem/EI-AMPERES/request.json": "7a0ca19cff6fca3207c0782f36a0b6ddafbc53ab2947d358ca7cbd41eb28ba5e"
}
GAP = "research:HARMONY/GAP-0004"


def checked(path, expected):
    data = (ROOT/path).read_bytes().replace(b"\r\n", b"\n")
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"source changed {path}")
    return data


def inputs():
    for path, digest in PINS.items():
        checked(path, digest)
    pins = {}
    for line in (HERE/"protocol.md").read_text(encoding="utf-8").splitlines():
        if len(line) > 66 and line[64:66] == "  " and not line[66:].startswith(("AMPERES/", "PRISM/")):
            pins[line[66:]] = line[:64]
    assert len(pins) == 51
    for path, digest in pins.items():
        checked(path, digest)
    return {**pins, **PINS}


def load(name):
    return json.loads((ROOT/name).read_bytes())


def authorization(result):
    schema = Draft202012Validator(load("schemas/gap/event-v1.schema.json"))
    grants = json.loads((HERE/"grants.json").read_bytes())
    lines = (HERE/"events.jsonl").read_bytes().splitlines()
    prev = ""
    for grant, line, source in zip(grants, lines, [SCORE, OBS], strict=True):
        event = json.loads(line)
        schema.validate(event)
        assert event["previous_sha256"] == prev and event["gap_id"] == GAP
        assert grant["stage"] == event["action"]["kind"]
        for key in ("actor", "gap_id", "protocol_sha256_lf", "evidence_id", "evidence_sha256_lf"):
            assert grant[key] == event[key]
        checked(source, grant["evidence_sha256_lf"])
        prev = sha256(line).hexdigest()
        assert prev == grant["event_sha256"]
    assert event["action"]["disclosure"] == "local_only"
    gap = result["gap"]
    assert set(result) == {"candidate", "empirical_temperature", "gap", "request", "sensitivity", "transmitted"}
    assert set(gap) == {"status", "events", "last_sha256", "gap_id", "protocol_sha256_lf",
                        "diagnosis", "severity", "disposition", "decisions"}
    assert gap["severity"] == json.loads(lines[0])["action"]["severity"] == "blocking"
    assert gap["status"] == "triaged" and gap["events"] == 2 and gap["last_sha256"] == prev
    assert gap["diagnosis"] == "missing_data" and gap["gap_id"] == GAP
    assert gap["disposition"] is None and not gap["decisions"]
    packet = json.loads((HERE/"request.json").read_bytes())
    assert packet["gap"] == GAP and packet["candidate"] == result["candidate"]
    assert packet["disclosure"] == "local_only" and result["request"] == "pending_local"
    assert packet["authorized_upstream_paths"] == [] and packet["external_budget_s"] == 0
    assert packet["response"] is None and result["transmitted"] is packet["transmitted"] is False
    assert result["empirical_temperature"] == "unknown"
    assert packet["source_score_sha256_lf"] == grants[0]["evidence_sha256_lf"]
    assert packet["observations_sha256_lf"] == grants[1]["evidence_sha256_lf"]
    assert packet["protocol_sha256_lf"] == gap["protocol_sha256_lf"]
    directory = {x["id"]: x for x in load("docs/spec/feedback/capabilities.json")["projects"]}
    route = packet["proposed_route"]
    assert route["primary"] == "AMPERES" and "validation" in directory["AMPERES"]["categories"]
    assert [a["id"] for a in route["advisers"]] == ["PRISM"]
    assert "observation" in directory["PRISM"]["categories"]


def comparison(archive):
    spm = {row["case"]: row["samples"] for row in load("research/evidence/G07.01/pybamm.json")["runs"]
           if row["radial_cells"] == 80}
    groups = []
    summaries = []
    for file in archive["files"]:
        for row in file["discharges"]:
            groups.append(row)
            lo, hi = row["ranges"]["w"]
            assert abs(max(abs(lo-9), abs(hi-9))-row["maximum_error_w"]) < 1e-7
            assert row["power_screen"] is False and row["maximum_error_w"] > 1e-5
            if row["step"] not in (7, 17):
                continue
            rate = 0.5 if row["step"] == 7 else 5
            assert row["nominal_a"] == rate
            assert all(abs(x/rate-1) <= 0.02 for x in row["ranges"]["abs_a"])
            sim = spm["slow" if rate == 0.5 else "fast"]
            volts = {s[0]: s[1] for s in sim}
            discrepancies = []
            for item, t in zip(row["matched"], (300, 600, 900, 1200), strict=True):
                (a, v), (b, w) = [tuple(D(str(x)) for x in r) for r in item["bracket"]]
                assert item["t"] == t and a <= t <= b and b > a
                value = ((b-t)*v+(t-a)*w)/(b-a)
                assert abs(float(value)-item["interpolated_v"]) <= 1e-8
                discrepancies.append(float(value)-volts[t])
            (a, v), (b, w) = [tuple(D(str(x)) for x in r) for r in row["cut_bracket"]]
            assert a < b and v > 3 >= w
            time = (a*(3-w)+b*(v-3))/(v-w)
            assert abs(float(time)-row["cut_s"]) <= 1e-5
            summaries.append(dict(source=file["name"], nominal_a=rate, signed_voltage_v=discrepancies,
                                  cut_s=float(time), model_cut_s=sim[-1][0],
                                  signed_time_s=float(time)-sim[-1][0]))
    def stats(subset):
        errors = [abs(e) for case in subset for e in case["signed_voltage_v"]]
        return dict(n=len(errors), mae_v=sum(errors)/len(errors), max_abs_v=max(errors))

    assert len(summaries) == 6 and len(groups) == 15
    return dict(records=sum(f["records"] for f in archive["files"]),
                discharge_readings=sum(r["n"] for r in groups),
                excluded_groups=len(groups),
                minimum_peak_deviation_w=min(g["maximum_error_w"] for g in groups),
                observations=summaries, all=stats(summaries),
                slow=stats([s for s in summaries if s["nominal_a"] == 0.5]),
                fast=stats([s for s in summaries if s["nominal_a"] == 5]))


def thermal(report):
    replay = report["sensitivity"]
    observed = load(SCORE)["observed"]
    assert report["candidate"]["status"] == "quarantined"
    assert report["candidate"]["device_qualified"] is observed["device_qualified"] is False
    assert report["candidate"]["missing"] == observed["missing"] and len(observed["missing"]) == 6
    assert replay["objective_mk"] == 303150 and replay["margin_mk"] == 26 and replay["cases"] == 2001
    policies = observed["combined"]["rows"]
    assert len(policies) == 12
    assert set(replay) == {"cases", "changes", "margin_mk", "objective_mk", "upper_mk"}
    selected, = (r for r in policies if [r["mw"], r["mv"]] == observed["combined"]["choice"])
    assert replay["upper_mk"] == selected["bounds"]["hot_mk"]
    assert replay["margin_mk"] == replay["objective_mk"] - replay["upper_mk"]
    changes = []
    for debit in range(2001):
        possible = [(-r["mw"], -r["bounds"]["low_uwh"], r["bounds"]["used_uah"], r["mv"])
                    for r in policies if r["lower_wh_l"] >= 700 and r["wh_kg"][0] >= 245
                    and r["bounds"]["hot_mk"]+debit <= 303150]
        best = min(possible) if possible else None
        choice = [-best[0], best[3]] if best else None
        if not changes or changes[-1]["choice"] != choice:
            changes.append(dict(from_mk=debit, choice=choice))
    assert changes == replay["changes"]
    # Arithmetic witness for an observation of only the outer half. All numbers
    # are illustrative. No temperature transfer law is fitted or inferred.
    outer = 303100
    inner = [303150, 303250]
    means = [(outer+i)//2 for i in inner]
    assert means[0] <= 303150 < means[1]
    return dict(illustrative_only=True, outer_mk=outer, inner_mk=inner, means_mk=means)


def withdrawal(pins):
    # Local dependencies supplement the historical global snapshot. Each group
    # names one immediate downstream replay action, without executing any.
    actions = {
        "recheck_observation": [OBS, "research/ecosystem/EI-AMPERES/extract.py",
                                "research/ecosystem/EI-AMPERES/SOURCES.md",
                                "research/evidence/G07.01/pybamm.json"],
        "repeat_selection": [SCORE, "research/evidence/G07.02/forecast.json",
                             "research/evidence/G07.02/evaluation/holdout.json",
                             "research/evidence/G07.02/development.json",
                             "applications/amperes/design/envelope.json",
                             "applications/amperes/design/src/lib.rs"],
        "recheck_local_ledger": [OBS, SCORE, "research/ecosystem/EI-AMPERES/protocol.md",
                                 "research/ecosystem/EI-AMPERES/grants.json",
                                 "research/ecosystem/EI-AMPERES/events.jsonl"],
        "reconsider_route": ["docs/spec/feedback/capabilities.json",
                             "research/ecosystem/EI-AMPERES/request.json"],
    }
    sources = set().union(*actions.values())
    global_inputs = load("registry/consumers.json")["sources"]
    assert len(global_inputs) == 82 and OBS not in global_inputs and SCORE not in global_inputs

    def queue(current):
        lost = {s for s in sources if current.get(s) != pins[s]}
        todo = [task for task, inputs in actions.items() if lost.intersection(inputs)]
        return todo+["review_quarantine"] if todo else []

    assert not queue(pins)
    tests = {}
    for key in sorted(sources):
        changed = dict(pins)
        del changed[key]
        todo = queue(changed)
        assert todo and todo == queue({**pins, key: "withdrawn"})
        tests[key] = todo
    assert tests[SCORE] == ["repeat_selection", "recheck_local_ledger", "review_quarantine"]
    assert tests[OBS] == ["recheck_observation", "recheck_local_ledger", "review_quarantine"]
    return tests


def main(binary):
    pins = inputs()
    output = subprocess.check_output([binary], timeout=10)
    assert output == subprocess.check_output([binary], timeout=10)
    refused = subprocess.run([binary, "promote"], capture_output=True, timeout=10)
    assert refused.returncode != 0 and not refused.stdout
    report = json.loads(output)
    authorization(report)
    result = dict(replay=report, observation_witness=thermal(report),
                  electrical=comparison(load(OBS)), hypothetical_withdrawals=withdrawal(pins))
    for test, section, field, value in ((authorization, "gap", "severity", "low"),
                                         (thermal, "sensitivity", "upper_mk", 0)):
        altered = {**report, section: {**report[section], field: value}}
        try:
            test(altered)
        except AssertionError:
            continue
        raise AssertionError(f"altered {field} accepted")
    print(json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("use audit.py PATH_TO_HARMONY_CELL_EVIDENCE without -O")
    main(Path(sys.argv[1]).resolve(strict=True))
