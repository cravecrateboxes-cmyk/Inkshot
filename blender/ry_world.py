"""kit-railyard open world (built with nm_kit.NKit): the yard's natural edge and the land beyond it.

Rim_<a><b> / Rim_Corner<L>: the cutting the yard lies in -- one 1 m cell of bank (nm_kit.edge_bank), a near face of
buff and grey limestone strata 1.35 - 6.5 m high (levels 0 - 3, 3 by the subway portals), a grassy slope climbing
3 - 11 m outward behind it; a third of the modules carry a bush, a fallen block or a lineside post. The ring cells
collide to 1.2 m (theme wall.height) and each face to its own height (wall.cols).
Near band (IB.Horizon bands[0]): Bush_A / _B / _C (lobed shrubs: buddleia and bramble), Birch_A / _B (self-seeded
birches), Pole_A (a lineside telegraph pole with its crossarms and insulators), Rocks_N.
Mid / far: Backdrop_TownA / _B (the hill town: terraces stepping up the slope, a chapel and its spire, a mill
chimney; warehouses, a gasholder), Backdrop_Trees (a wood's edge), Far_Pylon (a power pylon), Backdrop_Ridge (a long
wooded ridge). Far_Track: 30 m of the main line running off to the horizon from the yard's track gap (ballast,
sleepers, rails, a catenary mast and its wires)."""
import math
import random

import nm_kit as N

# bank level -> (face, ledge, top, depth): see nm_kit.edge_profile
LEVELS = [(1.35, 1.9, 3.4, 12.0), (2.2, 2.9, 5.4, 14.0), (3.4, 4.4, 8.0, 15.0), (6.5, 7.6, 11.0, 13.0)]
BANDS = [(0.55, 'rockG'), (0.22, 'rockB'), (0.8, 'rockG2'), (0.18, 'rockD'), (0.6, 'rockG'), (0.35, 'rockB'), (0.45, 'rockG2'), (0.25, 'rockG')]


def prof(L):
    f, l, t, d = LEVELS[L]
    return N.edge_profile(f, l, t, depth=d, lip=0.22 + 0.06 * L, back=-0.67)


def bank_col(seed):
    st = N.Strata(seed, BANDS, warp=0.35, dip=(0.02, -0.015), varnish='rockS', lens='rockD')
    rr = random.Random(seed * 5 + 3)
    ph = rr.uniform(0, 6.28)

    def fn(x, y, z, nz):
        if nz > 0.75 or (nz > 0.55 and z > 2.0):
            v = math.sin(y * 0.41 + ph) + 0.7 * math.sin(y * 1.1 + z * 0.6)
            if z < 0.0:
                return 'soil'
            return 'grass2' if v > 0.5 else ('grassD' if v < -0.9 else 'grass')
        if nz < -0.35:
            return 'rockS'
        return st(0.0, y, z, nz)
    return fn


def rim(k, a, b, ao):
    k.begin()
    rnd = random.Random(500 + a * 10 + b)
    N.edge_bank(k, -0.5, 0.5, prof(a), prof(b), bank_col(11), rnd, n=2, jit=(0.0, 0.0), ink=False)
    la, lb = LEVELS[a], LEVELS[b]
    f = (la[0] + lb[0]) / 2
    led = (la[1] + lb[1]) / 2
    r = rnd.random()
    if r < 0.1:
        N.leafy(k, rnd, (rnd.uniform(-0.25, 0.25), rnd.uniform(1.2, 2.2), led + 0.15), rnd.uniform(0.35, 0.5), ('leafL', 'leaf', 'leafD'), lobes=2, n=7, ink=False)
    elif r < 0.24:
        N.rock(k, rnd, (rnd.uniform(-0.2, 0.2), rnd.uniform(0.25, 0.7), f + 0.03), rnd.uniform(0.25, 0.35), 0.3, rnd.uniform(0.2, 0.4), ('rockB', 'rockG', 'rockS'), n=7, top=3, ink=False)
    elif r < 0.27:
        # a lineside post on the ledge: a whistle board / mile post
        x, y = rnd.uniform(-0.2, 0.2), rnd.uniform(1.0, 1.6)
        k.rb(x - 0.05, x + 0.05, y - 0.05, y + 0.05, led - 0.1, led + 1.2, 'timberD', ch=0.01, ink=False)
        k.rb(x - 0.2, x + 0.2, y - 0.07, y - 0.05, led + 0.75, led + 1.15, 'paper', ch=0.004, ink=False)
        k.text('W', 0.26, x, y - 0.075, led + 0.82, 'ink', font='display')
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, min(la[0], lb[0]))
    k.finish('Rim_%d%d' % (a, b), ao=ao)


