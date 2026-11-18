"""kit-lighthouse: the headland's edges and the coast round it. The cliff edge modules (the turf lip with its tufts
and stones, a post-and-wire fence, the granite face dropping twenty metres to the surf in jointed buttresses and
ledges, lichen near the top, wet rock and foam at the foot; the face's profile is shared at the module ends so a run
of mixed modules is one cliff), the cliff round the point's corners, the dry-stone walls on the landward sides, the
station's gateway, the coastal path between the zones (fence, dry-stone wall, heather, gorse, waymarks), the cellar
hatch, the mounting-block stand, and the backdrop: the sea, the coast's cliffs running on, the moor and its road
inland, sea stacks, far headlands, the fishing village in its cove."""
import math
import random

import nm_kit as N
import nm58_kit as X
import upgrade_shapes_e as UE
from nm_kit import EMB
import upt_city as U

WATER = -20.0     # the sea below the headland
LEAF = UE.leafcol('turfL', 'turf', 'turf2')
HEATH = UE.leafcol('heather', 'turf2', 'earth')
GORSE = UE.leafcol('gorse', 'turf2', 'turf2')


def _face_profile(var, s):
    """the cliff's section (y, z) at one station: the lip, then the face down to the sea (seaward is +Y); var 0 is
    the shared profile at the module ends, 1-3 bulge or recess in the middle"""
    bulge = (0.0, 0.55, -0.35, 0.3)[var] * s
    ledge = (0.0, 0.3, 0.45, -0.2)[var] * s
    pts = [(-0.5, -0.03), (0.5, -0.03), (0.5, 0.0), (0.88, 0.0), (1.0, -0.25), (0.95, -0.8), (1.15 + ledge * 0.4, -1.4), (1.3 + bulge * 0.3, -3.0),
           (1.6 + ledge, -4.2), (1.45 + bulge, -6.5), (1.9 + bulge * 0.6, -9.0), (2.4 + ledge, -11.0), (2.2 + bulge * 0.8, -13.5), (2.7 + bulge * 0.4, -16.0),
           (3.1, -18.5), (3.5, -19.6), (3.9, -20.3), (3.9, -20.6), (-0.5, -20.6)]
    return pts


def _cliff_col(i, j):
    zs = [-0.03, -0.03, 0.0, 0.0, -0.25, -0.8, -1.4, -3.0, -4.2, -6.5, -9.0, -11.0, -13.5, -16.0, -18.5, -19.6, -20.3, -20.6, -20.6]
    z = (zs[j] + zs[(j + 1) % len(zs)]) / 2 if j >= 0 else -10
    if j in (0, 1, 2):
        return 'turf'
    if z > -1.2:
        return 'earth'
    if z > -4.5:
        return 'lichen' if (i + j) % 3 == 0 else 'granite'
    if z > -18.6:
        return ('granite', 'graniteD', 'granite', 'graniteL')[(j + i) % 4]
    if z > -20.1:
        return 'rockW'
    return 'foam'


def cliff(k, name, ao, seed, var=1, extra=None):
    """1 m of the headland's edge (the zone side faces -Y): the cliff (a loft through its section at five stations,
    the ends shared by every variant), the turf lip, a fence post with its two wires running on to the next, tufts of
    grass and thrift on the lip, a few stones"""
    k.begin()
    rnd = random.Random(seed)
    st = [(-0.5, _face_profile(0, 1)), (-0.25, _face_profile(var, 0.5)), (0.0, _face_profile(var, 1.0)), (0.25, _face_profile(var, 0.6)),
          (0.5, _face_profile(0, 1))]
    N.loft_x(k, st, _cliff_col, ink=True, caps=False)
    # the fence: a weathered post and the wires through it
    k.lathe([(0.05, 0.0), (0.05, 1.0), (0.04, 1.06), (0.0, 1.08)], 'woodD', seg=6, x=0.0, y=-0.42, z=-0.02, a0=0.3)
    for z in (0.45, 0.85):
        k.tube([(-0.5, -0.42, z), (0.5, -0.42, z)], 0.006, 'ironL', seg=4, ink=False)
    for i in range(3):
        x, y = rnd.uniform(-0.4, 0.4), rnd.uniform(0.55, 0.85)
        UE.clump(k, rnd, (x, y, 0.05), rnd.uniform(0.1, 0.16), LEAF, lobes=2, n=7, flat=0.55, ink=False)
    for i in range(2):
        x = rnd.uniform(-0.3, 0.3)
        k.lathe([(0.0, 0.0), (0.03, 0.01), (0.035, 0.03), (0.0, 0.05)], 'heatherL', seg=5, x=x, y=0.75, z=0.1, ink=False)
    if extra:
        extra(k, rnd)
    k.finish(name, ao=ao)


