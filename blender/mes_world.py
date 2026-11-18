"""kit-mesa open world: the canyon floor's natural edge (sandstone banks, ledges and bluffs that the ring of wall cells
wears instead of a wall), its outer corners, the weathered natural arch (zone 1 landmark) and the mid / far desert
silhouettes that IB.Horizon sets round the level (src/data/themes/mesa.js).

Edge modules: Rim_<a><b> is one 1 m cell of bank, a / b the bank level at its two edges (0 low ledge, 1 bank,
2 bluff, 3 the cliff by a gate portal), |a - b| <= 1, so neighbouring modules share their edge profile exactly and the
bank runs on without a seam. The face fills its cell up to 1.3 m (the ring cells collide to 1.2 m, theme.wall.height);
behind it the bank climbs away over 12 - 16 m and falls under the code-built terrain. Rim_Corner<L> sweeps level L a
quarter turn round a ring corner."""
import math
import random

import nm_kit as N
from mes_rock import scrub_tuft

# bank level -> (face, ledge, top, depth): see nm_kit.edge_profile
LEVELS = [(1.35, 1.9, 3.1, 12.0), (2.2, 2.9, 5.6, 14.0), (3.4, 4.5, 9.0, 15.0), (6.5, 8.5, 14.6, 13.0)]
BANDS = [(0.75, 'rockR'), (0.32, 'rockO'), (1.05, 'rockR2'), (0.22, 'rockC'), (0.85, 'rockP'), (0.4, 'rockR'), (0.28, 'rockL'),
         (1.2, 'rockO'), (0.3, 'rockW'), (0.9, 'rockR2'), (0.5, 'rockP'), (0.35, 'rockC')]


def prof(L):
    f, l, t, d = LEVELS[L]
    return N.edge_profile(f, l, t, depth=d, lip=0.28 + 0.08 * L, back=-0.67)


def rock_col(seed):
    """strata on the faces (wandering, uneven bands, a lens now and then, varnish streaks), sand and rubble on the
    slopes above them"""
    st = N.Strata(seed, BANDS, warp=0.45, dip=(0.03, -0.02), varnish='rockV', lens='rockD')
    rr = random.Random(seed * 7 + 1)
    ph = rr.uniform(0, 6.28)

    # colour from depth and height only (never from x): every module paints the same bands at its edges, so the strata
    # and the sand run on from cell to cell instead of striping the bank
    def fn(x, y, z, nz):
        if nz > 0.8 or (nz > 0.62 and z > 2.5):
            v = math.sin(y * 0.37 + ph) + 0.6 * math.sin(y * 1.3 + z * 0.7)
            return 'sand2' if v > 0.4 else ('sandD' if v < -0.9 else 'sand')
        if nz < -0.35:
            return 'rockS'
        return st(0.0, y, z, nz)
    return fn


def rim(k, a, b, ao):
    """Rim_<a><b>: one cell of the canyon's edge bank"""
    k.begin()
    seed = 300 + a * 10 + b
    rnd = random.Random(seed)
    N.edge_bank(k, -0.5, 0.5, prof(a), prof(b), rock_col(7), rnd, n=2, jit=(0.0, 0.0), ink=False)
    la, lb = LEVELS[a], LEVELS[b]
    f = (la[0] + lb[0]) / 2
    led = (la[1] + lb[1]) / 2
    # one block on the bank now and then: a cap rock on the lip or a fallen chunk on the ledge (cheap: the ring is long)
    if rnd.random() < 0.3:
        if rnd.random() < 0.5:
            N.rock(k, rnd, (rnd.uniform(-0.2, 0.2), rnd.uniform(0.3, 0.8), f + 0.04), rnd.uniform(0.3, 0.42), 0.38, rnd.uniform(0.25, 0.5), ('rockC', 'rockR2', 'rockS'), n=7, top=3)
        else:
            N.rock(k, rnd, (rnd.uniform(-0.2, 0.2), rnd.uniform(2.5, 4.5), led + 0.2), rnd.uniform(0.4, 0.6), 0.45, rnd.uniform(0.35, 0.8), ('rockW', 'rockO', 'rockR2'), n=7, top=3)
    # the rock face stops shots as high as it stands in its cell (theme wall.cols; the ring cell itself collides to 1.2 m)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, min(la[0], lb[0]))
    k.finish('Rim_%d%d' % (a, b), ao=ao)


def rim_corner(k, L, ao):
    k.begin()
    rnd = random.Random(400 + L)
    N.edge_corner(k, prof(L), rock_col(7), rnd, n=3, ink=False)
    N.rock(k, rnd, (-1.2, 1.2, LEVELS[L][1] + 0.1), 0.6, 0.55, 0.7, ('rockW', 'rockO', 'rockR2'), n=8, top=4)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, LEVELS[L][0])
    k.finish('Rim_Corner%d' % L, ao=ao)


