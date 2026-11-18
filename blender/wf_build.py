"""kit-windfarm structures and site plant (built with nm_kit.NKit).

Landmark_Turbine [8, 8]: a turbine's foundation, tower (58 m, flanged sections, the door, the stair and landing up to
it with their rails, the number), the nacelle (cooling fins, the anemometer and vane, the aviation light, the yaw
ring); Rotor: the spinner and three twisted, tapering blades with red tips (34 m), placed and turned by the theme.
Landmark_Control [16, 10] (+ Landmark_ControlRoof): the substation control building: coursed gritstone walls, steel
double doors with louvres, barred windows, the plaque, danger boards, the slate roof with its ridge and vent.
Substation [12, 10]: the main transformer (tank, radiator banks, conservator, ribbed bushings), the gantry with its
insulator strings, the breaker, instrument transformers. MetMast [3, 3]: the met mast (triangular lattice, booms,
cup anemometers and vanes, guys). Site plant: Blade [24, 4] (a delivered blade on its transport cradles), TowerSec
[12, 5] (a tower section on its saddles), Cabin [6, 3], Drums [2, 2] (cable drums), Bags [2, 2] (bulk bags of
aggregate), Kiosk [3, 2] (the turbine's transformer kiosk), SignBoard [3, 1] (the site safety board). The work sites: Crane [8, 4]
(a mobile crane on its outriggers, the boom raised over the blade's root), Gen [3, 2] (the site generator), Pallets
[3, 2] (stacked blocks, timber, ducts)."""
import math
import random

from mathutils import Matrix

import nm_kit as N
import nm58_kit as X
import nm62_kit as Q
from nm_kit import EMB

HUB = (0.0, -3.4, 59.2)    # the rotor's hub centre over the turbine's origin (the rotor faces -Y)


# ================================================================ the turbine
def turbine(k, ao):
    k.begin()
    rnd = random.Random(2401)
    # foundation: the plinth (walkable step), the bolt ring, the earthing studs
    k.lathe([(0.0, 0.3), (3.4, 0.3), (3.5, 0.24), (3.5, -0.1)], 'conc', seg=16)
    k.lathe([(2.3, 0.3), (2.45, 0.3), (2.45, 0.34), (2.3, 0.34)], 'concD', seg=16, ink=False, caps=False)
    for i in range(16):
        a = i / 16 * 2 * math.pi
        k.cylr(math.cos(a) * 2.35, math.sin(a) * 2.35, 0.31, 0.04, 0.06, 'steelD', seg=6, ink=False)
    for (x, y) in ((-2.4, -2.4), (2.4, -2.4), (-2.4, 2.4), (2.4, 2.4)):
        k.wcol(x - 1.0, x + 1.0, y - 1.0, y + 1.0, 0.0, 0.3)
    k.wcol(-1.4, 1.4, -3.4, 3.4, 0.0, 0.3)
    k.wcol(-3.4, 3.4, -1.4, 1.4, 0.0, 0.3)
    # the tower: tapered, flanged at its section joints
    k.lathe([(2.12, 0.28), (2.1, 1.0), (1.9, 20.0), (1.62, 40.0), (1.36, 57.4), (1.2, 57.6)], 'turbW', seg=16)
    for (z, r) in ((20.0, 1.9), (40.0, 1.62)):
        k.lathe([(r + 0.003, z - 0.08), (r + 0.03, z - 0.06), (r + 0.03, z + 0.06), (r + 0.003, z + 0.08)], 'turbG', seg=16, ink=False, caps=False)
    k.lathe([(2.105, 0.6), (2.115, 0.62), (2.115, 0.78), (2.105, 0.8)], 'turbG', seg=16, ink=False, caps=False)
    # the door: a frame proud of the tower, the leaf, the handle, a vent grille, the number plate
    yd = -2.08
    Q.bar(k, -0.55, 0.55, yd - 0.08, yd + 0.12, 0.95, 1.05, 'turbG', ch=0.02, ink=True)
    Q.bar(k, -0.55, 0.55, yd - 0.08, yd + 0.12, 3.15, 3.25, 'turbG', ch=0.02, ink=True)
    for x in (-0.55, 0.45):
        Q.bar(k, x, x + 0.1, yd - 0.08, yd + 0.12, 1.05, 3.15, 'turbG', ch=0.02, ink=True)
    # the door stands open: the dark inside with the ladder going up and a cable tray, the leaf swung out on its hinges
    k.rb(-0.45, 0.45, yd + 0.06, yd + 0.1, 1.05, 3.15, 'rubber', ch=0.0, ink=False)
    for x in (-0.22, 0.22):
        k.rb(x - 0.02, x + 0.02, yd + 0.03, yd + 0.057, 1.05, 3.15, 'galv', ch=0.0, ink=False)
    for i in range(7):
        k.rb(-0.2, 0.2, yd + 0.036, yd + 0.052, 1.2 + i * 0.28, 1.23 + i * 0.28, 'steelD', ch=0.0, ink=False)
    k.rb(0.3, 0.42, yd + 0.04, yd + 0.057, 1.05, 3.15, 'cabG', ch=0.0, ink=False)
    k.rbr(-0.47, yd - 0.47, 2.1, 0.05, 0.9, 2.08, 'turbD', ch=0.01)
    k.rbr(-0.502, yd - 0.75, 2.0, 0.012, 0.22, 0.03, 'steel', ch=0.0, ink=False)
    k.rbr(-0.5, yd - 0.42, 2.75, 0.006, 0.4, 0.4, 'glassD', ch=0.0, ink=False)
    for z in (1.4, 2.8):
        k.rb(-0.565, -0.435, yd - 0.07, yd + 0.025, z - 0.08, z + 0.08, 'steelD', ch=0.0, ink=False)
    k.rb(-0.45, 0.45, -2.06 - 0.06, -2.06 + 0.08, 5.0, 5.9, 'paper', ch=0.01)
    k.text('T1', 0.62, 0.0, -2.125, 5.1, 'cabG', face='y-', font='display')
    # the stair up to the landing at the door: three steps, the landing, rails
    X.stairs(k, -0.7, 0.7, -3.98, -2.98, 1.0, 3, 'galv', 'steelD', wcol=True, open_risers=True)
    k.rb(-0.8, 0.8, -2.98, -2.17, 0.94, 1.0, 'galv', ch=0.01)
    k.wcol(-0.8, 0.8, -2.98, -2.15, 0.0, 1.0)
    for s in (-1, 1):
        k.tube([(s * 0.75, -2.95, 0.3), (s * 0.75, -2.95, 0.94)], 0.04, 'steelD', seg=6, ink=False)
        X.railing(k, [(s * 0.8, -2.21), (s * 0.8, -2.98), (s * 0.75, -3.98)], 1.0, 'hazY', 'hazY', every=0.9, z0=0.0, foot=False, ink=False)
    # the nacelle: a rounded housing, cooling fins, the anemometer mast, the aviation light, the yaw ring
    k.lathe([(1.28, 57.5), (1.32, 57.6), (1.28, 57.7)], 'turbD', seg=16, ink=False, caps=False)
    k.rb(-1.6, 1.6, -2.7, 7.0, 57.45, 60.9, 'turbW', ch=0.45)
    k.rb(-1.5, 1.5, -2.72, -2.6, 57.6, 60.75, 'turbG', ch=0.1, ink=False)
    for i in range(8):
        x = -1.3 + i * 0.37
        Q.bar(k, x - 0.05, x + 0.05, 4.2, 6.6, 60.88, 61.3, 'turbG', ch=0.02)
    k.cylr(0.0, 6.4, 60.9, 0.05, 1.6, 'steelD', seg=6)
    k.tube([(-0.7, 6.4, 62.4), (0.7, 6.4, 62.4)], 0.03, 'steelD', seg=5, ink=False)
    for s in (-1, 1):
        x = s * 0.7
        k.cylr(x, 6.4, 62.4, 0.02, 0.25, 'steelD', seg=5, ink=False)
        for j in range(3):
            a = j / 3 * 2 * math.pi
            k.lathe([(0.0, 0.0), (0.06, 0.03), (0.0, 0.07)], 'turbG', seg=6, x=x + math.cos(a) * 0.15, y=6.4 + math.sin(a) * 0.15, z=62.62, ink=False)
    k.lathe([(0.0, 0.0), (0.12, 0.0), (0.1, 0.12), (0.0, 0.2)], 'tipR', seg=8, x=0.0, y=5.6, z=60.9)
    for y in (0.4, 2.6, 4.8):   # the housing's panel seams (round the sides and over the top)
        for x in (-1.606, 1.6):
            k.rb(x, x + 0.006, y - 0.02, y + 0.02, 57.8, 60.5, 'turbG', ch=0.0, ink=False)
        k.rb(-1.15, 1.15, y - 0.02, y + 0.02, 60.9, 60.906, 'turbG', ch=0.0, ink=False)
    for s_ in (-1, 1):   # the roof's safety rail on its stanchions, the rear louvres on each side
        x = s_ * 1.0
        k.tube([(x, -1.8, 61.3), (x, 3.9, 61.3)], 0.025, 'galv', seg=5, ink=False)
        for y in (-1.6, 0.6, 2.8):
            k.tube([(x, y, 60.92), (x, y, 61.3)], 0.02, 'galv', seg=4, ink=False)
        k.push(s_ * 1.6, 0.0, 90 * s_)
        for i in range(5):
            Q.slat(k, 5.6 * s_ - 0.6, 5.6 * s_ + 0.6, -0.008, 58.4 + i * 0.3, 0.2, 0.01, 30, 'turbD')
        k.pop()
    for i in range(6):   # the rear grille
        k.rb(-0.9, 0.9, 7.0, 7.012, 58.05 + i * 0.38, 58.11 + i * 0.38, 'steelD', ch=0.0, ink=False)
    k.lathe([(1.5, 57.2), (1.55, 57.42), (1.38, 57.48)], 'turbD', seg=16, ink=False, caps=False)
    k.rb(-0.6, 0.6, 1.0, 2.2, 60.88, 60.98, 'turbG', ch=0.02, ink=False)
    k.col(-2.1, 2.1, -2.1, 2.1, 0.0, 57.0)
    k.finish('Landmark_Turbine', ao=ao)


