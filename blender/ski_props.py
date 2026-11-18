"""kit-skiresort props (built with nm_kit.NKit): the snow-cat, snowmobiles, the fan snow gun, ski racks, picnic
tables, the fire pit and its chairs, lamp posts, signposts, snow fences and safety netting, firewood, the fuel tank,
drums, pallets, the rescue sled, drifts and plowed piles, and the floor of the pistes (groomed corduroy, ski tracks,
trodden paths).

Every prop has its sub-parts (tracks with grousers and road wheels, blades and tillers, skis with tips and bindings,
boards with their grain, posts with caps) and comes in two or three variants where it repeats."""
import math
import random

from mathutils import Matrix

import nm_kit as N
import nm58_kit as X
import nm62_kit as Q
from nm_kit import EMB

SNOW = ('snow', 'snowB')
SNOW3 = ('snow', 'snowB', 'snowD')


# ================================================================ the snow-cat (groomer)
def _track(k, x0, x1, y0, y1, r, z0):
    """a rubber track loop round two idlers (a stadium lofted across x0..x1), steel grousers on the outside of its run,
    road wheels and the drive sprocket on the outer face"""
    prof = []
    for (cy, a0) in ((y1 - r, -90), (y0 + r, 90)):
        for i in range(7):
            a = math.radians(a0 + i * 30)
            prof.append((cy + math.cos(a) * r * (1 if a0 < 0 else 1), z0 + r + math.sin(a) * r))
    prof = [(y, z) for (y, z) in prof]
    N.loft_x(k, [(x0, prof), (x1, prof)], 'rubber')
    n = int((y1 - y0 - 2 * r) / 0.34)
    for i in range(n + 1):
        y = y0 + r + (y1 - y0 - 2 * r) * i / max(1, n)
        for z in (z0 + 2 * r, z0):
            k.rb(x0 + 0.03, x1 - 0.03, y - 0.03, y + 0.03, z - 0.02 if z > z0 else z - 0.012, z + 0.03 if z > z0 else z + 0.02, 'steel', ch=0.0, ink=False)
    xo = x1 + 0.005 if x1 > 0 else x0 - 0.005
    s = 1 if x1 > 0 else -1
    for i in range(3):
        y = y0 + r + (y1 - y0 - 2 * r) * (i + 0.5) / 3
        k.cylr(xo, y, z0 + r * 0.85, r * 0.62, 0.04, 'steelD', seg=12, rot=(0, 90 * s, 0), ink=False)
        k.cylr(xo + s * 0.04, y, z0 + r * 0.85, r * 0.2, 0.03, 'galv', seg=8, rot=(0, 90 * s, 0), ink=False)
    for y in (y0 + r, y1 - r):
        k.cylr(xo, y, z0 + r, r * 0.8, 0.05, 'steelD', seg=12, rot=(0, 90 * s, 0), ink=False)
        for j in range(3):
            a = j / 3 * 2 * math.pi
            k.cylr(xo + s * 0.05, y + math.cos(a) * r * 0.5, z0 + r + math.sin(a) * r * 0.5, 0.035, 0.02, 'galv', seg=6, rot=(0, 90 * s, 0), ink=False)


