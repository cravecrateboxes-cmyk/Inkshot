"""kit-roboticslab: the landmarks, the robots, the cells and the props.

Landmark_HX7 (zone 1, 12 x 12): HX-7, a 7 m humanoid prototype (visor band, no face) standing in its assembly cradle
on a turntable, two six-axis arms working on its chest and its knee, a ring of glass barrier with two gaps, floor
markings. Landmark_Chamber (zone 2, 14 x 10): the proving chamber, a steel-framed glass box with the walker prototype
on its test grid between a ramp and a step block, sensor posts, a camera boom; the door in its side. Robots:
Proto_Humanoid_A / _B (frames on support stands), Proto_Tracked (a tracked chassis with a manipulator and a sensor
mast, on chocks). Cells: ArmCell_A / _B (a fenced six-axis arm cell: A a forearm on a jig, B a torso shell on a
positioner). Props: Bench_A / _B, Racks, Console, Partition_A / _B, CleanPod (a softwall clean room with fan filter
units), Cart, Bins, Planter, Mat (anti-static mat, walked over).
"""
import math
import random

import nm_kit as N
import nm58_kit as X  # noqa: F401
import nm66_kit as M  # noqa: F401
import upgrade_shapes_d as UD  # noqa: F401
from nm_kit import EMB  # noqa: F401


def _oct(rx, ry=None, n=8, a0=math.pi / 8):
    ry = rx if ry is None else ry
    return [(math.cos(a0 + 2 * math.pi * i / n) * rx, math.sin(a0 + 2 * math.pi * i / n) * ry) for i in range(n)]


# ================================================================ robot parts
def arm6(k, x, y, z0, yaw, a1, a2, a3, s=1.0, body='robO', dark='robK', tool='grip'):
    """a six-axis industrial arm: base, turret, shoulder, the upper arm (a1 from vertical), elbow, the forearm (a2 from
    the upper arm), the wrist pitched a3, a flange and a two-finger gripper (or a welding torch); returns the tool tip"""
    c, sn = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def P(u, z):     # u along the arm's plane, z up
        return (x + c * u, y + sn * u, z)
    k.cylr(x, y, z0, 0.36 * s, 0.12 * s, dark, seg=12, ch=0.01)
    k.cylr(x, y, z0 + 0.12 * s, 0.3 * s, 0.26 * s, body, seg=12, r2=0.27 * s, ch=0.02)
    zs = z0 + 0.62 * s
    k.rbr(x, y, z0 + 0.5 * s, 0.42 * s, 0.42 * s, 0.24 * s, body, rot=(0, 0, yaw), ch=0.04 * s)
    k.cylr(x - sn * 0.24 * s, y + c * 0.24 * s, zs, 0.16 * s, 0.48 * s, dark, seg=12, rot=(90, 0, yaw), ink=True)
    L1, L2 = 1.05 * s, 0.95 * s
    e = (c * L1 * math.sin(math.radians(a1)), sn * L1 * math.sin(math.radians(a1)), L1 * math.cos(math.radians(a1)))
    E = (x + e[0], y + e[1], zs + e[2])
    k.tube([(x, y, zs), E], 0.13 * s, body, seg=8, r1=0.1 * s)
    k.cylr(E[0] - sn * 0.16 * s, E[1] + c * 0.16 * s, E[2], 0.12 * s, 0.32 * s, dark, seg=10, rot=(90, 0, yaw))
    b = a1 + a2
    W = (E[0] + c * L2 * math.sin(math.radians(b)), E[1] + sn * L2 * math.sin(math.radians(b)), E[2] + L2 * math.cos(math.radians(b)))
    k.tube([E, W], 0.09 * s, body, seg=8, r1=0.065 * s)
    k.sph(W[0], W[1], W[2], 0.085 * s, dark, seg=(8, 5))
    d = b + a3
    T = (W[0] + c * 0.22 * s * math.sin(math.radians(d)), W[1] + sn * 0.22 * s * math.sin(math.radians(d)), W[2] + 0.22 * s * math.cos(math.radians(d)))
    k.tube([W, T], 0.05 * s, 'servo', seg=8, ink=False)
    # cable loom along the arm
    k.tube([(x - sn * 0.12 * s, y + c * 0.12 * s, zs + 0.1 * s), (E[0] - sn * 0.12 * s, E[1] + c * 0.12 * s, E[2] - 0.05 * s),
            (W[0] - sn * 0.08 * s, W[1] + c * 0.08 * s, W[2])], 0.02 * s, 'cable', seg=4, ink=False)
    if tool == 'grip':
        for q in (-1, 1):
            f0 = (T[0] - sn * q * 0.05 * s, T[1] + c * q * 0.05 * s, T[2])
            ux, uy, uz = math.sin(math.radians(d)) * c, math.sin(math.radians(d)) * sn, math.cos(math.radians(d))
            k.tube([f0, (f0[0] + ux * 0.14 * s, f0[1] + uy * 0.14 * s, f0[2] + uz * 0.14 * s)], 0.016 * s, 'alu', seg=4, ink=False)
    else:
        ux, uy, uz = math.sin(math.radians(d)) * c, math.sin(math.radians(d)) * sn, math.cos(math.radians(d))
        k.tube([T, (T[0] + ux * 0.25 * s, T[1] + uy * 0.25 * s, T[2] + uz * 0.25 * s)], 0.025 * s, 'chrome', seg=6, r1=0.008 * s, ink=False)
    return T


