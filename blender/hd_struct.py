"""kit-hydrodam structure: the powerhouse front over the tailrace yard (brick bays with tall steel windows, brick
piers, a door), the river parapets (the quay wall down to the water, its coping and rail, lamp posts, a life ring,
a warning board), the rock cut (a retaining wall, the blasted rock face, pines on top), the turbine hall walls
(green dado, cream plaster, clerestory windows, steel columns carrying the crane runway, panels, a door, the
penstock wall), corners, the gate, the passage walls, the hatch, the stand, the gallery rails and stair, the
gallery columns, floor marks, the hall's high-bay lamps (see hd_base.py)."""
import math

import nk_lib as N
from nk_lib import obox, frame_board, shape, circ, i_beam, lamp_fixture
from hd_base import kit, H, WALL, RAIL, DECK, CRANE

TAU = N.TAU
YF = -0.5


# ================================================================ shared shapes
def pine(k, rnd, x, y, z, h, r=1.0):
    """a pine: a tapering trunk with a few bare limbs low down, drooping tiers of needle masses narrowing to the tip"""
    N.U.limb(k, (x, y, z), (x + rnd.uniform(-0.1, 0.1), y + rnd.uniform(-0.1, 0.1), z + h), 0.14 * r, 0.04, 'bark', seg=6)
    for i in range(2):
        a = rnd.uniform(0, TAU)
        zz = z + h * (0.2 + 0.1 * i)
        N.U.limb(k, (x, y, zz), (x + math.cos(a) * 0.6 * r, y + math.sin(a) * 0.6 * r, zz - 0.15), 0.035, 0.015, 'bark', seg=4, ink=False)
    tiers = 4
    for i in range(tiers):
        t = i / tiers
        zz = z + h * (0.34 + 0.6 * t)
        rr = r * (1.25 - 0.95 * t)
        N.U.clump(k, rnd, (x, y, zz), rr, N.U.leafcol('pineL', 'pine', 'pineD'), lobes=3, n=7, flat=0.42)


def boards(z0, z1, every=0.3):
    """board-formed concrete: the form lift lines every `every` m"""
    return [z0 + every * (i + 1) for i in range(int((z1 - z0) / every) - 1)]


def conc_band(z, lines):
    """the colour of board-marked concrete at height z: a darker board every other lift"""
    for i, l in enumerate(lines):
        if z < l:
            return 'concS' if i % 2 else 'conc'
    return 'concS' if len(lines) % 2 else 'conc'


