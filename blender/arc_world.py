"""kit-arctic open surface: the trench's low firn bank (instead of 12 m firn walls, so the ice plain shows past the edge),
pressure ridges, the far ice cliffs and nunataks for the polar horizon (src/data/themes/arctic.js, IB.Horizon), and the
trench's cover clusters: the field camp's polar tent and the ice-core drill rig. Built on nm_kit.

Drift_<a><b> is one 1 m cell of firn bank: a cut face of layered firn (old snow lines, a blue ice band) filling its cell
up to 1.35 / 1.9 / 2.8 m (levels 0 - 2), a wind cornice on the lip, the drift climbing away behind it into the
code-built snow. The theme works the levels out per grid vertex so neighbours share their edge profile; faces are
coloured by height and depth only. Drift_Corner<L> sweeps a corner. The ring collides to 1.2 m there (theme
wall.heightAt), each face to its own height (_COL); movement-only bounds keep everyone in above."""
import math
import random

import nm_kit as N

DRIFT = [(1.35, 1.75, 2.9, 6.0), (1.9, 2.35, 3.8, 6.5), (2.8, 3.3, 5.0, 7.0)]
BANDS = [(0.32, 'firn'), (0.05, 'line'), (0.4, 'snowL'), (0.12, 'iceL'), (0.3, 'firn'), (0.05, 'line'), (0.5, 'snowL'), (0.08, 'snowS'), (0.35, 'firn')]


def prof(L):
    f, l, t, d = DRIFT[L]
    return N.edge_profile(f, l, t, depth=d, lip=0.3 + 0.05 * L, back=-0.6)


def firn_col(seed):
    st = N.Strata(seed, BANDS, warp=0.08, dip=(0.0, -0.012))

    def fn(x, y, z, nz):
        if nz > 0.55:
            return 'snowW'
        if nz > 0.3:
            return 'snowL'
        if nz < -0.35:
            return 'snowS'
        return st(0.0, y, z, nz)
    return fn


def drift(k, a, b, ao):
    k.begin()
    rnd = random.Random(1500 + a * 10 + b)
    N.edge_bank(k, -0.5, 0.5, prof(a), prof(b), firn_col(3), rnd, n=2, jit=(0.0, 0.0), ink=False, both=True, quad=True)
    r = random.Random(1550 + a * 7 + b * 3)
    if r.random() < 0.3:    # a block of firn broken off the lip, lying at the foot
        N.rock(k, r, (r.uniform(-0.25, 0.25), -0.8, -0.05), 0.3, 0.26, r.uniform(0.25, 0.4), ('snowW', 'firn', 'snowS'), n=7, top=3, ink=False)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, min(DRIFT[a][0], DRIFT[b][0]))
    k.finish('Drift_%d%d' % (a, b), ao=ao)


def drift_corner(k, L, ao):
    k.begin()
    rnd = random.Random(1600 + L)
    N.edge_corner(k, prof(L), firn_col(3), rnd, n=3, ink=False)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, DRIFT[L][0])
    k.finish('Drift_Corner%d' % L, ao=ao)


# ================================================================ the ice plain: pressure ridges, far ice cliffs, nunataks
def ice_block(k, rnd, x, y, z, s, tilt):
    """one tilted slab of sea / shelf ice: a hull of a skewed box (lit tops, blue sides)"""
    a = rnd.uniform(0, math.pi)
    ca, sa = math.cos(a), math.sin(a)
    w, d, h = s * rnd.uniform(0.9, 1.6), s * rnd.uniform(0.5, 0.9), s * rnd.uniform(0.6, 1.3)
    tx, ty = rnd.uniform(-tilt, tilt), rnd.uniform(-tilt, tilt)
    pts = []
    zb = z - 0.6 - rnd.uniform(0.0, 0.35)    # each slab's foot at its own depth: no two bottoms share a plane
    for (u, v) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        for hz in (0.0, 1.0):
            px, py = u * w / 2 * rnd.uniform(0.85, 1.0), v * d / 2 * rnd.uniform(0.85, 1.0)
            zz = z + hz * h + px * tx + py * ty
            pts.append((x + px * ca - py * sa, y + px * sa + py * ca, zz if hz else zb))

    def c(f):
        if f.normal.z > 0.6:
            return 'snowW'
        return 'iceM' if f.normal.x + f.normal.y > 0.2 else ('ice' if f.normal.z > -0.2 else 'iceD')
    k.hullp(pts, c, ink=False)


