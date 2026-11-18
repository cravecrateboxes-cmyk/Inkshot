"""kit-castle ward dressing (composition pass): the pieces that turn the wards' open sand into a lived-in castle.

Paving for the zone's "@layer 0" overlay (no collision, no outline): worn cobbles and flags where the sand paths eat
into the paving, big irregular flagstones laid in courses (a 2 x 2 tile), stone gutters with grates, straw and stone
chips drifted over the ground. Work sites and cover for the floor plan: the smithy (forge hearth with its hood and
bellows, an anvil on its stump, a quench tub), weapon racks (a plank back with spears and bills in a trough, round
shields hung on it: nothing crosses a bar), herb beds (board and wattle edges), battle rubble (fallen ashlar, a broken
merlon, a charred beam), siege-supply stacks (lashed crates, sacks, arrow sheaves, barrels, stakes, a spare wheel), a
second hay bale with a real heaped shape and a pell post for the training ground.

Every piece keeps the kit's conventions (fam_kit_castle.py): origin at the footprint centre on the floor, Blender
-Y is the front, fine detail ink-free and 3 mm proud. Flat paving pieces are one shape per height; overlapping flats
of different shapes always differ by at least 3 mm (ib_lib.check_zfight)."""
import math
import random

import bmesh
from mathutils import Vector

import upgrade_shapes_b as US
import upgrade_shapes_s1 as S1

H0 = 0.012     # top of the kit's 1 m paving tiles (fam_kit_castle.paving)


class Ctx:
    """the kit's builders, handed in by fam_kit_castle.build_kit_castle (no import cycle)"""

    def __init__(self, PM, make, pen, col_box, barrel, crate, wheel_x, ao):
        self.PM, self.pen, self.col_box = PM, pen, col_box
        self.barrel, self.crate, self.wheel_x = barrel, crate, wheel_x
        # props bake AO; flat paving (hull=0) has no shell and no AO, like the kit's own floor tiles
        self.make = lambda name, m, hull=None: make(name, m, ao=ao) if hull is None else make(name, m, hull=hull)


# ---------------------------------------------------------------------------------------------- flat helpers
def flats(m, polys, z):
    """upward flat polygons [(pts2d, color), ...] at height z, all one shape with no outline"""
    bm = m.bm
    M = m.parent
    faces = []
    for pts, c in polys:
        if len(pts) < 3:
            continue
        vs = [bm.verts.new(M @ Vector((x, y, z))) for (x, y) in pts]
        f = bm.faces.new(vs)
        f.normal_update()
        if f.normal.z < 0:
            f.normal_flip()
        f.material_index = m.pal.index(c)
        faces.append(f)
    m.nshape += 1
    for f in faces:
        f[m.shape] = m.nshape
    m.hmode[m.nshape] = 'none'
    return faces


def stone_poly(x0, y0, x1, y1, rnd, chip=0.03):
    """a laid stone: a rectangle with its four corners cut by slightly different amounts; chip <= 0: a quad whose
    corners are pulled in by up to -chip at random (2 triangles: the many setts of the cobbled runs)"""
    if chip <= 0:
        j = -chip
        return [(x0 + rnd.uniform(0, j), y0 + rnd.uniform(0, j)), (x1 - rnd.uniform(0, j), y0 + rnd.uniform(0, j)),
                (x1 - rnd.uniform(0, j), y1 - rnd.uniform(0, j)), (x0 + rnd.uniform(0, j), y1 - rnd.uniform(0, j))]
    out = []
    for (cx, cy, dx, dy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1)):
        a, b = chip * rnd.uniform(0.4, 1.3), chip * rnd.uniform(0.4, 1.3)
        if dx * dy > 0:
            out += [(cx, cy + dy * b), (cx + dx * a, cy)]
        else:
            out += [(cx + dx * a, cy), (cx, cy + dy * b)]
    # keep a counter-clockwise order (corners walk ccw; each corner's two points ordered along that walk)
    return S1.ccw(out)


def pebble(x, y, r, rnd, n=7, sy=0.8):
    return [(x + math.cos(i * 2 * math.pi / n + rnd.uniform(-0.2, 0.2)) * r * rnd.uniform(0.8, 1.1),
             y + math.sin(i * 2 * math.pi / n + rnd.uniform(-0.2, 0.2)) * r * sy * rnd.uniform(0.8, 1.1)) for i in range(n)]


def free_spot(rnd, placed, r, box=(-0.42, 0.42, -0.42, 0.42), tries=40, keep=None):
    for _ in range(tries):
        x, y = rnd.uniform(box[0], box[1]), rnd.uniform(box[2], box[3])
        if keep and not keep(x, y):
            continue
        if all((x - a) ** 2 + (y - b) ** 2 > (r + rb + 0.02) ** 2 for (a, b, rb) in placed):
            placed.append((x, y, r))
            return x, y
    return None


# ---------------------------------------------------------------------------------------------- worn paving


def sett_courses(rnd, rows=3, gap=0.035, skip=()):
    """the setts of a 1 m cobble tile laid in 3 courses, the middle course offset by half a sett (so a run of tiles
    reads as courses, not as a grid of squares); the sand shows in the joints. Returns [(poly, (row, k))]."""
    out = []
    h = 1.0 / rows
    for i in range(rows):
        y0, y1 = -0.5 + i * h + gap / 2, -0.5 + (i + 1) * h - gap / 2
        xs = [-0.5, -1.0 / 6, 1.0 / 6, 0.5] if i % 2 == 0 else [-0.5, -1.0 / 3, 0.0, 1.0 / 3, 0.5]
        for k in range(len(xs) - 1):
            if (i, k) in skip:
                continue
            out.append((stone_poly(xs[k] + gap / 2, y0, xs[k + 1] - gap / 2, y1, rnd, chip=-0.018), (i, k)))
    return out


