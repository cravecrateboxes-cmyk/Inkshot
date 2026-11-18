"""kit-secondcity big pieces: the clock pavilion (zone 1 landmark: an Art Nouveau cast-iron tram waiting hall with a
glass roof round a four-faced clock tower), the bandstand (zone 2 landmark: an octagonal stage 1.1 m up on its
plinth, two flights of steps, lacework railings, the ogee copper roof; walkable), the stopped tram (body and roof
parts), the market stalls (produce and flowers) -- see kr_base.py."""
import math

import nk_lib as N
from nk_lib import obox, frame_board, shape, circ
from kr_base import kit
from kr_street import lantern

TAU = N.TAU


def octo(r, z, n=8, a0=0.5):
    return [(math.cos((i + a0) / n * TAU) * r, math.sin((i + a0) / n * TAU) * r, z) for i in range(n)]


def clock_face(k, z, yf):
    """a clock face on a -Y plane: the gilt bezel ring, the white dial, twelve hour marks, the hands"""
    N.ring_shape(k, 0.0, z, 0.52, 0.62, 'gold', yf, n=16, ink='iron')
    shape(k, circ(0.0, z, 0.52, 16), 'clockW', yf - 0.001, ink=None)
    for i in range(12):
        a = i / 12 * TAU
        x, zz = math.sin(a) * 0.44, z + math.cos(a) * 0.44
        k.poly([(x - 0.025, yf - 0.006, zz - 0.04), (x + 0.025, yf - 0.006, zz - 0.04), (x + 0.025, yf - 0.006, zz + 0.04), (x - 0.025, yf - 0.006, zz + 0.04)], 'iron', (0, -1, 0))
    k.poly([(-0.02, yf - 0.01, z), (0.02, yf - 0.01, z), (0.22, yf - 0.01, z + 0.2), (0.19, yf - 0.01, z + 0.23)], 'iron', (0, -1, 0))
    k.poly([(-0.015, yf - 0.012, z), (0.015, yf - 0.012, z), (0.012, yf - 0.012, z + 0.38), (-0.012, yf - 0.012, z + 0.38)], 'iron', (0, -1, 0))
    shape(k, circ(0.0, z, 0.04, 8), 'gold', yf - 0.016, ink=None)


