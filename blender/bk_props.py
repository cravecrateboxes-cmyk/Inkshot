"""kit-bigkitchen floor things (x6 scale): cereal boxes (printed fronts: a bowl of cereal, a sun mascot, the name),
a milk carton (gable top, cap, cow spots), tins (rims, label bands, a tomato and a bean on the labels), a flour sack,
fruit (apples with stems and leaves, an orange, a banana), a spilled shopping bag, a crate of vegetables, the pet's
bowls (kibble, water) and its bed with a toy mouse, the pedal bin, the mop bucket with its mop, a pile of cookbooks,
a wooden spoon, a runner rug. Every one stands on the floor with real parts: rims, folds, seams, handles."""
import math
import random

from mathutils import Vector  # noqa: F401

import nm_kit as N
from nm_kit import EMB  # noqa: F401
from ib_lib import mat_trs
import bk_room as R


def _box_art(k, x0, x1, z0, z1, yf, bg, title, sub, art):
    """a printed carton face on a -Y plane: the background panel, the title with a drop shadow, the picture"""
    N.panel(k, x0 + 0.03, x1 - 0.03, z0 + 0.03, z1 - 0.03, yf, bg, t=0.004)
    k.text(title, (z1 - z0) * 0.13, (x0 + x1) / 2, yf - 0.012, z1 - (z1 - z0) * 0.2, 'paper', font='display', maxw=(x1 - x0) * 0.86, shadow='black')
    if sub:
        k.text(sub, (z1 - z0) * 0.045, (x0 + x1) / 2, yf - 0.012, z0 + (z1 - z0) * 0.06, 'paper', font='cond', maxw=(x1 - x0) * 0.8)
    art(yf - 0.008)


def cereal(k, name, ao, bg, title, sub, lying=False):
    """a cereal box 1.2 x 0.45 x 1.8 m (printed front: a blue bowl heaped with cereal, a spoon, a smiling sun), its
    top flaps tucked in, the nutrition side panel"""
    k.begin()
    W, D, Hh = 1.2, 0.45, 1.8
    if lying:
        k.push(0, 0, 0)
        k.m.parent = k.m.parent @ mat_trs((0, 0, D / 2), (-90, 0, 0)) @ mat_trs((0, 0, -D / 2))
    k.rb(-W / 2, W / 2, -D / 2, D / 2, 0.0, Hh, bg, ch=0.02, seg=1)
    for s in (-1, 1):
        k.rb(-W / 2 + 0.01, W / 2 - 0.01, *sorted((s * D / 2 - s * 0.003, s * (D / 2 - 0.06))), Hh - 0.004, Hh + 0.025, bg, ch=0.005, seg=1, ink=False)

    def art(y):
        bx, bz = 0.0, 0.62
        flakes = [N.circle(bx - 0.28 + 0.11 * i + 0.03 * math.sin(i * 2.1), bz + 0.2 + 0.05 * math.cos(i * 1.7), 0.06, n=6, bump=0.15, nb=3) for i in range(6)]
        N.drawing(k, [
            {'pts': [(bx - 0.4, bz + 0.18), (bx + 0.4, bz + 0.18), (bx + 0.3, bz - 0.08), (bx + 0.15, bz - 0.14), (bx - 0.15, bz - 0.14), (bx - 0.3, bz - 0.08)],
             'c': 'cardB', 'hi': 'water', 'sh': 'black'},
            {'pts': N.circle(bx, bz + 0.17, 0.4, n=14, sz=0.18), 'c': 'milk'},
            {'polys': flakes, 'c': 'crust'},
            {'pts': [(bx + 0.22, bz + 0.2), (bx + 0.48, bz + 0.48), (bx + 0.45, bz + 0.5), (bx + 0.19, bz + 0.22)], 'c': 'chrome'},
            {'pts': N.circle(bx + 0.48, bz + 0.52, 0.05, n=8, sx=1.4), 'c': 'chrome'},
            {'pts': N.circle(-0.38, 1.12, 0.14, n=14, bump=0.12, nb=9), 'c': 'cardY', 'hi': 'paper'},
            {'pts': [(-0.43, 1.08), (-0.33, 1.08), (-0.36, 1.05), (-0.4, 1.05)], 'c': 'black', 'ink': False},
            {'pts': N.circle(-0.42, 1.15, 0.015, n=6), 'c': 'black', 'ink': False},
            {'pts': N.circle(-0.34, 1.15, 0.015, n=6), 'c': 'black', 'ink': False},
        ], y, ink='black', out=0.012)
    _box_art(k, -W / 2, W / 2, 0.0, Hh, -D / 2, bg, title, sub, art)
    # the side panel: nutrition rows
    k.push(0, 0, -90)
    N.panel(k, -D / 2 + 0.04, D / 2 - 0.04, 0.3, 1.2, -W / 2, 'paper', t=0.004)
    for i in range(7):
        z = 0.4 + i * 0.11
        k.bx(-D / 2 + 0.07, D / 2 - 0.07, -W / 2 - 0.0085, -W / 2 - 0.0035, z, z + 0.012, 'steelD', ink=False)
    k.pop()
    if lying:
        k.pop()
        k.col(-W / 2, W / 2, 0.0, Hh, 0.0, D)
    else:
        k.col(-W / 2, W / 2, -D / 2, D / 2, 0.0, Hh)
    k.finish(name, ao=ao)


