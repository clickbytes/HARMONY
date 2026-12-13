"""Build the finite G10.02 inventory in memory. All source expressions stay inert."""

import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
SOURCES = "research/seed-audit/sources.json"
SOURCE_HASH = "bc27a7b55435c6527de9934f81ba4de0a78b6821510c0fd23156f30ad700ab3e"
REGISTRY = "registry/generator-candidates.json"


def require(ok, where):
    if not ok:
        raise ValueError(where)


def load_sources():
    def read(name, digest):
        data = (ROOT / name).read_bytes().replace(b"\r\n", b"\n")
        require(hashlib.sha256(data).hexdigest() == digest, name)
        return data

    frozen = json.loads(read(SOURCES, SOURCE_HASH))
    local = {name: read(name, digest) for name, digest in frozen["local_lf"].items()}
    require(
        frozen["local_lf"]["adapters/seed_g/upstream/data/graphs/diffusion.json"]
        == frozen["sha256_lf"]["SEED-G/data/graphs/diffusion.json"],
        "different graph",
    )
    return frozen, local


def trace(nodes, goal):
    """Distinguish evaluation inputs and inputs that selected the expression."""
    stack = set()
    used = set()

    def visit(name):
        require(name in nodes and name not in stack, "unknown or cyclic " + name)
        stack.add(name)
        used.add(name)
        node = nodes[name]
        if node["kind"] == "root":
            online, offline = {name}, set()
        else:
            online, offline = set(), set()
            for item in node["uses"]:
                a, b = visit(item)
                online.update(a)
                offline.update(b)
            for item in node["selected_by"]:
                a, b = visit(item)
                offline.update(a | b)
        stack.remove(name)
        return online, offline

    run, training = visit(goal)
    return dict(
        online=sorted(run),
        selection=sorted(training),
        all_required=sorted(run | training),
        nodes=sorted(used),
    )