def humanoid(k, x, y, z0, s, body='robW', trim='robO', dark='robK', yaw=0.0, arms=(10, -10), open_chest=False, head=True, rnd=None):
    """a humanoid robot frame about 2.2 m * s tall, facing -Y turned by yaw: feet, shins, knees, thighs, the pelvis, a
    tapering torso with its chest plate and power pack, shoulders and arms, hands with fingers, the neck and a
    helmet-like head with a dark visor band and a sensor slit (no face)"""
    k.push(x, y, yaw, z=z0)
    hw = 0.17 * s
    for q in (-1, 1):
        fx = q * hw
        # foot, ankle, shin, knee, thigh
        k.hull([(fx - 0.09 * s, -0.2 * s, 0.0), (fx + 0.09 * s, -0.2 * s, 0.0), (fx - 0.1 * s, 0.12 * s, 0.0), (fx + 0.1 * s, 0.12 * s, 0.0),
                (fx - 0.07 * s, -0.12 * s, 0.1 * s), (fx + 0.07 * s, -0.12 * s, 0.1 * s), (fx - 0.08 * s, 0.1 * s, 0.13 * s), (fx + 0.08 * s, 0.1 * s, 0.13 * s)], dark)
        k.sph(fx, 0.0, 0.16 * s, 0.07 * s, 'servo', seg=(8, 5), ink=False)
        k.tube([(fx, 0.0, 0.18 * s), (fx, 0.01 * s, 0.58 * s)], 0.075 * s, body, seg=8, r1=0.095 * s)
        k.hull([(fx - 0.08 * s, -0.11 * s, 0.3 * s), (fx + 0.08 * s, -0.11 * s, 0.3 * s), (fx - 0.06 * s, -0.12 * s, 0.52 * s), (fx + 0.06 * s, -0.12 * s, 0.52 * s),
                (fx - 0.08 * s, -0.05 * s, 0.3 * s), (fx + 0.08 * s, -0.05 * s, 0.3 * s), (fx - 0.07 * s, -0.04 * s, 0.54 * s), (fx + 0.07 * s, -0.04 * s, 0.54 * s)], trim, ink=False)
        k.sph(fx, 0.0, 0.62 * s, 0.1 * s, 'servo', seg=(8, 5))
        k.tube([(fx, 0.0, 0.66 * s), (fx * 0.95, 0.0, 1.04 * s)], 0.1 * s, body, seg=8, r1=0.12 * s)
    # pelvis, torso, chest plate, the power pack
    k.rb(-0.24 * s, 0.24 * s, -0.12 * s, 0.12 * s, 1.0 * s, 1.14 * s, dark, ch=0.03 * s)
    N.loft_rings(k, [(1.12 * s, _oct(0.18 * s, 0.12 * s)), (1.3 * s, _oct(0.2 * s, 0.13 * s)), (1.6 * s, _oct(0.27 * s, 0.16 * s)), (1.72 * s, _oct(0.25 * s, 0.15 * s))],
                 lambda z: body, ink=True)
    if open_chest:     # a panel off: the frame, a battery and wiring inside
        k.rb(-0.12 * s, 0.12 * s, -0.17 * s, -0.12 * s, 1.36 * s, 1.6 * s, dark, ch=0.0, ink=False)
        k.rb(-0.08 * s, 0.08 * s, -0.176 * s, -0.165 * s, 1.4 * s, 1.52 * s, 'teal', ch=0.0, ink=False)
        for j in range(3):
            k.tube([(-0.09 * s + j * 0.09 * s, -0.175 * s, 1.38 * s), (-0.07 * s + j * 0.06 * s, -0.175 * s, 1.58 * s)], 0.008 * s, ('cableO', 'cableB', 'cable')[j], seg=4,
                   ink=False)
    else:
        k.hull([(-0.2 * s, -0.17 * s, 1.36 * s), (0.2 * s, -0.17 * s, 1.36 * s), (-0.22 * s, -0.19 * s, 1.62 * s), (0.22 * s, -0.19 * s, 1.62 * s),
                (-0.18 * s, -0.12 * s, 1.34 * s), (0.18 * s, -0.12 * s, 1.34 * s), (-0.22 * s, -0.13 * s, 1.68 * s), (0.22 * s, -0.13 * s, 1.68 * s)], body)
        k.rb(-0.21 * s, 0.21 * s, -0.192 * s, -0.17 * s, 1.47 * s, 1.52 * s, trim, ch=0.0, ink=False)
    k.rb(-0.17 * s, 0.17 * s, 0.1 * s, 0.24 * s, 1.3 * s, 1.68 * s, dark, ch=0.03 * s)
    for j in range(3):
        k.rb(-0.14 * s, 0.14 * s, 0.24 * s, 0.25 * s, (1.36 + j * 0.1) * s, (1.4 + j * 0.1) * s, 'servo', ch=0.0, ink=False)
    # shoulders and arms
    for q, ang in ((-1, arms[0]), (1, arms[1])):
        sx = q * 0.33 * s
        k.sph(sx, 0.0, 1.62 * s, 0.11 * s, 'servo', seg=(8, 5))
        k.hull([(sx - 0.1 * s, -0.1 * s, 1.6 * s), (sx + 0.1 * s, -0.1 * s, 1.6 * s), (sx - 0.1 * s, 0.1 * s, 1.6 * s), (sx + 0.1 * s, 0.1 * s, 1.6 * s),
                (sx - 0.06 * s, -0.08 * s, 1.76 * s), (sx + 0.08 * s * q, -0.08 * s, 1.74 * s), (sx - 0.06 * s, 0.08 * s, 1.76 * s), (sx + 0.08 * s * q, 0.08 * s, 1.74 * s)],
               trim)
        a = math.radians(ang)
        el = (sx + q * 0.04 * s, -math.sin(a) * 0.32 * s, 1.62 * s - math.cos(a) * 0.32 * s)
        k.tube([(sx, 0.0, 1.58 * s), el], 0.075 * s, body, seg=8, r1=0.065 * s)
        k.sph(el[0], el[1], el[2], 0.065 * s, 'servo', seg=(8, 5), ink=False)
        wr = (el[0], el[1] - math.sin(a * 2) * 0.3 * s, el[2] - math.cos(a * 2) * 0.3 * s)
        k.tube([el, wr], 0.06 * s, body, seg=8, r1=0.05 * s)
        # the hand: a palm and four fingers, the thumb
        k.rbr(wr[0], wr[1], wr[2] - 0.06 * s, 0.05 * s, 0.1 * s, 0.11 * s, dark, ch=0.01 * s, ink=False)
        for j in range(4):
            fy = wr[1] - 0.035 * s + j * 0.023 * s
            k.tube([(wr[0], fy, wr[2] - 0.11 * s), (wr[0] + q * 0.01 * s, fy, wr[2] - 0.19 * s)], 0.009 * s, 'servo', seg=4, ink=False)
        k.tube([(wr[0] - q * 0.02 * s, wr[1] - 0.05 * s, wr[2] - 0.07 * s), (wr[0] - q * 0.03 * s, wr[1] - 0.08 * s, wr[2] - 0.13 * s)], 0.01 * s, 'servo', seg=4, ink=False)
    if head:     # neck, the helmet, the visor band and its sensor slit (no face)
        k.tube([(0.0, 0.0, 1.72 * s), (0.0, 0.0, 1.8 * s)], 0.06 * s, 'servo', seg=8, ink=False)
        k.lathe([(0.0, 0.0), (0.1 * s, 0.0), (0.125 * s, 0.06 * s), (0.13 * s, 0.14 * s), (0.11 * s, 0.22 * s), (0.06 * s, 0.26 * s), (0.0, 0.27 * s)], body, seg=10,
                z=1.79 * s, sy=1.1)
        pts = []
        for j in range(7):
            aa = math.radians(-150 + j * 20)
            for zz in (1.89 * s, 1.97 * s):
                pts.append((math.cos(aa) * 0.137 * s, math.sin(aa) * 0.15 * s, zz))
                pts.append((math.cos(aa) * 0.115 * s, math.sin(aa) * 0.125 * s, zz))
        k.hull(pts, 'visor', ink=False)
        k.rb(-0.07 * s, 0.07 * s, -0.152 * s, -0.146 * s, 1.925 * s, 1.937 * s, 'visorL', ch=0.0, ink=False)
        k.rb(-0.012 * s, 0.012 * s, -0.04 * s, 0.1 * s, 2.06 * s, 2.09 * s, trim, ch=0.0, ink=False)
    k.pop()


def walker(k, x, y, z0, s=1.0):
    """the walker prototype: two reverse-knee legs with broad feet, hip actuators, a body pod with a sensor slit band
    and two tool pods (a manipulator and a sensor pack), a radiator fin; facing -Y"""
    for q in (-1, 1):
        hx = q * 0.55 * s
        k.hull([(hx - 0.25 * s, -0.45 * s, 0.0), (hx + 0.25 * s, -0.45 * s, 0.0), (hx - 0.25 * s, 0.35 * s, 0.0), (hx + 0.25 * s, 0.35 * s, 0.0),
                (hx - 0.18 * s, -0.3 * s, 0.16 * s), (hx + 0.18 * s, -0.3 * s, 0.16 * s), (hx - 0.18 * s, 0.25 * s, 0.18 * s), (hx + 0.18 * s, 0.25 * s, 0.18 * s)], 'robK')
        for t in (-0.3, 0.0, 0.3):
            k.hull([(hx - 0.06 * s + t * 0.4 * s, -0.62 * s, 0.0), (hx + 0.06 * s + t * 0.4 * s, -0.62 * s, 0.0), (hx + t * 0.2 * s, -0.42 * s, 0.0),
                    (hx + t * 0.25 * s, -0.42 * s, 0.1 * s), (hx + t * 0.4 * s, -0.6 * s, 0.05 * s)], 'servo', ink=False)
        ank = (hx, 0.0, 0.3 * s)
        knee = (hx * 1.05, 0.55 * s, 1.15 * s)
        hip = (hx * 0.9, -0.05 * s, 1.95 * s)
        k.sph(*ank, 0.13 * s, 'servo', seg=(8, 5))
        k.tube([ank, knee], 0.13 * s, 'robW', seg=8, r1=0.16 * s)
        k.tube([(ank[0] - q * 0.15 * s, ank[1] + 0.05 * s, ank[2] + 0.05 * s), (knee[0] - q * 0.15 * s, knee[1] - 0.05 * s, knee[2] - 0.15 * s)], 0.04 * s, 'chrome', seg=6,
               ink=False)
        k.cylr(knee[0] - q * 0.18 * s, knee[1], knee[2], 0.19 * s, 0.36 * s, 'robK', seg=10, rot=(0, 90, 0))
        k.tube([knee, hip], 0.17 * s, 'robT', seg=8, r1=0.2 * s)
        k.cylr(hip[0] - q * 0.2 * s, hip[1], hip[2], 0.24 * s, 0.4 * s, 'robK', seg=10, rot=(0, 90, 0))
    # the body pod
    N.loft_rings(k, [(1.85 * s, _oct(0.7 * s, 0.6 * s)), (2.2 * s, _oct(0.9 * s, 0.75 * s)), (2.75 * s, _oct(0.85 * s, 0.7 * s)), (3.0 * s, _oct(0.55 * s, 0.5 * s))],
                 lambda z: 'robW' if z < 2.9 * s else 'robT', ink=True)
    pts = []
    for j in range(7):
        aa = math.radians(-140 + j * 16.7)
        for zz in (2.42 * s, 2.58 * s):
            pts.append((math.cos(aa) * 0.88 * s * 1.02, math.sin(aa) * 0.74 * s * 1.02, zz))
            pts.append((math.cos(aa) * 0.8 * s, math.sin(aa) * 0.66 * s, zz))
    k.hull(pts, 'visor', ink=False)
    k.rb(-0.35 * s, 0.35 * s, -0.765 * s, -0.75 * s, 2.48 * s, 2.52 * s, 'visorL', ch=0.0, ink=False)
    N.loft_rings(k, [(2.12 * s, _oct(0.86 * s, 0.72 * s)), (2.17 * s, _oct(0.93 * s, 0.78 * s)), (2.22 * s, _oct(0.93 * s, 0.78 * s))], lambda z: 'robO', ink=False)
    for j in range(5):
        k.rb(-0.4 * s + j * 0.2 * s, -0.37 * s + j * 0.2 * s, 0.4 * s, 0.85 * s, 2.7 * s, 3.05 * s, 'aluD', ch=0.0, ink=False)
    for q in (-1, 1):
        px = q * 1.05 * s
        k.rb(px - 0.18 * s, px + 0.18 * s, -0.5 * s, 0.3 * s, 2.25 * s, 2.7 * s, 'robK', ch=0.04 * s)
        if q < 0:
            arm6(k, px, -0.3 * s, 2.3 * s, -90, 120, 60, 30, s=0.45, body='robW', dark='robK')
        else:
            k.rb(px - 0.15 * s, px + 0.15 * s, -0.62 * s, -0.5 * s, 2.35 * s, 2.6 * s, 'visor', ch=0.01 * s, ink=False)
            for j in range(3):
                k.cylr(px - 0.08 * s + j * 0.08 * s, -0.625 * s, 2.47 * s, 0.025 * s, 0.01 * s, 'visorL', seg=8, rot=(90, 0, 0), ink=False)


