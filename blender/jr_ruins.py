"""kit-jungleruins: the ruins of the old estate house and its garden. The manor (zone 1 landmark): a raised veranda
on an arcaded basement reached by twin stairs, the plastered facade with its tall windows and broken shutters, the
upper storey fallen in at one end (rubble, splintered joists, a tree growing out of it), the veranda roof partly
down; the glasshouse (zone 2 landmark): a stone base wall, an iron-ribbed barrel vault with a few panes left and a
strangler fig grown up through it, the potting benches; collapsed rooms (an L of broken walls with a fireplace, a
wall with an arched window and a buttress, a doorway arch with its door hanging), the garden terrace (a retaining
wall, steps, balustrade, a walkable top), the tiered fountain with its lily pond, a fallen column, rubble."""
import math
import random

import nm_kit as N
import jr_walls as W
import upgrade_shapes_e as UE
from ib_lib import mat_trs

TOPV = 2.4       # the manor's veranda
TOPT = 1.5       # the garden terrace
STONES = W.STONES


def baluster(k, x, y, z, h, c='stoneA'):
    k.lathe([(0.065, 0.0), (0.04, 0.1), (0.075, 0.4 * h), (0.04, 0.82 * h), (0.065, h)], c, seg=6, x=x, y=y, z=z, ink=False)


def balustrade(k, x0, x1, y, z, c='stoneA', every=0.6, gaps=()):
    """a rail on balusters along X at y, from z (the walking level) up 0.95 m"""
    k.rb(x0, x1, y - 0.12, y + 0.12, z + 0.85, z + 0.97, c, ch=0.03)
    k.rb(x0, x1, y - 0.1, y + 0.1, z, z + 0.1, c, ch=0.02, seg=1, ink=False)
    n = max(1, int((x1 - x0) / every))
    for i in range(n):
        x = x0 + (i + 0.5) * (x1 - x0) / n
        if any(a <= x <= b for a, b in gaps):
            continue
        baluster(k, x, y, z + 0.1, 0.75, c)


def jagged(x0, x1, z0, ztop, rnd, n=6, amp=0.5):
    """an outline (x, z) of a broken wall: straight sides, a ragged top"""
    n = max(n, 9)
    pts = [(x0, z0), (x1, z0)]
    tops = []
    for i in range(n + 1):
        x = x1 - (x1 - x0) * i / n
        tops.append((x, ztop(x) + (rnd.uniform(-amp, amp * 0.4) if 0 < i < n else 0.0)))
    return pts + tops


_PL = []     # a counter: no two plinth courses share a top or a bottom


def plaster_wall(k, rnd, x0, x1, y0, y1, z0, ztop, n=6, amp=0.4, col='plaster', patches=2):
    """a broken plastered wall (side outline extruded across y0 .. y1) with patches of fallen plaster showing the
    brick under it on the -Y face"""
    N.side_poly(k, jagged(x0, x1, z0, ztop, rnd, n, amp), y0, y1, col)
    # a stone plinth course at its foot
    _PL.append(1)
    j = len(_PL) % 5
    k.rb(x0 + 0.005, x1 - 0.005, y0 - 0.03, y1 + 0.03, z0 - 0.004 - 0.006 * j, z0 + 0.3 + 0.025 * j, 'stoneB', ch=0.02, seg=1)
    for i in range(patches):
        cx = rnd.uniform(x0 + 0.5, x1 - 0.5)
        cz = rnd.uniform(z0 + 0.9, max(z0 + 0.95, min(ztop(cx) - 0.6, z0 + 2.4)))
        pts = [(cx + math.cos(a) * rnd.uniform(0.25, 0.45), cz + math.sin(a) * rnd.uniform(0.18, 0.32)) for a in [j / 7 * 2 * math.pi for j in range(7)]]
        N.slab_poly(k, pts, y0 - 0.012 * i, 'brickR', t=0.004, embed=0.006)
        for j in range(3):
            zz = cz - 0.12 + j * 0.12
            N.slab_poly(k, [(cx - 0.2, zz - 0.012), (cx + 0.2, zz - 0.012), (cx + 0.2, zz + 0.012), (cx - 0.2, zz + 0.012)], y0 - 0.006 - 0.012 * i, 'mortar', t=0.004,
                        embed=0.002)