def build(frozen, local):
    nodes = {}
    for file in ("si", "codata"):
        doc = json.loads(local[f"knowledge/constants/{file}.json"])
        for x in doc["values"]:
            if x["id"] in {"h", "c", "e", "m_e", "alpha"}:
                nodes[x["id"]] = dict(
                    kind="root",
                    value=x["value"],
                    unit=x["unit"],
                    origin=x["origin"],
                    u=x["standard_uncertainty"],
                    source=doc["edition"],
                )
    for key, (value, u, unit) in frozen["codata2022"].items():
        nodes["tab_" + key] = dict(
            kind="root",
            value=value,
            u=u,
            unit=unit,
            origin="measurement_adjustment",
            source="CODATA-2022",
        )
    packet = json.loads(local["adapters/seed_g/examples/diffusion.json"])
    for key, entry in packet["inputs"].items():
        nodes[key] = dict(
            kind="root",
            value=str(entry["value"]),
            unit=entry["unit"],
            origin="synthetic",
            u=None,
            source="G02.06",
        )

    def add(key, unit, rule, uses, selected=()):
        nodes[key] = dict(
            kind="operation",
            unit=unit,
            equation=rule,
            uses=uses,
            selected_by=list(selected),
        )

    add(
        "mass_from_MeV",
        "kg",
        "tab_me_energy * 10^6 * e / c^2",
        ["tab_me_energy", "e", "c"],
    )
    add("E_h", "J", "m_e * (alpha * c)^2", ["m_e", "alpha", "c"])
    add("R_inf", "m^-1", "E_h / (2 * h * c)", ["E_h", "h", "c"])
    add("E_h_eV", "eV", "E_h / e", ["E_h", "e"])
    add("A", "1", frozen["search"]["comparisons"][0]["formula"], [], ["alpha", "tab_p"])
    add("B", "1", frozen["search"]["comparisons"][1]["formula"], [], ["tab_p"])
    add("selected_p", "1", "positive sqrt(B)", ["B"])
    add("alpha_p", "1", "1 / (A * tab_p)", ["A", "tab_p"])
    add("alpha_pair", "1", "1 / (A * selected_p)", ["A", "selected_p"])
    add("alpha_copy", "1", "stored target digits", [], ["alpha"])
    add(
        "time",
        "s",
        "(rms_nm / 10^9)^2 / (2 * diffusivity_um2_per_s / 10^12)",
        ["rms_nm", "diffusivity_um2_per_s"],
    )
    groups = {
        "atomic": dict(
            status="reference_arithmetic",
            outputs=["mass_from_MeV", "E_h", "R_inf", "E_h_eV"],
            domain="Vacuum low-energy constants. Infinite nuclear mass scale. SI 2019. Rest frame for mass energy.",
            premise="Positive adjusted values. Hartree equals twice h c times R_inf. Electronvolt uses exact elementary charge.",
            source="SEED ledger plus explicit SI conversions and CODATA 2022 definitions",
            missing=[
                "joint covariance",
                "unrounded adjustment",
                "independent empirical validation",
            ],
        ),
        "selected": dict(
            status="retrospective_only",
            outputs=["A", "B", "selected_p", "alpha_p", "alpha_pair"],
            domain="Two positive dimensionless iteration 107 matches only. exp(1) is Euler's number.",
            premise="Positive ratio branch, real powers, target-dependent discrete choice of formula, no continuous fit at replay.",
            source="SEED iter107 k=6 and iter10 w3. Search history in sources.json. One archived GPU run for this k, no local enumeration.",
            missing=[
                "full machine cost",
                "independent prediction",
                "physical mechanism",
                "joint covariance",
            ],
        ),
        "lookup": dict(
            status="negative_control",
            outputs=["alpha_copy"],
            domain="One archived decimal literal",
            premise="Copy all digits of the adjustment into a table.",
            source="HARMONY CODATA-2022 alpha",
            missing=["generalization rule", "independent prediction"],
        ),
        "diffusion": dict(
            status="synthetic_reference",
            outputs=["time"],
            domain="Unbounded one-dimensional coordinate, SI elapsed time, no drift",
            premise=packet["given"] + packet["assumptions"],
            source="SEED-G diffusion plus HARMONY G02.06 binding, one scalar Rust call per archived time",
            missing=[
                "measured diffusivity",
                "measured displacement",
                "field initial and boundary values",
            ],
        ),
    }
    paths = {key: trace(nodes, key) for g in groups.values() for key in g["outputs"]}
    return dict(
        format="harmony.generator-candidates/1",
        owner="HARMONY",
        revision=1,
        sources=SOURCES,
        sources_sha256_lf=SOURCE_HASH,
        admitted_providers=[],
        calibration="All CODATA-2022 rows share one adjustment. No statistical independence assumed.",
        selection="Count selection even when the outcome is stored in the program. Other screened targets, nulls and grammar are additional campaign context, outside the two recovered fits.",
        computation="Decimal arithmetic, 70 significant digits, zero local solver calls. Archived selection used binary64. No upstream code executed.",
        groups=groups,
        nodes=nodes,
        paths=paths,
    )


def encoded(record):
    return (
        json.dumps(record, indent=2, ensure_ascii=True, allow_nan=False) + "\n"
    ).encode()


def check_bytes(raw, record):
    require(
        raw.replace(b"\r\n", b"\n") == encoded(record),
        "registry differs from frozen reconstruction",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--print", action="store_true", dest="emit")
    args = parser.parse_args()
    frozen, local = load_sources()
    record = build(frozen, local)
    if args.emit:
        sys.stdout.buffer.write(encoded(record))
    else:
        check_bytes((ROOT / REGISTRY).read_bytes(), record)
        print(
            "Verified",
            len(record["paths"]),
            "outputs,",
            len(record["nodes"]),
            "nodes, zero admitted providers",
        )


if __name__ == "__main__":
    main()