def milk(k, ao):
    """Milk: a gable-top carton 0.6 x 0.6 x 1.6 m: the body, the gable, the sealed fin, a blue cap, cow spots and the
    word MILK on its blue band, a second carton lying beside it"""
    k.begin()
    for (cx, cy, lying) in ((0.0, 0.0, False),):
        k.rb(-0.3, 0.3, -0.3, 0.3, 0.0, 1.2, 'milk', ch=0.015, seg=1)
        k.prism([(-0.3, 1.2), (0.3, 1.2), (0.0, 1.5)], -0.3, 0.3, 'milk', rot=(0, 0, 90))
        k.rb(-0.3, 0.3, -0.02, 0.02, 1.48, 1.62, 'milk', ch=0.006, seg=1)
        k.cylr(0.15, -0.16, 1.32, 0.08, 0.08, 'cardB', seg=12, rot=(-31, 0, 0), ch=0.01)
        N.panel(k, -0.28, 0.28, 0.12, 0.5, -0.3, 'cardB', t=0.004)
        k.text('MILK', 0.22, 0.0, -0.314, 0.2, 'paper', font='display', maxw=0.45, shadow='black', deep=True)
        spots = [N.circle(-0.15 + 0.13 * i, 0.82 + 0.12 * math.sin(i * 2.3), 0.06 + 0.02 * (i % 2), n=9, bump=0.2, nb=4) for i in range(4)]
        N.drawing(k, [{'polys': spots, 'c': 'black', 'ink': False},
                      {'pts': N.circle(0.0, 1.05, 0.08, n=10, sx=1.3), 'c': 'pink', 'hi': 'paper'},
                      {'pts': N.circle(0.0, 0.66, 0.05, n=8), 'c': 'black', 'ink': False}], -0.306, ink='black')
    k.push(0.75, 0.1, 30)
    k.m.parent = k.m.parent @ mat_trs((0, 0, 0.25), (0, 90, 0)) @ mat_trs((-0.0, 0, -0.3))
    k.rb(-0.25, 0.25, -0.25, 0.25, 0.0, 1.0, 'milk', ch=0.015, seg=1)
    k.prism([(-0.25, 1.0), (0.25, 1.0), (0.0, 1.25)], -0.25, 0.25, 'milk', rot=(0, 0, 90))
    N.panel(k, -0.23, 0.23, 0.1, 0.42, -0.25, 'cardR', t=0.004)
    k.pop()
    k.col(-0.3, 0.3, -0.3, 0.3, 0.0, 1.6)
    k.col(0.35, 1.25, -0.3, 0.55, 0.0, 0.5)
    k.finish('Milk', ao=ao)


