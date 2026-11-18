"""kit-secondcity street furniture: cast-iron lamp posts (unlit lanterns, a morning street), tram poles with their
bracket arms and the contact wire, the tram shelter, the newspaper kiosk, advertising columns with illustrated
posters, cafe sets, plane trees in their grates, benches, bollards, bicycles at a rack, post box and litter bin,
produce crates (see kr_base.py). Every piece is built of its real parts; small parts carry no outline."""
import math

import nk_lib as N
from nk_lib import obox, frame_board, shape, circ
from kr_base import kit

TAU = N.TAU


def lantern(k, x, y, z, s=1.0):
    """a four-sided glazed street lantern: the gallery ring, glass panes with iron glazing bars, the cap and finial"""
    k.cylz(x, y, z, z + 0.08 * s, 0.13 * s, 'iron', seg=8)
    pts = []
    for i in range(4):
        a = i / 4 * TAU + math.pi / 4
        for (r, zz) in ((0.12, z + 0.08 * s), (0.2, z + 0.55 * s)):
            pts.append((x + math.cos(a) * r * s, y + math.sin(a) * r * s, zz))
    k.hull(pts, 'lens', ink=False)
    for i in range(4):
        a = i / 4 * TAU + math.pi / 4
        k.tube((x + math.cos(a) * 0.125 * s, y + math.sin(a) * 0.125 * s, z + 0.08 * s), (x + math.cos(a) * 0.205 * s, y + math.sin(a) * 0.205 * s, z + 0.56 * s), 0.012 * s, 'iron', seg=4, ink=False)
    k.hull([(x + math.cos(i / 8 * TAU) * 0.26 * s, y + math.sin(i / 8 * TAU) * 0.26 * s, z + 0.55 * s) for i in range(8)]
           + [(x, y, z + 0.78 * s)], 'iron')
    k.sph(x, y, z + 0.82 * s, 0.04 * s, 'gold', seg=(6, 4), ink=False)


# ================================================================ lamp post, tram pole, wire
def lamp_post(k):
    k.hull([(math.cos(a) * 0.22, math.sin(a) * 0.22, z) for a in [i / 8 * TAU + 0.39 for i in range(8)] for z in (0.0, 0.5)]
           + [(math.cos(a) * 0.15, math.sin(a) * 0.15, 0.62) for a in [i / 8 * TAU for i in range(8)]], 'iron')
    k.cylz(0, 0, 0.6, 3.6, 0.075, 'iron', seg=8, r2=0.05)
    for z in (1.0, 2.2, 3.55):
        k.cylz(0, 0, z, z + 0.06, 0.085, 'ironL', seg=8, ink=False)
    k.tube((-0.28, 0, 3.3), (0.28, 0, 3.3), 0.02, 'iron', seg=4)
    lantern(k, 0, 0, 3.66)
    k.col(-0.22, 0.22, -0.22, 0.22, 0.0, 3.6)


def tram_pole(k):
    """a catenary pole at the kerb with its scrolled bracket arm reaching 2.6 m over the track (toward +X), the
    insulators and the wire clamp"""
    k.hull([(math.cos(a) * 0.24, math.sin(a) * 0.24, z) for a in [i / 8 * TAU + 0.39 for i in range(8)] for z in (0.0, 0.7)]
           + [(math.cos(a) * 0.14, math.sin(a) * 0.14, 0.82) for a in [i / 8 * TAU for i in range(8)]], 'iron')
    k.cylz(0, 0, 0.8, 7.0, 0.1, 'iron', seg=10, r2=0.07)
    for z in (2.6, 5.0):
        k.cylz(0, 0, z, z + 0.08, 0.11, 'ironL', seg=10, ink=False)
    k.sph(0, 0, 7.05, 0.1, 'gold', seg=(8, 4))
    k.tube((0, 0, 6.4), (2.6, 0, 6.4), 0.045, 'iron', seg=6)
    k.tube((0, 0, 6.9), (2.6, 0, 6.45), 0.03, 'iron', seg=6)
    pts = [(0.5 + 0.3 * math.cos(t), 0, 6.62 + 0.18 * math.sin(t)) for t in [i / 10 * TAU for i in range(11)]]
    for a, b in zip(pts, pts[1:]):
        k.tube(a, b, 0.015, 'iron', seg=4, ink=False, caps=False)
    for x in (1.2, 2.6):
        k.cylz(x, 0, 6.2, 6.38, 0.04, 'awnW', seg=6, ink=False)
    k.bb(2.5, 2.7, -0.05, 0.05, 6.1, 6.2, 'steelD', ink=False)
    k.col(-0.24, 0.24, -0.24, 0.24, 0.0, 3.0)


