"""Local closed-pair session. All stock samples and verification come from the Rust CLI."""
from dataclasses import dataclass
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "docs/spec/exchange.json"
DEFAULT_CLI = ROOT / "target/release" / ("harmony.exe" if os.name == "nt" else "harmony")
FIXTURE_LF = "05fca20f1ecfd6aa184d367cdb30d451be01d6bd9c3b55e6d62ae7ec70d5727d"
FIELDS = ("a", "b", "a_to_b", "b_to_a")
NUMBER = re.compile(r"(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?")


class Refused(ValueError):
    """The input, execution or record cannot support a verified display."""


def digest(data):
    return sha256(data).hexdigest()


def source():
    raw = FIXTURE.read_bytes()
    if digest(raw.replace(b"\r\n", b"\n")) != FIXTURE_LF:
        raise Refused("The exchange template differs from the reviewed fixture.")
    return raw


def parameters(raw):
    obj = json.loads(raw, parse_int=str, parse_float=str)
    return {**obj["initial"], **obj["rates_per_s"], "unit": obj["unit"]}


def render(fields):
    """Splice only decimal tokens in the pinned template, preserving spelling and line endings."""
    if set(fields) != {*FIELDS, "unit"} or fields["unit"] != "mol":
        raise Refused("Use the four exchange fields and mol. No unit conversion is available.")
    raw = source()
    for name in FIELDS:
        value = fields[name]
        if not isinstance(value, str) or len(value) > 48 or not NUMBER.fullmatch(value):
            raise Refused(f"Enter a nonnegative decimal for {name} (up to 48 characters).")
        key = rb'("' + name.encode() + rb'"\s*:\s*)[0-9.]+'
        raw, count = re.subn(key, lambda m: m[1] + value.encode(), raw)
        if count != 1:
            raise Refused("The template no longer has one value per input.")
    if parameters(raw) != fields:
        raise Refused("The requested values did not round-trip.")
    return raw


@dataclass(frozen=True)
class Record:
    folder: Path
    raw: bytes
    manifest: bytes
    trace: bytes

    @property
    def rows(self):
        lines = self.trace.decode("ascii").splitlines()
        if len(lines) != 32 or lines[0] != "seconds,a_mol,b_mol":
            raise Refused("Unexpected trace shape or units.")
        result = []
        for i, line in enumerate(lines[1:]):
            t, a, b = map(float, line.split(","))
            if t != i or not all(math.isfinite(x) and x >= 0 for x in (a, b)):
                raise Refused("Invalid sample.")
            result.append((t, a, b))
        return tuple(result)

    @property
    def info(self):
        return json.loads(self.manifest)


class Session:
    def __init__(self, binary, folder):
        self.binary = Path(binary).resolve(strict=True)
        self.folder = Path(folder).absolute()
        self.folder.mkdir()  # A new session never reopens or overwrites an earlier one.
        self.history = []

    def _cli(self, status, *args):
        process = subprocess.run([self.binary, *args, "--json"], cwd=self.folder,
                                 capture_output=True, timeout=10,
                                 creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        data = json.loads(process.stdout)
        if (process.returncode or process.stderr or data.get("format") != "harmony.status/1-draft"
                or data.get("status") != status or data.get("unit") != "mol" or data.get("rows") != 31):
            raise Refused(data.get("message", "The CLI could not confirm the requested operation."))
        return data

    def _execute(self, parent, original, raw):
        if original.read_bytes() != raw:
            raise Refused("The retained input changed.")
        checked = self._cli("valid", "validate", original)
        if (checked["id"], checked["model"], checked["end_s"]) != ("exchange", "closed_pair/1", 30):
            raise Refused("Unexpected scenario identity or schedule.")
        result = parent / "result"
        done = self._cli("completed", "run", original, "--out", result)
        run = self._read(parent, original, raw)
        if done["run_id"] != run.info["run_id"]:
            raise Refused("The saved run ID changed.")
        return run

    def _read(self, folder, original, raw):
        result = folder / "result"
        receipt = self._cli("verified", "verify", result, "--input", original)
        if original.read_bytes() != raw or (result / "scenario.json").read_bytes() != raw:
            raise Refused("The stored input differs from the requested values.")
        run = Record(folder, raw, (result / "run.json").read_bytes(), (result / "trace.csv").read_bytes())
        expected = {"run_id": receipt["run_id"], "scenario_id": "exchange", "model": "closed_pair/1",
                    "solver": "closed_pair/exact-f64-v1", "unit": "mol", "balance_unit": "mol",
                    "input_sha256": digest(raw), "trace_sha256": digest(run.trace), "rows": len(run.rows)}
        if not expected.items() <= run.info.items():
            raise Refused("The result identity, solver or sample digest changed.")
        return run

    def replay(self, record):
        """Recheck the retained record, then compare a completely fresh CLI execution."""
        original = record.folder / "input.json"
        if self._read(record.folder, original, record.raw) != record:
            raise Refused("The saved record changed since this session produced it.")
        with tempfile.TemporaryDirectory(dir=self.folder) as temp:
            fresh = self._execute(Path(temp), original, record.raw)
            if (fresh.info["run_id"] == record.info["run_id"] or fresh.trace != record.trace
                    or fresh.info["executable_sha256"] != record.info["executable_sha256"]):
                raise Refused("A new run did not reproduce the original trace.")
        return record

    def submit(self, fields):
        raw = render(fields)
        # A failed command can leave useful diagnostics. Never retry into that folder.
        folder = Path(tempfile.mkdtemp(prefix="case-", dir=self.folder))
        original = folder / "input.json"
        with original.open("xb") as file:
            file.write(raw)
        record = self._execute(folder, original, raw)
        self.replay(record)
        self.history.append(record)
        return record
