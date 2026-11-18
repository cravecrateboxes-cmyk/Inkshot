"""kit-volcanoforge open world: the caldera floor's natural edge (banks of broken lava rock and basalt, ledges and
jagged spires, worn by the ring cells instead of a wall), its outer corners, the lava-tube walls of the path between
the zones, the silhouettes IB.Horizon sets round the level (steam vents, the lava river past the east edge), and the
smelter's work-site cover (ingot walls, crucible stands, pipe manifolds, cooling tanks, crusted lava plates).

Edge modules: Rim_<a><b> is one 1 m cell of bank, a / b the bank level at its two edges (0 a low rubble bank, 1 a
bank, 2 a bluff, 3 the crag by a gate portal), |a - b| <= 1, so neighbouring modules share their edge profile exactly.
The face fills its cell up to 1.35 m (the ring cells collide to 1.2 m, theme.wall.height); behind it the rock climbs
away over 12 - 15 m and falls under the code-built terrain. Rim_Corner<L> sweeps level L a quarter turn round a corner."""
import math
import random

import nm_kit as N
import nm58_kit as X
import upgrade_shapes_e as UE

LEVELS = [(1.35, 2.0, 3.4, 12.0), (2.3, 3.2, 6.2, 14.0), (3.6, 4.8, 9.6, 15.0), (6.5, 8.0, 13.5, 13.0)]
BANDS = [(1.1, 'basaltA'), (0.25, 'crustR'), (1.4, 'basaltB'), (0.3, 'crust'), (0.9, 'basaltC'), (0.35, 'scoriaD'), (1.2, 'basaltA'), (0.22, 'crust')]
ROCK = ('ash', 'basaltA', 'basaltC')


def prof(L):
    f, l, t, d = LEVELS[L]
    return N.edge_profile(f, l, t, depth=d, lip=0.24 + 0.08 * L, back=-0.67)


def rock_col(seed):
    """lava-flow layers on the faces (basalt sheets parted by thin crust and scoria layers that wander and dip, never a
    sawtooth: the loft's quads take one colour each), cinder, ash and scoria spread over the slopes above them in
    drifts; by height and depth only, never by x, so the layers run on from cell to cell"""
    st = N.Strata(seed, BANDS, warp=0.7, dip=(0.03, -0.025), lens='scoriaD')
    ph = random.Random(seed * 7 + 1).uniform(0, 6.28)

    def fn(x, y, z, nz):
        if nz > 0.8 or (nz > 0.55 and z > 2.0):
            v = math.sin(y * 0.41 + ph) + 0.6 * math.sin(y * 1.3 + z * 0.7) + 0.4 * math.sin(z * 2.1 + ph)
            return 'scoriaD' if v > 0.9 else ('crust' if v < -0.9 else ('ash' if v > -0.1 else 'scoria'))
        if nz < -0.35:
            return 'basaltC'
        return st(0.0, y, z, nz)
    return fn


def spire(k, rnd, x, y, z, h, w):
    """a jagged crag of broken lava rock: a split block with a smaller one leaning on it (callers keep it broader than
    it is tall, so it never reads as an upright slab)"""
    X.crag(k, rnd, (x, y, z - 0.12 - rnd.uniform(0.0, 0.1)), w, w * rnd.uniform(0.7, 0.95), h, ROCK, rings=4, n=8, ink=False)
    X.crag(k, rnd, (x + rnd.uniform(-0.3, 0.3) * w, y + w * 0.6, z - 0.25 - rnd.uniform(0.0, 0.1)), w * 0.55, w * 0.5, h * rnd.uniform(0.35, 0.6),
           ('basaltT', 'crust', 'basaltC'), rings=3, n=7, ink=False)


def face_y(prof_a, prof_b, t, z):
    """the bank's near face (profile points 0-3) at height z, x fraction t across the module"""
    pa = [(prof_a[j][0] + (prof_b[j][0] - prof_a[j][0]) * t, prof_a[j][1] + (prof_b[j][1] - prof_a[j][1]) * t) for j in range(4)]
    for (y0, z0), (y1, z1) in zip(pa, pa[1:]):
        if z0 <= z <= z1:
            return y0 + (y1 - y0) * (z - z0) / max(1e-6, z1 - z0)
    return pa[-1][0]


def glow_crack(k, rnd, x, z0, z1, yf):
    """a crack still glowing in the face: a zigzag of thin slivers sunk into the rock, standing 1-2 cm proud"""
    n = 4
    pts = [(x + rnd.uniform(-0.08, 0.08), z0 + (z1 - z0) * i / n) for i in range(n + 1)]
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        w = rnd.uniform(0.012, 0.022)
        k.hull([(xa - w, yf + 0.06, za), (xa + w, yf + 0.06, za), (xb - w, yf + 0.06, zb), (xb + w, yf + 0.06, zb),
                (xa, yf - 0.018, za), (xb, yf - 0.018, zb)], 'lavaD', ink=False)


