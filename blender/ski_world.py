"""kit-skiresort open world (built with nm_kit.NKit): the snow banks round the play area, the gateway and the path
between the zones, the exit, the pines and rocks, the chairlift's line up the mountain and the alpine horizon.

Rim_<a><b> / Rim_Corner<L>: one 1 m cell of snow bank (nm_kit.edge_bank): a near face of grey granite with snow
lying on every ledge, 1.35 - 6.5 m high (levels 0 - 3, 3 by the gates), a snow slope climbing 3 - 11 m outward
behind it. A third of the modules carry a snowy boulder, a buried sapling or a piste pole. The ring collides to
1.2 m (theme wall.height), each face to its own height (wall.cols); zones.js keeps everyone in above that.
Pines: Pine_A - D (clumps of two or three snow-laden spruces and firs, each tree a tapered trunk, whorls of drooping
sprays and a pillow of snow on every spray), Pine_S (a lone young spruce).
Lift line: Lift_Tower (in the zones and on the mountain), Lift_Rope (16 m of haul rope, both lines, scaled to span
tower to tower), Lift_Chair (a three-seat chair on its hanger and grip), Top_Station (the summit terminal on the
ridge). Far: Far_Forest (a stand of spruces), Far_Chalets (a hamlet), Far_Peak_A / B, Backdrop_Range."""
import math
import random

import nm_kit as N
import nm58_kit as X
import nm62_kit as Q
import upgrade_shapes_e as UE

# bank level -> (face, ledge, top, depth): see nm_kit.edge_profile
LEVELS = [(1.35, 1.9, 3.6, 12.0), (2.2, 2.9, 5.6, 14.0), (3.4, 4.4, 8.2, 15.0), (6.5, 7.6, 11.5, 13.0)]
BANDS = [(0.6, 'rockG'), (0.25, 'rockD'), (0.75, 'rockL'), (0.2, 'rockS'), (0.55, 'rockG'), (0.4, 'rockD'), (0.5, 'rockL')]
SNOW = ('snow', 'snowB')
PINE = ('pineL', 'pine', 'pineD')
FIR = ('pine', 'pineD', 'pineD')
ROPE_Z = 8.6     # haul rope height over the ground at a line tower
ROPE_X = 2.2     # the up and down lines either side of the line's axis


def bank_col(seed):
    """snow banks: the tops and every ledge snow (lit drifts and blue shade by depth, never by x), the near face
    wind-packed snow plastered over the rock (its rows told apart by their lean, so no colour boundary cuts across a
    row of triangles), the overhang under the lip in rock shadow"""
    rr = random.Random(seed * 3 + 7)
    ph = rr.uniform(0, 6.28)

    def fn(x, y, z, nz):
        if nz > 0.42 or (nz > 0.25 and z > 1.6):
            v = math.sin(y * 0.37 + ph) + 0.7 * math.sin(y * 1.3 + z * 0.5)
            if z < 0.0:
                return 'snowD'
            return 'snowB' if v > 0.9 else ('driftS' if v < -0.8 else 'snow')
        if nz < -0.3:
            return 'rockS'
        if y > 0.2:
            return 'snowD'
        return 'rockD' if nz < -0.05 else ('snowD' if nz < 0.12 else 'snowB')
    return fn


def _bank_dress(k, rnd, face, ledge):
    r = rnd.random()
    if r < 0.12:
        Q.spruce(k, rnd, rnd.uniform(-0.2, 0.2), rnd.uniform(1.4, 2.4), ledge - 0.1, rnd.uniform(1.0, 1.6), 0.45, PINE, snow=SNOW, tiers=4, sprays=5, ink=False)
    elif r < 0.27:
        c = (rnd.uniform(-0.2, 0.2), rnd.uniform(0.3, 0.7), face + 0.02)
        N.rock(k, rnd, c, rnd.uniform(0.26, 0.36), 0.3, rnd.uniform(0.2, 0.35), ('rockL', 'rockG', 'rockS'), n=7, top=3, ink=False)
        Q.snow_pillow(k, rnd, [(c[0] + math.cos(a) * 0.2, c[1] + math.sin(a) * 0.18) for a in (0.3, 1.9, 3.4, 4.9)], c[2] + 0.18, 0.06, SNOW, over=0.02)
    elif r < 0.31:
        x, y = rnd.uniform(-0.25, 0.25), rnd.uniform(1.0, 1.6)
        Q.banded_pole(k, x, y, ledge - 0.2, ledge + 1.6, 0.03, ('signK', 'netO'), 5)


