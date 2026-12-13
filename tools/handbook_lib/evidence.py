"""Frozen inputs and independent score checks for the two worked chapters."""

from decimal import Decimal
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
HYDROGEN = "hydrogen-identifiability"
DIFFUSION = "diffusion"
SCORES = "research/evidence/G10.03/evaluation/observations.json"
AUDIT = "research/evidence/G02.06/audit.json"
D = Decimal


def require(test, why):
    if not test:
        raise ValueError(why)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def lf(file):
    return file.read_bytes().replace(b"\r\n", b"\n")


def unique(items):
    result = {}
    for key, value in items:
        require(key not in result, f"duplicate key {key}")
        result[key] = value
    return result


def load(file, *, precise=False):
    def invalid(value):
        raise ValueError(f"{file}: invalid number {value}")

    return json.loads(
        file.read_bytes(),
        object_pairs_hook=unique,
        parse_constant=invalid,
        parse_float=D if precise else float,
    )


def hydrogen(data):
    mode = data["modes"]["compensated"]
    rows = mode["scores"]
    require(len(rows) == 65, f"{SCORES}: expected 65 evaluations")
    flagged, seen = [], set()
    for i, r in enumerate(rows):
        label = f"{SCORES} case {i}"
        require(
            set(r)
            == {"kind", "ppm", "energy", "radius", "numeric", "levels_ok", "joint_ok"},
            label + " fields",
        )
        for key in ("energy", "radius", "numeric"):
            v = r[key]
            require(
                type(v) in (D, int) and D(v).is_finite() and v >= 0, label + " " + key
            )
        require(
            type(r["ppm"]) is int and isinstance(r["kind"], str),
            label + " intervention",
        )
        seen.add((r["kind"], r["ppm"]))
        # Re-evaluate the archived maximum errors at the original gate. Never round for display first.
        energy = r["energy"] <= D("1e-8")
        joint = energy and r["radius"] <= D("1e-8")
        require(
            r["levels_ok"] is energy and r["joint_ok"] is joint, label + " pass flags"
        )
        flagged.append([energy, joint])
    totals = [sum(col) for col in zip(*flagged)]
    require(totals == [mode["energy"], mode["joint"]] == [65, 33], SCORES + " totals")
    require(
        len(seen) == 64 and rows[31] == rows[39] and rows[31]["ppm"] == 923,
        SCORES + " repeated input",
    )
    return {
        "flags": flagged,
        "scores": [
            {k: str(r[k]) for k in ("kind", "ppm", "energy", "radius")} for r in rows
        ],
    }


def diffusion(data):
    ledger = data["ledgers"]["diffusion"]
    req = ledger["request"]
    require(
        req["inputs"]
        == {
            "diffusivity_um2_per_s": {"unit": "um^2 s^-1", "value": 1000},
            "rms_nm": {"unit": "nm", "value": 2000},
        }
        and req["decoder"] == "free_diffusion_rms/1"
        and req["provenance"] == "synthetic"
        and ledger["unlinked_ports"] == ["rms_m"]
        and ledger["numerical_values_supplied_by_graph"] == 0,
        AUDIT + " independent inputs",
    )
    ports = {p["name"]: (p["unit"], D(p["argument"])) for p in ledger["actual_ports"]}
    require(
        ports == {"rms_m": ("m", D("2e-6")), "d_m2_s": ("m^2 s^-1", D("1e-9"))},
        AUDIT + " SI conversion",
    )
    given = req["given"]
    require(
        given
        == [
            "law.continuity",
            "law.fick",
            "condition.constant_d",
            "condition.smooth",
            "condition.no_sources",
        ],
        AUDIT + " premises",
    )
    controls = data["premise_controls"]
    require(len(controls) == 32, AUDIT + " expected 32 masks")
    for mask, row in enumerate(controls):
        require(
            row
            == {
                "mask": mask,
                "given": [v for i, v in enumerate(given) if mask & (1 << i)],
                "exit": 0 if mask == 31 else 2,
            },
            f"{AUDIT} mask {mask}",
        )
    times = []
    for i, ref in enumerate((2, 8, 1)):
        c = data["comparisons"][i]
        p = c["actual"]["ports"]
        t = p["rms_m"] ** 2 / (2 * p["d_m2_s"])
        require(
            c["model"] == "diffusion" and D(c["exact_s"]) == t == D(ref) / 1000,
            f"{AUDIT} comparison {i}",
        )
        times.append(int(t * 1000))
    return {"times": times, "premises": given, "controls": controls}


def chapters(root, pin_file=HERE / "chapters.json"):
    pins = load(pin_file)
    require(set(pins) == {HYDROGEN, DIFFUSION}, "unknown chapter")
    checked = {}
    for chapter, provider, n, record, audit in [
        (HYDROGEN, "compensated", 65, SCORES, hydrogen),
        (DIFFUSION, "free_diffusion_rms/1", 32, AUDIT, diffusion),
    ]:
        entry = pins[chapter]
        require(
            entry["provider"] == provider and entry["cases"] == n,
            chapter + " provider or case count",
        )
        expected = entry["sha256_lf"]
        require(
            record in expected
            and any(k.startswith("research/reviews/") for k in expected),
            chapter + " missing pins",
        )
        for path, digest in expected.items():
            src = root / path
            require(
                src.resolve() == src.absolute()
                and src.resolve().is_relative_to(root.resolve())
                and src.is_file(),
                f"invalid chapter file {path}",
            )
            if path == record:
                try:
                    checked.update(audit(load(src, precise=True)))
                except (KeyError, IndexError, TypeError, ArithmeticError) as error:
                    raise ValueError(f"{path}: malformed evidence {error}") from error
            require(sha(lf(src)) == digest, f"stale chapter input {path}")
    checked["chapters"] = pins
    return checked