def rotor(k, ao):
    """the rotor about its hub (origin), facing -Y: the spinner, three blades in the XZ plane, each lofted through
    aerofoil sections that taper and twist from the root to the red tip"""
    k.begin()
    k.lathe([(0.0, -2.2), (0.55, -1.9), (1.15, -1.0), (1.45, 0.0), (1.4, 0.6), (0.0, 0.7)], 'turbW', seg=12, rot=(-90, 0, 0))
    k.lathe([(1.44, -0.25), (1.5, -0.2), (1.44, -0.15)], 'turbG', seg=12, rot=(-90, 0, 0), ink=False, caps=False)
    R = [1.1, 3.0, 6.0, 10.0, 15.0, 21.0, 27.0, 31.5, 34.0]
    C = [1.1, 2.7, 2.5, 2.1, 1.7, 1.3, 0.9, 0.62, 0.25]
    TW = [0, 14, 12, 9, 6, 4, 2, 1, 0]
    for b in range(3):
        old = k.m.parent
        k.m.parent = old @ Matrix.Rotation(math.radians(90 + b * 120), 4, 'Y')
        st = []
        for r, c, tw in zip(R, C, TW):
            t = 0.16 if r > 3 else 0.6
            a = math.radians(tw)
            prof = []
            for (u, v) in ((-0.35, 0.0), (-0.2, 0.55), (0.2, 0.5), (0.65, 0.0), (0.2, -0.32), (-0.2, -0.38)):
                cu, cv = u * c, v * c * t
                prof.append((cv * math.cos(a) - cu * math.sin(a), cu * math.cos(a) + cv * math.sin(a)))
            st.append((r, prof))
        N.loft_x(k, st, lambda i, j: 'tipR' if i >= 6 else ('turbG' if j in (4, 5) else 'turbW'))
        k.cylr(1.0, 0.0, 0.0, 0.62, 0.22, 'turbD', seg=12, rot=(0, 90, 0), ink=False)
        k.m.parent = old
    k.finish('Rotor')


# ================================================================ the control building
CX0, CX1, CY0, CY1, CH = -7.6, 7.6, -3.6, 4.4, 4.2


