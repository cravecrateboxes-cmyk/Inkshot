"""kit-garage: the landmark car and the car-bay props (see gw_base.py).

Landmark_Car: a made-up 1960s two-door coupe in mint green, up on four jack stands (x6: 25 m long, the sills 3 m off
the floor, so robots and the player run underneath). Split over three pieces placed together (theme symbol `with`):
  Landmark_Car       the body shell (side profile with the wheel arches, bevelled), the greenhouse with its pillars,
                     chrome strip, bumpers, grille, headlamps, tail lamps, plates, mirrors, handles, the hood propped
                     open over the engine bay (the straight-six, air cleaner, radiator, battery, hoses)
  Landmark_CarUnder  the underside: floor pan, frame rails, the live rear axle with its differential and leaf springs,
                     the gearbox, the exhaust with its muffler, the fuel tank, the front cross member and wishbones
                     with coil springs -- and the four jack stands
  Landmark_CarWheels the two rear wheels and the front-right wheel hanging free, the front-left hub with its brake
                     disc, calliper and studs (that wheel lies on the floor: Wheel_Off)
Car frame (real metres inside at(.., s=SC)): length along X, front toward +X; LIFT = how far the stands raise it.
Other pieces: FloorJack, Wheel_Off, DrainPan, Creeper."""
import math
import random

from gw_base import *  # noqa: F401,F403
import gw_base as B
import mx_lib as X

LIFT = 0.3
L2, W2 = 2.05, 0.85          # half length, half width (real)
AXF, AXR, AXZ, WR = 1.25, -1.2, 0.31, 0.31   # axles x, wheel centre height (on the ground), wheel radius


def side_profile(hood_cut=True):
    """the body's side silhouette (x, z) on the ground, wheel arches cut out; hood_cut lowers the engine bay"""
    pts = [(2.0, 0.27), (2.05, 0.4), (2.06, 0.62), (1.98, 0.75)]
    if hood_cut:
        pts += [(1.9, 0.76), (1.9, 0.52), (0.6, 0.52), (0.6, 0.84)]
    else:
        pts += [(1.4, 0.8), (0.6, 0.84)]
    pts += [(0.55, 0.85), (-1.0, 0.86), (-1.6, 0.85), (-1.9, 0.83), (-2.04, 0.74), (-2.06, 0.5), (-2.02, 0.3), (-1.92, 0.24)]
    # rear arch
    for i in range(10):
        a = math.radians(190 - i * 200 / 9)
        pts.append((AXR + math.cos(a) * 0.37, AXZ + math.sin(a) * 0.37))
    pts += [(AXR + 0.4, 0.22), (AXF - 0.4, 0.22)]
    for i in range(10):
        a = math.radians(190 - i * 200 / 9)
        pts.append((AXF + math.cos(a) * 0.37, AXZ + math.sin(a) * 0.37))
    pts += [(1.9, 0.24)]
    return [(x, z + LIFT) for (x, z) in pts]


def body_prism(m, prof, y0, y1, c, hull='full'):
    """a side profile [(x, z)] extruded across the car from y0 to y1 (bevelled edges)"""
    with at(m, 0, 0, 0, deg=-90):
        m.prism([(x, z) for (x, z) in prof], -y1, -y0, [c], hull=hull, bevel=True)


def greenhouse(m):
    """the cabin: glass all round (by face direction), the roof panel, A / B / C pillars and a chrome drip rail"""
    z0, z1 = 0.86 + LIFT, 1.33 + LIFT
    pts = [(x, sy * 0.8, z0) for x in (0.56, -1.02) for sy in (-1, 1)]
    pts += [(x, sy * 0.66, z1) for x in (0.02, -0.62) for sy in (-1, 1)]
    pts += [(0.1, sy * 0.68, z1 - 0.03) for sy in (-1, 1)] + [(-0.72, sy * 0.68, z1 - 0.04) for sy in (-1, 1)]
    X.soft_hull(m, pts, lambda f: 'carB' if f.normal.z > 0.75 else 'glassC', bulge=0.035)
    # pillars and frames: strips laid on the glass (3 mm proud), the roof edge drip rail
    for sy in (-1, 1):
        yo = sy * 0.004
        def side_pt(x, z):
            t = (z - z0) / (z1 - z0)
            return (x, sy * (0.8 - 0.14 * t) + yo * 2, z)
        for (xa, xb) in ((0.56, 0.02), (-0.36, -0.36), (-1.02, -0.62)):
            # a pillar from the beltline (xa) to the roof (xb), 6 cm wide
            pa, pb = side_pt(xa, z0 + 0.005), side_pt(xb, z1 - 0.01)
            if xa == xb:
                pa, pb = side_pt(xa - 0.03, z0 + 0.005), side_pt(xa - 0.03, z1 - 0.01)
                q = [pa, side_pt(xa + 0.03, z0 + 0.005), side_pt(xa + 0.03, z1 - 0.01), pb]
            else:
                q = [pa, (pa[0] - 0.07 * (1 if xa > 0 else -1), pa[1], pa[2]), (pb[0] - 0.07 * (1 if xa > 0 else -1), pb[1], pb[2]), pb]
            poly(m, q, 'carB', (0, sy, 0.3))
        sp2 = lambda x, z: (side_pt(x, z)[0], side_pt(x, z)[1] + sy * 0.004, side_pt(x, z)[2])
        poly(m, [sp2(0.5, z0 + 0.005), sp2(-0.98, z0 + 0.005), sp2(-0.98, z0 + 0.03), sp2(0.5, z0 + 0.03)], 'chrome', (0, sy, 0.3))
    # windscreen and back glass frames (chrome), wipers
    for sy in (-0.3, 0.25):
        B.rod(m, (0.5, sy, z0 + 0.03), (0.38, sy - 0.3, z0 + 0.12), 0.006, 'black', seg=6, ink=False)