def wire(k):
    """1 m of the overhead line along X at 6.1 m: the contact wire, the messenger wire above it, a dropper"""
    k.tube((-0.5, 0, 6.1), (0.5, 0, 6.1), 0.012, 'iron', seg=4, ink=False, caps=False)
    k.tube((-0.5, 0, 6.42), (0.5, 0, 6.42), 0.01, 'iron', seg=4, ink=False, caps=False)
    k.tube((0, 0, 6.1), (0, 0, 6.42), 0.005, 'iron', seg=3, ink=False, caps=False)


# ================================================================ shelter, kiosk, advertising column
def poster(k, x, z, yf, w, h, kind):
    """an illustrated poster: a paper sheet in a thin frame, a coloured ground, a picture of outlined, lit shapes,
    a title"""
    yb = frame_board(k, x - w / 2, x + w / 2, z, z + h, yf, 'paperW', 'iron', d=0.01, bw=0.02, ink=False)
    cx, cz = x, z + h * 0.6
    if kind == 'circus':
        shape(k, circ(cx, cz, w * 0.36, 12), 'posterB', yb, lit='glassL', dark='shopB')
        shape(k, [(cx - w * 0.3, cz - w * 0.05), (cx + w * 0.3, cz - w * 0.05), (cx, cz + w * 0.35)], 'awnR', yb - 0.012, lit='posterP', dark='shopR')
        shape(k, circ(cx, cz + w * 0.38, w * 0.05, 6), 'posterY', yb - 0.024, ink='iron')
        for sx in (-1, 1):
            shape(k, [(cx + sx * w * 0.12, cz - w * 0.05), (cx + sx * w * 0.2, cz - w * 0.05), (cx + sx * w * 0.16, cz + w * 0.15)], 'posterY', yb - 0.024, ink=None)
        k.text('CIRCUS', h * 0.1, cx, yb - 0.006, z + h * 0.12, 'shopR', font='display', maxw=w * 0.8)
    elif kind == 'opera':
        shape(k, circ(cx, cz, w * 0.36, 12), 'shopR', yb, lit='posterP', dark='brickD')
        shape(k, circ(cx - w * 0.08, cz + w * 0.04, w * 0.16, 10, sz=1.2), 'clockW', yb - 0.012, lit='paperW', dark='stoneS')
        shape(k, circ(cx + w * 0.1, cz - w * 0.04, w * 0.16, 10, sz=1.2), 'gold', yb - 0.018, lit='posterY', dark='goldD')
        for (dx, dz) in ((-0.13, 0.08), (-0.03, 0.08), (0.07, 0.0), (0.15, 0.0)):
            shape(k, circ(cx + w * dx, cz + w * dz, w * 0.025, 6), 'iron', yb - 0.03, ink=None)
        k.text('OPERA', h * 0.1, cx, yb - 0.006, z + h * 0.12, 'shopR', font='serif', maxw=w * 0.8)
    else:   # 'tea': a steaming teacup and saucer on a cream ground
        shape(k, circ(cx, cz - w * 0.12, w * 0.32, 12, sz=0.3), 'posterB', yb, lit='glassL', dark='shopB')
        shape(k, [(cx - w * 0.22, cz - w * 0.08), (cx + w * 0.22, cz - w * 0.08), (cx + w * 0.17, cz + w * 0.2), (cx - w * 0.17, cz + w * 0.2)], 'clockW', yb - 0.012, lit='paperW', dark='stoneS')
        shape(k, circ(cx + w * 0.25, cz + w * 0.06, w * 0.07, 8), 'clockW', yb - 0.012, ink='iron')
        for i in range(3):
            shape(k, circ(cx - w * 0.1 + i * w * 0.1, cz + w * 0.3 + (i % 2) * w * 0.06, w * 0.04, 6, sz=1.6), 'stoneS', yb - 0.012, ink=None)
        k.text('KESSEL TEA', h * 0.09, cx, yb - 0.006, z + h * 0.12, 'shopG', font='display', maxw=w * 0.85)


def morris(k, seed):
    """an advertising column: a stepped plinth, the drum with three posters round it, the cornice and the
    fish-scale dome with its finial"""
    k.cylz(0, 0, 0.0, 0.2, 0.58, 'stoneD', seg=12)
    k.cylz(0, 0, 0.2, 2.7, 0.5, 'shopG', seg=12)
    k.cylz(0, 0, 2.7, 2.86, 0.6, 'iron', seg=12)
    N.dome(k, (0, 0, 2.86), (0, 0, 1), 0.56, 0.62, 'copper', seg=12, rings=3)
    k.cylz(0, 0, 3.45, 3.75, 0.03, 'iron', seg=6)
    k.sph(0, 0, 3.78, 0.06, 'gold', seg=(6, 4), ink=False)
    kinds = ['circus', 'opera', 'tea']
    for i in range(3):
        with k.at(0, 0, 0, i * 120 + seed * 40):
            poster(k, 0.0, 0.7, -0.5, 0.56, 1.5, kinds[(i + seed) % 3])
    k.col(-0.58, 0.58, -0.58, 0.58, 0.0, 2.9)