def control(k, ao):
    k.begin()
    rnd = random.Random(2501)
    T = 0.4
    doors = [(-6.2, -4.2, 0.0, 3.2), (-1.0, 1.0, 0.0, 3.2)]
    pdoor = (3.2, 4.2, 0.0, 2.3)
    wins = [(5.2, 6.6, 1.3, 2.6), (-3.4, -2.2, 1.3, 2.6)]
    holes = doors + [pdoor] + wins
    k.rb(CX0 - 0.2, CX1 + 0.2, CY0 - 0.2, CY1 + 0.2, -0.1, 0.195, 'concD', ch=0.03)
    k.wcol(CX0 - 0.2, CX1 + 0.2, CY0 - 0.2, CY0 + 0.4, 0.0, 0.2)
    Q.holed_wall(k, CX0, CX1, 0.2, CH, CY0, CY0 + T, [(a, b, max(z0, 0.2), z1) for (a, b, z0, z1) in holes], 'stoneD')
    k.rb(CX0, CX1, CY0 + T, CY1, 0.2, CH - 0.01, 'stone', ch=0.05)
    Q.rubble(k, rnd, CX0 + 0.1, CX1 - 0.1, 0.24, CH - 0.25, CY0, ('stone', 'stoneD', 'rockL'), size=(0.9, 0.42),
             skip=holes + [(-3.3, 2.7, 3.4, 3.8), (-3.35, -3.05, 3.0, 3.2), (4.65, 4.95, 3.0, 3.2), (2.9, 4.5, 2.6, 2.8)])
    for s in (-1, 1):   # quoins
        for i in range(7):
            z = 0.22 + i * 0.56
            w = 0.55 if i % 2 else 0.34
            Q.bar(k, *sorted((s * (CX1 + 0.012), s * (CX1 - w))), CY0 - 0.02, CY0 + 0.35, z, z + 0.52, 'rockL', ch=0.02)
    Q.bar(k, CX0 + 0.004, CX1 - 0.004, CY0 - 0.06, CY0 + EMB, CH - 0.25, CH - 0.05, 'rockL', ch=0.02)
    # steel double doors with louvre panels, the personnel door with its canopy
    for (a, b, z0, z1) in doors:
        k.rb(a + 0.02, b - 0.02, CY0 + 0.25, CY0 + 0.3, 0.2, z1, 'cladG', ch=0.01)
        k.rb((a + b) / 2 - 0.01, (a + b) / 2 + 0.01, CY0 + 0.24, CY0 + 0.25 + EMB, 0.25, z1 - 0.05, 'steelD', ch=0.0, ink=False)
        for x0 in (a + 0.15, (a + b) / 2 + 0.15):
            for i in range(9):
                Q.slat(k, x0, x0 + (b - a) / 2 - 0.3, CY0 + 0.22, z1 - 1.1 + i * 0.1, 0.06, 0.008, 35, 'cladK')
        Q.handle(k, (a + b) / 2 - 0.12, 1.35, CY0 + 0.24, 0.3, 'steel', vertical=True)
        N.frame_bars(k, a, b, 0.2, z1, CY0, 0.08, 0.05, 'concL')
        Q.bar(k, a - 0.12, b + 0.12, CY0 - 0.08, CY0 + EMB, z1 + 0.08, z1 + 0.3, 'rockL', ch=0.02)
    a, b, z0, z1 = pdoor
    k.rb(a + 0.02, b - 0.02, CY0 + 0.25, CY0 + 0.3, 0.2, z1, 'cabB', ch=0.01)
    Q.handle(k, b - 0.18, 1.2, CY0 + 0.24, 0.2, 'steel', vertical=True)
    N.frame_bars(k, a, b, 0.2, z1, CY0, 0.07, 0.05, 'concL')
    k.prism([(CY0 - 0.9, z1 + 0.35), (CY0 + EMB, z1 + 0.6), (CY0 + EMB, z1 + 0.7), (CY0 - 0.9, z1 + 0.45)], a - 0.3, b + 0.3, 'cladK')
    for x in (a - 0.2, b + 0.2):
        k.tube([(x, CY0 + EMB, z1 + 0.15), (x, CY0 - 0.8, z1 + 0.38)], 0.02, 'steelD', seg=5, ink=False)
    for (a, b, z0, z1) in wins:
        Q.win(k, a, b, z0, z1, CY0, 0.3, 'concL', 'glassD', sill='rockL', reveal='stone', mull=1)
        for i in range(5):
            x = a + (b - a) * (i + 0.5) / 5
            k.tube([(x, CY0 - 0.04, z0 + 0.02), (x, CY0 - 0.04, z1 - 0.02)], 0.012, 'steelD', seg=5, ink=False)
        Q.bar(k, a - 0.12, b + 0.12, CY0 - 0.08, CY0 + EMB, z1 + 0.06, z1 + 0.28, 'rockL', ch=0.02)
    # the plaque, the danger boards, the wall lights (unlit), cable ducts into the wall
    Q.bar(k, -3.2, 2.6, CY0 - 0.06, CY0 + 0.006, 3.53, 3.98, 'cabG', ch=0.015, ink=True)
    k.text('ARDLOW RIDGE WIND FARM', 0.2, -0.3, CY0 - 0.065, 3.7, 'paper', face='y-', font='display', maxw=5.4)
    k.text('33 / 132 KV SUBSTATION', 0.09, -0.3, CY0 - 0.065, 3.58, 'grassL', face='y-', font='cond', maxw=3.0)
    for x in (-5.2, 0.0):
        Q.bar(k, x - 0.25, x + 0.25, CY0 - 0.04, CY0 + 0.26, 2.0, 2.45, 'hazY', ch=0.01)
        tri = [(x - 0.17, 2.06), (x + 0.17, 2.06), (x, 2.36)]
        N.slab_poly(k, tri, CY0 - 0.04, 'signK', t=0.004)
        N.slab_poly(k, [(x - 0.12, 2.09), (x + 0.12, 2.09), (x, 2.3)], CY0 - 0.046, 'hazY', t=0.004)
        N.slab_poly(k, [(x + 0.02, 2.29), (x - 0.04, 2.19), (x, 2.19), (x - 0.03, 2.1), (x + 0.04, 2.21), (x, 2.21)], CY0 - 0.052, 'signK', t=0.004)
    for x in (-3.2, 4.8):
        k.rb(x - 0.08, x + 0.08, CY0 - 0.12, CY0 + EMB, 3.1, 3.3, 'steelD', ch=0.01, ink=False)
        Q.lantern(k, x, CY0 - 0.2, 2.75, 'steelD', 'glass', s=1.3)
    # the ends and the back: shuttered windows in stone surrounds, quoins at every corner, the cable room's steel door
    # and its louvre at the back, a cable entry box
    def shutter(x, z0=1.3, z1=2.5, w=0.6):
        N.frame_bars(k, x - w, x + w, z0, z1, 0.0, 0.08, 0.05, 'concL')
        k.rb(x - w + 0.08, x + w - 0.08, -0.03, 0.003, z0 + 0.06, z1 - 0.06, 'cladG', ch=0.01)
        for i in range(int((z1 - z0 - 0.2) / 0.13)):
            Q.slat(k, x - w + 0.14, x + w - 0.14, -0.036, z0 + 0.16 + i * 0.13, 0.08, 0.008, 35, 'cladK')
        Q.bar(k, x - w - 0.15, x + w + 0.15, -0.08, 0.006, z1 + 0.06, z1 + 0.28, 'rockL', ch=0.02)
        Q.bar(k, x - w - 0.12, x + w + 0.12, -0.1, 0.006, z0 - 0.12, z0 - 0.02, 'rockL', ch=0.02)
    ym = (CY0 + CY1) / 2
    hl = (CY1 - CY0) / 2
    for s_ in (-1, 1):
        k.push(s_ * CX1, ym, 90 * s_)
        shutter(0.0)
        for e in (-1, 1):
            for i in range(7):
                z = 0.25 + i * 0.56
                w = 0.34 if i % 2 else 0.55
                Q.bar(k, *sorted((e * (hl - 0.02), e * (hl - w))), -0.03, 0.006, z, z + 0.46, 'rockL', ch=0.02)
        k.rb(-1.25, -0.85, -0.12, 0.006, 0.25, 0.75, 'cladK', ch=0.01)
        k.tube([(-1.05, -0.12, 0.25), (-1.05, -0.25, 0.05), (-1.05, -0.6, 0.02)], 0.04, 'rubber', seg=5, ink=False)
        k.pop()
    k.push(0.0, CY1, 180)
    for x in (-4.6, 4.6):
        shutter(x)
    k.rb(-0.62, 0.62, -0.06, 0.006, 0.2, 2.45, 'cladG', ch=0.01)
    N.frame_bars(k, -0.7, 0.7, 0.2, 2.5, 0.0, 0.08, 0.05, 'concL')
    for i in range(6):
        Q.slat(k, -0.45, 0.45, -0.066, 1.6 + i * 0.1, 0.07, 0.008, 35, 'cladK')
    Q.handle(k, 0.42, 1.2, -0.06, 0.24, 'steel', vertical=True)
    Q.bar(k, -0.85, 0.85, -0.08, 0.006, 2.56, 2.78, 'rockL', ch=0.02)
    k.rb(-0.3, 0.3, -0.066, -0.06 + 0.003, 2.0, 2.2, 'hazY', ch=0.0, ink=False)
    k.pop()
    # cable trench covers along the front
    for i in range(10):
        x = CX0 + 0.8 + i * 1.4
        Q.bar(k, x - 0.66, x + 0.66, CY0 - 1.4, CY0 - 0.6, -0.02, 0.06, 'concL' if i % 2 else 'conc', ch=0.015)
    k.col(CX0, CX1, CY0, CY1, 0.0, CH + 0.3)
    k.finish('Landmark_Control', ao=ao)
    k.begin()
    rnd = random.Random(2502)
    ym = (CY0 + CY1) / 2
    for (ya, side) in ((CY0 - 0.5, -1), (CY1 + 0.5, 1)):
        Q.seam_roof(k, CX0 - 0.4, CX1 + 0.4, ya, ym, CH - 0.1, CH + 2.2, 'slate', 'stoneD', every=0.45, eave='woodD')
    k.rb(CX0 - 0.45, CX1 + 0.45, ym - 0.14, ym + 0.14, CH + 2.12, CH + 2.34, 'stoneD', ch=0.04)
    for s in (-1, 1):
        k.prism([(CY0, CH), (CY1, CH), (ym, CH + 2.15)], *sorted((s * CX1, s * (CX1 - 0.3))), 'stone')
        k.prism([(CY0 - 0.5, CH - 0.05), (ym, CH + 2.25), (CY1 + 0.5, CH - 0.05), (CY1 + 0.5, CH + 0.12), (ym, CH + 2.42), (CY0 - 0.5, CH + 0.12)],
                *sorted((s * (CX1 + 0.4), s * (CX1 + 0.6))), 'rockL')
    k.cylr(3.0, ym + 1.2, CH + 1.5, 0.3, 1.4, 'galv', seg=10)
    # the stone chimney stack with its cap and pot, the gutters along both eaves
    k.rb(-5.4, -4.7, ym - 0.35, ym + 0.35, CH + 1.2, CH + 3.3, 'stone', ch=0.03)
    k.rb(-5.48, -4.62, ym - 0.43, ym + 0.43, CH + 3.3, CH + 3.42, 'rockL', ch=0.02)
    k.lathe([(0.12, 0.0), (0.14, 0.3), (0.1, 0.36), (0.12, 0.42)], 'earth', seg=8, x=-5.05, y=ym, z=CH + 3.42, caps=False)
    for (ya, sg) in ((CY0 - 0.5, -1), (CY1 + 0.5, 1)):
        k.tube([(CX0 - 0.37, ya + sg * 0.06, CH - 0.12), (CX1 + 0.37, ya + sg * 0.06, CH - 0.12)], 0.065, 'steelD', seg=6, ink=False)
    k.lathe([(0.0, 0.0), (0.45, 0.0), (0.45, 0.06), (0.0, 0.25)], 'galv', seg=10, x=3.0, y=ym + 1.2, z=CH + 2.9)
    for s in (-1, 1):
        k.tube([(s * (CX1 - 0.3), CY0 - 0.35, CH - 0.25), (s * (CX1 - 0.3), CY0 - 0.35, 0.3), (s * (CX1 - 0.3), CY0 - 0.6, 0.12)], 0.05, 'steelD', seg=8)
    k.finish('Landmark_ControlRoof', ao=ao)