def rim_corner(k, L, ao):
    k.begin()
    rnd = random.Random(600 + L)
    N.edge_corner(k, prof(L), bank_col(11), rnd, n=3, ink=False)
    N.leafy(k, rnd, (-1.4, 1.4, LEVELS[L][1] + 0.2), 0.6, ('leafL', 'leaf', 'leafD'), lobes=3, n=8, ink=False)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, LEVELS[L][0])
    k.finish('Rim_Corner%d' % L, ao=ao)


# ---------------------------------------------------------------- near band
def bush(k, name, seed, kind):
    k.begin()
    rnd = random.Random(seed)
    if kind == 'buddleia':
        # arching stems, lobed leaf masses, purple flower spikes at the tips
        for i in range(4):
            a = i / 4 * 2 * math.pi + rnd.uniform(-0.3, 0.3)
            tip = (math.cos(a) * 0.9, math.sin(a) * 0.9, 1.5 + rnd.uniform(-0.2, 0.4))
            k.tube([(0.0, 0.0, 0.0), (math.cos(a) * 0.35, math.sin(a) * 0.35, 0.9), tip], 0.035, 'bark', seg=5, ink=False, r1=0.015)
            N.leafy(k, rnd, (tip[0] * 0.8, tip[1] * 0.8, tip[2] - 0.35), rnd.uniform(0.38, 0.48), ('leafL', 'leaf', 'leafD'), lobes=3, n=8)
            k.cylr(tip[0], tip[1], tip[2] - 0.1, 0.06, 0.32, 'contM', seg=6, r2=0.02, ink=False)
        N.leafy(k, rnd, (0.0, 0.0, 1.0), 0.6, ('leafL', 'leaf', 'leafD'), lobes=4, n=9)
        k.col(-0.55, 0.55, -0.55, 0.55, 0.0, 1.4)
    elif kind == 'bramble':
        for i in range(4):
            a = rnd.uniform(0, 2 * math.pi)
            N.leafy(k, rnd, (math.cos(a) * 0.5, math.sin(a) * 0.5, 0.35), rnd.uniform(0.35, 0.5), ('leaf', 'leafD', 'grassD'), lobes=3, n=8, flat=0.6)
        N.leafy(k, rnd, (0.0, 0.0, 0.55), 0.55, ('leaf', 'leafD', 'grassD'), lobes=4, n=9, flat=0.6)
        for i in range(6):
            a = rnd.uniform(0, 2 * math.pi)
            k.tube([(0.0, 0.0, 0.3), (math.cos(a) * 0.7, math.sin(a) * 0.7, 0.85), (math.cos(a) * 1.05, math.sin(a) * 1.05, 0.25)], 0.012, 'wagRD', seg=4, ink=False)
        k.col(-0.6, 0.6, -0.6, 0.6, 0.0, 0.9)
    else:
        # an autumn hawthorn: a short crooked trunk, a dense lobed crown with a golden side
        N.branchy_tree(k, rnd, 0.0, 0.0, 2.6, 1.0, ('leafA', 'leaf', 'leafD'), 'bark', limbs=3, tr=0.09)
    k.finish(name)


def birch(k, name, seed, h):
    k.begin()
    rnd = random.Random(seed)
    N.branchy_tree(k, rnd, 0.0, 0.0, h, h * 0.32, ('leafL', 'leafA' if seed % 2 else 'leaf', 'leafD'), 'paper', limbs=3, tr=0.1, bark2='rockD')
    # dark lenticel bands on the white trunk
    for i in range(4):
        z = 0.5 + i * h * 0.12
        k.cylr(0.0, 0.0, z, 0.105 - i * 0.008, 0.04, 'black', seg=7, ink=False)
    k.col(-0.22, 0.22, -0.22, 0.22, 0.0, 3.0)
    k.finish(name)