def pressure_ridge(k, name, seed, L, H):
    """a pressure ridge: ice slabs heaved up and piled along a crack, L m long and up to H m high, drifted snow at its foot"""
    k.begin()
    rnd = random.Random(seed)
    n = int(L / 1.6)
    for i in range(n):
        t = (i + rnd.uniform(-0.3, 0.3)) / n
        x = -L / 2 + t * L
        prof_h = H * (0.45 + 0.55 * max(0.0, math.sin(math.pi * min(1.0, max(0.0, t)))) ** 0.7) * rnd.uniform(0.7, 1.1)
        ice_block(k, rnd, x, rnd.uniform(-0.8, 0.8), prof_h * 0.35, prof_h * 0.55, 0.35)
        if rnd.random() < 0.6:
            ice_block(k, rnd, x + rnd.uniform(-0.6, 0.6), rnd.uniform(-1.8, 1.8), 0.0, prof_h * 0.35, 0.5)
    pts = []
    for i in range(10):
        a = i / 10 * 2 * math.pi
        pts.append((math.cos(a) * L * 0.55, math.sin(a) * 3.2, -0.5))
    for i in range(6):
        a = (i + 0.5) / 6 * 2 * math.pi
        pts.append((math.cos(a) * L * 0.4, math.sin(a) * 1.6, H * 0.25))
    k.hullp(pts, lambda f: 'snowW' if f.normal.z > 0.5 else 'snowL', ink=False)
    k.finish(name)


def far_icecliff(k):
    """Far_IceCliff: a 120 m slice of an ice cap's edge: a sheer blue-white cliff 30 - 42 m high, a snow dome behind"""
    k.begin()
    rnd = random.Random(41)
    st = []
    x = -60.0
    while x <= 60.0:
        top = 34 + 6 * math.sin(x * 0.05 + 0.4) + rnd.uniform(-2, 2)
        st.append((x, [(4.0, -2.0), (1.5, top * 0.25), (0.6, top * 0.7), (0.0, top), (-8.0, top + 4 + rnd.uniform(-1, 1)), (-30.0, top + 7), (-40.0, -2.0)]))
        x += rnd.uniform(8, 13)

    def c(i, j):
        return 'iceM' if j == 0 else ('iceL' if j == 1 else ('snowW' if j >= 3 else 'snowL'))
    N.loft_x(k, st, c, ink=False, caps=True, skip=(6,))
    k.finish('Far_IceCliff')


def far_nunatak(k, name, seed, H, R, lobes=3):
    """a nunatak: a dark rock peak breaking through the ice cap, as a shaded heightfield (ridges down from the summit,
    gullies between them), snow lying on its gentler slopes and its foot drowned in the ice; no outline"""
    import bmesh as _bm
    from mathutils import Vector
    k.begin()
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(4)]
    n = 12
    P = k.m.parent
    vs = {}

    def hgt(x, y):
        r = math.hypot(x, y) / R
        a = math.atan2(y, x)
        ridge = 0.75 + 0.25 * math.cos(lobes * a + ph[0]) + 0.12 * math.cos((lobes + 2) * a + ph[1])
        base = max(0.0, 1.0 - r / ridge)
        return H * base ** 1.6 * (0.88 + 0.12 * math.sin(x * 0.07 + ph[2]) * math.cos(y * 0.08 + ph[3]))
    for i in range(n + 1):
        for j in range(n + 1):
            x, y = -R + 2 * R * i / n, -R + 2 * R * j / n
            vs[i, j] = k.m.bm.verts.new(P @ Vector((x, y, hgt(x, y) - 2.5)))
    fs = []
    for i in range(n):
        for j in range(n):
            a, b, c, d = vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1]
            if max(v.co.z for v in (a, b, c, d)) <= -2.4:
                continue
            fs += [k.m.bm.faces.new((a, b, c)), k.m.bm.faces.new((a, c, d))]
    _bm.ops.recalc_face_normals(k.m.bm, faces=fs)
    for f in fs:
        f.normal_update()
        if f.normal.z < 0:
            f.normal_flip()

    def col(f):
        z = f.calc_center_median().z
        if f.normal.z > 0.7 or z < H * 0.08:
            return 'snowW'
        if f.normal.z > 0.55:
            return 'snowS'
        return 'relM' if f.normal.x + f.normal.y > 0.3 else ('relD' if z > H * 0.4 else 'relK')
    k._tag(fs, col)
    k._mark(False)
    k.finish(name)


