"""kit-uptown: the squares' set pieces. The grand fountain (landmark, Place Aurelia): a square stepped plinth, the
great basin with its moulded coping and the water, four bronze sea horses rearing out of it and spouting, the
pedestal, the middle and upper shells with their falling water, the gilded armillary sphere on top, four candelabra
on the plinth's corners. The Galleria's entrance (landmark, the Galerie court): the grand stair up to the terrace
(1.8 m, walkable) with its balustrades, the triumphal arch (paired columns, the archivolt, winged reliefs in the
spandrels, the attic with the name and the clock, urns), the glass and iron barrel vault running away behind it. The
props: the raised café terrace (1.2 m, walkable), café sets, planters, candelabra, kiosks (flowers; the advertising
column), parked cars, benches, sculpture, the fashion pavilion, box hedges."""
import math
import random

import nm_kit as N
import nm58_kit as X
import upgrade_shapes_e as UE
from nm_kit import EMB
import upt_city as C

LEAF = UE.leafcol('leaf3', 'leaf', 'leaf2')


def annulus(k, r0, r1, z, c, seg=24, x=0.0, y=0.0):
    """a flat ring (a ripple, an inlay) as one shape"""
    q = []
    for i in range(seg):
        a0, a1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
        q.append([(x + math.cos(a0) * r0, y + math.sin(a0) * r0, z), (x + math.cos(a1) * r0, y + math.sin(a1) * r0, z), (x + math.cos(a1) * r1, y + math.sin(a1) * r1, z),
                  (x + math.cos(a0) * r1, y + math.sin(a0) * r1, z)])
    k.polys(q, c, (0, 0, 1))


def iron_rail(k, a, b, z0, h=0.95):
    """a terrace railing from a to b on z0: a stone kerb, the iron comb of uprights (both faces), the handrail, a
    stone post at each end with its ball"""
    ax, ay = a
    bx, by = b
    L = math.hypot(bx - ax, by - ay)
    ang = math.degrees(math.atan2(by - ay, bx - ax))
    k.push((ax + bx) / 2, (ay + by) / 2, ang, z=z0)
    k.rb(-L / 2, L / 2, -0.12, 0.12, 0.003, 0.16, 'stoneL', ch=0.02)
    for face in (-1, 1):
        C.grille(k, -L / 2 + 0.2, L / 2 - 0.2, 0.16, h - 0.04, face * 0.008, step=0.24, face=face)
    k.tube([(-L / 2 + 0.15, 0.0, h), (L / 2 - 0.15, 0.0, h)], 0.03, 'iron', seg=6)
    k.tube([(-L / 2 + 0.15, 0.0, 0.5), (L / 2 - 0.15, 0.0, 0.5)], 0.014, 'iron', seg=4, ink=False)
    for x in (-L / 2 + 0.12, L / 2 - 0.12):
        k.rb(x - 0.14, x + 0.14, -0.14, 0.14, 0.0, h + 0.08, 'stoneL', ch=0.02, ink=False)
        k.lathe([(0.0, 0.0), (0.08, 0.0), (0.1, 0.07), (0.0, 0.16)], 'stoneL', seg=6, x=x, y=0.0, z=h + 0.08, ink=False)
    k.pop()


def balusters(k, a, b, z0, h=0.9, every=0.36, c='stoneL', rail=True):
    """a stone balustrade from a to b (x, y) on z0: the plinth, vase balusters, the handrail; piers at the ends"""
    ax, ay = a
    bx, by = b
    L = math.hypot(bx - ax, by - ay)
    ang = math.degrees(math.atan2(by - ay, bx - ax))
    k.push((ax + bx) / 2, (ay + by) / 2, ang, z=z0)
    k.rb(-L / 2, L / 2, -0.14, 0.14, 0.0, 0.14, c, ch=0.02)
    n = max(1, int(L / every))
    for i in range(n):
        x = -L / 2 + 0.3 + (L - 0.6) * (i + 0.5) / n if L > 0.8 else 0.0
        k.lathe([(0.06, 0.0), (0.045, 0.08), (0.085, 0.3), (0.04, 0.52), (0.065, 0.6), (0.065, h - 0.26), (0.0, h - 0.26)], c, seg=5, x=x, y=0.0, z=0.14,
                ink=False)
    if rail:
        k.rb(-L / 2, L / 2, -0.16, 0.16, h - 0.12, h, c, ch=0.025)
    for x in (-L / 2 + 0.15, L / 2 - 0.15):
        k.rb(x - 0.17, x + 0.17, -0.18, 0.18, 0.003, h + 0.06, c, ch=0.02)
        k.lathe([(0.0, 0.0), (0.1, 0.0), (0.12, 0.08), (0.06, 0.14), (0.0, 0.2)], c, seg=6, x=x, y=0.0, z=h + 0.06, ink=False)
    k.pop()


# ================================================================ the grand fountain (13 x 13)
def seahorse(k, rnd, ang, R, zw):
    """a bronze sea horse rearing out of the water at radius R facing outward: the coiled tail in the water, the
    body, the arched neck and head, a gilt fin crest, forelegs; it spouts an arc of water out toward the coping"""
    ca, sa = math.cos(ang), math.sin(ang)

    def P(r, z, t=0.0):
        return (ca * r - sa * t, sa * r + ca * t, z)
    path = [P(R - 0.55, zw - 0.05, 0.25), P(R - 0.7, zw + 0.1, 0.0), P(R - 0.45, zw + 0.3, -0.1), P(R - 0.15, zw + 0.55, 0.0), P(R + 0.05, zw + 0.95, 0.0),
            P(R + 0.08, zw + 1.35, 0.0), P(R + 0.2, zw + 1.62, 0.0), P(R + 0.42, zw + 1.7, 0.0)]
    N.sweep_rings(k, path, lambda t: 0.08 + 0.2 * math.sin(math.pi * min(1.0, t * 1.15)) if t < 0.86 else 0.11, lambda z: 'bronzeV', n=6, ink=True)
    k.hull([P(R + 0.3, zw + 1.6, -0.08), P(R + 0.3, zw + 1.6, 0.08), P(R + 0.62, zw + 1.6, -0.05), P(R + 0.62, zw + 1.6, 0.05), P(R + 0.4, zw + 1.84, 0.0),
            P(R + 0.62, zw + 1.72, 0.0), P(R + 0.28, zw + 1.78, -0.06), P(R + 0.28, zw + 1.78, 0.06)], 'bronzeV')
    crest = [P(R + 0.0, zw + 1.0, 0.0), P(R - 0.12, zw + 1.25, 0.0), P(R - 0.06, zw + 1.5, 0.0), P(R + 0.12, zw + 1.78, 0.0), P(R + 0.26, zw + 1.88, 0.0)]
    k.tube(crest, 0.05, 'gilt', seg=5, ink=False, r1=0.02)
    for s in (-1, 1):
        dz, dr = (0.0, 0.0) if s < 0 else (0.07, 0.05)
        k.tube([P(R + 0.15, zw + 0.9, s * 0.1), P(R + 0.4 + dr, zw + 1.0 + dz, s * 0.14), P(R + 0.5 + dr, zw + 0.75 + dz, s * 0.16),
                P(R + 0.62 + dr, zw + 0.68 + dz, s * 0.16)], 0.045, 'bronzeV', seg=5, ink=False, r1=0.03)
        k.hull([P(R + 0.58 + dr, zw + 0.62 + dz, s * 0.12), P(R + 0.7 + dr, zw + 0.62 + dz, s * 0.12), P(R + 0.58 + dr, zw + 0.62 + dz, s * 0.2),
                P(R + 0.7 + dr, zw + 0.62 + dz, s * 0.2), P(R + 0.64 + dr, zw + 0.74 + dz, s * 0.16)], 'gilt', ink=False)
    fin = [P(R - 0.5, zw + 0.1, 0.25), P(R - 0.75, zw + 0.25, 0.45), P(R - 0.4, zw + 0.2, 0.5)]
    k.hull(fin + [P(R - 0.55, zw + 0.06, 0.32)], 'gilt', ink=False)
    # the spout
    arc = []
    for i in range(9):
        t = i / 8
        arc.append(P(R + 0.62 + 0.95 * t, zw + 1.66 + 0.5 * math.sin(math.pi * t * 0.8) - 1.2 * t * t, 0.0))
    k.tube(arc[::2], 0.035, 'glassW', seg=5, ink=False, r1=0.06)
    # the splash ring where it lands
    q = P(R + 1.55, zw, 0.0)
    annulus(k, 0.1, 0.18, zw + 0.009, 'glassW', seg=10, x=q[0], y=q[1])