def cobble_tile(C, name, seed, skip=(), loose=0):
    """1 m of cobbles (setts in sand); `skip` setts are gone (the sand path wearing in), `loose` stones lie there"""
    m = C.PM(C.pal)
    rnd = random.Random(seed)
    tones = ('cobble', 'cobbleL', 'cobbleD', 'cobble', 'stone', 'cobbleL')
    flats(m, [(p, rnd.choice(tones)) for p, _ in sett_courses(rnd, skip=skip)], H0)
    if loose:
        gone = []
        for (i, k) in skip:
            xs = [-0.5, -1.0 / 6, 1.0 / 6, 0.5] if i % 2 == 0 else [-0.5, -1.0 / 3, 0.0, 1.0 / 3, 0.5]
            gone.append((xs[k] + 0.06, xs[k + 1] - 0.06, -0.5 + i / 3 + 0.06, -0.5 + (i + 1) / 3 - 0.06))
        placed, peb = [], []
        for _ in range(loose * 4):
            s = free_spot(rnd, placed, rnd.uniform(0.04, 0.07), rnd.choice(gone))
            if s and len(peb) < loose:
                peb.append((pebble(s[0], s[1], placed[-1][2], rnd), rnd.choice(('cobbleD', 'cobble', 'stoneD'))))
        flats(m, peb, H0 - 0.004)
    C.make(name, m, hull=0)


def flag_tile(C, name, seed, split='x', drop=(), crack=False):
    """1 m of flagstones: two slabs side by side (split along x or y) with a mortar joint; `drop` slabs are broken
    out (sand shows, a shard or two left), `crack` draws a crack across one"""
    m = C.PM(C.pal)
    rnd = random.Random(seed)
    g = 0.015
    halves = [(-0.5 + g, -0.5 + g, -g, 0.5 - g), (g, -0.5 + g, 0.5 - g, 0.5 - g)] if split == 'x' else \
        [(-0.5 + g, -0.5 + g, 0.5 - g, -g), (-0.5 + g, g, 0.5 - g, 0.5 - g)]
    tones = ('flag', 'flagL', 'stoneL', 'flag')
    polys = []
    for i, (x0, y0, x1, y1) in enumerate(halves):
        if i in drop:
            for k in range(2):     # shards left in the bed
                cx, cy = x0 + (x1 - x0) * (0.25 + 0.5 * k), y0 + (y1 - y0) * (0.3 + 0.4 * k)
                polys.append((pebble(cx, cy, 0.09 + 0.03 * k, rnd, n=6), 'stoneD'))
            continue
        polys.append((stone_poly(x0, y0, x1, y1, rnd, chip=-0.012), rnd.choice(tones)))
    flats(m, polys, H0)
    if crack:
        x0, y0, x1, y1 = halves[0]
        cx = (x0 + x1) / 2
        flats(m, [([(cx - 0.12, y0 + 0.04), (cx - 0.02, (y0 + y1) / 2), (cx + 0.09, y1 - 0.04), (cx + 0.06, y1 - 0.04), (cx - 0.04, (y0 + y1) / 2),
                    (cx - 0.15, y0 + 0.04)], 'mortar')], H0 + 0.0035)
    C.make(name, m, hull=0)


def build_worn(C):
    """the kit's cobbles and flags (Cobble / CobbleB / Flag / FlagB, laid alternately by the theme) and their worn
    and cracked variants"""
    cobble_tile(C, 'Cobble', 11)
    cobble_tile(C, 'CobbleB', 12)
    cobble_tile(C, 'CobbleWornA', 13, skip={(0, 0), (0, 1), (1, 0), (1, 1)}, loose=2)
    cobble_tile(C, 'CobbleWornB', 14, skip={(2, 2), (1, 3)}, loose=1)
    flag_tile(C, 'Flag', 15, split='x')
    flag_tile(C, 'FlagB', 16, split='y')
    flag_tile(C, 'FlagWorn', 17, split='x', drop=(1,))
    flag_tile(C, 'FlagCrack', 18, split='y', crack=True)


def build_bigflags(C):
    """2 x 2 tile of big flagstones laid in courses (0.5 m rows, staggered joints) on a mortar bed"""
    for name, seed in (('FlagBigA', 21), ('FlagBigB', 22)):
        m = C.PM(C.pal)
        rnd = random.Random(seed)
        flats(m, [([(-1, -1), (1, -1), (1, 1), (-1, 1)], 'mortar')], 0.008)
        polys, cracks = [], []
        for row in range(4):
            y0, y1 = -1 + row * 0.5 + 0.014, -1 + (row + 1) * 0.5 - 0.014
            x = -1.0 + 0.014
            first = rnd.uniform(0.3, 0.7)
            while x < 0.98:
                L = first if x < -0.95 else rnd.uniform(0.5, 0.95)
                x1 = min(0.986, x + L)
                if 0.986 - x1 < 0.2:
                    x1 = 0.986
                c = rnd.choice(('flag', 'flagL', 'stoneL', 'flag', 'cobbleL', 'stone'))
                polys.append((stone_poly(x, y0, x1, y1, rnd, chip=-0.015), c))
                if rnd.random() < 0.22 and x1 - x > 0.4:
                    cx = rnd.uniform(x + 0.1, x1 - 0.1)
                    cracks.append(([(cx - 0.01, y0 + 0.03), (cx + 0.03, (y0 + y1) / 2), (cx + 0.07, y1 - 0.03), (cx + 0.05, y1 - 0.03),
                                    (cx + 0.01, (y0 + y1) / 2), (cx - 0.03, y0 + 0.03)], 'mortar'))
                x = x1 + 0.028
        flats(m, polys, 0.014)
        flats(m, cracks, 0.0175)
        C.make(name, m, hull=0)


def build_inlay(C):
    """4 x 4 inlay let into the flagstones before the keep: a ring of dark setts round a gilt-edged disc with the
    garrison's colours quartered by a ring (no cross: the quarters are rounded lobes)"""
    m = C.PM(C.pal)
    rnd = random.Random(31)
    flats(m, [(S1.circle(0, 0, 1.92, 28), 'mortar')], 0.008)
    ring = []
    for i in range(24):                          # outer ring of setts
        a0, a1 = (i + 0.08) / 24 * 2 * math.pi, (i + 0.92) / 24 * 2 * math.pi
        ring.append(([(math.cos(a) * r, math.sin(a) * r) for (a, r) in ((a0, 1.42), (a1, 1.42), (a1, 1.88), (a0, 1.88))],
                     'stoneD' if i % 2 else 'stoneDD'))
    flats(m, ring, 0.014)
    flats(m, [(S1.circle(0, 0, 1.36, 28), 'stoneL')], 0.014)
    flats(m, [(S1.circle(0, 0, 1.02, 24), 'gold')], 0.0175)
    flats(m, [(S1.circle(0, 0, 0.94, 24), 'stone')], 0.021)
    lobes = []
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        lobes.append((S1.circle(math.cos(a) * 0.48, math.sin(a) * 0.48, 0.34, 14), 'bannerR' if k % 2 else 'bannerB'))
    flats(m, lobes, 0.0245)
    flats(m, [(S1.circle(0, 0, 0.2, 12), 'gold')], 0.028)
    C.make('Inlay', m, hull=0)