def snowcat(k, ao):
    """Snowcat [4, 8]: the piste groomer facing -Y: two wide rubber tracks with grousers, the red body and engine hood,
    the glazed cab with its pillars, light bar and beacon, mirrors, the twelve-way blade in front on its push arms,
    the tiller on its arm behind with the comb finisher, steps and handrails, the number on the doors"""
    k.begin()
    rnd = random.Random(3001)
    TW = 0.95
    for s in (-1, 1):
        a, b = sorted((s * 0.75, s * (0.75 + TW)))
        _track(k, a, b, -2.4, 2.2, 0.42, 0.0)
        k.rb(a - 0.02, b + 0.02, -2.3, 2.1, 0.86, 0.96, 'cladRD', ch=0.02)      # mudguard over the track
    # chassis and the body: the engine hood forward, the cab in the middle, the rear deck
    Q.bar(k, -0.76, 0.76, -2.2, 2.0, 0.35, 1.1, 'steelD', ch=0.04, ink=True)
    k.prism([(-2.25, 0.95), (-0.6, 0.95), (-0.6, 1.95), (-1.4, 1.9), (-2.2, 1.55)], -1.64, 1.64, 'cladR')
    for i in range(5):
        k.rbr(0.0, -2.0 + i * 0.18, 1.62 + i * 0.05, 1.4, 0.06, 0.012, 'cladRD', rot=(14, 0, 0), ch=0.003, ink=False)
    Q.bar(k, -1.65, 1.65, -0.62, 1.2, 0.95, 1.45, 'cladR', ch=0.04, ink=True)
    # the cab: corner pillars, a glazed band all round, the roof with its light bar and amber beacon
    cx0, cx1, cy0, cy1, cz0, cz1 = -1.25, 1.25, -0.6, 1.1, 1.45, 2.75
    Q.bar(k, cx0, cx1, cy0, cy1, cz0, cz0 + 0.35, 'cladR', ch=0.03, ink=True)
    Q.bar(k, cx0 + 0.08, cx1 - 0.08, cy0 + 0.08, cy1 - 0.08, cz0 + 0.35, cz1 - 0.05, 'glassD', ch=0.02, ink=True)
    for (x, y) in ((cx0, cy0), (cx1, cy0), (cx0, cy1), (cx1, cy1)):
        Q.bar(k, x - 0.07, x + 0.07, y - 0.07, y + 0.07, cz0 + 0.3, cz1, 'signK', ch=0.012, ink=True)
    Q.bar(k, cx0 - 0.1, cx1 + 0.1, cy0 - 0.12, cy1 + 0.1, cz1, cz1 + 0.15, 'paper', ch=0.04, ink=True)
    Q.bar(k, -0.9, 0.9, cy0 + 0.05, cy0 + 0.25, cz1 + 0.15, cz1 + 0.3, 'steelD', ch=0.02, ink=True)
    for i in range(6):
        x = -0.75 + i * 0.3
        k.cylr(x, cy0 + 0.05, cz1 + 0.225, 0.06, 0.03, 'glassW', seg=10, rot=(90, 0, 0), ink=False)
    k.lathe([(0.0, 0.0), (0.09, 0.0), (0.09, 0.03), (0.07, 0.16), (0.0, 0.2)], lambda i: 'steelD' if i < 2 else 'hazY', seg=10, x=0.6, y=0.6, z=cz1 + 0.15)
    for s in (-1, 1):
        k.tube([(s * cx1 * 1.0, cy0 + 0.1, cz0 + 1.0), (s * (cx1 + 0.35), cy0 - 0.05, cz0 + 1.0)], 0.015, 'signK', seg=5, ink=False)
        Q.bar(k, *sorted((s * (cx1 + 0.3), s * (cx1 + 0.4))), cy0 - 0.15, cy0 + 0.05, cz0 + 0.75, cz0 + 1.1, 'signK', ch=0.01, ink=True)
        # door number, steps and a grab rail
        k.text('04', 0.28, s * (cx1 + 0.003), 0.25, cz0 + 0.03, 'paper', face='x+' if s > 0 else 'x-', font='display')
        for z in (0.45, 0.7):
            Q.bar(k, *sorted((s * 1.66, s * 1.86)), -0.4, 0.1, z, z + 0.04, 'steel', ch=0.006)
        k.tube([(s * 1.3, 0.25, cz0 + 0.4), (s * 1.3, 0.25, cz0 + 1.1)], 0.018, 'steel', seg=5, ink=False)
        Q.bar(k, *sorted((s * 1.651, s * 1.66)), -2.2, 1.2, 1.15, 1.25, 'paper', ch=0.0)
    # the blade: a curved mouldboard (lofted), its wings, push arms and rams
    prof = [(-0.35, 0.0), (-0.42, 0.25), (-0.4, 0.55), (-0.28, 0.82), (-0.12, 0.92), (-0.06, 0.92), (-0.25, 0.8), (-0.33, 0.55), (-0.34, 0.25), (-0.27, 0.02)]
    N.loft_x(k, [(-2.0, [(y - 3.2, z + 0.08) for y, z in prof]), (2.0, [(y - 3.2, z + 0.08) for y, z in prof])], lambda i, j: 'cladR' if j < 5 else 'steelD')
    Q.bar(k, -2.0, 2.0, -3.62, -3.52, 0.02, 0.12, 'steel', ch=0.01, ink=True)
    for s in (-1, 1):
        k.tube([(s * 0.6, -2.3, 0.55), (s * 0.7, -3.0, 0.5)], 0.07, 'steelD', seg=8)
        k.tube([(s * 0.3, -2.3, 0.9), (s * 0.3, -2.95, 0.75)], 0.045, 'galv', seg=8)
    # the tiller arm, the tiller and the comb finisher behind
    Q.bar(k, -0.35, 0.35, 2.0, 2.9, 0.55, 0.8, 'steelD', ch=0.03, ink=True)
    k.cylr(-1.8, 3.15, 0.38, 0.36, 3.6, 'cladR', seg=14, rot=(0, 90, 0))
    k.prism([(2.8, 0.6), (3.55, 0.6), (3.55, 0.95), (3.1, 1.0), (2.8, 0.85)], -1.85, 1.85, 'cladR')
    Q.bar(k, -1.9, 1.9, 3.48, 3.62, 0.02, 0.4, 'rubber', ch=0.02, ink=True)
    for i in range(14):
        x = -1.8 + i * 0.27
        k.rb(x, x + 0.04, 3.62, 3.65, 0.03, 0.38, 'signK', ch=0.0, ink=False)
    for s in (-1, 1):
        Q.bar(k, s * 1.85 - 0.06, s * 1.85 + 0.06, 2.7, 3.6, 0.2, 0.75, 'steelD', ch=0.01, ink=True)
    k.col(-1.7, 1.7, -2.4, 2.2, 0.0, 2.9)
    k.col(-2.0, 2.0, -3.65, -2.4, 0.0, 1.0)
    k.col(-1.9, 1.9, 2.2, 3.65, 0.0, 1.0)
    k.finish('Snowcat', ao=ao)


def snowmobiles(k, ao):
    """Snowmobile_A / B [2, 3]: a sled facing -Y: two steerable skis on spindles, the hood and nose (lofted), the
    windshield, handlebars with grips and mirrors, the seat, the track tunnel and the rubber track with its lugs,
    the rear bumper, a jerry can on the rack (B)"""
    for name, body, trim, seed in (('Snowmobile_A', 'cladR', 'signK', 3102),):
        k.begin()
        rnd = random.Random(seed)
        for s in (-1, 1):
            x = s * 0.5
            k.prism([(-1.45, 0.05), (-1.3, 0.0), (-0.3, 0.0), (-0.25, 0.04), (-1.25, 0.05), (-1.5, 0.22), (-1.55, 0.2)], x - 0.07, x + 0.07, 'signK')
            k.tube([(x, -0.75, 0.05), (x * 0.7, -0.8, 0.45)], 0.03, 'steelD', seg=6)
            k.tube([(x * 0.7, -0.8, 0.45), (x * 0.3, -0.5, 0.5)], 0.02, 'steelD', seg=5, ink=False)
        N.loft_x(k, [(xx, [(-1.2, 0.35), (-0.4, 0.3), (-0.2, 0.75), (-0.75, 0.82), (-1.15, 0.62)]) for xx in (-0.4, 0.4)], lambda i, j: body if j != 3 else trim)
        Q.bar(k, -0.38, 0.38, -0.4, 1.0, 0.25, 0.55, body, ch=0.04, ink=True)
        k.prism([(-0.25, 0.75), (-0.2, 0.75), (-0.02, 1.15), (-0.08, 1.18)], -0.32, 0.32, 'glassW')
        k.tube([(-0.38, -0.12, 0.95), (0.38, -0.12, 0.95)], 0.018, 'steelD', seg=6)
        for s in (-1, 1):
            k.cylr(s * 0.38, -0.12, 0.95, 0.025, 0.12, 'rubber', seg=6, rot=(0, 90 * s, 0), ink=False)
            k.tube([(s * 0.3, -0.12, 0.95), (s * 0.38, -0.18, 1.1)], 0.008, 'steelD', seg=4, ink=False)
            Q.bar(k, *sorted((s * 0.36, s * 0.46)), -0.2, -0.17, 1.08, 1.16, 'signK', ch=0.006)
        Q.bar(k, -0.3, 0.3, 0.0, 1.05, 0.55, 0.7, 'signK', ch=0.05, ink=True)
        # the track under the tunnel
        prof = [(0.05, 0.05), (1.25, 0.05), (1.4, 0.2), (1.25, 0.3), (0.05, 0.3), (-0.08, 0.17)]
        N.loft_x(k, [(-0.27, prof), (0.27, prof)], 'rubber')
        for i in range(8):
            y = 0.05 + i * 0.16
            Q.bar(k, -0.26, 0.26, y, y + 0.04, 0.02, 0.06, 'steelD', ch=0.006)
        k.tube([(-0.35, 1.3, 0.45), (-0.35, 1.45, 0.45), (0.35, 1.45, 0.45), (0.35, 1.3, 0.45)], 0.02, 'steel', seg=5, ink=False)
        for s in (-1, 1):
            Q.bar(k, *sorted((s * 0.38, s * 0.385)), -0.3, 0.9, 0.38, 0.46, trim, ch=0.0)
        if seed % 2 == 0:
            Q.bar(k, -0.12, 0.12, 0.75, 1.0, 0.74, 1.05, 'cabG', ch=0.02, ink=True)
            Q.bar(k, -0.04, 0.04, 0.8, 0.95, 1.05, 1.1, 'signK', ch=0.01)
        Q.snow_box(k, rnd, -0.3, 0.3, 0.05, 0.6, 0.74, 0.04, SNOW, over=0.01, droop=0.0)
        k.col(-0.55, 0.55, -1.5, 1.45, 0.0, 1.0)
        k.finish(name, ao=ao)


