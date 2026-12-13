"""Score immutable forecasts against separately simulated candidates."""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EVIDENCE = ROOT / "research/evidence/G07.02"
HOLDOUT = "439f0e404e6201efac634a70a6e19c330c57fd7e0f5feb7edd2095c5ba2ac817"


def checked(path, digest):
    data = path.read_bytes().replace(b"\r\n", b"\n")
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"source mismatch {path.name}")
    return data


def keys(group, field):
    return {(r["mw"], r["mv"]) for r in group["rows"] if r[field]}


def compare(prediction, direct):
    forecast = keys(prediction, "computational_pass")
    passed = keys(direct, "computational_pass")
    chosen = prediction["choice"]
    top = direct["choice"]
    chosen_passes = chosen is not None and tuple(chosen) in passed
    errors = []
    for a, b in zip(prediction["rows"], direct["rows"], strict=True):
        assert (a["mw"], a["mv"]) == (b["mw"], b["mv"])
        errors.append(abs(a["bounds"]["low_uwh"]-b["bounds"]["low_uwh"]))
    return dict(max_abs_uwh=max(errors), sum_abs_uwh=sum(errors),
                mean_abs_wh=sum(errors)/(len(errors)*1e6),
                false_eligible=sorted(forecast-passed), false_ineligible=sorted(passed-forecast),
                pareto_mismatch=sorted(keys(prediction, "pareto") ^ keys(direct, "pareto")),
                choice=chosen, choice_passes=chosen_passes,
                power_regret_mw=top[0]-chosen[0] if chosen_passes else None)


def controls(c, batch, frozen, direct):
    count = 0

    def reject(fun, *args):
        try:
            fun(*args)
        except AssertionError:
            return 1
        raise AssertionError("corruption accepted")

    # Mutations act on the decoded values, beyond the file digest.
    for i in range(len(batch["runs"])):
        for field, value in (("family", "unverified"), ("mw", 2160), ("mv", 3401),
                             ("cells", 0), ("event", "final time")):
            runs = batch["runs"].copy()
            runs[i] = {**runs[i], field: value}
            count += reject(c["identity"], {**batch, "runs": runs}, True)
    count += reject(c["identity"], {**batch, "runs": batch["runs"][:-1]}, True)
    count += reject(c["identity"], {**batch, "runs": batch["runs"]+[batch["runs"][0]]}, True)
    rows, _ = c["identity"](batch, True)
    from_dev = json.loads((EVIDENCE/"development.json").read_bytes())
    raw, _ = c["identity"](from_dev, False)
    dev = c["table"](raw, c["MODELS"], c["DEV"])
    truth = c["table"](rows, c["MODELS"], c["TEST"])
    sets = [(direct["combined"], truth)] + [
        (frozen[m], c["estimate"](dev, m == "linear")) for m in ("linear", "nearest")]
    for ranking, expected in sets:
        count += reject(c["ranking"], {**ranking, "choice": [0, 0]}, expected)
        for i in range(len(ranking["rows"])):
            for field in c["LABELS"]:
                bad = deepcopy(ranking)
                bad["rows"][i]["bounds"][field] += 1
                count += reject(c["ranking"], bad, expected)
            for field in ("pareto", "computational_pass"):
                bad = deepcopy(ranking)
                bad["rows"][i][field] = not bad["rows"][i][field]
                count += reject(c["ranking"], bad, expected)
    count += reject(c["study"], {**direct, "device_qualified": True}, batch, True)
    count += reject(c["study"], {**direct, "missing": []}, batch, True)
    return count


def main(forecast_bin, direct_bin):
    lock = json.loads(checked(HERE/"forecast-lock.json",
                              "5a5ed8ecef389715c44669750fb9bc2d2472ad492348ab976a4cb2df4f28a3c5"))
    for name, digest in lock.items():
        checked(ROOT/name, digest)
    checked(HERE/"check.py", "9b5a4e0a15a2f90e08d890c4cbd86cba1c95b83ff594af1b80088f09cd78f456")
    c = runpy.run_path(str(HERE/"check.py"))
    frozen = json.loads((EVIDENCE/"forecast.json").read_bytes())
    current = c["run"](forecast_bin)
    assert json.dumps(current, sort_keys=True) == json.dumps(frozen, sort_keys=True)
    stats = c["development"](current)
    batch = json.loads(checked(EVIDENCE/"evaluation/holdout.json", HOLDOUT))
    observed = c["run"](direct_bin)
    _, metrics = c["study"](observed, batch, True)
    direct = observed["combined"]
    linear, nearest = (compare(frozen[m], direct) for m in ("linear", "nearest"))
    success = (linear["sum_abs_uwh"] < nearest["sum_abs_uwh"]
               and not linear["false_eligible"] and linear["power_regret_mw"] == 0)
    baseline = frozen["development"]["combined"]["rows"][0]
    assert [baseline["mw"], baseline["mv"]] == observed["baseline"]
    result = dict(development_checks=stats, holdout_checks=metrics,
                  baseline=baseline, observed=observed, linear=linear, nearest=nearest,
                  prediction_pass=success, rejected=controls(c, batch, frozen, observed))
    print(json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 3:
        raise SystemExit("use score.py FORECAST_EXE DIRECT_EXE without -O")
    main(*(Path(x).resolve(strict=True) for x in sys.argv[1:]))