# ================================================================ the clock pavilion [8, 8]
def pavilion(k):
    R = 3.7
    # the paved plinth, eight iron columns with capitals and lattice brackets, the eaves ring
    k.hull(octo(R + 0.2, 0.0) + octo(R + 0.2, 0.18), 'stoneD')
    cols = octo(R, 0.18)
    for (x, y, _) in cols:
        k.cylz(x, y, 0.18, 0.5, 0.16, 'stoneS', seg=8)
        k.cylz(x, y, 0.5, 3.4, 0.07, 'shopG', seg=8)
        k.cylz(x, y, 3.25, 3.4, 0.12, 'gold', seg=8, ink=False)
        k.cylz(x, y, 1.0, 1.08, 0.09, 'gold', seg=8, ink=False)
    for i in range(8):
        a, b = cols[i], cols[(i + 1) % 8]
        k.tube((a[0], a[1], 3.45), (b[0], b[1], 3.45), 0.07, 'shopG', seg=6)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        for t in (0.25, 0.75):
            px, py = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            pts = [(px + (mx - px) * (1 - math.cos(u)), py + (my - py) * (1 - math.cos(u)), 3.45 - 0.35 * math.sin(u)) for u in [j / 5 * math.pi / 2 for j in range(6)]]
            for p, q in zip(pts, pts[1:]):
                k.tube(p, q, 0.022, 'shopG', seg=4, ink=False, caps=False)
    # the glass roof: eight sloping glazed panels on iron ribs up to the tower, a cast lacework fringe
    for i in range(8):
        a, b = cols[i], cols[(i + 1) % 8]
        a2 = (a[0] * 0.35, a[1] * 0.35)
        b2 = (b[0] * 0.35, b[1] * 0.35)
        k.quad([(a[0] * 1.06, a[1] * 1.06, 3.5), (b[0] * 1.06, b[1] * 1.06, 3.5), (b2[0], b2[1], 4.6), (a2[0], a2[1], 4.6)], 'glassL' if i % 2 else 'glass', (a[0] + b[0], a[1] + b[1], 4.0))
        k.tube((a[0] * 1.06, a[1] * 1.06, 3.52), (a2[0], a2[1], 4.62), 0.04, 'shopG', seg=6)
        for j in range(5):
            t = (j + 0.5) / 5
            x, y = a[0] * 1.06 + (b[0] - a[0]) * 1.06 * t, a[1] * 1.06 + (b[1] - a[1]) * 1.06 * t
            k.hull([(x, y, 3.5), (x * 1.02, y * 1.02, 3.32), (x + (b[0] - a[0]) * 0.05, y + (b[1] - a[1]) * 0.05, 3.5)], 'shopG', ink=False)
    # the clock tower: a square stone shaft through the roof, the clock stage with four faces, the copper dome
    k.bb(-0.65, 0.65, -0.65, 0.65, 0.18, 4.8, 'trimA')
    for z in (1.2, 2.4, 3.6):
        k.bx(-0.67, 0.67, -0.67, 0.67, z, z + 0.06, 'stoneD', ink=False)
    k.bb(-0.9, 0.9, -0.9, 0.9, 4.8, 6.7, 'shopG')
    for d in range(4):
        with k.at(0, 0, 0, d * 90):
            clock_face(k, 5.75, -0.905)
            k.bb(-0.95, 0.95, -0.98, -0.88, 6.7, 6.9, 'gold')
    k.bb(-1.0, 1.0, -1.0, 1.0, 6.9, 7.05, 'shopG')
    N.dome(k, (0, 0, 7.05), (0, 0, 1), 0.95, 1.3, 'copper', seg=12, rings=4)
    k.cylz(0, 0, 8.3, 8.8, 0.05, 'iron', seg=6)
    k.sph(0, 0, 8.85, 0.12, 'gold', seg=(8, 5))
    # benches round the tower, a lantern on each side, the line board
    for d in range(4):
        with k.at(0, 0, 0, d * 90 + 45):
            for i in range(3):
                k.bb(-0.9, 0.9, -1.75 + i * 0.12, -1.66 + i * 0.12, 0.62, 0.66, 'wood', ink=False)
            for x in (-0.8, 0.8):
                k.bx(x - 0.03, x + 0.03, -1.78, -1.4, 0.18, 0.62, 'iron', ink=False)
            if d % 2:
                lantern(k, 0.0, -0.92, 3.0, s=0.8)
    with k.at(0, -0.66, 0, 0):
        yb = frame_board(k, -0.55, 0.55, 2.2, 2.75, 0.0, 'shopG', 'gold', d=0.02, bw=0.03)
        k.text('TRAM 14', 0.18, 0.0, yb - 0.006, 2.38, 'gold', font='display', maxw=0.95)
    for (x, y, _) in cols:
        k.col(x - 0.18, x + 0.18, y - 0.18, y + 0.18, 0.0, 3.4)
    k.col(-0.68, 0.68, -0.68, 0.68, 0.0, 4.8)


# ================================================================ the bandstand [8, 8] (walkable stage)
STAGE = 1.1