# ================================================================ the powerhouse front (zone 1, north edge)
def ph_front(k, kind):
    """one metre of the powerhouse front: board-marked concrete to 3 m, dark red brick to the coping, a tall steel
    window with depth (Win), a brick pier with a downpipe (Pier), a steel door under a canopy (Door)"""
    BASE, TOP = 3.0, 11.2
    k.bx(-0.5, 0.5, YF + 0.12, 0.5, 0.0, WALL, 'brickD')
    holes = []
    if kind == 'Win':
        holes.append((-0.36, 0.36, 4.0, 10.2))
    elif kind == 'Door':
        holes.append((-0.42, 0.42, 0.12, 2.6))
    lines = boards(0.0, BASE, 0.6)
    N.sheet(k, -0.5, 0.5, 0.0, TOP, YF, holes, lambda x, z: conc_band(z, lines) if z < BASE else 'brick', zcuts=lines + [BASE])
    # the string course over the concrete, the coping cornice
    k.bx(-0.5, 0.5, YF - 0.07, YF + 0.02, BASE, BASE + 0.18, 'concL')
    k.prism([(YF + 0.02, TOP), (YF - 0.08, TOP + 0.08), (YF - 0.12, TOP + 0.6), (YF - 0.06, WALL), (0.5, WALL), (0.5, TOP)], -0.5, 0.5, 'conc')
    k.bx(-0.5, 0.5, YF - 0.125, YF - 0.115, TOP + 0.25, TOP + 0.31, 'concD', ink=False)
    if kind == 'Win':
        N.reveal(k, -0.36, 0.36, 4.0, 10.2, YF, 0.2, 'brickD', back='glass')
        N.glazing(k, -0.36, 0.36, 4.0, 10.2, YF + 0.19, 'frame', t=0.035, mull=(-0.12, 0.12))
        for z in (5.5, 7.0, 8.6):
            k.bx(-0.36, 0.36, YF + 0.165, YF + 0.19, z - 0.018, z + 0.018, 'frame', ink=False)
        k.bx(-0.42, 0.42, YF - 0.08, YF + 0.03, 3.86, 4.0, 'concL')
        k.bx(-0.44, 0.44, YF - 0.05, YF + 0.02, 10.2, 10.5, 'concL')
        k.bx(-0.06, 0.06, YF - 0.065, YF - 0.05, 10.22, 10.48, 'concD', ink=False)
    elif kind == 'Pier':
        k.bx(-0.32, 0.32, YF - 0.12, YF + 0.02, BASE + 0.18, TOP, 'brick')
        for z in (BASE + 0.18, TOP - 0.25):
            k.bx(-0.36, 0.36, YF - 0.16, YF + 0.02, z, z + 0.25, 'concL')
        k.tube((0.42, YF - 0.12, 0.08), (0.42, YF - 0.12, TOP - 0.2), 0.05, 'steelD', seg=8)
        k.bx(0.34, 0.5, YF - 0.25, YF - 0.02, TOP - 0.35, TOP - 0.05, 'steelD')
        for z in (1.4, 4.8, 8.4):
            k.bx(0.38, 0.46, YF - 0.06, YF + 0.004, z, z + 0.05, 'steelD', ink=False)
        k.bx(0.36, 0.48, YF - 0.2, YF - 0.04, 0.0, 0.12, 'steelD')
    elif kind == 'Door':
        N.reveal(k, -0.42, 0.42, 0.12, 2.6, YF, 0.22, 'concD')
        yd = YF + 0.215
        for sx in (-1, 1):
            a, b = sorted((sx * 0.01, sx * 0.4))
            k.bx(a, b, yd - 0.04, yd, 0.12, 2.56, 'blueP')
            k.bx(a + 0.05, b - 0.05, yd - 0.046, yd - 0.04, 1.6, 2.3, 'blueD', ink=False)
            k.bx(a + 0.05, b - 0.05, yd - 0.046, yd - 0.04, 0.3, 1.3, 'blueD', ink=False)
        k.bx(-0.08, -0.03, yd - 0.08, yd - 0.04, 1.1, 1.3, 'steelL', ink=False)
        k.bx(0.03, 0.08, yd - 0.08, yd - 0.04, 1.1, 1.3, 'steelL', ink=False)
        k.bx(-0.55, 0.55, YF - 0.8, YF + 0.02, 2.95, 3.05, 'steelD')
        for sx in (-1, 1):
            obox(k, (sx * 0.5, YF - 0.75, 2.95), (sx * 0.5, YF - 0.02, 2.45), 0.04, 0.04, 'steelD')
        # the high-voltage warning: a yellow triangle with a lightning bolt, the words
        tri = [(-0.22, 3.3), (0.22, 3.3), (0.0, 3.68)]
        shape(k, tri, 'hazY', YF - 0.004, lit='paperW', dark='craneYD')
        shape(k, [(-0.02, 3.62), (0.05, 3.5), (0.0, 3.5), (0.04, 3.36), (-0.05, 3.52), (0.0, 3.52)], 'hazK', YF - 0.008, ink=None)
        k.text('DANGER', 0.06, 0.0, YF - 0.006, 3.72, 'redP', font='display', maxw=0.4, shadow=None)
        lamp_fixture(k, 0.0, 2.75, YF - 0.005, 'steelD', 'galv', lens='lens', w=0.22, h=0.12, d=0.1)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, H)


# ================================================================ the river parapets (zone 1, south and east)
def parapet(k, kind):
    """one metre of the river parapet: the quay wall running down 7 m to the river (wet and stained at the
    waterline), a chamfered coping, a galvanised rail on stub posts; a flood light post, a life ring cabinet or a
    warning board"""
    k.bx(-0.5, 0.5, YF + 0.06, 0.5, -7.0, 0.95, 'conc')
    lines = boards(0.0, 0.95, 0.3)
    N.sheet(k, -0.5, 0.5, 0.0, 0.95, YF, [], lambda x, z: conc_band(z, lines), zcuts=lines)
    N.sheet(k, -0.5, 0.5, -7.0, 0.95, 0.5, [], lambda x, z: 'concW' if z < -5.6 else ('concS' if z < -4.8 else 'conc'), s=1, zcuts=(-5.6, -4.8))
    k.prism([(YF - 0.05, 0.975), (0.55, 0.95), (0.55, 1.08), (0.5, 1.14), (YF, 1.14), (YF - 0.05, 1.08)], -0.5, 0.5, 'concL')
    for x in (-0.25, 0.25):
        k.bx(x - 0.03, x + 0.03, -0.03, 0.03, 1.14, 1.4, 'galvD', ink=False)
    k.tube((-0.5, 0.0, 1.42), (0.5, 0.0, 1.42), 0.03, 'galv', seg=8)
    if kind == 'Lamp':
        k.bb(-0.14, 0.14, -0.14, 0.14, 1.14, 1.2, 'galvD', ink=False)
        k.cylz(0.0, 0.0, 1.2, 6.2, 0.07, 'galv', seg=8, r2=0.05)
        k.tube((0.0, 0.0, 6.1), (0.0, -0.6, 6.25), 0.03, 'galv', seg=6)
        k.bb(-0.18, 0.18, -0.85, -0.45, 6.1, 6.32, 'steelD')
        k.bx(-0.15, 0.15, -0.82, -0.48, 6.08, 6.1, 'lens', ink=False)
    elif kind == 'Ring':
        k.bb(-0.32, 0.32, YF - 0.16, YF, 1.6, 2.4, 'redP')
        k.tube((-0.25, YF - 0.06, 1.14), (-0.25, YF - 0.06, 1.65), 0.025, 'galvD', seg=6)
        k.tube((0.25, YF - 0.06, 1.14), (0.25, YF - 0.06, 1.65), 0.025, 'galvD', seg=6)
        N.ring_shape(k, 0.0, 2.0, 0.17, 0.29, 'paperW', YF - 0.165, n=16, seg_c='redP')
        k.text('LIFEBUOY', 0.05, 0.0, YF - 0.168, 2.31, 'paperW', font='display', maxw=0.5)
    elif kind == 'Sign':
        for x in (-0.32, 0.32):
            k.tube((x, YF - 0.04, 1.14), (x, YF - 0.04, 2.4), 0.025, 'galvD', seg=6)
        yb = frame_board(k, -0.42, 0.42, 1.55, 2.35, YF - 0.07, 'paperW', 'redP', d=0.025, bw=0.035)
        k.text('DANGER', 0.13, 0.0, yb - 0.006, 2.12, 'redP', font='display', maxw=0.7)
        k.text('DEEP FAST WATER', 0.07, 0.0, yb - 0.006, 1.94, 'hazK', font='display', maxw=0.72, shadow=None)
        k.text('SIRENS MAY SOUND', 0.05, 0.0, yb - 0.006, 1.7, 'hazK', font='sans', maxw=0.7, shadow=None)
        N.U.limb(k, (-0.18, yb - 0.006, 1.79), (0.18, yb - 0.006, 1.79), 0.008, 0.008, 'blueP', seg=4, ink=False)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, H)