# ================================================================ snowmaking
def snow_gun(k, ao):
    """SnowGun [2, 2]: a fan snow gun: the fan barrel (a lathed shroud with a nozzle ring and its spray heads) tilted
    up on a yoke, the turret on a sled with skids, the control box, the hose and the cable to the hydrant beside it"""
    k.begin()
    rnd = random.Random(3201)
    for s in (-1, 1):
        k.prism([(-0.85, 0.06), (-0.9, 0.14), (0.85, 0.14), (0.9, 0.06), (0.8, 0.0), (-0.8, 0.0)], s * 0.45 - 0.05, s * 0.45 + 0.05, 'steelD')
    for y in (-0.6, 0.6):
        Q.bar(k, -0.49, 0.49, y - 0.05, y + 0.05, 0.12, 0.2, 'steelD', ch=0.01, ink=True)
    k.cylr(0.0, 0.0, 0.2, 0.12, 0.9, 'hazY', seg=10, ch=0.01)
    k.cylr(0.0, 0.0, 1.05, 0.22, 0.12, 'steelD', seg=12, ch=0.01)
    for s in (-1, 1):
        Q.bar(k, s * 0.5 - 0.04, s * 0.5 + 0.04, -0.1, 0.1, 1.1, 1.75, 'hazY', ch=0.01, ink=True)
    k.push(0.0, 0.0, 0, z=1.7)
    old = k.m.parent
    k.m.parent = old @ Matrix.Rotation(math.radians(-25), 4, 'X')
    k.lathe([(0.48, -0.75), (0.52, -0.7), (0.5, 0.4), (0.55, 0.5), (0.5, 0.55), (0.42, 0.55)], 'hazY', seg=14, x=0.0, y=0.0, z=0.0, rot=(-90, 0, 0), caps=False)
    k.lathe([(0.0, -0.6), (0.15, -0.55), (0.18, -0.3), (0.0, -0.2)], 'steelD', seg=10, rot=(-90, 0, 0))
    X.ring(k, 0.0, 0.62, 0.0, 0.5, 0.035, 'steel', seg=18, tseg=4, rot=(90, 0, 0))
    for i in range(12):
        a = i / 12 * 2 * math.pi
        k.cylr(math.cos(a) * 0.5, 0.66, math.sin(a) * 0.5, 0.025, 0.06, 'galv', seg=6, rot=(-90, 0, 0), ink=False)
    for i in range(5):
        Q.bar(k, -0.46, 0.46, -0.72, -0.7, -0.45 + i * 0.22, -0.43 + i * 0.22, 'steelD', ch=0.0)
    Q.bar(k, -0.52, 0.52, -0.08, 0.08, -0.06, 0.06, 'steelD', ch=0.01, ink=True)
    k.m.parent = old
    k.pop()
    Q.bar(k, 0.35, 0.7, -0.45, -0.15, 0.25, 0.75, 'paper', ch=0.02, ink=True)
    Q.bar(k, 0.4, 0.65, -0.457, -0.45 + EMB, 0.5, 0.68, 'glassD', ch=0.004)
    # the hydrant beside it, the hose and the cable lying in loops on the snow
    k.lathe([(0.0, 0.0), (0.14, 0.0), (0.12, 0.1), (0.1, 1.0), (0.13, 1.05), (0.0, 1.12)], 'cladR', seg=10, x=-0.75, y=0.65)
    k.cylr(-0.75, 0.55, 0.8, 0.05, 0.12, 'steelD', seg=8, rot=(90, 0, 0), ink=False)
    k.tube([(-0.75, 0.48, 0.8), (-0.6, 0.2, 0.06), (-0.2, 0.0, 0.06), (0.0, -0.1, 0.25), (0.0, 0.0, 0.5)], 0.035, 'signK', seg=6)
    k.tube([(0.5, -0.3, 0.3), (0.85, -0.55, 0.05), (0.75, -0.85, 0.04), (0.3, -0.8, 0.04)], 0.02, 'rubber', seg=5, ink=False)
    Q.drift(k, rnd, 0.0, 0.0, 0.85, 0.75, 0.12, SNOW3, crest=0.2)
    k.col(-0.6, 0.6, -0.6, 0.6, 0.0, 1.8)
    k.finish('SnowGun', ao=ao)


# ================================================================ around the base
def ski(k, x, y, z0, L, c, lean=0.0, w=0.075):
    """one ski standing on its tail: the base, the curled tip, the binding and the brake"""
    a = math.radians(lean)
    ca, sa = math.cos(a), math.sin(a)

    def P(u, v):    # u along the ski (up), v across its thickness (toward +y)
        return (y + v * ca - u * sa, z0 + u * ca + v * sa)
    Q.side_bar(k, [P(0.0, -0.01), P(L - 0.12, -0.01), P(L - 0.03, -0.035), P(L, -0.06), P(L - 0.005, -0.075), P(L - 0.06, -0.03), P(L - 0.14, 0.01),
                   P(0.02, 0.01)], x - w / 2, x + w / 2, c, ink=True)
    Q.side_bar(k, [P(L * 0.36, -0.015), P(L * 0.5, -0.015), P(L * 0.49, -0.06), P(L * 0.37, -0.06)], x - w * 0.4, x + w * 0.4, 'signK')