# ================================================================ the substation
def bushing(k, x, y, z, h, r, c='turbG', cap='steel'):
    """a porcelain bushing / insulator post: a ribbed stack of sheds and a metal cap"""
    prof = [(r * 0.7, 0.0)]
    n = max(3, int(h / 0.24))
    for i in range(n):
        z0 = h * i / n
        prof += [(r * 1.6, z0 + h / n * 0.25), (r * 0.7, z0 + h / n * 0.6)]
    prof += [(r * 0.7, h)]
    k.lathe(prof, c, seg=8, x=x, y=y, z=z)
    k.cylr(x, y, z + h, r * 0.9, 0.12, cap, seg=8, ink=False)


def substation(k, ao):
    k.begin()
    rnd = random.Random(2601)
    # the transformer: plinth and bund, tank, radiator banks, conservator, bushings, the cable box
    k.rb(-3.2, 1.6, -2.6, 2.6, -0.05, 0.3, 'concD', ch=0.03)
    k.rb(-2.4, 0.8, -1.5, 1.5, 0.3, 3.1, 'cabG', ch=0.06)
    Q.bar(k, -2.45, 0.85, -1.55, 1.55, 3.0, 3.15, 'cabG', ch=0.02, ink=True)
    for s in (-1, 1):
        yy = s * 1.5
        k.push(-0.8, yy, 0 if s < 0 else 180)
        Q.corrugated(k, -1.4, 1.4, -0.012, 0.6, 2.8, 'cabG', pitch=0.14, depth=0.32, face=-1, c2='cladG')
        k.pop()
        for x in (-2.15, 0.55):
            k.tube([(x, yy, 2.9), (x, yy - s * -0.45 * 0 + s * 0.4, 2.9)], 0.06, 'cabG', seg=6, ink=False)
    k.cylr(-2.6, -0.9, 3.65, 0.42, 3.2, 'cabG', seg=12, rot=(-90, 0, 0), ch=0.03)
    for y in (-0.6, 1.4):
        k.tube([(-2.6, y, 3.15), (-2.6, y, 3.25)], 0.08, 'steelD', seg=6, ink=False)
    for i in range(3):
        bushing(k, -1.6 + i * 0.75, -0.3, 3.15, 1.5, 0.09)
        bushing(k, -1.6 + i * 0.75, 0.9, 3.15, 0.7, 0.07)
    k.rb(0.8, 1.5, -0.8, 0.8, 0.6, 2.1, 'cabG', ch=0.04)
    k.text('T1  132 KV', 0.18, -0.8, -1.56, 1.9, 'paper', face='y-', font='display')
    # the gantry: two lattice columns and the beam, insulator strings, conductors dropping to the bushings
    for x in (-4.6, 3.6):
        for (dx, dy) in ((-0.25, -0.25), (0.25, -0.25), (-0.25, 0.25), (0.25, 0.25)):
            k.tube([(x + dx, dy, 0.0), (x + dx * 0.6, dy * 0.6, 7.5)], 0.035, 'galv', seg=4)
        for i in range(7):
            z = 0.5 + i * 1.0
            k.tube([(x - 0.24, -0.24, z), (x + 0.24, -0.24, z + 0.5)], 0.015, 'galv', seg=3, ink=False)
            k.tube([(x - 0.24, 0.24, z + 0.5), (x + 0.24, 0.24, z)], 0.015, 'galv', seg=3, ink=False)
        k.rb(x - 0.45, x + 0.45, -0.45, 0.45, -0.05, 0.25, 'concD', ch=0.02)
    X.truss(k, (-4.6, 0.0, 7.6), (3.6, 0.0, 7.6), 0.6, 'galv', 'galv', r=0.04, rw=0.02)
    for i in range(3):
        x = -1.6 + i * 0.75
        for j in range(5):
            k.lathe([(0.0, 0.0), (0.12, 0.02), (0.0, 0.06)], 'turbG', seg=8, x=x, y=0.0, z=7.25 - j * 0.12, ink=False)
        k.tube([(x, 0.0, 6.65), (x, -0.15, 5.4), (x, -0.3, 4.65)], 0.02, 'steel', seg=4, ink=False)
        k.tube([(-4.45, (i - 1) * 0.12, 7.0 - 0.15 * i), (x, (i - 1) * 0.02, 6.65)], 0.015, 'steel', seg=3, ink=False)
    # the breaker and the instrument transformers on their steel stands
    k.rb(2.2, 4.8, 1.2, 2.2, 0.0, 0.25, 'concD', ch=0.02)
    for i in range(3):
        x = 2.6 + i * 0.9
        k.rb(x - 0.08, x + 0.08, 1.62, 1.78, 0.25, 1.9, 'galv', ch=0.01)
        bushing(k, x, 1.7, 1.9, 1.2, 0.08)
        k.cylr(x, 1.7, 3.2, 0.14, 0.3, 'steelD', seg=8)
    for (x, y) in ((-4.0, -2.6), (-3.2, -2.6), (2.8, -2.6)):
        k.cylr(x, y, 0.0, 0.08, 2.0, 'galv', seg=6)
        bushing(k, x, y, 2.0, 1.1, 0.09)
    k.col(-2.45, 1.55, -1.75, 1.75, 0.0, 3.2)
    k.col(-3.2, 1.6, -2.6, 2.6, 0.0, 0.3)
    for x in (-4.6, 3.6):
        k.col(x - 0.3, x + 0.3, -0.3, 0.3, 0.0, 7.5)
    k.col(2.2, 4.8, 1.2, 2.2, 0.0, 1.9)
    k.finish('Substation', ao=ao)