# ================================================================ the rock cut (zone 1, west edge)
def rock_cut(k, v):
    """one metre of the rock cut: a battered concrete retaining wall with weep holes and a capping beam, the blasted
    rock face above it set back, grass and a pine (A), boulders (B) or shrubs (C) on top"""
    rnd = N.seeded(70 + v * 13)
    k.bx(-0.5, 0.5, YF + 0.1, 0.5, 0.0, 3.6, 'concD')
    k.prism([(YF, 0.0), (YF + 0.22, 3.4), (0.5, 3.4), (0.5, 0.0)], -0.5, 0.5, 'conc', axis='x')
    k.bx(-0.5, 0.5, YF + 0.12, 0.5, 3.4, 3.62, 'concL')
    for (x, z) in ((-0.2 + 0.1 * v, 0.7), (0.25 - 0.1 * v, 2.1)):
        yy = YF + 0.22 * z / 3.4
        k.poly([(x - 0.04, yy - 0.003, z - 0.04), (x + 0.04, yy - 0.003, z - 0.04), (x + 0.04, yy - 0.003, z + 0.04), (x - 0.04, yy - 0.003, z + 0.04)], 'hazK', (0, -1, 0.07))
        k.poly([(x - 0.05, yy - 0.004, z - 0.32), (x + 0.05, yy - 0.004, z - 0.32), (x + 0.04, yy - 0.004, z - 0.05), (x - 0.04, yy - 0.004, z - 0.05)], 'concW', (0, -1, 0.07))
    # the rock face: three jittered rows of points leaning back from the capping beam to the top of the cut
    pts = []
    for (z, yb) in ((3.62, -0.15), (6.0, 0.05), (8.6, 0.3)):
        for x in (-0.5, -0.17, 0.17, 0.5):
            jit = 0.0 if abs(x) > 0.49 else rnd.uniform(-0.12, 0.12)
            pts.append((x, yb + jit, z + (rnd.uniform(-0.3, 0.3) if abs(x) < 0.49 else 0.0)))
    pts += [(x, 0.5, z) for x in (-0.5, 0.5) for z in (3.62, 8.6)]
    k.hull(pts, lambda f: 'rockL' if f.normal.z > 0.4 else ('rockD' if f.calc_center_median().z < 5.0 else 'rock'))
    N.grid_paint(k, -0.5, 0.5, 0.3, 0.5, 8.6, 2, 1, lambda i, j, u, w: 'grass' if (i + v) % 2 else 'grassD')
    if v == 0:
        pine(k, rnd, 0.0, 0.42, 8.55, 5.5, r=0.95)
    elif v == 1:
        N.U.rock(k, rnd, (0.05, 0.4, 8.55), 0.42, 0.3, 0.5, 'rockL', n=7, top=3)
        N.U.clump(k, rnd, (-0.3, 0.42, 8.85), 0.32, N.U.leafcol('grass', 'grassD', 'pineD'), lobes=2, n=6, flat=0.6)
    else:
        for x in (-0.25, 0.22):
            N.U.clump(k, rnd, (x, 0.4, 8.9), 0.4, N.U.leafcol('pineL', 'pine', 'pineD'), lobes=2, n=7, flat=0.7)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, H)


