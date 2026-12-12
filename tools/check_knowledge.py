"""Offline admission checks for the two pinned, local knowledge candidates."""

import argparse
from pathlib import Path
import sys

from jsonschema import Draft202012Validator

from compare_consumers import CASES, PINS, inputs, mapping, require
from graph_plan import file_digest, load_json, parse_json

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "schemas/knowledge/artifact-v1.schema.json"
SOLVER = "70228121fa69488de10d50cf9befab5297580ca12d0a423f0df387b027e56ca5"
SOURCES = {
    "docs/MODEL.md": "43c76374049f260f4466e2d029e60bd14785f63518be96a352a4b79e3ff69ecb",
    "src/scenario.rs": "6f4f3b88d03ff2e95a317b23ba32dd2d2f4f009d8e74d960de9d7cc448afadc6",
    "research/protocols/closed-pair-cli.md":
        "9351d3257c4cbb16ab9913e2240e43a60150884a10fc4f4967aa82cf318a162f",
}
EVIDENCE = {
    "research/reviews/G01.01.md": "22d88ed75ba45f78f3683219c84fefef8db9260f730b7c04e72be967543acc14",
    "research/reviews/G01.02.md": "7e21eb0155569c7b822c698c94c555f2465c776174994280b1ab94b150f7da9c",
    "research/runs/manifest-index.json":
        "79c4c46ddc2172fe6973c385f205060139e3838192a2bac31332facd4e76590d",
}


def structural(record):
    schema = load_json(SCHEMA)
    Draft202012Validator.check_schema(schema)
    error = next(Draft202012Validator(schema).iter_errors(record), None)
    if error is not None:
        raise ValueError(f"schema failure at {error.json_path}: {error.validator}")


def check(record):
    structural(record)
    context = record["context"]
    name = context["scenario"]
    require(name in CASES, "unsupported scenario")
    thermal = name == "thermal"
    unit = CASES[name]
    require(record["id"] == f"knowledge:HARMONY/closed-pair-{name}"
            and record["version"] == "0.1.0" and record["kind"] == "evolution",
            "unsupported identity or kind")
    require(record["status"] == "candidate" and record["profile"] == "reference",
            "inadmissible status or profile")
    require(record["supersedes"] is None and not record["dependencies"],
            "unresolved dependencies or supersession")
    require(context["frame"] == "elapsed_seconds_from_initial_state"
            and context["representation"] == ("excess_energy_above_300_K" if thermal
                                              else "amount_of_substance"), "context mismatch")
    require(record["implementation"] == dict(entry="harmony_core::exchange",
                                             path="src/exchange.rs", sha256_lf=SOLVER),
            "untrusted implementation")

    # The candidate cannot choose which filenames are opened.
    sources = {**SOURCES, f"docs/spec/{name}.json": PINS[name][0],
               f"examples/{name}/context.json": PINS[name][1]}
    refs = record["source_refs"]
    require(len(refs) == len(sources) and {x["path"]: x["sha256_lf"] for x in refs} == sources
            and all(x["license"] == "unspecified-local-only" for x in refs),
            "incomplete or changed provenance")
    for path, digest in {**sources, **EVIDENCE, "src/exchange.rs": SOLVER}.items():
        require(file_digest(ROOT / path) == digest, f"pinned file changed: {path}")
    case, details = map(parse_json, inputs(name))
    mapping(name, case, details)

    # The trusted scalar function takes exactly these five arguments in order.
    origin = "derived" if thermal else "assumed"
    arguments = [
        ("a", unit, origin, "initial.a"), ("b", unit, origin, "initial.b"),
        ("forward", "s^-1", origin, "rates_per_s.a_to_b"),
        ("reverse", "s^-1", origin, "rates_per_s.b_to_a"),
        ("seconds", "s", "derived", "sample_index * sampling.period_s"),
    ]
    require(record["inputs"] == [dict(id=i, unit=u, information=k, binding=b)
                                 for i, u, k, b in arguments], "input signature mismatch")
    require(record["outputs"] == [dict(id=i, unit=unit, information="derived")
                                  for i in ("a_at_t", "b_at_t")], "output signature mismatch")
    assumptions = {"closed_pair", "constant_nonnegative_rates", "synthetic_inputs_only"}
    if thermal:
        assumptions.update({"uniform_insulated_bodies", "constant_capacities_and_conductance"})
    require(set(record["assumptions"]) == assumptions, "assumption mismatch")
    require(record["validity"]["predicate"] == "pinned_scenario_integer_seconds_0_to_30",
            "unsupported validity predicate")
    require(record["error"]["unit"] == unit
            and record["error"]["max"] == ("1e-12" if thermal else "1e-14"), "error criterion drift")
    require(record["uncertainty"] == dict(kind="unspecified", scope="no_empirical_uncertainty_model"),
            "unsupported uncertainty claim")
    require(record["checks"] == dict(structural="required", symbolic="unreviewed",
                                     numerical="synthetic_controls_only", empirical="untested",
                                     independent_prediction="untested", evidence=list(EVIDENCE)),
            "evidence mismatch")
    return case


def bind(record, index):
    """Return all arguments for one eligible sample. Never dispatch a supplied name."""
    case = check(record)
    sampling = case["sampling"]
    require(type(index) is int and 0 <= index <= sampling["intervals"], "index outside fixture")
    return (case["initial"]["a"], case["initial"]["b"], case["rates_per_s"]["a_to_b"],
            case["rates_per_s"]["b_to_a"], index * sampling["period_s"])


def validate_batch(records):
    seen = set()
    for record in records:
        check(record)
        key = (record["id"], record["version"])
        require(key not in seen, "duplicate knowledge identity")
        seen.add(key)
    require(seen, "empty batch")
    return sorted(seen)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    try:
        for name, version in validate_batch(load_json(path) for path in parser.parse_args().files):
            print(f"{name}@{version} candidate checks passed")
    except (OSError, ValueError, RecursionError) as exc:
        print(f"REJECTED: {exc}", file=sys.stderr)
        sys.exit(2)