# ================================================================ the met mast
def met_mast(k, ao):
    k.begin()
    H = 40.0
    k.rb(-0.7, 0.7, -0.7, 0.7, -0.1, 0.25, 'concD', ch=0.03)
    pts = [(math.cos(a) * 0.35, math.sin(a) * 0.35) for a in (math.pi / 2, math.pi / 2 + 2.094, math.pi / 2 + 4.189)]
    for (x, y) in pts:
        k.tube([(x, y, 0.2), (x, y, H)], 0.03, 'galv', seg=5)
    for i in range(int(H / 2.0)):
        z = 0.4 + i * 2.0
        for j in range(3):
            a, b = pts[j], pts[(j + 1) % 3]
            k.tube([(a[0], a[1], z), (b[0], b[1], z + 1.0)], 0.012, 'galv', seg=3, ink=False)
            k.tube([(b[0], b[1], z + 1.0), (a[0], a[1], z + 2.0)], 0.012, 'galv', seg=3, ink=False)
    for (z, L) in ((12.0, 1.6), (26.0, 1.6), (39.0, 1.4)):
        for a in (0.0, math.pi):
            ex, ey = math.cos(a) * L, math.sin(a) * L
            k.tube([(0.0, 0.0, z), (ex, ey, z)], 0.025, 'galv', seg=4, ink=False)
            k.cylr(ex, ey, z, 0.015, 0.3, 'steelD', seg=4, ink=False)
            for j in range(3):
                q = j / 3 * 2 * math.pi
                k.lathe([(0.0, 0.0), (0.05, 0.02), (0.0, 0.05)], 'turbW', seg=6, x=ex + math.cos(q) * 0.11, y=ey + math.sin(q) * 0.11, z=z + 0.32, ink=False)
        k.rb(-0.03, 0.03, -0.3, 0.3, z + 0.32, z + 0.38, 'steelD', ch=0.005, ink=False)
    k.lathe([(0.0, 0.0), (0.09, 0.0), (0.08, 0.12), (0.0, 0.18)], 'tipR', seg=8, z=H)
    for j, (z, r) in enumerate(((14.0, 4.3), (30.0, 4.4), (38.0, 4.5))):
        for a in (math.pi / 2, math.pi / 2 + 2.094, math.pi / 2 + 4.189):
            a2 = a + (j - 1) * 0.03
            k.tube([(math.cos(a2) * 0.4, math.sin(a2) * 0.4, z), (math.cos(a2) * r, math.sin(a2) * r, 0.25)], 0.006, 'wire', seg=3, ink=False)
    for a in (math.pi / 2, math.pi / 2 + 2.094, math.pi / 2 + 4.189):
        k.rb(math.cos(a) * 4.4 - 0.3, math.cos(a) * 4.4 + 0.3, math.sin(a) * 4.4 - 0.3, math.sin(a) * 4.4 + 0.3, -0.3, 0.25, 'concD', ch=0.03)
    k.rb(0.4, 0.8, -0.2, 0.2, 1.0, 1.6, 'paper', ch=0.02)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, 3.0)
    k.finish('MetMast', ao=ao)


# ================================================================ site plant
def blade(k, ao):
    """Blade [24, 4]: a delivered blade lying on its transport frames: the root flange and its bolts, the shell
    lofted through aerofoil sections tapering to the red tip, the root frame and the padded tip cradle"""
    k.begin()
    rnd = random.Random(2701)
    xs = [-11.8, -11.0, -9.0, -6.0, -2.0, 2.0, 6.0, 9.0, 11.2, 11.9]
    C = [2.2, 2.25, 2.5, 2.3, 1.9, 1.5, 1.1, 0.75, 0.45, 0.2]
    st = []
    for x, c in zip(xs, C):
        t = 0.95 if x < -10 else 0.18
        prof = []
        for (u, v) in ((-0.35, 0.0), (-0.2, 0.55), (0.2, 0.5), (0.65, 0.0), (0.2, -0.32), (-0.2, -0.38)):
            prof.append((u * c, 1.75 + v * c * t))
        st.append((x, prof))
    N.loft_x(k, st, lambda i, j: 'tipR' if i >= 7 else ('turbG' if j in (4, 5) else 'turbW'))
    X.ring(k, -11.82, 0.07, 1.75, 1.0, 0.06, 'steelD', seg=14, tseg=4, rot=(0, 90, 0))
    for i in range(12):
        a = i / 12 * 2 * math.pi
        k.cylr(-11.84, 0.07 + math.cos(a) * 0.85, 1.75 + math.sin(a) * 0.85, 0.035, 0.08, 'steel', seg=6, rot=(0, -90, 0), ink=False)
    # the root frame and the tip cradle
    for (x, w, top) in ((-10.4, 1.4, 0.9), (6.0, 0.9, 1.45)):
        k.rb(x - 0.6, x + 0.6, -w, w, 0.0, 0.2, 'hazY', ch=0.02)
        for s in (-1, 1):
            k.tube([(x, s * w * 0.9, 0.2), (x, s * w * 0.45, top)], 0.07, 'hazY', seg=6)
        k.rb(x - 0.35, x + 0.35, -w * 0.6, w * 0.6, top - 0.1, top, 'rubber', ch=0.02)
    for s in (-1, 1):
        k.tube([(-9.6, s * 1.4, 0.15), (-9.6, s * 0.5, 2.6)], 0.012, 'cabB', seg=4, ink=False)
    k.col(-11.9, -4.0, -1.3, 1.3, 0.0, 3.0)
    k.col(-4.0, 5.0, -0.95, 0.95, 0.6, 2.5)
    k.col(5.0, 11.9, -0.6, 0.6, 0.8, 2.2)
    k.col(5.4, 6.6, -0.9, 0.9, 0.0, 1.45)
    k.col(-11.0, -9.8, -1.4, 1.4, 0.0, 0.9)
    k.finish('Blade', ao=ao)


def tower_sec(k, ao):
    """TowerSec [12, 5]: a tower section on two steel saddles: the shell, flanges with their bolt rings, the dark
    inside showing at the open ends, the lifting lugs, the stencil"""
    k.begin()
    R = 2.0
    k.lathe([(R, -5.8), (R, 5.8)], 'turbW', seg=16, rot=(0, 90, 0), z=2.3, caps=False)
    k.lathe([(R - 0.06, -5.75), (R - 0.06, 5.75)], 'turbD', seg=16, rot=(0, 90, 0), z=2.3, caps=False, ink=False)
    for x in (-5.8, 5.8):
        X.ring(k, x, 0.0, 2.3, R - 0.04, 0.07, 'turbG', seg=16, tseg=4, rot=(0, 90, 0))
        k.cylr(x - 0.4 if x > 0 else x + 0.4, 0.0, 2.3, R - 0.08, 0.02, 'steelD', seg=16, rot=(0, 90, 0), ink=False)
    for x in (-3.2, 3.2):
        k.prism([(-1.6, 0.0), (1.6, 0.0), (1.6, 0.35), (1.25, 0.9), (-1.25, 0.9), (-1.6, 0.35)], x - 0.3, x + 0.3, 'hazY')
        k.rb(x - 0.32, x + 0.32, -1.2, 1.2, 0.85, 0.95, 'rubber', ch=0.01, ink=False)
    for x in (-4.5, 4.5):
        k.rb(x - 0.12, x + 0.12, -0.1, 0.1, 4.28, 4.55, 'steelD', ch=0.02)
    for x in (-5.84, 5.84):   # the flange bolts round each end
        for i in range(20):
            a = i / 20 * 2 * math.pi
            k.cylr(x, math.cos(a) * (R - 0.16), 2.3 + math.sin(a) * (R - 0.16), 0.035, 0.05, 'steelD', seg=6, rot=(0, 90 if x > 0 else -90, 0), ink=False)
    # a weather cover lashed over one end, its ropes
    k.cylr(-5.9, 0.0, 2.3, R - 0.25, 0.03, 'cabB', seg=16, rot=(0, -90, 0), ink=False)
    for z in (1.2, 3.4):
        k.tube([(-5.95, -1.2, z), (-5.95, 1.2, z)], 0.015, 'hazY', seg=4, ink=False)
    # the ratchet straps over the saddles
    for x in (-2.85, 2.85):
        pts = [(x, math.cos(a) * (R + 0.02), 2.3 + math.sin(a) * (R + 0.02)) for a in [math.radians(t) for t in range(-20, 201, 20)]]
        k.tube(pts, 0.025, 'hazY', seg=4, ink=False)
        k.rb(x - 0.06, x + 0.06, -R - 0.08, -R + 0.02, 1.6, 1.85, 'steelD', ch=0.01, ink=False)
    k.text('T3  SECTION 2 / 3', 0.24, 0.0, -R - 0.012, 3.0, 'signK', face='y-', font='display', maxw=3.0)
    k.col(-5.8, 5.8, -2.0, 2.0, 0.0, 4.3)
    k.finish('TowerSec', ao=ao)


