"""kit-windfarm open world (built with nm_kit.NKit): the ridge's grassy banks, the gateway and the path between the
zones, the exit, the moor's plants and rocks, the field fences, and the far land the ridge looks out over.

Rim_<a><b> / Rim_Corner<L>: one 1 m cell of bank (nm_kit.edge_bank): a near face of brown gritstone in thin beds
1.35 - 5 m high, moor grass on top falling away behind it (the land beyond drops to the valleys). A third of the
modules carry a tussock, a gritstone block or a fence post. The ring collides to 1.2 m (theme wall.height), each face
to its own height (wall.cols).
Plants and rocks: Tussock_A / B (moor-grass tussocks in a drift with loose blades round them), Rushes (soft rush
clumps), Bracken (last year's fronds), Thorn_A / B (wind-bent hawthorns leaning away from the west), Tor_A / B (stacked
gritstone slabs), Boulders. Fences: Fence_A (a round post, three wires and sheep netting), Fence_B (wires only),
Fence_S (a strainer with its strut), FieldGate (a galvanised five-bar gate between stout posts).
Far: Far_Turbine / Far_Rotor (the turbines along the other ridges), Far_Wall (4 m of field wall), Far_Hill_A / B (moorland hills with dark
plantations), Far_Farm (a farmstead: house, barn, walls, trees), Far_Wood (a conifer plantation), Backdrop_Lake (the
reservoir's water with its dam).
Moor dressing (scattered by the theme over the zones' turf and the land beyond, no collision): Sward_A / B (a patch of
moor grass, a few tufts and seed heads), Flowers_A / B (drifts of buttercups / daisies and clover among the grass),
Outcrop_A / B (gritstone slabs just breaking the turf, grass in their joints), Puddle_A / B (rain standing in a rut,
its muddy rim), Gravel (loose stones off the track). StoneWall_A / B / End: one metre of dry-stone wall (run): a
battered wall of rough courses, through-stones, a coping of stones set on edge."""
import math
import random

import nm_kit as N
import nm58_kit as X
import nm62_kit as Q
import upgrade_shapes_e as UE

LEVELS = [(1.35, 1.42, 1.55, 6.0), (1.75, 1.85, 2.05, 6.5), (2.6, 2.8, 3.2, 7.0), (5.0, 5.4, 6.0, 7.0)]
GRASS = ('grassL', 'grass', 'grassD')
MOOR = ('grassY', 'grassT', 'grass')


def bank_col(seed):
    """grass on top (bands of moor grass, bent and rush by depth), gritstone on the face: its rows told apart by their
    lean (never a colour boundary across a row of triangles), shadow under the lip"""
    rr = random.Random(seed)
    ph = rr.uniform(0, 6.28)

    def fn(x, y, z, nz):
        if nz > 0.42 or (nz > 0.25 and z > 1.6):
            v = math.sin(y * 0.41 + ph) + 0.7 * math.sin(y * 1.2 + z * 0.6)
            if z < 0.0:
                return 'earth'
            return 'grassY' if v > 0.9 else ('grassD' if v < -0.8 else ('grassT' if v > 0.4 else 'grass'))
        if nz < -0.3:
            return 'rockS'
        if y > 0.2:
            return 'earth'
        return 'grassD' if nz < -0.05 else ('grass' if nz < 0.12 else 'grassL')
    return fn


def _bank_dress(k, rnd, face, ledge):
    r = rnd.random()
    if r < 0.14:
        Q.tussock(k, rnd, rnd.uniform(-0.2, 0.2), rnd.uniform(0.8, 1.6), ledge - 0.05, 0.32, 0.4, MOOR, n=8)
    elif r < 0.3:
        N.rock(k, rnd, (rnd.uniform(-0.2, 0.2), rnd.uniform(-0.25, 0.2), rnd.uniform(0.3, face * 0.6)), rnd.uniform(0.3, 0.42), 0.32, rnd.uniform(0.35, 0.6),
               ('rockL', 'rockG', 'rockS'), n=7, top=3, ink=False)
    elif r < 0.31:
        Q.round_post(k, rnd.uniform(-0.2, 0.2), rnd.uniform(1.0, 1.4), ledge - 0.1, 1.1, 0.05, 'woodD', ink=False)


def _corner_dress(k, rnd, face, ledge):
    Q.tussock(k, rnd, -1.4, 1.4, ledge - 0.05, 0.4, 0.45, MOOR, n=9)


def edge(k, ao):
    Q.edge_set(k, ao, LEVELS, bank_col(17), dress=_bank_dress, corner_dress=_corner_dress, seed=640)