def bandstand(k):
    R = 3.4
    # the plinth (brick with a stone cap), the stage floor, two flights of steps on the south side
    k.hull(octo(R, 0.0) + octo(R, STAGE - 0.12), 'brick')
    k.hull(octo(R + 0.12, STAGE - 0.12) + octo(R + 0.12, STAGE), 'trimA')
    for i in range(8):
        a = (i + 0.5) / 8 * TAU
        with k.at(math.cos(a) * R * 0.93, math.sin(a) * R * 0.93, 0, math.degrees(a) + 90):
            k.bx(-0.5, 0.5, -0.0, 0.03, 0.25, 0.75, 'brickD', ink=False)
    # the octagon's collision: a cross of two boxes and a square in the middle (no invisible corners)
    ap = R * 0.92
    for (hx, hy) in ((ap, ap * 0.414), (ap * 0.414, ap), (ap * 0.7, ap * 0.7)):
        k.col(-hx, hx, -hy, hy, STAGE - 0.12, STAGE, True)
        k.col(-hx, hx, -hy, hy, 0.0, STAGE - 0.12)
    # steps: four risers of 0.275 m down to the street on the -Y side (between two lacework rails)
    for i in range(3):
        z = STAGE - 0.275 * (i + 1)
        y0 = -R - 0.5 * (i + 1)
        w = 0.9 - 0.015 * i
        k.bb(-w, w, y0, -R + 0.2, 0.0, z + 0.004, 'trimA')
        k.col(-0.9, 0.9, y0, -R, 0.0, z, True)
    # columns, the lacework railing between them (open at the steps), the frieze ring, the ogee roof
    cols = octo(R - 0.25, STAGE)
    for (x, y, _) in cols:
        k.cylz(x, y, STAGE, STAGE + 2.8, 0.07, 'shopG', seg=8)
        k.cylz(x, y, STAGE + 2.7, STAGE + 2.85, 0.13, 'gold', seg=8, ink=False)
    for i in range(8):
        a, b = cols[i], cols[(i + 1) % 8]
        k.tube((a[0], a[1], STAGE + 2.9), (b[0], b[1], STAGE + 2.9), 0.08, 'shopG', seg=6)
        if i == 5:      # the opening toward the steps (-Y)
            continue
        k.tube((a[0], a[1], STAGE + 0.95), (b[0], b[1], STAGE + 0.95), 0.03, 'shopG', seg=5)
        k.tube((a[0], a[1], STAGE + 0.12), (b[0], b[1], STAGE + 0.12), 0.02, 'shopG', seg=4, ink=False)
        for j in range(5):
            t = (j + 0.5) / 5
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            pts = [(x + (b[0] - a[0]) * 0.08 * math.cos(u), y + (b[1] - a[1]) * 0.08 * math.cos(u), STAGE + 0.53 + 0.3 * math.sin(u)) for u in [m / 8 * TAU for m in range(9)]]
            for p, q in zip(pts, pts[1:]):
                k.tube(p, q, 0.012, 'shopG', seg=3, ink=False, caps=False)
        for j in range(4):   # a diagonal railing's collision in short boxes along it (no invisible corners)
            t0, t1 = j / 4, (j + 1) / 4
            xa, xb = a[0] + (b[0] - a[0]) * t0, a[0] + (b[0] - a[0]) * t1
            ya, yb = a[1] + (b[1] - a[1]) * t0, a[1] + (b[1] - a[1]) * t1
            k.col(min(xa, xb) - 0.05, max(xa, xb) + 0.05, min(ya, yb) - 0.05, max(ya, yb) + 0.05, STAGE, STAGE + 1.0)
    k.hull(octo(R + 0.15, STAGE + 2.9) + octo(R + 0.15, STAGE + 3.25), 'trimA')
    k.hull(octo(R + 0.3, STAGE + 3.25) + octo(R * 0.75, STAGE + 3.55) + octo(R * 0.35, STAGE + 4.6) + octo(R * 0.22, STAGE + 5.2), lambda f: 'copper' if (f.index % 2) else 'copperD')
    k.cylz(0, 0, STAGE + 5.2, STAGE + 5.6, 0.12, 'gold', seg=8)
    k.cylz(0, 0, STAGE + 5.6, STAGE + 6.3, 0.03, 'iron', seg=6)
    # on the stage: music stands, folding chairs, a drum
    rnd = N.seeded(9)
    for i in range(5):
        a = (i - 2) * 0.55 + math.pi / 2
        x, y = math.cos(a) * 1.7, math.sin(a) * 1.7
        k.tube((x, y, STAGE), (x, y, STAGE + 1.05), 0.015, 'iron', seg=4, ink=False)
        with k.at(x, y, STAGE + 1.05, math.degrees(a) + 90):
            k.bx(-0.22, 0.22, -0.01, 0.01, 0.0, 0.3, 'iron', ink=False)
            k.bx(-0.2, 0.2, -0.016, -0.01, 0.04, 0.28, 'paperW', ink=False)
        with k.at(x * 0.7, y * 0.7, STAGE, math.degrees(a) + 90 + rnd.uniform(-15, 15)):
            k.bb(-0.2, 0.2, -0.2, 0.2, 0.44, 0.48, 'wood', ink=False)
            for (lx, ly) in ((0.16, 0.16), (-0.16, 0.16), (0.16, -0.16), (-0.16, -0.16)):
                k.tube((lx, ly, 0.0), (lx, ly, 0.44), 0.012, 'iron', seg=4, ink=False)
            k.bx(-0.2, 0.2, 0.17, 0.2, 0.48, 0.85, 'wood', ink=False)
    k.cylz(0.0, -0.8, STAGE, STAGE + 0.4, 0.32, 'shopR', seg=12)
    k.cylz(0.0, -0.8, STAGE + 0.4, STAGE + 0.44, 0.33, 'paperW', seg=12, ink=False)


