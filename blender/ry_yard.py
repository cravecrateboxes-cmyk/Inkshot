"""kit-railyard: the yard's furniture (see ry_base.py).

Stack20_A / _B / _C [6, 3], Stack40_A / _B [12, 3]: container stacks on the terminal pad (two and three high, the
upper boxes a little off true, one with its doors standing open). Portal / Portal_S [1, 1]: a catenary
portal over three tracks (its origin at the north mast, the headspan girder 16 m south to the second mast;
registration arms, insulators, droppers; S also carries a colour-light signal over each track). MastFoot: the second
mast's foundation (no collision: the portal collides). Mast [2, 2]: a 20 m floodlight tower (lattice legs, the
caged ladder, a railed platform, eight lamps facing the yard, unlit by day). Cabinet_A / _B: lineside location
cases. Drums [2, 2], CableDrums [2, 2], Sleepers [3, 2], RailStack [6, 2], Wheelsets [4, 2], Pallets [2, 2]: cover
props. Signal: a colour-light signal on its post. YardSign: a speed board. Clutter_A / _B: loose floor bits (no
collision). Pad_A / _B [4, 4]: terminal hardstanding slabs (no collision). DockL / DockM / DockR [4, 4]: the goods
dock (1.1 m, walkable; steps up at the west end, a ramp at the east end). Office [6, 3]: the yard office cabin."""
import math
import random

from ry_base import *  # noqa: F401,F403
import ry_base as B
import mx_lib as X

CH = B.CONT_H


# ---------------------------------------------------------------- container stacks
BOXES = {
    'b': ('contB', 'locoB', 'NORDLINE', 'NDLU 482193 4'), 'o': ('contO', 'signR', 'OKAPI', 'OKPU 207715 0'),
    'g': ('contG', 'grassD', 'TERRAMAR', 'TMRU 556019 8'), 'm': ('contM', 'wagRD', 'MERIDIAN', 'MRDU 331024 7'),
    'w': ('contW', 'concD', 'POLARIS', 'PLRU 118502 3'), 'r': ('wagR', 'wagRD', 'TRANSRAIL', 'TRLU 640218 2'),
}


def stack(pal, ao, name, L, boxes, seed, open_low=False):
    m = new(pal)
    rnd = random.Random(seed)
    z = 0.004 if L > 8 else 0.0   # 40 ft stacks stand on 4 mm dunnage: their tops never share a plane with a 20 ft's
    for i, k in enumerate(boxes):
        c, lo, w, n = BOXES[k]
        # the upper boxes sit a little askew, but never past the stack's ends (the next stack stands 6 cm away); the
        # 40 ft stacks' upper boxes ride a few mm higher than the 20 ft ones' so neighbouring castings never meet
        dx = 0.0 if i == 0 else rnd.uniform(-0.01, 0.01)
        dy = 0.0 if i == 0 else rnd.uniform(-0.05, 0.05)
        deg = 0.0 if i == 0 else rnd.uniform(-0.15, 0.15)
        with at(m, dx, dy, z + (0.0 if i == 0 else 0.004 * i + (0.006 if L > 8 else 0.0)), deg=deg + (180 if (seed + i) % 2 else 0)):
            B.container(m, L, c, lo, w, n, seed=seed * 10 + i, open_door=open_low and i == 0)
        z += CH
    make(name, m, ao, cols=[cb(-L / 2, -1.22, 0.0, L / 2, 1.22, z)])


# ---------------------------------------------------------------- catenary portal
SPAN = 16.0


def lattice_mast(m, x, y, h, c='galv', w=0.36):
    """a square lattice mast: four angle legs tapering a little, zig-zag bracing on each face, a base plate"""
    t = 0.04
    for sx in (-1, 1):
        for sy in (-1, 1):
            rod(m, (x + sx * w / 2, y + sy * w / 2, 0.15), (x + sx * w * 0.38, y + sy * w * 0.38, h), 0.028, c, seg=4, ink=True)
    n = int(h / 1.25)
    for k in range(n):
        z0, z1 = 0.3 + k * (h - 0.4) / n, 0.3 + (k + 1) * (h - 0.4) / n
        f0, f1 = 1 - 0.24 * z0 / h, 1 - 0.24 * z1 / h
        for (ax, ay, bx_, by_) in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
            if k % 2:
                rod(m, (x + ax * w / 2 * f0, y + ay * w / 2 * f0, z0), (x + bx_ * w / 2 * f1, y + by_ * w / 2 * f1, z1), 0.009, c, seg=3, ink=False)
            else:
                rod(m, (x + bx_ * w / 2 * f0, y + by_ * w / 2 * f0, z0), (x + ax * w / 2 * f1, y + ay * w / 2 * f1, z1), 0.015, c, seg=3, ink=False)
    bb(m, x - w * 0.8, x + w * 0.8, y - w * 0.8, y + w * 0.8, 0.0, 0.18, 'conc', ink=False, ch=0.03)
    bb(m, x - w * 0.62, x + w * 0.62, y - w * 0.62, y + w * 0.62, 0.18, 0.21, 'steelD', ink=False, ch=0.006)
    for sx in (-1, 1):
        for sy in (-1, 1):
            X.ccyl(m, x + sx * w * 0.5, y + sy * w * 0.5, 0.2, 0.02, 0.05, 'steelD', ch=0.005, seg=6, ink=False)


def insulator(m, a, b, sheds=5):
    """a string of porcelain sheds from a to b"""
    a, b = Vector(a), Vector(b)
    for i in range(sheds):
        p = a.lerp(b, (i + 0.5) / sheds)
        d = (b - a).normalized()
        q = Vector((0, 0, 1)).rotation_difference(d)
        old = m.parent
        m.parent = old @ Matrix.Translation(p) @ q.to_matrix().to_4x4()
        m.cy((0, 0, -0.02), 0.06, 0.06, 0.04, 'brickB', seg=6, hull='none')
        m.parent = old
    rod(m, tuple(a), tuple(b), 0.012, 'steelD', seg=4, ink=False)


