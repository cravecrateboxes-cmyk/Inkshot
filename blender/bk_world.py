"""kit-bigkitchen at toy scale (x6): the lights and the big things on the floor that make routes and cover.

Pendant: the kitchen's ceiling lights, a cherry enamel dome shade on its cord from the 18 m ceiling (shade 2.2 m
across, its rim at 13.2 m), the bulb and the shade's white inside glowing (lampW, emissive: the light volume lights
the floor under every one). Placed by the theme's env.ceiling (light: 'Pendant').
On the floor: Stool [4, 4] a kitchen stool, its seat 3.9 m up (people walk between its splayed legs, the legs and
rungs are cover); ChairDown [5, 4] a dining chair knocked over on its back, its legs in the air; Towel [4, 3] a
dropped tea towel in a crumpled heap (crouch cover); Pan [5, 3] a frying pan dropped upside down, its handle out;
Mop [9, 2] the mop fallen across the floor, its head in a puddle; Crumbs [3, 3] a broken biscuit and its crumbs (no
collision); RugBig [12, 7] the woven kitchen rug with its fringe (no collision)."""
import math
import random

import nm_kit as N


def pendant(k, ao):
    k.begin()
    k.cylr(0.0, 0.0, -0.32, 0.55, 0.32, 'enamel', seg=14, ch=0.03)                          # ceiling rose
    k.tube([(0.0, 0.0, -0.3), (0.0, 0.0, -3.1)], 0.045, 'black', seg=6, ink=False)          # the cord
    k.lathe([(0.12, 0.0), (0.16, -0.08), (0.16, -0.45), (0.12, -0.5)], 'chrome', seg=10, z=-3.0)  # lamp holder
    # the dome shade: cherry enamel outside, a white inside lit by the bulb (emissive), a rolled rim
    prof = [(0.18, 0.0), (0.45, -0.08), (0.78, -0.3), (0.98, -0.62), (1.08, -0.95), (1.12, -1.15), (1.14, -1.2)]
    k.lathe(prof, 'cherry', seg=20, z=-3.25, caps=False)
    k.lathe([(1.105, -1.17), (1.06, -0.95), (0.95, -0.64), (0.75, -0.33), (0.42, -0.1), (0.17, -0.03)], 'lampW', seg=20, z=-3.25, caps=False, ink=False)
    k.lathe([(1.13, -1.17), (1.17, -1.2), (1.13, -1.24), (1.1, -1.2)], 'cherryD', seg=20, z=-3.25, caps=False, ink=False)
    k.lathe([(0.0, -0.32), (0.22, -0.4), (0.28, -0.6), (0.2, -0.82), (0.0, -0.86)], 'lampW', seg=12, z=-3.25, ink=False)   # the bulb
    k.finish('Pendant', ao=False)


def stool(k, ao):
    """Stool [4, 4]: a wooden kitchen stool 4.3 m tall (a 72 cm stool): four splayed turned legs, two rings of rungs,
    a dished round seat; people pass between the legs, under the seat"""
    k.begin()
    S = 4.1
    legs = []
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        foot = (math.cos(a) * 1.55, math.sin(a) * 1.55)
        top = (math.cos(a) * 0.95, math.sin(a) * 0.95)
        legs.append((foot, top))
        k.tube([(foot[0], foot[1], 0.0), ((foot[0] + top[0]) / 2, (foot[1] + top[1]) / 2, S * 0.5), (top[0], top[1], S - 0.1)], 0.17, 'wood', seg=10, r1=0.13)
        k.cylr(foot[0], foot[1], -0.004, 0.2, 0.06, 'rubber', seg=10)
    for zr, t in ((1.3, 0.32), (2.6, 0.63)):
        for i in range(4):
            (fa, ta), (fb, tb) = legs[i], legs[(i + 1) % 4]
            pa = (fa[0] + (ta[0] - fa[0]) * t, fa[1] + (ta[1] - fa[1]) * t)
            pb = (fb[0] + (tb[0] - fb[0]) * t, fb[1] + (tb[1] - fb[1]) * t)
            k.tube([(pa[0], pa[1], zr), (pb[0], pb[1], zr)], 0.075, 'woodD', seg=8, ink=False)
    k.lathe([(0.0, S + 0.22), (1.1, S + 0.24), (1.32, S + 0.3), (1.38, S + 0.2), (1.32, S - 0.06), (1.1, S - 0.1), (0.0, S - 0.1)], 'butcher', seg=24)
    k.lathe([(0.9, S + 0.243), (1.0, S + 0.246), (1.08, S + 0.245)], 'butcherD', seg=24, ink=False, caps=False)
    for (foot, top) in legs:
        k.col(foot[0] - 0.25, foot[0] + 0.25, foot[1] - 0.25, foot[1] + 0.25, 0.0, 2.0)
        k.col(top[0] - 0.22, top[0] + 0.22, top[1] - 0.22, top[1] + 0.22, 2.0, S - 0.1)
    k.col(-1.3, 1.3, -1.3, 1.3, S - 0.1, S + 0.3)
    k.finish('Stool', ao=ao)