def nose_tail(m):
    """grille, headlamps, bumpers, tail lamps, plates"""
    zl = LIFT
    # grille: a chrome surround and horizontal bars on the nose face
    xg = 2.062
    with at(m, xg, 0.0, 0.0, deg=90):
        # in this frame -Y is toward +X (the nose), plane y = 0
        B.bb(m, -0.5, 0.5, -0.03, 0.01, zl + 0.42, zl + 0.62, 'chrome', ink=False)
        for k in range(5):
            z = zl + 0.445 + k * 0.035
            B.flat_y(m, -0.46, 0.46, -0.034, z, z + 0.016, 'black')
        B.flat_y(m, -0.08, 0.08, -0.036, zl + 0.5, zl + 0.56, 'brass')
        for sx in (-1, 1):
            with at(m, sx * 0.64, 0.0, zl + 0.58, rx=90):
                X.ccyl(m, 0.0, 0.0, -0.02, 0.095, 0.05, 'chrome', ch=0.012, seg=16)
                disc(m, 0.0, 0.0, 0.032, 0.075, 'lampW', seg=14)
            with at(m, sx * 0.64, 0.0, zl + 0.44, rx=90):
                X.ccyl(m, 0.0, 0.0, -0.01, 0.035, 0.03, 'chrome', ch=0.006, seg=12)
                disc(m, 0.0, 0.0, 0.022, 0.026, 'orange', seg=12)
        # the front plate
        B.bb(m, -0.17, 0.17, -0.06, -0.03, zl + 0.24, zl + 0.34, 'label', ink=False)
        txt(m, 'WRENCH', 0.05, 0.0, -0.061, zl + 0.265, 'navy', font='display', maxw=0.3)
    # rear: tail lamps, the plate, the boot lock
    with at(m, -2.07, 0.0, 0.0, deg=-90):
        for sx in (-1, 1):
            X.hullp(m, [(sx * 0.68 + dx, dy, zl + z) for dx in (-0.1, 0.1) for dy in (-0.02, 0.01) for z in (0.52, 0.72)], 'toolR', ink=False)
            B.flat_y(m, sx * 0.68 - 0.08, sx * 0.68 + 0.08, -0.024, zl + 0.54, zl + 0.6, 'orange')
        B.bb(m, -0.17, 0.17, -0.05, -0.02, zl + 0.5, zl + 0.6, 'label', ink=False)
        txt(m, 'WRENCH', 0.05, 0.0, -0.051, zl + 0.525, 'navy', font='display', maxw=0.3)
        X.hullp(m, [(dx, dy, zl + 0.68 + dz) for dx in (-0.03, 0.03) for dy in (-0.02, 0.0) for dz in (-0.02, 0.02)], 'chrome', ink=False)
    # bumpers: rounded chrome bars wrapping the corners
    for (x, s) in ((2.06, 1), (-2.08, -1)):
        pts = []
        for yy in (-0.84, -0.7, 0.7, 0.84):
            dx = 0.0 if abs(yy) < 0.8 else -0.08
            for (u, z) in ((0.0, 0.3), (0.09, 0.33), (0.1, 0.4), (0.06, 0.44), (0.0, 0.43)):
                pts.append((x + s * (u + dx), yy, z + zl))
        X.soft_hull(m, pts, 'chrome', bulge=0.08)
        for sy in (-0.35, 0.35):
            X.hullp(m, [(x + s * (0.1 + dx), sy + dy, zl + z) for dx in (0.0, 0.06) for dy in (-0.04, 0.04) for z in (0.3, 0.42)] +
                    [(x + s * 0.17, sy, zl + 0.36)], 'black', ink=False)