def pole(k):
    k.begin()
    rnd = random.Random(77)
    k.cylr(0.0, 0.0, 0.0, 0.12, 7.0, 'timber', seg=8, r2=0.09, ch=0.02)
    for (z, w) in ((6.6, 1.2), (6.0, 1.0)):
        k.rb(-w, w, -0.06, 0.06, z - 0.08, z + 0.08, 'timberD', ch=0.012)
        for i in range(4):
            x = -w + 0.15 + i * (2 * w - 0.3) / 3
            k.cylr(x, 0.0, z + 0.08, 0.012, 0.08, 'steel', seg=4, ink=False)
            k.cylr(x, 0.0, z + 0.1, 0.045, 0.1, 'paper', seg=6, r2=0.03, ink=False)
        for s in (-1, 1):
            k.tube([(0.0, 0.0, z - 0.6), (s * w * 0.6, 0.0, z - 0.06)], 0.02, 'steelD', seg=4, ink=False)
    k.cylr(0.0, 0.0, 7.0, 0.1, 0.06, 'steelD', seg=8, ink=False)
    for i in range(3):
        N.bolt(k, 0.0, 2.0 + i * 0.6, -0.11, 'steel', s=0.02)
    k.rb(-0.06, 0.06, -0.135, -0.115, 2.4, 2.56, 'paper', ch=0.004, ink=False)
    k.finish('Pole_A')


def rocks_n(k):
    k.begin()
    rnd = random.Random(88)
    for (x, y, r, h) in ((0.0, 0.0, 0.8, 0.7), (0.9, 0.4, 0.5, 0.45), (-0.6, 0.7, 0.45, 0.35), (0.3, -0.8, 0.35, 0.3)):
        N.rock(k, rnd, (x, y, 0.0), r, r * 0.8, h, ('rockB', 'rockG', 'rockS'), n=9, top=4)
    N.leafy(k, rnd, (-0.8, -0.3, 0.2), 0.35, ('leaf', 'leafD', 'grassD'), lobes=3, n=8, flat=0.6)
    k.finish('Rocks_N')


# ---------------------------------------------------------------- mid and far
def _terrace(k, rnd, x0, x1, y, z0, d, h, wall, roof):
    """a terrace row: one walled block with a slate roof prism, painted window pairs per house, chimney stacks"""
    k.bx(x0, x1, y - d / 2, y + d / 2, z0 - 1.5, z0 + h, wall, ink=False)
    k.prism([(y - d / 2 - 0.25, z0 + h), (y + d / 2 + 0.25, z0 + h), (y, z0 + h + d * 0.4)], x0 - 0.2, x1 + 0.2, roof, ink=False)
    x = x0
    i = 0
    while x < x1 - 2.0:
        w = rnd.uniform(4.6, 5.6)
        for (zz, hh) in ((z0 + 0.9, 1.2), (z0 + h - 1.8, 1.0)):
            k.quad([(x + 1.0, y - d / 2 - 0.02, zz), (x + w - 1.0, y - d / 2 - 0.02, zz), (x + w - 1.0, y - d / 2 - 0.02, zz + hh), (x + 1.0, y - d / 2 - 0.02, zz + hh)], 'glassD', (0, -1, 0))
        if i % 2 == 0:
            k.bx(x + w - 0.4, x + w + 0.4, y - 0.3, y + 0.3, z0 + h - 0.3, z0 + h + d * 0.4 + 0.8, wall, ink=False)
        x += w
        i += 1