def cabin(k, ao):
    """Cabin [6, 3]: the site cabin on timber sleepers: steel walls, windows with grilles, the door and its steps,
    the air conditioner, the cable, the SITE OFFICE sign"""
    k.begin()
    x0, x1, y0, y1 = -2.95, 2.95, -1.2, 1.2
    for x in (-2.3, 0.0, 2.3):
        k.rb(x - 0.12, x + 0.12, -1.15, 1.3, -0.05, 0.25, 'woodD', ch=0.02)
    k.rb(x0, x1, y0, y1, 0.25, 2.85, 'cabB', ch=0.06)
    Q.corrugated(k, x0 + 0.1, x1 - 0.1, y0 - 0.008, 0.35, 2.75, 'cabB', pitch=0.3, depth=0.03, face=-1, c2='cladK')
    for (a, b) in ((-2.6, -1.4), (1.2, 2.4)):
        k.rb(a, b, y0 - 0.06, y0 - 0.03, 1.3, 2.3, 'glassD', ch=0.0, ink=False)
        N.frame_bars(k, a, b, 1.3, 2.3, y0 - 0.035, 0.05, 0.03, 'paper')
        for i in range(4):
            x = a + (b - a) * (i + 0.5) / 4
            k.tube([(x, y0 - 0.09, 1.32), (x, y0 - 0.09, 2.28)], 0.01, 'steelD', seg=4, ink=False)
    k.rb(-0.45, 0.45, y0 - 0.07, y0 - 0.03, 0.3, 2.3, 'cladK', ch=0.01)
    Q.handle(k, 0.3, 1.3, y0 - 0.07, 0.2, 'steel', vertical=True)
    X.stairs(k, -0.55, 0.55, y0 - 0.8, y0 - 0.06, 0.25, 1, 'galv', 'steelD', wcol=True, open_risers=True)
    k.rb(-1.0, 1.0, y0 - 0.1, y0 - 0.04, 2.45, 2.75, 'paper', ch=0.01)
    k.text('SITE OFFICE', 0.16, 0.0, y0 - 0.104, 2.53, 'cabG', face='y-', font='display', maxw=1.8)
    k.rb(1.5, 2.3, y1 - 0.02, y1 + 0.35, 1.9, 2.5, 'paper', ch=0.03)
    k.cylr(1.9, y1 + 0.355, 2.2, 0.22, 0.02, 'steelD', seg=10, rot=(90, 0, 0), ink=False)
    k.tube([(x1 - 0.1, y1 - 0.2, 2.5), (x1 + 0.2, y1 - 0.2, 2.3), (x1 + 0.3, y1 - 0.2, 0.03), (x1 + 1.0, y1 - 0.4, 0.03)], 0.02, 'rubber', seg=5, ink=False)
    k.col(x0, x1, y0, y1, 0.0, 2.9)
    k.finish('Cabin', ao=ao)


def drums(k, ao):
    """Drums [2, 2]: two cable drums (flanges with their battens, the cable wound on the core), one on its side"""
    k.begin()
    for (x, y, lying) in ((-0.4, -0.3, False), (0.45, 0.4, True)):
        R, W = 0.75, 0.75
        rot = (0, 0, 0) if lying else (90, 0, 0)
        cz = 0.0 if lying else R
        for t in (-W / 2, W / 2 - 0.06):
            if lying:
                k.cylr(x, y, t + W / 2, R, 0.06, 'wood', seg=14, ch=0.01)
            else:
                k.cylr(x, y - t, cz, R, 0.06, 'wood', seg=14, rot=rot, ch=0.01)
        if lying:
            k.cylr(x, y, 0.06, R * 0.72, W - 0.12, 'rubber', seg=14)
        else:
            k.cylr(x, y + W / 2 - 0.06, cz, R * 0.72, W - 0.12, 'rubber', seg=14, rot=rot)
    k.col(-1.0, 1.0, -0.8, 1.0, 0.0, 1.5)
    k.finish('Drums', ao=ao)


def bags(k, ao):
    """Bags [2, 2]: bulk bags of aggregate slumped on pallets, their lifting loops"""
    k.begin()
    rnd = random.Random(2801)
    for j, (x, y, h) in enumerate(((-0.45, -0.45, 0.9), (0.5, 0.3, 0.8), (-0.45, 0.55, 0.7))):
        k.rb(x - 0.45, x + 0.45, y - 0.45, y + 0.45, 0.0, 0.13 + 0.008 * j, 'wood', ch=0.01)
        pts = []
        for i in range(8):
            a = i / 8 * 2 * math.pi + 0.39
            for (z, s) in ((0.14, 0.95), (0.14 + h * 0.5, 1.04), (0.14 + h, 0.9)):
                pts.append((x + math.cos(a) * 0.48 * s * rnd.uniform(0.95, 1.0), y + math.sin(a) * 0.48 * s * rnd.uniform(0.95, 1.0), z + rnd.uniform(-0.03, 0.03) * (z > 0.2)))
        k.hullp(pts, lambda f: 'paper' if f.normal.z < 0.8 else 'gravelD')
        for (dx, dy) in ((-0.3, -0.3), (0.3, 0.3)):
            k.rope((x + dx, y + dy, 0.14 + h * 0.88), (x + dx * 0.6, y + dy * 0.6, 0.14 + h * 0.88), -0.12, 0.012, 'cabB', n=4, seg=3)
    k.col(-0.95, 0.95, -0.95, 0.95, 0.0, 1.0)
    k.finish('Bags', ao=ao)


def kiosk(k, ao):
    """Kiosk [3, 2]: the turbine's transformer kiosk: a green enclosure on its plinth, louvred doors, the danger
    board, the cable duct"""
    k.begin()
    k.rb(-1.4, 1.4, -0.9, 0.9, -0.05, 0.2, 'concD', ch=0.02)
    k.rb(-1.25, 1.25, -0.75, 0.75, 0.2, 2.3, 'cabG', ch=0.04)
    k.prism([(-0.85, 2.3), (0.85, 2.3), (0.0, 2.55)], -1.35, 1.35, 'cladG')
    for x0 in (-1.1, 0.05):
        Q.bar(k, x0, x0 + 1.05, -0.79, -0.75 + EMB, 0.3, 2.15, 'cabG', ch=0.01)
        for i in range(6):
            Q.slat(k, x0 + 0.15, x0 + 0.9, -0.81, 1.5 + i * 0.09, 0.06, 0.008, 35, 'cladG')
        Q.handle(k, x0 + 0.9 if x0 < 0 else x0 + 0.15, 1.1, -0.79, 0.18, 'steel', vertical=True)
    k.rb(-0.3, 0.3, -0.83, -0.79, 0.6, 1.0, 'hazY', ch=0.01, ink=False)
    N.slab_poly(k, [(-0.17, 0.66), (0.17, 0.66), (0.0, 0.94)], -0.83, 'signK', t=0.004)
    N.slab_poly(k, [(-0.12, 0.69), (0.12, 0.69), (0.0, 0.88)], -0.836, 'hazY', t=0.004)
    N.slab_poly(k, [(0.02, 0.87), (-0.04, 0.77), (0.0, 0.77), (-0.03, 0.69), (0.04, 0.79), (0.0, 0.79)], -0.842, 'signK', t=0.004)
    k.col(-1.3, 1.3, -0.85, 0.8, 0.0, 2.4)
    k.finish('Kiosk', ao=ao)


