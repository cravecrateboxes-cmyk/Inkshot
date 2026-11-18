"""kit-nuclearplant set pieces and props (built with nm_kit.NKit).

The yard: Landmark_Flask [14, 4] (the spent fuel flask on its low-loader behind the tractor unit: the finned flask
body, its yellow shock absorbers, trunnions, tie-downs, the trefoil plates), Transformer [6, 5] (tank, radiator
banks, conservator, porcelain bushings, the cable box, the oil bund), FireWall [1, 6], PipeBridge / PipeBridge_V
[6, 2] (a module of the pipe bridge across the yard: portal frames on pedestals, four pipes, the cable tray, the
walkway; the V module drops a branch to a valve at the ground), Tanks [9, 9] (the demineralised water tanks in their
bund: cage ladders, the top walkway, the gauge, lettering), Container [6, 3], Jersey [2, 1], Drums [2, 2], GasCage
[2, 1], Verge [4, 2] (a kerbed lawn with shrubs), GuardHut [4, 3], MusterSign [2, 1]; floor marks RoadLine,
HatchBox [3, 3], Manhole.
The hall: Landmark_PileCap [16, 14] (the charge face: the steel deck with its 56 standpipe caps, the machine rails,
the chevron border) + Landmark_Machine (the refuelling machine on its gantry: end carriages, legs, box girders, the
shielded pod over a standpipe, the cab, ladders, the cable festoon), Pond [12, 8] (the cooling pond: its kerb and
railing, the water over the fuel racks, the handling bridge), Landmark_Control [12, 6] (the control room: a walk-in
room behind its glazing, the consoles and their screens, the mimic panel, chairs, its lit ceiling), FlaskCart [6, 3],
ShieldBlocks / ShieldBlocks_B [4, 2], Cabinets [3, 1], Monitor [2, 2], Bins [2, 2], Chain (barrier stanchions, run),
Walkway (run), Crane_Bridge (the hall's bridge crane, placed by the theme). The hall's work clusters: FlaskStand [3, 3]
(a fuel-element flask upright on its stand), ToolCart [2, 1] (the fitters' trolley), Barrier [2, 1] (a mobile radiation
shield)."""
import math
import random

import nm_kit as N
import nm58_kit as X
import nm62_kit as Q
from nm_kit import EMB


# ================================================================ the flask
def flask_body(k, x, y, z, L=4.4, R=1.15):
    """a spent fuel flask lying along x centred at (x, y, z): the body, cooling fins, the yellow shock absorber
    domes at both ends, trunnions, the lid bolts, the trefoil plates"""
    k.cylr(x - L / 2, y, z, R, L, 'caskG', seg=14, rot=(0, 90, 0), ch=0.03)
    for i in range(7):
        xx = x - L / 2 + 0.5 + i * (L - 1.0) / 6
        k.lathe([(R + 0.002, -0.03), (R + 0.16, -0.015), (R + 0.16, 0.015), (R + 0.002, 0.03)], 'steel', seg=14, x=xx, y=y, z=z, rot=(0, 90, 0),
                ink=False, caps=False)
    for s in (-1, 1):
        k.lathe([(R * 1.12, 0.0), (R * 1.12, 0.28), (R * 0.9, 0.62), (R * 0.45, 0.78), (0.0, 0.8)], 'machY', seg=14,
                x=x + s * (L / 2 - 0.02), y=y, z=z, rot=(0, s * 90, 0))
        k.lathe([(R * 1.12 + 0.005, 0.08), (R * 1.12 + 0.005, 0.2)], 'hazK', seg=14, x=x + s * (L / 2 - 0.02), y=y, z=z, rot=(0, s * 90, 0), ink=False, caps=False)
        xe = x + s * (L / 2 + 0.58)
        k.lathe([(R * 0.62, -0.02), (R * 0.66, 0.0), (R * 0.62, 0.02)], 'machYD', seg=14, x=xe, y=y, z=z, rot=(0, s * 90, 0), ink=False, caps=False)
        for t in (-1, 1):
            k.rb(*sorted((x + s * (L / 2 + 0.1), x + s * (L / 2 + 0.3))), y + t * R * 1.08 - 0.06, y + t * R * 1.08 + 0.06, z + R * 0.6, z + R * 0.85, 'steelD', ch=0.01, ink=False)
    for s in (-1, 1):
        for xx in (x - L * 0.3, x + L * 0.3):
            k.cylr(xx, y + s * R * 0.98, z, 0.22, 0.32, 'steelD', seg=8, rot=(s * -90, 0, 0))
    for s in (-1, 1):
        Q.trefoil(k, x, z + 0.25, y + s * (R + 0.17), 0.22, face=s)
        k.text('TYPE B(M) F', 0.08, x, y + s * (R + 0.18), z - 0.2, 'paper', face='y-' if s < 0 else 'y+', font='display', maxw=0.9)


def flask(k, ao):
    """Landmark_Flask [14, 4]: the tractor unit (west, facing west) and the low-loader with the flask"""
    k.begin()
    rnd = random.Random(8101)
    # the low-loader: the deck, the gooseneck, three axles of wheels, side rails
    k.rb(-3.6, 5.6, -1.25, 1.25, 0.72, 0.98, 'cladBD', ch=0.04)
    Q.bar(k, -3.58, 5.58, -1.26, -1.2, 0.68, 1.0, 'cladB', ch=0.01)
    Q.bar(k, -3.58, 5.58, 1.2, 1.26, 0.68, 1.0, 'cladB', ch=0.01)
    k.rb(-5.6, -3.4, -1.15, 1.15, 1.3, 1.62, 'cladBD', ch=0.04)
    k.prism([(-1.15, 0.98), (-1.15, 1.3), (1.15, 1.3), (1.15, 0.98)], -3.6, -3.3, 'cladBD')
    for x in (2.6, 3.7, 4.8):
        for s in (-1, 1):
            k.cylr(x, s * 0.95, 0.5, 0.5, 0.32, 'rubber', seg=10, rot=(s * -90, 0, 0))
            k.cylr(x, s * 1.27, 0.5, 0.3, 0.02, 'steelL', seg=8, rot=(s * -90, 0, 0), ink=False)
        k.rb(x - 0.08, x + 0.08, -0.8, 0.8, 0.42, 0.58, 'steelD', ch=0.01, ink=False)
    for x in (-2.4, -0.8):
        for s in (-1, 1):
            k.cylr(x, s * 0.9, 0.4, 0.4, 0.3, 'rubber', seg=10, rot=(s * -90, 0, 0))
            k.cylr(x, s * 1.205, 0.4, 0.24, 0.02, 'steelL', seg=8, rot=(s * -90, 0, 0), ink=False)
    # the flask on its cradle, the tie-down chains
    for x in (-1.7, 1.7):
        k.prism([(-1.0, 0.98), (1.0, 0.98), (0.7, 1.4), (-0.7, 1.4)], x - 0.25, x + 0.25, 'steelD')
    for x in (-1.3, 1.3):
        for s in (-1, 1):
            k.rope((x, s * 1.2, 1.0), (x + 0.2, s * 0.6, 3.25), -0.05, 0.02, 'steelL', n=5, seg=4)
    # the tractor unit: chassis, cab (windows, grille, lamps), the fuel tank, wheels, the fifth wheel
    k.rb(-7.0, -3.2, -1.05, 1.05, 0.55, 0.85, 'steelD', ch=0.02)
    k.rb(-7.0, -5.0, -1.25, 1.25, 0.86, 3.4, 'cladW', ch=0.08)
    k.rb(-7.04, -6.98 + EMB, -1.0, 1.0, 2.1, 3.0, 'glassD', ch=0.0, ink=False)
    Q.bar(k, -7.08, -6.98, -1.1, 1.1, 1.95, 2.05, 'steelL', ch=0.01)
    for s in (-1, 1):
        yv = s * 1.254
        k.rb(-6.6, -5.4, *sorted((yv, yv + s * 0.006)), 2.2, 3.0, 'glassD', ch=0.0, ink=False)
        k.rb(-6.75, -6.55, *sorted((s * 1.25, s * 1.35)), 2.3, 2.6, 'steelD', ch=0.02, ink=False)
    for i in range(6):
        Q.bar(k, -7.03, -6.98 + EMB, -0.7, 0.7, 1.0 + i * 0.12, 1.06 + i * 0.12, 'steelD', ch=0.004)
    for s in (-1, 1):
        k.rb(-7.04, -6.98 + EMB, s * 0.85 - 0.12, s * 0.85 + 0.12, 1.05, 1.25, 'lens', ch=0.0, ink=False)
    k.rb(-7.1, -6.95, -1.2, 1.2, 0.6, 0.84, 'steelD', ch=0.02)
    k.rb(-6.98, -5.02, -1.252, 1.252, 3.38, 3.48, 'hazY', ch=0.02, ink=False)
    for s in (-1, 1):
        ya, yb = sorted((s * 1.25, s * 1.258))
        k.rb(-6.95, -5.05, ya, yb, 1.62, 1.8, 'cladB', ch=0.0, ink=False)
        k.rb(-6.55, -5.45, *sorted((s * 1.258, s * 1.262)), 1.08, 2.12, 'cladG', ch=0.0, ink=False)
        for z in (0.45, 0.75):
            k.rb(-5.6, -5.1, *sorted((s * 1.18, s * 1.34)), z - 0.03, z + 0.03, 'steelL', ch=0.0, ink=False)
    k.prism([(-1.2, 3.48), (1.2, 3.48), (1.0, 4.05), (-1.0, 4.05)], -6.4, -5.1, 'cladW')
    k.text('NUCLEAR', 0.2, -6.0, -1.258, 1.4, 'cladB', face='y-', font='display', maxw=1.8)
    k.text('NUCLEAR', 0.2, -6.0, 1.258, 1.4, 'cladB', face='y+', font='display', maxw=1.8)
    for x in (-6.2, -4.4):
        for s in (-1, 1):
            k.cylr(x, s * 0.92, 0.52, 0.52, 0.34, 'rubber', seg=10, rot=(s * -90, 0, 0))
            k.cylr(x, s * 1.262, 0.52, 0.3, 0.02, 'steelL', seg=8, rot=(s * -90, 0, 0), ink=False)
    k.cylr(-4.85, -0.95, 0.95, 0.3, 0.7, 'steelL', seg=10, rot=(0, 90, 0))
    k.cylr(-4.3, 0.0, 0.86, 0.6, 0.12, 'steelD', seg=12)
    for s in (-1, 1):
        k.tube([(-5.1, s * 0.9, 3.4), (-5.1, s * 0.9, 3.9)], 0.07, 'steelL', seg=8)
    # the escort's orange beacon bar on the cab (unlit) and the flask placard
    k.rb(-6.3, -5.5, -0.6, 0.6, 4.05, 4.15, 'steelD', ch=0.02)
    for y in (-0.4, 0.4):
        k.cylr(-5.9, y, 4.15, 0.09, 0.1, 'cableO', seg=8, ink=False)
    k.col(-7.1, -5.0, -1.3, 1.3, 0.0, 4.0)
    k.col(-5.0, -3.3, -1.3, 1.3, 0.0, 1.6)
    k.col(-3.6, 5.6, -1.3, 1.3, 0.0, 1.0)
    k.col(-2.8, 2.8, -1.25, 1.25, 1.0, 3.4)
    k.finish('Landmark_Flask', ao=ao)
    # Flask: the flask itself (placed with the transporter and the trolley: its own piece, one model for both)
    k.begin()
    flask_body(k, 0.0, 0.0, 2.25, L=4.0, R=1.1)
    k.finish('Flask', ao=ao)


# ================================================================ the transformers
def bushing(k, x, y, z, h, r, c='porcel', cap='steelL'):
    prof = [(r * 0.7, 0.0)]
    n = max(3, int(h / 0.22))
    for i in range(n):
        z0 = h * i / n
        prof += [(r * 1.6, z0 + h / n * 0.25), (r * 0.7, z0 + h / n * 0.6)]
    prof += [(r * 0.7, h)]
    k.lathe(prof, c, seg=6, x=x, y=y, z=z, ink=False)
    k.cylr(x, y, z + h, r * 0.9, 0.12, cap, seg=6, ink=False)


