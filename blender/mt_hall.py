"""kit-metro ticket hall: ticket machines (wall banks and back-to-back islands), the fare gates, the DEPARTURES BOARD
(landmark), benches, bins, help points, map totems, queue barriers, planters, vending machines, the coffee cart,
advertising light boxes, the photo booth; the shops' furniture (counters, the cafe's bar and tables, gondolas,
drinks coolers, magazine racks, the freezer, stock shelves) and the ticket office's (desks, safe, lockers, the staff
table). See mt_base.py for the conventions."""
import math
import random

from mt_base import *  # noqa: F401,F403
import mt_base as B
import mt_detail as DET
import mt_struct as MS
import upgrade_shapes_e as UE
import upgrade_shapes_i as UI
import upgrade_shapes_k as UK


def tvm(k, x, face=-1, body='blueD'):
    """one ticket machine 0.86 wide facing -Y (face -1) or +Y, its back at y = 0: a chamfered cabinet with a hooded
    screen, a sloped console with the keypad, the card reader and the coin slot, the ticket and change cup, side
    seams and a plinth"""
    s = face
    ya, yb = sorted((0.0, s * 0.45))
    UK.cbox(k, x - 0.43, x + 0.43, ya, yb, 0.0, 1.85, body, ch=0.025)
    yf = s * 0.45
    k.qy(x - 0.32, x + 0.32, 1.12, 1.6, yf + s * 0.004, s, 'black')
    k.qy(x - 0.3, x + 0.3, 1.7, 1.8, yf + s * 0.004, s, 'mustard')
    # the screen hood
    k.hullp([(x - 0.36, yf - s * 0.007, 1.63), (x + 0.36, yf - s * 0.007, 1.63), (x - 0.36, yf - s * 0.007, 1.67), (x + 0.36, yf - s * 0.007, 1.67),
             (x - 0.36, yf + s * 0.09, 1.63), (x + 0.36, yf + s * 0.09, 1.63)], 'graph', ink=False)
    # the sloped console: keypad, card reader, coin slot
    k.hullp([(xx, yf - s * 0.007, zz) for xx in (x - 0.37, x + 0.37) for zz in (0.9, 1.04)] +
            [(xx, yf + s * 0.13, 0.94) for xx in (x - 0.37, x + 0.37)] + [(xx, yf + s * 0.12, 0.9) for xx in (x - 0.37, x + 0.37)], 'graph', ink=False)
    for j in range(3):              # the keypad: three rows of keys standing out of the slope
        t = 0.03 + j * 0.032
        zt = 1.04 - 0.1 * t / 0.13
        k.bx(x - 0.29, x - 0.13, *sorted((yf + s * (t - 0.01), yf + s * (t + 0.01))), zt - 0.02, zt + 0.008, 'steel', ink=False)
    k.bx(x + 0.08, x + 0.2, *sorted((yf + s * 0.04, yf + s * 0.1)), 1.0, 1.035, 'black', ink=False)
    k.bx(x + 0.22, x + 0.3, *sorted((yf - s * 0.006, yf + s * 0.03)), 1.05, 1.08, 'steelD', ink=False)
    # ticket / change cup: a framed dark recess with a chrome lip
    k.qy(x - 0.3, x - 0.08, 0.6, 0.8, yf + s * 0.004, s, 'black')
    k.bx(x - 0.3, x - 0.08, *sorted((yf - s * 0.003, yf + s * 0.06)), 0.6, 0.625, 'steel', ink=False)
    k.qy(x + 0.1, x + 0.3, 0.6, 0.75, yf + s * 0.004, s, 'black')


def tvm_glow(k, x, face=-1):
    s = face
    k.qy(x - 0.29, x + 0.29, 1.15, 1.57, s * 0.45 + s * 0.008, s, 'scrB')
    k.qy(x - 0.26, x + 0.26, 1.48, 1.54, s * 0.45 + s * 0.012, s, 'blueD')
    for j in range(3):
        k.qy(x - 0.24, x - 0.02, 1.38 - j * 0.07, 1.43 - j * 0.07, s * 0.45 + s * 0.012, s, 'paper')
        k.qy(x + 0.04, x + 0.24, 1.38 - j * 0.07, 1.43 - j * 0.07, s * 0.45 + s * 0.012, s, 'tileC' if j else 'hazard')
    k.qy(x - 0.24, x + 0.24, 1.18, 1.24, s * 0.45 + s * 0.012, s, 'leaf')


def map_panel(k, x0, x1, z0, z1, y, face, framed=True):
    """a small network map on a panel face (the totem and the island ends): card, the lines, a frame"""
    f = face
    _poly = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
    k.poly(_poly, 'paper', (0, f, 0))
    sc = min(x1 - x0, z1 - z0) / 1.92
    map_art_small().draw(k, (x0 + x1) / 2, (z0 + z1) / 2 - 0.06, y, sc, face=f)
    if framed:
        UK.frame(k, x0, x1, z0, z1, y, f, 'steelD', w=0.025, d=0.016)


LINES2 = [('crim', [(-0.9, 0.05), (-0.3, -0.1), (0.3, -0.1), (0.9, -0.25)]), ('blue', [(-0.8, -0.5), (-0.2, -0.3), (0.4, 0.1), (0.85, 0.3)]),
          ('green', [(-0.7, 0.45), (0.0, -0.1), (0.6, -0.55)]), ('mustard', [(-0.9, -0.35), (-0.1, -0.35), (0.0, 0.5)])]


def map_art_small():
    A = UK.Art('black', outline=0.02)
    A.path([(-0.95, -0.22), (-0.4, -0.15), (0.0, -0.26), (0.5, -0.18), (0.95, -0.28)], 0.12, 'glassL')
    for (c, P) in LINES2:
        A.path(P, 0.09, 'black')
        A.path(P, 0.06, c)
    for (x, z) in ((0.1, -0.1), (0.4, 0.1), (0.3, -0.1), (-0.2, -0.3), (-0.1, -0.35)):
        A.flat(UK.circ(x, z, 0.07, n=10), 'black')
        A.flat(UK.circ(x, z, 0.045, n=10), 'paper')
    A.word('METRO NETWORK', 0.0, 0.75, 0.14, 'blueD', maxw=1.6)
    return A


