"""kit-railyard: the yard's buildings (see ry_base.py).

Landmark_SignalTower [8, 6] + Landmark_SignalTowerTop: ASHCOMBE YARD signal box (zone 1 landmark): a red-brick
  locking room on a blue-brick plinth with tall arched windows and a stone string course, the timber operating floor
  above with windows all round and its nameboard, a hipped slate roof with deep eaves, finials and a chimney; an
  external steel stair up the east side to a railed balcony along the front at 3.6 m (walkable).
Landmark_Roundhouse [36, 10] + Landmark_RoundhouseRoof: the engine shed (zone 2 landmark): five brick stalls in a fan
  round the turntable (origin 20 m north of the turntable centre), arched doorways with fanlights, timber doors (the
  middle stall open on a locomotive's nose), pilasters, a clerestory, a smoke jack over each stall, side windows.
Turntable [20, 20] (no collision): the pit with its ring wall, the circular rail, the radial tracks out to the five
  stalls and the lead track south. TT_Bridge [4, 20]: the turntable's girder bridge with its rails, the end
  carriages, the operator's cabin and the handrails.
WaterTower [6, 6]: a riveted water tank on a tapered brick tower, its catwalk and ladder, the depth gauge, the water
  crane beside it. FuelPoint [8, 4]: two diesel tanks in a bund, pipework, the dispenser and its gantry.
GateFrame / GateShutter: a blue-brick subway portal in the cutting (the exit to the next zone). TrailWall / _B / _C:
  the subway's brick walls (a cable run, a faded mural). Hatch, Stand."""
import math
import random

from ry_base import *  # noqa: F401,F403
import ry_base as B
import mx_lib as X

TRAIL_H = 6.5


def brick_courses(m, x0, x1, y, z0, z1, c='brickD', every=0.45, face=-1):
    z = z0 + every
    while z < z1 - 0.05:
        flat_y(m, x0, x1, y + face * 0.004, z, z + 0.014, c, face=face)
        z += every


def arch_window(m, xc, y, z0, w, h, frame_c='paper', glass='glassD', sill='conc', face=-1, bars=True, brick='brickD'):
    """a tall round-headed window on the plane y: the brick arch (voussoir ring), the glazing with its bars, a sill"""
    r = w / 2
    n = 8
    pts = [(xc - r, z0), (xc + r, z0), (xc + r, z0 + h - r)] + [(xc + math.cos(math.pi * i / n) * r, z0 + h - r + math.sin(math.pi * i / n) * r) for i in range(1, n)] + [(xc - r, z0 + h - r)]
    ring = [(xc + math.cos(math.pi * i / n) * (r + 0.14), z0 + h - r + math.sin(math.pi * i / n) * (r + 0.14)) for i in range(n + 1)]
    inner = [(xc + math.cos(math.pi * i / n) * r, z0 + h - r + math.sin(math.pi * i / n) * r) for i in range(n + 1)]
    for i in range(n):
        poly(m, [(ring[i][0], y + face * 0.008, ring[i][1]), (ring[i + 1][0], y + face * 0.008, ring[i + 1][1]), (inner[i + 1][0], y + face * 0.008, inner[i + 1][1]),
                 (inner[i][0], y + face * 0.008, inner[i][1])], brick if i % 2 else 'brick', (0, face, 0))
    poly(m, [(px, y + face * 0.012, pz) for (px, pz) in pts], frame_c, (0, face, 0))
    # glass set back in the reveal: the frame shows as a border
    gl = [(xc - r + 0.06, z0 + 0.06), (xc + r - 0.06, z0 + 0.06), (xc + r - 0.06, z0 + h - r)] + \
         [(xc + math.cos(math.pi * i / n) * (r - 0.06), z0 + h - r + math.sin(math.pi * i / n) * (r - 0.06)) for i in range(1, n)] + [(xc - r + 0.06, z0 + h - r)]
    poly(m, [(px, y + face * 0.016, pz) for (px, pz) in gl], glass, (0, face, 0))
    if bars:
        for k in range(1, 3):
            xx = xc - r + k * w / 3
            flat_y(m, xx - 0.015, xx + 0.015, y + face * 0.020, z0 + 0.06, z0 + h - 0.1, frame_c, face=face)
        zz = z0 + 0.06
        while zz < z0 + h - r - 0.1:
            zz += 0.42
            flat_y(m, xc - r + 0.06, xc + r - 0.06, y + face * 0.024, zz, zz + 0.025, frame_c, face=face)
    bb(m, xc - r - 0.1, xc + r + 0.1, y + face * 0.1 if face < 0 else y - 0.03, y + 0.03 if face < 0 else y + 0.1, z0 - 0.1, z0, sill, ink=False, ch=0.01)


# ---------------------------------------------------------------- the signal tower
SB_X, SB_Y = 3.0, 2.4      # the brick base's half sizes
BAL = 3.6                  # balcony / operating floor level