# ================================================================ the tram [3, 12] (+ Tram_Top)
TL, TW = 10.6, 2.3


def tram(k):
    """the tram's body: the bogie frames with spoked wheels on the rails, the oxblood lower body and cream window
    band, the windows, folding doors and steps, the headlamps and the fender, the number"""
    for y in (-3.2, 3.2):
        k.bb(-0.9, 0.9, y - 1.0, y + 1.0, 0.25, 0.6, 'iron')
        for sy in (-0.6, 0.6):
            for sx in (-0.72, 0.72):
                k.tube((sx - 0.05, y + sy, 0.36), (sx + 0.05, y + sy, 0.36), 0.36, 'iron', seg=9)
                k.tube((sx - 0.06, y + sy, 0.36), (sx + 0.06, y + sy, 0.36), 0.12, 'steel', seg=8, ink=False)
    k.bb(-TW / 2, TW / 2, -TL / 2 + 0.4, TL / 2 - 0.4, 0.6, 1.55, 'tramR')
    k.bb(-TW / 2 + 0.02, TW / 2 - 0.02, -TL / 2 + 0.4, TL / 2 - 0.4, 1.55, 2.75, 'tramC')
    for s in (-1, 1):
        # the rounded ends: vestibules with their windscreens
        k.hull([(x, s * (TL / 2 - 0.4), z) for x in (-TW / 2, TW / 2) for z in (0.6, 2.75)]
               + [(x * 0.6, s * TL / 2, z) for x in (-TW / 2, TW / 2) for z in (0.6, 2.75)], lambda f: 'tramC' if f.calc_center_median().z > 1.55 else 'tramR')
        with k.at(0, s * (TL / 2 - 0.02), 0, 0 if s < 0 else 180):
            k.pane(-0.55, 0.55, 1.65, 2.55, -0.02, -1)
            k.bx(-0.02, 0.02, -0.035, -0.015, 1.65, 2.55, 'tramR', ink=False)
            k.cylz(0.0, -0.06, 1.0, 1.1, 0.13, 'iron', seg=8)
            k.disc_v((0.0, -0.06 - 0.12, 1.05), (0, -1, 0), 0.1, 'lens', seg=8)
            k.bb(-1.0, 1.0, -0.25, 0.05, 0.42, 0.62, 'iron')
    for sx in (-1, 1):
        x = sx * (TW / 2 + 0.003)
        for i in range(7):
            y = -3.6 + i * 1.2
            if i == 3:
                continue
            with k.at(x, y, 0, -90 * sx):
                k.pane(-0.48, 0.48, 1.7, 2.55, 0.0, -1)
                k.bx(-0.5, 0.5, -0.012, 0.003, 1.62, 1.7, 'tramR', ink=False)
        with k.at(x, 0.0, 0, -90 * sx):
            k.bx(-0.55, 0.55, -0.015, 0.003, 0.65, 2.65, 'iron', ink=False)
            for xx in (-0.27, 0.27):
                k.pane(xx - 0.22, xx + 0.22, 1.5, 2.5, -0.018, -1)
            k.bx(-0.5, 0.5, -0.2, 0.0, 0.35, 0.45, 'iron', ink=False)
            k.bx(-0.48, 0.48, -0.014, 0.003, 1.16, 1.2, 'gold', ink=False)
    for sx in (-1, 1):
        N.ib_text.draw(k, '204', sx * (TW / 2 + 0.003) * 1.002, 2.8, 0.95, 0.3, 'gold', face='x+' if sx > 0 else 'x-', font='display', shadow='ink')
    for s in (-1, 1):
        with k.at(0, s * (TL / 2 - 0.02), 0, 0 if s < 0 else 180):
            N.ib_text.draw(k, '14', 0.0, -0.025, 1.2, 0.22, 'gold', face='y-', font='display', shadow='ink')
    k.col(-TW / 2, TW / 2, -TL / 2, TL / 2, 0.0, 2.8)