def build_machines(k, ao):
    # wall bank [3, 1]: three machines under one lit header (their backs to the wall at Blender +Y)
    k.begin()
    k.push(0, 0.45, 0)
    for x in (-0.95, 0.0, 0.95):
        tvm(k, x)
    k.pop()
    UK.cbox(k, -1.42, 1.42, -0.0, 0.45, 1.85, 2.2, 'graph', ch=0.02)
    k.fq(-1.3, 1.3, -0.003, 1.9, 2.15, 'blueD')
    k.text('TICKETS  TOP UP', 0.0, -0.006, 1.98, 0.13, 'paper', font='display', maxw=2.4)
    UK.frame(k, -1.3, 1.3, 1.9, 2.15, -0.003, -1, 'steelD', w=0.02, d=0.014)
    DET.tvm_wall_bank(k)
    k.col(-1.42, 1.42, 0.0, 0.5, 0.0, 2.2)
    k.finish('TVM3', ao=ao)
    k.begin()
    k.push(0, 0.45, 0)
    for x in (-0.95, 0.0, 0.95):
        tvm_glow(k, x)
    k.pop()
    k.finish('TVM3_Glow')
    # island [4, 2]: two pairs back to back, map panels on the ends, a header over all
    k.begin()
    for s in (-1, 1):
        for x in (-0.95, 0.0, 0.95):
            tvm(k, x, s)
    for e in (-1, 1):
        xa, xb = sorted((e * 1.4, e * 1.9))
        UK.cbox(k, xa, xb, -0.5, 0.5, 0.0, 2.2, 'graph', ch=0.03)
        k.push(0, 0, 90 if e > 0 else -90)
        map_panel(k, -0.4, 0.4, 0.55, 1.9, -1.9 - 0.004, -1)
        k.pop()
    UK.cbox(k, -1.4, 1.4, -0.48, 0.48, 1.85, 2.15, 'graph', ch=0.02)
    for s in (-1, 1):
        k.qy(-1.3, 1.3, 1.9, 2.1, s * 0.483, s, 'blueD')
        k.text('TICKETS', 0.0, s * 0.486, 2.0, 0.12, 'paper', face='y-' if s < 0 else 'y+', font='display', maxw=2.2, valign='m')
    DET.tvm_island(k)
    k.col(-1.9, 1.9, -0.5, 0.5, 0.0, 2.2)
    k.finish('TVMIsland', ao=ao)
    k.begin()
    for s in (-1, 1):
        for x in (-0.95, 0.0, 0.95):
            tvm_glow(k, x, s)
    k.finish('TVMIsland_Glow')

    # fare gate [2, 1]: one cabinet on the unit's middle (the aisles either side) with round-nosed ends, glass paddles
    # folded open in steel edge frames, the card reader on a sloped top, the lit arrows at both ends
    for name, wide in (('FareGate', False), ('FareWide', True)):
        k.begin()
        L = 0.55
        pts = []
        for e in (-1, 1):
            for i in range(7):
                a = math.pi * i / 6
                px, py = math.cos(a) * 0.16, e * (L - 0.16 + math.sin(a) * 0.16)
                pts += [(px, py, 0.0), (px * 0.96, py * 0.995, 1.02)]
        k.hullp(pts, 'steel')
        top = []
        for e in (-1, 1):
            for i in range(7):
                a = math.pi * i / 6
                px, py = math.cos(a) * 0.17, e * (L - 0.16 + math.sin(a) * 0.17)
                top += [(px, py, 1.02), (px * 0.94, py * 0.99, 1.08)]
        k.hullp(top, 'graph')
        band = []                         # a brushed steel band round the lid's edge
        for e in (-1, 1):
            for i in range(7):
                aa = math.pi * i / 6
                px, py = math.cos(aa) * 0.175, e * (L - 0.16 + math.sin(aa) * 0.175)
                band += [(px, py, 1.032), (px, py, 1.066)]
        k.hullp(band, 'steelD', ink=False)
        # the reader: a tilted pad with a target ring
        k.hullp([(-0.1, -0.2, 1.075), (0.1, -0.2, 1.075), (-0.1, 0.06, 1.075), (0.1, 0.06, 1.075), (-0.1, -0.2, 1.1), (0.1, -0.2, 1.1),
                 (-0.1, 0.06, 1.13), (0.1, 0.06, 1.13)], 'hazard', ink=False)
        for e in (-1, 1):
            k.push(0, 0, 0 if e < 0 else 180)
            k.qy(-0.11, 0.11, 0.74, 0.96, -(L + 0.003), -1, 'black')
            UK.frame(k, -0.11, 0.11, 0.74, 0.96, -(L + 0.003), -1, 'graph', w=0.015, d=0.01)
            k.pop()
        for sx in (-1, 1):
            # paddle folded flat against the cabinet side: a glass leaf in a steel edge, on a hinge post
            ztop = 1.0 if not wide else 1.45
            k.qx(-0.43, 0.23, 0.57, ztop - 0.02, sx * 0.185, sx, 'glassL')
            k.bx(*sorted((sx * 0.17, sx * 0.19)), -0.45, 0.25, 0.55, 0.57, 'steelD', ink=False)
            k.bx(*sorted((sx * 0.17, sx * 0.19)), -0.45, 0.25, ztop - 0.02, ztop, 'steelD', ink=False)
            k.bx(*sorted((sx * 0.17, sx * 0.19)), -0.45, -0.43, 0.57, ztop - 0.02, 'steelD', ink=False)
            k.cyl(sx * 0.18, 0.25, 0.5, 0.025, 0.025, ztop - 0.48, 'graph', seg=6, ink=False) if not wide else None
            # an LED strip along the side
            k.bx(*sorted((sx * 0.157, sx * 0.165)), -0.4, 0.17, 0.96, 0.975, 'scrB', ink=False)
        if wide:
            k.cyl(0, 0, 1.12, 0.05, 0.04, 0.78, 'steelD', seg=8, ink=False)
            UK.cbox(k, -0.3, 0.3, -0.03, 0.03, 1.9, 2.2, 'blue', ch=0.01)
            k.text('WIDE GATE', 0.0, -0.033, 1.98, 0.09, 'paper', font='display', maxw=0.55)
            k.text('WIDE GATE', 0.0, 0.033, 1.98, 0.09, 'paper', face='y+', font='display', maxw=0.55)
        DET.fare_gate(k, L)
        k.col(-0.17, 0.17, -L - 0.01, L + 0.01, 0.0, 1.08)
        k.finish(name, ao=ao)
    k.begin()
    for e in (-1, 1):
        k.push(0, 0, 0 if e < 0 else 180)
        k.poly([(-0.06, -0.559, 0.78), (0.06, -0.559, 0.78), (0.0, -0.559, 0.92)], 'leaf', (0, -1, 0))
        k.pop()
    k.finish('FareGate_Glow')


