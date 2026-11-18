"""kit-jungleruins planting and household remains: two rainforest trees (buttress roots, crooked limbs, lobed crowns,
hanging lianas), two coconut palms, a banana clump, a fern clump, a monstera clump, a flowering bush; in the ruins a
grand piano left out in the rain (lid propped, keys, pedals, vines over it), a toppled wardrobe with its doors
sprung, a stone garden bench, a stack of salvaged roof tiles, a planter urn."""
import math
import random

import nm_kit as N
import upgrade_shapes_d as UD
import upgrade_shapes_e as UE
import jr_walls as W
from ib_lib import mat_trs

LEAF = ('leaf3', 'leaf', 'leafD')


def tree(k, ao, name, seed, h, r, lean, kind=0):
    """a rainforest tree: plank buttress roots, a crooked trunk forking into limbs, a soft layered crown at every limb
    end (rounded lobes in tiers, leaf clusters hanging off the rim; foliage.py), a crown over the fork, lianas hanging
    with leaves along them, a bromeliad in the fork. kind 0: a spreading crown on four limbs; 1: a tall tree, its
    crowns in flat shelves; 2: a leaning tree, its limbs weeping to one side"""
    import foliage as FO
    k.begin()
    rnd = random.Random(seed)
    for i in range(5):
        a = i / 5 * 2 * math.pi + rnd.uniform(-0.2, 0.2)
        L = rnd.uniform(1.0, 1.5)
        k.push(0, 0, math.degrees(a))
        top = 1.5 + rnd.uniform(0, 0.5)
        flare = [(0.12 + (L - 0.12) * (1 - t) ** 2.2, top * t) for t in [j / 9 for j in range(10)]]
        N.side_poly(k, [(0.1, 0.0)] + flare + [(0.1, top + 0.15)], -0.06, 0.06, 'root')
        k.pop()
    tr = 0.32
    fx, fy, fz = lean[0], lean[1], h * (0.52 if kind != 1 else 0.6)
    mid = (lean[0] * 0.35 + rnd.uniform(-0.12, 0.12), lean[1] * 0.35 + rnd.uniform(-0.12, 0.12), h * 0.27)
    k.tube([(0.0, 0.0, -0.05), mid, (fx, fy, fz)], tr, 'bark', seg=10, r1=tr * 0.62)
    cols = ('leaf3', 'leaf', 'leafD')
    limbs = 4 if kind == 0 else 3
    a0 = rnd.uniform(0, 2 * math.pi)
    ends = []
    for i in range(limbs):
        a = a0 + (i + rnd.uniform(-0.2, 0.2)) / limbs * 2 * math.pi
        reach = r * rnd.uniform(0.6, 0.8) * (1.25 if kind == 2 and math.cos(a - math.atan2(lean[1], lean[0])) > 0 else 1.0)
        e = (fx + math.cos(a) * reach, fy + math.sin(a) * reach, fz + h * rnd.uniform(0.16, 0.28) * (0.7 if kind == 2 else 1.0))
        el = ((fx + e[0]) / 2 + rnd.uniform(-0.25, 0.25), (fy + e[1]) / 2 + rnd.uniform(-0.25, 0.25), (fz + e[2]) / 2 + rnd.uniform(0.0, 0.35))
        k.tube([(fx, fy, fz - 0.2), el, e], tr * 0.55, 'bark' if i % 2 else 'trunk2', seg=7, r1=tr * 0.22)
        tw = (el[0] + rnd.uniform(-0.6, 0.6), el[1] + rnd.uniform(-0.6, 0.6), el[2] + rnd.uniform(0.5, 0.9))
        k.tube([el, tw], tr * 0.2, 'bark', seg=4, ink=False, r1=tr * 0.08)
        ends.append(e)
    for j, e in enumerate(ends):
        R = r * rnd.uniform(0.42, 0.5)
        if kind == 1:
            FO.tier_crown(k, rnd, (e[0], e[1], e[2]), R * 1.05, cols, tiers=2, droops=3, n=12)
        else:
            FO.crown(k, rnd, (e[0], e[1], e[2] + R * 0.1), R, R * 0.8, cols, skirt=4, ring=0, droops=3 if kind != 2 else 5, n=14)
    FO.crown(k, rnd, (fx, fy, fz + h * 0.36), r * 0.5, r * 0.45, cols, skirt=4, ring=1, droops=4, n=14)
    # lianas off the limbs to the ground, leaves along them; a bromeliad in the fork
    for i in range(3):
        e = ends[i % len(ends)]
        top = (e[0] * 0.85 + fx * 0.15, e[1] * 0.85 + fy * 0.15, e[2] - 0.3)
        bot = (top[0] + rnd.uniform(-0.3, 0.3), top[1] + rnd.uniform(-0.3, 0.3), rnd.uniform(0.4, 1.4) if i else 0.05)
        k.rope(top, bot, 0.25, 0.028, 'liana', n=7, seg=5)
        for t in (0.3, 0.65):
            p = (top[0] + (bot[0] - top[0]) * t, top[1] + (bot[1] - top[1]) * t, top[2] + (bot[2] - top[2]) * t)
            FO.droop_cluster(k, rnd, p, rnd.uniform(0, 6.28), 0.22, ('leaf3', 'leaf', 'leaf2'), n=3)
    for i in range(6):
        a = i / 6 * 2 * math.pi
        k.poly([(fx, fy, fz + 0.05), (fx + math.cos(a - 0.25) * 0.1, fy + math.sin(a - 0.25) * 0.1, fz + 0.12),
                (fx + math.cos(a) * 0.38, fy + math.sin(a) * 0.38, fz + 0.24)], 'leaf3' if i % 2 else 'leaf', (0, 0, 1))
    k.cylr(fx, fy, fz + 0.04, 0.05, 0.12, 'bloom', seg=5, ink=False)
    k.col(-0.45, 0.45, -0.45, 0.45, 0.0, h * 0.6)
    k.finish(name, ao=ao)