def _boulder(k, rnd):
    X.crag(k, rnd, (0.15, 0.62, -0.05), 0.42, 0.32, 0.55, ('lichenG', 'granite', 'graniteD'), rings=3, n=8)
    X.crag(k, rnd, (-0.32, 0.72, -0.09), 0.2, 0.16, 0.3, ('lichen', 'granite', 'graniteD'), rings=3, n=7, ink=False)


def _sign(k, rnd):
    """an enamel warning sign on its own post: the falling-figure pictogram over the cliff edge"""
    k.lathe([(0.04, 0.0), (0.04, 1.35), (0.0, 1.37)], 'woodD', seg=6, x=0.3, y=-0.38, z=-0.02, a0=0.2)
    k.rb(0.04, 0.56, -0.47, -0.44, 1.0, 1.36, 'white', ch=0.01)
    X.drawing(k, [
        {'pts': [(0.06, 1.02), (0.54, 1.02), (0.3, 1.34)], 'c': 'flagR', 'ink': True},
        {'pts': [(0.13, 1.06), (0.47, 1.06), (0.3, 1.28)], 'c': 'white', 'ink': False},
        {'pts': [(0.18, 1.08), (0.42, 1.08), (0.42, 1.12), (0.3, 1.14), (0.18, 1.12)], 'c': 'tar', 'ink': False},
        {'pts': X.circ(0.27, 1.21, 0.022, n=8), 'c': 'tar', 'ink': False},
        {'polys': [[(0.25, 1.19), (0.29, 1.19), (0.33, 1.13), (0.31, 1.12)], [(0.3, 1.17), (0.36, 1.2), (0.37, 1.19), (0.31, 1.15)]], 'c': 'tar', 'ink': False},
    ], -0.473)


def _gorse(k, rnd):
    for i, (x, y, r) in enumerate(((0.1, 0.62, 0.3), (-0.28, 0.7, 0.22))):
        UE.clump(k, rnd, (x, y, r * 0.7), r, GORSE, lobes=3, n=9, flat=0.75, ink=i == 0)
    for i in range(6):
        a = rnd.uniform(0, 6.28)
        k.lathe([(0.0, 0.0), (0.025, 0.01), (0.0, 0.03)], 'gorse', seg=4, x=0.1 + math.cos(a) * 0.26, y=0.62 + math.sin(a) * 0.26, z=0.22 + rnd.uniform(0, 0.18),
                ink=False, a0=rnd.uniform(0, 1.5))


def cliffs(k, ao):
    cliff(k, 'Wall_Cliff', ao, 3, 1)
    cliff(k, 'Wall_Cliff_B', ao, 5, 2, _boulder)
    cliff(k, 'Wall_Cliff_Sign', ao, 7, 3, _sign)
    cliff(k, 'Wall_Cliff_Gorse', ao, 9, 1, _gorse)


