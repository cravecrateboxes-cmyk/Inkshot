"""kit-volcanoforge works: the robot smelter (landmark, zone 2: a riveted blast-furnace shaft on a firebrick hearth,
bustle pipe and tuyeres, gas uptakes, the skip incline, the cast-house deck with its pulpit and tapping arm, the
runner pouring into a ladle, the lava channel feeding its heat jacket), and the props of the caldera and the casting
floor: six-axis robot arms on pedestals (two poses), casting molds on a roller bed, ingot stacks, the ladle car, the
slag pot, a conveyor, consoles, a parts rack, ore heaps, ore tubs on rails, a tracked core drill, heat shields,
crates, drums, a sensor mast and heat-pipe runs. No four-legged machines anywhere."""
import math
import random

import nm_kit as N
import nm58_kit as X
from nm_kit import EMB
from vfg_rock import kerbs, crust, lava_surface, RAIL


def tub(k, rnd, L=0.6, R=0.46, depth=0.36, body='paintO', ends='rust', rim='steelD', ore=True, z=1.0):
    """a round-bottomed steel tub along Y (-L..L), its rim at height z: a U section lofted along, end plates, a rolled
    rim, three ribs round its belly, heaped with ore"""
    from ib_lib import mat_trs
    U = []
    for i in range(8):
        a = math.pi + i / 7 * math.pi
        U.append((math.cos(a) * R, z + math.sin(a) * depth))
    inner = [(y * 0.9, z + (zz - z) * 0.88) for (y, zz) in U]
    k.push(0, 0, 90)
    N.loft_x(k, [(-L, U + list(reversed(inner))), (L, U + list(reversed(inner)))], body)
    k.pop()
    old = k.m.parent
    for y0 in (-L - 0.02, L):
        k.m.parent = old @ mat_trs((0, 0, 0), (90, 0, 0))
        k.plate([(yy, zz) for (yy, zz) in U], -y0 - 0.02, -y0, ends)
        k.m.parent = old
    for t in (-L * 0.6, 0.0, L * 0.6):
        k.tube([(math.cos(math.pi + j / 6 * math.pi) * (R + 0.01), t, z + math.sin(math.pi + j / 6 * math.pi) * (depth + 0.01)) for j in range(7)], 0.018,
               ends, seg=5, ink=False)
    for x in (-R, R):
        k.tube([(x, -L - 0.035, z), (x, L + 0.035, z)], 0.025, rim, seg=6)
    if ore:
        pts = []
        for i in range(14):
            a = i / 14 * 2 * math.pi
            pts.append((math.cos(a) * R * 0.87, math.sin(a) * L * 0.93, z - 0.05))
            pts.append((math.cos(a + 0.2) * R * 0.6, math.sin(a + 0.2) * L * 0.65, z + 0.08 + rnd.uniform(0.0, 0.05)))
        for i in range(6):
            pts.append((rnd.uniform(-R * 0.55, R * 0.55), rnd.uniform(-L * 0.65, L * 0.65), z + 0.12 + rnd.uniform(0.0, 0.12)))
        k.hull(pts, lambda f: 'oreR' if f.normal.z > 0.6 else 'ore')
        for i in range(2):
            N.rock(k, rnd, (rnd.uniform(-R * 0.6, R * 0.6), rnd.uniform(-L * 0.7, L * 0.7), z + 0.12 + 0.006 * i), 0.09, 0.08, 0.1,
                   ('oreY', 'ore', 'oreD') if i % 2 else ('oreR', 'ore', 'oreD'), n=6, top=2, ink=False)