def shelter(k):
    """a tram shelter [4, 2]: four iron columns, a curved glass canopy on iron ribs, the back screen with the
    timetable and a poster, a bench, the stop sign on its post"""
    for x in (-1.8, 1.8):
        for y in (-0.7, 0.75):
            k.cylz(x, y, 0.0, 2.55, 0.05, 'iron', seg=8)
            k.cylz(x, y, 0.0, 0.08, 0.1, 'iron', seg=8, ink=False)
    for i in range(5):
        x = -1.85 + i * 0.925
        pts = [(x, -0.95 + 1.9 * t, 2.55 + 0.35 * math.sin(math.pi * t)) for t in [j / 6 for j in range(7)]]
        for a, b in zip(pts, pts[1:]):
            k.tube(a, b, 0.03, 'iron', seg=4)
    for j in range(6):
        t0, t1 = j / 6, (j + 1) / 6
        y0, y1 = -0.95 + 1.9 * t0, -0.95 + 1.9 * t1
        z0, z1 = 2.55 + 0.35 * math.sin(math.pi * t0), 2.55 + 0.35 * math.sin(math.pi * t1)
        k.quad([(-1.85, y0, z0 + 0.02), (1.85, y0, z0 + 0.02), (1.85, y1, z1 + 0.02), (-1.85, y1, z1 + 0.02)], 'glassL' if j % 2 else 'glass', (0, 0, 1))
    k.pane(-1.75, 1.75, 0.3, 2.3, 0.75, -1)
    for x in (-0.6, 0.6):
        k.bx(x - 0.02, x + 0.02, 0.72, 0.78, 0.3, 2.3, 'iron', ink=False)
    poster(k, 1.15, 0.9, 0.71, 0.7, 1.15, 'tea')
    yb = frame_board(k, -1.2, -0.3, 1.0, 2.0, 0.71, 'paperW', 'shopG', d=0.012, bw=0.03, ink=False)
    k.text('LINE 14', 0.1, -0.75, yb - 0.006, 1.8, 'shopG', font='display', maxw=0.7)
    for i in range(5):
        k.bx(-1.08, -0.42, yb - 0.006, yb - 0.003, 1.15 + i * 0.11, 1.17 + i * 0.11, 'iron', ink=False)
    for i in range(4):
        k.bb(-1.4, 1.4, 0.25 + i * 0.09, 0.32 + i * 0.09, 0.44, 0.48, 'wood', ink=False)
    for x in (-1.3, 1.3):
        k.bx(x - 0.03, x + 0.03, 0.25, 0.6, 0.0, 0.46, 'iron', ink=False)
    # the stop sign: a green post, the round sign with the H, the line number plate
    k.cylz(-2.15, -0.8, 0.0, 2.7, 0.04, 'shopG', seg=8)
    with k.at(-2.15, -0.8, 0, 0):
        shape(k, circ(0, 2.55, 0.24, 14), 'lemon', -0.05, lit='posterY', dark='goldD', ink='iron')
        shape(k, circ(0, 2.55, 0.18, 14), 'awnG', -0.068, ink=None)
        k.text('H', 0.22, 0.0, -0.075, 2.44, 'lemon', font='display', shadow=None)
        k.bb(-0.16, 0.16, -0.05, -0.02, 2.0, 2.24, 'paperW', ink=False)
        k.text('14', 0.14, 0.0, -0.055, 2.05, 'shopG', font='display', shadow=None)
    k.col(-1.9, 1.9, 0.65, 0.85, 0.0, 2.4)
    k.col(-1.45, 1.45, 0.2, 0.62, 0.0, 0.5)
    for x in (-1.8, 1.8):
        k.col(x - 0.1, x + 0.1, -0.8, -0.6, 0.0, 2.4)