def chair_down(k, ao):
    """ChairDown [3, 6]: a dining chair (bk_room.chair) knocked over onto its back: the back and its spindles lie on
    the floor, the seat stands on edge, the legs point out at people's chest height"""
    from mathutils import Matrix
    k.begin()
    S = 2.7
    k.stack.append(k.m.parent)
    k.m.parent = k.m.parent @ Matrix.Translation((0.0, -2.75, 1.4)) @ Matrix.Rotation(math.radians(-90), 4, 'X')
    for (x, y) in ((-1.1, -1.1), (1.1, -1.1), (1.1, 1.1), (-1.1, 1.1)):
        k.lathe([(0.12, 0.0), (0.15, 0.3), (0.12, 0.6), (0.17, 1.0), (0.11, 1.4), (0.13, S - 0.15)], 'wood', seg=10, x=x, y=y)
    for (a, b) in (((-1.1, -1.1), (1.1, -1.1)), ((-1.1, 1.1), (1.1, 1.1)), ((-1.1, -1.1), (-1.1, 1.1)), ((1.1, -1.1), (1.1, 1.1))):
        k.tube([(a[0], a[1], 0.9), (b[0], b[1], 0.9)], 0.06, 'woodD', seg=8, ink=False)
    k.rb(-1.3, 1.3, -1.3, 1.3, S - 0.2, S, 'wood', ch=0.06, seg=1)
    for s in (-1, 1):
        k.tube([(s * 1.1, 1.15, S - 0.1), (s * 1.12, 1.25, S + 2.6)], 0.11, 'wood', seg=10)
    for i in range(5):
        x = -0.8 + i * 0.4
        k.tube([(x, 1.18, S), (x, 1.22, S + 2.3)], 0.05, 'wood', seg=8, ink=False)
    k.rb(-1.3, 1.3, 1.08, 1.4, S + 2.3, S + 2.75, 'woodD', ch=0.08, seg=1)
    k.m.parent = k.stack.pop()
    # collision in the floor frame: the seat on edge, the back on the floor, the legs (two high, two low)
    k.col(-1.3, 1.3, -0.27, -0.03, 0.1, 2.7)
    k.col(-1.3, 1.3, -0.03, 2.7, 0.0, 0.35)
    for x in (-1.1, 1.1):
        for zc in (0.3, 2.5):
            k.col(x - 0.17, x + 0.17, -2.75, -0.25, zc - 0.17, zc + 0.17)
    k.finish('ChairDown', ao=ao)