def build_gutter(C):
    """1 m of stone gutter along X: a dark channel between two kerbs of setts; the B tile has an iron grate"""
    for name, grate in (('Gutter', False), ('GutterGrate', True)):
        m = C.PM(C.pal)
        rnd = random.Random(41 + grate)
        flats(m, [([(-0.5, -0.13), (0.5, -0.13), (0.5, 0.13), (-0.5, 0.13)], 'stoneDD')], 0.007)
        setts = []
        for sy in (-1, 1):
            x = -0.5 + 0.008
            while x < 0.49:
                x1 = min(0.492, x + rnd.uniform(0.22, 0.3))
                y0, y1 = sorted((sy * 0.145, sy * 0.3))
                setts.append((stone_poly(x, y0, x1, y1, rnd, chip=0.025), rnd.choice(('stoneD', 'cobbleD', 'stone'))))
                x = x1 + 0.016
        flats(m, setts, 0.016)
        cob = []
        for sy in (-1, 1):
            for k in range(4):
                y0, y1 = sorted((sy * 0.31, sy * 0.496))
                cob.append((stone_poly(-0.496 + k * 0.25, y0, -0.258 + k * 0.25, y1, rnd, chip=-0.015), ('cobble', 'cobbleL', 'cobbleD', 'cobble')[(k + (sy > 0)) % 4]))
        flats(m, cob, H0)
        if grate:
            bars = [([(-0.21, -0.12), (0.21, -0.12), (0.21, 0.12), (-0.21, 0.12)], 'iron')]
            flats(m, bars, 0.010)
            flats(m, [([(-0.17 + k * 0.07, -0.1), (-0.14 + k * 0.07, -0.1), (-0.14 + k * 0.07, 0.1), (-0.17 + k * 0.07, 0.1)], 'ink')
                      for k in range(5)], 0.0135)
        C.make(name, m, hull=0)


def build_drifts(C):
    """loose straw (by the hay and the stables) and stone chips (by the rubble), 1 m tiles over sand or paving"""
    for name, seed in (('StrawA', 51), ('StrawB', 52)):
        m = C.PM(C.pal)
        rnd = random.Random(seed)
        lay = [[], [], []]
        for i in range(18):
            x, y = rnd.uniform(-0.38, 0.38), rnd.uniform(-0.38, 0.38)
            a, L, w = rnd.uniform(0, math.pi), rnd.uniform(0.14, 0.32), rnd.uniform(0.012, 0.022)
            ca, sa = math.cos(a), math.sin(a)
            q = [(x - ca * L / 2 - sa * w, y - sa * L / 2 + ca * w), (x + ca * L / 2 - sa * w, y + sa * L / 2 + ca * w),
                 (x + ca * L / 2 + sa * w, y + sa * L / 2 - ca * w), (x - ca * L / 2 + sa * w, y - sa * L / 2 - ca * w)]
            lay[i % 3].append((q, 'hayD' if i % 4 == 0 else 'hay'))
        for k, polys in enumerate(lay):
            flats(m, polys, 0.018 + 0.0035 * k)
        P = C.pen(m)
        for k in range(2):                       # two little heaps
            S1.lumpy(P, rnd, (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), 0.02), rnd.uniform(0.09, 0.13), 'hay', n=12,
                     squash=(1.3, 1.0, 0.35), z_floor=0.0, ink=False)
        C.make(name, m, hull=0)
    for name, seed in (('ChipsA', 61), ('ChipsB', 62)):
        m = C.PM(C.pal)
        rnd = random.Random(seed)
        flats(m, [(pebble(rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1), 0.34, rnd, n=10, sy=0.85), 'stoneL')], 0.0215)   # dust
        P = C.pen(m)
        placed = []
        for _ in range(9):
            r = rnd.uniform(0.04, 0.11)
            s = free_spot(rnd, placed, r, (-0.4, 0.4, -0.4, 0.4))
            if s:
                S1.lumpy(P, rnd, (s[0], s[1], r * 0.25), r, rnd.choice(('stone', 'stoneL', 'stoneD', 'cobbleD')), n=10,
                         squash=(1.0, 0.85, 0.55), jag=0.25, z_floor=0.0, ink=False)
        C.make(name, m, hull=0)


# ---------------------------------------------------------------------------------------------- the smithy
def anvil_body(P, x, y, z, s=1.0):
    """a smith's anvil (horn toward -X) from hulls: the foot, the waist, the body with its face, the horn, the heel"""
    k = s
    S1.cbox(P, (x, y, z + 0.06 * k), (0.34 * k, 0.26 * k, 0.12 * k), 'iron', ch=0.02)
    P.hull([(x + sx * 0.1 * k, y + sy * 0.08 * k, z + zz * k) for sx in (-1, 1) for sy in (-1, 1) for zz in (0.12, 0.24)] +
           [(x + sx * 0.07 * k, y + sy * 0.06 * k, z + 0.18 * k) for sx in (-1, 1) for sy in (-1, 1)], 'iron')
    S1.cbox(P, (x + 0.03 * k, y, z + 0.29 * k), (0.36 * k, 0.15 * k, 0.1 * k), 'iron', ch=0.012, top='ironL')
    P.hull([(x - 0.15 * k, y + sy * 0.07 * k, z + zz * k) for sy in (-1, 1) for zz in (0.24, 0.34)] +
           [(x - 0.38 * k, y, z + 0.32 * k), (x - 0.37 * k, y, z + 0.3 * k)], lambda f: 'ironL' if f.normal.z > 0.6 else 'iron')
    P.hull([(x + 0.21 * k, y + sy * 0.065 * k, z + zz * k) for sy in (-1, 1) for zz in (0.25, 0.34)] +
           [(x + 0.3 * k, y + sy * 0.05 * k, z + zz * k) for sy in (-1, 1) for zz in (0.29, 0.34)], 'iron')