def tram_top(k):
    """the tram's roof: the arched roof with its clerestory, the destination boxes, the trolley pole on its base,
    the resistor grids, the bell; the company name on the body's sides"""
    for sx in (-1, 1):
        x = sx * (TW / 2 + 0.003)
        N.ib_text.draw(k, 'STADTWERKE', x * 1.002, -2.6, 0.95, 0.2, 'gold', face='x+' if sx > 0 else 'x-', font='display', shadow='ink')

    k.prism([(-TW / 2 - 0.04, 2.75), (TW / 2 + 0.04, 2.75), (TW / 2 - 0.1, 3.0), (0.4, 3.12), (-0.4, 3.12), (-TW / 2 + 0.1, 3.0)], -TL / 2 + 0.2, TL / 2 - 0.2, 'tramC', axis='y')
    k.bb(-0.42, 0.42, -TL / 2 + 1.0, TL / 2 - 1.0, 3.1, 3.4, 'tramC')
    for i in range(6):
        y = -TL / 2 + 1.6 + i * 1.4
        for sx in (-1, 1):
            with k.at(sx * 0.425, y, 0, -90 * sx):
                k.pane(-0.45, 0.45, 3.16, 3.34, -0.003, -1)
    for s in (-1, 1):
        with k.at(0, s * (TL / 2 - 0.4), 0, 0 if s < 0 else 180):
            k.bb(-0.6, 0.6, -0.2, 0.1, 2.85, 3.25, 'iron')
            k.bx(-0.52, 0.52, -0.205, -0.19, 2.9, 3.2, 'iron', ink=False)
            N.ib_text.draw(k, 'KESSEL ROW', 0.0, -0.21, 2.98, 0.17, 'paperW', face='y-', font='display', maxw=1.0, shadow=None)
    k.bb(-0.35, 0.35, -0.5, 0.5, 3.4, 3.55, 'iron')
    k.tube((0, 0, 3.55), (0.0, -3.4, 5.9), 0.04, 'iron', seg=6)
    k.tube((0.0, -3.4, 5.9), (0.0, -3.5, 6.05), 0.07, 'iron', seg=6)
    for y in (1.5, 3.0):
        k.bb(-0.35, 0.35, y - 0.4, y + 0.4, 3.4, 3.62, 'steelD')
    k.cylz(0.2, -TL / 2 + 0.9, 3.1, 3.25, 0.12, 'gold', seg=8)