def overgrow(k, rnd, x0, x1, yf, yb, ztop, faces=(-1, 1), vines=2, roots=1, caps=True, z0=0.0, creep=True):
    """the jungle on a ruin wall running along X between the faces y = yf (-Y) and y = yb (+Y), its broken top at
    ztop(x): moss cushions sitting on the top and creeping a little way down both faces, vines hanging off the top with
    leaf clusters along them, and roots forced through a crack in the face (the dark crack, the root bulging out of it
    and running down into the ground). `faces` picks the faces that get vines and roots (-1 the -Y face, 1 the +Y)."""
    import foliage as FO
    ym = (yf + yb) / 2
    th = abs(yb - yf)
    if caps:
        n = max(2, int((x1 - x0) / 1.0))
        for i in range(n):
            x = x0 + (i + 0.5) * (x1 - x0) / n + rnd.uniform(-0.12, 0.12)
            x = min(x1 - 0.12, max(x0 + 0.12, x))
            FO.lobe(k, rnd, (x, ym + rnd.uniform(-0.03, 0.03), ztop(x) - 0.02), max(0.24, th * 1.0) * rnd.uniform(0.95, 1.3), ('moss', 'mossD', 'mossD'),
                    n=9, squash=(1.3, 0.85, 0.42), jag=0.1)
    for sd in faces:
        yface = yf if sd < 0 else yb
        out = -1 if sd < 0 else 1
        # moss creeping down the face under the cushions (thin plates 3 cm proud, in two greens)
        for i in range(max(1, int((x1 - x0) / 1.6)) if creep and sd == faces[0] else 0):
            cx = rnd.uniform(x0 + 0.3, x1 - 0.3)
            top = ztop(cx) - 0.05 - 0.006 * i
            pts = [(cx - 0.5, top), (cx + 0.55, top)] + [(cx + 0.55 - 1.05 * j / 5 + rnd.uniform(-0.06, 0.06), top - rnd.uniform(0.4, 1.3)) for j in range(6)]
            N.slab_poly(k, pts, yface, 'mossD' if i % 2 else 'moss', t=0.03 + 0.006 * i, face=out, embed=0.0137 + 0.0061 * i)
        for i in range(vines):
            x = x0 + (i + 0.5) * (x1 - x0) / vines + rnd.uniform(-0.3, 0.3)
            x = min(x1 - 0.1, max(x0 + 0.1, x))
            top = ztop(x)
            L = min(top - z0 - 0.3, rnd.uniform(1.4, 2.8))
            if L < 0.6:
                continue
            a = (x, yface + out * 0.05, top + 0.04)
            b = (x + rnd.uniform(-0.25, 0.25), yface + out * 0.12, top - L)
            k.rope(a, b, 0.06, 0.026, 'liana', n=5, seg=4)
            for j in range(1 + (L > 2.0)):
                t = (j + 0.7) / 2.2
                p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + out * 0.03, a[2] + (b[2] - a[2]) * t)
                FO.droop_cluster(k, rnd, p, math.atan2(out, 0.0) + rnd.uniform(-0.6, 0.6), 0.32, ('leaf3', 'leaf', 'leaf2'), n=4)
        for i in range(roots):
            cx = rnd.uniform(x0 + 0.4, x1 - 0.4)
            cz = min(ztop(cx) - 0.4, rnd.uniform(0.9, 1.6))
            if cz < 0.6:
                continue
            for j in range(2):     # the face burst open round the root: broken chips of plaster and stone
                N.rock(k, rnd, (cx + (j - 0.5) * 0.22, yface + out * 0.06, cz - 0.1 + 0.25 * j), 0.1, 0.07, 0.1, ('plasterD', 'stoneC', 'stoneC'), n=7, top=3,
                       ink=False)
            k.tube([(cx, yface - out * 0.05, cz + 0.2), (cx + 0.04, yface + out * 0.07, cz - 0.1), (cx + rnd.uniform(-0.15, 0.15), yface + out * 0.12, cz * 0.45),
                    (cx + rnd.uniform(-0.3, 0.3), yface + out * 0.38, z0 - 0.05)], 0.055, 'root', seg=6, r1=0.03, ink=False)
            k.tube([(cx + 0.02, yface + out * 0.1, cz * 0.6), (cx + rnd.uniform(0.25, 0.45), yface + out * 0.3, z0 - 0.04)], 0.03, 'root', seg=5, r1=0.015,
                   ink=False)


def window(k, x, z0, w, h, yf, rnd, shutter=True, dark='woodD'):
    """a tall window opening: the dark room beyond, a stone sill and lintel, the frame, one shutter hanging askew"""
    k.rb(x - w / 2 + 0.01, x + w / 2 - 0.01, yf + 0.06, yf + 0.14, z0, z0 + h, dark, ch=0.01, seg=1, ink=False)
    k.rb(x - w / 2 - 0.12, x + w / 2 + 0.12, yf - 0.1, yf + 0.06, z0 - 0.12, z0, 'stoneA', ch=0.02)
    k.rb(x - w / 2 - 0.15, x + w / 2 + 0.15, yf - 0.06, yf + 0.06, z0 + h, z0 + h + 0.2, 'stoneA', ch=0.02)
    for s in (-1, 1):
        k.rb(*sorted((x + s * w / 2, x + s * (w / 2 - 0.06))), yf - 0.02, yf + 0.05, z0 + 0.003, z0 + h - 0.003, 'woodG', ch=0.008, seg=1, ink=False)
    k.rb(x - w / 2 + 0.06, x + w / 2 - 0.06, yf - 0.015, yf + 0.04, z0 + h * 0.6, z0 + h * 0.6 + 0.05, 'woodG', ch=0.008, seg=1, ink=False)
    if shutter:
        ang = rnd.uniform(14, 28)
        k.push(x - w / 2 - 0.02, yf - 0.05, 0)
        k.m.parent = k.m.parent @ mat_trs((0, 0, z0 + h * 0.5), (0, ang, -25))
        k.rb(-w / 2 - 0.02, 0.02, -0.03, 0.03, -h * 0.45, h * 0.45, 'paintT', ch=0.01, seg=1)
        for i in range(4):
            zz = -h * 0.36 + i * h * 0.72 / 3
            k.rb(-w / 2 + 0.03, -0.03, -0.05, -0.028, zz - 0.02, zz + 0.02, 'paintTD', ch=0.004, seg=1, ink=False)
        k.pop()


def column(k, x, y, z, h, rnd, broken=0.0, c='plaster'):
    """a veranda column: a square base, a tapered shaft (fluted), a capital; broken > 0 snaps it that far down"""
    k.rb(x - 0.24, x + 0.24, y - 0.24, y + 0.24, z, z + 0.2, 'stoneA', ch=0.03)
    top = h - broken
    k.lathe([(0.17, 0.0), (0.17, 0.05), (0.15, 0.1), (0.15 - 0.03 * min(1, top / h), top)], c, seg=12, x=x, y=y, z=z + 0.2, rib=(12, 0.06),
            caps=True)
    if broken <= 0:
        k.lathe([(0.13, 0.0), (0.2, 0.12), (0.24, 0.2), (0.24, 0.28), (0.0, 0.28)], 'stoneA', seg=10, x=x, y=y, z=z + 0.2 + top)