# ================================================================ a six-axis robot arm
def arm6(k, x, y, z, yaw, a1, a2, a3, s=1.0, body='paintO', joint='servoD', tool='grip'):
    """an industrial arm: a round base, the turret, shoulder / elbow / wrist joints (drums across the arm plane),
    a boxy upper arm, a tapered forearm, the wrist and a tool (two-finger gripper or a lance). a1, a2, a3: the link
    elevations in degrees (from horizontal), yaw: the arm plane's heading"""
    c, sn = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    k.lathe([(0.0, 0.0), (0.42 * s, 0.0), (0.42 * s, 0.1 * s), (0.36 * s, 0.14 * s), (0.34 * s, 0.4 * s), (0.3 * s, 0.44 * s), (0.0, 0.44 * s)],
            lambda i: joint if i < 2 else body, seg=16, x=x, y=y, z=z)
    for i in range(6):
        a = i / 6 * 2 * math.pi
        k.cylr(x + math.cos(a) * 0.37 * s, y + math.sin(a) * 0.37 * s, z + 0.1 * s, 0.025 * s, 0.03 * s, 'steel', seg=6, ink=False)
    S = (x, y, z + 0.8 * s)
    k.rbr(x, y, z + 0.6 * s, 0.58 * s, 0.5 * s, 0.34 * s, body, rot=(0, 0, yaw), ch=0.06 * s)

    def drum(p, r, w):
        ax = (sn, -c)
        k.cylr(p[0] - ax[0] * w / 2, p[1] - ax[1] * w / 2, p[2], r, w, joint, seg=14, rot=(90, 0, yaw), ch=r * 0.15)
        k.cylr(p[0] - ax[0] * (w / 2 + 0.02 * s), p[1] - ax[1] * (w / 2 + 0.02 * s), p[2], r * 0.55, w + 0.04 * s, 'steel', seg=10, rot=(90, 0, yaw),
               ink=False)

    def link(p, e, L, w, h, col):
        ex, ez = math.cos(math.radians(e)), math.sin(math.radians(e))
        q = (p[0] + c * ex * L, p[1] + sn * ex * L, p[2] + ez * L)
        k.rbr((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2, L, w, h, col, rot=(0, -e, yaw), ch=min(w, h) * 0.22, seg=2)
        return q
    drum(S, 0.24 * s, 0.6 * s)
    E = link(S, a1, 1.25 * s, 0.32 * s, 0.38 * s, body)
    drum(E, 0.19 * s, 0.48 * s)
    W = link(E, a2, 1.0 * s, 0.22 * s, 0.24 * s, body)
    drum(W, 0.12 * s, 0.32 * s)
    T = link(W, a3, 0.28 * s, 0.14 * s, 0.14 * s, joint)
    ex, ez = math.cos(math.radians(a3)), math.sin(math.radians(a3))
    if tool == 'grip':
        for side in (-1, 1):
            o = (-sn * side * 0.06 * s, c * side * 0.06 * s)
            a = (T[0] + o[0], T[1] + o[1], T[2])
            b = (T[0] + o[0] + c * ex * 0.22 * s, T[1] + o[1] + sn * ex * 0.22 * s, T[2] + ez * 0.22 * s)
            k.tube([a, b], 0.025 * s, 'steel', seg=6, ink=False)
    else:
        b = (T[0] + c * ex * 1.1 * s, T[1] + sn * ex * 1.1 * s, T[2] + ez * 1.1 * s)
        k.tube([T, b], 0.035 * s, 'heatB', seg=8)
    # the cable loom along the arm
    k.tube([(S[0], S[1], S[2] + 0.22 * s), ((S[0] + E[0]) / 2, (S[1] + E[1]) / 2, (S[2] + E[2]) / 2 + 0.26 * s), (E[0], E[1], E[2] + 0.2 * s)],
           0.03 * s, 'hose', seg=6, ink=False)
    return T


def arm_prop(k, ao):
    """Arm_A / Arm_B [2, 2]: a six-axis arm on its steel pedestal (bolted plate, hazard ring painted round it), two
    poses: reaching down with the gripper, and raised with a sampling lance"""
    for name, poses, tool in (('Arm_A', (62, -20, -55), 'grip'), ('Arm_B', (78, 25, 5), 'lance')):
        k.begin()
        k.rb(-0.8, 0.8, -0.8, 0.8, 0.0, 0.08, 'steelD', ch=0.02)
        for sx in (-1, 1):
            for sy in (-1, 1):
                k.cylr(sx * 0.68, sy * 0.68, 0.075, 0.03, 0.02, 'steel', seg=6, ink=False)
        ring_ = []
        for i in range(12):
            a0, a1 = i / 12 * 2 * math.pi, (i + 0.5) / 12 * 2 * math.pi
            ring_.append([(math.cos(a0) * 0.62, math.sin(a0) * 0.62, 0.083), (math.cos(a1) * 0.62, math.sin(a1) * 0.62, 0.083),
                          (math.cos(a1) * 0.72, math.sin(a1) * 0.72, 0.083), (math.cos(a0) * 0.72, math.sin(a0) * 0.72, 0.083)])
        k.polys(ring_, 'paintY', (0, 0, 1))
        k.lathe([(0.0, 0.0), (0.36, 0.0), (0.36, 0.05), (0.26, 0.1), (0.24, 0.62), (0.32, 0.66), (0.32, 0.72), (0.0, 0.72)], 'steelD', seg=12, z=0.08)
        arm6(k, 0.0, 0.0, 0.8, -90 if tool == 'grip' else -60, *poses, s=0.85, tool=tool)
        k.col(-0.45, 0.45, -0.45, 0.45, 0.0, 1.8)
        k.finish(name, ao=ao)


# ================================================================ the smelter (landmark, zone 2)
HX, HY = 0.5, 1.5        # the hearth / shaft centre


def smelter(k, ao):
    """Landmark_Smelter [16, 12]: hearth, shaft, bustle pipe and tuyeres, top platform, uptakes and downcomer, the
    lava heat jacket fed by the channel on the west, the taphole, runner and the ladle car on its rails"""
    k.begin()
    rnd = random.Random(91)
    # the plinth and the firebrick hearth (octagonal, banded with steel)
    k.lathe([(0.0, 0.0), (3.55, 0.0), (3.55, 0.2), (3.47, 0.3), (0.0, 0.3)], lambda i: 'conc' if i < 2 else 'steelD', seg=8, x=HX, y=HY, a0=math.pi / 8)
    k.lathe([(3.05, 0.3), (3.05, 3.3), (2.9, 3.45), (0.0, 3.45)], lambda i: 'brickF' if i == 0 else 'brickFD', seg=8, x=HX, y=HY, a0=math.pi / 8)
    for z in (0.9, 1.7, 2.5):
        k.lathe([(3.04, z - 0.09), (3.1, z - 0.07), (3.1, z + 0.07), (3.04, z + 0.09)], 'steelD', seg=8, x=HX, y=HY, a0=math.pi / 8, ink=False,
                caps=False)
    # brick courses: mortar lines on each face of the octagon
    marks = []
    for f in range(8):
        a0, a1 = (f + 0.5) / 8 * 2 * math.pi - math.pi / 8 + math.pi / 8, (f + 1.5) / 8 * 2 * math.pi
        a0 = f / 8 * 2 * math.pi + math.pi / 8
        a1 = (f + 1) / 8 * 2 * math.pi + math.pi / 8
        p0 = (HX + math.cos(a0) * 3.06, HY + math.sin(a0) * 3.06)
        p1 = (HX + math.cos(a1) * 3.06, HY + math.sin(a1) * 3.06)
        for z in (0.55, 1.3, 2.1, 2.9):
            marks.append([(p0[0], p0[1], z), (p1[0], p1[1], z), (p1[0], p1[1], z + 0.025), (p0[0], p0[1], z + 0.025)])
    for m in marks:
        nx, ny = (m[0][1] - m[1][1]), (m[1][0] - m[0][0])
        L = math.hypot(nx, ny)
        k.poly(m, 'mortar', (-nx / L, -ny / L, 0) if (m[0][0] - HX) * nx + (m[0][1] - HY) * ny < 0 else (nx / L, ny / L, 0))
    # the shaft: a riveted steel shell, belly and taper, hoops
    prof = [(2.85, 3.45), (3.05, 6.0), (2.95, 9.0), (2.5, 13.5), (2.25, 16.4), (0.0, 16.4)]
    k.lathe(prof, lambda i: ('rust' if i < 2 else 'rustD') if i < 4 else 'steelD', seg=16, x=HX, y=HY)
    for z in (4.6, 7.4, 10.4, 13.2, 15.6):
        r = 3.05 - max(0, (z - 6.0)) * 0.098 if z > 6 else 2.9 + (z - 3.45) * 0.06
        k.lathe([(r - 0.01, z - 0.08), (r + 0.05, z - 0.05), (r + 0.05, z + 0.05), (r - 0.01, z + 0.08)], 'steelD', seg=16, x=HX, y=HY, ink=False, caps=False)
    # the bustle pipe and eight tuyeres down to the hearth (peep sights glow: Smelter_Glow)
    X.ring(k, HX, HY, 3.9, 3.55, 0.3, 'steelD', seg=16, tseg=8, ink=True)
    for i in range(8):
        a = i / 8 * 2 * math.pi
        c, s = math.cos(a), math.sin(a)
        k.tube([(HX + c * 3.55, HY + s * 3.55, 3.7), (HX + c * 3.55, HY + s * 3.55, 3.0), (HX + c * 3.12, HY + s * 3.12, 2.75)], 0.1, 'steel', seg=6)
        k.cylr(HX + c * 3.5, HY + s * 3.5, 2.6, 0.13, 0.28, 'brass', seg=6, rot=(0, 90, math.degrees(a)), ink=False)
    # the top: a platform ring with its rail, the charging hopper, two uptakes into the downcomer
    k.lathe([(1.0, 16.4), (3.2, 16.4), (3.2, 16.55), (1.0, 16.55)], 'steelD', seg=16, x=HX, y=HY)
    ring = [(HX + math.cos(i / 14 * 2 * math.pi) * 3.1, HY + math.sin(i / 14 * 2 * math.pi) * 3.1) for i in range(15)]
    X.railing(k, ring, 1.0, 'steelD', 'paintY', every=2.0, z0=16.55, r=0.022, foot=False)
    k.lathe([(0.3, 16.5), (1.4, 18.0), (1.5, 18.2), (0.0, 18.2)], 'steel', seg=12, x=HX, y=HY)
    for s in (-1, 1):
        k.tube([(HX + s * 1.6, HY, 16.5), (HX + s * 1.6, HY, 19.4), (HX + s * 0.4, HY, 20.4)], 0.42, 'steel', seg=12)
    k.lathe([(0.0, 19.9), (0.62, 19.9), (0.66, 20.0), (0.66, 20.1), (0.6, 20.15), (0.6, 20.6), (0.42, 21.0), (0.0, 21.1)], lambda i: 'steelD' if i in (1, 2) else 'rust',
            seg=14, x=HX, y=HY)
    k.tube([(HX + 0.3, HY + 0.1, 20.6), (HX + 3.5, HY + 1.6, 20.2), (6.9, 5.1, 16.0), (7.1, 5.2, 3.0), (7.1, 5.2, 0.0)], 0.5, 'rust', seg=12)
    k.rb(6.4, 7.8, 4.5, 5.9, 0.0, 0.5, 'conc', ch=0.04)
    for z in (5.0, 10.0):
        k.rb(7.05, 7.9, 4.95, 5.45, z - 0.15, z + 0.15, 'steelD', ch=0.02, ink=False)
    # the taphole, the runner to the ladle (the molten metal is Smelter_Glow)
    k.rb(HX - 0.7, HX + 0.7, HY - 3.25, HY - 2.8, 0.3, 1.6, 'brickFD', ch=0.04)
    st = [(HY - 2.9, 0.95), (HY - 4.9, 1.65)]
    for i, ((y0, z0), (y1, z1)) in enumerate(zip(st, st[1:])):
        L = math.hypot(y1 - y0, z1 - z0)
        e = math.degrees(math.atan2(z1 - z0, abs(y1 - y0)))
        k.rbr(HX, (y0 + y1) / 2, (z0 + z1) / 2 - 0.14, 0.75, L, 0.22, 'refr', rot=(e, 0, 0), ch=0.03)
        for sx in (-1, 1):
            k.rbr(HX + sx * 0.36, (y0 + y1) / 2, (z0 + z1) / 2 + 0.02, 0.09, L, 0.3, 'brickFD', rot=(e, 0, 0), ch=0.02)
    for (y, z) in ((HY - 3.2, 0.0), (HY - 4.6, 0.0)):
        k.rb(HX - 0.32, HX + 0.32, y - 0.15, y + 0.15, 0.0, 1.05 + (HY - 3.2 - y) * 0.36, 'steelD', ch=0.02)
    # the ladle car on its rails
    for x in (-1.4, 2.4):
        pass
    for y in (-4.9, -3.9):
        k.rb(-1.6, 2.6, y - 0.05, y + 0.05, 0.0, 0.12, 'steel', ch=0.01, ink=False)
    for i in range(6):
        x = -1.4 + i * 0.75
        k.rb(x - 0.12, x + 0.12, -5.3, -3.5, 0.0, 0.06, 'wood', ch=0.01, ink=False)
    k.rb(-0.6, 1.6, -5.1, -3.7, 0.2, 0.55, 'paintK', ch=0.03)
    for x in (-0.35, 1.35):
        for y in (-4.9, -3.9):
            k.cylr(x, y - 0.06, 0.24, 0.2, 0.12, 'steelD', seg=12, rot=(-90, 0, 0), ch=0.02)
    k.lathe([(0.0, 0.0), (0.82, 0.0), (0.95, 0.15), (1.05, 1.2), (1.1, 1.45), (1.18, 1.52), (1.12, 1.6), (0.96, 1.55), (0.9, 1.4), (0.0, 1.4)],
            lambda i: 'heatB' if i in (5, 6) else ('paintK' if i < 2 else 'steelD'), seg=16, x=HX, y=-4.4, z=0.55)
    for sx in (-1, 1):
        k.cylr(HX + sx * 1.05, -4.4, 1.55, 0.16, 0.25, 'steel', seg=10, rot=(0, 90 * sx, 0), ch=0.02)
    # the heat jacket: a riveted steel box where the lava channel runs in under the hearth
    k.push(0.0, -0.5)
    kerbs(k, rnd, -8.0, -4.6)
    crust(k, rnd, -7.8, -4.8, -0.7, 0.7, 4)
    k.rb(-4.6, -2.4, -1.6, 1.6, 0.0, 2.6, 'steel', ch=0.04)
    k.rb(-4.7, -2.3, -1.7, 1.7, 2.6, 2.75, 'steelD', ch=0.02)
    k.push(-4.6, 0, -90)
    X.hazard(k, -1.5, 1.5, 2.15, 2.5, 0.0, 'paintY', 'paintK')
    X.gauge(k, -1.0, 1.6, 0.0, 0.12, 'brass', 'paper', 'red')
    X.gauge(k, 1.0, 1.6, 0.0, 0.12, 'brass', 'paper', 'red')
    k.text('HEAT JACKET', 0.16, 0.0, -0.006, 1.35, 'paintY', face='y-', font='display', maxw=1.4, shadow='ink')
    k.pop()
    for i, y in enumerate((-0.9, 0.0, 0.9)):
        k.tube([(-3.6 - 0.1 * i, y, 2.75), (-3.6 - 0.1 * i, y, 3.3 + 0.1 * i), (-2.9, y + 0.3, 3.5 + 0.1 * i), (-2.3, y + 0.6, 3.6)], 0.14, 'copper', seg=10)
        X.ring(k, -3.6 - 0.1 * i, y, 2.95, 0.15, 0.025, 'steelD', seg=10, tseg=4)
    k.pop()
    k.col(HX - 3.1, HX + 3.1, HY - 3.1, HY + 3.1, 0.0, 16.4)
    k.col(HX - 0.7, HX + 0.7, HY - 3.3, HY - 2.8, 0.0, 1.6)
    k.col(-4.7, -2.3, -2.2, 1.2, 0.0, 2.75)
    k.col(-8.0, -4.6, -2.0, 1.0, 0.0, RAIL + 0.03)
    k.col(-0.75, 1.75, -5.15, -3.65, 0.0, 2.1)
    k.col(6.4, 7.8, 4.5, 5.9, 0.0, 4.0)
    k.finish('Landmark_Smelter', ao=ao)

    # the cast-house deck on the east, its stairs, the pulpit, the tapping arm, the skip incline in the south-west
    k.begin()
    DZ = 2.8
    X.stairs(k, 6.2, 7.8, -6.0, -2.0, DZ, 8, 'steel', 'steelD', nose='paintY')
    k.wcol(4.2, 7.8, -2.0, 4.3, 0.0, DZ)
    k.rb(4.2, 7.8, -2.02, 4.32, DZ - 0.1, DZ, 'steel', ch=0.012)
    for x in (4.35, 7.65):
        for y in (-1.85, 1.1, 4.15):
            X.ibeam(k, 0.0, DZ - 0.11, x, y, 0.16, 0.18, 'paintK', axis='z')
    k.rb(4.16, 7.84, -2.06, -1.9, DZ - 0.45, DZ - 0.1, 'paintK', ch=0.01)
    X.railing(k, [(6.15, -1.96), (4.26, -1.96), (4.26, 4.26), (5.3, 4.26)], 1.05, 'steelD', 'paintY', every=1.2, z0=DZ, kick='paintK')
    X.railing(k, [(7.76, -1.96), (7.76, 1.7)], 1.05, 'steelD', 'paintY', every=1.2, z0=DZ, kick='paintK')
    for x in (6.22, 7.76):
        k.tube([(x, -5.6, 1.35), (x, -2.0, DZ + 1.05)], 0.026, 'paintY', seg=8)
        for (y, zb) in ((-5.6, 0.35), (-3.8, 1.75)):
            k.cylr(x, y, zb, 0.022, 1.0 + (DZ + 1.05 - 1.35) * (y + 5.6) / 3.6 + 1.35 - (zb + 1.0) + 0.0, 'steelD', seg=8)
    # the pulpit: a steel cabin with windows on three sides, a roof with an overhang, the door
    px0, px1, py0, py1, ph = 5.4, 7.7, 1.8, 4.25, 2.5
    k.rb(px0, px1, py0, py1, DZ + 0.004, DZ + 0.9, 'steel', ch=0.03)
    for (x0, x1) in ((px0, px0 + 0.12), (px1 - 0.12, px1)):
        k.rb(x0, x1, py0, py1, DZ + 0.9, DZ + ph, 'steel', ch=0.02)
    k.rb(px0 + 0.12, px1 - 0.12, py1 - 0.12, py1, DZ + 0.9, DZ + ph, 'steel', ch=0.02)
    k.rb(px0 + 0.12, px1 - 0.12, py0, py0 + 0.1, DZ + 2.0, DZ + ph, 'steel', ch=0.02)
    k.rb(px0 + 0.12, px1 - 0.12, py0 + 0.03, py0 + 0.06, DZ + 0.9, DZ + 2.0, 'glassD', ch=0.004, ink=False)
    for x in (px0 + 0.85, px0 + 1.55):
        k.rb(x - 0.03, x + 0.03, py0 - 0.01, py0 + 0.1, DZ + 0.905, DZ + 1.99, 'steelD', ch=0.006, ink=False)
    k.rb(px0 - 0.15, px1 + 0.15, py0 - 0.3, py1 + 0.1, DZ + ph, DZ + ph + 0.14, 'steelD', ch=0.03)
    k.text('PULPIT 1', 0.16, (px0 + px1) / 2, py0 - 0.012, DZ + 0.45, 'paintY', face='y-', font='display', maxw=1.6)
    N.lamp_fixture(k, px0 + 0.3, py0 - 0.26, DZ + ph - 0.1, 'iron', 'glassD', kind='cage', s=1.0)
    # the tapping arm on the deck reaching for the taphole
    arm6(k, 4.9, -0.9, DZ, 205, 58, -30, -48, s=0.9, tool='lance')
    # the skip incline: a box girder up to the top, the skip car half way, the winch house at its foot
    X.truss(k, (-6.3, -5.2, 0.4), (-0.6, 0.0, 16.4), 0.8, 'steelD', 'steel', n=8, r=0.06, rw=0.035, deep=1.2)
    t = 0.45
    sx, sy, sz = -6.3 + 5.7 * t, -5.2 + 5.2 * t, 0.4 + 16.0 * t + 0.9
    from ib_lib import mat_trs
    old = k.m.parent
    k.m.parent = old @ mat_trs((sx, sy, sz - 0.4), (0, -62, 42)) @ mat_trs((0, 0, 0), (0, 0, 90))
    tub(k, random.Random(5), L=0.55, R=0.5, depth=0.42, body='rust', ends='rustD', ore=False, z=0.4)
    k.m.parent = old
    k.rb(-7.6, -5.4, -6.0, -4.3, 0.0, 1.6, 'steel', ch=0.04)
    k.rb(-7.7, -5.3, -6.1, -4.2, 1.6, 1.75, 'steelD', ch=0.02)
    k.cylr(-7.0, -4.2, 0.9, 0.45, 0.9, 'steelD', seg=14, rot=(0, 90, 0), ch=0.03)
    k.lathe([(0.47, 0.0), (0.49, 0.2), (0.47, 0.4), (0.49, 0.6), (0.47, 0.8)], 'cable', seg=14, x=-6.95, y=-4.2, z=0.9, rot=(0, 90, 0), rib=(14, 0.06),
            caps=False, ink=False)
    k.col(-7.7, -5.3, -6.1, -4.2, 0.0, 1.75)
    k.col(px0, px1, py0, py1, DZ, DZ + ph + 0.14)
    k.col(4.5, 5.3, -1.3, -0.5, DZ, DZ + 0.9)
    k.finish('Landmark_SmelterDeck', ao=ao)

    k.begin()
    rnd = random.Random(93)
    st = [(HY - 2.9, 0.95), (HY - 4.9, 1.65)]
    (y0, z0), (y1, z1) = st
    k.poly([(HX - 0.24, HY - 2.9, 0.98), (HX + 0.24, HY - 2.9, 0.98), (HX + 0.24, HY - 4.9, 1.68), (HX - 0.24, HY - 4.9, 1.68)], 'lava', (0, 0.33, 0.94))
    k.tube([(HX + 0.03 * math.sin(i * 1.9), HY - 3.0 - 1.8 * i / 6, 1.0 + 0.63 * i / 6) for i in range(7)], 0.07, 'lavaHot', seg=6, ink=False)
    k.lathe([(0.11, 0.0), (0.08, 0.07), (0.1, 0.14), (0.085, 0.2)], 'lavaHot', seg=8, x=HX, y=-4.4, z=1.958, ink=False, caps=False)
    k.lathe([(0.0, 0.0), (0.4, 0.004), (0.7, 0.0), (0.9, 0.008), (0.9, 0.02), (0.0, 0.02)], 'lava', seg=20, x=HX, y=-4.4, z=1.93, ink=False)
    k.plate(X.circ(HX + 0.1, -4.5, 0.45, n=24, bump=0.15, nb=4), 1.95, 1.958, 'lavaHot', ink=False)
    for i in range(5):
        a = i / 5 * 2 * math.pi
        k.plate(X.circ(HX + math.cos(a) * 0.65, -4.4 + math.sin(a) * 0.65, 0.14, n=8, bump=0.2, nb=3), 1.961 + 0.003 * (i % 2), 1.966 + 0.003 * (i % 2),
                'lavaD', ink=False)
    for i in range(8):
        a = i / 8 * 2 * math.pi
        k.cylr(HX + math.cos(a) * 3.64, HY + math.sin(a) * 3.64, 2.6, 0.07, 0.02, 'lavaHot', seg=8, rot=(0, 90, math.degrees(a)), ink=False)
    k.push(0.0, -0.5)
    lava_surface(k, rnd, -8.0, -4.5, -1.04, 1.04)
    k.pop()
    k.glow('Smelter_Glow')


# ================================================================ casting floor props
def molds(k, ao):
    """Molds [6, 2]: a casting line: a roller bed with a row of cast-iron ingot molds, some freshly filled (their
    metal is Molds_Glow), some cooling (dull crusts), the bed frame on legs, hazard ends"""
    k.begin()
    k.rb(-3.0, 3.0, -0.75, 0.75, 0.58, 0.72, 'steelD', ch=0.02)
    for x in (-2.8, -1.4, 0.0, 1.4, 2.8):
        for y in (-0.62, 0.62):
            X.ibeam(k, 0.0, 0.58, x, y, 0.1, 0.12, 'paintK', axis='z')
    for i in range(10):
        x = -2.75 + i * 0.61
        k.cylr(x, -0.68, 0.76, 0.045, 1.36, 'steel', seg=6, rot=(-90, 0, 0), ink=False)
    for i in range(8):
        x = -2.62 + i * 0.75
        r = 0.3 if i % 2 else 0.27
        k.lathe([(0.0, 0.0), (r - 0.07, 0.0), (r - 0.01, 0.18), (r, 0.22), (r - 0.04, 0.22), (r - 0.09, 0.07), (0.0, 0.07)], 'iron',
                seg=8, x=x, y=0.0, z=0.78, a0=math.pi / 8, sy=1.55)
        for sy in (-1, 1):
            k.cylr(x, sy * r * 1.55, 0.92, 0.035, 0.06, 'steelD', seg=6, rot=(90 if sy < 0 else -90, 0, 0), ink=False)
        if i % 3 == 2:
            k.lathe([(0.0, 0.0), (r - 0.1, 0.0), (r - 0.06, 0.12), (r - 0.12, 0.14), (0.0, 0.15)], 'slag', seg=8, x=x, y=0.0, z=0.85, a0=math.pi / 8, sy=1.55,
                    ink=False)
    k.col(-3.0, 3.0, -0.75, 0.75, 0.0, 1.1)
    k.finish('Molds', ao=ao)
    k.begin()
    for i in range(8):
        if i % 3 == 2:
            continue
        x = -2.62 + i * 0.75
        r = 0.3 if i % 2 else 0.27
        k.lathe([(0.0, 0.0), (r - 0.05, 0.0), (r - 0.045, 0.006), (r - 0.04, 0.012), (r * 0.5, 0.016), (0.0, 0.018)], 'lava' if i % 2 else 'lavaHot', seg=12, x=x, y=0.0, z=0.965, a0=math.pi / 8,
                sy=1.55,
                ink=False)
    k.glow('Molds_Glow')


def ingots(k, ao):
    """Ingots_A / _B [2, 2]: cast ingots (trapezoid bars with a chamfer and a stamped mark) stacked crosswise in
    layers on a steel skid, banded with strapping; steel in one, copper in the other"""
    for name, c, layers in (('Ingots_A', 'ingotS', 5), ('Ingots_B', 'ingotC', 4)):
        k.begin()
        k.rb(-0.85, 0.85, -0.75, 0.75, 0.0, 0.12, 'steelD', ch=0.02)
        for x in (-0.6, 0.0, 0.6):
            k.rb(x - 0.06, x + 0.06, -0.78, 0.78, 0.12, 0.2, 'paintK', ch=0.01)
        rnd = random.Random(len(name) * 7 + layers)
        prof = [(-0.12, 0.0), (0.12, 0.0), (0.118, 0.012), (0.1, 0.1), (0.088, 0.12), (0.03, 0.12), (0.02, 0.106), (-0.02, 0.106), (-0.03, 0.12),
                (-0.088, 0.12), (-0.1, 0.1), (-0.118, 0.012)]
        for L in range(layers):
            z = 0.2 + L * 0.13
            for i in range(5):
                o = -0.6 + i * 0.3 + rnd.uniform(-0.012, 0.012)
                e0, e1 = -0.62 + rnd.uniform(-0.04, 0.03), 0.62 + rnd.uniform(-0.03, 0.04)
                k.prism([(o + p, z + q) for p, q in prof], e0, e1, c if (i + L) % 4 else ('slag' if c == 'ingotS' else 'copper'), ink=(i == 0 or i == 4),
                        rot=None if L % 2 == 0 else (0, 0, 90))
        top = 0.2 + layers * 0.13
        for y in (-0.35, 0.35):
            k.rb(-0.72, 0.72, y - 0.025, y + 0.025, top - EMB, top + 0.006, 'steelD', ch=0.002, seg=1, ink=False)
            k.rb(-0.71, -0.67, y - 0.025, y + 0.025, 0.205, top, 'steelD', ch=0.002, seg=1, ink=False)
            k.rb(0.67, 0.71, y - 0.025, y + 0.025, 0.205, top, 'steelD', ch=0.002, seg=1, ink=False)
        k.text('CW-7', 0.06, -0.3, -0.665, top - 0.1, 'ink', face='y-', font='cond', maxw=0.2)
        k.col(-0.85, 0.85, -0.78, 0.78, 0.0, top)
        k.finish(name, ao=ao)


def ladle(k, ao):
    """Ladle [3, 3]: a spare ladle on its transfer car: the refractory-lined pot with trunnions and a pouring lip, a
    crust of cold slag in it, the car's frame and wheels on a length of rail"""
    k.begin()
    for y in (-0.55, 0.55):
        k.rb(-1.5, 1.5, y - 0.05, y + 0.05, 0.0, 0.12, 'steel', ch=0.01, ink=False)
    for i in range(4):
        x = -1.2 + i * 0.8
        k.rb(x - 0.12, x + 0.12, -0.9, 0.9, 0.0, 0.06, 'wood', ch=0.01, ink=False)
    k.rb(-1.1, 1.1, -0.85, 0.85, 0.22, 0.58, 'paintK', ch=0.03)
    for x in (-0.75, 0.75):
        for y in (-0.62, 0.62):
            k.cylr(x, y + (0.06 if y > 0 else -0.06), 0.24, 0.2, 0.12, 'steelD', seg=12, rot=(90 if y > 0 else -90, 0, 0), ch=0.02)
    k.push(0, 0, 20)
    k.lathe([(0.0, 0.0), (0.72, 0.0), (0.84, 0.12), (0.95, 1.2), (1.0, 1.45), (1.08, 1.52), (1.02, 1.6), (0.86, 1.55), (0.82, 1.4), (0.0, 1.4)],
            lambda i: 'heatB' if i in (5, 6) else ('paintK' if i < 2 else 'steelD'), seg=16, z=0.58)
    k.lathe([(0.0, 0.0), (0.8, 0.0), (0.8, 0.02), (0.0, 0.05)], 'slag', seg=14, z=1.9, ink=False)
    for sx in (-1, 1):
        k.cylr(sx * 0.95, 0.0, 1.55, 0.15, 0.24, 'steel', seg=10, rot=(0, 90 * sx, 0), ch=0.02)
    k.rbr(0.0, -1.0, 2.02, 0.4, 0.3, 0.12, 'steelD', rot=(-20, 0, 0), ch=0.03)
    k.pop()
    k.col(-1.1, 1.1, -1.1, 1.1, 0.0, 2.1)
    k.finish('Ladle', ao=ao)


def slagpot(k, ao):
    """SlagPot [2, 2]: a bell-shaped slag pot on its carrier frame, a dome of cold slag spilt over its lip"""
    k.begin()
    rnd = random.Random(97)
    k.rb(-0.9, 0.9, -0.6, 0.6, 0.0, 0.2, 'paintK', ch=0.03)
    for x in (-0.9, 0.9):
        k.rb(x - 0.1, x + 0.1, -0.6, 0.6, 0.2, 0.95, 'paintK', ch=0.02)
        k.cylr(x - (0.12 if x < 0 else -0.12), 0.0, 0.85, 0.12, 0.14, 'steel', seg=10, rot=(0, 90, 0), ch=0.02)
    k.lathe([(0.0, 0.0), (0.4, 0.0), (0.5, 0.1), (0.75, 1.1), (0.82, 1.18), (0.76, 1.22), (0.0, 1.22)], lambda i: 'heatB' if i in (4, 5) else 'iron', seg=16,
            z=0.2, rib=(16, 0.02))
    pts = []
    for i in range(12):
        a = i / 12 * 2 * math.pi
        pts.append((math.cos(a) * 0.74, math.sin(a) * 0.74, 1.38))
        pts.append((math.cos(a + 0.2) * 0.5 * rnd.uniform(0.8, 1.1), math.sin(a + 0.2) * 0.5, 1.55 + rnd.uniform(0, 0.08)))
    pts.append((0.0, 0.0, 1.66))
    k.hull(pts, lambda f: 'slag' if f.normal.z > 0.5 else 'crust')
    k.tube([(0.7, -0.2, 1.35), (0.8, -0.24, 1.1), (0.79, -0.26, 0.8)], 0.05, 'slag', seg=6, r1=0.03)
    k.col(-0.9, 0.9, -0.8, 0.8, 0.0, 1.6)
    k.finish('SlagPot', ao=ao)


def belt(k, ao):
    """Belt (runs): a 1 m conveyor module: a channel frame on two legs, the return rollers, a troughed belt carrying
    ore lumps, a guard rail on one side"""
    k.begin()
    rnd = random.Random(101)
    for y in (-0.45, 0.45):
        k.rb(-0.5, 0.5, y - 0.04, y + 0.04, 0.62, 0.78, 'paintY', ch=0.012)
        k.rb(-0.04, 0.04, y - 0.04, y + 0.04, 0.0, 0.62, 'paintK', ch=0.01)
        k.rb(-0.12, 0.12, y - 0.1, y + 0.1, 0.0, 0.03, 'steelD', ch=0.006, seg=1, ink=False)
    k.cylr(-0.5, -0.4, 0.4, 0.04, 0.8, 'steel', seg=8, rot=(-90, 0, 0), ink=False)
    tr = [(-0.42 + 0.84 * i / 8, 0.8 + 0.06 * abs(i - 4) ** 2 / 16) for i in range(9)]
    k.prism(tr + [(y, z + 0.022) for (y, z) in reversed(tr)], -0.5, 0.5, 'rubber', ink=False)
    for x in (-0.25, 0.25):
        k.prism([(-0.3, 0.826), (0.3, 0.826), (0.3, 0.86), (-0.3, 0.86)], x - 0.02, x + 0.02, 'cable', ink=False)
    for i in range(2):
        N.rock(k, rnd, (-0.2 + i * 0.4 + rnd.uniform(-0.05, 0.05), rnd.uniform(-0.18, 0.18), 0.81 + 0.005 * i), 0.1, 0.08, 0.09, ('oreY', 'ore', 'oreR'), n=6,
               top=2, ink=False)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, 0.9)
    k.finish('Belt', ao=ao)