def town(k, name, seed, kind):
    k.begin()
    rnd = random.Random(seed)
    if kind == 'A':
        # terraces stepping up the hill (each row higher and further back), the chapel, the mill chimney
        for row in range(3):
            y = row * 9.0
            z = row * 3.2
            x = -32.0 + rnd.uniform(-2, 2)
            while x < 30.0:
                L = rnd.uniform(14.0, 24.0)
                _terrace(k, rnd, x, x + L, y + rnd.uniform(-0.8, 0.8), z, 6.0, rnd.uniform(5.2, 6.4), rnd.choice(('brick', 'brick', 'conc', 'contW')), rnd.choice(('slate', 'slate', 'brickD')))
                x += L + rnd.uniform(2.0, 5.0)
        k.rb(4.0, 14.0, 40.0, 50.0, 10.0, 20.0, 'conc', ch=0.1, ink=False)
        k.prism([(39.6, 20.0), (50.4, 20.0), (45.0, 25.0)], 3.6, 14.4, 'slate', ink=False)
        k.rb(-0.5, 4.0, 43.0, 47.0, 10.0, 26.0, 'conc', ch=0.08, ink=False)
        k.cylr(1.75, 45.0, 26.0, 2.6, 9.0, 'slate', seg=4, r2=0.05, ink=False)
        k.cylr(-22.0, 30.0, 6.0, 1.4, 30.0, 'brick', seg=10, r2=0.9, ink=False)
        k.cylr(-22.0, 30.0, 35.5, 1.2, 1.0, 'brickD', seg=10, ink=False)
        k.rb(-30.0, -14.0, 24.0, 36.0, 4.0, 14.0, 'brick', ch=0.1, ink=False)
        for i in range(5):
            k.bx(-29.0 + i * 3.2, -27.4 + i * 3.2, 23.98, 24.02, 7.0, 11.5, 'glassD', ink=False)
    else:
        # warehouses with saw-tooth roofs, the gasholder, a water tower, poplars
        for i in range(3):
            x0 = -30.0 + i * 20.0
            k.rb(x0, x0 + 17.0, 0.0, 14.0, -1.0, 8.0, 'brick' if i != 1 else 'conc', ch=0.1, ink=False)
            for j in range(4):
                xx = x0 + j * 4.25
                k.hull([(xx, y, 8.0) for y in (0.0, 14.0)] + [(xx + 4.25, y, 8.0) for y in (0.0, 14.0)] + [(xx + 4.25, y, 10.6) for y in (0.0, 14.0)], 'slate', ink=False)
                k.bx(xx + 4.252, xx + 4.27, 0.3, 13.7, 8.2, 10.3, 'glassD', ink=False)
            for j in range(4):
                xx = x0 + 1.0 + j * 4.0
                k.bx(xx, xx + 2.0, -0.03, 0.01, 2.5, 6.0, 'glassD', ink=False)
            k.text(('GOODS', 'FLOUR', 'TIMBER')[i], 1.6, x0 + 8.5, -0.05, 5.6, 'paper', font='display')
        k.cylr(38.0, 18.0, 0.0, 9.0, 14.0, 'galv', seg=16, ink=False)
        for i in range(8):
            a = i / 8 * 2 * math.pi
            k.cylr(38.0 + math.cos(a) * 9.4, 18.0 + math.sin(a) * 9.4, 0.0, 0.3, 17.0, 'signG', seg=4, ink=False)
        k.cylr(38.0, 18.0, 16.6, 9.6, 0.5, 'signG', seg=16, ink=False)
        for i in range(5):
            x = -40.0 + i * 3.5 + rnd.uniform(-0.6, 0.6)
            k.cylr(x, 20.0, 0.0, 0.3, 6.0, 'bark', seg=5, ink=False)
            k.lathe([(0.0, 3.0), (1.3, 4.5), (1.6, 8.0), (1.2, 12.0), (0.5, 15.5), (0.0, 16.5)], 'leafD' if i % 2 else 'leaf', seg=7, x=x, y=20.0, ink=False)
    k.finish(name)


def trees_far(k):
    k.begin()
    rnd = random.Random(201)
    for i in range(7):
        x = -21.0 + i * 7.0 + rnd.uniform(-1.5, 1.5)
        y = rnd.uniform(-3.0, 3.0)
        h = rnd.uniform(9.0, 14.0)
        k.cylr(x, y, -0.5, 0.35, h * 0.5, 'bark', seg=5, ink=False)
        cols = rnd.choice((('leafL', 'leaf', 'leafD'), ('leafA', 'leaf', 'leafD'), ('leaf', 'leafD', 'grassD')))
        for j in range(2):
            N.leafy(k, rnd, (x + rnd.uniform(-1.5, 1.5), y + rnd.uniform(-1.0, 1.0), h * (0.6 + 0.2 * j)), rnd.uniform(2.8, 3.6), cols, lobes=2, n=7, ink=False)
    k.finish('Backdrop_Trees')