def ski_rack(k, ao):
    """SkiRack_A / B [3, 1]: a timber rack of two posts and two notched rails with pairs of skis standing in it (each
    pair its own colour), poles hooked on the end, a snowboard leaning (B)"""
    cols = ('cladR', 'cabB', 'paper', 'hazY', 'cabG', 'signK', 'netO')
    for v, name in enumerate(('SkiRack_A',)):
        k.begin()
        rnd = random.Random(3301 + v)
        for x in (-1.35, 1.35):
            Q.log(k, (x, 0.0, -0.05), (x, 0.0, 1.35), 0.07, 'wood', 'logE')
        for z in (0.55, 1.2):
            Q.bar(k, -1.42, 1.42, -0.06, 0.06, z, z + 0.09, 'woodD', ch=0.012, ink=True)
        n = 6 - v
        for i in range(n):
            x = -1.1 + i * 2.2 / max(1, n - 1)
            c = cols[(i * 3 + v) % len(cols)]
            L = rnd.uniform(1.55, 1.8)
            for dx in (-0.045, 0.045):
                ski(k, x + dx, -0.12, 0.0, L, c, lean=-8)
        for j in range(2):
            x = 1.45 + j * 0.13
            k.tube([(x, -0.05, 0.02), (x, -0.05 - 0.15, 1.3)], 0.01, 'steel', seg=4, ink=False)
            k.cylr(x, -0.07, 0.15, 0.05, 0.015, 'signK', seg=8, ink=False)
        if v == 1:
            k.rbr(1.0, -0.25, 0.75, 0.28, 0.025, 1.5, 'netO', rot=(-12, 0, 8), ch=0.01)
            k.rbr(1.0, -0.27, 0.95, 0.24, 0.03, 0.18, 'signK', rot=(-12, 0, 8), ch=0.005, ink=False)
        Q.snow_box(k, rnd, -1.42, 1.42, -0.06, 0.06, 1.29, 0.04, SNOW, over=0.01, droop=0.0, n=4)
        Q.drift(k, rnd, 0.0, 0.25, 1.5, 0.35, 0.15, SNOW3, crest=0.2)
        k.col(-1.5, 1.5, -0.3, 0.2, 0.0, 1.35)
        k.finish(name, ao=ao)


def tables(k, ao):
    """Table_A / B [2, 2]: a timber picnic table with its two benches (A-frame legs, boards, cross braces), snow
    pillowed on the top and benches; B carries a mug and a tray, its parasol folded in the middle"""
    for v, name in enumerate(('Table_A', 'Table_B')):
        k.begin()
        rnd = random.Random(3401 + v)
        for i in range(5):
            y = -0.4 + i * 0.2
            Q.bar(k, -0.9, 0.9, y - 0.09, y + 0.09, 0.72, 0.77, 'wood' if i % 2 else 'woodL', ch=0.008, ink=True)
        for yb in (-0.75, 0.75):
            Q.bar(k, -0.9, 0.9, yb - 0.13, yb + 0.13, 0.42, 0.47, 'woodL', ch=0.008, ink=True)
        for s in (-1, 1):
            x = s * 0.6
            k.tube([(x, -0.85, 0.0), (x, 0.0, 0.72)], 0.04, 'woodD', seg=6)
            k.tube([(x, 0.85, 0.0), (x, 0.0, 0.72)], 0.04, 'woodD', seg=6)
            Q.bar(k, x - 0.04, x + 0.04, -0.9, 0.9, 0.36, 0.415, 'woodD', ch=0.008, ink=True)
        k.tube([(-0.6, 0.0, 0.4), (0.6, 0.0, 0.7)], 0.025, 'woodD', seg=5, ink=False)
        Q.snow_box(k, rnd, -0.85, 0.85, -0.45, 0.45, 0.77, 0.06, SNOW, over=0.02, droop=0.0, n=4)
        for yb in (-0.75, 0.75) if v == 0 else (0.75,):
            Q.snow_box(k, rnd, -0.85, 0.85, yb - 0.12, yb + 0.12, 0.47, 0.05, SNOW, over=0.015, droop=0.0, n=3)
        if v == 1:
            k.cylr(0.0, 0.0, 0.0, 0.04, 2.3, 'woodD', seg=8)
            k.lathe([(0.04, 1.2), (0.17, 1.5), (0.21, 2.1), (0.05, 2.4), (0.0, 2.45)], 'cabG', seg=8, rib=(8, 0.25))
            k.lathe([(0.0, 0.0), (0.05, 0.0), (0.055, 0.1), (0.0, 0.1)], 'paper', seg=10, x=0.4, y=-0.25, z=0.84)
            k.tube([(0.455, -0.25, 0.86), (0.5, -0.25, 0.9), (0.455, -0.25, 0.92)], 0.008, 'paper', seg=4, ink=False)
            Q.bar(k, -0.5, -0.1, -0.35, -0.05, 0.84, 0.86, 'cladR', ch=0.004)
        k.col(-0.95, 0.95, -0.9, 0.9, 0.0, 0.8)
        k.finish(name, ao=ao)


