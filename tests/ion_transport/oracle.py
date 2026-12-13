"""Independent differential and integral references for the assigned steady channel."""
from pathlib import Path
import sys
import mpmath as mp

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"tools"))
from constants import independent_inputs  # noqa: E402

M = mp.mpf
LEVELS = (125, 250, 500, 1000)
DRIVES = {
    "positive": ("down", "zero", "up", "stop_positive"),
    "negative": ("down", "zero", "up", "stop_negative"),
    "binary": ("down", "zero", "up", "stop_positive", "stop_negative", "open"),
}
KEYS = [(system, left, right, drive, gauge)
        for system in DRIVES for left in LEVELS for right in LEVELS
        for drive in DRIVES[system] for gauge in (0, 125)]


def require(test, label):
    if not test:
        raise ValueError(label)


def si():
    k, n, e = independent_inputs([("SI-2019", x) for x in ("k_B", "N_A", "e")])
    require((k.unit, n.unit, e.unit) == ("J K^-1", "mol^-1", "C"), "SI units")
    gas = M(str(k.magnitude))*M(str(n.magnitude))
    faraday = M(str(e.magnitude))*M(str(n.magnitude))
    return gas*M("298.15"), faraday


class Reference:
    def __init__(self, key, rt, faraday):
        system, left, right, drive, gauge = key
        self.rt, self.f = rt, faraday
        self.a, self.b = M(left)/1000, M(right)/1000
        self.length = M("0.001")
        self.area = M("0.0001")
        self.duration = M(10)
        self.d = (M(0) if system == "negative" else M("1e-9"),
                  M(0) if system == "positive" else M("2e-9"))
        self.offset = M(gauge)/1000
        # Independently solve the equality of electrochemical potentials.
        change = self.chemical(self.length)-self.chemical(0)
        if drive == "open":
            # Use ambipolar flux to determine the potential gradient.
            ambipolar = 2*self.d[0]*self.d[1]/sum(self.d)
            self.voltage = (ambipolar/self.d[0]-1)*change/self.f
        elif drive.startswith("stop_"):
            self.voltage = change/self.f*(-1 if drive == "stop_positive" else 1)
        else:
            self.voltage = {"up": 1, "zero": 0, "down": -1}[drive]*rt/faraday

    def c(self, x):
        return (self.a*(self.length-x)+self.b*x)/self.length

    def chemical(self, x):
        return self.rt*mp.log(self.c(x)/1000)

    def phi(self, x):
        if self.a == self.b:
            return self.offset+self.voltage*x/self.length
        fraction = (self.chemical(x)-self.chemical(0))/(self.chemical(self.length)-self.chemical(0))
        return self.offset+self.voltage*fraction

    def potential(self, x, z):
        return self.chemical(x) + z*self.f*self.phi(x)

    def rates(self, x, i):
        z = (1, -1)[i]
        factor = -self.d[i]*self.c(x)/self.rt
        # Differentiate the local electrochemical potential numerically.
        diffusion = -self.d[i]*mp.diff(self.c, x)
        migration = factor*z*self.f*mp.diff(self.phi, x)
        net = factor*mp.diff(lambda y: self.potential(y, z), x)
        return diffusion, migration, net

    def integral(self, i, constant_flux):
        # Integrate the local dissipation density instead of using the port work.
        if not self.d[i]:
            return M(0)
        scale = self.rt*constant_flux**2/self.d[i]
        value = mp.quad(lambda x: scale/self.c(x), [0, self.length])
        return self.duration*self.area*value