def build_hall_props(k, ao):
    # bench [3, 1]: three moulded perforated steel seats on a beam between two cast legs, arm rests between the
    # seats, a back of three moulded panels on posts
    k.begin()
    for x in (-1.2, 1.2):
        k.hullp([(x + dx, y, 0.0) for dx in (-0.07, 0.07) for y in (-0.21, 0.21)] + [(x + dx, y, 0.4) for dx in (-0.04, 0.04) for y in (-0.16, 0.18)],
                'graph')
        k.bx(x - 0.05, x + 0.05, -0.2, 0.2, 0.38, 0.42, 'graph', ink=False)
    k.bx(-1.42, 1.42, -0.05, 0.05, 0.36, 0.414, 'graph', ink=False)
    for i, x in enumerate((-0.95, 0.0, 0.95)):
        # the seat pan: a rolled front edge, dished middle
        k.hullp([(x + dx, y, z) for dx in (-0.43, 0.43) for (y, z) in ((-0.24, 0.43), (-0.21, 0.465), (0.0, 0.455), (0.2, 0.47), (0.2, 0.43))], 'steel')
        for r in range(4):
            yy = -0.15 + r * 0.09
            zs = 0.455 + (0.015 * yy / 0.2 if yy > 0 else 0.0)
            k.bx(x - 0.36, x + 0.36, yy - 0.012, yy + 0.012, zs - 0.008, zs + 0.004, 'steelD', ink=False)
        # the back panel, leaning back a little
        k.hullp([(x + dx, y, z) for dx in (-0.42, 0.42) for (y, z) in ((0.18, 0.5), (0.22, 0.5), (0.2, 0.84), (0.24, 0.84))], 'steel')
        for r in range(3):
            zz = 0.58 + r * 0.08
            yb = 0.18 + (zz - 0.5) / 0.34 * 0.02
            k.bx(x - 0.34, x + 0.34, yb - 0.006, yb + 0.004, zz - 0.012, zz + 0.012, 'steelD', ink=False)
    for x in (-0.475, 0.475):      # arm rests between the seats
        k.bx(x - 0.025, x + 0.025, -0.05, 0.03, 0.42, 0.62, 'graph', ink=False)
        k.hullp([(x + dx, y, z) for dx in (-0.03, 0.03) for (y, z) in ((-0.2, 0.6), (-0.17, 0.64), (0.18, 0.64), (0.18, 0.6))], 'graph', ink=False)
    for x in (-1.4, 1.4):
        k.bx(x - 0.03, x + 0.03, 0.16, 0.24, 0.42, 0.86, 'graph', ink=False)
    for x in (-1.2, 1.2):
        k.bx(x - 0.09, x + 0.09, -0.24, 0.24, 0.0, 0.016, 'steelD', ink=False)
    k.bx(-1.445, 1.445, 0.21, 0.27, 0.84, 0.866, 'graph', ink=False)
    k.col(-1.45, 1.45, -0.24, 0.24, 0.0, 0.47)
    k.col(-1.45, 1.45, 0.18, 0.24, 0.47, 0.85)
    k.finish('Bench', ao=ao)
    # bin (1 cell): a slatted steel drum on a base ring, the domed hood with its posting slot, a liner rim and a
    # recycling plate
    k.begin()
    k.cyl(0, 0, 0.0, 0.25, 0.25, 0.05, 'graph', seg=12)
    k.cyl(0, 0, 0.05, 0.235, 0.24, 0.8, 'steelD', seg=12)
    for i in range(12):
        a = (i + 0.5) / 12 * 2 * math.pi
        k.bxr(math.cos(a) * 0.24, math.sin(a) * 0.24, 0.45, 0.02, 0.05, 0.68, 'steel', rot=(0, 0, math.degrees(a)), ink=False)
    k.cyl(0, 0, 0.85, 0.262, 0.262, 0.03, 'steel', seg=12)
    k.hullp([(math.cos(a / 12 * 6.283) * 0.255, math.sin(a / 12 * 6.283) * 0.255, 0.88) for a in range(12)] +
            [(math.cos(a / 12 * 6.283) * 0.17, math.sin(a / 12 * 6.283) * 0.17, 0.97) for a in range(12)], 'steel')
    k.hullp([(-0.13, -0.235, 0.89), (0.13, -0.235, 0.89), (-0.13, -0.17, 0.96), (0.13, -0.17, 0.96), (-0.13, -0.2, 0.88), (0.13, -0.2, 0.88)],
            'black', ink=False)
    k.cyl(0, 0, 0.96, 0.08, 0.06, 0.03, 'graph', seg=8, ink=False)
    A = UK.Art('black', outline=0.07)
    for j in range(3):
        a = j / 3 * 2 * math.pi + 0.5
        UK.m_arrow(A, math.cos(a) * 0.4, math.sin(a) * 0.4, 0.42, 'paper', deg=math.degrees(a) + 120)
    k.bx(-0.09, 0.09, -0.266, -0.2, 0.58, 0.76, 'mart', ink=False)
    A.draw(k, 0.0, 0.67, -0.266, 0.07)
    k.col(-0.26, 0.26, -0.26, 0.26, 0.0, 0.97)
    k.finish('Bin', ao=ao)
    # help point (1 cell): a slim blue pillar with the intercom (speaker grille, call button, camera), the lit sign box
    k.begin()
    UK.cbox(k, -0.18, 0.18, -0.12, 0.12, 0.0, 1.9, 'blueD', ch=0.025)
    UK.cbox(k, -0.22, 0.22, -0.14, 0.14, 1.9, 2.25, 'blue', ch=0.02)
    k.fq(-0.11, 0.11, -0.123, 1.18, 1.47, 'graph')
    UK.frame(k, -0.11, 0.11, 1.18, 1.47, -0.123, -1, 'steel', w=0.015, d=0.01)
    UK.grille(k, -0.08, 0.08, 1.33, 1.44, -0.126, -1, 'black', slat=0.01, pitch=0.022)
    k.cyl(0.0, -0.123, 1.24, 0.045, 0.045, 0.012, 'steel', seg=10, rot=(90, 0, 0), ink=False)
    k.cyl(0.0, -0.135, 1.24, 0.032, 0.03, 0.012, 'crim', seg=10, rot=(90, 0, 0), ink=False)
    k.fq(-0.06, 0.06, -0.123, 0.98, 1.1, 'crimD')
    k.text('PRESS', 0.0, -0.127, 1.035, 0.03, 'paper', font='display', valign='m')
    k.cyl(0.0, -0.12, 1.78, 0.04, 0.04, 0.04, 'black', seg=8, rot=(90, 0, 0), ink=False)
    k.sph(0.0, -0.16, 1.78, 0.03, 'graph', seg=(8, 4), ink=False)
    DET.help_point(k)
    k.col(-0.22, 0.22, -0.14, 0.14, 0.0, 2.25)
    k.finish('HelpPt', ao=ao)
    k.begin()
    for s in (-1, 1):
        k.push(0, 0, 0 if s < 0 else 180)
        k.fq(-0.19, 0.19, -0.143, 1.95, 2.2, 'paper')
        sign_icon_help(k, -0.13, 2.075, -0.143, 0.08)
        k.text('HELP', 0.05, -0.152, 2.02, 0.12, 'blueD', font='display', maxw=0.18)
        k.pop()
    k.finish('HelpPt_Glow')
    # map totem (1 cell): double-sided, the network map in a frame on each face, the roundel on a stem on top
    k.begin()
    UK.cbox(k, -0.42, 0.42, -0.12, 0.12, 0.0, 2.1, 'graph', ch=0.03)
    for s in (-1, 1):
        k.push(0, 0, 0 if s < 0 else 180)
        map_panel(k, -0.36, 0.36, 0.7, 1.95, -0.123, -1, framed=False)
        k.pop()
    k.cyl(0, 0, 2.1, 0.045, 0.04, 0.2, 'steelD', seg=8, ink=False)
    UK.ring_solid(k, 0.0, 2.55, 0.165, 0.25, -0.04, 0.04, 'crim', seg=16, ink=False)
    UK.cbox(k, -0.33, 0.33, -0.05, 0.05, 2.48, 2.62, 'blue', ch=0.012)
    for s in (-1, 1):
        k.text('METRO', 0.0, s * 0.053, 2.55, 0.07, 'paper', face='y-' if s < 0 else 'y+', font='display', maxw=0.5, valign='m')
    DET.map_totem(k)
    k.col(-0.42, 0.42, -0.12, 0.12, 0.0, 2.1)
    k.finish('MapTotem', ao=ao)
    # queue barrier [3, 1]: four chrome posts on weighted bases, the retractable belts with their cassettes
    k.begin()
    for x in (-1.3, -0.43, 0.43, 1.3):
        k.cyl(x, 0, 0.0, 0.16, 0.15, 0.025, 'steelD', seg=10, ink=False)
        k.cyl(x, 0, 0.025, 0.15, 0.05, 0.03, 'steelD', seg=10, ink=False, caps=False)
        k.cyl(x, 0, 0.03, 0.03, 0.03, 0.82, 'chrome', seg=8)
        k.cyl(x, 0, 0.85, 0.045, 0.045, 0.08, 'black', seg=8)
        k.cyl(x, 0, 0.93, 0.045, 0.03, 0.025, 'chrome', seg=8, ink=False)
    for (a, b) in ((-1.3, -0.43), (-0.43, 0.43), (0.43, 1.3)):
        k.bx(a + 0.045, b - 0.045, -0.006, 0.006, 0.85, 0.9, 'blue', ink=False)
        k.bx(b - 0.06, b - 0.04, -0.01, 0.01, 0.84, 0.91, 'graph', ink=False)
    k.col(-1.32, 1.32, -0.05, 0.05, 0.0, 0.95)
    k.finish('QueueBar', ao=ao)
    # planter (1 cell): a terrazzo tub with a rim and a foot ring, soil, a leafy shrub of lobed clumps on stems
    k.begin()
    rnd = random.Random(3)
    k.cyl(0, 0, 0.0, 0.36, 0.36, 0.05, 'terrD', seg=14, ink=False)
    k.cyl(0, 0, 0.05, 0.36, 0.42, 0.5, 'terr', seg=14)
    k.cyl(0, 0, 0.55, 0.44, 0.44, 0.06, 'terrD', seg=14)
    k.cyl(0, 0, 0.6, 0.38, 0.38, 0.02, 'woodD', seg=14, ink=False)
    for i in range(5):
        a = i / 5 * 6.283 + 0.3
        k.beam((math.cos(a) * 0.05, math.sin(a) * 0.05, 0.6), (math.cos(a) * 0.2, math.sin(a) * 0.2, 0.95), 0.03, 'woodD', ink=False)
    fc = UI.shade('leafL', 'leaf', 'leafD')
    for i in range(4):
        a = i / 4 * 6.283 + 0.4
        UE.clump(k, rnd, (math.cos(a) * 0.2, math.sin(a) * 0.2, 1.0 + rnd.uniform(-0.08, 0.12)), 0.27, fc, lobes=2, n=8)
    UE.clump(k, rnd, (0, 0, 1.35), 0.25, fc, lobes=3, n=8)
    k.col(-0.42, 0.42, -0.42, 0.42, 0.0, 0.6)
    k.finish('Plant', ao=ao)
    # vending machine (1 cell, front -Y): a chamfered cabinet, the product window in its frame, the keypad and coin
    # panel, the pickup flap, the brand header with its bolt
    k.begin()
    UK.cbox(k, -0.45, 0.45, -0.38, 0.4, 0.0, 1.9, 'crim', ch=0.025)
    k.fq(-0.38, 0.12, -0.383, 0.75, 1.8, 'graph')
    k.fq(0.18, 0.38, -0.383, 0.75, 1.8, 'crimD')
    k.fq(0.2, 0.36, -0.386, 1.2, 1.5, 'black')
    for i in range(3):
        for j in range(4):
            kx, kz = 0.22 + i * 0.05, 1.12 - j * 0.045
            k.bx(kx - 0.015, kx + 0.015, -0.392, -0.38, kz - 0.015, kz + 0.015, 'chrome', ink=False)
    k.bx(0.24, 0.32, -0.395, -0.38, 0.88, 0.9, 'black', ink=False)
    k.bx(0.22, 0.34, -0.395, -0.38, 0.78, 0.84, 'graph', ink=False)
    k.fq(-0.38, 0.38, -0.383, 0.15, 0.5, 'black')
    k.hullp([(-0.3, -0.384, 0.22), (0.3, -0.384, 0.22), (-0.3, -0.384, 0.42), (0.3, -0.384, 0.42), (-0.3, -0.42, 0.24), (0.3, -0.42, 0.24),
             (-0.3, -0.4, 0.42), (0.3, -0.4, 0.42)], 'graph', ink=False)
    UK.hhandle(k, -0.12, 0.12, -0.42, 0.33, 'chrome', off=0.02, t=0.014)
    k.text('FIZZBOLT', -0.05, -0.386, 0.62, 0.1, 'paper', font='display', maxw=0.5)
    A = UK.Art('black', outline=0.06)
    A.form([(-0.2, 0.9), (0.5, 0.9), (0.05, 0.1), (0.45, 0.1), (-0.4, -0.95), (-0.05, -0.15), (-0.45, -0.15)], 'foodY', lo='mustard')
    A.draw(k, 0.32, 0.65, -0.386, 0.07)
    DET.vend(k)
    k.col(-0.45, 0.45, -0.38, 0.4, 0.0, 1.9)
    k.finish('Vend', ao=ao)
    k.begin()
    k.fq(-0.35, 0.09, -0.386, 0.78, 1.77, 'glassL')
    rnd = random.Random(8)
    for j in range(5):
        z = 0.85 + j * 0.19
        k.fq(-0.35, 0.09, -0.389, z - 0.012, z, 'steel')
        for i in range(4):
            c = rnd.choice(['crim', 'blue', 'foodY', 'leaf'])
            xc = -0.29 + i * 0.105
            if j % 2:
                # bottles: a body, a shoulder, the neck and cap
                k.poly([(xc - 0.03, -0.392, z), (xc + 0.03, -0.392, z), (xc + 0.03, -0.392, z + 0.08), (xc + 0.012, -0.392, z + 0.11),
                        (xc + 0.012, -0.392, z + 0.14), (xc - 0.012, -0.392, z + 0.14), (xc - 0.012, -0.392, z + 0.11), (xc - 0.03, -0.392, z + 0.08)],
                       c, (0, -1, 0))
                k.fq(xc - 0.03, xc + 0.03, -0.395, z + 0.03, z + 0.06, 'paper')
            else:
                k.poly([(xc - 0.035, -0.392, z), (xc + 0.035, -0.392, z), (xc + 0.035, -0.392, z + 0.11), (xc + 0.028, -0.392, z + 0.12),
                        (xc - 0.028, -0.392, z + 0.12), (xc - 0.035, -0.392, z + 0.11)], c, (0, -1, 0))
                k.fq(xc - 0.035, xc + 0.035, -0.395, z + 0.04, z + 0.06, 'paper')
    k.finish('Vend_Glow')
    # coffee cart [2, 1]: a timber cart on two spoked wheels with a framed sign, the espresso machine (group heads,
    # a steam wand, cups on the warmer), a grinder, the striped canopy with a scalloped valance on two posts
    k.begin()
    UK.cbox(k, -0.9, 0.9, -0.4, 0.4, 0.25, 1.0, 'cafe', ch=0.02)
    for x in (-0.6, 0.0, 0.6):
        k.bx(x - 0.015, x + 0.015, -0.405, -0.396, 0.27, 0.98, 'woodD', ink=False) if x else None
    k.fq(-0.55, 0.55, -0.403, 0.45, 0.85, 'woodL')
    A = UK.Art('black', outline=0.04)
    UK.m_cog(A, -1.3, 0.0, 0.3, 'mustard', 'woodD', 'cream', 'woodL', teeth=9)
    UK.m_cup(A, 1.3, -0.05, 0.38, 'paper', 'stone', 'cream', 'cafe', 'woodD', 'paper')
    A.word('COGWHEEL', 0.0, 0.08, 0.4, 'cafe', maxw=1.55)
    A.word('ESPRESSO BAR', 0.0, -0.4, 0.14, 'woodD', font='cond', maxw=1.4)
    A.draw(k, 0.0, 0.66, -0.403, 0.32, face=-1)
    UK.frame(k, -0.55, 0.55, 0.45, 0.85, -0.403, -1, 'woodD', w=0.025, d=0.015)
    UK.cbox(k, -0.95, 0.95, -0.45, 0.45, 1.0, 1.05, 'woodD', ch=0.01)
    UK.cbox(k, -0.5, 0.0, -0.1, 0.3, 1.05, 1.45, 'chrome', ch=0.02)
    for gx in (-0.37, -0.13):
        k.cyl(gx, -0.11, 1.22, 0.035, 0.03, 0.05, 'graph', seg=8, ink=False, rot=(0, 0, 0))
        k.bx(gx - 0.012, gx + 0.012, -0.2, -0.11, 1.2, 1.215, 'black', ink=False)
        UK.cup(k, gx, -0.12, 1.05, 0.025, 0.05, 'paper')
    k.beam((-0.04, -0.06, 1.32), (0.04, -0.14, 1.12), 0.012, 'chrome', ink=False)
    for i, cx in enumerate((-0.42, -0.3, -0.18, -0.06)):
        UK.cup(k, cx, 0.12, 1.45, 0.028, 0.055, 'paper' if i % 2 else 'cream')
    k.cyl(0.5, 0.05, 1.05, 0.08, 0.08, 0.2, 'black', seg=8)
    k.cyl(0.5, 0.05, 1.25, 0.06, 0.1, 0.14, 'glassL', seg=8)
    k.cyl(0.5, 0.05, 1.39, 0.1, 0.06, 0.03, 'black', seg=8, ink=False)
    for x in (-0.85, 0.85):
        k.cyl(x, 0.33, 1.05, 0.025, 0.025, 1.05, 'graph', seg=6, ink=False)
    # the canopy: a pitched striped roof and the scalloped valance
    k.hullp([(-1.0, -0.5, 2.1), (1.0, -0.5, 2.1), (-1.0, 0.5, 2.1), (1.0, 0.5, 2.1), (-1.0, -0.5, 2.14), (1.0, -0.5, 2.14),
             (-1.0, 0.5, 2.14), (1.0, 0.5, 2.14), (-1.0, 0.0, 2.24), (1.0, 0.0, 2.24)], 'kiosk')
    for i in range(5):
        x0 = -1.0 + i * 0.4 + 0.1
        k.hullp([(x0, yy, zz) for yy in (-0.51, 0.51) for zz in (2.12, 2.146)] + [(x0 + 0.2, yy, zz) for yy in (-0.51, 0.51) for zz in (2.12, 2.146)] +
                [(x0, 0.0, 2.25), (x0 + 0.2, 0.0, 2.25)], 'cream', ink=False)
    for i in range(6):
        xa = -1.0 + i * 0.3333
        for yv in (-0.5, 0.5):
            yo = yv + (0.008 if yv > 0 else -0.008)
            k.hullp([(xa + 0.003, yy, 2.1) for yy in (yv, yo)] + [(xa + 0.33, yy, 2.1) for yy in (yv, yo)] + [(xa + 0.167, yy, 1.96) for yy in (yv, yo)],
                    'kiosk' if i % 2 else 'cream', ink=False)
    for x in (-0.65, 0.65):
        k.cyl(x - 0.03, 0.0, 0.15, 0.15, 0.15, 0.06, 'black', seg=10, rot=(0, 90, 0))
        k.cyl(x + 0.028, 0.0, 0.15, 0.09, 0.07, 0.012, 'steel', seg=8, rot=(0, 90, 0), ink=False)
    k.col(-0.95, 0.95, -0.45, 0.45, 0.0, 1.05)
    k.finish('CoffeeCart', ao=ao)
    # advertising light box [2, 1]: double-sided, an extruded frame on a plinth (the faces are the glow companion)
    k.begin()
    UK.cbox(k, -0.95, 0.95, -0.18, 0.18, 0.0, 0.25, 'granite', ch=0.02)
    UK.cbox(k, -0.95, 0.95, -0.15, 0.15, 0.25, 2.35, 'graph', ch=0.02)
    for s in (-1, 1):
        k.push(0, 0, 0 if s < 0 else 180)
        UK.frame(k, -0.85, 0.85, 0.35, 2.25, -0.15, -1, 'steelD', w=0.06, d=0.03)
        k.pop()
    k.col(-0.95, 0.95, -0.18, 0.18, 0.0, 2.35)
    k.finish('LightBox', ao=ao)
    k.begin()
    for s, i in ((-1, 0), (1, 3)):
        k.push(0, 0, 0 if s < 0 else 180)
        word, sub, bg, fg, deco = MS.ADS[i]
        k.fq(-0.85, 0.85, -0.153, 0.35, 2.25, bg)
        MS.ad_art(i).draw(k, 0.0, 1.3, -0.153, 0.45, face=-1)
        k.pop()
    k.finish('LightBox_Glow')
    # photo booth [2, 1] (against a wall): the cabin with a pleated curtain on its rail, the sample photo strips
    # panel, the coin box, the lit sign
    k.begin()
    UK.cbox(k, -0.95, 0.95, -0.55, 0.45, 0.0, 2.15, 'mustard', ch=0.03)
    k.fq(-0.88, -0.02, -0.553, 0.2, 1.88, 'black')
    for i in range(8):
        x = -0.85 + i * 0.105
        k.hullp([(x, -0.556, 0.25), (x + 0.105, -0.556, 0.25), (x + 0.05, -0.6, 0.25), (x, -0.556, 1.86), (x + 0.105, -0.556, 1.86),
                 (x + 0.05, -0.6, 1.86)], 'crimD' if i % 2 else 'crim', ink=False)
    k.bx(-0.9, 0.0, -0.62, -0.55, 1.86, 1.89, 'chrome', ink=False)
    k.fq(0.08, 0.85, -0.553, 0.98, 1.77, 'paper')
    for (x, z) in ((0.14, 1.06), (0.48, 1.06)):
        A = UK.Art('black', outline=0.03)
        for j in range(3):
            zz = 0.95 - j * 0.6
            A.flat(UK.rect(-0.45, zz - 0.5, 0.45, zz), 'scrB' if j != 1 else 'glassL')
            A.form(UK.circ(0, zz - 0.2, 0.15, n=10), 'cream', lo='terrD')
            A.flat([(-0.32, zz - 0.5), (0.32, zz - 0.5), (0.22, zz - 0.33), (-0.22, zz - 0.33)], ('crim', 'mart', 'purple')[j])
        A.draw(k, x + 0.14, z + 0.32, -0.553, 0.3, face=-1)
    UK.frame(k, 0.08, 0.85, 0.98, 1.77, -0.553, -1, 'graph', w=0.02, d=0.012)
    UK.cbox(k, 0.3, 0.6, -0.62, -0.55, 0.55, 0.85, 'graph', ch=0.01)
    k.fq(0.4, 0.5, -0.623, 0.75, 0.8, 'black')
    k.text('PHOTOS', 0.0, -0.553, 1.92, 0.14, 'crimD', font='display')
    k.col(-0.95, 0.95, -0.55, 0.45, 0.0, 2.15)
    k.finish('PhotoBooth', ao=ao)