def tin(k, x, y, z, r, h, label, art, lying=False, rot=0.0):
    """a food tin: rolled rims top and bottom, ribbed body, the printed label band with a picture"""
    k.push(x, y, rot, z=z)
    if lying:
        k.m.parent = k.m.parent @ mat_trs((0, 0, r), (90, 0, 0)) @ mat_trs((0, 0, -h / 2))
    k.lathe([(r * 0.96, 0.0), (r, 0.03), (r, h - 0.03), (r * 0.96, h), (r * 0.9, h), (r * 0.9, h - 0.015), (0.0, h - 0.015)],
            lambda i, j: 'chrome' if i in (0, 3, 4, 5) else 'steel', seg=16, rib=(8, 0.01))
    k.lathe([(r + 0.006, h * 0.18), (r + 0.006, h * 0.82)], label, seg=16, ink=False, caps=False)
    k.lathe([(r * 0.86, h - 0.012), (r * 0.6, h - 0.005), (0.0, h - 0.002)], 'chrome', seg=12, ink=False, caps=False)
    art(r + 0.01, h)
    k.pop()


def tins(k, name, seed, ao):
    """Tins_A: a stack of three (tomatoes, beans, peaches); Tins_B: two standing and one rolled away"""
    k.begin()
    rnd = random.Random(seed)

    def tomato(rr, h):
        N.drawing(k, [{'pts': N.circle(0.0, h * 0.5, h * 0.18, n=14, sx=1.15), 'c': 'apple', 'hi': 'paper'},
                      {'polys': [[(-0.02 + 0.03 * i, h * 0.66), (0.03 + 0.03 * i, h * 0.7), (0.01 + 0.03 * i, h * 0.74)] for i in range(3)], 'c': 'leaf'}],
                  -rr, ink='black')

    def beans(rr, h):
        N.drawing(k, [{'polys': [N.circle(-0.08 + 0.08 * i, h * 0.45 + 0.05 * (i % 2), h * 0.07, n=10, sx=1.5) for i in range(3)], 'c': 'carrot', 'hi': 'banana'},
                      {'pts': N.circle(0.0, h * 0.62, h * 0.06, n=10, sx=2.0), 'c': 'woodD'}], -rr, ink='black')

    if seed % 2:
        tin(k, -0.25, -0.1, 0.0, 0.4, 0.66, 'cardR', tomato)
        tin(k, 0.5, 0.25, 0.0, 0.4, 0.66, 'leaf', beans, rot=40)
        tin(k, -0.25, -0.1, 0.664, 0.4, 0.66, 'cardY', tomato, rot=-25)
    else:
        tin(k, 0.0, 0.0, 0.0, 0.4, 0.66, 'cardB', beans)
        tin(k, 0.75, -0.5, 0.0, 0.4, 0.66, 'cardR', tomato, rot=-20)
        tin(k, -0.7, 0.4, 0.0, 0.4, 0.66, 'leaf', beans, lying=True, rot=70)
    k.col(-0.6, 0.85, -0.45, 0.65, 0.0, 1.3 if seed % 2 else 0.66)
    k.finish(name, ao=ao)