def towel(k, ao):
    """Towel [4, 3]: a dropped tea towel in a crumpled heap 1.1 m high: three folded lobes of red-checked cotton, a
    hanging loop, the hem"""
    k.begin()
    rnd = random.Random(31)
    lobes = ((-0.7, 0.2, 1.4, 1.1, 0.9), (0.8, -0.3, 1.3, 1.0, 1.1), (0.1, 0.6, 1.0, 0.8, 0.6))
    for i, (cx, cy, rx, ry, h) in enumerate(lobes):
        rings = []
        for j, z in enumerate((0.0, h * 0.35, h * 0.7, h * 0.92, h)):
            s = (1.0, 0.95, 0.75, 0.45, 0.12)[j]
            pts = []
            for q in range(14):
                a = q / 14 * 2 * math.pi
                fold = 1 + 0.12 * math.sin(a * 3 + i + j) + rnd.uniform(-0.03, 0.03)
                pts.append((cx + math.cos(a) * rx * s * fold, cy + math.sin(a) * ry * s * fold))
            rings.append((z - 0.004 * i, pts))
        N.loft_rings(k, rings, lambda zm, i=i: 'towelR' if int(zm * 4.0 + i) % 2 else 'towel', cap_top=True)
    k.tube([(1.6, 0.9, 0.02), (2.0, 1.2, 0.05), (1.9, 1.55, 0.04)], 0.035, 'towelR', seg=5, ink=False)
    k.col(-1.9, 1.9, -1.2, 1.2, 0.0, 1.05)
    k.finish('Towel', ao=ao)


def pan(k, ao):
    """Pan [5, 3]: a frying pan dropped upside down: the dark non-stick inside hidden, the aluminium underside up with
    its induction disc, the rolled rim on the floor, the long riveted handle out to the side"""
    k.begin()
    prof = [(1.65, 0.0), (1.6, 0.12), (1.5, 0.3), (1.3, 0.38), (0.0, 0.4)]
    k.lathe(prof, 'steel', seg=28, x=-0.7)
    k.lathe([(0.95, 0.39), (0.93, 0.418), (0.0, 0.418)], 'steelD', seg=24, x=-0.7, ink=False)
    k.tube([(0.9, 0.0, 0.25), (1.7, 0.0, 0.2), (2.5, 0.0, 0.08)], 0.12, 'black', seg=8)
    k.rb(0.82, 1.05, -0.2, 0.2, 0.08, 0.36, 'steelD', ch=0.03, seg=1)
    k.col(-2.3, 0.9, -1.55, 1.55, 0.0, 0.42)
    k.finish('Pan', ao=ao)


def mop(k, ao):
    """Mop [9, 2]: the mop fallen across the floor: a 7 m wooden handle with its hanging cap, the clamp, a wet cotton
    head splayed in a puddle"""
    k.begin()
    k.tube([(-4.2, 0.0, 0.14), (2.4, 0.15, 0.14)], 0.13, 'wood', seg=10)
    k.lathe([(0.15, 0.0), (0.16, 0.25), (0.0, 0.3)], 'cherry', seg=10, x=-4.25, z=0.14, rot=(0, -90, 0))
    k.rb(2.3, 2.9, -0.28, 0.42, 0.0, 0.42, 'steel', ch=0.05, seg=1)
    rnd = random.Random(5)
    for i in range(16):
        a = -1.2 + 2.4 * i / 15
        L = rnd.uniform(1.0, 1.5)
        k.tube([(2.9, 0.05 + 0.25 * math.sin(a), 0.25), (2.9 + math.cos(a) * L, 0.05 + math.sin(a) * L * 1.2, 0.06)], 0.07, 'flour', seg=5, ink=False)
    N.slab_poly(k, N.circle(3.4, 0.0, 1.5, n=14, sx=1.2, sz=0.8, bump=0.15, nb=5), 0.0, 'water', t=0.008, face=1)
    k.col(-4.3, 2.4, -0.2, 0.3, 0.0, 0.28)
    k.col(2.3, 3.0, -0.3, 0.45, 0.0, 0.42)
    k.finish('Mop', ao=ao)