def manor(k, ao):
    """Landmark_Manor [20, 8]: the house front (see the module docstring); the veranda (2.4 m) and its twin stairs
    are walkable"""
    k.begin()
    rnd = random.Random(48)
    # the arcaded basement under the veranda: rubble stone, dark arches, the front plinth
    W_ = 3.6
    YS = -2.65                 # the stairs run along the front between y -3.95 and YS
    k.rb(-9.7, 9.7, YS, -0.6, 0.0, TOPV - 0.12, 'stoneC', ch=0.04)
    k.rb(-W_, W_, -3.95, YS + 0.05, 0.0, TOPV - 0.12, 'stoneC', ch=0.04)
    for x in (-2.4, 0.0, 2.4):
        pts = [(x - 0.6, 0.3), (x + 0.6, 0.3), (x + 0.6, 1.3)] + [(x + math.cos(a) * 0.6, 1.3 + math.sin(a) * 0.5) for a in [i / 14 * math.pi for i in range(1, 14)]] + \
              [(x - 0.6, 1.3)]
        N.slab_poly(k, pts, -3.95, 'soilD', t=0.006, embed=0.01)
        ring = [(x + math.cos(a) * 0.62, 1.3 + math.sin(a) * 0.52) for a in [i / 12 * math.pi for i in range(13)]]
        ring += [(x + math.cos(a) * 0.8, 1.3 + math.sin(a) * 0.68) for a in [i / 12 * math.pi for i in range(12, -1, -1)]]
        N.slab_poly(k, ring, -3.95, 'stoneA', t=0.012, embed=0.004)
    # the veranda floor: tiled slabs with a stone nosing
    N.plank_deck(k, -9.7, 9.7, YS, -0.6, TOPV, 0.12, ['tileF', 'tileFB'], along='x', w=0.68, gap=0.01, rnd=rnd)
    N.plank_deck(k, -W_, W_, -3.95, YS - 0.004, TOPV - 0.004, 0.12, ['tileF', 'tileFB'], along='y', w=0.9, gap=0.01, rnd=rnd)
    k.rb(-W_ + 0.02, W_ - 0.02, -4.02, -3.9, TOPV - 0.22, TOPV + 0.02, 'stoneA', ch=0.02)
    k.wcol(-9.7, 9.7, YS, -0.6, 0.0, TOPV)
    k.wcol(-W_, W_, -3.95, YS, 0.0, TOPV)
    # the twin stairs, rising from both ends toward the middle (8 steps, 0.3 m risers, 0.75 m treads)
    n = 8
    run = (9.7 - W_) / n
    for s in (-1, 1):
        prof = [(s * 9.7, 0.0)]
        for i in range(n):
            xa, xb = s * (9.7 - i * run), s * (9.7 - (i + 1) * run)
            z = (i + 1) * TOPV / n
            prof += [(xa, z), (xb, z)]
            k.wcol(min(xa, xb) - 0.02, max(xa, xb) + 0.02, -3.95, YS, 0.0, z)
        prof += [(s * (W_ - 0.3), TOPV - 0.3), (s * 9.4, 0.0)]
        N.side_poly(k, prof, -3.95, YS, 'stoneB')
        # the parapet along the outer side of the flight, its top following the steps, a newel at the foot
        par = [(s * 9.45, 0.0), (s * 9.75, 0.0)]
        for i in range(n):          # the parapet's coping steps up with the flight
            xa, xb = s * (9.75 - i * run), s * (9.75 - (i + 1) * run)
            par += [(xa, (i + 1) * TOPV / n + 0.7), (xb, (i + 1) * TOPV / n + 0.7)]
        par += [(s * W_, TOPV + 1.0), (s * W_, TOPV)]
        N.side_poly(k, par, -4.05, -3.9, 'stoneA')
        for i in range(n):
            xa, xb = s * (9.7 - i * run), s * (9.7 - (i + 1) * run)
            k.col(min(xa, xb), max(xa, xb), -4.05, -3.9, 0.0, (i + 1) * TOPV / n + 0.9)
        newel(k, s * 9.6, -3.98, 1.0)
    balustrade(k, -W_ + 0.1, -1.0, -3.85, TOPV)
    balustrade(k, 1.0, W_ - 0.1, -3.85, TOPV)
    k.col(-W_, -1.0, -4.02, -3.78, TOPV, TOPV + 1.0)
    k.col(1.0, W_, -4.02, -3.78, TOPV, TOPV + 1.0)
    # the facade: piers between tall windows, the doorway (barred by fallen joists), the broken upper storey
    yf = -0.6
    top_l = lambda x: 8.2 - 0.12 * (x + 10) if x < 2 else 6.4 - 0.5 * (x - 2)
    xs = [-10.0, -8.4, -6.6, -4.4, -2.6, -1.0, 1.0, 2.6, 4.4, 6.6, 8.4, 10.0]
    for i in range(0, len(xs) - 1, 2):
        plaster_wall(k, rnd, xs[i], xs[i + 1], yf, yf + 0.35, TOPV - 0.1, top_l, n=3, amp=0.35, patches=1)
    for i in range(1, len(xs) - 1, 2):
        x0, x1 = xs[i], xs[i + 1]
        if x0 == -1.0:
            continue
        plaster_wall(k, rnd, x0 + 0.004, x1 - 0.004, yf, yf + 0.35, TOPV + 3.05, top_l, n=2, amp=0.3, patches=0)
        k.rb(x0 + 0.004, x1 - 0.004, yf + 0.02, yf + 0.33, TOPV - 0.06, TOPV + 0.05, 'stoneA', ch=0.015, seg=1)
        window(k, (x0 + x1) / 2, TOPV + 0.6, x1 - x0 - 0.3, 2.4, yf, rnd, shutter=i % 4 == 1)
    # the doorway: architrave, dark hall, fallen joists across it
    plaster_wall(k, rnd, -0.996, 0.996, yf, yf + 0.35, TOPV + 3.25, top_l, n=2, amp=0.2, patches=0)
    k.rb(-0.85, 0.85, yf + 0.08, yf + 0.3, TOPV - 0.04, TOPV + 3.0, 'woodD', ch=0.01, seg=1, ink=False)
    for s in (-1, 1):
        k.rb(*sorted((s * 0.85, s * 1.05)), yf - 0.08, yf + 0.05, TOPV - 0.02, TOPV + 3.2, 'stoneA', ch=0.02)
    k.rb(-1.1, 1.1, yf - 0.1, yf + 0.07, TOPV + 3.0, TOPV + 3.35, 'stoneA', ch=0.03)
    for (a, b, r) in (((-0.9, yf - 0.3, TOPV + 0.2), (0.8, yf + 0.2, TOPV + 1.4), 0.1), ((0.9, yf - 0.4, TOPV + 0.15), (-0.7, yf + 0.25, TOPV + 0.9), 0.09)):
        N.log(k, a, b, r, 'woodG', 'wood', seg=8)
    k.col(-0.86, 0.86, yf + 0.08, yf + 0.35, TOPV, TOPV + 3.0)
    # the upper storey's floor joists sticking out where the right end fell in, and the rubble mound below
    for i in range(4):
        x = 3.0 + i * 1.6
        N.log(k, (x, yf + 0.3, 6.0 - 0.4 * i), (x + rnd.uniform(-0.3, 0.3), yf - 1.2, 5.4 - 0.5 * i), 0.09, 'woodG', 'wood', seg=7)
    for i in range(6):
        cx = 5.0 + rnd.uniform(-1.8, 3.6)
        N.rock(k, rnd, (cx, -1.6 + rnd.uniform(-0.5, 0.5), TOPV - 0.015 - 0.013 * i), rnd.uniform(0.3, 0.6), rnd.uniform(0.25, 0.5), rnd.uniform(0.25, 0.6),
               ('plaster', 'plasterD', 'stoneC'), n=7, top=3)
    k.col(4.0, 9.0, -2.4, -0.6, TOPV, TOPV + 0.8)
    # the veranda roof: columns (one snapped), the beam, rafters, a slope of tiles still on at the left
    for (x, br) in ((-9.2, 0.0), (-5.5, 0.0), (-2.0, 0.0), (2.0, 0.0), (5.5, 1.6), (9.2, 2.6)):
        column(k, x, -2.7, TOPV, 3.0, rnd, broken=br)
        k.col(x - 0.24, x + 0.24, -2.94, -2.46, TOPV, TOPV + 3.4 - br)
    k.rb(-9.6, 2.4, -2.95, -2.45, TOPV + 3.48, TOPV + 3.8, 'woodG', ch=0.03)
    for i in range(5):
        x = -9.2 + i * 2.4
        N.log(k, (x, -3.1, TOPV + 3.8), (x, -0.5, TOPV + 4.9), 0.07, 'woodG', 'wood', seg=6)
    old = k.m.parent
    ang = math.degrees(math.atan2(1.1, 2.6))
    k.m.parent = old @ mat_trs((-5.0, -1.8, TOPV + 4.25), (ang, 0, 0))
    xs2 = [-4.6 + 0.46 * i for i in range(21)]
    N.relief_slab(k, xs2, [-1.4, -0.7, 0.0, 0.7, 1.4], lambda x, z: 0.05 if int(round((x + 4.6) / 0.46)) % 2 else 0.0, 0.08,
                  lambda xm, zm: 'tileT' if int((zm + 1.4) / 0.7) % 2 else 'tileTD', yf=-0.04, top=False, sides=False)
    k.m.parent = old
    # vines down the facade, a tree grown out of the fallen end, ferns on the sills
    for (x, L) in ((-7.6, 3.5), (-3.4, 4.2), (3.4, 2.8), (6.0, 2.0)):
        k.rope((x, yf - 0.05, top_l(x)), (x + rnd.uniform(-0.3, 0.3), yf - 0.2, top_l(x) - L), 0.1, 0.03, 'liana', n=6, seg=5)
        for j in range(3):
            N.leafy(k, rnd, (x + rnd.uniform(-0.2, 0.2), yf - 0.2, top_l(x) - L * (j + 0.3) / 3), rnd.uniform(0.25, 0.35), ('leaf3', 'leaf', 'leaf2'),
                    lobes=2, n=7, flat=0.55, ink=j == 0)
    og = random.Random(159)
    overgrow(k, og, -9.9, -1.2, yf, yf + 0.35, lambda x: top_l(x) - 0.4, faces=(-1,), vines=2, roots=0, caps=True, z0=TOPV, creep=False)
    overgrow(k, og, 1.2, 9.9, yf, yf + 0.35, lambda x: top_l(x) - 0.4, faces=(-1,), vines=0, roots=0, caps=False, z0=TOPV, creep=False)
    k.col(-10.0, -0.86, yf, yf + 0.35, TOPV, 6.4)
    k.col(0.86, 10.0, yf, yf + 0.35, TOPV, 6.4)
    k.col(-0.86, 0.86, yf, yf + 0.35, TOPV + 3.0, 6.4)
    k.finish('Landmark_Manor', ao=ao)
    # the tree growing out of the fallen east end (its own piece, placed with the manor)
    k.begin()
    import foliage as FO
    FO.soft_tree(k, random.Random(47), 7.6, -1.3, 6.5, 3.2, ('leaf3', 'leaf', 'leafD'), 'bark', limbs=3, lean=(0.6, -0.4), z0=TOPV, tr=0.22,
                 bark2='trunk2', droops=7)
    k.col(7.3, 7.9, -1.6, -1.0, TOPV, TOPV + 4.0)
    k.finish('Landmark_ManorTree', ao=ao)