def side_trim(m):
    """chrome side strip, door seams, handles, mirrors, fuel cap, badges on both sides; arch liners"""
    zl = LIFT
    for sy in (-1, 1):
        y = sy * (W2 + 0.004)
        f = sy
        poly(m, [(1.95, y, zl + 0.62), (-1.98, y, zl + 0.62), (-1.98, y, zl + 0.645), (1.95, y, zl + 0.645)], 'chrome', (0, f, 0))
        y2, y3 = y + sy * 0.0016, y + sy * 0.0032
        for (xa, za, xb, zb) in ((0.58, 0.24, 0.58, 0.85), (-0.62, 0.24, -0.62, 0.86)):
            poly(m, [(xa - 0.006, y2, zl + za), (xa + 0.006, y2, zl + za), (xb + 0.006, y2, zl + zb), (xb - 0.006, y2, zl + zb)], 'carBD', (0, f, 0))
        poly(m, [(0.58, y3, zl + 0.25), (-0.62, y3, zl + 0.25), (-0.62, y3, zl + 0.262), (0.58, y3, zl + 0.262)], 'carBD', (0, f, 0))
        # door handle
        X.hullp(m, [(xx, sy * (W2 + dy), zl + z) for xx in (-0.42, -0.28) for dy in (0.004, 0.025) for z in (0.7, 0.73)], 'chrome', ink=False)
        # wing mirror on a stalk
        B.rod(m, (0.46, sy * (W2 - 0.02), zl + 0.86), (0.42, sy * (W2 + 0.08), zl + 0.95), 0.012, 'chrome', seg=8, ink=False)
        X.hullp(m, [(0.42 + dx, sy * (W2 + 0.08 + dy), zl + 0.95 + dz) for dx in (-0.04, 0.03) for dy in (-0.05, 0.06) for dz in (-0.035, 0.035)], 'chrome')
        # badge on the front wing
        txt(m, 'MARINO', 0.045, 1.45, y + sy * 0.002, zl + 0.66, 'chrome', face='y-' if sy < 0 else 'y+', font='script', maxw=0.3)
        # arch liners: black wells set inside the arches
        for ax in (AXF, AXR):
            pts = [(ax + math.cos(math.radians(a)) * 0.36, sy * 0.62, zl + AXZ + math.sin(math.radians(a)) * 0.36) for a in range(-5, 186, 15)]
            pts += [(ax - 0.36, sy * 0.62, zl + AXZ - 0.05), (ax + 0.36, sy * 0.62, zl + AXZ - 0.05)]
            poly(m, pts[::-1] if sy > 0 else pts, 'black', (0, sy, 0))
    # fuel cap on the rear quarter (right side)
    with at(m, -1.6, W2 + 0.002, zl + 0.72, rx=-90):
        X.ccyl(m, 0.0, 0.0, 0.0, 0.05, 0.02, 'chrome', ch=0.006, seg=14)