def kiosk(k):
    """the newspaper kiosk [3, 3]: an octagonal booth, its counter and shutters, magazines in the window, the
    striped awning, the copper onion dome with its finial, the name board"""
    R = 1.3
    oct8 = lambda r, z: [(math.cos(a) * r, math.sin(a) * r, z) for a in [(i + 0.5) / 8 * TAU for i in range(8)]]
    k.hull(oct8(R, 0.0) + oct8(R, 0.9), 'shopG')
    k.hull(oct8(R + 0.08, 0.9) + oct8(R + 0.08, 1.0), 'wood')
    k.hull(oct8(R - 0.08, 1.0) + oct8(R - 0.08, 2.4), 'glass', ink=False)
    for i in range(8):
        a = i / 8 * TAU
        k.tube((math.cos(a) * (R - 0.06), math.sin(a) * (R - 0.06), 1.0), (math.cos(a) * (R - 0.06), math.sin(a) * (R - 0.06), 2.4), 0.04, 'shopG', seg=4)
    for i in range(3):
        a = (i + 4.5) / 8 * TAU
        cx, cy = math.cos(a) * (R - 0.13), math.sin(a) * (R - 0.13)
        for j in range(3):
            for m in range(2):
                c = ['posterY', 'awnR', 'posterB', 'paperW', 'posterP', 'awnG'][(i + j + m) % 6]
                with k.at(cx, cy, 1.15 + m * 0.45, math.degrees(a) + 90):
                    k.bx(-0.32 + j * 0.22, -0.14 + j * 0.22, -0.01, 0.0, 0.0, 0.3, c, ink=False)
    k.hull(oct8(R + 0.1, 2.4) + oct8(R + 0.1, 2.6), 'wood')
    for i in range(8):
        a0, a1 = i / 8 * TAU, (i + 1) / 8 * TAU
        p = [(math.cos(a0) * (R + 0.1), math.sin(a0) * (R + 0.1), 2.6), (math.cos(a1) * (R + 0.1), math.sin(a1) * (R + 0.1), 2.6),
             (math.cos(a1) * (R + 0.55), math.sin(a1) * (R + 0.55), 2.25), (math.cos(a0) * (R + 0.55), math.sin(a0) * (R + 0.55), 2.25)]
        k.quad(p, 'awnR' if i % 2 else 'awnW', (math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 0.8))
    k.hull(oct8(R + 0.02, 2.6) + oct8(R * 0.8, 3.1) + oct8(R * 0.5, 3.5) + [(0, 0, 4.1)], 'copper')
    k.cylz(0, 0, 4.0, 4.4, 0.025, 'iron', seg=6)
    k.sph(0, 0, 4.42, 0.07, 'gold', seg=(6, 4), ink=False)
    with k.at(0, -(R + 0.13), 0, 0):
        yb = frame_board(k, -0.7, 0.7, 2.65, 3.0, 0.0, 'shopG', 'gold', d=0.02, bw=0.025)
        k.text('ZEITUNGEN', 0.2, 0.0, yb - 0.006, 2.73, 'gold', font='display', maxw=1.2)
    k.col(-1.3, 1.3, -1.3, 1.3, 0.0, 2.6)


# ================================================================ cafe, tree, bench, bollard, bikes, bits, crates
def bistro(k, x, y, seed):
    k.cylz(x, y, 0.0, 0.04, 0.22, 'iron', seg=8)
    k.cylz(x, y, 0.04, 0.72, 0.03, 'iron', seg=6)
    k.cylz(x, y, 0.72, 0.76, 0.32, 'stoneS', seg=12)
    rnd = N.seeded(seed)
    for (dx, dy, deg) in ((0.55, 0.0, 0.0), (-0.5, 0.15, 180.0)):
        with k.at(x + dx, y + dy, 0, deg + rnd.uniform(-20, 20)):
            k.cylz(0, 0, 0.44, 0.48, 0.2, 'woodD', seg=10)
            for (lx, ly) in ((0.13, 0.13), (-0.13, 0.13), (0.13, -0.13), (-0.13, -0.13)):
                k.tube((lx, ly, 0.0), (lx * 0.8, ly * 0.8, 0.45), 0.012, 'woodD', seg=4, ink=False)
            pts = [(0.18 * math.cos(t) + 0.0, 0.18 * math.sin(t), 0.48 + 0.42 * (0.5 + 0.5 * math.cos(t - math.pi))) for t in [math.pi * 0.5 + i / 6 * math.pi for i in range(7)]]
            for a, b in zip(pts, pts[1:]):
                k.tube(a, b, 0.014, 'woodD', seg=4, ink=False, caps=False)


def cafe(k, v):
    bistro(k, 0.0, 0.0, 11 + v)
    # an open parasol over the table (sunny afternoon): the pole in its base, eight striped canvas panels, the
    # scalloped valance, the finial
    px, py = -0.05, -0.05
    k.cylz(px, py, 0.0, 0.08, 0.22, 'iron', seg=8)
    k.cylz(px, py, 0.08, 2.45, 0.022, 'woodD', seg=6)
    R, zr, zt = 1.15, 2.05, 2.45
    for i in range(8):
        a0, a1 = i / 8 * TAU, (i + 1) / 8 * TAU
        c = ('awnG' if v else 'awnR') if i % 2 else 'awnW'
        k.poly([(px, py, zt), (px + math.cos(a0) * R, py + math.sin(a0) * R, zr), (px + math.cos(a1) * R, py + math.sin(a1) * R, zr)], c,
               (math.cos((a0 + a1) / 2) * 0.33, math.sin((a0 + a1) / 2) * 0.33, 1))
        am = (a0 + a1) / 2
        k.poly([(px + math.cos(a0) * R, py + math.sin(a0) * R, zr), (px + math.cos(a1) * R, py + math.sin(a1) * R, zr),
                (px + math.cos(am) * R * 0.99, py + math.sin(am) * R * 0.99, zr - 0.16)], c, (math.cos(am), math.sin(am), -0.1))
        k.tube((px, py, 1.75), (px + math.cos(a0) * R * 0.96, py + math.sin(a0) * R * 0.96, zr - 0.01), 0.008, 'woodD', seg=3, ink=False)
    k.sph(px, py, zt + 0.04, 0.035, 'woodD', seg=(6, 4), ink=False)
    k.col(-0.35, 0.35, -0.35, 0.35, 0.0, 0.76)