def console(k, ao):
    """Console [3, 1]: a heat-shielded control desk: a sloped panel with two dark screens (their traces painted on),
    rows of buttons, a red mushroom stop, a stack light (unlit), a heat hood over it all"""
    k.begin()
    k.prism([(-0.45, 0.0), (-0.3, 0.0), (-0.3, 0.06), (0.45, 0.06), (0.45, 1.17), (0.42, 1.21), (0.0, 1.22), (-0.03, 1.2), (-0.28, 1.01), (-0.32, 0.99),
             (-0.43, 0.97), (-0.45, 0.94)], -1.4, 1.4, 'servo')
    k.rb(-1.36, 1.36, -0.47, -0.43, 0.08, 0.88, 'servoD', ch=0.008, seg=1, ink=False)
    for x in (-0.7, 0.7):
        N.handle(k, x + 0.35, 0.5, -0.47, 0.16, 'steel', vertical=True, off=0.03, r=0.008)
    k.rb(-1.3, 1.3, -0.06, 0.08, 1.15, 2.0, 'servo', ch=0.02)
    for x, word, col in ((-0.65, 'HEARTH T', 'teal'), (0.65, 'TAP FLOW', 'amber')):
        N.frame_bars(k, x - 0.48, x + 0.48, 1.4, 1.92, -0.06, 0.04, 0.03, 'servoD')
        k.rb(x - 0.48, x + 0.48, -0.08, -0.058, 1.4, 1.92, 'scrdead', ch=0.004, seg=1, ink=False)
        pts = []
        for i in range(7):
            xx = x - 0.4 + i * 0.13
            h = 0.05 + 0.04 * ((i * 5) % 4)
            pts.append([(xx, -0.084, 1.48), (xx + 0.09, -0.084, 1.48), (xx + 0.09, -0.084, 1.48 + h), (xx, -0.084, 1.48 + h)])
        k.polys(pts, col, (0, -1, 0))
        k.text(word, 0.05, x, -0.084, 1.82, 'white', face='y-', font='cond', maxw=0.8)
    for i in range(8):
        k.cylr(-1.05 + i * 0.3, -0.13, 1.1, 0.035, 0.04, ('red', 'paintY', 'teal', 'white')[i % 4], seg=10, rot=(-38, 0, 0), ink=False)
    k.lathe([(0.0, 0.0), (0.05, 0.0), (0.05, 0.05), (0.09, 0.07), (0.08, 0.1), (0.0, 0.11)], 'red', seg=12, x=1.15, y=-0.28, z=1.04, rot=(-38, 0, 0))
    k.cylr(1.2, 0.0, 2.0, 0.025, 0.5, 'steel', seg=8, ink=False)
    for i, c in enumerate(('red', 'amber', 'glass')):
        k.cylr(1.2, 0.0, 2.5 + i * 0.1, 0.05, 0.09, c, seg=10, ch=0.01)
    k.prism([(-0.62, 2.12), (-0.4, 2.15), (-0.1, 2.14), (0.2, 2.1), (0.2, 2.17), (-0.1, 2.21), (-0.4, 2.22), (-0.64, 2.19)], -1.5, 1.5, 'steelD')
    for x in (-1.0, 0.0, 1.0):
        k.rb(x - 0.02, x + 0.02, -0.5, 0.18, 2.16, 2.24, 'steel', ch=0.006, ink=False)
    for x in (-1.45, 1.45):
        k.rb(x - 0.03, x + 0.03, 0.06, 0.14, 1.2, 2.14, 'steelD', ch=0.006, ink=False)
    k.col(-1.4, 1.4, -0.5, 0.45, 0.0, 1.25)
    k.finish('Console', ao=ao)