def transformer(k, ao):
    """Transformer [6, 5]: a generator transformer in its oil bund: the tank, two radiator banks with their fans, the
    conservator on its stand, the porcelain bushings, the cable box, the rating plate, the gravel in the bund"""
    k.begin()
    rnd = random.Random(8201)
    k.rb(-2.95, 2.95, -2.45, 2.45, 0.0, 0.32, 'concL', ch=0.03)
    k.rb(-2.7, 2.7, -2.2, 2.2, 0.32, 0.36, 'concS', ch=0.0, ink=False)
    k.rb(-1.6, 1.0, -1.2, 1.2, 0.36, 3.2, 'tankG', ch=0.06)
    Q.bar(k, -1.66, 1.06, -1.26, 1.26, 3.1, 3.26, 'tankG', ch=0.02)
    for s in (-1, 1):
        k.push(-0.3, s * 1.2, 0 if s < 0 else 180)
        for i in range(9):
            x = -1.15 + i * 0.29
            k.rb(x - 0.035, x + 0.035, -0.95, -0.012, 0.7, 2.9, 'tankD' if i % 2 else 'tankG', ch=0.0, ink=False)
        k.pop()
        for x in (-1.3, 0.7):
            k.tube([(x, s * 1.2, 2.95), (x, s * 2.1, 2.95)], 0.07, 'tankG', seg=6, ink=False)
            k.tube([(x, s * 1.2, 0.65), (x, s * 2.1, 0.65)], 0.07, 'tankG', seg=6, ink=False)
        for x in (-0.9, 0.3):
            k.cylr(x, s * 2.18, 1.3, 0.34, 0.12, 'steelD', seg=12, rot=(s * -90, 0, 0), ink=False)
            k.cylr(x, s * 2.3, 1.3, 0.1, 0.03, 'steelL', seg=8, rot=(s * -90, 0, 0), ink=False)
    k.cylr(-1.9, -0.8, 3.95, 0.38, 2.6, 'tankG', seg=12, rot=(-90, 0, 0), ch=0.03)
    for y in (-0.5, 1.4):
        k.tube([(-1.9, y, 3.2), (-1.9, y, 3.6)], 0.07, 'steelD', seg=6, ink=False)
    k.tube([(-1.9, 0.3, 3.6), (-1.3, 0.3, 3.24)], 0.035, 'steelD', seg=5, ink=False)
    for i in range(3):
        bushing(k, -1.0 + i * 0.6, -0.4, 3.26, 1.5, 0.09)
        bushing(k, -1.0 + i * 0.6, 0.6, 3.26, 0.7, 0.07)
    k.rb(1.0, 1.7, -0.8, 0.8, 0.8, 2.5, 'tankG', ch=0.04)
    k.tube([(1.35, 0.0, 2.5), (1.35, 0.0, 2.9), (2.4, 0.0, 2.9), (2.4, 0.0, 0.3)], 0.12, 'tankD', seg=8)
    k.rb(-0.75, -0.25, -1.21, -1.2 + EMB, 1.6, 2.0, 'steelL', ch=0.0, ink=False)
    k.text('GT1', 0.32, -1.25, -1.215, 2.2, 'paper', face='y-', font='display')
    k.rb(0.1, 0.7, -1.205, -1.2 + EMB, 1.0, 1.4, 'hazY', ch=0.0, ink=False)
    N.slab_poly(k, [(0.25, 1.05), (0.55, 1.05), (0.4, 1.33)], -1.205, 'hazK', t=0.004)
    N.slab_poly(k, [(0.3, 1.08), (0.5, 1.08), (0.4, 1.27)], -1.211, 'hazY', t=0.004)
    N.slab_poly(k, [(0.42, 1.26), (0.36, 1.17), (0.4, 1.17), (0.37, 1.09), (0.44, 1.19), (0.4, 1.19)], -1.217, 'hazK', t=0.004)
    k.col(-1.65, 1.75, -1.3, 1.3, 0.0, 3.3)
    k.col(-1.4, 0.8, -2.3, 2.3, 0.0, 3.0)
    k.col(-2.95, 2.95, -2.45, 2.45, 0.0, 0.32)
    k.finish('Transformer', ao=ao)
    # FireWall [1, 6]: the reinforced concrete fire wall between the transformers (board-marked, a capping)
    k.begin()
    k.rb(-0.3, 0.3, -3.0, 3.0, 0.0, 5.6, 'conc', ch=0.03)
    for i in range(8):
        z = 0.7 * (i + 1)
        for s in (-1, 1):
            k.rb(*sorted((s * 0.296, s * 0.304)), -2.97, 2.97, z - 0.012, z + 0.012, 'concS', ch=0.0, ink=False)
    k.rb(-0.34, 0.34, -3.04, 3.04, 5.6, 5.75, 'concL', ch=0.02)
    for s in (-1, 1):
        k.rb(*sorted((s * 0.29, s * 0.32)), -0.35, 0.35, 2.2, 2.9, 'paper', ch=0.004, ink=False)
        k.text('FIRE WALL', 0.07, s * 0.325, 0.0, 2.6, 'redP', face='x+' if s > 0 else 'x-', font='display', maxw=0.6)
    k.col(-0.3, 0.3, -3.0, 3.0, 0.0, 5.6)
    k.finish('FireWall', ao=ao)


# ================================================================ the pipe bridge
def pipe_bridge(k, ao, kind):
    """a 6 m module of the pipe bridge (local +X runs toward the station): one portal frame on its pedestal at the
    module's middle, three pipes on their shoes (green cooling water, blue service water, white condensate), the
    cable tray, the walkway with its yellow handrails. kind: 'mid'; 'valve' (a branch dropping to a valve at the
    ground, the cage ladder up to the walkway); 'north' (the run's end at the station: the pipes run on 0.3 m into
    the wall, the walkway ends at a gate); 'south' (the run's far end: the pipes turn down into a valve pit)"""
    k.begin()
    xa, xb = (-2.4 if kind == 'south' else -3.0), (3.3 if kind == 'north' else 3.0)
    k.rb(-0.32, 0.32, -0.32, 0.32, -0.05, 0.3, 'concL', ch=0.03)
    k.rb(-0.17, 0.17, -0.17, 0.17, 0.3, 0.33, 'cladK', ch=0.005, ink=False)
    k.rb(-0.13, 0.13, -0.02, 0.02, 0.33, 6.58, 'cladK', ch=0.0)
    for sy in (-1, 1):
        k.rb(-0.13, 0.13, sy * 0.13 - 0.015, sy * 0.13 + 0.015, 0.33, 6.58, 'cladK', ch=0.004)
        k.tube([(0.0, sy * 0.15, 4.2), (0.0, sy * 0.75, 5.0)], 0.04, 'cladK', seg=4, ink=False)
    k.rb(-0.15, 0.15, -0.8, 0.8, 5.0, 5.2, 'cladK', ch=0.01)
    k.rb(-0.15, 0.15, -0.8, 0.8, 6.4, 6.6, 'cladK', ch=0.01)
    k.rb(-0.02, 0.02, -0.12, -0.1, 1.4, 1.62, 'hazY', ch=0.0, ink=False)
    for x in (-2.0, 2.0):
        k.rb(x - 0.06, x + 0.06, -0.8, 0.8, 4.9, 5.0, 'cladK', ch=0.0, ink=False)
    for (y, z, r, c) in ((-0.5, 5.42, 0.2, 'pipeG'), (0.05, 5.37, 0.15, 'pipeB'), (0.5, 5.33, 0.11, 'pipeW')):
        if kind == 'south':
            k.tube([(xb, y, z), (xa, y, z), (xa, y, 0.24)], r, c, seg=10)
        else:
            k.tube([(xa, y, z), (xb, y, z)], r, c, seg=10)
        Q.flange(k, (1.5, y, z), (1, 0, 0), r, 'steelD', t=0.05)
        k.rb(-0.18, 0.18, y - r - 0.02, y + r + 0.02, 5.2, 5.22, 'steelD', ch=0.0, ink=False)
    k.rb(-3.0, 3.0 if kind != 'north' else 2.6, -0.75, 0.75, 6.6, 6.64, 'galv', ch=0.0, ink=False)
    for s in (-1, 1):
        x1 = 3.0 if kind != 'north' else 2.6
        k.tube([(-3.0, s * 0.72, 7.6), (x1, s * 0.72, 7.6)], 0.022, 'machY', seg=5, ink=False)
        k.tube([(-3.0, s * 0.72, 7.13), (x1, s * 0.72, 7.13)], 0.016, 'machY', seg=4, ink=False)
        for x in (-1.5, 1.5):
            k.tube([(x, s * 0.72, 6.64), (x, s * 0.72, 7.62)], 0.022, 'machY', seg=4, ink=False)
    for i, c in enumerate(('cableO', 'rubber', 'cableO')):
        k.tube([(-3.0, -0.25 + i * 0.12, 6.72), (3.0 if kind != 'north' else 3.3, -0.25 + i * 0.12, 6.72)], 0.04, c, seg=5, ink=False)
    if kind == 'north':
        k.tube([(2.6, -0.72, 7.6), (2.6, 0.72, 7.6)], 0.022, 'machY', seg=5, ink=False)
        k.tube([(2.6, -0.72, 6.64), (2.6, -0.72, 7.62)], 0.022, 'machY', seg=4, ink=False)
        k.tube([(2.6, 0.72, 6.64), (2.6, 0.72, 7.62)], 0.022, 'machY', seg=4, ink=False)
        for j, (y, z, r) in enumerate(((-0.5, 5.42, 0.2), (0.05, 5.37, 0.15), (0.5, 5.33, 0.11))):
            Q.flange(k, (3.0 - 0.09 * j, y, z), (1, 0, 0), r * 1.2, 'steelD', t=0.06)
    if kind == 'south':
        k.rb(-3.0, -1.8, -1.0, 1.0, -0.05, 0.3, 'concL', ch=0.03)
        k.rb(-2.9, -1.9, -0.9, 0.9, 0.3, 0.32, 'galvD', ch=0.0, ink=False)
        for (y, c) in ((-0.5, 'pipeG'), (0.5, 'pipeW')):
            k.lathe([(0.0, -0.13), (0.2, -0.1), (0.24, 0.0), (0.2, 0.1), (0.0, 0.13)], 'redP', seg=10, x=-2.4, y=y, z=1.3)
            X.valve_wheel(k, -2.0, y, 1.3, 0.18, 'redP', hub='steelD', face='x+')
            k.tube([(-2.4, y, 1.3), (-2.02, y, 1.3)], 0.022, 'steelD', seg=6, ink=False)
        k.rb(-2.6, -2.2, -1.03, -1.0 + EMB, 0.9, 1.1, 'paper', ch=0.0, ink=False)
        k.text('PIT 3', 0.08, -2.4, -1.034, 0.96, 'pipeG', face='y-', font='display', maxw=0.36)
        k.col(-3.0, -1.8, -1.0, 1.0, 0.0, 2.0)
    if kind == 'valve':
        Q.pipe(k, [(1.4, -0.5, 5.25), (1.4, -0.5, 1.3), (1.4, -1.0, 1.3), (1.4, -1.0, 0.0)], 0.12, 'pipeG', flange_c='pipeG', every=2.0)
        k.lathe([(0.0, -0.15), (0.2, -0.12), (0.26, 0.0), (0.2, 0.12), (0.0, 0.15)], 'redP', seg=10, x=1.4, y=-0.5, z=2.2)
        k.tube([(1.4, -0.5, 2.2), (1.4, -0.9, 2.2)], 0.025, 'steelD', seg=6, ink=False)
        X.valve_wheel(k, 1.4, -0.92, 2.2, 0.22, 'redP', hub='steelD', face='y-')
        k.rb(1.1, 1.7, -1.3, -0.7, -0.05, 0.08, 'concL', ch=0.02)
        k.rb(1.2, 1.6, -0.535, -0.525, 1.55, 1.75, 'paper', ch=0.0, ink=False)
        k.text('V-204', 0.08, 1.4, -0.539, 1.6, 'pipeG', face='y-', font='display', maxw=0.36)
        for x in (-2.3, -1.85):
            k.tube([(x, 0.78, 0.0), (x, 0.78, 7.6)], 0.022, 'machY', seg=6, ink=False)
        for i in range(18):
            z = 0.3 + i * 0.38
            k.tube([(-2.3, 0.78, z), (-1.85, 0.78, z)], 0.014, 'machY', seg=3, ink=False)
        k.col(1.1, 1.7, -1.3, -0.2, 0.0, 2.4)
    k.col(-0.32, 0.32, -0.32, 0.32, 0.0, 5.0)
    k.col(-3.0, 3.0, -0.8, 0.8, 5.0, 6.7)
    k.finish({'mid': 'PipeBridge', 'valve': 'PipeBridge_V', 'north': 'PipeBridge_N', 'south': 'PipeBridge_S'}[kind], ao=ao)