def tree(k, seed, kind=0):
    """a plane tree in its iron grate: the mottled trunk with a flared foot, forking limbs, lobed leaf clumps, the
    radial cast-iron grate and the guard hoops"""
    rnd = N.seeded(seed)
    k.cylz(0, 0, 0.0, 0.03, 0.9, 'iron', seg=12)
    for i in range(12):
        a = i / 12 * TAU
        obox(k, (math.cos(a) * 0.25, math.sin(a) * 0.25, 0.035), (math.cos(a) * 0.85, math.sin(a) * 0.85, 0.035), 0.03, 0.012, 'ironL', ink=False)
    U = N.U
    U.limb(k, (0, 0, 0.0), (0.05, 0.02, 2.4), 0.2, 0.13, lambda f: 'bark' if f.normal.x + f.normal.y > -0.2 else 'barkD')
    # three crowns: a broad plane tree (two tiers of limbs), a tall oval lime, a young chestnut leaning to the light;
    # many smaller lobed clumps on forking limbs rather than a few big ones
    fc = N.leafcol('leafL', 'leaf', 'leafD')
    if kind == 0:
        tiers, r_end, top = ((2.4, 4, 1.6, 4.3), (3.6, 3, 1.0, 5.4)), 0.75, (0.0, 0.0, 6.0, 0.9)
    elif kind == 1:
        tiers, r_end, top = ((2.6, 3, 0.9, 4.4), (3.8, 3, 0.8, 5.8), (5.0, 2, 0.5, 6.8)), 0.62, (0.0, 0.0, 7.4, 0.7)
    else:
        tiers, r_end, top = ((2.2, 4, 1.3, 3.9), (3.2, 3, 0.9, 4.8)), 0.68, (0.35, 0.2, 5.4, 0.8)
    for (fz, m, reach, ez) in tiers:
        ends = []
        for i in range(m):
            a = i / m * TAU + rnd.uniform(-0.4, 0.4) + fz
            ends.append((math.cos(a) * reach * rnd.uniform(0.85, 1.15) + (0.3 if kind == 2 else 0.0), math.sin(a) * reach * rnd.uniform(0.85, 1.15),
                         ez + rnd.uniform(-0.3, 0.3)))
        U.crown_tree(k, rnd, (0.05, 0.02, fz), ends, fc, 'bark', r_end=r_end, lobes=3)
    U.limb(k, (0.05, 0.02, 2.4), (0.05 + (0.3 if kind == 2 else 0.0), 0.02, top[2] - 0.6), 0.12, 0.06, 'bark', seg=5)
    N.clump(k, rnd, (top[0], top[1], top[2]), top[3], fc, lobes=3, n=8, flat=0.8)
    for z in (0.5, 1.3):
        pts = [(0.4 * math.cos(t), 0.4 * math.sin(t), z) for t in [i / 10 * TAU for i in range(11)]]
        for a, b in zip(pts, pts[1:]):
            k.tube(a, b, 0.015, 'iron', seg=4, ink=False, caps=False)
    for i in range(4):
        a = i / 4 * TAU + 0.4
        k.tube((0.4 * math.cos(a), 0.4 * math.sin(a), 0.03), (0.4 * math.cos(a), 0.4 * math.sin(a), 1.35), 0.018, 'iron', seg=4, ink=False)
    k.col(-0.42, 0.42, -0.42, 0.42, 0.0, 2.4)


def bench(k):
    """a park bench [2, 1]: cast-iron scrolled ends, slatted seat and back, a middle support"""
    for x in (-0.85, 0.0, 0.85):
        k.prism([(-0.28, 0.0), (-0.2, 0.0), (-0.14, 0.42), (0.18, 0.42), (0.24, 0.9), (0.18, 0.92), (0.12, 0.47), (-0.24, 0.47)], x - 0.025, x + 0.025, 'iron', ink=(x != 0.0))
    for i in range(4):
        y = -0.22 + i * 0.1
        k.bb(-0.98, 0.98, y, y + 0.08, 0.43, 0.47, 'wood')
    for i in range(3):
        z = 0.56 + i * 0.12
        k.bb(-0.98, 0.98, 0.15 + i * 0.025, 0.2 + i * 0.025, z, z + 0.08, 'wood')
    k.col(-1.0, 1.0, -0.3, 0.3, 0.0, 0.5)
    k.col(-1.0, 1.0, 0.1, 0.25, 0.5, 0.92)