def portal(pal, ao, name, signals=False):
    m = new(pal)
    H = 7.6
    for y in (0.0, -SPAN):
        lattice_mast(m, 0.0, y, H)
    # the headspan: a lattice girder between the mast heads
    for (zz, r) in ((H - 0.05, 0.035), (H - 0.85, 0.035)):
        for sx in (-1, 1):
            rod(m, (sx * 0.2, 0.1, zz), (sx * 0.2, -SPAN - 0.1, zz), r, 'galv', seg=4, ink=True)
    n = 9
    for k in range(n):
        y0, y1 = -k * SPAN / n, -(k + 1) * SPAN / n
        for sx in (-1, 1):
            rod(m, (sx * 0.2, y0, H - 0.85 if k % 2 else H - 0.05), (sx * 0.2, y1, H - 0.05 if k % 2 else H - 0.85), 0.009 if k % 2 else 0.015, 'galv', seg=3, ink=False)
        rod(m, (-0.2, y0, H - 0.05), (0.2, y0, H - 0.05), 0.01, 'galv', seg=3, ink=False)
    # over each track: a drop tube from the girder, the registration arm out to the contact wire
    for yt in (-3.0, -8.0, -13.0):
        rod(m, (0.0, yt, H - 0.85), (0.0, yt, 6.75), 0.025, 'galv', seg=6, ink=False)
        insulator(m, (0.0, yt, 6.75), (0.0, yt, 6.25), sheds=4)
        rod(m, (0.0, yt, 6.25), (0.0, yt, 5.75), 0.022, 'galv', seg=6, ink=False)
        X.tube(m, [(0.0, yt, 5.78), (0.0, yt + 0.6, 5.6), (0.0, yt + 0.15, 5.52)], 0.012, 'steel', seg=4, ink=False)
        if signals:
            with at(m, 0.35, yt, H - 1.4, deg=-90):
                bb(m, -0.32, 0.32, -0.03, 0.03, -0.75, 0.25, 'black', ch=0.02)
                for (zz, c) in ((0.05, 'signR'), (-0.25, 'hazY'), (-0.55, 'signG')):
                    with at(m, 0.0, -0.03, zz, rx=90):
                        X.ccyl(m, 0.0, 0.0, 0.0, 0.1, 0.012, c, ch=0.003, seg=12, ink=False)
                        X.hullp(m, [(math.cos(a) * 0.13, math.sin(a) * 0.13, z) for a in [i / 8 * math.pi for i in range(9)] for z in (0.0, 0.18 if a > 0.01 and a < 3.13 else 0.0)], 'black', ink=False)
                bb(m, -0.12, 0.12, -0.02, 0.02, 0.25, 0.85, 'galv', ink=False)
                bb(m, -0.2, 0.2, -0.035, -0.03, -0.72, -0.62, 'paper', ink=False)
    # the masts' earth wires and number plates
    for y in (0.0, -SPAN):
        with at(m, 0.0, y - 0.19, 2.2):
            bb(m, -0.12, 0.12, -0.01, 0.0, -0.08, 0.08, 'paper', ink=False)
            txt(m, 'YD %s' % ('14' if y == 0 else '15'), 0.06, 0.0, -0.014, -0.03, 'ink', font='display')
    make(name, m, ao, cols=[cb(-0.32, -0.32, 0.0, 0.32, 0.32, H), cb(-0.32, -SPAN - 0.32, 0.0, 0.32, -SPAN + 0.32, H)])


def mast_foot(pal, ao):
    m = new(pal)
    rnd = random.Random(5)
    bb(m, -0.42, 0.42, -0.42, 0.42, -0.02, 0.03, 'concD', ink=False, ch=0.02)
    for _ in range(3):
        B.tuft(m, rnd, rnd.uniform(-0.45, 0.45), rnd.uniform(-0.45, 0.45), 0.0, 0.22)
    make('MastFoot', m, ao)