# ================================================================ the tanks
def tanks(k, ao):
    """Tanks [9, 9]: two demineralised water tanks in their bund"""
    k.begin()
    rnd = random.Random(8301)
    W = 4.45
    for (x0, x1, y0, y1) in ((-W, W, -W, -W + 0.3), (-W, W, W - 0.3, W), (-W, -W + 0.3, -W + 0.3, W - 0.3), (W - 0.3, W, -W + 0.3, W - 0.3)):
        k.rb(x0, x1, y0, y1, 0.0, 0.9, 'concL', ch=0.03)
    k.rb(-W + 0.3, W - 0.3, -W + 0.3, W - 0.3, 0.0, 0.05, 'concS', ch=0.0, ink=False)
    for (x, y, h) in ((-1.9, -1.4, 8.4), (1.8, 1.5, 7.2)):
        R = 1.9
        k.lathe([(R, 0.03), (R, h), (R * 0.96, h + 0.25), (R * 0.4, h + 0.55), (0.0, h + 0.6)], 'cladW', seg=14, x=x, y=y)
        for z in (2.0, 4.0, 6.0):
            if z < h - 0.5:
                k.lathe([(R - 0.004, z - 0.03), (R + 0.025, z), (R - 0.004, z + 0.03)], 'cladG', seg=14, x=x, y=y, ink=False, caps=False)
        k.lathe([(R + 0.004, h - 1.6), (R + 0.004, h - 0.9)], 'cladB', seg=14, x=x, y=y, ink=False, caps=False)
        k.lathe([(R + 0.3, 0.02), (R + 0.3, 0.2), (R - 0.05, 0.2), (R - 0.05, 0.02)], 'concL', seg=14, x=x, y=y, ink=False)
        # the cage ladder up the side
        ax = x + R + 0.12
        for yy in (y - 0.22, y + 0.22):
            k.tube([(ax, yy, 0.2), (ax, yy, h + 1.0)], 0.022, 'galv', seg=5, ink=False)
        for i in range(int(h / 0.45)):
            k.tube([(ax, y - 0.22, 0.4 + i * 0.45), (ax, y + 0.22, 0.4 + i * 0.45)], 0.013, 'galv', seg=3, ink=False)
        for i in range(int((h - 2.4) / 1.2) + 1):
            z = 2.4 + i * 1.2
            k.lathe([(0.36, -0.015), (0.38, 0.0), (0.36, 0.015)], 'galv', seg=8, x=ax + 0.22, y=y, z=z, ink=False, caps=False)
        k.tube([(x, y, h + 0.6), (x, y, h + 1.1), (x + 0.5, y, h + 1.1)], 0.06, 'galvD', seg=6, ink=False)
        Q.pipe(k, [(x - R - 0.02, y, 0.6), (x - R - 0.45, y, 0.6), (x - R - 0.45, y, 0.05)], 0.1, 'pipeB', flange_c='steelD', every=4.0)
        # the level gauge
        k.tube([(x + 0.4, y - R - 0.08, 0.5), (x + 0.4, y - R - 0.08, h - 0.4)], 0.03, 'glass', seg=6, ink=False)
        for z in (0.5, h - 0.4):
            k.rb(x + 0.36, x + 0.44, y - R - 0.1, y - R + 0.05, z - 0.04, z + 0.04, 'steelD', ch=0.0, ink=False)
    k.text('DEMIN WATER', 0.42, -1.9, -1.4 - 1.92, 4.6, 'cladBD', face='y-', font='display', maxw=2.4)
    k.text('TANK B', 0.36, 1.8, 1.5 - 1.92, 3.6, 'cladBD', face='y-', font='display', maxw=2.0)
    # the walkway between the tank tops
    k.rb(-1.0, 1.0, -0.2, 0.4, 7.15, 7.2, 'galv', ch=0.0, ink=False)
    for s in (-1, 1):
        k.tube([(-1.0, 0.1 + s * 0.3, 8.2), (1.0, 0.1 + s * 0.3, 8.2)], 0.02, 'machY', seg=5, ink=False)
    k.rb(-0.1, 0.1, -0.1, 0.1, 0.9, 7.15, 'galvD', ch=0.01)
    for s in (-1, 1):
        k.rb(*sorted((s * 3.6, s * 4.3)), -W - 0.5, -W, 0.0, 0.3, 'concL', ch=0.03)
    k.rb(-1.0, 1.0, -W - 0.02, -W + 0.004, 0.25, 0.75, 'paper', ch=0.004)
    k.text('BUNDED AREA', 0.09, 0.0, -W - 0.024, 0.55, 'pipeG', face='y-', font='display', maxw=1.8)
    k.text('NO ENTRY WITHOUT PERMIT', 0.05, 0.0, -W - 0.024, 0.36, 'ink', face='y-', font='cond', maxw=1.8)
    k.col(-W, W, -W, W, 0.0, 0.9)
    k.col(-3.8, 0.0, -3.3, 0.5, 0.9, 8.6)
    k.col(-0.1, 3.7, -0.4, 3.4, 0.9, 7.6)
    k.finish('Tanks', ao=ao)


# ================================================================ yard props
def container(k, ao):
    """Container [6, 3]: a 20 ft ISO container (corrugated sides, the doors with their locking bars, corner
    castings, the code panel), repainted per placement"""
    k.begin()
    x0, x1, y0, y1, h = -2.95, 2.95, -1.2, 1.2, 2.55
    k.rb(x0 + 0.1, x1 - 0.1, y0 + 0.04, y1 - 0.04, 0.1, h - 0.05, 'tankD', ch=0.0, ink=False)
    for (yf, face) in ((y0 + 0.04, -1), (y1 - 0.04, 1)):
        Q.corrugated(k, x0 + 0.12, x1 - 0.12, yf + face * 0.006, 0.14, h - 0.12, 'tankG', pitch=0.36, depth=0.04, face=face, c2='tankD')
    for (x, y) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        xa, xb = sorted((x, x - math.copysign(0.16, x)))
        ya, yb = sorted((y, y - math.copysign(0.16, y)))
        k.rb(xa, xb, ya, yb, 0.0, h, 'tankD', ch=0.01)
        k.rb(xa - 0.004, xb + 0.004, ya - 0.004, yb + 0.004, -0.004, 0.16, 'steelD', ch=0.01, ink=False)
        k.rb(xa - 0.004, xb + 0.004, ya - 0.004, yb + 0.004, h - 0.16, h + 0.004, 'steelD', ch=0.01, ink=False)
    for (z0, z1) in ((0.0, 0.14), (h - 0.14, h)):
        for (ya, yb) in ((y0, y0 + 0.14), (y1 - 0.14, y1)):
            Q.bar(k, x0 + 0.16, x1 - 0.16, ya, yb, z0, z1, 'tankD', ch=0.01)
    k.rb(x0 + 0.13, x1 - 0.13, y0 + 0.1, y1 - 0.1, h - 0.06, h - 0.01, 'tankG', ch=0.0, ink=False)
    # the doors (+X end): two leaves, four locking bars with their cams and handles
    k.rb(x1 - 0.12, x1 - 0.04, y0 + 0.16, y1 - 0.16, 0.14, h - 0.14, 'tankG', ch=0.01)
    k.rb(x1 - 0.04, x1 - 0.036, -0.006, 0.006, 0.18, h - 0.18, 'tankD', ch=0.0, ink=False)
    for y in (-0.85, -0.3, 0.3, 0.85):
        k.tube([(x1 - 0.0, y, 0.2), (x1 - 0.0, y, h - 0.2)], 0.022, 'steelL', seg=6, ink=False)
        k.rb(x1 - 0.04, x1 + 0.03, y - 0.05, y + 0.05, 1.1, 1.18, 'steelL', ch=0.0, ink=False)
    k.rb(x1 - 0.03, x1 + 0.004, -1.0, -0.4, 1.9, 2.25, 'paper', ch=0.0, ink=False)
    k.text('KPNU 204117', 0.07, x1 + 0.009, -0.7, 2.06, 'ink', face='x+', font='cond', maxw=0.56)
    k.col(x0, x1, y0, y1, 0.0, h)
    k.finish('Container', ao=ao)


def jersey(k, ao):
    """Jersey [2, 1]: a precast concrete barrier (the safety-shape profile, lifting slots, a red and white chevron
    panel, its foot drain gaps)"""
    k.begin()
    prof = [(-0.3, 0.0), (0.3, 0.0), (0.3, 0.08), (0.2, 0.25), (0.09, 0.82), (-0.09, 0.82), (-0.2, 0.25), (-0.3, 0.08)]
    k.prism(prof, -0.97, 0.97, 'concL')
    for x in (-0.55, 0.55):
        k.rb(x - 0.12, x + 0.12, -0.304, 0.304, 0.0, 0.07, 'concS', ch=0.0, ink=False)
    for s in (-1, 1):
        y = s * 0.145
        k.rbr(0.0, y + s * 0.006, 0.55, 0.9, 0.006, 0.18, 'paper', rot=(s * 12.0, 0, 0), ch=0.0, ink=False)
        for i in range(4):
            x = -0.35 + i * 0.23
            k.rbr(x, y + s * 0.012, 0.55, 0.08, 0.006, 0.17, 'redP', rot=(s * 12.0, 0, 35), ch=0.0, ink=False)
    for x in (-0.6, 0.6):
        k.rb(x - 0.06, x + 0.06, -0.091, 0.091, 0.78, 0.824, 'concS', ch=0.0, ink=False)
    k.col(-0.97, 0.97, -0.3, 0.3, 0.0, 0.82)
    k.finish('Jersey', ao=ao)


def drums(k, ao):
    """Drums [2, 2]: four drums on a yellow spill pallet (a grid deck over its sump), one labelled radioactive, a
    fifth lying by it"""
    k.begin()
    k.rb(-0.75, 0.75, -0.75, 0.75, 0.0, 0.3, 'machY', ch=0.02)
    for i in range(7):
        x = -0.6 + i * 0.2
        k.rb(x - 0.012, x + 0.012, -0.72, 0.72, 0.3, 0.32, 'machYD', ch=0.0, ink=False)
    for j, (x, y) in enumerate(((-0.34, -0.34), (0.34, -0.34), (-0.34, 0.34), (0.34, 0.34))):
        c = ('cladB', 'cladB', 'machY', 'cladW')[j]
        Q.drum(k, x, y, 0.29, 0.88, c, 'steelD', z=0.32, label='paper' if j != 3 else 'hazY', seg=10)
    k.col(-0.75, 0.75, -0.75, 0.75, 0.0, 1.2)
    k.finish('Drums', ao=ao)


