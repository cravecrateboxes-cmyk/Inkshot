"""kit-hydrodam big pieces: the tailrace gantry crane (the yard's landmark: portal legs on rail bogies, the box
girders, the crab with its hoist and cab, the hook beam holding a stoplog), the generator units of the turbine hall
(the stator barrel, the top cover with its railing, the exciter and slip ring housing, air ducts), the turbine runner
on its repair cradle (the hall's landmark) with the shaft and wicket gates beside it, the hall's bridge crane (end
trucks, girder modules, the crab with the main hook) and the control room on the gallery (see hd_base.py)."""
import math

import nk_lib as N
from nk_lib import obox, frame_board, shape, circ, i_beam, railing, ladder
from hd_base import kit, WALL, CRANE, RAIL

TAU = N.TAU


def ring(n, r, z, cx=0.0, cy=0.0, a0=0.0):
    return [(cx + math.cos(a0 + i / n * TAU) * r, cy + math.sin(a0 + i / n * TAU) * r, z) for i in range(n)]


# ================================================================ the tailrace gantry crane [10, 8] (zone 1)
GX, GY, GZ = 4.4, 3.0, 8.6      # leg line, bogie spacing, girder underside


def gantry_base(k):
    """the legs: two A-frame portals of box legs on rail bogies (wheels, buffers, rail clamps), the sill beams,
    the ladder and its cage up one leg, the rails under the bogies, the name plate"""
    for sx in (-1, 1):
        x = sx * GX
        for sy in (-1, 1):
            y = sy * GY
            # the bogie: a box frame on two wheels, buffers at the ends, the rail clamp
            k.bb(x - 0.32, x + 0.32, y - 0.9, y + 0.9, 0.35, 0.95, 'craneY')
            for yy in (y - 0.55, y + 0.55):
                k.tube((x - 0.2, yy, 0.32), (x + 0.2, yy, 0.32), 0.3, 'steelD', seg=12)
                k.tube((x - 0.24, yy, 0.32), (x + 0.24, yy, 0.32), 0.08, 'steelL', seg=8, ink=False)
            for yy in (y - 0.98, y + 0.98):
                k.tube((x, yy, 0.62), (x, yy + (0.15 if yy > y else -0.15), 0.62), 0.12, 'rubber', seg=8)
            for i in range(4):
                k.bx(x - 0.33, x + 0.33, y - 0.9 + i * 0.45, y - 0.9 + i * 0.45 + 0.2, 0.36, 0.4, 'hazK' if i % 2 else 'hazY', ink=False)
            # the leg from the bogie to the sill beam under the girders
            obox(k, (x, y * 0.92, 0.95), (x, y * 0.25, GZ - 0.6), 0.55, 0.5, 'craneY')
        k.bb(x - 0.4, x + 0.4, -GY * 0.4, GY * 0.4, GZ - 0.9, GZ, 'craneY')
        obox(k, (x, -GY * 0.8, 2.2), (x, GY * 0.8, 2.2), 0.26, 0.26, 'craneYD')
        for sy in (-1, 1):
            k.bx(x - 0.03, x + 0.03, min(sy * 0.4, sy * 2.4), max(sy * 0.4, sy * 2.4), 3.8, 3.84, 'craneYD', ink=False)
        # the rail on its sole plate under each bogie line
        k.bx(x - 0.06, x + 0.06, -4.0, 4.0, 0.0, 0.02, 'steelD', ink=False)
        k.bx(x - 0.035, x + 0.035, -4.0, 4.0, 0.02, 0.04, 'steelL', ink=False)
    ladder(k, -GX - 0.4, -0.5, 0.0, GZ, 'craneYD', w=0.5, cage=True, seg=6)
    with k.at(GX + 0.3, 0.0, 0, 90):
        yb = frame_board(k, -0.7, 0.7, 4.3, 5.1, 0.0, 'paperW', 'craneYD', d=0.03, bw=0.04)
        k.text('SWL 40 t', 0.22, 0.0, yb - 0.006, 4.6, 'hazK', font='display', maxw=1.2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.col(sx * GX - 0.35, sx * GX + 0.35, sy * GY - 0.95, sy * GY + 0.95, 0.0, 0.95)
        k.col(sx * GX - 0.3, sx * GX + 0.3, -GY * 0.7, GY * 0.7, 0.95, GZ)


def gantry_top(k):
    """the bridge: two box girders with diaphragms and walkways, the crab (the frame, the hoist drum and rope, the
    motor and gearbox), the operator's cab with its windows, the hook beam hanging on its ropes holding a stoplog"""
    for sy in (-1, 1):
        y = sy * 1.3
        k.bb(-GX - 0.6, GX + 0.6, y - 0.32, y + 0.32, GZ, GZ + 1.3, 'craneY')
        for i in range(9):
            x = -GX + i * GX / 4
            a, b = sorted((y + sy * 0.32, y + sy * 0.326))
            k.bx(x - 0.03, x + 0.03, a, b, GZ + 0.06, GZ + 1.24, 'craneYD', ink=False)
        # the walkway along the outside of the girder, its railing
        a, b = sorted((y + sy * 0.32, y + sy * 1.0))
        N.grating(k, -GX, GX, a, b, GZ + 1.3, 'galvD', 'galv', pitch=0.2)
        with k.at(0, y + sy * 0.95, GZ + 1.3, 0 if sy < 0 else 180):
            railing(k, -GX, GX, 0.0, 0.0, 'hazY', h=RAIL, posts=1.1, toe='craneYD')
    # the crab on rails on the girders
    cx = -0.8
    k.bb(cx - 1.2, cx + 1.2, -1.5, 1.5, GZ + 1.36, GZ + 1.66, 'craneYD')
    k.tube((cx - 0.4, -1.0, GZ + 2.2), (cx - 0.4, 1.0, GZ + 2.2), 0.42, 'steel', seg=14)
    k.tube((cx - 0.4, -1.08, GZ + 2.2), (cx - 0.4, -1.0, GZ + 2.2), 0.5, 'steelD', seg=14)
    k.tube((cx - 0.4, 1.0, GZ + 2.2), (cx - 0.4, 1.08, GZ + 2.2), 0.5, 'steelD', seg=14)
    k.bb(cx + 0.25, cx + 1.1, -1.2, -0.3, GZ + 1.66, GZ + 2.4, 'blueP')
    k.tube((cx + 0.67, -0.3, GZ + 2.0), (cx + 0.67, 0.4, GZ + 2.0), 0.3, 'blueD', seg=12)
    for i in range(5):
        k.tube((cx + 0.67, 0.42 + i * 0.05, GZ + 2.0), (cx + 0.67, 0.44 + i * 0.05, GZ + 2.0), 0.32, 'blueP', seg=12, ink=False)
    # the cab hanging under the east end
    with k.at(GX - 0.6, -1.9, GZ - 0.05, 0):
        k.bb(-0.8, 0.8, -0.7, 0.7, -2.2, 0.0, 'craneY')
        N.reveal(k, -0.65, 0.65, -1.6, -0.5, -0.7, 0.06, 'craneYD', back='glass')
        for sx in (-1, 1):
            with k.at(sx * 0.8, 0.0, 0.0, -90 * sx):
                k.pane(-0.5, 0.5, -1.6, -0.6, -0.002, -1)
        k.bx(-0.85, 0.85, -0.75, 0.75, 0.0, 0.08, 'craneYD')
        k.bx(-0.7, 0.7, -0.78, -0.7, -1.75, -1.6, 'craneYD', ink=False)
    # the hook beam: four ropes from the drum down to the sheave block, the lifting beam, a stoplog on its hooks
    hz = 3.6
    for (dx, dy) in ((-0.6, -0.35), (-0.6, 0.35), (-0.2, -0.35), (-0.2, 0.35)):
        k.tube((cx + dx, dy, GZ + 1.8), (cx + dx, dy, hz + 0.6), 0.02, 'steelD', seg=4, ink=False)
    k.bb(cx - 0.75, cx - 0.05, -0.5, 0.5, hz + 0.3, hz + 0.7, 'craneY')
    k.bb(cx - 2.6, cx + 2.2, -0.18, 0.18, hz, hz + 0.3, 'hazY')
    for i in range(10):
        x = cx - 2.6 + i * 0.48
        k.bx(x, x + 0.24, -0.185, -0.18, hz + 0.02, hz + 0.28, 'hazK', ink=False)
    for x in (cx - 2.2, cx + 1.8):
        k.tube((x, 0.0, hz), (x, 0.0, hz - 0.5), 0.05, 'steelD', seg=6)
    k.bb(cx - 2.7, cx + 2.3, -0.36, 0.36, hz - 0.9, hz - 0.5, 'blueP')
    k.bx(cx - 2.71, cx + 2.31, -0.37, -0.36, hz - 0.84, hz - 0.78, 'rubber', ink=False)
    k.text('STOPLOG 4', 0.12, cx - 0.2, -0.372, hz - 0.76, 'paperW', font='display', maxw=1.5, shadow=None)


# ================================================================ a generator unit [8, 8] (zone 2)
UR, UH = 3.0, 2.2


def unit_base(k):
    """the stator barrel: a round steel housing with stiffening ribs, access doors, the barrel's inspection
    window, cooling air ducts, the oil pipes; the top cover (walkable) with its edge plate"""
    k.cylz(0, 0, 0.0, 0.12, UR + 0.25, 'concD', seg=24)
    k.cylz(0, 0, 0.12, UH, UR, 'genG', seg=24)
    for i in range(12):
        a = (i + 0.5) / 12 * TAU
        with k.at(math.cos(a) * UR, math.sin(a) * UR, 0, math.degrees(a) + 90):
            k.bx(-0.05, 0.05, -0.12, 0.004, 0.12, UH, 'genGD', ink=False)
    for a in (TAU * 0.25, TAU * 0.75):
        with k.at(math.cos(a) * UR, math.sin(a) * UR, 0, math.degrees(a) + 90):
            k.bx(-0.45, 0.45, -0.03, 0.004, 0.2, 1.9, 'genGD')
            k.bx(-0.4, 0.4, -0.04, -0.03, 0.26, 1.84, 'genG', ink=False)
            k.bx(0.25, 0.33, -0.08, -0.04, 1.0, 1.1, 'steelL', ink=False)
            k.text('UNIT', 0.12, 0.0, -0.045, 1.5, 'paperW', font='display', shadow=None)
    k.cylz(0, 0, UH, UH + 0.15, UR + 0.15, 'genGD', seg=24)
    for sx in (-1, 1):
        k.bb(sx * 2.0 - 0.45, sx * 2.0 + 0.45, -UR - 0.9, -UR + 0.6, 0.12, 1.6, 'genGD')
        k.bx(sx * 2.0 - 0.38, sx * 2.0 + 0.38, -UR - 0.905, -UR - 0.9, 0.3, 1.45, 'steelD', ink=False)
        for j in range(5):
            k.bx(sx * 2.0 - 0.36, sx * 2.0 + 0.36, -UR - 0.915, -UR - 0.905, 0.36 + j * 0.22, 0.44 + j * 0.22, 'genG', ink=False)
    N.pipe(k, [(UR + 0.3, 1.0, 0.12), (UR + 0.3, 1.0, 1.2), (UR - 0.05, 1.0, 1.2)], 0.06, 'craneY', seg=8, bolt_c='steelD')
    N.pipe(k, [(UR + 0.3, 1.5, 0.12), (UR + 0.3, 1.5, 0.8), (UR - 0.05, 1.5, 0.8)], 0.05, 'blueP', seg=8, bolt_c='steelD')
    for (hx, hy) in ((UR * 0.92, UR * 0.38), (UR * 0.38, UR * 0.92), (UR * 0.7, UR * 0.7)):
        k.col(-hx, hx, -hy, hy, 0.0, UH + 0.15, True)


def unit_top(k):
    """the top: the cover's railing (open toward the ladder), the exciter housing with its slip ring cover and dome,
    the brush gear hatch, the nameplate, the access ladder"""
    n = 16
    for i in range(n):
        if i in (3, 4):
            continue
        a0, a1 = i / n * TAU, (i + 1) / n * TAU
        p0 = (math.cos(a0) * (UR + 0.05), math.sin(a0) * (UR + 0.05), UH + 0.15)
        p1 = (math.cos(a1) * (UR + 0.05), math.sin(a1) * (UR + 0.05), UH + 0.15)
        k.tube(p0, (p0[0], p0[1], p0[2] + RAIL), 0.022, 'hazY', seg=5)
        k.tube((p0[0], p0[1], p0[2] + RAIL), (p1[0], p1[1], p1[2] + RAIL), 0.025, 'hazY', seg=5)
        k.tube((p0[0], p0[1], p0[2] + RAIL * 0.5), (p1[0], p1[1], p1[2] + RAIL * 0.5), 0.018, 'hazY', seg=4, ink=False)
    k.cylz(0, 0, UH + 0.15, UH + 1.6, 1.35, 'genG', seg=18)
    for i in range(8):
        a = i / 8 * TAU
        with k.at(math.cos(a) * 1.35, math.sin(a) * 1.35, 0, math.degrees(a) + 90):
            k.bx(-0.04, 0.04, -0.08, 0.004, UH + 0.15, UH + 1.6, 'genGD', ink=False)
    k.cylz(0, 0, UH + 1.6, UH + 1.75, 1.45, 'genGD', seg=18)
    k.cylz(0, 0, UH + 1.75, UH + 2.4, 0.8, 'genG', seg=16)
    N.dome(k, (0, 0, UH + 2.4), (0, 0, 1), 0.8, 0.35, 'genG', seg=16, rings=2)
    with k.at(0, -1.35, 0, 0):
        k.bx(-0.35, 0.35, -0.04, 0.004, UH + 0.4, UH + 1.3, 'genGD')
        k.bx(-0.3, 0.3, -0.05, -0.04, UH + 0.45, UH + 1.25, 'steel', ink=False)
        yb = frame_board(k, -0.32, 0.32, UH + 1.32, UH + 1.55, -0.05, 'brass', 'genGD', d=0.01, bw=0.015, ink=False)
        k.text('ARDEN 2', 0.08, 0.0, yb - 0.004, UH + 1.38, 'genGD', font='display', maxw=0.55, shadow=None)
    with k.at(math.cos(TAU * 0.22) * (UR + 0.25), math.sin(TAU * 0.22) * (UR + 0.25), 0, math.degrees(TAU * 0.22) + 90):
        ladder(k, 0.0, 0.2, 0.0, UH + 0.15 + RAIL, 'hazY', w=0.5, seg=6)
    k.col(-1.35, 1.35, -1.35, 1.35, UH + 0.15, UH + 2.4)


# ================================================================ the turbine runner on its cradle [8, 8] (zone 2)
def runner(k):
    """the Francis runner out for repair: the crown and its coupling flange, the band, thirteen twisted blades
    between them, on a steel cradle with timber packing; the shaft on V-blocks beside it, wicket gates laid on
    bearers, a repair tag"""
    z0 = 0.85
    # the cradle: two steel beams on legs, timber packers
    for sx in (-1, 1):
        k.bb(sx * 1.3 - 0.15, sx * 1.3 + 0.15, -1.9, 1.9, 0.45, 0.7, 'craneY')
        for sy in (-1, 1):
            k.bx(sx * 1.3 - 0.12, sx * 1.3 + 0.12, sy * 1.6 - 0.12, sy * 1.6 + 0.12, 0.0, 0.45, 'craneYD')
        for sy in (-0.9, 0.9):
            k.bx(sx * 1.3 - 0.2, sx * 1.3 + 0.2, sy - 0.25, sy + 0.25, 0.7, z0, 'wood')
    # the band (the outer ring at the bottom) and the crown (the top hub disc)
    for (r0, r1, za, zb, c) in ((1.85, 1.72, z0, z0 + 0.55, 'steelL'),):
        k.hull(ring(24, r0, za) + ring(24, r0 - 0.1, zb), c)
    k.hull(ring(20, 1.6, z0 + 1.25) + ring(20, 1.2, z0 + 1.6) + ring(20, 0.55, z0 + 1.85), 'steel')
    k.cylz(0, 0, z0 + 1.85, z0 + 2.05, 0.6, 'steelD', seg=16)
    for i in range(10):
        a = i / 10 * TAU
        k.cylz(math.cos(a) * 0.48, math.sin(a) * 0.48, z0 + 2.05, z0 + 2.1, 0.04, 'steelL', seg=6, ink=False)
    # the blades: twisted surfaces from the crown down to the band
    nb = 13
    for i in range(nb):
        a = i / nb * TAU
        pts = []
        for (r, z, tw) in ((1.5, z0 + 1.3, 0.0), (1.1, z0 + 1.5, 0.12), (1.72, z0 + 0.5, 0.5), (1.25, z0 + 0.4, 0.62)):
            b = a + tw
            pts.append((math.cos(b) * r, math.sin(b) * r, z))
            pts.append((math.cos(b + 0.035) * r, math.sin(b + 0.035) * r, z + 0.03))
        k.hull(pts, 'steelL' if i % 2 else 'steel', ink=(i % 3 == 0))
    k.cylz(0, 0, z0 + 0.4, z0 + 1.3, 0.45, 'steelD', seg=14)
    # repair: a ground blade showing bright metal, the tag on a wire
    k.hull(ring(6, 0.06, z0 + 1.05, cx=1.62, cy=0.2) + ring(6, 0.03, z0 + 1.2, cx=1.6, cy=0.25), 'steelL', ink=False)
    k.tube((1.85, 0.0, z0 + 0.55), (1.95, 0.0, z0 + 0.25), 0.006, 'steelD', seg=3, ink=False)
    with k.at(1.97, 0.0, 0, 90):
        k.bx(-0.12, 0.12, -0.01, 0.0, z0 + 0.0, z0 + 0.25, 'hazY', ink=False)
        k.text('REPAIR', 0.05, 0.0, -0.012, z0 + 0.12, 'hazK', font='display', maxw=0.22, shadow=None)
    # the shaft lying on V-blocks to the west, its coupling flanges
    k.tube((-3.3, -3.0, 0.75), (-3.3, 3.0, 0.75), 0.42, 'steelL', seg=16)
    for y in (-3.0, 3.0):
        k.tube((-3.3, y - 0.12, 0.75), (-3.3, y + 0.12, 0.75), 0.62, 'steel', seg=16)
    for y in (-2.0, 2.0):
        with k.at(-3.3, y, 0, 0):
            k.prism([(-0.5, 0.0), (0.5, 0.0), (0.5, 0.5), (0.25, 0.5), (0.0, 0.3), (-0.25, 0.5), (-0.5, 0.5)], -0.2, 0.2, 'craneYD', axis='y')
    # wicket gates (aerofoil vanes on stems) laid on bearers to the east
    for x in (2.6, 3.4):
        k.bx(x - 0.1, x + 0.1, -2.8, 2.8, 0.0, 0.12, 'woodD')
    for i in range(5):
        y = -2.2 + i * 1.1
        k.hull([(2.3, y - 0.18, 0.12), (3.7, y - 0.18, 0.12), (2.3, y + 0.25, 0.12), (3.7, y + 0.25, 0.12),
                (2.3, y + 0.02, 0.24), (3.7, y + 0.02, 0.24)], 'genG' if i % 2 else 'genGD')
        k.tube((2.0, y + 0.02, 0.18), (2.3, y + 0.02, 0.18), 0.06, 'steelL', seg=6)
    # collision: the cradle with the runner, the shaft, the vanes
    k.col(-1.85, 1.85, -1.9, 1.9, 0.0, z0 + 2.05)
    k.col(-3.75, -2.85, -3.15, 3.15, 0.0, 1.2)
    k.col(2.0, 3.75, -2.8, 2.8, 0.0, 0.3)


# ================================================================ the hall's bridge crane (layer 9)
BZ = 0.62      # rail top over the layer (the runway rail at CRANE + 0.55 .. 0.62)


def crane_end(k):
    """an end truck [2, 6] on the runway rail at local x -0.7: the truck beam, two wheels, buffers, the girder
    ends meeting it, the drive motor"""
    x = -0.7
    k.bb(x - 0.3, x + 0.3, -3.0, 3.0, BZ + 0.25, BZ + 0.85, 'craneY')
    for y in (-2.4, 2.4):
        k.tube((x - 0.12, y, BZ + 0.3), (x + 0.12, y, BZ + 0.3), 0.3, 'steelD', seg=12)
        k.tube((x, y + (0.7 if y > 0 else -0.7), BZ + 0.5), (x, y + (0.9 if y > 0 else -0.9), BZ + 0.5), 0.12, 'rubber', seg=8)
    for sy in (-1, 1):
        k.bb(x + 0.3, 1.0, sy * 1.5 - 0.32, sy * 1.5 + 0.32, BZ + 0.35, BZ + 1.55, 'craneY')
    k.bb(x + 0.3, x + 0.8, -0.6, -0.2, BZ + 0.85, BZ + 1.3, 'blueP')
    for i in range(4):
        k.bx(x + 0.32 + i * 0.12, x + 0.38 + i * 0.12, -0.605, -0.6, BZ + 0.9, BZ + 1.25, 'blueD', ink=False)
    k.bx(x - 0.31, x + 0.31, -0.5, 0.5, BZ + 0.86, BZ + 0.9, 'hazY', ink=False)


def crane_girder(k):
    """a 2 m module of the bridge [2, 6]: two box girders with diaphragm plates, the crab rails on top, the
    walkway with its railing on the south side, the festoon cable on its trolleys"""
    for sy in (-1, 1):
        y = sy * 1.5
        k.bx(-1.0, 1.0, y - 0.32, y + 0.32, BZ + 0.35, BZ + 1.55, 'craneY')
        a, b = sorted((y + sy * 0.32, y + sy * 0.327))
        k.bx(-0.03, 0.03, a, b, BZ + 0.4, BZ + 1.5, 'craneYD', ink=False)
        k.bx(-1.0, 1.0, y - 0.04, y + 0.04, BZ + 1.55, BZ + 1.63, 'steelD', ink=False)
    N.grating(k, -1.0, 1.0, -2.6, -1.82, BZ + 0.38, 'galvD', 'galv', pitch=0.2)
    with k.at(0, -2.55, BZ + 0.38, 0):
        railing(k, -1.0, 1.0, 0.0, 0.0, 'hazY', h=RAIL, posts=1.0, toe='craneYD', end_posts=(True, False))
    k.tube((-1.0, 2.2, BZ + 0.9), (1.0, 2.2, BZ + 0.9), 0.012, 'steelD', seg=3, ink=False)
    for i in range(3):
        x = -0.7 + i * 0.7
        k.tube((x, 2.2, BZ + 0.9), (x + 0.1, 2.2, BZ + 0.2 + 0.15 * (i % 2)), 0.02, 'cableB', seg=4, ink=False)
        k.tube((x + 0.1, 2.2, BZ + 0.2 + 0.15 * (i % 2)), (x + 0.35, 2.2, BZ + 0.9), 0.02, 'cableB', seg=4, ink=False)


def crane_mid(k):
    """the middle of the bridge [10, 6]: the girders, the crab (frame, the main hoist drum, the motor and its
    gearbox, the auxiliary hoist), the main hook block hanging on its ropes, the operator's cab, the capacity board"""
    for sy in (-1, 1):
        y = sy * 1.5
        k.bx(-5.0, 5.0, y - 0.32, y + 0.32, BZ + 0.35, BZ + 1.55, 'craneY')
        for i in range(5):
            x = -4.0 + i * 2.0
            a, b = sorted((y + sy * 0.32, y + sy * 0.327))
            k.bx(x - 0.03, x + 0.03, a, b, BZ + 0.4, BZ + 1.5, 'craneYD', ink=False)
        k.bx(-5.0, 5.0, y - 0.04, y + 0.04, BZ + 1.55, BZ + 1.63, 'steelD', ink=False)
    N.grating(k, -5.0, 5.0, -2.6, -1.82, BZ + 0.38, 'galvD', 'galv', pitch=0.2)
    with k.at(0, -2.55, BZ + 0.38, 0):
        railing(k, -5.0, 5.0, 0.0, 0.0, 'hazY', h=RAIL, posts=1.0, toe='craneYD', end_posts=(False, False))
    with k.at(-2.3, 2.0, BZ + 0.35, 180):
        yb = frame_board(k, -1.2, 1.2, 0.2, 1.0, -0.33, 'paperW', 'craneYD', d=0.03, bw=0.04)
        k.text('SWL 160 t', 0.3, 0.0, yb - 0.006, 0.42, 'hazK', font='display', maxw=2.0)
    # the crab
    z = BZ + 1.63
    k.bb(-1.6, 1.6, -2.0, 2.0, z, z + 0.35, 'craneYD')
    k.tube((-0.5, -1.4, z + 0.95), (-0.5, 1.4, z + 0.95), 0.55, 'steel', seg=16)
    for y in (-1.48, 1.4):
        k.tube((-0.5, y, z + 0.95), (-0.5, y + 0.08, z + 0.95), 0.66, 'steelD', seg=16)
    for i in range(6):
        y = -1.1 + i * 0.44
        k.tube((-0.5, y, z + 0.95), (-0.5, y + 0.03, z + 0.95), 0.565, 'steelD', seg=16, ink=False)
    k.bb(0.4, 1.4, -1.7, -0.6, z + 0.35, z + 1.2, 'blueP')
    k.tube((0.9, -0.6, z + 0.8), (0.9, 0.6, z + 0.8), 0.35, 'blueD', seg=12)
    for i in range(5):
        k.tube((0.9, 0.62 + i * 0.06, z + 0.8), (0.9, 0.645 + i * 0.06, z + 0.8), 0.37, 'blueP', seg=12, ink=False)
    k.bb(0.4, 1.3, 0.8, 1.7, z + 0.35, z + 1.0, 'craneY')
    k.tube((0.85, 1.25, z + 1.0), (0.85, 1.25, z + 1.3), 0.18, 'steel', seg=10)
    # the main hook block: eight falls of rope down to the block, the hook with its safety latch
    hz = -3.6
    for (dx, dy) in ((-0.75, -0.5), (-0.75, 0.5), (-0.25, -0.5), (-0.25, 0.5)):
        k.tube((-0.5 + dx * 0.4, dy, z + 0.4), (-0.5 + dx * 0.4, dy, hz + 0.8), 0.022, 'steelD', seg=4, ink=False)
    k.bb(-1.05, 0.05, -0.65, 0.65, hz + 0.2, hz + 0.85, 'craneY')
    for i in range(6):
        k.bx(-1.06, 0.06, -0.655, -0.65, hz + 0.25 + i * 0.1, hz + 0.3 + i * 0.1, 'hazK' if i % 2 else 'hazY', ink=False)
    k.tube((-0.5, 0.0, hz + 0.2), (-0.5, 0.0, hz - 0.2), 0.12, 'steelL', seg=8)
    hook = [(-0.5 + 0.25 * math.cos(a), 0.0, hz - 0.45 + 0.28 * math.sin(a)) for a in [-0.4 + i * 0.5 for i in range(9)]]
    for a, b in zip(hook, hook[1:]):
        k.tube(a, b, 0.09, 'steel', seg=8)
    k.tube(hook[0], (hook[0][0], 0.0, hz - 0.2), 0.03, 'hazY', seg=4, ink=False)
    # the operator's cab under the north girder at the east end of this piece
    with k.at(3.6, 1.5, BZ + 0.35, 180):
        k.bb(-0.8, 0.8, -0.7, 0.7, -2.0, 0.0, 'craneY')
        N.reveal(k, -0.65, 0.65, -1.5, -0.45, -0.7, 0.06, 'craneYD', back='glass')
        for sx in (-1, 1):
            with k.at(sx * 0.8, 0.0, 0.0, -90 * sx):
                k.pane(-0.5, 0.5, -1.5, -0.55, -0.002, -1)
        k.bx(-0.7, 0.7, -0.78, -0.7, -1.65, -1.5, 'craneYD', ink=False)


# ================================================================ the control room on the gallery [6, 4] (layer 4)
def control_room(k):
    """a glazed control room on the gallery deck: steel posts and a deep glazing band on the hall side, the solid
    back and ends, the door, the flat roof with an air handler, the consoles with their screens and chairs inside,
    the mimic board on the back wall"""
    x0, x1, y0, y1, zt = -2.9, 2.9, -1.6, 1.9, 2.9
    k.bx(x0, x1, y0, y1, 0.0, 0.08, 'steelD')
    # the back wall (+Y, against the hall wall) and the ends, solid to the roof; the front glazed
    k.bx(x0, x1, y1 - 0.12, y1, 0.08, zt, 'cream')
    for x in (x0, x1):
        a, b = sorted((x, x + (0.12 if x < 0 else -0.12)))
        k.bx(a, b, y0, y1 - 0.12, 0.08, zt, 'cream')
    k.bx(x0, x1, y0, y0 + 0.12, 0.08, 0.95, 'cream')
    N.glazing(k, x0 + 0.12, x1 - 0.12, 0.95, zt - 0.25, y0 + 0.06, 'frame', t=0.05, mull=[x0 + 0.12 + i * (x1 - x0 - 0.24) / 5 for i in range(1, 5)])
    k.bx(x0, x1, y0, y0 + 0.12, zt - 0.25, zt, 'cream')
    k.bb(x0 - 0.1, x1 + 0.1, y0 - 0.25, y1 + 0.05, zt, zt + 0.22, 'creamD')
    k.bb(0.6, 2.2, 0.0, 1.4, zt + 0.22, zt + 1.0, 'steel')
    N.vent(k, 1.4, zt + 0.6, -0.002, 1.2, 0.5, 'steelD', 'steel')
    # inside: the console desk with screens, two chairs, the mimic board
    k.bb(-2.2, 2.0, -0.6, 0.1, 0.08, 0.82, 'creamD')
    for i in range(4):
        x = -1.7 + i * 1.0
        k.bb(x - 0.32, x + 0.32, -0.15, 0.05, 0.82, 1.28, 'frame')
        k.bx(x - 0.28, x + 0.28, -0.155, -0.15, 0.86, 1.24, 'screen', ink=False)
        k.bx(x - 0.2, x + 0.1, -0.157, -0.155, 1.0, 1.04, 'lensG', ink=False)
    for x in (-1.0, 0.9):
        k.cylz(x, -1.0, 0.08, 0.45, 0.04, 'steelD', seg=6)
        k.bb(x - 0.24, x + 0.24, -1.24, -0.76, 0.45, 0.55, 'blueD')
        k.bb(x - 0.24, x + 0.24, -0.82, -0.72, 0.55, 1.0, 'blueD')
    k.bx(-2.4, 2.4, y1 - 0.14, y1 - 0.12, 0.9, 2.4, 'paperW', ink=False)
    for (a, b, z) in ((-2.0, 1.8, 1.9), (-1.5, -1.5, 1.2), (0.3, 0.3, 1.2)):
        if a == b:
            k.bx(a - 0.015, a + 0.015, y1 - 0.146, y1 - 0.14, 1.2, 1.9, 'genG', ink=False)
        else:
            k.bx(a, b, y1 - 0.146, y1 - 0.14, z - 0.015, z + 0.015, 'genG', ink=False)
    for i in range(3):
        k.bx(-1.68 + i * 1.8, -1.32 + i * 1.8, y1 - 0.15, y1 - 0.146, 1.0, 1.4, 'genGD', ink=False)
    # the door at the north end (-X... the west side) and its sign
    k.col(x0, x1, y0, y1, 0.0, zt)


def build_big(pal, ao):
    k = kit(pal).begin(); gantry_base(k); k.finish('Landmark_Gantry', ao=ao)
    k = kit(pal).begin(); gantry_top(k); k.finish('Landmark_GantryTop', ao=ao)
    k = kit(pal).begin(); unit_base(k); k.finish('Landmark_Unit', ao=ao)
    k = kit(pal).begin(); unit_top(k); k.finish('Unit_Top', ao=ao)
    k = kit(pal).begin(); runner(k); k.finish('Landmark_Runner', ao=ao)
    k = kit(pal).begin(); crane_end(k); k.finish('Crane_End', ao=ao)
    k = kit(pal).begin(); crane_girder(k); k.finish('Crane_Girder', ao=ao)
    k = kit(pal).begin(); crane_mid(k); k.finish('Landmark_CraneMid', ao=ao)
    k = kit(pal).begin(); control_room(k); k.finish('ControlRoom', ao=ao)