def rack(k, ao):
    """Rack [3, 1]: a steel parts rack against the heat: shelves of spare grippers and joint drums, cable spools, a
    bin of bolts, a framed safety poster (a robot with its heat shield, drawn in layers) on its end"""
    k.begin()
    rnd = random.Random(103)
    for x in (-1.4, 1.4):
        for y in (-0.4, 0.4):
            k.rb(x - 0.04, x + 0.04, y - 0.04, y + 0.04, 0.0, 2.1, 'paintY', ch=0.008)
    for z in (0.15, 0.85, 1.55):
        k.rb(-1.42, 1.42, -0.42, 0.42, z, z + 0.04, 'steelD', ch=0.006)
        k.rb(-1.35, 1.35, -0.44, -0.4, z - 0.06, z + 0.03, 'paintY', ch=0.006, ink=False)
    for i in range(3):
        x = -0.95 + i * 0.95
        k.cylr(x, 0.0, 0.19, 0.2, 0.32, 'servoD', seg=10, ch=0.02)
        k.cylr(x, 0.0, 0.51, 0.12, 0.06, 'steel', seg=8, ink=False)
    for i in range(2):
        x = -0.55 + i * 1.1
        k.cylr(x, -0.18, 1.12, 0.24, 0.04, 'crate', seg=10, rot=(-90, 0, 0))
        k.cylr(x, 0.14, 1.12, 0.24, 0.04, 'crate', seg=10, rot=(-90, 0, 0))
        k.lathe([(0.15, 0.0), (0.17, 0.02), (0.17, 0.28), (0.15, 0.3)], 'cable', seg=10, x=x, y=-0.15, z=1.12, rot=(-90, 0, 0), rib=(10, 0.08), caps=False)
    for i in range(3):
        x = -0.9 + i * 0.9
        k.rb(x - 0.3, x + 0.3, -0.25, 0.25, 1.59, 1.83, 'drumB' if i != 1 else 'paintO', ch=0.02)
        k.rb(x - 0.08, x + 0.08, -0.255, -0.25, 1.66, 1.74, 'white', ch=0.002, seg=1, ink=False)
        k.text('SERVO' if i != 1 else 'GRIP', 0.04, x, -0.26, 1.62, 'ink', face='y-', font='cond', maxw=0.5)
    k.push(1.45, 0, 90)
    X.poster(k, -0.32, 0.32, 0.9, 1.75, -0.006, 'steelD', 'paper', [
        {'pts': [(0.3, 0.15), (0.7, 0.15), (0.72, 0.6), (0.28, 0.6)], 'c': 'paintO', 'hi': 'paintY', 'sh': 'rustD'},
        {'pts': X.circ(0.5, 0.75, 0.13, n=12), 'c': 'paintO', 'hi': 'paintY'},
        {'pts': [(0.4, 0.73), (0.6, 0.73), (0.6, 0.79), (0.4, 0.79)], 'c': 'teal', 'ink': False},
        {'pts': [(0.06, 0.1), (0.24, 0.1), (0.26, 0.82), (0.04, 0.82)], 'c': 'steel', 'hi': 'white', 'sh': 'steelD'},
        {'pts': [(0.76, 0.3), (0.95, 0.15), (0.95, 0.5), (0.8, 0.62)], 'c': 'lava', 'hi': 'lavaHot'},
    ], face=-1, title='SHIELD UP', title_c='paintY', title_bg='paintK')
    k.pop()
    k.col(-1.45, 1.45, -0.45, 0.45, 0.0, 2.1)
    k.finish('Rack', ao=ao)