def hood_and_bay(m):
    """the hood hinged at the windscreen and propped up; the engine bay under it"""
    zl = LIFT
    # bay floor, inner wings, the radiator support across the nose
    for k in range(4):   # the bay floor: four pressed panels
        xa = 0.62 + k * 0.29
        X.hullp(m, [(x, sy * 0.595, zl + z) for x in (xa + 0.005, xa + 0.28) for sy in (-1, 1) for z in (0.521, 0.53)] + [(xa + 0.14, 0.0, zl + 0.536)], 'black', ink=False)
    B.bb(m, 1.78, 1.89, -0.598, 0.598, zl + 0.515, zl + 0.74, 'carBD')
    B.bb(m, 1.66, 1.75, -0.46, 0.46, zl + 0.56, zl + 0.73, 'black')            # radiator core
    for k in range(9):
        B.flat_x(m, 1.655, -0.44 + k * 0.1, -0.4 + k * 0.1, zl + 0.58, zl + 0.71, 'steelD', face=-1)
    # the straight-six: block, rocker cover, the round air cleaner, exhaust manifold, alternator, fan
    B.bb(m, 0.82, 1.5, -0.2, 0.18, zl + 0.53, zl + 0.78, 'carBD')
    B.bb(m, 0.86, 1.46, -0.15, 0.13, zl + 0.78, zl + 0.84, 'chrome')
    for k in range(6):
        B.rod(m, (0.92 + k * 0.1, -0.14, zl + 0.84), (0.92 + k * 0.1, -0.14, zl + 0.856), 0.012, 'steelD', seg=10, ink=False)
    with at(m, 1.05, 0.05, zl + 0.84):
        X.ccyl(m, 0.0, 0.0, 0.0, 0.17, 0.08, 'black', ch=0.02, seg=18)
        X.ccyl(m, 0.0, 0.0, 0.08, 0.05, 0.03, 'chrome', ch=0.008, seg=12)
    X.tube(m, [(0.9, 0.2, zl + 0.66), (1.2, 0.26, zl + 0.62), (1.45, 0.24, zl + 0.66)], 0.03, 'rust', seg=8)
    B.rod(m, (1.55, -0.15, zl + 0.68), (1.62, -0.15, zl + 0.68), 0.06, 'steel', seg=14)
    for k in range(4):
        a = k * math.pi / 2 + 0.3
        X.hullp(m, [(1.6, math.cos(a + d) * r, zl + 0.62 + math.sin(a + d) * r) for d in (-0.25, 0.25) for r in (0.03, 0.14)] +
                [(1.61, math.cos(a) * 0.14, zl + 0.62 + math.sin(a) * 0.14)], 'black', ink=False)
    # battery with its terminals, hoses
    B.bb(m, 1.3, 1.55, 0.32, 0.55, zl + 0.53, zl + 0.72, 'black')
    for (yy, c) in ((0.37, 'toolR'), (0.5, 'black')):
        X.ccyl(m, 1.42, yy, zl + 0.72, 0.025, 0.03, c, ch=0.005, seg=10)
    X.tube(m, [(1.66, 0.25, zl + 0.68), (1.55, 0.22, zl + 0.74), (1.42, 0.12, zl + 0.75)], 0.03, 'rubber', seg=8)
    X.tube(m, [(1.66, -0.3, zl + 0.6), (1.5, -0.32, zl + 0.58), (1.4, -0.22, zl + 0.6)], 0.03, 'rubber', seg=8)
    # the hood: a panel hinged at x 0.6, z 0.84, raised 52 degrees, with its centre crease, the prop rod
    with at(m, 0.6, 0.0, zl + 0.845, ry=-52):
        X.soft_hull(m, [(x, sy * w, z) for (x, w, z) in ((0.0, 0.8, 0.0), (0.65, 0.8, 0.0), (1.3, 0.78, -0.05), (1.38, 0.74, -0.09)) for sy in (-1, 1)] +
                    [(x, sy * w, z + 0.035) for (x, w, z) in ((0.0, 0.79, 0.0), (0.65, 0.79, 0.01), (1.3, 0.77, -0.05)) for sy in (-1, 1)] + [(0.7, 0.0, 0.05)], 'carB', bulge=0.03)
        # the hood's inner frame (seen from under it): a rim, a cross brace and stamped lightening holes
        for (u0, u1, v0, v1) in ((0.06, 1.24, -0.62, -0.5), (0.06, 1.24, 0.5, 0.62), (0.06, 0.18, -0.5, 0.5), (1.12, 1.24, -0.5, 0.5), (0.6, 0.7, -0.5, 0.5)):
            B.flat_z(m, u0, u1, v0, v1, -0.004, 'carBD', face=-1)
        for (u, v) in ((0.38, -0.25), (0.38, 0.25), (0.92, -0.25), (0.92, 0.25)):
            poly(m, [(u + math.cos(a) * 0.14, v + math.sin(a) * 0.1, -0.006) for a in [i / 10 * 2 * math.pi for i in range(10)]][::-1], 'black', (0, 0, -1))
        txt(m, 'MARINO', 0.05, 0.65, 0.0, 0.052, 'chrome', face='up', font='display', valign='m', maxw=0.4)
    hx = 0.6 + math.cos(math.radians(52)) * 1.1
    hz = zl + 0.845 + math.sin(math.radians(52)) * 1.1
    B.rod(m, (1.74, 0.62, zl + 0.74), (hx, 0.62, hz - 0.02), 0.008, 'steelD', seg=8, ink=False)


def build_body(pal, ao):
    m = new(pal)
    with at(m, 0, 0, 0, s=SC):
        prof = side_profile(True)
        body_prism(m, prof, -W2, W2, 'carB')
        # front wings rising beside the engine bay
        wing = [(1.98, 0.75 + LIFT), (1.9, 0.765 + LIFT), (1.4, 0.8 + LIFT), (0.6, 0.84 + LIFT), (0.6, 0.52 + LIFT), (1.9, 0.52 + LIFT)]
        for (a, b) in ((-W2 - 0.001, -0.6), (0.6, W2 + 0.001)):
            body_prism(m, wing, a, b, 'carB')
        greenhouse(m)
        nose_tail(m)
        side_trim(m)
        hood_and_bay(m)
    S = SC
    cols = [cb(-12.4, -5.1, (0.22 + LIFT) * S, 12.4, 5.1, (0.85 + LIFT) * S),
            cb(-6.1, -4.8, (0.85 + LIFT) * S, 3.4, 4.8, (1.33 + LIFT) * S)]
    make('Landmark_Car', m, ao, bevel=0.06, cols=cols)


