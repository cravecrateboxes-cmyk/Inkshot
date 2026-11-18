"""kit-derelictlab: the dormant prototypes (see dl_base.py). Humanoid, tracked and walker designs only.

Landmark_Titan [12, 10] + Landmark_TitanGantry: TX-09, a 9.5 m humanoid titan standing dead in its assembly gantry,
  head slumped, arms hanging; primer grey with olive armour, one thigh and one forearm stripped to the frame (struts,
  hydraulic rams, cable looms), rust bleeding from the joints; the gantry's four steel columns, two working decks with
  railings, a hoist with its hook, umbilical cables to the titan's back. The gap between its legs is a passage.
Landmark_Walker [8, 8] + Landmark_WalkerArena: WK-3, a bipedal walker (a cockpit pod on two reverse-jointed legs,
  three-toed feet, a weapon pod each side) crouched dead in its circular test arena (painted range rings, a low
  curb, a measuring board, broken barrier posts).
Proto_Tracked [6, 4]: a tracked mech (two track units with road wheels, sprockets and track plates, a humanoid torso on
  a turret ring with a manipulator arm and a cannon arm).
Proto_Soldier_A / _B [2, 2]: humanoid soldier frames on their support stands (A shelled, B opened up: the chest
  panel off, one arm on the floor, wires)."""
import math
import random

from dl_base import *  # noqa: F401,F403
import dl_base as B
import mx_lib as X


def shell(m, cx, cy, z0, z1, w0, d0, w1, d1, c, bulge=0.05, ink=True):
    """a tapered armour shell from (w0, d0) at z0 to (w1, d1) at z1, softly faceted"""
    pts = [(cx + sx * w / 2, cy + sy * d / 2, z) for (w, d, z) in ((w0, d0, z0), (w1, d1, z1)) for sx in (-1, 1) for sy in (-1, 1)]
    pts += [(cx, cy + sy * (d0 + d1) / 4 * 1.08, (z0 + z1) / 2) for sy in (-1, 1)]
    return B.plate(m, pts, c, ink=ink, bulge=bulge)


def stencil(m, word, cap, x, y, z, c='hazK', face='y-'):
    txt(m, word, cap, x, y, z, c, font='display', face=face)