# ================================================================ the landmarks
def landmark_hx7(k, ao):
    k.begin()
    rnd = random.Random(601)
    # the turntable: a stepped disc with a tread ring, the floor's yellow keep-out ring round it
    k.lathe([(0.0, 0.0), (3.6, 0.0), (3.6, 0.16), (3.4, 0.2), (2.0, 0.2), (2.0, 0.3), (0.0, 0.3)], lambda i: 'panelD' if i < 3 else 'dark', seg=24)
    for i in range(24):
        a = 2 * math.pi * i / 24
        k.polys([[(math.cos(a - 0.05) * 2.2, math.sin(a - 0.05) * 2.2, 0.204), (math.cos(a + 0.05) * 2.2, math.sin(a + 0.05) * 2.2, 0.204),
                  (math.cos(a + 0.05) * 3.3, math.sin(a + 0.05) * 3.3, 0.204), (math.cos(a - 0.05) * 3.3, math.sin(a - 0.05) * 3.3, 0.204)]], 'aluD', (0, 0, 1))
    ring = []
    for i in range(32):
        a = 2 * math.pi * i / 32
        b = 2 * math.pi * (i + 1) / 32
        if i % 2 == 0:
            ring.append([(math.cos(a) * 4.0, math.sin(a) * 4.0, 0.006), (math.cos(b) * 4.0, math.sin(b) * 4.0, 0.006), (math.cos(b) * 4.25, math.sin(b) * 4.25, 0.006),
                         (math.cos(a) * 4.25, math.sin(a) * 4.25, 0.006)])
    k.polys(ring, 'yellow', (0, 0, 1))
    k.wcol(-3.4, 3.4, -2.0, 2.0, 0.0, 0.2)
    k.wcol(-2.0, 2.0, -3.4, 3.4, 0.0, 0.2)
    # HX-7 itself, 3.2 x scale, on the turntable's hub
    humanoid(k, 0.0, 0.0, 0.3, 2.9, arms=(18, -8), rnd=rnd)
    k.col(-1.0, 1.0, -0.7, 0.7, 0.0, 6.9)
    # the cradle: two towers either side holding the torso, a bridge over the head with a hoist
    for q in (-1, 1):
        tx = q * 2.6
        for (dx, dy) in ((-0.3, -0.3), (0.3, -0.3), (-0.3, 0.3), (0.3, 0.3)):
            k.rb(tx + dx - 0.07, tx + dx + 0.07, dy - 0.07, dy + 0.07, 0.45, 6.4, 'yellow', ch=0.01)
        for z in (1.2, 2.5, 3.8, 5.1, 6.2):
            k.rb(tx - 0.36, tx + 0.36, -0.32, -0.26, z, z + 0.08, 'yellow', ch=0.0, ink=False)
            k.rb(tx - 0.36, tx + 0.36, 0.26, 0.32, z, z + 0.08, 'yellow', ch=0.0, ink=False)
        k.rb(tx - 0.4, tx + 0.4, -0.4, 0.4, 0.3, 0.45, 'dark', ch=0.02)
        # the clamp arm reaching in to the torso
        k.rb(min(tx, q * 0.9), max(tx, q * 0.9), -0.12, 0.12, 4.15, 4.4, 'steel', ch=0.02)
        k.rb(q * 0.86 - 0.08, q * 0.86 + 0.08, -0.3, 0.3, 3.95, 4.6, 'dark', ch=0.02)
        k.col(tx - 0.4, tx + 0.4, -0.4, 0.4, 0.0, 6.4)
    k.rb(-3.0, 3.0, -0.4, 0.4, 6.4, 6.7, 'yellow', ch=0.02)
    k.rb(-0.35, 0.35, -0.3, 0.3, 6.15, 6.4, 'dark', ch=0.02)
    k.text('HX-7', 0.22, 0.0, -0.405, 6.45, 'dark', face='y-', font='display', maxw=1.5)
    # two arms working: at the chest from the front left, at the knee from the front right
    for (ax, ay, yaw, a1, a2, a3, tool) in ((-2.2, -2.4, 50, 25, 70, 40, 'torch'), (2.3, -2.2, 130, 50, 85, 30, 'grip')):
        k.cylr(ax, ay, 0.2, 0.45, 0.25, 'dark', seg=12, ch=0.02)
        arm6(k, ax, ay, 0.45, yaw, a1, a2, a3, s=1.35, tool=tool)
        k.col(ax - 0.45, ax + 0.45, ay - 0.45, ay + 0.45, 0.0, 1.6)
    # the glass barrier: posts and panels round the ring, gaps east and west
    for i in range(16):
        a0_, a1_ = 2 * math.pi * i / 16, 2 * math.pi * (i + 1) / 16
        if i in (0, 15, 7, 8):
            continue
        p0 = (math.cos(a0_) * 4.6, math.sin(a0_) * 4.6)
        p1 = (math.cos(a1_) * 4.6, math.sin(a1_) * 4.6)
        k.cylr(p0[0], p0[1], 0.0, 0.05, 1.15, 'chrome', seg=8)
        mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        ang = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
        k.rbr(mx, my, 0.6, L - 0.2, 0.02, 0.95, 'glassT', rot=(0, 0, ang), ch=0.0, ink=False)
        k.rbr(mx, my, 0.82, L - 0.24, 0.03, 0.07, 'frost', rot=(0, 0, ang), ch=0.0, ink=False)     # the manifestation band
        if i % 4 == 2:
            k.rbr(mx, my, 0.45, 0.24, 0.032, 0.22, 'yellow', rot=(0, 0, ang), ch=0.0, ink=False)  # a warning plate
        k.rbr(mx, my, 1.12, L - 0.12, 0.06, 0.05, 'chrome', rot=(0, 0, ang), ch=0.0, ink=False)
        if i in (6, 14):
            k.cylr(p1[0], p1[1], 0.0, 0.05, 1.15, 'chrome', seg=8)
        for q in range(4):      # the panel's collision in short pieces along it (little invisible wall off the diagonal)
            ax, ay = p0[0] + (p1[0] - p0[0]) * q / 4, p0[1] + (p1[1] - p0[1]) * q / 4
            bx, by = p0[0] + (p1[0] - p0[0]) * (q + 1) / 4, p0[1] + (p1[1] - p0[1]) * (q + 1) / 4
            k.col(min(ax, bx) - 0.04, max(ax, bx) + 0.04, min(ay, by) - 0.04, max(ay, by) + 0.04, 0.0, 1.15)
    k.finish('Landmark_HX7', ao=ao)