# ================================================================ the gateway, the path, the exit
def gate(k, ao):
    """GateFrame (half width 2.5): the wind farm's entrance: two stout gritstone gate pillars with capstones, short
    walls to the module edge, the site board between them on its own posts above the opening (ARDLOW RIDGE WIND FARM
    with a turbine drawn on it), a cattle grid let into the track; GateShutter: a galvanised five-bar double gate"""
    k.begin()
    rnd = random.Random(41)
    for s in (-1, 1):
        a, b = sorted((s * 1.5, s * 2.45))
        cx = (a + b) / 2
        k.rb(a, b, -0.45, 0.45, 0.0, 3.3, 'stone', ch=0.03)
        for i in range(6):
            z = 0.05 + i * 0.54
            Q.bar(k, a - 0.012, b + 0.012, -0.457, 0.457, z, z + 0.04, 'stoneD', ch=0.01)
        k.rb(a - 0.08, b + 0.08, -0.53, 0.53, 3.3, 3.5, 'rockL', ch=0.03)
        k.lathe([(0.0, 0.0), (0.2, 0.0), (0.24, 0.12), (0.12, 0.3), (0.0, 0.34)], 'rockL', seg=8, x=cx, y=0.0, z=3.5)
        # a dry-stone wall stub to the module edge
        pts = []
        for x in (s * 2.45, s * 2.5):
            for (y, z) in ((-0.35, 0.0), (0.35, 0.0), (-0.25, 1.0), (0.25, 1.0), (0.0, 1.15)):
                pts.append((x, y, z))
        k.hullp(pts, lambda f: 'rockL' if f.normal.z > 0.6 else 'rockG', ink=False)
        k.col(a, b, -0.5, 0.5, 0.0, 3.5)
    # the site board over the opening on two steel posts behind the pillars
    for s in (-1, 1):
        k.cylr(s * 1.32, 0.28, 0.0, 0.05, 4.3, 'galv', seg=8)
    k.rb(-1.45, 1.45, 0.2, 0.26, 3.55, 4.45, 'paper', ch=0.015)
    for face in (-1, 1):
        yy = 0.2 if face < 0 else 0.26
        k.text('ARDLOW RIDGE', 0.3, 0.25, yy + face * 0.004, 4.04, 'cabG', face='y-' if face < 0 else 'y+', font='display', maxw=1.9)
        k.text('WIND FARM', 0.2, 0.25, yy + face * 0.004, 3.72, 'signK', face='y-' if face < 0 else 'y+', font='display', maxw=1.6)
        if face < 0:
            X.drawing(k, [{'pts': [(-1.17, 3.6), (-1.13, 3.6), (-1.14, 4.18), (-1.16, 4.18)], 'c': 'turbD'},
                          {'polys': [[(-1.15, 4.2), (-1.13, 4.22), (-1.06, 4.42), (-1.1, 4.4)], [(-1.15, 4.2), (-1.16, 4.23), (-1.33, 4.12), (-1.3, 4.1)],
                                     [(-1.15, 4.2), (-1.17, 4.18), (-1.11, 3.98), (-1.13, 4.0)]], 'c': 'turbW'},
                          {'pts': N.circle(-1.15, 4.2, 0.025, n=8), 'c': 'turbD', 'ink': False}], yy - 0.003)
    # the cattle grid in the track between the pillars
    k.rb(-1.5, 1.5, -0.4, 0.4, -0.15, 0.0, 'concD', ch=0.01)
    for i in range(12):
        x = -1.38 + i * 0.25
        k.cylr(x, -0.4, 0.04, 0.035, 0.8, 'galv', seg=6, rot=(-90, 0, 0), ink=False)
    k.finish('GateFrame', ao=ao)
    k.begin()
    for s in (-1, 1):
        a, b = sorted((s * 1.48, s * 0.03))
        for x in (a + 0.04, b - 0.04):
            k.cylr(x, 0.0, 0.05, 0.03, 1.25, 'galv', seg=8)
        for i in range(5):
            z = 0.2 + i * 0.25
            k.tube([(a + 0.04, 0.0, z), (b - 0.04, 0.0, z)], 0.02, 'galv', seg=6, ink=i in (0, 4))
        d = [(a + 0.04, 0.0, 0.2), (b - 0.04, 0.0, 1.2)] if s < 0 else [(b - 0.04, 0.0, 0.2), (a + 0.04, 0.0, 1.2)]
        k.tube(d, 0.016, 'galv', seg=5, ink=False)
    k.rb(-0.06, 0.06, -0.04, 0.04, 1.05, 1.15, 'steelD', ch=0.01, ink=False)
    obj = k.finish('GateShutter', ao=False)
    from kit_base import shutter_hull
    shutter_hull(k.pal, obj, h=1.35)
    k.tris[k.prefix + 'GateShutter'] = sum(len(p.vertices) - 2 for p in obj.data.polygons)


def trail_wall(k, name, ao, seed, extra=None, span=0.994):
    """1 m of the path through the ridge between the zones (the path toward -Y after the turn): a bank of turf over
    gritstone beds (its face stepping back), a wire fence along its top, a tussock at its foot"""
    k.begin()
    rnd = random.Random(seed)
    k.push(0, 0, 90)
    rows = [(-0.42, 0.0, 'rockD'), (-0.38, 0.55, 'rockG'), (-0.32, 0.6, 'rockL'), (-0.26, 1.15, 'rockG'), (-0.18, 1.2, 'rockL'), (-0.12, 1.75, 'rockD')]
    for i in range(0, len(rows) - 1, 2):
        y0, z0, c = rows[i]
        y1, z1, _ = rows[i + 1]
        k.prism([(y0, z0), (0.5, z0), (0.5, z1), (y1, z1)], -0.5 * span, 0.5 * span, c, ink=False)
    turf = []
    for x in (-0.49 * span, 0.49 * span):
        for (y, z) in ((-0.14, 1.74), (0.49, 1.74), (-0.05, 1.95), (0.49, 2.0), (0.25, 2.06)):
            turf.append((x, y, z))
    k.hullp(turf, lambda f: 'grass' if f.normal.z > 0.5 else 'grassD', ink=False)
    Q.round_post(k, 0.0, 0.25, 1.9, 1.1, 0.045, 'woodD', ink=False)
    for z in (2.3, 2.6, 2.85):
        k.tube([(-0.5 * span, 0.2, z), (0.5 * span, 0.2, z)], 0.004, 'wire', seg=3, ink=False)
    Q.tussock(k, rnd, rnd.uniform(-0.2, 0.2), -0.62, 0.0, 0.26, 0.38, MOOR, n=7)
    if extra:
        extra(k, rnd)
    k.pop()
    k.finish(name, ao=ao)


