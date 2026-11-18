"""kit-skiresort buildings (built with nm_kit.NKit): the lodge (zone 1 landmark), the chairlift's drive terminal, the
snow-cat garage (zone 2 landmark), the ski patrol hut, the ticket kiosk and the trail map board.

Landmark_Lodge [20, 10] (+ Landmark_LodgeRoof, Landmark_LodgeDeck): a big alpine lodge facing south: a coursed rubble
ground floor with deep-set restaurant windows and the entrance, a larch-boarded upper floor with shuttered windows
and carved balconies, a cross gable glazed from the balcony to the apex, the long roof under its snow load with snow
guards, icicles and a stone chimney, the sun deck in front (walkable, two flights of steps, a railing with snow on its
cap) with loungers and the menu board.
Landmark_LiftBase [10, 8]: the drive terminal: the bullwheel under its red hood on a steel girder and two portal
legs, three chairs parked round the wheel, the loading mat and its maze, the operator's cabin, the load board.
Landmark_Garage [16, 10] (+ Landmark_GarageRoof): the piste service garage: a steel portal frame clad in red
corrugated sheet on a concrete upstand, the west bay open (walk in: the workshop, the spare tiller on its stands,
the bench and tool board, drums, the chain hoist), the east bay's sectional door shut, the side door, downpipes.
PatrolHut [5, 4], Kiosk [3, 3], TrailMap [4, 1]."""
import math
import random

import nm_kit as N
import nm58_kit as X
import nm62_kit as Q
from nm_kit import EMB

SNOW = ('snow', 'snowB')


def icicles(k, rnd, x0, x1, y, z, n=None, L=0.35):
    """a fringe of icicles under an eave (thin faceted spikes of different lengths)"""
    n = n or max(2, int((x1 - x0) / 0.45))
    for i in range(n):
        x = x0 + (x1 - x0) * (i + rnd.uniform(0.2, 0.8)) / n
        l_ = L * rnd.uniform(0.3, 1.0)
        r = 0.03 + l_ * 0.05
        k.hullp([(x + math.cos(a) * r, y + math.sin(a) * r, z) for a in (0.0, 2.1, 4.2)] + [(x + rnd.uniform(-0.01, 0.01), y, z - l_)], 'ice', ink=False)


def shutter_pair(k, x0, x1, z0, z1, yf, c, c2):
    """a pair of louvred shutters folded back beside a window"""
    w = (x1 - x0) * 0.42
    for xa in (x0 - w - 0.03, x1 + 0.03):
        Q.bar(k, xa, xa + w, yf - 0.045, yf + EMB, z0 + 0.03, z1 - 0.03, c, ch=0.008)
        n = int((z1 - z0) / 0.22)
        for i in range(1, n):
            z = z0 + (z1 - z0) * i / n
            Q.slat(k, xa + 0.04, xa + w - 0.04, yf - 0.05, z, 0.05, 0.012, 35, c2)


def flower_box(k, rnd, x0, x1, yf, z):
    """a window box (winter: snow in it, a few fir sprigs)"""
    Q.bar(k, x0, x1, yf - 0.22, yf + EMB, z - 0.18, z, 'woodD', ch=0.012)
    for x in (x0 + 0.08, x1 - 0.08):
        Q.bar(k, x - 0.02, x + 0.02, yf - 0.2, yf + EMB, z - 0.32, z - 0.18, 'woodD', ch=0.004)
    Q.snow_box(k, rnd, x0 + 0.02, x1 - 0.02, yf - 0.2, yf - 0.02, z, 0.05, SNOW, over=0.012, droop=0.0)


def emblem(k, cx, cz, yf, s, face=-1):
    """the lodge's emblem: a snow-capped peak under a sun, two crossed skis, in layers"""
    pk = [(cx - 0.5 * s, cz - 0.3 * s), (cx - 0.12 * s, cz + 0.28 * s), (cx + 0.05 * s, cz + 0.1 * s), (cx + 0.2 * s, cz + 0.38 * s), (cx + 0.55 * s, cz - 0.3 * s)]
    cap = [(cx - 0.24 * s, cz + 0.06 * s), (cx - 0.12 * s, cz + 0.28 * s), (cx + 0.0 * s, cz + 0.13 * s), (cx - 0.08 * s, cz + 0.1 * s)]
    cap2 = [(cx + 0.08 * s, cz + 0.16 * s), (cx + 0.2 * s, cz + 0.38 * s), (cx + 0.33 * s, cz + 0.12 * s), (cx + 0.2 * s, cz + 0.18 * s)]
    parts = [{'pts': N.circle(cx, cz, 0.62 * s, n=20), 'c': 'woodL', 'ink': True},
             {'pts': N.circle(cx + 0.25 * s, cz + 0.3 * s, 0.14 * s, n=12), 'c': 'hazY', 'hi': 'paper'},
             {'pts': pk, 'c': 'signB', 'sh': 'fabB'},
             {'polys': [cap, cap2], 'c': 'paper', 'ink': False},
             {'pts': [(cx - 0.45 * s, cz - 0.45 * s), (cx - 0.4 * s, cz - 0.5 * s), (cx + 0.45 * s, cz - 0.05 * s), (cx + 0.4 * s, cz)], 'c': 'cladR'},
             {'pts': [(cx + 0.45 * s, cz - 0.45 * s), (cx + 0.4 * s, cz - 0.5 * s), (cx - 0.45 * s, cz - 0.05 * s), (cx - 0.4 * s, cz)], 'c': 'cladR'}]
    N.drawing(k, parts, yf, face=face)


# ================================================================ the lodge
BX0, BX1, BY0, BY1 = -9.0, 9.0, -0.8, 4.6      # the body
GTOP, ETOP = 3.3, 6.2                             # top of the stone storey, the eaves
RIDGE = 9.6
CG = (-3.0, 3.0, -1.6)                             # the cross gable: x0, x1, its front face