def gas_cage(k, ao):
    """GasCage [2, 1]: a steel mesh cage of gas bottles (coloured shoulders), the chain, the warning plate"""
    k.begin()
    for (x, y) in ((-0.9, -0.4), (0.9, -0.4), (-0.9, 0.4), (0.9, 0.4)):
        k.rb(x - 0.03, x + 0.03, y - 0.03, y + 0.03, 0.0, 1.9, 'galvD', ch=0.005)
    k.rb(-0.95, 0.95, -0.45, 0.45, 1.9, 1.95, 'galvD', ch=0.01)
    for (yf, s) in ((-0.42, -1), (0.42, 1)):
        for i in range(9):
            x = -0.85 + i * 0.2125
            k.rb(x - 0.005, x + 0.005, yf - 0.005, yf + 0.005, 0.1, 1.88, 'galv', ch=0.0, ink=False)
        for z in (0.1, 0.6, 1.2, 1.85):
            ya, yb = sorted((yf + s * 0.006, yf + s * 0.016))
            k.rb(-0.88, 0.88, ya, yb, z - 0.012, z + 0.012, 'galv', ch=0.0, ink=False)
    for i, sh in enumerate(('redP', 'pipeB', 'machY', 'pipeG')):
        x = -0.6 + i * 0.4
        k.lathe([(0.12, 0.05), (0.13, 0.08), (0.13, 1.25), (0.1, 1.38), (0.05, 1.45), (0.04, 1.55)], lambda j: sh if j >= 3 else 'steelD', seg=8, x=x, y=0.05)
        k.cylr(x, 0.05, 1.55, 0.05, 0.08, 'steelL', seg=6, ink=False)
    k.tube([(-0.9, -0.15, 1.0), (0.9, -0.15, 1.0)], 0.012, 'steelL', seg=4, ink=False)
    k.rb(-0.3, 0.3, -0.45, -0.435, 1.35, 1.7, 'hazY', ch=0.0, ink=False)
    k.text('COMPRESSED GAS', 0.05, 0.0, -0.455, 1.48, 'ink', face='y-', font='display', maxw=0.54)
    k.col(-0.95, 0.95, -0.45, 0.45, 0.0, 1.95)
    k.finish('GasCage', ao=ao)


def verge(k, ao):
    """Verge [4, 2]: a kerbed lawn: granite-grey kerbs, a raised grass bed, two shrub clumps, a young tree on
    its stake"""
    k.begin()
    rnd = random.Random(8401)
    for (x0, x1, y0, y1) in ((-2.0, 2.0, -1.0, -0.85), (-2.0, 2.0, 0.85, 1.0), (-2.0, -1.85, -0.85, 0.85), (1.85, 2.0, -0.85, 0.85)):
        Q.bar(k, x0, x1, y0, y1, 0.0, 0.16, 'concL', ch=0.012)
    k.rb(-1.85, 1.85, -0.85, 0.85, 0.0, 0.14, 'grass', ch=0.0, ink=False)
    for i in range(5):
        Q.tussock(k, rnd, rnd.uniform(-1.6, 1.6), rnd.uniform(-0.6, 0.6), 0.12, 0.13, 0.15, ('grassL', 'grass', 'grassD'), n=5)
    for (x, y, r) in ((-1.2, 0.1, 0.48), (1.15, -0.15, 0.42)):
        N.leafy(k, rnd, (x, y, 0.14 + r * 0.7), r, ('leafL', 'leaf', 'leafD'), lobes=3, n=9, ink=True)
    N.branchy_tree(k, rnd, 0.1, 0.0, 3.6, 1.1, ('leafL', 'leaf', 'leafD'), 'bark', limbs=3, tr=0.06, gnarl=0.15, z0=0.14)
    k.tube([(0.2, 0.08, 0.14), (0.2, 0.08, 1.4)], 0.025, 'bark', seg=5, ink=False)
    k.col(-2.0, 2.0, -1.0, 1.0, 0.0, 0.16)
    k.col(-1.7, -0.7, -0.4, 0.6, 0.16, 1.0)
    k.col(0.75, 1.55, -0.55, 0.25, 0.16, 0.9)
    k.finish('Verge', ao=ao)


def guard_hut(k, ao):
    """GuardHut [4, 3]: the security post: clad walls, windows all round, the door, a flat roof with its overhang,
    the air conditioner, the PASS OFFICE board"""
    k.begin()
    x0, x1, y0, y1 = -1.9, 1.9, -1.35, 1.35
    k.rb(x0 - 0.05, x1 + 0.05, y0 - 0.05, y1 + 0.05, 0.0, 0.2, 'concL', ch=0.02)
    k.rb(x0, x1, y0, y1, 0.2, 2.8, 'cladW', ch=0.04)
    k.rb(x0 - 0.04, x1 + 0.04, y0 - 0.04, y1 + 0.04, 0.205, 1.0, 'cladB', ch=0.02)
    for (a, b) in ((-1.6, -0.4), (0.3, 1.6)):
        Q.win_proud(k, a, b, 1.15, 2.35, y0 - 0.04, 'steelL', 'glassD', sill='cladG', mull=1)
    for s in (-1, 1):
        k.push(s * (x1 + 0.04), 0.0, 90 * s)
        Q.win_proud(k, -0.9, 0.9, 1.15, 2.35, -0.004, 'steelL', 'glassD', sill='cladG', mull=1)
        k.pop()
    k.rb(-0.45, 0.45, y1 + 0.04, y1 + 0.08, 0.22, 2.3, 'cladBD', ch=0.01)
    Q.handle(k, -0.3, 1.1, y1 + 0.08, 0.2, 'steelL', vertical=True, face=1)
    k.rb(x0 - 0.35, x1 + 0.35, y0 - 0.35, y1 + 0.35, 2.8, 3.0, 'cladG', ch=0.03)
    Q.bar(k, x0 - 0.36, x1 + 0.36, y0 - 0.36, y0 - 0.3, 2.95, 3.08, 'cladBD', ch=0.006)
    k.rb(-1.0, 1.0, y0 - 0.09, y0 - 0.04, 2.45, 2.72, 'paper', ch=0.006)
    k.text('PASS OFFICE', 0.15, 0.0, y0 - 0.094, 2.52, 'cladBD', face='y-', font='display', maxw=1.8)
    k.rb(0.8, 1.6, y1 + 0.04, y1 + 0.45, 1.4, 2.0, 'paper', ch=0.03)
    k.cylr(1.2, y1 + 0.452, 1.7, 0.22, 0.02, 'steelD', seg=10, rot=(-90, 0, 0), ink=False)
    k.col(x0, x1, y0, y1, 0.0, 3.0)
    k.finish('GuardHut', ao=ao)


def muster_sign(k, ao):
    """MusterSign [2, 1]: the emergency assembly point board on two posts: the green panel with the four figures
    gathered at an arrowed point, the number"""
    k.begin()
    for x in (-0.75, 0.75):
        k.cylr(x, 0.0, 0.0, 0.04, 2.6, 'galv', seg=8)
    k.rb(-0.9, 0.9, 0.04, 0.07, 1.4, 2.55, 'pipeG', ch=0.01)
    yf = 0.04
    parts = [{'pts': [(-0.82, 1.48), (0.82, 1.48), (0.82, 2.47), (-0.82, 2.47)], 'c': 'paper', 'ink': False},
             {'pts': [(-0.76, 1.54), (0.1, 1.54), (0.1, 2.41), (-0.76, 2.41)], 'c': 'pipeG', 'ink': False}]
    for i, (cx, cz) in enumerate(((-0.58, 1.75), (-0.4, 1.95), (-0.22, 1.75), (-0.04, 1.95))):
        parts.append({'pts': N.circle(cx, cz + 0.17, 0.035, n=8), 'c': 'paper', 'ink': False})
        parts.append({'pts': [(cx - 0.05, cz - 0.15), (cx - 0.02, cz - 0.15), (cx, cz - 0.05), (cx + 0.02, cz - 0.15), (cx + 0.05, cz - 0.15), (cx + 0.035, cz + 0.12),
                              (cx - 0.035, cz + 0.12)], 'c': 'paper', 'ink': False})
    parts.append({'pts': Q.arrow_pts(-0.31, 2.3, 0.3, 0.03, -1), 'c': 'paper', 'ink': False})
    parts.append({'pts': Q.arrow_pts(-0.31, 1.6, 0.3, 0.03, 1), 'c': 'paper', 'ink': False})
    X.drawing(k, parts, yf - 0.001)
    k.text('ASSEMBLY', 0.12, 0.46, yf - 0.03, 2.12, 'pipeG', face='y-', font='display', maxw=0.66)
    k.text('POINT', 0.12, 0.46, yf - 0.03, 1.94, 'pipeG', face='y-', font='display', maxw=0.66)
    k.text('3', 0.26, 0.46, yf - 0.03, 1.6, 'pipeG', face='y-', font='display')
    k.col(-0.9, 0.9, -0.08, 0.1, 0.0, 2.6)
    k.finish('MusterSign', ao=ao)


def floor_marks(k, ao):
    """floor paint (no collision; all of it clear of the floor's own joint lines, 8 - 11 mm up): Road (a cell of the
    access road's asphalt), RoadLine (asphalt with the centre dash), RoadEdge (asphalt with the white edge line on its
    -X side), HatchBox [3, 3] (a yellow keep-clear box with its diagonal hatching), Manhole (a cast cover in its
    frame), Walkway (a green pedestrian lane with yellow edges, run)"""
    T = 0.014
    for name in ('Road', 'RoadLine', 'RoadEdge'):
        k.begin()
        k.rb(-0.5, 0.5, -0.5, 0.5, 0.0, T, 'asph', ch=0.0, ink=False)
        if name == 'RoadLine':
            k.rb(-0.08, 0.08, -0.42, 0.42, T, T + 0.004, 'paper', ch=0.0, ink=False)
        if name == 'RoadEdge':
            k.rb(-0.42, -0.3, -0.5, 0.5, T, T + 0.004, 'paper', ch=0.0, ink=False)
        k.finish(name)
    k.begin()
    for (x0, x1, y0, y1) in ((-1.45, 1.45, -1.45, -1.33), (-1.45, 1.45, 1.33, 1.45), (-1.45, -1.33, -1.33, 1.33), (1.33, 1.45, -1.33, 1.33)):
        k.rb(x0, x1, y0, y1, 0.0, T + 0.004, 'hazY', ch=0.0, ink=False)
    for i in range(9):
        o = -2.0 + i * 0.5
        L = 2.66 * math.sqrt(2) - abs(o) * 1.0
        if L > 0.3:
            k.rbr(o * 0.7071, o * 0.7071, T / 2, 0.12, L - 0.15, T, 'hazY', rot=(0, 0, 45), ch=0.0, ink=False)
    k.finish('HatchBox')
    k.begin()
    k.rb(-0.42, 0.42, -0.42, 0.42, 0.0, T, 'steelD', ch=0.004, ink=False)
    k.cylr(0.0, 0.0, T, 0.34, 0.008, 'steel', seg=16, ink=False)
    for i in range(5):
        y = -0.24 + i * 0.12
        w = math.sqrt(max(0.0, 0.3 ** 2 - y ** 2))
        k.rb(-w, w, y - 0.02, y + 0.02, T + 0.008, T + 0.014, 'steelD', ch=0.0, ink=False)
    k.finish('Manhole')
    k.begin()
    k.rb(-0.5, 0.5, -0.5, 0.5, 0.0, T, 'pipeG', ch=0.0, ink=False)
    for y in (-0.47, 0.47):
        k.rb(-0.5, 0.5, y - 0.03, y + 0.03, T, T + 0.004, 'hazY', ch=0.0, ink=False)
    k.finish('Walkway')


# ================================================================ the charge face
CAP = 1.6   # the standpipe pitch


def pile_cap(k, ao):
    """Landmark_PileCap [16, 14]: the charge face: a steel deck 0.1 m up (walkable), 8 x 7 standpipe caps, the machine
    rails along the north and south edges, the chevron border, the core position numbers"""
    k.begin()
    k.rb(-7.9, 7.9, -6.9, 6.9, 0.0, 0.1, 'steelL', ch=0.02)
    k.wcol(-7.9, 7.9, -6.9, 6.9, 0.0, 0.1)
    for (x0, x1, y0, y1) in ((-7.8, 7.8, -6.8, -6.5), (-7.8, 7.8, 6.5, 6.8), (-7.8, -7.5, -6.5, 6.5), (7.5, 7.8, -6.5, 6.5)):
        k.rb(x0, x1, y0, y1, 0.1, 0.104, 'hazY', ch=0.0, ink=False)
    for i in range(26):
        x = -7.5 + i * 0.6
        for y in (-6.65, 6.65):
            k.rbr(x, y, 0.106, 0.1, 0.36, 0.004, 'hazK', rot=(0, 0, 40), ch=0.0, ink=False)
    for y in (-5.6, 5.6):
        k.rb(-7.8, 7.8, y - 0.06, y + 0.06, 0.095, 0.16, 'steelD', ch=0.01)
    for i in range(8):
        for j in range(7):
            x, y = (i - 3.5) * CAP, (j - 3) * CAP
            k.lathe([(0.42, 0.0), (0.42, 0.05), (0.2, 0.07), (0.0, 0.075)],
                    lambda q: 'machY' if q < 2 else ('steel' if q < 3 else 'steelD'), seg=8, x=x, y=y, z=0.1, ink=False)
    for i in range(8):
        k.text(chr(65 + i), 0.18, (i - 3.5) * CAP, -5.2, 0.104, 'cladBD', face='up', font='display')
    k.finish('Landmark_PileCap', ao=ao)


