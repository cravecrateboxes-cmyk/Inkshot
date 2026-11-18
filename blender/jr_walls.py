"""kit-jungleruins boundary: the estate's old garden walls (coursed rubble stone in three tones over a plinth, deep
mortar joints laid in bond, a moulded coping, moss and ferns in the joints, ivy and hanging vines, stone piers with
urn finials, corners), the gateway (stone piers and an arch with its keystone, an iron gate as the shutter), the
jungle path between the zones (trail walls: overgrown rubble with roots, ferns and a fallen urn), the exit (the
cellar doors), the stand (a sundial on its pedestal), and the backdrop rings (rainforest canopy hills, far misty
ridges)."""
import math
import random

import nm_kit as N
import upgrade_shapes_e as UE

H = 5.0              # the garden walls
COURSE = 0.7         # stone course height
XS = [-0.5, -0.46, -0.24, -0.2, 0.18, 0.22, 0.46, 0.5]   # the joint columns (and a hairline V at each seam)
STONES = ('stoneA', 'stoneB', 'stoneC')


def _zs():
    zs = [0.0, 0.42, 0.46]
    z = 0.46
    while z < H - 0.6:
        zs += [z + 0.03, z + COURSE * 0.5, z + COURSE]
        z += COURSE
    zs += [H - 0.45, H]
    return sorted(set(round(v, 4) for v in zs if v <= H))


def _d(x, z):
    """the wall's relief: a plinth, stone faces bulging between recessed bed joints, the coping band at the top"""
    if z <= 0.42:
        d = 0.12
    elif z >= H - 0.45:
        d = 0.06
    else:
        zc = (z - 0.46) % COURSE
        d = 0.0 if zc < 0.031 else (0.035 if abs(zc - COURSE * 0.5) < 0.01 else 0.015)
    if abs(abs(x) - 0.46) < 1e-6:
        d += 0.01
    return d


def _colour(seed):
    rnd = random.Random(seed)
    table = {}

    def fn(xm, zm):
        if zm < 0.42:
            return 'stoneC'
        if zm < 0.46:
            return 'mortar'
        if zm > H - 0.45:
            return 'stoneB'
        course = int((zm - 0.46) / COURSE)
        zc = (zm - 0.46) % COURSE
        if zc < 0.031:
            return 'mortar'
        col = 0 if xm < -0.22 else (1 if xm < 0.2 else 2)
        joint = (-0.24 < xm < -0.2 and course % 2 == 0) or (0.18 < xm < 0.22 and course % 2 == 1)
        if joint:
            return 'mortar'
        key = (course, col)
        if key not in table:
            r = rnd.random()
            table[key] = 'moss' if (course >= 4 and r < 0.12) else STONES[int(rnd.random() * 3)]
        return table[key]
    return fn


COPING = [(-0.56, H - 0.06), (-0.58, H - 0.05), (-0.58, H - 0.03), (-0.62, H - 0.02), (-0.63, H + 0.04), (-0.62, H + 0.1), (-0.56, H + 0.16),
          (-0.45, H + 0.21), (-0.3, H + 0.25), (0.0, H + 0.27), (0.3, H + 0.25), (0.45, H + 0.2), (0.5, H + 0.16), (0.5, H - 0.06)]


def wall_face(k, seed, lift=0.0):
    N.relief_slab(k, XS, _zs(), _d, 0.5, _colour(seed), sides=False, top=False, ink=False)
    # the coping: a moulded capstone course (one profile, continuous); `lift` raises it a few mm on the module beside a
    # corner on the east and west walls, where it crosses the north or south wall's coping
    k.prism([(y, z + lift) for y, z in COPING], -0.5, 0.5, 'stoneA', ink=True)


def wall(k, name, ao, seed, extra=None, lift=0.0):
    k.begin()
    wall_face(k, seed, lift)
    if extra:
        extra(k, random.Random(seed * 7 + 1))
    k.finish(name, ao=ao)


