"""Replay the source inventory with 70-digit decimal arithmetic and negative controls."""

from decimal import Decimal as D, localcontext
import copy
import hashlib
import itertools
import json
from pathlib import Path
import runpy
import sys

repo = runpy.run_path(str(Path(__file__).with_name("account.py")))
require = repo["require"]
trace = repo["trace"]


def relative(value, truth):
    return abs(value / truth - 1)


def radius(value):
    return D(5).scaleb(value.as_tuple().exponent - 1)


def atomic(nodes):
    # All constants in the unit system are exact here. Only vary printed adjusted inputs.
    def get(key):
        return D(nodes[key]["value"])

    a, m, b = get("alpha"), get("m_e"), get("tab_me_energy")
    h, c, e = get("h"), get("c"), get("e")

    def evaluate(alpha, mass, rest):
        eh = mass * (alpha * c) ** 2
        ryd = alpha**2 * mass * c / (2 * h)
        require(relative(2 * h * c * ryd, eh) < D("1e-55"), "energy identity")
        return {
            "mass_from_MeV": rest * D(10) ** 6 * e / c**2,
            "E_h": eh,
            "R_inf": ryd,
            "E_h_eV": eh / e,
        }

    center = evaluate(a, m, b)
    corners = [
        evaluate(*(x + sign * radius(x) for x, sign in zip((a, m, b), s, strict=True)))
        for s in itertools.product([-1, 1], repeat=3)
    ]
    result = {}
    for key, value in center.items():
        tab = get("m_e" if key == "mass_from_MeV" else "tab_" + key)
        lo = min(row[key] for row in corners)
        hi = max(row[key] for row in corners)
        overlap = lo <= tab + radius(tab) and hi >= tab - radius(tab)
        require(relative(value, tab) < D("5e-10"), key)
        result[key] = dict(
            value=str(value),
            reference=str(tab),
            relative=str(relative(value, tab)),
            printed_input_range=[str(lo), str(hi)],
            printed_output_half_place=str(radius(tab)),
            overlap=overlap,
        )
    return result


def historical(nodes, search):
    p, a = D(nodes["tab_p"]["value"]), D(nodes["alpha"]["value"])
    # Hard-coded arithmetic only. Do not execute expression strings from source data.
    A = (6 + D(6) ** (D(1).exp() / 4**5)) ** 2
    B = 8 - D(2) ** ((D(2) / 9) ** 7) / 5
    matches = []
    for target, formula, source in zip(
        [1 / (a * p), p * p], [A, B], search["comparisons"], strict=True
    ):
        original = D(source["target"])
        err = relative(formula, target)
        require(relative(original, target) <= D("2e-15"), "search target")
        require(abs(formula - D(source["display"])) <= D("1e-12"), "expression")
        require(
            abs(err - D(source["error_relative_native"])) <= D("2e-15"), "native error"
        )
        matches.append(
            dict(
                target=str(target),
                value=str(formula),
                relative=str(err),
                display_gap=str(abs(formula - D(source["display"]))),
                native_error_gap=str(abs(err - D(source["error_relative_native"]))),
                family_bound=str(
                    min(D(1), search["targets"] * D(source["native_corrected_p"]))
                ),
            )
        )
    return dict(
        expressions=matches,
        measured_p_route=str(1 / (A * p)),
        positive_branch=str(B.sqrt()),
        paired_route=str(1 / (A * B.sqrt())),
        calibrated_alpha=str(a),
        independent_test=False,
    )


