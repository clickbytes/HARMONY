"""Check the exact CC0 excerpt in a trusted, existing local SEED checkout."""

import hashlib
import os
from pathlib import Path
import subprocess
import sys

REVISION = "d52415943c928275dd2272ad2275470bfbcd32da"
SOURCE = "experiments/2026-12-07-iter164/short_distance.py"
EXPECTED = "657db71080aa51a102e97bbcdb00392697f4599cc9c0e1a7c5d5d37f42349528"


def main():
    if len(sys.argv) != 2 or not (Path(sys.argv[1]) / ".git").exists():
        raise SystemExit("supply a trusted SEED checkout")
    raw = subprocess.check_output(
        [
            "git",
            "--no-replace-objects",
            "-C",
            sys.argv[1],
            "cat-file",
            "blob",
            REVISION + ":" + SOURCE,
        ],
        timeout=10,
        env={
            **os.environ,
            "GIT_NO_LAZY_FETCH": "1",
            "GIT_OPTIONAL_LOCKS": "0",
            "GIT_TERMINAL_PROMPT": "0",
        },
    ).replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("wrong source")
    lines = raw.splitlines(keepends=True)
    excerpt = b"".join(lines[18:27] + lines[30:57])
    local = (
        (Path(__file__).resolve().parents[3] / "adapters/high_energy/_seed164.py")
        .read_bytes()
        .replace(b"\r\n", b"\n")
    )
    body = local[local.index(b"MZ = ") :].replace(
        b"\n\n\ndef alpha6", b"\ndef alpha6", 1
    )
    if body != excerpt:
        raise SystemExit("different excerpt")
    print("Verified 36 lines", hashlib.sha256(body).hexdigest())


if __name__ == "__main__":
    main()