def palm(k, ao, name, seed, h, lean):
    k.begin()
    rnd = random.Random(seed)
    UD.palm(k, rnd, 0.0, 0.0, h, lean=lean, r=1.9, n=7, segs=8, cols=('trunk', 'trunk2'), frond=('frond', 'leaf3', 'frond2'), dry='woodG', husk='trunk2')
    k.col(-0.3, 0.3, -0.3, 0.3, 0.0, 2.5)
    k.finish(name, ao=ao)


def banana(k, ao):
    k.begin()
    rnd = random.Random(71)
    for (x, y, h) in ((0.0, 0.0, 2.6), (0.55, 0.4, 1.9)):
        UD.banana_plant(k, rnd, x, y, h=h, n=5, cols=('leaf', 'leaf3', 'leaf2'))
    k.lathe([(0.0, 0.0), (0.06, 0.05), (0.08, 0.3), (0.05, 0.42), (0.0, 0.45)], 'bloom', seg=8, x=0.1, y=-0.15, z=1.0, rot=(160, 0, 0))
    k.col(-0.25, 0.25, -0.25, 0.25, 0.0, 1.6)
    k.finish('Banana', ao=ao)


def fern(k, ao):
    """a fern clump: two whorls of arching fronds round a fibrous crown (no collision)"""
    k.begin()
    rnd = random.Random(73)
    k.lathe([(0.0, 0.0), (0.18, 0.0), (0.2, 0.15), (0.12, 0.3), (0.0, 0.32)], 'trunk2', seg=8)
    for i in range(6):
        a = i / 6 * 2 * math.pi + rnd.uniform(-0.15, 0.15)
        UE.frond(k, (0.0, 0.0, 0.28), a, rnd.uniform(0.9, 1.2), rnd.uniform(0.35, 0.55), rnd.uniform(0.6, 0.85), 0.16, 5, 'frond2',
                 ('frond', 'leaf3') if i % 2 else ('leaf3', 'frond'))
    for i in range(2):
        a = i / 2 * 2 * math.pi + 0.3
        UE.frond(k, (0.0, 0.0, 0.3), a, 0.6, 0.55, 0.3, 0.12, 4, 'frond2', ('leaf3', 'frond'))
    k.finish('Fern', ao=ao)