def glasshouse(k, ao):
    """Landmark_Glasshouse [12, 12]: the conservatory ruin (see the module docstring)"""
    k.begin()
    rnd = random.Random(49)
    # the base wall with two entrances (front and back)
    for (x0, x1, y0, y1) in ((-5.1, -1.2, -5.5, -5.1), (1.2, 5.1, -5.5, -5.1), (-5.1, -1.2, 5.1, 5.5), (1.2, 5.1, 5.1, 5.5), (-5.5, -5.1, -5.5, 5.5),
                             (5.1, 5.5, -5.5, 5.5)):
        k.rb(x0, x1, y0, y1, 0.0, 0.8, 'stoneB', ch=0.04)
        side = (x1 - x0) < 1.0
        k.rb(x0 - (0.04 if side else 0.0), x1 + (0.04 if side else 0.0), y0 - 0.04, y1 + 0.04, 0.8 + (0.012 if side else 0.0), 0.9 + (0.012 if side else 0.0),
             'stoneA', ch=0.02)
        k.col(x0, x1, y0, y1, 0.0, 0.9)
    # the iron vault: ribs across X every 1.4 m (two bent), the ridge and purlins, a few panes
    ribs = []
    for i in range(8):
        y = -4.9 + i * 1.4
        pts = []
        for j in range(9):
            a = math.pi * j / 8
            bend = (0.6 if i == 5 and j > 5 else 0.0)
            pts.append((-5.3 * math.cos(a), y + bend * (j - 5) * 0.2, 0.9 + 4.2 * math.sin(a) - bend * (j - 5) * 0.6))
        if i == 2:
            pts = pts[:5]
        k.tube(pts, 0.06, 'iron', seg=6)
        ribs.append(pts)
    for j in (2, 4, 6):
        a = math.pi * j / 8
        k.tube([(-5.3 * math.cos(a), -4.9, 0.9 + 4.2 * math.sin(a)), (-5.3 * math.cos(a), 4.9 if j != 6 else 1.0, 0.9 + 4.2 * math.sin(a))], 0.045, 'ironR',
               seg=6, ink=False)
    # the strangler fig up through the middle: buttress roots, a fluted trunk, a wide crown over the ribs
    for i in range(6):
        a = i / 6 * 2 * math.pi + 0.2
        k.tube([(math.cos(a) * 0.4, math.sin(a) * 0.4, 1.2), (math.cos(a) * 1.2, math.sin(a) * 1.2, 0.4), (math.cos(a) * 2.0, math.sin(a) * 2.0, -0.05)],
               0.16, 'root', seg=6, r1=0.06)
    N.branchy_tree(k, rnd, 0.0, 0.0, 9.5, 4.5, ('leaf3', 'leaf', 'leafD'), 'bark', limbs=4, lean=(0.4, 0.3), tr=0.55, gnarl=0.4, bark2='trunk2', dense=True)
    k.col(-0.6, 0.6, -0.6, 0.6, 0.0, 6.0)
    # potting benches with clay pots, a toppled one
    for (x, y, rot) in ((-3.6, -2.0, 0), (3.6, 2.0, 0), (3.5, -2.6, 20)):
        k.push(x, y, rot)
        k.rb(-0.45, 0.45, -1.2, 1.2, 0.8, 0.88, 'woodG', ch=0.015)
        for (lx, ly) in ((-0.38, -1.1), (0.38, -1.1), (-0.38, 1.1), (0.38, 1.1)):
            k.rb(lx - 0.04, lx + 0.04, ly - 0.04, ly + 0.04, 0.0, 0.8, 'woodD', ch=0.01, seg=1)
        for j in range(3):
            N.pot(k, 0.0, -0.7 + j * 0.7, 0.88, 0.16, 0.28, 'clay', band='tileTD', kind=1, seg=10)
            N.leafy(k, rnd, (0.0, -0.7 + j * 0.7, 1.3), 0.18, ('leaf3', 'leaf', 'leaf2'), lobes=2, n=7, flat=0.6, ink=False)
        k.pop()
        k.col(x - 0.5, x + 0.5, y - 1.25, y + 1.25, 0.0, 0.9)
    for i in range(10):
        x, y = rnd.uniform(-4.5, 4.5), rnd.uniform(-4.5, 4.5)
        if abs(x) < 1.5 and abs(y) < 1.5:
            continue
        a = rnd.uniform(0, math.pi)
        k.poly([(x, y, 0.012 + 0.001 * i), (x + 0.3 * math.cos(a), y + 0.3 * math.sin(a), 0.012 + 0.001 * i), (x + 0.1, y + 0.18, 0.012 + 0.001 * i)], 'glass',
               (0, 0, 1))
    k.finish('Landmark_Glasshouse', ao=ao)