def _corner_dress(k, rnd, face, ledge):
    Q.spruce(k, rnd, -1.6, 1.6, ledge, 2.2, 0.7, PINE, snow=SNOW, tiers=5, sprays=5, ink=False)


def edge(k, ao):
    Q.edge_set(k, ao, LEVELS, bank_col(11), dress=_bank_dress, corner_dress=_corner_dress, seed=500)


# ================================================================ the gateway, the path, the exit
def gate(k, ao):
    """GateFrame (half width 2.5): an alpine timber gateway: two log pylons on granite footings, braced knee struts, a
    carved crossbeam carrying a little shingled roof under its snow load, the resort's name board, piste markers on
    the pylons; GateShutter: two ledged-and-braced plank leaves with iron straps"""
    k.begin()
    rnd = random.Random(31)
    OW = 1.5
    for s in (-1, 1):
        a, b = sorted((s * OW, s * 2.45))
        cx = (a + b) / 2
        Q.bar(k, a, b, -0.45, 0.45, 0.0, 0.55, 'stoneD', ch=0.04, ink=True)
        Q.log(k, (cx, 0.0, 0.5), (cx, 0.0, 3.6), 0.22, 'wood', 'logE')
        for yy in (-0.33, 0.33):
            k.tube([(cx, yy * 0.6, 0.5), (cx, yy, 0.05)], 0.07, 'woodD', seg=7, ink=False)
        k.tube([(cx - s * 0.18, 0.0, 2.4), (cx - s * 0.75, 0.0, 3.25)], 0.08, 'woodD', seg=7)
        Q.piste_marker(k, cx, 2.1, -0.225, 0.26, 'blue' if s < 0 else 'red')
        k.col(a, b, -0.45, 0.45, 0.0, 3.6)
        # wing: a snow bank stub out to the module edge
        Q.drift(k, rnd, s * 2.47, 0.05, 0.12, 0.42, 0.8, ('snow', 'snowB', 'snowD'))
    Q.log(k, (-2.7, 0.0, 3.62), (2.7, 0.0, 3.62), 0.2, 'wood', 'logE')
    # the little roof: rafters, shingle courses, the snow load
    for s in (-1, 1):
        k.prism([(0.0, 4.55), (s * 0.95, 3.82), (s * 0.95, 3.76), (0.0, 4.49)], -2.9, 2.9, 'woodS')
        for i in range(3):
            t = (i + 0.5) / 3
            y, z = s * 0.95 * t, 4.55 - 0.73 * t
            k.prism([(y - s * 0.12, z + 0.055), (y + s * 0.12, z - 0.035), (y + s * 0.12, z - 0.005), (y - s * 0.12, z + 0.085)], -2.88, 2.88, 'woodD' if i % 2 else 'woodS', ink=False)
        Q.snow_pillow(k, rnd, [(-2.95, 0.0), (2.95, 0.0), (2.95, s * 0.98), (-2.95, s * 0.98)], 4.12 + 0.02, 0.16, SNOW, over=0.05, droop=0.0 if s < 0 else 0.012)
    Q.bar(k, -2.95, 2.95, -0.06, 0.06, 3.82, 4.58, 'woodD', ch=0.01, ink=True)
    for face in (-1, 1):
        y = face * 0.25
        Q.bar(k, -1.35, 1.35, *sorted((y, y + face * 0.05)), 2.95, 3.42, 'woodL', ch=0.012, ink=True)
        k.text('HOCHFIRN', 0.3, 0.0, y + face * 0.056, 3.02, 'woodD', face='y-' if face < 0 else 'y+', font='display', maxw=2.4, shadow='logE')
    for x in (-1.2, 1.2):
        k.tube([(x, -0.2, 3.42), (x, -0.25, 3.5)], 0.008, 'steelD', seg=4, ink=False)
    k.finish('GateFrame', ao=ao)
    k.begin()
    for s in (-1, 1):
        a, b = sorted((s * 1.48, s * 0.02))
        n = 6
        for i in range(n):
            x0 = a + (b - a) * i / n
            Q.bar(k, x0 + 0.004, x0 + (b - a) / n - 0.004, -0.03, 0.03, 0.05, 2.75, 'wood' if i % 2 else 'woodL', ch=0.008, ink=True)
        for z in (0.45, 2.25):
            Q.bar(k, a + 0.04, b - 0.04, -0.07, -0.03, z - 0.08, z + 0.08, 'woodD', ch=0.01, ink=True)
            Q.bar(k, a + 0.06, b - 0.08 if s < 0 else b - 0.06, -0.085, -0.069, z - 0.03, z + 0.03, 'steelD', ch=0.003)
        L = math.hypot(b - a - 0.12, 1.6)
        ang = math.degrees(math.atan2(1.6, b - a - 0.12)) * (1 if s < 0 else -1)
        k.rbr((a + b) / 2, -0.05, 1.35, L, 0.035, 0.13, 'woodD', rot=(0, ang, 0), ch=0.008, ink=False)
    k.cylr(0.0, -0.09, 1.3, 0.05, 0.03, 'steelD', seg=10, rot=(90, 0, 0), ink=False)
    obj = k.finish('GateShutter', ao=False)
    from kit_base import shutter_hull
    shutter_hull(k.pal, obj)
    k.tris[k.prefix + 'GateShutter'] = sum(len(p.vertices) - 2 for p in obj.data.polygons)