# ================================================================ the turbine hall walls (zone 2)
def hall(k, kind):
    """one metre of the turbine hall wall: a dark skirting, the green dado to 2.2 m, cream plaster to the roof, the
    crane runway girder on its corbel line at 8 m; a clerestory window (Win), a steel column (Col), a fire point
    (Panel), a door (Door), the penstock wall with its anchor plate (Pen), a plain end beside a corner (End)"""
    k.bx(-0.5, 0.5, YF + 0.1, 0.5, 0.0, WALL, 'creamD')
    holes = [(-0.38, 0.38, 6.8, 8.6)] if kind == 'Win' else ([(-0.42, 0.42, 0.0, 2.5)] if kind == 'Door' else [])
    N.sheet(k, -0.5, 0.5, 0.0, WALL, YF, holes, lambda x, z: 'rubber' if z < 0.15 else ('genG' if z < 2.2 else ('genGD' if z < 2.28 else 'cream')),
            zcuts=(0.15, 2.2, 2.28))
    if kind == 'End':
        # the end and side walls beside a corner: nothing stands proud (the long walls' runway and trays run past)
        for z in (3.2, 6.4, 9.6):
            k.bx(-0.5, 0.5, YF - 0.004, YF + 0.004, z - 0.012, z + 0.012, 'creamD', ink=False)
        k.col(-0.5, 0.5, -0.5, 0.5, 0.0, H)
        return
    # the runway girder and its rail at the crane height, a cable tray along the wall under it
    # (everything standing proud stops 4 mm short of the module ends: the end wall beside a corner meets it there)
    E = 0.496
    i_beam(k, (-E, YF - 0.3, CRANE + 0.275), (E, YF - 0.3, CRANE + 0.275), 0.55, 0.36, 'craneYD')
    k.bx(-E, E, YF - 0.33, YF - 0.27, CRANE + 0.55, CRANE + 0.62, 'steelD', ink=False)
    k.bx(-E, E, YF - 0.06, YF + 0.004, CRANE - 0.12, CRANE - 0.06, 'craneYD', ink=False)
    k.bx(-E, E, YF - 0.34, YF - 0.02, 4.2, 4.24, 'galvD', ink=False)
    k.bx(-E, E, YF - 0.34, YF - 0.3, 4.24, 4.34, 'galvD', ink=False)
    for i, c in enumerate(('cableB', 'cableO', 'cableB')):
        k.tube((-E, YF - 0.25 + i * 0.07, 4.28), (E, YF - 0.25 + i * 0.07, 4.28), 0.025, c, seg=5, ink=False)
    # the upper wall: a string course at 5.6 m, the lighting conduit on its saddles under it, a shallow panel joint
    # every module (the hall's precast cladding), so the cream wall above the trays reads as built, not painted
    k.bx(-E, E, YF - 0.05, YF + 0.004, 5.56, 5.7, 'creamD', ink=False)
    k.bx(-E, E, YF - 0.06, YF - 0.045, 5.52, 5.56, 'creamD', ink=False)
    k.tube((-E, YF - 0.09, 5.38), (E, YF - 0.09, 5.38), 0.025, 'galvD', seg=5, ink=False)
    # the pipe runs along the wall: cooling water (blue) and lubricating oil (green) on brackets, a flange per module
    if kind != 'Pen':
        k.tube((-E, YF - 0.2, 3.05), (E, YF - 0.2, 3.05), 0.11, 'blueP', seg=10)
        k.tube((-E, YF - 0.18, 3.42), (E, YF - 0.18, 3.42), 0.07, 'genG', seg=8)
        k.tube((-0.03, YF - 0.2, 3.05), (0.03, YF - 0.2, 3.05), 0.15, 'blueD', seg=10, ink=False)
        k.bx(-0.04, 0.04, YF - 0.33, YF + 0.004, 2.88, 2.93, 'steelD', ink=False)
        k.bx(-0.04, 0.04, YF - 0.27, YF + 0.004, 3.3, 3.34, 'steelD', ink=False)
    if kind == 'Win':
        N.reveal(k, -0.38, 0.38, 6.8, 8.6, YF, 0.16, 'creamD', back='glass')
        N.glazing(k, -0.38, 0.38, 6.8, 8.6, YF + 0.15, 'frame', t=0.03, mull=(0.0,))
        k.bx(-0.38, 0.38, YF + 0.13, YF + 0.15, 7.69, 7.71, 'frame', ink=False)
        k.bx(-0.42, 0.42, YF - 0.06, YF + 0.02, 6.7, 6.8, 'creamD')
    elif kind == 'Col':
        k.bx(-0.2, 0.2, YF - 0.34, YF - 0.3, 0.0, CRANE - 0.02, 'craneY')
        k.bx(-0.2, 0.2, YF - 0.04, YF, 0.0, CRANE - 0.02, 'craneY')
        k.bx(-0.018, 0.018, YF - 0.3, YF - 0.04, 0.0, CRANE - 0.02, 'craneYD')
        k.prism([(YF - 0.04, CRANE - 1.1), (YF - 0.04, CRANE - 0.02), (YF - 0.34, CRANE - 0.02), (YF - 0.34, CRANE - 0.3)], -0.012, 0.012, 'craneYD', ink=False)
        k.bx(-0.26, 0.26, YF - 0.4, YF + 0.004, 0.0, 0.05, 'steelD')
        for x in (-0.18, 0.18):
            k.cylz(x, YF - 0.36, 0.05, 0.09, 0.025, 'steelL', seg=6, ink=False)
        for z in (2.6, 5.4):
            k.bx(-0.16, 0.16, YF - 0.345, YF - 0.338, z, z + 0.12, 'hazK', ink=False)
    elif kind == 'Panel':
        k.bb(-0.36, 0.36, YF - 0.2, YF, 0.7, 1.9, 'redP')
        k.bx(-0.3, 0.3, YF - 0.205, YF - 0.2, 0.78, 1.82, 'redD', ink=False)
        k.pane(-0.24, 0.24, 1.0, 1.7, YF - 0.208, -1)
        N.ring_shape(k, 0.0, 1.35, 0.12, 0.2, 'redD', YF - 0.214, n=12, ink=None)
        yb = frame_board(k, -0.3, 0.3, 2.4, 2.75, YF - 0.002, 'redP', 'paperW', d=0.02, bw=0.02)
        k.text('FIRE POINT', 0.1, 0.0, yb - 0.006, 2.5, 'paperW', font='display', maxw=0.52)
        k.cylz(0.3, YF - 0.12, 0.3, 0.68, 0.08, 'redP', seg=10)
        k.cylz(0.3, YF - 0.12, 0.68, 0.74, 0.03, 'hazK', seg=6, ink=False)
    elif kind == 'Door':
        N.reveal(k, -0.42, 0.42, 0.0, 2.5, YF, 0.2, 'creamD')
        yd = YF + 0.195
        k.bx(-0.4, 0.4, yd - 0.04, yd, 0.0, 2.46, 'genGD')
        k.pane(-0.18, 0.18, 1.5, 2.1, yd - 0.041, -1)
        k.bx(0.24, 0.32, yd - 0.08, yd - 0.04, 1.05, 1.12, 'steelL', ink=False)
        yb = frame_board(k, -0.3, 0.3, 2.62, 2.9, YF - 0.002, 'lensG', 'paperW', d=0.02, bw=0.02)
        k.text('EXIT', 0.14, 0.0, yb - 0.006, 2.68, 'paperW', font='display', maxw=0.5)
    elif kind == 'Pen':
        # where a penstock comes through the wall: the steel liner's anchor ring, its bolts, a painted unit number
        k.bx(-0.5, 0.5, YF - 0.12, YF + 0.004, 0.0, 3.4, 'concL')
        k.bx(-0.5, 0.5, YF - 0.16, YF - 0.12, 3.3, 3.4, 'concD', ink=False)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, H)