# ---------------------------------------------------------------- floodlight mast
def flood_mast(pal, ao):
    m = new(pal)
    H = 20.0
    w0, w1 = 1.3, 0.5
    for sx in (-1, 1):
        for sy in (-1, 1):
            rod(m, (sx * w0 / 2, sy * w0 / 2, 0.3), (sx * w1 / 2, sy * w1 / 2, H), 0.05, 'galv', seg=6, ink=True)
    n = 5
    for k in range(n):
        z0, z1 = 0.4 + k * (H - 0.6) / n, 0.4 + (k + 1) * (H - 0.6) / n
        f0 = w0 + (w1 - w0) * z0 / H
        f1 = w0 + (w1 - w0) * z1 / H
        for (ax, ay, bx_, by_) in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
            a, b = (ax, ay, z0, f0), (bx_, by_, z1, f1)
            if k % 2:
                a, b = (bx_, by_, z0, f0), (ax, ay, z1, f1)
            rod(m, (a[0] * a[3] / 2, a[1] * a[3] / 2, a[2]), (b[0] * b[3] / 2, b[1] * b[3] / 2, b[2]), 0.018, 'galv', seg=4, ink=False)
    for sx in (-1, 1):
        for sy in (-1, 1):
            bb(m, sx * w0 / 2 - 0.25, sx * w0 / 2 + 0.25, sy * w0 / 2 - 0.25, sy * w0 / 2 + 0.25, 0.0, 0.35, 'conc', ink=False, ch=0.04)
    # the caged ladder on the south face
    y = -0.12
    for k in range(int(H / 0.35)):
        z = 0.5 + k * 0.35
        if z > H - 0.8:
            break
        f = w0 + (w1 - w0) * z / H
        rod(m, (-0.2, -f / 2 - 0.25, z), (0.2, -f / 2 - 0.25, z), 0.012, 'galv', seg=3, ink=False)
    for sx in (-1, 1):
        rod(m, (sx * 0.2, -w0 / 2 - 0.25, 0.4), (sx * 0.2, -w1 / 2 - 0.25, H - 0.8), 0.016, 'galv', seg=4, ink=False)
    for k in range(3):
        z = 3.0 + k * 5.5
        f = w0 + (w1 - w0) * z / H
        X.tube(m, [(-0.22, -f / 2 - 0.25, z), (-0.35, -f / 2 - 0.55, z), (0.0, -f / 2 - 0.72, z), (0.35, -f / 2 - 0.55, z), (0.22, -f / 2 - 0.25, z)], 0.012, 'galv', seg=4, ink=False)
    for sx in (-1, 0, 1):
        rod(m, (sx * 0.35 * (1 if sx else 0), -w0 / 2 - 0.55 - (0.17 if sx == 0 else 0.0), 3.0), (sx * 0.35 * (1 if sx else 0), -w1 / 2 - 0.55 - (0.17 if sx == 0 else 0.0), H - 2.0), 0.01, 'galv', seg=3, ink=False)
    # the platform with its railing, the lamp frame and eight lamps facing south (the yard)
    bb(m, -1.0, 1.0, -1.0, 1.0, H - 0.1, H, 'galv', ch=0.02)
    for k in range(10):
        uq(m, -0.95 + k * 0.2, -0.85 + k * 0.2, -0.95, 0.95, H + 0.003, 'steelD')
    for (a, b) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
        rod(m, (a[0] * 0.98, a[1] * 0.98, H + 1.0), (b[0] * 0.98, b[1] * 0.98, H + 1.0), 0.022, 'hazY', seg=5, ink=False)
        rod(m, (a[0] * 0.98, a[1] * 0.98, H + 0.5), (b[0] * 0.98, b[1] * 0.98, H + 0.5), 0.016, 'hazY', seg=5, ink=False)
        rod(m, (a[0] * 0.95, a[1] * 0.95, H), (a[0] * 0.95, a[1] * 0.95, H + 1.0), 0.02, 'hazY', seg=5, ink=False)
    for zz in (H + 1.5, H + 2.4):
        rod(m, (-0.95, -0.85, zz), (0.95, -0.85, zz), 0.035, 'galv', seg=6, ink=False)
    for sx in (-1, 1):
        rod(m, (sx * 0.95, -0.85, H), (sx * 0.95, -0.85, H + 2.6), 0.03, 'galv', seg=6, ink=False)
    for row, zz in enumerate((H + 1.5, H + 2.4)):
        for k in range(3):
            x = -0.6 + k * 0.6
            with at(m, x, -0.95, zz, rx=-18):
                bb(m, -0.2, 0.2, -0.16, 0.08, -0.17, 0.17, 'steelD', ch=0.03)
                bb(m, -0.17, 0.17, -0.165, -0.155, -0.14, 0.14, 'glass', ink=False, ch=0.004)
                for j in range(3):
                    uq(m, -0.16, 0.16, 0.08 - j * 0.06, 0.1 - j * 0.06, 0.174, 'black')
    # the switch cabinet at the foot
    with at(m, 0.0, -1.1, 0.0):
        bb(m, -0.4, 0.4, -0.2, 0.2, 0.0, 1.3, 'galv', ch=0.03)
        flat_y(m, -0.36, -0.01, -0.203, 0.08, 1.22, 'galv')
        flat_y(m, 0.01, 0.36, -0.203, 0.08, 1.22, 'galv')
        bb(m, -0.06, -0.03, -0.23, -0.2, 0.6, 0.75, 'black', ink=False)
        with at(m, 0.18, -0.205, 0.95):
            A = X.art('ink', 0.05)
            A.form([(0.0, 1.0), (1.0, -0.8), (-1.0, -0.8)], 'hazY', lo='contO')
            A.form([(0.1, 0.55), (-0.2, -0.05), (0.05, -0.05), (-0.1, -0.6), (0.25, 0.05), (0.0, 0.05)], 'black')
            X.draw_art(m, A, 0.0, 0.0, 0.0, 0.1)
    make('Mast', m, ao, cols=[cb(-0.9, -0.9, 0.0, 0.9, 0.9, 3.0), cb(-0.45, -1.3, 0.0, 0.45, -0.9, 1.3)])


# ---------------------------------------------------------------- lineside props
def cabinet(pal, ao, kind):
    m = new(pal)
    rnd = random.Random(61 if kind == 'A' else 62)
    w = 0.9 if kind == 'A' else 1.5
    bb(m, -w / 2 - 0.1, w / 2 + 0.1, -0.4, 0.4, 0.0, 0.3, 'conc', ch=0.03)
    bb(m, -w / 2, w / 2, -0.3, 0.3, 0.3, 1.75, 'galv', ch=0.025)
    X.hullp(m, [(sx * (w / 2 + 0.05), sy * 0.36, 1.75) for sx in (-1, 1) for sy in (-1, 1)] + [(sx * (w / 2 + 0.05), 0.0, 1.86) for sx in (-1, 1)], 'galv')
    nd = 1 if kind == 'A' else 2
    for i in range(nd):
        x0 = -w / 2 + 0.04 + i * (w - 0.08) / nd
        x1 = x0 + (w - 0.08) / nd - 0.02
        flat_y(m, x0, x1, -0.303, 0.36, 1.68, 'galv')
        B.pframe(m, x0 + 0.004, x1 - 0.004, 0.364, 1.676, -0.307, 'steel', w=0.014)
        bb(m, x1 - 0.08, x1 - 0.05, -0.33, -0.3, 0.95, 1.15, 'black', ink=False, ch=0.004)
        UK.grille(UK.PMX(m), x0 + 0.08, x1 - 0.12, 1.4, 1.6, -0.305, -1, 'steelD', slat=0.012, pitch=0.035)
    with at(m, -w / 2 + 0.25, -0.31, 1.05):
        bb(m, -0.13, 0.13, -0.006, 0.0, -0.08, 0.08, 'paper', ink=False)
        txt(m, 'LOC %d' % (114 if kind == 'A' else 207), 0.045, 0.0, -0.010, -0.02, 'ink', font='display')
    # a cable trough running away from it, its concrete lids
    for k in range(2 if kind == 'A' else 3):
        bb(m, w / 2 + 0.05 + k * 0.62, w / 2 + 0.65 + k * 0.62, -0.18, 0.18, 0.0, 0.14, 'concD', ink=False, ch=0.015)
    for _ in range(3):
        B.tuft(m, rnd, rnd.uniform(-w / 2, w / 2), rnd.choice((-1, 1)) * 0.45, 0.0, 0.25)
    make('Cabinet_' + kind, m, ao, cols=[cb(-w / 2 - 0.1, -0.4, 0.0, w / 2 + 0.1, 0.4, 1.86)])