def bollard(k):
    k.cylz(0, 0, 0.0, 0.08, 0.13, 'iron', seg=10)
    k.cylz(0, 0, 0.08, 0.85, 0.09, 'iron', seg=10, r2=0.075)
    k.cylz(0, 0, 0.6, 0.66, 0.095, 'gold', seg=10, ink=False)
    N.dome(k, (0, 0, 0.85), (0, 0, 1), 0.085, 0.1, 'iron', seg=10, rings=2)
    k.col(-0.13, 0.13, -0.13, 0.13, 0.0, 0.95)


def bicycle(k, x, y, deg, c):
    """a city bicycle: spoked wheels with tyres, the diamond frame, saddle, handlebar with a basket"""
    with k.at(x, y, 0, deg):
        for wx in (-0.52, 0.52):
            pts = [(wx + 0.33 * math.cos(t), 0, 0.34 + 0.33 * math.sin(t)) for t in [i / 12 * TAU for i in range(13)]]
            for a, b in zip(pts, pts[1:]):
                k.tube(a, b, 0.022, 'rubber', seg=4, ink=False, caps=False)
            for i in range(6):
                t = i / 6 * math.pi
                k.tube((wx - 0.3 * math.cos(t), 0, 0.34 - 0.3 * math.sin(t)), (wx + 0.3 * math.cos(t), 0, 0.34 + 0.3 * math.sin(t)), 0.003, 'steel', seg=3, ink=False, caps=False)
        frame = [((-0.52, 0.34), (-0.05, 0.36)), ((-0.05, 0.36), (-0.15, 0.82)), ((-0.15, 0.82), (0.38, 0.82)), ((0.38, 0.82), (-0.05, 0.36)),
                 ((-0.52, 0.34), (-0.15, 0.82)), ((0.38, 0.82), (0.52, 0.34)), ((0.38, 0.82), (0.36, 0.98))]
        for (a, b) in frame:
            k.tube((a[0], 0, a[1]), (b[0], 0, b[1]), 0.016, c, seg=5, ink=False)
        k.bb(-0.24, -0.06, -0.06, 0.06, 0.88, 0.93, 'rubber', ink=False)
        k.tube((0.36, -0.25, 0.98), (0.36, 0.25, 0.98), 0.012, 'steel', seg=4, ink=False)
        k.bb(0.42, 0.68, -0.15, 0.15, 0.78, 0.98, 'wood', ink=False)


def bikes(k):
    """a bicycle rack [2, 1] with two bicycles in it"""
    for x in (-0.7, 0.0, 0.7):
        pts = [(x + 0.25 * math.cos(t), 0, 0.02 + 0.6 * math.sin(t)) for t in [i / 6 * math.pi for i in range(7)]]
        for a, b in zip(pts, pts[1:]):
            k.tube(a, b, 0.022, 'steel', seg=5)
    bicycle(k, -0.35, -0.15, 90, 'awnG')
    bicycle(k, 0.4, 0.15, -85, 'shopR')
    k.col(-0.95, 0.95, -0.35, 0.35, 0.0, 0.62)


def street_bits(k, v):
    if v == 0:
        # a pillar post box and a litter bin
        k.cylz(-0.2, 0, 0.0, 1.2, 0.23, 'awnR', seg=12)
        N.dome(k, (-0.2, 0, 1.2), (0, 0, 1), 0.25, 0.18, 'awnR', seg=12, rings=2)
        k.cylz(-0.2, 0, 1.2, 1.24, 0.26, 'brickD', seg=12, ink=False)
        k.bx(-0.33, -0.07, -0.25, -0.22, 0.95, 1.0, 'iron', ink=False)
        k.bx(-0.31, -0.09, -0.236, -0.226, 0.6, 0.78, 'paperW', ink=False)
        k.cylz(0.3, 0.1, 0.0, 0.85, 0.17, 'shopG', seg=10, r2=0.19)
        k.cylz(0.3, 0.1, 0.85, 0.9, 0.21, 'iron', seg=10, ink=False)
        for z in (0.25, 0.6):
            k.cylz(0.3, 0.1, z, z + 0.04, 0.185, 'gold', seg=10, ink=False)
        k.col(-0.45, 0.5, -0.25, 0.3, 0.0, 1.3)
    else:
        # a fire hydrant and a bundle of newspapers by a crate
        k.cylz(-0.2, 0, 0.0, 0.08, 0.14, 'iron', seg=10)
        k.cylz(-0.2, 0, 0.08, 0.7, 0.1, 'awnR', seg=10)
        N.dome(k, (-0.2, 0, 0.7), (0, 0, 1), 0.11, 0.1, 'awnR', seg=10, rings=2)
        for s in (-1, 1):
            k.tube((-0.2 + s * 0.1, 0, 0.5), (-0.2 + s * 0.17, 0, 0.5), 0.04, 'awnR', seg=8)
        N.crate(k, 0.05, 0.47, -0.2, 0.2, 0.0, 0.35, 'wood', 'woodD')
        k.bb(0.08, 0.42, -0.15, 0.15, 0.35, 0.55, 'paperW')
        k.bx(0.06, 0.44, -0.012, 0.012, 0.352, 0.556, 'woodD', ink=False)
        k.col(-0.35, 0.48, -0.22, 0.22, 0.0, 0.75)