def trail_wall(k, name, ao, seed, extra=None, span=0.994):
    """1 m of the path between the zones (the path toward -Y after the turn): a bank of packed snow thrown up by the
    blower, its cut face smooth with the layers of the season showing, a slatted snow fence on its top, a drift at
    its foot"""
    k.begin()
    rnd = random.Random(seed)
    k.push(0, 0, 90)
    pts = []
    for i in range(4):
        x = (-0.5 + i / 3) * span
        j = 0 if abs(x) > 0.49 else 1
        for (y, z) in ((-0.42, 0.0), (0.5, 0.0), (-0.36, 0.9), (0.45, 1.0), (-0.22, 1.55), (0.3, 1.62), (0.05, 1.72)):
            pts.append((x, y + j * rnd.uniform(-0.02, 0.02), z + j * (rnd.uniform(-0.04, 0.04) if z > 0 else 0)))
    UE.hull(k, pts, lambda f: 'snow' if f.normal.z > 0.55 else ('snowB' if f.normal.y < 0 else 'snowD'), ink=False)
    for z in (0.35, 0.72, 1.12):
        Q.bar(k, -0.497, 0.497, -0.43 + z * 0.065 - 0.012, -0.43 + z * 0.065 + 0.004, z - 0.012, z + 0.012, 'driftS', ch=0.004)
    # the snow fence on top
    for x in (-0.48, 0.02):
        Q.bar(k, x, x + 0.06, 0.06, 0.12, 1.4, 2.55, 'woodD', ch=0.008, ink=True)
    for i in range(6):
        x = -0.46 + i * 0.165
        Q.bar(k, x, x + 0.08, 0.0, 0.025, 1.55 + (i % 2) * 0.03, 2.45, 'wood' if i % 2 else 'woodL', ch=0.006)
    for z in (1.75, 2.25):
        Q.bar(k, -0.497, 0.497, 0.025, 0.06, z - 0.03, z + 0.03, 'woodD', ch=0.006)
    Q.drift(k, rnd, 0.0, -0.62, 0.46, 0.16, 0.18, ('snow', 'snowB', 'snowD'))
    if extra:
        extra(k, rnd)
    k.pop()
    k.finish(name, ao=ao)


def _pole(k, rnd):
    """a piste-edge pole: orange and black bands, a red disc with the run's number"""
    Q.banded_pole(k, 0.15, -0.4, 1.5, 2.7, 0.025, ('netO', 'signK'), 6)
    k.lathe([(0.0, 0.0), (0.13, 0.0), (0.13, 0.012), (0.0, 0.012)], 'red', seg=14, x=0.15, y=-0.45, z=2.45, rot=(90, 0, 0), ink=False)
    k.text('7', 0.12, 0.15, -0.468, 2.39, 'paper', face='y-', font='display')