def drums(pal, ao):
    m = new(pal)
    bb(m, -0.95, 0.95, -0.95, 0.95, 0.0, 0.12, 'galv', ch=0.02)
    bb(m, -0.9, 0.9, -0.9, 0.9, 0.06, 0.124, 'grime', ink=False, ch=0.004)
    cols = ('signR', 'locoB', 'signG', 'signR')
    for i, (x, y) in enumerate(((-0.45, -0.45), (0.45, -0.42), (-0.42, 0.45), (0.46, 0.46))):
        UH.drum(K(m), x, y, 0.12, 0.29, 0.88, cols[i], 'steelD', lid='steelD', label='paper' if i % 2 else None)
    UH.drum_lying(K(m), 0.0, -1.3, 0.0, 0.29, 0.88, 15, 'black', 'steelD', label='hazY') if hasattr(UH, 'drum_lying') else None
    make('Drums', m, ao, cols=[cb(-0.95, -0.95, 0.0, 0.95, 0.95, 1.0)])


def cable_drums(pal, ao):
    m = new(pal)

    def reel(x, y, z, r, w, axis, cable):
        with at(m, x, y, z, rx=90 if axis == 'y' else 0, ry=90 if axis == 'x' else 0):
            for s in (-1, 1):
                m.cy((0, 0, s * w / 2 - (0.06 if s > 0 else 0.0)), r, r, 0.06, 'woodP', seg=16, hull='full')
                for k in range(5):
                    a = k / 5 * 2 * math.pi
                    with at(m, 0.0, 0.0, s * (w / 2 + (0.004 if s > 0 else 0.064)), deg=math.degrees(a)):
                        flat_z(m, -0.025, 0.025, 0.14, r - 0.04, 0.0, 'timberL', face=s)
                disc(m, 0.0, 0.0, s * (w / 2 + (0.007 if s > 0 else 0.067)), 0.1, 'steelD', seg=8) if s > 0 else None
            m.cy((0, 0, -w / 2 + 0.06), r * 0.72, r * 0.72, w - 0.12, cable, seg=14, hull='none')
            for k in range(4):
                m.cy((0, 0, -w / 2 + 0.1 + k * (w - 0.2) / 4), r * 0.735, r * 0.735, 0.02, 'tankK', seg=14, hull='none')
    reel(-0.35, 0.0, 0.72, 0.72, 0.7, 'x', 'tankK')
    with at(m, 0.55, 0.45, 0.0, deg=90):
        reel(0.0, 0.0, 0.45, 0.45, 0.5, 'x', 'signR')
    X.tube(m, [(0.55, 0.05, 0.62), (0.7, -0.4, 0.2), (0.6, -0.8, 0.02), (0.1, -0.9, 0.02)], 0.022, 'tankK', seg=6, ink=False)
    for (x, y) in ((-0.35, -0.8), (-0.35, 0.8)):
        X.hullp(m, [(x + dx, y + dy, z) for dx in (-0.15, 0.15) for dy in (-0.07, 0.07) for z in (0.0, 0.0)] + [(x + dx, y, 0.14) for dx in (-0.15, 0.15)], 'timber', ink=False)
    make('CableDrums', m, ao, cols=[cb(-0.75, -0.42, 0.0, 0.05, 0.42, 1.44), cb(0.05, 0.15, 0.0, 0.95, 0.75, 0.9)])


def sleepers(pal, ao):
    m = new(pal)
    rnd = random.Random(71)
    for layer in range(4):
        z = layer * 0.15
        if layer % 2 == 0:
            for k in range(6):
                if layer == 2 and k > 3:
                    continue
                y = -0.8 + k * 0.32
                with at(m, rnd.uniform(-0.05, 0.05), y, z, deg=rnd.uniform(-2, 2)):
                    bb(m, -1.3, 1.3, -0.12, 0.12, 0.0, 0.14, 'timber' if (k + layer) % 3 else 'timberD', ink=False, ch=0.016)
                    flat_x(m, 1.304, -0.1, 0.1, 0.02, 0.12, 'timberL', face=1)
                    flat_x(m, -1.304, -0.1, 0.1, 0.02, 0.12, 'timberL', face=-1)
        else:
            for x in (-1.1, 0.0, 1.1):
                with at(m, x, 0.0, z, deg=rnd.uniform(-2, 2)):
                    bb(m, -0.12, 0.12, -0.95, 0.95, 0.0, 0.14, 'timberD', ink=False, ch=0.016)
    # two fallen off the end, weeds round the foot
    with at(m, 1.5, -0.3, 0.0, deg=58):
        bb(m, -1.0, 1.0, -0.12, 0.12, 0.0, 0.13, 'timber', ink=False, ch=0.016)
    for _ in range(5):
        B.tuft(m, rnd, rnd.uniform(-1.4, 1.4), rnd.choice((-1, 1)) * rnd.uniform(0.9, 1.0), 0.0, 0.3)
    m2 = m
    make('Sleepers', m2, ao, cols=[cb(-1.35, -0.95, 0.0, 1.35, 0.95, 0.75)])


def rail_stack(pal, ao):
    m = new(pal)
    rnd = random.Random(81)
    for x in (-2.2, 0.0, 2.2):
        for layer in range(3):
            with at(m, x, 0.0, layer * 0.3):
                bb(m, -0.12, 0.12, -0.9, 0.9, 0.0, 0.12, 'timberD', ink=False, ch=0.012)
    for layer in range(3):
        for k in range(5 - layer):
            y = -0.6 + k * 0.3 + layer * 0.15
            with at(m, rnd.uniform(-0.1, 0.1), y, 0.12 + layer * 0.3 - 0.17 + 0.0):
                B.rail(m, -2.9, 2.9, 0.0, 0.17, c='rustD' if k % 2 else 'rust', head='rust')
    make('RailStack', m, ao, cols=[cb(-2.9, -0.9, 0.0, 2.9, 0.9, 0.95)])