def landmark_chamber(k, ao):
    """the proving chamber (14 x 10): a steel frame glazed on all sides (a door on the east), its test grid, a ramp
    and a step block, sensor posts, a camera boom; the walker inside"""
    k.begin()
    X0, X1, Y0, Y1, HH = -6.8, 6.8, -4.8, 4.8, 4.2
    k.rb(X0, X1, Y0, Y1, 0.0, 0.08, 'epoxyD', ch=0.0, ink=False)
    grid = []
    for j in range(1, 13):
        u = X0 + j * (X1 - X0) / 13
        grid.append([(u - 0.015, Y0 + 0.2, 0.084), (u + 0.015, Y0 + 0.2, 0.084), (u + 0.015, Y1 - 0.2, 0.084), (u - 0.015, Y1 - 0.2, 0.084)])
    for j in range(1, 9):
        v = Y0 + j * (Y1 - Y0) / 9
        grid.append([(X0 + 0.2, v - 0.015, 0.0845), (X1 - 0.2, v - 0.015, 0.0845), (X1 - 0.2, v + 0.015, 0.0845), (X0 + 0.2, v + 0.015, 0.0845)])
    k.polys(grid, 'panelW', (0, 0, 1))
    # the frame: corner and mid posts, the head beams, the roof grid
    posts = [(X0, Y0), (0.0, Y0), (X1, Y0), (X0, Y1), (0.0, Y1), (X1, Y1), (X0, 0.0), (X1, 0.0)]
    for (px, py) in posts:
        k.rb(px - 0.135, px + 0.135, py - 0.135, py + 0.135, 0.0, HH, 'yellow', ch=0.015)
    for (x0, x1, y0, y1) in ((X0, X1, Y0 - 0.12, Y0 + 0.12), (X0, X1, Y1 - 0.12, Y1 + 0.12), (X0 - 0.12, X0 + 0.12, Y0 + 0.12, Y1 - 0.12), (X1 - 0.12, X1 + 0.12, Y0 + 0.12, Y1 - 0.12)):
        k.rb(x0, x1, y0, y1, HH, HH + 0.3, 'steel', ch=0.01)
        k.rb(x0, x1, y0, y1, 0.08, 0.3, 'steel', ch=0.0, ink=False)
    for j in range(1, 6):
        x = X0 + j * (X1 - X0) / 6
        k.rb(x - 0.05, x + 0.05, Y0 + 0.12, Y1 - 0.12, HH + 0.1, HH + 0.25, 'steel', ch=0.0, ink=False)
    # glazing: panels between posts (the east side's south bay holds the door)
    def pane(xa, xb, ya, yb):
        """a blast screen: a steel grille of flat bars (the walker shows through it), a frosted warning band"""
        along_x = xb - xa > yb - ya
        L = (xb - xa) if along_x else (yb - ya)
        for z in [0.3 + 0.55 * q for q in range(1, 7)]:
            if along_x:
                k.rb(xa, xb, ya - 0.015, yb + 0.015, z - 0.025, z + 0.025, 'steel', ch=0.0, ink=False)
            else:
                k.rb(xa - 0.015, xb + 0.015, ya, yb, z - 0.025, z + 0.025, 'steel', ch=0.0, ink=False)
        n = max(2, int(L / 1.1))
        for q in range(1, n):
            u = (xa if along_x else ya) + L * q / n
            if along_x:
                k.rb(u - 0.03, u + 0.03, ya - 0.02, yb + 0.02, 0.3, HH, 'steel', ch=0.0, ink=False)
            else:
                k.rb(xa - 0.02, xb + 0.02, u - 0.03, u + 0.03, 0.3, HH, 'steel', ch=0.0, ink=False)
        if along_x:
            k.rb(xa + 0.02, xb - 0.02, ya - 0.03, yb + 0.03, 1.2, 1.3, 'yellow', ch=0.0, ink=False)
        else:
            k.rb(xa - 0.03, xb + 0.03, ya + 0.02, yb - 0.02, 1.2, 1.3, 'yellow', ch=0.0, ink=False)
    for (xa, xb) in ((X0 + 0.12, -0.12), (0.12, X1 - 0.12)):
        pane(xa, xb, Y0 - 0.02, Y0 + 0.02)
        pane(xa, xb, Y1 - 0.02, Y1 + 0.02)
    pane(X0 - 0.02, X0 + 0.02, Y0 + 0.12, -0.12)
    pane(X0 - 0.02, X0 + 0.02, 0.12, Y1 - 0.12)
    pane(X1 - 0.02, X1 + 0.02, 0.12, Y1 - 0.12)
    pane(X1 - 0.03, X1 + 0.03, Y0 + 0.135, -2.4)
    k.rb(X1 - 0.05, X1 + 0.05, -2.4, -0.12, 0.0, 2.4, 'steel', ch=0.0)                      # the door leaf
    k.rb(X1 - 0.055, X1 + 0.055, -1.8, -0.7, 1.5, 2.1, 'glassD', ch=0.0, ink=False)
    k.rb(X1 - 0.03, X1 + 0.03, -2.4, -0.135, 2.4, 2.5, 'steel', ch=0.0, ink=False)
    # warning stencils on the glass
    for px in (-3.4, 3.4):      # the warning plates on the grille
        k.rb(px - 1.0, px + 1.0, Y0 - 0.06, Y0 - 0.04, 2.15, 2.5, 'dark', ch=0.0, ink=False)
        k.text('TEST IN PROGRESS', 0.16, px, Y0 - 0.064, 2.24, 'orange', face='y-', font='display', maxw=1.85)
    # inside: a ramp and a step block, sensor posts, a camera boom from the roof
    k.prism([(-1.0, 0.08), (1.4, 0.08), (1.4, 0.6), (0.9, 0.6)], X0 + 0.5, X0 + 2.0, 'panelD')
    k.rb(X0 + 0.5, X0 + 2.0, 1.4, 2.6, 0.08, 0.6, 'panelD', ch=0.02)
    k.rb(3.0, 5.6, 2.0, 4.2, 0.08, 0.45, 'concD', ch=0.02)
    k.rb(3.6, 5.6, 2.8, 4.2, 0.45, 0.82, 'concD', ch=0.02)
    for (px, py) in ((-5.8, -3.9), (5.8, 3.9), (-5.8, 3.9)):
        k.cylr(px, py, 0.08, 0.05, 1.8, 'alu', seg=8)
        k.rb(px - 0.08, px + 0.08, py - 0.08, py + 0.08, 1.8, 1.95, 'dark', ch=0.01)
    k.rb(-0.08, 0.08, -0.08, 0.08, HH - 1.2, HH + 0.1, 'steel', ch=0.0)
    k.rb(-0.2, 0.2, -0.25, 0.1, HH - 1.45, HH - 1.2, 'dark', ch=0.02)
    k.cylr(0.0, -0.26, HH - 1.33, 0.07, 0.03, 'glassD', seg=10, rot=(90, 0, 0), ink=False)
    # the walker
    walker(k, -1.2, -0.6, 0.08, s=1.15)
    # collision: the glazed walls (the player shoots through nothing: it is blast glass), the walker
    k.col(X0 - 0.12, X1 + 0.12, Y0 - 0.12, Y0 + 0.12, 0.0, HH + 0.3)
    k.col(X0 - 0.12, X1 + 0.12, Y1 - 0.12, Y1 + 0.12, 0.0, HH + 0.3)
    k.col(X0 - 0.12, X0 + 0.12, Y0, Y1, 0.0, HH + 0.3)
    k.col(X1 - 0.12, X1 + 0.12, Y0, Y1, 0.0, HH + 0.3)
    k.finish('Landmark_Chamber', ao=ao)