def hammer(P, a, b, head=0.11):
    S1.log(P, a, b, 0.016, 'woodL', seg=6, ink=False)
    d = (Vector(b) - Vector(a)).normalized()
    side = d.cross(Vector((0, 0, 1)))
    if side.length < 1e-3:
        side = Vector((1, 0, 0))
    side.normalize()
    c = Vector(b)
    S1.log(P, tuple(c - side * head * 0.5), tuple(c + side * head * 0.5), 0.028, 'iron', seg=6, ink=False)


def build_smithy(C):
    # ---- anvil on its stump, a hammer resting on the face, tongs leaning on the stump
    m = C.PM(C.pal)
    P = C.pen(m)
    rnd = random.Random(71)
    US.rough(m.cy((0, 0, 0), 0.25, 0.27, 0.52, 'woodD', seg=10), (0, 0, 0.26), rnd, 0.05, z_min=0.0)
    m.cy((0, 0, 0.515), 0.235, 0.235, 0.012, 'woodL', seg=10, hull='none')
    for k in range(3):                            # rings in the cut top
        flats(m, [(S1.circle(0, 0, 0.18 - k * 0.055, 10), 'wood' if k % 2 == 0 else 'woodL')], 0.5305 + 0.0035 * k)
    anvil_body(P, 0.0, 0.0, 0.53)
    hammer(P, (0.18, -0.2, 0.88), (-0.02, 0.02, 0.9))
    S1.log(P, (0.2, -0.24, 0.0), (0.12, -0.19, 0.62), 0.012, 'iron', seg=5, ink=False)
    S1.log(P, (0.25, -0.2, 0.0), (0.15, -0.16, 0.62), 0.012, 'iron', seg=5, ink=False)
    for (x, y) in ((-0.32, 0.26), (0.3, 0.3)):    # scale and offcuts on the ground
        S1.lumpy(P, rnd, (x, y, 0.01), 0.05, 'ironL', n=8, squash=(1.4, 1.0, 0.3), z_floor=0.0, ink=False)
    obj = C.make('Anvil', m)
    C.col_box(obj, 0, -0.38, 0.32, -0.28, 0.28, 0, 0.9)

    # ---- quench tub: half a barrel of water, hoops, tongs and a bar standing in it
    m = C.PM(C.pal)
    P = C.pen(m)
    m.cy((0, 0, 0), 0.36, 0.396, 0.5, 'wood', seg=12)
    m.cy((0, 0, 0.5), 0.396, 0.4, 0.06, 'wood', seg=12, caps=False)                 # the rim standing over the water
    for z in (0.08, 0.42):
        r = 0.36 + 0.04 * z / 0.56 + 0.012
        m.cy((0, 0, z), r, r + 0.003, 0.05, 'iron', seg=12, hull='none', caps=False)
    flats(m, [(S1.circle(0, 0, 0.37, 12), 'water')], 0.5035)
    for k in range(6):                            # staves' joints
        a = k * math.pi / 3 + 0.2
        m.bm_((math.cos(a) * 0.372, math.sin(a) * 0.372, 0.02), (math.cos(a) * 0.395, math.sin(a) * 0.395, 0.54), 0.012, 'woodD', hull='none')
    S1.log(P, (0.08, -0.05, 0.3), (0.22, 0.1, 1.02), 0.013, 'iron', seg=5, ink=False)
    S1.log(P, (0.12, -0.08, 0.3), (0.28, 0.06, 1.0), 0.013, 'iron', seg=5, ink=False)
    S1.log(P, (-0.14, 0.04, 0.3), (-0.3, 0.12, 0.96), 0.018, 'ironL', seg=5, ink=False)
    obj = C.make('Quench', m)
    C.col_box(obj, 0, -0.42, 0.42, -0.42, 0.42, 0, 0.6)

    # ---- forge [3, 2]: the stone hearth (front -Y), its hood and chimney, bellows on the east end, a coal bin west
    m = C.PM(C.pal)
    P = C.pen(m)
    rnd = random.Random(73)
    S1.cbox(P, (0.0, 0.15, 0.42), (2.0, 1.3, 0.84), 'stone', ch=0.04)
    for z in (0.28, 0.56):                        # course lines and a few proud blocks on the front
        m.bx(-0.99, 0.99, -0.505, -0.497, z, z + 0.018, 'mortar', hull='none', cull='tbklr')
    for (x0, z0) in ((-0.8, 0.06), (-0.1, 0.32), (0.5, 0.06), (0.3, 0.6)):
        m.bx(x0, x0 + 0.34, -0.506, -0.494, z0, z0 + 0.2, 'stoneL', hull='none', cull='k')
    S1.cbox(P, (0.0, 0.15, 0.87), (2.06, 1.36, 0.07), 'stoneL', ch=0.02)      # hearth top
    S1.cbox(P, (0.0, 0.2, 0.93), (1.3, 0.8, 0.06), 'iron', ch=0.015)          # the fire pan
    for i in range(9):                            # the coal bed, glowing at the heart
        x, y = rnd.uniform(-0.5, 0.5), rnd.uniform(-0.12, 0.5)
        c = 'fire' if abs(x) < 0.25 and i % 3 else ('ink' if i % 2 else 'iron')
        S1.lumpy(P, rnd, (x, y, 0.97), rnd.uniform(0.07, 0.12), c, n=9, squash=(1.2, 1.0, 0.5), z_floor=0.955 + 0.003 * i, ink=False)
    S1.lumpy(P, rnd, (0.0, 0.22, 1.0), 0.1, 'fireY', n=9, squash=(1.3, 1.0, 0.45), z_floor=0.9865, ink=False)
    for sx in (-1, 1):                            # corbelled piers carrying the hood
        S1.cbox(P, (sx * 0.88, 0.62, 1.35), (0.24, 0.24, 0.9), 'stoneD', ch=0.03)
    P.hull([(sx * 1.0, sy, 1.8) for sx in (-1, 1) for sy in (-0.3, 0.8)] + [(sx * 0.42, sy, 2.75) for sx in (-1, 1) for sy in (0.1, 0.72)],
           lambda f: 'plaster' if f.normal.y < -0.3 else 'stone')
    m.bx(-1.04, 1.04, -0.36, 0.84, 1.72, 1.82, 'woodD')                       # the hood's timber lintel
    S1.cbox(P, (0.0, 0.42, 3.25), (0.8, 0.6, 1.0), 'stone', ch=0.03)            # chimney stack
    S1.cbox(P, (0.0, 0.42, 3.8), (0.9, 0.7, 0.1), 'stoneL', ch=0.02)
    # tools on a bar along the lintel: tongs, a fuller, a rake
    for k, x in enumerate((-0.7, -0.45, 0.45, 0.7)):
        S1.log(P, (x, -0.4, 1.7), (x + 0.02 * (k - 1.5), -0.42, 1.18), 0.012, 'iron', seg=5, ink=False)
        m.bx(x - 0.03, x + 0.03, -0.43, -0.39, 1.12, 1.18, 'iron', hull='none')
    # bellows on the east end: a leather wedge between two boards, a nozzle into the hearth, the lever post
    for z, c in ((0.58, 'woodL'), (0.92, 'woodL')):
        m.bx(1.08, 1.46, -0.3, 0.6, z, z + 0.04, c)
    P.hull([(1.1, y, 0.62) for y in (-0.28, 0.58)] + [(1.44, y, 0.62) for y in (-0.28, 0.58)] +
           [(1.12, 0.56, 0.9), (1.42, 0.56, 0.9), (1.12, -0.1, 0.78), (1.42, -0.1, 0.78)], 'leather')
    S1.log(P, (1.27, 0.6, 0.75), (1.0, 0.5, 0.88), 0.04, 'iron', seg=6, ink=False)
    S1.cbox(P, (1.27, 0.15, 0.29), (0.3, 0.7, 0.58), 'woodD', ch=0.02)
    S1.log(P, (1.4, 0.7, 0.0), (1.4, 0.7, 1.5), 0.05, 'wood', seg=6)
    S1.log(P, (1.4, 0.7, 1.45), (1.32, -0.35, 1.05), 0.03, 'woodL', seg=6, ink=False)
    # coal bin on the west end, heaped
    m.bx(-1.48, -1.06, -0.4, 0.3, 0.0, 0.42, 'woodD')
    m.bx(-1.44, -1.1, -0.36, 0.26, 0.42, 0.425, 'ink', hull='none')
    for i in range(5):
        S1.lumpy(P, rnd, (rnd.uniform(-1.4, -1.15), rnd.uniform(-0.3, 0.2), 0.44), rnd.uniform(0.06, 0.1), 'ink' if i % 2 else 'iron', n=8,
                 squash=(1.2, 1.0, 0.6), z_floor=0.43 + 0.003 * i, ink=False)
    S1.log(P, (-1.2, -0.3, 0.45), (-1.38, -0.62, 1.05), 0.016, 'woodL', seg=5, ink=False)           # the shovel
    S1.cbox(P, (-1.17, -0.27, 0.44), (0.16, 0.2, 0.03), 'iron', ch=0.008, rot=(0, 0, 20), ink=False)
    obj = C.make('Forge', m)
    C.col_box(obj, 0, -1.04, 1.04, -0.52, 0.84, 0, 1.0)
    C.col_box(obj, 1, 1.04, 1.5, -0.32, 0.78, 0, 1.0)
    C.col_box(obj, 2, -1.5, -1.04, -0.42, 0.32, 0, 0.5)