# ---------------------------------------------------------------- the titan
def titan(pal, ao):
    m = new(pal)
    rnd = random.Random(9)
    s = 1.0
    for sx in (-1, 1):
        x = sx * 1.4
        # foot: a heavy armoured sole with a toe cap and heel spur
        shell(m, x, -0.3, 0.0, 0.75, 1.5, 2.3, 1.2, 1.7, 'primerD', bulge=0.06)
        B.plate(m, [(x + dx, y, z) for dx in (-0.6, 0.6) for (y, z) in ((-1.45, 0.05), (-1.45, 0.45), (-0.9, 0.7), (-0.9, 0.05))], 'olive', bulge=0.05)
        # shin and knee
        B.limb(m, (x, 0.0, 0.7), (x, 0.15, 3.0), 0.55, 0.68, 'primer', seg=12)
        B.plate(m, [(x + dx, y, z) for dx in (-0.5, 0.5) for (y, z) in ((-0.55, 1.0), (-0.72, 2.6), (-0.5, 3.1), (-0.4, 1.0))], 'olive', bulge=0.06)
        B.joint(m, (x, 0.15, 3.05), 0.42, 'servo', axis='x')
        # thigh: the right one shelled, the left stripped to its frame
        if sx > 0:
            B.limb(m, (x, 0.15, 3.2), (x * 0.95, 0.0, 5.1), 0.66, 0.78, 'olive', seg=12)
            stencil(m, 'R', 0.3, x, -0.8, 4.0, 'paper')
        else:
            for (dx, dy) in ((-0.32, -0.25), (0.32, -0.25), (0.0, 0.32)):
                rod(m, (x + dx, 0.15 + dy, 3.25), (x * 0.95 + dx, dy, 5.05), 0.07, 'steelD', seg=6)
            X.ccyl(m, x - 0.05, -0.05, 3.5, 0.13, 1.1, 'chrome', ch=0.02, seg=10)
            X.ccyl(m, x - 0.05, -0.05, 4.55, 0.18, 0.5, 'steel', ch=0.03, seg=10)
            for k in range(3):
                X.tube(m, [(x + 0.12 + k * 0.1, 0.25, 3.3), (x + 0.35 - k * 0.09, 0.4 + k * 0.05, 4.2), (x + 0.08 + k * 0.1, 0.3, 5.0)], 0.035, ('cable', 'signR', 'hazY')[k], seg=5, ink=False)
            for z in (3.6, 4.4):
                bb(m, x - 0.45, x + 0.45, -0.38, 0.38, z, z + 0.08, 'steelD', ink=False)
            B.patch_y(m, rnd, x, 2.4, -0.69, 0.12, 0.6, 'rust')
        B.joint(m, (x * 0.95, 0.0, 5.2), 0.5, 'servo', axis='x')
    # pelvis, waist, torso
    shell(m, 0.0, 0.0, 4.9, 6.2, 2.9, 1.7, 2.4, 1.5, 'primerD', bulge=0.05)
    X.ccyl(m, 0.0, 0.0, 6.1, 0.75, 0.6, 'servo', ch=0.06, seg=14)
    shell(m, 0.0, 0.05, 6.6, 9.0, 3.0, 2.0, 3.8, 2.3, 'primer', bulge=0.07)
    B.plate(m, [(sx * w, y, z) for sx in (-1, 1) for (w, y, z) in ((1.5, -1.12, 7.0), (1.75, -1.25, 8.5), (0.3, -1.4, 8.7), (0.3, -1.2, 6.9))], 'olive', bulge=0.05)
    with at(m, 0.0, -1.32, 7.9):
        for k in range(5):
            flat_y(m, -0.5, 0.5, -0.08 - 0.004 * 0, -0.4 + k * 0.14, -0.35 + k * 0.14, 'servo')
        stencil(m, 'TX-09', 0.36, -1.0, -0.06, -0.85, 'paper')
    B.patch_y(m, rnd, 1.2, 7.4, -1.33, 0.15, 0.5, 'rust')
    # back: the power pack and its cooling fins
    shell(m, 0.0, 1.35, 6.8, 8.9, 2.2, 1.0, 1.9, 0.9, 'primerD', bulge=0.04)
    for k in range(4):
        bb(m, -0.9, 0.9, 1.75 + 0.0, 1.9, 7.1 + k * 0.4, 7.2 + k * 0.4, 'steelD', ink=False)
    # shoulders and the hanging arms (the left forearm stripped)
    for sx in (-1, 1):
        x = sx * 2.35
        shell(m, x, 0.0, 7.8, 9.2, 1.5, 1.9, 1.2, 1.5, 'olive', bulge=0.08)
        B.joint(m, (sx * 2.1, 0.0, 8.2), 0.5, 'servo', axis='x')
        B.limb(m, (x + sx * 0.15, 0.0, 7.9), (x + sx * 0.3, -0.2, 6.0), 0.5, 0.45, 'primer', seg=12)
        B.joint(m, (x + sx * 0.3, -0.2, 5.9), 0.4, 'servo', axis='x')
        if sx > 0:
            B.limb(m, (x + sx * 0.3, -0.25, 5.8), (x + sx * 0.3, -0.75, 4.0), 0.44, 0.5, 'olive', seg=12)
        else:
            for (dx, dy) in ((-0.2, -0.1), (0.2, -0.1), (0.0, 0.18)):
                rod(m, (x + sx * 0.3 + dx, -0.25 + dy, 5.75), (x + sx * 0.3 + dx, -0.75 + dy, 4.1), 0.05, 'steelD', seg=6)
            X.tube(m, [(x + sx * 0.3, -0.2, 5.7), (x + sx * 0.4, -0.6, 5.0), (x + sx * 0.3, -0.8, 4.2)], 0.04, 'cable', seg=5, ink=False)
        # the hand: a palm block, three fingers curled, the thumb
        hx, hy, hz = x + sx * 0.3, -0.85, 3.6
        shell(m, hx, hy, hz - 0.3, hz + 0.4, 0.75, 0.6, 0.65, 0.55, 'primerD', bulge=0.05)
        for f in range(3):
            fx = hx - 0.22 + f * 0.22
            B.limb(m, (fx, hy - 0.15, hz - 0.3), (fx, hy - 0.3, hz - 0.75), 0.09, 0.08, 'servo', seg=8, ink=False)
            B.limb(m, (fx, hy - 0.3, hz - 0.75), (fx, hy - 0.15, hz - 1.0), 0.08, 0.07, 'servo', seg=8, ink=False)
        B.limb(m, (hx - sx * 0.38, hy, hz), (hx - sx * 0.5, hy - 0.3, hz - 0.45), 0.1, 0.08, 'servo', seg=8, ink=False)
    # the head, slumped forward on its neck; a dark visor slit, an antenna, the rust run below the visor
    X.ccyl(m, 0.0, -0.3, 8.9, 0.4, 0.5, 'servo', ch=0.04, seg=12)
    with at(m, 0.0, -0.55, 9.6, rx=-24):
        shell(m, 0.0, 0.0, -0.2, 0.9, 1.1, 1.2, 0.85, 1.0, 'primer', bulge=0.08)
        B.plate(m, [(sx * w, y, z) for sx in (-1, 1) for (w, y, z) in ((0.45, -0.62, 0.3), (0.42, -0.62, 0.52), (0.3, -0.66, 0.42))], 'visor', bulge=0.02, ink=False)
        B.plate(m, [(sx * 0.55, y, z) for sx in (-1, 1) for (y, z) in ((-0.55, 0.6), (-0.4, 0.95), (0.4, 0.95), (0.5, 0.6))], 'olive', bulge=0.05)
        rod(m, (0.35, 0.2, 0.9), (0.45, 0.4, 1.6), 0.025, 'steelD', ink=False)
        poly(m, [(0.1, -0.63, 0.28), (0.18, -0.63, 0.28), (0.15, -0.6, -0.1), (0.12, -0.6, -0.1)], 'rust', (0, -1, 0))
    cols = [cb(sx * 1.4 - 0.85, -1.4, 0.0, sx * 1.4 + 0.85, 1.0, 5.2) for sx in (-1, 1)]
    cols += [cb(-1.9, -1.4, 5.0, 1.9, 1.9, 9.5)]
    cols += [cb(sx * 2.65 - 0.6, -1.3, 3.0, sx * 2.65 + 0.6, 1.0, 9.2) for sx in (-1, 1)]
    make('Landmark_Titan', m, ao, cols=cols)

    # ---- the gantry: four columns, two decks round the back and sides, railings, the hoist, the umbilicals
    # (its top at 9.1 m, under the roof beams' soffits at 9.3 m)
    m = new(pal)
    for (x, y) in ((-5.2, -3.6), (5.2, -3.6), (-5.2, 4.2), (5.2, 4.2)):
        bb(m, x - 0.18, x + 0.18, y - 0.18, y + 0.18, 0.0, 9.05, 'hazY', ch=0.02)
        bb(m, x - 0.35, x + 0.35, y - 0.35, y + 0.35, 0.0, 0.12, 'steelD', ink=False)
        B.patch_y(m, random.Random(int(x * 10 + y)), x, 1.0, y - 0.183, 0.12, 0.5, 'rust')
    for z in (4.0, 7.2):
        for (xa, xb, ya, yb) in ((-5.2, 5.2, 2.8, 4.2), (-5.2, -4.0, -3.6, 2.8), (4.0, 5.2, -3.6, 2.8)):
            bb(m, xa, xb, ya, yb, z - 0.12, z, 'steelD', ch=0.01)
            for k in range(int((xb - xa) / 0.4)):
                uq(m, xa + 0.05 + k * 0.4, xa + 0.25 + k * 0.4, ya + 0.05, yb - 0.05, z + 0.003, 'black')
        for (a, b) in (((-4.0, -3.5), (-4.0, 2.8)), ((4.0, -3.5), (4.0, 2.8)), ((-4.0, 2.8), (4.0, 2.8))):
            rod(m, (a[0], a[1], z + 1.05), (b[0], b[1], z + 1.05), 0.028, 'hazY', ink=False)
            rod(m, (a[0], a[1], z + 0.55), (b[0], b[1], z + 0.55), 0.02, 'hazY', ink=False)
        for (x, y) in ((-4.0, -3.5), (-4.0, 0.0), (-4.0, 2.8), (4.0, -3.5), (4.0, 0.0), (4.0, 2.8), (0.0, 2.8)):
            rod(m, (x, y, z), (x, y, z + 1.05), 0.015, 'hazY', ink=False)
    for (y, z) in ((-3.6, 9.1), (4.2, 9.1)):
        bb(m, -5.4, 5.4, y - 0.2, y + 0.2, z - 0.45, z, 'hazY', ch=0.02)
    bb(m, -0.25, 0.25, -3.4, 4.0, 8.65, 9.06, 'hazY', ch=0.02)
    # the hoist trolley, its chain and hook hanging over the titan's head
    bb(m, -0.45, 0.45, -0.6, 0.0, 8.35, 8.65, 'steelD', ch=0.02)
    X.chain(m, (0.0, -0.3, 8.35), (0.0, -0.3, 7.2), 'steelD', link=0.12, t=0.015)
    X.tube(m, [(0.0, -0.3, 7.15), (0.0, -0.3, 6.95), (0.15, -0.3, 6.85), (0.18, -0.3, 7.0)], 0.04, 'steelD', seg=6)
    # umbilical cables from the gantry's back beam to the titan's back
    for k, c in enumerate(('cable', 'signR', 'cable', 'hazY')):
        x = -1.2 + k * 0.8
        X.tube(m, [(x, 4.0, 8.7), (x * 1.1, 3.4, 8.0 - 0.3 * (k % 2)), (x * 0.8, 2.4, 7.6), (x * 0.6, 1.9, 7.9)], 0.06, c, seg=6, ink=False)
    # a ladder up the back-left column
    for k in range(int(7.2 / 0.35)):
        z = 0.3 + k * 0.35
        rod(m, (-4.95, 4.4, z), (-4.55, 4.4, z), 0.015, 'steelD', ink=False)
    for xx in (-4.95, -4.55):
        rod(m, (xx, 4.4, 0.0), (xx, 4.4, 7.25), 0.02, 'steelD', ink=False)
    cols = [cb(x - 0.2, y - 0.2, 0.0, x + 0.2, y + 0.2, 9.1) for (x, y) in ((-5.2, -3.6), (5.2, -3.6), (-5.2, 4.2), (5.2, 4.2))]
    make('Landmark_TitanGantry', m, ao, cols=cols)