def fire_pit(k, ao):
    """FirePit [3, 3]: a ring of granite blocks round cold charred logs and ash, three Adirondack chairs facing it,
    a log basket, the snow trodden round it"""
    k.begin()
    rnd = random.Random(3501)
    for i in range(9):
        a = i / 9 * 2 * math.pi
        N.rock(k, rnd, (math.cos(a) * 0.55, math.sin(a) * 0.55, 0.0), 0.15, 0.12, 0.2, ('rockL', 'rockG', 'rockS'), n=6, top=3, ink=i % 3 == 0)
    k.cylr(0.0, 0.0, 0.0, 0.42, 0.05, 'rockS', seg=12, ink=False)
    for i in range(4):
        a = i / 4 * 2 * math.pi + 0.4
        Q.log(k, (math.cos(a) * 0.35, math.sin(a) * 0.35, 0.08), (math.cos(a + 3.0) * 0.1, math.sin(a + 3.0) * 0.1, 0.22), 0.06, 'barkD', 'rockS')
    for i, a in enumerate((0.5, 2.9)):
        cx, cy = math.cos(a) * 1.15, math.sin(a) * 1.15
        k.push(cx, cy, math.degrees(a) + 90)
        for j in range(5):
            xx = -0.32 + j * 0.16
            Q.side_bar(k, [(0.12, 0.38), (0.15, 0.39), (0.45, 1.08 + 0.04 * (2 - abs(j - 2))), (0.42, 1.1 + 0.04 * (2 - abs(j - 2)))], xx - 0.06, xx + 0.06, 'cladR' if i == 1 else 'woodL', ink=True)
        for j in range(4):
            Q.bar(k, -0.3, 0.3, -0.2 + j * 0.13 - 0.05, -0.2 + j * 0.13 + 0.05, 0.36 - j * 0.02, 0.39 - j * 0.02, 'cladR' if i == 1 else 'woodL', ch=0.006, ink=True)
        for s in (-1, 1):
            Q.bar(k, s * 0.36 - 0.05, s * 0.36 + 0.05, -0.32, 0.15, 0.55, 0.59, 'woodD', ch=0.01, ink=True)
            Q.bar(k, s * 0.36 - 0.03, s * 0.36 + 0.03, -0.3, -0.24, 0.0, 0.55, 'woodD', ch=0.008)
            Q.bar(k, s * 0.36 - 0.03, s * 0.36 + 0.03, 0.1, 0.16, 0.0, 0.45, 'woodD', ch=0.008)
        Q.snow_box(k, rnd, -0.28, 0.28, -0.2, 0.15, 0.39, 0.035, SNOW, over=0.01, droop=0.0)
        k.pop()
    k.push(1.2, -0.9, 20)
    Q.bar(k, -0.25, 0.25, -0.18, 0.18, 0.0, 0.05, 'steelD', ch=0.01, ink=True)
    for (x, y) in ((-0.22, -0.15), (0.22, -0.15), (-0.22, 0.15), (0.22, 0.15)):
        k.tube([(x, y, 0.0), (x * 1.1, y * 1.1, 0.4)], 0.01, 'steelD', seg=4, ink=False)
    for j in range(3):
        Q.log(k, (-0.22, -0.12 + j * 0.08, 0.08 + (j % 2) * 0.1), (0.22, -0.12 + j * 0.06, 0.08 + (j % 2) * 0.1), 0.05, 'bark', 'logE')
    k.pop()
    Q.drift(k, rnd, 0.0, 1.4, 1.4, 0.2, 0.18, SNOW3, crest=0.2)
    k.col(-1.4, 1.4, -1.4, 1.4, 0.0, 0.5)
    k.finish('FirePit', ao=ao)


def lamp(k, ao):
    """Lamp [1, 1]: a squared larch post on a stone foot with an iron bracket and a lantern (plain glass: unlit by day),
    a snow cap on the lantern"""
    k.begin()
    rnd = random.Random(3601)
    Q.bar(k, -0.2, 0.2, -0.2, 0.2, -0.05, 0.25, 'stoneD', ch=0.04, ink=True)
    Q.bar(k, -0.08, 0.08, -0.08, 0.08, 0.25, 3.3, 'woodD', ch=0.02, ink=True)
    k.lathe([(0.0, 0.0), (0.12, 0.0), (0.06, 0.12), (0.0, 0.14)], 'woodD', seg=4, x=0.0, y=0.0, z=3.3, a0=math.pi / 4)
    k.tube([(0.0, -0.08, 3.0), (0.0, -0.5, 3.0), (0.0, -0.55, 2.95)], 0.02, 'steelD', seg=6)
    k.tube([(0.0, -0.08, 2.7), (0.0, -0.35, 2.98)], 0.015, 'steelD', seg=5, ink=False)
    Q.lantern(k, 0.0, -0.55, 2.38, 'steelD', 'glassW', s=1.9)
    Q.snow_pillow(k, rnd, [(math.cos(a) * 0.1, -0.55 + math.sin(a) * 0.1) for a in (0.0, 1.6, 3.1, 4.7)], 2.38 + 0.53, 0.05, SNOW, over=0.01)
    k.col(-0.15, 0.15, -0.15, 0.15, 0.0, 2.6)
    k.finish('Lamp', ao=ao)


def signpost(k, ao):
    """Signpost [1, 1]: a log post with four arrow boards (the runs and lifts, each with its difficulty marker),
    a little roof"""
    k.begin()
    rnd = random.Random(3701)
    Q.log(k, (0.0, 0.0, -0.05), (0.0, 0.0, 2.75), 0.08, 'wood', 'logE')
    boards = (('GIPFEL  LIFT 3', 'red', 1, 0), ('ALMWEG', 'green', -1, 90), ('NORDHANG', 'black', 1, 200))
    for i, (word, mk, d, yaw) in enumerate(boards):
        z = 2.3 - i * 0.3
        k.push(0, 0, yaw)
        pts = Q.arrow_pts(0.0, 0.0, 1.0, 0.22, d)
        pts = [(px * 0.95 + d * 0.5, pz) for px, pz in pts]
        poly = [(p[0], p[1] * 0.85) for p in pts]
        old = k.m.parent
        k.m.parent = old @ Matrix.Translation((0, 0, z))
        N.slab_poly(k, [(px, pz) for px, pz in [(d * 0.08, -0.11), (d * 0.75, -0.11), (d * 0.95, 0.0), (d * 0.75, 0.11), (d * 0.08, 0.11)]], -0.09, 'paper', t=0.035, face=-1)
        Q.piste_marker(k, d * 0.2, 0.0, -0.13, 0.14, mk)
        k.text(word, 0.09, d * 0.52, -0.128, -0.045, 'signK', face='y-', font='display', maxw=0.48)
        k.m.parent = old
        k.pop()
    k.prism([(-0.28, 2.75), (0.28, 2.75), (0.0, 2.98)], -0.3, 0.3, 'woodS')
    Q.snow_pillow(k, rnd, [(-0.32, -0.3), (0.32, -0.3), (0.32, 0.3), (-0.32, 0.3)], 2.88, 0.08, SNOW, over=0.02, droop=0.1)
    k.col(-0.12, 0.12, -0.12, 0.12, 0.0, 2.4)
    k.finish('Signpost', ao=ao)