def _spruce(k, rnd):
    Q.spruce(k, rnd, 0.1, 0.3, 1.6, 1.2, 0.42, PINE, snow=SNOW, tiers=4, sprays=5, ink=False)


def trail(k, ao):
    trail_wall(k, 'TrailWall', ao, 3)
    trail_wall(k, 'TrailWall_B', ao, 7, _pole)
    trail_wall(k, 'TrailWall_C', ao, 11, _spruce)
    trail_wall(k, 'TrailEnd', ao, 13, span=0.97)      # the hatch room's back wall (its modules' ends kept clear of each other)


def hatch(k, ao):
    """the exit: the steel hatch of the avalanche-control store let into a concrete kerb in the snow: chequer plate,
    two hinges, a padlocked hasp, the stencil"""
    k.begin()
    rnd = random.Random(4)
    Q.bar(k, -1.3, 1.3, -1.0, 1.0, 0.0, 0.16, 'stoneD', ch=0.04, ink=True)
    Q.bar(k, -1.12, 1.12, -0.82, 0.82, 0.16, 0.22, 'steelD', ch=0.012, ink=True)
    from mathutils import Matrix
    old = k.m.parent
    k.m.parent = old @ Matrix.Translation((0, 0, 0.22)) @ Matrix.Rotation(math.radians(90), 4, 'X')
    Q.corrugated(k, -1.05, 1.05, 0.008, -0.76, 0.76, 'steel', pitch=0.13, depth=0.008, face=1, c2='steelD')
    k.m.parent = old
    for y in (-0.5, 0.5):
        k.cylr(-1.15, y, 0.2, 0.035, 0.24, 'steelD', seg=8, rot=(90, 0, 0), ink=False)
    Q.bar(k, 0.95, 1.05, -0.08, 0.08, 0.22, 0.27, 'steelD', ch=0.006)
    X.ring(k, 1.0, 0.0, 0.28, 0.05, 0.01, 'galv', seg=10, tseg=3, rot=(90, 0, 0))
    k.text('AVALANCHE STORE', 0.1, 0.0, -0.4, 0.242, 'hazY', face='up', font='cond')
    Q.drift(k, rnd, 0.0, 1.2, 1.3, 0.25, 0.25, ('snow', 'snowB', 'snowD'))
    k.finish('Hatch', ao=ao)


def stand(k, ao):
    """the stand: a timber ski rack frame (two trestle legs, the notched top rail, a kick board)"""
    k.begin()
    rnd = random.Random(5)
    for x in (-0.55, 0.55):
        for s in (-1, 1):
            k.tube([(x, s * 0.32, 0.0), (x, s * 0.04, 0.95)], 0.04, 'woodD', seg=7)
        Q.bar(k, x - 0.05, x + 0.05, -0.2, 0.2, 0.45, 0.53, 'wood', ch=0.01)
    Q.bar(k, -0.7, 0.7, -0.08, 0.08, 0.92, 1.04, 'wood', ch=0.015, ink=True)
    for i in range(7):
        x = -0.54 + i * 0.18
        Q.bar(k, x - 0.022, x + 0.022, -0.085, 0.085, 1.0, 1.045, 'woodD', ch=0.004)
    Q.bar(k, -0.7, 0.7, -0.3, -0.27, 0.05, 0.25, 'woodL', ch=0.008, ink=True)
    Q.snow_box(k, rnd, -0.7, 0.7, -0.08, 0.08, 1.04, 0.05, SNOW, over=0.015, droop=0.0)
    k.col(-0.7, 0.7, -0.35, 0.35, 0.0, 1.05)
    k.finish('Stand', ao=ao)


