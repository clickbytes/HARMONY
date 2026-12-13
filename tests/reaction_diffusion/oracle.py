"""Independent continuum, reflecting-chain and full impulse references."""
from functools import lru_cache
import mpmath as mp

N = (4, 8, 16, 32, 64)
F = (20, 100, 200, 400, 800)
EXTERNAL = ("static", "exchange", "diffusion", "coupled")
PROFILES = EXTERNAL+("boundary", "stiff", "impulse")
ACTIVE = ("coupled", "exchange", "stiff")
CLOCK = (0, 100, 250, 500, 1000, 2000)
FIELD = mp.mpf


def require(test, name):
    if not test:
        raise ValueError(name)


def permitted(profile, n, hz):
    return profile in ("static", "exchange") or (n, hz) not in ((32, 20), (64, 20))


def decay(profile):
    return FIELD(2000) if profile == "stiff" else FIELD("0.2") if profile in ACTIVE else FIELD(0)


def mean_p(profile, t):
    if profile == "boundary":
        return FIELD(5)/12+t/1000
    return (1+mp.exp(-decay(profile)*t))/4


@lru_cache(maxsize=10)
def modes(n, digits):
    # Reflecting path graph, cosine basis of all n eigenfunctions.
    factors = []
    for k in range(n):
        theta = mp.pi*k/(2*n)
        lam = 4*n*n*mp.sin(theta)**2/100
        scale = (1 if k == 0 else 2)*mp.cos(theta)/n
        factors.append((lam, [scale*mp.cos((2*i+1)*theta) for i in range(n)]))
    return factors


@lru_cache(maxsize=1600)
def reference(profile, n, t, continuous, digits):
    """Return pairs of exact cell averages at the current working precision."""
    if profile == "impulse":
        require(not continuous, "impulse reference is discrete")
        if t == 0:
            return [(FIELD(int(i == 0)), FIELD(0)) for i in range(n)]
        solutions = [FIELD(0)]*n
        for lam, mode in modes(n, digits):
            factor = mp.exp(-lam*t)
            for i, x in enumerate(mode):
                solutions[i] += x*factor
        return [(v, FIELD(0)) for v in solutions]
    if profile == "boundary":
        # Integrate the manufactured polynomial by primitive at the faces.
        def primitive(x):
            return (FIELD("0.5")+t/1000)*x - x*x/10 + x**3/60
        return [(n*(primitive(FIELD(i+1)/n)-primitive(FIELD(i)/n)), FIELD("0.25"))
                for i in range(n)]
    rate = decay(profile)
    if profile in ("diffusion", "coupled", "stiff"):
        rate += (mp.pi**2 if continuous else 2*n*n*(1-mp.cos(mp.pi/n)))/100
    mean = mean_p(profile, t)
    amplitude = FIELD(0) if profile == "exchange" else mp.exp(-rate*t)/4
    averages = [mean+amplitude*n*(mp.sin((i+1)*mp.pi/n)-mp.sin(i*mp.pi/n))/mp.pi
                for i in range(n)]
    return [(v, 1-v) for v in averages]


def cells(profile, n, t, continuous=False):
    return reference(profile, n, t, continuous, mp.mp.dps)


def discrepancy(values, exact):
    return max(abs(a-b) for row, target in zip(values, exact, strict=True)
               for a, b in zip(row, target, strict=True))


def bins(values):
    width = len(values)//4
    return [[mp.fsum(row[j] for row in values[i:i+width])/width for j in (0, 1)]
            for i in range(0, len(values), width)]


def allowed_error(profile, hz):
    if profile in ("static", "boundary", "exchange"):
        return FIELD("1e-11")
    if profile == "impulse":
        return FIELD("0.01") if hz == 800 else None
    return FIELD("1e-9") if hz >= 400 else FIELD("1e-8") if hz >= 100 else FIELD("3e-7")
