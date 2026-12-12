"""Two fixed, offline bindings. A document never supplies a function or a path."""

from copy import deepcopy

from .bridge import FIXTURES, canonical, export_graph, require

DIFFUSION = "fixture.diffusion"
OSCILLATORS = "fixture.oscillators"
D_RELATION = "relation.derive_diffusion"
COMMON = {"format", "graph", "context", "given"}
D_RULES = {
    "unbounded_coordinate",
    "no_drift",
    "displacement_from_initial_position",
    "mean_square_equals_two_D_t",
}
M_RULES = {
    "laboratory_frame",
    "equilibrium_at_zero",
    "initial_time_zero",
    "velocity_verlet",
}


def _exact_list(actual, expected, reason):
    require(type(actual) is list and all(type(x) is str for x in actual), reason)
    require(len(actual) == len(set(actual)) and set(actual) == set(expected), reason)


def _check(packet, request, fields, fmt):
    canonical(request)
    require(
        type(request) is dict
        and request.keys() == COMMON | fields
        and request["format"] == fmt,
        "invalid request",
    )
    source = export_graph(packet)
    require(source["id"] == request["graph"], "graph mismatch")
    return source


def _pinned(packet):
    require(
        packet["canonical_sha256"] == FIXTURES.get(packet["document"]["id"]),
        "unreviewed graph content",
    )


def _joint(source, request, relation):
    require(type(relation) is str, "invalid relation identifier")
    edge = next((e for e in source["relations"] if e["id"] == relation), None)
    require(edge is not None and edge["kind"] == "derivation", "not a derivation")
    ids = edge["inputs"] + edge["conditions"]
    local = {n["id"]: n for n in source["nodes"]}
    require(
        edge["context"] == request["context"]
        and all(local[k]["context"] == edge["context"] for k in ids + edge["outputs"]),
        "incompatible context",
    )
    _exact_list(request["given"], ids, "unresolved or extraneous premises")
    return edge


def derive(packet, request):
    """Report one conditional consequence. Never run or parse expression text."""
    source = _check(packet, request, {"relation"}, "harmony.seed-g-premises/1")
    edge = _joint(source, request, request["relation"])
    _pinned(packet)
    require(
        source["id"] == DIFFUSION and edge["id"] == D_RELATION, "unsupported relation"
    )
    return dict(
        status="conditional_equation_only",
        graph=source["id"],
        context=edge["context"],
        relation=edge["id"],
        given=edge["inputs"] + edge["conditions"],
        outputs=list(edge["outputs"]),
        result="No initial or boundary data supplied. No field solution inferred.",
    )


def _value(inputs, name, unit, low, high):
    v = inputs[name]
    require(
        type(v) is dict and v.keys() == {"unit", "value"} and v["unit"] == unit,
        "wrong input unit or shape",
    )
    x = v["value"]
    require(type(x) is int and low <= x <= high, "input outside domain")
    return x


def _diffusion(source, request):
    edge = _joint(source, request, D_RELATION)
    _exact_list(request["assumptions"], D_RULES, "unresolved diffusion assumptions")
    args = request["inputs"]
    require(
        args.keys() == {"rms_nm", "diffusivity_um2_per_s"}, "incomplete diffusion call"
    )
    length = _value(args, "rms_nm", "nm", 0, 10**9)
    coefficient = _value(args, "diffusivity_um2_per_s", "um^2 s^-1", 1, 10**6)
    return dict(
        declaration=edge["outputs"],
        equation_basis="conditional_substitution",
        actual_ports=[
            dict(
                name="rms_m",
                unit="m",
                supplied_by="rms_nm",
                graph_role="additional_observable",
                conversion="nm / 1e9",
                argument=repr(length / 10**9),
            ),
            dict(
                name="d_m2_s",
                unit="m^2 s^-1",
                supplied_by="diffusivity_um2_per_s",
                graph_role="quantity.diffusivity",
                conversion="um^2/s / 1e12",
                argument=repr(coefficient / 10**12),
            ),
        ],
        unused_states=["quantity.density", "quantity.flux"],
        local_rules=[
            "one-coordinate second moment = 2 D t",
            "invert the second moment for elapsed time",
            "binary64 normal-range checks",
        ],
        output="elapsed time in seconds for the supplied RMS displacement",
        exclusions=[
            "density field solution",
            "first-passage time",
            "radial three-dimensional displacement",
        ],
    )