def sign_icon_help(k, x, z, y, sc=0.1):
    """the help point's headset pictogram"""
    A = UK.Art('blueD', outline=0.08)
    A.form(UK.circ(0, 0.15, 0.62, n=16), 'blue')
    A.flat(UK.circ(0, 0.15, 0.48, n=16), 'paper')
    A.form(UK.rrect(-0.75, -0.35, -0.42, 0.25, 0.1), 'blueD')
    A.form(UK.rrect(0.42, -0.35, 0.75, 0.25, 0.1), 'blueD')
    A.path([(0.6, -0.35), (0.5, -0.7), (0.15, -0.85)], 0.1, 'blueD')
    A.form(UK.circ(0.08, -0.85, 0.12, n=10), 'blueD')
    A.draw(k, x, z, y, sc)


# ================================================================ the departures board (landmark) [10, 2]
ROWS = [('BAYSIDE', '2'), ('NORTH PARK', '4'), ('HARBOUR', '6'), ('OLD TOWN', '9'), ('AIRPORT', '11')]


def build_board(k, ao):
    k.begin()
    # the granite plinth with a timber seat all round (cover at seat height)
    UK.cbox(k, -5.0, 5.0, -1.0, 1.0, 0.0, 0.42, 'granite', ch=0.04)
    k.bx(-4.9, 4.9, -0.9, 0.9, 0.42, 0.47, 'woodL', cull='b')
    for s_ in (-1, 1):                    # seat slats down both long sides
        for j in range(3):
            y0 = s_ * (0.9 - 0.12 * j) - (0.1 if s_ > 0 else 0.0)
            k.bx(-4.85, 4.85, y0 + 0.01, y0 + 0.09, 0.465, 0.476, 'wood', ink=False)
    UK.cbox(k, -0.6, 0.6, -0.6, 0.6, 0.47, 0.75, 'granite', ch=0.03)
    # two steel legs on base plates and the board (double-sided, 8.6 x 2.3 m) in a framed case, a clock and the
    # roundel on top
    for x in (-3.9, 3.9):
        k.cyl(x, 0, 0.47, 0.17, 0.17, 2.21, 'graph', seg=12, caps=False)
        k.cyl(x, 0, 0.47, 0.26, 0.22, 0.06, 'steelD', seg=12, ink=False)
        k.cyl(x, 0, 2.6, 0.2, 0.2, 0.08, 'steelD', seg=12, ink=False)
    UK.cbox(k, -4.3, 4.3, -0.35, 0.35, 2.8, 5.1, 'black', ch=0.04)
    UK.cbox(k, -4.35, 4.35, -0.38, 0.38, 5.1, 5.22, 'steelD', ch=0.02)
    UK.cbox(k, -4.35, 4.35, -0.38, 0.38, 2.68, 2.8, 'steelD', ch=0.02)
    for e in (-1, 1):
        k.bx(*sorted((e * 4.28, e * 4.36)), -0.37, 0.37, 2.8, 5.1, 'steelD', ink=False)
    for s in (-1, 1):
        y = s * 0.353
        k.qy(-4.1, 4.1, 4.55, 4.95, y, s, 'blueD')
        for j in range(len(ROWS)):
            z = 4.4 - j * 0.32
            k.qy(-4.1, 4.1, z - 0.27, z, y, s, 'graph')
    k.cyl(0, -0.06, 5.7, 0.5, 0.5, 0.12, 'black', seg=16, rot=(90, 0, 0))
    k.bx(-0.06, 0.06, -0.06, 0.06, 5.22, 5.2 + 0.05, 'steelD', ink=False)
    k.col(-5.0, 5.0, -1.0, 1.0, 0.0, 0.47)
    for x in (-3.9, 3.9):
        k.col(x - 0.18, x + 0.18, -0.18, 0.18, 0.47, 2.8)
    k.col(-0.6, 0.6, -0.6, 0.6, 0.47, 0.75)
    k.finish('Landmark_Board', ao=ao)
    k.begin()
    for s in (-1, 1):
        k.push(0, 0, 0 if s < 0 else 180)
        y = -0.357
        k.text('DEPARTURES', -3.95, y, 4.65, 0.24, 'paper', font='display', align='l')
        k.text('PLATFORM  MINS', 3.95, y, 4.65, 0.16, 'paper', font='display', align='r')
        for j, (dest, mins) in enumerate(ROWS):
            z = 4.4 - j * 0.32
            k.text(dest, -3.95, y, z - 0.22, 0.17, 'amberL', font='display', align='l')
            k.text(mins, 3.95, y, z - 0.22, 0.17, 'amberL', font='display', align='r')
            k.fq(1.9, 2.2, y, z - 0.22, z - 0.05, 'crim' if j % 2 == 0 else 'blue')
        # the clock face over the board
        yc = -0.125
        k.poly([(math.cos(a / 16 * 6.283) * 0.45, yc, 5.76 + math.sin(a / 16 * 6.283) * 0.45) for a in range(16)], 'paper', (0, -1, 0))
        k.poly([(-0.02, yc - 0.004, 5.76), (0.02, yc - 0.004, 5.76), (0.02, yc - 0.004, 6.12), (-0.02, yc - 0.004, 6.12)], 'black', (0, -1, 0))
        k.poly([(-0.02, yc - 0.008, 5.76), (0.02, yc - 0.008, 5.76), (0.24, yc - 0.008, 5.92), (0.21, yc - 0.008, 5.95)], 'black', (0, -1, 0))
        k.pop()
    k.finish('Landmark_Board_Glow')