def fountain(k, ao):
    k.begin()
    rnd = random.Random(5)
    H = 6.5
    # the square stepped plinth (two steps, chamfered), its granite kerb
    k.rb(-H + 0.1, H - 0.1, -H + 0.1, H - 0.1, 0.0, 0.16, 'granite', ch=0.04)
    k.rb(-H + 0.55, H - 0.55, -H + 0.55, H - 0.55, 0.16, 0.32, 'marbleV', ch=0.04)
    k.wcol(-H + 0.1, H - 0.1, -H + 0.1, H - 0.1, 0.0, 0.16)
    k.wcol(-H + 0.55, H - 0.55, -H + 0.55, H - 0.55, 0.0, 0.32)
    # the pavement inlay round the basin: a ring of dark marble with a compass star at the four axes
    annulus(k, 5.35, 5.6, 0.3235, 'stoneD', seg=32)
    for i in range(8):
        a = i / 8 * 2 * math.pi
        L = 0.55 if i % 2 == 0 else 0.35
        k.polys([[(math.cos(a) * 5.25, math.sin(a) * 5.25, 0.327), (math.cos(a + 0.05) * (5.25 + L), math.sin(a + 0.05) * (5.25 + L), 0.327),
                  (math.cos(a) * (5.3 + L * 1.6), math.sin(a) * (5.3 + L * 1.6), 0.327), (math.cos(a - 0.05) * (5.25 + L), math.sin(a - 0.05) * (5.25 + L), 0.327)]],
                'giltD' if i % 2 == 0 else 'stoneD', (0, 0, 1))
    # the great basin: the coping, the outer wall with its panels, the water
    ZW = 0.62
    k.lathe([(0.0, ZW), (4.6, ZW), (4.6, 0.84), (4.7, 0.92), (5.06, 0.94), (5.14, 0.88), (5.08, 0.82), (5.02, 0.5), (5.12, 0.42), (5.12, 0.32)],
            lambda i: 'water' if i == 0 else 'marble', seg=32, x=0.0, y=0.0, z=0.0, rib=(16, 0.012))
    for r in (3.1, 4.15):
        annulus(k, r - 0.025, r + 0.025, ZW + 0.004, 'glassW', seg=24)
    # the pedestal out of the water
    k.lathe([(1.3, ZW - 0.02), (1.3, 0.8), (1.1, 0.9), (0.8, 1.02), (0.62, 1.12), (0.55, 1.7), (0.7, 1.9), (0.9, 2.08), (0.95, 2.18), (0.0, 2.2)],
            lambda i: 'marble' if i < 4 else 'marbleV', seg=16, rib=(8, 0.03))
    for i in range(4):
        seahorse(k, rnd, math.pi / 4 + i * math.pi / 2 + 0.03 * i, 2.95, ZW)
    # the middle shell, its scalloped rim and water falling from it
    k.lathe([(0.0, 2.15), (0.9, 2.18), (1.6, 2.26), (2.1, 2.4), (2.4, 2.56), (2.46, 2.68), (2.34, 2.7), (2.26, 2.62), (0.0, 2.62)],
            lambda i: 'water' if i == 7 else 'marble', seg=24, rib=(12, 0.06))
    k.lathe([(2.4, 2.6), (2.5, 2.4), (2.62, 1.6), (2.7, ZW + 0.01)], 'glassW', seg=24, caps=False, ink=False)
    # the upper column, the upper shell, its water, the finial and the armillary sphere
    k.lathe([(0.45, 2.6), (0.45, 2.75), (0.32, 2.85), (0.26, 3.6), (0.36, 3.7), (0.0, 3.72)], 'marbleV', seg=12, rib=(6, 0.05), ink=False)
    k.lathe([(0.0, 3.68), (0.6, 3.72), (1.1, 3.92), (1.2, 4.04), (1.1, 4.08), (1.04, 4.02), (0.0, 4.02)], lambda i: 'water' if i == 5 else 'marble', seg=16,
            rib=(8, 0.05))
    k.lathe([(1.15, 4.0), (1.22, 3.8), (1.3, 3.0), (1.34, 2.63)], 'glassW', seg=16, caps=False, ink=False)
    k.lathe([(0.25, 4.0), (0.25, 4.1), (0.16, 4.2), (0.12, 4.6), (0.2, 4.7), (0.24, 4.8), (0.0, 4.82)], 'giltD', seg=10, ink=False)
    zc, R = 5.5, 0.62
    k.cylr(0.0, 0.0, 4.82, 0.05, zc - 4.82, 'gilt', seg=8, ink=False)
    X.ring(k, 0.0, 0.0, zc, R, 0.035, 'gilt', seg=20, tseg=3, rot=(0, 0, 0), ink=True)
    X.ring(k, 0.0, 0.0, zc, R, 0.035, 'gilt', seg=20, tseg=3, rot=(90, 0, 0), ink=False)
    X.ring(k, 0.0, 0.0, zc, R * 0.985, 0.03, 'gilt', seg=20, tseg=3, rot=(90, 0, 90), ink=False)
    X.ring(k, 0.0, 0.0, zc, R * 0.95, 0.05, 'giltD', seg=20, tseg=3, rot=(23.4, 0, 30), ink=False)
    ax = (math.sin(math.radians(23.4)) * 0.85, 0.0, math.cos(math.radians(23.4)) * 0.85)
    k.tube([(-ax[0], 0.0, zc - ax[2]), (ax[0], 0.0, zc + ax[2])], 0.018, 'gilt', seg=6, ink=False)
    k.lathe([(0.0, -0.2), (0.14, -0.15), (0.22, 0.0), (0.14, 0.15), (0.0, 0.2)], 'bronzeV', seg=10, z=zc, ink=False)
    k.lathe([(0.0, 0.0), (0.06, 0.02), (0.04, 0.08), (0.08, 0.14), (0.0, 0.24)], 'gilt', seg=8, x=ax[0], z=zc + ax[2], ink=False)
    # the bronze plaque on the coping's south face
    k.push(0.0, -5.06, 0)
    k.rb(-0.6, 0.6, -0.03, 0.01, 0.52, 0.8, 'bronze', ch=0.008, ink=False)
    k.text('FONTAINE DES LUMIERES', 0.07, 0.0, -0.034, 0.68, 'gilt', face='y-', font='display', maxw=1.1)
    k.text('MDCCCXCI', 0.06, 0.0, -0.034, 0.57, 'gilt', face='y-', font='display', maxw=1.0)
    k.pop()
    k.col(-5.15, 5.15, -5.15, 5.15, 0.0, 1.05)
    k.finish('Landmark_Fountain', ao=ao)


