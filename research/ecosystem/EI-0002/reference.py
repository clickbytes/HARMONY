"""EI-0002 independent references in SI. No Rust routines or solver data."""
from functools import lru_cache

from mpmath import mp

mp.dps = 90
Q = mp.mpf
RT = Q("1.380649e-23") * Q("6.02214076e23") * Q("298.15")
F = Q("1.602176634e-19") * Q("6.02214076e23")
CLOCK = {"slab": (0, 10, 3600, 14400, 43200, 86400),
         "compartment": (0, 10, 15, 20, 30, 60)}
LEVELS = {"slab": (125, 250, 500, 1000), "compartment": (0, 250, 500, 1000)}
MARKER = {"slab": ("absent",), "compartment": ("left", "right")}
LIMITS = {
    "slab": dict(c=Q("1e-13"), n=Q("2e-18"), f=Q("1e-23"), q=Q("2e-13"), w=Q("2e-14")),
    "compartment": dict(c=Q("1e-16"), n=Q("2e-31"), f=Q("1e-33"), q=Q(0), w=Q("2e-27")),
}


def cases():
    for name in CLOCK:
        for a in LEVELS[name]:
            for b in LEVELS[name]:
                for tag in MARKER[name]:
                    yield name, a, b, tag


def spec(case, species):
    name, a, b, marker = case
    if name == "slab":
        # Convert mL, cm², mm and mmol/m³. Add the half resistances in series.
        volumes = (10*Q("1e-6"), 30*Q("1e-6"))
        resistance = (1/Q("1e-9") + 1/Q("2e-9"))/2
        g = Q("1e-4")/(Q("1e-3") * resistance)
        return volumes, (Q(a)/1000, Q(b)/1000), g, (1, -1)[species]
    # Work in micrometres before converting the volumes and conductance.
    volumes = (1000*Q("1e-18"), 2000*Q("1e-18"))
    if species:
        return volumes, ((Q("0.001"), Q(0)) if marker == "left" else (Q(0), Q("0.001"))), Q(0), 0
    return volumes, (Q(a)/10**6, Q(b)/10**6), Q("0.1")*100*Q("1e-18"), 0


@lru_cache(maxsize=None)
def endpoint(name, v, c, g, t):
    n = [volume*level for volume, level in zip(v, c, strict=True)]
    if not g or not t or c[0] == c[1]:
        evolved = n
    elif name == "slab":
        generator = mp.matrix([[-g/v[0], g/v[1]], [g/v[0], -g/v[1]]])
        evolved = list(mp.expm(generator*t) * mp.matrix(n))
    else:
        contrast = (c[0]-c[1])*mp.exp(-t*g*(1/v[0]+1/v[1]))
        left = (sum(n)+v[1]*contrast)/sum(v)
        right = (sum(n)-v[0]*contrast)/sum(v)
        evolved = [left*v[0], right*v[1]]
    levels = [x/vol for x, vol in zip(evolved, v, strict=True)]

    def free(ns):
        # Independent endpoint potential at c° = 1000 mol/m³.
        return RT*sum(x*(mp.log(x/(vol*1000))-1) for x, vol in zip(ns, v, strict=True) if x)
    return evolved, levels, g*(levels[0]-levels[1]), n[0]-evolved[0], free(n)-free(evolved)


@lru_cache(maxsize=None)
def dissipation(v, c, g, t):
    """Time integral with s=t*u² to remove the empty-side endpoint singularity."""
    if not t or not g or c[0] == c[1]:
        return Q(0)
    alpha = 1/v[0]+1/v[1]
    difference = c[0]-c[1]

    def transformed(u):
        if not u:
            return Q(0)
        z = -g*alpha*t*u*u
        amount = -difference*mp.expm1(z)/alpha
        lft = c[0]-amount/v[0]
        rgt = c[1]+amount/v[1]
        rate = g*difference*mp.exp(z)
        return 2*u*t*RT*rate*mp.log(lft/rgt)
    return mp.quad(transformed, [0, 1])