def machine(k, ao):
    """Landmark_Machine: the refuelling machine on its gantry over the charge face (placed with the pile cap): the
    end carriages on the rails, the portal legs, the box girders, the shielded pod down to a standpipe, the cab, the
    ladder, the cable festoon"""
    k.begin()
    mx = 1.6
    for s in (-1, 1):
        y = s * 5.6
        k.rb(mx - 1.6, mx + 1.6, y - 0.4, y + 0.4, 0.16, 0.9, 'machY', ch=0.04)
        for x in (mx - 1.1, mx + 1.1):
            k.cylr(x, y - 0.42, 0.42, 0.26, 0.84, 'steelD', seg=10, rot=(-90, 0, 0))
        Q.bar(k, mx - 1.62, mx + 1.62, y - 0.42, y + 0.42, 0.84, 0.92, 'hazK', ch=0.01)
        for x in (mx - 1.2, mx + 1.2):
            k.rb(x - 0.25, x + 0.25, y - 0.3, y + 0.3, 0.9, 7.2, 'machY', ch=0.03)
        k.tube([(mx - 1.2, y, 1.6), (mx + 1.2, y, 6.6)], 0.08, 'machYD', seg=6, ink=False)
        k.rb(mx - 1.5, mx + 1.5, y - 0.4, y + 0.4, 7.2, 7.5, 'machYD', ch=0.03)
    for x in (mx - 1.2, mx + 1.2):
        k.rb(x - 0.3, x + 0.3, -6.0, 6.0, 7.5, 8.6, 'machY', ch=0.04)
        Q.bar(k, x - 0.32, x + 0.32, -6.02, 6.02, 8.6, 8.66, 'machYD', ch=0.01)
    for s in (-1, 1):
        k.tube([(mx + s * 1.25, -6.0, 9.6), (mx + s * 1.25, 6.0, 9.6)], 0.03, 'machY', seg=6, ink=False)
        for y in (-5.0, -2.5, 0.0, 2.5, 5.0):
            k.tube([(mx + s * 1.25, y, 8.66), (mx + s * 1.25, y, 9.62)], 0.03, 'machY', seg=6, ink=False)
    # the trolley and the pod (the shielded charge machine) over standpipe column F row 4
    py = 0.0
    k.rb(mx - 1.5, mx + 1.5, py - 1.5, py + 1.5, 8.67, 9.4, 'machY', ch=0.05)
    k.lathe([(1.25, 1.2), (1.3, 1.3), (1.3, 8.3), (1.1, 8.69)], 'machY', seg=16, x=mx, y=py)
    for z in (2.6, 4.2, 5.8, 7.4):
        k.lathe([(1.296, z - 0.06), (1.33, z), (1.296, z + 0.06)], 'machYD', seg=16, x=mx, y=py, ink=False, caps=False)
    k.lathe([(0.0, 0.14), (0.5, 0.14), (0.55, 0.4), (0.8, 0.9), (1.0, 1.2)], 'steelD', seg=16, x=mx, y=py)
    k.lathe([(1.335, 4.6), (1.335, 5.2)], 'hazK', seg=16, x=mx, y=py, ink=False, caps=False)
    Q.trefoil(k, mx, 6.6, py - 1.33, 0.32)
    k.text('REFUELLING MACHINE', 0.17, mx, py - 1.36, 3.4, 'ink', face='y-', font='display', maxw=2.3)
    # the cab on the west leg's platform
    cx = mx - 2.8
    k.rb(cx - 1.0, cx + 0.6, -1.0, 1.0, 6.2, 6.3, 'machYD', ch=0.02)
    k.rb(cx - 0.9, cx + 0.5, -0.9, 0.9, 6.3, 8.4, 'cladW', ch=0.05)
    k.rb(cx - 0.92, cx - 0.9 + EMB, -0.75, 0.75, 7.2, 8.15, 'glassD', ch=0.0, ink=False)
    for y in (-0.92, 0.92):
        k.rb(cx - 0.7, cx + 0.3, *sorted((y, y - math.copysign(0.02, y) * -1)), 7.2, 8.15, 'glassD', ch=0.0, ink=False)
    k.rb(cx - 1.0, cx + 0.6, -1.0, 1.0, 8.4, 8.55, 'machY', ch=0.02)
    k.rb(cx + 0.5, cx + 1.2, -0.3, 0.3, 7.3, 7.5, 'machYD', ch=0.01)
    for y in (-0.22, 0.22):
        k.tube([(cx - 0.98, y, 0.16), (cx - 0.98, y, 6.25)], 0.02, 'machY', seg=5, ink=False)
    for i in range(15):
        k.tube([(cx - 0.98, -0.22, 0.4 + i * 0.4), (cx - 0.98, 0.22, 0.4 + i * 0.4)], 0.012, 'machY', seg=4, ink=False)
    # the cable festoon along the gantry to the trolley
    for i in range(4):
        y = -5.0 + i * 2.5
        k.rope((mx + 0.0, y, 9.3), (mx + 0.0, y + 2.5, 9.3), 0.35, 0.03, 'cableO', n=4, seg=4)
    for s in (-1, 1):
        y = s * 5.6
        k.col(mx - 1.6, mx + 1.6, y - 0.4, y + 0.4, 0.0, 0.9)
        for x in (mx - 1.2, mx + 1.2):
            k.col(x - 0.25, x + 0.25, y - 0.3, y + 0.3, 0.9, 7.2)
    k.col(mx - 1.3, mx + 1.3, py - 1.3, py + 1.3, 0.0, 8.7)
    k.col(cx - 1.0, cx + 0.6, -1.0, 1.0, 6.2, 8.6)
    k.finish('Landmark_Machine', ao=ao)


# ================================================================ the cooling pond
def pond(k, ao):
    """Pond [12, 8]: the cooling pond against the hall wall: a kerb wall 1.0 m up with its coping, a yellow railing,
    the water 0.15 m under the coping over the fuel racks (darker cells), the handling bridge on its rails with its
    mast and hoist, the pond's level gauge and life ring"""
    k.begin()
    x0, x1, y0, y1 = -5.95, 5.95, -3.95, 3.95
    T = 0.35
    for j, (a, b, c, d) in enumerate(((x0, x1, y0, y0 + T), (x0, x1, y1 - T, y1), (x0, x0 + T, y0 + T, y1 - T), (x1 - T, x1, y0 + T, y1 - T))):
        k.rb(a, b, c, d, 0.0, 0.95, 'concW', ch=0.02)
        if j < 2:
            k.rb(a - 0.02, b + 0.02, c - 0.02, d + 0.02, 0.95, 1.02, 'steelL', ch=0.01)
        else:
            k.rb(a - 0.016 * (j == 2), b + 0.016 * (j == 3), c + 0.02, d - 0.02, 0.95, 1.02, 'steelL', ch=0.0)
    k.rb(x0 + T, x1 - T, y0 + T, y1 - T, 0.0, 0.8, 'poolD', ch=0.0, ink=False)
    k.rb(x0 + T + 0.002, x1 - T - 0.002, y0 + T + 0.002, y1 - T - 0.002, 0.8, 0.86, 'pool', ch=0.0, ink=False)
    for i in range(7):
        for j in range(4):
            x, y = -4.2 + i * 1.4, -2.25 + j * 1.5
            k.rb(x - 0.56, x + 0.56, y - 0.6, y + 0.6, 0.86, 0.864, 'poolD', ch=0.0, ink=False)
    e = 0.05
    X.railing(k, [(x0 + e, -y1 + e), (x1 - e, -y1 + e), (x1 - e, y1 - e), (x0 + e, y1 - e), (x0 + e, -y1 + e + 0.3)], 1.05, 'machY', 'machY', every=2.0, z0=1.02,
              foot=False, ink=False)
    # the handling bridge across the pond on rails along the long kerbs
    bx = 1.2
    for s in (-1, 1):
        k.rb(x0 + 0.3, x1 - 0.3, s * (y1 - 0.2) - 0.05, s * (y1 - 0.2) + 0.05, 1.02, 1.1, 'steelD', ch=0.006, ink=False)
        k.rb(bx - 0.5, bx + 0.5, s * (y1 - 0.2) - 0.12, s * (y1 - 0.2) + 0.12, 1.1, 1.5, 'machY', ch=0.03)
    k.rb(bx - 0.45, bx + 0.45, -y1 + 0.12, y1 - 0.12, 1.5, 1.8, 'machY', ch=0.03)
    k.rb(bx - 0.6, bx + 0.6, -0.6, 0.6, 1.8, 2.4, 'machYD', ch=0.03)
    k.cylr(bx, 0.0, 0.85, 0.12, 0.94, 'steelL', seg=10)
    k.cylr(bx, 0.0, 2.4, 0.16, 2.2, 'steelL', seg=10)
    k.rb(bx - 0.25, bx + 0.25, -0.25, 0.25, 4.6, 4.9, 'machYD', ch=0.02)
    for s in (-1, 1):
        k.tube([(bx + 0.4, s * (y1 - 0.4), 1.8), (bx + 0.4, s * (y1 - 0.4), 2.8), (bx - 0.4, s * (y1 - 0.4), 2.8)], 0.02, 'machY', seg=5, ink=False)
    # the gauge board and the life ring on the kerb
    k.rb(x0 + 0.6, x0 + 1.2, y0 - 0.02, y0 + 0.004, 0.2, 0.85, 'paper', ch=0.004, ink=False)
    for i in range(6):
        k.rb(x0 + 0.65, x0 + 0.8 + (0.1 if i % 2 else 0.0), y0 - 0.024, y0 - 0.02 + EMB, 0.25 + i * 0.1, 0.27 + i * 0.1, 'ink', ch=0.0, ink=False)
    k.text('POND 1', 0.11, x0 + 0.95, y0 - 0.028, 0.68, 'cladBD', face='y-', font='display', maxw=0.5)
    X.ring(k, x1 - 1.2, y0 - 0.08, 0.6, 0.24, 0.05, 'redP', seg=14, tseg=5, rot=(90, 0, 0), ink=True)
    k.col(x0, x1, y0, y1, 0.0, 2.1)
    k.finish('Pond', ao=ao)