# ================================================================ caldera props
def heap(k, ao):
    """OreHeap [3, 3]: a heap of ore (faceted lumps, gold-bearing ones among them) tipped beside a steel ore skip
    with its lifting lugs"""
    k.begin()
    rnd = random.Random(107)
    pts = []
    for j, (r, z) in enumerate(((1.35, 0.0), (1.0, 0.45), (0.6, 0.85), (0.2, 1.1))):
        for i in range(10):
            a = i / 10 * 2 * math.pi + j * 0.3
            q = r * rnd.uniform(0.85, 1.1)
            pts.append((-0.2 + math.cos(a) * q, 0.15 + math.sin(a) * q * 0.85, z - (0.03 if j == 0 else 0.0)))
    k.hull(pts, lambda f: 'oreR' if f.normal.z > 0.6 else ('ore' if f.normal.z > 0.2 else 'oreD'))
    for i in range(11):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(0.3, 1.25)
        z = max(0.0, 1.1 * (1 - r / 1.35)) - 0.03
        N.rock(k, rnd, (-0.2 + math.cos(a) * r, 0.15 + math.sin(a) * r * 0.85, z), rnd.uniform(0.09, 0.17), rnd.uniform(0.07, 0.14), rnd.uniform(0.08, 0.15),
               ('oreY', 'ore', 'oreD') if i % 3 == 0 else ('oreR', 'ore', 'oreD'), n=6, top=2, ink=i % 2 == 0)
    # the skip: a tub on skid rails with its lifting lugs
    k.push(1.0, -0.9, -18)
    for x in (-0.3, 0.3):
        k.rb(x - 0.05, x + 0.05, -0.62, 0.62, 0.0, 0.12, 'paintK', ch=0.015)
    for y in (-0.45, 0.45):
        k.tube([(-0.32, y, 0.1), (0.0, y, 0.64), (0.32, y, 0.1)], 0.03, 'paintK', seg=6)
        k.tube([(-0.2, y, 0.3), (0.2, y, 0.3)], 0.02, 'paintK', seg=5, ink=False)
    tub(k, rnd, L=0.5, R=0.48, depth=0.38, body='rust', ends='rustD', z=0.98)
    for y in (-0.53, 0.53):
        X.ring(k, 0.0, y + (0.04 if y > 0 else -0.04), 1.02, 0.07, 0.016, 'steelD', seg=8, tseg=4, rot=(90, 0, 0))
    k.pop()
    k.col(-1.5, 0.9, -1.0, 1.2, 0.0, 1.05)
    k.col(0.45, 1.55, -1.5, -0.3, 0.0, 0.8)
    k.finish('OreHeap', ao=ao)