def corner(k, ao):
    """Corner_Cliff: the cliff turning round the point (the zone's corner cell; the sea in the local -X / +Y quadrant,
    the square toward +X / -Y): the shared section swept through a quarter turn round the cell's inner corner, the
    fence turning with it"""
    k.begin()
    rnd = random.Random(13)
    prof = _face_profile(0, 1)
    rings = []
    cx, cy = 0.5, -0.5
    seg = 6
    for (y, z) in prof[2:-1]:
        r = y - cy    # distance out from the inner corner along the section
        ring = [(cx, cy)]
        for i in range(seg + 1):
            a = math.pi / 2 + (math.pi / 2) * i / seg
            ring.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
        rings.append((z, ring))
    rings = rings[::-1]
    N.loft_rings(k, rings, lambda zm: 'turf' if zm > -0.1 else ('earth' if zm > -1.2 else ('granite' if zm > -18.6 else ('rockW' if zm > -20.1 else 'foam'))),
                 ink=True, cap_top=True, cap_bottom=False)
    for i in range(4):
        a = math.pi / 2 + (math.pi / 2) * (i + 0.5) / 4
        x, y = cx + math.cos(a) * 0.85, cy + math.sin(a) * 0.85
        k.lathe([(0.05, 0.0), (0.05, 1.0), (0.04, 1.06), (0.0, 1.08)], 'woodD', seg=6, x=x, y=y, z=-0.02, a0=0.3 * i)
    for z in (0.45, 0.85):
        pts = [(cx + math.cos(math.pi / 2 + math.pi / 2 * i / 6) * 0.85, cy + math.sin(math.pi / 2 + math.pi / 2 * i / 6) * 0.85, z) for i in range(7)]
        k.tube(pts, 0.006, 'ironL', seg=4, ink=False)
    X.crag(k, rnd, (-0.2, 0.3, 0.0), 0.35, 0.3, 0.45, ('lichenG', 'granite', 'graniteD'), rings=3, n=8)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, 4.5)
    k.finish('Corner_Cliff', ao=ao)


def drystone(k, name, ao, seed, kind=0):
    """1 m of dry-stone wall (the zone side faces -Y): a hull of rough courses with throughstones, the cope of stones
    on edge along the top, a foot of turf both sides; kind 1 a stone stile (steps through the wall), 2 a ruined gap
    patched with a timber hurdle"""
    k.begin()
    rnd = random.Random(seed)
    pts = []
    for i in range(7):
        x = -0.5 + i / 6
        for (y, z) in ((-0.36, 0.0), (0.36, 0.0), (-0.3, 0.6), (0.3, 0.6), (-0.2, 1.05), (0.2, 1.05)):
            pts.append((x, y + rnd.uniform(-0.03, 0.03) * (0 if abs(x) > 0.49 else 1), z + rnd.uniform(-0.03, 0.03) * (0 if abs(x) > 0.49 or z == 0 else 1)))
    UE.hull(k, pts, lambda f: 'graniteL' if f.normal.z > 0.6 else ('granite' if f.normal.y < 0 else 'graniteD'))
    # the stones of the faces: rough blocks of different sizes in rough courses, standing out of the hearting
    q = 0
    for side in (-1, 1):
        for row in range(3):
            z = 0.2 + row * 0.33
            x = -0.42 + rnd.uniform(0.0, 0.12) + 0.08 * (row % 2)
            while x < 0.42:
                w = rnd.uniform(0.15, 0.24)
                yy = side * (0.33 - z * 0.13)
                q += 1
                N.rock(k, rnd, (min(x, 0.4), yy, z - 0.12 - 0.006 * (q % 6)), w, 0.1, rnd.uniform(0.18, 0.26), (('graniteL', 'granite', 'graniteD'), ('lichenG', 'graniteD', 'rockW'),
                       ('graniteL', 'graniteD', 'granite'))[(row + side) % 3], n=6, top=3, ink=False)
                x += w * 1.7
    # the cope: stones set on edge along the top
    for i in range(5):
        x = -0.4 + i * 0.2
        N.rock(k, rnd, (x, 0.0, 1.02 - 0.006 * i), 0.09, 0.2, 0.24, ('graniteL', 'granite', 'graniteD') if i % 2 else ('lichenG', 'graniteD', 'rockW'), n=6, top=3,
               ink=i == 0)
    for side in (-1, 1):
        UE.clump(k, rnd, (rnd.uniform(-0.3, 0.3), side * 0.45, 0.04), 0.14, LEAF, lobes=2, n=7, flat=0.5, ink=False)
    if kind == 1:
        k.rb(-0.22, 0.22, -0.66, -0.36, 0.0, 0.32, 'graniteL', ch=0.03)
        k.rb(-0.22, 0.22, 0.36, 0.66, 0.0, 0.32, 'graniteL', ch=0.03)
        k.rb(-0.2, 0.2, -0.52, -0.3, 0.32, 0.64, 'granite', ch=0.03)
        k.rb(-0.2, 0.2, 0.3, 0.52, 0.32, 0.64, 'granite', ch=0.03)
    k.finish(name, ao=ao)