# ================================================================ the control room
def control_room(k, ao):
    """Landmark_Control [12, 6]: the central control room, walk-in, its glazed front facing +Y (the theme turns it to
    face the hall): the back wall with the mimic panel of the reactor and its circuits, two rows of consoles with
    screens, chairs, the shift desk, the lit ceiling panels, the glazing (a glow companion: Landmark_Control_Glass),
    two doorways in the front, the clock, the room's name over the front"""
    k.begin()
    rnd = random.Random(8601)
    x0, x1, y0, y1, H = -5.95, 5.95, -2.95, 2.95, 3.4
    k.rb(x0, x1, y0, y1, 0.0, 0.02, 'cladG', ch=0.0, ink=False)
    for i in range(12):
        x = x0 + (i + 0.5) * (x1 - x0) / 12
        k.rb(x - 0.004, x + 0.004, y0 + 0.2, y1 - 0.2, 0.02, 0.024, 'steelL', ch=0.0, ink=False)
    # back wall (-Y), the end walls, the roof slab with its lit panels underneath
    k.rb(x0, x1, y0, y0 + 0.25, 0.0, H, 'hallC', ch=0.02)
    for s in (-1, 1):
        k.rb(*sorted((s * x1, s * (x1 - 0.25))), y0 + 0.25, y1, 0.0, H, 'hallC', ch=0.02)
    k.rb(x0, x1, y0, y1, H, H + 0.4, 'cladG', ch=0.03)
    Q.bar(k, x0 - 0.02, x1 + 0.02, y1 - 0.12, y1 + 0.03, H + 0.25, H + 0.42, 'cladB', ch=0.01)
    for i in range(3):
        x = -3.6 + i * 3.6
        k.rb(x - 0.55, x + 0.55, -0.5, 0.1, H - 0.05, H, 'steelL', ch=0.0, ink=False)
        k.rb(x - 0.45, x + 0.45, -0.4, 0.0, H - 0.056, H - 0.05, 'cladG', ch=0.0, ink=False)
        k.rb(x - 0.4, x + 0.4, -0.24, -0.16, H - 0.062, H - 0.056, 'lampW', ch=0.0, ink=False)
    k.rb(x0 + 0.25, x1 - 0.25, y0 + 0.25, y0 + 0.26, 0.0, 1.0, 'cladBD', ch=0.0, ink=False)
    for s in (-1, 1):
        k.rb(*sorted((s * (x1 - 0.25), s * (x1 - 0.26))), y0 + 0.26, y1 - 0.2, 0.0, 1.0, 'cladBD', ch=0.0, ink=False)
    # the front: a low wall, the window frame and mullions, the two doorways (open)
    doors = [(-4.6, -3.4), (3.4, 4.6)]
    xs = [x0 + 0.25] + [v for d in doors for v in d] + [x1 - 0.25]
    for a, b in zip(xs[0::2], xs[1::2]):
        k.rb(a, b, y1 - 0.2, y1, 0.0, 1.0, 'cladB', ch=0.02)
        Q.bar(k, a, b, y1 - 0.24, y1 + 0.015, 1.0, 1.08, 'steelL', ch=0.01)
        n = max(1, int(round((b - a) / 1.2)))
        for i in range(1, n):
            x = a + (b - a) * i / n
            Q.bar(k, x - 0.04, x + 0.04, y1 - 0.14, y1 - 0.04, 1.08, H - 0.006, 'steelL', ch=0.01)
    for (a, b) in doors:
        for x in (a, b):
            Q.bar(k, x - 0.06, x + 0.06, y1 - 0.22, y1 + 0.02, 0.0, H, 'cladBD', ch=0.01, ink=True)
        k.rb(a, b, y1 - 0.2, y1, 2.4, H - 0.006, 'cladB', ch=0.01)
    # the mimic panel on the back wall: the reactor, the boilers, the circulators, the turbine, the grid
    yf = y0 + 0.25
    k.rb(-4.8, 4.8, yf, yf + 0.06, 1.1, 3.1, 'cladG', ch=0.01)
    yb = yf + 0.06
    lines = [{'pts': [(-4.6, 1.2), (4.6, 1.2), (4.6, 3.0), (-4.6, 3.0)], 'c': 'paper', 'ink': False},
             {'pts': [(-3.9, 1.6), (-2.6, 1.6), (-2.6, 2.7), (-3.9, 2.7)], 'c': 'cladK'},
             {'pts': [(-3.7, 1.75), (-2.8, 1.75), (-2.8, 2.55), (-3.7, 2.55)], 'c': 'cableO', 'ink': False}]
    for i in range(4):
        lines.append({'pts': [(-3.6 + i * 0.22, 1.8), (-3.52 + i * 0.22, 1.8), (-3.52 + i * 0.22, 2.5), (-3.6 + i * 0.22, 2.5)], 'c': 'cladK', 'ink': False})
    for i, x in enumerate((-1.9, -1.2)):
        lines.append({'pts': [(x - 0.22, 1.5), (x + 0.22, 1.5), (x + 0.22, 2.8), (x - 0.22, 2.8)], 'c': 'cladW'})
        lines.append({'pts': [(x - 0.03, 1.55), (x + 0.03, 1.55), (x + 0.03, 2.75), (x - 0.03, 2.75)], 'c': 'redP', 'ink': False})
    lines.append({'pts': [(-2.6, 2.4), (-2.12, 2.4), (-2.12, 2.46), (-2.6, 2.46)], 'c': 'redP', 'ink': False})
    lines.append({'pts': [(-2.6, 1.85), (-2.12, 1.85), (-2.12, 1.91), (-2.6, 1.91)], 'c': 'pipeB', 'ink': False})
    lines.append({'pts': [(-0.98, 2.3), (0.4, 2.3), (0.4, 2.36), (-0.98, 2.36)], 'c': 'redP', 'ink': False})
    lines.append({'pts': [(0.4, 1.9), (1.6, 1.9), (1.8, 2.15), (1.6, 2.4), (0.4, 2.4)], 'c': 'cladB'})
    lines.append({'pts': N.circle(2.4, 2.15, 0.32, n=16), 'c': 'pipeG'})
    lines.append({'pts': [(2.72, 2.12), (3.6, 2.12), (3.6, 2.18), (2.72, 2.18)], 'c': 'cladK', 'ink': False})
    for i in range(3):
        lines.append({'pts': [(3.6 + i * 0.25, 1.7), (3.66 + i * 0.25, 1.7), (3.66 + i * 0.25, 2.6), (3.6 + i * 0.25, 2.6)], 'c': 'cladK', 'ink': False})
    X.drawing(k, lines, yb + 0.004, face=1)
    for i, t in enumerate(('REACTOR 1', 'BOILERS', 'TURBINE', 'GEN', 'GRID')):
        k.text(t, 0.09, (-3.25, -1.55, 1.1, 2.4, 3.85)[i], yb + 0.04, 1.3, 'ink', face='y+', font='display', maxw=1.2)
    for i in range(10):
        x = -4.4 + i * 0.95
        k.rb(x - 0.05, x + 0.05, yb + 0.002, yb + 0.012, 2.82, 2.9, 'scrG' if i % 3 else 'cableO', ch=0.0, ink=False)
    # two rows of consoles: sloped desks with their screens, the shift supervisor's desk, chairs
    for (yc, n, x00) in ((-1.0, 3, -2.6), (0.9, 2, -1.3)):
        for i in range(n):
            xc = x00 + i * 2.6
            k.prism([(yc - 0.4, 0.0), (yc + 0.4, 0.0), (yc + 0.4, 0.78), (yc + 0.05, 0.82), (yc - 0.4, 1.05)], xc - 1.15, xc + 1.15, 'cladK')
            Q.bar(k, xc - 1.18, xc + 1.18, yc + 0.35, yc + 0.6, 0.76, 0.8, 'cladG', ch=0.01)
            for j in range(2):
                gx = xc - 0.55 + j * 1.1
                k.rb(gx - 0.36, gx + 0.36, yc - 0.406, yc - 0.4 + EMB, 0.25, 0.75, 'steelD', ch=0.0, ink=False)
                for m in range(4):
                    k.rb(gx - 0.32, gx + 0.32, yc - 0.41, yc - 0.406 + EMB, 0.32 + m * 0.11, 0.36 + m * 0.11, 'cladG', ch=0.0, ink=False)
            k.rb(xc - 1.12, xc + 1.12, yc - 0.408, yc - 0.4 + EMB, 0.0, 0.1, 'rubber', ch=0.0, ink=False)
            for j in range(3):
                sx = xc - 0.75 + j * 0.75
                k.rbr(sx, yc - 0.32, 1.32, 0.66, 0.05, 0.44, 'cladK', rot=(-12, 0, 0), ch=0.0)
                k.rbr(sx, yc - 0.29, 1.32, 0.6, 0.008, 0.38, 'scrB' if (i + j) % 3 else 'scrG', rot=(-12, 0, 0), ch=0.0, ink=False)
                k.rbr(sx, yc - 0.351, 1.31, 0.4, 0.008, 0.26, 'steelD', rot=(-12, 0, 0), ch=0.0, ink=False)
                k.rb(sx - 0.04, sx + 0.04, yc - 0.36, yc - 0.3, 1.04, 1.12, 'steelD', ch=0.0, ink=False)
            for j in range(1):
                cx = xc - 0.35 + 0.5 * (i % 2)
                cy = yc + 0.9
                k.cylr(cx, cy, 0.0, 0.25, 0.04, 'steelD', seg=5, ink=False)
                k.cylr(cx, cy, 0.04, 0.03, 0.4, 'steelD', seg=5, ink=False)
                Q.bar(k, cx - 0.24, cx + 0.24, cy - 0.24, cy + 0.24, 0.44, 0.52, 'cladBD', ch=0.02)
                k.rbr(cx, cy + 0.27, 0.82, 0.44, 0.07, 0.5, 'cladBD', rot=(10, 0, 0), ch=0.0)
    # the clock over the mimic, the room's board over the front
    k.cylr(4.4, yb + 0.003, 3.1, 0.22, 0.03, 'paper', seg=16, rot=(-90, 0, 0), ink=True)
    k.rb(4.39, 4.41, yb + 0.035, yb + 0.04, 3.1, 3.27, 'ink', ch=0.0, ink=False)
    k.rb(4.4, 4.52, yb + 0.04, yb + 0.045, 3.09, 3.11, 'ink', ch=0.0, ink=False)
    k.text('CENTRAL CONTROL ROOM', 0.13, 0.0, y1 + 0.036, H + 0.28, 'paper', face='y+', font='display', maxw=3.6)
    # collision: the back and end walls, the front between the doorways, the consoles, the roof
    k.col(x0, x1, y0, y0 + 0.25, 0.0, H + 0.4)
    for s in (-1, 1):
        k.col(*sorted((s * x1, s * (x1 - 0.25))), y0, y1, 0.0, H + 0.4)
    for a, b in zip(xs[0::2], xs[1::2]):
        k.col(a, b, y1 - 0.2, y1, 0.0, H)
    for (yc, n, x00) in ((-1.0, 3, -2.6), (0.9, 2, -1.3)):
        k.col(x00 - 1.15, x00 + (n - 1) * 2.6 + 1.15, yc - 0.4, yc + 0.4, 0.0, 1.1)
    k.col(x0, x1, y0, y1, H, H + 0.4)
    k.finish('Landmark_Control', ao=ao)
    # the glazing: a faint blue sheen drawn additive over the window bays (see-through)
    k.begin()
    for a, b in zip(xs[0::2], xs[1::2]):
        k.rb(a, b, y1 - 0.1, y1 - 0.09, 1.08, H, 'glassD', ch=0.0, ink=False)
    k.glow('Landmark_Control_Glass')


# ================================================================ hall props
def flask_cart(k, ao):
    """FlaskCart [6, 3]: a flask on its rail trolley (the rails let into the floor), the buffers"""
    k.begin()
    for y in (-0.75, 0.75):
        k.rb(-2.98, 2.98, y - 0.04, y + 0.04, 0.0, 0.012, 'steelD', ch=0.0, ink=False)
    k.rb(-2.4, 2.4, -1.1, 1.1, 0.35, 0.9, 'machY', ch=0.04)
    for x in (-1.8, 1.8):
        for y in (-0.75, 0.75):
            k.cylr(x, y - 0.1, 0.3, 0.28, 0.2, 'steelD', seg=12, rot=(-90, 0, 0), ch=0.02)
    for s in (-1, 1):
        for y in (-0.6, 0.6):
            k.cylr(s * 2.4, y, 0.55, 0.09, 0.2, 'steelD', seg=8, rot=(0, 90 * s, 0), ink=False)
    for x in (-1.4, 1.4):
        k.prism([(-0.9, 0.9), (0.9, 0.9), (0.62, 1.4), (-0.62, 1.4)], x - 0.2, x + 0.2, 'steelD')
    k.col(-2.4, 2.4, -1.1, 1.1, 0.0, 0.9)
    k.col(-2.8, 2.8, -1.2, 1.2, 0.9, 3.4)
    k.finish('FlaskCart', ao=ao)


def shield_blocks(k, ao):
    for v, name in enumerate(('ShieldBlocks', 'ShieldBlocks_B')):
        k.begin()
        rnd = random.Random(8701 + v)
        rows = [(0.0, 2), (0.6, 2), (1.2, 1)] if v == 0 else [(0.0, 2), (0.6, 1)]
        for (z, n) in rows:
            for i in range(n):
                x = (-0.5 + i * 0.99) if n == 2 else -0.48
                k.rb(x - 0.48, x + 0.48, -0.47, 0.47, z, z + 0.58, 'concW' if (i + int(z * 10)) % 2 else 'concL', ch=0.03)
                for s in (-1, 1):
                    k.rb(x - 0.12, x + 0.12, *sorted((s * 0.47, s * 0.474)), z + 0.22, z + 0.36, 'concS', ch=0.0, ink=False)
                if z == rows[-1][0]:
                    k.lathe([(0.04, 0.0), (0.04, 0.05), (0.07, 0.08), (0.07, 0.12), (0.04, 0.15), (0.0, 0.15)], 'steelD', seg=6, x=x, y=0.0, z=z + 0.58, ink=False)
                if (i + v) % 2 == 0:
                    k.text('2T', 0.12, x, -0.476, z + 0.4, 'ink', face='y-', font='display')
        k.col(-0.97, 0.97, -0.47, 0.47, 0.0, max(z + 0.58 for z, _ in rows))
        k.finish(name, ao=ao)


