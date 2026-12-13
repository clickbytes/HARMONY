"""Recompute the Windows campaign statistics without timing a new run."""

from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
ARCHIVE = "5742617153a1d2a592aff3c32d3c4d6db17723f7a86c996d1353253207cf5c33"
DRIVER = "cac01e3363062cc0e6a58fb24baf760ef7d4fedcb23304fd519f17f05c06aa8c"
REF = {
    "gravity": (
        865990,
        8,
        "756ee7902e44f2343eb23820fc11248b4e434d0b3e6a062e075ad52d162d1ad2",
    ),
    "spin": (
        406005,
        35,
        "e5fd2f569ebe4eb335e73895805173a8cd9fd59ae47e6ade07f32e038392b423",
    ),
}


def read(path, expected):
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != expected:
        raise ValueError(f"unreviewed {path.name}")
    return raw


def midpoint(values):
    assert len(values) == 12
    seq = sorted(values)
    return (seq[5] + seq[6]) / 2


def check(data):
    assert data["controls"] == {"cli": 9, "changed": 8}
    assert data["setup"]["source_bytes"] == [4315983, 2029280]
    assert set(data["results"]) == set(data["reference"]) == set(REF)
    totals = {}
    schedule = list(permutations((1, 2, 4))) * 2
    for name, (size, count, pin) in REF.items():
        ref = data["reference"][name]
        assert ref == dict(bytes=size, records=count, sha256=pin)
        campaign = data["results"][name]
        blocks = campaign["blocks"]
        assert len(blocks) == 12
        for calls, order in zip(
            [campaign["warm"], *blocks], [(1, 2, 4), *schedule], strict=True
        ):
            assert [x["workers"] for x in calls] == list(order)
            for x in calls:
                assert set(x) == {"workers", "ns", "bytes", "sha256", "rss", "peak"}
                assert all(
                    type(x[k]) is int for k in ("workers", "ns", "bytes", "rss", "peak")
                )
                assert x["bytes"] == size and x["sha256"] == pin
                assert 0 < x["ns"] <= 10**10 and 0 < x["rss"] <= x["peak"] <= 2**28
        pairs = [{x["workers"]: x for x in block} for block in blocks]
        independent = {}
        for w in (1, 2, 4):
            times = [pair[w]["ns"] for pair in pairs]
            ratios = [pair[1]["ns"] / pair[w]["ns"] for pair in pairs]
            wins = sum(v > 1 for v in ratios)
            typical = midpoint(times)
            ratio = midpoint(ratios)
            independent[str(w)] = dict(
                median_ns=typical,
                min_ns=min(times),
                max_ns=max(times),
                mad_ns=midpoint([abs(t - typical) for t in times]),
                wins=wins,
                paired=ratio,
                benefit=wins >= 10 and ratio > 1.05,
                max_peak=max(p[w]["peak"] for p in pairs),
            )
        assert independent == campaign["summary"]
        totals[name] = dict(
            measured_ns=sum(s["ns"] for block in blocks for s in block),
            warm_ns=sum(s["ns"] for s in campaign["warm"]),
            measured_bytes=size * 36,
            measured_records=count * 36,
        )
    return totals


def main():
    if len(sys.argv) != 1 or not __debug__:
        raise SystemExit("use Python without -O and no arguments")
    read(Path(__file__).with_name("profile.py"), DRIVER)
    raw = read(ROOT / "research/evidence/G11.01/campaign.json", ARCHIVE)
    data = json.loads(raw)
    totals = check(data)
    other = read(
        ROOT / "research/evidence/G11.01/replica.json",
        "7212954be19ba741ec856b273d659c7a289b25ee914401af3e30aa982e472d99",
    )
    replica = check(json.loads(other))
    rejected = 0
    for name in REF:
        for i in range(12):
            for field, bad in (
                ("workers", False),
                ("ns", 0),
                ("rss", 1 << 30),
                ("peak", -1),
                ("sha256", ""),
                ("bytes", 0),
            ):
                altered = json.loads(raw)
                altered["results"][name]["blocks"][i][i % 3][field] = bad
                try:
                    check(altered)
                except AssertionError:
                    rejected += 1
                else:
                    raise ValueError("altered trial accepted")
    print(json.dumps(dict(totals=totals, replica=replica, refusals=rejected)))


if __name__ == "__main__":
    main()