def monstera(k, ao):
    """a clump of split-leaf monstera: broad torn leaves on long stalks"""
    k.begin()
    rnd = random.Random(75)
    fc = UE.leafcol('leaf3', 'leaf', 'leafD')
    for i in range(7):
        a = i / 7 * 2 * math.pi + rnd.uniform(-0.2, 0.2)
        L = rnd.uniform(0.9, 1.3)
        z = rnd.uniform(0.5, 1.0) + 0.04 * i
        k.tube([(0.0, 0.0, 0.0), (math.cos(a) * 0.3, math.sin(a) * 0.3, z)], 0.025, 'leaf2', seg=5, ink=False)
        UD.broad_leaf(k, rnd, math.cos(a) * 0.3, math.sin(a) * 0.3, z, a, L, L * 0.6, fc, droop=0.5, rise=0.3, tatter=4)
    k.col(-0.3, 0.3, -0.3, 0.3, 0.0, 1.0)
    k.finish('Monstera', ao=ao)


def bush(k, ao):
    """a flowering bush gone wild: lobed clumps with pink and yellow blooms"""
    k.begin()
    rnd = random.Random(77)
    UD.lobed_bush(k, rnd, (0.0, 0.0, 0.0), 0.9, 0.8, 1.5, ('leaf3', 'leaf', 'leafD'), lobes=4, n=10)
    for i in range(11):
        a = rnd.uniform(0, 2 * math.pi)
        e = rnd.uniform(0.2, 1.0)
        x, y, z = math.cos(a) * 0.8 * math.cos(e) * 1.05, math.sin(a) * 0.75 * math.cos(e) * 1.05, 0.55 + math.sin(e) * 0.9
        W.bloom(k, x, y, z, 0.1, rot=(math.degrees(math.atan2(math.hypot(x, y), z - 0.6)) - 180, 0, math.degrees(math.atan2(y, x)) - 90), seg=6)
    k.col(-0.7, 0.7, -0.6, 0.6, 0.0, 1.4)
    k.finish('Bush', ao=ao)