# ================================================================ corners
def corner(k, style):
    """a corner cell (the inner corner at +X, -Y): a concrete pier to the roof for the buildings, a parapet post for
    the river side, a rock buttress for the cut"""
    if style == 'PH':
        k.bx(-0.5, 0.5, -0.5, 0.5, 0.0, WALL, 'conc')
        k.bx(0.2, 0.5, -0.5, -0.2, 0.0, WALL - 0.4, 'concL')
    elif style == 'Hall':
        k.bx(-0.5, 0.5, -0.5, 0.5, 0.0, WALL, 'cream')
        k.bx(0.3, 0.5, -0.5, -0.3, 0.15, 2.2, 'genG', ink=False)
        k.bx(0.3, 0.5, -0.5, -0.3, 0.0, 0.15, 'rubber', ink=False)
    else:
        k.bx(-0.5, 0.5, -0.5, 0.5, -7.0, 0.95, 'conc')
        k.bb(-0.5, 0.5, -0.5, 0.5, 0.95, 1.2, 'concL')
        k.bb(0.3, 0.5, -0.5, -0.3, 1.2, 1.5, 'galvD')
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, H)


def build_walls(pal, ao):
    for kind in ('Win', 'Pier', 'Door'):
        k = kit(pal).begin(); ph_front(k, kind); k.finish('PH_' + kind, ao=ao)
    for kind in ('A', 'Lamp', 'Ring', 'Sign'):
        k = kit(pal).begin(); parapet(k, kind); k.finish('Par_' + kind, ao=ao)
    for v in range(3):
        k = kit(pal).begin(); rock_cut(k, v); k.finish('Rock_' + 'ABC'[v], ao=ao)
    for kind in ('Win', 'Col', 'Panel', 'Door', 'Pen', 'End'):
        k = kit(pal).begin(); hall(k, kind); k.finish('Hall_' + kind, ao=ao)
    for style in ('PH', 'Hall', 'Par'):
        k = kit(pal).begin(); corner(k, style); k.finish('Corner_' + style, ao=ao)