def lodge(k, ao):
    k.begin()
    rnd = random.Random(2001)
    # ---- the stone ground floor: walls built round their openings, rubble on the faces
    wins = [(-8.2, -6.0, 0.9, 2.6), (-5.4, -3.6, 0.9, 2.6), (3.6, 5.4, 0.9, 2.6), (6.0, 8.2, 0.9, 2.6)]
    door = (-1.1, 1.1, 0.0, 2.6)
    Q.holed_wall(k, BX0, CG[0], 0.0, GTOP, BY0, BY0 + 0.45, [w for w in wins if w[1] < CG[0]], 'stoneD', ink=True)
    Q.holed_wall(k, CG[1], BX1, 0.0, GTOP, BY0, BY0 + 0.45, [w for w in wins if w[0] > CG[1]], 'stoneD', ink=True)
    # the cross gable's ground floor: the entrance between two narrow lights
    cg_w = [(-2.5, -1.7, 0.9, 2.6), door, (1.7, 2.5, 0.9, 2.6)]
    Q.holed_wall(k, CG[0], CG[1], 0.0, GTOP, CG[2], CG[2] + 0.45, cg_w, 'stoneD', ink=True)
    for s in (-1, 1):
        Q.bar(k, *sorted((s * CG[0], s * (CG[0] + 0.45))), CG[2] + 0.45, BY0 + 0.45, 0.0, GTOP, 'stoneD', ch=0.01, ink=True)
    Q.bar(k, BX0, BX1, BY0 + 0.45, BY1, 0.0, ETOP - 0.05, 'stone', ch=0.05)          # the body behind (back and ends, ink=True)
    Q.bar(k, CG[0] + 0.45, CG[1] - 0.45, CG[2] + 0.45, BY0 + 0.46, 0.0, GTOP, 'stone', ch=0.02, ink=True)
    pipes = [(-8.92, -8.78, 0.0, 3.3), (8.78, 8.92, 0.0, 3.3)]
    Q.rubble(k, rnd, BX0 + 0.02, CG[0] - 0.02, 0.05, GTOP - 0.12, BY0, ('stone', 'stoneD', 'rockL'), size=(0.78, 0.44), skip=wins + pipes)
    Q.rubble(k, rnd, CG[1] + 0.02, BX1 - 0.02, 0.05, GTOP - 0.12, BY0, ('stone', 'stoneD', 'rockL'), size=(0.78, 0.44), skip=wins + pipes)
    Q.rubble(k, rnd, CG[0] + 0.02, CG[1] - 0.02, 0.05, GTOP - 0.12, CG[2], ('stone', 'stoneD', 'rockL'), size=(0.66, 0.4), skip=cg_w + [(-2.4, 2.4, 2.7, 3.3)])
    for s in (-1, 1):   # quoins on the ends
        for i in range(6):
            z = 0.05 + i * 0.54
            w = 0.5 if i % 2 else 0.32
            Q.bar(k, *sorted((s * (BX1 + 0.012), s * (BX1 - w))), BY0 - 0.02, BY0 + 0.4, z, z + 0.5, 'rockL', ch=0.02)
    for (x0, x1, z0, z1) in wins + cg_w[::2]:
        Q.win(k, x0, x1, z0, z1, BY0 if x1 < CG[0] or x0 > CG[1] else CG[2], 0.3, 'woodD', 'glassD', sill='rockL', reveal='stone', mull=1 if x1 - x0 > 1.2 else 0, tran=1)
        yy = BY0 if x1 < CG[0] or x0 > CG[1] else CG[2]
        Q.bar(k, x0 - 0.12, x1 + 0.12, yy - 0.06, yy + EMB, z1, z1 + 0.22, 'rockL', ch=0.02)    # a stone lintel
    # the entrance: double doors with glazed panels in a heavy timber frame, a carved lintel board
    y = CG[2]
    Q.bar(k, -1.0, 1.0, y + 0.26, y + 0.3, 0.0, 2.5, 'woodD', ch=0.01, ink=True)
    for s in (-1, 1):
        a, b = sorted((s * 0.02, s * 0.95))
        Q.bar(k, a, b, y + 0.2, y + 0.26, 0.02, 2.45, 'wood', ch=0.012)
        Q.bar(k, a + 0.14, b - 0.14, y + 0.19, y + 0.21, 1.1, 2.2, 'glassW', ch=0.004)
        N.frame_bars(k, a + 0.14, b - 0.14, 1.1, 2.2, y + 0.2, 0.04, 0.03, 'woodD')
        Q.handle(k, s * 0.12, 1.05, y + 0.2, 0.3, 'steel', vertical=True)
    N.frame_bars(k, -1.1, 1.1, 0.0, 2.6, y, 0.12, 0.08, 'woodD')
    # snow banked against the foot of the walls between the openings, a downpipe at each end
    for (x, w) in ((-8.6, 0.5), (8.6, 0.5), (-3.3, 0.3), (3.3, 0.3)):
        Q.drift(k, rnd, x, BY0 - 0.25, w, 0.3, 0.45, ('snow', 'snowB', 'snowD'), crest=0.6)
    for s in (-1, 1):
        k.tube([(s * 8.85, BY0 - 0.12, ETOP - 0.1), (s * 8.85, BY0 - 0.12, 0.25), (s * 8.85, BY0 - 0.35, 0.08)], 0.05, 'steelD', seg=8)
        for z in (1.0, 2.6, 4.6):
            Q.bar(k, s * 8.85 - 0.06, s * 8.85 + 0.06, BY0 - 0.12, BY0 + EMB, z - 0.025, z + 0.025, 'steelD', ch=0.004)
    # wall lanterns either side of the door (plain glass: nothing glows in the day)
    for s in (-1, 1):
        Q.bar(k, s * 1.45 - 0.05, s * 1.45 + 0.05, CG[2] - 0.12, CG[2] + EMB, 2.0, 2.2, 'steelD', ch=0.006)
        Q.lantern(k, s * 1.45, CG[2] - 0.2, 1.85, 'steelD', 'glassW', s=1.6)
    # the east end (it faces the run): rubble below with a deep window, larch boards above with a shuttered window
    ym = (BY0 + BY1) / 2
    k.push(BX1, ym, 90)
    hw = (BY1 - BY0) / 2
    Q.rubble(k, rnd, -hw + 0.45, hw - 0.1, 0.05, GTOP - 0.12, 0.0, ('stone', 'stoneD', 'rockL'), size=(0.8, 0.46), skip=[(-0.9, 0.9, 0.9, 2.5)])
    Q.bar(k, -1.0, 1.0, -0.2, EMB, 0.78, 2.62, 'stoneD', ch=0.02)
    k.rb(-0.85, 0.85, -0.205, -0.19, 0.95, 2.45, 'glassD', ch=0.0, ink=False)
    for x in (-0.86, 0.86):
        Q.bar(k, x - 0.05, x + 0.05, -0.24, -0.2, 0.9, 2.5, 'woodD', ch=0.01)
    for z in (0.9, 2.5, 1.7):
        Q.bar(k, -0.81, 0.81, -0.23, -0.2, z - 0.05, z + 0.05, 'woodD', ch=0.01)
    Q.bar(k, -1.05, 1.05, -0.32, EMB, 0.7, 0.8, 'rockL', ch=0.015)
    for i in range(10):
        z = GTOP + 0.02 + i * 0.29
        Q.bar(k, -hw + 0.02, hw - 0.02, -0.035 - 0.006 * (i % 2), EMB, z, z + 0.28, 'wood' if i % 3 else 'woodL', ch=0.01)
    k.rb(-0.7, 0.7, -0.05, -0.035, 3.9, 5.3, 'glassD', ch=0.0, ink=False)
    N.frame_bars(k, -0.7, 0.7, 3.9, 5.3, -0.04, 0.06, 0.04, 'paper')
    shutter_pair(k, -0.76, 0.76, 3.9, 5.3, -0.04, 'cabG', 'pineD')
    flower_box(k, rnd, -0.75, 0.75, -0.04, 3.82)
    k.pop()
    k.col(BX0, BX1, BY0, BY1, 0.0, 8.0)
    k.col(CG[0], CG[1], CG[2], BY0, 0.0, 8.0)
    k.finish('Landmark_Lodge', ao=ao)

    # ---- the boarded upper floor: horizontal larch boards, shuttered windows, balconies
    k.begin()
    rnd = random.Random(2004)
    up_w = [(-8.0, -6.6, 3.9, 5.4), (-5.2, -3.8, 3.9, 5.4), (3.8, 5.2, 3.9, 5.4), (6.6, 8.0, 3.9, 5.4)]
    for (a, b) in ((BX0, CG[0]), (CG[1], BX1)):
        Q.holed_wall(k, a, b, GTOP, ETOP, BY0 + 0.1, BY0 + 0.45, [w for w in up_w if a <= w[0] and w[1] <= b], 'woodD', ch=0.01)
        i = 0
        z = GTOP + 0.02
        while z < ETOP - 0.1:
            segs = [(a + 0.01, b - 0.01)]
            for (wx0, wx1, wz0, wz1) in up_w:
                if wz0 - 0.02 < z + 0.28 and z < wz1 + 0.02:
                    sw = (wx1 - wx0) * 0.5 + 0.1
                    segs = [s2 for (sa, sb) in segs for s2 in ((sa, min(sb, wx0 - sw)), (max(sa, wx1 + sw), sb)) if s2[1] - s2[0] > 0.05]
            for (sa, sb) in segs:
                Q.bar(k, sa, sb, BY0 + 0.1 - 0.035 - 0.006 * (i % 2), BY0 + 0.1 + EMB, z, z + 0.28, 'wood' if i % 3 else 'woodL', ch=0.01)
            z += 0.29
            i += 1
    for (x0, x1, z0, z1) in up_w:
        Q.win(k, x0, x1, z0, z1, BY0 + 0.1, 0.22, 'paper', 'glassD', sill='woodD', reveal='woodD', mull=1, tran=1)
        shutter_pair(k, x0, x1, z0, z1, BY0 + 0.1 - 0.035, 'cabG', 'pineD')
        flower_box(k, rnd, x0 - 0.05, x1 + 0.05, BY0 + 0.1 - 0.04, z0 - 0.08)
    # the cross gable's upper floor: the glazed front from the floor to the apex (a mullion grid)
    gy = CG[2] + 0.1
    Q.bar(k, CG[0], CG[1], gy, gy + 0.35, GTOP, GTOP + 0.3, 'woodD', ch=0.02, ink=True)
    apex = 8.7
    for s in (-1, 1):
        k.prism([(gy, GTOP + 0.3), (gy, ETOP + 0.1), (BY0 + 0.45, ETOP + 0.1), (BY0 + 0.45, GTOP + 0.3)], *sorted((s * CG[0], s * (CG[0] + 0.3))), 'woodD')
    pts = [(CG[0] + 0.305, GTOP + 0.3), (CG[1] - 0.305, GTOP + 0.3), (CG[1] - 0.305, ETOP + 0.1), (0.0, apex - 0.25), (CG[0] + 0.305, ETOP + 0.1)]
    N.slab_poly(k, pts, gy + 0.3, 'glass', t=0.02, face=-1)
    for x in (-1.6, -0.55, 0.55, 1.6):
        top = ETOP + 0.1 + (apex - 0.25 - ETOP - 0.1) * (1 - abs(x) / 2.7)
        Q.bar(k, x - 0.05, x + 0.05, gy + 0.17, gy + 0.29, GTOP + 0.306, top, 'woodD', ch=0.008)
    for z in (4.9, ETOP + 0.1):
        Q.bar(k, CG[0] + 0.31, CG[1] - 0.31, gy + 0.16, gy + 0.285, z - 0.05, z + 0.05, 'woodD', ch=0.008)
    Q.bar(k, CG[0] + 0.3, CG[1] - 0.3, gy + 0.3, BY0 + 0.46, GTOP + 0.3, ETOP, 'woodD', ch=0.02, ink=True)
    # the sign board and the emblem on the gable front over the entrance
    Q.bar(k, -2.3, 2.3, CG[2] - 0.08, CG[2] + 0.006, 2.87, 3.27, 'woodD', ch=0.015, ink=True)
    k.text('HOCHFIRN LODGE', 0.28, 0.0, CG[2] - 0.083, 2.94, 'logE', face='y-', font='display', maxw=4.2, shadow='signK')
    for s in (-1, 1):
        k.tube([(s * 2.0, CG[2] - 0.05, 3.25), (s * 2.0, CG[2] - 0.05, 3.32)], 0.015, 'steelD', seg=5, ink=False)
    # balconies on the upper floor either side of the gable: brackets, deck, cut-out balusters, a capped rail
    for (a, b) in ((BX0 + 0.3, CG[0] - 0.2), (CG[1] + 0.2, BX1 - 0.3)):
        yb = BY0 + 0.1 - 0.95
        Q.bar(k, a, b, yb, BY0 + 0.1, GTOP - 0.14, GTOP + 0.02, 'woodD', ch=0.015, ink=True)
        for x in [a + 0.15 + i * (b - a - 0.3) / 4 for i in range(5)]:
            k.prism([(yb + 0.05, GTOP - 0.14), (BY0 + 0.1 + EMB, GTOP - 0.14), (BY0 + 0.1 + EMB, GTOP - 0.75)], x - 0.06, x + 0.06, 'woodD', ink=False)
        n = int((b - a) / 0.26)
        for i in range(n):
            x = a + 0.05 + (b - a - 0.1) * (i + 0.5) / n
            prof = [(-0.065, 0.0), (0.065, 0.0), (0.065, 0.86), (0.0, 0.92), (-0.065, 0.86)]
            N.slab_poly(k, [(x + px, GTOP + 0.026 + pz) for px, pz in prof], yb + 0.05, 'wood' if i % 2 else 'woodL', t=0.025, face=-1, embed=0.0)
        Q.bar(k, a, b, yb, yb + 0.12, GTOP + 0.88, GTOP + 0.98, 'woodD', ch=0.015, ink=True)
        Q.bar(k, a, b, yb + 0.02, yb + 0.1, GTOP + 0.02, GTOP + 0.1, 'woodD', ch=0.01)
        Q.snow_box(k, rnd, a, b, yb, yb + 0.12, GTOP + 0.98, 0.07, SNOW, over=0.02, droop=0.0, n=4)
    k.finish('Landmark_LodgeUp', ao=ao)

    # ---- the roof: two long planes under a snow load, the cross gable's roof, chimney, snow guards, icicles
    k.begin()
    rnd = random.Random(2002)
    ey0, ey1 = BY0 - 1.15, BY1 + 0.35
    ym = (BY0 + BY1) / 2
    for (ya, za, yb_, zb) in ((ey0, ETOP, ym, RIDGE), (ey1, ETOP, ym, RIDGE)):
        Q.seam_roof(k, BX0 - 0.9, BX1 + 0.9, ya, ym, za, zb, 'cladK', 'steel', every=0.55, eave='woodD')
    # the snow load: a thick pillowed blanket on each plane, broken where it slid off over the gable valley
    for side in (-1, 1):
        ya = ey0 if side < 0 else ey1
        for (xa, xb) in ((BX0 - 0.85, CG[0] - 0.4), (CG[1] + 0.4, BX1 + 0.85)) if side < 0 else ((BX0 - 0.85, BX1 + 0.85),):
            n = 6
            pts = []
            for i in range(n + 1):
                t = i / n
                pts.append((xa + (xb - xa) * t, ya + side * 0.02))
            L = math.hypot(ym - ya, RIDGE - ETOP)
            dy, dz = (ym - ya) / L, (RIDGE - ETOP) / L
            nrm = (-dz * (1 if side < 0 else -1), dy * (1 if side < 0 else -1))
            P = []
            for i, (px, py) in enumerate(pts):
                for (t, th) in ((0.0, 0.05), (0.08, 0.32), (0.5, 0.36 + 0.06 * math.sin(i * 1.7)), (0.97, 0.22)):
                    yy = ya + (ym - ya) * t
                    zz = ETOP + (RIDGE - ETOP) * t
                    P.append((px, yy + nrm[0] * 0.0, zz + 0.02))
                    P.append((px, yy + abs(nrm[0]) * th * (-side) * 0.4, zz + th))
            k.hullp(P, lambda f: 'snow' if f.normal.z > 0.5 else 'snowB', ink=False)
            icicles(k, rnd, xa + 0.2, xb - 0.2, ya - side * 0.03, ETOP - 0.2, L=0.5)
    # snow guards (a pair of round bars on brackets) above the eaves
    for side in (-1, 1):
        ya = (ey0 + (ym - ey0) * 0.18) if side < 0 else (ey1 + (ym - ey1) * 0.18)
        zg = ETOP + (RIDGE - ETOP) * 0.18 + 0.42
        for dz in (0.0, 0.14):
            k.tube([(BX0 - 0.7, ya, zg + dz), (BX1 + 0.7, ya, zg + dz)], 0.022, 'steelD', seg=6, ink=False)
    # the cross gable's roof (ridge along Y running back into the main roof), its barge boards, snow, the finial
    xe, yf_, yk = CG[1] + 0.75, CG[2] - 1.1, 1.0
    dh = apex - (ETOP - 0.05)
    for s in (-1, 1):
        P = []
        for y in (yf_, yk):
            P += [(0.0, y, apex), (0.0, y, apex + 0.14), (s * xe, y, ETOP - 0.05), (s * xe, y, ETOP + 0.09)]
        k.hullp(P, 'cladK')
        L = math.hypot(xe, dh)
        th = math.degrees(math.atan2(dh, s * xe))
        k.rbr(s * xe / 2, yf_ - 0.05 - (0.008 if s < 0 else 0.0), (ETOP - 0.05 + apex) / 2 - 0.1, L + 0.1, 0.07, 0.32, 'woodD', rot=(0, th, 0), ch=0.015)
        S = []
        for t in (0.04, 0.5, 0.96):
            xx = s * xe * (1 - t)
            zz = ETOP - 0.05 + dh * t + 0.13
            for y in (yf_ + 0.05, yk - 0.6):
                S += [(xx, y, zz + 0.01), (xx * 0.98, y, zz + 0.3 - 0.12 * t)]
        k.hullp(S, lambda f: 'snow' if f.normal.z > 0.5 else 'snowB', ink=False)
        icicles(k, rnd, min(s * 0.5, s * (xe - 0.3)), max(s * 0.5, s * (xe - 0.3)), yf_ + 0.3, ETOP + 0.2, n=3, L=0.25)
    k.lathe([(0.0, 0.0), (0.08, 0.0), (0.06, 0.25), (0.1, 0.35), (0.0, 0.6)], 'woodD', seg=8, x=0.0, y=yf_ + 0.02, z=apex + 0.1)
    # the chimney: a stone stack through the back plane, a slab cap on corbels, snow on the cap
    cx, cy = 5.4, 2.6
    Q.bar(k, cx - 0.55, cx + 0.55, cy - 0.45, cy + 0.45, 7.0, 10.6, 'stone', ch=0.03, ink=True)
    Q.rubble(k, rnd, cx - 0.53, cx + 0.53, 8.6, 10.45, cy - 0.45, ('stone', 'stoneD', 'rockL'), size=(0.34, 0.24))
    Q.bar(k, cx - 0.7, cx + 0.7, cy - 0.6, cy + 0.6, 10.6, 10.75, 'rockL', ch=0.02, ink=True)
    for s in (-1, 1):
        Q.bar(k, cx + s * 0.3 - 0.12, cx + s * 0.3 + 0.12, cy - 0.3, cy + 0.3, 10.75, 11.05, 'stoneD', ch=0.02, ink=True)
    Q.bar(k, cx - 0.65, cx + 0.65, cy - 0.5, cy + 0.5, 11.05, 11.15, 'rockL', ch=0.02, ink=True)
    Q.snow_box(k, rnd, cx - 0.65, cx + 0.65, cy - 0.5, cy + 0.5, 11.15, 0.12, SNOW, over=0.03)
    k.finish('Landmark_LodgeRoof', ao=ao)

    # ---- the sun deck: planks, skirt, two flights of steps, the railing with snow on its cap, loungers, menu board
    k.begin()
    rnd = random.Random(2003)
    DZ, DY0, DY1 = 0.6, -4.5, CG[2]
    Q.bar(k, BX0, BX1, DY0, DY1 + 0.01, 0.0, DZ - 0.06, 'woodD', ch=0.02, ink=True)
    n = int((DY1 - DY0 - 0.02) / 0.2)
    for i in range(n):
        y0 = DY0 + 0.02 + i * (DY1 - DY0 - 0.02) / n
        Q.bar(k, BX0 + 0.02, BX1 - 0.02, y0 + 0.006, y0 + (DY1 - DY0 - 0.02) / n - 0.006, DZ - 0.06, DZ + 0.0035 * (i % 3), ('wood', 'woodL', 'wood')[i % 3], ch=0.008)
    for x in [BX0 + 0.1 + i * 1.5 for i in range(13)]:
        Q.bar(k, x - 0.07, x + 0.07, DY0 - 0.06, DY0 + EMB, 0.04, DZ - 0.08, 'woodD', ch=0.008)
    steps = ((-6.6, -4.6), (4.6, 6.6))
    for (a, b) in steps:
        X.stairs(k, a, b, DY0 - 0.5 * 2, DY0, DZ, 2, 'wood', 'woodD', wcol=True)
    k.wcol(BX0, BX1, DY0, DY1, 0.0, DZ)
    # the railing: posts, a capped top rail, a lower rail, cut-out boards between
    rail_runs = [(BX0 + 0.1, steps[0][0] - 0.05), (steps[0][1] + 0.05, steps[1][0] - 0.05), (steps[1][1] + 0.05, BX1 - 0.1)]
    for (a, b) in rail_runs:
        n = max(1, int((b - a) / 1.5))
        for i in range(n + 1):
            x = a + (b - a) * i / n
            Q.bar(k, x - 0.06, x + 0.06, DY0 + 0.02, DY0 + 0.14, DZ - 0.02, DZ + 1.0, 'woodD', ch=0.015, ink=True)
        Q.bar(k, a, b, DY0 + 0.01, DY0 + 0.15, DZ + 0.95, DZ + 1.05, 'woodD', ch=0.015, ink=True)
        Q.bar(k, a, b, DY0 + 0.04, DY0 + 0.12, DZ + 0.2, DZ + 0.28, 'wood', ch=0.01)
        m = int((b - a) / 0.22)
        for i in range(m):
            x = a + 0.06 + (b - a - 0.12) * (i + 0.5) / m
            k.rb(x - 0.035, x + 0.035, DY0 + 0.06, DY0 + 0.1, DZ + 0.28, DZ + 0.95, 'woodL' if i % 2 else 'wood', ch=0.0, ink=False)
        Q.snow_box(k, rnd, a, b, DY0 + 0.01, DY0 + 0.15, DZ + 1.05, 0.08, SNOW, over=0.02, droop=0.0, n=4)
        k.col(a, b, DY0, DY0 + 0.16, DZ, DZ + 1.05)
    for s in (-1, 1):
        x = s * (BX1 - 0.07)
        Q.bar(k, x - 0.06, x + 0.06, DY0, DY1, DZ + 0.94, DZ + 1.04, 'woodD', ch=0.015, ink=True)
        k.col(x - 0.07, x + 0.07, DY0, DY1, DZ, DZ + 1.05)
    # loungers and a folded parasol on the deck, the menu board by the door
    for x in (-7.2, 6.8):
        k.push(x, -2.6, 0, z=DZ)
        Q.bar(k, -0.32, 0.32, -0.9, 0.9, 0.25, 0.32, 'woodL', ch=0.02, ink=True)
        k.rbr(0.0, 0.9, 0.55, 0.64, 0.07, 0.65, 'woodL', rot=(-40, 0, 0), ch=0.02)
        for i in range(6):
            Q.bar(k, -0.3, 0.3, -0.85 + i * 0.27, -0.85 + i * 0.27 + 0.2, 0.32, 0.335, 'wood', ch=0.004)
        for (lx, ly) in ((-0.28, -0.8), (0.28, -0.8), (-0.28, 0.6), (0.28, 0.6)):
            Q.bar(k, lx - 0.03, lx + 0.03, ly - 0.03, ly + 0.03, 0.0, 0.25, 'woodD', ch=0.006)
        Q.bar(k, -0.3, 0.3, -0.5, 0.4, 0.335, 0.4, 'fabB', ch=0.02)
        k.pop()
    k.push(-3.9, -3.0, 0, z=DZ)
    k.cylr(0.0, 0.0, 0.0, 0.3, 0.12, 'stoneD', seg=12, ch=0.02)
    k.cylr(0.0, 0.0, 0.1, 0.03, 2.4, 'woodD', seg=8)
    k.lathe([(0.03, 1.15), (0.09, 1.45), (0.11, 2.05), (0.04, 2.3), (0.0, 2.33)], 'cladR', seg=8, rib=(8, 0.3))
    k.lathe([(0.0, 2.38), (0.03, 2.38), (0.02, 2.46), (0.0, 2.5)], 'woodD', seg=6, ink=False)
    k.lathe([(0.12, 1.62), (0.125, 1.65), (0.12, 1.68)], 'woodD', seg=8, ink=False, caps=False)
    k.pop()
    k.push(2.2, CG[2] - 0.5, 0, z=DZ)
    for s in (-1, 1):
        k.tube([(-0.28, s * 0.25, 0.0), (-0.24, 0.0, 1.2)], 0.025, 'woodD', seg=6)
        k.tube([(0.28, s * 0.25, 0.0), (0.24, 0.0, 1.2)], 0.025, 'woodD', seg=6)
    k.rbr(0.0, -0.1, 0.75, 0.62, 0.03, 0.8, 'signK', rot=(-12, 0, 0), ch=0.01)
    k.text('TAGESMENU', 0.08, 0.0, -0.15, 1.02, 'paper', face='y-', font='display', maxw=0.5)
    for i, w in enumerate(('GULASCH  14', 'STRUDEL  8')):
        k.text(w, 0.045, 0.0, -0.13 - 0.02 * (2 - i) * 0.1, 0.85 - i * 0.1, 'snowB', face='y-', font='cond', maxw=0.48)
    k.pop()
    k.finish('Landmark_LodgeDeck', ao=ao)