def flour(k, ao):
    """Flour: a paper sack 1.0 x 0.6 x 1.9 m, its top folded over twice, a wheat-sheaf print and the name"""
    k.begin()
    st = []
    for i in range(6):
        z = 1.75 * i / 5
        bulge = 1.0 + 0.06 * math.sin(math.pi * i / 5)
        st.append((z, N.rounded(-0.5 * bulge, 0.5 * bulge, -0.3 * bulge, 0.3 * bulge, 0.12, n=2)))
    N.loft_rings(k, st, lambda zm: 'kraft' if zm < 1.4 else 'flour')
    k.rb(-0.52, 0.52, -0.2, 0.22, 1.72, 1.92, 'flour', ch=0.05, seg=1)
    k.rb(-0.53, 0.53, -0.32, -0.1, 1.68, 1.84, 'flour', ch=0.04, seg=1)
    N.panel(k, -0.4, 0.4, 0.35, 1.25, -0.33, 'paper', t=0.004)
    k.text('FLOUR', 0.2, 0.0, -0.338, 0.95, 'cherry', font='display', maxw=0.7, shadow='kraftD')
    stalks = [[(-0.02 + 0.05 * i, 0.45), (0.0 + 0.05 * i, 0.45), (0.06 * (i - 2) + 0.012, 0.82), (0.06 * (i - 2) - 0.008, 0.82)] for i in range(-2, 3)]
    grains = [N.circle(0.06 * (i - 2) + 0.012 * (j % 2), 0.84 + 0.035 * j, 0.022, n=6, sz=1.6) for i in range(-2, 3) for j in range(2)]
    N.drawing(k, [{'polys': stalks, 'c': 'banana', 'ink': False}, {'polys': grains, 'c': 'crust'},
                  {'pts': [(-0.15, 0.55), (0.15, 0.55), (0.12, 0.6), (-0.12, 0.6)], 'c': 'cherry'}], -0.342, ink='kraftD')
    k.col(-0.53, 0.53, -0.33, 0.33, 0.0, 1.92)
    k.finish('Flour', ao=ao)


def fruit(k, ao):
    """Fruit: two apples (red, green), an orange and a banana that rolled off the counter"""
    k.begin()
    R._fruit(k, -0.35, 0.0, 0.45, 0.45, 'apple')
    R._fruit(k, 0.45, 0.35, 0.42, 0.42, 'appleG')
    R._fruit(k, 0.3, -0.5, 0.45, 0.45, 'orange')
    R._banana(k, -0.3, 0.55, 0.12)
    k.col(-0.8, 0.1, -0.45, 0.45, 0.0, 0.85)
    k.col(0.03, 0.87, -0.07, 0.77, 0.0, 0.8)
    k.col(-0.15, 0.75, -0.95, -0.05, 0.0, 0.85)
    k.finish('Fruit', ao=ao)


def shopping(k, ao):
    """Shopping [3, 2]: a paper carrier on its side spilling its groceries: a baguette, carrots with their tops, a
    lemon, a box of eggs, a tin"""
    k.begin()
    rnd = random.Random(3)
    k.push(-0.5, 0.0, 0)
    old = k.m.parent
    k.m.parent = old @ mat_trs((0, 0, 0.5), (0, 90, 0))
    st = []
    for i in range(6):
        z = -0.9 + 1.8 * i / 5
        sq = 1.0 - 0.06 * math.sin(math.pi * i / 5)
        st.append((z, N.rounded(-0.5 * sq, 0.5 * sq, -0.65 * sq, 0.65 * sq, 0.06, n=1)))
    N.loft_rings(k, st, lambda zm: 'kraft', cap_bottom=True, cap_top=False)
    k.m.parent = old
    for s in (-1, 1):
        k.tube([(0.9, s * 0.3, 0.75), (1.15, s * 0.3, 0.95), (1.15, s * 0.3, 0.5)], 0.03, 'kraftD', seg=6, ink=False)
    k.pop()
    k.lathe([(0.0, 0.0), (0.14, 0.12), (0.17, 0.5), (0.15, 1.6), (0.0, 1.75)], 'crust', seg=12, x=0.6, y=0.25, z=0.17, rot=(0, 80, -20))
    for i in range(3):
        y = -0.4 + i * 0.2
        k.lathe([(0.0, 0.0), (0.1, 0.08), (0.08, 0.6), (0.0, 0.85)], 'carrot', seg=10, x=0.5, y=y, z=0.1, rot=(0, 95, 10 * i))
        for j in range(3):
            k.tube([(0.47, y, 0.1), (0.15 - 0.08 * j, y + (j - 1) * 0.08, 0.2 + 0.08 * j)], 0.025, 'leaf' if j % 2 else 'leaf3', seg=5, ink=False)
    k.lathe([(0.0, -0.2), (0.15, -0.15), (0.2, 0.0), (0.15, 0.15), (0.0, 0.22)], 'banana', seg=12, x=1.2, y=-0.55, z=0.2, rot=(0, 90, 30))
    k.push(1.25, 0.45, 25)
    k.rb(-0.35, 0.35, -0.2, 0.2, 0.0, 0.22, 'kraft', ch=0.02, seg=1)
    for i in range(3):
        k.lathe([(0.0, 0.0), (0.09, 0.06), (0.1, 0.12), (0.06, 0.2), (0.0, 0.22)], 'enamel', seg=10, x=-0.22 + i * 0.22, y=0.0, z=0.18, ink=False)
    k.pop()
    k.col(-1.45, 0.75, -0.66, 0.66, 0.0, 1.0)
    k.finish('Shopping', ao=ao)