def piano(k, ao):
    """Piano [3, 2]: a grand piano left out in the ruins: the curved case (a lofted outline), the lid propped on its
    stick, the keyboard (white and black keys), the music desk, three turned legs, the lyre and pedals, a vine over it"""
    k.begin()
    rnd = random.Random(79)
    outline = [(-0.75, -0.75), (0.75, -0.75), (0.78, -0.2), (0.62, 0.4), (0.3, 0.75), (0.1, 1.15), (-0.2, 1.3), (-0.6, 1.25), (-0.75, 1.0)]
    outline = [p for (a, b) in zip(outline, outline[1:] + outline[:1]) for p in (a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))]
    k.plate(outline, 0.62, 0.95, 'lacquer')
    k.plate([(x * 0.94, y * 0.94 + 0.02) for x, y in outline], 0.95, 0.97, 'woodD', ink=False)
    for i in range(9):             # the strings over the soundboard
        x = -0.6 + i * 0.12
        k.tube([(x, -0.62, 0.975), (x * 0.7 - 0.05, 0.9 - 0.06 * i, 0.975)], 0.004, 'brass', seg=4, ink=False)
    k.push(0, 0, 0)
    k.m.parent = k.m.parent @ mat_trs((0.78, 0.0, 0.97), (0, 38, 0))
    k.plate([(x - 0.78, y + 0.025) for x, y in outline], 0.0, 0.03, 'lacquer')
    k.pop()
    k.tube([(-0.5, 0.3, 0.97), (-0.32, 0.25, 1.85)], 0.012, 'woodD', seg=5, ink=False)
    k.rb(-0.73, 0.73, -1.02, -0.76, 0.68, 0.74, 'lacquer', ch=0.01)
    whites = [[(x0, -1.0, 0.745), (x0 + 0.038, -1.0, 0.745), (x0 + 0.038, -0.76, 0.745), (x0, -0.76, 0.745)] for x0 in [-0.72 + i * 0.04 for i in range(36)]]
    k.polys(whites, 'white', (0, 0, 1))
    for i in range(36):
        if i % 7 in (2, 6):
            continue
        x = -0.72 + i * 0.04 + 0.03
        k.rb(x - 0.01, x + 0.01, -0.86, -0.76, 0.745, 0.775, 'ink', ch=0.003, seg=1, ink=False)
    k.rb(-0.5, 0.5, -0.74, -0.7, 0.97, 1.3, 'lacquer', ch=0.008, seg=1)
    for (x, y) in ((-0.62, -0.62), (0.62, -0.62), (-0.45, 1.05)):
        k.lathe([(0.04, 0.0), (0.06, 0.05), (0.07, 0.35), (0.05, 0.5), (0.07, 0.6), (0.07, 0.62)], 'lacquer', seg=8, x=x, y=y, z=0.0)
    k.rb(-0.08, 0.08, -0.3, -0.24, 0.1, 0.62, 'lacquer', ch=0.01, seg=1)
    for x in (-0.05, 0.0, 0.05):
        k.rb(x - 0.012, x + 0.012, -0.36, -0.25, 0.105, 0.125, 'brass', ch=0.003, seg=1, ink=False)
    k.rope((-0.75, 1.0, 0.95), (0.5, -0.4, 0.97), -0.05, 0.02, 'liana', n=6, seg=5)
    for t in (0.2, 0.5, 0.8):
        N.leafy(k, rnd, (-0.75 + 1.25 * t, 1.0 - 1.4 * t, 1.02), 0.16, LEAF, lobes=2, n=7, flat=0.5, ink=False)
    k.col(-0.78, 0.78, -1.02, 1.3, 0.0, 1.0)
    k.finish('Piano', ao=ao)


def wardrobe(k, ao):
    """Wardrobe [2, 1]: a toppled wardrobe lying on its back, its doors sprung open, a drawer out, moss on the cornice"""
    k.begin()
    rnd = random.Random(81)
    k.rb(-1.0, 1.0, -0.32, 0.32, 0.0, 0.5, 'wood', ch=0.02)
    k.rb(-1.04, 1.04, -0.36, 0.36, 0.0, 0.08, 'woodD', ch=0.015, seg=1)
    k.rb(0.9, 1.06, -0.355, 0.355, 0.0, 0.55, 'woodD', ch=0.02)
    for s in (-1, 1):
        k.push(s * 0.02, s * 0.3, 0)
        k.m.parent = k.m.parent @ mat_trs((0, 0, 0.5), (s * -55, 0, 0))
        k.rb(-0.85, 0.75, *sorted((0.0, s * 0.3)), 0.0, 0.025, 'wood', ch=0.006, seg=1)
        k.rb(-0.7, 0.6, *sorted((s * 0.04, s * 0.26)), 0.025, 0.035, 'woodD', ch=0.004, seg=1, ink=False)
        k.pop()
    k.rb(-0.95, -0.45, -0.28, 0.28, 0.5, 0.62, 'woodD', ch=0.01, seg=1)
    N.leafy(k, rnd, (0.95, 0.0, 0.6), 0.2, ('moss', 'mossD', 'mossD'), lobes=2, n=7, flat=0.45, ink=False)
    k.col(-1.06, 1.06, -0.36, 0.36, 0.0, 0.62)
    k.finish('Wardrobe', ao=ao)