def _spring(request):
    require(request["context"] == "context.mechanics", "incompatible context")
    _exact_list(
        request["given"],
        {"law.mechanical", "condition.ideal_spring"},
        "spring law and ideal conditions required",
    )
    _exact_list(request["assumptions"], M_RULES, "unresolved mechanical assumptions")
    args = request["inputs"]
    specs = [
        ("mass_g", "g", 1000, 5000, "quantity.mass", "g / 1000 to kg"),
        (
            "stiffness_n_per_m",
            "N m^-1",
            1,
            16,
            "quantity.stiffness",
            "N/m equals kg s^-2",
        ),
        (
            "displacement_mm",
            "mm",
            -1000,
            1000,
            "quantity.displacement",
            "initial mm / 1000 to m",
        ),
        (
            "velocity_mm_per_s",
            "mm s^-1",
            -1000,
            1000,
            "additional_initial_velocity",
            "mm/s / 1000 to m/s",
        ),
        ("duration_s", "s", 1, 32, "additional_horizon", "integer seconds"),
        (
            "steps_per_s",
            "s^-1",
            8,
            256,
            "additional_resolution",
            "step duration is the reciprocal in seconds",
        ),
    ]
    require(args.keys() == {p[0] for p in specs}, "incomplete spring call")
    ports = []
    for name, unit, lo, hi, role, rule in specs:
        value = _value(args, name, unit, lo, hi)
        ports.append(
            dict(
                name=name,
                unit=unit,
                supplied_by=name,
                graph_role=role,
                conversion=rule,
                argument=str(value),
            )
        )
    require(
        args["steps_per_s"]["value"] in (8, 16, 32, 64, 128, 256),
        "unsupported step count",
    )
    return dict(
        declaration=["law.mechanical"],
        equation_basis="externally_assumed",
        actual_ports=ports,
        unused_states=["quantity.charge"],
        local_rules=[
            "initial displacement and velocity",
            "velocity Verlet half kicks",
            "binary64 arithmetic",
            "energy and unwrapped phase diagnostics",
        ],
        output="time series of position in m, velocity in m/s, energy in J and phase in rad when defined",
        exclusions=[
            "LC parameter inference",
            "conversion from displacement to charge",
            "damping and forcing",
        ],
    )


def bind(packet, request):
    """Build a data-only call ledger. Only trusted tests link to the Rust libraries."""
    source = _check(
        packet,
        request,
        {"decoder", "provenance", "assumptions", "inputs"},
        "harmony.seed-g-binding/1",
    )
    _pinned(packet)
    require(
        request["provenance"] == "synthetic" and type(request["inputs"]) is dict,
        "invalid scenario",
    )
    if source["id"] == DIFFUSION and request["decoder"] == "free_diffusion_rms/1":
        facts = _diffusion(source, request)
    elif source["id"] == OSCILLATORS and request["decoder"] == "harmonic_spring/1":
        facts = _spring(request)
    else:
        raise ValueError("unsupported decoder and graph")
    declared = [
        n["id"]
        for n in source["nodes"]
        if n["context"] == request["context"]
        and n.get("quantity", {}).get("role") == "input"
    ]
    ports = facts["actual_ports"]
    linked = [p["graph_role"] for p in ports if p["graph_role"].startswith("quantity.")]
    require(set(declared) <= set(linked), "unbound graph inputs")
    return dict(
        format="harmony.seed-g-audit/1",
        canonical_sha256=packet["canonical_sha256"],
        request=deepcopy(request),
        declared_input_quantities=declared,
        linked_quantities=linked,
        numerical_values_supplied_by_graph=0,
        provenance="synthetic",
        uncertainty="empirical uncertainty unknown",
        unlinked_ports=[p["name"] for p in ports if p["graph_role"] not in linked],
        **facts,
    )
