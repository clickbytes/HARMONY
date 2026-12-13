"""Verify the frozen stream and derive the offline orbital display."""

from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
FOLDER = ROOT / "research/benchmarks/gravity"
PIN = "9e9afbc6d69f5c9c6d9d3d316d4c1c667b10088f15b88389b0c5190dea4ab965"


def data(exe):
    info = importlib.util.spec_from_file_location(
        "orbits", Path(__file__).with_name("audit.py")
    )
    audit = importlib.util.module_from_spec(info)
    info.loader.exec_module(audit)
    audit.partner()
    raw = (
        (ROOT / "research/evidence/G09.03/audit.json")
        .read_bytes()
        .replace(b"\r\n", b"\n")
    )
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("unreviewed scores")
    stats = json.loads(raw)
    grid = subprocess.check_output([exe, "--grid"], timeout=30)

    def accept(payload):
        return sha256(payload).hexdigest() == stats["sha256"]

    if not accept(grid):
        raise ValueError(
            "different bytes, use audit.py and reduced.py for numerical comparison"
        )
    for pos in (0, len(grid) // 2, len(grid) - 1):
        assert not accept(grid[:pos] + bytes([grid[pos] ^ 1]) + grid[pos + 1 :])
    runs = json.loads(grid)
    paths = [
        [[[round(q, 8) for q in p] for p in f["x"]] for f in row["frames"]]
        for row in runs
    ]
    geometry = [audit.geometry(i)[1].round(8).tolist() for i in range(8)]
    return dict(rows=stats["rows"], paths=paths, geometry=geometry)


def main():
    if (
        not __debug__
        or len(sys.argv) != 3
        or sys.argv[2] not in ("--create", "--check")
    ):
        raise SystemExit("use Python without -O, executable and --check or --create")
    payload = data(Path(sys.argv[1]).resolve(strict=True))
    template = (FOLDER / "orbits.html.in").read_text(encoding="utf8")
    assert template.count("%%DATA%%") == 1
    packed = json.dumps(payload, separators=(",", ":"), allow_nan=False)
    assert "<" not in packed
    page = template.replace("%%DATA%%", packed).encode()
    file = FOLDER / "orbits.html"
    if sys.argv[2] == "--create":
        with file.open("xb") as f:
            f.write(page)
    if file.read_bytes().replace(b"\r\n", b"\n") != page:
        raise ValueError("display mismatch")
    print("Verified scores, stream and display", len(page), sha256(page).hexdigest())


if __name__ == "__main__":
    main()