# ================================================================ prototypes and cells
def proto_humanoid(k, ao, name, seed, kind):
    """Proto_Humanoid_A / _B (2 x 2): a humanoid frame held up by a support stand (a post into its back on a wheeled
    base): A complete in white and teal, B a chest panel off and one forearm missing, in grey primer"""
    k.begin()
    rnd = random.Random(seed)
    k.rb(-0.75, 0.75, -0.75, 0.75, 0.0, 0.08, 'dark', ch=0.02)
    for (x, y) in ((-0.65, -0.65), (0.65, -0.65), (-0.65, 0.65), (0.65, 0.65)):     # the plate's anchor bolts
        k.cylr(x, y, 0.08, 0.035, 0.025, 'chrome', seg=6, ink=False)
    k.rb(-0.06, 0.06, 0.45, 0.57, 0.08, 1.75, 'yellow', ch=0.01)
    k.rb(-0.04, 0.04, 0.2, 0.45, 1.45, 1.55, 'steel', ch=0.0, ink=False)
    if kind == 0:
        humanoid(k, 0.0, -0.05, 0.08, 0.92, body='robW', trim='robT', arms=(6, -6), rnd=rnd)
    else:
        humanoid(k, 0.0, -0.05, 0.08, 0.92, body='robG', trim='robO', arms=(30, -4), open_chest=True, rnd=rnd)
    k.rb(0.5, 0.76, -0.98, -0.78, 0.0, 0.25, 'orange', ch=0.02)
    k.text('HX-5' if kind == 0 else 'HX-6', 0.06, 0.63, -0.985, 0.08, 'dark', face='y-', font='display', maxw=0.25)
    k.wcol(-0.75, 0.75, -0.75, 0.75, 0.0, 0.08)
    k.col(-0.4, 0.4, -0.3, 0.25, 0.08, 2.05)
    k.col(-0.08, 0.08, 0.25, 0.6, 0.08, 1.75)
    k.col(0.5, 0.76, -0.98, -0.78, 0.0, 0.25)
    k.finish(name, ao=ao)


def proto_tracked(k, ao):
    """Proto_Tracked (4 x 3): a tracked chassis on chocks: two track units (road wheels, sprockets, the track belt),
    the hull with its battery bay, a sensor mast with a slit head, a manipulator arm folded over the deck"""
    k.begin()
    for q in (-1, 1):
        y0 = q * 0.95
        # track belt: a rounded loop as a lofted band, road wheels, the sprocket and idler
        st = []
        k.rb(-1.5, 1.5, y0 - 0.22, y0 + 0.22, 0.12, 0.62, 'rubber', ch=0.12)
        for i in range(5):
            x = -1.1 + i * 0.55
            k.cylr(x, y0 - 0.23 * q, 0.32, 0.16, 0.02, 'aluD', seg=10, rot=(90, 0, 0), ink=False)
        for x in (-1.45, 1.45):
            k.cylr(x, y0 - 0.24 * q, 0.38, 0.12, 0.02, 'steel', seg=10, rot=(90, 0, 0), ink=False)
        k.rb(-1.3, 1.3, y0 - 0.26, y0 + 0.26, 0.62, 0.7, 'robO', ch=0.01)
        del st
    for (x, y) in ((-1.2, -0.95), (1.2, -0.95), (-1.2, 0.95), (1.2, 0.95)):
        k.rb(x - 0.18, x + 0.18, y - 0.25, y + 0.25, 0.0, 0.12, 'yellow', ch=0.01)
    k.hull([(-1.4, -0.7, 0.5), (1.4, -0.7, 0.5), (-1.4, 0.7, 0.5), (1.4, 0.7, 0.5), (-1.2, -0.62, 1.05), (1.1, -0.62, 1.05), (-1.2, 0.62, 1.05), (1.1, 0.62, 1.05),
            (1.55, -0.5, 0.75), (1.55, 0.5, 0.75)], 'robW')
    k.rb(-0.9, 0.2, -0.632, -0.6, 0.62, 0.92, 'dark', ch=0.0, ink=False)
    for j in range(5):
        k.rb(-0.85 + j * 0.21, -0.7 + j * 0.21, -0.636, -0.632, 0.66, 0.88, 'aluD', ch=0.0, ink=False)
    k.text('TK-2', 0.12, 0.6, -0.625, 0.72, 'robK', face='y-', font='display', maxw=0.5)
    # the sensor mast
    k.tube([(-0.9, 0.3, 1.05), (-0.9, 0.3, 2.1)], 0.06, 'alu', seg=8)
    k.lathe([(0.0, 0.0), (0.16, 0.0), (0.18, 0.08), (0.16, 0.22), (0.0, 0.26)], 'robW', seg=10, x=-0.9, y=0.3, z=2.1)
    k.rb(-1.04, -0.76, 0.12, 0.14, 2.17, 2.23, 'visor', ch=0.0, ink=False)
    # the manipulator folded over the deck
    arm6(k, 0.6, 0.0, 1.0, 180, 100, 120, 20, s=0.55, body='robO', dark='robK')
    k.col(-1.6, 1.6, -1.25, 1.25, 0.0, 1.2)
    k.col(-1.0, -0.8, 0.2, 0.4, 1.2, 2.35)
    k.finish('Proto_Tracked', ao=ao)


def _fence(k, x0, x1, y, h=2.0, face=-1):
    """safety fence panels along x at y: yellow posts, a black mesh field (a lattice of wires), a kick plate"""
    n = max(1, int(round((x1 - x0) / 1.2)))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        k.rb(x - 0.035, x + 0.035, y - 0.035, y + 0.035, 0.0, h, 'yellow', ch=0.008)
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n + 0.04, x0 + (x1 - x0) * (i + 1) / n - 0.04
        k.rb(a, b, y - 0.01, y + 0.01, 0.1, 0.25, 'yellow', ch=0.0, ink=False)
        k.rb(a, b, y - 0.012, y + 0.012, h - 0.06, h - 0.02, 'yellow', ch=0.0, ink=False)
        wires = []
        m = int((b - a) / 0.1)
        for j in range(m + 1):
            xx = a + (b - a) * j / m
            wires.append([(xx - 0.004, y + face * 0.006, 0.25), (xx + 0.004, y + face * 0.006, 0.25), (xx + 0.004, y + face * 0.006, h - 0.06),
                          (xx - 0.004, y + face * 0.006, h - 0.06)])
        for j in range(int((h - 0.31) / 0.1) + 1):
            zz = 0.25 + j * 0.1
            wires.append([(a, y - face * 0.006, zz - 0.004), (b, y - face * 0.006, zz - 0.004), (b, y - face * 0.006, zz + 0.004), (a, y - face * 0.006, zz + 0.004)])
        k.polys(wires[:m + 1], 'black', (0, face, 0))
        k.polys(wires[m + 1:], 'black', (0, -face, 0))


def arm_cell(k, ao, name, kind):
    """ArmCell_A / _B (4 x 4): a six-axis arm on its riser, a fence on the back and one side, light-curtain posts at
    the open front, the operator's panel; A welding a forearm on a jig, B handling a torso shell on a positioner"""
    k.begin()
    k.rb(-1.88, 1.88, -1.88, 1.88, 0.0, 0.02, 'epoxyD', ch=0.0, ink=False)
    hz = []
    for i in range(20):
        x = -1.85 + i * 0.19
        hz.append([(x, -1.86, 0.024), (x + 0.09, -1.86, 0.024), (x + 0.15, -1.78, 0.024), (x + 0.06, -1.78, 0.024)])
    k.polys(hz, 'yellow', (0, 0, 1))
    k.rb(-0.5, 0.5, 0.2, 1.2, 0.0, 0.5, 'panelD', ch=0.03)
    if kind == 0:
        arm6(k, 0.0, 0.7, 0.5, -100, 40, 75, 35, s=1.0, tool='torch')
        k.rb(-0.9, 0.9, -1.0, -0.4, 0.0, 0.8, 'steel', ch=0.02)
        k.rb(-0.85, 0.85, -0.95, -0.45, 0.8, 0.84, 'aluD', ch=0.0, ink=False)
        humanoid_arm = [(-0.5, -0.7, 0.9), (0.0, -0.7, 0.95), (0.45, -0.7, 0.9)]
        k.tube(humanoid_arm, 0.07, 'robG', seg=8, r1=0.055)
        k.sph(0.0, -0.7, 0.95, 0.07, 'servo', seg=(8, 5))
        for x in (-0.45, 0.4):
            k.rb(x - 0.05, x + 0.05, -0.8, -0.6, 0.84, 1.0, 'orange', ch=0.01)
        k.col(-0.9, 0.9, -1.0, -0.4, 0.0, 1.0)
    else:
        arm6(k, 0.0, 0.7, 0.5, -95, 55, 60, 50, s=1.0, tool='grip')
        k.cylr(0.0, -0.75, 0.0, 0.45, 0.6, 'steel', seg=12, ch=0.02)
        k.cylr(0.0, -0.75, 0.6, 0.5, 0.06, 'aluD', seg=12, ch=0.0)
        N.loft_rings(k, [(0.66, _oct(0.3, 0.2)), (0.95, _oct(0.36, 0.22)), (1.15, _oct(0.33, 0.21))], lambda z: 'robW', ink=True)
        k.rb(-0.36, 0.36, -0.98, -0.94, 0.85, 0.9, 'robT', ch=0.0, ink=False)
        k.col(-0.5, 0.5, -1.25, -0.25, 0.0, 1.15)
    _fence(k, -1.9, 1.9, 1.9, face=-1)
    k.push(0, 0, 90)
    _fence(k, -1.9, 1.78, 1.9, face=-1)
    k.pop()
    for x in (-1.85, 1.6):
        k.rb(x - 0.05, x + 0.05, -1.9, -1.8, 0.0, 1.6, 'dark', ch=0.01)
        k.rb(x - 0.054, x + 0.054, -1.904, -1.86, 0.2, 1.5, 'yellow', ch=0.0, ink=False)
    k.rb(-1.85, -1.45, -1.75, -1.55, 0.0, 1.1, 'panelG', ch=0.02)
    k.rb(-1.83, -1.47, -1.755, -1.75, 0.85, 1.05, 'screen', ch=0.0, ink=False)
    k.cylr(-1.55, -1.76, 0.7, 0.04, 0.02, 'red', seg=10, rot=(90, 0, 0), ink=False)
    k.col(-0.5, 0.5, 0.2, 1.2, 0.0, 1.6)
    k.col(-1.9, 1.9, 1.85, 1.95, 0.0, 2.0)
    k.col(-1.95, -1.85, -1.9, 1.9, 0.0, 2.0)
    k.col(-1.9, -1.45, -1.9, -1.55, 0.0, 1.6)
    k.finish(name, ao=ao)


