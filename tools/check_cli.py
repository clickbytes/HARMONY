"""Exercise the actual CLI in disposable consumer directories.

Use a separately built copy of the binary. Never open an executable named by
a scenario or manifest. Includes a real interrupted write and a changed trace
whose local checksums were recomputed.
"""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

from graph_plan import load_json


ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "docs/spec"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def compact(text):
    """Preserve the exact decimal spellings used by the Rust serializer."""
    result = []
    quoted = escaped = False
    for ch in text:
        if not quoted and ch.isspace():
            continue
        if ch == '"' and not escaped:
            quoted = not quoted
        escaped = ch == "\\" and not escaped
        result.append(ch)
    return "".join(result)


def change_trace(run, original_id):
    # This is our own generated fixture. Keep the sum fixed and recompute
    # both the trace digest and record checksum to isolate arithmetic replay.
    csv = run / "trace.csv"
    old = csv.read_bytes()
    lines = old.splitlines(keepends=True)
    lines[1] = b"0.0,0.5,0.5\n"
    modified = b"".join(lines)
    csv.write_bytes(modified)
    marker = run / "run.json"
    text = marker.read_text(encoding="utf-8")
    prefix, previous = original_id.rsplit("-", 1)
    unsigned = text.replace(original_id, prefix)
    require(digest(compact(unsigned).encode())[:32] == previous,
            "fixture could not reproduce original metadata checksum")
    changed = unsigned.replace(digest(old), digest(modified))
    new_id = prefix + "-" + digest(compact(changed).encode())[:32]
    marker.write_text(changed.replace(prefix, new_id), encoding="utf-8")


def exercise(binary, cwd):
    exe = str(binary.resolve())

    def call(*args, expected=0):
        proc = subprocess.run(["harmony", *args, "--json"], cwd=cwd,
                              executable=exe, capture_output=True, timeout=30)
        result = json.loads(proc.stdout)
        require(proc.returncode == expected, (args, proc.returncode, result))
        return result

    shutil.copyfile(SPEC / "exchange.json", cwd / "input.json")
    original = call("run", "input.json", "--out", "original")
    call("verify", "original", "--input", "input.json")
    change_trace(cwd / "original", original["run_id"])
    changed = call("verify", "original", "--input", "input.json", expected=4)
    require(changed["message"] == "trace differs from exact replay",
            "expected replay mismatch, not just metadata corruption")

    # Wait until this child has opened its own trace. Killing it before
    # the final marker simulates an actual interruption after reservation.
    proposal = load_json(SPEC / "exchange.json")
    proposal["sampling"]["intervals"] = 1_000_000
    (cwd / "long.json").write_text(json.dumps(proposal), encoding="utf-8")
    broken = cwd / "interrupted"
    with subprocess.Popen(["harmony", "run", "long.json", "--out", "interrupted", "--json"],
                          cwd=cwd, executable=exe, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE) as child:
        deadline = time.monotonic() + 30
        try:
            while time.monotonic() < deadline and child.poll() is None:
                trace = broken / "trace.csv"
                if trace.is_file() and trace.stat().st_size:
                    break
                time.sleep(0.001)
            require(child.poll() is None and trace.exists(), "missed interruption window")
        finally:
            if child.poll() is None:
                child.kill()
            child.communicate(timeout=10)
        require(child.returncode != 0 and not (broken / "run.json").exists(),
                "unexpected complete marker after interruption")
    before = trace.stat().st_size
    require(before > 0, "missing partial trace")
    status = call("verify", "interrupted", expected=4)
    require(status["error_code"] == "verification_failed", status)
    call("run", "input.json", "--out", "interrupted", expected=3)
    require(trace.stat().st_size == before, "partial trace was replaced")
    # A separate writer wins the marker name after directory reservation.
    collision = cwd / "collision"
    marker = collision / "run.json"
    with subprocess.Popen(["harmony", "run", "long.json", "--out", "collision", "--json"],
                          cwd=cwd, executable=exe, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE) as child:
        deadline = time.monotonic() + 30
        try:
            trace = collision / "trace.csv"
            while time.monotonic() < deadline and child.poll() is None:
                if trace.is_file() and trace.stat().st_size:
                    break
                time.sleep(0.001)
            require(child.poll() is None and trace.stat().st_size, "missed collision window")
            with marker.open("xb") as file:
                file.write(b"existing marker")
            response, _ = child.communicate(timeout=30)
        finally:
            if child.poll() is None:
                child.kill()
                child.communicate(timeout=10)
        require(child.returncode == 3 and json.loads(response)["status"] == "io_error",
                "marker collision must fail")
    call("verify", "collision", expected=4)
    call("run", "input.json", "--out", "collision", expected=3)
    require(marker.read_bytes() == b"existing marker", "existing marker was replaced")
    return {"binary_sha256": digest(binary.read_bytes()), "partial_trace_bytes": before,
            "marker_collision_exit": 3, "marker_preserved": True,
            "interruption_verify_exit": 4, "retry_exit": 3, "changed_replay_exit": 4,
            "changed_replay_reason": changed["message"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    with tempfile.TemporaryDirectory(prefix="harmony replay ") as work:
        print(json.dumps(exercise(parser.parse_args().binary, Path(work)), indent=2))