def _moss(k, rnd):
    """moss cushions on the coping and in the joints, a fern growing out of a joint, a creeping ivy patch"""
    for x in (-0.3, 0.15):
        N.leafy(k, rnd, (x, -0.1, H + 0.22), 0.22, ('moss', 'mossD', 'mossD'), lobes=3, n=8, flat=0.45, ink=False)
    for i in range(3):
        UE.frond(k, (-0.12 + 0.17 * i, -0.56 - 0.03 * i, 2.3 + 0.11 * i), -math.pi / 2 - 0.39 + i * 0.5, 0.7, 0.25, 0.45, 0.13, 6, 'frond2', ('frond', 'leaf3'))
    N.leafy(k, rnd, (-0.25, -0.58, 1.2), 0.28, ('leaf3', 'leaf', 'leaf2'), lobes=3, n=8, flat=0.5, ink=True)


def _vines(k, rnd):
    """a curtain of vines hanging over the coping: leafy strands (ropes with leaf clumps), a flowering creeper"""
    for i in range(4):
        x = -0.38 + i * 0.25 + rnd.uniform(-0.04, 0.04)
        L = rnd.uniform(1.6, 3.4)
        k.rope((x, -0.63, H + 0.12), (x + rnd.uniform(-0.1, 0.1), -0.58, H - L), 0.05, 0.016, 'liana', n=5, seg=5)
        for j in range(3):
            z = H - 0.2 - L * (j + 0.5) / 3
            N.leafy(k, rnd, (x + rnd.uniform(-0.05, 0.05), -0.66, z), rnd.uniform(0.14, 0.2), ('leaf3', 'leaf', 'leaf2'), lobes=2, n=7, flat=0.55,
                    ink=j == 0)
    for (x, z) in ((-0.25, H - 0.9), (0.2, H - 1.6)):
        bloom(k, x, -0.7, z, 0.1)
    N.leafy(k, rnd, (0.0, -0.42, H + 0.3), 0.4, ('leaf3', 'leaf', 'leaf2'), lobes=3, n=9, flat=0.6)


def bloom(k, x, y, z, s, rot=(90, 0, 0), seg=10):
    """one open flower facing -Y: a scalloped cup of petals (a ribbed lathe) round a yellow eye"""
    k.lathe([(0.0, 0.0), (0.25 * s, 0.05 * s), (0.9 * s, 0.3 * s), (1.0 * s, 0.42 * s), (0.7 * s, 0.4 * s), (0.2 * s, 0.12 * s), (0.0, 0.14 * s)],
            lambda i: 'bloomY' if i >= 4 else 'bloom', seg=seg, x=x, y=y, z=z, rot=rot, rib=(5, 0.35) if seg >= 10 else None, ink=False)


def _pier(k, rnd):
    """a stone pier standing proud of the wall: banded courses, a moulded cap, an urn finial with a trailing plant"""
    k.rb(-0.45, 0.45, -1.0, -0.4, 0.0, 0.5, 'stoneC', ch=0.04)
    for i in range(6):
        z = 0.5 + i * 0.7
        w = 0.4 - 0.01 * (i % 2)
        k.rb(-w, w, -0.94 + 0.01 * (i % 2), -0.42, z + 0.02, z + 0.7, STONES[(i + 1) % 3], ch=0.03)
    k.prism([(-1.08, H - 0.3), (-1.1, H - 0.26), (-1.1, H - 0.16), (-1.08, H - 0.12), (-1.04, H - 0.09), (-1.0, H - 0.04), (-0.46, H - 0.04),
             (-0.46, H - 0.3), (-0.98, H - 0.3), (-1.0, H - 0.34), (-1.04, H - 0.34), (-1.07, H - 0.32)], -0.48, 0.48, 'stoneA')
    k.rb(-0.52, 0.52, -1.04, -0.42, H - 0.04, H + 0.1, 'stoneB', ch=0.03)
    urn(k, 0.0, -0.73, H + 0.1, 0.32)
    N.leafy(k, rnd, (0.0, -0.73, H + 0.9), 0.32, ('leaf3', 'leaf', 'leaf2'), lobes=3, n=9, flat=0.6)
    k.rope((0.18, -0.95, H + 0.75), (0.25, -1.08, H - 1.2), 0.05, 0.015, 'liana', n=5, seg=5)
    k.col(-0.52, 0.52, -1.08, -0.4, 0.0, H + 0.1)