def sign_board(k, ao):
    """SignBoard [3, 1]: the site safety board on two posts: the site's name, then mandatory and warning pictograms
    drawn in layers (a hard hat on a blue disc, boots, a hi-vis vest, the high-voltage triangle) and the rules"""
    k.begin()
    for x in (-1.35, 1.35):
        k.rb(x - 0.06, x + 0.06, -0.06, 0.06, -0.05, 2.5, 'woodD', ch=0.012)
    k.rb(-1.45, 1.45, -0.03, 0.03, 0.9, 2.4, 'paper', ch=0.015)
    k.rb(-1.43, 1.43, -0.04, -0.03 + EMB, 2.05, 2.38, 'cabG', ch=0.005, ink=False)
    k.text('ARDLOW RIDGE WIND FARM', 0.17, 0.0, -0.043, 2.13, 'paper', face='y-', font='display', maxw=2.6)
    yf = -0.04
    for i, kind in enumerate(('hat', 'boot', 'vest', 'hv')):
        cx, cz = -1.05 + i * 0.7, 1.65
        if kind == 'hv':
            N.drawing(k, [{'pts': [(cx - 0.27, cz - 0.22), (cx + 0.27, cz - 0.22), (cx, cz + 0.25)], 'c': 'hazY'},
                          {'pts': [(cx + 0.03, cz + 0.13), (cx - 0.06, cz - 0.02), (cx, cz - 0.02), (cx - 0.04, cz - 0.17), (cx + 0.07, cz + 0.01), (cx + 0.01, cz + 0.01)],
                           'c': 'signK', 'ink': False}], yf)
        else:
            parts = [{'pts': N.circle(cx, cz, 0.25, n=18), 'c': 'cabB', 'hi': 'glass'}]
            if kind == 'hat':
                parts.append({'pts': [(cx - 0.17, cz - 0.08), (cx + 0.17, cz - 0.08), (cx + 0.13, cz - 0.03), (cx + 0.1, cz + 0.08), (cx, cz + 0.13), (cx - 0.1, cz + 0.08),
                                      (cx - 0.13, cz - 0.03)], 'c': 'paper', 'ink': False})
            elif kind == 'boot':
                parts.append({'pts': [(cx - 0.08, cz + 0.14), (cx + 0.02, cz + 0.14), (cx + 0.02, cz - 0.04), (cx + 0.15, cz - 0.08), (cx + 0.15, cz - 0.14),
                                      (cx - 0.08, cz - 0.14)], 'c': 'paper', 'ink': False})
            else:
                parts.append({'pts': [(cx - 0.12, cz - 0.15), (cx + 0.12, cz - 0.15), (cx + 0.12, cz + 0.08), (cx + 0.04, cz + 0.15), (cx, cz + 0.04), (cx - 0.04, cz + 0.15),
                                      (cx - 0.12, cz + 0.08)], 'c': 'paper', 'ink': False})
            N.drawing(k, parts, yf)
    for i, line in enumerate(('HARD HATS, BOOTS AND HI-VIS AT ALL TIMES', 'ALL VISITORS REPORT TO THE SITE OFFICE')):
        k.text(line, 0.06, 0.0, -0.036, 1.18 - i * 0.12, 'signK', face='y-', font='cond', maxw=2.6)
    k.col(-1.45, 1.45, -0.1, 0.1, 0.0, 2.4)
    k.finish('SignBoard', ao=ao)


# ================================================================ site plant (the work sites)
def crane(k, ao):
    """Crane [8, 4]: an all-terrain mobile crane set up on its outriggers and timber mats, the boom raised and slewed
    over the delivered blade's root, the hook block with its lifting yoke on the slings: the carrier (four axles, the
    driver's cab), the superstructure (operator's cab, the counterweight), the four-section telescopic boom on its
    luffing ram, the hoist ropes"""
    k.begin()
    # the carrier: chassis, its stripe, wheels, the driver's cab at +X
    k.rb(-3.7, 3.7, -1.15, 1.15, 0.75, 1.45, 'hazY', ch=0.06)
    for s_ in (-1, 1):
        k.rb(-3.55, 3.55, *sorted((s_ * 1.15, s_ * 1.153 + s_ * 0.006)), 0.85, 1.0, 'hazK', ch=0.0, ink=False)
    for x in (-2.9, -1.75, 1.35, 2.5):
        for s_ in (-1, 1):
            y = s_ * 1.0
            k.cylr(x, y - 0.21, 0.58, 0.56, 0.42, 'rubber', seg=14, rot=(-90, 0, 0), ch=0.06)
            k.cylr(x, y + s_ * 0.215, 0.58, 0.3, 0.02, 'steel', seg=10, rot=(-90, 0, 0), ink=False)
            k.cylr(x, y + s_ * 0.24, 0.58, 0.09, 0.03, 'steelD', seg=8, rot=(-90, 0, 0), ink=False)
    k.rb(2.95, 3.95, -1.2, -0.05, 1.45, 3.0, 'hazY', ch=0.08)
    k.rb(3.1, 3.8, -1.206, -1.195, 2.05, 2.85, 'glassD', ch=0.0, ink=False)
    k.rb(3.951, 3.96, -1.1, -0.15, 2.0, 2.85, 'glassD', ch=0.0, ink=False)
    for z in (1.55, 1.75):
        k.rb(3.951, 3.962, -1.0, 1.0, z, z + 0.12, 'steelD', ch=0.0, ink=False)
    # the outriggers: beams out to the jacks on their pads and timber mats (inside the 4 m footprint)
    for x in (-3.1, 3.1):
        for s_ in (-1, 1):
            k.rb(x - 0.18, x + 0.18, *sorted((s_ * 1.153, s_ * 1.7)), 1.0, 1.3, 'hazY', ch=0.03)
            k.cylr(x, s_ * 1.62, 0.12, 0.12, 0.9, 'steel', seg=8)
            k.cylr(x, s_ * 1.62, 0.06, 0.3, 0.06, 'steelD', seg=12, ink=False)
            for i in range(3):
                k.rb(x - 0.45, x + 0.45, s_ * 1.62 - 0.32 + i * 0.22, s_ * 1.62 - 0.12 + i * 0.22, 0.0, 0.06, 'wood', ch=0.01, ink=False)
    # the superstructure: the turntable, the house, the operator's cab, the counterweight
    k.cylr(-0.6, 0.0, 1.45, 1.05, 0.25, 'steelD', seg=16)
    k.rb(-2.7, 0.7, -1.0, 1.0, 1.7, 2.9, 'hazY', ch=0.08)
    k.push(0.0, -1.0, 0)
    for i in range(6):
        Q.slat(k, -2.5, -1.3, -0.008, 2.0 + i * 0.12, 0.08, 0.008, 30, 'steelD')
    k.pop()
    k.rb(0.15, 1.35, 0.25, 1.05, 1.73, 3.15, 'hazY', ch=0.06)
    k.rb(0.3, 1.2, 0.244, 0.256, 2.3, 3.0, 'glassD', ch=0.0, ink=False)
    k.rb(1.351, 1.36, 0.35, 0.95, 2.2, 3.05, 'glassD', ch=0.0, ink=False)
    for i in range(3):
        k.rb(-3.55, -2.7, -1.05, 1.05, 1.75 + i * 0.36, 2.07 + i * 0.36, 'steelD' if i % 2 else 'cladK', ch=0.03)
    k.text('ARDLOW HIRE', 0.15, -1.1, -1.012, 2.5, 'signK', face='y-', font='display', maxw=1.6)
    # the boom: pivoted at the house, luffed up, slewed toward the blade's root (local -X, +Y), four telescopic sections
    piv = (-0.2, 0.0, 2.9)
    hd = (-0.49, 0.87)
    ang = math.radians(68)
    L = 24.0

    def at(t):
        return (piv[0] + hd[0] * math.cos(ang) * t, piv[1] + hd[1] * math.cos(ang) * t, piv[2] + math.sin(ang) * t)
    for (t0, t1, r) in ((0.0, 8.5, 0.42), (8.2, 14.5, 0.35), (14.2, 19.8, 0.29), (19.5, L, 0.23)):
        k.tube([at(t0), at(t1)], r, 'hazY', seg=4)
        k.tube([at(t1 - 0.25), at(t1 + 0.02)], r + 0.03, 'steelD', seg=4, ink=False)
    k.tube([(-1.6, 0.0, 2.95), at(7.0)], 0.13, 'steel', seg=6)
    k.tube([(-1.6, 0.0, 2.95), at(2.6)], 0.17, 'steelD', seg=6, ink=False)
    hx, hy, hz = at(L + 0.4)
    k.rb(hx - 0.35, hx + 0.35, hy - 0.35, hy + 0.35, hz - 0.5, hz + 0.1, 'steelD', ch=0.04)
    for dy in (-0.14, 0.14):
        k.cylr(hx, hy + dy, hz - 0.2, 0.32, 0.06, 'steel', seg=10, rot=(90, 0, 0), ink=False)
    # the hoist ropes down to the hook block, the yoke and its slings (hanging over the blade root, 8 m up)
    zh = 8.0
    for dx in (-0.08, 0.08):
        k.tube([(hx + dx, hy, hz - 0.5), (hx + dx, hy, zh + 0.7)], 0.018, 'wire', seg=4, ink=False)
    k.rb(hx - 0.28, hx + 0.28, hy - 0.16, hy + 0.16, zh, zh + 0.7, 'hazY', ch=0.04)
    k.tube([(hx, hy, zh), (hx, hy, zh - 0.35), (hx + 0.15, hy, zh - 0.5), (hx + 0.22, hy, zh - 0.35)], 0.04, 'steelD', seg=5, ink=False)
    k.rb(hx - 1.6, hx + 1.6, hy - 0.12, hy + 0.12, zh - 1.6, zh - 1.35, 'hazY', ch=0.02)
    for dx in (-1.4, 1.4):
        k.tube([(hx + 0.2, hy, zh - 0.45), (hx + dx, hy, zh - 1.35)], 0.02, 'cabB', seg=4, ink=False)
        k.tube([(hx + dx, hy, zh - 1.6), (hx + dx * 0.9, hy, zh - 3.0)], 0.03, 'cabB', seg=4, ink=False)
    k.col(-3.95, 3.95, -1.2, 1.2, 0.0, 3.1)
    for x in (-3.1, 3.1):
        for s_ in (-1, 1):
            k.col(x - 0.45, x + 0.45, *sorted((s_ * 1.2, s_ * 1.95)), 0.0, 1.3)
    k.finish('Crane', ao=ao)


