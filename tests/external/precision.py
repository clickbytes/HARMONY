"""Check the decimal information boundary of a saved external record."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
ADAPTER = ROOT / "adapters/external/adapter.py"


def execute(command, raw):
    job = subprocess.run([sys.executable, "-I", "-B", ADAPTER, command], input=raw,
                         capture_output=True, timeout=25)
    return job.returncode, job.stdout


def probe():
    code, raw = execute("run", (ADAPTER.parent/"coupled.json").read_bytes())
    marker = b'"clock_s":[0.0,0.1,'
    if code or raw.count(marker) != 1:
        raise ValueError("unexpected starting record")
    checks = []
    for first, second, expected in [
        ("1e-9999", "0.1", 2),
        ("1e-280", "0.1", 2),
        ("0.0", "0.10000000000000000001", 2),
        ("0.00", "1.00e-1", 0),
    ]:
        changed = raw.replace(marker, f'"clock_s":[{first},{second},'.encode("ascii"))
        status, response = execute("replay", changed)
        passed = status == expected and response == (b"" if expected else raw)
        checks.append(dict(first=first, second=second, changed_sha256=sha256(changed).hexdigest(),
                           expected=expected, actual=status, passed=passed))
    return dict(checks=checks, record_sha256=sha256(raw).hexdigest(),
                source_sha256_lf=sha256(ADAPTER.read_bytes().replace(b"\r\n", b"\n")).hexdigest())


if __name__ == "__main__":
    report = probe()
    print(json.dumps(report, sort_keys=True))
    if not all(x["passed"] for x in report["checks"]) and sys.argv[1:] != ["--diagnose"]:
        raise SystemExit(1)