# ================================================================ shops and the ticket office
def goods(k, rnd, x0, x1, y0, y1, z, h, colors, face=-1, kinds=('box', 'box', 'box', 'bottle', 'tin')):
    """a row of goods on a shelf, single items of mixed kinds: packets (a label band, a top flap line), bottles
    (shoulder, neck, cap) and tins (a lid ring), their fronts toward face"""
    x = x0
    yf = y0 if face < 0 else y1
    f = face
    while x < x1 - 0.06:
        kind = rnd.choice(kinds)
        c = rnd.choice(colors)
        if kind == 'box':
            w = min(x1 - x, rnd.uniform(0.12, 0.26))
            hh = rnd.uniform(h * 0.6, h)
            k.bx(x + 0.008, x + w - 0.008, y0, y1, z, z + hh, c, ink=False, cull='bk' if face < 0 else 'bf')
            k.qy(x + 0.014, x + w - 0.014, z + hh * 0.35, z + hh * 0.6, yf + f * 0.003, f, 'paper')
            k.qy(x + 0.014, x + w - 0.014, z + hh - 0.03, z + hh - 0.018, yf + f * 0.003, f, 'black')
            x += w
        elif kind == 'bottle':
            r = 0.035
            n = max(1, int(min(x1 - x, 0.3) / (2 * r + 0.01)))
            hh = rnd.uniform(h * 0.75, h)
            cap = rnd.choice(('crim', 'blue', 'paper', 'leaf'))
            for i in range(n):
                cx = x + r + 0.005 + i * (2 * r + 0.01)
                cy = (y0 + y1) / 2 if abs(y1 - y0) < 0.12 else yf - f * (r + 0.01)
                k.cyl(cx, cy, z, r, r, hh * 0.62, c, seg=6, ink=False)
                k.cyl(cx, cy, z + hh * 0.62, r, r * 0.35, hh * 0.38, c, seg=5, ink=False)
                k.qy(cx - r * 0.85, cx + r * 0.85, z + hh * 0.2, z + hh * 0.42, cy + f * (r + 0.003), f, 'paper')
            x += n * (2 * r + 0.01) + 0.01
        else:
            r = 0.04
            n = max(1, int(min(x1 - x, 0.3) / (2 * r + 0.006)))
            for i in range(n):
                cx = x + r + 0.004 + i * (2 * r + 0.006)
                hh = rnd.uniform(0.1, 0.14)
                k.cyl(cx, yf - f * (r + 0.01), z, r, r, hh, c, seg=6, ink=False)
                k.qy(cx - r * 0.85, cx + r * 0.85, z + hh * 0.3, z + hh * 0.7, yf - f * 0.007, f, 'paper')
            x += n * (2 * r + 0.006) + 0.01