def generator(k, ao):
    """Gen [3, 2]: the site generator in its acoustic canopy on the fuel-tank skid: louvred ends, the doors' seams and
    handles, the control panel window, the exhaust stack with its rain cap, the cable away to the cabins, the label"""
    k.begin()
    x0, x1, y0, y1 = -1.35, 1.35, -0.8, 0.8
    k.rb(x0 - 0.15, x1 + 0.15, y0 - 0.15, y1 + 0.15, 0.0, 0.05, 'cladK', ch=0.01)
    k.rb(x0 - 0.05, x1 + 0.05, y0 - 0.05, y1 + 0.05, 0.05, 0.32, 'steelD', ch=0.02)
    k.rb(x0, x1, y0, y1, 0.32, 1.72, 'cabG', ch=0.05)
    k.rb(x0 + 0.05, x1 - 0.05, y0 + 0.05, y1 - 0.05, 1.72, 1.8, 'cladG', ch=0.02)
    for x in (-0.9, 0.9):
        k.rb(x - 0.006, x + 0.006, y0 - 0.006, y0 + 0.003, 0.4, 0.95, 'cladK', ch=0.0, ink=False)
    for x in (-0.45, 0.45):
        Q.handle(k, x + 0.33, 1.05, y0, 0.14, 'steel', vertical=True)
    k.rb(-0.32, 0.32, y0 - 0.012, y0 + 0.003, 1.15, 1.5, 'glassD', ch=0.0, ink=False)
    k.rb(-0.24, 0.24, y0 - 0.017, y0 - 0.012 + 0.003, 1.22, 1.3, 'grassL', ch=0.0, ink=False)
    for s_ in (-1, 1):   # the louvred ends
        k.push(s_ * x1, 0.0, 90 * s_)
        for i in range(8):
            Q.slat(k, -0.62, 0.62, -0.008, 0.5 + i * 0.14, 0.1, 0.008, 35, 'cladG')
        k.pop()
    k.cylr(0.9, 0.35, 1.8, 0.09, 0.55, 'steelD', seg=8)
    k.cylr(0.9, 0.35, 2.36, 0.16, 0.03, 'steel', seg=8, ink=False)
    k.cylr(-0.95, 0.0, 1.8, 0.07, 0.12, 'steel', seg=8, ink=False)
    k.text('60 KVA', 0.12, 0.62, y0 - 0.006, 0.55, 'paper', face='y-', font='display')
    k.rb(-1.28, -0.98, y0 - 0.008, y0 + 0.003, 0.5, 0.7, 'hazY', ch=0.0, ink=False)
    k.tube([(x0 - 0.02, 0.5, 0.6), (x0 - 0.3, 0.6, 0.08), (x0 - 1.4, 0.9, 0.03)], 0.025, 'rubber', seg=5, ink=False)
    k.col(x0 - 0.15, x1 + 0.15, y0 - 0.15, y1 + 0.15, 0.0, 1.85)
    k.finish('Gen', ao=ao)


def pallets(k, ao):
    """Pallets [3, 2]: the compound's stacked materials: a pallet of concrete blocks with its straps and cap sheet, a
    stack of timber on bearers with its bands, a bundle of cable ducts across the top"""
    k.begin()
    rnd = random.Random(2911)

    def pallet(x0, x1, y0, y1):
        for y in (y0 + 0.05, (y0 + y1) / 2, y1 - 0.05):
            k.rb(x0 + 0.02, x1 - 0.02, y - 0.05, y + 0.05, 0.0, 0.1, 'woodD', ch=0.006, ink=False)
        for i in range(5):
            x = x0 + 0.06 + i * (x1 - x0 - 0.12) / 4
            k.rb(x - 0.05, x + 0.05, y0, y1, 0.1, 0.13, 'wood', ch=0.004, ink=False)
    pallet(-1.45, -0.25, -0.65, 0.65)
    for zi in range(3):
        z = 0.133 + zi * 0.22
        for (xa, xb) in ((-1.42, -0.86), (-0.84, -0.28)):
            for j, (ya, yb) in enumerate(((-0.62, -0.21), (-0.2, 0.21), (0.22, 0.62))):
                k.rb(xa + 0.004, xb - 0.004, ya + 0.004, yb - 0.004, z, z + 0.212, 'concL' if (zi + j) % 2 else 'conc', ch=0.0, ink=False)
    for x in (-1.15, -0.55):
        k.tube([(x, -0.645, 0.13), (x, -0.65, 0.81), (x, 0.65, 0.81), (x, 0.645, 0.13)], 0.008, 'cabB', seg=3, ink=False)
    # timber on bearers
    for y in (-0.5, 0.5):
        k.rb(0.05, 1.45, y - 0.06, y + 0.06, 0.0, 0.1, 'woodD', ch=0.006)
    for zi in range(4):
        for i in range(4):
            y = -0.51 + i * 0.34
            k.rb(0.1 + rnd.uniform(-0.04, 0.0), 1.4 + rnd.uniform(0.0, 0.05), y - 0.15, y + 0.15, 0.103 + zi * 0.1, 0.197 + zi * 0.1,
                 'woodL' if (i + zi) % 2 else 'wood', ch=0.0, ink=False)
    for x in (0.4, 1.1):
        k.tube([(x, -0.7, 0.1), (x, -0.7, 0.51), (x, 0.7, 0.51), (x, 0.7, 0.1)], 0.01, 'steelD', seg=3, ink=False)
    for i in range(4):   # a bundle of cable ducts across the top of the timber
        y = -0.24 + i * 0.16
        k.cylr(0.0, y, 0.585 + (0.05 if i % 2 else 0.0), 0.075, 1.5, 'hazK' if i % 2 else 'cabG', seg=8, rot=(0, 90, 0), ink=False)
    k.col(-1.45, 1.45, -0.7, 0.7, 0.0, 0.85)
    k.finish('Pallets', ao=ao)


def build(k, ao):
    crane(k, ao)
    generator(k, ao)
    pallets(k, ao)
    turbine(k, ao)
    rotor(k, ao)
    control(k, ao)
    substation(k, ao)
    met_mast(k, ao)
    blade(k, ao)
    tower_sec(k, ao)
    cabin(k, ao)
    drums(k, ao)
    bags(k, ao)
    kiosk(k, ao)
    sign_board(k, ao)