def walls(k, ao):
    drystone(k, 'Wall_Stone', ao, 3)
    drystone(k, 'Wall_Stone_B', ao, 5)
    drystone(k, 'Wall_Stone_Stile', ao, 7, 1)


# ================================================================ the gate
def gate(k, ao):
    """GateFrame (half width 2.5): the station's gateway: two granite piers with their caps and ball finials, short
    dry-stone wings, a wrought-iron overthrow arching between the piers with the station's name board and a lantern
    hanging from it; GateShutter: the field gate of iron bars and diagonal braces"""
    k.begin()
    OW = 1.5
    for s in (-1, 1):
        a, b = sorted((s * OW, s * 2.4))
        k.rb(a, b, -0.45, 0.45, 0.0, 0.25, 'graniteD', ch=0.03)
        k.rb(a + 0.05, b - 0.05, -0.4, 0.4, 0.25, 2.7, 'granite', ch=0.03)
        for z in (0.8, 1.4, 2.0):
            k.rb(a + 0.04, b - 0.04, -0.42, 0.42, z, z + 0.05, 'graniteD', ch=0.012, ink=False)
        k.rb(a, b, -0.45, 0.45, 2.7, 2.85, 'graniteL', ch=0.03)
        k.lathe([(0.0, 0.0), (0.16, 0.0), (0.12, 0.06), (0.16, 0.14), (0.22, 0.3), (0.18, 0.44), (0.08, 0.5), (0.0, 0.52)], 'graniteL', seg=10,
                x=(a + b) / 2, y=0.0, z=2.85)
        # the stone wing out to the module's edge
        k.rb(min(s * 2.4, s * 2.5), max(s * 2.4, s * 2.5), -0.36, 0.36, 0.0, 1.1, 'granite', ch=0.02)
    # the overthrow: an iron arch, scrolls, the board, the lantern
    arc = [(math.cos(math.pi * i / 10) * (OW + 0.05), 0.0, 2.85 + math.sin(math.pi * i / 10) * 0.9) for i in range(11)]
    k.tube(arc, 0.03, 'iron', seg=6)
    arc2 = [(math.cos(math.pi * i / 10) * (OW + 0.05), 0.0, 2.75 + math.sin(math.pi * i / 10) * 0.55) for i in range(11)]
    k.tube(arc2, 0.02, 'iron', seg=5, ink=False)
    for s in (-1, 1):
        X.ring(k, s * 0.75, 0.0, 3.25, 0.12, 0.012, 'iron', seg=10, tseg=3, rot=(90, 0, 0))
    for face in (-1, 1):
        k.rb(-0.9, 0.9, *sorted((face * 0.02, face * 0.05)), 3.35, 3.68, 'white', ch=0.01)
        k.text('HALLORAN HEAD LIGHT', 0.15, 0.0, face * 0.053, 3.44, 'tar', face='y-' if face < 0 else 'y+', font='display', maxw=1.7)
    k.tube([(0.0, 0.0, 3.75), (0.0, 0.0, 3.55)], 0.008, 'iron', seg=4, ink=False)
    N.lamp_fixture(k, 0.0, -0.25, 3.0, 'iron', 'glass', kind='lantern', s=1.3)
    k.tube([(0.0, 0.0, 3.7), (0.0, -0.25, 3.7), (0.0, -0.25, 3.36)], 0.01, 'iron', seg=4, ink=False)
    k.col(-2.5, -OW, -0.45, 0.45, 0.0, 3.4)
    k.col(OW, 2.5, -0.45, 0.45, 0.0, 3.4)
    k.finish('GateFrame', ao=ao)
    k.begin()
    for s in (-1, 1):
        a, b = sorted((s * 1.48, s * 0.02))
        for x in (a + 0.03, b - 0.03):
            k.rb(x - 0.03, x + 0.03, -0.035, 0.035, 0.0, 2.6, 'iron', ch=0.008)
        for z in (0.15, 1.0, 1.85, 2.5):
            k.rb(a + 0.06, b - 0.06, -0.025, 0.025, z, z + 0.05, 'iron', ch=0.0)
        k.tube([(a + 0.06, 0.0, 0.2), (b - 0.06, 0.0, 2.5)] if s < 0 else [(b - 0.06, 0.0, 0.2), (a + 0.06, 0.0, 2.5)], 0.016, 'iron', seg=5, ink=False)
        for i in range(1, 6):
            x = a + (b - a) * i / 6
            k.tube([(x, 0.0, 0.2), (x, 0.0, 2.5)], 0.01, 'iron', seg=4, ink=False)
    k.rb(-0.075, 0.075, -0.05, 0.05, 1.15, 1.35, 'brass', ch=0.01, ink=False)
    obj = k.finish('GateShutter', ao=False)
    from kit_base import shutter_hull
    shutter_hull(k.pal, obj)
    k.tris[k.prefix + 'GateShutter'] = sum(len(p.vertices) - 2 for p in obj.data.polygons)