def signal_tower(pal, ao):
    m = new(pal)
    # the plinth and the locking room
    bb(m, -SB_X - 0.05, SB_X + 0.05, -SB_Y - 0.05, SB_Y + 0.05, 0.0, 0.59, 'brickB', ch=0.02)
    bb(m, -SB_X, SB_X, -SB_Y, SB_Y, 0.55, BAL, 'brick', ch=0.02)
    for (deg, half, hw) in ((0, SB_X, SB_Y), (90, SB_Y, SB_X), (180, SB_X, SB_Y), (270, SB_Y, SB_X)):
        with at(m, 0.0, 0.0, 0.0, deg=deg):
            yf = -hw
            brick_courses(m, -half, half, yf, 0.6, BAL - 0.2)
            flat_y(m, -half, half, yf - 0.004, 0.58, 0.62, 'conc')
            n = 4 if half > 2.5 else 3
            if deg == 90:
                n = 0
            for k in range(n):
                xc = -half + (k + 0.5) * 2 * half / n
                if deg == 270 and k == 1:
                    continue   # the door is there
                arch_window(m, xc, yf, 1.1, 0.8, 2.1)
            bb(m, -half - 0.08, half + 0.08, yf - 0.12, yf + 0.02, BAL - 0.22 - (0.004 if deg in (90, 270) else 0.0), BAL - 0.02 - (0.004 if deg in (90, 270) else 0.0), 'conc', ink=False, ch=0.015)
    # the door into the locking room on the west side
    with at(m, -SB_X, 0.0, 0.0, deg=-90):
        flat_y(m, -0.5, 0.5, -0.008, 0.6, 2.6, 'signG')
        X.frame(m, -0.5, 0.5, 0.6, 2.6, -0.002, -1, 'paper', w=0.06, d=0.03)
        for k in range(4):
            flat_y(m, -0.42 + k * 0.21, -0.4 + k * 0.21, -0.016, 0.7, 2.5, 'locoBD')
        bb(m, 0.3, 0.36, -0.06, 0.0, 1.5, 1.56, 'steel', ink=False)
        bb(m, -0.7, 0.7, -0.35, -0.004, 0.0, 0.57, 'conc', ch=0.015)
    # the external stair up the east side (rising north to south: bottom at the back) and the front balcony
    cols = [cb(-SB_X, -SB_Y, 0.0, SB_X, SB_Y, BAL)]
    sx0, sx1 = SB_X + 0.08, SB_X + 0.95
    nst = 12
    y_bot, y_top = 2.9, -1.4
    run = (y_bot - y_top) / nst
    for k in range(nst):
        ya = y_bot - k * run
        yb = ya - run
        zt = round((k + 1) * BAL / nst, 3)
        X.hullp(m, [(x, y, z) for x in (sx0, sx1) for (y, z) in ((ya, zt - 0.05), (yb, zt - 0.05), (yb, zt), (ya + 0.02, zt))], 'steelD')
        uq(m, sx0 + 0.02, sx1 - 0.02, yb + 0.01, yb + 0.06, zt + 0.003, 'hazY')
        cols.append(cb(sx0, yb, 0.0, sx1, ya, zt, True))
    for xs in (sx0 - 0.02, sx1 + 0.02):
        X.hullp(m, [(xs + dx, y, z) for dx in (-0.015, 0.015) for (y, z) in ((y_bot + 0.1, 0.0), (y_bot - 0.2, 0.0), (y_top, BAL - 0.25), (y_top, BAL + 0.02))], 'steelD')
    for (yy, zz) in ((y_bot, 0.0), (y_top + 1.4, BAL * 0.66)):
        rod(m, (sx1 + 0.02, yy, 0.0), (sx1 + 0.02, yy, zz), 0.04, 'steelD', ink=False)
    rod(m, (sx1 + 0.03, y_bot, 1.0), (sx1 + 0.03, y_top, BAL + 1.0), 0.025, 'paper', ink=False)
    rod(m, (sx1 + 0.03, y_bot, 0.5), (sx1 + 0.03, y_top, BAL + 0.5), 0.018, 'paper', ink=False)
    for k in range(4):
        t = k / 3
        yy, zz = y_bot + (y_top - y_bot) * t, BAL * t
        rod(m, (sx1 + 0.03, yy, zz), (sx1 + 0.03, yy, zz + 1.0), 0.014, 'paper', ink=False)
    # landing and balcony (steel grating on brackets), railings
    by0, by1 = -SB_Y - 1.3, -SB_Y - 0.02
    bb(m, -SB_X - 0.2, sx1, by0, by1, BAL - 0.08, BAL, 'steelD', ch=0.01)
    bb(m, sx0, sx1, by1 - 0.02, y_top, BAL - 0.08, BAL, 'steelD', ch=0.01)
    for k in range(int((sx1 + SB_X + 0.2) / 0.3)):
        xx = -SB_X - 0.15 + k * 0.3
        uq(m, xx, xx + 0.15, by0 + 0.04, by1 - 0.04, BAL + 0.003, 'ink')
    for xx in (-SB_X + 0.3, -1.0, 1.0, SB_X - 0.3):
        X.tube(m, [(xx, -SB_Y, BAL - 1.0), (xx, by0 + 0.1, BAL - 0.1)], 0.03, 'steelD', seg=5, ink=False)
    cols.append(cb(-SB_X - 0.2, by0, BAL - 0.3, sx1, by1, BAL, True))
    cols.append(cb(sx0, by1 - 0.02, BAL - 0.3, sx1, y_top, BAL, True))
    yr = by0 + 0.03
    for (zz, r) in ((BAL + 1.05, 0.025), (BAL + 0.55, 0.018)):
        rod(m, (-SB_X - 0.18, yr, zz), (sx1 + 0.02, yr, zz), r, 'paper', ink=False)
        rod(m, (-SB_X - 0.18, yr, zz), (-SB_X - 0.18, by1 - 0.2, zz), r, 'paper', ink=False)   # stops short of the cab's cill
    for k in range(8):
        xx = -SB_X - 0.18 + k * (sx1 + SB_X + 0.2) / 7
        rod(m, (xx, yr, BAL), (xx, yr, BAL + 1.05), 0.015, 'paper', ink=False)
    cols.append(cb(-SB_X - 0.2, by0 - 0.05, BAL, sx1 + 0.05, by0 + 0.08, BAL + 1.1))
    make('Landmark_SignalTower', m, ao, cols=cols)

    # ---- the operating floor and the roof
    m = new(pal)
    ox, oy, top = SB_X + 0.15, SB_Y + 0.15, BAL + 3.0
    bb(m, -ox, ox, -oy, oy, BAL, BAL + 0.12, 'timberD', ch=0.02)
    X.cbox(m, -ox + 0.05, ox - 0.05, -oy + 0.05, oy - 0.05, BAL + 0.11, top, 'contW', ch=0.02)
    for (deg, half, hw) in ((0, ox, oy), (90, oy, ox), (180, ox, oy), (270, oy, ox)):
        with at(m, 0.0, 0.0, 0.0, deg=deg):
            yf = -hw + 0.05
            # boarded apron under the windows, then the window band (mullions every 0.7 m), the cill and head
            for k in range(6):
                zz = BAL + 0.15 + k * 0.15
                flat_y(m, -half + 0.05, half - 0.05, yf - 0.003, zz, zz + 0.012, 'concD')
            bb(m, -half, half, yf - 0.1, yf + 0.01, BAL + 1.05 - (0.0 if deg in (0, 180) else 0.004), BAL + 1.13 - (0.0 if deg in (0, 180) else 0.004), 'contW', ink=False, ch=0.01)
            flat_y(m, -half + 0.08, half - 0.08, yf - 0.004, BAL + 1.13, top - 0.3, 'glassD')
            n = int(2 * half / 0.7)
            for k in (range(n + 1) if deg in (0, 180) else range(1, n)):
                xx = -half + 0.08 + k * (2 * half - 0.16) / n
                bb(m, xx - 0.035, xx + 0.035, yf - 0.05, yf + 0.006, BAL + 1.135, top - 0.31, 'contW', ink=False, ch=0.006)
            bb(m, -half + 0.08, half - 0.08, yf - 0.04, yf + 0.003, BAL + 1.95, BAL + 2.0, 'contW', ink=False, ch=0.006)
            bb(m, -half, half, yf - 0.06, yf + 0.01, top - (0.3 if deg in (0, 180) else 0.29), top - (0.0 if deg in (0, 180) else 0.004), 'contW', ink=False, ch=0.01)
            if deg == 0:
                # the nameboard under the windows
                with at(m, 0.0, yf - 0.05, BAL + 0.42):
                    bb(m, -2.4, 2.4, -0.04, 0.0, 0.0, 0.42, 'locoB', ch=0.012)
                    X.frame(m, -2.4, 2.4, 0.0, 0.42, -0.04, -1, 'paper', w=0.025, d=0.008)
                    txt(m, 'ASHCOMBE YARD', 0.26, 0.0, -0.046, 0.08, 'paper', font='serif', maxw=4.4)
                # levers seen through the windows: a row of red, blue and black lever tops
                for k in range(14):
                    xx = -2.6 + k * 0.4
                    c = ('signR', 'signR', 'locoB', 'black', 'hazY')[k % 5]
                    rod(m, (xx, yf + 0.5, BAL + 0.1), (xx + 0.05, yf + 0.45, BAL + 1.45), 0.025, c, seg=5, ink=False)
                    bb(m, xx - 0.03, xx + 0.08, yf + 0.43, yf + 0.47, BAL + 1.42, BAL + 1.5, 'steel', ink=False, ch=0.004)
                bb(m, -2.9, 2.9, yf + 0.7, yf + 1.1, BAL + 1.9, BAL + 2.4, 'timber', ink=False)
                for k in range(10):
                    xx = -2.6 + k * 0.55
                    flat_y(m, xx, xx + 0.4, yf + 0.696, BAL + 2.0, BAL + 2.3, ('paper', 'glass', 'hazY')[k % 3])
            if deg == 90:
                # the door from the landing (east side, front end)
                flat_y(m, -oy + 0.3, -oy + 1.2, yf - 0.009, BAL + 0.135, BAL + 2.2, 'signG')
                X.frame(m, -oy + 0.3, -oy + 1.2, BAL + 0.135, BAL + 2.2, yf - 0.004, -1, 'contW', w=0.05, d=0.02)
                flat_y(m, -oy + 0.45, -oy + 1.05, yf - 0.013, BAL + 1.3, BAL + 2.0, 'glassD')
    # the hipped roof: slate, deep eaves with boards, ridge and hip rolls, finials, the chimney
    ex, ey, rz = ox + 0.55, oy + 0.55, top + 1.9
    pts = [(sx * ex, sy * ey, top + 0.05) for sx in (-1, 1) for sy in (-1, 1)] + [(sx * (ex - ey + 0.4), 0.0, rz) for sx in (-1, 1)] + \
          [(sx * (ex - ey + 0.4), sy * 0.2, rz - 0.15) for sx in (-1, 1) for sy in (-1, 1)]
    X.hullp(m, pts, 'slate')
    for (deg, half, hw) in ((0, ex, ey), (90, ey, ex), (180, ex, ey), (270, ey, ex)):
        with at(m, 0.0, 0.0, 0.0, deg=deg):
            bb(m, -half + (0.0 if deg in (0, 180) else 0.07), half - (0.0 if deg in (0, 180) else 0.07), -hw - 0.02, -hw + 0.06, top - 0.18, top + 0.08, 'contW', ink=False, ch=0.01)
            X.tube(m, [(-half + 0.1, -hw - 0.04, top - 0.02), (half - 0.1, -hw - 0.04, top - 0.02)], 0.06, 'black', seg=6, ink=False)
            # slate courses on this slope
            for k in range(5):
                t = (k + 0.5) / 6
                z = top + 0.05 + t * (rz - top - 0.05)
                hy = -hw + t * (hw - 0.2)
                hx = half - t * (half - (ex - ey + 0.4 if deg in (0, 180) else 0.2))
    for sx in (-1, 1):
        X.ccyl(m, sx * (ex - ey + 0.4), 0.0, rz - 0.05, 0.05, 0.6, 'black', ch=0.01, seg=8, ink=False)
        m.sp((sx * (ex - ey + 0.4), 0.0, rz + 0.62), 0.07, 'black', seg=(8, 5), hull='none')
    rod(m, (-(ex - ey + 0.4), 0.0, rz), ((ex - ey + 0.4), 0.0, rz), 0.06, 'brickB', ink=False)
    with at(m, -1.6, 0.9, 0.0):
        bb(m, -0.35, 0.35, -0.3, 0.3, top - 0.5, rz + 0.97, 'brick', ch=0.02)
        bb(m, -0.42, 0.42, -0.37, 0.37, rz + 0.85, rz + 1.0, 'conc', ink=False, ch=0.015)
        for dx in (-0.15, 0.15):
            X.ccyl(m, dx, 0.0, rz + 1.0, 0.09, 0.35, 'brickD', ch=0.015, seg=10, r_top=0.07)
    make('Landmark_SignalTowerTop', m, ao, cols=[cb(-ox, -oy, BAL, ox, oy, rz)])