# ================================================================ gate, passage, hatch, stand
def build_gate(pal, ao):
    """the gate: a concrete portal over the 3 m opening rising as a gatehouse to the roof line (12 m), the roller
    door box over the opening, the ARDEN FALLS name board with the station's emblem, a lamp, the exit sign on the
    back; the shutter: a ribbed steel roller door"""
    k = kit(pal).begin()
    for sx in (-1, 1):
        a, b = sorted((sx * 1.5, sx * 2.5))
        k.bx(a, b, -0.5, 0.5, 0.0, WALL, 'conc')
        lines = boards(0.0, 3.6)
        for yy, s in ((-0.5, -1), (0.5, 1)):
            N.sheet(k, a, b, 0.0, 3.6, yy, [], lambda x, z: conc_band(z, lines), s=s, zcuts=lines)
        k.bx(a - 0.04, b + 0.04, -0.54, 0.54, 3.6, 3.75, 'concL')
    k.bx(-1.5, 1.5, -0.5, 0.5, 3.75, WALL, 'conc')
    k.bx(-2.55, 2.55, -0.62, 0.62, WALL - 0.6, WALL, 'concL')
    k.bb(-1.55, 1.55, -0.85, -0.5, 3.6, 4.15, 'steelD')
    k.bx(-1.45, 1.45, -0.86, -0.84, 3.68, 4.07, 'steel', ink=False)
    # the name board and emblem (a dam's arch over three water lines)
    yb = frame_board(k, -1.9, 1.9, 5.0, 6.4, -0.5, 'blueD', 'paperW', d=0.05, bw=0.06)
    k.text('ARDEN FALLS', 0.36, 0.25, yb - 0.006, 5.75, 'paperW', font='display', maxw=2.9)
    k.text('HYDRO  POWER STATION', 0.17, 0.25, yb - 0.006, 5.3, 'craneY', font='display', maxw=2.9)
    em = circ(-1.45, 5.7, 0.32, 16)
    shape(k, em, 'paperW', yb - 0.004, lit='paperW', dark='glassL')
    shape(k, [(-1.72, 5.62), (-1.45, 5.92), (-1.18, 5.62), (-1.26, 5.62), (-1.45, 5.82), (-1.64, 5.62)], 'concD', yb - 0.008, ink=None)
    for i in range(3):
        z = 5.46 + i * 0.07
        shape(k, [(-1.66, z), (-1.24, z), (-1.24, z + 0.03), (-1.66, z + 0.03)], 'blueP', yb - 0.008, ink=None)
    lamp_fixture(k, 0.0, 4.5, -0.5, 'steelD', 'galv', lens='lens')
    k.bx(-0.5, 0.5, 0.5, 0.55, 4.3, 4.7, 'paperW')
    k.qy(-0.46, 0.46, 4.33, 4.67, 0.554, 1, 'lensG')
    N.ib_text.draw(k, 'EXIT', 0.0, 0.558, 4.38, 0.22, 'paperW', face='y+', font='display', shadow='ink')
    for z in (7.4, 9.4):
        k.bx(-0.6, 0.6, -0.54, -0.5, z, z + 0.05, 'concD', ink=False)
    k.col(-2.5, -1.5, -0.5, 0.5, 0.0, 3.6)
    k.col(1.5, 2.5, -0.5, 0.5, 0.0, 3.6)
    k.finish('GateFrame', ao=ao)
    k = kit(pal).begin()
    Hs, n = 3.05, 14
    for i in range(n):
        z = 0.3 + (i + 0.5) * (Hs - 0.3) / n
        k.bx(-1.5, 1.5, -0.05, 0.05, z - (Hs - 0.3) / n / 2 + 0.006, z + (Hs - 0.3) / n / 2 - 0.006, 'steel' if i % 2 else 'steelL')
    for i in range(10):
        k.bx(-1.5 + i * 0.3, -1.2 + i * 0.3, -0.06, 0.06, 0.02, 0.3, 'hazK' if i % 2 else 'hazY')
    k.text('KEEP CLEAR', 0.22, 0.0, -0.056, 1.6, 'hazK', font='display', maxw=2.0, shadow=None)
    obj = k.finish('GateShutter', ao=False, bevel=0.0)
    N.ib_lib.strip_hull(obj)
    from kit_base import shutter_hull
    shutter_hull(pal, obj, h=Hs, w=3.0, d=0.12)
    # the passage walls (1 m along Blender Y, inner face +X): concrete to the roof, cable trays, a pipe, lamps, signs
    for name in ('TrailWall', 'TrailWall_B', 'TrailWall_C'):
        k = kit(pal).begin()
        k.bx(-0.3, 0.0, -0.5, 0.5, 0.0, WALL, 'concD')
        lines = boards(0.0, WALL, 1.2)
        with k.at(0.0, 0.0, 0.0, -90):
            N.sheet(k, -0.5, 0.5, 0.0, WALL, 0.0, [], lambda x, z: 'genG' if z < 2.0 else conc_band(z, lines), zcuts=[2.0] + [l for l in lines if l > 2.0])
        k.bx(0.0, 0.3, -0.5, 0.5, 3.2, 3.24, 'galvD', ink=False)
        k.bx(0.26, 0.3, -0.5, 0.5, 3.24, 3.34, 'galvD', ink=False)
        for i, c in enumerate(('cableB', 'cableO')):
            k.tube((0.08 + i * 0.08, -0.5, 3.28), (0.08 + i * 0.08, 0.5, 3.28), 0.028, c, seg=5, ink=False)
        k.tube((0.2, -0.5, 2.6), (0.2, 0.5, 2.6), 0.06, 'blueP', seg=8)
        if name == 'TrailWall_B':
            with k.at(0.0, 0.0, 0.0, 90):
                lamp_fixture(k, 0.0, 2.25, 0.0, 'steelD', 'galv', lens='lens', w=0.24, h=0.12, d=0.1)
            k.bx(0.16, 0.24, -0.04, 0.04, 2.54, 2.66, 'blueD', ink=False)
        elif name == 'TrailWall_C':
            with k.at(0.0, 0.0, 0.0, 90):
                yb = frame_board(k, -0.34, 0.34, 1.3, 1.85, 0.0, 'paperW', 'blueD', d=0.02, bw=0.03)
                k.text('TURBINE HALL', 0.08, 0.0, yb - 0.006, 1.66, 'blueD', font='display', maxw=0.6)
                k.text('EAR DEFENDERS', 0.05, 0.0, yb - 0.006, 1.5, 'hazK', font='sans', maxw=0.6, shadow=None)
                k.text('MUST BE WORN', 0.05, 0.0, yb - 0.006, 1.4, 'hazK', font='sans', maxw=0.6, shadow=None)
        k.finish(name, ao=ao)
    # the exit hatch: a drainage gallery hatch in a concrete plinth, hazard ring, handwheel
    k = kit(pal).begin()
    k.cylz(0, 0, 0.0, 0.08, 1.25, 'concD', seg=20)
    for i in range(20):
        a0, a1 = i / 20 * TAU, (i + 1) / 20 * TAU
        k.poly([(math.cos(a0) * 0.98, math.sin(a0) * 0.98, 0.083), (math.cos(a1) * 0.98, math.sin(a1) * 0.98, 0.083),
                (math.cos(a1) * 1.16, math.sin(a1) * 1.16, 0.083), (math.cos(a0) * 1.16, math.sin(a0) * 1.16, 0.083)], 'hazY' if i % 2 else 'hazK', (0, 0, 1))
    k.cylz(0, 0, 0.08, 0.16, 0.86, 'steel', seg=20)
    N.valve_wheel(k, (0, 0, 0.2), (0, 0, 1), 0.32, 'redP', spokes=3)
    k.bb(-0.2, 0.2, 0.8, 0.95, 0.08, 0.2, 'steelD')
    k.finish('Hatch', ao=ao)
    k = kit(pal).begin()
    k.bb(-0.48, 0.48, -0.48, 0.48, 0.0, 0.1, 'steelD')
    k.bb(-0.44, 0.44, -0.4, 0.4, 0.1, 0.5, 'redP')
    k.bb(-0.46, 0.46, -0.42, 0.42, 0.48, 0.54, 'redD')
    for z in (0.18, 0.28, 0.38):
        k.bx(-0.4, 0.4, -0.404, -0.4, z, z + 0.07, 'redD', ink=False)
        k.bx(-0.08, 0.08, -0.414, -0.403, z + 0.025, z + 0.045, 'steelL', ink=False)
    k.col(-0.48, 0.48, -0.48, 0.48, 0.0, 0.54)
    k.finish('Stand', ao=ao)