def ruin_corner(k, ao):
    """Ruin_Corner [6, 6]: two broken walls of a fallen room in an L: plaster over brick, a window, a doorway gap, the
    fireplace with its mantel, a beam fallen across, the tiled floor showing through the leaves"""
    k.begin()
    rnd = random.Random(51)
    plaster_wall(k, rnd, -3.0, 0.4, 2.6, 2.9, 0.0, lambda x: 3.2 - 0.25 * (x + 3.0), n=5, amp=0.4, patches=2)
    plaster_wall(k, rnd, 1.6, 3.0, 2.6, 2.9, 0.0, lambda x: 1.6, n=2, amp=0.3, patches=0)
    og = random.Random(151)
    overgrow(k, og, -2.9, 0.3, 2.6, 2.9, lambda x: 3.2 - 0.25 * (x + 3.0) - 0.45, vines=1, roots=1)
    overgrow(k, og, 1.7, 2.9, 2.6, 2.9, lambda x: 1.6 - 0.3, faces=(-1,), vines=0, roots=0, creep=False)
    k.push(0, 0, 90)
    plaster_wall(k, rnd, -2.9, -0.6, 2.6, 2.9, 0.0, lambda x: 3.0 + 0.2 * (x + 2.9), n=4, amp=0.4, patches=1)
    plaster_wall(k, rnd, 0.6, 3.0, 2.6, 2.9, 0.0, lambda x: 2.6 - 0.5 * (x - 0.6), n=4, amp=0.4, patches=1)
    overgrow(k, og, -2.8, -0.7, 2.6, 2.9, lambda x: 3.0 + 0.2 * (x + 2.9) - 0.45, faces=(1,), vines=1, roots=1)
    overgrow(k, og, 0.7, 2.9, 2.6, 2.9, lambda x: 2.6 - 0.5 * (x - 0.6) - 0.45, faces=(-1,), vines=1, roots=0, creep=False)
    k.pop()
    # the fireplace on the back wall
    k.rb(-2.2, -0.6, 2.2, 2.6, 0.0, 1.3, 'stoneA', ch=0.03)
    k.rb(-1.85, -0.95, 2.18, 2.5, 0.08, 0.95, 'soilD', ch=0.01, seg=1, ink=False)
    k.rb(-2.35, -0.45, 2.1, 2.6, 1.3, 1.42, 'stoneB', ch=0.02)
    N.pot(k, -2.0, 2.3, 1.42, 0.09, 0.22, 'brass', kind=1, seg=8)
    # the beam and the floor tiles
    N.log(k, (-2.6, -1.0, 0.0), (1.2, 2.3, 1.7), 0.13, 'woodG', 'wood', seg=8)
    for i in range(14):
        x, y = rnd.uniform(-2.5, 2.2), rnd.uniform(-2.5, 2.2)
        k.rb(x - 0.27, x + 0.27, y - 0.27, y + 0.27, 0.004 * i, 0.015 + 0.004 * i, 'tileF' if i % 3 else 'tileFB', ch=0.006, seg=1, ink=False)
    for i in range(3):
        N.rock(k, rnd, (rnd.uniform(-1.5, 1.5), rnd.uniform(-1.0, 1.5), 0.0), 0.3, 0.25, 0.3, ('plaster', 'plasterD', 'stoneC'), n=7, top=3)
    k.col(-3.0, 3.0, 2.6, 2.9, 0.0, 1.6)
    k.col(-3.0, 0.4, 2.6, 2.9, 1.6, 3.2)
    k.col(-2.9, -2.6, -2.9, 3.0, 0.0, 2.6)
    k.col(-2.2, -0.6, 2.1, 2.6, 0.0, 1.42)
    k.finish('Ruin_Corner', ao=ao)