def stand(m, x, y, h):
    """a jack stand (real): three splayed legs on a pressed base, the ratchet column with its teeth, the V saddle,
    the release handle"""
    for i in range(3):
        a = i / 3 * 2 * math.pi + 0.3
        B.rod(m, (x + math.cos(a) * 0.13, y + math.sin(a) * 0.13, 0.0), (x + math.cos(a) * 0.03, y + math.sin(a) * 0.03, h * 0.62), 0.012, 'toolR', seg=8)
        X.hullp(m, [(x + math.cos(a) * 0.13 + dx, y + math.sin(a) * 0.13 + dy, dz) for dx in (-0.025, 0.025) for dy in (-0.025, 0.025) for dz in (0.0, 0.008)], 'toolRD', ink=False)
    X.ccyl(m, x, y, h * 0.5, 0.045, h * 0.16, 'toolR', ch=0.01, seg=12)
    X.hullp(m, [(x + dx, y + dy, z) for dx in (-0.02, 0.02) for dy in (-0.02, 0.02) for z in (h * 0.6, h - 0.04)], 'steel')
    for k in range(6):
        z = h * 0.66 + k * (h * 0.3) / 6
        X.hullp(m, [(x + 0.02 + dx, y + dy, z + dz) for dx in (0.0, 0.006) for dy in (-0.016, 0.016) for dz in (0.0, 0.012)], 'steelD', ink=False)
    X.hullp(m, [(x + dx, y + sy * w, h - 0.045 + z) for dx in (-0.04, 0.04) for (w, z) in ((0.02, 0.0), (0.042, 0.035)) for sy in (-1, 1)], 'steel')
    B.rod(m, (x, y + 0.04, h * 0.62), (x, y + 0.16, h * 0.7), 0.008, 'steel', seg=8, ink=False)
    X.ccyl(m, x, y + 0.16, h * 0.7 - 0.02, 0.014, 0.05, 'rubber', ch=0.004, seg=8)