def flow_tongue(k, rnd, x, pa, pb, t, w, led, f):
    """a cooled lava flow poured over the bank's lip and down its face: ropy lobes (pahoehoe) stepping down from the
    ledge to a toe spread on the ground, each lobe its own hull, crust on top, the toe cracked and glowing"""
    yl = face_y(pa, pb, t, f)
    path = [(0.9, led + 0.08), (0.2, (led + f) / 2 + 0.12), (yl - 0.04, f + 0.1), (yl - 0.16, f * 0.6), (yl - 0.26, f * 0.25), (yl - 0.42, 0.0)]
    for i, (y, z) in enumerate(path):
        r = w * (0.55 + 0.1 * i) * rnd.uniform(0.85, 1.1)
        th = 0.13 + 0.03 * i if i < 4 else 0.11
        xx = x + rnd.uniform(-0.06, 0.06) + 0.04 * i * (1 if t < 0.5 else -1)
        pts = []
        for j in range(8):
            a = j / 8 * 2 * math.pi + rnd.uniform(-0.15, 0.15)
            q = rnd.uniform(0.85, 1.05)
            pts.append((xx + math.cos(a) * r * q, y + math.sin(a) * 0.32 * q, z + rnd.uniform(-0.02, 0.02)))
            pts.append((xx + math.cos(a) * r * q * 0.72, y + math.sin(a) * 0.24 * q, z + th * rnd.uniform(0.8, 1.1)))
        k.hull(pts, lambda fc: ('crustR' if (i + int(fc.normal.x * 3)) % 3 == 0 else 'crust') if fc.normal.z > 0.5 else 'basaltC', ink=False)
    # ropes across the top of the toe, a glowing seam under its front
    y0 = path[-1][0]
    for j in range(3):
        xx = x - w * 0.5 + j * w * 0.5
        k.tube([(xx - 0.12, y0 - 0.12 + 0.05 * j, 0.2), (xx, y0 - 0.2 + 0.05 * j, 0.24), (xx + 0.12, y0 - 0.12 + 0.05 * j, 0.2)], 0.022, 'crust', seg=4, ink=False)
    k.hull([(x - w * 0.8, y0 - 0.34, 0.0), (x + w * 0.8, y0 - 0.34, 0.0), (x - w * 0.7, y0 - 0.36, 0.05), (x + w * 0.7, y0 - 0.36, 0.05),
            (x - w * 0.8, y0 - 0.2, 0.0), (x + w * 0.8, y0 - 0.2, 0.0)], 'lavaD', ink=False)


def scoria_drift(k, rnd, x0, x1, y0, y1, n):
    """loose scoria and clinker at the bank's foot: rust-red and dark lumps of several sizes, a few big ones"""
    for i in range(n):
        s = rnd.uniform(0.05, 0.13) * (2.2 if i % 5 == 0 else 1.0)
        N.rock(k, rnd, (rnd.uniform(x0, x1), rnd.uniform(y0, y1), -0.03 - 0.0031 * i), s, s * rnd.uniform(0.7, 0.95), s * rnd.uniform(0.6, 1.0),
               ('scoria', 'scoriaD', 'crust') if i % 3 else ('crustR', 'scoriaD', 'basaltC'), n=6, top=3, ink=False)


def vent(k, rnd, x, y, z, s=1.0):
    """a fumarole on the slope: a low spatter mound, sulfur crust round its throat, a wisp of steam leaning off it"""
    k.lathe([(0.0, -0.1), (0.55 * s, -0.1), (0.42 * s, 0.12 * s), (0.2 * s, 0.24 * s), (0.12 * s, 0.18 * s), (0.0, 0.12 * s)],
            lambda q: 'scoriaD' if q < 1 else ('sulfurD' if q < 3 else 'sulfur'), seg=8, x=x, y=y, z=z, ink=False)
    for i in range(3):
        tt = i / 2
        UE.blob(k, rnd, (x + 0.25 * tt * s, y + 0.1 * tt, z + (0.5 + 1.0 * tt) * s), (0.18 + 0.2 * tt) * s, 'smokeL', n=8, squash=(1.0, 1.0, 0.75),
                jag=0.12, ink=False)