# ================================================================ cover clusters: the field camp's tent, the drill rig
def polar_tent(k, ao):
    """PolarTent [3, 3]: a pyramid tent (orange canvas over four poles), a snow valance shovelled on its skirt, guy lines
    pegged out, a vent and the pole tips; solid (cover)"""
    k.begin()
    hw, h = 1.15, 2.35
    base = [(-hw, -hw), (hw, -hw), (hw, hw), (-hw, hw)]
    apex = (0.0, 0.0, h)
    for i in range(4):
        (x0, y0), (x1, y1) = base[i], base[(i + 1) % 4]
        k.hullp([(x0, y0, 0.0), (x1, y1, 0.0), apex, (x0 * 0.98, y0 * 0.98, 0.0)], 'orange' if i % 2 else 'orangeD')
    for i in range(4):     # the snow valance: drifted snow banked on the skirt
        (x0, y0), (x1, y1) = base[i], base[(i + 1) % 4]
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        nx, ny = (mx / hw) * 0.35, (my / hw) * 0.35
        k.hullp([(x0 + nx, y0 + ny, -0.05), (x1 + nx, y1 + ny, -0.05), (x0 * 0.9, y0 * 0.9, 0.36), (x1 * 0.9, y1 * 0.9, 0.36),
                 (x0 + nx * 1.8, y0 + ny * 1.8, -0.05), (x1 + nx * 1.8, y1 + ny * 1.8, -0.05)], 'snowW')
    k.cylr(0.0, 0.0, h - 0.05, 0.05, 0.35, 'woodD', seg=6)
    k.rbr(0.0, -0.62, 1.15, 0.5, 0.06, 0.5, 'yel', rot=(-27, 0, 0))     # the door tunnel's sleeve
    for (x, y) in ((-1.45, -1.45), (1.45, -1.45), (1.45, 1.45), (-1.45, 1.45)):
        k.rope((x * 0.55, y * 0.55, 1.05), (x, y, 0.02), 0.03, 0.012, 'line', n=4)
        k.cylr(x, y, -0.1, 0.03, 0.22, 'woodD', seg=4)
    k.col(-1.3, 1.3, -1.3, 1.3, 0.0, 1.6)
    k.finish('PolarTent', ao=ao)


def drill_rig(k, ao):
    """DrillRig [3, 3]: an ice-core drill site: a steel A-frame mast over the borehole, the drill barrel hanging from its
    sheave, the winch on a skid, a wind fence of planks, a core box on the snow; solid (cover)"""
    k.begin()
    for sx in (-1, 1):     # A-frame legs and the back stay
        k.tube([(sx * 1.1, -0.6, 0.0), (0.0, 0.0, 5.6)], 0.06, 'orange', seg=6)
    k.tube([(0.0, 1.2, 0.0), (0.0, 0.05, 5.5)], 0.05, 'orangeD', seg=6)
    k.cylr(0.0, 0.0, 5.45, 0.2, 0.12, 'steelD', seg=10, rot=(90, 0, 0))
    k.rope((0.0, -0.05, 5.4), (0.0, -0.05, 2.6), 0.0, 0.012, 'black', n=2)
    k.cylr(0.0, -0.05, 0.9, 0.07, 1.7, 'steelL', seg=8)                   # the core barrel
    k.cylr(0.0, -0.05, 0.75, 0.11, 0.18, 'steel', seg=8)
    k.cylr(0.0, -0.05, -0.02, 0.32, 0.08, 'steelK', seg=10)               # the borehole collar
    k.rb(-1.35, -0.45, 0.35, 1.25, 0.0, 0.18, 'steelD')                  # winch skid
    k.cylr(-0.9, 0.8, 0.45, 0.28, 0.6, 'yel', seg=10, rot=(0, 90, 0))
    k.rb(-1.3, -1.0, 0.45, 1.15, 0.18, 0.75, 'steel')
    for i in range(5):     # the wind fence along the north side
        x = -1.3 + i * 0.65
        k.rb(x - 0.04, x + 0.04, 1.32, 1.4, -0.1, 1.5, 'woodD')
    k.rb(-1.35, 1.35, 1.29, 1.33, 0.25, 1.35, 'wood')
    k.rb(0.55, 1.35, -1.25, -0.75, 0.0, 0.35, 'cardb')                    # a core box
    k.rb(0.57, 1.33, -1.23, -0.77, 0.35, 0.38, 'snowW', ink=False)
    # collision where the rig is solid: the winch skid, the wind fence, the core box, the barrel over the collar
    k.col(-1.35, -0.45, 0.35, 1.25, 0.0, 0.75)
    k.col(-1.35, 1.35, 1.29, 1.42, 0.0, 1.5)
    k.col(0.55, 1.35, -1.25, -0.75, 0.0, 0.38)
    k.col(-0.32, 0.32, -0.37, 0.27, 0.0, 0.3)
    k.col(-0.12, 0.12, -0.17, 0.07, 0.3, 2.6)
    k.finish('DrillRig', ao=ao)


def build(k, ao):
    for a in range(3):
        for b in range(3):
            if abs(a - b) <= 1:
                drift(k, a, b, ao)
    for L in range(3):
        drift_corner(k, L, ao)
    pressure_ridge(k, 'PressureRidge_A', 61, 18.0, 4.2)
    pressure_ridge(k, 'PressureRidge_B', 67, 12.0, 2.8)
    far_icecliff(k)
    far_nunatak(k, 'Far_Nunatak_A', 71, 75.0, 70.0, 3)
    far_nunatak(k, 'Far_Nunatak_B', 73, 50.0, 55.0, 4)
    polar_tent(k, ao)
    drill_rig(k, ao)