# ================================================================ furniture and equipment
def bench(k, ao, name, kind):
    """Bench_A / _B (4 x 2): a lab bench: a beech top on a steel frame with drawer units, a shelf riser with bins,
    monitors and a scope; A with a robot hand on a test stand, B with a disassembled actuator and a soldering station"""
    k.begin()
    rnd = random.Random(611 + kind)
    k.rb(-1.9, 1.9, -0.75, 0.75, 0.86, 0.92, 'wood', ch=0.01)
    for x in (-1.85, 1.85):
        for y in (-0.7, 0.7):
            k.rb(x - 0.03, x + 0.03, y - 0.03, y + 0.03, 0.0, 0.86, 'steel', ch=0.0)
    for x in (-1.35, 1.35):
        k.rb(x - 0.38, x + 0.38, -0.7, 0.6, 0.06, 0.84, 'panelG', ch=0.01)
        for j in range(3):
            z = 0.12 + j * 0.24
            k.rb(x - 0.34, x + 0.34, -0.705, -0.7, z, z + 0.2, 'panelW', ch=0.0, ink=False)
            k.rb(x - 0.08, x + 0.08, -0.725, -0.705, z + 0.14, z + 0.165, 'aluD', ch=0.0, ink=False)
    # the riser shelf with parts bins
    for x in (-1.85, 1.85):
        k.rb(x - 0.02, x + 0.02, 0.6, 0.7, 0.92, 1.7, 'alu', ch=0.0)
    k.rb(-1.85, 1.85, 0.4, 0.75, 1.4, 1.43, 'alu', ch=0.0)
    for i in range(10):
        x = -1.7 + i * 0.37
        k.rb(x - 0.15, x + 0.15, 0.45, 0.72, 1.43, 1.58, ('blue', 'orange', 'blue', 'yellow', 'teal')[i % 5], ch=0.01, ink=False)
    # two monitors
    for x in (-0.9, 0.0):
        k.rb(x - 0.33, x + 0.33, 0.2, 0.25, 1.05, 1.45, 'dark', ch=0.01)
        k.rb(x - 0.3, x + 0.3, 0.195, 0.2, 1.08, 1.42, 'screen', ch=0.0, ink=False)
        k.rb(x - 0.12, x + 0.12, 0.19, 0.195, 1.18, 1.3, 'screenL', ch=0.0, ink=False) if x < 0 else None
        k.rb(x - 0.03, x + 0.03, 0.25, 0.3, 0.94, 1.1, 'aluD', ch=0.0, ink=False)
        k.rb(x - 0.12, x + 0.12, 0.15, 0.4, 0.92, 0.94, 'aluD', ch=0.0, ink=False)
    k.rb(-0.75, -0.25, -0.35, -0.2, 0.92, 0.94, 'dark', ch=0.004, ink=False)        # keyboard
    # the scope
    k.rb(0.6, 1.1, 0.0, 0.35, 0.92, 1.18, 'panelG', ch=0.02)
    k.rb(0.63, 0.9, -0.005, 0.0, 0.97, 1.15, 'screen', ch=0.0, ink=False)
    for j in range(3):
        k.cylr(0.95 + (j % 2) * 0.07, -0.005, 1.0 + j * 0.05, 0.015, 0.012, ('orange', 'teal', 'yellow')[j], seg=8, rot=(90, 0, 0), ink=False)
    if kind == 0:     # a robot hand on its test stand
        k.rb(1.25, 1.65, -0.45, -0.05, 0.92, 0.96, 'dark', ch=0.01)
        k.tube([(1.45, -0.25, 0.96), (1.45, -0.25, 1.2)], 0.03, 'alu', seg=6, ink=False)
        k.rbr(1.45, -0.25, 1.28, 0.1, 0.06, 0.16, 'robW', ch=0.01)
        for j in range(4):
            k.tube([(1.41 + j * 0.027, -0.25, 1.36), (1.41 + j * 0.027, -0.27, 1.47 - (j % 2) * 0.02)], 0.011, 'servo', seg=4, ink=False)
        k.tube([(1.5, -0.25, 1.3), (1.56, -0.28, 1.38)], 0.012, 'servo', seg=4, ink=False)
    else:             # a disassembled actuator, its parts laid out, the soldering station
        k.cylr(1.3, -0.3, 0.92, 0.1, 0.22, 'robG', seg=10, rot=(0, 90, 0))
        for j in range(4):
            k.cylr(1.5 + j * 0.1, -0.15, 0.92, 0.04 - j * 0.006, 0.02, ('chrome', 'aluD', 'chrome', 'orange')[j], seg=8, ink=False)
        k.rb(1.25, 1.55, 0.05, 0.3, 0.92, 1.02, 'blue', ch=0.01)
        k.tube([(1.5, 0.15, 1.02), (1.6, 0.0, 1.1), (1.65, -0.05, 0.95)], 0.008, 'cable', seg=4, ink=False)
    # a stool
    k.cylr(0.4, -1.05, 0.0, 0.22, 0.04, 'dark', seg=10, ink=False)
    k.tube([(0.4, -1.05, 0.04), (0.4, -1.05, 0.62)], 0.025, 'chrome', seg=6, ink=False)
    k.cylr(0.4, -1.05, 0.62, 0.18, 0.06, 'blue', seg=10, ch=0.02, ink=False)
    del rnd
    k.col(-1.9, 1.9, -0.75, 0.75, 0.0, 0.92)
    k.col(0.2, 0.6, -1.25, -0.85, 0.0, 0.68)
    k.finish(name, ao=ao)


def racks(k, ao):
    """Racks (2 x 1): two server racks: perforated doors, patch panels and status lights (unlit colour), a cable
    ladder over them"""
    k.begin()
    for x in (-0.5, 0.5):
        k.rb(x - 0.3, x + 0.3, -0.45, 0.45, 0.0, 2.1, 'dark', ch=0.01)
        k.rb(x - 0.28, x + 0.28, -0.455, -0.45, 0.08, 2.0, 'black', ch=0.0, ink=False)
        perf = []
        for j in range(18):
            z = 0.15 + j * 0.1
            perf.append([(x - 0.24, -0.458, z), (x + 0.24, -0.458, z), (x + 0.24, -0.458, z + 0.05), (x - 0.24, -0.458, z + 0.05)])
        k.polys(perf, 'steel', (0, -1, 0))
        for j in range(6):
            z = 0.3 + j * 0.28
            k.rb(x + 0.12, x + 0.2, -0.462, -0.458, z, z + 0.03, ('green', 'blue', 'green', 'orange', 'green', 'teal')[j], ch=0.0, ink=False)
        k.rb(x - 0.03, x + 0.03, -0.49, -0.455, 1.0, 1.2, 'chrome', ch=0.0, ink=False)
    k.rb(-0.85, 0.85, -0.2, 0.2, 2.35, 2.4, 'aluD', ch=0.0, ink=False)
    for x in (-0.8, 0.8):
        k.rb(x - 0.02, x + 0.02, -0.19, 0.19, 2.1, 2.42, 'alu', ch=0.0, ink=False)
    for (cy, c) in ((-0.1, 'cableB'), (0.0, 'cable'), (0.1, 'cableO')):
        k.tube([(-0.85, cy, 2.43), (0.85, cy, 2.43)], 0.03, c, seg=4, ink=False)
    k.col(-0.8, 0.8, -0.45, 0.45, 0.0, 2.1)
    k.finish('Racks', ao=ao)


