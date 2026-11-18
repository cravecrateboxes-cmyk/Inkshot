"""kit-bayou props: bald cypresses standing in the water (buttressed feet, knees, limbs, flat crowns, Spanish moss) in
two forms, reed and cattail clumps, a mossy fallen log, stacked crab traps, rusty drums, a net-drying rack with its
floats, the airboat (hull, cage, propeller, raised seat, rudders), pirogues, a cooler with a bait bucket, boardwalk
lantern posts (unlit, dawn) -- see bu_base.py."""
import math

import nk_lib as N
from nk_lib import obox, drum, frame_board
from bu_base import kit, SINK, WATER
from bu_struct import cypress_trunk, canopy, reeds, palmetto, moss_strand, FC as FCL

TAU = N.TAU


def tree(k, v):
    """four bald cypresses, each its own shape: A tall and straight with three tiers of pads, B leaning hard with a
    low side limb, C short and broad with a double-kinked trunk, D a split twin trunk; buttress feet, knees, moss"""
    rnd = N.seeded(40 + v * 9)
    if v == 0:
        top, mid = cypress_trunk(k, rnd, 0.0, 0.0, 10.5, 0.32, knees=4, lean=(0.3, -0.2))
        canopy(k, rnd, top[0], top[1], top[2], 2.0, n=3, lobes=3, tiers=3)
    elif v == 1:
        top, mid = cypress_trunk(k, rnd, 0.0, 0.0, 8.5, 0.3, knees=3, lean=(1.6, 0.5))
        canopy(k, rnd, top[0], top[1], top[2], 1.9, n=3, lobes=3, tiers=2)
        N.U.limb(k, mid, (mid[0] - 1.5, mid[1] + 0.6, mid[2] + 0.9), 0.11, 0.05, 'bark', seg=5)
        N.clump(k, rnd, (mid[0] - 1.6, mid[1] + 0.65, mid[2] + 1.05), 0.85, FCL, lobes=2, n=8, flat=0.45)
        moss_strand(k, rnd, mid[0] - 0.9, mid[1] + 0.4, mid[2] + 0.4, 1.7)
    elif v == 2:
        top, mid = cypress_trunk(k, rnd, 0.0, 0.0, 6.5, 0.36, knees=5, lean=(-0.7, 0.9))
        canopy(k, rnd, top[0], top[1], top[2], 2.4, n=4, lobes=3, tiers=2)
    else:
        top, mid = cypress_trunk(k, rnd, 0.0, 0.0, 9.0, 0.28, knees=3, lean=(-0.9, -0.5))
        canopy(k, rnd, top[0], top[1], top[2], 1.7, n=3, lobes=2, tiers=2)
        N.U.limb(k, (0.1, 0.05, 1.3), (1.0, 0.6, 7.2), 0.2, 0.1, 'bark', seg=6)
        canopy(k, rnd, 1.0, 0.6, 7.4, 1.4, n=2, lobes=2, tiers=1)
    k.col(-0.55, 0.55, -0.55, 0.55, 0.0, 3.0)


def reed_clump(k, v):
    rnd = N.seeded(60 + v)
    reeds(k, rnd, -0.45, 0.45, -0.45, 0.45, n=18 if v == 0 else 12)
    if v == 1:
        palmetto(k, rnd, 0.0, 0.0, 0.9)
    k.col(-0.3, 0.3, -0.3, 0.3, 0.0, 0.9)


def log(k):
    """a fallen cypress log [3, 1]: the trunk lying along X, a broken branch stub, moss and a shelf fungus"""
    rnd = N.seeded(81)
    N.U.limb(k, (-1.45, 0.0, 0.26), (1.4, 0.05, 0.22), 0.28, 0.22, lambda f: 'barkL' if f.normal.z > 0.3 else 'bark', seg=9)
    k.tube((1.38, 0.05, 0.22), (1.44, 0.05, 0.22), 0.2, 'woodL', seg=9, ink=False)
    N.U.limb(k, (0.3, 0.1, 0.38), (0.7, 0.55, 0.75), 0.07, 0.04, 'bark', seg=5)
    for x in (-0.9, 0.1, 0.9):
        N.blob(k, rnd, (x, 0.0, 0.46), 0.18, N.leafcol('moss', 'mossD', 'mossD'), n=8, squash=(1.6, 1.0, 0.4), ink=False)
    k.hull([(-0.4, -0.27, 0.3), (-0.2, -0.27, 0.3), (-0.3, -0.4, 0.32), (-0.42, -0.36, 0.32)], 'trimW', ink=False)
    k.col(-1.5, 1.5, -0.32, 0.32, 0.0, 0.5)