def build_under(pal, ao):
    m = new(pal)
    zl = LIFT
    with at(m, 0, 0, 0, s=SC):
        zf = 0.22 + zl                  # the floor pan's underside
        for k in range(6):   # the floor pan: six pressed panels between stiffening ribs, rust patches
            xa = -1.95 + k * 0.65
            B.flat_z(m, xa + 0.02, xa + 0.63, -0.8, 0.8, zf - 0.003, 'black' if k % 2 else 'grey', face=-1)
            B.rod(m, (xa, -0.78, zf - 0.012), (xa, 0.78, zf - 0.012), 0.012, 'black', seg=6, ink=False)
        for (xa, xb, ya, yb) in ((-1.9, -1.55, -0.5, -0.1), (-0.55, -0.2, 0.1, 0.45), (1.05, 1.4, -0.4, 0.0)):
            poly(m, [((xa + xb) / 2 + math.cos(a) * (xb - xa) / 2 * (1 + 0.15 * math.sin(a * 3)), (ya + yb) / 2 + math.sin(a) * (yb - ya) / 2, zf - 0.007)
                     for a in [i / 9 * 2 * math.pi for i in range(9)]][::-1], 'rust', (0, 0, -1))
        # frame rails and cross members
        for sy in (-1, 1):
            B.bb(m, -1.95, 1.9, sy * 0.45 - 0.05, sy * 0.45 + 0.05, zf - 0.1, zf - 0.008, 'black')
        for x in (-1.5, -0.3, 0.9):
            B.bb(m, x - 0.05, x + 0.05, -0.395, 0.395, zf - 0.08, zf - 0.013, 'black')
        # gearbox and the prop shaft to the rear axle, the differential, the axle tubes, leaf springs
        B.bb(m, 0.2, 0.75, -0.13, 0.13, zf - 0.2, zf - 0.008, 'grey')
        B.rod(m, (0.2, 0.0, zf - 0.12), (AXR + 0.15, 0.0, AXZ + zl + 0.05), 0.035, 'steelD', seg=12)
        with at(m, AXR, 0.0, AXZ + zl):
            X.hullp(m, [(math.cos(a) * 0.15, math.sin(a) * 0.1 * 0 + dy, math.sin(a) * 0.15) for a in [i / 12 * 2 * math.pi for i in range(12)] for dy in (-0.12, 0.12)], 'grey')
            B.rod(m, (0.0, -0.12, 0.0), (0.0, -0.64, 0.0), 0.04, 'steelD', seg=12)
            B.rod(m, (0.0, 0.12, 0.0), (0.0, 0.64, 0.0), 0.04, 'steelD', seg=12)
        for sy in (-1, 1):
            pts = [(AXR - 0.6 + 1.2 * t, sy * 0.45, AXZ + zl - 0.04 - 0.1 * math.sin(t * math.pi)) for t in [k / 8 for k in range(9)]]
            X.tube(m, pts, 0.03, 'black', seg=8)
        # exhaust: down pipe, the muffler, the tail pipe out under the rear bumper
        X.tube(m, [(1.3, 0.3, zf + 0.1), (1.1, 0.3, zf - 0.12), (0.2, 0.25, zf - 0.13), (-0.3, 0.25, zf - 0.13)], 0.035, 'rust', seg=10)
        X.hullp(m, [(x, 0.25 + math.cos(a) * 0.14, zf - 0.13 + math.sin(a) * 0.08) for x in (-0.3, -1.0) for a in [i / 12 * 2 * math.pi for i in range(12)]], 'steelD')
        X.tube(m, [(-1.0, 0.25, zf - 0.13), (-1.6, 0.3, zf - 0.1), (-2.1, 0.32, zf - 0.08)], 0.03, 'rust', seg=10)
        for x in (-0.15, -1.2):
            B.rod(m, (x, 0.25, zf - 0.005), (x, 0.25, zf - 0.06), 0.01, 'rubber', seg=8, ink=False)
        # fuel tank between the rear frame rails
        B.bb(m, -1.9, -1.57, -0.38, 0.38, zf - 0.2, zf - 0.016, 'steelD')
        B.flat_z(m, -1.86, -1.6, -0.3, 0.3, zf - 0.204, 'rust', face=-1)
        # front cross member, wishbones and coil springs, the oil pan
        B.bb(m, AXF - 0.1, AXF + 0.1, -0.55, 0.55, zf - 0.14, zf - 0.01, 'black')
        for sy in (-1, 1):
            for dz in (0.0, 0.16):
                X.hullp(m, [(AXF + dx, sy * w, AXZ + zl - 0.08 + dz + dd) for (dx, w) in ((-0.15, 0.45), (0.15, 0.45), (0.0, 0.66)) for dd in (0.0, 0.025)], 'black')
            pts = [(AXF + math.cos(a) * 0.06, sy * 0.55 + math.sin(a) * 0.06, AXZ + zl - 0.06 + a * 0.012) for a in [i * 0.9 for i in range(15)]]
            X.tube(m, pts, 0.012, 'toolR', seg=5, ink=False)
        B.bb(m, 0.9, 1.45, -0.18, 0.15, zf - 0.16, zf + 0.04, 'black')
        X.ccyl(m, 1.2, 0.0, zf - 0.18, 0.03, 0.03, 'chrome', ch=0.006, seg=10)
        for k in range(3):
            X.hullp(m, [(1.2 + dx, dy, zf - 0.2 - k * 0.04 + dz) for dx in (-0.006, 0.006) for dy in (-0.006, 0.006) for dz in (0.0, 0.02)], 'oil', ink=False)
        # jack stands under the frame rails (front) and the axle (rear)
        for (x, y, h) in ((AXF - 0.35, -0.45, zf - 0.1), (AXF - 0.35, 0.45, zf - 0.1), (AXR, -0.58, AXZ + zl - 0.04), (AXR, 0.58, AXZ + zl - 0.04)):
            stand(m, x, y, h)
    S = SC
    cols = [cb(x * S - 0.9, y * S - 0.9, 0.0, x * S + 0.9, y * S + 0.9, (zl + 0.13) * S) for (x, y) in ((AXF - 0.35, -0.45), (AXF - 0.35, 0.45), (AXR, -0.58), (AXR, 0.58))]
    make('Landmark_CarUnder', m, ao, bevel=0.04, cols=cols)