def rim(k, a, b, ao, v=0):
    """Rim_<a><b>[_B / _C / _D]: one cell of the caldera's edge bank, its surface wandering a little (every variant its
    own), and on the look-alikes the bank's features: _B broken blocks on the ledge, scoria at the foot and a crack
    still glowing in the face; _C a cooled lava flow poured over the lip down to a cracked toe; _D a jagged crag on
    the skyline and a fumarole steaming on the slope. The theme scatters the look-alikes along the ring (never one
    feature every metre)."""
    k.begin()
    seed = 500 + a * 10 + b + 101 * v
    rnd = random.Random(seed)
    pa, pb = prof(a), prof(b)
    N.edge_bank(k, -0.5, 0.5, pa, pb, rock_col(11), rnd, n=3, jit=(0.14, 0.12), ink=False, quad=True)
    la, lb = LEVELS[a], LEVELS[b]
    f = (la[0] + lb[0]) / 2
    led = (la[1] + lb[1]) / 2
    top = (la[2] + lb[2]) / 2
    if v == 1:
        for i in range(rnd.choice((2, 3))):
            spire(k, rnd, rnd.uniform(-0.2, 0.2), rnd.uniform(0.9, 2.6), led - 0.017 * i, rnd.uniform(0.4, 0.9), rnd.uniform(0.45, 0.7))
        scoria_drift(k, rnd, -0.75, 0.75, -0.95, -0.55, 9)
        glow_crack(k, rnd, rnd.uniform(-0.25, 0.25), f * 0.12, f * 0.85, face_y(pa, pb, 0.5, f * 0.5))
    elif v == 2:
        flow_tongue(k, rnd, rnd.uniform(-0.08, 0.08), pa, pb, 0.5, rnd.uniform(0.4, 0.5), led, f)
        scoria_drift(k, rnd, -0.75, 0.75, -1.2, -0.75, 5)
    elif v == 3:
        spire(k, rnd, rnd.uniform(-0.05, 0.05), rnd.uniform(4.5, 7.5), top * 0.93, rnd.uniform(1.0, 1.6), rnd.uniform(0.82, 0.9))
        vent(k, rnd, rnd.uniform(-0.3, 0.3), rnd.uniform(2.2, 3.2), led + 0.15, rnd.uniform(0.8, 1.1))
        scoria_drift(k, rnd, -0.5, 0.5, -0.9, -0.55, 4)
    else:
        # a loose block of scoria somewhere up the slope (a different spot on every module)
        N.rock(k, rnd, (rnd.uniform(-0.3, 0.3), rnd.uniform(3.0, 7.0), (led + top) / 2 - 0.15), rnd.uniform(0.2, 0.3), 0.22, rnd.uniform(0.15, 0.28),
               ('scoriaD', 'basaltB', 'basaltC'), n=6, top=3, ink=False)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, min(la[0], lb[0]))
    k.finish('Rim_%d%d%s' % (a, b, ('', '_B', '_C', '_D')[v]), ao=ao)


def rim_corner(k, L, ao):
    k.begin()
    rnd = random.Random(600 + L)
    N.edge_corner(k, prof(L), rock_col(11), rnd, n=4, ink=False)
    spire(k, rnd, -1.4, 1.4, LEVELS[L][1], 1.2 + L * 0.4, 1.3)
    spire(k, rnd, -3.2, 3.0, LEVELS[L][2] * 0.9, 1.1 + L * 0.3, 1.6)
    scoria_drift(k, rnd, -0.9, 0.3, -0.95, -0.55, 6)
    vent(k, rnd, -2.6, 1.0, LEVELS[L][1] + 0.1, 0.9)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, LEVELS[L][0])
    k.finish('Rim_Corner%d' % L, ao=ao)


def edge(k, ao, vs=(0,), corners=True):
    for a in range(4):
        for b in range(4):
            if abs(a - b) <= 1:
                for v in vs:
                    rim(k, a, b, ao, v)
    if corners:
        for L in range(4):
            rim_corner(k, L, ao)


# ================================================================ the lava tube between the zones
TUBE = N.edge_profile(6.6, 7.4, 9.0, depth=9.0, lip=0.4, back=-0.67)


def tube_wall(k, name, ao, seed, extra=None):
    """1 m of the lava tube's side (along Blender Y, the walkway toward +X after the turn): the tube's wall of layered
    lava rock rising to its broken roof edge, rubble at its foot; extras: a cable run with a caged lamp, frozen lava
    ropes poured down the wall"""
    k.begin()
    rnd = random.Random(seed)
    k.push(0, 0, 90)
    k.push(0, 0.2, 0)
    N.edge_bank(k, -0.5, 0.5, TUBE, TUBE, rock_col(13), rnd, n=2, jit=(0.0, 0.0), ink=False, quad=True)
    k.pop()
    # rubble at the wall's foot (a different spot on every module)
    N.rock(k, rnd, (rnd.uniform(-0.25, 0.25), -0.42, -0.02 - 0.01 * rnd.random()), rnd.uniform(0.18, 0.26), 0.16, rnd.uniform(0.15, 0.3),
           ('ash', 'basaltB', 'basaltC'), n=7, top=3, ink=False)
    if extra:
        extra(k, rnd)
    k.pop()
    k.finish(name, ao=ao)


