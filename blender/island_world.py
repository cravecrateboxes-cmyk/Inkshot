"""kit-island open edge: the low dune bank the zone ring wears instead of a jungle thicket wall, so the beach, the surf,
the sea and the far islets stay in view (src/data/themes/island.js, IB.Horizon.edge).

Bank_<a><b> is one 1 m cell of dune bank: a sand face that fills its cell up to 1.25 / 1.5 m (levels 0 / 1; level 2,
2.0 m, is the basalt shoulder beside a gate), a grassy crest, then the back running down to the beach 0.45 m below the
zone floor. Neighbouring modules share their edge profile exactly (IB.Horizon.edge works the levels out), so the bank
runs on without a seam; beach grass, a driftwood log or a shell of basalt sits on about a third of them.
Bank_Corner<L> sweeps level L a quarter turn round a ring corner. The ring collides to 1.2 m (theme wall.height), each
face to its own height (_COL, wall.cols); movement-only bounds keep everyone in above."""
import math
import random

import nm_kit as N

FACE = [1.25, 1.5, 2.0]


def prof(L):
    f = FACE[L]
    crest = f + (0.1 if L < 2 else 0.25)
    # a steep dune face rising inside its cell (the cell's collision box stands at its toe), the crest just behind
    return [(-0.56, -0.6), (-0.55, 0.12), (-0.38, f * 0.55), (-0.14, f), (0.02, f + 0.06), (0.3, crest), (0.75, crest - 0.02),
            (1.3, f - 0.15), (2.1, f - 0.6), (2.9, f * 0.25 - 0.45), (3.7, -0.5), (3.8, -0.6)]


def bank_col(x, y, z, nz):
    """colour by height and depth only: wet-packed sand at the foot, dry sand above, beach grass on the crest, basalt
    in the tall shoulders by the gates"""
    if nz > 0.55:
        v = math.sin(y * 1.7 + 0.4) + 0.7 * math.sin(y * 3.1 + z * 2.0)
        if z > 0.9 and v > -0.6:
            return 'grass2' if v > 0.9 else ('grass' if v > -0.1 else 'grass3')
        return 'sand'
    if nz < -0.35:
        return 'sand2'
    if z > 1.62:
        return 'rock2' if math.sin(z * 4.0 + y) > -0.2 else 'rockd'
    return 'sand2' if z < 0.35 else ('sand' if (z * 2.3 + math.sin(y * 2.0)) % 1.0 > 0.25 else 'sand2')


def tuft(k, rnd, x, y, z, s=1.0):
    """a clump of beach grass: a few long blades fanning out (cheap thin hulls, no outline)"""
    for i in range(5):
        a = i / 5 * 2 * math.pi + rnd.uniform(-0.3, 0.3)
        L = rnd.uniform(0.35, 0.6) * s
        tip = (x + math.cos(a) * L * 0.5, y + math.sin(a) * L * 0.5, z + L)
        zb = z - 0.05 - 0.007 * i      # each blade's foot at its own depth: no two share a plane
        k.hullp([(x + math.cos(a + 1.57) * 0.025, y + math.sin(a + 1.57) * 0.025, zb), (x - math.cos(a + 1.57) * 0.025, y - math.sin(a + 1.57) * 0.025, zb + 0.01),
                 (x + math.cos(a) * 0.04, y + math.sin(a) * 0.04, zb + 0.004), tip], 'grass2' if i % 2 else 'grass3', ink=False)


def bank(k, a, b, ao):
    k.begin()
    rnd = random.Random(900 + a * 10 + b)
    N.edge_bank(k, -0.5, 0.5, prof(a), prof(b), bank_col, rnd, n=2, jit=(0.0, 0.0), ink=False, both=True, quad=True)
    f = (FACE[a] + FACE[b]) / 2
    r = random.Random(950 + a * 3 + b * 7)
    if r.random() < 0.6:
        tuft(k, r, r.uniform(-0.3, 0.3), r.uniform(0.0, 0.5), f + 0.06, 1.0 + 0.3 * r.random())
    if r.random() < 0.3:
        N.rock(k, r, (r.uniform(-0.2, 0.2), r.uniform(1.4, 2.2), f - 0.45), 0.32, 0.28, 0.3, ('rock3', 'rock2', 'rockd'), n=7, top=3, ink=False)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, min(FACE[a], FACE[b]))
    k.finish('Bank_%d%d' % (a, b), ao=ao)


def bank_corner(k, L, ao):
    k.begin()
    rnd = random.Random(980 + L)
    N.edge_corner(k, prof(L), bank_col, rnd, n=3, ink=False)
    tuft(k, rnd, -0.9, 0.9, FACE[L] + 0.05, 1.2)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, FACE[L])
    k.finish('Bank_Corner%d' % L, ao=ao)


def build(k, ao):
    for a in range(3):
        for b in range(3):
            if abs(a - b) <= 1:
                bank(k, a, b, ao)
    for L in range(3):
        bank_corner(k, L, ao)