# ================================================================ pines and rocks
def pines(k, ao):
    """Pine_A - D: snow-laden clumps of two or three trees (spruce, fir, a young one at the foot) on a snow mound;
    Pine_S: a lone young spruce"""
    specs = {'Pine_A': [(-0.5, -0.3, 6.8, 1.35, PINE), (0.8, 0.6, 4.6, 1.0, FIR)],
             'Pine_B': [(0.2, -0.2, 8.4, 1.55, FIR), (-0.9, 0.7, 3.2, 0.8, PINE)],
             'Pine_C': [(-0.7, 0.2, 5.6, 1.15, PINE), (0.7, -0.5, 6.4, 1.2, PINE), (0.6, 1.0, 2.6, 0.65, FIR)],
             'Pine_D': [(0.0, 0.0, 9.6, 1.7, PINE), (1.1, -0.9, 1.4, 0.45, FIR)]}
    for i, (name, trees) in enumerate(specs.items()):
        k.begin()
        rnd = random.Random(700 + i)
        for (x, y, h, r, cols) in trees:
            Q.spruce(k, rnd, x, y, 0.0, h, r, cols, snow=SNOW, sprays=6 if r > 1.2 else 5)
        Q.drift(k, rnd, 0.0, 0.0, 1.4, 1.2, 0.32, ('snow', 'snowB', 'snowD'), crest=0.2)
        k.col(-0.9, 0.9, -0.9, 0.9, 0.0, 3.0)
        k.finish(name, ao=ao)
    k.begin()
    rnd = random.Random(760)
    Q.spruce(k, rnd, 0.0, 0.0, 0.0, 3.6, 0.85, PINE, snow=SNOW, sprays=6)
    Q.drift(k, rnd, 0.0, 0.1, 0.8, 0.7, 0.2, ('snow', 'snowB', 'snowD'), crest=0.2)
    k.col(-0.45, 0.45, -0.45, 0.45, 0.0, 2.5)
    k.finish('Pine_S', ao=ao)


def rocks(k, ao):
    """Rocks_A / B: granite boulders half buried in snow, snow pillowed on their tops, a juniper at one's foot"""
    for i, name in enumerate(('Rocks_A', 'Rocks_B')):
        k.begin()
        rnd = random.Random(800 + i)
        spots = [(0.0, 0.0, 0.85, 0.75, 1.05), (0.85, 0.5, 0.5, 0.45, 0.6), (-0.6, 0.6, 0.4, 0.35, 0.45)] if i == 0 else \
                [(-0.2, 0.1, 0.7, 0.85, 0.8), (0.75, -0.4, 0.45, 0.4, 0.5)]
        for j, (x, y, rx, ry, h) in enumerate(spots):
            zb = -0.15 - 0.017 * j
            N.rock(k, rnd, (x, y, zb), rx, ry, h, ('rockL', 'rockG', 'rockS'), n=10, top=5)
            Q.snow_pillow(k, rnd, [(x + math.cos(a) * rx * 0.55, y + math.sin(a) * ry * 0.5) for a in (0.2, 1.4, 2.6, 3.8, 5.0)], zb + h * 0.86, 0.1, SNOW, over=0.04)
        Q.drift(k, rnd, 0.1, -0.2, 1.1, 0.8, 0.28, ('snow', 'snowB', 'snowD'), crest=0.15)
        if i == 1:
            for j in range(3):
                UE.clump(k, rnd, (-0.8 + j * 0.2, -0.6, 0.12), 0.18, UE.leafcol('pineL', 'pine', 'pineD'), lobes=2, n=7, flat=0.6, ink=False)
        k.col(-0.9, 0.9, -0.9, 0.9, 0.0, 1.0)
        k.finish(name, ao=ao)