def _waymark(k, rnd):
    k.rb(-0.06, 0.06, -0.62, -0.5, 0.0, 1.1, 'wood', ch=0.012)
    k.lathe([(0.0, 0.0), (0.07, 0.0), (0.07, 0.008), (0.0, 0.008)], 'hazY', seg=12, x=0.0, y=-0.627, z=0.92, rot=(90, 0, 0), ink=False)
    X.drawing(k, [{'pts': Q.arrow_pts(0.0, 0.92, 0.09, 0.022, 1), 'c': 'signK', 'ink': False}], -0.638)


def _rocks(k, rnd):
    N.rock(k, rnd, (0.0, -0.62, -0.03), 0.28, 0.18, 0.3, ('rockL', 'rockG', 'rockS'), n=7, top=3)


def trail(k, ao):
    trail_wall(k, 'TrailWall', ao, 3)
    trail_wall(k, 'TrailWall_B', ao, 7, _waymark)
    trail_wall(k, 'TrailWall_C', ao, 11, _rocks)
    trail_wall(k, 'TrailEnd', ao, 13, span=0.97)


def hatch(k, ao):
    """the exit: the hatch of a cable draw pit in a concrete kerb in the grass: a chequer-plate lid in two leaves,
    lifting keys, the HV CABLES stencil"""
    k.begin()
    k.rb(-1.3, 1.3, -1.0, 1.0, 0.0, 0.18, 'conc', ch=0.04)
    from mathutils import Matrix
    old = k.m.parent
    for s in (-1, 1):
        a, b = sorted((s * 0.02, s * 1.1))
        k.rb(a, b, -0.82, 0.82, 0.18, 0.22, 'steelD', ch=0.01)
        k.m.parent = old @ Matrix.Translation(((a + b) / 2, 0, 0.22)) @ Matrix.Rotation(math.radians(90), 4, 'X')
        Q.corrugated(k, -(b - a) / 2 + 0.04, (b - a) / 2 - 0.04, 0.008, -0.78, 0.78, 'steel', pitch=0.12, depth=0.008, face=1, c2='steelD')
        k.m.parent = old
        X.ring(k, s * 0.55, 0.55, 0.235, 0.05, 0.01, 'galv', seg=8, tseg=3)
    k.text('HV CABLES', 0.12, 0.0, -0.6, 0.242, 'hazY', face='up', font='display')
    k.finish('Hatch', ao=ao)


def stand(k, ao):
    """the stand: a timber cable-drum trestle (two A-frames, the axle bar)"""
    k.begin()
    for x in (-0.55, 0.55):
        for s in (-1, 1):
            k.tube([(x, s * 0.35, 0.0), (x, 0.0, 0.95)], 0.045, 'woodD', seg=7)
        Q.bar(k, x - 0.05, x + 0.05, -0.22, 0.22, 0.42, 0.5, 'wood', ch=0.01)
    k.cylr(-0.7, 0.0, 0.95, 0.05, 1.4, 'steelD', seg=8, rot=(0, 90, 0))
    k.rb(-0.75, 0.75, -0.12, 0.12, 0.98, 1.06, 'wood', ch=0.015)
    k.col(-0.7, 0.7, -0.38, 0.38, 0.0, 1.05)
    k.finish('Stand', ao=ao)