def wheelsets(pal, ao):
    m = new(pal)
    # a short length of track on sleepers, three wheelsets standing on it, a fourth lying on its side
    for x in (-1.6, -0.8, 0.0, 0.8, 1.6):
        bb(m, x - 0.12, x + 0.12, -0.9, 0.9, 0.0, 0.12, 'timber', ink=False, ch=0.012)
    for sy in (-1, 1):
        B.rail(m, -1.95, 1.95, sy * B.GAUGE / 2, 0.12)
    for x in (-0.8, 0.8):
        for sy in (-1, 1):
            with at(m, x, sy * (B.GAUGE / 2 + 0.0), 0.12 + 0.17 + B.WHEEL_R, rx=-90 * sy):
                m.cy((0, 0, -0.065), B.WHEEL_R, B.WHEEL_R, 0.13, 'steelD', seg=14, hull='full')
                m.cy((0, 0, -0.095), B.WHEEL_R + 0.03, B.WHEEL_R + 0.03, 0.03, 'steelD', seg=14, hull='none')
                disc(m, 0.0, 0.0, 0.068, B.WHEEL_R - 0.03, 'rust', seg=14)
                disc(m, 0.0, 0.0, 0.072, B.WHEEL_R * 0.55, 'steelD', seg=12)
                m.cy((0, 0, 0.06), 0.13, 0.13, 0.14, 'steel', seg=8, hull='none')
        rod(m, (x, -0.9, 0.12 + 0.17 + B.WHEEL_R), (x, 0.9, 0.12 + 0.17 + B.WHEEL_R), 0.08, 'steel', seg=10)
        txt(m, 'W%d' % (17 + int(x * 2)), 0.08, x, -0.75, 0.75, 'paper', font='display', face='y-')
    make('Wheelsets', m, ao, cols=[cb(-1.95, -1.0, 0.0, 1.95, 1.0, 1.25)])


def pallets(pal, ao):
    m = new(pal)
    rnd = random.Random(91)

    def pallet(x, y, z, deg=0.0):
        with at(m, x, y, z, deg=deg):
            for k in range(5):
                yy = -0.5 + 0.03 + k * 0.235
                bb(m, -0.6, 0.6, yy - 0.05, yy + 0.05, 0.12, 0.144, 'woodP', ink=False, ch=0.004)
            for yy in (-0.45, 0.0, 0.45):
                bb(m, -0.6, 0.6, yy - 0.05, yy + 0.05, 0.0, 0.022, 'woodP', ink=False, ch=0.004)
                for xx in (-0.52, 0.0, 0.52):
                    bb(m, xx - 0.07, xx + 0.07, yy - 0.05, yy + 0.05, 0.022, 0.12, 'timberL', ink=False, ch=0.006)
    pallet(0.0, -0.4, 0.0)
    pallet(0.05, -0.38, 0.145, deg=3)
    # shrink-wrapped sacks on the upper pallet
    for (x, y, z) in ((-0.3, -0.62, 0.29), (0.3, -0.62, 0.29), (-0.3, -0.2, 0.29), (0.3, -0.2, 0.29), (-0.25, -0.4, 0.5), (0.3, -0.42, 0.52)):
        X.soft_hull(m, [(x + sx * 0.27, y + sy * 0.18, z + dz) for sx in (-1, 1) for sy in (-1, 1) for dz in (0.0, 0.19)], 'contW', bulge=0.12, ink=False)
    txt(m, 'BALLAST BINDER 25KG', 0.03, 0.0, -0.81, 0.4, 'locoB', font='cond', face='y-', maxw=0.5)
    # a single pallet leaning on them, a second stack of empty pallets
    pallet(0.0, 0.62, 0.0)
    pallet(0.0, 0.6, 0.145, deg=-4)
    pallet(0.03, 0.63, 0.29, deg=2)
    make('Pallets', m, ao, cols=[cb(-0.62, -0.92, 0.0, 0.62, 1.12, 0.8)])


def signal(pal, ao):
    m = new(pal)
    bb(m, -0.3, 0.3, -0.3, 0.3, 0.0, 0.2, 'conc', ch=0.03)
    rod(m, (0.0, 0.0, 0.2), (0.0, 0.0, 4.2), 0.08, 'galv', seg=10)
    # the head: a black backboard with a white rim, three hooded aspects, the route indicator
    with at(m, 0.0, -0.1, 3.2):
        X.hullp(m, [(sx * 0.42 * (0.85 if abs(z) > 0.5 else 1.0), y, z) for sx in (-1, 1) for y in (-0.03, 0.02) for z in (-0.65, -0.5, 0.5, 0.65)], 'black')
        X.hullp(m, [(sx * 0.44 * (0.85 if abs(z) > 0.52 else 1.0), -0.034, z) for sx in (-1, 1) for z in (-0.68, -0.52, 0.52, 0.68)], 'paper', ink=False)
        X.hullp(m, [(sx * 0.4 * (0.85 if abs(z) > 0.48 else 1.0), -0.039, z) for sx in (-1, 1) for z in (-0.62, -0.48, 0.48, 0.62)], 'black', ink=False)
        for (z, c) in ((0.32, 'signR'), (0.0, 'hazY'), (-0.32, 'signG')):
            with at(m, 0.0, -0.045, z, rx=90):
                X.ccyl(m, 0.0, 0.0, 0.004, 0.1, 0.012, c, ch=0.003, seg=12, ink=False)
                pts = [(math.cos(a) * 0.125, math.sin(a) * 0.125, 0.0) for a in [i / 6 * math.pi for i in range(7)]]
                X.hullp(m, pts + [(p[0], p[1] * 0.9 + 0.0, 0.2) for p in pts], 'black', ink=False)
        bb(m, -0.2, 0.2, 0.02, 0.35, -0.3, 0.3, 'black')
    # the ladder and its landing, the plate, the signal post telephone
    for sx in (-1, 1):
        rod(m, (sx * 0.2, 0.15, 0.2), (sx * 0.2, 0.15, 2.5), 0.02, 'galv', seg=4, ink=False)
    for k in range(7):
        rod(m, (-0.2, 0.15, 0.45 + k * 0.3), (0.2, 0.15, 0.45 + k * 0.3), 0.012, 'galv', seg=3, ink=False)
    bb(m, -0.4, 0.4, 0.0, 0.5, 2.5, 2.55, 'galv', ink=False)
    with at(m, 0.0, -0.09, 2.1):
        bb(m, -0.15, 0.15, -0.006, 0.0, -0.1, 0.1, 'paper', ink=False)
        txt(m, 'YD 31', 0.07, 0.0, -0.010, -0.05, 'ink', font='display')
    with at(m, 0.0, -0.1, 1.2):
        bb(m, -0.15, 0.15, -0.12, 0.0, -0.22, 0.22, 'paper', ch=0.02)
        bb(m, -0.13, 0.13, -0.124, -0.118, -0.2, 0.05, 'signG', ink=False)
        txt(m, 'TEL', 0.05, 0.0, -0.126, 0.1, 'ink', font='display')
    make('Signal', m, ao, cols=[cb(-0.3, -0.3, 0.0, 0.3, 0.3, 4.2)])