def fences(k, ao):
    """Fence_A / B (1 m run modules): a slatted timber snow fence (posts every 2 m, two rails, spaced slats), a drift
    building against it; Net_A: orange safety netting on poles with its guy ropes and padding"""
    for v, name in enumerate(('Fence_A', 'Fence_B')):
        k.begin()
        rnd = random.Random(3801 + v)
        if v == 0:
            Q.log(k, (-0.5, 0.0, -0.1), (-0.5, 0.0, 1.55), 0.06, 'woodD', 'logE')
        for z in (0.3, 1.15):
            Q.bar(k, -0.5, 0.5, 0.06, 0.12, z, z + 0.08, 'woodD', ch=0.01, ink=True)
        for i in range(5):
            x = -0.4 + i * 0.2
            h = 1.45 + (0.05 if (i + v) % 2 else 0.0)
            Q.bar(k, x - 0.05, x + 0.05, 0.0, 0.03, 0.08, h, 'wood' if i % 2 else 'woodL', ch=0.008)
        Q.drift(k, rnd, 0.0, 0.35 if v == 0 else -0.3, 0.46, 0.35, 0.45 if v == 0 else 0.3, SNOW3, crest=0.5)
        k.col(-0.5, 0.5, -0.08, 0.15, 0.0, 1.5)
        k.finish(name, ao=ao)
    for v, name in enumerate(('Net_A', 'Net_B')):
        k.begin()
        rnd = random.Random(3811 + v)
        if v == 0:
            k.cylr(-0.5, 0.0, -0.1, 0.03, 2.1, 'signK', seg=8)
            k.cylr(-0.5, 0.0, 0.0, 0.12, 0.9, 'cladR', seg=10, ch=0.02)
            k.tube([(-0.5, 0.0, 1.9), (-0.5, 0.9, 0.02)], 0.006, 'rope', seg=3, ink=False)
        for i in range(6):
            z = 0.25 + i * 0.3
            k.tube([(-0.5, -0.04, z + 0.02 * math.sin(i)), (0.5, -0.04, z - 0.03)], 0.006, 'netO', seg=3, ink=False)
        for i in range(6):
            x = -0.45 + i * 0.18
            k.tube([(x, -0.03, 0.2), (x, -0.03, 1.85)], 0.006, 'netO', seg=3, ink=False)
        k.tube([(-0.5, -0.03, 1.95), (0.5, -0.03, 1.9)], 0.01, 'rope', seg=4, ink=False)
        Q.drift(k, rnd, 0.0, 0.2, 0.45, 0.25, 0.2 + 0.08 * v, SNOW3, crest=0.4)
        k.col(-0.5, 0.5, -0.08, 0.08, 0.0, 1.9)
        k.finish(name, ao=ao)


def logs(k, ao):
    """Logs [2, 1]: a firewood stack of split logs between end posts under a slanted board roof with snow on it"""
    k.begin()
    rnd = random.Random(3901)
    for x in (-0.9, 0.9):
        Q.bar(k, x - 0.05, x + 0.05, -0.3, 0.3, 0.0, 1.4, 'woodD', ch=0.01, ink=True)
    Q.bar(k, -0.94, 0.94, -0.28, 0.28, 0.0, 0.08, 'woodD', ch=0.01, ink=True)
    for row in range(4):
        for i in range(5):
            x = -0.74 + i * 0.34 + (0.17 if row % 2 else 0.0)
            if x > 0.82:
                continue
            r = rnd.uniform(0.08, 0.11)
            Q.log(k, (x, -0.28, 0.16 + row * 0.2), (x, 0.28, 0.16 + row * 0.2), r, 'bark' if i % 3 else 'barkD', 'logE', ink=False)
    k.prism([(-0.42, 1.38), (0.42, 1.5), (0.42, 1.55), (-0.42, 1.43)], -1.05, 1.05, 'woodS')
    Q.snow_pillow(k, rnd, [(-1.05, -0.42), (1.05, -0.42), (1.05, 0.42), (-1.05, 0.42)], 1.5, 0.12, SNOW, over=0.03, droop=0.06)
    k.col(-1.0, 1.0, -0.32, 0.32, 0.0, 1.5)
    k.finish('Logs', ao=ao)


def fuel_tank(k, ao):
    """FuelTank [4, 2]: a horizontal diesel tank on two saddles inside a bunded steel tray, the dispenser pump and its
    hose on a reel, the ladder and manway, the hazard placards"""
    k.begin()
    rnd = random.Random(4001)
    Q.bar(k, -1.9, 1.9, -0.85, 0.85, 0.0, 0.35, 'steelD', ch=0.02, ink=True)
    Q.bar(k, -1.8, 1.8, -0.75, 0.75, 0.3, 0.36, 'steel', ch=0.004)
    for x in (-1.0, 1.0):
        k.prism([(-0.6, 0.35), (0.6, 0.35), (0.6, 0.8), (0.3, 0.75), (-0.3, 0.75), (-0.6, 0.8)], x - 0.08, x + 0.08, 'steelD')
    k.lathe([(0.0, -1.55), (0.42, -1.6), (0.62, -1.5), (0.66, -1.35), (0.66, 1.35), (0.62, 1.5), (0.42, 1.6), (0.0, 1.55)], 'cabG', seg=16, x=0.0, y=0.0, z=1.32,
            rot=(0, 90, 0))
    for x in (-0.8, 0.8):
        X.ring(k, x, 0.0, 1.32, 0.665, 0.02, 'pineD', seg=16, tseg=4, rot=(0, 90, 0))
    k.cylr(0.4, 0.0, 1.95, 0.22, 0.12, 'steelD', seg=12, ch=0.01)
    k.cylr(-0.6, 0.0, 1.95, 0.05, 0.25, 'steelD', seg=8)
    k.text('DIESEL', 0.22, 0.6, -0.68, 1.2, 'paper', face='y-', font='display', maxw=1.0)
    # the dispenser and hose reel
    Q.bar(k, 1.45, 1.85, -0.75, -0.45, 0.36, 1.4, 'paper', ch=0.02, ink=True)
    Q.bar(k, 1.5, 1.8, -0.757, -0.75 + EMB, 1.0, 1.25, 'glassD', ch=0.004)
    k.cylr(1.65, -0.82, 0.8, 0.18, 0.12, 'signK', seg=14, rot=(90, 0, 0))
    k.tube([(1.65, -0.82, 0.62), (1.5, -0.95, 0.5), (1.45, -0.95, 0.9)], 0.018, 'rubber', seg=5, ink=False)
    N.ladder(k, -1.75, -0.35, 0.36, 2.0, 0.4, 'steel', rungs=5, r=0.02)
    Q.snow_pillow(k, rnd, [(-1.4, -0.45), (1.4, -0.45), (1.4, 0.45), (-1.4, 0.45)], 1.92, 0.08, SNOW, over=0.0, droop=0.0)
    k.col(-1.95, 1.95, -0.9, 0.9, 0.0, 2.0)
    k.finish('FuelTank', ao=ao)