def build_wheels(pal, ao):
    m = new(pal)
    zl = LIFT
    with at(m, 0, 0, 0, s=SC):
        for (x, sy) in ((AXR, -1), (AXR, 1), (AXF, 1)):
            y = sy * 0.72
            B.tyre(m, x, y, AXZ + zl, WR, 0.18, axis='y', hubc='hub', seg=10)
            with at(m, x, y + sy * 0.091, AXZ + zl, rx=-90 * sy):
                X.ccyl(m, 0.0, 0.0, 0.0, WR * 0.52, 0.035, 'chrome', ch=0.012, seg=12)
                X.ccyl(m, 0.0, 0.0, 0.035, 0.05, 0.02, 'chrome', ch=0.006, seg=12)
        # the bare front-left hub: brake disc, calliper, the hub with five studs
        y = -0.66
        with at(m, AXF, y, AXZ + zl, rx=90):
            X.ccyl(m, 0.0, 0.0, -0.01, 0.13, 0.02, 'steel', ch=0.004, seg=14)
            band(m, 0.0, 0.0, -0.012, 0.11, 0.134, 0.024, 'rust', seg=14)
            X.ccyl(m, 0.0, 0.0, 0.01, 0.07, 0.04, 'steelD', ch=0.008, seg=10)
            for i in range(5):
                a = i / 5 * 2 * math.pi
                X.ccyl(m, math.cos(a) * 0.05, math.sin(a) * 0.05, 0.05, 0.007, 0.03, 'chrome', ch=0.002, seg=8)
            X.hullp(m, [(math.cos(a) * r, math.sin(a) * r, dz) for a in (1.9, 2.5) for r in (0.08, 0.15) for dz in (-0.03, 0.03)], 'toolR')
        B.rod(m, (AXF, -0.55, AXZ + zl), (AXF, -0.64, AXZ + zl), 0.045, 'black', seg=12)
    S = SC
    cols = []
    for (x, sy) in ((AXR, -1), (AXR, 1), (AXF, 1)):
        cols.append(cb(x * S - WR * S, sy * 0.72 * S - 0.6, (AXZ + zl - WR) * S, x * S + WR * S, sy * 0.72 * S + 0.6, (AXZ + zl + WR) * S))
    make('Landmark_CarWheels', m, ao, bevel=0.03, cols=cols)


def build_jack(pal, ao):
    """the trolley jack (real 0.75 m, x6): the pressed red chassis on two front wheels and two rear castors, the lift
    arm with its saddle, the pump and the long handle with a rubber grip"""
    m = new(pal)
    with at(m, 0, 0, 0, s=SC):
        X.soft_hull(m, [(x, sy * w, z) for (x, w, z0, z1) in ((-0.35, 0.16, 0.04, 0.14), (0.0, 0.15, 0.04, 0.135), (0.3, 0.13, 0.04, 0.12), (0.38, 0.1, 0.05, 0.1))
                        for sy in (-1, 1) for z in (z0, z1)], 'toolR', bulge=0.03)
        for sy in (-1, 1):
            B.flat_y(m, -0.3, 0.25, sy * 0.163 if sy > 0 else -0.163, 0.06, 0.11, 'hazY', face=sy)
            txt(m, 'LIFTRITE', 0.03, -0.05, sy * 0.164, 0.072, 'black', face='y-' if sy < 0 else 'y+', font='cond', maxw=0.3)
            B.tyre(m, 0.32, sy * 0.14, 0.04, 0.04, 0.03, axis='y', seg=12, tread=False, nuts=0)
            X.hullp(m, [(-0.29 + dx, sy * 0.12 + dy, z) for dx in (-0.03, 0.03) for dy in (-0.03, 0.03) for z in (0.035, 0.045)], 'steelD', ink=False)
            B.rod(m, (-0.29, sy * 0.12 - 0.012, 0.022), (-0.29, sy * 0.12 + 0.012, 0.022), 0.022, 'black', seg=12)
        # the lift arm rising to the saddle
        B.bb(m, 0.0, 0.34, -0.05, 0.05, 0.1, 0.16, 'toolRD')
        X.ccyl(m, 0.36, 0.0, 0.14, 0.06, 0.03, 'steel', ch=0.008, seg=14)
        for k in range(6):
            a = k / 6 * 2 * math.pi
            X.hullp(m, [(0.36 + math.cos(a) * 0.055 + dx, math.sin(a) * 0.055 + dy, 0.17 + dz) for dx in (-0.006, 0.006) for dy in (-0.006, 0.006) for dz in (0.0, 0.012)], 'steelD', ink=False)
        X.ccyl(m, -0.15, 0.0, 0.12, 0.045, 0.06, 'steel', ch=0.008, seg=12)
        # the handle: two-piece tube from the pump socket, the grip
        B.rod(m, (-0.36, 0.0, 0.13), (-0.98, 0.0, 0.62), 0.016, 'toolR', seg=10)
        B.rod(m, (-0.88, 0.0, 0.54), (-1.0, 0.0, 0.64), 0.022, 'rubber', seg=12)
    make('FloorJack', m, ao, bevel=0.03, cols=[cb(-2.3, -1.0, 0.0, 2.4, 1.0, 1.1)])