# ================================================================ the Galleria's entrance (14 x 8; back +Y on the wall)
def galleria(k, ao):
    k.begin()
    rnd = random.Random(7)
    T = 1.8          # the terrace
    W = 7.0
    # the terrace: the retaining wall (rusticated), its coping, the paving, the stair
    k.rb(-W, W, -1.2, 4.0, 0.0, T - 0.1, 'stoneM', ch=0.02)
    k.rb(-W - 0.05, W + 0.05, -1.2, 4.0, T - 0.1, T, 'stoneL', ch=0.03)
    k.wcol(-W, W, -1.2, 4.0, 0.0, T)
    C.band(k, [(0.0, 0.08), (0.3, 0.08), (0.34, 0.04)] + [(0.34 + 0.3 * i + d, p) for i in range(1, 5) for d, p in ((-0.03, 0.04), (0.0, 0.01), (0.03, 0.04))],
           -W, -4.36, C.RUSTCOL, yf=-1.2)
    C.band(k, [(0.0, 0.08), (0.3, 0.08), (0.34, 0.04)] + [(0.34 + 0.3 * i + d, p) for i in range(1, 5) for d, p in ((-0.03, 0.04), (0.0, 0.01), (0.03, 0.04))],
           4.36, W, C.RUSTCOL, yf=-1.2)
    # ten steps of 0.18 m: never more than two risers in a robot's half-metre nav cell (0.36 m, under its 0.4 m step)
    X.stairs(k, -4.0, 4.0, -4.0, -1.2, T, 10, 'stoneL', 'stoneM', sides=False)
    for x in (-4.0, 4.0):
        k.prism([(-4.0, 0.0), (-1.2, 0.0), (-1.2, T + 0.1), (-1.5, T + 0.1), (-4.0, 0.4)], *sorted((x, x + (0.36 if x > 0 else -0.36))), 'stoneL')
        k.lathe([(0.0, 0.0), (0.22, 0.0), (0.22, 0.06), (0.16, 0.1), (0.13, 0.4), (0.28, 0.66), (0.3, 0.86), (0.2, 1.04), (0.0, 1.1)],
                lambda i: 'stoneL' if i < 3 else 'bronzeV', seg=8, x=x + (0.18 if x > 0 else -0.18), y=-3.85, z=0.4, ink=False)
        k.col(*sorted((x, x + (0.36 if x > 0 else -0.36))), -4.0, -1.2, 0.0, 1.5)
    # balustrades on the terrace's front and sides
    balusters(k, (-W + 0.27, -1.05), (-4.4, -1.05), T + 0.003, every=0.6)
    balusters(k, (4.4, -1.05), (W - 0.27, -1.05), T + 0.003, every=0.6)
    for s in (-1, 1):
        iron_rail(k, (s * (W - 0.2), -0.7), (s * (W - 0.2), 2.6), T)
        k.col(*sorted((s * (W - 0.4), s * W)), -1.25, 2.7, T, T + 1.0)
    k.col(-W, -4.2, -1.25, -0.85, T, T + 1.0)
    k.col(4.2, W, -1.25, -0.85, T, T + 1.0)
    # the triumphal arch (its front at y 2.6, its body back over the wall cells to 5.2)
    Y0, Y1 = 2.6, 5.2
    OW, SP, TOPZ = 2.6, T + 6.6, T + 17.0
    pts = [(-W, T), (-W, TOPZ), (W, TOPZ), (W, T), (OW, T), (OW, SP)]
    for i in range(1, 18):
        a = math.pi * i / 18
        pts.append((math.cos(a) * OW, SP + math.sin(a) * OW))
    pts += [(-OW, SP), (-OW, T)]
    N.side_poly(k, pts, Y0, Y1, 'stoneL')
    # the archivolt, keystone, imposts
    ring = [(math.cos(math.pi * i / 18) * (OW + 0.32), SP + math.sin(math.pi * i / 18) * (OW + 0.32)) for i in range(19)]
    ring += [(math.cos(math.pi * i / 18) * (OW + 0.02), SP + math.sin(math.pi * i / 18) * (OW + 0.02)) for i in range(18, -1, -1)]
    N.side_poly(k, ring, Y0 - 0.08, Y0, 'stoneL')
    N.side_poly(k, [(-0.24, SP + OW - 0.1), (0.24, SP + OW - 0.1), (0.36, SP + OW + 0.62), (-0.36, SP + OW + 0.62)], Y0 - 0.16, Y0 - 0.003, 'stoneL')
    for s in (-1, 1):
        k.rb(*sorted((s * OW, s * (OW + 0.36))), Y0 - 0.12, Y0, SP - 0.3, SP, 'stoneL', ch=0.02, ink=False)
    # winged reliefs in the spandrels
    for s in (-1, 1):
        cx, cz = s * (OW + 1.55), SP + OW * 0.62
        X.drawing(k, [
            {'pts': [(cx - s * 0.5, cz - 0.6), (cx + s * 0.1, cz - 0.7), (cx + s * 0.25, cz + 0.1), (cx - s * 0.15, cz + 0.4), (cx - s * 0.55, cz + 0.1)],
             'c': 'stoneM', 'hi': 'ivory', 'sh': 'stoneD'},
            {'pts': [(cx - s * 0.1, cz + 0.1), (cx - s * 0.9, cz + 0.9), (cx - s * 1.2, cz + 0.6), (cx - s * 0.8, cz + 0.25), (cx - s * 1.1, cz + 0.05),
                     (cx - s * 0.4, cz - 0.05)], 'c': 'stoneM', 'sh': 'stoneD'},
            {'pts': X.circ(cx + s * 0.18, cz + 0.6, 0.16, n=10), 'c': 'stoneM', 'hi': 'ivory'},
            {'pts': [(cx + s * 0.25, cz + 0.2), (cx + s * 0.95, cz + 0.62), (cx + s * 0.98, cz + 0.55), (cx + s * 0.28, cz + 0.12)], 'c': 'giltD'},
            {'pts': X.circ(cx + s * 1.05, cz + 0.66, 0.12, n=10), 'c': 'gilt', 'hi': 'ivory'},
        ], Y0 - 0.01)
    # paired columns either side on pedestals, the entablature over them
    for s in (-1, 1):
        for xc in (s * 3.7, s * 6.1):
            k.rb(xc - 0.55, xc + 0.55, Y0 - 1.05, Y0, T, T + 1.6, 'stoneL', ch=0.03)
            C.band(k, [(T + 1.6, 0.6), (T + 1.62, 0.63), (T + 1.66, 0.64), (T + 1.68, 0.67), (T + 1.72, 0.68), (T + 1.76, 0.66)], xc - 0.6, xc + 0.6, 'stoneL', yf=Y0)
            k.lathe([(0.0, 0.0), (0.42, 0.0), (0.42, 0.1), (0.36, 0.16), (0.33, 0.24), (0.3, 7.4), (0.38, 7.5), (0.46, 7.7), (0.5, 7.9), (0.0, 7.9)],
                    lambda i: 'stoneL' if i < 6 else 'giltD', seg=10, x=xc, y=Y0 - 0.55, z=T + 1.76, rib=(5, 0.06), ink=False)
            k.col(xc - 0.55, xc + 0.55, Y0 - 1.05, Y0, T, T + 9.8)
        # a niche with a bronze statue between the columns' pairs (an urn on a plinth)
        xc = s * 4.9
        arc = [(xc + math.cos(math.pi * i / 10) * 0.55, T + 5.6 + math.sin(math.pi * i / 10) * 0.55) for i in range(11)]
        N.side_poly(k, [(xc - 0.55, T + 2.2), (xc + 0.55, T + 2.2)] + arc, Y0 - 0.02, Y0 + EMB, 'stoneD', ink=False)
        k.lathe([(0.0, 0.0), (0.3, 0.0), (0.2, 0.12), (0.16, 0.3), (0.42, 0.8), (0.46, 1.3), (0.3, 1.7), (0.18, 1.8), (0.24, 1.92), (0.0, 2.1)],
                'bronzeV', seg=8, x=xc, y=Y0 - 0.35, z=T + 2.4, ink=False)
        k.rb(xc - 0.4, xc + 0.4, Y0 - 0.6, Y0, T + 2.2, T + 2.4, 'stoneL', ch=0.02)
    zE = T + 9.66
    for prof, c in ((C.STRING, 'stoneL'),):
        C.band(k, [(zE + z - 4.3, p + 1.05) for z, p in prof], -W - 0.1, W + 0.1, c, yf=Y0)
    C.band(k, [(zE + 0.6 + z - 11.3, p + 0.9) for z, p in C.TOP], -W - 0.1, W + 0.1, 'stoneL', yf=Y0)
    k.rb(-6.0, 6.0, Y0 - 0.3, Y0, zE + 1.85, zE + 2.75, 'stoneL', ch=0.02)
    k.text('GALERIE DU PARC', 0.6, 0.0, Y0 - 0.304, zE + 2.0, 'giltD', face='y-', font='serif', maxw=10.5)
    # the attic with the clock and urns
    za = zE + 1.6 + 1.2
    k.rb(-W + 0.4, W - 0.4, Y0 - 0.4, Y1, za, TOPZ - 0.004, 'stoneL', ch=0.04)
    k.lathe([(0.0, 0.0), (1.2, 0.0), (1.28, 0.08), (1.2, 0.16), (0.0, 0.16)], 'gilt', seg=20, x=0.0, y=Y0 - 0.4, z=za + 2.0, rot=(90, 0, 0))
    k.cylr(0.0, Y0 - 0.565, za + 2.0, 1.05, 0.008, 'ivory', seg=20, rot=(90, 0, 0), ink=False)
    tk = []
    for i in range(12):
        a = i / 12 * 2 * math.pi
        sa, ca = math.sin(a), math.cos(a)
        w = 0.035 if i % 3 else 0.06
        tk.append([(sa * 0.76 - ca * w, Y0 - 0.578, za + 2.0 + ca * 0.76 + sa * w), (sa * 0.76 + ca * w, Y0 - 0.578, za + 2.0 + ca * 0.76 - sa * w),
                   (sa * 0.96 + ca * w, Y0 - 0.578, za + 2.0 + ca * 0.96 - sa * w), (sa * 0.96 - ca * w, Y0 - 0.578, za + 2.0 + ca * 0.96 + sa * w)])
    k.polys(tk, 'ink', (0, -1, 0))
    k.tube([(0.0, Y0 - 0.59, za + 2.0), (0.42, Y0 - 0.59, za + 2.55)], 0.03, 'ink', seg=4, ink=False)
    k.tube([(0.0, Y0 - 0.595, za + 2.0), (-0.66, Y0 - 0.595, za + 1.85)], 0.022, 'ink', seg=4, ink=False)
    for x in (-W + 0.9, W - 0.9):
        k.lathe([(0.0, 0.0), (0.34, 0.0), (0.34, 0.14), (0.2, 0.22), (0.16, 0.42), (0.44, 0.9), (0.46, 1.3), (0.3, 1.66), (0.18, 1.74), (0.24, 1.86),
                 (0.08, 1.96), (0.12, 2.1), (0.0, 2.24)], lambda i: 'stoneL' if i < 3 else 'bronzeV', seg=8, x=x, y=Y0 + 0.4, z=TOPZ + 0.3, ink=False)
    k.rb(-W + 0.3, W - 0.3, Y0 - 0.5, Y1, TOPZ, TOPZ + 0.3, 'stoneL', ch=0.04)
    # inside the arch: the coffered soffit, the glazed screen with its doors
    for i in range(9):
        a0, a1 = math.pi * i / 9, math.pi * (i + 1) / 9
        r = OW - 0.01
        k.polys([[(math.cos(a0) * r, Y0 + 0.15, SP + math.sin(a0) * r), (math.cos(a1) * r, Y0 + 0.15, SP + math.sin(a1) * r),
                  (math.cos(a1) * r, Y1 - 0.4, SP + math.sin(a1) * r), (math.cos(a0) * r, Y1 - 0.4, SP + math.sin(a0) * r)]],
                'stoneM' if i % 2 else 'stoneD', (0, 0, -1))
    ys = 4.05
    k.rb(-OW + 0.01, OW - 0.01, ys, ys + 0.04, T + 0.003, SP, 'glassD', ch=0.0, ink=False)
    fan = [(math.cos(math.pi * i / 12) * OW, SP + math.sin(math.pi * i / 12) * OW) for i in range(13)]
    N.side_poly(k, fan, ys, ys + 0.04, 'glassD', ink=False)
    for i in range(1, 6):
        a = math.pi * i / 6
        k.tube([(0.0, ys - 0.03, SP), (math.cos(a) * OW, ys - 0.03, SP + math.sin(a) * OW)], 0.025, 'iron', seg=4, ink=False)
    for x in (-1.32, 0.0, 1.32):
        k.rb(x - 0.05, x + 0.05, ys - 0.066, ys - 0.003, T, SP, 'iron', ch=0.008, ink=False)
    k.rb(-OW, OW, ys - 0.06, ys, SP - 0.06, SP + 0.04, 'iron', ch=0.008, ink=False)
    k.rb(-OW, OW, ys - 0.06, ys, T + 3.2, T + 3.28, 'iron', ch=0.008, ink=False)
    for x in (-0.65, 0.65):
        k.tube([(x, ys - 0.1, T + 1.0), (x, ys - 0.14, T + 1.05), (x, ys - 0.14, T + 1.9), (x, ys - 0.1, T + 1.95)], 0.02, 'gilt', seg=6, ink=False)
    k.col(-W, -OW, Y0, Y1, T, TOPZ)
    k.col(OW, W, Y0, Y1, T, TOPZ)
    k.col(-OW, OW, ys - 0.1, Y1, T, TOPZ)
    # the barrel vault behind: walls with arcades, iron ribs, glazing, purlins, the ridge lantern
    VL = 24.0
    for s in (-1, 1):
        k.push(s * W, 0, 0)
        k.rb(*sorted((0.0, s * 0.8)), Y1, Y1 + VL, 0.0, 15.0, 'stoneL', ch=0.05, ink=False)
        k.pop()
    zs = 15.0
    for j in range(5):
        y = Y1 + 0.6 + j * (VL - 1.2) / 4
        arc = [(math.cos(math.pi * i / 12) * (W - 0.3), y, zs + math.sin(math.pi * i / 12) * (W - 0.3) * 0.9) for i in range(13)]
        N.sweep_rings(k, arc, lambda t, r=(0.1 if j % 2 == 0 else 0.06): r, lambda z: 'iron', n=5, ink=j == 0)
    quads = []
    for i in range(12):
        a0, a1 = math.pi * i / 12, math.pi * (i + 1) / 12
        r = W - 0.34
        quads.append([(math.cos(a0) * r, Y1 + 0.6, zs + math.sin(a0) * r * 0.9), (math.cos(a1) * r, Y1 + 0.6, zs + math.sin(a1) * r * 0.9),
                      (math.cos(a1) * r, Y1 + VL - 0.6, zs + math.sin(a1) * r * 0.9), (math.cos(a0) * r, Y1 + VL - 0.6, zs + math.sin(a0) * r * 0.9)])
    k.polys(quads, 'glassW', (0, 0, 1))
    for i in (2, 4, 6, 8, 10):
        a = math.pi * i / 12
        r = W - 0.26
        k.tube([(math.cos(a) * r, Y1 + 0.6, zs + math.sin(a) * r * 0.9), (math.cos(a) * r, Y1 + VL - 0.6, zs + math.sin(a) * r * 0.9)], 0.04, 'iron', seg=5,
               ink=False)
    k.rb(-0.9, 0.9, Y1 + 1.0, Y1 + VL - 1.0, zs + (W - 0.3) * 0.9 - 0.2, zs + (W - 0.3) * 0.9 + 0.9, 'glassW', ch=0.1, ink=True)
    k.lathe([(0.0, 0.0), (1.2, 0.0), (1.2, 0.3), (0.0, 0.3)], 'ironL', seg=4, x=0.0, y=Y1 + VL / 2, z=zs + (W - 0.3) * 0.9 + 0.7, sx=1.0, sy=VL / 2.4 - 0.4)
    k.finish('Landmark_Galleria', ao=ao)