def traps(k, v):
    """crab traps: wire cubes with their frames and funnel mouths, a float tied to the top one, in a stack"""
    spots = [(-0.18, -0.15, 0.0), (0.2, 0.1, 0.0), (0.0, 0.0, 0.42)] if v == 0 else [(-0.15, 0.0, 0.0), (0.2, -0.05, 0.0)]
    for (x, y, z) in spots:
        s = 0.2
        for (a, b) in (((-s, -s), (s, -s)), ((s, -s), (s, s)), ((s, s), (-s, s)), ((-s, s), (-s, -s))):
            for zz in (z + 0.02, z + 0.4):
                k.tube((x + a[0], y + a[1], zz), (x + b[0], y + b[1], zz), 0.012, 'iron', seg=4, ink=False, caps=False)
        for (a, b) in ((-s, -s), (s, -s), (s, s), (-s, s)):
            k.tube((x + a, y + b, z + 0.02), (x + a, y + b, z + 0.4), 0.012, 'iron', seg=4, ink=False, caps=False)
        for (fx, fy, nrm) in ((0.0, -s, (0, -1, 0)), (0.0, s, (0, 1, 0)), (-s, 0.0, (-1, 0, 0)), (s, 0.0, (1, 0, 0))):
            if nrm[1]:
                k.quad([(x - s, y + fy, z + 0.02), (x + s, y + fy, z + 0.02), (x + s, y + fy, z + 0.4), (x - s, y + fy, z + 0.4)], 'net', nrm)
            else:
                k.quad([(x + fx, y - s, z + 0.02), (x + fx, y + s, z + 0.02), (x + fx, y + s, z + 0.4), (x + fx, y - s, z + 0.4)], 'net', nrm)
        k.quad([(x - s, y - s, z + 0.4), (x + s, y - s, z + 0.4), (x + s, y + s, z + 0.4), (x - s, y + s, z + 0.4)], 'net', (0, 0, 1))
        k.cylz(x, y - s - 0.004, z + 0.14, z + 0.26, 0.07, 'net', seg=8, ink=False)
    k.sph(0.25, 0.3, 0.55, 0.09, 'signR', seg=(8, 5), ink=False)
    k.tube((0.2, 0.25, 0.42), (0.25, 0.3, 0.5), 0.006, 'rope', seg=3, ink=False)
    k.col(-0.42, 0.42, -0.4, 0.35, 0.0, 0.82 if v == 0 else 0.42)


def drums(k, v):
    rnd = N.seeded(90 + v)
    spots = [(-0.2, -0.1, 0.0), (0.22, 0.15, 0.0)] if v == 0 else [(-0.15, 0.0, 0.0)]
    for i, (x, y, z) in enumerate(spots):
        drum(k, x, y, z, 0.24, 0.88, ['rust', 'paintA', 'tinG'][(i + v) % 3], rim='iron', label='rust' if i == 0 else None, seg=10)
    if v == 1:
        # a drum on its side, a bucket
        k.tube((0.05, 0.25, 0.24), (0.9 - 0.05, 0.25, 0.24), 0.24, 'paintC', seg=10)
        for x in (0.07, 0.83):
            k.tube((x - 0.01, 0.25, 0.24), (x + 0.012, 0.25, 0.24), 0.255, 'iron', seg=10, ink=False)
        N.bucket(k, 0.25, -0.25, 0.0, 0.13, 0.26, 'tinG', 'iron', handle='iron')
    k.col(-0.45, 0.45, -0.4, 0.42, 0.0, 0.9)


def net_rack(k):
    """a net-drying rack [3, 1]: two A-frame trestles, a pole, the net hanging over it with its cork floats"""
    for x in (-1.3, 1.3):
        for s in (-1, 1):
            k.tube((x, s * 0.4, 0.0), (x, 0.0, 1.8), 0.05, 'pile', seg=6)
    k.tube((-1.4, 0.0, 1.78), (1.4, 0.0, 1.78), 0.05, 'wood', seg=6)
    n = 6
    for i in range(n):
        x0, x1 = -1.25 + i * 2.5 / n, -1.25 + (i + 1) * 2.5 / n
        for s in (-1, 1):
            k.quad([(x0, s * 0.03, 1.75), (x1, s * 0.03, 1.75), (x1, s * 0.25, 0.5 + 0.1 * (i % 2)), (x0, s * 0.25, 0.55)], 'net', (0, s, 0.2))
    for i in range(7):
        x = -1.2 + i * 0.4
        for s in (-1, 1):
            k.cylz(x, s * 0.26, 0.48, 0.58, 0.04, 'paintC' if i % 2 else 'signW', seg=6, ink=False)
    k.col(-1.4, 1.4, -0.42, 0.42, 0.0, 1.85)


