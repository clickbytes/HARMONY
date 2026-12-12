"""Read the pinned G02.02 subset. There is deliberately no latest-edition fallback."""

import argparse
from dataclasses import asdict, dataclass
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import sys

from graph_plan import parse_json

ROOT = Path(__file__).resolve().parents[1]
INDEX = "046b19bb31162b0ef643706545a5e0ead108fa44bbb7c30fb78ef50e4b48a7d7"


def pinned(path, digest):
    data = path.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"source revision mismatch for {path.name}")
    return parse_json(data)


@dataclass(frozen=True)
class Constant:
    edition: str
    id: str
    name: str
    value: str
    unit: str
    origin: str
    standard_uncertainty: str
    calibration: str | None

    @property
    def magnitude(self):
        return Decimal(self.value)


def read_registry(root=ROOT):
    index = pinned(root / "registry/source-index.json", INDEX)
    records = {}
    seen = set()
    for source in index["sources"]:
        edition = source["edition"]
        if edition in seen:
            raise ValueError("duplicate edition")
        seen.add(edition)
        document = pinned(root / source["records"], source["sha256_lf"])
        if document["edition"] != edition or document["format"] != "harmony.constants/1":
            raise ValueError("conflicting edition or format")
        for raw in document["values"]:
            fields = raw.copy()
            if fields.pop("dependencies") != []:
                raise ValueError("derived entries are outside this source-only registry")
            item = Constant(edition, **fields)
            if (edition, item.id) in records:
                raise ValueError("duplicate constant")
            uncertainty = Decimal(item.standard_uncertainty)
            if not (item.magnitude.is_finite() and item.magnitude > 0 and uncertainty.is_finite()):
                raise ValueError("invalid decimal")
            if item.origin == "definition":
                if uncertainty != 0 or item.calibration is not None:
                    raise ValueError("inconsistent definition")
            elif (item.origin != "measurement_adjustment" or item.calibration != edition
                  or uncertainty <= 0):
                raise ValueError("inconsistent calibration or uncertainty")
            records[edition, item.id] = item
    return records


def lookup(edition, name):
    key = (edition, name)
    try:
        return read_registry()[key]
    except KeyError:
        raise ValueError(f"no reviewed constant for {edition}/{name}") from None


def independent_inputs(keys):
    """Select a set for which no unaccounted calibration is shared."""
    records = read_registry()
    seen, groups, result = set(), set(), []
    for key in keys:
        if key in seen:
            raise ValueError("duplicate input")
        if key not in records:
            raise ValueError("unknown constant or edition")
        seen.add(key)
        item = records[key]
        if item.calibration:
            if item.calibration in groups:
                raise ValueError("shared calibration, covariance unavailable")
            groups.add(item.calibration)
        result.append(item)
    return tuple(result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition")
    parser.add_argument("name")
    args = parser.parse_args()
    try:
        print(json.dumps(asdict(lookup(args.edition, args.name)), indent=2))
    except (ValueError, OSError) as exc:
        print(f"REJECTED: {exc}", file=sys.stderr)
        sys.exit(2)