# ================================================================ the coastal path
def trail_wall(k, name, ao, seed, extra=None):
    """1 m of the coastal path's side (along Blender Y after the turn, the path toward -Y): a low dry-stone dyke, a
    post-and-wire fence on it, heather and grass along its foot"""
    k.begin()
    rnd = random.Random(seed)
    k.push(0, 0, 90)
    pts = []
    for i in range(5):
        x = -0.5 + i / 4
        for (y, z) in ((-0.32, 0.0), (0.3, 0.0), (-0.26, 0.45), (0.24, 0.45), (-0.16, 0.7), (0.16, 0.7)):
            pts.append((x, y + rnd.uniform(-0.02, 0.02) * (0 if abs(x) > 0.49 else 1), z + (rnd.uniform(-0.03, 0.03) if 0 < z and abs(x) < 0.49 else 0)))
    UE.hull(k, pts, lambda f: 'graniteL' if f.normal.z > 0.6 else ('granite' if f.normal.y < 0 else 'graniteD'))
    k.lathe([(0.045, 0.0), (0.045, 0.75), (0.035, 0.8), (0.0, 0.82)], 'woodD', seg=6, x=0.0, y=0.0, z=0.62, a0=0.4)
    for z in (1.0, 1.32):
        k.tube([(-0.5, 0.0, z), (0.5, 0.0, z)], 0.006, 'ironL', seg=4, ink=False)
    for i in range(2):
        UE.clump(k, rnd, (rnd.uniform(-0.4, 0.4), -0.42, 0.06), rnd.uniform(0.14, 0.2), HEATH if i else LEAF, lobes=2, n=7, flat=0.55, ink=False)
    if extra:
        extra(k, rnd)
    k.pop()
    k.finish(name, ao=ao)


def _waymark(k, rnd):
    """a waymark post: a squared oak post, its yellow arrow disc and the path's name"""
    k.rb(-0.07, 0.07, -0.5, -0.36, 0.0, 1.25, 'wood', ch=0.015)
    k.lathe([(0.0, 0.0), (0.08, 0.0), (0.08, 0.008), (0.0, 0.008)], 'gorse', seg=12, x=0.0, y=-0.506, z=1.02, rot=(90, 0, 0), ink=False)
    X.drawing(k, [{'pts': [(-0.05, 0.99), (0.02, 0.99), (0.02, 0.97), (0.06, 1.02), (0.02, 1.07), (0.02, 1.05), (-0.05, 1.05)], 'c': 'tar', 'ink': False}],
              -0.514)
    k.text('COAST PATH', 0.035, 0.0, -0.505, 0.82, 'tar', face='y-', font='display', maxw=0.13)


def _gorset(k, rnd):
    UE.clump(k, rnd, (0.1, -0.5, 0.25), 0.3, GORSE, lobes=3, n=9, flat=0.8, ink=True)
    for i in range(5):
        a = rnd.uniform(0, 6.28)
        k.lathe([(0.0, 0.0), (0.025, 0.01), (0.0, 0.03)], 'gorse', seg=4, x=0.1 + math.cos(a) * 0.27, y=-0.5 + math.sin(a) * 0.27, z=0.25 + rnd.uniform(0, 0.15),
                ink=False, a0=rnd.uniform(0, 1.5))


def trail(k, ao):
    trail_wall(k, 'TrailWall', ao, 3)
    trail_wall(k, 'TrailWall_Mark', ao, 7, _waymark)
    trail_wall(k, 'TrailWall_Gorse', ao, 11, _gorset)