# ================================================================ the moor
def plants(k, ao):
    """Tussock_A / B, Rushes, Bracken (2 x 2 drifts, no collision but the tussocks a little); Thorn_A / B (wind-bent
    hawthorns, 3 x 3)"""
    for v, name in enumerate(('Tussock_A', 'Tussock_B')):
        k.begin()
        rnd = random.Random(1201 + v)
        spots = [(-0.5, -0.3, 0.42, 0.5), (0.45, 0.2, 0.36, 0.45), (-0.2, 0.6, 0.3, 0.4)] if v == 0 else [(0.0, -0.1, 0.48, 0.55), (-0.6, 0.5, 0.3, 0.38), (0.6, 0.55, 0.28, 0.35), (0.5, -0.65, 0.26, 0.32)]
        for (x, y, r, h) in spots:
            Q.tussock(k, rnd, x, y, 0.0, r, h, MOOR if (x + y) > 0 else ('grassY', 'grass', 'grassT'), n=9)
        for i in range(4):
            Q.blades(k, rnd, rnd.uniform(-0.8, 0.8), rnd.uniform(-0.8, 0.8), 0.0, 0.18, 0.28, ('grass', 'grassL', 'grassY'), n=5)
        k.col(-0.6, 0.6, -0.6, 0.6, 0.0, 0.5)
        k.finish(name, ao=ao)
    k.begin()
    rnd = random.Random(1211)
    for (x, y) in ((-0.4, -0.3), (0.5, 0.2), (-0.1, 0.6), (0.35, -0.55)):
        for i in range(14):
            a = rnd.uniform(0, 6.28)
            L = rnd.uniform(0.15, 0.4)
            h = rnd.uniform(0.55, 0.85)
            tip = (x + math.cos(a) * L, y + math.sin(a) * L, h)
            bx, by, q = x + math.cos(a) * 0.05 * (1 + i % 3), y + math.sin(a) * 0.05 * (1 + i % 3), rnd.uniform(0, 2.0)
            k.hullp([(bx + 0.014 * math.cos(q), by + 0.014 * math.sin(q), -0.01 * (i % 4)), (bx + 0.014 * math.cos(q + 2.1), by + 0.014 * math.sin(q + 2.1), 0.0),
                     (bx + 0.014 * math.cos(q + 4.2), by + 0.014 * math.sin(q + 4.2), 0.0), tip], 'rush' if i % 3 else 'grassD', ink=False)
    k.finish('Rushes')
    k.begin()
    rnd = random.Random(1221)
    for (x, y) in ((-0.5, -0.4), (0.4, 0.3), (-0.2, 0.55), (0.55, -0.5), (0.0, 0.0)):
        for i in range(4):
            a = rnd.uniform(0, 6.28)
            L = rnd.uniform(0.4, 0.65)
            base = (x, y, 0.0)
            mid = (x + math.cos(a) * L * 0.4, y + math.sin(a) * L * 0.4, 0.45)
            tip = (x + math.cos(a) * L, y + math.sin(a) * L, 0.25)
            k.tube([base, mid, tip], 0.008, 'woodD', seg=3, ink=False)
            px, py = -math.sin(a) * 0.14, math.cos(a) * 0.14
            k.hullp([(mid[0] + px, mid[1] + py, mid[2] - 0.05), (mid[0] - px, mid[1] - py, mid[2] - 0.05), mid, tip,
                     ((mid[0] + tip[0]) / 2 + px * 0.6, (mid[1] + tip[1]) / 2 + py * 0.6, 0.33), ((mid[0] + tip[0]) / 2 - px * 0.6, (mid[1] + tip[1]) / 2 - py * 0.6, 0.33)],
                    'bracken' if i % 2 else 'grassT', ink=False)
    k.finish('Bracken')
    for v, name in enumerate(('Thorn_A', 'Thorn_B')):
        k.begin()
        rnd = random.Random(1231 + v)
        h = 4.3 if v == 0 else 3.5
        lean = (0.6, 0.1) if v == 0 else (0.45, -0.2)
        N.branchy_tree(k, rnd, -0.3, 0.0, h, 0.85 + 0.15 * v, ('grassL', 'grass', 'grassD'), 'woodD', limbs=3, lean=lean, tr=0.12, gnarl=0.35, dense=True, leaf_n=8)
        Q.tussock(k, rnd, -0.6, 0.6, 0.0, 0.32, 0.38, MOOR, n=8)
        if v == 0:
            N.rock(k, rnd, (0.7, -0.7, -0.05), 0.3, 0.25, 0.3, ('rockL', 'rockG', 'rockS'), n=7, top=3)
        k.col(-0.5, -0.1, -0.2, 0.2, 0.0, 2.0)
        k.finish(name, ao=ao)


def rocks(k, ao):
    """Tor_A [4, 3] / Tor_B [3, 3]: gritstone tors, slabby blocks stacked in beds (each block a faceted hull, its top
    weathered pale), a split block leaning, lichen; Boulders [2, 2]"""
    def slab(rnd, cx, cy, z0, w, d, h, rot=0.0):
        pts = []
        for i in range(8):
            a = i / 8 * 2 * math.pi + rot
            r = rnd.uniform(0.85, 1.0)
            for (zz, s) in ((z0, 1.0), (z0 + h * 0.15, 1.04), (z0 + h * 0.85, 0.98), (z0 + h, 0.86)):
                pts.append((cx + math.cos(a) * w / 2 * r * s, cy + math.sin(a) * d / 2 * r * s, zz + rnd.uniform(-0.02, 0.02) * (zz > z0)))
        k.hullp(pts, lambda f: 'rockL' if f.normal.z > 0.6 else ('rockS' if f.normal.z < -0.4 else ('lichen' if f.normal.x > 0.85 else ('rockG' if f.normal.y < 0 else 'rockD'))))
    for v, (name, stack) in enumerate((('Tor_A', [(0.0, 0.0, 3.6, 2.4, 0.9), (0.2, -0.1, 2.8, 2.0, 0.7), (-0.2, 0.15, 2.0, 1.5, 0.6), (0.1, 0.0, 1.2, 1.0, 0.45)]),
                                       ('Tor_B', [(0.0, 0.0, 2.6, 2.4, 0.8), (0.15, 0.1, 2.0, 1.8, 0.8), (-0.1, 0.0, 1.3, 1.2, 0.5)]))):
        k.begin()
        rnd = random.Random(1301 + v)
        z = -0.1
        for (dx, dy, w, d, h) in stack:
            slab(rnd, dx, dy, z, w, d, h, rot=rnd.uniform(0, 1))
            z += h * 0.93
        N.rock(k, rnd, (1.4 if v == 0 else 1.0, 0.8, -0.05), 0.45, 0.35, 0.55, ('rockL', 'rockG', 'rockS'), n=8, top=4)
        for i in range(3):
            Q.tussock(k, rnd, rnd.uniform(-1.4, 1.4), rnd.choice((-1.1, 1.1)), 0.0, 0.25, 0.32, MOOR, n=7)
        k.col(-1.6 if v == 0 else -1.2, 1.6 if v == 0 else 1.2, -1.1, 1.1, 0.0, z)
        k.finish(name, ao=ao)
    k.begin()
    rnd = random.Random(1311)
    for j, (x, y, r, h) in enumerate(((0.0, 0.0, 0.55, 0.6), (0.6, 0.45, 0.35, 0.38), (-0.55, 0.5, 0.3, 0.3))):
        N.rock(k, rnd, (x, y, -0.05 - 0.013 * j), r, r * 0.8, h, ('rockL', 'rockG', 'rockS'), n=9, top=4)
    Q.tussock(k, rnd, -0.5, -0.5, 0.0, 0.25, 0.3, MOOR, n=7)
    k.col(-0.6, 0.6, -0.6, 0.6, 0.0, 0.6)
    k.finish('Boulders', ao=ao)