def console(k, ao):
    """Console (4 x 2, facing -Y): the test control desk: a curved desk with three monitors and the test-stop
    button, two chairs"""
    k.begin()
    k.rb(-1.9, 1.9, -0.4, 0.5, 0.0, 0.72, 'panelG', ch=0.02)
    k.rb(-1.95, 1.95, -0.5, 0.55, 0.72, 0.78, 'panelW', ch=0.015)
    k.rb(-1.9, 1.9, -0.41, -0.4, 0.1, 0.68, 'teal', ch=0.0, ink=False)
    for (x, ang) in ((-1.2, -15), (0.0, 0), (1.2, 15)):
        k.rbr(x, 0.25, 1.1, 0.95, 0.05, 0.55, 'dark', rot=(0, 0, ang), ch=0.01)
        k.rbr(x - math.sin(math.radians(ang)) * 0.0, 0.222, 1.1, 0.9, 0.006, 0.5, 'screen', rot=(0, 0, ang), ch=0.0, ink=False)
        k.rb(x - 0.04, x + 0.04, 0.27, 0.33, 0.78, 0.85, 'aluD', ch=0.0, ink=False)
    k.rb(-0.35, 0.35, -0.3, -0.15, 0.78, 0.8, 'dark', ch=0.004, ink=False)
    k.cylr(1.4, -0.25, 0.78, 0.09, 0.05, 'yellow', seg=10, ink=False)
    k.cylr(1.4, -0.25, 0.83, 0.06, 0.05, 'red', seg=10, ch=0.015, ink=False)
    for x in (-0.8, 0.8):
        k.cylr(x, -1.0, 0.0, 0.3, 0.05, 'dark', seg=5, ink=False)
        k.tube([(x, -1.0, 0.05), (x, -1.0, 0.45)], 0.03, 'chrome', seg=6, ink=False)
        k.rb(x - 0.25, x + 0.25, -1.25, -0.75, 0.45, 0.55, 'black', ch=0.03)
        k.rb(x - 0.24, x + 0.24, -0.78, -0.7, 0.55, 1.1, 'black', ch=0.03)
    k.col(-1.95, 1.95, -0.5, 0.55, 0.0, 1.4)
    for x in (-0.8, 0.8):
        k.col(x - 0.28, x + 0.28, -1.3, -0.7, 0.0, 1.0)
    k.finish('Console', ao=ao)


def partition(k, ao, name, kind):
    """Partition_A / _B (4 x 1): a glass office partition: aluminium head and sill, mullions, a frosted band with the
    lab's mark; B has a glazed door with a push bar"""
    k.begin()
    k.rb(-2.0, 2.0, -0.05, 0.05, 0.0, 0.1, 'alu', ch=0.0)
    k.rb(-2.0, 2.0, -0.05, 0.05, 2.6, 2.7, 'alu', ch=0.0)
    for x in (-2.0, -0.7, 0.6, 2.0):
        xa = max(-2.0, x - 0.03) if x > -2.0 else -2.0
        k.rb(xa if x > -2.0 else -2.0, min(2.0, x + 0.03) if x < 2.0 else 2.0, -0.05, 0.05, 0.1, 2.6, 'alu', ch=0.0)
    for (a, b) in ((-1.97, -0.73), (-0.67, 0.57), (0.63, 1.97)):
        if kind == 1 and a > 0.5:
            k.rb(a + 0.02, b - 0.02, -0.03, 0.03, 0.1, 2.3, 'aluD', ch=0.0)
            k.rb(a + 0.06, b - 0.06, -0.035, 0.035, 0.2, 2.25, 'glassT', ch=0.0, ink=False)
            k.rb(a + 0.2, b - 0.2, -0.09, -0.06, 1.0, 1.04, 'chrome', ch=0.0, ink=False)
            k.rb(a + 0.02, b - 0.02, -0.02, 0.02, 2.3, 2.6, 'glassT', ch=0.0, ink=False)
            continue
        k.rb(a, b, -0.01, 0.01, 0.1, 2.6, 'glassT', ch=0.0, ink=False)
        for face in (-1, 1):
            k.rb(a, b, *sorted((face * 0.011, face * 0.014)), 1.2, 1.5, 'frost', ch=0.0, ink=False)
    for face in (-1, 1):
        cx = -1.35
        k.polys([[(cx + math.cos(2 * math.pi * i / 6) * 0.1, face * 0.018, 1.35 + math.sin(2 * math.pi * i / 6) * 0.1) for i in range(6)]], 'teal', (0, face, 0))
    k.col(-2.0, 2.0, -0.06, 0.06, 0.0, 2.7)
    k.finish(name, ao=ao)


def clean_pod(k, ao):
    """CleanPod (6 x 4): a softwall clean room: a white steel frame, clear PVC strip curtains (strips overlapping on
    alternate planes), fan filter units on the roof, a pass-through hatch, the gowning sign; a bench inside"""
    k.begin()
    X0, X1, Y0, Y1, HH = -2.9, 2.9, -1.9, 1.9, 2.8
    for (px, py) in ((X0, Y0), (X1, Y0), (X0, Y1), (X1, Y1), (0.0, Y0), (0.0, Y1)):
        k.rb(px - 0.05, px + 0.05, py - 0.05, py + 0.05, 0.0, HH, 'panelW', ch=0.01)
    for (x0, x1, y0, y1) in ((X0, X1, Y0 - 0.05, Y0 + 0.05), (X0, X1, Y1 - 0.05, Y1 + 0.05), (X0 - 0.05, X0 + 0.05, Y0 + 0.05, Y1 - 0.05), (X1 - 0.05, X1 + 0.05, Y0 + 0.05, Y1 - 0.05)):
        k.rb(x0, x1, y0, y1, HH, HH + 0.12, 'panelW', ch=0.0)
    k.rb(X0, X1, Y0, Y1, HH + 0.12, HH + 0.16, 'panelG', ch=0.0, ink=False)
    for x in (-1.8, 0.0, 1.8):     # fan filter units
        k.rb(x - 0.55, x + 0.55, -0.9, 0.9, HH + 0.16, HH + 0.45, 'panelW', ch=0.02)
        k.cylr(x, 0.0, HH + 0.45, 0.25, 0.1, 'alu', seg=10, ink=False)
    # PVC strips: the long sides (the front has the entry gap between x -0.6 and 0.6)
    strips = {-1: [], 1: [], -2: [], 2: []}
    for (ya, sd) in ((Y0, -1), (Y1, 1)):
        x = X0 + 0.07
        j = 0
        while x < X1 - 0.07:
            if not (sd < 0 and -0.6 < x < 0.6):
                yy = ya + sd * (0.012 + 0.008 * (j % 2))
                strips[sd if j % 2 else -sd * 2].append([(x, yy, 0.05), (x + 0.2, yy, 0.05), (x + 0.2, yy, HH - 0.02), (x, yy, HH - 0.02)])
            x += 0.18
            j += 1
    k.polys(strips[-1], 'frost', (0, -1, 0))
    k.polys(strips[1], 'frost', (0, 1, 0))
    k.polys(strips[2], 'glassT', (0, -1, 0))     # every other strip clearer: the curtain reads as strips
    k.polys(strips[-2], 'glassT', (0, 1, 0))
    for (xa, sd) in ((X0, -1), (X1, 1)):
        k.rb(xa - 0.012, xa + 0.012, Y0 + 0.07, Y1 - 0.07, 0.05, HH - 0.02, 'frost', ch=0.0, ink=False)
    for x in (-0.6, 0.6):
        k.rb(x - 0.04, x + 0.04, Y0 - 0.04, Y0 + 0.04, 0.0, HH, 'panelW', ch=0.0)
    # inside: a bench with a microscope and a sealed parts tray
    k.rb(-2.4, 0.4, 1.0, 1.7, 0.86, 0.9, 'panelW', ch=0.01)
    k.rb(-2.35, 0.35, 1.05, 1.65, 0.0, 0.86, 'alu', ch=0.0, ink=False)
    k.rb(-1.2, -0.9, 1.25, 1.5, 0.9, 0.98, 'dark', ch=0.01)
    k.tube([(-1.05, 1.45, 0.98), (-1.05, 1.45, 1.35), (-1.05, 1.3, 1.32)], 0.03, 'panelG', seg=6, ink=False)
    k.rb(1.2, 2.6, 1.2, 1.7, 0.0, 1.5, 'panelG', ch=0.02)
    # the sign over the entry and the floor mat at it
    k.rb(-0.6, 0.6, Y0 - 0.08, Y0 - 0.05, HH - 0.4, HH - 0.1, 'blue', ch=0.0)
    k.text('ISO 5', 0.14, 0.0, Y0 - 0.084, HH - 0.33, 'panelW', face='y-', font='display', maxw=1.0)
    k.rb(-0.55, 0.55, Y0 - 0.9, Y0 - 0.1, 0.0, 0.012, 'paper', ch=0.0, ink=False)
    k.col(X0 - 0.05, X1 + 0.05, Y1 - 0.06, Y1 + 0.06, 0.0, HH)
    k.col(X0 - 0.06, X0 + 0.06, Y0, Y1, 0.0, HH)
    k.col(X1 - 0.06, X1 + 0.06, Y0, Y1, 0.0, HH)
    k.col(X0, -0.6, Y0 - 0.06, Y0 + 0.06, 0.0, HH)
    k.col(0.6, X1, Y0 - 0.06, Y0 + 0.06, 0.0, HH)
    k.col(-2.4, 0.4, 1.0, 1.7, 0.0, 0.9)
    k.col(1.2, 2.6, 1.2, 1.7, 0.0, 1.5)
    k.finish('CleanPod', ao=ao)