def yard_sign(pal, ao):
    m = new(pal)
    for sx in (-1, 1):
        rod(m, (sx * 0.45, 0.0, 0.0), (sx * 0.45, 0.0, 2.2), 0.04, 'galv', seg=8)
    with at(m, 0.0, -0.05, 1.3):
        bb(m, -0.62, 0.62, -0.02, 0.0, 0.0, 0.85, 'paper', ink=False, ch=0.004)
        X.frame(m, -0.62, 0.62, 0.0, 0.85, -0.02, -1, 'locoB', w=0.035, d=0.012)
        A = X.art('ink', 0.035)
        A.form(UK.circ(0.0, 0.0, 1.0, n=20), 'signR', lo='wagRD')
        A.form(UK.circ(0.0, 0.0, 0.78, n=20), 'paper', ol=False)
        A.word('10', 0.0, 0.0, 0.85, 'ink', font='display')
        X.draw_art(m, A, -0.3, 0.42, -0.021, 0.26)
        txt(m, 'YARD', 0.14, 0.3, -0.03, 0.5, 'locoB', font='display')
        txt(m, 'SPEED', 0.1, 0.3, -0.03, 0.33, 'locoB', font='display')
        txt(m, 'SOUND HORN', 0.05, 0.3, -0.03, 0.12, 'ink', font='cond', maxw=0.5)
    make('YardSign', m, ao, cols=[cb(-0.62, -0.1, 0.0, 0.62, 0.1, 2.2)])


def clutter(pal, ao, kind):
    """loose bits on the floor (no collision): rail chairs and clips, a fishplate, a wheel chock, a cone, weeds"""
    m = new(pal)
    rnd = random.Random(101 if kind == 'A' else 102)
    if kind == 'A':
        for _ in range(3):
            x, y = rnd.uniform(-0.35, 0.35), rnd.uniform(-0.35, 0.35)
            with at(m, x, y, 0.0, deg=rnd.uniform(0, 360)):
                bb(m, -0.12, 0.12, -0.08, 0.08, 0.0, 0.03, 'rustD', ink=False, ch=0.006)
                bb(m, -0.04, 0.04, -0.06, 0.06, 0.03, 0.09, 'rustD', ink=False, ch=0.006)
        with at(m, 0.2, -0.25, 0.0, deg=30):
            bb(m, -0.3, 0.3, -0.02, 0.02, 0.0, 0.1, 'steelD', ink=False, ch=0.004)
        X.ccyl(m, -0.25, 0.25, 0.0, 0.17, 0.03, 'signR', ch=0.006, seg=4)
        X.ccyl(m, -0.25, 0.25, 0.03, 0.12, 0.42, 'contO', ch=0.004, seg=10, r_top=0.025)
        UH.band(K(m), -0.25, 0.25, 0.2, 0.0, 0.078, 0.07, 'paper', seg=10)
    else:
        with at(m, 0.0, 0.0, 0.0, deg=20):
            X.hullp(m, [(-0.18, -0.12, 0.0), (0.18, -0.12, 0.0), (-0.18, 0.12, 0.0), (0.18, 0.12, 0.0), (-0.18, -0.12, 0.05), (-0.18, 0.12, 0.05), (0.1, -0.12, 0.16), (0.1, 0.12, 0.16)], 'hazY', ink=False)
            X.tube(m, [(-0.16, 0.0, 0.05), (-0.3, 0.0, 0.2), (-0.38, 0.0, 0.25)], 0.012, 'steelD', seg=4, ink=False)
        for _ in range(4):
            B.tuft(m, rnd, rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), 0.0, rnd.uniform(0.2, 0.4))
        for _ in range(3):
            B.blob(m, rnd, rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), 0.0, 0.07, 0.05, 0.05, 'ballastL')
    make('Clutter_' + kind, m, ao)


def pad(pal, ao, kind):
    """a 4 m bay of terminal hardstanding: four slabs with sawn joints, tyre marks, an oil stain, a bay number"""
    m = new(pal)
    rnd = random.Random(111 if kind == 'A' else 112)
    for (x0, x1) in ((-2.0, 0.0), (0.0, 2.0)):
        for (y0, y1) in ((-2.0, 0.0), (0.0, 2.0)):
            c = rnd.choice(('conc', 'conc', 'concD'))
            uq(m, x0 + 0.015, x1 - 0.015, y0 + 0.015, y1 - 0.015, 0.012, c)
    uq(m, -2.0, 2.0, -2.0, 2.0, 0.008, 'grime')
    for _ in range(2):
        cx, cy = rnd.uniform(-1.4, 1.4), rnd.uniform(-1.4, 1.4)
        poly(m, [(cx + math.cos(a) * 0.4 * (1 + 0.25 * math.sin(a * 3 + cx)), cy + math.sin(a) * 0.3 * (1 + 0.2 * math.cos(a * 2)), 0.015) for a in [i / 12 * 2 * math.pi for i in range(12)]], 'grime', (0, 0, 1))
    for sy in (-1, 1):
        uq(m, -2.0, 2.0, sy * 0.85 - 0.12, sy * 0.85 + 0.12, 0.019, 'concD')
    if kind == 'A':
        uq(m, -1.95, -1.82, -1.95, 1.95, 0.022, 'hazY')
        txt(m, 'B%d' % 12, 0.5, -1.0, 0.6, 0.025, 'hazY', font='display', face='up')
    make('Pad_' + kind, m, ao)