def build_wheel_off(pal, ao):
    """the removed front wheel lying on its side, its hub cap upside down beside it with the five wheel nuts in it"""
    m = new(pal)
    with at(m, 0, 0, 0, s=SC):
        B.tyre_flat(m, -0.03, 0.0, 0.0, WR, 0.18, hubc='hub', seg=18)
        X.ccyl(m, 0.3, -0.24, 0.0, 0.13, 0.03, 'chrome', ch=0.012, seg=16, r_top=0.15)
        disc(m, 0.3, -0.24, 0.031, 0.12, 'steel', seg=16)
        for i in range(5):
            a = i * 1.2 + 0.4
            X.hullp(m, [(0.3 + math.cos(a) * 0.05 + math.cos(k / 6 * 2 * math.pi) * 0.012, -0.24 + math.sin(a) * 0.05 + math.sin(k / 6 * 2 * math.pi) * 0.012, 0.031 + dz)
                        for k in range(6) for dz in (0.0, 0.02)], 'chrome', ink=False)
    make('Wheel_Off', m, ao, bevel=0.03, cols=[cb(-1.95, -1.95, 0.0, 1.95, 1.95, 1.1)])


def build_pan(pal, ao):
    """the oil drain pan: a black plastic tub with a rolled rim, the drained oil in it, the pour spout and its cap"""
    m = new(pal)
    with at(m, 0, 0, 0, s=SC):
        X.ccyl(m, 0.0, 0.0, 0.0, 0.23, 0.11, 'black', ch=0.02, seg=20, r_top=0.27)
        band(m, 0.0, 0.0, 0.1, 0.25, 0.285, 0.022, 'black', seg=20)
        disc(m, 0.0, 0.0, 0.095, 0.25, 'oil', seg=20)
        for (dx, dy, r) in ((0.08, 0.05, 0.03), (-0.1, -0.04, 0.02)):
            disc(m, dx, dy, 0.097, r, 'woodD', seg=10)
        X.ccyl(m, 0.0, 0.27, 0.06, 0.035, 0.06, 'black', ch=0.008, seg=12)
        X.ccyl(m, 0.0, 0.27, 0.12, 0.03, 0.02, 'orange', ch=0.004, seg=12)
        X.tube(m, [(-0.1, -0.27, 0.1), (0.0, -0.32, 0.12), (0.1, -0.27, 0.1)], 0.012, 'black', seg=8)
    make('DrainPan', m, ao, bevel=0.02, cols=[cb(-1.7, -1.7, 0.0, 1.7, 1.7, 0.75)])


def build_creeper(pal, ao):
    """the mechanic's creeper: a padded vinyl deck with a headrest on a bent tube frame, six castors"""
    m = new(pal)
    with at(m, 0, 0, 0, s=SC):
        X.soft_hull(m, [(x, sy * w, z) for (x, w) in ((-0.45, 0.2), (0.0, 0.215), (0.4, 0.22), (0.47, 0.18)) for sy in (-1, 1) for z in (0.07, 0.1)], 'toolR', bulge=0.02)
        X.hullp(m, [(x, sy * w, z) for (x, w) in ((0.32, 0.14), (0.46, 0.13)) for sy in (-1, 1) for z in (0.1, 0.13)], 'toolR')
        for k in range(5):
            x = -0.4 + k * 0.17
            B.flat_z(m, x - 0.004, x + 0.004, -0.19, 0.19, 0.1035, 'toolRD')
        for sy in (-1, 1):
            X.tube(m, [(-0.47, sy * 0.21, 0.07), (0.0, sy * 0.225, 0.065), (0.45, sy * 0.2, 0.07)], 0.012, 'black', seg=8)
        for (x, y) in ((-0.42, -0.17), (-0.42, 0.17), (0.0, -0.2), (0.0, 0.2), (0.42, -0.15), (0.42, 0.15)):
            X.hullp(m, [(x + dx, y + dy, z) for dx in (-0.025, 0.025) for dy in (-0.025, 0.025) for z in (0.055, 0.07)], 'steelD', ink=False)
            B.rod(m, (x - 0.01, y - 0.015, 0.025), (x - 0.01, y + 0.015, 0.025), 0.025, 'black', seg=12)
    make('Creeper', m, ao, bevel=0.02, cols=[cb(-2.9, -1.4, 0.0, 2.9, 1.4, 0.8)])


def build_car(pal, ao):
    build_body(pal, ao)
    build_under(pal, ao)
    build_wheels(pal, ao)
    build_jack(pal, ao)
    build_wheel_off(pal, ao)
    build_pan(pal, ao)
    build_creeper(pal, ao)