def airboat(k):
    """an airboat [3, 5] floating in the shallows: a flat aluminium hull with a raised bow, the engine on its stand,
    the propeller in a wire cage, two rudders, the high driver's seat on a frame, a bench seat"""
    zb = -SINK + 0.25
    L, B = 4.6, 2.2
    pts = []
    for (y, w, z0, z1) in ((-L / 2, 0.9, zb + 0.35, zb + 0.6), (-L / 2 + 0.6, 1.05, zb, zb + 0.55), (L / 2 - 0.2, 1.1, zb, zb + 0.5), (L / 2, 1.1, zb + 0.05, zb + 0.5)):
        for sx in (-1, 1):
            pts += [(sx * w, y, z0), (sx * w * 0.98, y, z1)]
    k.hull(pts, lambda f: 'tinG' if f.normal.z < 0.9 else 'steel')
    k.bb(-1.02, 1.02, -L / 2 + 0.7, L / 2 - 0.15, zb + 0.5, zb + 0.54, 'hullG', ink=False)
    # the driver's seat on its frame, a bench seat in front
    for sx in (-0.35, 0.35):
        k.tube((sx, 0.2, zb + 0.5), (sx, 0.5, zb + 1.5), 0.03, 'steel', seg=6)
        k.tube((sx, 0.9, zb + 0.5), (sx, 0.5, zb + 1.5), 0.03, 'steel', seg=6)
    k.bb(-0.45, 0.45, 0.25, 0.75, zb + 1.5, zb + 1.6, 'signR')
    k.bb(-0.45, 0.45, 0.68, 0.78, zb + 1.6, zb + 2.0, 'signR')
    k.bb(-0.8, 0.8, -0.9, -0.4, zb + 0.54, zb + 0.9, 'hullG')
    # the engine on its stand, the propeller and its cage, rudders
    k.bb(-0.35, 0.35, 1.0, 1.6, zb + 0.54, zb + 1.2, 'iron')
    k.bb(-0.3, 0.3, 1.05, 1.55, zb + 1.2, zb + 1.5, 'tinG')
    k.tube((0, 1.6, zb + 1.35), (0, 1.8, zb + 1.35), 0.08, 'steel', seg=8)
    for i in range(2):
        a = i * math.pi / 2 + 0.3
        k.hull([(math.cos(a) * 0.05, 1.82, zb + 1.35 + math.sin(a) * 0.05), (math.cos(a) * 0.9 - math.sin(a) * 0.08, 1.84, zb + 1.35 + math.sin(a) * 0.9 + math.cos(a) * 0.08),
                (-math.cos(a) * 0.9 + math.sin(a) * 0.08, 1.8, zb + 1.35 - math.sin(a) * 0.9 - math.cos(a) * 0.08), (-math.cos(a) * 0.05, 1.82, zb + 1.35 - math.sin(a) * 0.05)], 'prop')
    for ring in (1.7, 2.05):
        pts = [(math.cos(t) * 1.0, ring, zb + 1.35 + math.sin(t) * 1.0) for t in [i / 12 * TAU for i in range(13)]]
        for a, b in zip(pts, pts[1:]):
            k.tube(a, b, 0.016, 'steel', seg=4, ink=False, caps=False)
    for i in range(6):
        t = i / 6 * TAU
        k.tube((math.cos(t) * 1.0, 1.7, zb + 1.35 + math.sin(t) * 1.0), (math.cos(t) * 1.0, 2.05, zb + 1.35 + math.sin(t) * 1.0), 0.014, 'steel', seg=4, ink=False)
    for x in (-0.3, 0.3):
        k.bb(x - 0.02, x + 0.02, 2.08, 2.5, zb + 0.6, zb + 1.9, 'tinG')
    N.ib_text.draw(k, 'GATOR 2', 1.1, -0.6, zb + 0.15, 0.2, 'signR', face='x+', font='display', shadow='ink')
    k.col(-0.9, 0.9, -L / 2, -L / 2 + 0.7, -SINK, zb + 1.0)
    k.col(-1.1, 1.1, -L / 2 + 0.7, L / 2, -SINK, zb + 1.0)
    k.col(-0.5, 0.5, 0.2, 2.1, zb + 1.0, zb + 2.0)