# ================================================================ the lift line
def chair(k, x, y, z, seat='cladR', ink=True):
    """a fixed-grip three-seat chair hanging from the rope at (x, y, z): the grip, the hanger bar curving down, the seat
    frame and padded seat and back, armrests, the raised safety bar with its footrest"""
    k.rb(x - 0.06, x + 0.06, y - 0.12, y + 0.12, z - 0.12, z + 0.02, 'steelD', ch=0.012, ink=ink)
    k.tube([(x, y, z - 0.1), (x, y + 0.05, z - 0.6), (x, y + 0.25, z - 1.6), (x, y + 0.32, z - 2.05)], 0.035, 'steel', seg=8, ink=ink)
    zs = z - 2.15
    k.tube([(x - 0.8, y + 0.32, zs), (x + 0.8, y + 0.32, zs)], 0.03, 'steel', seg=6, ink=ink)
    k.rb(x - 0.78, x + 0.78, y - 0.18, y + 0.3, zs - 0.06, zs + 0.06, seat, ch=0.03, ink=ink)
    k.rbr(x, y + 0.36, zs + 0.38, 1.56, 0.08, 0.62, seat, rot=(12, 0, 0), ch=0.03, ink=ink)
    for i in (-1, 0, 1):
        Q.bar(k, x + i * 0.52 - 0.22, x + i * 0.52 + 0.22, y - 0.16, y + 0.24, zs + 0.059, zs + 0.075, 'hazK', ch=0.006)
    for s in (-1, 1):
        k.tube([(x + s * 0.8, y + 0.32, zs), (x + s * 0.82, y - 0.15, zs + 0.3), (x + s * 0.82, y + 0.3, zs + 0.32)], 0.022, 'steel', seg=5, ink=False)
    # the safety bar raised, its footrest over the back
    k.tube([(x - 0.86, y + 0.3, zs + 0.36), (x - 0.86, y + 0.15, zs + 1.0), (x + 0.86, y + 0.15, zs + 1.0), (x + 0.86, y + 0.3, zs + 0.36)], 0.02, 'steelD', seg=5, ink=False)
    k.tube([(x, y + 0.15, zs + 1.0), (x, y + 0.5, zs + 1.25)], 0.02, 'steelD', seg=5, ink=False)
    Q.bar(k, x - 0.5, x + 0.5, y + 0.45, y + 0.6, zs + 1.2, zs + 1.27, 'steelD', ch=0.008)


def tower(k, name, ao, cheap=False):
    """a line tower: a tapered tubular steel column on its concrete footing, the crossarm at the top carrying the
    sheave trains (four wheels in rocking frames on each line), the catwalk under them with its rail, a ladder up the
    column, the tower's number plate (the rope sits ROPE_Z over the ground)"""
    k.begin()
    rnd = random.Random(910)
    Q.bar(k, -0.75, 0.75, -0.75, 0.75, -0.2, 0.35, 'stoneD', ch=0.05, ink=True)
    k.lathe([(0.42, 0.336), (0.36, 0.45), (0.3, 1.0), (0.24, ROPE_Z - 1.2), (0.26, ROPE_Z - 0.9)], 'galv', seg=10 if not cheap else 7)
    k.cylr(0.0, 0.0, 0.33, 0.5, 0.06, 'steelD', seg=10, ink=False)
    for i in range(6):
        a = i / 6 * 6.283
        k.cylr(math.cos(a) * 0.44, math.sin(a) * 0.44, 0.38, 0.025, 0.05, 'steel', seg=6, ink=False)
    za = ROPE_Z - 0.75
    Q.bar(k, -ROPE_X - 0.6, ROPE_X + 0.6, -0.16, 0.16, za - 0.32, za, 'galv', ch=0.02, ink=True)
    for s in (-1, 1):
        k.tube([(0.0, 0.0, za - 1.6), (s * 1.6, 0.0, za - 0.32)], 0.07, 'galv', seg=6)
        cx = s * ROPE_X
        Q.bar(k, cx - 0.08, cx + 0.08, -0.08, 0.08, za, za + 0.32, 'steelD', ch=0.01, ink=True)
        if cheap:
            Q.bar(k, cx - 0.06, cx + 0.06, -0.9, 0.9, za + 0.32, ROPE_Z - 0.04, 'steelD', ch=0.01, ink=True)
        else:
            Q.bar(k, cx - 0.05, cx + 0.05, -0.95, 0.95, za + 0.3, za + 0.42, 'steelD', ch=0.01, ink=True)
            for j in range(3):
                y = -0.6 + j * 0.6
                k.cylr(cx + 0.06, y, ROPE_Z - 0.16, 0.13, 0.05, 'hazK', seg=9, rot=(0, 90, 0))
                k.cylr(cx + 0.03, y, ROPE_Z - 0.16, 0.06, 0.12, 'galv', seg=8, rot=(0, 90, 0), ink=False)
            # catwalk grating and rail along the crossarm
            Q.bar(k, cx - 0.55, cx + 0.55, -0.55, -0.2, za - 0.36, za - 0.32, 'steel', ch=0.004)
            X.railing(k, [(cx - 0.55, -0.55), (cx + 0.55, -0.55)], 0.9, 'hazY', 'hazY', every=0.55, z0=za - 0.32, foot=False, ink=False)
    if not cheap:
        for i in range(int((za - 1.0) / 0.5)):
            z = 0.8 + i * 0.5
            k.tube([(-0.17, -0.3, z), (0.17, -0.3, z)], 0.012, 'steelD', seg=4, ink=False)
        for x in (-0.18, 0.18):
            k.tube([(x, -0.3, 0.7), (x, -0.3, za - 0.35)], 0.016, 'steelD', seg=4, ink=False)
            k.tube([(x, -0.3, 1.5), (x * 0.7, -0.2, 1.5)], 0.012, 'steelD', seg=4, ink=False)
        Q.bar(k, -0.2, 0.2, -0.29, -0.27, 2.2, 2.55, 'paper', ch=0.004)
        k.text('12', 0.22, 0.0, -0.295, 2.27, 'signK', face='y-', font='display')
        k.col(-0.45, 0.45, -0.45, 0.45, 0.0, 3.0)
    k.finish(name, ao=ao)