def pylon(k):
    k.begin()
    H = 34.0
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.tube([(sx * 3.5, sy * 3.5, 0.0), (sx * 1.0, sy * 1.0, H * 0.7), (sx * 0.5, sy * 0.5, H)], 0.18, 'galv', seg=4, ink=False)
    for i in range(7):
        z0, z1 = i * H * 0.7 / 7, (i + 1) * H * 0.7 / 7
        w0, w1 = 3.5 - 2.5 * z0 / (H * 0.7), 3.5 - 2.5 * z1 / (H * 0.7)
        for s in (-1, 1):
            k.tube([(-w0, s * w0, z0), (w1, s * w1, z1)], 0.07, 'galv', seg=3, ink=False)
            k.tube([(s * w0, -w0, z0), (s * w1, w1, z1)], 0.07, 'galv', seg=3, ink=False)
    for (z, w) in ((H * 0.62, 9.0), (H * 0.78, 7.5), (H * 0.92, 6.0)):
        k.tube([(-w, 0.0, z), (w, 0.0, z)], 0.25, 'galv', seg=4, ink=False)
        for s in (-1, 1):
            k.tube([(s * w, 0.0, z), (s * w, 0.0, z - 2.5)], 0.18, 'paper', seg=4, ink=False)
    k.finish('Far_Pylon')


def ridge(k):
    k.begin()
    rnd = random.Random(9)
    st = []
    x = -70.0
    while x <= 70.0:
        top = 18 + 8 * math.sin(x * 0.04 + 1.0) + rnd.uniform(-2, 2)
        st.append((x, [(10.0, -1.5), (7.0, top * 0.45), (4.0, top * 0.75), (1.0, top), (-6.0, top + rnd.uniform(-1, 1)), (-12.0, top * 0.8), (-14.0, -1.5)]))
        x += rnd.uniform(7, 12)
    N.loft_x(k, st, lambda i, j: 'far3' if j in (2, 3, 4) else ('far1' if j == 1 else 'far2'), ink=False, caps=True, skip=(6,))
    k.finish('Backdrop_Ridge')


def far_track(k):
    """30 m of main line along X (from x 0 outward), a catenary mast at x = 15 with its cantilever, the wires"""
    k.begin()
    L = 30.0
    k.prism([(-1.6, -0.1), (1.6, -0.1), (1.35, 0.1), (-1.35, 0.1)], 0.0, L, 'ballast', ink=False)
    k.bx(0.0, L, -0.55, 0.55, 0.1, 0.104, 'ballastD', ink=False)
    for i in range(45):
        x = 0.33 + i * 0.667
        k.quad([(x - 0.12, -1.25, 0.107), (x + 0.12, -1.25, 0.107), (x + 0.12, 1.25, 0.107), (x - 0.12, 1.25, 0.107)], 'conc', (0, 0, 1))
    for s in (-1, 1):
        y = s * 0.7175
        k.bx(0.0, L, y - 0.035, y + 0.035, 0.16, 0.31, 'rust', ink=False)
        k.bx(0.0, L, y - 0.024, y + 0.024, 0.31, 0.314, 'railH', ink=False)
    # the mast on the north side of the track, its cantilever, the wires
    k.rb(14.8, 15.2, 2.2, 2.6, 0.0, 7.2, 'galv', ch=0.02, ink=False)
    k.tube([(15.0, 2.4, 6.6), (15.0, 0.0, 6.6)], 0.04, 'galv', seg=5, ink=False)
    k.tube([(15.0, 2.4, 5.9), (15.0, 0.1, 5.55)], 0.035, 'galv', seg=5, ink=False)
    for (z, r) in ((5.5, 0.014), (6.6, 0.014)):
        k.tube([(0.0, 0.0, z), (L, 0.0, z)], r, 'steelD', seg=3, ink=False)
    k.finish('Far_Track')


def build_world(k, ao):
    for a in range(4):
        for b in range(4):
            if abs(a - b) <= 1:
                rim(k, a, b, ao)
    for L in range(4):
        rim_corner(k, L, ao)
    bush(k, 'Bush_A', 301, 'buddleia')
    bush(k, 'Bush_B', 302, 'bramble')
    birch(k, 'Birch_A', 311, 7.5)
    pole(k)
    town(k, 'Backdrop_TownA', 401, 'A')
    trees_far(k)
    pylon(k)
    ridge(k)
    far_track(k)