# ================================================================ market stalls [3, 2]
def stall(k, v):
    """a market stall: a timber counter with produce trays (apples, oranges, lemons, grapes) or buckets of flowers,
    the striped awning on four posts (repainted per copy), the price boards with chalk prices, crates under it"""
    for x in (-1.4, 1.4):
        for y in (-0.8, 0.8):
            k.bx(x - 0.05, x + 0.05, y - 0.05, y + 0.05, 0.0, 2.45 if y > 0 else 2.15, 'woodD')
    k.bb(-1.45, 1.45, -0.85, 0.2, 0.8, 0.88, 'wood')
    k.bx(-1.4, 1.4, -0.84, -0.78, 0.1, 0.8, 'woodD')
    for i in range(6):
        x = -1.3 + i * 0.52
        k.bx(x, x + 0.04, -0.865, -0.84, 0.12, 0.78, 'wood', ink=False)
    # the awning: striped canvas sloping to the front, a scalloped valance
    n = 8
    for i in range(n):
        x0, x1 = -1.55 + i * 3.1 / n, -1.55 + (i + 1) * 3.1 / n
        k.quad([(x0, -1.05, 2.2), (x1, -1.05, 2.2), (x1, 0.95, 2.5), (x0, 0.95, 2.5)], 'awnR' if i % 2 else 'awnW', (0, -0.15, 1))
        k.quad([(x0, -1.05, 2.2), (x1, -1.05, 2.2), (x1, -1.06, 1.98), ((x0 + x1) / 2, -1.06, 1.92), (x0, -1.06, 1.98)], 'awnR' if i % 2 else 'awnW', (0, -1, 0))
    k.tube((-1.55, -1.05, 2.2), (1.55, -1.05, 2.2), 0.03, 'woodD', seg=6)
    rnd = N.seeded(40 + v)
    if v == 0:
        cols = ['apple', 'orangeF', 'lemon', 'grape', 'leafG']
        for i in range(5):
            x0 = -1.35 + i * 0.54
            k.bx(x0, x0 + 0.5, -0.8, -0.2, 0.88, 0.98, 'woodD', ink=False)
            c = cols[i]
            k.hull([(x0 + 0.04 + 0.42 * a / 3, -0.76 + 0.52 * b / 2, 0.98 + (0.07 if 0 < a < 3 and b == 1 else 0.02)) for a in range(4) for b in range(3)], c, ink=False)
            for j in range(3):
                k.sph(x0 + 0.1 + j * 0.15, -0.5 + rnd.uniform(-0.12, 0.12), 1.06, 0.05, c, seg=(5, 3), ink=False)
            # a chalk price slate on a stick
            k.tube((x0 + 0.25, -0.82, 0.98), (x0 + 0.25, -0.82, 1.2), 0.008, 'woodD', seg=3, ink=False)
            k.bx(x0 + 0.14, x0 + 0.36, -0.84, -0.82, 1.2, 1.34, 'iron', ink=False)
            k.text('%d.%d0' % (1 + i, (i * 3) % 10), 0.05, x0 + 0.25, -0.845, 1.24, 'paperW', font='script', shadow=None)
    else:
        cols = ['awnR', 'lemon', 'posterP', 'clockW', 'orangeF', 'posterB']
        for i in range(6):
            x = -1.2 + i * 0.48
            N.bucket(k, x, -0.5, 0.88, 0.16, 0.26, 'steel', 'steelD')
            for j in range(4):
                a = j / 4 * TAU + i
                fx, fy = x + math.cos(a) * 0.09, -0.5 + math.sin(a) * 0.09
                k.tube((x, -0.5, 1.0), (fx, fy, 1.4 + 0.08 * (j % 2)), 0.008, 'leafD', seg=3, ink=False)
                N.blob(k, rnd, (fx, fy, 1.42 + 0.08 * (j % 2)), 0.06, lambda f, c=cols[(i + j) % 6]: c, n=7, ink=False)
            N.blob(k, rnd, (x, -0.5, 1.2), 0.13, N.leafcol('leafL', 'leaf', 'leafD'), n=8, ink=False)
    N.crate(k, -1.3, -0.6, 0.3, 0.85, 0.0, 0.4, 'wood', 'woodD', lid=False)
    N.crate(k, 0.5, 1.3, 0.3, 0.85, 0.0, 0.4, 'wood', 'woodD', lid=False)
    k.col(-1.5, 1.5, -0.9, 0.9, 0.0, 1.05)


def build_big(pal, ao):
    k = kit(pal).begin(); pavilion(k); k.finish('Landmark_Pavilion', ao=ao)
    k = kit(pal).begin(); bandstand(k); k.finish('Landmark_Bandstand', ao=ao)
    k = kit(pal).begin(); tram(k); k.finish('Tram', ao=ao)
    k = kit(pal).begin(); tram_top(k); k.finish('Tram_Top', ao=ao)
    for v in range(2):
        k = kit(pal).begin(); stall(k, v); k.finish('Stall_' + 'AB'[v], ao=ao)