def _tcable(k, rnd):
    """the cable run on its bracket and a caged lamp hung off it"""
    k.rb(-0.03, 0.03, -0.42, -0.26, 3.0, 3.2, 'steelD', ch=0.006, ink=False)
    for i, c in enumerate(('cable', 'hose')):
        k.tube([(-0.497, -0.4 - i * 0.05, 3.18), (0.497, -0.4 - i * 0.05, 3.18)], 0.02, c, seg=6, ink=False)
    k.tube([(0.0, -0.42, 3.2), (0.0, -0.55, 3.4), (0.0, -0.66, 3.3)], 0.014, 'steelD', seg=5, ink=False)
    N.lamp_fixture(k, 0.0, -0.66, 3.0, 'iron', 'glass', kind='cage', s=1.2)


def _tcrust(k, rnd):
    """frozen lava ropes (pahoehoe) poured down the wall"""
    for i in range(4):
        x = -0.3 + i * 0.2
        k.tube([(x, -0.2, 6.2), (x + 0.04, -0.3, 4.0), (x - 0.03, -0.32, 1.5), (x + 0.05, -0.42, 0.05)], 0.06 - 0.008 * i, 'crust' if i % 2 else 'crustR',
               seg=5, ink=i == 0)


def tube(k, ao):
    tube_wall(k, 'TrailWall', ao, 3)
    tube_wall(k, 'TrailWall_Cable', ao, 7, _tcable)
    tube_wall(k, 'TrailWall_Crust', ao, 13, _tcrust)


# ================================================================ beyond the edge (IB.Horizon bands)
def far_vent(k, name, seed):
    """a steam vent on the lava field: a low spatter cone of scoria and sulfur crust, the steam rising off it in a
    leaning column of soft puffs (no outline: it is seen 20 - 120 m out)"""
    k.begin()
    rnd = random.Random(seed)
    hgt = rnd.uniform(1.6, 2.6)
    k.lathe([(0.0, 0.0), (hgt * 1.7, 0.0), (hgt * 1.1, hgt * 0.5), (hgt * 0.55, hgt), (hgt * 0.35, hgt * 0.9), (0.0, hgt * 0.75)],
            lambda q: 'scoria' if q < 1 else ('sulfurD' if q < 3 else 'sulfur'), seg=9, z=-0.25, ink=False)
    for i in range(4):
        t = i / 3
        r = 0.5 + 1.4 * t
        c = (0.6 * t * t + rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), hgt + 0.3 + 4.5 * t)
        UE.blob(k, rnd, c, r, 'paper', n=10, squash=(1.0, 1.0, 0.8), jag=0.1, ink=False)
    return k


def far_river(k):
    """Far_River: 40 m of the lava river flowing past the east edge (along local X): the molten channel between banks
    of crusted rock, the crust rafting on it in plates, a hotter thread down its middle"""
    k.begin()
    rnd = random.Random(29)
    st = []
    for i in range(9):
        x = -20 + 40 * i / 8
        w = 3.2 + 0.5 * math.sin(i * 0.9)
        st.append((x, [(-w - 3.0, -0.3), (-w - 2.0, 1.0 + 0.4 * math.sin(i)), (-w - 0.6, 0.9), (-w, 0.15), (w, 0.15), (w + 0.6, 0.9 + 0.3 * math.cos(i)),
                       (w + 2.2, 1.2), (w + 3.0, -0.3)]))
    N.loft_x(k, st, lambda i, j: 'lavaD' if j == 3 else ('crust' if j in (1, 5) else ('crustR' if j in (2, 4) else 'basaltC')), ink=False, caps=True,
             skip=(7,))
    q = []
    for i in range(10):
        x, y = rnd.uniform(-19, 17), rnd.uniform(-2.2, 2.2)
        L = rnd.uniform(1.0, 2.5)
        q.append([(x, y, 0.19), (x + L, y + 0.2, 0.19), (x + L * 0.8, y + 0.9, 0.19), (x - 0.2, y + 0.6, 0.19)])
    k.polys(q, 'crust', (0, 0, 1))
    k.polys([[(-20, -0.35, 0.17), (20, -0.35, 0.17), (20, 0.35, 0.17), (-20, 0.35, 0.17)]], 'lava', (0, 0, 1))
    k.finish('Far_River')