def hatch(k, ao):
    """the exit: the cellar hatch down into the headland: a granite kerb, two weathered plank doors on iron strap
    hinges, a ring pull, the stencilled word STORE"""
    k.begin()
    k.rb(-1.3, 1.3, -1.0, 1.0, 0.0, 0.18, 'granite', ch=0.04)
    for s in (-1, 1):
        a, b = sorted((s * 0.02, s * 1.1))
        for i in range(5):
            x0 = a + (b - a) * i / 5
            k.rb(x0 + 0.005, x0 + (b - a) / 5 - 0.005, -0.82, 0.82, 0.18, 0.24, 'woodD' if i % 2 else 'wood', ch=0.012, ink=i == 0)
        for y in (-0.55, 0.55):
            k.rb(a + 0.05, b - 0.05, y - 0.04, y + 0.04, 0.24, 0.26, 'iron', ch=0.0, ink=False)
    X.ring(k, 0.25, 0.0, 0.265, 0.07, 0.012, 'iron', seg=10, tseg=3, rot=(0, 0, 0))
    k.text('STORE', 0.16, -0.55, -0.3, 0.244, 'white', face='up', font='display')
    k.finish('Hatch', ao=ao)


def stand(k, ao):
    """the stand: a granite mounting block of three stepped stones with a worn top"""
    k.begin()
    k.rb(-0.6, 0.6, -0.4, 0.4, 0.0, 0.32, 'graniteD', ch=0.04)
    k.rb(-0.5, 0.5, -0.32, 0.32, 0.32, 0.66, 'granite', ch=0.04)
    k.rb(-0.42, 0.42, -0.26, 0.26, 0.66, 0.96, 'graniteL', ch=0.05)
    k.col(-0.6, 0.6, -0.4, 0.4, 0.0, 1.0)
    k.finish('Stand', ao=ao)


# ================================================================ the backdrop
def sea_tile(k):
    """a 120 m square of open sea: the swell drawn as long dark bands and white horses (placed in a grid)"""
    k.begin()
    rnd = random.Random(5)
    st = []
    for i in range(7):
        x = -60 + 120 * i / 6
        prof = [(-60.0, -0.4)]
        for j in range(9):
            y = -60 + 120 * j / 8
            prof.append((y, 0.0 if j in (0, 8) or i in (0, 6) else 0.12 * math.sin(i * 1.7 + j * 2.3)))
        prof.append((60.0, -0.4))
        st.append((x, [(yy, zz) for yy, zz in prof]))
    N.loft_x(k, st, lambda i, j: 'sea', ink=False, caps=True)
    q = []
    for i in range(16):
        x, y = rnd.uniform(-55, 55), rnd.uniform(-55, 55)
        L, w = rnd.uniform(10, 22), rnd.uniform(0.6, 1.4)
        q.append([(x - L / 2, y, 0.16), (x + L / 2, y + 0.3, 0.16), (x + L / 2, y + 0.3 + w, 0.16), (x - L / 2, y + w, 0.16)])
    k.polys(q, 'seaD', (0, 0, 1))
    f = []
    for i in range(22):
        x, y = rnd.uniform(-58, 58), rnd.uniform(-58, 58)
        L = rnd.uniform(0.8, 2.5)
        f.append([(x, y, 0.18), (x + L, y + 0.15, 0.18), (x + L * 0.6, y + 0.4, 0.18)])
    k.polys(f, 'foam', (0, 0, 1))
    U.noink(k)
    k.finish('Backdrop_Sea')


def coast(k, name='Backdrop_Coast', L=40.0, seed=17):
    """Backdrop_Coast: 40 m of the headland's cliffs running on (Backdrop_Coast_S: 12 m, between the zones; the zone
    side faces -Y, the sea +Y): the face lofted through jittered sections with ledges and gullies, the turf and
    heather along the top, a dry-stone wall back from the edge, surf at the foot"""
    k.begin()
    rnd = random.Random(seed)
    st = []
    n = max(3, int(L / 5))
    for i in range(n + 1):
        x = -L / 2 + L * i / n
        j = 0.0 if i in (0, n) else rnd.uniform(-1.6, 1.6)
        st.append((x, [(-30.0, -0.04), (0.5, -0.04), (0.9, -0.4), (1.6 + j * 0.4, -3.5), (2.2 + j, -8.0), (3.0 + j * 0.6, -13.0), (3.6, -18.5), (4.3, -20.2),
                       (4.3, -20.6), (-30.0, -20.6)]))
    N.loft_x(k, st, lambda i, j: ('turf', 'earth', 'lichen', 'granite', 'graniteD', 'granite', 'rockW', 'foam', 'graniteD', 'granite')[j] if j >= 0 else 'graniteD',
             ink=False, caps=True)
    for i in range(int(L / 4)):
        x = -L / 2 + 1 + i * 4 + rnd.uniform(-1, 1)
        UE.clump(k, rnd, (x, rnd.uniform(-6, -1), 0.1), rnd.uniform(0.6, 1.2), HEATH if i % 2 else GORSE, lobes=2, n=7, flat=0.5, ink=False)
    U.noink(k)
    k.finish(name)