def ruin_wall(k, ao):
    """Ruin_Wall [6, 2]: a straight broken wall with an arched window, a stone buttress and a vine"""
    k.begin()
    rnd = random.Random(53)
    plaster_wall(k, rnd, -3.0, -0.75, -0.15, 0.15, 0.0, lambda x: 3.6 - 0.3 * (x + 3.0), n=4, amp=0.3, patches=1, col='plasterD')
    plaster_wall(k, rnd, 0.75, 3.0, -0.15, 0.15, 0.0, lambda x: 2.9 - 0.5 * (x - 0.75), n=4, amp=0.3, patches=1, col='plasterD')
    N.side_poly(k, [(-0.75, 0.0), (0.75, 0.0), (0.75, 0.9), (-0.75, 0.9)], -0.15, 0.15, 'plasterD')
    arch = [(-0.75, 2.4)] + [(math.cos(a) * -0.75, 2.4 + math.sin(a) * 0.6) for a in [i / 16 * math.pi for i in range(1, 16)]] + [(0.75, 2.4), (0.75, 3.2),
                                                                                                                    (-0.75, 3.2)]
    N.side_poly(k, arch, -0.15, 0.15, 'plasterD')
    k.rb(-0.85, 0.85, -0.25, 0.25, 0.8, 0.92, 'stoneA', ch=0.02)
    k.rb(2.0, 2.6, -0.85, -0.15, 0.0, 1.8, 'stoneB', ch=0.04)
    k.prism([(-0.85, 1.8), (-0.15, 1.8), (-0.15, 2.6), (-0.2, 2.62), (-0.25, 2.58), (-0.35, 2.47), (-0.45, 2.36), (-0.55, 2.23), (-0.65, 2.1),
             (-0.73, 2.0), (-0.8, 1.9), (-0.84, 1.86), (-0.87, 1.84)], 2.0, 2.6, 'stoneA')
    k.rope((-1.8, -0.2, 3.7), (-1.6, -0.3, 1.0), 0.08, 0.03, 'liana', n=6, seg=5)
    for j in range(3):
        N.leafy(k, rnd, (-1.7, -0.32, 3.4 - j * 0.8), 0.3, ('leaf3', 'leaf', 'leaf2'), lobes=2, n=7, flat=0.55, ink=j == 0)
    # a strangler fig has the west end: its trunk of fused roots behind the wall, roots gripping over the broken top and
    # down both faces into the ground
    k.tube([(-2.3, 0.75, -0.1), (-2.2, 0.62, 1.6), (-2.25, 0.5, 3.4), (-2.1, 0.45, 4.6)], 0.26, 'root', seg=7, r1=0.18)
    for i, (x, sd) in enumerate(((-2.75, -1), (-2.45, -1), (-2.05, -1), (-1.55, -1), (-2.6, 1), (-1.8, 1))):
        top = 3.6 - 0.3 * (x + 3.0) + 0.06
        y1 = sd * 0.21
        k.tube([(-2.2, 0.45, 3.2 + 0.1 * i), (x, sd * 0.05 + 0.02, top + 0.08), (x + 0.08 * sd, y1, top - 0.6), (x - 0.06, y1 + sd * 0.02, 1.2),
                (x + 0.1, y1 + sd * 0.3, -0.05)], 0.055 - 0.004 * i, 'root', seg=5, ink=i < 2)
    import foliage as FO
    FO.crown(k, rnd, (-2.1, 0.45, 4.7), 0.95, 0.8, ('leaf3', 'leaf', 'leafD'), skirt=4, ring=1, droops=4, n=12)
    og = random.Random(153)
    overgrow(k, og, -1.5, -0.8, -0.15, 0.15, lambda x: 3.6 - 0.3 * (x + 3.0) - 0.42, vines=1, roots=0)
    overgrow(k, og, 0.8, 2.95, -0.15, 0.15, lambda x: 2.9 - 0.5 * (x - 0.75) - 0.42, vines=2, roots=1)
    k.col(-3.0, 3.0, -0.15, 0.15, 0.0, 2.9)
    k.col(2.0, 2.6, -0.85, -0.15, 0.0, 1.8)
    k.col(-2.55, -1.95, 0.25, 0.85, 0.0, 4.4)
    k.finish('Ruin_Wall', ao=ao)