def urn(k, x, y, z, s):
    """a stone garden urn: foot, stem, bowl with a gadrooned belly (ribbed lathe), the lip"""
    k.lathe([(0.0, 0.0), (0.5 * s, 0.0), (0.5 * s, 0.12 * s), (0.25 * s, 0.22 * s), (0.22 * s, 0.5 * s), (0.6 * s, 0.7 * s), (0.85 * s, 1.1 * s),
             (0.95 * s, 1.5 * s), (0.88 * s, 1.62 * s), (0.0, 1.62 * s)], lambda i: 'stoneB' if i < 4 else 'stoneA', seg=10, x=x, y=y, z=z,
            rib=(10, 0.06))
    k.lathe([(0.9 * s, 1.5 * s), (1.0 * s, 1.56 * s), (1.0 * s, 1.68 * s), (0.88 * s, 1.7 * s)], 'stoneC', seg=10, x=x, y=y, z=z, ink=False, caps=False)
    k.cylr(x, y, z + 1.62 * s, 0.82 * s, 0.04, 'soil', seg=12, ink=False)


def corner(k, ao):
    k.begin()
    rnd = random.Random(5)
    k.rb(-0.72, 0.72, -0.72, 0.72, 0.0, 0.5, 'stoneC', ch=0.05)
    for i in range(7):
        z = 0.5 + i * 0.7
        w = 0.66 - 0.015 * (i % 2)
        k.rb(-w, w, -w, w, z + 0.02, min(H - 0.05, z + 0.7), STONES[i % 3], ch=0.04)
    k.rb(-0.74, 0.74, -0.74, 0.74, H - 0.05, H + 0.14, 'stoneA', ch=0.04)
    N.leafy(k, rnd, (0.1, -0.1, H + 0.35), 0.5, ('leaf3', 'leaf', 'leaf2'), lobes=4, n=10, flat=0.6)
    k.col(-0.72, 0.72, -0.72, 0.72, 0.0, H + 0.14)
    k.finish('Wall_Corner', ao=ao)


def walls(k, ao):
    wall(k, 'Wall_Stone', ao, 3)
    wall(k, 'Wall_StoneX', ao, 7, lift=0.006)
    wall(k, 'Wall_Stone_B', ao, 11)
    wall(k, 'Wall_Moss', ao, 17, _moss)
    wall(k, 'Wall_Vine', ao, 23, _vines)
    wall(k, 'Wall_Pier', ao, 29, _pier)
    corner(k, ao)