def crate(k, ao):
    """Crate [2, 2]: a slatted wooden produce crate of leeks, carrots and potatoes"""
    k.begin()
    rnd = random.Random(5)
    for s in (-1, 1):
        for i in range(3):
            z = 0.05 + i * 0.3
            k.rb(-0.85, 0.85, *sorted((s * 0.62, s * 0.7)), z, z + 0.2, 'wood' if i % 2 else 'woodD', ch=0.02, seg=1)
            k.rb(*sorted((s * 0.78, s * 0.86)), -0.62, 0.62, z, z + 0.2, 'wood' if i % 2 else 'woodD', ch=0.02, seg=1)
        for x in (-0.82, 0.82):
            k.rb(x - 0.06, x + 0.06, s * 0.66 - 0.06, s * 0.66 + 0.06, 0.0, 0.95, 'woodD', ch=0.02, seg=1)
    k.rb(-0.77, 0.77, -0.6, 0.6, 0.05, 0.1, 'wood', ch=0.01, seg=1, ink=False)
    k.text('FARM FRESH', 0.12, 0.0, -0.704, 0.4, 'cherry', font='display', maxw=1.2)
    for i in range(7):
        a = rnd.uniform(0, 2 * math.pi)
        N.rock(k, rnd, (rnd.uniform(-0.6, 0.6), rnd.uniform(-0.45, 0.45), 0.6 + 0.01 * i), 0.16, 0.13, 0.22, ('crumb', 'crust', 'kraftD'), n=6, top=3)
    for i in range(3):
        x = -0.4 + i * 0.4
        k.lathe([(0.0, 0.0), (0.11, 0.05), (0.1, 0.8), (0.12, 1.4)], lambda q: 'milk' if q < 2 else 'leaf3', seg=10, x=x, y=0.3, z=0.7, rot=(70, 0, 0))
        for j in range(3):
            k.tube([(x, -1.0, 1.17), (x + (j - 1) * 0.22, -1.42, 1.45 + 0.1 * j)], 0.05, 'leaf' if j % 2 else 'leaf2', seg=5, ink=False)
    k.col(-0.9, 0.9, -0.72, 0.72, 0.0, 0.95)
    k.finish('Crate', ao=ao)


def bowls(k, ao):
    """Bowls [2, 1]: the cat's food bowl (MOG on its side, a heap of kibble) and its water bowl on a little mat"""
    k.begin()
    rnd = random.Random(7)
    k.rb(-1.0, 1.0, -0.55, 0.55, 0.0, 0.03, 'pink', ch=0.008, seg=1)
    for i, (x, c) in enumerate(((-0.48, 'cherry'), (0.5, 'plasticB'))):
        k.lathe([(0.0, 0.03), (0.38, 0.03), (0.46, 0.32), (0.43, 0.34), (0.32, 0.12), (0.0, 0.12)], c, seg=16, x=x, y=0.0)
    k.text('MOG', 0.1, -0.48, -0.46, 0.15, 'paper', font='display', maxw=0.3)
    for i in range(14):
        a, rr = i * 2.4, 0.24 * (1 - i / 14)
        N.rock(k, rnd, (-0.48 + math.cos(a) * rr, math.sin(a) * rr, 0.12 + 0.005 * i), 0.05, 0.045, 0.04, 'kibble', n=4, top=1, ink=False)
    k.cylr(0.5, 0.0, 0.11, 0.33, 0.12, 'water', seg=16, ink=False)
    k.col(-1.0, 1.0, -0.55, 0.55, 0.0, 0.34)
    k.finish('Bowls', ao=ao)