def ruin_arch(k, ao):
    """Ruin_Arch [4, 2]: a doorway left standing: stone jambs and arch, the frame, the door hanging off one hinge"""
    k.begin()
    rnd = random.Random(55)
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.75, s * 1.6))
        plaster_wall(k, rnd, x0, x1, -0.2, 0.2, 0.0, lambda x: 3.4, n=2, amp=0.35, patches=1)
        k.rb(*sorted((s * 0.62, s * 0.78)), -0.26, 0.26, 0.0, 2.5, 'stoneA', ch=0.03)
    N.side_poly(k, jagged(-0.78, 0.78, 2.52, lambda x: 3.35, rnd, 9, 0.12), -0.19, 0.19, 'plaster')
    for i in range(7):
        a0, a1 = math.pi * i / 7, math.pi * (i + 1) / 7
        poly = [(-math.cos(a0) * 0.62, 2.5 + math.sin(a0) * 0.45), (-math.cos(a1) * 0.62, 2.5 + math.sin(a1) * 0.45),
                (-math.cos(a1) * 0.9, 2.5 + math.sin(a1) * 0.65), (-math.cos(a0) * 0.9, 2.5 + math.sin(a0) * 0.65)]
        N.slab_poly(k, poly, -0.2, STONES[i % 3] if i != 3 else 'stoneA', t=0.06, embed=0.02, ink=True)
    k.push(0.6, -0.3, -38)
    k.rb(-1.15, -0.02, -0.04, 0.04, 0.05, 2.35, 'paintT', ch=0.015)
    for (za, zb) in ((0.2, 1.1), (1.3, 2.2)):
        k.rb(-1.05, -0.12, -0.065, -0.04, za, zb, 'paintTD', ch=0.006, seg=2, ink=False)
    k.cylr(-0.95, -0.07, 1.2, 0.035, 0.03, 'brass', seg=8, rot=(90, 0, 0), ink=False)
    k.pop()
    og = random.Random(155)
    overgrow(k, og, 0.8, 1.6, -0.2, 0.2, lambda x: 3.4 - 0.4, vines=1, roots=1)
    overgrow(k, og, -1.6, -0.8, -0.2, 0.2, lambda x: 3.4 - 0.4, faces=(1,), vines=1, roots=0)
    overgrow(k, og, -0.7, 0.7, -0.19, 0.19, lambda x: 3.35 - 0.2, vines=1, roots=0)
    k.col(-1.6, -0.62, -0.26, 0.26, 0.0, 3.4)
    k.col(0.62, 1.6, -0.26, 0.26, 0.0, 3.4)
    k.col(-0.78, 0.78, -0.2, 0.2, 2.5, 3.3)
    k.finish('Ruin_Arch', ao=ao)


def terrace(k, ao):
    """Terrace [10, 6]: a garden terrace: the stone retaining wall, five steps up the middle, the balustrade along its
    edge (open at the steps), urns at the corners, ferns over the wall; the top (1.5 m) is walkable"""
    k.begin()
    rnd = random.Random(57)
    zs = [0.0, 0.3, 0.33, 0.7, 1.03, 1.06, 1.4, 1.5]
    for (x0, x1) in ((-5.0, -1.0), (1.0, 5.0)):
        k.push((x0 + x1) / 2, -0.5, 0)
        hw = (x1 - x0) / 2
        N.relief_slab(k, [-hw, -hw + 0.5, -0.5 * hw, 0.0, 0.5 * hw, hw - 0.5, hw], zs, lambda x, z: 0.03 if z in (0.7, 1.4) else 0.0, 0.1,
                      lambda xm, zm: 'mortar' if 0.3 < zm < 0.33 or 1.03 < zm < 1.06 else STONES[int((xm + hw) * 1.3 + zm * 3) % 3], yf=0.0,
                      top=False, sides=True)
        k.pop()
    k.rb(-4.97, 4.97, -0.45, 3.0, 0.0, TOPT - 0.1, 'soil', ch=0.04, ink=False)
    N.plank_deck(k, -5.0, 5.0, -0.5, 3.0, TOPT, 0.1, ['gravel', 'stoneA'], along='y', w=0.7, gap=0.03, rnd=rnd)
    k.wcol(-5.0, 5.0, -0.5, 3.0, 0.0, TOPT)
    # the steps (0.3 m risers, 0.5 m treads) from the front up to the top
    for i in range(5):
        y0 = -3.0 + i * 0.5
        z = (i + 1) * 0.3
        k.rb(-1.0, 1.0, y0, -0.5, z - 0.3 + (0.0 if i == 0 else 0.004), z, STONES[i % 3], ch=0.025)
        k.wcol(-1.0, 1.0, y0, -0.5, 0.0, z)
    for s in (-1, 1):
        k.rb(*sorted((s * 1.0, s * 1.2)), -3.0, -0.5, 0.0, TOPT + 0.1, 'stoneB', ch=0.03)
        newel(k, s * 1.1, -2.9, TOPT + 0.1)
    balustrade(k, -5.0, -1.2, -0.45, TOPT)
    balustrade(k, 1.2, 5.0, -0.45, TOPT)
    k.col(-5.0, -1.2, -0.6, -0.3, TOPT, TOPT + 1.0)
    k.col(1.2, 5.0, -0.6, -0.3, TOPT, TOPT + 1.0)
    k.col(-5.0, -1.0, -0.6, -0.5, 0.0, TOPT)
    k.col(1.0, 5.0, -0.6, -0.5, 0.0, TOPT)
    for s in (-1, 1):
        k.col(*sorted((s * 1.0, s * 1.2)), -3.0, -0.5, 0.0, TOPT + 0.1)
    for x in (-4.4, 4.4):
        W.urn(k, x, -0.2, TOPT, 0.3)
        N.leafy(k, rnd, (x, -0.2, TOPT + 0.78), 0.32, ('leaf3', 'leaf', 'leaf2'), lobes=3, n=8, flat=0.6)
    for x in (-3.0, 2.6):
        for i in range(3):
            UE.frond(k, (x + 0.2 * i, -0.45 - 0.03 * i, TOPT + 0.05 + 0.1 * i), -math.pi / 2 + 0.11 + (i - 1) * 0.6, 0.9, 0.2, 0.75, 0.14, 7, 'frond2',
                     ('frond', 'leaf3'))
    og = random.Random(157)
    overgrow(k, og, -4.9, -1.3, -0.5, 3.0, lambda x: TOPT, faces=(-1,), vines=1, roots=1, caps=False)
    overgrow(k, og, 1.3, 4.9, -0.5, 3.0, lambda x: TOPT, faces=(-1,), vines=1, roots=1, caps=False)
    k.finish('Terrace', ao=ao)