def far(k):
    far_vent(k, 'Far_Vent', 41).finish('Far_Vent')
    far_vent(k, 'Far_Vent_B', 43).finish('Far_Vent_B')
    far_river(k)
    # a broken lava-rock outcrop for the near band (cheap, no outline)
    k.begin()
    rnd = random.Random(47)
    spire(k, rnd, 0.0, 0.0, 0.0, 2.3, 2.1)
    spire(k, rnd, 1.9, 0.9, 0.0, 1.3, 1.4)
    k.finish('Far_Crag')


# ================================================================ the work sites' cover
def ingot_wall(k, ao):
    """IngotWall [3, 1]: pig iron stacked crosswise in courses on a footing of cut basalt blocks, a cooled slag cake
    leaning at one end (cover 1.3 m)"""
    k.begin()
    rnd = random.Random(61)
    for i, x in enumerate((-1.0, 0.0, 1.0)):
        k.rb(x - 0.49, x + 0.49, -0.42, 0.42, 0.0, 0.3 + 0.006 * i, ('basaltA', 'basaltB', 'basaltC')[i], ch=0.04)
    # four courses of pig-iron bars (a trapezoid section), three across, each course shifted along from the last,
    # each bar in two lengths with a gap between
    for c in range(4):
        z = 0.31 + c * 0.21
        for j in range(3):
            yc = -0.27 + j * 0.27 + (0.04 if c % 2 else -0.0)
            e = 1.38 - 0.03 * j - 0.02 * (c % 2)
            sec = [(yc - 0.12, z), (yc + 0.12, z), (yc + 0.09, z + 0.2), (yc - 0.09, z + 0.2)]
            for (x0, x1) in ((-e, -0.03 - 0.05 * (c % 2)), (0.03 - 0.05 * (c % 2), e)):
                k.prism(sec, x0, x1, ('rust', 'iron', 'rustD', 'steelD')[(c + j + (x0 > 0)) % 4], ink=c == 3 and j == 1)
    X.crag(k, rnd, (1.45, 0.1, 0.0), 0.32, 0.36, 0.9, ('slag', 'slag', 'crust'), rings=3, n=8)
    k.col(-1.5, 1.5, -0.45, 0.45, 0.0, 1.3)
    k.finish('IngotWall', ao=ao)


def crucible(k, ao):
    """Crucible [2, 2]: a refractory crucible tilting on its trunnions in a steel stand, a pouring lip, a crust of slag
    down its side, the gear quadrant and handwheel that tip it, a drip tray"""
    k.begin()
    rnd = random.Random(63)
    k.rb(-0.95, 0.95, -0.85, 0.85, 0.0, 0.12, 'steelD', ch=0.03)
    for s in (-1, 1):
        k.prism([(-0.6, 0.12), (0.6, 0.12), (0.18, 1.25), (-0.18, 1.25)], s * 0.82 - 0.06, s * 0.82 + 0.06, 'iron')
        k.cylr(s * 0.7 - 0.1, 0.0, 1.15, 0.09, 0.2, 'steel', seg=10, rot=(0, 90, 0), ink=False)
    k.push(0, 0, 0, z=1.15)
    k.push(0, 0, 0)
    k.lathe([(0.0, -0.62), (0.4, -0.62), (0.56, -0.4), (0.62, 0.1), (0.6, 0.48), (0.66, 0.52), (0.6, 0.56), (0.5, 0.5), (0.0, 0.45)],
            lambda i: 'refr' if i >= 6 else ('rust' if i % 2 else 'iron'), seg=14, x=0.0, y=0.0, z=0.0, ink=True)
    k.rb(-0.12, 0.12, -0.8, -0.58, 0.38, 0.46, 'iron', ch=0.02)
    X.crag(k, rnd, (0.2, -0.55, -0.1), 0.2, 0.08, 0.45, ('slag', 'slag', 'crust'), rings=3, n=6, ink=False)
    k.pop()
    k.pop()
    X.ring(k, 0.95, 0.0, 1.15, 0.28, 0.025, 'steelD', seg=12, tseg=4, rot=(0, 90, 0))
    k.tube([(0.97, -0.28, 1.15), (0.97, 0.28, 1.15)], 0.018, 'steelD', seg=4, ink=False)
    k.rb(-0.5, 0.5, -0.6, 0.6, 0.12, 0.18, 'slag', ch=0.02, ink=False)
    k.col(-0.95, 0.95, -0.85, 0.85, 0.0, 1.8)
    k.finish('Crucible', ao=ao)