def cat_bed(k, ao):
    """CatBed [3, 3]: a round plush bed with a rolled rim, a cushion, a knitted toy mouse beside it"""
    k.begin()
    k.lathe([(0.0, 0.0), (1.2, 0.0), (1.38, 0.18), (1.4, 0.55), (1.28, 0.75), (1.05, 0.68), (0.98, 0.4), (0.0, 0.3)], lambda i: 'purple' if i < 3 else 'towel', seg=20)
    k.lathe([(0.0, 0.28), (0.85, 0.3), (0.95, 0.42), (0.7, 0.5), (0.0, 0.5)], 'pink', seg=16)
    k.lathe([(0.0, 0.0), (0.16, 0.06), (0.2, 0.25), (0.12, 0.42), (0.0, 0.46)], 'steel', seg=10, x=1.3, y=-1.0, z=0.18, rot=(0, 90, 30))
    k.tube([(1.08, -1.12, 0.2), (0.85, -1.3, 0.05), (0.6, -1.2, 0.02)], 0.02, 'pink', seg=5, ink=False)
    for s in (-1, 1):
        k.lathe([(0.0, 0.0), (0.06, 0.02), (0.0, 0.05)], 'pink', seg=8, x=1.55, y=-0.9 + s * 0.09, z=0.36, rot=(0, -60, 30), ink=False)
    k.col(-1.4, 1.4, -1.4, 1.4, 0.0, 0.75)
    k.finish('CatBed', ao=ao)


def bin_(k, ao):
    """Bin [2, 2]: a pedal bin: the brushed body, the black base ring, the pedal, the domed lid on its hinge, the bin
    bag's edge folded over the rim"""
    k.begin()
    k.lathe([(0.0, 0.0), (0.66, 0.0), (0.7, 0.05), (0.7, 0.25), (0.68, 0.3)], 'black', seg=18)
    k.lathe([(0.66, 0.28), (0.7, 0.4), (0.74, 3.6), (0.72, 3.7)], 'steel', seg=18)
    k.lathe([(0.75, 3.55), (0.79, 3.6), (0.79, 3.75), (0.74, 3.78)], 'rubber', seg=18, caps=False)
    k.lathe([(0.0, 3.78), (0.8, 3.78), (0.82, 3.86), (0.7, 4.05), (0.4, 4.18), (0.0, 4.22)], 'chrome', seg=18)
    k.rb(-0.2, 0.2, 0.68, 0.84, 3.7, 3.95, 'black', ch=0.03, seg=1)
    k.rb(-0.3, 0.3, -1.0, -0.62, 0.05, 0.17, 'black', ch=0.03, seg=1)
    k.rb(-0.32, 0.32, -1.06, -0.9, 0.06, 0.2, 'chrome', ch=0.03, seg=1)
    k.col(-0.8, 0.8, -0.8, 0.85, 0.0, 4.2)
    k.finish('Bin', ao=ao)


def bucket(k, ao):
    """Bucket [2, 2]: a mop bucket on castors with its wringer, grey water, the mop leaning in it"""
    k.begin()
    st = []
    for z, s in ((0.15, 0.92), (0.5, 0.95), (1.1, 0.98), (1.45, 1.0), (1.6, 1.02)):
        st.append((z, N.rounded(-0.85 * s, 0.85 * s, -0.6 * s, 0.6 * s, 0.25, n=3)))
    N.loft_rings(k, st, lambda zm: 'plasticY', cap_bottom=True, cap_top=False)
    st2 = [(z, [(x * 0.95, y * 0.93) for x, y in pts]) for z, pts in ((0.3, st[0][1]), (0.7, st[1][1]), (1.2, st[2][1]), (1.58, st[3][1]))]
    N.loft_rings(k, st2, lambda zm: 'plasticY', cap_top=False)
    k.rb(-0.75, 0.75, -0.52, 0.52, 0.98, 1.0, 'glassD', ch=0.002, seg=1, ink=False)
    k.rb(-0.95, -0.25, -0.65, 0.65, 1.5, 2.2, 'plasticB', ch=0.08, seg=1)
    for x in (-0.6, 0.6):
        for y in (-0.45, 0.45):
            k.lathe([(0.1, 0.0), (0.12, 0.05), (0.1, 0.15)], 'black', seg=10, x=x, y=y)
    k.tube([(0.2, 0.0, 0.3), (0.5, 0.2, 2.5), (0.95, 0.45, 5.6)], 0.07, 'wood', seg=10)
    for i in range(8):
        a = i / 8 * 2 * math.pi
        k.tube([(0.2, 0.0, 0.45), (0.2 + math.cos(a) * 0.35, math.sin(a) * 0.3, 0.98)], 0.06, 'flour', seg=5, ink=False)
    k.col(-0.95, 0.95, -0.68, 0.68, 0.0, 2.2)
    k.finish('Bucket', ao=ao)