def cart(k, ao):
    """Cart [1, 2]: a side-tipping ore tub on its rail chassis: a round-bottomed steel tub (end plates, a rolled rim,
    three ribs round its belly, the tipping lever), trunnions on two A-frames, four flanged wheels on axle boxes,
    couplers, its number stencilled on, heaped with ore; its own length of track under it"""
    k.begin()
    rnd = random.Random(109)
    # the track under the tub (the run continues either side)
    for y in (-0.6, 0.6):
        k.rb(-0.55, 0.55, y - 0.11, y + 0.11, 0.0, 0.07 + 0.004 * (y > 0), 'wood', ch=0.012, seg=1)
    for x in (-0.32, 0.32):
        k.push(x, 0, 0)
        k.push(0, 0, 90)
        k.prism([(-0.035, 0.068), (0.035, 0.068), (0.022, 0.15), (-0.022, 0.15)], -1.0, 1.0, 'steel')
        k.pop()
        k.pop()
    # the chassis: two side bars, axle boxes, wheels with flanges, couplers
    for x in (-0.24, 0.24):
        k.rb(x - 0.04, x + 0.04, -0.72, 0.72, 0.3, 0.4, 'paintK', ch=0.012)
    for y in (-0.42, 0.42):
        for x in (-0.32, 0.32):
            sx = 1 if x > 0 else -1
            k.cylr(x - sx * 0.035, y, 0.28, 0.13, 0.05, 'steelD', seg=8, rot=(0, 90 * sx, 0))
            k.cylr(x - sx * 0.045, y, 0.28, 0.155, 0.012, 'steel', seg=8, rot=(0, 90 * sx, 0), ink=False)
            k.rb(x - sx * 0.04 - 0.05, x - sx * 0.04 + 0.05, y - 0.08, y + 0.08, 0.305, 0.42, 'steelD', ch=0.012, ink=False)
    for y in (-0.8, 0.8):
        k.rb(-0.07, 0.07, y - 0.08, y + 0.08, 0.3, 0.4, 'steel', ch=0.012)
        k.cylr(0.0, y + (0.08 if y > 0 else -0.08), 0.35, 0.03, 0.06, 'steelD', seg=8, rot=(90 if y < 0 else -90, 0, 0), ink=False)
    # the A-frames and trunnions at both ends
    for y in (-0.64, 0.64):
        k.prism([(-0.22, 0.4), (0.22, 0.4), (0.05, 0.78), (-0.05, 0.78)], y - 0.03, y + 0.03, 'paintK', rot=(0, 0, 90))
        k.cylr(0.0, y + (0.03 if y > 0 else -0.03), 0.74, 0.06, 0.07, 'steelD', seg=10, rot=(90 if y < 0 else -90, 0, 0), ink=False)
    tub(k, rnd)
    k.tube([(0.46, 0.4, 1.0), (0.62, 0.45, 1.25), (0.64, 0.45, 1.35)], 0.02, 'steelD', seg=6)
    k.text('7', 0.22, 0.471, 0.0, 0.76, 'paintK', face='x+', font='display')
    k.col(-0.5, 0.5, -0.88, 0.88, 0.0, 1.2)
    k.finish('Cart', ao=ao)