def produce(k, v):
    """crates of produce on a crate: apples, oranges or lemons heaped in the top crates"""
    rnd = N.seeded(70 + v)
    fruit = [('apple', 'awnR'), ('orangeF', 'lemon')][v]
    N.crate(k, -0.42, 0.42, -0.32, 0.32, 0.0, 0.42, 'wood', 'woodD', lid=False)
    for (x0, x1) in ((-0.42, -0.01), (0.01, 0.42)):
        N.crate(k, x0, x1, -0.3, 0.3, 0.42, 0.68, 'wood', 'woodD', lid=False)
        c = fruit[0] if x0 < 0 else fruit[1]
        k.hull([(x0 + 0.04 + (x1 - x0 - 0.08) * i / 3, -0.26 + 0.52 * j / 2, 0.64 + (0.06 if 0 < i < 3 and j == 1 else 0.0)) for i in range(4) for j in range(3)], c, ink=False)
        for i in range(4):
            k.sph(x0 + 0.08 + i * 0.09, rnd.uniform(-0.15, 0.15), 0.72, 0.045, c, seg=(6, 4), ink=False)
    k.col(-0.42, 0.42, -0.32, 0.32, 0.0, 0.75)


def fountain(k):
    """the square's fountain [4, 4]: an octagonal stone basin with a moulded rim, the water in it, a fluted pedestal
    carrying two bowls that spill into each other and a bronze crane (the bird) on top, four lion-mask spouts"""
    oct_ = lambda r, z: [(math.cos((i + 0.5) / 8 * TAU) * r, math.sin((i + 0.5) / 8 * TAU) * r, z) for i in range(8)]
    k.hull(oct_(1.9, 0.0) + oct_(1.9, 0.45), 'stoneS')
    k.hull(oct_(2.0, 0.45) + oct_(2.0, 0.58) + oct_(1.85, 0.62), 'stoneD')
    k.poly([(p[0], p[1], 0.5) for p in oct_(1.7, 0.5)], 'puddle', (0, 0, 1))
    for i in range(8):
        a = (i + 0.5) / 8 * TAU
        with k.at(math.cos(a) * 1.9, math.sin(a) * 1.9, 0, math.degrees(a) + 90):
            k.bx(-0.3, 0.3, -0.03, 0.004, 0.12, 0.38, 'stoneD', ink=False)
    # pedestal, the bowls, their spill sheets
    k.cylz(0, 0, 0.5, 1.6, 0.32, 'stoneS', seg=12, r2=0.24)
    for i in range(6):
        a = i / 6 * TAU
        k.bx(math.cos(a) * 0.27 - 0.02, math.cos(a) * 0.27 + 0.02, math.sin(a) * 0.27 - 0.02, math.sin(a) * 0.27 + 0.02, 0.6, 1.5, 'stoneD', ink=False)
    for (z, r) in ((1.6, 1.0), (2.45, 0.6)):
        k.hull([(x * 0.3 / 1.0, y * 0.3 / 1.0, z - 0.2) for (x, y, _) in oct_(r, 0)] + [(x, y, z) for (x, y, _) in oct_(r, 0)] + [(x * 1.04, y * 1.04, z + 0.08) for (x, y, _) in oct_(r, 0)], 'stoneS')
        k.poly([(x * 0.94, y * 0.94, z + 0.07) for (x, y, _) in oct_(r, 0)], 'puddle', (0, 0, 1))
        for i in range(8):
            a = (i + 0.5) / 8 * TAU
            k.poly([(math.cos(a - 0.2) * r * 1.04, math.sin(a - 0.2) * r * 1.04, z + 0.05), (math.cos(a + 0.2) * r * 1.04, math.sin(a + 0.2) * r * 1.04, z + 0.05),
                    (math.cos(a + 0.2) * (r + 0.12), math.sin(a + 0.2) * (r + 0.12), z - 0.75), (math.cos(a - 0.2) * (r + 0.12), math.sin(a - 0.2) * (r + 0.12), z - 0.75)],
                   'puddle', (math.cos(a), math.sin(a), 0.1))
    k.cylz(0, 0, 1.68, 2.3, 0.14, 'stoneS', seg=10)
    # the bronze crane: body, neck, head and bill, tail, legs on a little rock
    U = N.U
    U.rock(k, N.seeded(5), (0, 0, 2.5), 0.22, 0.2, 0.18, 'stoneD', n=6, top=3)
    U.blob(k, N.seeded(6), (0.0, 0.0, 3.05), 0.22, 'copperD', n=9, squash=(1.5, 0.8, 0.85), jag=0.06)
    U.limb(k, (0.18, 0.0, 3.12), (0.33, 0.0, 3.55), 0.06, 0.035, 'copperD', seg=6)
    U.limb(k, (0.33, 0.0, 3.55), (0.52, 0.0, 3.6), 0.04, 0.008, 'copper', seg=5)
    U.limb(k, (-0.22, 0.0, 3.05), (-0.45, 0.0, 2.95), 0.09, 0.02, 'copperD', seg=5)
    for y in (-0.06, 0.06):
        U.limb(k, (0.02, y, 2.88), (0.03, y, 2.62), 0.018, 0.014, 'copperD', seg=4, ink=False)
    for i in range(4):
        a = i / 4 * TAU + TAU / 8
        x, y = math.cos(a) * 0.3, math.sin(a) * 0.3
        k.tube((x * 0.8, y * 0.8, 1.2), (x * 1.6, y * 1.6, 1.0), 0.02, 'puddle', seg=4, ink=False)
        U.blob(k, N.seeded(10 + i), (x, y, 1.2), 0.07, 'copperD', n=7, ink=False)
    k.col(-1.4, 1.4, -1.4, 1.4, 0.0, 0.62)
    k.col(-0.35, 0.35, -0.35, 0.35, 0.0, 2.5)