def build_shop(k, ao):
    rnd = random.Random(11)
    SNACK = ['crim', 'foodY', 'blue', 'kiosk', 'mart', 'purple', 'pink']
    # shop counter [3, 1] (back to the wall at +Y): a panelled counter with a granite top, the till (drawer, angled
    # screen, a card terminal), a sweets rack of single packets on the front
    k.begin()
    k.bx(-1.45, 1.45, -0.35, 0.3, 0.0, 0.95, 'woodD', cull='b')
    UK.slab_top(k, -1.5, 1.5, -0.4, 0.32, 0.95, 1.0, 'granite', edge='graph', ch=0.008)
    k.fq(-1.4, 1.4, -0.353, 0.12, 0.85, 'woodL')
    UK.panel_lines(k, -1.4, 1.4, 0.12, 0.85, -0.353, -1, 'woodD', nx=4, nz=1)
    UK.cbox(k, 0.6, 1.0, -0.15, 0.2, 1.0, 1.1, 'graph', ch=0.012)
    k.bx(0.66, 0.94, -0.156, -0.14, 1.03, 1.07, 'steelD', ink=False)
    k.hullp([(0.66, 0.06, 1.1), (0.94, 0.06, 1.1), (0.66, 0.12, 1.1), (0.94, 0.12, 1.1), (0.66, 0.0, 1.42), (0.94, 0.0, 1.42), (0.66, 0.05, 1.44), (0.94, 0.05, 1.44)], 'black')
    k.bx(0.3, 0.42, -0.2, -0.04, 1.0, 1.04, 'graph', ink=False)
    k.hullp([(0.32, -0.18, 1.04), (0.4, -0.18, 1.04), (0.32, -0.1, 1.04), (0.4, -0.1, 1.04), (0.32, -0.12, 1.14), (0.4, -0.12, 1.14)], 'black', ink=False)
    goods(k, rnd, -1.3, 0.3, -0.3, 0.1, 1.0, 0.22, SNACK, kinds=('box', 'box', 'tin'))
    DET.counter(k)
    k.col(-1.5, 1.5, -0.4, 0.32, 0.0, 1.0)
    k.finish('Counter', ao=ao)
    # cafe bar [4, 2] (back to the wall at +Y): the back bar with shelves of jars and bottles, the counter with the
    # espresso machine (group heads, a steam wand, cups on the warmer) and a framed pastry case
    k.begin()
    k.bx(-2.0, 2.0, 0.5, 1.0, 0.0, 0.95, 'cafe', cull='b')
    k.bx(-2.0, 2.0, 0.85, 1.0, 0.95, 2.0, 'woodD', cull='b')
    for z in (1.35, 1.7):
        UK.slab_top(k, -1.9, 1.9, 0.7, 0.85, z - 0.03, z, 'woodL', ink=False)
        if z < 1.5:
            continue
        goods(k, rnd, -1.8, 1.8, 0.72, 0.84, z, 0.22, ['cream', 'paper', 'cafe', 'mustard'], kinds=('box', 'box', 'bottle') if z > 1.5 else ('box',))
    k.bx(-2.0, 2.0, -0.6, 0.05, 0.0, 1.0, 'cafe', cull='b')
    UK.slab_top(k, -2.05, 2.05, -0.65, 0.08, 1.0, 1.05, 'woodL', edge='woodD', ch=0.01)
    k.fq(-1.9, 1.9, -0.603, 0.1, 0.9, 'woodD')
    UK.panel_lines(k, -1.9, 1.9, 0.1, 0.9, -0.603, -1, 'cafe', nx=4, nz=1)
    UK.cbox(k, -1.6, -0.6, -0.3, 0.0, 1.05, 1.5, 'chrome', ch=0.03)
    k.bx(-1.5, -0.7, -0.33, -0.3, 1.15, 1.25, 'graph', ink=False)
    for gx in (-1.35, -1.1, -0.85):
        k.cyl(gx, -0.33, 1.27, 0.035, 0.03, 0.05, 'graph', seg=8, ink=False)
        k.bx(gx - 0.012, gx + 0.012, -0.44, -0.33, 1.24, 1.255, 'black', ink=False)
    k.beam((-0.68, -0.32, 1.4), (-0.64, -0.4, 1.12), 0.012, 'chrome', ink=False)
    for i in range(3):
        UK.cup(k, -1.45 + i * 0.3, -0.15, 1.5, 0.03, 0.06, 'paper' if i % 2 else 'cream', seg=6)
    UK.cbox(k, 0.2, 1.8, -0.55, 0.0, 1.05, 1.1, 'woodD', ch=0.008)
    k.bx(0.2, 1.8, -0.55, 0.0, 1.37, 1.4, 'woodL')
    for x in (0.2, 1.8):
        k.bx(x - 0.015, x + 0.015, -0.55, 0.0, 1.1, 1.37, 'woodL', ink=False)
    DET.cafe_bar(k)
    k.col(-2.05, 2.05, -0.65, 1.0, 0.0, 1.05)
    k.finish('CafeBar', ao=ao)
    k.begin()
    k.fq(0.25, 1.75, -0.553, 1.1, 1.37, 'glassL')
    for i in range(5):
        x = 0.42 + i * 0.29
        c = rnd.choice(['foodY', 'cafe', 'pink', 'mustard'])
        # a pastry on a plate: the plate rim, a domed bun with its glaze
        k.poly([(x - 0.1, -0.556, 1.11), (x + 0.1, -0.556, 1.11), (x + 0.08, -0.556, 1.125), (x - 0.08, -0.556, 1.125)], 'paper', (0, -1, 0))
        k.poly([(x - 0.08, -0.559, 1.125)] + [(x + math.cos(a / 8 * math.pi) * -0.08, -0.559, 1.125 + math.sin(a / 8 * math.pi) * 0.07) for a in range(1, 8)] +
               [(x + 0.08, -0.559, 1.125)], c, (0, -1, 0))
        k.poly([(x - 0.05, -0.562, 1.17), (x + 0.02, -0.562, 1.185), (x + 0.03, -0.562, 1.175), (x - 0.04, -0.562, 1.16)], 'cream', (0, -1, 0))
    k.finish('CafeBar_Glow')
    # cafe table [2, 2]: a round table (an edged top on a column and a cross foot), three chairs
    k.begin()
    for a, hz in ((0, 0.04), (90, 0.034)):
        k.bxr(0, 0, hz / 2, 0.5 - (0.01 if a else 0.0), 0.06 - (0.008 if a else 0.0), hz, 'black', rot=(0, 0, a), ink=False)
    k.cyl(0, 0, 0.0, 0.07, 0.05, 0.06, 'black', seg=8, ink=False)
    k.cyl(0, 0, 0.06, 0.035, 0.035, 0.66, 'black', seg=8, caps=False)
    k.cyl(0, 0, 0.7, 0.12, 0.05, 0.03, 'black', seg=8, ink=False)
    k.cyl(0, 0, 0.73, 0.4, 0.4, 0.04, 'woodL', seg=16)
    k.cyl(0, 0, 0.732, 0.403, 0.403, 0.026, 'woodD', seg=16, ink=False, caps=False)
    UK.cup(k, 0.12, -0.08, 0.77, 0.035, 0.07, 'paper', sleeve='cafe', lid='cream')
    for i in range(3):
        a = i / 3 * 6.283 + 0.4
        k.chair(math.cos(a) * 0.72, math.sin(a) * 0.72, math.degrees(a) + 90, 'cafe')
    k.col(-0.4, 0.4, -0.4, 0.4, 0.0, 0.77)
    k.finish('CafeTable', ao=ao)
    # gondola [3, 1]: double-sided shelving, end panels with a sign, shelf lips with price strips, single goods
    k.begin()
    k.bx(-1.41, 1.41, -0.38, 0.38, 0.0, 0.12, 'graph', cull='b')
    k.bx(-1.41, 1.41, -0.04, 0.04, 0.12, 1.6, 'steel', cull='b')
    for e in (-1, 1):
        UK.cbox(k, e * 1.45 - (0.04 if e > 0 else 0.0), e * 1.45 + (0.04 if e < 0 else 0.0), -0.4, 0.4, 0.0, 1.62, 'mart', ch=0.012)
    for z in (0.12, 0.5, 0.88, 1.26):
        if z > 0.2:
            k.bx(-1.37, 1.37, -0.36, 0.36, z - 0.02, z, 'steel', ink=False, cull='b')
        for s in (-1, 1):
            y0, y1 = sorted((s * 0.05, s * 0.35))
            if (z > 0.2) == (s > 0) or z > 1.0:
                goods(k, rnd, -1.35, 1.35, y0, y1, z, 0.3, SNACK, face=s, kinds=('box',))
            yl = s * 0.36
            k.bx(-1.37, 1.37, *sorted((yl, yl + s * 0.012)), z - 0.04, z + 0.015, 'paper' if z > 0.2 else 'mart', ink=False)
    k.col(-1.45, 1.45, -0.4, 0.4, 0.0, 1.62)
    k.finish('Gondola', ao=ao)
    # drinks cooler [2, 1] (back to the wall at +Y): a chamfered cabinet, two framed glass doors with bar handles,
    # the lit header with its lettering in a frame, a kick grille (the lit shelves are the glow)
    k.begin()
    UK.cbox(k, -0.95, 0.95, -0.4, 0.5, 0.0, 2.05, 'steelD', ch=0.02)
    UK.cbox(k, -0.95, 0.95, -0.42, 0.5, 2.05, 2.25, 'mart', ch=0.012)
    k.text('COLD DRINKS', 0.0, -0.426, 2.1, 0.12, 'paper', font='display', maxw=1.5)
    for (a, b) in ((-0.9, -0.01), (0.01, 0.9)):
        UK.frame(k, a + 0.03, b - 0.03, 0.18, 1.92, -0.4, -1, 'graph', w=0.03, d=0.02)
    for x in (-0.12, 0.12):
        UK.handle(k, x, -0.42, 0.8, 1.5, 'chrome', off=0.035, t=0.018)
    UK.grille(k, -0.85, 0.85, 0.04, 0.14, -0.4, -1, 'black', slat=0.014, pitch=0.03, vertical=True)
    k.col(-0.95, 0.95, -0.42, 0.5, 0.0, 2.25)
    k.finish('Cooler', ao=ao)
    k.begin()
    k.fq(-0.87, -0.04, -0.403, 0.18, 1.92, 'glassL')
    k.fq(0.04, 0.87, -0.403, 0.18, 1.92, 'glassL')
    for z in (0.35, 0.8, 1.25, 1.7):
        k.fq(-0.86, -0.05, -0.406, z - 0.015, z, 'steel')
        k.fq(0.05, 0.86, -0.406, z - 0.015, z, 'steel')
        for i in range(7):
            x = -0.8 + i * 0.235
            if -0.09 < x < 0.06:
                continue
            c = rnd.choice(['crim', 'blue', 'leaf', 'foodY', 'kiosk'])
            k.poly([(x, -0.409, z), (x + 0.07, -0.409, z), (x + 0.07, -0.409, z + 0.2), (x + 0.05, -0.409, z + 0.25), (x + 0.05, -0.409, z + 0.3),
                    (x + 0.02, -0.409, z + 0.3), (x + 0.02, -0.409, z + 0.25), (x, -0.409, z + 0.2)], c, (0, -1, 0))
            k.fq(x, x + 0.07, -0.412, z + 0.07, z + 0.13, 'paper')
    k.finish('Cooler_Glow')
    # magazine rack [2, 1] (back to the wall at +Y): sloped tiers with lips, single magazines (a cover colour, the
    # masthead band, a cover picture block)
    k.begin()
    UK.cbox(k, -0.95, 0.95, 0.2, 0.45, 0.0, 1.9, 'woodD', ch=0.015)
    for j, z in enumerate((0.4, 0.8, 1.2, 1.6)):
        k.bx(-0.92, 0.92, -0.05, 0.2, z - 0.04, z, 'woodL', ink=False)
        k.bx(-0.915, 0.915, -0.06, -0.04, z - 0.035, z + 0.05, 'woodL', ink=False)
        x = -0.88
        while x < 0.85:
            w = 0.22
            c = rnd.choice(SNACK + ['paper', 'scrB'])
            k.qy(x, x + w - 0.02, z, z + 0.3, 0.1 + 0.004, -1, c)
            k.qy(x + 0.01, x + w - 0.03, z + 0.24, z + 0.29, 0.1 + 0.001, -1, 'paper' if c != 'paper' else 'crim')
            k.qy(x + 0.03, x + w - 0.05, z + 0.07, z + 0.19, 0.1 + 0.001, -1, rnd.choice(('scrB', 'foodY', 'graph', 'cream')))
            x += w
    UK.cbox(k, -0.95, 0.95, -0.25, 0.2, 0.0, 0.3, 'woodD', ch=0.015)
    k.col(-0.95, 0.95, -0.25, 0.45, 0.0, 1.9)
    k.finish('MagRack', ao=ao)
    # magazine island [3, 1]: a low double-sided rack of single covers, folded newspapers on top
    k.begin()
    UK.cbox(k, -1.45, 1.45, -0.35, 0.35, 0.0, 0.9, 'woodD', ch=0.015)
    for s in (-1, 1):
        for j, z in enumerate((0.15, 0.5)):
            x = -1.38
            while x < 1.35:
                c = rnd.choice(SNACK + ['paper'])
                k.qy(x, x + 0.24, z, z + 0.32, s * 0.353, s, c)
                k.qy(x + 0.01, x + 0.23, z + 0.25, z + 0.3, s * 0.356, s, 'paper' if c != 'paper' else 'crim')
                k.qy(x + 0.03, x + 0.21, z + 0.06, z + 0.2, s * 0.356, s, rnd.choice(('scrB', 'foodY', 'graph')))
                x += 0.27
    for i in range(4):
        x = -1.2 + i * 0.8
        k.bx(x - 0.3, x + 0.3, -0.25, 0.25, 0.9, 0.94 + 0.012 * (i % 2), 'paper', ink=False)
        k.bx(x - 0.28, x + 0.28, -0.22, -0.12, 0.94 + 0.012 * (i % 2), 0.95 + 0.012 * (i % 2), 'graph', ink=False)
    k.col(-1.45, 1.45, -0.35, 0.35, 0.0, 0.98)
    k.finish('MagIsland', ao=ao)
    # chest freezer [2, 1]: a rounded white cabinet, the sliding glass lids in a steel frame, a framed ICE CREAM
    # sign with a cone on it, the kick grille
    k.begin()
    UK.cbox(k, -0.95, 0.95, -0.4, 0.4, 0.0, 0.85, 'tileW', ch=0.04)
    UK.cbox(k, -0.95, 0.95, -0.42, 0.42, 0.85, 0.92, 'steelD', ch=0.015)
    k.bx(-0.9, 0.02, -0.36, 0.36, 0.92, 0.935, 'glassL', ink=False)
    k.bx(-0.02, 0.9, -0.352, 0.352, 0.926, 0.942, 'glassL', ink=False)
    k.bx(-0.035, 0.035, -0.38, 0.38, 0.915, 0.952, 'steel', ink=False)
    k.fq(-0.85, 0.85, -0.403, 0.4, 0.7, 'scrB')
    A = UK.Art('black', outline=0.04)
    for u in (-2.2,):
        UK.m_cone(A, u, 0.0, 0.85, 'woodL', 'wood', 'woodD', [('pink', 'crimD', 'paper'), ('cream', 'stone', 'paper')], cherry='crim', cherry_lo='crimD')
    A.word('ICE CREAM', 0.6, 0.05, 0.62, 'paper', maxw=3.2)
    A.draw(k, 0.0, 0.55, -0.403, 0.15, face=-1)
    UK.frame(k, -0.85, 0.85, 0.4, 0.7, -0.403, -1, 'steelD', w=0.025, d=0.016)
    UK.grille(k, -0.8, 0.8, 0.05, 0.16, -0.4, -1, 'graph', slat=0.012, pitch=0.03, vertical=True)
    k.col(-0.95, 0.95, -0.42, 0.42, 0.0, 0.92)
    k.finish('Freezer', ao=ao)
    # stock shelf [2, 1] (back to the wall): slotted steel uprights, shelves with lips, taped cartons and goods
    k.begin()
    for x in (-0.95, 0.91):
        k.bx(x, x + 0.04, -0.2, 0.45, 0.0, 2.0, 'steelD', ink=False)
        for j in range(12):
            zz = 0.12 + j * 0.15
            k.qy(x + 0.012, x + 0.028, zz, zz + 0.05, -0.203, -1, 'black')
    for z in (0.1, 0.65, 1.2, 1.75):
        UK.slab_top(k, -0.91, 0.91, -0.18, 0.43, z - 0.03, z, 'steel', ch=0.006, ink=False)
        k.bx(-0.905, 0.905, -0.19, -0.17, z - 0.05, z + 0.01, 'steelD', ink=False)
        xx = -0.88
        while xx < 0.7:
            w = rnd.uniform(0.3, 0.5)
            hh = rnd.uniform(0.25, 0.4)
            c = rnd.choice(['woodL', 'cream', 'kiosk', 'paper', 'stone'])
            k.bx(xx, min(0.88, xx + w), -0.15, 0.4, z, z + hh, c, ink=False)
            k.uq(xx + 0.05, min(0.88, xx + w) - 0.05, -0.15, 0.4, z + hh + 0.003, 'stoneD')
            k.qy(xx + 0.05, min(0.88, xx + w) - 0.05, z + hh - 0.06, z + hh, -0.153, -1, 'stoneD')
            k.qy(xx + 0.04, xx + 0.14, z + 0.05, z + 0.12, -0.153, -1, 'paper')
            xx += w + 0.02
    k.col(-0.95, 0.95, -0.2, 0.45, 0.0, 2.0)
    k.finish('Shelf', ao=ao)
    # office desk [2, 1] (back to the window wall at +Y): an edged top, a drawer pedestal with pulls, a modesty panel,
    # the monitor on its stand, a keyboard, a desk phone, the clerk's chair
    k.begin()
    UK.slab_top(k, -0.95, 0.95, -0.4, 0.4, 0.72, 0.76, 'woodL', edge='woodD', ch=0.008)
    UK.cbox(k, -0.95, -0.55, -0.38, 0.38, 0.0, 0.72, 'woodD', ch=0.012)
    for z in (0.16, 0.4, 0.62):
        k.bx(-0.94, -0.56, -0.386, -0.378, z - 0.11 if z > 0.2 else 0.03, z + 0.08, 'wood', ink=False)
        UK.hhandle(k, -0.8, -0.7, -0.386, z, 'chrome', off=0.02, t=0.012)
    k.bx(0.88, 0.93, -0.38, 0.38, 0.0, 0.72, 'woodD', cull='b', ink=False)
    k.bx(-0.55, 0.88, 0.32, 0.36, 0.2, 0.72, 'woodD', ink=False)
    UK.cbox(k, -0.3, 0.3, 0.1, 0.16, 0.82, 1.15, 'black', ch=0.012)
    k.bx(-0.04, 0.04, 0.16, 0.22, 0.765, 0.86, 'graph', ink=False)
    k.bx(-0.12, 0.12, 0.1, 0.26, 0.76, 0.775, 'graph', ink=False)
    k.hullp([(-0.22, -0.15, 0.76), (0.22, -0.15, 0.76), (-0.22, 0.0, 0.76), (0.22, 0.0, 0.76), (-0.22, -0.15, 0.775), (0.22, -0.15, 0.775),
             (-0.22, 0.0, 0.79), (0.22, 0.0, 0.79)], 'graph', ink=False)
    UK.cbox(k, 0.45, 0.7, -0.15, 0.1, 0.76, 0.82, 'graph', ch=0.01)
    k.bx(0.47, 0.53, -0.14, 0.09, 0.82, 0.85, 'black', ink=False)
    k.chair(0.0, -0.7, 180, 'seat')
    k.col(-0.95, 0.95, -0.4, 0.4, 0.0, 0.76)
    k.finish('OfficeDesk', ao=ao)
    k.begin()
    k.fq(-0.27, 0.27, 0.097, 0.85, 1.12, 'scrB')
    k.fq(-0.24, 0.0, 0.094, 1.04, 1.09, 'paper')
    k.fq(-0.24, 0.15, 0.094, 0.95, 0.99, 'tileC')
    k.finish('OfficeDesk_Glow')
    # safe (1 cell): a heavy chamfered body on feet, the door in its frame with hinges, the combination dial with
    # a ring, the spoked handle, a brass maker's plate
    k.begin()
    UK.cbox(k, -0.4, 0.4, -0.35, 0.4, 0.04, 1.1, 'graph', ch=0.03)
    for (x, y) in ((-0.34, -0.3), (0.34, -0.3), (-0.34, 0.34), (0.34, 0.34)):
        k.bx(x - 0.04, x + 0.04, y - 0.04, y + 0.04, 0.0, 0.04, 'black', ink=False)
    UK.cbox(k, -0.33, 0.33, -0.37, -0.34, 0.12, 1.02, 'graph', ch=0.008, ink=False)
    for z in (0.3, 0.84):
        k.cyl(-0.345, -0.36, z - 0.06, 0.02, 0.02, 0.12, 'steelD', seg=6, ink=False)
    k.cyl(0.1, -0.37, 0.75, 0.085, 0.085, 0.02, 'chrome', seg=12, rot=(90, 0, 0), ink=False)
    k.cyl(0.1, -0.39, 0.75, 0.06, 0.055, 0.025, 'black', seg=12, rot=(90, 0, 0), ink=False)
    k.bx(0.095, 0.105, -0.418, -0.41, 0.78, 0.81, 'chrome', ink=False)
    k.cyl(0.1, -0.37, 0.5, 0.03, 0.03, 0.05, 'chrome', seg=8, rot=(90, 0, 0), ink=False)
    for i, a in enumerate((90, 210, 330)):
        r = math.radians(a)
        yy = -0.4 - 0.004 * i
        k.beam((0.1, yy, 0.5), (0.1 + math.cos(r) * 0.11, yy, 0.5 + math.sin(r) * 0.11), 0.018, 'chrome', ink=False)
    k.bx(-0.2, -0.02, -0.374, -0.366, 0.92, 0.97, 'mustard', ink=False)
    k.col(-0.4, 0.4, -0.35, 0.4, 0.0, 1.1)
    k.finish('Safe', ao=ao)
    # staff lockers [2, 1] (back to the wall): four doors, each with vent slots, a number plate and a pull
    k.begin()
    UK.cbox(k, -0.95, 0.95, -0.2, 0.45, 0.0, 1.95, 'steelD', ch=0.015)
    for i in range(4):
        a, b = -0.93 + i * 0.465, -0.93 + (i + 1) * 0.465 - 0.02
        k.fq(a, b, -0.203, 0.08, 1.9, 'paintG')
        UK.grille(k, a + 0.1, b - 0.1, 1.6, 1.78, -0.203, -1, 'steelD', slat=0.012, pitch=0.035)
        k.fq(a + 0.16, b - 0.16, -0.206, 1.45, 1.52, 'paper')
        k.text(str(i + 1), (a + b) / 2, -0.209, 1.485, 0.05, 'black', font='display', valign='m')
        UK.handle(k, b - 0.06, -0.203, 0.9, 1.1, 'chrome', off=0.025, t=0.014)
    DET.lockers(k)
    k.col(-0.95, 0.95, -0.2, 0.45, 0.0, 1.95)
    k.finish('Lockers', ao=ao)
    # staff table [2, 2]: an edged table on round legs, four chairs, mugs with handles, a newspaper
    k.begin()
    UK.slab_top(k, -0.75, 0.75, -0.55, 0.55, 0.72, 0.76, 'paintL', edge='steelD', ch=0.008)
    k.legs4(-0.72, 0.72, -0.52, 0.52, 0.72, 'steelD', t=0.04)
    for (x, y, d) in ((-0.35, -0.85, 0), (0.35, -0.85, 0), (-0.35, 0.85, 180), (0.35, 0.85, 180)):
        k.chair(x, y, d, 'blue')
    for (x, y, c) in ((-0.3, -0.2, 'crim'), (0.25, 0.15, 'blue')):
        UK.cup(k, x, y, 0.76, 0.045, 0.1, c)
        k.bx(x + 0.04, x + 0.075, y - 0.008, y + 0.008, 0.79, 0.84, c, ink=False)
    k.bx(-0.05, 0.4, -0.35, -0.05, 0.76, 0.768, 'paper', ink=False)
    k.bx(-0.03, 0.2, -0.3, -0.25, 0.768, 0.772, 'graph', ink=False)
    k.col(-0.75, 0.75, -0.55, 0.55, 0.0, 0.76)
    k.finish('StaffTable', ao=ao)


def build_hall(k, ao):
    build_machines(k, ao)
    build_hall_props(k, ao)
    build_board(k, ao)
    build_shop(k, ao)