# ================================================================ the chairlift's drive terminal
WZ = 3.3     # the bullwheel's height (the rope leaves it level, toward +Y)


def lift_base(k, ao):
    k.begin()
    rnd = random.Random(2101)
    import ski_world as W
    R = W.ROPE_X
    Q.bar(k, -5.0, 5.0, -4.0, 4.0, -0.1, 0.12, 'stoneD', ch=0.03, ink=True)
    k.wcol(-5.0, 5.0, -4.0, 4.0, 0.0, 0.12)
    # the loading mat under the up line (+X) and the unloading ramp of the down line, a maze of rope lines
    Q.bar(k, 0.9, 3.5, -2.6, 0.8, 0.12, 0.16, 'rubber', ch=0.01)
    for i in range(5):
        Q.bar(k, 0.95, 3.45, -2.4 + i * 0.6, -2.4 + i * 0.6 + 0.05, 0.16, 0.168, 'hazY', ch=0.002)
    Q.bar(k, 1.0, 3.4, 0.82, 0.92, 0.12, 0.165, 'hazY', ch=0.004)
    for (x, y) in ((1.0, -3.8), (3.4, -3.8), (1.0, -2.8), (3.4, -2.8), (4.6, -1.0)):
        k.cylr(x, y, 0.125, 0.035, 1.05, 'hazK', seg=8)
        k.cylr(x, y, 1.12, 0.045, 0.06, 'netO', seg=8, ink=False)
        k.cylr(x, y, 0.12, 0.12, 0.04, 'steelD', seg=8, ink=False)
    for (a, b) in (((1.0, -3.8), (3.4, -3.8)), ((1.0, -2.8), (3.4, -2.8)), ((3.4, -2.8), (4.6, -1.0))):
        k.rope((a[0], a[1], 1.05), (b[0], b[1], 1.05), 0.12, 0.012, 'netO', n=6, seg=4)
    # the steel: two portal legs and the box girder along the line, the bullwheel under the hood at its -Y end
    for y in (0.8, 3.0):
        for s in (-1, 1):
            Q.bar(k, s * 0.75 - 0.45, s * 0.75 + 0.45, y - 0.45, y + 0.45, 0.1, 0.45, 'stoneD', ch=0.03, ink=True)
            k.tube([(s * 0.75, y, 0.4), (s * 0.45, y, WZ + 0.55)], 0.17, 'galv', seg=8)
        Q.bar(k, -0.75, 0.75, y - 0.12, y + 0.12, 2.0, 2.2, 'galv', ch=0.01, ink=True)
    Q.bar(k, -0.55, 0.55, -0.4, 3.8, WZ + 0.55, WZ + 1.15, 'galv', ch=0.03, ink=True)
    for i in range(6):
        y = -0.2 + i * 0.75
        for s in (-1, 1):
            Q.bar(k, s * 0.555 - 0.01, s * 0.555 + 0.01, y - 0.04, y + 0.04, WZ + 0.6, WZ + 1.1, 'steel', ch=0.002)
    # the bullwheel: rim with the rope seated in it, spokes, hub, then the red hood over it
    X.ring(k, 0.0, 0.0, WZ, R, 0.07, 'steelD', seg=28, tseg=6)
    X.ring(k, 0.0, 0.0, WZ, R + 0.03, 0.03, 'hazK', seg=28, tseg=4)
    for i in range(8):
        a = i / 8 * 2 * math.pi
        k.tube([(math.cos(a) * 0.3, math.sin(a) * 0.3, WZ + 0.05), (math.cos(a) * (R - 0.05), math.sin(a) * (R - 0.05), WZ)], 0.05, 'steelD', seg=6, ink=False)
    k.cylr(0.0, 0.0, WZ - 0.15, 0.35, 0.7, 'steel', seg=12, ch=0.03)
    k.lathe([(0.0, WZ + 0.4), (R + 0.45, WZ + 0.42), (R + 0.55, WZ + 0.55), (R + 0.45, WZ + 0.9), (R * 0.75, WZ + 1.3), (0.0, WZ + 1.42)],
            lambda i: 'cladRD' if i in (1, 2) else 'cladR', seg=24)
    k.lathe([(R + 0.552, WZ + 0.6), (R + 0.552, WZ + 0.82)], 'paper', seg=24, ink=False, caps=False)
    k.text('HOCHFIRN EXPRESS', 0.17, 0.0, -(R + 0.56), WZ + 0.63, 'signK', face='y-', font='display', maxw=2.6)
    # the drive house on the girder
    Q.bar(k, -0.9, 0.9, 1.6, 3.7, WZ + 1.15, WZ + 2.4, 'cladR', ch=0.04, ink=True)
    k.prism([(1.5, WZ + 2.4), (3.8, WZ + 2.4), (2.65, WZ + 2.9)], -1.0, 1.0, 'cladK')
    for x in (-0.6, 0.0, 0.6):
        Q.bar(k, x - 0.12, x + 0.12, 1.58, 1.6 + EMB, WZ + 1.5, WZ + 2.0, 'steelD', ch=0.004)
    Q.snow_pillow(k, rnd, [(-1.0, 1.55), (1.0, 1.55), (1.0, 3.75), (-1.0, 3.75)], WZ + 2.42, 0.14, SNOW, over=0.04)
    # the ropes leaving the wheel along +Y, three chairs parked round the wheel
    for s in (-1, 1):
        k.tube([(s * (R + 0.03), 0.0, WZ), (s * (R + 0.03), 4.0, WZ)], 0.028, 'steelD', seg=5, ink=False)
    for (a, seat) in ((215, 'cladR'), (325, 'cabB')):
        rad = math.radians(a)
        cx, cy = math.cos(rad) * (R + 0.03), math.sin(rad) * (R + 0.03)
        k.push(cx, cy, a + 90 if a < 300 else a + 90, z=0.0)
        W.chair(k, 0.0, 0.0, WZ, seat, ink=True)
        k.pop()
    # the operator's cabin on the down line side: timber walls, a band of windows, a roof under snow, the sign
    k.push(-3.8, -2.4, 0)
    Q.bar(k, -1.1, 1.1, -1.4, 1.4, 0.12, 2.7, 'wood', ch=0.04, ink=True)
    for (x0, x1) in ((-0.95, 0.95),):
        Q.win_proud(k, x0, x1, 1.2, 2.2, -1.4, 'paper', 'glassD', sill='woodD', mull=2)
    Q.bar(k, 1.1 - EMB, 1.13, -1.2, 0.2, 1.2, 2.2, 'glassD', ch=0.004)
    for z in [0.35 + i * 0.3 for i in range(3)]:
        Q.bar(k, -1.09, 1.09, -1.43, -1.4 + EMB, z, z + 0.04, 'woodD', ch=0.004)
    k.prism([(-1.7, 2.7), (1.7, 2.7), (0.0, 3.4)], -1.4, 1.4, 'cladK')
    Q.snow_pillow(k, rnd, [(-1.45, -1.72), (1.45, -1.72), (1.45, 1.72), (-1.45, 1.72)], 3.05, 0.22, SNOW, over=0.04, droop=0.25)
    Q.bar(k, -0.8, 0.8, -1.48, -1.4 + EMB, 2.36, 2.62, 'paper', ch=0.008)
    k.text('LIFT 3', 0.18, 0.0, -1.485, 2.41, 'cladR', face='y-', font='display', maxw=1.4)
    k.col(-1.2, 1.2, -1.5, 1.5, 0.0, 2.8)
    k.pop()
    # the load board on its post: LOAD HERE with a chair pictogram
    k.push(4.3, 0.2, 0)
    k.cylr(0.0, 0.0, 0.12, 0.05, 2.2, 'hazK', seg=8)
    Q.bar(k, -0.6, 0.6, -0.08, -0.04, 1.7, 2.3, 'hazY', ch=0.01, ink=True)
    k.text('LOAD HERE', 0.16, 0.0, -0.083, 2.06, 'signK', face='y-', font='display', maxw=1.0)
    N.drawing(k, [{'pts': [(-0.4, 1.78), (-0.1, 1.78), (-0.1, 1.82), (-0.36, 1.82), (-0.36, 1.98), (-0.4, 1.98)], 'c': 'signK', 'ink': False},
                  {'pts': [(0.1, 1.78), (0.4, 1.78), (0.4, 1.82), (0.14, 1.82), (0.14, 1.98), (0.1, 1.98)], 'c': 'signK', 'ink': False}], -0.083)
    k.col(-0.1, 0.1, -0.1, 0.1, 0.0, 2.0)
    k.pop()
    for y in (0.8, 3.0):
        for s in (-1, 1):
            k.col(s * 0.75 - 0.45, s * 0.75 + 0.45, y - 0.45, y + 0.45, 0.0, 2.0)
    k.finish('Landmark_LiftBase', ao=ao)