def edge(k, ao):
    for a in range(4):
        for b in range(4):
            if abs(a - b) <= 1:
                rim(k, a, b, ao)
    for L in range(4):
        rim_corner(k, L, ao)


# ================================================================ the natural arch (zone 1 landmark)
def arch(k, ao):
    """Landmark_Arch [14, 4]: a weathered sandstone fin with a window eroded through it (8 m clear over the wash):
    thick buttressed legs that flare into talus, a span that thins and sags toward its middle, strata that wander and
    dip through the whole fin, a cap-rock rim, fallen slabs at its feet, varnish under the span"""
    k.begin()
    rnd = random.Random(117)
    st = N.Strata(23, [(1.3, 'rockR'), (0.5, 'rockO'), (1.6, 'rockR2'), (0.35, 'rockC'), (1.2, 'rockP')], warp=0.3, dip=(0.03, 0.0))

    def col(x, y, z, nz):
        if nz > 0.82 and z > 9.5:
            return 'rockW'
        if nz < -0.5:
            return 'rockS' if z < 7.8 else 'rockR2'
        return st(x, y, z, nz)
    HALF = 4.1      # half the opening's width at the wash
    stations = []
    xs = [-7.2, -6.8, -6.3, -5.7, -5.1, -4.6, -4.2, -3.9, -3.4, -2.6, -1.6, -0.5, 0.6, 1.7, 2.7, 3.5, 4.0, 4.3, 4.7, 5.2, 5.8, 6.4, 6.9, 7.3]
    for i, x in enumerate(xs):
        u = abs(x)
        # top of the fin: highest over the legs, a saddle over the span; the ends round down into the ground
        top = 11.6 - 0.5 * math.cos(x * 0.9) - 0.25 * (u / 7.3) ** 2 * 4
        if u > 6.0:
            top -= (u - 6.0) ** 1.5 * 5.5
        # underside: the ground under the legs, the window's curve over the wash
        if u < HALF:
            bot = 8.15 * math.sqrt(max(0.0, 1 - (u / HALF) ** 2.4)) + 0.02
            bot = max(bot, 0.0)
        else:
            bot = -0.3
        # thickness (y): a fin about 3 m thick, legs flaring at the foot, the span thinner in the middle
        th = 1.55 if u >= HALF else 1.05 + 0.4 * (u / HALF) ** 2
        jit = 0.0 if i in (0, len(xs) - 1) else 1.0
        pts = []
        lo = bot if u < HALF else -0.3
        ring = 14
        for j in range(ring):
            a = j / ring * 2 * math.pi
            # a rounded section from the underside (bottom) to the top; the foot flares where it meets the ground
            s, c = math.sin(a), math.cos(a)
            zc = (lo + top) / 2
            hz = (top - lo) / 2
            z = zc - c * hz
            flare = 1.0 + (0.3 * max(0.0, 1.0 - (z - lo) / 2.2) if u >= HALF else 0.0)
            w = th * flare * (0.92 + 0.12 * math.sin(z * 1.3 + x * 0.7)) * (1 + jit * rnd.uniform(-0.07, 0.07))
            y = s * w * (1.0 if abs(c) < 0.85 else 0.75)
            pts.append((y, z + jit * rnd.uniform(-0.06, 0.06)))
        stations.append((x, pts))
    N.loft_x(k, stations, lambda i, j: col((xs[i] + xs[min(i + 1, len(xs) - 1)]) / 2, stations[i][1][j][0],
                                          (stations[i][1][j][1] + stations[i][1][(j + 1) % 14][1]) / 2,
                                          1.0 if 5 <= j <= 9 else (-1.0 if j in (0, 1, 13) and abs(xs[i]) < HALF else 0.0)))
    # cap-rock blocks along the top, a split slab leaning on each leg, fallen blocks and talus at the feet
    for i in range(6):
        x = -5.5 + 11.0 * (i + 0.5) / 6 + rnd.uniform(-0.3, 0.3)
        u = abs(x)
        top = 11.6 - 0.5 * math.cos(x * 0.9) - 0.25 * (u / 7.3) ** 2 * 4
        N.rock(k, rnd, (x, rnd.uniform(-0.3, 0.3), top - 0.25), rnd.uniform(0.6, 0.95), 0.75, rnd.uniform(0.4, 0.8), ('rockW', 'rockC', 'rockR2'), n=9, top=5)
    for s in (-1, 1):
        N.rock(k, rnd, (s * 6.4, -1.9, -0.065 - (0.011 if s > 0 else 0.0)), 1.1, 0.7, 2.4, ('rockC', 'rockR', 'rockS'), n=10, top=5)
        N.rock(k, rnd, (s * 5.2, 2.1, -0.09 - (0.013 if s > 0 else 0.0)), 0.9, 0.6, 1.5, ('rockW', 'rockO', 'rockS'), n=10, top=5)
        for t in range(3):
            N.rock(k, rnd, (s * (6.0 + rnd.uniform(-0.8, 1.0)), rnd.uniform(-2.4, 2.4), -0.02 - 0.0045 * t - (0.0025 if s > 0 else 0.0)), rnd.uniform(0.25, 0.45), 0.3, rnd.uniform(0.25, 0.45),
                   ('rockC', 'rockR2', 'rockS'), n=8, top=4)
        scrub_tuft(k, rnd, s * 4.6, -1.9, 0.0, 0.4)
        k.col(s * 4.2 if s > 0 else -7.0, 7.0 if s > 0 else -4.2, -1.75, 1.75, 0.0, 10.0)
    # a juniper clinging to the rim
    k.tube([(4.6, 0.3, 10.9), (5.0, -0.2, 11.6), (5.6, -0.5, 12.0)], 0.09, 'bark', seg=6)
    N.leafy(k, rnd, (5.75, -0.6, 12.25), 0.7, ('leaf3', 'leaf', 'leaf2'), lobes=4, n=9)
    k.finish('Landmark_Arch', ao=ao)