def manifold(k, ao):
    """Manifold [3, 1]: a pipe manifold on its stands: the header pipe with its flanges, four risers with gate valves
    and handwheels, gauges, a hot-lagged branch, a drain tray beneath"""
    k.begin()
    k.rb(-1.45, 1.45, -0.4, 0.4, 0.0, 0.08, 'steelD', ch=0.02)
    for x in (-1.2, 1.2):
        k.prism([(-0.3, 0.08), (0.3, 0.08), (0.08, 0.75), (-0.08, 0.75)], x - 0.05, x + 0.05, 'iron')
    k.tube([(-1.45, 0.0, 0.85), (1.45, 0.0, 0.85)], 0.14, 'heatB', seg=12)
    for x in (-1.35, 1.35):
        k.lathe([(0.0, -0.03), (0.21, -0.03), (0.21, 0.03), (0.0, 0.03)], 'steel', seg=12, x=x, y=0.0, z=0.85, rot=(0, 90, 0), ink=False)
    for i, x in enumerate((-0.75, -0.25, 0.25, 0.75)):
        k.tube([(x, 0.0, 0.95), (x, 0.0, 1.5 + 0.1 * (i % 2))], 0.07, 'heatB' if i != 2 else 'quilt', seg=8)
        k.lathe([(0.0, -0.06), (0.11, -0.06), (0.11, 0.06), (0.0, 0.06)], 'iron', seg=8, x=x, y=0.0, z=1.15, ink=False)
        X.ring(k, x, 0.0, 1.3, 0.12, 0.014, 'paintO', seg=10, tseg=4)
        k.tube([(x, 0.0, 1.22), (x, 0.0, 1.3)], 0.012, 'steel', seg=4, ink=False)
        if i % 2 == 0:
            k.lathe([(0.0, 0.0), (0.07, 0.0), (0.07, 0.03), (0.0, 0.03)], 'servo', seg=10, x=x + 0.12, y=-0.09, z=1.05, rot=(90, 0, 0), ink=False)
            k.lathe([(0.0, 0.0), (0.055, 0.0), (0.0, 0.004)], 'glass', seg=10, x=x + 0.12, y=-0.12, z=1.05, rot=(90, 0, 0), ink=False)
    k.rb(-1.0, 1.0, -0.3, 0.3, 0.084, 0.14, 'slag', ch=0.02, ink=False)
    k.col(-1.45, 1.45, -0.3, 0.3, 0.0, 1.5)
    k.finish('Manifold', ao=ao)


def tank(k, ao):
    """Tank [2, 2]: a quench water tank for the castings: a riveted steel drum on a ring of legs, hoops, a ladder up
    its side, the inlet and overflow pipes, steam curling off its open top"""
    k.begin()
    rnd = random.Random(67)
    for i in range(6):
        a = i / 6 * 2 * math.pi
        k.cylr(math.cos(a) * 0.72, math.sin(a) * 0.72, 0.0, 0.05, 0.5, 'iron', seg=6, ink=False)
    k.lathe([(0.0, 0.5), (0.82, 0.5), (0.84, 0.56), (0.82, 0.62), (0.84, 1.4), (0.82, 1.46), (0.84, 2.1), (0.88, 2.16), (0.8, 2.18), (0.0, 2.1)],
            lambda i: 'heatB' if i in (2, 5, 7) else ('rust' if i == 4 else 'steelD'), seg=16, rib=(16, 0.012))
    k.lathe([(0.0, 0.0), (0.78, 0.0), (0.0, 0.002)], 'glassD', seg=16, z=2.0, ink=False)
    for s in (-1, 1):
        k.tube([(s * 0.18, -0.86, 0.1), (s * 0.18, -0.88, 2.25)], 0.018, 'steel', seg=4, ink=False)
    for j in range(7):
        k.tube([(-0.18, -0.88, 0.35 + j * 0.3), (0.18, -0.88, 0.35 + j * 0.3)], 0.012, 'steel', seg=4, ink=False)
    k.tube([(0.84, 0.0, 1.9), (1.0, 0.0, 1.9), (1.0, 0.0, 0.1)], 0.05, 'heatB', seg=8)
    for i in range(3):
        UE.blob(k, rnd, (rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), 2.35 + i * 0.5), 0.3 + i * 0.14, 'paper', n=9, squash=(1.0, 1.0, 0.8), jag=0.1,
                ink=False)
    k.col(-0.8, 0.8, -0.45, 0.45, 0.0, 2.2)
    k.col(-0.45, 0.45, -0.8, 0.8, 0.0, 2.2)
    k.finish('Tank', ao=ao)