def planter(k, v):
    """a stone planter trough [2, 1] with a moulded rim, filled with clipped box and summer flowers"""
    k.bb(-0.95, 0.95, -0.38, 0.38, 0.0, 0.55, 'stoneS')
    k.bb(-1.0, 1.0, -0.43, 0.43, 0.55, 0.64, 'stoneD')
    k.bx(-0.9, 0.9, -0.33, 0.33, 0.64, 0.66, 'cobbleD', ink=False)
    rnd = N.seeded(80 + v)
    fc = N.leafcol('leafL', 'leaf', 'leafD')
    for i in range(3):
        x = -0.6 + i * 0.6
        N.clump(k, rnd, (x, 0.0, 0.85), 0.3, fc, lobes=2, n=7, flat=0.8)
    for i in range(7):
        x, y = rnd.uniform(-0.85, 0.85), rnd.choice((-0.25, 0.25))
        k.sph(x, y, 0.8 + rnd.uniform(0, 0.15), 0.06, ['awnR', 'gold', 'awnW', 'posterP'][(i + v) % 4], seg=(5, 3), ink=False)
    k.col(-1.0, 1.0, -0.43, 0.43, 0.0, 0.64)


def build_street(pal, ao):
    k = kit(pal).begin(); fountain(k); k.finish('Fountain', ao=ao)
    for v in range(2):
        k = kit(pal).begin(); planter(k, v); k.finish('Planter_' + 'AB'[v], ao=ao)
    k = kit(pal).begin(); lamp_post(k); k.finish('Lamp', ao=ao)
    k = kit(pal).begin(); tram_pole(k); k.finish('Pole', ao=ao)
    k = kit(pal).begin(); wire(k); k.finish('Wire')
    k = kit(pal).begin(); shelter(k); k.finish('Shelter', ao=ao)
    k = kit(pal).begin(); kiosk(k); k.finish('Kiosk', ao=ao)
    for v in range(2):
        k = kit(pal).begin(); morris(k, v); k.finish('Morris_' + 'AB'[v], ao=ao)
        k = kit(pal).begin(); cafe(k, v); k.finish('Cafe_' + 'AB'[v], ao=ao)
        k = kit(pal).begin(); tree(k, 21 + v * 7, v); k.finish('Tree_' + 'AB'[v], ao=ao)
        k = kit(pal).begin(); street_bits(k, v); k.finish('Bits_' + 'AB'[v], ao=ao)
        k = kit(pal).begin(); produce(k, v); k.finish('Produce_' + 'AB'[v], ao=ao)
    k = kit(pal).begin(); tree(k, 43, 2); k.finish('Tree_C', ao=ao)
    k = kit(pal).begin(); bench(k); k.finish('Bench', ao=ao)
    k = kit(pal).begin(); bollard(k); k.finish('Bollard', ao=ao)
    k = kit(pal).begin(); bikes(k); k.finish('Bikes', ao=ao)