def newel(k, x, y, z):
    """a stone newel cap with a squat ball finial, standing at z"""
    k.rb(x - 0.12, x + 0.12, y - 0.12, y + 0.12, z, z + 0.06, 'stoneA', ch=0.02, seg=1)
    k.lathe([(0.0, 0.0), (0.08, 0.0), (0.05, 0.05), (0.11, 0.15), (0.08, 0.25), (0.0, 0.28)], 'stoneA', seg=10, x=x, y=y, z=z + 0.06)


def fountain(k, ao):
    """Fountain [5, 5]: a tiered fountain: an octagonal basin with a moulded rim and its lily pond, the pedestal, the
    upper bowl and finial, moss and ferns, a frog-green pad or two"""
    k.begin()
    rnd = random.Random(59)
    k.lathe([(0.0, 0.0), (2.4, 0.0), (2.4, 0.5), (2.32, 0.6), (2.15, 0.6), (2.15, 0.25), (0.0, 0.25)], lambda i: 'stoneA' if i in (2, 3) else 'stoneB',
            seg=8, a0=math.pi / 8)
    k.lathe([(2.17, 0.0), (2.17, 0.19), (1.7, 0.186), (1.25, 0.19), (0.8, 0.186), (0.0, 0.19)], lambda i: 'pool' if i % 2 else 'poolD', seg=16, z=0.26,
            ink=False, caps=False)
    for i in range(6):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(0.8, 1.8)
        k.cylr(math.cos(a) * r, math.sin(a) * r, 0.455, rnd.uniform(0.14, 0.24), 0.012, 'leaf3' if i % 2 else 'leaf', seg=10, ink=False)
    k.lathe([(0.0, 0.0), (0.4, 0.0), (0.3, 0.3), (0.22, 1.1), (0.3, 1.3), (0.9, 1.5), (1.0, 1.65), (0.9, 1.7), (0.0, 1.6)],
            lambda i: 'stoneA' if i >= 4 else 'stoneB', seg=12, z=0.25, rib=(12, 0.05))
    k.cylr(0.0, 0.0, 1.8, 0.85, 0.02, 'pool', seg=12, ink=False)
    k.lathe([(0.12, 0.0), (0.1, 0.4), (0.2, 0.55), (0.12, 0.7), (0.0, 0.8)], 'stoneA', seg=10, z=1.85)
    N.leafy(k, rnd, (1.9, -0.8, 0.6), 0.3, ('moss', 'mossD', 'mossD'), lobes=2, n=7, flat=0.45, ink=False)
    for i in range(5):
        UE.frond(k, (-1.8, 1.2, 0.5), math.pi * 0.75 + (i - 2) * 0.45, 0.8, 0.25, 0.6, 0.13, 6, 'frond2', ('frond', 'leaf3'))
    k.col(-2.4, 2.4, -2.4, 2.4, 0.0, 0.6)
    k.col(-0.4, 0.4, -0.4, 0.4, 0.6, 2.6)
    k.finish('Fountain', ao=ao)


def fallen_column(k, ao):
    """ColumnFallen [3, 1]: a garden portico column lying in three drums, its capital broken off"""
    k.begin()
    rnd = random.Random(61)
    x = -1.4
    for i, L in enumerate((0.9, 0.8, 0.7)):
        k.lathe([(0.24, 0.0), (0.24, L)], 'plaster', seg=12, x=x, y=rnd.uniform(-0.05, 0.05), z=0.24, rot=(0, 90, rnd.uniform(-8, 8)), rib=(12, 0.07))
        x += L + 0.06
    k.rb(x + 0.05, x + 0.55, -0.32, 0.32, 0.0, 0.42, 'stoneA', ch=0.05)
    k.lathe([(0.24, 0.0), (0.3, 0.1), (0.3, 0.16), (0.0, 0.16)], 'stoneA', seg=12, x=x + 0.3, y=0.0, z=0.42)
    N.leafy(k, rnd, (-0.2, 0.3, 0.3), 0.25, ('moss', 'mossD', 'mossD'), lobes=2, n=7, flat=0.45, ink=False)
    k.col(-1.4, x + 0.55, -0.35, 0.35, 0.0, 0.5)
    k.finish('ColumnFallen', ao=ao)


def rubble(k, ao):
    """Rubble [2, 2]: a heap of fallen masonry: dressed stones, plaster lumps, bricks, a splintered joist"""
    k.begin()
    rnd = random.Random(63)
    for i in range(6):
        a = i / 6 * 2 * math.pi
        r = 0.55 if i % 2 else 0.25
        N.rock(k, rnd, (math.cos(a) * r, math.sin(a) * r, 0.0), rnd.uniform(0.3, 0.45), rnd.uniform(0.25, 0.4), rnd.uniform(0.3, 0.6),
               (STONES[i % 3], STONES[(i + 1) % 3], 'stoneC'), n=7, top=3)
    for i in range(4):
        x, y = rnd.uniform(-0.7, 0.7), rnd.uniform(-0.7, 0.7)
        k.rbr(x, y, 0.06, 0.22, 0.11, 0.07, 'brickR', rot=(0, 0, rnd.uniform(0, 180)), ch=0.012)
    N.log(k, (-0.9, -0.6, 0.05), (0.7, 0.5, 0.75), 0.08, 'woodG', 'wood', seg=7)
    k.col(-0.8, 0.8, -0.8, 0.8, 0.0, 0.7)
    k.finish('Rubble', ao=ao)


def build(k, ao):
    manor(k, ao)
    glasshouse(k, ao)
    ruin_corner(k, ao)
    ruin_wall(k, ao)
    ruin_arch(k, ao)
    terrace(k, ao)
    fountain(k, ao)
    fallen_column(k, ao)
    rubble(k, ao)