def moor(k):
    """Backdrop_Moor: 200 m of the moor inland (facing -Y toward the headland): swelling hills of heather and grass,
    a road winding up between dry-stone walls, a farm's cottages, a cairn on the skyline"""
    k.begin()
    rnd = random.Random(23)
    st = []
    for i in range(17):
        x = -36 + 72 * i / 16
        h = 14 + 9 * math.sin(i * 0.45) + rnd.uniform(-1.5, 2)
        w = rnd.uniform(-0.06, 0.06)
        st.append((x, [(-10.0, -0.1), (5.0, h * (0.08 + w)), (20.0, h * 0.25), (35.0, h * (0.55 + w)), (50.0, h * 0.85), (60.0, h), (80.0, h * (0.9 - w)),
                       (110.0, h * 0.7), (110.0, -0.5), (-10.0, -0.5)]))

    def patch(i, j):
        # a patchwork up the slopes: rough grass, heather, bracken and turf in drifts, the far tops hazed
        if j < 0 or j == 0:
            return 'turf'
        if j >= 6:
            return 'farG'
        v = math.sin(i * 0.55 + 0.4) + math.cos(j * 1.1 + i * 0.2)
        if v > 1.2:
            return 'heather'
        if v < -1.3:
            return 'bracken'
        return 'turf2' if j <= 2 else 'turf'
    N.loft_x(k, st, patch, ink=False, caps=False, skip=(8, 9))
    # the road and its walls
    road = [(-4 + 3 * math.sin(i * 0.7) * 3, 10 + 9 * i, 0.0) for i in range(10)]
    for a, b in zip(road, road[1:]):
        za = max(0.05, 0.0 + (a[1] - 10) * 0.1)
        zb = max(0.05, 0.0 + (b[1] - 10) * 0.1)
        k.polys([[(a[0] - 2, a[1], za + 0.3), (a[0] + 2, a[1], za + 0.3), (b[0] + 2, b[1], zb + 0.3), (b[0] - 2, b[1], zb + 0.3)]], 'path', (0, 0, 1))
    for (x, y) in ((14, 30), (20, 32), (-24, 50)):
        k.rb(x - 3, x + 3, y - 2, y + 2, 0.0, 4.0 + y * 0.12, 'lime', ch=0.2, ink=False)
        zr = 4.0 + y * 0.12
        k.prism([(y - 2.45, zr - 0.1), (y - 2.3, zr), (y, zr + 2.2), (y + 2.3, zr), (y + 2.45, zr - 0.1), (y + 2.4, zr + 0.06), (y, zr + 2.35), (y - 2.4, zr + 0.06)],
                x - 3.2, x + 3.2, 'slate', ink=False)
    U.noink(k)
    k.finish('Backdrop_Moor')


def stack(k):
    """Backdrop_Stack: a sea stack with its arch, birds' ledges streaked white, the surf round its foot"""
    k.begin()
    rnd = random.Random(29)
    rings = []
    for j in range(7):
        z = -20.4 + j * 5.2
        r = 7.0 - j * 0.6 + rnd.uniform(-0.4, 0.4)
        rings.append((z, [(math.cos(a) * r * rnd.uniform(0.85, 1.1), math.sin(a) * r * 0.7 * rnd.uniform(0.85, 1.1)) for a in [i / 9 * 2 * math.pi for i in range(9)]]))
    N.loft_rings(k, rings, lambda zm: 'foam' if zm < -19.6 else ('rockW' if zm < -17 else ('granite' if zm < 8 else 'turf')), ink=False, cap_top=True)
    for j in range(3):
        k.polys([[(-6.5 + j, -4.0 - j * 0.2, -6 + j * 4), (-3.5 + j, -4.2 - j * 0.2, -6 + j * 4), (-3.5 + j, -4.2 - j * 0.2, -5.6 + j * 4),
                  (-6.5 + j, -4.0 - j * 0.2, -5.6 + j * 4)]], 'farW', (0, -1, 0))
    U.noink(k)
    k.finish('Backdrop_Stack')