# ================================================================ props
def terrace(k, ao):
    """the raised café terrace (12 x 5, 1.2 m): a rusticated retaining wall with its coping, iron railings on stone
    posts along both long sides, stone piers with bronze urns at the ends, a flight down at each end, two café tables
    (one under its parasol), a potted bay tree"""
    k.begin()
    rnd = random.Random(11)
    T = 1.2
    L, D = 3.8, 2.4
    k.rb(-L, L, -D, D, 0.0, T - 0.08, 'stoneM', ch=0.02)
    k.rb(-L, L, -D - 0.05, D + 0.05, T - 0.08, T, 'stoneL', ch=0.03)
    k.wcol(-L, L, -D, D, 0.0, T)
    for face in (-1, 1):
        k.push(0, 0, 0 if face < 0 else 180)
        C.band(k, [(0.0, 0.08), (0.24, 0.08), (0.28, 0.04)] + [(0.28 + 0.26 * i + d, p) for i in range(1, 3) for d, p in ((-0.03, 0.04), (0.0, 0.01), (0.03, 0.04))]
               + [(T - 0.08, 0.04)], -L, L, C.RUSTCOL, yf=-D)
        k.pop()
    for s in (-1, 1):
        k.push(s * (L + 1.1), 0, 90 if s > 0 else -90)
        X.stairs(k, -1.6, 1.6, -1.1, 1.1, T, 7, 'stoneL', 'stoneM', sides=False, wcol=False)
        for x in (-1.75, 1.75):
            k.prism([(-1.1, 0.0), (1.1, 0.0), (1.1, T + 0.1), (0.9, T + 0.1), (-1.1, 0.3)], x - 0.15, x + 0.15, 'stoneL')
        k.pop()
        # the steps' walkable boxes in the piece's frame (wcol takes no turn): step i runs 2.2 / 7 m in from the foot
        # (seven risers of 0.17 m: at most two in a robot's half-metre nav cell)
        for i in range(7):
            ya, yb = -1.1 + 2.2 * i / 7, -1.1 + 2.2 * (i + 1) / 7
            xa, xb = sorted((s * (L + 1.1 - ya), s * (L + 1.1 - yb)))
            k.wcol(xa, xb, -1.6, 1.6, 0.0, T * (i + 1) / 7)
        # the cheek walls' collision (they stand at 1.6 - 1.9 m either side of the flight), stepped down their slope
        for (ya, yb) in ((-1.1, -0.37), (-0.37, 0.37), (0.37, 1.1)):
            xa, xb = sorted((s * (L + 1.1 - ya), s * (L + 1.1 - yb)))
            hz = min(T + 0.1, 0.3 + (T - 0.2) * ((ya + yb) / 2 + 1.1) / 2.0)
            for (y0, y1) in ((-1.9, -1.6), (1.6, 1.9)):
                k.col(xa, xb, y0, y1, 0.0, hz)
    for y in (-D + 0.15, D - 0.15):
        iron_rail(k, (-L + 0.45, y), (L - 0.45, y), T)
        k.col(-L, L, *sorted((y - 0.2, y + 0.2)), T, T + 0.95)
    for s in (-1, 1):
        for (y0, y1) in ((-D + 0.15, -1.62), (1.62, D - 0.15)):
            k.rb(*sorted((s * (L - 0.42), s * (L + 0.03))), *sorted((y0, y1)), T, T + 0.86, 'stoneL', ch=0.03)
            k.col(*sorted((s * (L - 0.4), s * L)), *sorted((y0, y1)), T, T + 0.95)
    for x in (-1.7, 1.7):
        if x < 0:
            _parasol(k, rnd, x, 0.0, T, 'umbr', 'umbrS')
        _table(k, x, 0.0, T)
        for a in (0.4, 3.5):
            _chair(k, x + math.cos(a) * 0.72, math.sin(a) * 0.72, T, math.degrees(a) + 90)
        k.col(x - 0.7, x + 0.7, -0.7, 0.7, T, T + 0.85)
    k.finish('Terrace', ao=ao)


def _parasol(k, rnd, x, y, z0, ca, cb, r=1.25, h=2.55):
    """a café parasol through its table's top: the pole, the canopy in gores (alternate cloth colours), the scalloped
    valance, the ribs, the finial"""
    k.cylr(x, y, z0 + 0.74, 0.025, h - 0.74, 'wood', seg=8, ink=False)
    n = 8
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        c = ca if i % 2 == 0 else cb
        am = (a0 + a1) / 2
        pts = [(x, y, z0 + h + 0.12), (x + math.cos(a0) * r, y + math.sin(a0) * r, z0 + h - 0.32), (x + math.cos(am) * r * 0.97, y + math.sin(am) * r * 0.97,
                                                                                                    z0 + h - 0.3),
               (x + math.cos(a1) * r, y + math.sin(a1) * r, z0 + h - 0.32)]
        k.polys([pts[:3], [pts[0], pts[2], pts[3]]], c, (0, 0, 1))
        k.polys([[(x + math.cos(a0) * r, y + math.sin(a0) * r, z0 + h - 0.32), (x + math.cos(a1) * r, y + math.sin(a1) * r, z0 + h - 0.32),
                  (x + math.cos(a1) * r, y + math.sin(a1) * r, z0 + h - 0.48), (x + math.cos(am) * r, y + math.sin(am) * r, z0 + h - 0.42),
                  (x + math.cos(a0) * r, y + math.sin(a0) * r, z0 + h - 0.48)]], cb if c == ca else ca, (math.cos(am), math.sin(am), 0))
        k.tube([(x, y, z0 + h - 0.55), (x + math.cos(a0) * r * 0.55, y + math.sin(a0) * r * 0.55, z0 + h - 0.12)], 0.008, 'iron', seg=4, ink=False)
    k.lathe([(0.0, 0.0), (0.06, 0.02), (0.04, 0.08), (0.0, 0.14)], 'gilt', seg=8, x=x, y=y, z=z0 + h + 0.1, ink=False)


def _table(k, x, y, z0, r=0.36, top='marble'):
    """a bistro table: a cast-iron tripod base, the column, a round marble top with its brass edge"""
    k.lathe([(0.0, 0.0), (0.2, 0.0), (0.2, 0.03), (0.06, 0.08), (0.04, 0.6), (0.07, 0.68), (0.0, 0.7)], 'iron', seg=10, x=x, y=y, z=z0)
    k.lathe([(0.0, 0.0), (r, 0.0), (r, 0.03), (0.0, 0.03)], top, seg=16, x=x, y=y, z=z0 + 0.7)
    k.lathe([(r - 0.005, 0.0), (r + 0.01, 0.015), (r - 0.005, 0.03)], 'gilt', seg=16, x=x, y=y, z=z0 + 0.7, ink=False, caps=False)
    k.lathe([(0.0, 0.0), (0.05, 0.0), (0.04, 0.12), (0.02, 0.14), (0.0, 0.145)], 'glassW', seg=6, x=x + 0.1, y=y - 0.05, z=z0 + 0.73, ink=False)


def _chair(k, x, y, z0, deg):
    """a rattan bistro chair: bent cane legs and frame, a woven seat (two-colour weave strips), a curved back"""
    k.push(x, y, deg, z=z0)
    for (a, b) in ((-0.2, -0.18), (0.2, -0.18)):
        k.tube([(a, b, 0.0), (a * 0.95, b, 0.45)], 0.014, 'wood', seg=5, ink=False)
    for a in (-0.18, 0.18):
        k.tube([(a, 0.18, 0.0), (a, 0.2, 0.45), (a * 0.9, 0.24, 0.85)], 0.014, 'wood', seg=5, ink=False)
    seat = []
    for i in range(4):
        xx = -0.2 + 0.4 * (2 * i + 0.5) / 8
        seat.append([(xx, -0.2, 0.459), (xx + 0.05, -0.2, 0.459), (xx + 0.05, 0.2, 0.459), (xx, 0.2, 0.459)])
    k.rb(-0.21, 0.21, -0.21, 0.21, 0.43, 0.455, 'crate', ch=0.01, ink=True)
    k.polys(seat, 'linen', (0, 0, 1))
    back = [(math.cos(a) * 0.2, 0.2 + math.sin(a) * 0.05, z) for a, z in ((math.pi, 0.62), (math.pi / 2, 0.68), (0.0, 0.62))]
    k.tube(back, 0.016, 'wood', seg=5, ink=False)
    k.tube([(p[0], p[1], p[2] + 0.18) for p in back], 0.018, 'wood', seg=5, ink=False)
    k.polys([[(-0.14, 0.248, 0.64), (0.14, 0.248, 0.64), (0.14, 0.248, 0.82), (0.06, 0.248, 0.84), (-0.06, 0.248, 0.84), (-0.14, 0.248, 0.82)]], 'linen',
            (0, 1, 0))
    k.pop()