# ================================================================ the gateway: stone piers, the arch, an iron gate
def gate(k, ao):
    """GateFrame (half width 2.5): two rusticated piers with their caps and urns, a semicircular arch of voussoirs
    with a keystone over the 3 m opening, the rubble wall above to the coping, vines on both faces"""
    k.begin()
    rnd = random.Random(31)
    OW, OH = 1.6, 3.4
    for face in (-1, 1):
        k.push(0, 0, 0 if face < 0 else 180)
        # the wall over the arch (rubble courses), as relief between the piers
        zs = [z for z in _zs() if z >= OH + 0.6] + [OH + 0.6]
        N.relief_slab(k, [-1.6, -0.8, 0.0, 0.8, 1.6], sorted(set(zs)), lambda x, z: _d(0.0, z), 0.0, _colour(41), sides=False, top=False, ink=False)
        k.prism([p for p in COPING if p[0] <= 0.0] + [(0.0, H - 0.06)], -2.5, 2.5,
                'stoneA', ink=True)
        # the arch: voussoirs round the opening, the keystone
        n = 9
        for i in range(n):
            a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
            r0, r1 = OW, OW + 0.45
            pts = []
            for a, r in ((a0, r0), (a1, r0), (a1, r1), (a0, r1)):
                pts.append((math.cos(a) * r * (-1), OH - 0.6 + math.sin(a) * r * 0.75))
            col = 'stoneA' if i == n // 2 else STONES[i % 3]
            N.slab_poly(k, pts, -0.5 if i != n // 2 else -0.56, col, t=0.12 if i == n // 2 else 0.08, ink=True, embed=0.02)
        # the piers
        for s in (-1, 1):
            x0, x1 = sorted((s * OW, s * 2.5))
            for i in range(6):
                z = i * 0.7
                o = 0.02 * (i % 2)
                k.rb(x0 + o, x1 - o, -0.7 + o, -0.0, z + 0.01, z + 0.7, STONES[(i + (s > 0)) % 3], ch=0.04, seg=1)
            k.rb(x0 - 0.06, x1 + 0.06, -0.78, 0.0, H - 0.8, H - 0.6, 'stoneA', ch=0.04)
            urn(k, (x0 + x1) / 2, -0.38, H + 0.26, 0.3)
            N.leafy(k, rnd, ((x0 + x1) / 2, -0.38, H + 1.04), 0.3, ('leaf3', 'leaf', 'leaf2'), lobes=3, n=8, flat=0.6)
        for i in range(3):
            x = -1.2 + i * 1.1
            L = rnd.uniform(0.8, 1.8)
            k.rope((x, -0.62, H + 0.12), (x + rnd.uniform(-0.1, 0.1), -0.66, H - L), 0.06, 0.016, 'liana', n=5, seg=5)
            N.leafy(k, rnd, (x, -0.7, H - L * 0.6), 0.18, ('leaf3', 'leaf', 'leaf2'), lobes=2, n=7, flat=0.55, ink=False)
        k.pop()
    k.col(-2.5, -OW, -0.78, 0.78, 0.0, H + 0.3)
    k.col(OW, 2.5, -0.78, 0.78, 0.0, H + 0.3)
    k.col(-OW, OW, -0.6, 0.6, OH, H + 0.3)
    k.finish('GateFrame', ao=ao)
    # the gate: wrought iron, two leaves of bars with a scrolled top rail and dog bars at the foot
    k.begin()
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.02, s * 1.5))
        k.rb(x0, x1, -0.04, 0.04, 0.05, 0.13, 'iron', ch=0.01, seg=1)
        k.rb(x0, x1, -0.04, 0.04, 2.15, 2.23, 'iron', ch=0.01, seg=1)
        for i in range(9):
            x = x0 + 0.08 + i * (x1 - x0 - 0.16) / 8
            top = 2.75 + 0.18 * math.sin(math.pi * (i + 0.5) / 9) * (1 if s < 0 else 1)
            k.tube([(x, 0.0, 0.08), (x, 0.0, top)], 0.016, 'iron' if i % 3 else 'ironR', seg=6, ink=i % 2 == 0)
            k.lathe([(0.0, 0.0), (0.035, 0.0), (0.0, 0.11)], 'iron', seg=6, x=x, y=0.0, z=top, ink=False)
        for j in range(2):
            cx = x0 + 0.45 + j * (x1 - x0 - 0.9)
            ring = [(cx + math.cos(t / 10 * 2 * math.pi) * 0.13, 0.03, 2.45 + math.sin(t / 10 * 2 * math.pi) * 0.13) for t in range(11)]
            k.tube(ring, 0.012, 'iron', seg=4, ink=False)
        if s < 0:
            k.text('ROSEWOOD HOUSE', 0.11, (x0 + x1) / 2, -0.05, 1.12, 'ironR', face='y-', font='serif', maxw=1.3, shadow='iron', deep=True)
    k.rb(-1.5, 1.5, -0.03, 0.03, 1.0, 1.06, 'iron', ch=0.008, seg=1)
    obj = k.finish('GateShutter', ao=False)
    from kit_base import shutter_hull
    shutter_hull(k.pal, obj)
    k.tris[k.prefix + 'GateShutter'] = sum(len(p.vertices) - 2 for p in obj.data.polygons)


# ================================================================ the jungle path (trail) and the exit
def trail_wall(k, name, ao, seed, extra=None):
    """path wall (1 m along Blender Y, the path to +X): the same rubble wall, overgrown on top"""
    k.begin()
    rnd = random.Random(seed)
    k.push(0, 0, 90)
    N.relief_slab(k, XS, _zs(), _d, 0.5, _colour(seed), yf=-0.25, sides=False, top=False, ink=False)
    k.prism([(y + 0.25, z) for y, z in COPING], -0.5, 0.5,
            'stoneA', ink=True)
    N.leafy(k, rnd, (rnd.uniform(-0.2, 0.2), 0.0, H + 0.45), rnd.uniform(0.5, 0.65), ('leaf3', 'leaf', 'leaf2'), lobes=3, n=9, flat=0.62)
    if extra:
        extra(k, rnd)
    k.pop()
    k.finish(name, ao=ao)