def rails(k, ao):
    """Rails (runs along X): a 1 m length of track: two flat-bottomed rails on two sleepers (each its own height)"""
    k.begin()
    k.push(0, 0, 90)
    for i, y in enumerate((-0.25, 0.25)):
        k.rb(-0.55, 0.55, y - 0.11, y + 0.11, 0.0, 0.07 + 0.004 * i, 'wood', ch=0.012, seg=1)
    for x in (-0.32, 0.32):
        k.push(x, 0, 90)
        k.prism([(-0.035, 0.068), (0.035, 0.068), (0.022, 0.15), (-0.022, 0.15)], -0.5, 0.5, 'steel')
        k.pop()
    k.pop()
    k.finish('Rails', ao=ao)


def drill(k, ao):
    """Drill [3, 3]: a tracked core-drill rig: crawler tracks with their rollers and sprockets, the deck with its power
    pack, the drill mast raised (a lattice with the drill string, the rotary head and hoses), core trays beside it"""
    k.begin()
    rnd = random.Random(117)
    for y in (-0.8, 0.8):
        k.push(0, y, 90)
        k.prism([(-1.2, 0.04), (1.2, 0.04), (1.38, 0.26), (1.22, 0.5), (-1.22, 0.5), (-1.38, 0.26)], -0.22, 0.22, 'rubber')
        k.pop()
        for x in (-1.0, -0.5, 0.0, 0.5, 1.0):
            k.cylr(x, y + (0.23 if y > 0 else -0.23) - (0.0 if y > 0 else 0.04), 0.2, 0.12, 0.04, 'steelD', seg=10, rot=(-90, 0, 0), ink=False)
        for i in range(7):
            x = -1.1 + i * 0.367
            k.rb(x - 0.04, x + 0.04, y - 0.23, y + 0.23, 0.495, 0.52, 'steelD', ch=0.006, seg=1, ink=False)
    k.rb(-1.25, 1.25, -0.7, 0.7, 0.5, 0.75, 'paintY', ch=0.03)
    k.rb(-1.2, -0.1, -0.62, 0.62, 0.75, 1.5, 'paintY', ch=0.05)
    for i in range(5):
        k.rb(-1.1 + i * 0.2, -1.04 + i * 0.2, -0.64, -0.6, 0.95, 1.35, 'paintK', ch=0.004, seg=1, ink=False)
    k.rb(-1.0, -0.4, -0.3, 0.3, 1.5, 1.62, 'steelD', ch=0.01)
    k.tube([(-0.6, 0.3, 1.55), (-0.6, 0.3, 2.1), (-0.5, 0.3, 2.2)], 0.06, 'iron', seg=8)
    # the mast
    MX = 0.75
    for sx in (-0.22, 0.22):
        for sy in (-0.22, 0.22):
            k.tube([(MX + sx, sy, 0.75), (MX + sx, sy, 5.2)], 0.04, 'paintY', seg=6)
    for i in range(6):
        z = 1.0 + i * 0.7
        for (a, b) in (((-0.22, -0.22), (0.22, 0.22)), ((0.22, -0.22), (-0.22, 0.22))):
            k.tube([(MX + a[0], a[1], z), (MX + b[0], b[1], z + 0.7)], 0.016, 'paintY', seg=4, ink=False)
    k.rb(MX - 0.3, MX + 0.3, -0.3, 0.3, 5.2, 5.4, 'paintK', ch=0.02)
    k.cylr(MX, 0.0, 0.2, 0.06, 4.9, 'steel', seg=8)
    k.rb(MX - 0.2, MX + 0.2, -0.2, 0.2, 3.1, 3.55, 'servoD', ch=0.04)
    k.tube([(MX + 0.2, 0.1, 3.4), (MX + 0.6, 0.3, 3.0), (0.4, 0.7, 1.8), (-0.4, 0.5, 1.55)], 0.03, 'hose', seg=6, ink=False)
    k.rb(MX - 0.35, MX + 0.35, -0.35, 0.35, 0.0, 0.1, 'steelD', ch=0.01)
    # core trays on the ground
    for j in range(2):
        z = j * 0.1
        k.rb(-1.3, -0.2, -1.45, -1.05, z, z + 0.1, 'crate', ch=0.01)
        for i in range(3):
            k.cylr(-1.25, -1.36 + i * 0.12, z + 0.05, 0.04, 1.0, ('oreR', 'basaltB', 'ore')[i], seg=8, rot=(0, 90, 0), ink=False)
    k.col(-1.4, 1.4, -1.05, 1.05, 0.0, 1.6)
    k.col(MX - 0.3, MX + 0.3, -0.3, 0.3, 1.6, 5.4)
    k.col(-1.3, -0.2, -1.45, -1.05, 0.0, 0.2)
    k.finish('Drill', ao=ao)


def shield(k, ao):
    """Shield [3, 1]: a portable heat shield: a steel frame on two skid feet, a quilted refractory blanket stitched in
    a diamond pattern, hazard bands, a carrying handle"""
    k.begin()
    for x in (-1.35, 1.35):
        k.rb(x - 0.05, x + 0.05, -0.05, 0.05, 0.0, 2.0, 'steelD', ch=0.01)
        k.rb(x - 0.08, x + 0.08, -0.45, 0.45, 0.0, 0.08, 'steelD', ch=0.012)
        k.tube([(x, -0.4, 0.08), (x, -0.04, 0.9)], 0.02, 'steelD', seg=6, ink=False)
    k.rb(-1.35, 1.35, -0.045, 0.045, 1.95, 2.05, 'steelD', ch=0.01)
    k.rb(-1.3, 1.3, -0.04, 0.04, 0.15, 1.95, 'quilt', ch=0.02)
    for face in (-1, 1):
        yf = face * 0.04
        for z in (0.7, 1.25):
            k.rb(-1.26, 1.26, *sorted((yf - face * 0.01, yf + face * 0.012)), z - 0.025, z + 0.025, 'refr', ch=0.008, seg=1, ink=False)
        for x in (-0.45, 0.45):
            k.rb(x - 0.02, x + 0.02, *sorted((yf - face * 0.006, yf + face * 0.008)), 0.2, 1.7, 'refr', ch=0.004, seg=1, ink=False)
        X.hazard(k, -1.3, 1.3, 1.72, 1.9, yf, 'paintY', 'paintK', face=face)
    k.tube([(-0.3, 0.0, 2.05), (-0.3, 0.0, 2.2), (0.3, 0.0, 2.2), (0.3, 0.0, 2.05)], 0.018, 'steel', seg=6)
    k.col(-1.4, 1.4, -0.12, 0.12, 0.0, 2.05)
    k.finish('Shield', ao=ao)


