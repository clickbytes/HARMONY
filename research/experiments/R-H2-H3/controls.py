"""Negative controls. No timing campaign is launched here."""
from copy import deepcopy
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oracle  # noqa: E402
import replay  # noqa: E402
import study as s  # noqa: E402


def reject(action):
    try:
        action()
    except ValueError:
        return
    raise AssertionError("an invalid change was accepted")


def check_cli(path):
    bad = [[], ["unknown"], ["matrix"], ["calibrate", "1"], ["matrix", "1", "1", "1"]]
    for v in ("0", "00", "01", "", "2.0", "2e0", "-1", "+1", " 2", "2 ", str(2**64)):
        for i in range(4):
            prices = ["1"]*4
            prices[i] = v
            bad.append(["matrix", *prices])
    for args in bad:
        run = subprocess.run([str(path), *args], capture_output=True, timeout=3)
        s.require(run.returncode == 2 and not run.stdout, "bad CLI success")
    return len(bad)


def check_changes(path):
    meta = oracle.locked()
    prices = meta["calibration"]["prices"]
    data, _ = s.invoke(path, "matrix", prices)
    tests = 0
    for i, key, value in [(0, "outcome", "Selected"), (0, "information_excludes_point", True),
                          (1, "tied_mask", 15), (1, "quote", 0), (1, "method", "Resolved")]:
        row = deepcopy(data["rows"][0])
        row["selections"][i][key] = value
        reject(lambda: oracle.audit(dict(prices=data["prices"], rows=[row,*data["rows"][1:]]), prices))
        tests += 1
    # Change an exclusion to a budget refusal while leaving the answer absent.
    row = next(r for r in data["rows"] if r["selections"][0]["information_excludes_point"])
    decision = row["selections"][0]
    decision.update(outcome="OverBudget", information_excludes_point=False)
    reject(lambda: oracle.audit(data, prices))
    tests += 1
    h3 = replay.archived("h3.json", replay.H3)
    for name in ("Adaptive", "Full", "Planned", "Fixed"):
        for key in ("decisions", "calls", "rejected_by_gate", "selectors_tied"):
            changed = deepcopy(h3)
            changed["blocks"][2][name]["result"][key] += 1
            reject(lambda: replay.timing(changed, meta))
            tests += 1
        for key in ("wall_ns", "external_checks_ns", "launch_through_capture_ns"):
            changed = deepcopy(h3)
            changed["blocks"][6][name][key] += 1
            reject(lambda: replay.timing(changed, meta))
            tests += 1
        changed = deepcopy(h3)
        outputs = changed["blocks"][0][name]["result"]["answers_mol"]
        outputs[1] += 0.0001
        outputs[3] -= 0.0001
        reject(lambda: replay.timing(changed, meta))
        tests += 1
    for key in ("prices", "calls_per_pass", "covered"):
        cal = deepcopy(meta["calibration"])
        cal[key][0] = 0 if key != "covered" else True
        reject(lambda: s.check_calibration(cal))
        tests += 1
    changed = deepcopy(h3)
    changed["summary"]["useful_saving"] = not changed["summary"]["useful_saving"]
    reject(lambda: replay.timing(changed, meta))
    return tests+1


if __name__ == "__main__":
    path = s.executable()
    print(check_cli(path), "CLI requests and", check_changes(path), "result changes refused")