def fences(k, ao):
    """Fence_A / B / S (1 m run modules): post-and-wire with sheep netting; FieldGate [4, 1]"""
    for v, name in enumerate(('Fence_A', 'Fence_B', 'Fence_S')):
        k.begin()
        rnd = random.Random(1401 + v)
        if v == 0:
            Q.round_post(k, -0.497, 0.0, -0.05, 1.15, 0.05, 'woodD')
        if v == 2:
            Q.round_post(k, -0.497, 0.0, -0.05, 1.3, 0.075, 'wood')
            k.tube([(-0.43, 0.0, 0.85), (0.4, 0.0, 0.02)], 0.04, 'wood', seg=6)
        for z in (0.55, 0.85, 1.08):
            k.tube([(-0.497, -0.06, z), (0.497, -0.06, z - 0.01 * v)], 0.004, 'wire', seg=3, ink=False)
        for i in range(4):
            x = -0.42 + i * 0.28
            k.tube([(x, -0.058, 0.04), (x, -0.058, 0.52)], 0.003, 'galv', seg=3, ink=False)
        for z in (0.04, 0.28):
            k.tube([(-0.497, -0.066, z), (0.497, -0.066, z)], 0.003, 'galv', seg=3, ink=False)
        Q.blades(k, rnd, rnd.uniform(-0.3, 0.3), 0.1, 0.0, 0.2, 0.3, ('grassY', 'grass', 'grassT'), n=5)
        k.col(-0.5, 0.5, -0.08, 0.06, 0.0, 1.1)
        k.finish(name, ao=ao)
    k.begin()
    for s in (-1, 1):
        Q.round_post(k, s * 1.88, 0.0, -0.05, 1.4, 0.09, 'wood')
        k.cylr(s * 1.88, 0.0, 1.35, 0.1, 0.02, 'woodD', seg=8, ink=False)
    for x in (-1.75, 1.7):
        k.cylr(x, 0.0, 0.08, 0.03, 1.12, 'galv', seg=8)
    for i in range(5):
        z = 0.2 + i * 0.24
        k.tube([(-1.75, 0.0, z), (1.7, 0.0, z)], 0.022, 'galv', seg=6, ink=i in (0, 4))
    k.tube([(-1.75, 0.0, 0.2), (1.7, 0.0, 1.16)], 0.018, 'galv', seg=5, ink=False)
    for x in (-1.0, 0.0, 0.85):
        k.tube([(x, 0.0, 0.2), (x, 0.0, 1.16)], 0.014, 'galv', seg=4, ink=False)
    for z in (0.35, 1.05):
        k.tube([(-1.88, 0.0, z), (-1.75, 0.0, z)], 0.02, 'steelD', seg=5, ink=False)
    k.rb(1.66, 1.8, -0.05, 0.05, 0.95, 1.05, 'steelD', ch=0.01, ink=False)
    k.col(-2.0, 2.0, -0.12, 0.12, 0.0, 1.2)
    k.finish('FieldGate', ao=ao)