def voronoi(rnd, n, rx, ry, jit=0.35):
    """irregular plates filling an ellipse: Voronoi cells of jittered seeds (each clipped to its neighbours'
    half-planes and to the ellipse's polygon), returned as [(centroid, [(x, y), ...]), ...]"""
    seeds = []
    k = int(math.ceil(math.sqrt(n * 1.6)))
    for i in range(k):
        for j in range(k):
            x = (-1 + (i + 0.5) * 2 / k + rnd.uniform(-jit, jit) * 2 / k) * rx
            y = (-1 + (j + 0.5) * 2 / k + rnd.uniform(-jit, jit) * 2 / k) * ry
            if (x / rx) ** 2 + (y / ry) ** 2 < 0.92:
                seeds.append((x, y))
    out = []
    ell = [(math.cos(t / 14 * 2 * math.pi) * rx * rnd.uniform(0.9, 1.0), math.sin(t / 14 * 2 * math.pi) * ry * rnd.uniform(0.9, 1.0)) for t in range(14)]
    for (sx, sy) in seeds:
        poly = list(ell)
        for (ox, oy) in seeds:
            if (ox, oy) == (sx, sy):
                continue
            mx, my, nx, ny = (sx + ox) / 2, (sy + oy) / 2, ox - sx, oy - sy
            res = []
            for idx in range(len(poly)):
                p0, p1 = poly[idx], poly[(idx + 1) % len(poly)]
                d0 = (p0[0] - mx) * nx + (p0[1] - my) * ny
                d1 = (p1[0] - mx) * nx + (p1[1] - my) * ny
                if d0 <= 0:
                    res.append(p0)
                if (d0 < 0) != (d1 < 0):
                    t = d0 / (d0 - d1)
                    res.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t))
            poly = res
            if len(poly) < 3:
                break
        if len(poly) >= 3:
            cx, cy = sum(q[0] for q in poly) / len(poly), sum(q[1] for q in poly) / len(poly)
            out.append(((cx, cy), poly))
    return out


def crust_sheet(k, rnd, rx, ry, n, joint, cols, gap=0.035, ropes=True, z0=0.012, rise=(0.025, 0.05)):
    """a sheet of crust broken into irregular plates: the joint colour under it, every plate shrunk off its joints by
    `gap` m and standing at its own height (tilted a little), ropy wrinkles on some"""
    k.polys([[(math.cos(t / 16 * 2 * math.pi) * rx * 0.86, math.sin(t / 16 * 2 * math.pi) * ry * 0.86, z0) for t in range(16)]], joint, (0, 0, 1))
    for i, ((cx, cy), poly) in enumerate(voronoi(rnd, n, rx, ry)):
        pts = []
        for (x, y) in poly:
            d = math.hypot(x - cx, y - cy)
            f = max(0.0, (d - gap) / d) if d > 1e-6 else 0.0
            pts.append((cx + (x - cx) * f, cy + (y - cy) * f))
        z1 = z0 + rnd.uniform(*rise)
        k.plate(pts, -0.04 - 0.0021 * i, z1, cols[i % len(cols)], ink=False)
        if ropes and i % 3 == 0 and len(pts) > 3:
            L = min(0.14, 0.6 * min(math.hypot(x - cx, y - cy) for (x, y) in pts))
            for j in range(2):
                yy = cy + (j - 0.5) * L * 0.6
                k.tube([(cx - L, yy - 0.01, z1 + 0.004), (cx, yy + 0.015, z1 + 0.012), (cx + L, yy - 0.01, z1 + 0.004)], 0.01, cols[(i + 1) % len(cols)],
                       seg=4, ink=False)


def crust_plates(k, ao):
    """Crust_A / _B [4, 4]: a sheet of cooled pahoehoe let into the ground: dark plates broken irregularly, ropy
    wrinkles on them, cinder in the joints, and in the deepest joints the crack still glowing faintly (walked over)"""
    for name, seed in (('Crust_A', 71), ('Crust_B', 73)):
        k.begin()
        rnd = random.Random(seed)
        crust_sheet(k, rnd, 1.9, 1.7, 22, 'crust', ('crustR', 'oreD', 'crust', 'scoriaD', 'slag'), gap=0.025)
        for i in range(5):      # the few joints still glowing: thin seams along a plate's edge
            a0 = rnd.uniform(0, 6.28)
            r0 = rnd.uniform(0.3, 1.2)
            x0, y0 = math.cos(a0) * r0, math.sin(a0) * r0 * 0.85
            L = rnd.uniform(0.25, 0.45)
            b = a0 + rnd.uniform(1.2, 1.9)
            k.polys([[(x0, y0, 0.0155), (x0 + math.cos(b) * L, y0 + math.sin(b) * L, 0.0155), (x0 + math.cos(b) * L + 0.012, y0 + math.sin(b) * L + 0.012, 0.0155),
                      (x0 + 0.012, y0 + 0.012, 0.0155)]], 'lavaD', (0, 0, 1))
        k.finish(name, ao=ao)