def lift(k, ao):
    tower(k, 'Lift_Tower', ao)
    tower(k, 'Far_Tower', ao, cheap=True)
    # 16 m of haul rope on both lines (scaled by the theme to span tower to tower; the chairs are their own piece)
    k.begin()
    for s in (-1, 1):
        k.tube([(s * ROPE_X, 0.0, 0.0), (s * ROPE_X, 16.0, 0.0)], 0.028, 'steelD', seg=5, ink=False)
    k.finish('Lift_Rope')
    k.begin()
    chair(k, 0.0, 0.0, 0.0, 'cladR')
    k.finish('Lift_Chair')
    # a far chair (seen only up the mountain): the hanger, the seat and its back, cheap
    k.begin()
    k.tube([(0.0, 0.0, -0.05), (0.0, 0.25, -1.6), (0.0, 0.32, -2.05)], 0.04, 'steel', seg=4, ink=False)
    k.rb(-0.78, 0.78, -0.18, 0.3, -2.21, -2.09, 'cladR', ch=0.0)
    k.rb(-0.78, 0.78, 0.3, 0.38, -2.1, -1.5, 'cladR', ch=0.0)
    k.finish('Far_Chair')
    # the summit terminal on the ridge: a return bullwheel under its hood on a steel frame, the timber station hut
    k.begin()
    Q.bar(k, -6.0, 6.0, -4.0, 6.0, -1.5, 0.4, 'stoneD', ch=0.1, ink=True)
    for s in (-1, 1):
        k.tube([(s * 1.6, 0.0, 0.4), (s * 0.6, 0.0, 4.3)], 0.25, 'galv', seg=6)
    k.lathe([(0.0, 4.3), (2.9, 4.4), (3.0, 4.75), (2.6, 5.2), (0.0, 5.35)], 'cladR', seg=16, x=0.0, y=0.0)
    k.lathe([(2.3, 4.0), (2.4, 4.1), (2.3, 4.2)], 'steelD', seg=16, x=0.0, y=0.0, caps=False, ink=False)
    Q.bar(k, -5.5, -2.5, 1.0, 5.5, 0.4, 3.6, 'wood', ch=0.06, ink=True)
    k.prism([(0.6, 3.5), (5.9, 3.5), (3.25, 5.2)], -5.8, -2.2, 'woodS')
    for x in (-5.0, -3.8):
        Q.bar(k, x, x + 0.8, 0.98, 1.0, 1.6, 2.6, 'glassD', ch=0.01)
    k.finish('Top_Station')