def books(k, ao):
    """Books: a pile of three cookbooks, each with its page block, spine bands and a ribbon marker"""
    k.begin()
    z = 0.0
    for i, (w, d, h, c, a) in enumerate(((1.4, 1.0, 0.24, 'cardB', 4), (1.2, 0.9, 0.3, 'cherry', -9), (1.3, 0.95, 0.2, 'leaf2', 14))):
        k.push(0.04 * i, 0.03 * i, a, z=z)
        N.book(k, -w / 2, w / 2, -d / 2, d / 2, 0.0, h, c, 'paper', band='cardY')
        k.pop()
        z += h + 0.002
    k.rb(0.2, 0.26, -0.5, -0.46, 0.0, 0.55, 'cherry', ch=0.005, seg=1, ink=False)
    k.col(-0.75, 0.75, -0.55, 0.55, 0.0, z)
    k.finish('Books', ao=ao)


def spoon(k, ao):
    """Spoon: a wooden spoon 2 m long lying on the floor (no collision: it is underfoot)"""
    k.begin()
    k.lathe([(0.0, 0.0), (0.22, 0.02), (0.3, 0.2), (0.28, 0.45), (0.12, 0.6), (0.06, 0.64)], 'wood', seg=12, x=-0.6, y=0.0, z=0.09, rot=(0, 90, 0), sy=0.35)
    k.tube([(-0.0, 0.0, 0.1), (1.4, 0.0, 0.14)], 0.06, 'wood', seg=10, r1=0.05)
    k.finish('Spoon', ao=ao)


def rug(k):
    """Rug: a striped runner (flat, no collision): stripes woven in cherry and cream, fringes at the ends"""
    k.begin()
    for i in range(8):
        x0 = -2.0 + i * 0.5
        k.rb(x0 + 0.004, x0 + 0.496, -0.8, 0.8, 0.0, 0.03 + 0.003 * (i % 2), 'towelR' if i % 2 else 'towel', ch=0.004, seg=1, ink=False)
    for s in (-1, 1):
        for j in range(9):
            y = -0.7 + j * 0.175
            k.rb(s * 2.0 - 0.06 if s > 0 else -2.14, s * 2.0 + 0.14 if s > 0 else -1.94, y - 0.02, y + 0.02, 0.0, 0.012, 'towel', ch=0.002, seg=1, ink=False)
    k.finish('Rug')


def build(k, ao):
    cereal(k, 'Cereal_A', ao, 'cardR', 'CRUNCHY OATS', 'with real honey')
    cereal(k, 'Cereal_B', ao, 'cardB', 'CHOCO STARS', 'part of a good breakfast', lying=True)
    milk(k, ao)
    tins(k, 'Tins_A', 1, ao)
    tins(k, 'Tins_B', 2, ao)
    flour(k, ao)
    fruit(k, ao)
    shopping(k, ao)
    crate(k, ao)
    bowls(k, ao)
    cat_bed(k, ao)
    bin_(k, ao)
    bucket(k, ao)
    books(k, ao)
    spoon(k, ao)
    rug(k)