# ================================================================ far away
def far(k, ao):
    """Far_Turbine / Far_Rotor, Far_Hill_A / B, Far_Farm, Far_Wood, Backdrop_Lake"""
    k.begin()
    k.lathe([(1.6, -2.0), (1.6, 0.4), (1.3, 30.0), (0.95, 58.0), (0.0, 58.2)], 'turbW', seg=8, ink=False)
    k.rb(-1.5, 1.5, -2.4, 6.5, 57.3, 60.6, 'turbW', ch=0.4, ink=False)
    k.finish('Far_Turbine')
    k.begin()
    k.lathe([(0.0, -1.6), (0.9, -0.6), (1.2, 0.6), (0.0, 0.8)], 'turbW', seg=8, rot=(-90, 0, 0), ink=False)
    for i in range(3):
        a = math.radians(90 + i * 120)
        ca, sa = math.cos(a), math.sin(a)
        px, pz = -sa, ca
        k.hullp([(ca * 1.0 + px * 1.1, -0.1, sa * 1.0 + pz * 1.1), (ca * 1.0 - px * 0.6, -0.1, sa * 1.0 - pz * 0.6), (ca * 1.0, 0.25, sa * 1.0),
                 (ca * 33.0 + px * 0.2, -0.1, sa * 33.0 + pz * 0.2), (ca * 33.0, 0.1, sa * 33.0)], 'turbW', ink=False)
    k.finish('Far_Rotor')
    M = {'rockL': 'farR', 'rock': 'far1', 'rockD': 'farD', 'snowL': 'farG2', 'snowD': 'farG', 'forest': 'farD'}
    for name, seed, w, d, h in (('Far_Hill_A', 1501, 260, 180, 70), ('Far_Hill_B', 1502, 200, 160, 50)):
        k.begin()
        rnd = random.Random(seed)
        Q.massif(k, rnd, 0.0, 0.0, w, d, h, M, snowline=0.35, n=10, ridges=3, summits=2, tree=1.0)
        k.finish(name)
    k.begin()
    rnd = random.Random(1511)
    k.rb(-6.0, 6.0, -4.0, 4.0, -1.0, 6.0, 'farW', ch=0.15, ink=False)
    k.prism([(-4.6, 5.8), (4.6, 5.8), (0.0, 8.8)], -6.5, 6.5, 'slate', ink=False)
    for x in (-4.0, -1.0, 2.0, 4.5):
        k.rb(x - 0.6, x + 0.6, -4.06, -3.99, 3.2, 4.6, 'glassD', ch=0.05, ink=False)
    k.rb(-4.5, -3.3, -0.6, 0.6, 7.0, 9.6, 'stone', ch=0.05, ink=False)
    k.rb(9.0, 25.0, -5.0, 5.0, -1.0, 7.0, 'farR', ch=0.15, ink=False)
    k.prism([(-5.6, 6.8), (5.6, 6.8), (0.0, 9.6)], 8.6, 25.4, 'cladK', ink=False)
    for i in range(3):
        x, y = rnd.uniform(-14, -8), rnd.uniform(-6, 6)
        N.leafy(k, rnd, (x, y, 6.0), rnd.uniform(3.0, 4.0), ('farG2', 'farG', 'farD'), lobes=2, n=7, ink=False)
        k.cylr(x, y, -0.5, 0.35, 4.0, 'woodD', seg=5, ink=False)
    for (a, b) in (((-30, -20), (30, -20)), ((30, -20), (30, 25)), ((-30, -20), (-30, 25))):
        k.tube([(a[0], a[1], 0.0), (b[0], b[1], 0.0)], 0.6, 'farR', seg=4, ink=False)
    k.finish('Far_Farm')
    k.begin()
    rnd = random.Random(1521)
    k.rb(-30.0, 30.0, -14.0, 14.0, -2.0, 3.0, 'farD', ch=1.0, ink=False)
    for i in range(16):
        x, y = -27 + (i % 8) * 7.6 + rnd.uniform(-1.5, 1.5), (-7 if i < 8 else 7) + rnd.uniform(-2, 2)
        h = rnd.uniform(11, 16)
        for t in range(2):
            rr = 3.0 * (1 - 0.35 * t)
            zb = 2.0 + h * 0.35 * t
            k.hullp([(x + math.cos(q * 1.57 + 0.4) * rr, y + math.sin(q * 1.57 + 0.4) * rr, zb) for q in range(4)] + [(x, y, zb + h * 0.6)],
                    lambda f: 'farD' if f.normal.x - f.normal.y > -0.2 else 'farG', ink=False)
    k.finish('Far_Wood')
    k.begin()
    rnd = random.Random(1531)
    pts = [(math.cos(a) * 160 * rnd.uniform(0.85, 1.0), math.sin(a) * 70 * rnd.uniform(0.8, 1.0)) for a in [i / 18 * 2 * math.pi for i in range(18)]]
    k.plate(pts, -0.3, 0.0, 'water', ink=False)
    k.plate([(x * 0.7, y * 0.6) for x, y in pts], 0.0, 0.012, 'waterD', ink=False)
    k.rb(150.0, 158.0, -40.0, 40.0, -14.0, 1.2, 'concD', ch=0.3, ink=False)
    k.rb(149.5, 150.5, -40.0, 40.0, 1.2, 2.2, 'conc', ch=0.1, ink=False)
    k.finish('Backdrop_Lake')
    # Far_Wall: 4 m of dry-stone wall seen across the fields (a battered core, a lumpy coping, a few big stones)
    k.begin()
    rnd = random.Random(1541)
    k.prism([(-0.32, -0.3), (0.32, -0.3), (0.2, 0.86), (-0.2, 0.86)], -2.0, 2.0, 'stoneD', ink=False)
    for i in range(10):
        x = -1.8 + i * 0.4
        k.rbr(x, 0.0, 0.95, 0.12, 0.42, 0.22, 'stone' if i % 2 else 'rockG', rot=(0, rnd.uniform(-14, 14), 0), ch=0.0, ink=False)
    for i in range(6):
        x, z = rnd.uniform(-1.8, 1.8), rnd.uniform(0.0, 0.6)
        s_ = rnd.choice((-1, 1))
        k.rb(x - 0.2, x + 0.2, *sorted((s_ * (0.2 + 0.006 * i), s_ * (0.33 + 0.011 * i))), z + 0.007 * i, z + 0.2 + 0.005 * i, 'rockL', ch=0.0, ink=False)
    k.finish('Far_Wall')


def build(k, ao):
    edge(k, ao)
    gate(k, ao)
    trail(k, ao)
    hatch(k, ao)
    stand(k, ao)
    plants(k, ao)
    rocks(k, ao)
    fences(k, ao)
    moor_dress(k, ao)
    stone_walls(k, ao)
    far(k, ao)