def cabinets(k, ao):
    """Cabinets [3, 1]: three instrument cabinets (louvred doors, window panels with meters and lamps, cable entry
    at the plinth)"""
    k.begin()
    for i in range(3):
        x = -1.0 + i * 1.0
        k.rb(x - 0.48, x + 0.48, -0.3, 0.3, 0.0, 0.1, 'cladK', ch=0.01)
        k.rb(x - 0.47, x + 0.47, -0.28, 0.3, 0.1, 2.1, 'cladG', ch=0.02)
        k.rb(x - 0.42, x + 0.42, -0.295, -0.28 + EMB, 0.2, 2.0, 'cladG', ch=0.006)
        k.rb(x - 0.3, x + 0.3, -0.3, -0.295 + EMB, 1.2, 1.8, 'glassD', ch=0.0, ink=False)
        X.gauge(k, x, 1.6, -0.302, 0.09, 'steelL', 'paper', 'redP')
        for j in range(4):
            k.cylr(x - 0.21 + j * 0.14, -0.302, 1.35, 0.025, 0.006, 'scrG' if (i + j) % 3 else 'cableO', seg=6, rot=(90, 0, 0), ink=False)
        for j in range(3):
            Q.slat(k, x - 0.3, x + 0.3, -0.31, 0.45 + j * 0.12, 0.07, 0.006, 35, 'cladK')
        Q.handle(k, x + 0.34, 1.1, -0.295, 0.2, 'steelD', vertical=True)
        k.rb(x - 0.15, x + 0.15, -0.302, -0.295 + EMB, 1.88, 1.96, 'paper', ch=0.0, ink=False)
    k.col(-1.5, 1.5, -0.32, 0.3, 0.0, 2.1)
    k.finish('Cabinets', ao=ao)


def monitor(k, ao):
    """Monitor [2, 2]: a personnel contamination monitor: two detector pillars (white shells with blue side panels, the
    hand-detector slots with their grey inserts, the foot plate between them), the header with its status display and
    lamps, the instruction board, the magenta step-off pad"""
    k.begin()
    for s in (-1, 1):
        x = s * 0.55
        k.rb(x - 0.2, x + 0.2, -0.38, 0.38, 0.0, 2.1, 'cladW', ch=0.03)
        k.rb(*sorted((x + s * 0.2, x + s * 0.206)), -0.3, 0.3, 0.2, 1.9, 'cladB', ch=0.0, ink=False)
        k.rb(*sorted((x - s * 0.2, x - s * 0.206)), -0.3, 0.3, 0.12, 0.3, 'cladB', ch=0.0, ink=False)
        k.rb(*sorted((x - s * 0.2, x - s * 0.206)), -0.3, 0.3, 1.5, 1.9, 'cladB', ch=0.0, ink=False)
        # the hand slot: a dark opening with its grey detector insert
        k.rb(*sorted((x - s * 0.21, x - s * 0.1)), -0.14, 0.14, 0.95, 1.18, 'steelD', ch=0.01, ink=False)
        k.rb(*sorted((x - s * 0.214, x - s * 0.21)), -0.1, 0.1, 0.99, 1.14, 'steel', ch=0.0, ink=False)
        k.rb(x - 0.12, x + 0.12, -0.386, -0.38 + EMB, 1.3, 1.62, 'paper', ch=0.0, ink=False)
        X.drawing(k, [{'pts': [(x - 0.05, 1.36), (x + 0.05, 1.36), (x + 0.05, 1.5), (x + 0.08, 1.54), (x + 0.02, 1.58), (x - 0.02, 1.58), (x - 0.05, 1.5)],
                       'c': 'cladB', 'ink': False}], -0.387)
    k.rb(-0.35, 0.35, -0.36, 0.36, 0.0, 0.07, 'steelD', ch=0.01)
    k.rb(-0.32, 0.32, -0.33, 0.33, 0.07, 0.08, 'steel', ch=0.0, ink=False)
    k.rb(-0.78, 0.78, -0.42, 0.42, 2.1, 2.34, 'cladB', ch=0.03)
    k.rb(-0.36, 0.36, -0.426, -0.42 + EMB, 2.15, 2.29, 'glassD', ch=0.0, ink=False)
    k.rb(-0.3, 0.1, -0.43, -0.426 + EMB, 2.19, 2.25, 'scrB', ch=0.0, ink=False)
    for i, c in enumerate(('scrG', 'cableO', 'redP')):
        k.cylr(0.2 + i * 0.07, -0.427, 2.22, 0.022, 0.006, c, seg=6, rot=(90, 0, 0), ink=False)
    k.text('MONITOR 2', 0.06, -0.55, -0.426, 2.19, 'paper', face='y-', font='display', maxw=0.3)
    k.rb(-0.75, 0.75, -0.95, -0.45, 0.0, 0.012, 'magP', ch=0.0, ink=False)
    k.text('STEP OFF', 0.09, 0.0, -0.75, 0.016, 'paper', face='up', font='display')
    k.col(-0.75, -0.35, -0.4, 0.4, 0.0, 2.3)
    k.col(0.35, 0.75, -0.4, 0.4, 0.0, 2.3)
    k.finish('Monitor', ao=ao)


def bins(k, ao):
    """Bins [2, 2]: a waste skip with its trefoil label and three lidded yellow drums"""
    k.begin()
    k.prism([(-0.7, 0.0), (0.3, 0.0), (0.5, 0.9), (-0.7, 0.9)], -0.9, 0.2, 'machY')
    Q.bar(k, -0.92, 0.22, -0.72, 0.52, 0.86, 0.92, 'machYD', ch=0.01)
    Q.trefoil(k, -0.35, 0.5, -0.7, 0.16)
    # the skip's pressed ribs down its ends, the lifting lugs on its sides, the drop-down door's hinge bar
    for x in (-0.9, 0.2):
        for y in (-0.45, -0.1, 0.25):
            k.rb(*sorted((x, x + (0.04 if x > 0 else -0.04))), y - 0.04, y + 0.04, 0.06, 0.84, 'machYD', ch=0.0, ink=False)
        X.ring(k, x + (0.06 if x > 0 else -0.06), 0.2, 0.62, 0.07, 0.015, 'steelD', seg=8, tseg=3, rot=(0, 90, 0))
    k.tube([(-0.9, -0.73, 0.12), (0.2, -0.73, 0.12)], 0.025, 'machYD', seg=6, ink=False)
    for (x, y) in ((0.6, -0.5), (0.6, 0.15), (0.0, 0.62)):
        Q.drum(k, x, y, 0.27, 0.86, 'machY', 'machYD', label='magP', seg=10)
    k.col(-0.92, 0.88, -0.78, 0.9, 0.0, 0.92)
    k.finish('Bins', ao=ao)


def scaffold(k, ao):
    """Scaffold [3, 2]: a mobile access tower (aluminium frames on castors, two decks with toe boards, the guard
    rails, the internal ladder, the green SAFE TO USE tag), a tool box on the lower deck"""
    k.begin()
    x0, x1, y0, y1 = -1.25, 1.25, -0.7, 0.7
    for (x, y) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        k.tube([(x, y, 0.22), (x, y, 4.2)], 0.025, 'galv', seg=6, ink=True)
        k.cylr(x, y, 0.02, 0.06, 0.08, 'rubber', seg=8, rot=(90, 0, 0), ink=False)
        k.rb(x - 0.04, x + 0.04, y - 0.04, y + 0.04, 0.1, 0.22, 'galvD', ch=0.0, ink=False)
    for z in (0.5, 1.5, 2.5, 3.5):
        for (ax, ay, bx, by) in ((x0, y0, x1, y0), (x0, y1, x1, y1)):
            k.tube([(ax, ay, z), (bx, by, z)], 0.018, 'galv', seg=4, ink=False)
        for x in (x0, x1):
            k.tube([(x, y0, z), (x, y1, z)], 0.018, 'galv', seg=4, ink=False)
    for (z0, z1) in ((0.5, 1.5), (1.5, 2.5), (2.5, 3.5)):
        k.tube([(x0, y0, z0), (x1, y0, z1)], 0.014, 'galv', seg=4, ink=False)
        k.tube([(x0, y1, z1), (x1, y1, z0)], 0.014, 'galv', seg=4, ink=False)
    for z in (1.5, 3.5):
        k.rb(x0 + 0.03, x1 - 0.03, y0 + 0.03, y1 - 0.03, z + 0.02, z + 0.06, 'galvD', ch=0.006)
        k.rb(x0 + 0.03, x1 - 0.03, y0 + 0.006, y0 + 0.026, z + 0.06, z + 0.21, 'machY', ch=0.0, ink=False)
        k.rb(x0 + 0.03, x1 - 0.03, y1 - 0.026, y1 - 0.006, z + 0.06, z + 0.21, 'machY', ch=0.0, ink=False)
    for z in (4.2,):
        for (ax, ay, bx, by) in ((x0, y0, x1, y0), (x0, y1, x1, y1), (x0, y0, x0, y1), (x1, y0, x1, y1)):
            k.tube([(ax, ay, z), (bx, by, z)], 0.02, 'machY', seg=5, ink=False)
    for i in range(12):
        z = 0.3 + i * 0.3
        k.tube([(x1 - 0.02, -0.2, z), (x1 - 0.02, 0.2, z)], 0.012, 'galvD', seg=3, ink=False)
    k.rb(-0.3, 0.1, y0 - 0.012, y0 + 0.004, 1.0, 1.3, 'pipeG', ch=0.0, ink=False)
    k.text('SAFE TO USE', 0.045, -0.1, y0 - 0.017, 1.12, 'paper', face='y-', font='display', maxw=0.36)
    k.rb(0.2, 0.75, -0.15, 0.15, 1.58, 1.82, 'redP', ch=0.02)
    k.col(x0 - 0.05, x1 + 0.05, y0 - 0.05, y1 + 0.05, 0.0, 4.3)
    k.finish('Scaffold', ao=ao)


def chain(k, ao):
    """Chain (run): a radiation boundary: a stanchion on its weighted base and the magenta and yellow chain on to the
    next one (local +X); Chain_Post: the stanchion that ends a run"""
    for name in ('Chain', 'Chain_Post'):
        k.begin()
        k.cylr(0.0, 0.0, 0.0, 0.17, 0.05, 'machYD', seg=10)
        k.lathe([(0.03, 0.05), (0.03, 0.9), (0.045, 0.92), (0.045, 0.98), (0.0, 1.0)], lambda i: 'magP' if i < 1 else 'machY', seg=8)
        if name == 'Chain':
            pts = []
            for i in range(9):
                t = i / 8
                pts.append((0.05 + 0.9 * t, 0.0, 0.93 - 0.14 * math.sin(math.pi * t)))
            for i in range(8):
                k.tube([pts[i], pts[i + 1]], 0.012, 'magP' if i % 2 else 'machY', seg=4, ink=False)
        k.col(-0.12, 0.12, -0.12, 0.12, 0.0, 1.0)
        k.finish(name, ao=ao)