def headland(k):
    """Backdrop_Headland: a far headland across the water: green slopes over dark cliffs, a white cottage, all in haze"""
    k.begin()
    st = []
    rnd = random.Random(31)
    for i in range(11):
        x = -120 + 240 * i / 10
        h = 20 + 22 * math.sin(math.pi * i / 10) + rnd.uniform(-3, 3)
        st.append((x, [(-6.0, -20.5), (-5.0, 0.0), (-3.0, h * 0.4), (20.0, h), (60.0, h * 0.7), (60.0, -20.5)]))
    N.loft_x(k, st, lambda i, j: ('farR', 'farD', 'farG', 'farL', 'farG', 'farR')[j] if j >= 0 else 'farR', ink=False, caps=False, skip=(5,))
    k.rb(-10, -6, 18, 22, 30, 33, 'farW', ch=0.2, ink=False)
    U.noink(k)
    k.finish('Backdrop_Headland')


def village(k):
    """Backdrop_Village: the fishing village in its cove: the harbour wall, boats, a terrace of whitewashed and colour-
    washed cottages climbing the slope, the chapel and its bellcote"""
    k.begin()
    rnd = random.Random(37)
    k.prism([(-6.0, -20.5), (-6.0, -18.5), (2.0, -16.0), (8.0, -12.6), (14.0, -10.0), (20.0, -6.0), (26.0, -2.4), (32.0, 1.6), (36.0, 4.4), (40.0, 6.0),
             (46.0, 7.0), (52.0, 7.4), (52.0, -20.5)], -60, 60, 'farG', ink=False)
    k.rb(-30, 30, -10, -6, -20.5, -17.8, 'farR', ch=0.2, ink=False)
    for i in range(14):
        x = -42 + i * 6 + rnd.uniform(-1, 1)
        y = rnd.uniform(-2, 18)
        z = -18.5 + (y + 6) * 0.42
        c = rnd.choice(('farW', 'farW', 'far3', 'farT', 'farL'))
        k.rb(x - 2.2, x + 2.2, y - 1.6, y + 1.6, z, z + 3.0, c, ch=0.1, ink=False)
        k.prism([(y - 1.95, z + 2.9), (y - 1.8, z + 3.0), (y, z + 4.6), (y + 1.8, z + 3.0), (y + 1.95, z + 2.9), (y + 1.9, z + 3.05), (y, z + 4.75), (y - 1.9, z + 3.05)],
                x - 2.4, x + 2.4, 'farS', ink=False)
    k.rb(14, 22, 14, 20, -18.5 + 20 * 0.42, -18.5 + 20 * 0.42 + 5, 'farW', ch=0.2, ink=False)
    k.prism([(14, -18.5 + 20 * 0.42 + 5), (17, -18.5 + 20 * 0.42 + 7.5), (20, -18.5 + 20 * 0.42 + 5)], 14, 22, 'farS', ink=False)
    for i in range(4):
        x = -20 + i * 9
        k.hull([(x - 2, -14, -20.4), (x + 2, -14, -20.4), (x - 2.4, -13, -19.6), (x + 2.4, -13, -19.6), (x - 2.4, -15, -19.6), (x + 2.4, -15, -19.6),
                (x + 3, -14, -19.4)], 'flagB' if i % 2 else 'redOx', ink=False)
    U.noink(k)
    k.finish('Backdrop_Village')


def build_backdrop(k):
    sea_tile(k)
    coast(k)
    coast(k, 'Backdrop_Coast_S', 12.0, 19)
    moor(k)
    stack(k)
    headland(k)
    village(k)


def build(k, ao):
    cliffs(k, ao)
    corner(k, ao)
    walls(k, ao)
    gate(k, ao)
    trail(k, ao)
    hatch(k, ao)
    stand(k, ao)
    build_backdrop(k)