# ================================================================ moor dressing (scattered by the theme)
def _blade(k, rnd, x, y, h, lean, c, w=0.02):
    """one grass blade: a thin bent wedge (4 corners and a tip)"""
    a = rnd.uniform(0, 2 * math.pi)
    ca, sa = math.cos(a), math.sin(a)
    px, py = -sa * w, ca * w
    tip = (x + ca * lean, y + sa * lean, h)
    mid = (x + ca * lean * 0.35, y + sa * lean * 0.35, h * 0.62)
    k.hullp([(x + px, y + py, -0.02), (x - px, y - py, -0.02), (mid[0] + px * 0.5, mid[1] + py * 0.5, mid[2]), tip], c, ink=False)


def _tuft(k, rnd, x, y, n, h, cols, spread=0.12):
    for i in range(n):
        _blade(k, rnd, x + rnd.uniform(-spread, spread), y + rnd.uniform(-spread, spread), h * rnd.uniform(0.6, 1.1), rnd.uniform(0.08, 0.22),
               cols[i % len(cols)])


def moor_dress(k, ao):
    """Sward_A / B, Flowers_A / B, Outcrop_A / B, Puddle_A / B, Gravel (all walked through / over, no collision)"""
    for v, name in enumerate(('Sward_A', 'Sward_B')):
        k.begin()
        rnd = random.Random(3101 + v)
        spots = [(-0.5, -0.3), (0.45, 0.35), (-0.15, 0.6), (0.6, -0.55)] if v == 0 else [(0.0, 0.0), (-0.65, 0.45), (0.55, -0.4)]
        for j, (x, y) in enumerate(spots):
            _tuft(k, rnd, x, y, 6 if v == 0 else 7, rnd.uniform(0.32, 0.5), ('grass', 'grassL', 'grassY', 'grassD') if j % 2 else ('grassY', 'grass', 'grassT'))
        for i in range(3):   # seed heads standing out of the sward
            x, y = rnd.uniform(-0.7, 0.7), rnd.uniform(-0.7, 0.7)
            h = rnd.uniform(0.5, 0.7)
            k.tube([(x, y, -0.02), (x + 0.04, y, h)], 0.006, 'grassT', seg=3, ink=False)
            k.hullp([(x + 0.03, y - 0.012, h - 0.09), (x + 0.03, y + 0.012, h - 0.09), (x + 0.05, y, h + 0.04), (x + 0.02, y, h - 0.1)], 'grassY', ink=False)
        k.finish(name)
    for v, (name, head, eye) in enumerate((('Flowers_A', 'flowerY', 'grassY'), ('Flowers_B', 'paper', 'flowerY'))):
        k.begin()
        rnd = random.Random(3111 + v)
        for j in range(2):
            _tuft(k, rnd, rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), 5, 0.3, ('grass', 'grassL', 'grassD'))
        for i in range(11):
            x, y = rnd.uniform(-0.85, 0.85), rnd.uniform(-0.85, 0.85)
            h = rnd.uniform(0.14, 0.3)
            k.tube([(x, y, -0.02), (x + rnd.uniform(-0.04, 0.04), y + rnd.uniform(-0.04, 0.04), h)], 0.006, 'grassD', seg=3, ink=False)
            r = rnd.uniform(0.035, 0.05)
            pts = [(x + math.cos(a) * r, y + math.sin(a) * r, h + (0.012 if v == 0 else 0.0)) for a in (0.0, 1.26, 2.51, 3.77, 5.03)]
            k.hullp(pts + [(x, y, h - 0.025)], head, ink=False)
            if i % 3 == 0:
                k.hullp([(x - 0.012, y - 0.012, h + 0.008), (x + 0.012, y - 0.012, h + 0.008), (x, y + 0.014, h + 0.008), (x, y, h + 0.024)], eye, ink=False)
        for i in range(2):   # clover leaves low in the sward
            x, y = rnd.uniform(-0.7, 0.7), rnd.uniform(-0.7, 0.7)
            for li, a in enumerate((0.3, 2.4, 4.5)):
                dz = 0.004 * (i * 3 + li)
                k.hullp([(x, y, 0.02 + dz), (x + math.cos(a) * 0.07 - math.sin(a) * 0.03, y + math.sin(a) * 0.07 + math.cos(a) * 0.03, 0.035 + dz),
                         (x + math.cos(a) * 0.07 + math.sin(a) * 0.03, y + math.sin(a) * 0.07 - math.cos(a) * 0.03, 0.035 + dz), (x + math.cos(a) * 0.05, y + math.sin(a) * 0.05, 0.005 + dz)],
                        'grassD', ink=False)
        k.finish(name)
    for v, name in enumerate(('Outcrop_A', 'Outcrop_B')):
        k.begin()
        rnd = random.Random(3121 + v)
        slabs = [(-0.4, 0.0, 1.3, 0.9, 0.22), (0.75, 0.35, 0.8, 0.6, 0.16), (0.3, -0.6, 0.6, 0.5, 0.12)] if v == 0 else \
                [(0.0, 0.1, 1.6, 0.7, 0.18), (-0.9, -0.5, 0.7, 0.55, 0.14), (0.8, -0.45, 0.55, 0.45, 0.1), (-0.6, 0.7, 0.5, 0.4, 0.12)]
        for (x, y, w, d, h) in slabs:
            pts = []
            rot = rnd.uniform(0, 1.2)
            for i in range(7):
                a = i / 7 * 2 * math.pi + rot
                r = rnd.uniform(0.82, 1.0)
                for (zz, sc) in ((-0.15, 1.04), (h * 0.7, 1.0), (h, 0.84)):
                    pts.append((x + math.cos(a) * w / 2 * r * sc, y + math.sin(a) * d / 2 * r * sc, zz + rnd.uniform(-0.015, 0.015) * (zz > 0)))
            k.hullp(pts, lambda f: 'rockL' if f.normal.z > 0.7 else ('lichen' if f.normal.x > 0.8 else 'rockG'))
        for j in range(3):
            _tuft(k, rnd, rnd.uniform(-1.0, 1.0), rnd.choice((-0.75, 0.8)), 6, 0.36, MOOR)
        k.finish(name)
    for v, name in enumerate(('Puddle_A', 'Puddle_B')):
        k.begin()
        rnd = random.Random(3131 + v)
        L, W = (1.3, 0.42) if v == 0 else (0.9, 0.55)
        rim = [(math.cos(a) * L * rnd.uniform(0.9, 1.05), math.sin(a) * W * rnd.uniform(0.85, 1.05)) for a in [i / 12 * 2 * math.pi for i in range(12)]]
        k.polys([[(x * 1.18, y * 1.3, 0.008) for (x, y) in rim]], 'mud', (0, 0, 1))
        k.polys([[(x, y, 0.016) for (x, y) in rim]], 'water', (0, 0, 1))
        for i in range(4):
            a = rnd.uniform(0, 2 * math.pi)
            N.rock(k, rnd, (math.cos(a) * L * 1.1, math.sin(a) * W * 1.25, -0.03 - 0.004 * i), 0.06, 0.05, 0.07, ('rockL', 'rockG', 'rockS'), n=6, top=3, ink=False)
        k.finish(name)
    k.begin()
    rnd = random.Random(3141)
    for i in range(10):
        x, y = rnd.uniform(-0.9, 0.9), rnd.uniform(-0.9, 0.9)
        r = rnd.uniform(0.04, 0.1)
        N.rock(k, rnd, (x, y, -0.03 - 0.004 * i), r, r * 0.8, r * 0.9, ('rockL', 'track', 'gravelD'), n=5, top=2, ink=False)
    k.finish('Gravel')


