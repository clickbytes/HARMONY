"""Replay the approved producer and test the observer's complete disclosure surface."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "research/experiments/R-COMPARTMENT"))
from audit import audit, mp, TIMES, HERE


def replay(cli, producer):
    approved = json.loads((HERE / "comparison.json").read_bytes())
    mp.dps = 60
    assert audit(producer) == approved
    raw = subprocess.check_output([producer], timeout=10)
    assert sha256(raw).hexdigest() == approved["stdout_sha256"]
    source = json.loads(raw)
    result = {"producer_sha256": approved["stdout_sha256"], "views": {}}
    count = 0

    def call(*args, data=raw, failure=False):
        nonlocal count
        p = subprocess.run([cli, "history", *args], input=data, capture_output=True, timeout=10)
        if failure:
            assert p.returncode == 2 and p.stderr and not p.stdout
            count += 1
            return
        assert p.returncode == 0 and not p.stderr, (args, p)
        return p.stdout

    for mode in ("pooled", "resolved", "carry-over"):
        full = call(mode)
        assert call(mode, "--json") == full == call(mode, data=raw[:-1]+b"\r\n")
        doc = json.loads(full)
        chamber = mode == "carry-over"
        observations = doc.pop("observations")
        assert doc == dict(format="harmony.history/1", view=mode, validity="reference_only",
                           calibration="none", provenance="synthetic", unit="amol" if chamber else "mol",
                           boundary="open_chamber" if chamber else "closed_barrier",
                           limit=1e-6 if chamber else 2e-31)
        for i, (t, row) in enumerate(zip(TIMES, observations, strict=True)):
            assert json.loads(call(mode, "--at", str(t))) == {**doc, "observations": [row]}
            original = approved["closed_barrier"]["history"][i]
            if mode == "pooled":
                assert row == dict(seconds=t, common_mol=1e-18, status="unidentifiable")
                assert max(abs(p-row["common_mol"]) for p in original["pooled_mol"]) <= 2e-31
            elif mode == "resolved":
                a, b = original["left_mol"]
                assert row == dict(seconds=t, left_mol=[a,b], difference_mol=abs(a-b), status="distinct")
                if t == 60:
                    assert abs(a-b) > 1e-19
            else:
                assert set(row) == {"seconds", "cases"} and row["seconds"] == t
                for out, ref in zip(row["cases"], approved["open_chamber"], strict=True):
                    sample = ref["history"][i]["entering_label"]
                    stock = sample["stock_amol"]
                    status = "not_after_switch" if t <= 10 else "detected" if stock > 1e-6 else "below_limit"
                    assert out == dict(cells=ref["cells"], steps_per_s=ref["steps_per_s"],
                                       stock_amol=stock, outlet_amol=sample["outlet_amol"], status=status)
                    if t == 15:
                        assert status == "detected"
        result["views"][mode] = {"stdout_sha256": sha256(full).hexdigest(),
                                 "rows": len(observations), "at_15_s": observations[2]}
    # Change one token in otherwise identical raw bytes, preserving key order and float spelling.
    for field in ("pooled_mol", "left_mol", "seconds", "stock_amol", "outlet_amol"):
        prefix = f'"{field}":'.encode()
        before, sep, after = raw.partition(prefix)
        assert sep
        call("pooled", data=before+sep+b"9"+after, failure=True)
    for old, new in ((b'"entering_label"', b'"initial_label"'), (b'"none"', b'"measured"'),
                     (source["source_sha256_lf"].encode(), b"0"*64)):
        changed = raw.replace(old, new, 1)
        assert changed != raw
        call("resolved", data=changed, failure=True)
    for bad in (b"", b"{}", raw+raw, raw[:-1], raw+b" ", b"\xff"):
        call("carry-over", data=bad, failure=True)
    for args in (("future",), ("pooled","--at","16"), ("resolved","--at","-1"),
                 ("pooled","--raw"), ("carry-over","--at","60","--at","0")):
        call(*args, failure=True)
    result["refusals"] = count
    result["single_time_views"] = 18
    return result


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 3:
        raise SystemExit("Supply trusted harmony and harmony-compartment executables.")
    paths = [Path(p).resolve(strict=True) for p in sys.argv[1:]]
    with tempfile.TemporaryDirectory() as work:
        import os
        os.chdir(work)
        try:
            print(json.dumps(replay(*paths), indent=2))
            assert not list(Path(work).iterdir())
        finally:
            os.chdir(ROOT)