def build_weapon_rack(C):
    """[2, 1] along X, front -Y: a plank back on two posts with feet, a trough at its foot; spears and bills stand in
    the trough leaning on the planks, round shields and a pair of axes hang on pegs (the back hides any bar)"""
    for name, seed, flip in (('WeaponRackA', 81, False), ('WeaponRackB', 82, True)):
        m = C.PM(C.pal)
        P = C.pen(m)
        rnd = random.Random(seed)
        for sx in (-1, 1):
            S1.cbox(P, (sx * 0.88, 0.22, 0.8), (0.1, 0.1, 1.6), 'woodD', ch=0.015)
            S1.cbox(P, (sx * 0.88, 0.1, 0.04), (0.14, 0.6, 0.08), 'woodD', ch=0.015)
        for k in range(5):                        # the plank back
            z0 = 0.22 + k * 0.27
            m.bx(-0.83, 0.83, 0.25, 0.29, z0, z0 + 0.25, ('wood', 'woodL', 'wood', 'woodL', 'wood')[k], hull='noside')
        S1.cbox(P, (0.0, 0.27, 1.62), (1.86, 0.09, 0.06), 'woodD', ch=0.015)
        m.bx(-0.82, 0.82, -0.12, 0.24, 0.0, 0.22, 'woodL')                    # the trough
        m.bx(-0.79, 0.79, -0.09, 0.21, 0.22, 0.225, 'woodD', hull='none')
        xs = (-0.7, -0.5) if not flip else (-0.7, 0.0, 0.7)
        shields = ((0.0, 'bannerR', 'gold'),) if not flip else ((-0.36, 'bannerB', 'canvas'), (0.36, 'woodL', 'bannerR'))
        axes = (0.44, 0.68) if not flip else ()
        for i, x in enumerate(xs):                # spears and bills leaning on the planks
            tip = (x + rnd.uniform(-0.05, 0.05), 0.18, 1.95 + rnd.uniform(-0.1, 0.12))
            S1.log(P, (x, 0.06, 0.2), tip, 0.02, 'woodD', seg=6, ink=False)
            if i % 2 == 0:
                P.hull([(tip[0], tip[1], tip[2] + 0.22), (tip[0] - 0.035, tip[1], tip[2]), (tip[0] + 0.035, tip[1], tip[2]),
                        (tip[0], tip[1] - 0.012, tip[2] + 0.02), (tip[0], tip[1] + 0.012, tip[2] + 0.02)], 'ironL', ink=False)
            else:                                 # a bill: a hooked blade on one side only
                P.hull([(tip[0], tip[1], tip[2] - 0.05), (tip[0], tip[1], tip[2] + 0.18), (tip[0] + 0.15, tip[1], tip[2] + 0.02),
                        (tip[0] + 0.12, tip[1], tip[2] - 0.1), (tip[0] + 0.04, tip[1] - 0.012, tip[2]), (tip[0] + 0.04, tip[1] + 0.012, tip[2])],
                       'ironL', ink=False)
        for (x, c, c2) in shields:                # round shields hung on the planks (rim, painted ring, iron boss)
            m.cy((x, 0.25, 1.05), 0.27, 0.27, 0.045, c, seg=14, rot=(90, 0, 0))
            m.cy((x, 0.205, 1.05), 0.272, 0.272, 0.012, 'iron', seg=14, rot=(90, 0, 0), hull='none', caps=False)
            m.cy((x, 0.205, 1.05), 0.17, 0.17, 0.004, c2, seg=12, rot=(90, 0, 0), hull='none')
            m.cy((x, 0.201, 1.05), 0.07, 0.045, 0.05, 'ironL', seg=8, rot=(90, 0, 0), hull='none')
        for k, x in enumerate(axes):              # a pair of axes on pegs
            S1.log(P, (x, 0.2, 0.62), (x + 0.02, 0.2, 1.22), 0.018, 'woodL', seg=6, ink=False)
            sg = 1 if k else -1
            P.hull([(x, 0.2, 1.08), (x, 0.2, 1.22), (x - 0.16 * sg, 0.2, 1.26), (x - 0.17 * sg, 0.2, 1.02),
                    (x, 0.185, 1.15), (x, 0.215, 1.15)], 'ironL', ink=False)
            m.bx(x - 0.015, x + 0.015, 0.18, 0.25, 1.24, 1.27, 'woodD', hull='none')
        obj = C.make(name, m)
        C.col_box(obj, 0, -0.95, 0.95, -0.14, 0.4, 0, 1.6)