# ---------------------------------------------------------------- the roundhouse
TT_Y = -20.0        # turntable centre in the roundhouse's frame
R1, R2 = 18.0, 34.0
STALLS = (-26.0, -13.0, 0.0, 13.0, 26.0)
HALF = 6.5
WALL_H = 6.4


def polar(r, deg, z=0.0):
    a = math.radians(deg)
    return (r * math.sin(a), TT_Y + r * math.cos(a), z)


def seg_boxes(p, q, t, h, n):
    """collision for a thin wall from plan point p to q: n axis-aligned boxes stepped along it, each t either side"""
    out = []
    for k in range(n):
        ax, ay = p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n
        bx_, by = p[0] + (q[0] - p[0]) * (k + 1) / n, p[1] + (q[1] - p[1]) * (k + 1) / n
        out.append(cb(min(ax, bx_) - t, min(ay, by) - t, 0.0, max(ax, bx_) + t, max(ay, by) + t, h))
    return out


def roundhouse(pal, ao):
    m = new(pal)
    cols = []
    for i, th in enumerate(STALLS):
        a0, a1 = th - HALF, th + HALF
        p0, p1 = polar(R1, a0), polar(R1, a1)
        mx_, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
        W = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        with at(m, mx_, my, 0.0, deg=-th):
            hw = W / 2
            # the front wall of the stall: brick jambs either side of a 3.4 m arched doorway, the head filled down to
            # the arch in strips (no open spandrels), a blue-brick plinth, brick courses, a cornice
            dw, dh = 1.7, 5.0
            zc = dh - dw
            jt = WALL_H - (0.02 if i % 2 else 0.05)
            bb(m, -hw, -dw, -0.25, 0.33, 0.0, jt, 'brick', ch=0.015)
            bb(m, dw, hw, -0.25, 0.33, 0.0, jt, 'brick', ch=0.015)
            n = 7
            for k in range(n):
                aa0, aa1 = math.pi * k / n, math.pi * (k + 1) / n
                xa, xb = math.cos(aa1) * dw, math.cos(aa0) * dw
                za, zb = zc + math.sin(aa1) * dw, zc + math.sin(aa0) * dw
                X.hullp(m, [(x, y, z) for y in (-0.25, 0.32) for (x, z) in ((xa, za), (xb, zb), (xa, jt - 0.01), (xb, jt - 0.01))], 'brick', ink=False)
            for (xa, xb) in ((-hw, -dw), (dw, hw)):
                flat_y(m, xa, xb, -0.253, 0.0, 0.7, 'brickB')
                brick_courses(m, xa, xb, -0.25, 0.7, WALL_H - 0.4)
            brick_courses(m, -dw, dw, -0.25, dh + 0.4, WALL_H - 0.4)
            # voussoirs round the arch and the fanlight in it
            for k in range(n):
                aa0, aa1 = math.pi * k / n, math.pi * (k + 1) / n
                r0, r1 = dw - 0.01, dw + 0.35
                poly(m, [(math.cos(aa0) * r1, -0.258, zc + math.sin(aa0) * r1), (math.cos(aa1) * r1, -0.258, zc + math.sin(aa1) * r1),
                         (math.cos(aa1) * r0, -0.258, zc + math.sin(aa1) * r0), (math.cos(aa0) * r0, -0.258, zc + math.sin(aa0) * r0)],
                     'conc' if k == n // 2 else ('brickD' if k % 2 else 'brick'), (0, -1, 0))
            fan = [(-dw, zc)] + [(math.cos(math.pi * (8 - k) / 8) * dw, zc + math.sin(math.pi * (8 - k) / 8) * dw) for k in range(1, 8)] + [(dw, zc)]
            poly(m, [(x, 0.05, z) for (x, z) in fan], 'glassD', (0, -1, 0))
            for k in range(1, 4):
                aa = math.pi * k / 4
                rod(m, (0.0, 0.03, zc), (math.cos(aa) * dw * 0.98, 0.03, zc + math.sin(aa) * dw * 0.98), 0.025, 'paper', seg=4, ink=False)
            rod(m, (-dw + 0.01, 0.025, zc), (dw - 0.01, 0.025, zc), 0.04, 'paper', seg=4, ink=False)
            # a pilaster at the stall's left edge (and the last stall's right), the stone cornice
            for sx in ((-1, 1) if i == len(STALLS) - 1 else (-1,)):
                bb(m, sx * hw - 0.3, sx * hw + 0.3, -0.45, 0.31, 0.0, WALL_H + 0.2, 'brick', ch=0.02)
                flat_y(m, sx * hw - 0.3, sx * hw + 0.3, -0.453, 0.0, 0.7, 'brickB')
                m.bx(sx * hw - 0.34, sx * hw + 0.34, -0.5, 0.27, WALL_H + 0.2, WALL_H + 0.35, 'conc', hull='none', cull='b')
            ct = WALL_H + (0.1 if i % 2 else 0.105)
            bb(m, -hw + 0.004, hw - 0.004, -0.36, 0.29, WALL_H - 0.12 - (0.0 if i % 2 else 0.004), ct, 'conc', ch=0.015)
            # the stall number over the arch
            with at(m, 0.0, -0.36, WALL_H - 0.6):
                bb(m, -0.22, 0.22, -0.02, 0.0, -0.2, 0.2, 'paper', ink=False, ch=0.005)
                txt(m, str(i + 1), 0.28, 0.0, -0.03, -0.14, 'locoB', font='display')
            # doors: a pair of planked leaves with windows and strap hinges; the middle stall stands open
            if i == 2:
                # dark interior, the inspection pit's edge, a locomotive's nose coming out
                bb(m, -dw, dw, 3.0, 3.3, 0.0, dh, 'grime', ink=False)
                flat_z(m, -dw, dw, 0.35, 3.0, 0.004, 'tankK')
                for sx in (-1, 1):
                    flat_x(m, sx * dw * 0.999, 0.35, 3.0, 0.0, dh - 0.6, 'brickD', face=-sx)
                    with at(m, sx * dw, 0.3, 0.0, deg=sx * 100):
                        bb(m, 0.0 if sx > 0 else -dw, dw if sx > 0 else 0.0, -0.08, 0.0, 0.0, dh - dw + 0.1, 'signG', ink=False)
                # the nose: a short hood with lamps and buffers, its cab windows behind
                X.soft_hull(m, [(sx * 0.95, y, z) for sx in (-1, 1) for (y, z) in ((-0.9, 1.25), (-0.9, 2.9), (1.0, 1.25), (1.0, 3.0))], 'locoY', bulge=0.02)
                X.soft_hull(m, [(sx * 1.4, y, z) for sx in (-1, 1) for (y, z) in ((1.0, 1.25), (1.0, 4.3), (2.8, 1.25), (2.8, 4.3))], 'locoY', bulge=0.012)
                for sy in (-1, 1):
                    poly(m, [(sy * 0.12, 0.995, 2.6), (sy * 1.1, 0.995, 2.6), (sy * 1.1, 0.995, 3.6), (sy * 0.12, 0.995, 3.6)], 'glassD', (0, -1, 0))
                    with at(m, sy * 0.55, -0.91, 2.3, rx=90):
                        X.ccyl(m, 0.0, 0.0, 0.0, 0.11, 0.06, 'black', ch=0.01, seg=10, ink=False)
                        X.ccyl(m, 0.0, 0.0, 0.055, 0.08, 0.015, 'paper', ch=0.004, seg=10, ink=False)
                    with at(m, sy * 0.88, -1.0, 1.0, deg=-90):
                        B.buffer(m, 0.0, 0.0, 0.0, side=1, L=0.5)
                bb(m, -1.4, 1.4, -1.1, 3.0, 0.75, 1.25, 'locoB', ch=0.02)
                for k in range(5):
                    xx = -0.9 + k * 0.4
                    poly(m, [(xx, -1.103, 0.78), (xx + 0.16, -1.103, 0.78), (xx + 0.36, -1.103, 1.22), (xx + 0.2, -1.103, 1.22)], 'hazY', (0, -1, 0))
            else:
                for sx in (-1, 1):
                    x0, x1 = (-dw, -0.01) if sx < 0 else (0.01, dw)
                    bb(m, x0, x1, 0.02, 0.12, 0.0, zc, 'signG', ch=0.01)
                    for k in range(int((x1 - x0) / 0.25)):
                        xx = x0 + 0.06 + k * 0.25
                        flat_y(m, xx, xx + 0.014, 0.017, 0.05, zc - 0.05, 'locoBD')
                    for zz in (0.6, zc - 0.7):
                        m.bx(x0 + 0.05, x1 - 0.05, 0.0, 0.025, zz, zz + 0.07, 'black', hull='none', cull='k')
                    flat_y(m, x0 + 0.25, x1 - 0.25, 0.012, zc - 1.3, zc - 0.4, 'glassD')
                    B.pframe(m, x0 + 0.22, x1 - 0.22, zc - 1.33, zc - 0.37, 0.009, 'paper', w=0.04)
                bb(m, 0.08, 0.14, -0.03, 0.02, 1.2, 1.7, 'steel', ink=False)
        ca, sa = math.cos(math.radians(-th)), math.sin(math.radians(-th))
        loc = lambda x, y: (mx_ + x * ca - y * sa, my + x * sa + y * ca)
        cols += seg_boxes(loc(-W / 2, 0.04), loc(W / 2, 0.04), 0.12, WALL_H, 16)
        cols += seg_boxes(loc(-W / 2 - 0.25, -0.2), loc(-W / 2 + 0.25, -0.2), 0.2, WALL_H, 1)
        if i == 2:
            px, py = loc(0.0, 1.0)
            cols.append(cb(px - 1.0, py - 1.0, 0.75, px + 1.0, py + 1.0, 4.4))
    # side walls (radial, from the front out to the back), with three tall windows each
    for sgn in (-1, 1):
        th = sgn * (26.0 + HALF)
        p0, p1 = polar(R1, th), polar(R2, th)
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        deg = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
        with at(m, p0[0], p0[1], 0.0, deg=deg):
            bb(m, 0.0, L, -0.3 if sgn > 0 else -0.05, 0.05 if sgn > 0 else 0.3, 0.0, WALL_H + 1.2, 'brick', ch=0.015)
            face = -1 if sgn > 0 else 1
            yfa = -0.3 if sgn > 0 else 0.3
            for k in range(4):
                xc = 2.5 + k * 3.6
                if face < 0:
                    arch_window(m, xc, yfa, 1.4, 1.6, 3.6)
                else:
                    with at(m, xc, yfa, 0.0, deg=180):
                        arch_window(m, 0.0, 0.0, 1.4, 1.6, 3.6)
            bb(m, 0.0, L, min(yfa, yfa + face * 0.12) - 0.0, max(yfa, yfa + face * 0.12), 0.0, 0.7, 'brickB', ink=False, ch=0.01)
        cols += seg_boxes((p0[0], p0[1]), (p1[0], p1[1]), 0.15, WALL_H, 32)
    # the back wall (out of reach: plain brick, a few windows)
    for k in range(10):
        a0, a1 = -32.5 + k * 6.5, -32.5 + (k + 1) * 6.5
        p0, p1 = polar(R2, a0), polar(R2, a1)
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        deg = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
        with at(m, p0[0], p0[1], 0.0, deg=deg):
            m.bx(-0.02, L + 0.02, -0.3, 0.05, -0.5, WALL_H + 1.4 + (0.005 if k % 2 else 0.0), 'brick', hull='none', cull='b')
    make('Landmark_Roundhouse', m, ao, cols=cols)

    # ---- the roof: a slated fan from the front cornice up to the back, clerestory lights, smoke jacks
    m = new(pal)
    zf, zb, zm = WALL_H + 0.3, WALL_H + 1.4, WALL_H + 2.2
    for k in range(10):
        a0, a1 = -32.5 + k * 6.5, -32.5 + (k + 1) * 6.5
        Rm = 25.0
        f0, f1 = polar(R1 - 0.6, a0, zf), polar(R1 - 0.6, a1, zf)
        m0, m1 = polar(Rm, a0, zm), polar(Rm, a1, zm)
        b0, b1 = polar(R2 + 0.4, a0, zb), polar(R2 + 0.4, a1, zb)
        X.hullp(m, [f0, f1, (m0[0], m0[1], zm - 0.0), (m1[0], m1[1], zm), (f0[0], f0[1], zf - 0.25), (f1[0], f1[1], zf - 0.25), (m0[0], m0[1], zm - 0.25), (m1[0], m1[1], zm - 0.25)], 'slate')
        c0, c1 = polar(Rm + 0.8, a0, zm + 1.0), polar(Rm + 0.8, a1, zm + 1.0)
        X.hullp(m, [m0, m1, c0, c1, (c0[0], c0[1], zm), (c1[0], c1[1], zm)], 'contW')
        # clerestory glazing on the riser (facing the turntable)
        g0, g1 = polar(Rm + 0.3, a0 + 0.5, 0.0), polar(Rm + 0.3, a1 - 0.5, 0.0)
        poly(m, [(g0[0], g0[1] - 0.02, zm + 0.15), (g1[0], g1[1] - 0.02, zm + 0.15), (g1[0], g1[1] - 0.02, zm + 0.85), (g0[0], g0[1] - 0.02, zm + 0.85)], 'glassD', (math.sin(math.radians((a0 + a1) / 2)) * -1, -math.cos(math.radians((a0 + a1) / 2)), 0))
        X.hullp(m, [c0, c1, b0, b1, (c0[0], c0[1], zm + 0.75), (c1[0], c1[1], zm + 0.75), (b0[0], b0[1], zb - 0.25), (b1[0], b1[1], zb - 0.25)], 'slate')
    X.tube(m, [polar(R1 - 0.75, a, zf - 0.08) for a in [-32.5 + j * 5 for j in range(14)]], 0.08, 'black', seg=6, ink=False)
    # a smoke jack over each stall: a hooded timber-and-sheet chimney on the slope
    for th in STALLS:
        p = polar(21.5, th, 0.0)
        zr = zf + (zm - zf) * (21.5 - (R1 - 0.6)) / (25.0 - (R1 - 0.6))
        with at(m, p[0], p[1], zr - 0.2, deg=-th):
            bb(m, -0.7, 0.7, -0.5, 0.5, 0.0, 1.6, 'black', ch=0.03)
            bb(m, -0.4, 0.4, -0.3, 0.3, 1.6, 2.5, 'black', ch=0.02)
            X.hullp(m, [(sx * 0.65, sy * 0.55, 2.55) for sx in (-1, 1) for sy in (-1, 1)] + [(0.0, 0.0, 2.95)], 'slate')
            for sx in (-1, 1):
                rod(m, (sx * 0.38, -0.28, 2.5), (sx * 0.5, -0.45, 2.56), 0.02, 'black', ink=False)
            for k in range(3):
                flat_y(m, -0.68, 0.68, -0.503, 0.3 + k * 0.45, 0.33 + k * 0.45, 'rustD')
    make('Landmark_RoundhouseRoof', m, ao)


def turntable(pal, ao):
    """the pit (r 10 m) with its ring wall and the circular rail, radial tracks to the five stalls (out to 18.6 m) and
    the lead south; origin at the turntable centre (no collision)"""
    m = new(pal)
    R = 10.0
    n = 24
    # pit floor and the ring wall's coping
    pts = [(math.cos(i / n * 2 * math.pi) * (R - 0.4), math.sin(i / n * 2 * math.pi) * (R - 0.4), 0.004) for i in range(n)]
    poly(m, pts, 'concD', (0, 0, 1))
    for i in range(n):
        a0, a1 = i / n * 2 * math.pi, (i + 1) / n * 2 * math.pi
        X.hullp(m, [(math.cos(a) * r, math.sin(a) * r, z) for a in (a0, a1) for (r, z) in ((R - 0.4, 0.0), (R - 0.4, 0.2), (R + 0.25, 0.2), (R + 0.25, 0.0))], 'conc', ink=False)
        # the circular rail in the pit, its blocks
        X.hullp(m, [(math.cos(a) * r, math.sin(a) * r, z) for a in (a0, a1) for (r, z) in ((R - 1.0, 0.0), (R - 1.0, 0.15), (R - 0.9, 0.15), (R - 0.9, 0.0))], 'rust', ink=False)
        if i % 2 == 0:
            a = (a0 + a1) / 2
            with at(m, math.cos(a) * (R - 0.95), math.sin(a) * (R - 0.95), 0.0, deg=math.degrees(a)):
                bb(m, -0.2, 0.2, -0.12, 0.12, 0.0, 0.06, 'timber', ink=False, ch=0.01)
    # grime and puddle marks on the pit floor, the centre pivot
    for k in range(5):
        cx, cy = math.cos(k * 1.3) * 5.0, math.sin(k * 1.3) * 4.0
        poly(m, [(cx + math.cos(a) * 1.2 * (1 + 0.3 * math.sin(a * 3 + k)), cy + math.sin(a) * 0.8, 0.008) for a in [j / 10 * 2 * math.pi for j in range(10)]], 'grime', (0, 0, 1))
    X.ccyl(m, 0.0, 0.0, 0.0, 1.2, 0.25, 'conc', ch=0.04, seg=16)
    X.ccyl(m, 0.0, 0.0, 0.25, 0.5, 0.2, 'steelD', ch=0.03, seg=12)
    # radial tracks: to the stalls (north) and the lead (south)
    def radial(deg, r0, r1):
        a = math.radians(deg)
        ux, uy = math.sin(a), math.cos(a)
        L = r1 - r0
        dz = 0.006 if int(abs(deg) / 13) % 2 else 0.0
        with at(m, ux * (r0 + r1) / 2, uy * (r0 + r1) / 2, dz, deg=90 - deg):
            B.ballast_bed(m, -L / 2, L / 2, rnd=random.Random(int(deg) + 50), stones=3)
            k = 0
            x = -L / 2 + 0.33
            while x < L / 2:
                m.bx(-0.12 + x, 0.12 + x, -1.3, 1.3, 0.04, 0.17, 'conc', hull='none', cull='b')
                x += 0.8
                k += 1
            for sy in (-1, 1):
                B.rail(m, -L / 2, L / 2, sy * GAUGE / 2, RAILTOP - 0.17)
    for th in STALLS:
        radial(th, R + 0.3, R1 + 0.6 + (3.2 if th == 0 else 0.0))
    radial(180.0, R + 0.3, R + 0.3 + 6.0)
    make('Turntable', m, ao)


def tt_bridge(pal, ao):
    """the turntable bridge (20 m, along Y): two deep plate girders with stiffeners, the deck between them with its
    rails, the end carriages on the circular rail, a small operator's cabin at the north end, handrails"""
    m = new(pal)
    L = 19.4
    hl = L / 2
    for sx in (-1, 1):
        x = sx * 1.05
        # the girder: deepest in the middle (fish-bellied)
        prof = [(-hl, 0.35), (-hl + 1.0, 0.25), (-2.0, 0.05), (2.0, 0.05), (hl - 1.0, 0.25), (hl, 0.35), (hl, 1.14), (-hl, 1.14)]
        m.prism(prof, x - 0.08, x + 0.08, ['black'])
        for k in range(13):
            yy = -hl + 0.7 + k * (L - 1.4) / 12
            bb(m, x + sx * 0.08 - 0.03, x + sx * 0.08 + 0.03, yy - 0.05, yy + 0.05, 0.3 if abs(yy) > 2 else 0.1, 1.12, 'black', ink=False, ch=0.006)
        bb(m, x - 0.2, x + 0.2, -hl + 0.02, hl - 0.02, 1.12, 1.2, 'black', ink=False, ch=0.01)
        for yy in (-hl + 0.4, hl - 0.4):
            bb(m, x - 0.25, x + 0.25, yy - 0.5, yy + 0.5, 0.05, 0.4, 'steelD', ink=False)
            with at(m, x, yy, 0.2, ry=90):
                X.ccyl(m, 0.0, 0.0, -0.06, 0.2, 0.12, 'steelD', ch=0.02, seg=12, ink=False)
    bb(m, -0.96, 0.96, -hl + 0.05, hl - 0.05, 0.95, 1.05, 'timber', ch=0.01)
    for k in range(int(L / 0.6)):
        yy = -hl + 0.3 + k * 0.6
        m.bx(-1.23, 1.23, yy - 0.1, yy + 0.1, 1.05, 1.15, 'timberD', hull='none', cull='b')
    for sy in (-1, 1):
        with at(m, sy * GAUGE / 2, 0.0, 0.0, deg=90):
            B.rail(m, -hl, hl, 0.0, 1.15)
    for sx in (-1, 1):
        for k in range(8):
            yy = -hl + 0.3 + k * (L - 0.6) / 7
            rod(m, (sx * 1.3, yy, 1.15), (sx * 1.3, yy, 2.1), 0.022, 'hazY', ink=False)
        rod(m, (sx * 1.3, -hl + 0.3, 2.1), (sx * 1.3, hl - 0.3, 2.1), 0.025, 'hazY', ink=False)
        rod(m, (sx * 1.3, -hl + 0.3, 1.6), (sx * 1.3, hl - 0.3, 1.6), 0.018, 'hazY', ink=False)
    # the operator's cabin on an outrigger at the north end
    with at(m, 1.9, hl - 1.6, 0.0):
        bb(m, -0.6, 0.6, -0.8, 0.8, 0.95, 1.05, 'steelD', ink=False)
        X.cbox(m, -0.55, 0.55, -0.75, 0.75, 1.05, 3.1, 'signG', ch=0.02)
        for (deg, h) in ((0, 0.55), (90, 0.75), (180, 0.55), (270, 0.75)):
            with at(m, 0.0, 0.0, 0.0, deg=deg):
                yf = -(0.75 if deg in (0, 180) else 0.55)
                flat_y(m, -h + 0.1, h - 0.1, yf - 0.004, 2.0, 2.8, 'glassD')
                X.frame(m, -h + 0.1, h - 0.1, 2.0, 2.8, yf - 0.002, -1, 'paper', w=0.03, d=0.01)
        X.hullp(m, [(sx * 0.7, sy * 0.9, 3.1) for sx in (-1, 1) for sy in (-1, 1)] + [(sx * 0.6, 0.0, 3.35) for sx in (-1, 1)], 'slate')
        rod(m, (0.2, 0.0, 3.3), (0.2, 0.0, 3.7), 0.04, 'black', ink=False)
    make('TT_Bridge', m, ao, cols=[cb(-1.35, -hl, 0.0, 1.35, hl, 1.2), cb(1.3, hl - 2.4, 0.0, 2.5, hl - 0.8, 3.35)])


# ---------------------------------------------------------------- water tower and fuel point
def water_tower(pal, ao):
    m = new(pal)
    rnd = random.Random(141)
    # the tapered brick tower with its arched door and a window, the stone band
    X.hullp(m, [(sx * w, sy * w, z) for (w, z) in ((1.9, 0.0), (1.6, 5.2)) for sx in (-1, 1) for sy in (-1, 1)], 'brick')
    for deg in (0, 90, 180, 270):
        with at(m, 0.0, 0.0, 0.0, deg=deg):
            with at(m, 0.0, -1.9, 0.0, rx=-3.3):
                for k in range(10):
                    z = 0.6 + k * 0.45
                    w = 1.9 - 0.3 * z / 5.2
                    flat_y(m, -w + 0.02, w - 0.02, -0.004, z, z + 0.014, 'brickD')
            if deg == 0:
                with at(m, 0.0, -1.9, 0.0, rx=-3.3):
                    arch_window(m, 0.0, -0.002, 0.0, 1.1, 2.5, frame_c='signG', glass='signG', bars=False)
                    for k in range(5):
                        flat_y(m, -0.45 + k * 0.22, -0.43 + k * 0.22, -0.022, 0.1, 2.0, 'locoBD')
            if deg == 180:
                with at(m, 0.0, -1.75, 2.6, rx=-3.3):
                    arch_window(m, 0.0, -0.002, 0.0, 0.6, 1.2)
    bb(m, -2.0, 2.0, -2.0, 2.0, 0.0, 0.5, 'brickB', ch=0.02)
    bb(m, -1.75, 1.75, -1.75, 1.75, 5.1, 5.35, 'conc', ch=0.02)
    # steel bearers and the riveted tank
    for k in range(4):
        x = -1.65 + k * 1.1
        bb(m, x - 0.1, x + 0.1, -2.3, 2.3, 5.35, 5.65, 'black', ch=0.01)
    T0, T1 = 5.65, 8.4
    X.cbox(m, -2.4, 2.4, -2.4, 2.4, T0, T1, 'tankK', ch=0.04)
    for deg in (0, 90, 180, 270):
        with at(m, 0.0, 0.0, 0.0, deg=deg):
            for k in range(1, 4):
                xx = -2.4 + k * 1.2
                bb(m, xx - 0.03, xx + 0.03, -2.43, -2.39, T0 + 0.05, T1 - 0.05, 'tankK', ink=False, ch=0.006)
                for j in range(5):
                    flat_y(m, xx - 0.075, xx - 0.045, -2.432, T0 + 0.19 + j * 0.5, T0 + 0.22 + j * 0.5, 'steelD')
            flat_y(m, -2.38, 2.38, -2.405, T0 + 1.35, T0 + 1.38, 'steelD')
            for _ in range(2):
                xx = rnd.uniform(-2.0, 2.0)
                flat_y(m, xx, xx + 0.08, -2.408, T0 + 0.1, T1 - 0.6 - rnd.uniform(0, 1), 'rust')
            if deg == 0:
                txt(m, 'ASHCOMBE', 0.38, 0.0, -2.412, T0 + 1.6, 'paper', font='serif', maxw=4.0)
                txt(m, 'No. 2', 0.26, 0.0, -2.412, T0 + 0.7, 'paper', font='serif')
    # walkway round the top with its railing, the ladder up the tower, the depth gauge
    bb(m, -2.8, 2.8, -2.8, 2.8, T1 - 0.05, T1 + 0.03, 'steelD', ch=0.01)
    for (a, b) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
        rod(m, (a[0] * 2.75, a[1] * 2.75, T1 + 1.0), (b[0] * 2.75, b[1] * 2.75, T1 + 1.0), 0.025, 'black', ink=False)
        rod(m, (a[0] * 2.75, a[1] * 2.75, T1 + 0.5), (b[0] * 2.75, b[1] * 2.75, T1 + 0.5), 0.018, 'black', ink=False)
        for k in range(2):
            t = k / 2
            p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            rod(m, (p[0] * 2.71, p[1] * 2.71, T1), (p[0] * 2.71, p[1] * 2.71, T1 + 1.0), 0.02, 'black', ink=False)
    with at(m, 0.0, 0.0, 0.0, deg=-90):
        B.ladder_rungs(m, 0.9, -2.45, 0.3, T1 + 0.9, w=0.45, c='black', every=0.45)
        for z in (1.5, 3.5):
            rod(m, (0.9, -1.9 + 0.3 * z / 5.2, z), (0.9, -2.45, z), 0.02, 'black', ink=False)
    with at(m, -2.42, -1.0, T0 + 0.2, deg=-90):
        bb(m, -0.15, 0.15, -0.04, 0.0, 0.0, 2.2, 'paper', ink=False)
        for k in range(8):
            flat_y(m, -0.12, -0.02 if k % 2 else 0.05, -0.044, 0.2 + k * 0.25, 0.22 + k * 0.25, 'ink')
        X.hullp(m, [(-0.2, -0.06, 1.55), (0.2, -0.06, 1.55), (0.0, -0.06, 1.45), (-0.2, -0.04, 1.55), (0.2, -0.04, 1.55), (0.0, -0.04, 1.45)], 'signR', ink=False)
    # the water crane beside the tower: a fluted column, the swinging arm, the leather bag, the valve wheel
    with at(m, 2.2, -2.3, 0.0):
        X.ccyl(m, 0.0, 0.0, 0.0, 0.32, 0.3, 'black', ch=0.04, seg=12)
        X.ccyl(m, 0.0, 0.0, 0.3, 0.18, 3.3, 'black', ch=0.02, seg=12, r_top=0.15)
        UH.band(K(m), 0.0, 0.0, 3.4, 0.0, 0.22, 0.12, 'black', seg=12)
        X.tube(m, [(0.0, 0.0, 3.55), (0.0, 0.0, 3.8), (-0.5, -0.3, 3.85), (-1.6, -0.9, 3.6)], 0.12, 'black', seg=10)
        X.tube(m, [(-1.6, -0.9, 3.6), (-1.65, -0.95, 3.0), (-1.55, -0.9, 2.2)], 0.11, 'timberD', seg=8)
        rod(m, (0.0, 0.0, 3.85), (-1.3, -0.75, 4.3), 0.02, 'black', ink=False)
        with at(m, 0.25, 0.0, 1.2, ry=90):
            UH.band(K(m), 0.0, 0.0, 0.0, 0.18, 0.21, 0.03, 'signR', seg=12)
            for i in range(4):
                a = i / 4 * 2 * math.pi
                rod(m, (0.0, 0.0, 0.015), (math.cos(a) * 0.19, math.sin(a) * 0.19, 0.015), 0.012, 'signR', ink=False)
    make('WaterTower', m, ao, cols=[cb(-2.0, -2.0, 0.0, 2.0, 2.0, T1), cb(1.85, -2.65, 0.0, 2.55, -1.95, 3.6)])


def fuel_point(pal, ao):
    m = new(pal)
    # the bund: a low concrete wall round two horizontal tanks on saddles
    for (x0, x1, y0, y1) in ((-3.6, 3.6, -1.8, -1.6), (-3.6, 3.6, 1.6, 1.8), (-3.6, -3.4, -1.6, 1.6), (3.4, 3.6, -1.6, 1.6)):
        bb(m, x0, x1, y0, y1, 0.0, 0.7, 'conc', ch=0.02)
    uq(m, -3.4, 3.4, -1.6, 1.6, 0.02, 'grime')
    for (x, c, word) in ((-1.7, 'signG', 'GAS OIL'), (1.7, 'signG', 'GAS OIL')):
        with at(m, x, 0.0, 1.5, ry=90):
            X.ccyl(m, 0.0, 0.0, -1.4, 1.0, 2.8, c, ch=0.08, seg=18)
            for z in (-1.0, 1.0):
                UH.band(K(m), 0.0, 0.0, z, 0.99, 1.02, 0.06, 'black', seg=18)
        for dx in (-0.9, 0.9):
            X.hullp(m, [(x + dx + sx * 0.12, sy * w, z) for sx in (-1, 1) for (sy, w, z) in ((-1, 0.8, 0.0), (1, 0.8, 0.0), (-1, 0.75, 0.8), (1, 0.75, 0.8))], 'black')
        X.ccyl(m, x, 0.0, 2.45, 0.2, 0.25, 'steelD', ch=0.03, seg=10)
        X.ccyl(m, x + 0.6, 0.3, 2.4, 0.06, 0.5, 'steel', ch=0.01, seg=8, ink=False)
        with at(m, x, -1.0, 1.5):
            bb(m, -0.5, 0.5, -0.02, 0.0, -0.18, 0.18, 'paper', ink=False)
            txt(m, word, 0.16, 0.0, -0.022, -0.08, 'signG', font='display')
    # pipework over the bund wall to the dispenser, the dispenser cabinet and its hose reel
    X.tube(m, [(-1.7, 0.6, 2.4), (-1.7, 0.6, 2.75), (3.0, 0.6, 2.75), (3.0, 2.2, 2.75), (3.0, 2.2, 0.3)], 0.06, 'steelD', seg=8)
    X.tube(m, [(1.7, 0.6, 2.4), (1.7, 0.6, 2.75)], 0.06, 'steelD', seg=8)
    for x in (-1.7, 0.6, 3.0):
        rod(m, (x, 0.6, 2.75), (x, 0.6, 0.7), 0.04, 'black', ink=False)
    with at(m, 3.0, 1.9, 0.0):
        bb(m, -0.4, 0.4, -0.15, 0.15, 0.0, 1.6, 'signR', ch=0.02)
        flat_y(m, -0.3, 0.3, -0.153, 1.0, 1.45, 'paper')
        txt(m, '0042.7', 0.08, 0.0, -0.156, 1.25, 'ink', font='display')
        X.tube(m, [(0.4, 0.0, 1.0), (0.6, -0.2, 0.7), (0.5, -0.4, 0.2), (0.2, -0.5, 0.05)], 0.03, 'tankK', seg=6, ink=False)
    # the warning sign on the bund wall
    with at(m, -0.2, -1.81, 0.1):
        bb(m, -0.5, 0.5, -0.02, 0.0, 0.0, 0.55, 'paper', ink=False)
        X.frame(m, -0.5, 0.5, 0.0, 0.55, -0.02, -1, 'signR', w=0.025, d=0.01)
        A = X.art('ink', 0.05)
        A.form(UK.circ(0.0, 0.0, 1.0, n=18), 'signR', lo='wagRD')
        A.form(UK.circ(0.0, 0.0, 0.78, n=18), 'paper', ol=False)
        A.form([(-0.55, -0.1), (0.4, -0.1), (0.4, 0.05), (-0.55, 0.05)], 'contW', lo='concD')
        A.form(UK.circ(0.5, -0.02, 0.1, n=8), 'contO', hi='hazY')
        A.flat([(-0.6, -0.6), (0.6, 0.6), (0.48, 0.72), (-0.72, -0.48)], 'signR')
        X.draw_art(m, A, -0.28, 0.28, -0.021, 0.2)
        txt(m, 'NO SMOKING', 0.09, 0.18, -0.03, 0.32, 'signR', font='display', maxw=0.5)
        txt(m, 'DIESEL', 0.08, 0.18, -0.03, 0.12, 'ink', font='display')
    make('FuelPoint', m, ao, cols=[cb(-3.6, -1.8, 0.0, 3.6, 1.8, 0.7), cb(-2.9, -1.0, 0.0, 2.9, 1.0, 2.6), cb(2.6, 1.7, 0.0, 3.5, 2.1, 1.6)])


# ---------------------------------------------------------------- gate, trail, hatch, stand
def gate_frame(pal, ao):
    """a blue-brick subway portal 5 m wide in the cutting face (to the trail's full height): the arched opening
    over the 3 m shutter, rusticated quoins, a stone keystone and coping, a cast iron name plate"""
    m = new(pal)
    H = TRAIL_H
    yf = -0.6
    for sx in (-1, 1):
        bb(m, sx * 1.55 if sx > 0 else -2.5, 2.5 if sx > 0 else -1.55, yf, 0.58, 0.0, H - 0.05, 'brickB', ch=0.02)
    X.hullp(m, [(x, y, z) for x in (-1.55, 1.55) for y in (yf, 0.58) for z in (3.4, H - 0.05)], 'brickB')
    brick_courses(m, -2.5, -1.6, yf, 0.3, H - 0.4, c='slate', every=0.3)
    brick_courses(m, 1.6, 2.5, yf, 0.3, H - 0.4, c='slate', every=0.3)
    for sx in (-1, 1):
        for k in range(9):
            z = 0.2 + k * 0.62
            w = 0.5 if k % 2 else 0.32
            x0 = sx * 1.55
            m.bx(min(x0, x0 + sx * w), max(x0, x0 + sx * w), yf - 0.04, yf + 0.02, z, z + 0.55, 'conc', hull='none', cull='k')
    # the arch: a ring of stone voussoirs, the keystone
    zc, r0, r1 = 3.4 - 1.5, 1.5, 1.95
    n = 11
    for k in range(n):
        a0, a1 = math.pi * k / n, math.pi * (k + 1) / n
        ro = r1 + (0.15 if k == n // 2 else 0.0)
        pts = []
        for a in (a0 + 0.01, a1 - 0.01):
            for r in (r0, ro):
                for y in (yf - 0.05, yf + 0.3):
                    pts.append((math.cos(a) * r, y, 1.9 + math.sin(a) * r * 1.0))
        X.hullp(m, pts, 'conc' if k == n // 2 else 'concD', ink=False)
    bb(m, -2.65, 2.65, yf - 0.12, 0.7, H - 0.3, H, 'conc', ch=0.03)
    bb(m, -2.6, 2.6, yf - 0.08, 0.6, H - 1.1, H - 0.95, 'conc', ink=False, ch=0.01)
    with at(m, 0.0, yf - 0.05, 4.3):
        bb(m, -1.3, 1.3, -0.04, 0.0, 0.0, 0.5, 'black', ch=0.012)
        X.frame(m, -1.3, 1.3, 0.0, 0.5, -0.04, -1, 'paper', w=0.03, d=0.01)
        txt(m, 'ENGINE SHED  ->', 0.2, 0.0, -0.046, 0.14, 'paper', font='serif', maxw=2.3)
    # lamp bracket over the arch (an unlit gas lamp's lantern)
    X.tube(m, [(1.9, yf, 3.7), (1.9, yf - 0.45, 3.7), (1.9, yf - 0.45, 3.6)], 0.02, 'black', seg=5, ink=False)
    with at(m, 1.9, yf - 0.45, 3.2):
        X.hullp(m, [(sx * 0.12, sy * 0.12, z) for sx in (-1, 1) for sy in (-1, 1) for z in (0.0, 0.3)] + [(0.0, 0.0, 0.42)], 'black', ink=False)
        X.hullp(m, [(sx * 0.1, sy * 0.1, z) for sx in (-1, 1) for sy in (-1, 1) for z in (0.03, 0.27)], 'glass', ink=False)
    make('GateFrame', m, ao, cols=[cb(-2.5, yf, 0.0, -1.5, 0.6, H), cb(1.5, yf, 0.0, 2.5, 0.6, H), cb(-1.5, yf, 3.4, 1.5, 0.6, H)])


def gate_shutter(pal, ao):
    X.shutter(F, pal, 'GateShutter', 'signG', 'grassD', 'hazY', 'black', label='SHED', label_c='paper', label_bg='locoB')


def trail_wall(pal, ao, name, kind):
    """the subway / cutting wall: 1 m along Blender Y, the trail to +X; blue brick on a plinth, a coping, piers"""
    m = new(pal)
    rnd = random.Random({'A': 151, 'B': 152, 'C': 153}[kind])
    with at(m, 0.0, 0.0, 0.0, deg=90):
        yf = -0.25
        m.bx(-0.5, 0.5, yf, 0.5, 0.0, TRAIL_H - 0.05, 'brickB', hull='none', cull='klr')
        brick_courses(m, -0.5, 0.5, yf, 0.6, TRAIL_H - 0.4, c='slate', every=0.3)
        flat_y(m, -0.5, 0.5, yf - 0.003, 0.0, 0.55, 'concD')
        bb(m, -0.5, 0.5, yf - 0.1, 0.49, TRAIL_H - 0.25, TRAIL_H, 'conc', ink=False, ch=0.02)
        if kind == 'A':
            bb(m, -0.22, 0.22, yf - 0.18, yf + 0.01, 0.02, TRAIL_H - 0.25, 'brickB', ch=0.02)
            bb(m, -0.26, 0.26, yf - 0.22, yf + 0.005, 0.0, 0.5, 'conc', ink=False, ch=0.015)
        elif kind == 'B':
            X.tube(m, [(-0.5, yf - 0.07, 2.6), (0.5, yf - 0.07, 2.6)], 0.035, 'tankK', seg=6, ink=False)
            X.tube(m, [(-0.5, yf - 0.12, 2.55), (0.5, yf - 0.12, 2.55)], 0.025, 'signR', seg=6, ink=False)
            bb(m, -0.04, 0.04, yf - 0.16, yf + 0.003, 2.45, 2.72, 'galv', ink=False, ch=0.005)
            # a drain pipe down the wall with its shoe
            X.tube(m, [(0.3, yf - 0.06, TRAIL_H - 0.3), (0.3, yf - 0.06, 0.3), (0.3, yf - 0.2, 0.12)], 0.05, 'black', seg=8, ink=False)
            for z in (1.0, 3.0, 5.0):
                bb(m, 0.24, 0.36, yf - 0.1, yf + 0.003, z, z + 0.05, 'black', ink=False, ch=0.004)
        else:
            # a faded painted mural of a steam engine (the depot's centenary)
            A = X.art('ink', 0.05)
            A.form(UK.rrect(-1.2, -0.55, 1.2, 0.7, 0.1), 'glass', lo='far1')
            UK.m_train(A, 0.0, 0.05, 1.1, 'signG', 'grassD', 'leafL', 'glassD', light='hazY', stripe='signR')
            A.form(UK.circ(0.75, 0.45, 0.16, n=10), 'hazY', hi='paper')
            X.draw_art(m, A, 0.0, 2.5, yf - 0.008, 0.42, clip=(-0.5, 0.5))
        for _ in range(2):
            B.tuft(m, rnd, rnd.uniform(-0.4, 0.4), yf - 0.08, 0.0, rnd.uniform(0.15, 0.3))
    make(name, m, ao)


def hatch(pal, ao):
    X.hatch(F, pal, ao, 'steelD', 'hazY', 'black', word='EXIT')


def stand(pal, ao):
    """a platelayers' tool box: a planked chest with iron corners, a padlock, shovels and a bar leaning on it"""
    m = new(pal)
    bb(m, -0.6, 0.6, -0.3, 0.3, 0.0, 0.62, 'timberL', ch=0.02)
    for k in range(4):
        flat_y(m, -0.53, 0.53, -0.306, 0.1 + k * 0.13, 0.112 + k * 0.13, 'timber')
    X.hullp(m, [(sx * 0.63, sy * 0.33, z) for sx in (-1, 1) for sy in (-1, 1) for z in (0.62, 0.66)] + [(sx * 0.63, 0.0, 0.72) for sx in (-1, 1)], 'timber')
    for sx in (-1, 1):
        for sy in (-1, 1):
            xa, xb = (0.54, 0.603) if sx > 0 else (-0.603, -0.54)
            ya, yb = (0.24, 0.303) if sy > 0 else (-0.303, -0.24)
            bb(m, xa, xb, ya, yb, 0.0, 0.66, 'black', ink=False, ch=0.004)
    bb(m, -0.05, 0.05, -0.34, -0.3, 0.45, 0.6, 'black', ink=False, ch=0.004)
    X.tube(m, [(-0.02, -0.36, 0.45), (-0.02, -0.4, 0.38), (0.02, -0.4, 0.38), (0.02, -0.36, 0.45)], 0.006, 'steel', seg=4, ink=False)
    txt(m, 'P.W. DEPT', 0.07, 0.0, -0.306, 0.25, 'paper', font='display')
    for (x, y) in ((0.75, -0.1), (0.95, 0.12)):
        rod(m, (x, y, 0.0), (x - 0.12, y, 1.2), 0.018, 'timberL', ink=False)
        X.hullp(m, [(x + dx, y + dy, z) for dx in (-0.13, 0.13) for dy in (-0.01, 0.01) for z in (0.0, 0.25)] + [(x, y + 0.02, -0.03)], 'steelD', ink=False)
    make('Stand', m, ao, cols=[cb(-0.63, -0.33, 0.0, 0.63, 0.33, 0.72)])


def build_buildings(pal, ao):
    signal_tower(pal, ao)
    roundhouse(pal, ao)
    turntable(pal, ao)
    tt_bridge(pal, ao)
    water_tower(pal, ao)
    gate_frame(pal, ao)
    gate_shutter(pal, ao)
    trail_wall(pal, ao, 'TrailWall', 'A')
    trail_wall(pal, ao, 'TrailWall_B', 'B')
    trail_wall(pal, ao, 'TrailWall_C', 'C')
    hatch(pal, ao)
    stand(pal, ao)