# ================================================================ the snow-cat garage
GX0, GX1, GY0, GY1 = -7.8, 7.8, -4.0, 4.6
GEAVE, GRIDGE = 6.0, 7.3
BAY = (-7.0, -0.7)        # the open bay (walk in)
BAY2 = (0.7, 7.0)         # the shut bay
DOOR_H = 4.6


def garage(k, ao):
    k.begin()
    rnd = random.Random(2201)
    T = 0.25
    # concrete upstand and slab, the inside floor
    Q.bar(k, GX0, GX1, GY0, GY1, -0.1, 0.02, 'stoneD', ch=0.02, ink=True)
    Q.bar(k, GX0 + T + 0.006, -0.63, GY0 + 0.01, GY1 - T - 0.006, 0.02, 0.035, 'steel', ch=0.004)
    for i in range(6):
        k.rb(BAY[0] + 0.3 + i * 1.05, BAY[0] + 0.32 + i * 1.05, GY0 + 0.05, GY1 - T - 0.05, 0.038, 0.043, 'steelD', ch=0.0, ink=False)
    # walls: back, the two ends, the pier between the bays, the partition; corrugated red cladding outside
    Q.bar(k, GX0 + T, GX1 - T, GY1 - T, GY1, 0.0, GEAVE - 0.004, 'cladRD', ch=0.02, ink=True)
    for x in (GX0 + 0.004, GX1 - T):
        k.prism([(GY0 + 0.006, 0.0), (GY1 - 0.006, 0.0), (GY1 - 0.006, GEAVE - 0.006), (GY0 + 0.006, GEAVE - 0.006)], x, x + T - 0.004, 'cladRD')
    Q.bar(k, -0.7, 0.7, GY0, GY0 + T, 0.0, GEAVE, 'cladRD', ch=0.02, ink=True)
    Q.bar(k, -0.62, -0.4, GY0 + T, GY1 - T, 0.0, GEAVE, 'steel', ch=0.01, ink=True)
    Q.bar(k, GX0 + T, BAY[0], GY0, GY0 + T, 0.0, GEAVE - 0.004, 'cladRD', ch=0.02, ink=True)
    Q.bar(k, BAY2[1], GX1 - T, GY0, GY0 + T, 0.0, GEAVE - 0.004, 'cladRD', ch=0.02, ink=True)
    for (a, b) in ((BAY[0], BAY[1]), (BAY2[0], BAY2[1])):
        Q.bar(k, a, b, GY0, GY0 + T, DOOR_H, GEAVE, 'cladRD', ch=0.02, ink=True)
    # outside faces: corrugated sheet over a 0.9 m concrete upstand, corner flashings
    for (a, b) in ((GX0, BAY[0]), (-0.7, 0.7), (BAY2[1], GX1)):
        Q.bar(k, a - EMB, b + EMB, GY0 - 0.03, GY0 + EMB, 0.0, 0.9, 'stone', ch=0.01)
        Q.corrugated(k, a + 0.02, b - 0.02, GY0 - 0.008, 0.92, GEAVE - 0.05, 'cladR', pitch=0.24, depth=0.04, face=-1, c2='cladRD')
    for (a, b) in ((BAY[0], BAY[1]), (BAY2[0], BAY2[1])):
        Q.corrugated(k, a - 0.1, b + 0.1, GY0 - 0.008, DOOR_H + 0.35, GEAVE - 0.05, 'cladR', pitch=0.24, depth=0.04, face=-1, c2='cladRD')
        Q.bar(k, a - 0.12, b + 0.12, GY0 - 0.06, GY0 + EMB, DOOR_H, DOOR_H + 0.3, 'steelD', ch=0.01)
    for (x, s) in ((GX0, -1), (GX1, 1)):
        k.prism([(GY0 + 0.02, 0.0), (GY1 - 0.02, 0.0), (GY1 - 0.02, 0.9), (GY0 + 0.02, 0.9)], *sorted((x, x + s * 0.03)), 'stone', ink=False)
        k.push(x + s * 0.004, 0, 90 * s)
        Q.corrugated(k, -GY1 + 0.04 if s > 0 else GY0 + 0.04, -GY0 - 0.04 if s > 0 else GY1 - 0.04, 0.0, 0.92, GEAVE - 0.05, 'cladR', pitch=0.24, depth=0.04, face=-1, c2='cladRD')
        k.pop()
    for x in (GX0 - 0.02, GX1 - 0.12):
        Q.bar(k, x, x + 0.14, GY0 - 0.14, GY0 + 0.0, 0.0, GEAVE, 'steelD', ch=0.01)
    # the west side door and a window beside it
    k.push(GX0, 0, -90)
    Q.bar(k, -1.6, -0.6, -0.05, EMB + 0.0, 0.02, 2.2, 'steelD', ch=0.01)
    Q.handle(k, -0.75, 1.1, -0.05, 0.22, 'steel', vertical=True)
    N.frame_bars(k, -1.6, -0.6, 0.02, 2.2, -0.03, 0.06, 0.03, 'galv')
    Q.win_proud(k, 0.6, 2.0, 1.4, 2.4, -0.06, 'galv', 'glassD', sill='galv', mull=1)
    k.pop()
    # the shut bay: a sectional door of insulated panels with a row of windows
    a, b = BAY2
    for i in range(6):
        z0 = 0.03 + i * (DOOR_H - 0.03) / 6
        Q.bar(k, a, b, GY0 + 0.05, GY0 + 0.12, z0 + 0.008, z0 + (DOOR_H - 0.03) / 6 - 0.008, 'paper' if i != 3 else 'galv', ch=0.01, ink=True)
        if i == 3:
            for j in range(5):
                x = a + 0.4 + j * (b - a - 0.8) / 4.6
                Q.bar(k, x, x + 0.75, GY0 + 0.045, GY0 + 0.05 + EMB, z0 + 0.15, z0 + 0.6, 'glassD', ch=0.01)
        for j in range(2 if i != 3 else 0):
            x = a + (b - a) * (j + 0.5) / 2
            Q.bar(k, x - 0.015, x + 0.015, GY0 + 0.04, GY0 + 0.05 + EMB, z0 + 0.1, z0 + (DOOR_H - 0.03) / 6 - 0.1, 'galv', ch=0.0)
    for x in (a + 0.04, b - 0.04):
        Q.bar(k, x - 0.06, x + 0.06, GY0 + 0.02, GY0 + 0.14, 0.0, DOOR_H, 'galv', ch=0.006)
    # the open bay: the door rolled up in its box under the lintel, guide rails, a hazard-striped threshold
    a, b = BAY
    k.cylr(a - 0.05, GY0 + 0.25, DOOR_H - 0.3, 0.3, b - a + 0.1, 'galv', seg=12, rot=(0, 90, 0))
    for x in (a + 0.05, b - 0.05):
        Q.bar(k, x - 0.05, x + 0.05, GY0 + T - 0.02, GY0 + T + 0.08, 0.0, DOOR_H - 0.3, 'galv', ch=0.006)
    for i in range(int((b - a) / 0.5)):
        x = a + 0.1 + i * 0.5
        k.rbr(x + 0.17, GY0 + 0.12, 0.041, 0.25, 0.2, 0.012, 'hazY' if i % 2 else 'hazK', rot=(0, 0, 0), ch=0.0, ink=False)
    # inside the open bay: the tool board on the back wall, the bench, the spare tiller on stands, drums, the hoist
    yb = GY1 - T
    Q.bar(k, -5.6, -2.0, yb - 0.04, yb + EMB, 1.1, 2.4, 'woodL', ch=0.008)
    for i in range(6):
        x = -5.25 + i * 0.6
        tools = rnd.choice(('w', 'h', 's'))
        if tools == 'w':
            Q.bar(k, x - 0.03, x + 0.03, yb - 0.07, yb - 0.04 + EMB, 1.4, 1.95, 'steel', ch=0.004)
            k.cylr(x, yb - 0.06, 1.95, 0.06, 0.03, 'steel', seg=8, rot=(90, 0, 0), ink=False)
        elif tools == 'h':
            Q.bar(k, x - 0.02, x + 0.02, yb - 0.07, yb - 0.04 + EMB, 1.4, 1.85, 'woodD', ch=0.004)
            Q.bar(k, x - 0.08, x + 0.08, yb - 0.08, yb - 0.04 + EMB, 1.85, 1.95, 'steelD', ch=0.006)
        else:
            Q.bar(k, x - 0.06, x + 0.06, yb - 0.07, yb - 0.04 + EMB, 1.5, 2.15, 'cladR', ch=0.01)
    Q.bar(k, -5.8, -1.8, yb - 0.75, yb - 0.02, 0.85, 0.95, 'woodD', ch=0.015, ink=True)
    for x in (-5.65, -1.95):
        Q.bar(k, x - 0.05, x + 0.05, yb - 0.7, yb - 0.08, 0.0, 0.85, 'steelD', ch=0.006)
    Q.bar(k, -5.69, -1.91, yb - 0.69, yb - 0.09, 0.2, 0.24, 'steelD', ch=0.004)
    Q.bar(k, -2.4, -2.0, yb - 0.5, yb - 0.3, 0.95, 1.1, 'cabB', ch=0.01)
    Q.bar(k, -4.2, -3.6, yb - 0.6, yb - 0.25, 0.95, 1.2, 'cladR', ch=0.012)
    # the spare tiller (the groomer's rear unit) on two trestles in the bay
    k.push(-3.8, 0.4, 0)
    for x in (-1.3, 1.3):
        Q.bar(k, x - 0.08, x + 0.08, -0.4, 0.4, 0.0, 0.7, 'hazY', ch=0.01, ink=True)
    k.cylr(-1.4, 0.0, 0.95, 0.32, 2.8, 'steelD', seg=12, rot=(0, 90, 0))
    for i in range(6):
        x = -1.2 + i * 0.48
        X.ring(k, x, 0.0, 0.95, 0.34, 0.025, 'steel', seg=10, tseg=3, rot=(0, 90, 0))
    k.prism([(-0.55, 0.6), (0.5, 0.6), (0.5, 1.45), (0.1, 1.55), (-0.55, 1.35)], -1.45, 1.45, 'cladR')
    Q.bar(k, -1.45, 1.45, -0.75, -0.55, 0.45, 0.65, 'rubber', ch=0.02, ink=True)
    k.pop()
    k.col(-5.4, -2.2, -0.0, 0.8, 0.0, 1.5)
    for (x, y) in ((-6.4, 3.1), (-5.75, 3.65)):
        Q.drum(k, x, y, 0.3, 0.88, 'cabB' if x > -6.0 else 'cladR', 'steelD', label='paper')
    k.col(-6.72, -5.43, 2.78, 3.97, 0.0, 0.9)
    # the chain hoist on a beam across the bay
    Q.bar(k, BAY[0], -0.62, 0.0, 0.25, 5.1, 5.4, 'hazY', ch=0.01, ink=True)
    Q.bar(k, -4.1, -3.5, -0.08, 0.33, 4.75, 5.1, 'hazY', ch=0.02, ink=True)
    k.tube([(-3.9 + (0.012 if i % 2 else -0.012), 0.12, 4.75 - i * 0.11) for i in range(26)], 0.012, 'steelD', seg=4, ink=False)
    k.rbr(-3.9, 0.12, 1.88, 0.12, 0.06, 0.14, 'steelD', ch=0.01, ink=False)
    Q.bar(k, -3.98, -3.82, 0.04, 0.2, 1.8, 2.0, 'steelD', ch=0.01)
    # the sign over the doors
    Q.bar(k, -4.5, 4.5, GY0 - 0.12, GY0 - 0.02, 5.15, 5.85, 'paper', ch=0.015, ink=True)
    k.text('PISTENDIENST', 0.42, 0.0, GY0 - 0.123, 5.27, 'cladR', face='y-', font='display', maxw=8.2, shadow='signK')
    # downpipes and the snow banked against the walls
    for x in (GX0 + 0.25, GX1 - 0.25):
        k.tube([(x, GY0 - 0.1, GEAVE), (x, GY0 - 0.1, 0.25), (x, GY0 - 0.3, 0.05)], 0.05, 'galv', seg=8)
    for (x, w) in ((-7.5, 0.4), (7.4, 0.5), (0.0, 0.5)):
        Q.drift(k, rnd, x, GY0 - 0.3, w, 0.3, 0.5, ('snow', 'snowB', 'snowD'), crest=0.6)
    # collision: walls, the pier, the shut door, the partition, the lintels; the open bay walks in
    k.col(GX0, GX1, GY1 - T, GY1, 0.0, GEAVE)
    k.col(GX0, GX0 + T, GY0, GY1, 0.0, GEAVE)
    k.col(GX1 - T, GX1, GY0, GY1, 0.0, GEAVE)
    k.col(GX0, BAY[0], GY0, GY0 + T, 0.0, GEAVE)
    k.col(BAY[1], GX1, GY0, GY0 + T + 0.1, 0.0, GEAVE)
    k.col(-0.62, GX1, GY0 + T, GY1 - T, 0.0, GEAVE)
    k.col(BAY[0], BAY[1], GY0, GY0 + T, DOOR_H - 0.6, GEAVE)
    k.col(GX0, GX1, GY0, GY1, GEAVE, GEAVE + 0.4)          # the roof over the bay
    k.finish('Landmark_Garage', ao=ao)

    # ---- the roof: low-pitch standing seam under snow, the ridge vent, eaves gutters, icicles, the fascia
    k.begin()
    rnd = random.Random(2202)
    ym = (GY0 + GY1) / 2
    for (ya, side) in ((GY0 - 0.6, -1), (GY1 + 0.2, 1)):
        Q.seam_roof(k, GX0 - 0.5, GX1 + 0.5, ya, ym, GEAVE, GRIDGE, 'cladK', 'steel', every=0.6, eave='galv')
        P = []
        for t in (0.0, 0.5, 0.96):
            yy = ya + (ym - ya) * t
            zz = GEAVE + (GRIDGE - GEAVE) * t
            for x in (GX0 - 0.45, -3.0, 3.0, GX1 + 0.45):
                P.append((x, yy, zz + 0.02))
                P.append((x, yy, zz + 0.38 + 0.05 * math.sin(x)))
        k.hullp(P, lambda f: 'snow' if f.normal.z > 0.5 else 'snowB', ink=False)
        icicles(k, rnd, GX0 - 0.3, GX1 + 0.3, ya - side * 0.06, GEAVE - 0.2, L=0.45)
    for s in (-1, 1):
        k.prism([(GY0, GEAVE), (GY1, GEAVE), (ym, GRIDGE)], *sorted((s * GX1, s * (GX1 - 0.25))), 'cladRD')
    Q.bar(k, -5.0, 5.0, ym - 0.35, ym + 0.35, GRIDGE + 0.3, GRIDGE + 0.75, 'galv', ch=0.03, ink=True)
    for i in range(9):
        x = -4.6 + i * 1.15
        Q.bar(k, x - 0.03, x + 0.03, ym - 0.37, ym + 0.37, GRIDGE + 0.32, GRIDGE + 0.73, 'steelD', ch=0.004)
    Q.snow_box(k, rnd, -5.0, 5.0, ym - 0.35, ym + 0.35, GRIDGE + 0.75, 0.12, SNOW, over=0.04, n=4)
    k.finish('Landmark_GarageRoof', ao=ao)