def diffusion(local):
    evidence = json.loads(local["research/evidence/G02.06/audit.json"])
    require(
        evidence["ledgers"]["diffusion"]["numerical_values_supplied_by_graph"] == 0,
        "graph values",
    )
    packet = json.loads(local["adapters/seed_g/examples/diffusion.json"])
    require(evidence["ledgers"]["diffusion"]["request"] == packet, "request")
    result = {}
    cases = [row for row in evidence["comparisons"] if row["model"] == "diffusion"]
    # The archived fourth row reuses the rms_nm label for a zero-displacement control.
    for case, key in zip(
        cases, ["baseline", "rms_nm", "diffusivity_um2_per_s", "zero"], strict=True
    ):
        require(
            case["changed"] == ("rms_nm" if key == "zero" else key),
            "intervention label",
        )
        source = packet["inputs"]
        x = D(source["rms_nm"]["value"]) * (2 if key == "rms_nm" else 1) / 10**9
        d = (
            D(source["diffusivity_um2_per_s"]["value"])
            * (2 if key == "diffusivity_um2_per_s" else 1)
            / 10**12
        )
        if key == "zero":
            x = D(0)
        expected = x * x / (2 * d)
        require(
            case["actual"]["ports"] == dict(rms_m=float(x), d_m2_s=float(d)), "port"
        )
        delta = abs(D.from_float(float(case["actual"]["seconds"])) - expected)
        require(key not in result and delta <= D("1e-16"), "elapsed time")
        result[key] = dict(exact_s=str(expected), delta_s=str(delta))
    require(
        set(result) == {"baseline", "rms_nm", "diffusivity_um2_per_s", "zero"},
        "case set",
    )
    return result


def negative(record):
    nodes = record["nodes"]
    paths = record["paths"]
    expected = {
        "mass_from_MeV": ("c e tab_me_energy", ""),
        "R_inf": ("m_e alpha h c", ""),
        "E_h": ("m_e alpha c", ""),
        "E_h_eV": ("m_e alpha c e", ""),
        "alpha_p": ("tab_p", "alpha tab_p"),
        "alpha_pair": ("", "alpha tab_p"),
        "A": ("", "alpha tab_p"),
        "B": ("", "tab_p"),
        "selected_p": ("", "tab_p"),
        "alpha_copy": ("", "alpha"),
        "time": ("rms_nm diffusivity_um2_per_s", ""),
    }
    require(set(paths) == set(expected), "coverage")
    for goal, (run, training) in expected.items():
        data = paths[goal]
        require(
            data["online"] == sorted(run.split())
            and data["selection"] == sorted(training.split())
            and data["all_required"] == sorted(set(run.split() + training.split())),
            goal,
        )
    require(not record["admitted_providers"], "quarantine")
    missing = 0
    for goal, info in paths.items():
        for key in info["nodes"]:
            subset = nodes.copy()
            del subset[key]
            try:
                trace(subset, goal)
            except ValueError:
                missing += 1
            else:
                raise ValueError("unnecessary node " + key)
    for dependency in ["uses", "selected_by"]:
        altered = copy.deepcopy(nodes)
        altered["A"][dependency].append("alpha_pair")
        try:
            trace(altered, "alpha_pair")
        except ValueError:
            pass
        else:
            raise ValueError("cycle")

    def changes(obj):
        if isinstance(obj, dict):
            for k, v in obj.items():
                yield {name: w for name, w in obj.items() if name != k}
                for alt in changes(v):
                    yield {**obj, k: alt}
        elif isinstance(obj, list):
            yield obj + ["unreviewed"]
            for i, v in enumerate(obj):
                yield obj[:i] + obj[i + 1 :]
                for alt in changes(v):
                    yield obj[:i] + [alt] + obj[i + 1 :]
        else:
            yield None if obj is not None else False

    rejected = 0
    for changed in changes(record):
        try:
            repo["check_bytes"](repo["encoded"](changed), record)
        except ValueError:
            rejected += 1
        else:
            raise ValueError("modified inventory")
    return dict(omissions=missing, cycles=2, registry_changes=rejected)


def audit():
    frozen, local = repo["load_sources"]()
    record = repo["build"](frozen, local)
    raw = (repo["ROOT"] / repo["REGISTRY"]).read_bytes()
    repo["check_bytes"](raw, record)
    with localcontext() as ctx:
        ctx.prec = 70
        return dict(
            registry_lf=hashlib.sha256(repo["encoded"](record)).hexdigest(),
            atomic=atomic(record["nodes"]),
            selection=historical(record["nodes"], frozen["search"]),
            diffusion=diffusion(local),
            controls=negative(record),
        )


if __name__ == "__main__":
    require(len(sys.argv) == 1, "no arguments accepted")
    print(json.dumps(audit(), allow_nan=False))