def cart(k, ao):
    """Cart (2 x 1): a parts trolley: two shelves of grey bins, a push handle, castors"""
    k.begin()
    for (x, y) in ((-0.8, -0.3), (0.8, -0.3), (-0.8, 0.3), (0.8, 0.3)):
        k.tube([(x, y, 0.12), (x, y, 1.0)], 0.02, 'alu', seg=6, ink=False)
        k.sph(x, y, 0.06, 0.06, 'rubber', seg=(6, 4), ink=False)
    for z in (0.2, 0.62, 1.0):
        k.rb(-0.85, 0.85, -0.35, 0.35, z, z + 0.03, 'panelG', ch=0.008, ink=False)
    for (z, n) in ((0.23, 4), (0.65, 3)):
        for i in range(n):
            x = -0.62 + i * 1.24 / max(1, n - 1)
            k.rb(x - 0.18, x + 0.18, -0.28, 0.28, z, z + 0.2, ('blue', 'orange', 'panelD', 'teal')[(i + n) % 4], ch=0.015, ink=False)
    k.tube([(0.85, -0.3, 1.0), (0.98, -0.3, 1.05), (0.98, 0.3, 1.05), (0.85, 0.3, 1.0)], 0.018, 'dark', seg=6, ink=False)
    k.col(-0.9, 0.9, -0.38, 0.38, 0.0, 1.05)
    k.finish('Cart', ao=ao)


def bins(k, ao):
    """Bins (2 x 2): stacked crates of parts and a cable reel, a carton of servos"""
    k.begin()
    rnd = random.Random(631)
    for (x, y, z, c) in ((-0.45, -0.4, 0.0, 'blue'), (0.45, -0.4, 0.0, 'blue'), (-0.45, -0.4, 0.42, 'orange'), (0.45, 0.4, 0.0, 'panelD')):
        k.rb(x - 0.4, x + 0.4, y - 0.32, y + 0.32, z, z + 0.4, c, ch=0.03)
        k.rb(x - 0.36, x + 0.36, y - 0.336, y - 0.32, z + 0.06, z + 0.34, 'panelW', ch=0.0, ink=False)
        k.rb(x - 0.12, x + 0.12, y - 0.34, y - 0.336, z + 0.24, z + 0.3, 'dark', ch=0.0, ink=False)
    k.cylr(-0.5, 0.5, 0.0, 0.32, 0.08, 'wood', seg=12, ink=True)
    k.cylr(-0.5, 0.5, 0.08, 0.2, 0.3, 'cableO', seg=12, ink=False)
    k.cylr(-0.5, 0.5, 0.38, 0.32, 0.08, 'wood', seg=12, ink=True)
    del rnd
    k.col(-0.85, 0.85, -0.72, 0.72, 0.0, 0.82)
    k.finish('Bins', ao=ao)


def planter(k, ao):
    """Planter (2 x 2): a square white planter with a bench lip, a small ficus tree (branching limbs, lobed clumps)"""
    k.begin()
    rnd = random.Random(641)
    k.rb(-0.9, 0.9, -0.9, 0.9, 0.0, 0.5, 'panelW', ch=0.03)
    k.rb(-0.95, 0.95, -0.95, 0.95, 0.5, 0.56, 'wood', ch=0.015)
    k.lathe([(0.8, 0.505), (0.78, 0.58), (0.5, 0.62), (0.0, 0.63)], 'soil', seg=8, a0=math.pi / 8, sx=1.08, sy=1.08, ink=False)
    for i in range(7):      # pebbles in the mulch
        a = 2 * math.pi * i / 7 + rnd.uniform(0, 0.4)
        rr = rnd.uniform(0.35, 0.68)
        k.sph(math.cos(a) * rr, math.sin(a) * rr, 0.59, rnd.uniform(0.03, 0.05), rnd.choice(('panelG', 'conc', 'panelW')), seg=(5, 3), ink=False)
    k.tube([(0.0, 0.0, 0.5), (0.05, 0.02, 1.4), (0.0, 0.0, 2.0)], 0.07, 'bark', seg=6, r1=0.035)
    for (dx, dy, z) in ((0.35, 0.1, 1.5), (-0.3, -0.2, 1.7), (0.1, 0.3, 1.9)):
        k.tube([(0.03, 0.01, z - 0.2), (dx, dy, z + 0.2)], 0.03, 'bark', seg=5, r1=0.015, ink=False)
    for (cx, cy, cz, r) in ((0.0, 0.0, 2.15, 0.55), (0.42, 0.1, 1.8, 0.4), (-0.38, -0.22, 1.95, 0.42), (0.12, 0.38, 2.05, 0.38)):
        N.leafy(k, rnd, (cx, cy, cz), r, ('leaf', 'leafD', 'leafL'), lobes=4, n=8, ink=False)
    k.col(-0.95, 0.95, -0.95, 0.95, 0.0, 0.56)
    k.col(-0.12, 0.12, -0.12, 0.12, 0.0, 2.0)
    k.finish('Planter', ao=ao)


def mat(k, ao):
    """Mat (2 x 1, walked over): a blue anti-static mat with a grounding stud"""
    k.begin()
    k.rb(-0.95, 0.95, -0.45, 0.45, 0.0, 0.012, 'cableB', ch=0.0, ink=False)
    k.polys([[(-0.88 + 0.08 * i, -0.36, 0.0155), (-0.85 + 0.08 * i, -0.36, 0.0155), (-0.85 + 0.08 * i, 0.4, 0.0155), (-0.88 + 0.08 * i, 0.4, 0.0155)] for i in range(22)],
            'blue', (0, 0, 1))
    k.polys([[(-0.9, -0.4, 0.0125 + 0.003), (0.9, -0.4, 0.0155), (0.9, -0.37, 0.0155), (-0.9, -0.37, 0.0155)]], 'blue', (0, 0, 1))
    k.cylr(0.85, 0.35, 0.012, 0.02, 0.006, 'chrome', seg=8, ink=False)
    k.finish('Mat', ao=ao)


def build(k, ao):
    landmark_hx7(k, ao)
    landmark_chamber(k, ao)
    proto_humanoid(k, ao, 'Proto_Humanoid_A', 651, 0)
    proto_humanoid(k, ao, 'Proto_Humanoid_B', 653, 1)
    proto_tracked(k, ao)
    arm_cell(k, ao, 'ArmCell_A', 0)
    arm_cell(k, ao, 'ArmCell_B', 1)
    bench(k, ao, 'Bench_A', 0)
    bench(k, ao, 'Bench_B', 1)
    racks(k, ao)
    console(k, ao)
    partition(k, ao, 'Partition_A', 0)
    partition(k, ao, 'Partition_B', 1)
    clean_pod(k, ao)
    cart(k, ao)
    bins(k, ao)
    mat(k, ao)          # the planters are rl_art.py's (three kinds)

