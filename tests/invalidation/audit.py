"""Black-box checks in disposable copies. The HARMONY checkout remains read-only."""
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from derive import INDEX, ROOT, digest, read, require, role  # noqa: E402

PIN = "6ef6feed179047989d2c04662058ea77c77749df286aa9a6dd8c786c9c8f07a9"
PROOF = "research/ecosystem/EI-0001/README.md"
AUDIT = "research/evidence/G04.04/audit.json"
SLAB = "knowledge/packages/transport/slab.json"
CONTEXT = "examples/thermal/context.json"
CALIBRATION = "knowledge/constants/codata.json"
PREMISE = "docs/spec/feedback/gap-0001.json"
KERNEL = "src/exchange.rs"
SI = "knowledge/constants/si.json"
NUM, COMP = "run:EI-0001@1", "run:EI-0002@1"
FIG1, FIG2 = "view:EI-0001@1", "view:EI-0002@1"
THERM, EXCHANGE, H = ("run:"+name+"@0.1.0" for name in ("thermal", "exchange", "hydrogen"))
POINT = "conclusion:EI-0001/exclude-uniform-point@1"


def check(exe, scratch):
    require(digest((ROOT/INDEX).read_bytes()) == PIN, "registry")
    book = read(INDEX)
    pins = book["sources"]
    result = {"registry_sha256_lf": PIN, "snapshots": {}, "single_file_impacts": {}}
    outputs = []
    counts = Counter()

    def invoke(status, payload=None, verb=None):
        args = ["check" if payload is None else "preview"] if verb is None else verb
        if payload is not None and not isinstance(payload, bytes):
            payload = json.dumps(payload).encode()
        proc = subprocess.run([exe, *args], cwd=scratch, input=payload, capture_output=True, timeout=10)
        require(proc.returncode == status, (args, status, proc.returncode, proc.stderr))
        counts[status] += 1
        data = proc.stderr if status == 2 else proc.stdout
        require(data and not (proc.stdout if status == 2 else proc.stderr), "stream")
        outputs.append(digest(data))
        if status != 2:
            report = json.loads(data)
            require(report["registry_sha256_lf"] == PIN and report["revision"] == book["revision"]
                    and report["sources_checked"] == 82 and report["records_checked"] == 26, "scope")
            return report

    def notice(*paths):
        return dict(registry_sha256_lf=PIN, withdrawals=[
            dict(path=path, sha256_lf=pins[path]["sha256_lf"], reason="Mock withdrawal")
            for path in paths])

    def targets(report):
        return {task["target"] for task in report["pending"]}

    def snapshot(*paths):
        return {name: (scratch/name).read_bytes() for name in paths}

    for name in [*pins, INDEX]:
        buf = (ROOT/name).read_bytes().replace(b"\r\n", b"\n")
        dest = scratch/name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(buf.replace(b"\n", b"\r\n"))
    original = snapshot(*pins, INDEX)
    clean = invoke(0)
    require(not any(clean[name] for name in ("changes", "pending", "stale", "retained")), "clean")

    for path in pins:
        data = original[path]
        local = scratch/path
        mock = invoke(3, notice(path))
        changed = data + b"\r\n"
        local.write_bytes(changed)
        diff = invoke(3)
        local.unlink()
        missing = invoke(3)
        local.write_bytes(data)
        for report, condition, observed, reason in [
            (mock, "withdrawn", digest(data), "Mock withdrawal"),
            (diff, "changed", digest(changed), None),
            (missing, "unavailable", None, None),
        ]:
            require(report["changes"] == {path: dict(
                role=role(path), condition=condition, expected_sha256_lf=digest(data),
                observed_sha256_lf=observed, withdrawal_reason=reason)}, path)
            require(report["stale"] == mock["stale"] and report["retained"] == mock["retained"]
                    and targets(report) == targets(mock), path)
            require(len(targets(report)) == len(report["pending"]), "duplicate")
            ready = set()
            for item in report["pending"]:
                require(item["causes"] == [path] and set(item["after"]) <= ready, "trace")
                ready.add(item["id"])
        result["single_file_impacts"][path] = sorted(targets(mock))

    for name, paths, wanted in [
        ("exchange", [KERNEL], {EXCHANGE, THERM, NUM, FIG1, COMP, FIG2}),
        ("thermal_context", [CONTEXT], {THERM}),
        ("calibration", [CALIBRATION], {H}),
        ("si", [SI], {H, COMP, FIG2}),
        ("slab", [SLAB], {COMP, FIG2}),
        ("numeric", [AUDIT], {NUM, FIG1}),
        ("proof", [PROOF], set()),
        ("common_premise", [PREMISE], {NUM, FIG1, POINT}),
        ("both", [AUDIT, PROOF], {NUM, FIG1, POINT}),
        ("two_shared", [KERNEL, SI], {EXCHANGE, THERM, H, NUM, COMP, FIG1, FIG2}),
    ]:
        report = invoke(3, notice(*paths))
        require(targets(report) == wanted, name)
        require(invoke(3, notice(*reversed(paths))) == report and outputs[-1] == outputs[-2], name)
        result["snapshots"][name] = report
    # A simultaneous context and calibration change plus an explicit withdrawal.
    (scratch/CONTEXT).write_bytes(original[CONTEXT].replace(b'"reference_K": 300', b'"reference_K": 301'))
    (scratch/CALIBRATION).write_bytes(original[CALIBRATION].replace(b"CODATA-2022", b"MOCK"))
    mixed = invoke(3, notice(CALIBRATION, PROOF))
    require(targets(mixed) == {H, THERM} and mixed["changes"][CALIBRATION]["withdrawal_reason"]
            == "Mock withdrawal" and mixed["changes"][CONTEXT]["role"] == "context"
            and mixed["changes"][CALIBRATION]["role"] == "calibration"
            and mixed["changes"][CALIBRATION]["condition"] == "changed", "combined change")
    result["snapshots"]["mixed"] = mixed
    # Replacing a pin alongside the modified file must still fail closed.
    unreviewed = read(INDEX)
    unreviewed["sources"][CONTEXT]["sha256_lf"] = digest((scratch/CONTEXT).read_bytes())
    (scratch/INDEX).write_bytes(json.dumps(unreviewed).encode())
    invoke(2)
    (scratch/INDEX).unlink()
    invoke(2)
    for path in (INDEX, CONTEXT, CALIBRATION):
        (scratch/path).write_bytes(original[path])

    entry = notice(CONTEXT)["withdrawals"][0]
    for key, value in [("reason", ""), ("reason", "x"*161), ("reason", "x\ny"), ("reason", False),
                       ("path", "../outside"), ("path", 1), ("path", "EXAMPLES/thermal/context.json"),
                       ("sha256_lf", PIN), ("substitute", CALIBRATION), ("approved", True)]:
        invoke(2, dict(registry_sha256_lf=PIN, withdrawals=[{**entry, key: value}]))
    for key in entry:
        invoke(2, dict(registry_sha256_lf=PIN, withdrawals=[{k: v for k, v in entry.items() if k != key}]))
    duplicate = json.dumps(notice(CONTEXT)).replace('"reason":', '"reason":"prior","reason":')
    for malformed in [b"", b"{", b"\xff", b" "*32769, duplicate.encode(), {}, notice(), notice(CONTEXT, CONTEXT),
                      [PIN, [entry]], dict(registry_sha256_lf=PIN, withdrawals=[list(entry.values())]),
                      {**notice(CONTEXT), "registry_sha256_lf": "0"*64},
                      {**notice(CONTEXT), "update": True}]:
        invoke(2, malformed)
    for args in [[], ["check", "extra"], ["update"], ["publish"]]:
        invoke(2, verb=args)
    require(invoke(0) == clean, "recovery")
    require(original == snapshot(*pins, INDEX), "mutated evidence")
    result.update(exit_counts=dict(counts), calls=len(outputs),
                  transcript_sha256=digest(("\n".join(outputs)+"\n").encode()))
    return result


if __name__ == "__main__":
    require(len(sys.argv) == 2, "supply the impact binary")
    with tempfile.TemporaryDirectory(prefix="Harmony impact ") as folder:
        print(json.dumps(check(Path(sys.argv[1]).resolve(strict=True), Path(folder))))