def cafes(k, ao):
    """Cafe_A: a parasol over a bistro table with three chairs and a menu easel (4 x 4)"""
    k.begin()
    rnd = random.Random(13)
    _parasol(k, rnd, 0.0, 0.0, 0.0, 'umbr', 'umbrS', r=1.4)
    _table(k, 0.0, 0.0, 0.0)
    for a in (0.2, 2.3, 4.3):
        _chair(k, math.cos(a) * 0.75, math.sin(a) * 0.75, 0.0, math.degrees(a) + 90)
    # the menu easel
    k.push(1.4, -1.3, 20)
    for xx in (-0.25, 0.25):
        k.tube([(xx, 0.0, 0.0), (xx * 0.8, 0.12, 1.15)], 0.016, 'wood', seg=5, ink=False)
    k.tube([(0.0, 0.5, 0.0), (0.0, 0.14, 1.1)], 0.016, 'wood', seg=5, ink=False)
    k.rbr(0.0, 0.06, 0.78, 0.48, 0.03, 0.62, 'menu', rot=(-6, 0, 0), ch=0.008)
    k.text('PLAT DU JOUR', 0.045, 0.0, 0.035, 0.95, 'ivory', face='y-', font='script', maxw=0.4)
    for j in range(4):
        k.rbr(-0.03 * (j % 2), 0.042, 0.84 - j * 0.07, 0.34 - 0.06 * (j % 2), 0.004, 0.018, 'linen', rot=(-6, 0, 0), ch=0.0, ink=False)
    k.pop()
    k.col(-0.8, 0.8, -0.8, 0.8, 0.0, 0.85)
    k.col(1.1, 1.7, -1.6, -1.0, 0.0, 1.1)
    k.finish('Cafe_A', ao=ao)


def planters(k, ao):
    """Planter_A: a square stone planter with a clipped box ball; _B: with a cone of three tiers; _C: a carved stone urn
    on a pedestal spilling geraniums (2 x 2)"""
    for i, kind in enumerate((0, 1)):
        k.begin()
        rnd = random.Random(17 + i)
        X.topiary_pot(k, rnd, 0.0, 0.0, 0.55, 0.85, 'stoneL', 'stoneM', ('leaf3', 'leaf', 'leaf2'), kind=kind)
        C.frame4(k, -0.4, 0.4, 0.25, 0.65, -0.551, 0.03, 0.012, 'stoneM')
        k.push(0, 0, 180)
        C.frame4(k, -0.4, 0.4, 0.25, 0.65, -0.551, 0.03, 0.012, 'stoneM')
        k.pop()
        k.col(-0.6, 0.6, -0.6, 0.6, 0.0, 1.4)
        k.finish('Planter_' + 'AB'[i], ao=ao)
    k.begin()
    rnd = random.Random(23)
    k.rb(-0.42, 0.42, -0.42, 0.42, 0.0, 0.5, 'stoneL', ch=0.03)
    k.rb(-0.48, 0.48, -0.48, 0.48, 0.5, 0.58, 'stoneM', ch=0.02)
    k.lathe([(0.0, 0.0), (0.2, 0.0), (0.16, 0.1), (0.14, 0.2), (0.4, 0.42), (0.55, 0.62), (0.62, 0.76), (0.58, 0.8), (0.0, 0.8)],
            lambda i: 'stoneL' if i != 7 else 'soil', seg=16, z=0.58, rib=(16, 0.02))
    for i in range(4):
        a = i / 4 * 2 * math.pi
        UE.clump(k, rnd, (math.cos(a) * 0.42, math.sin(a) * 0.42, 1.45), 0.24, LEAF, lobes=2, n=8, flat=0.7, ink=i == 0)
        k.lathe([(0.0, 0.0), (0.06, 0.02), (0.07, 0.06), (0.0, 0.09)], 'bloom', seg=6, x=math.cos(a + 0.4) * 0.5, y=math.sin(a + 0.4) * 0.5, z=1.52, ink=False)
    UE.clump(k, rnd, (0.0, 0.0, 1.6), 0.3, LEAF, lobes=3, n=10, flat=0.7)
    for i in range(4):
        a = i / 4 * 2 * math.pi + 0.3
        k.tube([(math.cos(a) * 0.55, math.sin(a) * 0.55, 1.38), (math.cos(a) * 0.68, math.sin(a) * 0.68, 1.1), (math.cos(a) * 0.66, math.sin(a) * 0.66, 0.85)],
               0.05, 'leaf2', seg=5, ink=False, r1=0.02)
    k.col(-0.55, 0.55, -0.55, 0.55, 0.0, 1.4)
    k.finish('Planter_C', ao=ao)


def lamp(k, ao):
    """a candelabra lamp standard: the fluted base, the shaft, a cross arm with two lanterns and a third on top, the
    gilt finials"""
    k.begin()
    C.candelabra(k, 0.0, 0.0, 4.4, arms=2)
    for s in (-1, 1):
        k.tube([(0.0, 0.0, 3.6), (s * 0.22, 0.0, 3.72), (s * 0.4, 0.0, 3.84)], 0.012, 'iron', seg=4, ink=False)
    k.col(-0.25, 0.25, -0.25, 0.25, 0.0, 2.2)
    k.finish('Lamp', ao=ao)


