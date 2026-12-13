"""CC0-1.0. BABE fe30eb20a5b51e5de2923928cfb40b16d6d9b906, engine/plugins/gravity_newton.py lines 65-136.
HARMONY provides a compatible return record. The original function follows verbatim.
"""

import math
from collections import namedtuple

Contribution = namedtuple("Contribution", "acceleration potential_energy work visits")


def contribute(view, parameters, active=None):
    """Accelerations for the active parcels, and the potential energy of all of them.

    The potential is always summed over every pair, even when only some parcels
    are being advanced, because the ledger is a reading of the whole state. A
    ledger taken over part of a state would show conservation that is not there.
    """
    n = len(view)
    g = float(parameters["G"])
    floor2 = float(parameters["softening"]) ** 2

    positions = [view.position(i) for i in range(n)]
    mass = view.mass
    support2 = [s * s for s in view.support]

    ax = [0.0] * n
    ay = [0.0] * n
    az = [0.0] * n
    # Per-parcel potential, so that the total is 0.5 * sum(m_i phi_i). The same
    # expression as in gravity_tree, so that the two are compared like for like.
    phi = [0.0] * n
    work = 0

    wanted = range(n) if active is None else active
    # The pair loop is written once and run for every parcel, so that the
    # symmetry of the law is visible: parcel i feels j exactly as j feels i.
    for i in wanted:
        xi, yi, zi = positions[i]
        e2_i = floor2 + support2[i]
        sx = sy = sz = 0.0
        sphi = 0.0
        for j in range(n):
            if j == i:
                continue
            xj, yj, zj = positions[j]
            dx = xj - xi
            dy = yj - yi
            dz = zj - zi
            r2 = dx * dx + dy * dy + dz * dz + e2_i + support2[j]
            if r2 == 0.0:
                # Two parcels at the same point with no softening. The law says
                # nothing here, and saying nothing is the right answer: a silent
                # zero would hide a scenario that cannot be integrated.
                raise ZeroDivisionError(
                    "parcels %d and %d are at the same point and their combined "
                    "softening is zero; the law has no value there" % (i, j))
            inv_r = 1.0 / math.sqrt(r2)
            f = g * mass[j] * inv_r * inv_r * inv_r
            sx += f * dx
            sy += f * dy
            sz += f * dz
            sphi -= g * mass[j] * inv_r
            work += 1
        ax[i] = sx
        ay[i] = sy
        az[i] = sz
        phi[i] = sphi

    if active is None:
        potential = 0.5 * math.fsum(mass[i] * phi[i] for i in range(n))
    else:
        # Not computed, and said so. The whole state's potential needs every pair,
        # which is the work that asking for a subset was meant to avoid. The engine
        # recomputes it when the ledger is read, and reading the ledger therefore
        # costs a full evaluation -- which is why a run does not read it every tick.
        potential = None

    # Direct summation examines no nodes: it has no tree to walk. Reporting zero
    # rather than leaving it out is the point, because it makes the two plugins
    # comparable on both counters, and the tree's whole case rests on the second.
    return Contribution(acceleration=(ax, ay, az), potential_energy=potential,
                        work=work, visits=0)