def _patch(rnd, cx, cy, r, n=9, sx=1.0, sy=1.0):
    pts = []
    a0 = rnd.uniform(0, 6.28)
    for i in range(n):
        a = a0 + i / n * 2 * math.pi
        q = r * rnd.uniform(0.72, 1.05)
        pts.append((cx + math.cos(a) * q * sx, cy + math.sin(a) * q * sy))
    return pts


def ground_dress(k, ao):
    """the caldera floor between the set pieces (walked over, no collision; the theme scatters them in drifts and
    merges them per zone): Cinder_A / _B (a spread of black cinder and clinker on a dark patch), Cracks_A / _B (a
    sheet of old crust broken into irregular plates, ash in its joints on A, scoria-red on B), Scoria (rust-red scoria
    lumps in a drift), Vent (a small steaming vent ringed with sulfur)"""
    def lumps(rnd, n, R, sy, size, cols):
        placed = []
        for i in range(n * 4):     # lumps never overlap (their bottoms would share a plane)
            if len(placed) >= n:
                break
            a, r = rnd.uniform(0, 6.28), R * math.sqrt(rnd.random())
            s_ = rnd.uniform(*size) * (1.7 if len(placed) % 7 == 0 else 1.0)
            x, y = math.cos(a) * r, math.sin(a) * r * sy
            if any(math.hypot(x - px, y - py) < (s_ + ps) * 1.15 for (px, py, ps) in placed):
                continue
            j = len(placed)
            placed.append((x, y, s_))
            N.rock(k, rnd, (x, y, -0.006 - 0.0011 * j), s_, s_ * rnd.uniform(0.75, 0.95), s_ * rnd.uniform(0.9, 1.25), cols[j % len(cols)], n=6, top=3, ink=False)
    for v, name in enumerate(('Cinder_A', 'Cinder_B')):
        k.begin()
        rnd = random.Random(7101 + v)
        k.polys([[(x, y, 0.012) for (x, y) in _patch(rnd, 0.0, 0.0, 1.05, n=11, sx=1.0, sy=0.8 + 0.15 * v)]], 'scoriaD' if v else 'crust', (0, 0, 1))
        lumps(rnd, 30 + 10 * v, 0.95, 0.8, (0.025, 0.05), (('basaltC', 'crust', 'iron'), ('crust', 'basaltC', 'iron'), ('scoria', 'scoriaD', 'crust')))
        k.finish(name)
    for v, name in enumerate(('Cracks_A', 'Cracks_B')):
        k.begin()
        rnd = random.Random(7111 + v)
        crust_sheet(k, rnd, 1.35, 1.1, 14, 'crust' if v == 0 else 'scoriaD', ('crust', 'crustR', 'basaltC', 'crust') if v else ('oreD', 'slag', 'ore', 'oreD'),
                    gap=0.022, ropes=v == 1, rise=(0.015, 0.03))
        k.finish(name)
    k.begin()
    rnd = random.Random(7121)
    lumps(rnd, 18, 1.0, 0.7, (0.05, 0.11), (('scoria', 'scoriaD', 'crustR'), ('crustR', 'scoria', 'scoriaD'), ('oreR', 'scoria', 'scoriaD')))
    k.finish('Scoria')
    k.begin()
    rnd = random.Random(7131)
    k.polys([[(x, y, 0.012) for (x, y) in _patch(rnd, 0.0, 0.0, 0.85, n=10)]], 'sulfurD', (0, 0, 1))
    k.polys([[(x, y, 0.018) for (x, y) in _patch(rnd, 0.0, 0.0, 0.55, n=9)]], 'ash', (0, 0, 1))
    vent(k, rnd, 0.0, 0.0, 0.0, 0.7)
    for i in range(6):
        a = i / 6 * 6.28 + rnd.uniform(-0.3, 0.3)
        N.rock(k, rnd, (math.cos(a) * 0.5, math.sin(a) * 0.5, -0.005 - 0.0011 * i), 0.06, 0.05, rnd.uniform(0.08, 0.14), ('sulfur', 'sulfurD', 'sulfurD'), n=5, top=1,
               ink=False)
    k.finish('Vent')


def build(k, ao):
    edge(k, ao)
    tube(k, ao)
    ingot_wall(k, ao)
    crucible(k, ao)
    manifold(k, ao)
    tank(k, ao)
    crust_plates(k, ao)


def build_far(k, ao):
    """kit-volcanofar: the bank's look-alikes, the silhouettes past the edge, the floor's own ground"""
    import vfg_rock as R
    edge(k, ao, vs=(1, 2, 3), corners=False)
    far(k)
    R.build_backdrop(k)
    ground_dress(k, ao)