def kiosks(k, ao):
    """Kiosk_Flower: a hexagonal flower kiosk (cast-iron posts, a zinc ogee roof with its finial, a striped valance, the
    counter, tiers of zinc buckets of flowers, a price slate); Kiosk_News: the advertising column (a fluted plinth,
    the drum wrapped in posters, the cornice, the domed cap and finial) with a newspaper rack (3 x 3)"""
    k.begin()
    rnd = random.Random(29)
    R = 1.15
    k.lathe([(0.0, 0.0), (R + 0.1, 0.0), (R + 0.1, 0.12), (0.0, 0.12)], 'granite', seg=6, a0=math.pi / 6)
    k.lathe([(0.0, 0.0), (R - 0.15, 0.0), (R - 0.15, 0.95), (R - 0.05, 1.0), (R - 0.05, 1.06), (0.0, 1.06)], lambda i: 'emerald' if i < 2 else 'wood',
            seg=6, z=0.12, a0=math.pi / 6)
    for i in range(6):
        a = i / 6 * 2 * math.pi + math.pi / 6
        x, y = math.cos(a) * R, math.sin(a) * R
        k.lathe([(0.0, 0.0), (0.06, 0.0), (0.045, 0.1), (0.035, 2.5), (0.05, 2.56), (0.0, 2.58)], 'emeraldD', seg=6, x=x, y=y, z=0.12, ink=False, a0=0.37 * i)
    k.lathe([(0.0, 0.0), (R + 0.3, 0.0), (R + 0.3, 0.08), (R + 0.1, 0.14), (0.9, 0.5), (0.55, 0.9), (0.4, 1.2), (0.12, 1.4), (0.08, 1.6), (0.0, 1.66)],
            lambda i: 'emeraldD' if i < 3 else 'slate', seg=6, z=2.7, a0=math.pi / 6)
    k.lathe([(0.0, 0.0), (0.06, 0.02), (0.08, 0.12), (0.03, 0.2), (0.0, 0.36)], 'gilt', seg=8, z=4.34, ink=False)
    for i in range(6):
        a0 = i / 6 * 2 * math.pi + math.pi / 6
        a1 = a0 + math.pi / 3
        seg = []
        for j in range(3):
            t0, t1 = j / 3, (j + 1) / 3
            pa = (math.cos(a0) * (R + 0.31) * (1 - t0) + math.cos(a1) * (R + 0.31) * t0, math.sin(a0) * (R + 0.31) * (1 - t0) + math.sin(a1) * (R + 0.31) * t0)
            pb = (math.cos(a0) * (R + 0.31) * (1 - t1) + math.cos(a1) * (R + 0.31) * t1, math.sin(a0) * (R + 0.31) * (1 - t1) + math.sin(a1) * (R + 0.31) * t1)
            nm = (math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 0)
            seg.append([(pa[0], pa[1], 2.7), (pb[0], pb[1], 2.7), (pb[0], pb[1], 2.42), ((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2, 2.5), (pa[0], pa[1], 2.42)])
        k.polys(seg, 'umbrS' if i % 2 else 'emerald', nm)
    for i in range(3):
        a = (i + 1) / 6 * 2 * math.pi + math.pi / 6 + math.pi / 6
        for t, (rr, zz) in enumerate(((R + 0.35, 0.12), (R + 0.05, 0.45))):
            x, y = math.cos(a) * rr, math.sin(a) * rr
            k.lathe([(0.0, 0.0), (0.13, 0.0), (0.16, 0.3), (0.15, 0.32), (0.0, 0.32)], 'steel', seg=8, x=x, y=y, z=zz, ink=False)
            c = rnd.choice(('bloom', 'bloomY', 'ivory', 'blush'))
            UE.clump(k, rnd, (x, y, zz + 0.45), 0.17, UE.leafcol(c, c, 'leaf2'), lobes=2, n=8, flat=0.8, ink=t == 0)
            k.tube([(x, y, zz + 0.25), (x, y, zz + 0.38)], 0.06, 'leaf2', seg=5, ink=False)
    k.rb(-0.3, 0.3, -R + 0.08, -R + 0.11, 1.3, 1.6, 'menu', ch=0.006)
    k.text('FLEURS', 0.07, 0.0, -R + 0.075, 1.4, 'ivory', face='y-', font='script')
    k.col(-R - 0.35, R + 0.35, -R - 0.35, R + 0.35, 0.0, 2.6)
    k.finish('Kiosk_Flower', ao=ao)
    k.begin()
    k.lathe([(0.0, 0.0), (0.72, 0.0), (0.72, 0.1), (0.62, 0.18), (0.6, 0.5), (0.66, 0.56), (0.0, 0.56)], 'emeraldD', seg=12, rib=(6, 0.04))
    k.lathe([(0.0, 0.0), (0.647, 0.0), (0.647, 2.3), (0.0, 2.3)], 'emerald', seg=6, z=0.56, a0=math.pi / 6)
    k.lathe([(0.0, 0.0), (0.62, 0.0), (0.7, 0.1), (0.72, 0.2), (0.62, 0.24), (0.58, 0.5), (0.48, 0.72), (0.28, 0.9), (0.1, 0.98), (0.0, 1.0)],
            lambda i: 'emeraldD', seg=12, z=2.86)
    k.lathe([(0.0, 0.0), (0.08, 0.0), (0.1, 0.12), (0.04, 0.2), (0.07, 0.28), (0.0, 0.4)], 'gilt', seg=8, z=3.86, ink=False)
    posters = (('burg', 'gilt', 'OPERA'), ('navy', 'ivory', 'BALLET'), ('cream', 'burg', 'CIRQUE'), ('emeraldD', 'gilt', 'SALON'), ('blush', 'navy', 'CONCERT'),
               ('ivory', 'emerald', 'MUSEE'))
    for i, (bg, fg, word) in enumerate(posters):
        a = i / 6 * 2 * math.pi
        k.push(math.cos(a) * 0.564, math.sin(a) * 0.564, math.degrees(a) + 90)
        k.rb(-0.25 - 0.004 * i, 0.25 + 0.003 * i, -0.012, 0.004, 0.75, 2.6, bg, ch=0.003, ink=False)
        X.drawing(k, [
            {'pts': X.circ(0.0, 2.0, 0.17, n=12), 'c': fg, 'hi': 'ivory', 'sh': 'ink'},
            {'pts': [(-0.18, 1.3), (0.18, 1.3), (0.1, 1.62), (-0.1, 1.62)], 'c': fg, 'sh': 'ink'},
            {'pts': [(-0.2, 2.42), (0.2, 2.42), (0.2, 2.46), (-0.2, 2.46)], 'c': fg, 'ink': False},
        ], -0.015)
        k.text(word, 0.09, 0.0, -0.016, 0.95, fg, face='y-', font='display', maxw=0.42)
        k.pop()
    # the newspaper rack beside it
    k.push(1.05, -0.78, -30)
    k.rb(-0.32, 0.32, -0.18, 0.18, 0.0, 0.08, 'iron', ch=0.01)
    for xx in (-0.3, 0.3):
        k.tube([(xx, 0.0, 0.08), (xx, 0.0, 1.2)], 0.018, 'iron', seg=6)
    for j in range(3):
        z = 0.4 + j * 0.3
        k.rbr(0.0, -0.05, z, 0.6, 0.012, 0.18, 'iron', rot=(-20, 0, 0), ch=0.003, ink=False)
        for q in range(2):
            k.rbr(-0.14 + q * 0.28, -0.08, z + 0.06, 0.22, 0.012, 0.22, ('ivory', 'paper', 'linen')[q + j % 2], rot=(-20, 0, 0), ch=0.0, ink=False)
    k.pop()
    k.col(-0.75, 0.75, -0.75, 0.75, 0.0, 2.6)
    k.col(0.55, 1.25, -0.95, -0.25, 0.0, 1.2)
    k.finish('Kiosk_News', ao=ao)


def cars(k, ao):
    """Car_A: a cream and black grand tourer; Car_B: a black limousine (2 x 5): the lofted body, the glasshouse, wheels,
    chrome, lights, mirrors, the door shut lines"""
    for name, c, seed in (('Car_A', 'carR', 31),):
        k.begin()
        C._car(k, 0.0, 0.0, c)
        for s in (-1, 1):
            k.rb(s * 0.86 - 0.05, s * 0.86 + 0.05, 0.42, 0.56, 0.86, 0.96, c, ch=0.015, ink=False)
            k.rb(s * 0.905 - 0.004, s * 0.905 + 0.004, -0.6, 0.6, 0.56, 0.6, 'chrome', ch=0.0, ink=False)
            for yy in (-0.62, 0.62):
                k.rb(s * 0.905 - 0.003, s * 0.905 + 0.003, yy - 0.006, yy + 0.006, 0.26, 0.86, 'ink', ch=0.0, ink=False)
            k.rb(s * 0.905 - 0.004, s * 0.905 + 0.004, 0.1, 0.3, 0.7, 0.73, 'chrome', ch=0.0, ink=False)
        k.lathe([(0.0, 0.0), (0.03, 0.0), (0.025, 0.06), (0.0, 0.08)], 'chrome', seg=8, x=0.0, y=2.1, z=0.83, ink=False)
        k.col(-0.95, 0.95, -2.35, 2.35, 0.0, 1.35)
        k.finish(name, ao=ao)


def bench(k, ao):
    """a park bench: cast-iron scrolled ends, timber slats on the seat and the curved back, an armrest each end"""
    k.begin()
    for x in (-0.85, 0.85):
        k.push(x, 0, 0)
        k.prism([(-0.25, 0.0), (-0.2, 0.0), (-0.16, 0.3), (0.12, 0.3), (0.18, 0.0), (0.24, 0.0), (0.2, 0.42), (0.26, 0.9), (0.22, 0.92), (0.14, 0.44),
                 (-0.16, 0.44), (-0.22, 0.6), (-0.26, 0.58), (-0.2, 0.4)], -0.03, 0.03, 'iron')
        k.pop()
    for i in range(4):
        y = -0.2 + i * 0.1
        k.rb(-1.0, 1.0, y, y + 0.08, 0.42, 0.46, 'wood', ch=0.01, ink=i == 0)
    for i in range(3):
        z = 0.56 + i * 0.12
        y = 0.18 + 0.03 * i
        k.rbr(0.0, y, z, 2.0, 0.03, 0.09, 'wood', rot=(-12, 0, 0), ch=0.008, ink=i == 0)
    k.col(-1.0, 1.0, -0.3, 0.3, 0.0, 0.9)
    k.finish('Bench', ao=ao)


def sculptures(k, ao):
    """Sculpture: a bronze wave (a twisting ribbon looping on itself) on a polished granite plinth with its plaque;
    Sculpture_B: a marble urn with garlands on a pedestal (2 x 2)"""
    k.begin()
    rnd = random.Random(41)
    k.rb(-0.7, 0.7, -0.7, 0.7, 0.0, 0.18, 'granite', ch=0.03)
    k.rb(-0.55, 0.55, -0.55, 0.55, 0.18, 1.1, 'granite', ch=0.03)
    k.rb(-0.62, 0.62, -0.62, 0.62, 1.1, 1.2, 'granite', ch=0.03)
    path = []
    for i in range(17):
        t = i / 16
        a = t * 2 * math.pi * 1.25
        path.append((math.cos(a) * 0.4 * (1 - 0.3 * t), math.sin(a) * 0.3, 1.25 + t * 1.6 + 0.25 * math.sin(a * 2)))
    N.sweep_rings(k, path, lambda t: 0.06 + 0.1 * math.sin(math.pi * t), lambda z: 'bronze', n=6, sy=2.2)
    k.rb(-0.25, 0.25, -0.56, -0.55, 0.6, 0.78, 'bronze', ch=0.004, ink=False)
    k.text('LA VAGUE', 0.06, 0.0, -0.563, 0.66, 'gilt', face='y-', font='serif', maxw=0.44)
    k.col(-0.7, 0.7, -0.7, 0.7, 0.0, 1.6)
    k.finish('Sculpture', ao=ao)
    k.begin()
    k.rb(-0.6, 0.6, -0.6, 0.6, 0.0, 0.2, 'stoneM', ch=0.03)
    k.lathe([(0.0, 0.0), (0.45, 0.0), (0.45, 0.1), (0.36, 0.16), (0.34, 1.0), (0.44, 1.08), (0.44, 1.18), (0.0, 1.18)], 'marble', seg=4, z=0.2, a0=math.pi / 4)
    k.lathe([(0.0, 0.0), (0.22, 0.0), (0.14, 0.1), (0.12, 0.22), (0.4, 0.5), (0.46, 0.75), (0.36, 1.0), (0.22, 1.08), (0.28, 1.14), (0.0, 1.2)],
            'marble', seg=16, z=1.38, rib=(16, 0.015))
    for i in range(4):
        a = i / 4 * 2 * math.pi
        pts = [(math.cos(a + d) * (0.47 - 0.05 * abs(d) * 3), math.sin(a + d) * (0.47 - 0.05 * abs(d) * 3), 2.0 - 0.18 * math.cos(d * 2.0)) for d in
               (-0.7, -0.35, 0.0, 0.35, 0.7)]
        k.tube(pts, 0.04, 'leaf2', seg=5, ink=False)
        k.lathe([(0.0, 0.0), (0.06, 0.0), (0.0, 0.1)], 'bloom', seg=6, x=pts[2][0], y=pts[2][1], z=pts[2][2] - 0.08, ink=False)
    k.col(-0.6, 0.6, -0.6, 0.6, 0.0, 1.5)
    k.finish('Sculpture_B', ao=ao)


def pavilion(k, ao):
    """the fashion pavilion (8 x 6): a cast-iron and glass showroom on a stone plinth: fluted iron columns, glazed
    bays with bronze frames, mannequins in the windows, the entablature with its name, the slate roof with a glass
    lantern dome and finial, an awning over the door"""
    k.begin()
    rnd = random.Random(43)
    L, D = 3.7, 2.7
    k.rb(-L - 0.2, L + 0.2, -D - 0.2, D + 0.2, 0.0, 0.3, 'granite', ch=0.03)
    # the showroom inside the glazing: the dark back wall of the fitting rooms, a marble floor, rails of clothes
    k.rb(-L + 1.0, L - 1.0, -D + 1.0, D - 1.0, 0.31, 3.4, 'navyD', ch=0.0, ink=False)
    k.rb(-L + 0.05, L - 0.05, -D + 0.05, D - 0.05, 0.306, 0.32, 'marble', ch=0.0, ink=False)
    for (xr, c1, c2) in ((-2.0, 'burg', 'ivory'), (1.6, 'emerald', 'blush')):
        k.tube([(xr - 0.6, -D + 0.7, 0.32), (xr - 0.6, -D + 0.7, 1.75), (xr + 0.6, -D + 0.7, 1.75), (xr + 0.6, -D + 0.7, 0.32)], 0.02, 'gilt', seg=4,
               ink=False)
        for j in range(5):
            x = xr - 0.45 + j * 0.22
            k.hull([(x - 0.08, -D + 0.6, 1.7), (x + 0.08, -D + 0.6, 1.7), (x - 0.08, -D + 0.8, 1.7), (x + 0.08, -D + 0.8, 1.7), (x - 0.11, -D + 0.58, 0.95),
                    (x + 0.11, -D + 0.58, 0.95), (x - 0.11, -D + 0.82, 0.95), (x + 0.11, -D + 0.82, 0.95)], c1 if j % 2 else c2, ink=False)
    cols = []
    for i in range(5):
        x = -L + 2 * L * i / 4
        cols += [(x, -D), (x, D)]
    for (x, y) in cols:
        k.lathe([(0.0, 0.0), (0.12, 0.0), (0.12, 0.08), (0.07, 0.14), (0.07, 2.8), (0.14, 3.0), (0.0, 3.1)], 'emeraldD', seg=6, x=x, y=y, z=0.3, ink=False)
    for face in (-1, 1):
        for i in range(4):
            xa, xb = -L + 2 * L * i / 4 + 0.14, -L + 2 * L * (i + 1) / 4 - 0.14
            yy = face * D
            k.push(0, yy, 0 if face < 0 else 180)
            C.frame4(k, xa if face < 0 else -xb, xb if face < 0 else -xa, 0.5, 3.2, 0.0 - EMB, 0.035, 0.03, 'bronze')
            k.rb(xa if face < 0 else -xb, xb if face < 0 else -xa, -0.03, 0.0, 1.9, 1.94, 'bronze', ch=0.004, ink=False)
            k.pop()
    # the upper lights glazed over the open display; the two end walls closed, a dark glazed panel in a bronze frame
    k.rb(-L + 0.1, L - 0.1, -D + 0.02, D - 0.02, 1.94, 3.2, 'glassW', ch=0.0, ink=False)
    for sx in (-1, 1):
        k.rb(sx * L - 0.06 if sx > 0 else -L - 0.0, sx * L + 0.0 if sx > 0 else -L + 0.06, -D + 0.08, D - 0.08, 0.32, 3.4, 'emeraldD', ch=0.0, ink=False)
        xo = sx * (L + 0.004)
        k.rb(min(xo, xo + sx * 0.02), max(xo, xo + sx * 0.02), -D + 0.5, D - 0.5, 0.6, 3.0, 'glassD', ch=0.0, ink=False)
        for (y0, y1, z0, z1) in ((-D + 0.42, D - 0.42, 0.52, 0.6), (-D + 0.42, D - 0.42, 3.0, 3.08), (-D + 0.42, -D + 0.5, 0.6, 3.0), (D - 0.5, D - 0.42, 0.6, 3.0)):
            k.rb(min(xo, xo + sx * 0.035), max(xo, xo + sx * 0.035), y0, y1, z0, z1, 'bronze', ch=0.0, ink=False)
    for (x, c) in ((-2.75, 'burg'), (2.75, 'navy')):
        k.push(x, -D + 0.4, 0)
        k.lathe([(0.0, 0.0), (0.18, 0.0), (0.18, 0.03), (0.02, 0.05), (0.02, 0.9), (0.0, 0.92)], 'gilt', seg=8, z=0.3)
        k.lathe([(0.0, 0.0), (0.3, 0.02), (0.14, 0.6), (0.2, 0.95), (0.12, 1.08), (0.0, 1.13)], c, seg=8, z=0.95, sy=0.6)
        k.lathe([(0.0, 0.0), (0.06, 0.02), (0.1, 0.1), (0.08, 0.2), (0.0, 0.24)], 'ivory', seg=8, z=2.1)
        k.pop()
    # the door with its awning on the south face
    k.push(0.95, -D, 0)
    k.rb(-0.48, 0.48, -0.043, -0.006, 0.303, 2.597, 'glass', ch=0.0, ink=False)
    C.frame4(k, -0.45, 0.45, 0.35, 2.55, -0.04, 0.05, 0.03, 'bronze')
    k.tube([(0.2, -0.08, 1.2), (0.2, -0.12, 1.22), (0.2, -0.12, 1.7), (0.2, -0.08, 1.72)], 0.015, 'gilt', seg=5, ink=False)
    X.awning(k, -0.75, 0.75, 0.0, 2.95, 0.8, 0.3, 'navy', 'ivory', stripes=6, arms='bronze')
    k.pop()
    # entablature, name, roof, lantern
    k.rb(-L - 0.15, L + 0.15, -D - 0.15, D + 0.15, 3.4, 3.9, 'emeraldD', ch=0.03)
    k.text('MAISON NOIRE', 0.36, 0.0, -(D + 0.16), 3.48, 'gilt', face='y-', font='display', maxw=5.5)
    k.lathe([(0.0, 0.0), (1.0, 0.0), (1.0, 0.1), (0.0, 0.1)], 'emeraldD', seg=4, z=3.9, a0=math.pi / 4, sx=(L + 0.3) / 0.707, sy=(D + 0.3) / 0.707)
    k.lathe([(0.0, 0.0), (1.0, 0.0), (0.42, 1.0), (0.0, 1.0)], 'slate', seg=4, z=4.0, a0=math.pi / 4, sx=(L + 0.25) / 0.707 / 1.0, sy=(D + 0.25) / 0.707)
    k.lathe([(0.0, 0.0), (1.0, 0.0), (1.0, 0.6), (0.85, 0.72), (0.0, 0.72)], 'glassW', seg=8, z=5.0, sx=1.0, sy=1.0)
    k.lathe([(0.0, 0.0), (1.08, 0.0), (1.02, 0.4), (0.7, 0.85), (0.3, 1.05), (0.0, 1.1)], 'emeraldD', seg=8, z=5.72, rib=(8, 0.05))
    k.lathe([(0.0, 0.0), (0.08, 0.0), (0.12, 0.2), (0.04, 0.3), (0.07, 0.42), (0.0, 0.62)], 'gilt', seg=8, z=6.82, ink=False)
    for i in range(8):
        a = i / 8 * 2 * math.pi
        k.tube([(math.cos(a) * 1.0, math.sin(a) * 1.0, 5.004), (math.cos(a) * 1.0, math.sin(a) * 1.0, 5.6)], 0.025, 'emeraldD', seg=5, ink=False)
    k.col(-L - 0.2, L + 0.2, -D - 0.2, D + 0.2, 0.0, 3.9)
    k.finish('Pavilion', ao=ao)


def hedges(k, ao):
    """a box hedge (4 x 1) clipped square on a granite kerb, with a little gap of light at its foot"""
    k.begin()
    rnd = random.Random(47)
    k.rb(-2.0, 2.0, -0.45, 0.45, 0.0, 0.18, 'granite', ch=0.03)
    k.rb(-1.92, 1.92, -0.38, 0.38, 0.18, 0.2, 'soil', ch=0.005, ink=False)
    pts = []
    for i in range(9):
        x = -1.85 + 3.7 * i / 8
        for (y, z) in ((-0.36, 0.2), (0.36, 0.2), (-0.38, 0.72), (0.38, 0.72), (-0.3, 0.82), (0.3, 0.82)):
            pts.append((x + rnd.uniform(-0.03, 0.03), y + rnd.uniform(-0.02, 0.02), z + rnd.uniform(-0.03, 0.03)))
    UE.hull(k, pts, LEAF)
    for i in range(5):
        UE.clump(k, rnd, (-1.6 + i * 0.8, rnd.uniform(-0.1, 0.1), 0.86), 0.2, LEAF, lobes=2, n=8, flat=0.5, ink=False)
    k.col(-2.0, 2.0, -0.45, 0.45, 0.0, 0.95)
    k.finish('Hedge', ao=ao)


def plane_tree(k, ao, name, seed, h, r, lean, limbs):
    """a London plane in its cast-iron grate: the mottled trunk, limbs forking to lobed crowns; the grate flush with
    the paving (a square frame, two rings and the radial bars)"""
    k.begin()
    rnd = random.Random(seed)
    k.rb(-0.72, 0.72, -0.72, 0.72, -0.035, 0.014, 'iron', ch=0.008, ink=False)
    bars = []
    for (r0, r1) in ((0.42, 0.5), (0.6, 0.66)):
        for i in range(20):
            a0, a1 = 2 * math.pi * i / 20, 2 * math.pi * (i + 1) / 20
            bars.append([(math.cos(a0) * r0, math.sin(a0) * r0, 0.0175), (math.cos(a1) * r0, math.sin(a1) * r0, 0.0175),
                         (math.cos(a1) * r1, math.sin(a1) * r1, 0.0175), (math.cos(a0) * r1, math.sin(a0) * r1, 0.0175)])
    for i in range(16):
        a = i / 16 * 2 * math.pi
        ca, sa = math.cos(a), math.sin(a)
        bars.append([(ca * 0.5 - sa * 0.012, sa * 0.5 + ca * 0.012, 0.0175), (ca * 0.6 - sa * 0.012, sa * 0.6 + ca * 0.012, 0.0175),
                     (ca * 0.6 + sa * 0.012, sa * 0.6 - ca * 0.012, 0.0175), (ca * 0.5 + sa * 0.012, sa * 0.5 - ca * 0.012, 0.0175)])
    k.polys(bars, 'ironL', (0, 0, 1))
    # the trunk (crooked, a root flare), limbs forking off it with a twig each, a lobed crown at every limb end and one
    # on top; the outer crowns carry the ink line, the inner ones none
    tr, fx, fy, fz = 0.17, lean[0], lean[1], h * 0.5
    mid = (lean[0] * 0.4 + rnd.uniform(-0.08, 0.08), lean[1] * 0.4 + rnd.uniform(-0.08, 0.08), h * 0.26)
    k.tube([(0.0, 0.0, -0.05), mid, (fx, fy, fz)], tr, 'trunk', seg=7, r1=tr * 0.62)
    fl = []
    for i in range(12):
        a = i / 12 * 2 * math.pi + rnd.uniform(-0.1, 0.1)
        fl.append((math.cos(a) * tr * (2.2 if i % 2 else 1.7), math.sin(a) * tr * (2.2 if i % 2 else 1.7), -0.02))
        fl.append((math.cos(a + 0.2) * tr * 1.1, math.sin(a + 0.2) * tr * 1.1, tr * (2.4 if i % 3 else 1.6)))
    UE.hull(k, fl, lambda f: 'trunk' if f.normal.z > 0.3 else 'stoneD')
    a0 = rnd.uniform(0, 2 * math.pi)
    for i in range(limbs):
        a = a0 + (i + rnd.uniform(-0.2, 0.2)) / limbs * 2 * math.pi
        e = (fx + math.cos(a) * r * rnd.uniform(0.55, 0.75), fy + math.sin(a) * r * rnd.uniform(0.55, 0.75), fz + h * rnd.uniform(0.18, 0.34))
        el = ((fx + e[0]) / 2 + rnd.uniform(-0.2, 0.2), (fy + e[1]) / 2 + rnd.uniform(-0.2, 0.2), (fz + e[2]) / 2 + rnd.uniform(-0.1, 0.25))
        k.tube([(fx, fy, fz - 0.15), el, e], tr * 0.6, 'trunk', seg=5, r1=tr * 0.28, ink=False)
        N.leafy(k, rnd, (e[0], e[1], e[2] + r * 0.15), r * rnd.uniform(0.42, 0.52), ('leaf3', 'leaf', 'leaf2'), lobes=3, n=9, ink=i % 2 == 0)
    N.leafy(k, rnd, (fx, fy, fz + h * 0.42), r * 0.5, ('leaf3', 'leaf', 'leaf2'), lobes=4, n=10)
    k.col(-0.3, 0.3, -0.3, 0.3, 0.0, 2.6)
    k.finish(name, ao=ao)


def parterre(k, ao):
    """a flower parterre (6 x 3): a granite kerb round a lawn, clipped box edging along both long sides, rows of tulips
    between, a clipped yew ball at each end"""
    k.begin()
    rnd = random.Random(53)
    L, D = 2.85, 1.35
    k.prism([(-D, 0.0), (-D, 0.16), (-D + 0.06, 0.2), (D - 0.06, 0.2), (D, 0.16), (D, 0.0)], -L, L, 'granite')
    k.rb(-L + 0.14, L - 0.14, -D + 0.14, D - 0.14, 0.2, 0.24, 'leaf3', ch=0.0, ink=False)
    for sy in (-1, 1):
        pts = []
        for i in range(10):
            x = -L + 0.3 + (2 * L - 0.6) * i / 9
            for (y, z) in ((0.0, 0.24), (0.3, 0.24), (0.02, 0.55), (0.28, 0.55), (0.06, 0.62), (0.24, 0.62)):
                pts.append((x + rnd.uniform(-0.02, 0.02), sy * (D - 0.2 - y) + rnd.uniform(-0.015, 0.015), z + rnd.uniform(-0.02, 0.02)))
        UE.hull(k, pts, LEAF)
    for j, c in enumerate(('bloom', 'bloomY', 'bloom')):
        y = -0.45 + 0.45 * j
        for i in range(5):
            x = -L + 0.95 + (2 * L - 1.9) * i / 4 + rnd.uniform(-0.05, 0.05)
            UE.clump(k, rnd, (x, y, 0.36), 0.13, UE.leafcol(c, c, 'leaf'), lobes=1, n=7, flat=0.7, ink=False)
    for sx in (-1, 1):
        k.lathe([(0.0, 0.0), (0.12, 0.0), (0.1, 0.12), (0.0, 0.14)], 'trunk', seg=8, x=sx * (L - 0.45), z=0.24, ink=False)
        UE.clump(k, rnd, (sx * (L - 0.45), 0.0, 0.85), 0.42, LEAF, lobes=2, n=10, flat=0.95, ink=False)
    k.col(-L, L, -D, D, 0.0, 0.6)
    k.finish('Parterre', ao=ao)


def inlays(k, ao):
    """the paving inlays: a compass rose of granite and marble in a bronze ring (10 x 10) and a square of granite with
    a diagonal chequer (6 x 6), on a bed of paving 2.5 cm proud of the square (walked over); each colour its own
    layer 3 mm over the last"""
    k.begin()
    k.lathe([(0.0, 0.0), (4.62, 0.0), (4.63, 0.014), (4.61, 0.022), (0.0, 0.022)], 'paveA', seg=28, z=0.0, ink=False)
    Z = 0.026
    annulus(k, 3.84, 4.3, Z, 'marbleV', seg=28)
    annulus(k, 4.3, 4.6, Z + 0.003, 'granite', seg=28)
    annulus(k, 3.72, 3.84, Z + 0.006, 'bronze', seg=28)
    lv = {}
    for i in range(16):
        a = i / 16 * 2 * math.pi
        kind = 2 if i % 4 == 0 else 1 if i % 2 == 0 else 0
        R, w = ((1.6, 0.22), (2.5, 0.32), (3.6, 0.42))[kind]
        tip = (math.cos(a) * R, math.sin(a) * R)
        l = (math.cos(a + math.pi / 2) * w, math.sin(a + math.pi / 2) * w)
        base = (math.cos(a) * w * 1.1, math.sin(a) * w * 1.1)
        dark, light = (('paveB', 'stoneL'), ('stoneD', 'marble'), ('granite', 'paveB'))[kind]
        zd, zl = Z + 0.009 + kind * 0.006, Z + 0.012 + kind * 0.006
        lv.setdefault((dark, zd), []).append([(0.0, 0.0, zd), (base[0] + l[0], base[1] + l[1], zd), (tip[0], tip[1], zd)])
        lv.setdefault((light, zl), []).append([(0.0, 0.0, zl), (tip[0], tip[1], zl), (base[0] - l[0], base[1] - l[1], zl)])
    for (c, z), q in lv.items():
        k.polys(q, c, (0, 0, 1))
    annulus(k, 0.0, 0.32, Z + 0.03, 'bronze', seg=16)
    annulus(k, 0.32, 0.4, Z + 0.027, 'granite', seg=16)
    k.finish('Paving_Rose', ao=ao)
    k.begin()
    S = 2.9
    k.rb(-S - 0.02, S + 0.02, -S - 0.02, S + 0.02, -0.01, 0.022, 'paveA', ch=0.008, ink=False)
    k.polys([[(-S, -S, Z), (S, -S, Z), (S, -S + 0.3, Z), (-S, -S + 0.3, Z)], [(-S, S - 0.3, Z), (S, S - 0.3, Z), (S, S, Z), (-S, S, Z)],
             [(-S, -S + 0.3, Z), (-S + 0.3, -S + 0.3, Z), (-S + 0.3, S - 0.3, Z), (-S, S - 0.3, Z)],
             [(S - 0.3, -S + 0.3, Z), (S, -S + 0.3, Z), (S, S - 0.3, Z), (S - 0.3, S - 0.3, Z)]], 'granite', (0, 0, 1))
    q, d = [], []
    n = 6
    st = (2 * S - 0.6) / n
    for i in range(n):
        for j in range(n):
            x0, y0 = -S + 0.3 + i * st, -S + 0.3 + j * st
            cx, cy = x0 + st / 2, y0 + st / 2
            zz = Z + (0.003 if (i + j) % 2 else 0.006)
            dia = [(cx, y0 + 0.03, zz), (x0 + st - 0.03, cy, zz), (cx, y0 + st - 0.03, zz), (x0 + 0.03, cy, zz)]
            (q if (i + j) % 2 else d).append(dia)
    k.polys(q, 'marble', (0, 0, 1))
    k.polys(d, 'stoneD', (0, 0, 1))
    k.finish('Paving_Square', ao=ao)


def build(k, ao):
    fountain(k, ao)
    galleria(k, ao)
    terrace(k, ao)
    cafes(k, ao)
    planters(k, ao)
    lamp(k, ao)
    kiosks(k, ao)
    cars(k, ao)
    bench(k, ao)
    sculptures(k, ao)
    pavilion(k, ao)
    hedges(k, ao)
    plane_tree(k, ao, 'Tree_A', 61, 6.8, 2.6, (0.15, 0.1), 4)
    plane_tree(k, ao, 'Tree_B', 62, 7.6, 3.0, (-0.25, 0.2), 4)
    plane_tree(k, ao, 'Tree_C', 63, 5.9, 2.3, (0.1, -0.3), 3)
    parterre(k, ao)
    inlays(k, ao)