def crane_bridge(k, ao):
    """Crane_Bridge: the hall's bridge crane (spanning 45.4 m between the runways along X): two box girders, the
    end trucks on their wheels, the crab with its hoist drum and cab, the hook block hanging"""
    k.begin()
    S = 22.7
    for y in (-1.0, 1.0):
        k.rb(-S + 0.6, S - 0.6, y - 0.32, y + 0.32, 11.9, 13.2, 'machY', ch=0.05)
        Q.bar(k, -S + 0.58, S - 0.58, y - 0.34, y + 0.34, 13.2, 13.26, 'machYD', ch=0.01)
    for s in (-1, 1):
        x = s * (S - 0.3)
        k.rb(x - 0.32, x + 0.32, -2.8, 2.8, 11.82, 12.6, 'machY', ch=0.04)
        for y in (-2.2, 2.2):
            k.cylr(x - 0.1, y, 11.95, 0.18, 0.2, 'steelD', seg=10, rot=(0, 90, 0), ink=False)
    X.hazard(k, -1.5, 1.5, 12.2, 12.9, -1.322, 'hazY', 'hazK', n=5)
    k.text('SWL 120 T', 0.5, 6.0, -1.325, 12.3, 'ink', face='y-', font='display', maxw=4.0)
    # the crab
    cx = -6.0
    k.rb(cx - 1.6, cx + 1.6, -1.6, 1.6, 13.26, 13.8, 'machYD', ch=0.04)
    k.cylr(cx - 1.2, 0.0, 14.3, 0.5, 2.4, 'steelD', seg=14, rot=(0, 90, 0), ch=0.03)
    k.rb(cx + 0.7, cx + 1.5, -1.2, 0.2, 13.8, 14.6, 'cladK', ch=0.04)
    for y in (-0.25, 0.25):
        k.tube([(cx, y, 13.3), (cx, y, 8.6)], 0.022, 'steelL', seg=4, ink=False)
    k.rb(cx - 0.35, cx + 0.35, -0.4, 0.4, 8.0, 8.7, 'machY', ch=0.04)
    k.lathe([(0.06, 0.0), (0.07, -0.25), (0.22, -0.45), (0.18, -0.62), (0.05, -0.55), (0.12, -0.42), (0.0, -0.3)], 'steelD', seg=8, x=cx, y=0.0, z=8.0)
    k.rb(cx - 0.6, cx + 0.2, -1.6, -0.6, 10.8, 11.9, 'cladW', ch=0.04)
    k.rb(cx - 0.62, cx - 0.6 + EMB, -1.5, -0.7, 11.1, 11.75, 'glassD', ch=0.0, ink=False)
    k.finish('Crane_Bridge', ao=False)


def build(k, ao):
    flask(k, ao)
    transformer(k, ao)
    for kind in ('mid', 'valve', 'north', 'south'):
        pipe_bridge(k, ao, kind)
    tanks(k, ao)
    container(k, ao)
    jersey(k, ao)
    drums(k, ao)
    gas_cage(k, ao)
    verge(k, ao)
    guard_hut(k, ao)
    muster_sign(k, ao)
    floor_marks(k, ao)
    pile_cap(k, ao)
    machine(k, ao)
    pond(k, ao)
    control_room(k, ao)
    flask_cart(k, ao)
    shield_blocks(k, ao)
    cabinets(k, ao)
    monitor(k, ao)
    bins(k, ao)
    scaffold(k, ao)
    chain(k, ao)
    flask_stand(k, ao)
    tool_cart(k, ao)
    barrier(k, ao)


# ================================================================ the hall's work clusters
def flask_stand(k, ao):
    """FlaskStand [3, 3]: a fuel-element flask standing upright on its stand by the charge face: the stand's plinth with
    its striped kick plate and corner guards, the flask (finned body, the shielded lid with its bolt ring and lifting
    trunnions, the trefoil plates), the inspection step with its handrail, the flask's number"""
    k.begin()
    k.rb(-1.45, 1.45, -1.45, 1.45, 0.0, 0.3, 'steelD', ch=0.03)
    for (x0, x1, y0, y1) in ((-1.45, 1.45, -1.456, -1.447), (-1.45, 1.45, 1.447, 1.456), (-1.456, -1.447, -1.4, 1.4), (1.447, 1.456, -1.4, 1.4)):
        k.rb(x0, x1, y0, y1, 0.04, 0.26, 'hazY', ch=0.0, ink=False)
    for i in range(6):
        x = -1.25 + i * 0.5
        k.rbr(x, -1.462, 0.15, 0.14, 0.006, 0.3, 'hazK', rot=(0, 40, 0), ch=0.0, ink=False)
    k.rb(-1.2, 1.2, -1.2, 1.2, 0.3, 0.36, 'machYD', ch=0.01)
    R = 0.85
    k.cylr(0.0, 0.0, 0.36, R, 2.2, 'caskG', seg=16, ch=0.03)
    for i in range(4):
        k.lathe([(R + 0.002, 0.0), (R + 0.12, 0.02), (R + 0.12, 0.05), (R + 0.002, 0.07)], 'steel', seg=12, z=0.75 + i * 0.42, ink=False, caps=False)
    k.cylr(0.0, 0.0, 2.56, R + 0.08, 0.22, 'machY', seg=16, ch=0.02)
    for i in range(8):
        a = i / 8 * 2 * math.pi
        k.cylr(math.cos(a) * (R - 0.08), math.sin(a) * (R - 0.08), 2.78, 0.04, 0.05, 'steelD', seg=6, ink=False)
    k.lathe([(0.35, 2.78), (0.35, 2.92), (0.22, 2.98), (0.0, 2.98)], 'steelL', seg=12)
    for s in (-1, 1):
        k.cylr(s * (R + 0.02), 0.0, 1.9, 0.14, 0.2, 'steelL', seg=10, rot=(0, 90 * s, 0))
        k.cylr(s * (R + 0.22), 0.0, 1.9, 0.19, 0.05, 'steelD', seg=10, rot=(0, 90 * s, 0), ink=False)
    Q.trefoil(k, 0.0, 1.55, -R - 0.13, 0.2)
    k.rb(-0.3, 0.3, -R - 0.13, -R + 0.05, 1.05, 1.25, 'paper', ch=0.0, ink=False)
    k.text('F-07', 0.12, 0.0, -R - 0.134, 1.09, 'ink', face='y-', font='display')
    # the inspection step on the east side, its rail
    k.rb(0.95, 1.4, -0.6, 0.6, 0.36, 0.7, 'galv', ch=0.01)
    for i in range(4):
        k.rb(0.97, 1.38, -0.58 + i * 0.3, -0.5 + i * 0.3, 0.7, 0.705, 'galvD', ch=0.0, ink=False)
    for y in (-0.55, 0.55):
        k.tube([(1.36, y, 0.68), (1.36, y, 1.7)], 0.025, 'hazY', seg=5, ink=False)
    k.tube([(1.36, -0.55, 1.7), (1.36, 0.55, 1.7)], 0.025, 'hazY', seg=5, ink=False)
    k.col(-1.45, 1.45, -1.45, 1.45, 0.0, 0.36)
    k.col(-R - 0.1, R + 0.1, -R - 0.1, R + 0.1, 0.36, 2.98)
    k.col(0.95, 1.4, -0.6, 0.6, 0.36, 0.7)
    k.finish('FlaskStand', ao=ao)


def tool_cart(k, ao):
    """ToolCart [2, 1]: the fitters' tool trolley: a tubular frame on castors, two trays with lips, a red tool chest of
    drawers on the top tray, a torque wrench and spanners laid out, a coil of hose on the bottom tray, the push handle"""
    k.begin()
    x0, x1, y0, y1 = -0.85, 0.85, -0.38, 0.38
    for x in (x0 + 0.04, x1 - 0.04):
        for y in (y0 + 0.04, y1 - 0.04):
            k.tube([(x, y, 0.16), (x, y, 0.95)], 0.02, 'steelL', seg=6, ink=False)
            k.cylr(x, y - 0.025, 0.07, 0.07, 0.05, 'rubber', seg=10, rot=(-90, 0, 0), ink=False)
            k.rb(x - 0.03, x + 0.03, y - 0.03, y + 0.03, 0.12, 0.16, 'steelD', ch=0.0, ink=False)
    for z in (0.3, 0.9):
        k.rb(x0, x1, y0, y1, z, z + 0.03, 'cladB', ch=0.006)
        for (a, b, c, d) in ((x0, x1, y0 - 0.006, y0 + 0.02), (x0, x1, y1 - 0.02, y1 + 0.006)):
            k.rb(a, b, c, d, z + 0.03, z + 0.07, 'cladB', ch=0.0, ink=False)
    k.tube([(x1 - 0.04, y0 + 0.04, 0.95), (x1 + 0.12, y0 + 0.04, 1.05), (x1 + 0.12, y1 - 0.04, 1.05), (x1 - 0.04, y1 - 0.04, 0.95)], 0.018, 'rubber', seg=6, ink=False)
    # the tool chest
    k.rb(-0.7, 0.2, -0.3, 0.3, 0.93, 1.33, 'redP', ch=0.015)
    for i in range(4):
        z = 0.97 + i * 0.09
        k.rb(-0.66, 0.16, -0.306, -0.3 + 0.003, z, z + 0.075, 'redD', ch=0.0, ink=False)
        k.rb(-0.35, -0.15, -0.312, -0.306 + 0.003, z + 0.03, z + 0.045, 'steelL', ch=0.0, ink=False)
    k.rb(-0.72, 0.22, -0.32, 0.32, 1.33, 1.37, 'redD', ch=0.01)
    # tools on the top tray, the hose coil below
    k.rbr(0.5, -0.08, 0.95, 0.5, 0.03, 0.025, 'steelL', rot=(0, 0, 18), ch=0.0, ink=False)
    k.cylr(0.27, -0.16, 0.94, 0.04, 0.03, 'steelD', seg=8, ink=False)
    for i, (x, y, a) in enumerate(((0.45, 0.12, -10), (0.55, 0.22, 25))):
        k.rbr(x, y, 0.945 + 0.004 * i, 0.26, 0.022, 0.012, 'steel', rot=(0, 0, a), ch=0.0, ink=False)
    X.ring(k, 0.1, 0.0, 0.42, 0.22, 0.03, 'hazY', seg=12, tseg=4)
    X.ring(k, 0.1, 0.0, 0.48, 0.2, 0.03, 'hazY', seg=12, tseg=4)
    k.col(x0, x1 + 0.12, y0, y1, 0.0, 1.37)
    k.finish('ToolCart', ao=ao)


def barrier(k, ao):
    """Barrier [2, 1]: a mobile radiation shield: a heavy steel-faced shielding panel in its yellow frame on a castored
    base, the lead-glass viewing window, the trefoil board, the push bar and the weight plate"""
    k.begin()
    k.rb(-0.95, 0.95, -0.35, 0.35, 0.12, 0.26, 'machYD', ch=0.02)
    for x in (-0.8, 0.8):
        for y in (-0.24, 0.24):
            k.cylr(x, y - 0.03, 0.06, 0.06, 0.06, 'rubber', seg=10, rot=(-90, 0, 0), ink=False)
            k.rb(x - 0.04, x + 0.04, y - 0.04, y + 0.04, 0.1, 0.12, 'steelD', ch=0.0, ink=False)
    k.rb(-0.86, 0.86, -0.1, 0.1, 0.27, 1.86, 'caskG', ch=0.02)
    for x in (-0.92, 0.82):
        Q.bar(k, x, x + 0.1, -0.13, 0.13, 0.26, 1.87, 'machY', ch=0.012)
    Q.bar(k, -0.935, 0.935, -0.135, 0.135, 1.85, 1.95, 'machY', ch=0.012)
    k.rb(-0.35, 0.35, -0.106, -0.1 + 0.003, 1.3, 1.7, 'steelD', ch=0.0, ink=False)
    k.rb(-0.3, 0.3, -0.112, -0.106 + 0.003, 1.35, 1.65, 'glassD', ch=0.0, ink=False)
    Q.trefoil(k, -0.4, 0.75, -0.104, 0.16)
    k.rb(0.05, 0.75, -0.11, -0.1 + 0.003, 0.55, 0.95, 'hazY', ch=0.0, ink=False)
    k.text('2.4 T', 0.12, 0.4, -0.114, 0.69, 'ink', face='y-', font='display', maxw=0.6)
    k.tube([(0.86, 0.12, 1.05), (0.86, 0.32, 1.05), (0.86, 0.32, 1.45), (0.86, 0.12, 1.45)], 0.02, 'steelL', seg=6, ink=False)
    k.col(-0.95, 0.95, -0.35, 0.35, 0.0, 1.95)
    k.finish('Barrier', ao=ao)