# ================================================================ gallery rails, stair, columns, lamps
def build_access(pal, ao):
    def rail(k, y0, y1):
        k.tube((0, y0, RAIL - 0.025), (0, y1, RAIL - 0.025), 0.025, 'hazY', seg=8)
        k.tube((0, y0, RAIL * 0.52), (0, y1, RAIL * 0.52), 0.02, 'hazY', seg=8)
        k.bx(-0.006, 0.006, y0, y1, 0.004, 0.15, 'hazY', ink=False)
        for yc in ((y0 + y1) / 2,) if y1 - y0 < 0.6 else (y0 + 0.25, y1 - 0.25):
            k.tube((0, yc - 0.035, RAIL - 0.025), (0, yc + 0.035, RAIL - 0.025), 0.034, 'hazY', seg=8, ink=False)
    k = kit(pal).begin(); rail(k, -0.5, 0.5); k.col(-0.05, 0.05, -0.5, 0.5, 0.0, RAIL); k.finish('RailFull', ao=ao)
    k = kit(pal).begin(); rail(k, -0.5, -0.075); k.col(-0.05, 0.05, -0.5, 0.0, 0.0, RAIL); k.finish('RailHalf', ao=ao)
    k = kit(pal).begin()
    k.tube((0, 0, 0), (0, 0, RAIL), 0.03, 'hazY', seg=8)
    k.sph(0, 0, RAIL, 0.035, 'hazY')
    k.bb(-0.07, 0.07, -0.07, 0.07, 0.0, 0.02, 'hazY', ink=False)
    k.finish('RailPost', ao=ao)
    k = kit(pal).begin()
    N.stair(k, 1.6, 7.0, DECK, 12, 'galvD', 'craneY', 'hazY', nose='hazY')
    k.finish('Stair', ao=ao)
    # a gallery column: a steel H column on a base plate, a cap plate under the deck, a bracing knee
    k = kit(pal).begin()
    k.bx(-0.15, 0.15, -0.15, -0.12, 0.0, DECK - 0.42, 'craneY')
    k.bx(-0.15, 0.15, 0.12, 0.15, 0.0, DECK - 0.42, 'craneY')
    k.bx(-0.014, 0.014, -0.12, 0.12, 0.0, DECK - 0.42, 'craneYD')
    k.bb(-0.26, 0.26, -0.26, 0.26, 0.0, 0.04, 'steelD')
    k.bx(-0.22, 0.22, -0.22, 0.22, DECK - 0.44, DECK - 0.4, 'steelD')
    for sy in (-1, 1):
        k.cylz(0.17, sy * 0.17, 0.04, 0.08, 0.025, 'steelL', seg=6, ink=False)
        k.cylz(-0.17, sy * 0.17, 0.04, 0.08, 0.025, 'steelL', seg=6, ink=False)
    for z in (0.5, 0.7):
        k.bx(-0.152, 0.152, -0.155, -0.15, z, z + 0.1, 'hazK', ink=False)
    k.col(-0.2, 0.2, -0.2, 0.2, 0.0, DECK - 0.4)
    k.finish('DeckColumn', ao=ao)
    # the hall's high-bay lamp (hangs from the 12 m roof on its drop rod): a ribbed reflector, a gear box, the lens
    k = kit(pal).begin()
    k.tube((0, 0, 0.0), (0, 0, -1.2), 0.02, 'steelD', seg=6, ink=False)
    k.bb(-0.12, 0.12, -0.12, 0.12, -1.42, -1.2, 'steelD')
    k.hull([(math.cos(a) * 0.18, math.sin(a) * 0.18, -1.42) for a in [i / 10 * TAU for i in range(10)]] +
           [(math.cos(a) * 0.42, math.sin(a) * 0.42, -1.8) for a in [i / 10 * TAU for i in range(10)]], 'galv')
    k.cylz(0, 0, -1.83, -1.8, 0.38, 'lampW', seg=10, ink=False)
    for i in range(10):
        a = i / 10 * TAU
        k.tube((math.cos(a) * 0.19, math.sin(a) * 0.19, -1.44), (math.cos(a) * 0.43, math.sin(a) * 0.43, -1.78), 0.008, 'galvD', seg=3, ink=False)
    k.bb(-0.3, 0.3, -0.3, 0.3, -0.06, 0.0, 'galvD', ink=False)
    k.finish('HallLamp', ao=False)