def _roots(k, rnd):
    """tree roots down the wall face from the canopy above, prying the stones"""
    for i in range(3):
        x = -0.3 + i * 0.3
        k.tube([(x, -0.3, H + 0.2), (x + 0.05, -0.33, H - 1.2), (x - 0.08, -0.31, 2.2), (x + 0.04, -0.4, 0.2), (x + 0.1, -0.6, 0.0)], 0.05 - 0.01 * i, 'root',
               seg=6, r1=0.03)


def _ferns(k, rnd):
    for i in range(6):
        UE.frond(k, (0.0, -0.45, 0.05), -math.pi / 2 + (i - 2.5) * 0.45, rnd.uniform(0.7, 1.0), 0.45, 0.6, 0.14, 7, 'frond2', ('frond', 'leaf3'))
    for i in range(4):
        UE.frond(k, (0.0, -0.3, 2.6), -math.pi / 2 + (i - 1.5) * 0.5, 0.6, 0.2, 0.4, 0.1, 5, 'frond2', ('frond', 'leaf3'))


def trail(k, ao):
    trail_wall(k, 'TrailWall', ao, 3)
    trail_wall(k, 'TrailWall_Roots', ao, 7, _roots)
    trail_wall(k, 'TrailWall_Ferns', ao, 13, _ferns)


def hatch(k, ao):
    """the exit: the cellar doors in their stone surround, one leaf ajar on its iron strap hinges"""
    k.begin()
    k.rb(-1.3, 1.3, -1.0, 1.0, 0.0, 0.18, 'stoneC', ch=0.04)
    k.rb(-1.1, 1.1, -0.8, 0.8, 0.12, 0.2, 'soilD', ch=0.02, seg=1, ink=False)
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.02, s * 1.05))
        for i in range(5):
            y = -0.76 + i * 0.304
            k.rb(x0, x1, y, y + 0.29, 0.2, 0.26 + 0.004 * (i % 2), 'woodG' if (i + (s > 0)) % 2 else 'wood', ch=0.012, seg=1)
        for y in (-0.5, 0.5):
            k.rb(x0 + 0.05, x1 - 0.05, y - 0.04, y + 0.04, 0.265, 0.29, 'ironR', ch=0.006, seg=1, ink=False)
            k.cylr(s * 0.15, y, 0.29, 0.03, 0.02, 'iron', seg=6, ink=False)
    k.tube([(-0.12, 0.0, 0.27), (-0.12, 0.0, 0.36), (0.12, 0.0, 0.36), (0.12, 0.0, 0.27)], 0.018, 'iron', seg=6)
    rnd = random.Random(3)
    N.leafy(k, rnd, (1.15, 0.85, 0.18), 0.3, ('moss', 'mossD', 'mossD'), lobes=3, n=8, flat=0.4, ink=False)
    k.text('CELLAR', 0.2, 0.0, 0.92, 0.183, 'ironR', face='up', font='serif', shadow='soilD')
    k.finish('Hatch', ao=ao)


def stand(k, ao):
    """the stand: a sundial on a turned stone pedestal, its bronze dial and gnomon, moss on the plinth"""
    k.begin()
    k.lathe([(0.0, 0.0), (0.42, 0.0), (0.42, 0.12), (0.3, 0.18), (0.2, 0.3), (0.16, 0.6), (0.2, 0.82), (0.32, 0.9), (0.34, 0.98), (0.0, 0.98)],
            lambda i: 'stoneB' if i < 2 else 'stoneA', seg=14)
    k.cylr(0.0, 0.0, 0.98, 0.28, 0.02, 'brass', seg=16, ink=False)
    N.side_poly(k, [(-0.2, 1.0), (0.18, 1.0), (-0.16, 1.2)], -0.008, 0.008, 'brass')
    marks = []
    for i in range(12):
        a = i / 12 * 2 * math.pi
        c, s = math.cos(a), math.sin(a)
        marks.append([(c * 0.2 - s * 0.006, s * 0.2 + c * 0.006, 1.003), (c * 0.2 + s * 0.006, s * 0.2 - c * 0.006, 1.003),
                      (c * 0.26 + s * 0.006, s * 0.26 - c * 0.006, 1.003), (c * 0.26 - s * 0.006, s * 0.26 + c * 0.006, 1.003)])
    k.polys(marks, 'woodD', (0, 0, 1))
    N.leafy(k, random.Random(4), (0.3, 0.1, 0.1), 0.16, ('moss', 'mossD', 'mossD'), lobes=2, n=7, flat=0.5, ink=False)
    k.col(-0.42, 0.42, -0.42, 0.42, 0.0, 1.0)
    k.finish('Stand', ao=ao)


