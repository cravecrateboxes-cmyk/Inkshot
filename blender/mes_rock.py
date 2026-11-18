"""kit-mesa rock: cliff wall modules (banded sandstone whose strata, ledges and overhangs run on unbroken from module
to module), the corner column, the timbered gate portal cut into the cliff and its plank door, the slot-canyon trail
walls, rippled wash tiles, the mesas (walkable 3.6 m plateaus with steps cut into their flank), the butte, boulder
clusters, the natural stone arch (zone 1 landmark), the rope bridge and the distant buttes and ranges (backdrop)."""
import math
import random

from mathutils import Vector

import nm_kit as N
from nm_kit import EMB
import upgrade_shapes_e as UE

H = 14.0        # cliff walls / trail walls
TOP = 3.6       # mesa plateaus, bridge decks, dwelling roofs
# strata: (bottom z, colour); every rock piece uses the same table so the bands line up across the canyon
BANDS = [(0.0, 'rockR'), (0.7, 'rockO'), (1.5, 'rockR2'), (2.3, 'rockP'), (2.9, 'rockR'), (3.45, 'rockC'), (3.9, 'rockR'),
         (5.0, 'rockO'), (6.2, 'rockR2'), (7.0, 'rockC'), (7.6, 'rockR'), (9.0, 'rockP'), (10.2, 'rockO'), (11.4, 'rockR2'),
         (12.6, 'rockC'), (13.3, 'rockW')]
BAND_OUT = [0.02, 0.06, 0.03, 0.08, 0.04, 0.11, 0.05, 0.09, 0.14, 0.2, 0.12, 0.26, 0.18, 0.22, 0.3, 0.34]


def band(z):
    c = BANDS[0][1]
    for z0, cc in BANDS:
        if z >= z0:
            c = cc
    return c


def band_i(z):
    i = 0
    for j, (z0, _) in enumerate(BANDS):
        if z >= z0:
            i = j
    return i


def edge_d(z):
    """the relief every cliff module shares along its edge columns: each band stands out its own amount; the step up
    at a band's foot is a short slope (an overhang where the band above stands further out); the rim rounds back
    into the module's own cell (so no two modules' tops ever overlap)"""
    i = band_i(z)
    z0 = BANDS[i][0]
    o = BAND_OUT[i]
    if i > 0 and z - z0 < 0.12 and BAND_OUT[i] - BAND_OUT[i - 1] > 0.05:
        t = (z - z0) / 0.12
        o = BAND_OUT[i - 1] + (o - BAND_OUT[i - 1]) * t
    if z > H - 0.45:
        o *= max(0.0, (H - z) / 0.45)
    return min(o, 0.08) if z < 2.0 else o


def zstations(z0=0.0, z1=H, step=1.0):
    """height stations: every band boundary, a slope station where a band overhangs the one below it, the rounded
    rim, and fill-in stations at most `step` apart"""
    zs = {z0, z1}
    for i, (b, _) in enumerate(BANDS):
        if z0 < b < z1:
            zs.add(b)
            if i > 0 and BAND_OUT[i] - BAND_OUT[i - 1] > 0.05 and b + 0.12 < z1:
                zs.add(b + 0.12)
    if z1 >= H - 0.01:
        zs.add(H - 0.45)
    out = sorted(zs)
    res = []
    for a, b in zip(out, out[1:]):
        res.append(a)
        n = int((b - a) / step)
        for i in range(1, n + 1):
            res.append(a + (b - a) * i / (n + 1))
    res.append(out[-1])
    return res


class Noise:
    """a small value-noise lattice (deterministic per seed), smooth bilinear"""

    def __init__(self, seed, sx=0.33, sz=0.55):
        self.r = random.Random(seed)
        self.v = {}
        self.sx, self.sz = sx, sz

    def at(self, i, j):
        if (i, j) not in self.v:
            self.v[(i, j)] = self.r.uniform(-1, 1)
        return self.v[(i, j)]

    def __call__(self, x, z):
        u, w = x / self.sx, z / self.sz
        i, j = math.floor(u), math.floor(w)
        fu, fw = u - i, w - j
        fu, fw = fu * fu * (3 - 2 * fu), fw * fw * (3 - 2 * fw)
        a, b = self.at(i, j), self.at(i + 1, j)
        c, d = self.at(i, j + 1), self.at(i + 1, j + 1)
        return (a * (1 - fu) + b * fu) * (1 - fw) + (c * (1 - fu) + d * fu) * fw


def cliff_d(seed, x0=-0.5, x1=0.5, amp=0.07, flat=None, margin=0.1):
    """the relief of one module: the shared edge profile plus noise in its middle; a strip `margin` wide along each
    edge keeps the bare edge profile, so the faces either side of a seam lie in one plane (no seam shading, nothing
    for the cross-piece z-fight check to catch)"""
    nz = Noise(seed)

    def d(x, z):
        a0, a1 = x0 + margin, x1 - margin
        w = math.sin(math.pi * (x - a0) / (a1 - a0)) if a0 < x < a1 else 0.0
        if flat and flat[0] <= x <= flat[1] and flat[2] <= z <= flat[3]:
            return edge_d(z) + 0.02
        a = amp * (0.5 if z < 2.0 else 1.0)
        return max(0.0, edge_d(z) + w * a * (0.6 + nz(x, z)))
    return d