def drums(k, ao):
    """Drums [2, 2]: oil and antifreeze drums on a pallet and beside it (one lying), snow on their tops"""
    k.begin()
    rnd = random.Random(4101)
    Q.bar(k, -0.6, 0.6, -0.6, 0.6, 0.0, 0.14, 'woodL', ch=0.01, ink=True)
    for (x, y, c) in ((-0.3, -0.28, 'cabB'), (0.3, -0.3, 'cladR'), (0.0, 0.3, 'hazY')):
        Q.drum(k, x, y, 0.28, 0.88, c, 'steelD', z=0.14, label='paper', seg=10)
        Q.snow_pillow(k, rnd, [(x + math.cos(a) * 0.2, y + math.sin(a) * 0.2) for a in (0.0, 1.6, 3.1, 4.7)], 1.02, 0.05, SNOW, over=0.02, droop=0.0)
    k.col(-0.65, 0.65, -0.65, 0.65, 0.0, 1.05)
    k.finish('Drums', ao=ao)


def pallets(k, ao):
    """Pallets [2, 2]: a pallet of rolled safety netting and bundled piste poles strapped down, a tarp over half"""
    k.begin()
    rnd = random.Random(4201)
    for i in range(3):
        Q.bar(k, -0.8, 0.8, -0.55 + i * 0.5, -0.45 + i * 0.5, 0.0, 0.1, 'woodD', ch=0.01, ink=True)
    for i in range(7):
        Q.bar(k, -0.8 + i * 0.255, -0.68 + i * 0.255, -0.6, 0.6, 0.1, 0.14, 'woodL', ch=0.006, ink=True)
    for (x, z) in ((-0.4, 0.38), (0.15, 0.38), (-0.12, 0.8)):
        k.cylr(x - 0.0, -0.55, z, 0.24, 1.1, 'netO', seg=10, rot=(-90, 0, 0), ch=0.02)
        X.ring(k, x, 0.0, z, 0.245, 0.012, 'signK', seg=10, tseg=3, rot=(90, 0, 0))
    for i in range(6):
        a = i / 6 * 2 * math.pi
        k.cylr(0.55 + math.cos(a) * 0.08, -0.6, 0.3 + math.sin(a) * 0.08, 0.018, 1.2, 'netO' if i % 2 else 'signK', seg=6, rot=(-90, 0, 0), ink=False)
    X.ring(k, 0.55, 0.0, 0.3, 0.11, 0.012, 'steelD', seg=10, tseg=3, rot=(90, 0, 0))
    Q.snow_pillow(k, rnd, [(-0.4, -0.5), (0.3, -0.5), (0.3, 0.5), (-0.4, 0.5)], 1.04, 0.08, SNOW, over=0.02, droop=0.05)
    k.col(-0.85, 0.85, -0.65, 0.65, 0.0, 1.1)
    k.finish('Pallets', ao=ao)


def sled(k, ao):
    """Sled [2, 1]: the ski patrol's rescue sled (akja): a red fibreglass hull (lofted), the handles, a strapped
    stretcher pad and the cover rolled at the foot"""
    k.begin()
    rnd = random.Random(4301)
    st = []
    for i, x in enumerate((-0.95, -0.7, 0.0, 0.7, 0.95)):
        lift = 0.18 if abs(x) > 0.9 else (0.05 if abs(x) > 0.6 else 0.0)
        w = 0.3 if abs(x) > 0.9 else 0.38
        st.append((x, [(-w, lift + 0.3), (-w * 0.95, lift + 0.05), (0.0, lift), (w * 0.95, lift + 0.05), (w, lift + 0.3), (w * 0.8, lift + 0.3), (0.0, lift + 0.06), (-w * 0.8, lift + 0.3)]))
    N.loft_x(k, st, lambda i, j: 'cladR' if j < 5 else 'cladRD')
    Q.bar(k, -0.6, 0.6, -0.25, 0.25, 0.06, 0.16, 'fabB', ch=0.04)
    for x in (-0.3, 0.3):
        Q.bar(k, x - 0.03, x + 0.03, -0.34, 0.34, 0.16, 0.18, 'signK', ch=0.004)
    for s in (-1, 1):
        k.tube([(s * 0.95, -0.2, 0.42), (s * 1.3, -0.15, 0.55)], 0.02, 'steelD', seg=5)
        k.tube([(s * 0.95, 0.2, 0.42), (s * 1.3, 0.15, 0.55)], 0.02, 'steelD', seg=5)
        k.tube([(s * 1.3, -0.15, 0.55), (s * 1.3, 0.15, 0.55)], 0.022, 'rubber', seg=5, ink=False)
    k.cylr(0.65, -0.28, 0.25, 0.09, 0.56, 'cabB', seg=10, rot=(-90, 0, 0))
    k.col(-1.0, 1.0, -0.4, 0.4, 0.0, 0.45)
    k.finish('Sled', ao=ao)


# ================================================================ snow shapes and the piste floor
def snow_shapes(k, ao):
    """Drift_A / B [3, 2]: wind drifts with a crest and a little cornice (a buried post in B); SnowPile [3, 3]: a plowed
    pile, its faces cut by the blade, grit streaks, a shovel stuck in its top"""
    for v, name in enumerate(('Drift_A', 'Drift_B')):
        k.begin()
        rnd = random.Random(4401 + v)
        Q.drift(k, rnd, 0.0, 0.0, 1.45, 0.95, 0.75 + 0.15 * v, SNOW3, crest=0.3)
        Q.drift(k, rnd, 0.6 - 1.2 * v, 0.45, 0.7, 0.45, 0.4, SNOW3, crest=0.3)
        if v == 1:
            Q.banded_pole(k, -0.4, 0.4, 0.3, 1.5, 0.03, ('signK', 'netO'), 4)
        k.col(-1.2, 1.2, -0.6, 0.6, 0.0, 0.6)
        k.finish(name, ao=ao)
    k.begin()
    rnd = random.Random(4411)
    P = []
    for i in range(12):
        a = i / 12 * 2 * math.pi
        r = rnd.uniform(1.2, 1.45)
        P.append((math.cos(a) * r, math.sin(a) * r * 0.95, -0.05))
        P.append((math.cos(a + 0.2) * r * 0.65, math.sin(a + 0.2) * r * 0.6, 0.9 * rnd.uniform(0.8, 1.1)))
    for i in range(5):
        a = i / 5 * 2 * math.pi
        P.append((math.cos(a) * 0.35, math.sin(a) * 0.3, 1.55 * rnd.uniform(0.9, 1.05)))
    k.hullp(P, lambda f: 'snow' if f.normal.z > 0.6 else ('snowT' if f.normal.y < -0.3 else 'snowB'))
    for i in range(5):
        a = rnd.uniform(0, 6.28)
        r = rnd.uniform(0.7, 1.0)
        N.rock(k, rnd, (math.cos(a) * r, math.sin(a) * r, rnd.uniform(0.3, 0.8)), 0.12, 0.1, 0.1, ('snowT', 'snowT', 'snowD'), n=6, top=3, ink=False)
    k.rbr(0.2, 0.1, 1.85, 0.05, 0.05, 1.0, 'woodD', rot=(10, 8, 0), ch=0.01)
    k.rbr(0.15, 0.08, 1.28, 0.26, 0.04, 0.34, 'cladR', rot=(10, 8, 0), ch=0.01)
    k.col(-1.1, 1.1, -1.1, 1.1, 0.0, 1.4)
    k.finish('SnowPile', ao=ao)


