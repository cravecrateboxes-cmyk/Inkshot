"""kit-grove open edge: the low root-bound earth bank the hollow's ring wears instead of a 6 m cliff wall, and cheap
redwood spires for the forest receding beyond it (src/data/themes/grove.js, IB.Horizon). Built on nm_kit.

Bank_<a><b> is one 1 m cell of forest bank: an earth face that fills its cell up to 1.35 / 1.8 / 2.6 m (levels 0 - 2;
level 3, 4.0 m, flanks the gates), a mossy lip, the forest floor climbing behind it and sinking into the code-built
terrain. Faces are coloured by height and depth only (soil, duff and root-stained bands), so the bank runs on without
a stripe per metre; a fern, a root arching out of the face or a mossy stone sits on about a third of the modules.
IB.Horizon.edge works the levels out so neighbours share their edge profile. Bank_Corner<L> sweeps a ring corner.
The ring collides to 1.2 m (theme wall.height), each face to its own height (_COL, wall.cols); movement-only bounds
keep everyone in above (the walkways at 9 m included).

Redwood_Far_A / B: a redwood seen from 30 - 200 m, a single lathe (a buttressed foot, the bare red column, a narrow
crown of drooping sprays), 60 - 80 triangles and no outline, so the forest can stand in depth round the hollow."""
import math
import random

import nm_kit as N

BANK = [(1.35, 1.7, 2.6, 6.0), (1.8, 2.2, 3.3, 6.5), (2.6, 3.0, 4.4, 7.0), (4.0, 4.5, 6.2, 7.5)]
BANDS = [(0.35, 'soil'), (0.18, 'mud'), (0.42, 'duff'), (0.25, 'soil'), (0.3, 'rock2'), (0.4, 'soil'), (0.2, 'duff')]


def prof(L):
    f, l, t, d = BANK[L]
    return N.edge_profile(f, l, t, depth=d, lip=0.18 + 0.04 * L, back=-0.6)


def bank_col(seed):
    st = N.Strata(seed, BANDS, warp=0.12, dip=(0.0, -0.01))

    def fn(x, y, z, nz):
        if nz > 0.7:
            v = math.sin(y * 0.9 + 0.3) + 0.6 * math.sin(y * 2.3 + z * 1.1)
            return 'moss' if v > 0.4 else ('mossd' if v > -0.5 else 'duff')
        if nz > 0.42:
            return 'mossd' if math.sin(y * 1.3 + z) > 0.0 else 'duff'
        if nz < -0.35:
            return 'rockd'
        return st(0.0, y, z, nz)
    return fn


def bank(k, a, b, ao):
    k.begin()
    rnd = random.Random(1200 + a * 10 + b)
    N.edge_bank(k, -0.5, 0.5, prof(a), prof(b), bank_col(5), rnd, n=2, jit=(0.0, 0.0), ink=False, both=True, quad=True)
    f = (BANK[a][0] + BANK[b][0]) / 2
    led = (BANK[a][1] + BANK[b][1]) / 2
    r = random.Random(1300 + a * 5 + b * 11)
    p = r.random()
    if p < 0.14:      # a root arching out of the face and back into it
        x = r.uniform(-0.3, 0.3)
        k.tube([(x - 0.25, -0.38, f * 0.9), (x, -0.62, f * 0.55), (x + 0.2, -0.45, f * 0.15), (x + 0.3, -0.3, -0.05)], 0.07, 'bark2', seg=6, ink=False, r1=0.04)
    elif p < 0.26:    # a fern on the lip
        for i in range(6):
            ang = i / 6 * 2 * math.pi + r.uniform(-0.2, 0.2)
            L = r.uniform(0.5, 0.75)
            zb = f + 0.1 - 0.008 * i
            k.hullp([(math.cos(ang + 1.57) * 0.05, -0.2 + math.sin(ang + 1.57) * 0.05, zb), (-math.cos(ang + 1.57) * 0.05, -0.2 - math.sin(ang + 1.57) * 0.05, zb + 0.012),
                     (math.cos(ang) * L, -0.2 + math.sin(ang) * L, f + 0.35), (math.cos(ang) * L * 0.5, -0.2 + math.sin(ang) * L * 0.5, f + 0.45)],
                    'fern' if i % 2 else 'fern2', ink=False)
    elif p < 0.34:    # a mossy stone on the ledge
        N.rock(k, r, (r.uniform(-0.2, 0.2), r.uniform(1.0, 1.8), led - 0.12), 0.34, 0.3, 0.32, ('moss', 'rock', 'rockd'), n=7, top=3, ink=False)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, min(BANK[a][0], BANK[b][0]))
    k.finish('Bank_%d%d' % (a, b), ao=ao)


def bank_corner(k, L, ao):
    k.begin()
    rnd = random.Random(1400 + L)
    N.edge_corner(k, prof(L), bank_col(5), rnd, n=3, ink=False)
    N.rock(k, rnd, (-1.1, 1.1, BANK[L][1] - 0.1), 0.45, 0.4, 0.45, ('moss', 'rock', 'rockd'), n=8, top=4, ink=False)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, BANK[L][0])
    k.finish('Bank_Corner%d' % L, ao=ao)


def redwood_far(k, name, seed, h, r0):
    """a far redwood: one 7-sided lathe, bark below, a narrow crown of drooping spray tiers (dark green, lit tops)"""
    k.begin()
    rnd = random.Random(seed)
    prof = [(r0 * 1.5, -0.6), (r0 * 1.05, 1.5), (r0 * 0.75, h * 0.45)]
    cols = ['farbark', 'farbark', 'farbark']
    z = h * 0.45
    tiers = 5
    for t in range(tiers):
        rr = r0 * (4.2 - t * 0.55) * rnd.uniform(0.9, 1.1)
        th = h * 0.5 / tiers
        prof += [(rr, z + th * 0.2), (rr * 0.35, z + th * 0.95)]
        cols += ['far2', 'far']
        z += th
    prof.append((0.0, h))
    cols.append('far')
    k.lathe(prof, lambda i: cols[min(i, len(cols) - 1)], seg=7, a0=rnd.uniform(0, 1), ink=False)
    k.finish(name)


def build(k, ao):
    for a in range(4):
        for b in range(4):
            if abs(a - b) <= 1:
                bank(k, a, b, ao)
    for L in range(4):
        bank_corner(k, L, ao)
    redwood_far(k, 'Redwood_Far_A', 3, 46.0, 1.2)
    redwood_far(k, 'Redwood_Far_B', 4, 58.0, 1.5)