# ---------------------------------------------------------------- the walker
def walker(pal, ao):
    m = new(pal)
    rnd = random.Random(12)
    S = 1.3
    base = m.parent
    m.parent = base @ Matrix.Diagonal((S, S, S, 1.0))
    # the cockpit pod on its hip block, crouched a little forward
    zp = 4.6
    with at(m, 0.0, 0.2, zp, rx=-8):
        shell(m, 0.0, 0.0, -0.9, 1.2, 2.4, 3.0, 2.0, 2.4, 'olive', bulge=0.12)
        B.plate(m, [(sx * w, y, z) for sx in (-1, 1) for (w, y, z) in ((0.85, -1.55, 0.0), (0.7, -1.5, 0.75), (0.4, -1.3, 1.05), (0.85, -1.2, -0.6))], 'visor', bulge=0.04)
        B.plate(m, [(sx * w, y, z) for sx in (-1, 1) for (w, y, z) in ((1.05, -1.2, 1.0), (0.9, 0.0, 1.35), (0.9, 1.2, 1.15), (1.05, 1.3, 0.6))], 'oliveD', bulge=0.05)
        stencil(m, 'WK-3', 0.28, 0.0, -1.58, -0.55, 'paper')
        for sx in (-1, 1):
            # weapon pods: a rocket box and a gun barrel cluster
            with at(m, sx * 1.55, -0.2, 0.15):
                shell(m, 0.0, 0.0, -0.4, 0.4, 0.7, 1.6, 0.6, 1.4, 'primerD', bulge=0.05)
                if sx < 0:
                    for i in range(6):
                        m.cy((-0.15 + (i % 2) * 0.3, -0.8, -0.2 + (i // 2) * 0.2), 0.06, 0.06, 0.04, 'black', seg=8, rot=(90, 0, 0), hull='none')
                else:
                    for i in range(3):
                        rod(m, (-0.12 + i * 0.12, -0.7, 0.0), (-0.12 + i * 0.12, -1.9, 0.0), 0.05, 'steelD', seg=8)
                    m.bx(-0.25, 0.25, -1.65, -1.55, -0.1, 0.1, 'servo', hull='full')
        X.ccyl(m, 0.0, 1.4, 0.3, 0.3, 0.35, 'steelD', ch=0.03, seg=10, axis='y')
    B.patch_y(m, rnd, -0.4, zp - 0.3, -1.28, 0.2, 0.5, 'rust')
    # legs: hip joint, thigh back and down, knee, shin forward and down to the ankle, a three-toed foot
    for sx in (-1, 1):
        x = sx * 1.25
        hip = (x, 0.4, zp - 0.6)
        knee = (x * 1.1, 1.6, zp - 2.2)
        ankle = (x * 1.05, 0.3, 0.75)
        if sx < 0:
            knee = (x * 1.1, 1.4, zp - 2.4)
        B.joint(m, hip, 0.42, 'servo', axis='x')
        B.limb(m, hip, knee, 0.42, 0.34, 'primer', seg=12)
        B.joint(m, knee, 0.36, 'servo', axis='x')
        B.limb(m, knee, ankle, 0.3, 0.22, 'olive', seg=12)
        rod(m, (hip[0] + sx * 0.2, hip[1] - 0.2, hip[2] - 0.2), (knee[0] + sx * 0.2, knee[1] - 0.2, knee[2] + 0.2), 0.07, 'chrome', seg=8)
        B.joint(m, ankle, 0.26, 'servo', axis='x')
        for (dx, dy) in ((-0.35, -0.9), (0.35, -0.9), (0.0, 0.7)):
            B.limb(m, (ankle[0], ankle[1], 0.55), (ankle[0] + dx, ankle[1] + dy, 0.12), 0.2, 0.14, 'primerD', seg=10)
            shell(m, ankle[0] + dx, ankle[1] + dy, 0.0, 0.28, 0.42, 0.42, 0.32, 0.32, 'primerD', bulge=0.04, ink=False)
    m.parent = base
    cols = [cb(-1.9 * S, -1.6 * S, 2.6 * S, 1.9 * S, 2.2 * S, 6.0 * S)] + [cb((sx * 1.35 - 0.6) * S, -0.8 * S, 0.0, (sx * 1.35 + 0.6) * S, 2.0 * S, 3.0 * S) for sx in (-1, 1)]
    make('Landmark_Walker', m, ao, cols=cols)

    # ---- the test arena: range rings painted on the floor, a low curb, the measuring board, barrier posts
    m = new(pal)
    R = 7.6
    n = 28
    for i in range(n):
        a0, a1 = i / n * 2 * math.pi, (i + 1) / n * 2 * math.pi
        X.hullp(m, [(math.cos(a) * r, math.sin(a) * r, z) for a in (a0, a1) for (r, z) in ((R, 0.0), (R, 0.22), (R + 0.35, 0.22), (R + 0.35, 0.0))], 'concD' if i % 2 else 'conc', ink=False)
        if i % 2 == 0:
            X.hullp(m, [(math.cos(a) * r, math.sin(a) * r, z) for a in (a0, a1) for (r, z) in ((R + 0.04, 0.22), (R + 0.04, 0.226), (R + 0.31, 0.226), (R + 0.31, 0.22))], 'hazY', ink=False)
    for (r, c) in ((3.0, 'hazY'), (5.5, 'paper')):
        for i in range(36):
            if i % 3 == 2:
                continue
            a0, a1 = i / 36 * 2 * math.pi, (i + 0.85) / 36 * 2 * math.pi
            poly(m, [(math.cos(a0) * (r - 0.06), math.sin(a0) * (r - 0.06), 0.006), (math.cos(a1) * (r - 0.06), math.sin(a1) * (r - 0.06), 0.006),
                     (math.cos(a1) * (r + 0.06), math.sin(a1) * (r + 0.06), 0.006), (math.cos(a0) * (r + 0.06), math.sin(a0) * (r + 0.06), 0.006)], c, (0, 0, 1))
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        txt(m, '%d M' % (3 if k % 2 else 5), 0.35, math.cos(a) * 4.2, math.sin(a) * 4.2, 0.009, 'paper', font='display', face='up')
    # barrier posts round the curb, some bent over
    for i in range(10):
        a = i / 10 * 2 * math.pi + 0.15
        x, y = math.cos(a) * (R + 0.18), math.sin(a) * (R + 0.18)
        lean = 0.0 if i % 4 else 0.7
        rod(m, (x, y, 0.2), (x + math.cos(a) * lean, y + math.sin(a) * lean, 1.2 - lean * 0.4), 0.05, 'hazY', seg=8)
        m.cy((x + math.cos(a) * lean * 0.6, y + math.sin(a) * lean * 0.6, 0.85 - lean * 0.25), 0.055, 0.055, 0.12, 'black', seg=8, hull='none')
    with at(m, -5.0, R + 0.5, 0.0, deg=180):
        rod(m, (-0.5, 0.0, 0.0), (-0.5, 0.0, 2.4), 0.04, 'steelD')
        rod(m, (0.5, 0.0, 0.0), (0.5, 0.0, 2.4), 0.04, 'steelD')
        bb(m, -0.6, 0.6, -0.04, 0.0, 1.2, 2.3, 'paper', ink=False)
        for k in range(10):
            flat_y(m, -0.55, -0.3 if k % 2 else -0.1, -0.043, 1.25 + k * 0.1, 1.28 + k * 0.1, 'hazK')
        txt(m, 'STRIDE', 0.09, 0.2, -0.045, 2.15, 'signR', font='display')
    make('Landmark_WalkerArena', m, ao)


# ---------------------------------------------------------------- the tracked mech
def tracked(pal, ao):
    m = new(pal)
    for sy in (-1, 1):
        y = sy * 1.35
        # the track unit: side plates, road wheels, sprocket, idler, track plates round it
        with at(m, 0.0, y, 0.0, deg=90):
            m.prism([(-2.6, 0.3), (2.6, 0.3), (2.95, 0.75), (2.55, 1.15), (-2.55, 1.15), (-2.95, 0.75)], -0.3, 0.3, ['oliveD'])
        for k in range(5):
            x = -2.0 + k * 1.0
            with at(m, x, y, 0.42, rx=90):
                m.cy((0, 0, -0.33), 0.33, 0.33, 0.66, 'servo', seg=12, hull='none')
                disc(m, 0.0, 0.0, 0.334, 0.18, 'steel', seg=8)
                disc(m, 0.0, 0.0, -0.334, 0.18, 'steel', seg=8)
        # the track plates: a loop of links round the unit
        loop = [(-2.95, 0.75), (-2.65, 0.1), (2.65, 0.1), (2.95, 0.75), (2.55, 1.25), (-2.55, 1.25)]
        for i in range(len(loop)):
            a, b = loop[i], loop[(i + 1) % len(loop)]
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            n = max(1, int(L / 0.32))
            for j in range(n):
                t0, t1 = (j + 0.08) / n, (j + 0.85) / n
                pa = (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0)
                pb = (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)
                X.hullp(m, [(px, y + dy * (1 + 0.012 * (i % 2)), pz + dz) for (px, pz) in (pa, pb) for dy in (-0.38, 0.38) for dz in (-0.05, 0.05)], 'steelD', ink=False)
    # hull deck and turret ring, the humanoid torso, the manipulator arm and the cannon arm
    shell(m, 0.0, 0.0, 1.0, 1.7, 4.4, 2.0, 4.0, 1.8, 'olive', bulge=0.05)
    X.ccyl(m, 0.0, 0.0, 1.65, 0.9, 0.3, 'servo', ch=0.04, seg=16)
    shell(m, 0.0, 0.0, 1.95, 3.7, 1.8, 1.3, 2.2, 1.4, 'primer', bulge=0.07)
    B.plate(m, [(sx * w, y, z) for sx in (-1, 1) for (w, y, z) in ((0.8, -0.72, 2.2), (0.95, -0.78, 3.4), (0.2, -0.82, 3.5), (0.2, -0.75, 2.1))], 'olive', bulge=0.05)
    stencil(m, 'TK-5', 0.25, 0.0, -0.84, 2.5, 'paper')
    with at(m, 0.0, -0.1, 3.85, rx=-30):
        shell(m, 0.0, 0.0, -0.1, 0.6, 0.7, 0.75, 0.55, 0.6, 'primerD', bulge=0.06)
        B.plate(m, [(sx * 0.25, -0.4, z) for sx in (-1, 1) for z in (0.15, 0.32)] + [(0.0, -0.43, 0.24)], 'visor', bulge=0.02, ink=False)
    for sx in (-1, 1):
        B.joint(m, (sx * 1.25, 0.0, 3.2), 0.32, 'servo', axis='x')
        B.limb(m, (sx * 1.35, 0.0, 3.1), (sx * 1.6, -0.5, 2.2), 0.28, 0.24, 'primer', seg=10)
        if sx > 0:
            B.limb(m, (1.6, -0.5, 2.2), (1.7, -2.0, 2.0), 0.3, 0.26, 'oliveD', seg=12)
            for i in range(4):
                a = i / 4 * 2 * math.pi
                rod(m, (1.7 + math.cos(a) * 0.12, -1.9, 2.0 + math.sin(a) * 0.12), (1.7 + math.cos(a) * 0.12, -2.9, 2.0 + math.sin(a) * 0.12), 0.05, 'steelD', seg=6)
        else:
            B.limb(m, (-1.6, -0.5, 2.2), (-1.7, -1.4, 1.5), 0.22, 0.18, 'olive', seg=10)
            for dz in (-0.12, 0.12):
                B.limb(m, (-1.7, -1.4, 1.5 + dz), (-1.75, -1.85, 1.35 + dz * 1.6), 0.07, 0.05, 'servo', seg=8, ink=False)
    make('Proto_Tracked', m, ao, cols=[cb(-3.0, -1.75, 0.0, 3.0, 1.75, 1.7), cb(-1.1, -0.8, 1.7, 1.1, 0.8, 4.2), cb(1.4, -2.9, 1.7, 2.0, 0.0, 2.3)])


# ---------------------------------------------------------------- soldier frames
def soldier(pal, ao, kind):
    m = new(pal)
    rnd = random.Random(70 if kind == 'A' else 71)
    # the support stand: a weighted base, a post behind the robot, a harness yoke under the arms
    X.ccyl(m, 0.0, 0.35, 0.0, 0.55, 0.12, 'steelD', ch=0.03, seg=12)
    rod(m, (0.0, 0.5, 0.1), (0.0, 0.5, 1.9), 0.06, 'hazY', seg=8)
    bb(m, -0.4, 0.4, 0.2, 0.55, 1.45, 1.55, 'hazY', ch=0.01)
    # legs and feet
    for sx in (-1, 1):
        x = sx * 0.17
        shell(m, x, -0.05, 0.0, 0.12, 0.2, 0.36, 0.16, 0.3, 'primerD', bulge=0.03, ink=False)
        B.limb(m, (x, 0.0, 0.1), (x, 0.0, 0.52), 0.08, 0.1, 'olive' if kind == 'A' else 'primer', seg=8)
        B.joint(m, (x, 0.0, 0.55), 0.07, 'servo', axis='x')
        B.limb(m, (x, 0.0, 0.58), (x * 1.1, 0.0, 0.98), 0.1, 0.12, 'primer', seg=8)
    shell(m, 0.0, 0.0, 0.95, 1.15, 0.42, 0.26, 0.38, 0.24, 'servo', bulge=0.03)
    # torso: shelled (A), or the chest panel off showing the core and wires (B)
    shell(m, 0.0, 0.02, 1.12, 1.6, 0.42, 0.28, 0.56, 0.32, 'primer', bulge=0.05)
    if kind == 'A':
        B.plate(m, [(sx * w, y, z) for sx in (-1, 1) for (w, y, z) in ((0.2, -0.17, 1.2), (0.26, -0.19, 1.55), (0.06, -0.21, 1.58), (0.06, -0.19, 1.18))], 'olive', bulge=0.04)
        stencil(m, 'S-14', 0.07, 0.0, -0.22, 1.32, 'paper')
    else:
        X.ccyl(m, 0.0, -0.12, 1.25, 0.08, 0.22, 'chrome', ch=0.01, seg=10)
        for k, c in enumerate(('signR', 'hazY', 'cable')):
            X.tube(m, [(-0.1 + k * 0.1, -0.16, 1.5), (-0.12 + k * 0.12, -0.22, 1.35), (-0.1 + k * 0.1, -0.15, 1.15)], 0.012, c, seg=4, ink=False)
        with at(m, 0.25, -0.5, 0.0, deg=35):
            B.plate(m, [(sx * w, y, z) for sx in (-1, 1) for (w, y, z) in ((0.2, 0.0, 0.02), (0.26, 0.0, 0.4), (0.24, 0.05, 0.4), (0.18, 0.05, 0.02))], 'olive', bulge=0.03)
    # shoulders, arms (B has lost its left arm: it lies on the floor), the head
    for sx in (-1, 1):
        x = sx * 0.33
        shell(m, x, 0.0, 1.42, 1.62, 0.18, 0.22, 0.14, 0.18, 'olive', bulge=0.04, ink=False)
        if kind == 'B' and sx < 0:
            X.tube(m, [(x, 0.0, 1.5), (x - 0.05, -0.05, 1.38), (x - 0.02, -0.08, 1.3)], 0.015, 'cable', seg=4, ink=False)
            B.limb(m, (-0.55, -0.45, 0.06), (-0.2, -0.75, 0.08), 0.06, 0.07, 'primer', seg=8)
            B.limb(m, (-0.2, -0.75, 0.08), (0.05, -0.65, 0.06), 0.06, 0.05, 'primer', seg=8)
            continue
        B.limb(m, (x, 0.0, 1.5), (x * 1.15, -0.02, 1.15), 0.06, 0.055, 'primer', seg=8)
        B.joint(m, (x * 1.15, -0.02, 1.13), 0.05, 'servo', axis='x')
        B.limb(m, (x * 1.15, -0.02, 1.1), (x * 1.15, -0.1, 0.8), 0.055, 0.05, 'olive' if kind == 'A' else 'primer', seg=8)
        shell(m, x * 1.15, -0.1, 0.68, 0.8, 0.1, 0.12, 0.09, 0.1, 'servo', bulge=0.02, ink=False)
    X.ccyl(m, 0.0, 0.0, 1.6, 0.07, 0.1, 'servo', ch=0.01, seg=8)
    with at(m, 0.0, -0.02, 1.72, rx=-15 if kind == 'A' else 20):
        shell(m, 0.0, 0.0, -0.05, 0.22, 0.24, 0.26, 0.2, 0.22, 'primer' if kind == 'A' else 'primerD', bulge=0.05)
        B.plate(m, [(sx * 0.09, -0.135, z) for sx in (-1, 1) for z in (0.06, 0.11)] + [(0.0, -0.145, 0.085)], 'visor', bulge=0.01, ink=False)
    B.patch_z(m, rnd, 0.1, -0.2, 0.004, 0.4, 0.3, 'dust')
    make('Proto_Soldier_' + kind, m, ao, cols=[cb(-0.5, -0.4, 0.0, 0.5, 0.6, 1.9)])


def build_robots(pal, ao):
    titan(pal, ao)
    walker(pal, ao)
    tracked(pal, ao)
    soldier(pal, ao, 'A')
    soldier(pal, ao, 'B')