# ================================================================ small buildings
def patrol_hut(k, ao):
    """PatrolHut [5, 4]: the ski patrol's hut: red board-and-batten walls, white trim, a window each side of the door,
    a snow-laden roof, the SKI PATROL board, a rescue toboggan leaning by the door, the radio mast, a first-aid box"""
    k.begin()
    rnd = random.Random(2301)
    x0, x1, y0, y1 = -2.2, 2.2, -1.5, 1.7
    Q.bar(k, x0 - 0.1, x1 + 0.1, y0 - 0.1, y1 + 0.1, -0.05, 0.3, 'stoneD', ch=0.03, ink=True)
    Q.bar(k, x0, x1, y0, y1, 0.3, 2.8, 'cladRD', ch=0.04, ink=True)
    for i in range(int((x1 - x0) / 0.3) + 1):
        x = x0 + 0.05 + i * 0.3
        if any(a - 0.05 < x < b + 0.05 for (a, b) in ((-1.95, -0.85), (-0.5, 0.5), (0.85, 2.2))):
            continue
        Q.bar(k, x - 0.025, x + 0.025, y0 - 0.03, y0 + EMB, 0.32, 2.78, 'cladR', ch=0.004)
    for (a, b) in ((-1.9, -0.9), (0.9, 1.9)):
        Q.win_proud(k, a, b, 1.2, 2.1, y0, 'paper', 'glassD', sill='paper', mull=1)
    Q.bar(k, -0.45, 0.45, y0 - 0.05, y0 + EMB, 0.3, 2.35, 'paper', ch=0.01)
    Q.bar(k, -0.38, 0.38, y0 - 0.08, y0 - 0.04, 0.35, 2.28, 'cladR', ch=0.01)
    Q.handle(k, 0.28, 1.1, y0 - 0.08, 0.2, 'steel', vertical=True)
    k.prism([(y0 - 0.55, 2.75), (y1 + 0.55, 2.75), ((y0 + y1) / 2, 3.65)], x0 - 0.45, x1 + 0.45, 'cladK')
    Q.snow_pillow(k, rnd, [(x0 - 0.45, y0 - 0.55), (x1 + 0.45, y0 - 0.55), (x1 + 0.45, y1 + 0.55), (x0 - 0.45, y1 + 0.55)], 3.18, 0.3, SNOW, over=0.06, droop=0.4)
    icicles(k, rnd, x0 - 0.3, x1 + 0.3, y0 - 0.5, 2.8, L=0.3)
    Q.bar(k, -1.25, 1.25, y0 - 0.1, y0 - 0.06 + EMB, 2.42, 2.72, 'paper', ch=0.01, ink=True)
    k.text('SKI PATROL', 0.2, 0.0, y0 - 0.103, 2.48, 'cladR', face='y-', font='display', maxw=2.2)
    # the first-aid box with a white cross on green, the radio mast, the toboggan
    Q.bar(k, 1.95, 2.15, y0 - 0.18, y0 + 0.001, 1.3, 1.65, 'cabG', ch=0.015)
    N.slab_poly(k, [(2.03, 1.42), (2.07, 1.42), (2.07, 1.46), (2.11, 1.46), (2.11, 1.5), (2.07, 1.5), (2.07, 1.54), (2.03, 1.54), (2.03, 1.5), (1.99, 1.5),
                    (1.99, 1.46), (2.03, 1.46)], y0 - 0.18, 'paper', t=0.004)
    k.cylr(x1 - 0.2, y1 - 0.2, 3.3, 0.03, 2.5, 'galv', seg=6)
    for z in (4.6, 5.2):
        k.tube([(x1 - 0.6, y1 - 0.2, z), (x1 + 0.2, y1 - 0.2, z)], 0.012, 'galv', seg=4, ink=False)
    k.push(-1.1 - 1.0, y0 - 0.45, 0)
    k.rbr(0.0, 0.0, 0.7, 0.62, 0.12, 1.8, 'cladR', rot=(-14, 0, 0), ch=0.04)
    for s in (-1, 1):
        k.tube([(s * 0.32, -0.1, 0.0), (s * 0.32, 0.12, 1.65)], 0.02, 'steel', seg=5, ink=False)
    k.pop()
    k.col(x0 - 0.1, x1 + 0.1, y0 - 0.2, y1 + 0.1, 0.0, 2.9)
    k.finish('PatrolHut', ao=ao)