# ================================================================ backdrop rings
def backdrop_canopy(k):
    """a 200 m slice of rainforest past the walls: a rolling canopy ridge (lumpy crowns in the far greens), emergent
    trees standing above it, a misty skirt; no underside (the slices overlap round the ring)"""
    k.begin()
    rnd = random.Random(11)
    st = []
    for i in range(21):
        x = -100 + 200 * i / 20
        b = 1.0 + 0.35 * math.sin(i * 1.7) + rnd.uniform(-0.2, 0.2)
        prof = [(5.0, -0.5), (5.0, 3.0 * b), (2.5, 5.5 * b), (0.0, 6.5 * b), (-2.5, 5.0 * b), (-5.0, 2.5 * b), (-5.0, -0.5 - 0.3 * (i % 3))]
        st.append((x, prof))
    N.loft_x(k, st, lambda i, j: 'far2' if j in (2, 3) else 'far1', ink=False, caps=False, skip=(6,))
    x = -96.0
    while x < 96:
        h = rnd.uniform(9, 16)
        r = rnd.uniform(3.0, 5.5)
        k.tube([(x, rnd.uniform(-1, 1), 2.0), (x + rnd.uniform(-0.5, 0.5), 0.0, h * 0.6), (x + rnd.uniform(-0.6, 0.6), 0.0, h)], 0.35, 'far3', seg=12,
               ink=False, r1=0.18)
        crown(k, rnd, (x, 0.0, h + r * 0.3), r)
        crown(k, rnd, (x + r * 0.6, rnd.uniform(-1, 1), h + r * 0.1), r * 0.7)
        x += rnd.uniform(9, 16)
    return k


def crown(k, rnd, c, r):
    """a far tree crown: a lumpy dome (three rings of jittered points and a cap), lit on top"""
    pts = []
    for j, (zf, rf) in enumerate(((-0.35, 0.7), (-0.1, 0.95), (0.15, 1.0), (0.38, 0.82), (0.6, 0.52))):
        for i in range(10):
            a = i / 10 * 2 * math.pi + j * 0.35
            q = rf * rnd.uniform(0.82, 1.08)
            pts.append((c[0] + math.cos(a) * r * q, c[1] + math.sin(a) * r * q * 0.8, c[2] + zf * r))
    pts.append((c[0], c[1], c[2] + 0.75 * r))
    k.hull(pts, lambda f: 'far2' if f.normal.z > 0.4 else 'far1', ink=False)


def backdrop_ridge(k):
    """a 260 m slice of far misty ridges"""
    k.begin()
    rnd = random.Random(19)
    st = []
    for i in range(14):
        x = -130 + 260 * i / 13
        hgt = 14 + 8 * math.sin(i * 0.9) + rnd.uniform(-3, 3)
        prof = [(8.0, -0.5), (8.0, hgt * 0.35), (0.0, hgt), (-8.0, hgt * 0.45), (-8.0, -0.5)]
        st.append((x, prof))
    N.loft_x(k, st, lambda i, j: 'far3', ink=False, caps=False, skip=(4,))
    return k


def build(k, ao):
    import jr_world as JW
    JW.edges(k, ao)          # the rainforest margin (replaces the square garden-wall ring)
    gate(k, ao)
    trail(k, ao)
    hatch(k, ao)
    stand(k, ao)
    JW.jungle_pieces(k)
    JW.tree_fern(k, ao)
    JW.second_pass(k, ao)