# ---------------------------------------------------------------- the goods dock
DOCK = 1.1


def dock(pal, ao, kind):
    """kind L: steps up at the west end; M: plain; R: a ramp at the east end. Brick faces, a concrete deck with a
    timber rubbing strip on the track side (-Y), edge paint"""
    m = new(pal)
    rnd = random.Random({'L': 121, 'M': 122, 'R': 123}[kind])
    x0, x1 = -2.0, 2.0
    if kind == 'L':
        x0 = 0.0
        cols = []
        n = 4
        for k in range(n):
            xa = -2.0 + k * 0.5
            zt = round((k + 1) * DOCK / 4, 3)
            bb(m, xa, 0.02, -1.6, 1.6, zt - 0.05, zt, 'conc', ch=0.012)
            bb(m, xa, xa + 0.04, -1.58, 1.58, 0.0, zt - 0.05, 'brickD', ink=False)
            uq(m, xa + 0.01, xa + 0.07, -1.55, 1.55, zt + 0.004, 'hazY')
            cols.append(cb(xa, -1.6, 0.0, 0.0, 1.6, zt, True))
        for sy in (-1, 1):
            rod(m, (-1.9, sy * 1.62, 0.3 + 0.9), (0.0, sy * 1.62, DOCK + 0.9), 0.025, 'hazY', ink=False)
            for xx in (-1.9, -0.95, 0.0):
                rod(m, (xx, sy * 1.62, max(0.0, (xx + 2.0) / 2.0 * DOCK) - 0.02), (xx, sy * 1.62, max(0.0, (xx + 2.0) / 2.0 * DOCK) + 0.92), 0.022, 'hazY', ink=False)
    else:
        cols = []
    if kind == 'R':
        x1 = 0.0
        X.hullp(m, [(0.0, sy * 1.6, 0.0) for sy in (-1, 1)] + [(0.0, sy * 1.6, DOCK) for sy in (-1, 1)] + [(2.0, sy * 1.6, 0.0) for sy in (-1, 1)], 'conc')
        for k in range(8):
            xa = 0.1 + k * 0.24
            X.hullp(m, [(xa, sy * 1.5, DOCK * (1 - xa / 2.0) + 0.004) for sy in (-1, 1)] + [(xa + 0.05, sy * 1.5, DOCK * (1 - (xa + 0.05) / 2.0) + 0.004) for sy in (-1, 1)] +
                    [(xa + 0.025, sy * 1.5, DOCK * (1 - (xa + 0.025) / 2.0) + 0.02) for sy in (-1, 1)], 'concD', ink=False)
        for k in range(4):
            xa = k * 0.5
            cols.append(cb(xa, -1.6, 0.0, xa + 0.5, 1.6, round(DOCK * (1 - (xa + 0.25) / 2.0), 3), True))
    # the dock body: brick on a blue-brick plinth, the coping and the deck
    bb(m, x0, x1, -1.6, 1.6, 0.0, DOCK - 0.1, 'brick', ch=0.01)
    for sy in (-1, 1):
        with at(m, 0.0, 0.0, 0.0, deg=0 if sy < 0 else 180):
            xa, xb = (x0, x1) if sy < 0 else (-x1, -x0)
            flat_y(m, xa, xb, -1.604, 0.0, 0.25, 'brickB')
            for k in range(6):
                zz = 0.3 + k * 0.12
                flat_y(m, xa, xb, -1.604, zz, zz + 0.012, 'brickD')
            for k in range(int((xb - xa) / 0.9) + 1):
                xx = xa + 0.3 + k * 0.9
                if xx < xb - 0.1:
                    flat_y(m, xx, xx + 0.012, -1.608, 0.25, DOCK - 0.12, 'brickD')
            if sy < 0:
                bb(m, xa, xb, -1.72, -1.6, DOCK - 0.42, DOCK - 0.12, 'timberD', ch=0.015)
                for k in range(int((xb - xa) / 1.0)):
                    xx = xa + 0.5 + k
                    m.cy((xx, -1.72, DOCK - 0.27), 0.02, 0.02, 0.012, 'steel', seg=6, rot=(90, 0, 0), hull='none')
    bb(m, x0, x1, -1.62, 1.62, DOCK - 0.1, DOCK, 'conc', ch=0.012)
    for k in range(int((x1 - x0) / 1.0)):
        xx = x0 + k * 1.0
        uq(m, xx + 0.01, xx + 0.99, -1.58, 1.58, DOCK + 0.003, rnd.choice(('conc', 'concD', 'conc')))
    uq(m, x0, x1, -1.6, -1.45, DOCK + 0.007, 'hazY')
    cols.append(cb(x0, -1.62, 0.0, x1, 1.62, DOCK, True))
    make('Dock' + kind, m, ao, cols=cols)