def kiosk(k, ao):
    """Kiosk [3, 3]: the lift ticket booth: timber walls, a service hatch with its counter, the price board, a striped
    awning, the TICKETS sign on the gable, a bell"""
    k.begin()
    rnd = random.Random(2401)
    x0, x1, y0, y1 = -1.2, 1.2, -1.0, 1.2
    Q.bar(k, x0, x1, y0, y1, 0.0, 2.6, 'wood', ch=0.04, ink=True)
    for i in range(9):
        z = 0.1 + i * 0.28
        if 1.0 < z < 2.05:
            continue
        Q.bar(k, x0 - 0.02, x1 + 0.02, y0 - 0.025, y0 + EMB, z, z + 0.04, 'woodD', ch=0.004)
    Q.bar(k, -0.85, 0.85, y0 - 0.012, y0 + 0.001, 1.065, 2.0, 'glassD', ch=0.006)
    N.frame_bars(k, -0.85, 0.85, 1.05, 2.0, y0, 0.06, 0.05, 'woodD')
    Q.bar(k, -0.95, 0.95, y0 - 0.32, y0 + 0.006, 0.98, 1.04, 'woodL', ch=0.012, ink=True)
    k.cylr(0.6, y0 - 0.2, 1.053, 0.05, 0.02, 'galv', seg=8, ink=False)
    k.lathe([(0.0, 0.0), (0.04, 0.0), (0.035, 0.04), (0.0, 0.05)], 'hazY', seg=8, x=0.6, y=y0 - 0.2, z=1.07)
    X.awning(k, x0 + 0.05, x1 - 0.05, y0, 2.25, 0.6, 0.25, 'cladR', 'paper', stripes=4)
    k.prism([(y0 - 0.4, 2.55), (y1 + 0.3, 2.55), ((y0 + y1) / 2, 3.25)], x0 - 0.3, x1 + 0.3, 'cladK')
    Q.snow_pillow(k, rnd, [(x0 - 0.3, y0 - 0.4), (x1 + 0.3, y0 - 0.4), (x1 + 0.3, y1 + 0.3), (x0 - 0.3, y1 + 0.3)], 2.92, 0.22, SNOW, over=0.05, droop=0.3)
    # the price board beside the hatch on the east side
    k.push(x1, 0.1, 90)
    Q.bar(k, -0.55, 0.55, -0.04, EMB, 0.9, 2.1, 'signK', ch=0.012, ink=True)
    k.text('TAGESKARTE', 0.11, 0.0, -0.043, 1.88, 'paper', face='y-', font='display', maxw=1.0)
    for i, (a, b) in enumerate((('ERWACHSENE', '58'), ('KINDER', '29'), ('HALBTAG', '41'))):
        k.text(a, 0.07, -0.47, -0.043, 1.62 - i * 0.17, 'snowB', face='y-', font='cond', align='l', maxw=0.7)
        k.text(b, 0.08, 0.47, -0.043, 1.62 - i * 0.17, 'hazY', face='y-', font='display', align='r', maxw=0.25)
    k.pop()
    Q.bar(k, -0.7, 0.7, y0 - 0.38, y0 - 0.3, 2.645, 2.94, 'paper', ch=0.01, ink=True)
    k.text('TICKETS', 0.2, 0.0, y0 - 0.384, 2.69, 'signB', face='y-', font='display', maxw=1.3)
    Q.drift(k, rnd, 0.9, y1 + 0.15, 0.5, 0.2, 0.35, ('snow', 'snowB', 'snowD'), crest=0.6)
    k.col(x0, x1, y0 - 0.32, y1, 0.0, 2.7)
    k.finish('Kiosk', ao=ao)