def piste_floor(k, ao):
    """Groom_A / B / C [2, 2] (no collision): the groomer's corduroy: a ribbed sheet of fine ridges running down the run
    (lit tops, shaded flanks), B crossed by a skier's curving pair of tracks, C with a groomer pass's edge berm and
    a boot track; Path_A / B [2, 2]: trodden snow, footprints and a sled's runners"""
    for v, name in enumerate(('Groom_A', 'Groom_B', 'Groom_C')):
        k.begin()
        rnd = random.Random(4501 + v)
        old = k.m.parent
        k.m.parent = old @ Matrix.Rotation(math.radians(90), 4, 'X')
        Q.corrugated(k, -1.0, 1.0, 0.004, -1.0, 1.0, 'snowG', pitch=0.14 + 0.01 * v, depth=0.018, face=1, c2='snowB', ink=False)
        k.m.parent = old
        if v == 1:
            for off in (-0.08, 0.08):
                pts = []
                for i in range(9):
                    t = i / 8
                    x = -1.0 + 2.0 * t
                    y = 0.45 * math.sin(t * math.pi * 1.2 + 0.3) + off
                    pts.append((x, y))
                k.m.parent = old @ Matrix.Translation((0, 0, 0.026))
                k.plate([(x, y - 0.035) for x, y in pts] + [(x, y + 0.035) for x, y in pts[::-1]], 0.0, 0.004, 'snowD', ink=False)
                k.m.parent = old
        if v == 2:
            k.m.parent = old @ Matrix.Translation((0, 0, 0.0))
            k.plate([(0.62, -1.0), (0.78, -1.0), (0.8, 1.0), (0.64, 1.0)], 0.0, 0.045, 'snow', ink=False)
            for i in range(7):
                y = -0.9 + i * 0.27
                x = -0.35 + (0.12 if i % 2 else 0.0)
                k.plate([(x + math.cos(a) * 0.06, y + math.sin(a) * 0.12) for a in [j / 8 * 6.283 for j in range(8)]], 0.022, 0.026, 'snowT', ink=False)
            k.m.parent = old
        k.finish(name)
    for v, name in enumerate(('Path_A',)):
        k.begin()
        rnd = random.Random(4601 + v)
        pts = [(math.cos(a) * rnd.uniform(0.85, 1.0) * 1.0, math.sin(a) * rnd.uniform(0.85, 1.0) * 1.0) for a in [j / 12 * 6.283 for j in range(12)]]
        pts = [(max(-0.99, min(0.99, x)), max(-0.99, min(0.99, y))) for x, y in pts]
        k.plate(pts, 0.0, 0.012, 'snowT', ink=False)
        for i in range(6):
            x, y = rnd.uniform(-0.75, 0.75), rnd.uniform(-0.75, 0.75)
            a = rnd.uniform(-0.4, 0.4) + (math.pi / 2 if v else 0.0)
            k.plate([(x + math.cos(a) * 0.13 * math.cos(b) - math.sin(a) * 0.055 * math.sin(b), y + math.sin(a) * 0.13 * math.cos(b) + math.cos(a) * 0.055 * math.sin(b))
                     for b in [j / 8 * 6.283 for j in range(8)]], 0.012, 0.016, 'snowD', ink=False)
        if v == 1:
            for off in (-0.22, 0.22):
                k.plate([(off - 0.025, -0.99), (off + 0.025, -0.99), (off + 0.025, 0.99), (off - 0.025, 0.99)], 0.012, 0.017, 'snowB', ink=False)
        k.finish(name)


def tracks(k, ao):
    """Tracks_A / B [4, 4] (no collision): off-piste powder crossed by a skier's linked turns (two grooves curving
    together, the spray of each turn), B a snowshoe trail and a sled's runners"""
    for v, name in enumerate(('Tracks_A',)):
        k.begin()
        rnd = random.Random(4701 + v)
        if v == 0:
            for off in (-0.09, 0.09):
                pts = []
                for i in range(13):
                    t = i / 12
                    pts.append((0.9 * math.sin(t * math.pi * 2.2 + 0.4) + off, -2.0 + 4.0 * t))
                k.plate([(x - 0.035, y) for x, y in pts] + [(x + 0.035, y) for x, y in pts[::-1]], 0.0, 0.008, 'snowD', ink=False)
            for i in range(3):
                t = (i + 0.3) / 2.6
                x, y = 0.9 * math.sin(t * math.pi * 2.2 + 0.4), -2.0 + 4.0 * t
                k.plate([(x + 0.25 + math.cos(a) * 0.22, y + math.sin(a) * 0.12) for a in [j / 7 * 6.283 for j in range(7)]], 0.0, 0.015, 'snowB', ink=False)
        else:
            for i in range(7):
                y = -1.8 + i * 0.56
                x = 0.3 * math.sin(y * 0.8) + (0.14 if i % 2 else -0.14)
                k.plate([(x + math.cos(a) * 0.09, y + math.sin(a) * 0.17) for a in [j / 8 * 6.283 for j in range(8)]], 0.0, 0.01, 'snowD', ink=False)
            for off in (-0.9, -0.55):
                k.plate([(off - 0.025 + 0.3 * math.sin(y * 0.5), y) for y in (-2.0, 0.0, 2.0)] + [(off + 0.025 + 0.3 * math.sin(y * 0.5), y) for y in (2.0, 0.0, -2.0)], 0.0, 0.008, 'snowB', ink=False)
        k.finish(name)


def build(k, ao):
    snowcat(k, ao)
    snowmobiles(k, ao)
    snow_gun(k, ao)
    ski_rack(k, ao)
    tables(k, ao)
    fire_pit(k, ao)
    lamp(k, ao)
    signpost(k, ao)
    fences(k, ao)
    logs(k, ao)
    fuel_tank(k, ao)
    drums(k, ao)
    pallets(k, ao)
    sled(k, ao)
    snow_shapes(k, ao)
    piste_floor(k, ao)
    tracks(k, ao)
