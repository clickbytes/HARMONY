"""Independent command and filesystem controls. Writes only below a temporary root."""

from collections import Counter
import json
from hashlib import sha256
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
from time import perf_counter_ns as tick

from benchmark import exact, fixture, D, LIMIT

if not __debug__ or len(sys.argv) != 2:
    raise SystemExit("use Python without -O and supply harmony-budget")


def encode(doc):
    return json.dumps(doc, sort_keys=True).encode()


def main(exe, work):
    start = tick()
    src = work / "request.json"
    runs = []

    def invoke(tag, action, folder=None, success=False, reason=None):
        args = [exe, action, src] + ([folder] if folder is not None else [])
        begin = tick()
        p = subprocess.run(args, capture_output=True, timeout=10)
        elapsed = tick() - begin
        r = json.loads(p.stdout)
        assert (
            not p.stderr
            and r["format"] == "harmony.budget-report/1"
            and r["operation"] == action
        )
        if success is None:  # The real time test can finish on a fast machine.
            success = p.returncode == 0
        assert p.returncode == (0 if success else 2), (tag, p.returncode, r)
        expected = (
            dict(plan="planned", run="completed", verify="verified")[action]
            if success
            else "refused"
        )
        assert r["status"] == expected and (r["reason"] is None) == success, (tag, r)
        if reason is not None:
            assert r["reason"] == reason, (tag, r)
        if action != "verify":
            assert r["verify_read_bytes"] == 0
        runs.append(
            dict(
                control=tag,
                action=action,
                exit=p.returncode,
                reason=r["reason"],
                input_sha256=sha256(src.read_bytes()).hexdigest(),
                output_sha256=sha256(p.stdout).hexdigest(),
                process_ns=elapsed,
                internal_ns=r["elapsed_ns"],
                verify_read_bytes=r["verify_read_bytes"],
                usage=r["usage"],
            )
        )
        return r

    budget_keys = [
        "state_bytes",
        "workspace_bytes",
        "interactions",
        "steps",
        "evaluations",
        "output_bytes",
    ]
    for case in ["pair", "switch"]:
        for method in ["anchored", "split"]:
            doc = json.loads(fixture(case + ".json"))
            doc["method"] = method
            src.write_bytes(encode(doc))
            plan = invoke("initial plan", "plan", success=True)["plan"]
            for key in budget_keys:
                doc["limits"][key] = plan[key]
            folder = work / (case + method)
            for key in budget_keys + ["wall_ms"]:
                job = doc | dict(
                    limits=doc["limits"]
                    | {key: 0 if key == "wall_ms" else plan[key] - 1}
                )
                src.write_bytes(encode(job))
                for command in ["plan", "run"]:
                    failed = invoke(
                        "short " + key,
                        command,
                        folder if command == "run" else None,
                        reason=key,
                    )
                    assert not folder.exists() and not any(failed["usage"].values())
            raw = encode(doc)
            src.write_bytes(raw)
            result = invoke("exact fit", "run", folder, True)
            used = result["usage"]
            assert used["trace_bytes"] == plan["output_bytes"]
            assert used["last_valid"]["at_ms"] == plan["horizon_ms"]
            original = folder / "trace.bin"
            marker = folder / "complete"
            trace = original.read_bytes()
            assert marker.read_bytes() == b""
            good = invoke("exact fit", "verify", folder, True)
            assert good["verify_read_bytes"] == len(trace)
            invoke("new name required", "run", folder, reason="reserve_directory")
            assert original.read_bytes() == trace and marker.read_bytes() == b""
            src.write_bytes(raw + b" ")
            stale = invoke(
                "same values different request",
                "verify",
                folder,
                reason="trace_mismatch",
            )
            assert stale["usage"]["trace_bytes"] == len(trace) - 32 and stale[
                "verify_read_bytes"
            ] == len(trace)
            src.write_bytes(raw)
            marker.unlink()
            invoke("trace without marker", "verify", folder, reason="missing_file")
            marker.write_bytes(b"unfinished")
            invoke("nonempty marker", "verify", folder, reason="invalid_record")
            marker.write_bytes(b"")
            for end in [
                0,
                7,
                8,
                9,
                27,
                28,
                len(trace) - 32,
                len(trace) - 1,
                len(trace) + 1,
            ]:
                original.write_bytes((trace + b"!")[:end])
                invoke(
                    "record length " + str(end),
                    "verify",
                    folder,
                    reason="invalid_record",
                )
            for i in [0, 7, 8, 12, 25, len(trace) - 33, len(trace) - 1]:
                damaged = bytearray(trace)
                damaged[i] ^= 1
                original.write_bytes(damaged)
                bad = invoke(
                    "flip " + str(i), "verify", folder, reason="trace_mismatch"
                )
                assert (
                    bad["usage"]["trace_bytes"]
                    <= i
                    < bad["verify_read_bytes"]
                    <= len(trace)
                )
            # Replace a full state, preserve total, then deliberately recompute the trailer.
            damaged = bytearray(trace[:-32])
            struct.pack_into("<dd", damaged, 32, 0.5, 0.5)
            original.write_bytes(
                damaged + sha256(sha256(raw).digest() + damaged).digest()
            )
            mismatch = invoke(
                "rehashed wrong physics", "verify", folder, reason="trace_mismatch"
            )
            assert mismatch["usage"]["last_valid"]["at_ms"] == 0
            assert mismatch["usage"]["rows"] == 1
            original.write_bytes(trace)
            invoke("restore control", "verify", folder, True)
    base = json.loads(fixture("pair.json"))
    raw = encode(base)
    invalid = [
        b"[]",
        b"null",
        b"\xff",
        b"",
        raw + b"{}",
        b" " * 4097,
        b'{"sample_ms":1000,' + raw[1:],
        raw.replace(b'"limits": {', b'"limits": {"wall_ms": 10000,'),
        encode(base | dict(limits=list(base["limits"].values()))),
        encode(
            [base[k] for k in ("format", "workload", "method", "sample_ms", "limits")]
        ),
    ]
    for k in base:
        invalid.append(encode({key: v for key, v in base.items() if key != k}))
    for k in base["limits"]:
        for v in [None, True, -1, 2**64, 1.0]:
            invalid.append(encode(base | dict(limits=base["limits"] | {k: v})))
    for patch in [dict(sample_ms=x) for x in [0, 7, 30001, -1, 1.0, True, 2**32]] + [
        dict(format="v1"),
        dict(workload="ramp"),
        dict(method="automatic"),
        dict(unit="mmol"),
        dict(limits=base["limits"] | dict(extra=1)),
        dict(command="untrusted"),
    ]:
        invalid.append(encode(base | patch))
    no_output = work / "unexpected"
    for i, raw in enumerate(invalid):
        src.write_bytes(raw)
        failed = invoke("malformed " + str(i), "run", no_output)
        assert not no_output.exists() and not any(failed["usage"].values())
    # Choose the largest supported payload so a real 1 ms deadline can fire mid-stream.
    dense = base | dict(
        method="split",
        sample_ms=1,
        limits=base["limits"]
        | dict(wall_ms=1, steps=30000, evaluations=60000, output_bytes=600060),
    )
    src.write_bytes(encode(dense))
    active = work / "deadline"
    report = invoke("real deadline", "run", active, None)
    if report["status"] == "refused":
        assert report["reason"] == "wall_ms" and not (active / "complete").exists()
        progress = report["usage"]
        file = active / "trace.bin"
        partial = file.read_bytes() if file.exists() else b""
        assert len(partial) == progress["trace_bytes"]
        n = progress["rows"]
        if n > 0:
            at, a, b = struct.unpack_from("<Idd", partial, 8 + (n - 1) * 20)
            assert (
                progress["last_valid"] == dict(at_ms=at, stock_mol=[a, b])
                and at == n - 1
            )
            assert (
                max(
                    abs(D.from_float(u) - v)
                    for u, v in zip([a, b], exact("pair", at), strict=True)
                )
                <= LIMIT
            )
        else:
            assert progress["last_valid"] is None
        invoke("deadline verification", "verify", active)
    else:
        assert (active / "complete").is_file() and report["usage"]["rows"] == 30001
    return dict(
        binary_sha256=sha256(exe.read_bytes()).hexdigest(),
        counts=Counter(r["reason"] or "success" for r in runs),
        failed_process_ns=sum(r["process_ns"] for r in runs if r["exit"] != 0),
        attempts=runs,
        wall_ns=tick() - start,
    )


with tempfile.TemporaryDirectory() as work:
    print(
        json.dumps(main(Path(sys.argv[1]).resolve(strict=True), Path(work)), indent=2)
    )