# ---------------------------------------------------------------- the yard office
def office(pal, ao):
    """a modular steel cabin on blocks: ribbed walls, windows with bars, the door up three steps, an air
    conditioner, the name board, a notice board, a bench, a bike"""
    m = new(pal)
    L, W, H0, H1 = 5.8, 2.6, 0.3, 2.9
    for sx in (-1, 1):
        for sy in (-1, 1):
            bb(m, sx * 2.6 - 0.2, sx * 2.6 + 0.2, sy * 1.0 - 0.15, sy * 1.0 + 0.15, 0.0, H0, 'concD', ink=False)
    X.cbox(m, -L / 2, L / 2, -W / 2, W / 2, H0, H1, 'contW', ch=0.03)
    for sy in (-1, 1):
        with at(m, 0.0, 0.0, 0.0, deg=0 if sy < 0 else 180):
            for k in range(10):
                xx = -L / 2 + 0.3 + k * 0.58
                m.prism([(-W / 2 - 0.0, H0 + 0.08), (-W / 2 - 0.03, H0 + 0.1), (-W / 2 - 0.03, H1 - 0.1), (-W / 2, H1 - 0.08)], xx - 0.06, xx + 0.06, ['contW'], hull='none')
            bb(m, -L / 2, L / 2, -W / 2 - 0.05, -W / 2 + 0.02, H1 - 0.15, H1 + 0.05, 'locoB', ink=False)
            bb(m, -L / 2, L / 2, -W / 2 - 0.05, -W / 2 + 0.02, H0, H0 + 0.12, 'locoB', ink=False)
            for (xa, xb) in ((-2.4, -1.2), (0.9, 2.3)) if sy < 0 else ((-2.0, -0.6), (0.6, 2.0)):
                bb(m, xa, xb, -W / 2 - 0.04, -W / 2 + 0.01, H0 + 0.9, H0 + 1.9, 'concD', ink=False)
                flat_y(m, xa + 0.05, xb - 0.05, -W / 2 - 0.042, H0 + 0.95, H0 + 1.85, 'glassD')
                for k in range(3):
                    xx = xa + 0.15 + k * (xb - xa - 0.3) / 2
                    rod(m, (xx, -W / 2 - 0.09, H0 + 0.92), (xx, -W / 2 - 0.09, H0 + 1.88), 0.012, 'steelD', ink=False)
                rod(m, (xa + 0.05, -W / 2 - 0.09, H0 + 1.4), (xb - 0.05, -W / 2 - 0.09, H0 + 1.4), 0.01, 'steelD', ink=False)
    with at(m, 0.0, 0.0, 0.0):
        yf = -W / 2 - 0.045
        flat_y(m, -0.95, -0.05, yf - 0.002, H0 + 0.02, H0 + 2.15, 'locoB')
        X.frame(m, -0.95, -0.05, H0 + 0.02, H0 + 2.15, yf, -1, 'steelD', w=0.04, d=0.012)
        flat_y(m, -0.75, -0.25, yf - 0.005, H0 + 1.4, H0 + 1.9, 'glassD')
        bb(m, -0.2, -0.12, yf - 0.06, yf, H0 + 1.0, H0 + 1.06, 'steel', ink=False)
        for k in range(3):
            z = H0 - 0.02 - k * 0.1
            bb(m, -1.1, 0.1, yf - 0.3 - k * 0.28, yf - 0.02, 0.0, H0 - k * 0.1 + 0.0, 'galv', ch=0.01) if k == 0 else \
                bb(m, -1.1, 0.1, yf - 0.3 - k * 0.28, yf - 0.02 - k * 0.28, 0.0, H0 - k * 0.1, 'galv', ch=0.01)
        for sx in (-1.1, 0.1):
            rod(m, (sx, yf - 0.85, 0.0), (sx, yf - 0.85, 1.0), 0.02, 'hazY', ink=False)
            rod(m, (sx, yf - 0.85, 1.0), (sx, yf - 0.05, H0 + 1.0), 0.02, 'hazY', ink=False)
        with at(m, 1.2, yf - 0.002, H1 - 0.55):
            bb(m, -0.9, 0.9, -0.02, 0.0, 0.0, 0.32, 'locoB', ink=False)
            txt(m, 'YARD OFFICE', 0.18, 0.0, -0.025, 0.07, 'paper', font='display', maxw=1.7)
        with at(m, 1.6, yf, H0 + 0.6):
            bb(m, -0.35, 0.35, -0.03, 0.0, 0.0, 0.6, 'woodP', ink=False)
            X.frame(m, -0.35, 0.35, 0.0, 0.6, -0.03, -1, 'timber', w=0.025, d=0.01)
            for (x, z, c) in ((-0.2, 0.32, 'paper'), (0.05, 0.36, 'hazY'), (0.22, 0.15, 'paper'), (-0.15, 0.08, 'contW')):
                flat_y(m, x - 0.09, x + 0.09, -0.033, z, z + 0.18, c)
                for j in range(3):
                    flat_y(m, x - 0.07, x + 0.05, -0.035, z + 0.13 - j * 0.04, z + 0.14 - j * 0.04, 'steelD')
    # the air conditioner on the end wall, the downpipe, a bench by the door
    with at(m, L / 2, 0.5, 1.6, deg=90):
        bb(m, -0.35, 0.35, -0.3, 0.0, -0.3, 0.3, 'contW', ch=0.02)
        with at(m, -0.05, -0.3, 0.0, rx=90):
            X.ccyl(m, 0.0, 0.0, -0.004, 0.22, 0.01, 'steelD', ch=0.002, seg=16, ink=False)
            for i in range(4):
                a = i / 4 * 2 * math.pi
                rod(m, (0.0, 0.0, 0.006), (math.cos(a) * 0.2, math.sin(a) * 0.2, 0.006), 0.01, 'galv', seg=3, ink=False)
    rod(m, (L / 2 - 0.1, -W / 2 - 0.08, H1), (L / 2 - 0.1, -W / 2 - 0.08, 0.1), 0.04, 'steelD', ink=False)
    with at(m, -1.9, -W / 2 - 0.5, 0.0):
        for sx in (-0.6, 0.6):
            bb(m, sx - 0.04, sx + 0.04, -0.2, 0.2, 0.0, 0.42, 'steelD', ink=False)
        for k in range(3):
            bb(m, -0.8, 0.8, -0.22 + k * 0.15, -0.1 + k * 0.15, 0.42, 0.46, 'woodP', ink=False, ch=0.006)
    make('Office', m, ao, cols=[cb(-L / 2, -W / 2, 0.0, L / 2, W / 2, H1 + 0.05)])


def build_yard(pal, ao):
    stack(pal, ao, 'Stack20_A', 5.7, 'ob', 1)
    stack(pal, ao, 'Stack20_C', 5.7, 'g', 3, open_low=True)
    stack(pal, ao, 'Stack40_A', 11.7, 'bm', 4)
    portal(pal, ao, 'Portal')
    mast_foot(pal, ao)
    flood_mast(pal, ao)
    cabinet(pal, ao, 'A')
    cabinet(pal, ao, 'B')
    drums(pal, ao)
    cable_drums(pal, ao)
    sleepers(pal, ao)
    wheelsets(pal, ao)
    signal(pal, ao)
    yard_sign(pal, ao)
    clutter(pal, ao, 'A')
    clutter(pal, ao, 'B')
    pad(pal, ao, 'A')
    pad(pal, ao, 'B')
    for k in 'LMR':
        dock(pal, ao, k)