# ================================================================ mid and far silhouettes (IB.Horizon bands)
def _far_mass(k, rnd, cx, cy, w, d, h, cols, cap=True, taper=0.18, n=9):
    rings = []
    zs = [-1.5, h * 0.3, h * 0.62, h * 0.86, h]
    for j, z in enumerate(zs):
        kk = 1.0 - taper * min(j, 3) / 3 - (0.06 if j == 4 else 0.0)
        pts = []
        for i in range(n):
            a = i / n * 2 * math.pi
            r = 1 + 0.12 * math.sin(i * 2.3 + j) + rnd.uniform(-0.05, 0.05)
            pts.append((cx + math.cos(a) * w / 2 * kk * r, cy + math.sin(a) * d / 2 * kk * r))
        rings.append((z, pts))
    N.loft_rings(k, rings, lambda zm: cols[min(len(cols) - 1, max(0, int(zm / h * len(cols))))] if zm < h else cols[-1], ink=False)


def far_pieces(k):
    """Far_Mesa_A / B (a flat-topped mesa 60 x 22 m, a broken one with a butte beside it), Far_Butte (a tower butte
    and its spire), Far_Ridge (a 120 m slice of eroded escarpment): low-poly, no outline, rock colours that the haze
    turns blue-grey with distance"""
    for name, seed in (('Far_Mesa_A', 1), ('Far_Mesa_B', 2)):
        k.begin()
        rnd = random.Random(seed)
        _far_mass(k, rnd, 0, 0, 60, 22, 18 + seed * 3, ['far2', 'far1', 'far4', 'far1', 'far3'], n=12)
        _far_mass(k, rnd, -34 + seed * 6, 6, 18, 14, 9, ['far2', 'far1', 'far3'], n=9)       # talus skirt / lower step
        if seed == 2:
            _far_mass(k, rnd, 40, -4, 10, 9, 26, ['far2', 'far1', 'far4', 'far3'], n=9)
        k.finish(name)
    k.begin()
    rnd = random.Random(5)
    _far_mass(k, rnd, 0, 0, 16, 13, 34, ['far2', 'far4', 'far1', 'far4', 'far3'], n=10, taper=0.12)
    _far_mass(k, rnd, 15, 3, 6, 5, 24, ['far2', 'far1', 'far3'], n=8, taper=0.3)
    _far_mass(k, rnd, -14, -2, 22, 16, 7, ['far2', 'far1'], n=9, taper=0.3)
    k.finish('Far_Butte')
    k.begin()
    rnd = random.Random(9)
    st = []
    x = -60.0
    while x <= 60.0:
        top = 16 + 7 * math.sin(x * 0.05 + 1.0) + rnd.uniform(-2, 2)
        st.append((x, [(8.0, -1.5), (6.0, top * 0.45), (4.0, top * 0.55), (2.0, top), (-6.0, top + rnd.uniform(-1, 1)), (-12.0, top * 0.8),
                       (-14.0, -1.5)]))
        x += rnd.uniform(6, 11)
    N.loft_x(k, st, lambda i, j: 'far3' if j in (3, 4) else ('far1' if j == 2 else 'far2'), ink=False, caps=True, skip=(6,))
    k.finish('Far_Ridge')