def crumbs(k, ao):
    """Crumbs [3, 3]: half a digestive biscuit (a 1.6 m slab, its broken edge, the pricked holes) and its crumbs"""
    k.begin()
    rnd = random.Random(9)
    pts = []
    for i in range(16):
        a = math.pi * 0.1 + i / 15 * math.pi * 1.1
        pts.append((math.cos(a) * 1.4, math.sin(a) * 1.4))
    for i in range(6):
        t = i / 5
        pts.append((-1.4 * (1 - t) + 1.2 * t + rnd.uniform(-0.15, 0.15), -0.1 + rnd.uniform(-0.12, 0.12)))
    k.plate(pts, 0.0, 0.28, 'crust')
    for i in range(7):
        a = rnd.uniform(0.3, 2.8)
        r = rnd.uniform(0.3, 1.1)
        k.cylr(math.cos(a) * r, math.sin(a) * r, 0.276, 0.05, 0.0085, 'crumb', seg=6, ink=False)
    for i in range(9):
        N.rock(k, rnd, (rnd.uniform(-1.4, 1.4), rnd.uniform(-1.4, -0.3), -0.01 - 0.003 * i), rnd.uniform(0.08, 0.22), rnd.uniform(0.07, 0.18), rnd.uniform(0.08, 0.2),
               ('crumb', 'crust', 'kraftD'), n=6, top=3, ink=False)
    k.finish('Crumbs', ao=ao)


def rug_big(k):
    """RugBig [12, 7]: the woven kitchen rug, 11 x 6.4 m: a border, bands of cherry and mint, a cream field, fringes"""
    k.begin()
    W, D = 5.5, 3.2
    k.rb(-W, W, -D, D, 0.0, 0.03, 'towel', ch=0.006, seg=1, ink=False)
    bands = [(0.0, 0.35, 'cherryD'), (0.35, 0.55, 'enamel'), (0.55, 0.85, 'mintD'), (0.85, 1.0, 'enamel')]
    for (a, b, c) in bands:
        for s in (-1, 1):
            k.rb(-W + 0.1, W - 0.1, s * (D - 0.1 - b) if s > 0 else -D + 0.1 + a, s * (D - 0.1 - a) if s > 0 else -D + 0.1 + b, 0.03, 0.036, c, ch=0.002, seg=1, ink=False)
    for i in range(9):
        x = -W + 1.2 + i * (2 * W - 2.4) / 8
        k.rb(x - 0.25, x + 0.25, -1.6, 1.6, 0.03, 0.037, 'cherry' if i % 2 else 'mint', ch=0.002, seg=1, ink=False)
    for s in (-1, 1):
        for j in range(22):
            y = -D + 0.15 + j * (2 * D - 0.3) / 21
            x0 = s * W
            k.rb(min(x0, x0 + s * 0.35), max(x0, x0 + s * 0.35), y - 0.03, y + 0.03, 0.0, 0.012, 'enamel', ch=0.002, seg=1, ink=False)
    k.finish('RugBig')


def build(k, ao):
    pendant(k, ao)
    stool(k, ao)
    chair_down(k, ao)
    towel(k, ao)
    pan(k, ao)
    mop(k, ao)
    crumbs(k, ao)
    rug_big(k)


# ================================================================ second pass: more giant things on the floor
def flour_drift(k, ao):
    """FlourDrift [4, 4]: a paper flour bag dropped on its side, torn open, a drift of flour spilled out of it in soft
    heaps (crouch cover)"""
    k.begin()
    rnd = random.Random(101)
    rings = []
    for j, z in enumerate((0.0, 0.35, 0.7, 0.92)):
        s = (1.0, 0.98, 0.85, 0.6)[j]
        rings.append((z, N.rounded(-1.1 * s, 1.1 * s, -0.7 * s, 0.7 * s, 0.35 * s, n=3)))
    k.push(-0.7, 0.4, 25)
    N.loft_rings(k, rings, lambda zm: 'kraft' if zm < 0.8 else 'kraftD', cap_top=True)
    k.text('FLOUR', 0.26, 0.0, -0.73, 0.32, 'cherry', face='y-', font='display', maxw=1.6)
    k.pop()
    for i in range(6):
        x, y = 0.5 + rnd.uniform(-0.4, 1.3), rnd.uniform(-1.4, 0.9)
        N.rock(k, rnd, (x, y, -0.04 - 0.005 * i), rnd.uniform(0.35, 0.7), rnd.uniform(0.3, 0.6), rnd.uniform(0.18, 0.4), ('flour', 'flour', 'milk'),
               n=10, top=5, ink=i < 2)
    k.col(-1.9, 0.5, -0.5, 1.3, 0.0, 0.95)
    k.col(0.3, 1.9, -1.5, 0.9, 0.0, 0.4)
    k.finish('FlourDrift', ao=ao)