def trail_map(k, ao):
    """TrailMap [4, 1]: the trail map on two log posts under a little shingled roof: the mountain drawn in layers (sky,
    the peaks with their snow, the forest, the runs coloured by difficulty winding down from the lifts, the lift lines
    dashed, the lodge), a legend, the title"""
    k.begin()
    rnd = random.Random(2501)
    W2, z0, z1, yf = 1.75, 0.9, 2.5, -0.06
    for s in (-1, 1):
        Q.log(k, (s * 1.85, 0.0, -0.1), (s * 1.85, 0.0, 2.98), 0.11, 'wood', 'logE')
    Q.bar(k, -W2 - 0.05, W2 + 0.05, -0.06, 0.06, z0 - 0.08, z1 + 0.08, 'woodD', ch=0.02, ink=True)
    X.poster(k, -W2, W2, z0, z1, yf, 'woodD', 'snowB', [
        {'pts': [(0.0, 0.25), (0.18, 0.62), (0.3, 0.5), (0.48, 0.95), (0.66, 0.6), (0.8, 0.78), (1.0, 0.4), (1.0, 0.0), (0.0, 0.0)], 'c': 'paper', 'sh': 'snowB'},
        {'polys': [[(0.4, 0.8), (0.48, 0.95), (0.56, 0.8), (0.48, 0.84)], [(0.12, 0.5), (0.18, 0.62), (0.24, 0.52)], [(0.74, 0.68), (0.8, 0.78), (0.86, 0.68)]],
         'c': 'rockG', 'ink': False},
        {'polys': [[(0.02, 0.05 + 0.03 * i), (0.07, 0.22 + 0.04 * i), (0.12, 0.05 + 0.03 * i)] for i in range(3)] +
                  [[(0.86 + 0.04 * i, 0.04), (0.9 + 0.04 * i, 0.26), (0.94 + 0.04 * i, 0.04)] for i in range(3)] +
                  [[(0.3 + 0.05 * i, 0.06), (0.33 + 0.05 * i, 0.2), (0.36 + 0.05 * i, 0.06)] for i in range(2)], 'c': 'pine', 'ink': False},
        {'polys': [[(0.47, 0.9), (0.5, 0.9), (0.33, 0.45), (0.3, 0.45)], [(0.3, 0.45), (0.33, 0.45), (0.22, 0.08), (0.19, 0.08)]], 'c': 'signK', 'ink': False},
        {'polys': [[(0.5, 0.88), (0.53, 0.88), (0.62, 0.5), (0.59, 0.5)], [(0.59, 0.5), (0.62, 0.5), (0.52, 0.08), (0.49, 0.08)]], 'c': 'red', 'ink': False},
        {'polys': [[(0.78, 0.74), (0.81, 0.74), (0.76, 0.4), (0.73, 0.4)], [(0.73, 0.4), (0.76, 0.4), (0.68, 0.08), (0.65, 0.08)]], 'c': 'signB', 'ink': False},
        {'polys': [[(0.18, 0.58), (0.21, 0.58), (0.13, 0.3), (0.1, 0.3)], [(0.1, 0.3), (0.13, 0.3), (0.42, 0.08), (0.39, 0.08)]], 'c': 'signG', 'ink': False},
        {'polys': [[(0.45 + 0.025 * i * 0.0 + 0.0, 0.1 + i * 0.1), (0.46, 0.1 + i * 0.1), (0.475, 0.15 + i * 0.1), (0.465, 0.15 + i * 0.1)] for i in range(7)],
         'c': 'signK', 'ink': False},
        {'pts': [(0.42, 0.04), (0.5, 0.04), (0.5, 0.1), (0.46, 0.13), (0.42, 0.1)], 'c': 'cladR'},
    ], title='PISTENPLAN  ·  TRAIL MAP', title_c='paper', title_bg='signK', d=0.045)
    # the legend on the right post
    for i, kind in enumerate(('green', 'blue', 'red', 'black')):
        Q.piste_marker(k, 1.85 if i > 1 else -1.85, 0.3 + (i % 2) * 0.26, -0.125, 0.13, kind)
    Q.bar(k, -2.2, 2.2, -0.45, 0.45, 2.95, 3.05, 'woodD', ch=0.015, ink=True)
    for s in (-1, 1):
        k.prism([(0.0, 3.55), (s * 0.55, 2.98), (s * 0.55, 2.92), (0.0, 3.49)][::(1 if s > 0 else -1)], -2.3, 2.3, 'woodS')
    Q.snow_pillow(k, rnd, [(-2.3, -0.56), (2.3, -0.56), (2.3, 0.56), (-2.3, 0.56)], 3.3, 0.22, SNOW, over=0.04, droop=0.25)
    k.col(-2.0, 2.0, -0.12, 0.12, 0.0, 2.6)
    k.finish('TrailMap', ao=ao)


def build(k, ao):
    lodge(k, ao)
    lift_base(k, ao)
    garage(k, ao)
    patrol_hut(k, ao)
    kiosk(k, ao)
    trail_map(k, ao)