def pirogue(k, v):
    """a pirogue [1, 4]: a dugout-shaped plank canoe, its thwarts and a paddle laid across it"""
    zb = -SINK + 0.22 if v == 0 else 0.0
    L = 3.8
    pts = []
    for (y, w) in ((-L / 2, 0.05), (-L / 2 + 0.6, 0.32), (0.0, 0.4), (L / 2 - 0.6, 0.32), (L / 2, 0.05)):
        for sx in (-1, 1):
            pts += [(sx * w * 0.6, y, zb), (sx * w, y, zb + 0.32 + (0.08 if abs(y) > L / 2 - 0.1 else 0.0))]
    k.hull(pts, lambda f: 'woodR' if f.normal.z < 0.8 else 'woodS')
    for y in (-0.8, 0.8):
        k.bb(-0.34, 0.34, y - 0.06, y + 0.06, zb + 0.24, zb + 0.28, 'wood', ink=False)
    k.tube((-0.3, -1.2, zb + 0.33), (0.25, 1.1, zb + 0.33), 0.022, 'woodL', seg=5)
    k.bb(0.16, 0.34, 1.0, 1.4, zb + 0.32, zb + 0.35, 'woodL', ink=False)
    k.col(-0.42, 0.42, -L / 2, L / 2, -SINK, zb + 0.42)


def cooler(k):
    """a fishing cooler with a bait bucket and a cane pole leaning on them"""
    k.bb(-0.35, 0.35, -0.22, 0.22, 0.0, 0.42, 'signB')
    k.bb(-0.37, 0.37, -0.24, 0.24, 0.42, 0.5, 'signW')
    k.bb(-0.12, 0.12, -0.26, -0.22, 0.3, 0.36, 'signW', ink=False)
    N.bucket(k, 0.15, 0.33, 0.0, 0.14, 0.3, 'paintC', 'iron', handle='iron')
    k.tube((-0.3, 0.3, 0.0), (0.2, -0.2, 2.2), 0.015, 'reed', seg=4)
    k.col(-0.38, 0.38, -0.26, 0.48, 0.0, 0.5)


def lantern_post(k):
    """a boardwalk lantern post: a pile, a bracket, a hurricane lantern hanging from it (unlit at dawn)"""
    k.bb(-0.07, 0.07, -0.07, 0.07, 0.0, 2.3, 'pile')
    k.tube((0, 0, 2.15), (0, -0.45, 2.15), 0.025, 'iron', seg=5)
    k.tube((0, -0.45, 2.15), (0, -0.45, 2.0), 0.005, 'iron', seg=3, ink=False)
    k.cylz(0, -0.45, 1.66, 1.7, 0.08, 'iron', seg=6)
    k.cylz(0, -0.45, 1.7, 1.92, 0.065, 'lens', seg=6, ink=False)
    k.cylz(0, -0.45, 1.92, 2.0, 0.08, 'iron', seg=6, r2=0.03)
    for a in range(4):
        x, y = math.cos(a * TAU / 4) * 0.075, -0.45 + math.sin(a * TAU / 4) * 0.075
        k.tube((x, y, 1.7), (x, y, 1.92), 0.006, 'iron', seg=3, ink=False)
    k.col(-0.1, 0.1, -0.1, 0.1, 0.0, 2.3)


def build_props(pal, ao):
    for v in range(4):
        k = kit(pal).begin(); tree(k, v); k.finish('Cypress_' + 'ABCD'[v], ao=ao)
    for v in range(2):
        k = kit(pal).begin(); reed_clump(k, v); k.finish('Reeds_' + 'AB'[v], ao=ao)
        k = kit(pal).begin(); traps(k, v); k.finish('Traps_' + 'AB'[v], ao=ao)
        k = kit(pal).begin(); drums(k, v); k.finish('Drums_' + 'AB'[v], ao=ao)
        k = kit(pal).begin(); pirogue(k, v); k.finish('Pirogue_' + ('Water' if v == 0 else 'Bank'), ao=ao)
    k = kit(pal).begin(); log(k); k.finish('Log', ao=ao)
    k = kit(pal).begin(); net_rack(k); k.finish('NetRack', ao=ao)
    k = kit(pal).begin(); airboat(k); k.finish('Airboat', ao=ao)
    k = kit(pal).begin(); cooler(k); k.finish('Cooler', ao=ao)
    k = kit(pal).begin(); lantern_post(k); k.finish('Lantern', ao=ao)