def colour_rock(seed, varnish=0.12):
    r = random.Random(seed)
    streak = {}

    def fn(xm, zm):
        if zm > H + 0.5:
            return 'rockW'
        key = (round(xm, 2), band_i(zm) // 3)
        if key not in streak:
            streak[key] = r.random() < varnish
        c = band(zm)
        return 'rockV' if streak[key] and zm > 3.0 and c in ('rockR', 'rockR2', 'rockP') else c
    return fn


XS = [-0.5, -0.17, 0.17, 0.5]


def rim_rocks(k, rnd, x0, x1, y0, y1, z, n=3, cols=('rockW', 'rockC')):
    """the ragged rim: cap-rock blocks of different heights along the top of a module (all inside its cell), lit on
    their tops, shaded under"""
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n + rnd.uniform(-0.08, 0.08)
        rx = (x1 - x0) / n * rnd.uniform(0.45, 0.6)
        c = cols[i % len(cols)]
        N.rock(k, rnd, (x, (y0 + y1) / 2 + rnd.uniform(-0.1, 0.1), z - 0.06 - 0.005 * i), rx, (y1 - y0) * 0.4, rnd.uniform(0.25, 0.9),
               ('rockW', c, 'rockR2'), n=9, top=5)


def talus(k, rnd, x0, x1, yf, n=2, face=-1, big=0.32):
    """fallen rock at the foot of a face, inside the wall's cell (no walk-through rock in front of it)"""
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n + rnd.uniform(-0.1, 0.1)
        r = rnd.uniform(0.12, big)
        c = rnd.choice(('rockR2', 'rockR', 'stoneD'))
        N.rock(k, rnd, (x, yf - face * r * 0.7, -0.03 - 0.005 * i), r, r * 0.8, r * rnd.uniform(0.9, 1.4), ('rockC' if c != 'stoneD' else 'stoneG', c, 'rockS'),
               n=9, top=5)


def scrub_tuft(k, rnd, x, y, z, s=0.3):
    """a dry desert grass tuft (blades) with a sage lump"""
    for i in range(6):
        a = i / 6 * 2 * math.pi + rnd.uniform(-0.3, 0.3)
        ln = s * rnd.uniform(0.7, 1.2)
        k.poly([(x + math.cos(a + 1.57) * 0.012, y + math.sin(a + 1.57) * 0.012, z), (x - math.cos(a + 1.57) * 0.012, y - math.sin(a + 1.57) * 0.012, z),
                (x + math.cos(a) * ln * 0.5, y + math.sin(a) * ln * 0.5, z + ln)], 'sandL' if i % 2 else 'leaf3', (math.cos(a), math.sin(a), 0.3))
    UE.blob(k, rnd, (x, y, z + s * 0.25), s * 0.35, UE.leafcol('leaf3', 'leaf', 'leaf2'), n=8, squash=(1, 1, 0.6), ink=False)


# ================================================================ cliff wall modules
def cliff(k, name, seed, ao, extra=None):
    """one cliff module: the banded relief face (two columns, the strata rows), one cap-rock block on the rim, a
    fallen rock at its foot on every other variant"""
    k.begin()
    rnd = random.Random(seed)
    zs = zstations(step=3.0)
    N.relief_slab(k, [-0.5, -0.4, 0.0, 0.4, 0.5], zs, cliff_d(seed), 0.5, colour_rock(seed), sides=False)
    x = rnd.uniform(-0.15, 0.15)
    N.rock(k, rnd, (x, rnd.uniform(-0.05, 0.15), H - 0.08), rnd.uniform(0.28, 0.4), 0.26, rnd.uniform(0.25, 0.7), ('rockW', 'rockC', 'rockR2'), n=7, top=3)
    if seed % 2:
        talus(k, rnd, -0.3, 0.3, -0.5, n=1, big=0.2)
    if extra:
        extra(k, rnd)
    k.finish(name, ao=ao)


def _crack(k, rnd):
    """a vertical fissure with a desert-grass ledge and a nest of sticks in it"""
    d = cliff_d(41)
    x = rnd.uniform(-0.15, 0.15)
    zs = [z for z in zstations(3.0, 11.0, 0.5)]
    for z0, z1 in zip(zs, zs[1:]):
        y0, y1 = -0.5 - d(x, z0) - 0.004, -0.5 - d(x, z1) - 0.004
        k.poly([(x - 0.025, y0, z0), (x + 0.03, y0, z0), (x + 0.03, y1, z1), (x - 0.025, y1, z1)], 'rockS', (0, -1, 0))
    for z in (6.2, 9.0):
        scrub_tuft(k, rnd, x + 0.1, -0.5 - d(x, z + 0.2) - 0.08, z + 0.13, 0.28)


def _ledge_plant(k, rnd):
    """a juniper sprig and a hanging cactus pad on the ledge at 6.2 m"""
    d = cliff_d(42)
    y = -0.5 - d(0.0, 6.4)
    k.tube([(0.05, y + 0.12, 6.2), (0.12, y - 0.12, 6.55), (0.28, y - 0.28, 6.75)], 0.03, 'bark', seg=5)
    N.leafy(k, rnd, (0.3, y - 0.3, 6.95), 0.28, ('leaf3', 'leaf', 'leaf2'), lobes=3, n=8)
    scrub_tuft(k, rnd, -0.25, y - 0.06, 6.22, 0.25)


def _glyphs(k, rnd):
    """a petroglyph panel on a smooth patch of varnished rock (1.8 - 2.8 m): a spiral, a bighorn sheep with curled
    horns, a hand print, a rayed sun and a figure, pecked pale into the dark varnish (each mark with its ink line,
    the larger ones with a lit edge)"""
    yf = -0.5 - (edge_d(2.6) + 0.02) - 0.004
    N.slab_poly(k, N.circle(0.0, 2.3, 0.46, n=16, sx=1.0, sz=0.95, bump=0.06, nb=5), yf + 0.004, 'rockV', t=0.004)
    sp = []
    for i in range(22):
        a0, a1 = i * 0.55, (i + 1) * 0.55
        r0, r1 = 0.02 + i * 0.0068, 0.02 + (i + 1) * 0.0068
        cx, cz = -0.2, 2.62
        n0 = (math.cos(a0) * 0.012, math.sin(a0) * 0.012)
        n1 = (math.cos(a1) * 0.012, math.sin(a1) * 0.012)
        p0 = (cx + math.cos(a0) * r0, cz + math.sin(a0) * r0)
        p1 = (cx + math.cos(a1) * r1, cz + math.sin(a1) * r1)
        sp.append([(p0[0] - n0[0], p0[1] - n0[1]), (p1[0] - n1[0], p1[1] - n1[1]), (p1[0] + n1[0], p1[1] + n1[1]), (p0[0] + n0[0], p0[1] + n0[1])])
    horn = [[(0.33 + math.cos(a) * 0.045, 2.46 + math.sin(a) * 0.04), (0.33 + math.cos(a + 0.6) * 0.05, 2.46 + math.sin(a + 0.6) * 0.045),
             (0.33 + math.cos(a + 0.6) * 0.03, 2.46 + math.sin(a + 0.6) * 0.027)] for a in [1.2 + i * 0.6 for i in range(7)]]
    rays = [[(0.2 + math.cos(a - 0.08) * 0.08, 2.62 + math.sin(a - 0.08) * 0.08), (0.2 + math.cos(a + 0.08) * 0.08, 2.62 + math.sin(a + 0.08) * 0.08),
             (0.2 + math.cos(a) * 0.13, 2.62 + math.sin(a) * 0.13)] for a in [i / 10 * 2 * math.pi for i in range(10)]]
    legs = [[(lx - 0.012, 2.21), (lx + 0.012, 2.21), (lx + 0.01, 2.08), (lx - 0.01, 2.08)] for lx in (0.05, 0.09, 0.18, 0.22)]
    fingers = [N.circle(-0.22 + math.cos(math.radians(40 + i * 25)) * 0.08, 2.12 + math.sin(math.radians(40 + i * 25)) * 0.09, 0.017, n=6, sz=1.8) for i in range(5)]
    dots = [N.circle(-0.27 + i * 0.05, 2.42 + 0.02 * math.sin(i), 0.016, n=6) for i in range(9)]
    N.drawing(k, [
        {'polys': sp, 'c': 'rockC', 'out': 0.006},
        {'polys': legs, 'c': 'rockC', 'out': 0.006},
        {'pts': [(0.02, 2.2), (0.24, 2.2), (0.27, 2.28), (0.22, 2.34), (0.04, 2.33), (-0.0, 2.27)], 'c': 'rockC', 'hi': 'rockW'},
        {'pts': [(0.22, 2.3), (0.28, 2.42), (0.33, 2.42), (0.29, 2.3)], 'c': 'rockC'},
        {'polys': horn, 'c': 'rockW', 'out': 0.005},
        {'polys': fingers, 'c': 'rockW', 'out': 0.006},
        {'pts': N.circle(-0.22, 2.12, 0.06, n=10, sz=1.15), 'c': 'rockW', 'sh': 'rockC'},
        {'polys': dots, 'c': 'rockW', 'out': 0.005},
        {'polys': rays, 'c': 'rockC', 'out': 0.005},
        {'pts': N.circle(0.2, 2.62, 0.06, n=12), 'c': 'rockW', 'hi': 'rockC'},
        {'pts': [(-0.07, 2.04), (-0.02, 2.19), (0.03, 2.04), (-0.008, 2.2), (-0.008, 2.29), (-0.032, 2.29), (-0.032, 2.2)], 'c': 'rockC'},
        {'pts': N.circle(-0.02, 2.33, 0.028, n=8), 'c': 'rockC'},
        {'polys': [[(-0.36 + i * 0.075, 1.97 + (0.035 if i % 2 else 0.0)), (-0.36 + (i + 1) * 0.075, 1.97 + (0.0 if i % 2 else 0.035)),
                    (-0.36 + (i + 0.5) * 0.075, 1.95 + 0.0175)] for i in range(9)], 'c': 'rockW', 'out': 0.005},
    ], yf - 0.003, ink='rockS')


def _ladder(k, rnd):
    """an old pole ladder leaning on the cliff up to the 2.9 m ledge, lashed rungs (decor: it stands in the wall cell)"""
    y = -0.5 - edge_d(1.0)
    N.ladder(k, 0.0, y - 0.22, 0.0, 3.05, 0.42, 'woodG', rung='wood', lean=0.18)
    k.rope((-0.21, y - 0.05, 2.95), (0.21, y - 0.05, 2.95), 0.05, 0.012, 'rope', n=6)


def corner(k, ao):
    k.begin()
    rnd = random.Random(77)
    zs = zstations(step=4.0)
    rings = []
    for z in zs:
        o = edge_d(z) * 0.5
        top = 1.0 if z < H - 0.5 else max(0.75, (H - z) / 0.5)
        pts = []
        for i in range(8):
            a = i / 8 * 2 * math.pi + 0.3
            r = (0.6 + o + 0.04 * math.sin(i * 2.1 + band_i(z))) * top
            pts.append((math.cos(a) * r, math.sin(a) * r))
        rings.append((z + (0.006 if z >= H - 0.01 else (0.005 if z > 0 else 0.0)), pts))
    N.loft_rings(k, rings, band)
    N.rock(k, rnd, (0.05, 0.0, H - 0.05), 0.36, 0.32, 0.6, ('rockW', 'rockC', 'rockR2'), n=7, top=3)
    k.finish('Cliff_Corner', ao=ao)


# ================================================================ gate (timber portal in the cliff) and door
def gate(k, ao):
    k.begin()
    rnd = random.Random(5)
    d = cliff_d(5, -2.5, 2.5, amp=0.1)
    col = colour_rock(5, 0.08)
    zs = zstations(step=1.3)
    zs_t = [z for z in zstations(3.75, H, 1.3)]
    xl = [-2.5, -2.4, -1.85]
    xr = [1.85, 2.4, 2.5]
    xt = [-1.85 + i * 0.74 for i in range(6)]
    for xs, zz in ((xl, zs), (xr, zs)):
        N.relief_slab(k, xs, zz, d, 0.0, col)
    N.relief_slab(k, xt, zs_t, d, 0.0, col, sides=False)
    # the back (trail side) as rock too
    k.push(0, 0, 180)
    zs = zstations(step=1.8)
    zs_t = [z for z in zstations(3.75, H, 1.8)]
    db = cliff_d(6, -2.5, 2.5, amp=0.05)
    N.relief_slab(k, xl, zs, db, 0.0, col, top=False, ink=False)
    N.relief_slab(k, xr, zs, db, 0.0, col, top=False, ink=False)
    N.relief_slab(k, xt, zs_t, db, 0.0, col, top=False, sides=False, ink=False)
    k.pop()
    rim_rocks(k, rnd, -2.4, 2.4, -0.4, 0.4, H, n=3)
    # timbers: posts with checks, sill, lintel, corbels, knee braces, iron straps
    for s in (-1, 1):
        x0, x1 = sorted((s * 1.5, s * 1.86))
        k.rb(x0, x1, -0.66, 0.62, 0.0, 3.32, 'wood', ch=0.035)
        for zc in (0.5, 1.55):
            k.bx(x0 + 0.06, x0 + 0.075, -0.664, -0.6, zc, zc + 0.45, 'wood2', ink=False)
        k.rb(x0 - 0.04, x1 + 0.04, -0.7, -0.61, 0.0, 0.18, 'wood2', ch=0.02, ink=False)
        k.rbr(s * 1.32, -0.7, 2.98, 0.6, 0.16, 0.16, 'wood2', rot=(0, s * 45, 0), ch=0.02)
        for zb in (0.45, 2.85):
            k.bx(x0 - 0.01, x1 + 0.01, -0.68, -0.655, zb, zb + 0.09, 'steelD', ink=False)
            for xb in (x0 + 0.08, x1 - 0.08):
                N.bolt(k, xb, zb + 0.045, -0.68, 'steel', s=0.024)
    k.rb(-2.15, 2.15, -0.72, 0.64, 3.3, 3.78, 'wood', ch=0.04)
    for xb in (-1.9, -0.9, 0.0, 0.9, 1.9):
        N.bolt(k, xb, 3.54, -0.72, 'steelD', s=0.03)
    k.rb(-1.5, 1.5, -0.62, 0.62, -0.04, 0.06, 'wood2', ch=0.015)
    # the sign on the rock: DUST CANYON, DIG SITE 46 on a weathered board with a painted sun-and-mesa mark
    N.sign_board(k, -1.55, 1.55, 4.1, 4.95, -0.5 - d(0.0, 4.5) - 0.03, 'woodL', 'wood2', 'DUST CANYON', 'rockS', sub=None, maxw=1.9, deep=True,
                 sub_c='wood2', screws='steelD')
    yb = -0.5 - d(0.0, 4.5) - 0.07
    for xc in (-1.27, 1.27):
        rays = [[(xc + math.cos(a - 0.12) * 0.1, 4.62 + math.sin(a - 0.12) * 0.1), (xc + math.cos(a + 0.12) * 0.1, 4.62 + math.sin(a + 0.12) * 0.1),
                 (xc + math.cos(a) * 0.17, 4.62 + math.sin(a) * 0.17)] for a in [math.pi * (0.1 + 0.8 * i / 6) for i in range(7)]]
        N.drawing(k, [
            {'polys': rays, 'c': 'bloomY', 'out': 0.006},
            {'pts': N.circle(xc, 4.62, 0.085, n=12), 'c': 'paintY', 'hi': 'rockW'},
            {'pts': [(xc - 0.2, 4.36), (xc + 0.2, 4.36), (xc + 0.16, 4.5), (xc + 0.06, 4.52), (xc + 0.04, 4.56), (xc - 0.1, 4.56), (xc - 0.14, 4.5)],
             'c': 'rockR', 'hi': 'rockO', 'sh': 'rockR2'},
            {'pts': [(xc - 0.17, 4.44), (xc + 0.17, 4.44), (xc + 0.165, 4.47), (xc - 0.165, 4.47)], 'c': 'rockC', 'ink': False},
            {'pts': [(xc - 0.18, 4.4), (xc + 0.18, 4.4), (xc + 0.175, 4.415), (xc - 0.175, 4.415)], 'c': 'rockW', 'ink': False},
            {'pts': [(xc + 0.17, 4.36), (xc + 0.19, 4.36), (xc + 0.19, 4.47), (xc + 0.17, 4.47)], 'c': 'leafC'},
            {'pts': [(xc + 0.19, 4.41), (xc + 0.22, 4.41), (xc + 0.22, 4.45), (xc + 0.19, 4.43)], 'c': 'leafC'},
            {'pts': N.circle(xc - 0.13, 4.74, 0.03, n=8, sx=2.0), 'c': 'rockW'},
            {'pts': N.circle(xc + 0.12, 4.78, 0.025, n=8, sx=2.2), 'c': 'rockW'},
        ], yb - 0.003, ink='rockS')
    # lantern bracket (unlit glass: daylight)
    k.tube([(1.95, -0.66, 2.7), (1.95, -0.95, 2.7), (1.95, -0.95, 2.62)], 0.012, 'steelD', seg=5, ink=False)
    N.lamp_fixture(k, 1.95, -0.95, 2.3, 'steelD', 'glass', kind='lantern', s=1.2)
    k.cols = []
    k.col(-2.5, -1.5, -0.6, 0.6, 0.0, H)
    k.col(1.5, 2.5, -0.6, 0.6, 0.0, H)
    k.col(-1.5, 1.5, -0.6, 0.6, 3.3, H)
    k.finish('GateFrame', ao=ao)


def shutter(k, ao):
    """the plank door: vertical boards with gaps, a Z brace, iron straps, a stencil (it rolls up into the portal)"""
    k.begin()
    n = 12
    w = 3.0 / n
    for i in range(n):
        x0 = -1.5 + i * w
        k.rb(x0 + 0.006, x0 + w - 0.006, -0.06, 0.06, 0.0, 3.05 - (0.02 if i % 3 == 1 else 0.0), 'woodL' if i % 2 else 'wood', ch=0.012, ink=False)
    for s in (-1, 1):
        y0 = s * 0.06
        for z in (0.35, 2.7):
            k.rb(-1.45, 1.45, *sorted((y0 - s * EMB, y0 + s * 0.05)), z, z + 0.2, 'wood2', ch=0.015, ink=False)
        L = math.hypot(2.7, 2.15)
        k.rbr(0, y0 + s * 0.024, 1.52, L, 0.04, 0.18, 'wood2', rot=(0, -math.degrees(math.atan2(2.15, 2.7)) * s, 0), ch=0.012, ink=False)
        for z in (0.45, 2.8):
            for (xa, xb) in ((-1.4, -0.03), (0.03, 1.4)):
                k.bx(xa, xb, *sorted((y0 + s * 0.05 - s * 0.004, y0 + s * 0.053)), z, z + 0.04, 'steelD', ink=False)
            for xb in (-1.2, -0.4, 0.4, 1.2):
                N.bolt(k, xb, z + 0.02, y0 + s * 0.053, 'steel', s=0.02, face=s, d=0.01)
    k.text('DANGER', 0.3, 0.0, -0.067, 1.6, 'red', font='display', maxw=1.6, shadow='ink')
    obj = k.finish('GateShutter', ao=False)
    from kit_base import shutter_hull
    shutter_hull(k.pal, obj)
    k.tris[k.prefix + 'GateShutter'] = sum(len(p.vertices) - 2 for p in obj.data.polygons)


def trail_wall(k, name, seed, ao, extra=None):
    """slot-canyon wall (1 m along Blender Y, the corridor to +X)"""
    k.begin()
    rnd = random.Random(seed)
    k.push(0, 0, 90)
    d0 = cliff_d(seed, amp=0.05)
    N.relief_slab(k, [-0.5, -0.4, 0.0, 0.4, 0.5], zstations(step=3.0),
                  lambda x, z: min(d0(x, z), 0.1 if z < 2.4 else 0.3) + (0.012 if abs(abs(x) - 0.4) < 1e-6 else 0.0), 0.5, colour_rock(seed),
                  yf=-0.25, sides=False)
    N.rock(k, rnd, (0.0, 0.1, H - 0.08), 0.35, 0.25, rnd.uniform(0.3, 0.7), ('rockW', 'rockC', 'rockR2'), n=7, top=3)
    if extra:
        extra(k, rnd)
    k.pop()
    k.finish(name, ao=ao)


def _trail_glyph(k, rnd):
    """a small panel in the slot canyon: a horned figure with its arms out, a dot over its head, a row of dots"""
    yf = -0.25 - 0.06
    N.slab_poly(k, N.circle(0.0, 1.9, 0.3, n=12, bump=0.08, nb=4), yf + 0.004, 'rockV', t=0.004)
    arms = [[(s * 0.05, 1.86), (s * 0.19, 1.95), (s * 0.18, 1.92), (s * 0.05, 1.83)] for s in (-1, 1)]
    dots = [N.circle(-0.15 + i * 0.06, 1.68, 0.014, n=6) for i in range(6)]
    horns = [[(s * 0.03, 2.17), (s * 0.1, 2.24), (s * 0.09, 2.26), (s * 0.02, 2.19)] for s in (-1, 1)]
    N.drawing(k, [
        {'polys': arms, 'c': 'rockC', 'out': 0.006},
        {'polys': horns, 'c': 'rockC', 'out': 0.005},
        {'pts': [(-0.12, 1.75), (0.12, 1.75), (0.06, 1.95), (0.0, 2.08), (-0.06, 1.95)], 'c': 'rockC', 'hi': 'rockW', 'sh': 'rockP'},
        {'pts': N.circle(0.0, 2.15, 0.035, n=8), 'c': 'rockW'},
        {'polys': dots, 'c': 'rockW', 'out': 0.005},
    ], yf - 0.003, ink='rockS')


def _trail_rope(k, rnd):
    yf = -0.25 - 0.04
    for x in (-0.42, 0.42):
        k.tube([(x, yf + 0.03, 1.2), (x, yf - 0.1, 1.2)], 0.012, 'steelD', seg=5, ink=False)
        k.cylr(x, yf - 0.11, 1.18, 0.022, 0.04, 'steelD', seg=6, ink=False)
    k.rope((-0.42, yf - 0.1, 1.2), (0.42, yf - 0.1, 1.2), 0.08, 0.016, 'rope', n=6)
    k.tube([(0.2, yf + 0.02, 3.6), (0.24, yf - 0.06, 3.1), (0.2, yf - 0.1, 2.6)], 0.02, 'bark', seg=4, ink=False)
    N.leafy(k, rnd, (0.2, yf - 0.16, 2.45), 0.2, ('leaf3', 'leaf', 'leaf2'), lobes=2, n=7, ink=False)


# ================================================================ wash tiles (dry sand floor, ripples and pebbles)
def wash(k, name, seed):
    """a tile of the dry wash: two wind ripples (a lit windward slope, a shaded lee) and a pebble"""
    k.begin()
    rnd = random.Random(seed)
    for i in range(2):
        y = -0.3 + i * 0.55 + rnd.uniform(-0.05, 0.05)
        pts = [(-0.49 + 0.98 * j / 3, y + 0.05 * math.sin(j * 1.3 + seed + i)) for j in range(4)]
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            _ripple(k, xa, ya, xb, yb, 0.02 + 0.004 * i)
    N.rock(k, rnd, (rnd.uniform(-0.35, 0.35), rnd.uniform(-0.35, 0.35), -0.01), rnd.uniform(0.04, 0.06), rnd.uniform(0.03, 0.05), rnd.uniform(0.03, 0.05),
           rnd.choice(('stoneG', 'stoneD', 'rockR2')), n=4, top=1, ink=False)
    k.finish(name)


def _ripple(k, xa, ya, xb, yb, h):
    """one sand ripple run: a lit windward slope and a shaded lee"""
    k.poly([(xa, ya - 0.06, 0.004), (xb, yb - 0.06, 0.004), (xb, yb, 0.004 + h), (xa, ya, 0.004 + h)], 'sandL', (0, -1, 1))
    k.poly([(xa, ya, 0.004 + h), (xb, yb, 0.004 + h), (xb, yb + 0.035, 0.004), (xa, ya + 0.035, 0.004)], 'sand2', (0, 1, 1))


# ================================================================ mesas, butte, boulders
def outline(W, D, ch=0.3, notch=None, jit=None, step=1.1):
    """counter-clockwise outline of a W x D footprint with chamfered corners; notch = (x0, x1, y0, y1) cut out of the
    front-left; points every `step` m"""
    x0, x1, y0, y1 = -W / 2, W / 2, -D / 2, D / 2
    if notch:
        nx0, nx1, ny0, ny1 = notch
        corners = [(x0 + ch, y0), (nx0, y0), (nx0, ny1), (x1 - ch, ny1), (x1, ny1 + ch), (x1, y1 - ch), (x1 - ch, y1), (x0 + ch, y1), (x0, y1 - ch), (x0, y0 + ch)]
    else:
        corners = [(x0 + ch, y0), (x1 - ch, y0), (x1, y0 + ch), (x1, y1 - ch), (x1 - ch, y1), (x0 + ch, y1), (x0, y1 - ch), (x0, y0 + ch)]
    pts = []
    for (ax, ay), (bx, by) in zip(corners, corners[1:] + corners[:1]):
        L = math.hypot(bx - ax, by - ay)
        n = max(1, int(L / step))
        for i in range(n):
            pts.append((ax + (bx - ax) * i / n, ay + (by - ay) * i / n))
    return pts


def _top_rocks(k, rnd, bx, by, rr):
    """a weathered stack on a plateau: a main block, a split slab against it, a chunk at its foot"""
    N.rock(k, rnd, (bx, by, TOP - 0.02), rr, rr * 0.9, 1.0, ('rockW', 'rockC', 'rockR2'), n=11, top=6)
    N.rock(k, rnd, (bx + rr * 0.45, by - rr * 0.3, TOP - 0.026), rr * 0.55, rr * 0.5, 0.7, ('rockC', 'rockR', 'rockS'), n=9, top=5)
    N.rock(k, rnd, (bx - rr * 0.6, by - rr * 0.6, TOP - 0.035), rr * 0.35, rr * 0.3, 0.35, ('rockC', 'rockP', 'rockS'), n=9, top=5)


BAND_MESA = [0.04, 0.12, 0.02, 0.11, 0.0, 0.17]


def _grow2(pts, z, seed):
    """the outline at height z: each band stands out its own amount (the cap rock furthest), plus a slow bulge
    along the outline (different per band, so the strata wander like eroded rock)"""
    i = band_i(z)
    o = BAND_MESA[min(i, len(BAND_MESA) - 1)]
    nz = Noise(seed * 13 + i, sx=2.5, sz=1.0)
    n = len(pts)
    out = []
    for j in range(n):
        ax, ay = pts[j - 1]
        bx, by = pts[(j + 1) % n]
        tx, ty = bx - ax, by - ay
        L = math.hypot(tx, ty) or 1.0
        nx, ny = ty / L, -tx / L
        oo = o + 0.07 * (0.5 + 0.5 * nz(j * 0.7, 0.3))
        out.append((pts[j][0] + nx * oo, pts[j][1] + ny * oo))
    return out


def _grow(pts, o, seed, zi):
    """push an outline out by o along its normals, with a small per-point wobble per band"""
    r = random.Random(seed * 31 + zi)
    n = len(pts)
    out = []
    for i in range(n):
        ax, ay = pts[i - 1]
        bx, by = pts[(i + 1) % n]
        tx, ty = bx - ax, by - ay
        L = math.hypot(tx, ty) or 1.0
        nx, ny = ty / L, -tx / L
        oo = o + r.uniform(-0.02, 0.03)
        out.append((pts[i][0] + nx * oo, pts[i][1] + ny * oo))
    return out


def mesa(k, name, W, D, seed, ao):
    """a mesa: banded flanks lofted band by band (each band stands out its own amount), a cap-rock lip, a flat
    walkable plateau at 3.6 m, a flight of 13 steps cut into the front flank (rising toward -X), talus, scrub, a cairn"""
    k.begin()
    rnd = random.Random(seed)
    xt = W / 2 - 0.4 - 7.0
    notch = (xt, W / 2, -D / 2, -D / 2 + 1.6)
    base = outline(W - 0.3, D - 0.3, ch=0.55, notch=(xt + 0.15, W / 2, -D / 2, -D / 2 + 1.75), step=0.95)
    zs = [z for z in zstations(0.0, TOP, 0.9)]
    rings = []
    for zi, z in enumerate(zs):
        rings.append((z, _grow2(base, z, seed)))
    streak = random.Random(seed + 5)
    cols_v = {j: streak.random() < 0.18 for j in range(len(base))}
    N.loft_rings(k, rings, lambda zm, j: 'rockV' if j >= 0 and cols_v.get(j) and 1.0 < zm < 3.4 and band(zm) in ('rockR', 'rockR2', 'rockP') else band(zm), by_col=True)
    # cover on the plateau: weathered rock stacks (each with its box), clear of the bridge landings (y 0.7 .. 2.3 on
    # the east and west edges) and of the steps
    stacks = ((-W / 2 + 1.6, -0.6, 0.55), (W / 2 - 2.4, -1.0, 0.45)) if W > 9 else ((1.6, -0.3, 0.5),)
    for (bx, by, rr) in stacks:
        _top_rocks(k, rnd, bx, by, rr)
        k.col(bx - rr, bx + rr, by - rr * 0.9, by + rr * 0.9, TOP, TOP + 1.0)
    # the steps: rock treads and the flight's flank
    n, rise, run = 13, TOP / 13, 7.0 / 13
    ys0, ys1 = -D / 2 + 0.05, -D / 2 + 1.58
    for i in range(n):
        xa = W / 2 - 0.4 - (i + 1) * run
        xb = W / 2 - 0.4 - i * run
        top = (i + 1) * rise
        k.rb(xa - 0.01, xb + (0.02 if i else 0.0), ys0, ys1, top - 0.16, top - (0.006 if i == n - 1 else 0.0), 'rockC' if i % 3 else 'rockP', ch=0.03, ink=False)
        k.wcol(xa, xb + 0.001, ys0 - 0.05, ys1 + 0.02, 0.0, top)
        if i % 4 == 1:
            UE.rock(k, rnd, (xb - 0.1, ys0 + 0.12, top - 0.02), 0.07, 0.06, 0.06, 'rockR2', n=5, top=1, ink=False)
    # the flight's flank: solid rock under the steps (the side polygon across the flight)
    _flank(k, [(W / 2 - 0.42, 0.0), (W / 2 - 0.42, 0.11), (xt + 0.02, TOP - 0.17), (xt + 0.02, 0.0)], ys0 + 0.02, ys1 - 0.04, 'rockR2')
    # plateau: cap-rock top (walkable), scrub, a cairn, loose stones
    for i in range(3):
        scrub_tuft(k, rnd, rnd.uniform(-W / 2 + 0.8, W / 2 - 0.8), rnd.uniform(-D / 2 + 2.2, D / 2 - 0.8), TOP, rnd.uniform(0.2, 0.32))
    cx, cy = -W / 2 + 1.2, D / 2 - 1.2
    for j, rr in enumerate((0.26, 0.2, 0.15, 0.1)):
        UE.rock(k, rnd, (cx + rnd.uniform(-0.03, 0.03), cy, TOP + j * 0.13 - 0.01), rr, rr * 0.85, 0.15, ('stoneG', 'rockC', 'stoneD', 'rockW')[j], n=6, top=2)
    talus(k, rnd, -W / 2 + 0.6, xt - 0.3, -D / 2 + 0.05, n=2, big=0.25)
    for s in (-1, 1):
        for i in range(2):
            y = rnd.uniform(-D / 2 + 1.2, D / 2 - 1.0)
            UE.rock(k, rnd, (s * (W / 2 - 0.2), y, -0.03 - 0.004 * (i + (2 if s > 0 else 0))), 0.2, 0.24, rnd.uniform(0.2, 0.34), 'rockR2', n=6, top=2)
    # collision: the plateau (walkable, solid to the ground), the flight's steps are above
    k.wcol(-W / 2, xt, -D / 2, D / 2, 0.0, TOP)
    k.wcol(xt, W / 2, -D / 2 + 1.6, D / 2, 0.0, TOP)
    k.finish(name, ao=ao)


def _flank(k, pts, y0, y1, c):
    """the solid rock under a flight of steps: the side outline (x, z) with a broken, jagged slope, extruded across
    the flight"""
    (xa, za), (xb, zb), (xc, zc), (xd, zd) = pts
    r = random.Random(int(xa * 100))
    out = [(xa, za), (xb, zb)]
    for i in range(1, 9):
        t = i / 9
        out.append((xb + (xc - xb) * t + r.uniform(-0.05, 0.05), zb + (zc - zb) * t - r.uniform(0.02, 0.12)))
    out += [(xc, zc), (xd, zd)]
    for i in range(1, 5):
        t = i / 5
        out.append((xd + (xa - xd) * t, r.uniform(0.0, 0.0)))
    N.side_poly(k, out, y0, y1, c)


def butte(k, ao):
    """a lone butte 9 m tall: banded flanks tapering to a cap rock, a talus apron"""
    k.begin()
    rnd = random.Random(19)
    zs = [z for z in zstations(0.0, 9.0, 0.8)]
    rings = []
    for z in zs:
        t = z / 9.0
        r = 1.85 - 0.75 * t + edge_d(z) * 0.5 + (0.12 if z > 8.4 else 0.0)
        pts = []
        for i in range(11):
            a = i / 11 * 2 * math.pi
            rr = r * (1 + 0.1 * math.sin(i * 1.7 + 0.5) + 0.04 * math.sin(i * 3.1 + band_i(z)))
            pts.append((math.cos(a) * rr, math.sin(a) * rr * 0.92))
        rings.append((z, pts))
    N.loft_rings(k, rings, band)
    for i in range(5):
        a = i / 5 * 2 * math.pi + 0.4
        N.rock(k, rnd, (math.cos(a) * 1.7, math.sin(a) * 1.55, -0.03 - 0.004 * i), 0.32, 0.26, rnd.uniform(0.25, 0.5), ('rockC', 'rockR2', 'rockS'), n=9, top=5)
    rim_rocks(k, rnd, -0.8, 0.8, -0.6, 0.6, 9.0, n=2)
    k.col(-1.7, 1.7, -1.5, 1.5, 0.0, 9.0)
    k.finish('Butte', ao=ao)


def boulders(k, ao):
    for name, seed, rx, ry, h, cols in (('Boulder_A', 3, 0.48, 0.44, 0.85, ('rockC', 'rockR', 'rockS')), ('Boulder_B', 8, 0.46, 0.4, 0.7, ('rockW', 'rockO', 'rockR2')),
                                        ('Boulder_C', 13, 0.44, 0.46, 1.05, ('rockC', 'rockP', 'rockS'))):
        k.begin()
        rnd = random.Random(seed)
        cluster(k, rnd, 0.0, 0.0, rx, ry, h, cols, chips=1)
        k.col(-0.45, 0.45, -0.45, 0.45, 0.0, h)
        k.finish(name, ao=ao)
    for name, seed, h in (('Rocks_A', 21, 1.6), ('Rocks_B', 22, 1.3)):
        k.begin()
        rnd = random.Random(seed)
        cluster(k, rnd, 0.0, 0.0, 0.95, 0.9, h, ('rockC', 'rockR', 'rockS'), chips=2)
        N.rock(k, rnd, (0.55, 0.5, -0.052), 0.4, 0.35, h * 0.5, ('rockW', 'rockR2', 'rockS'), n=9, top=5)
        k.rbr(-0.55, 0.45, 0.5, 0.18, 0.7, 1.0, 'rockC', rot=(14, 0, 25), ch=0.05)
        scrub_tuft(k, rnd, -0.7, -0.6, 0.0, 0.3)
        k.col(-0.95, 0.95, -0.9, 0.9, 0.0, h)
        k.finish(name, ao=ao)


# ================================================================ the natural arch (zone 1 landmark)
def arch(k, ao):
    """Landmark_Arch [14, 4]: two banded legs and a 10 m span, the wash runs under it (8 m clear between the legs)"""
    k.begin()
    rnd = random.Random(101)
    for s in (-1, 1):
        zs = [z for z in zstations(0.0, 10.2, 0.8)]
        rings = []
        for z in zs:
            t = z / 10.2
            cx = s * (5.3 - 0.6 * t)
            rx = 1.55 - 0.35 * t + edge_d(z) * 0.4
            ry = 1.7 - 0.45 * t + edge_d(z) * 0.4
            pts = []
            for i in range(10):
                a = i / 10 * 2 * math.pi
                w = 1 + 0.08 * math.sin(i * 2.3 + band_i(z) * 0.7 + s)
                pts.append((cx + math.cos(a) * rx * w, math.sin(a) * ry * w))
            rings.append((z, pts))
        N.loft_rings(k, rings, band)
        for i in range(3):
            a = rnd.uniform(0, 2 * math.pi)
            N.rock(k, rnd, (s * 5.3 + math.cos(a) * 1.65, math.sin(a) * 1.75, -0.03 - 0.004 * i - (0.02 if s > 0 else 0.0)), 0.45, 0.28, rnd.uniform(0.22, 0.32),
                   ('rockC', 'rockR2', 'rockS'), n=9, top=5)
        k.col(s * 5.3 - 1.5, s * 5.3 + 1.5, -1.7, 1.7, 0.0, 10.0)
    path = []
    for i in range(15):
        t = i / 14
        x = -4.9 + 9.8 * t
        z = 8.0 + 2.5 * math.sin(math.pi * t)
        path.append((x, rnd.uniform(-0.06, 0.06), z))
    N.sweep_rings(k, path, lambda t: 1.25 + 0.9 * (abs(t - 0.5) * 2) ** 2, band, n=10, rnd=rnd, jit=0.07, sy=1.25)
    for i in range(5):
        t = (i + 0.5) / 5
        x = -4.6 + 9.2 * t
        N.rock(k, rnd, (x, rnd.uniform(-0.3, 0.3), 9.2 + 2.5 * math.sin(math.pi * t) - 0.005 * i), 0.8, 0.75, 0.45, ('rockW', 'rockC' if i % 2 else 'rockW', 'rockR2'),
               n=10, top=5)
    k.tube([(4.4, 0.2, 10.4), (4.9, -0.3, 11.2), (5.6, -0.6, 11.6)], 0.09, 'bark', seg=6)
    N.leafy(k, rnd, (5.7, -0.7, 11.9), 0.75, ('leaf3', 'leaf', 'leaf2'), lobes=4, n=9)
    N.leafy(k, rnd, (5.0, -0.2, 11.7), 0.5, ('leaf3', 'leaf', 'leaf2'), lobes=3, n=8)
    for s in (-1, 1):
        scrub_tuft(k, rnd, s * 3.5, -1.5, 0.0, 0.35)
    k.finish('Landmark_Arch', ao=ao)


# ================================================================ rope bridge (layer 3.6: its deck at the plateau tops)
def bridge(k, ao):
    """Bridge [8, 2]: plank deck on two cables sagging 14 cm, rope hand lines and netting, timber anchor posts set on
    the plateaus past each end (x = +/- 4.4), walkable planks; open underneath (people walk under it)"""
    k.begin()
    rnd = random.Random(61)
    S = 0.14

    def zt(x):
        return -S * (1 - (x / 4.0) ** 2) if abs(x) < 4.0 else 0.0
    n = 18
    for i in range(n):
        x0 = -4.0 + i * 8.0 / n
        x1 = x0 + 8.0 / n - 0.025
        xm = (x0 + x1) / 2
        z = zt(xm)
        k.rb(x0, x1, -0.72 + rnd.uniform(0, 0.04), 0.72 - rnd.uniform(0, 0.04), z - 0.06, z - 0.004 * (i % 3), 'woodG' if i % 3 else 'wood', ch=0.012,
             ink=(i % 4 == 0))
    for sy in (-1, 1):
        pts = [(x, sy * 0.66, zt(x) - 0.075) for x in [-4.6 + 9.2 * i / 8 for i in range(9)]]
        k.tube(pts, 0.022, 'rope', seg=4, ink=False)
        hand = [(x, sy * 0.8, 1.0 + zt(x) * 0.6) for x in [-4.4 + 8.8 * i / 8 for i in range(9)]]
        k.tube(hand, 0.026, 'rope', seg=5, ink=False)
        for i in range(1, 12):
            x = -4.0 + 8.0 * i / 12
            k.tube([(x, sy * 0.79, 1.0 + zt(x) * 0.6), (x + 0.02, sy * 0.68, zt(x) - 0.05)], 0.009, 'ropeD', seg=4, ink=False)
        for sx in (-1, 1):
            x = sx * 4.4
            k.rb(x - 0.11, x + 0.11, sy * 0.8 - 0.11, sy * 0.8 + 0.11, -0.05, 1.35, 'wood2', ch=0.03)
            k.lathe([(0.12, 1.32), (0.14, 1.36), (0.0, 1.42)], 'wood', seg=6, x=x, y=sy * 0.8)
            k.lathe([(0.125, 0.95), (0.132, 1.0), (0.125, 1.08)], 'rope', seg=6, x=x, y=sy * 0.8, ink=False, caps=False)
            k.tube([(x, sy * 0.8, 0.2), (x + sx * 0.55, sy * 1.0, -0.02)], 0.018, 'rope', seg=5, ink=False)
            k.rb(*sorted((x + sx * 0.5, x + sx * 0.62)), sy * 1.0 - 0.05, sy * 1.0 + 0.05, -0.05, 0.12, 'wood', ch=0.015)
            k.col(x - 0.12, x + 0.12, sy * 0.8 - 0.12, sy * 0.8 + 0.12, 0.0, 1.35)
    for i in range(16):
        x0 = -4.0 + i * 0.5
        k.wcol(x0, x0 + 0.5, -0.72, 0.72, zt(x0 + 0.25) - 0.3, zt(x0 + 0.25))
    for sy in (-1, 1):
        k.col(-4.0, 4.0, sy * 0.8 - 0.04, sy * 0.8 + 0.04, -0.1, 1.05)
    k.finish('Bridge', ao=ao)


# ================================================================ backdrops
def backdrop_buttes(k):
    """a 240 m slice of distant mesas and buttes on a sand ridge (painted far colours, banded, fogged); the ridge has
    no underside (copies of the slice cross each other round the ring)"""
    k.begin()
    rnd = random.Random(7)
    st = []
    for i in range(13):
        x = -122 + 244 * i / 12
        prof = [(6.0, -0.5), (6.0, 1.2 + rnd.uniform(0, 0.6)), (3.0, 2.2 + rnd.uniform(0, 0.8)), (0.0, 3.0 + rnd.uniform(0, 1.2)),
                (-3.0, 2.4 + rnd.uniform(0, 0.8)), (-6.0, 1.5 + rnd.uniform(0, 0.5)), (-6.0, -0.5 - 0.37 * (i % 3))]
        st.append((x, prof))
    N.loft_x(k, st, lambda i, j: 'far3' if j in (2, 3) else 'far1', ink=False, caps=False, skip=(6,))
    x = -120.0
    while x < 120:
        if rnd.random() < 0.65:
            w, h = rnd.uniform(16, 26), rnd.uniform(7, 11)
        else:
            w, h = rnd.uniform(7, 11), rnd.uniform(20, 38)
        y = rnd.uniform(-3, 4)
        n = 7
        rings = []
        for j, z in enumerate((-0.3 - 0.11 * (int(x) % 5), h * 0.25, h * 0.55, h * 0.82, h * 0.93, h + 0.013 * (int(x) % 7))):
            kk = 1.0 - 0.16 * min(j, 4) / 4 if j < 5 else 0.78
            pts = []
            for i in range(n):
                a = i / n * 2 * math.pi
                pts.append((x + w / 2 + math.cos(a) * w / 2 * kk * (1 + 0.07 * math.sin(i * 2 + j)), y + math.sin(a) * w / 3 * kk))
            rings.append((z, pts))
        cols = ['far2', 'far1', 'far4', 'far1', 'far3', 'far3']
        N.loft_rings(k, rings, lambda zm, h=h: cols[min(5, max(0, int(zm / h * 5.0)))] if zm < h else 'far3', ink=False)
        x += w * rnd.uniform(0.55, 0.85)
    return k


def backdrop_range(k):
    """a 260 m slice of far ranges: long jagged ridges in the hazy far colours"""
    k.begin()
    rnd = random.Random(9)
    pts = [(-130.0, 0.0)]
    x = -130.0
    while x < 130:
        x += rnd.uniform(6, 14)
        pts.append((min(130.0, x), rnd.uniform(14, 34)))
    pts.append((130.0, 0.0))
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        k.poly([(xa, 0.0, 0.0), (xb, 0.0, 0.0), (xb, 0.0, zb), (xa, 0.0, za)], 'far4', (0, -1, 0))
        k.poly([(xa, -0.2, za * 0.62), (xb, -0.2, zb * 0.62), (xb, -0.2, zb * 0.62 - 3.0), (xa, -0.2, za * 0.62 - 3.0)], 'far2', (0, -1, 0))
    return k


# ================================================================ build
def cluster(k, rnd, cx, cy, rx, ry, h, cols, chips=2, z=0.0):
    """a boulder cluster: a main block, a leaning split slab against it, a broken chunk at its foot and loose chips,
    every block lit on its top facets and dark underneath, each sunk a different few cm"""
    top, side, dark = cols
    N.rock(k, rnd, (cx - rx * 0.12, cy + ry * 0.05, z - 0.04), rx * 0.78, ry * 0.85, h, (top, side, dark), n=11, top=6)
    N.rock(k, rnd, (cx + rx * 0.38, cy - ry * 0.2, z - 0.047), rx * 0.72, ry * 0.45, h * 0.42, (top, 'rockO' if side != 'rockO' else 'rockR', dark), n=9, top=5)
    N.rock(k, rnd, (cx - rx * 0.5, cy - ry * 0.55, z - 0.033), rx * 0.45, ry * 0.25, h * 0.26, (top, side, dark), n=9, top=5)
    for i in range(chips):
        a = rnd.uniform(0, 2 * math.pi)
        N.rock(k, rnd, (cx + math.cos(a) * rx * 0.95, cy + math.sin(a) * ry * 0.95, z - 0.02 - 0.004 * i), 0.07, 0.06, rnd.uniform(0.06, 0.1),
               (top, side, dark), n=5, top=2, ink=False)


def build(k, ao):
    import mes_world as MW
    MW.edge(k, ao)          # the canyon floor's natural edge (replaces the 14 m cliff ring)
    gate(k, ao)
    shutter(k, ao)
    trail_wall(k, 'TrailWall', 31, ao)
    trail_wall(k, 'TrailWall_B', 32, ao, _trail_glyph)
    trail_wall(k, 'TrailWall_C', 33, ao, _trail_rope)
    wash(k, 'Wash_A', 1)
    wash(k, 'Wash_B', 2)
    mesa(k, 'Mesa_A', 10.0, 8.0, 51, ao)
    mesa(k, 'Mesa_B', 8.0, 6.0, 52, ao)
    butte(k, ao)
    boulders(k, ao)
    MW.arch(k, ao)
    bridge(k, ao)
    MW.far_pieces(k)
    backdrop_range(k).finish('Backdrop_Range')