# ---------------------------------------------------------------------------------------------- the herb beds
def build_herbs(C):
    """[3, 1] raised beds: A boards on corner stakes with rows of cabbage, leeks and flowering herbs; B a wattle edge
    with sprawling herb clumps, a watering can and a hand tool"""
    for name, seed, wattle in (('HerbBedA', 91, False), ('HerbBedB', 92, True)):
        m = C.PM(C.pal)
        P = C.pen(m)
        rnd = random.Random(seed)
        if not wattle:
            for sy in (-1, 1):
                y0, y1 = sorted((sy * 0.4, sy * 0.45))
                m.bx(-1.42, 1.42, y0, y1, 0.0, 0.3, 'woodL')
            for sx in (-1, 1):
                x0, x1 = sorted((sx * 1.37, sx * 1.42))
                m.bx(x0, x1, -0.4, 0.4, 0.0, 0.3, 'woodL')
            for sx in (-1, 0, 1):
                for sy in (-1, 1):
                    S1.cbox(P, (sx * 1.38, sy * 0.44, 0.19), (0.07, 0.07, 0.38), 'woodD', ch=0.01)
        else:
            for k in range(12):                   # stakes round the edge
                t = k / 12
                x, y = (-1.4 + t * 2.8 * 2, -0.42) if t < 0.5 else (1.4 - (t - 0.5) * 2.8 * 2, 0.42)
                S1.log(P, (x, y, 0.0), (x, y, 0.36), 0.025, 'woodD', seg=5, ink=False)
            for sy in (-1, 1):
                for z in (0.08, 0.17, 0.26):      # woven rods
                    m.bm_((-1.42, sy * 0.43, z), (1.42, sy * 0.43, z + 0.02), 0.05, 'woodL' if z != 0.17 else 'wood', hull='full')
            for sx in (-1, 1):
                for z in (0.08, 0.17, 0.26):
                    m.bm_((sx * 1.43, -0.43, z + 0.045), (sx * 1.43, 0.43, z + 0.065), 0.05, 'woodL' if z != 0.17 else 'wood')
        m.bx(-1.37, 1.37, -0.4, 0.4, 0.0, 0.25, 'earthD', hull='none', cull='b')
        if not wattle:
            for i in range(4):                    # cabbages
                x = -1.15 + i * 0.32
                S1.lumpy(P, rnd, (x, -0.17, 0.3), 0.12, 'cabbage', n=12, squash=(1, 1, 0.7), z_floor=0.25)
                S1.lumpy(P, rnd, (x + 0.02, -0.17, 0.36), 0.07, 'leaf', n=8, squash=(1, 1, 0.6), ink=False)
            for i in range(6):                    # leeks: upright fans
                x = -1.2 + i * 0.2
                for a in (-0.25, 0.0, 0.25):
                    S1.log(P, (x, 0.18, 0.25), (x + a * 0.25, 0.18 + a * 0.1, 0.62), 0.016, 'leafD' if a else 'leaf', seg=4, ink=False)
            dots = []
            for i in range(5):                    # flowering herbs in the east end
                x, y = 0.3 + i * 0.22, (-0.2, 0.15, -0.1, 0.22, -0.18)[i]
                S1.lumpy(P, rnd, (x, y, 0.32), rnd.uniform(0.1, 0.14), 'leafD', n=12, squash=(1, 1, 0.8), z_floor=0.253 + 0.003 * i)
                for k in range(3):
                    s = free_spot(rnd, dots, 0.03, (x - 0.08, x + 0.08, y - 0.08, y + 0.08))
                    if s:
                        m.sp((s[0], s[1], 0.43 + 0.017 * k), 0.025, 'clothP' if i % 2 else 'gold', seg=(5, 3), hull='none')
        else:
            for i in range(7):                    # sprawling herb clumps
                x, y = -1.15 + i * 0.38 + rnd.uniform(-0.05, 0.05), rnd.uniform(-0.15, 0.15)
                S1.lumpy(P, rnd, (x, y, 0.32), rnd.uniform(0.15, 0.2), ('leaf', 'leafD', 'grassD')[i % 3], n=14, squash=(1.1, 1, 0.65), z_floor=0.253 + 0.003 * i)
                if i % 2:
                    dots = []
                    for k in range(3):
                        s = free_spot(rnd, dots, 0.028, (x - 0.1, x + 0.1, y - 0.1, y + 0.1))
                        if s:
                            m.sp((s[0], s[1], 0.45 + 0.015 * k), 0.022, 'canvas' if i % 4 == 1 else 'clothP', seg=(5, 3), hull='none')
            # a watering can on the soil and a dibber stuck in
            m.cy((1.15, 0.22, 0.25), 0.1, 0.09, 0.2, 'ironL', seg=8)
            S1.log(P, (1.08, 0.22, 0.35), (0.86, 0.18, 0.5), 0.015, 'ironL', seg=5, ink=False)
            S1.log(P, (-1.0, 0.3, 0.2), (-0.96, 0.26, 0.5), 0.016, 'woodL', seg=5, ink=False)
        obj = C.make(name, m)
        C.col_box(obj, 0, -1.45, 1.45, -0.46, 0.46, 0, 0.4)