def book_pile(k, ao):
    """BookPile [3, 3]: a stack of six giant cookbooks 2.2 m high, each turned a little: page blocks, spine bands"""
    k.begin()
    rnd = random.Random(103)
    z = 0.0
    for i, c in enumerate(('cardB', 'cherry', 'leaf2', 'cardY', 'mintD', 'cardR')):
        w, d, h = rnd.uniform(1.9, 2.3), rnd.uniform(1.4, 1.7), rnd.uniform(0.3, 0.42)
        k.push(rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1), rnd.uniform(-12, 12), z=z)
        N.book(k, -w / 2, w / 2, -d / 2, d / 2, 0.0, h, c, 'paper', band='cardY' if c != 'cardY' else 'cardR')
        k.pop()
        z += h + 0.003
    k.col(-1.2, 1.2, -0.9, 0.9, 0.0, z)
    k.finish('BookPile', ao=ao)


def colander(k, ao):
    """Colander [4, 4]: an enamel colander fallen on its side: the bowl with rings of holes, the foot ring, two handles
    (it stands 3 m up: cover)"""
    k.begin()
    prof = [(0.0, 0.0), (0.7, 0.02), (1.15, 0.25), (1.4, 0.75), (1.5, 1.25), (1.52, 1.3)]
    k.lathe(prof, 'cherry', seg=18, x=0.0, y=0.0, z=1.55, rot=(80, 0, 0), caps=False)
    k.lathe([(1.5, 1.28), (1.6, 1.3), (1.6, 1.36), (1.5, 1.36)], 'enamel', seg=18, x=0.0, y=0.0, z=1.55, rot=(80, 0, 0), ink=False)
    k.lathe([(0.55, -0.02), (0.6, -0.25), (0.66, -0.25), (0.6, 0.0)], 'cherryD', seg=14, x=0.0, y=0.0, z=1.55, rot=(80, 0, 0), ink=False)
    for s in (-1, 1):
        k.tube([(s * 1.45, 1.1, 1.65), (s * 1.85, 1.2, 1.7), (s * 1.6, 1.25, 1.45)], 0.07, 'enamel', seg=6)
    k.col(-1.5, 1.5, -0.4, 1.4, 0.0, 3.0)
    k.finish('Colander', ao=ao)


def toaster(k, ao):
    """Toaster [4, 3]: a chrome toaster on its side: rounded body, the two slots facing out with a slice of toast
    sticking out of one, the lever, the dial, its cord across the floor"""
    k.begin()
    rings = [(z, N.rounded(-1.5, 1.5, -0.95, 0.95, 0.45, n=3)) for z in (0.0, 0.12, 1.8, 1.92)]
    N.loft_rings(k, rings, lambda zm: 'chrome' if 0.1 < zm < 1.85 else 'black', cap_top=True)
    for x in (-0.6, 0.6):
        k.rb(x - 0.5, x + 0.5, -0.16, 0.16, 1.9, 1.926, 'black', ch=0.01, seg=1, ink=False)
    k.rb(-1.3, -0.05, -0.12, 0.12, 1.85, 2.5, 'crust', ch=0.05, seg=1)
    k.rb(1.47, 1.7, -0.3, 0.3, 0.6, 0.9, 'black', ch=0.03, seg=1)
    k.cylr(1.46, 0.5, 1.2, 0.18, 0.12, 'black', seg=10, rot=(0, 90, 0))
    k.tube([(-1.45, 0.6, 0.3), (-2.2, 1.0, 0.08), (-2.6, 1.6, 0.06)], 0.06, 'black', seg=6, ink=False)
    k.col(-1.5, 1.7, -0.95, 0.95, 0.0, 1.92)
    k.finish('Toaster', ao=ao)


def second_pass(k, ao):
    flour_drift(k, ao)
    book_pile(k, ao)
    colander(k, ao)
    toaster(k, ao)