# ================================================================ floor marks (layer 0.01)
def build_marks(pal, ao):
    rnd = N.seeded(5)
    worn = {(i, j) for i in range(16) for j in range(3) if rnd.random() < 0.1}
    k = kit(pal).begin()
    N.grid_paint(k, -0.5, 0.5, -0.06, 0.06, 0.004, 16, 3, lambda i, j, u, v: 'concD' if (i, j) in worn else 'hazY',
                 jit=lambda i, j: (0.0, (rnd.uniform(-0.006, 0.006) if j in (0, 3) else 0.0)))
    k.finish('F_Line')
    k = kit(pal).begin()
    N.grid_paint(k, -0.48, 0.48, -0.48, 0.48, 0.003, 8, 8,
                 lambda i, j, u, v: 'hazY' if (i in (0, 7) or j in (0, 7) or int((u + v) * 3) % 2 == 0) else 'hazK')
    k.finish('F_Hatch')
    # a cable trench cover: chequer plates in a steel frame, a lifting key hole
    k = kit(pal).begin()
    N.grid_paint(k, -0.48, 0.48, -0.42, 0.42, 0.003, 4, 6, lambda i, j, u, v: 'galvD' if (i in (0, 3) or j in (0, 5)) else ('steel' if (i + j) % 2 else 'galv'))
    k.finish('F_Trench')


def build_struct(pal, ao):
    import hd_pass
    hd_pass.build(pal, ao)
    build_walls(pal, ao)
    build_gate(pal, ao)
    build_access(pal, ao)
    build_marks(pal, ao)