# ---------------------------------------------------------------------------------------------- battle damage
def build_rubble(C):
    """[2, 2] fallen masonry: A ashlar blocks tumbled from the parapet with a broken merlon and chips; B a burnt
    hoarding beam across a heap of blocks, scorched"""
    for name, seed, beam in (('RubbleA', 101, False), ('RubbleB', 102, True)):
        m = C.PM(C.pal)
        P = C.pen(m)
        rnd = random.Random(seed)
        blocks = ((-0.45, -0.3, 0.0, (0.62, 0.42, 0.38), (0, 0, 18)), (0.35, -0.4, 0.0, (0.55, 0.38, 0.36), (0, 8, -25)),
                  (0.1, 0.35, 0.0, (0.7, 0.44, 0.4), (6, 0, 40)), (-0.15, 0.0, 0.38, (0.52, 0.36, 0.34), (12, -18, 70)),
                  (-0.6, 0.5, 0.0, (0.4, 0.32, 0.3), (0, 0, -10)))
        for i, (x, y, z, s, rot) in enumerate(blocks):
            c = ('stone', 'stoneL', 'stoneD', 'stone', 'stoneL')[i]
            S1.cbox(P, (x, y, z + s[2] / 2 - 0.02), s, c, ch=0.04 + rnd.uniform(0, 0.03), rot=rot)
        if not beam:                              # a broken merlon with its coping
            S1.cbox(P, (0.55, 0.45, 0.32), (0.62, 0.5, 0.64), 'stone', ch=0.05, rot=(-14, 0, 60))
            S1.cbox(P, (0.62, 0.5, 0.68), (0.66, 0.56, 0.08), 'stoneL', ch=0.02, rot=(-14, 0, 60))
        else:                                     # a charred hoarding beam and planks
            S1.log(P, (-0.95, -0.7, 0.08), (0.9, 0.75, 0.62), 0.11, 'woodD', end='ink', seg=8, rnd=rnd, wob=0.06)
            for k in range(2):
                S1.cbox(P, (0.5 - k * 0.5, -0.55 + k * 0.15, 0.06 + k * 0.03), (0.9, 0.18, 0.04), 'woodD' if k else 'wood', ch=0.01,
                        rot=(0, 4 * k, 30 + k * 25))
        for i in range(10):                       # chips round the foot
            x, y = rnd.uniform(-0.9, 0.9), rnd.uniform(-0.9, 0.9)
            r = rnd.uniform(0.05, 0.12)
            S1.lumpy(P, rnd, (x, y, r * 0.2), r, rnd.choice(('stone', 'stoneD', 'stoneL')), n=10, squash=(1, 0.8, 0.55), jag=0.25,
                     z_floor=0.0, ink=r > 0.09)
        obj = C.make(name, m)
        C.col_box(obj, 0, -0.85, 0.85, -0.7, 0.75, 0, 0.75)


# ---------------------------------------------------------------------------------------------- siege supplies
def arrow_sheaf(P, m, x, y, z, n=9):
    """a bundle of arrows standing, tied at the waist, fletching up"""
    for i in range(n):
        a = i * 2.4
        r = 0.03 * math.sqrt(i)
        bx, by = x + math.cos(a) * r, y + math.sin(a) * r
        S1.log(P, (bx, by, z), (bx + math.cos(a) * r * 0.8, by + math.sin(a) * r * 0.8, z + 0.78), 0.007, 'woodL', seg=4, ink=False)
        m.bx(bx + math.cos(a) * r * 0.8 - 0.004, bx + math.cos(a) * r * 0.8 + 0.004, by - 0.02, by + 0.02, z + 0.66 + 0.003 * i, z + 0.76 + 0.003 * i,
             'canvas' if i % 3 else 'bannerR', hull='none')
    m.cy((x, y, z + 0.38), 0.11, 0.11, 0.05, 'rope', seg=8, hull='none', caps=False)