# ================================================================ far away
def far(k, ao):
    """Far_Forest (a stand of spruces on a snow knoll), Far_Chalets (a hamlet: chalets with snowy roofs and a chapel),
    Far_Peak_A / B (snow-capped peaks with rock ribs), Backdrop_Range (a long range)"""
    k.begin()
    rnd = random.Random(1001)
    k.hullp([(math.cos(a) * 17, math.sin(a) * 9, -1.5) for a in [i / 10 * 6.283 for i in range(10)]] + [(0, 0, 2.5), (5, 2, 2.0), (-6, -1, 2.2)], 'farsnow', ink=False)
    for i in range(10):
        x, y = rnd.uniform(-14, 14), rnd.uniform(-6, 6)
        h = rnd.uniform(9, 16)
        r = h * 0.24
        z0 = 2.2 * (1 - (x / 17) ** 2 - (y / 9) ** 2) - 0.6
        for t in range(3):
            zb = z0 + h * (0.12 + 0.28 * t)
            rr = r * (1 - 0.28 * t)
            a0 = rnd.uniform(0, 6.28)
            ring = [(x + math.cos(a0 + q * 1.257) * rr, y + math.sin(a0 + q * 1.257) * rr, zb) for q in range(5)]
            k.hullp(ring + [(x, y, zb + h * 0.42)], lambda f: 'farsnow' if f.normal.z > 0.72 else ('farG' if f.normal.x - f.normal.y > -0.3 else 'pineD'), ink=False)
    k.finish('Far_Forest')
    k.begin()
    rnd = random.Random(1002)
    for i in range(6):
        x, y = -18 + i * 7 + rnd.uniform(-1.5, 1.5), rnd.uniform(-5, 5)
        w, d, h = rnd.uniform(5, 7), rnd.uniform(6, 8), rnd.uniform(4, 6)
        Q.bar(k, x - w / 2, x + w / 2, y - d / 2, y + d / 2, -1.0 - 0.03 * i, h, rnd.choice(('wood', 'woodD', 'stone')), ch=0.1)
        k.prism([(y - d / 2 - 0.8, h - 0.2), (y + d / 2 + 0.8, h - 0.2), (y, h + d * 0.36)], x - w / 2 - 0.7, x + w / 2 + 0.7, 'farsnow', ink=False)
        for j in range(2):
            Q.bar(k, x - w / 2 + 0.8 + j * 2.2, x - w / 2 + 1.8 + j * 2.2, y - d / 2 - 0.05, y - d / 2 + 0.01, h * 0.4, h * 0.7, 'glassD', ch=0.02)
    Q.bar(k, 14.0, 18.0, -3.0, 3.0, -1.1, 7.0, 'paper', ch=0.1)
    k.prism([(-3.6, 6.8), (3.6, 6.8), (0.0, 9.0)], 13.6, 18.4, 'farsnow', ink=False)
    Q.bar(k, 18.0, 20.5, -1.25, 1.25, -1.2, 12.0, 'paper', ch=0.08)
    k.cylr(19.25, 0.0, 12.0, 1.4, 4.5, 'cladR', seg=4, r2=0.05, ink=False)
    k.finish('Far_Chalets')
    M = {'rockL': 'farR', 'rock': 'far1', 'rockD': 'farD', 'snowL': 'farsnow', 'snowD': 'far3', 'forest': 'farG'}
    for name, seed, w, d, h, summits, ridges in (('Far_Peak_A', 1101, 230, 170, 150, 3, 5), ('Far_Peak_B', 1102, 170, 140, 115, 2, 4)):
        k.begin()
        rnd = random.Random(seed)
        Q.massif(k, rnd, 0.0, 0.0, w, d, h, M, snowline=0.42, n=12, ridges=ridges, summits=summits, tree=1.0)
        k.finish(name)
    k.begin()
    rnd = random.Random(1103)
    for i in range(4):
        x = -240 + i * 160 + rnd.uniform(-20, 20)
        Q.massif(k, rnd, x, rnd.uniform(-30, 30), rnd.uniform(200, 260), rnd.uniform(150, 200), rnd.uniform(130, 200), M, snowline=0.36, n=10,
                 ridges=rnd.choice((4, 5, 6)), summits=rnd.choice((2, 3)))
    k.finish('Backdrop_Range')


def build(k, ao):
    edge(k, ao)
    gate(k, ao)
    trail(k, ao)
    hatch(k, ao)
    stand(k, ao)
    pines(k, ao)
    rocks(k, ao)
    lift(k, ao)
    far(k, ao)