def stone_walls(k, ao):
    """StoneWall_A / B (1 m of dry-stone wall, run), StoneWall_End (a wall head with its big quoin stones): rough
    courses battered in from a 0.62 m foot to a 0.42 m top, a through-stone poking out, coping stones on edge"""
    def stone(rnd, x0, x1, y0, y1, z0, z1, c):
        j = 0.012
        k.rb(x0 + rnd.uniform(0, j), x1 - rnd.uniform(0, j), y0 + rnd.uniform(0, j), y1 - rnd.uniform(0, j), z0, z1, c, ch=0.0, ink=False)
    for v, name in enumerate(('StoneWall_A', 'StoneWall_B', 'StoneWall_End')):
        k.begin()
        rnd = random.Random(3201 + v)
        E = 0.497
        # the hearting: the wall's core, battered (its faces hidden behind the face stones)
        k.prism([(-0.27, 0.0), (0.27, 0.0), (0.18, 0.86), (-0.18, 0.86)], -E + 0.03, E - 0.03, 'stoneD')
        courses = [(0.0, 0.24, 0.3), (0.24, 0.45, 0.265), (0.45, 0.65, 0.23), (0.65, 0.84, 0.2)]
        for ci, (z0, z1, half) in enumerate(courses):
            for side in (-1, 1):
                x = -E + rnd.uniform(0.0, 0.18) * (ci % 2)
                if x > -E + 0.08:
                    stone(rnd, -E, x, *sorted((side * (half - 0.07), side * (half + 0.012))), z0 + 0.007, z1 - 0.012, 'stone')
                else:
                    x = -E
                Ex = 0.15 if v == 2 else E      # the wall head's quoins take the +X end
                while x < Ex - 0.02:
                    w = min(Ex - x, rnd.uniform(0.26, 0.5))
                    stone(rnd, x, x + w, *sorted((side * (half - 0.08), side * (half + 0.01 + rnd.uniform(0, 0.02)))), z0 + 0.004, z1 - rnd.uniform(0.008, 0.02),
                          rnd.choice(('stone', 'stone', 'rockG', 'stoneD', 'rockL')))
                    x += w
        if v == 1:   # a through-stone sticking out both faces
            k.rbr(-0.02, 0.0, 0.47, 0.28, 0.7, 0.1, 'rockL', rot=(0, 3, 7), ch=0.03)
        for i in range(5):   # the coping: stones on edge along the top
            x = -E + 0.1 + i * 0.2
            k.rbr(x, 0.0, 0.946, 0.08, 0.38, 0.2, 'rockG' if i % 2 else 'stone', rot=(0, rnd.uniform(-12, 12), 0), ch=0.02, ink=False)
        k.rb(-E, E, -0.2, 0.2, 0.84, 0.87, 'stoneD', ch=0.0, ink=False)
        if v == 2:   # the wall head: big quoins at the +X end
            for (z0, z1, w) in ((0.0, 0.3, 0.62), (0.3, 0.58, 0.5), (0.58, 0.86, 0.44)):
                k.rb(0.2, E - 0.006, -w / 2, w / 2, z0 + 0.002, z1 - 0.01, 'rockL', ch=0.03)
        for i in range(2):
            Q.blades(k, rnd, rnd.uniform(-0.4, 0.4), rnd.choice((-0.36, 0.36)), 0.0, 0.16, 0.26, MOOR, n=4)
        k.col(-0.5, 0.5, -0.3, 0.3, 0.0, 1.0)
        k.finish(name, ao=ao)