def bench(k, ao):
    """Bench [2, 1]: a stone garden bench: a moulded seat slab on two scrolled supports, lichen"""
    k.begin()
    for s in (-1, 1):
        k.push(s * 0.65, 0, 90)
        N.side_poly(k, [(-0.22, 0.0), (0.22, 0.0), (0.18, 0.12), (0.1, 0.2), (0.14, 0.32), (0.24, 0.38), (0.22, 0.42), (-0.22, 0.42), (-0.24, 0.38),
                        (-0.14, 0.32), (-0.1, 0.2), (-0.18, 0.12)], -0.06, 0.06, 'stoneB')
        k.pop()
    k.prism([(-0.27, 0.42), (0.27, 0.42), (0.285, 0.43), (0.295, 0.45), (0.29, 0.47), (0.275, 0.49), (0.26, 0.5), (-0.26, 0.5), (-0.275, 0.49),
             (-0.29, 0.47), (-0.295, 0.45), (-0.285, 0.43)], -0.95, 0.95, 'stoneA')
    N.leafy(k, random.Random(83), (-0.6, 0.1, 0.5), 0.12, ('moss', 'mossD', 'mossD'), lobes=2, n=7, flat=0.4, ink=False)
    k.col(-0.95, 0.95, -0.3, 0.3, 0.0, 0.5)
    k.finish('Bench', ao=ao)


def tiles(k, ao):
    """Tiles [2, 1]: salvaged clay roof tiles stacked on a pallet in two piles, a few broken ones on the ground"""
    k.begin()
    rnd = random.Random(85)
    k.rb(-0.9, 0.9, -0.45, 0.45, 0.0, 0.12, 'woodG', ch=0.015)
    for (cx, n) in ((-0.42, 9), (0.42, 7)):
        for i in range(n):
            z = 0.12 + i * 0.07
            k.push(cx, 0.0, rnd.uniform(-4, 4), z=z)
            k.prism([(-0.36, 0.0), (-0.3, 0.05), (0.0, 0.07), (0.3, 0.05), (0.36, 0.0), (0.3, 0.02), (0.0, 0.04), (-0.3, 0.02)], -0.3, 0.3,
                    'tileT' if i % 2 else 'tileTD', ink=i == n - 1)
            k.pop()
    for i in range(3):
        k.rbr(rnd.uniform(-0.8, 0.8), rnd.uniform(-0.6, 0.6) + (0.7 if i % 2 else -0.7), 0.03, 0.22, 0.14, 0.04, 'tileT', rot=(0, rnd.uniform(-10, 10),
                                                                                                                                rnd.uniform(0, 180)), ch=0.01)
    k.col(-0.9, 0.9, -0.45, 0.45, 0.0, 0.8)
    k.finish('Tiles', ao=ao)


def planter(k, ao):
    k.begin()
    W.urn(k, 0.0, 0.0, 0.0, 0.45)
    N.leafy(k, random.Random(87), (0.0, 0.0, 1.05), 0.45, LEAF, lobes=3, n=9, flat=0.6)
    k.rope((0.3, -0.2, 0.75), (0.4, -0.45, 0.1), 0.05, 0.015, 'liana', n=4, seg=5)
    k.col(-0.42, 0.42, -0.42, 0.42, 0.0, 0.85)
    k.finish('Planter', ao=ao)


def build(k, ao):
    tree(k, ao, 'Tree_A', 91, 9.0, 3.4, (0.5, 0.3), 0)
    tree(k, ao, 'Tree_B', 93, 7.5, 2.8, (-0.4, 0.5), 1)
    tree(k, ao, 'Tree_C', 99, 8.2, 3.2, (0.9, -0.2), 2)
    palm(k, ao, 'Palm_A', 95, 7.5, 0.2)
    palm(k, ao, 'Palm_B', 97, 6.0, 0.3)
    banana(k, ao)
    fern(k, ao)
    monstera(k, ao)
    bush(k, ao)
    piano(k, ao)
    wardrobe(k, ao)
    bench(k, ao)
    tiles(k, ao)
    planter(k, ao)