def build_supplies(C):
    """[2, 2] siege-supply stacks against a wall: A lashed crates, grain sacks and arrow sheaves; B barrels of pitch
    and water, a bundle of sharpened stakes, a coil of rope and a spare cart wheel leaning on them"""
    m = C.PM(C.pal)
    P = C.pen(m)
    C.crate(m, -0.45, 0.35, 0.0, 0.62)
    C.crate(m, 0.25, 0.4, 0.0, 0.56, 'wood')
    C.crate(m, -0.4, 0.38, 0.62, 0.5, 'wood')
    m.bm_((-0.78, 0.04, 0.6), (-0.78, 0.7, 0.6), 0.03, 'rope', hull='none')
    for (x, y, s) in ((0.45, -0.35, 1.0), (0.05, -0.45, 0.92)):
        c = (x, y, 1.0)
        US.sack(m.sp(c, 1.0, 'canvas', seg=(12, 7)), c, 0.25 * s, 0.205 * s, 0.5 * s)
        m.cy((x, y, 0.5 * s - 0.01), 0.07 * s, 0.03, 0.08, 'canvas', seg=6)
    arrow_sheaf(P, m, -0.6, -0.45, 0.0)
    arrow_sheaf(P, m, -0.32, -0.6, 0.0, n=7)
    S1.cbox(P, (0.25, 0.4, 0.66), (0.5, 0.48, 0.2), 'canvas', ch=0.05)        # folded canvas on the crate
    obj = C.make('SupplyA', m)
    C.col_box(obj, 0, -0.85, 0.85, -0.72, 0.75, 0, 1.1)
    m = C.PM(C.pal)
    P = C.pen(m)
    rnd = random.Random(111)
    for (x, y, c, h) in ((-0.5, 0.4, 'wood', 0.78), (0.15, 0.45, 'woodL', 0.72), (-0.15, -0.2, 'woodD', 0.66)):
        C.barrel(m, x, y, 0.0, r=0.3, h=h, c=c)
    for i in range(7):                            # sharpened stakes, tied
        y = -0.65 + i * 0.07
        S1.log(P, (0.25, y, 0.07 + (i % 2) * 0.05), (0.95, y + 0.02, 0.07 + (i % 2) * 0.05), 0.04, 'woodL', end='wood', seg=6, ink=i % 2 == 0)
        P.hull([(0.95, y + 0.02 + dy, 0.07 + (i % 2) * 0.05 + dz) for dy in (-0.033, 0.033) for dz in (-0.033, 0.033)] +
               [(1.0, y + 0.02, 0.07 + (i % 2) * 0.05)], 'woodL', ink=False)
    for x in (0.4, 0.78):
        m.bm_((x, -0.7, 0.12), (x, -0.18, 0.12), 0.05, 'rope', hull='none')
    m.cy((-0.65, -0.55, 0.0), 0.22, 0.22, 0.12, 'rope', seg=10)               # rope coil
    m.cy((-0.65, -0.55, 0.12), 0.12, 0.12, 0.004, 'woodD', seg=8, hull='none')
    old = P.push(S1.T(0.5, 0.0, 0.0) @ S1.RZ(90) @ S1.RY(10))               # spare wheel leaning on the barrels
    C.wheel_x(m, 0.0, 0.0, 0.46, 0.08)
    P.pop(old)
    obj = C.make('SupplyB', m)
    C.col_box(obj, 0, -0.82, 0.47, -0.52, 0.77, 0, 0.95)       # the barrels
    C.col_box(obj, 1, 0.04, 0.96, -0.08, 0.08, 0, 0.92)        # the wheel leaning on them (the stakes are under knee height)


# ---------------------------------------------------------------------------------------------- hay and the pell
def build_hay_and_pell(C):
    # a heaped bale: soft rounded edges, a bulging top, twine biting in, straw sticking out, a loose heap at its foot
    m = C.PM(C.pal)
    P = C.pen(m)
    rnd = random.Random(121)
    pts = []
    for (grow, z) in ((-0.03, 0.0), (0.0, 0.08), (0.01, 0.28), (0.0, 0.46), (-0.07, 0.54)):
        for (x, y) in S1.rrect(-0.44 - grow, -0.3 - grow, 0.44 + grow, 0.3 + grow, 0.09, 2):
            pts.append((x * rnd.uniform(0.98, 1.03), y * rnd.uniform(0.97, 1.04), z + (rnd.uniform(-0.015, 0.02) if z > 0 else 0)))
    P.hull(pts, lambda f: 'hay' if f.normal.z > 0.2 or abs(f.normal.y) > 0.5 else 'hayD')
    for x in (-0.2, 0.2):
        m.bx(x - 0.02, x + 0.02, -0.325, 0.325, 0.0, 0.575, 'rope', hull='none', cull='b')
    for i in range(10):                           # stalks sticking out
        a = rnd.uniform(0, 2 * math.pi)
        x, y = math.cos(a) * 0.42, math.sin(a) * 0.28
        z = rnd.uniform(0.1, 0.5)
        m.bm_((x * 0.95, y * 0.95, z), (x * 1.18, y * 1.25, z + rnd.uniform(-0.05, 0.08)), 0.012, 'hayD' if i % 2 else 'hay', hull='none')
    S1.lumpy(P, rnd, (0.32, -0.36, 0.02), 0.16, 'hay', n=12, squash=(1.4, 0.8, 0.35), z_floor=0.0, ink=False)
    obj = C.make('HayBaleB', m)
    C.col_box(obj, 0, -0.47, 0.47, -0.33, 0.33, 0, 0.56)
    # the pell: a heavy post in a timber foot, hacked by practice blows, a straw band and a battered shield
    m = C.PM(C.pal)
    P = C.pen(m)
    rnd = random.Random(122)
    S1.cbox(P, (0, 0, 0.09), (0.62, 0.62, 0.18), 'woodD', ch=0.03)
    S1.cbox(P, (0, 0, 0.9), (0.2, 0.2, 1.5), 'wood', ch=0.035)
    S1.cbox(P, (0, 0, 1.67), (0.23, 0.23, 0.05), 'woodD', ch=0.012)
    for i in range(9):                            # hack marks on the front and the sides
        z = rnd.uniform(0.6, 1.5)
        face = rnd.choice((-1, 1))
        x0 = rnd.uniform(-0.06, 0.0)
        m.bx(x0, x0 + rnd.uniform(0.04, 0.06), face * 0.1 - 0.003, face * 0.1 + 0.003, z, z + 0.012, 'woodL', hull='none')
    m.cy((0, 0, 0.95), 0.15, 0.15, 0.28, 'hay', seg=8)
    for z in (0.98, 1.18):
        m.cy((0, 0, z), 0.155, 0.155, 0.03, 'rope', seg=8, hull='none', caps=False)
    m.cy((0, -0.1, 1.38), 0.21, 0.21, 0.035, 'bannerB', seg=12, rot=(90, 0, 0))
    m.cy((0, -0.135, 1.38), 0.06, 0.04, 0.03, 'iron', seg=8, rot=(90, 0, 0), hull='none')
    obj = C.make('DummyB', m)
    C.col_box(obj, 0, -0.31, 0.31, -0.31, 0.31, 0, 1.7)


def build_ward(C, pal):
    C.pal = pal
    build_worn(C)
    build_bigflags(C)
    build_inlay(C)
    build_gutter(C)
    build_drifts(C)
    build_smithy(C)
    build_weapon_rack(C)
    build_herbs(C)
    build_rubble(C)
    build_supplies(C)
    build_hay_and_pell(C)