def crates(k, ao):
    """Crates_A / _B [2, 2]: steel-banded timber crates stencilled for the works, gas cylinders in a cage"""
    k.begin()
    N.crate(k, -0.9, 0.3, -0.6, 0.6, 0.0, 1.1, 'crate', 'crateD', 'steelD', stencil='REFRACTORY', sc='ink')
    N.crate(k, -0.7, 0.2, -0.45, 0.45, 1.1, 1.75, 'crateD', 'crate', 'steelD', planks=3, stencil='CW-7', sc='lavaD')
    for i, y in enumerate((-0.4, 0.05)):
        k.lathe([(0.0, 0.0), (0.13, 0.0), (0.14, 0.04), (0.14, 1.05), (0.1, 1.18), (0.05, 1.22), (0.0, 1.23)], ('paintO', 'drumB')[i], seg=10,
                x=0.62, y=y)
        k.lathe([(0.03, 0.0), (0.035, 0.08), (0.05, 0.1), (0.05, 0.14), (0.0, 0.14)], 'brass', seg=8, x=0.62, y=y, z=1.22, ink=False)
    for z in (0.3, 0.9):
        k.tube([(0.42, -0.62, z), (0.82, -0.62, z), (0.82, 0.42, z), (0.42, 0.42, z)], 0.015, 'steelD', seg=5, ink=False)
    k.col(-0.9, 0.3, -0.6, 0.6, 0.0, 1.75)
    k.col(0.44, 0.82, -0.62, 0.42, 0.0, 1.4)
    k.finish('Crates_A', ao=ao)
    k.begin()
    N.crate(k, -0.85, 0.85, -0.55, 0.55, 0.0, 0.85, 'crate', 'crateD', 'steelD', planks=3, stencil='HANDLE HOT', sc='lavaD')
    N.crate(k, -0.6, 0.4, -0.42, 0.4, 0.85, 1.5, 'crateD', 'crate', 'steelD', planks=2, slats=False, stencil='SPARES', sc='ink')
    k.rb(-0.86, 0.86, -0.56, 0.56, 0.44, 0.47, 'steelD', ch=0.004, ink=False)
    k.col(-0.85, 0.85, -0.55, 0.55, 0.0, 0.85)
    k.col(-0.6, 0.4, -0.42, 0.4, 0.85, 1.5)
    k.finish('Crates_B', ao=ao)


def drums(k, ao):
    """Drums [2, 2]: quench-oil and coolant drums on a spill pallet with its grate deck, a pump on one"""
    k.begin()
    k.rb(-0.95, 0.95, -0.95, 0.95, 0.0, 0.26, 'paintY', ch=0.03)
    for i in range(5):
        y = -0.76 + i * 0.38
        k.rb(-0.88, 0.88, y - 0.05, y + 0.05, 0.26, 0.28, 'steelD', ch=0.006, seg=1, ink=False)
    for (x, y, c) in ((-0.45, -0.42, 'drumB'), (0.45, -0.38, 'red')):
        N.drum(k, x, y, 0.34, 1.0, c, 'steel', z=0.28, label='white', bung='steelD')
    k.text('QUENCH', 0.08, -0.45, -0.77, 0.75, 'ink', face='y-', font='cond', maxw=0.4)
    k.text('COOLANT', 0.08, 0.45, -0.73, 0.75, 'ink', face='y-', font='cond', maxw=0.4)
    k.cylr(-0.45, -0.42, 1.28, 0.05, 0.5, 'steel', seg=8)
    k.rb(-0.55, -0.35, -0.5, -0.34, 1.58, 1.72, 'red', ch=0.01)
    k.col(-0.95, 0.95, -0.95, 0.95, 0.0, 1.3)
    k.finish('Drums', ao=ao)


def mast(k, ao):
    """Mast: a seismic / gas sensor mast: a tripod of tubes on foot plates, the instrument box, a gas sniffer, an
    anemometer with its cups, a whip aerial, guy lines to pegs"""
    k.begin()
    for i in range(3):
        a = i / 3 * 2 * math.pi
        fx, fy = math.cos(a) * 0.45, math.sin(a) * 0.45
        k.tube([(fx, fy, 0.0), (0.0, 0.0, 1.4)], 0.025, 'steel', seg=6)
        k.rb(fx - 0.07, fx + 0.07, fy - 0.07, fy + 0.07, 0.0, 0.02, 'steelD', ch=0.004, ink=False)
    k.cylr(0.0, 0.0, 1.3, 0.03, 1.9, 'steel', seg=8)
    k.rb(-0.18, 0.18, -0.24, -0.06, 1.05, 1.45, 'paintY', ch=0.02)
    k.rb(-0.15, 0.15, -0.245, -0.235, 1.1, 1.4, 'paintK', ch=0.003, seg=1, ink=False)
    k.text('GAS', 0.07, 0.0, -0.25, 1.22, 'paintY', face='y-', font='display', maxw=0.24)
    k.cylr(0.0, 0.0, 3.2, 0.012, 0.05, 'steel', seg=6, ink=False)
    for i in range(3):
        a = i / 3 * 2 * math.pi
        k.tube([(0.0, 0.0, 3.24), (math.cos(a) * 0.16, math.sin(a) * 0.16, 3.24)], 0.006, 'steel', seg=4, ink=False)
        k.lathe([(0.0, 0.0), (0.04, 0.0), (0.0, 0.05)], 'white', seg=8, x=math.cos(a) * 0.16, y=math.sin(a) * 0.16, z=3.22, rot=(0, 90, math.degrees(a) + 90),
                ink=False)
    k.tube([(0.03, 0.0, 3.1), (0.05, 0.0, 4.2)], 0.006, 'ink', seg=4, ink=False)
    k.lathe([(0.0, 0.0), (0.05, 0.0), (0.06, 0.12), (0.0, 0.16)], 'steelD', seg=8, x=0.0, y=0.1, z=2.6, rot=(180, 0, 0))
    k.col(-0.25, 0.25, -0.25, 0.25, 0.0, 1.5)
    k.finish('Mast', ao=ao)


def heatpipe(k, ao):
    """HeatPipe (runs): a 1 m length of insulated heat pipe on a saddle: the lagged pipe with its cladding bands, a
    flange pair, the saddle on a concrete pad"""
    k.begin()
    k.rb(-0.2, 0.2, -0.4, 0.4, 0.0, 0.18, 'conc', ch=0.02)
    k.prism([(-0.36, 0.18), (0.36, 0.18), (0.3, 0.42), (0.22, 0.32), (-0.22, 0.32), (-0.3, 0.42)], -0.08, 0.08, 'steelD')
    k.cylr(-0.5, 0.0, 0.62, 0.3, 1.0, 'ingotS', seg=10, rot=(0, 90, 0))
    k.lathe([(0.3, -0.06), (0.38, -0.05), (0.38, 0.05), (0.3, 0.06)], 'steel', seg=12, x=0.47, y=0.0, z=0.62, rot=(0, 90, 0), ink=False, caps=False)
    k.col(-0.5, 0.5, -0.4, 0.4, 0.0, 0.95)
    k.finish('HeatPipe', ao=ao)


def build(k, ao):
    smelter(k, ao)
    arm_prop(k, ao)
    molds(k, ao)
    ingots(k, ao)
    ladle(k, ao)
    slagpot(k, ao)
    belt(k, ao)
    console(k, ao)
    rack(k, ao)
    heap(k, ao)
    cart(k, ao)
    rails(k, ao)
    drill(k, ao)
    crates(k, ao)
    drums(k, ao)
    mast(k, ao)
    heatpipe(k, ao)
