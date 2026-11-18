"""kit-lighthouse, the headland's life: granite tors with the gulls on them, boulders and heather breaking the turf,
flagstones set in the worn path, the keepers' garden with its washing line, nets drying by the cottages, the rusting
cliff winch, and the boathouse at the foot of the cliff with its slipway and the steps cut down to it (seen over the
edge). Built on nm_kit.py / nm58_kit.py by fam_kit_lighthouse.py."""
import math
import random

import nm_kit as N
import nm58_kit as X
import upgrade_shapes_e as UE

LEAF = UE.leafcol('turfL', 'turf', 'turf2')
GORSE = UE.leafcol('gorse', 'turf2', 'turf2')
HEATH = UE.leafcol('heather', 'turf2', 'earth')
BRACK = UE.leafcol('bracken', 'earth', 'turf2')
GRAN = ('lichenG', 'granite', 'graniteD')


def gull(k, x, y, z, yaw=0.0, s=1.0):
    """a herring gull standing on a rock: the white body, the grey back and wings folded, the yellow bill, the legs"""
    k.push(x, y, yaw, z=z)
    pts = [(-0.16 * s, 0.0, 0.1 * s), (0.14 * s, 0.0, 0.1 * s), (0.0, -0.07 * s, 0.1 * s), (0.0, 0.07 * s, 0.1 * s), (-0.1 * s, 0.0, 0.2 * s),
           (0.1 * s, 0.0, 0.2 * s), (0.0, -0.06 * s, 0.18 * s), (0.0, 0.06 * s, 0.18 * s), (0.18 * s, 0.0, 0.26 * s), (0.13 * s, 0.0, 0.3 * s)]
    k.hull(pts, lambda f: 'graniteL' if f.normal.z > 0.5 else 'white', ink=False)
    k.hull([(0.17 * s, -0.03 * s, 0.25 * s), (0.17 * s, 0.03 * s, 0.25 * s), (0.22 * s, 0.0, 0.32 * s), (0.12 * s, 0.0, 0.32 * s), (0.15 * s, 0.0, 0.36 * s)],
           'white', ink=False)
    k.hull([(0.22 * s, -0.01 * s, 0.31 * s), (0.22 * s, 0.01 * s, 0.31 * s), (0.29 * s, 0.0, 0.305 * s), (0.22 * s, 0.0, 0.33 * s)], 'lichen', ink=False)
    for dy in (-0.03, 0.03):
        k.tube([(0.0, dy * s, 0.1 * s), (0.01, dy * s, 0.0)], 0.008 * s, 'ochre', seg=3, ink=False)
    k.pop()


def tors(k, ao):
    """Tor_A (4 x 3) / Tor_B (3 x 3): a granite tor breaking the turf, split along its joints into stacked blocks with
    rounded edges, lichen on the tops, a clitter of fallen boulders round it, thrift and turf in the cracks, gulls on
    the highest block; Boulders (2 x 2): two or three boulders half sunk in the turf"""
    for name, seed, sz, gulls in (('Tor_A', 31, 1.5, 2), ('Tor_B', 37, 1.15, 1)):
        k.begin()
        rnd = random.Random(seed)
        # the stacked blocks: a broad base, a second tier set back, a capstone
        X.crag(k, rnd, (0.0, 0.0, -0.15), sz * 1.25, sz * 0.9, sz * 0.9, ('graniteL', 'granite', 'graniteD'), rings=4, n=12)
        X.crag(k, rnd, (sz * 0.2, sz * 0.1, sz * 0.72), sz * 0.85, sz * 0.62, sz * 0.75, ('lichen', 'graniteL', 'granite'), rings=4, n=10)
        X.crag(k, rnd, (sz * 0.35, -sz * 0.05, sz * 1.42), sz * 0.5, sz * 0.42, sz * 0.5, ('graniteL', 'granite', 'graniteD'), rings=3, n=9)
        X.crag(k, rnd, (-sz * 0.95, sz * 0.4, -0.22), sz * 0.55, sz * 0.48, sz * 0.62, GRAN, rings=3, n=9)
        for i in range(4):     # the clitter
            a = rnd.uniform(0, 6.28)
            r = sz * rnd.uniform(1.25, 1.6)
            N.rock(k, rnd, (math.cos(a) * r, math.sin(a) * r * 0.8, -0.08), rnd.uniform(0.18, 0.32), 0.24, rnd.uniform(0.15, 0.3), GRAN, n=7, top=3, ink=False)
        for i in range(4):
            a = rnd.uniform(0, 6.28)
            UE.clump(k, rnd, (math.cos(a) * sz * 1.05, math.sin(a) * sz * 0.85, 0.04), 0.2, LEAF, lobes=2, n=7, flat=0.5, ink=False)
        for i in range(gulls):
            gull(k, sz * 0.35 + i * 0.25, -sz * 0.05 + i * 0.12, sz * 1.86 - 0.08, yaw=rnd.uniform(0, 360), s=1.1)
        k.col(-sz * 1.2, sz * 1.2, -sz * 0.85, sz * 0.85, 0.0, sz * 1.6)
        k.finish(name, ao=ao)
    k.begin()
    rnd = random.Random(41)
    for (x, y, r, h) in ((-0.35, -0.2, 0.55, 0.6), (0.45, 0.25, 0.4, 0.45), (0.1, 0.6, 0.25, 0.3)):
        X.crag(k, rnd, (x, y, -0.12 - 0.03 * r), r, r * 0.85, h, GRAN, rings=3, n=9, ink=r > 0.3)
    UE.clump(k, rnd, (0.6, -0.5, 0.03), 0.22, HEATH, lobes=2, n=7, flat=0.55, ink=False)
    k.col(-0.85, 0.85, -0.65, 0.75, 0.0, 0.55)
    k.finish('Boulders', ao=ao)


def heather(k, ao):
    """Heather_A / _B (2 x 2, no collision): a cushion of heather in flower, bracken fronds and a little gorse"""
    for name, seed, fc in (('Heather_A', 43, HEATH), ('Heather_B', 47, BRACK)):
        k.begin()
        rnd = random.Random(seed)
        for i in range(5):
            a = i / 5 * 6.28 + rnd.uniform(-0.3, 0.3)
            r = rnd.uniform(0.25, 0.65)
            UE.clump(k, rnd, (math.cos(a) * r, math.sin(a) * r, 0.1), rnd.uniform(0.22, 0.34), fc if i % 3 else HEATH, lobes=2, n=8, flat=0.5,
                     ink=i == 0)
        UE.clump(k, rnd, (0.5, 0.45, 0.2), 0.26, GORSE, lobes=2, n=8, flat=0.7, ink=False)
        k.finish(name, ao=ao)


def flags(k, ao):
    """Flags_A / _B (2 x 2, walked over): granite flagstones set in the worn path, turf grown up round their edges"""
    for name, seed in (('Flags_A', 51), ('Flags_B', 53)):
        k.begin()
        rnd = random.Random(seed)
        spots = ((-0.45, -0.4), (0.4, -0.25), (-0.2, 0.45), (0.55, 0.55))
        for i, (x, y) in enumerate(spots):
            pts = []
            for j in range(7):
                a = j / 7 * 6.28 + rnd.uniform(-0.2, 0.2)
                q = rnd.uniform(0.28, 0.4)
                pts.append((x + math.cos(a) * q, y + math.sin(a) * q * 0.8))
            k.plate(pts, -0.06, 0.03 + 0.008 * i, 'graniteL' if i % 2 else 'granite', ink=False)
        for i in range(3):
            UE.clump(k, rnd, (rnd.uniform(-0.8, 0.8), rnd.uniform(-0.8, 0.8), 0.02), 0.1, LEAF, lobes=1, n=6, flat=0.4, ink=False)
        k.finish(name, ao=ao)


def garden(k, ao):
    """Garden (6 x 4): the keepers' kitchen garden in a low dry-stone kerb: rows of cabbages and potatoes in dug earth,
    bean poles, a water butt, and the washing line on its two posts with sheets and shirts blowing"""
    k.begin()
    rnd = random.Random(57)
    L, D = 2.9, 1.9
    for (x0, x1, y0, y1) in ((-L, L, -D, -D + 0.3), (-L, L, D - 0.3, D), (-L, -L + 0.3, -D + 0.3, D - 0.3), (L - 0.3, L, -D + 0.3, -0.6)):
        n = max(2, int(max(x1 - x0, y1 - y0) / 0.4))
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            if x1 - x0 > y1 - y0:
                c = ((x0 + (x1 - x0) * (t0 + t1) / 2), (y0 + y1) / 2)
            else:
                c = ((x0 + x1) / 2, (y0 + (y1 - y0) * (t0 + t1) / 2))
            N.rock(k, rnd, (c[0], c[1], -0.06), 0.2, 0.16, rnd.uniform(0.32, 0.42), ('graniteL', 'granite', 'graniteD'), n=6, top=3, ink=False)
    k.rb(-L + 0.32, L - 0.32, -D + 0.32, D - 0.32, -0.05, 0.06, 'earth', ch=0.03, ink=False)
    for j in range(4):
        y = -D + 0.75 + j * 0.62
        for i in range(8):
            x = -L + 0.7 + i * 0.6 + rnd.uniform(-0.05, 0.05)
            UE.clump(k, rnd, (x, y, 0.16), 0.17 if j < 2 else 0.12, LEAF if j < 2 else UE.leafcol('turf', 'turf2', 'earth'), lobes=2, n=7, flat=0.6,
                     ink=False)
    for i in range(4):
        x = 1.2 + i * 0.35
        k.tube([(x, D - 0.75, 0.0), (x + 0.05, D - 0.65, 1.6)], 0.012, 'woodD', seg=4, ink=False)
    N.barrel(k, -L + 0.65, -D + 0.75, 0.3, 0.85, 'wood', 'iron', lid='woodD')
    # the washing line
    for x in (-2.4, 2.4):
        k.lathe([(0.05, 0.0), (0.05, 2.1), (0.0, 2.14)], 'woodD', seg=6, x=x, y=-D - 0.35, z=-0.05)
    k.tube([(-2.4, -D - 0.35, 2.0), (0.0, -D - 0.35, 1.9), (2.4, -D - 0.35, 2.0)], 0.006, 'rope', seg=3, ink=False)
    for i, (x0, w, h, c) in enumerate(((-2.1, 0.9, 1.0, 'white'), (-1.0, 0.45, 0.6, 'flagB'), (-0.4, 0.45, 0.62, 'canvas'), (0.25, 1.0, 1.05, 'white'),
                                       (1.45, 0.4, 0.55, 'flagR'))):
        z1 = 1.94 - 0.04 * math.sin((x0 + w / 2) / 2.4 * math.pi / 2)
        pts = [(x0, z1), (x0 + w, z1), (x0 + w + 0.08, z1 - h), (x0 + w * 0.5, z1 - h - 0.06), (x0 + 0.05, z1 - h + 0.02)]
        N.side_poly(k, pts, -D - 0.37 - 0.004 * i, -D - 0.34 - 0.004 * i, c, ink=i in (0, 3))
        k.rb(x0 + 0.05, x0 + 0.09, -D - 0.39, -D - 0.31, z1 - 0.03, z1 + 0.04, 'woodD', ch=0.0, ink=False)
    for (x0, x1, y0, y1) in ((-L, L, -D, -D + 0.3), (-L, L, D - 0.3, D), (-L, -L + 0.3, -D, D), (L - 0.3, L, -D, -0.6)):
        k.col(x0, x1, y0, y1, 0.0, 0.42)     # the kerb only: the beds inside are walked through
    k.col(-2.45, -2.35, -D - 0.4, -D - 0.3, 0.0, 2.1)
    k.col(2.35, 2.45, -D - 0.4, -D - 0.3, 0.0, 2.1)
    k.finish('Garden', ao=ao)


def nets(k, ao):
    """Nets (3 x 2): a drying frame of driftwood poles with a fishing net hung over its rail, cork floats along its
    head rope, a heap of net with buoys at its foot, an oar leaning on it"""
    k.begin()
    rnd = random.Random(59)
    for x in (-1.3, 1.3):
        k.tube([(x, -0.35, -0.05), (x, 0.0, 1.9)], 0.05, 'woodD', seg=6)
        k.tube([(x, 0.35, -0.05), (x, 0.0, 1.9)], 0.05, 'woodD', seg=6, ink=False)
    k.tube([(-1.45, 0.0, 1.85), (1.45, 0.0, 1.85)], 0.045, 'wood', seg=6)
    # the net: a drape either side of the rail, its mesh drawn in, the floats on its head rope
    for s in (-1, 1):
        pts = [(-1.25, 1.85), (1.25, 1.85), (1.2, 0.5), (0.6, 0.35), (0.0, 0.45), (-0.6, 0.3), (-1.2, 0.5)]
        N.side_poly(k, pts, s * 0.05, s * 0.07, 'creel', ink=s < 0)
        mesh = []
        for i in range(9):
            x = -1.15 + i * 0.29
            mesh.append([(x - 0.006, s * 0.075, 1.82), (x + 0.006, s * 0.075, 1.82), (x + 0.006, s * 0.075, 0.48), (x - 0.006, s * 0.075, 0.48)])
        for j in range(5):
            z = 0.6 + j * 0.25
            mesh.append([(-1.18, s * 0.078, z - 0.006), (1.18, s * 0.078, z - 0.006), (1.18, s * 0.078, z + 0.006), (-1.18, s * 0.078, z + 0.006)])
        k.polys(mesh, 'rope', (0, s, 0))
    for i in range(9):
        x = -1.2 + i * 0.3
        k.lathe([(0.0, -0.05), (0.06, -0.04), (0.07, 0.0), (0.06, 0.04), (0.0, 0.05)], 'ochre', seg=6, x=x, y=0.0, z=1.75, rot=(0, 90, 0), ink=False)
    # the heap of net and its buoys
    X.crag(k, rnd, (0.2, 0.75, -0.05), 0.55, 0.32, 0.35, ('creel', 'creel', 'rope'), rings=3, n=9, ink=False)
    for (x, y, c) in ((-0.2, 0.75, 'flagR'), (0.65, 0.6, 'ochre')):
        k.lathe([(0.0, 0.0), (0.14, 0.04), (0.16, 0.16), (0.12, 0.28), (0.0, 0.32)], c, seg=8, x=x, y=y, z=0.12)
    k.tube([(-1.0, 0.45, 0.0), (-0.85, 0.12, 1.7)], 0.025, 'wood', seg=5, ink=False)
    k.col(-1.4, 1.4, -0.4, 0.4, 0.0, 1.9)
    k.col(-0.4, 0.8, 0.4, 1.0, 0.0, 0.45)
    k.finish('Nets', ao=ao)


def winch(k, ao):
    """Winch (2 x 2): the old cliff winch that hauled the stores up from the landing: a rusting cast-iron frame bolted
    to a granite block, the cable drum with its coils, the gear train, two crank handles, the pawl, and its cable
    running off to the davit at the edge"""
    k.begin()
    k.rb(-0.85, 0.85, -0.6, 0.6, -0.05, 0.4, 'granite', ch=0.05)
    for s in (-1, 1):
        k.prism([(-0.5, 0.4), (0.5, 0.4), (0.15, 1.25), (-0.15, 1.25)], s * 0.55 - 0.05, s * 0.55 + 0.05, 'rust')
        k.lathe([(0.0, -0.03), (0.42, -0.03), (0.42, 0.03), (0.0, 0.03)], 'iron', seg=16, x=s * 0.69, y=0.0, z=1.0, rot=(0, 90, 0))
        k.tube([(s * 0.8, 0.0, 1.0), (s * 0.95, 0.0, 1.0), (s * 0.95, -0.32, 0.8), (s * 1.02, -0.32, 0.8)], 0.025, 'rust', seg=6, ink=False)
    k.lathe([(0.25, -0.48), (0.32, -0.48), (0.32, -0.42), (0.25, -0.42), (0.25, 0.42), (0.32, 0.42), (0.32, 0.48), (0.25, 0.48)], 'rust', seg=14, x=0.0, y=0.0,
            z=1.0, rot=(0, 90, 0), caps=True)
    for i in range(7):
        x = -0.36 + i * 0.12
        k.lathe([(0.27, -0.045), (0.3, 0.0), (0.27, 0.045)], 'iron', seg=12, x=x, y=0.0, z=1.0, rot=(0, 90, 0), ink=False)
    k.lathe([(0.0, -0.04), (0.18, -0.04), (0.18, 0.04), (0.0, 0.04)], 'rust', seg=12, x=0.0, y=0.32, z=0.75, rot=(0, 90, 0), ink=False)
    k.tube([(0.0, -0.28, 1.0), (0.0, -1.2, 0.6), (0.0, -2.2, 0.3)], 0.014, 'iron', seg=4, ink=False)
    k.col(-0.85, 0.85, -0.6, 0.6, 0.0, 1.3)
    k.finish('Winch', ao=ao)


def slipway(k):
    """Backdrop_Slip: the boathouse at the foot of the cliff (seen over the edge, 20 m down): the steps cut zigzag down
    the cliff face with an iron rail, the landing, the boathouse of whitewashed stone with its slate roof and green
    doors, the slipway running down into the surf, a boat drawn up on it"""
    k.begin()
    rnd = random.Random(61)
    W = -20.0
    # the landing on the rocks at the foot of the cliff, the slipway into the sea
    k.plate([(-6, 3.5), (6, 3.5), (7, 9), (-5, 10)], W - 1.0, W + 1.4, 'granite', ink=False)
    k.prism([(3.6, W + 1.44), (9.5, W + 1.44), (16.0, W - 0.6), (16.0, W - 1.05), (3.6, W - 1.05)], -1.5, 1.5, 'conc', ink=False)
    for i in range(10):
        y = 9.6 + i * 0.6
        z = W + 1.4 - (y - 9.5) * 2.0 / 6.5
        k.rb(-1.45, 1.45, y, y + 0.08, z - 0.02, z + 0.06, 'woodD', ch=0.0, ink=False)
    # the boathouse
    k.rb(-4.5, -0.5, 4.0, 9.0, W + 1.4, W + 4.6, 'lime', ch=0.05, ink=False)
    k.prism([(4.0 - 0.3, W + 4.5), (6.5, W + 6.4), (9.0 + 0.3, W + 4.5), (9.0 + 0.3, W + 4.4), (6.5, W + 6.3), (4.0 - 0.3, W + 4.4)], -4.7, -0.3, 'slate',
            ink=False)
    k.rb(-0.52, -0.48, 5.2, 7.8, W + 1.4, W + 3.9, 'doorG', ch=0.0, ink=False)
    for z in (W + 2.4, W + 3.2):
        k.rb(-2.8, -2.0, 3.97, 4.0, z, z + 0.5, 'glassD', ch=0.0, ink=False)
    # the boat drawn up on the slip
    k.lathe([(0.0, -2.2), (0.55, -1.6), (0.7, 0.0), (0.55, 1.4), (0.0, 2.0)], lambda i: 'flagB' if i < 2 else 'lime', seg=8, x=0.0, y=11.5,
            z=W + 1.0, rot=(-90, 0, 0), sx=1.0, sy=0.55)
    # the steps zigzagging down the cliff face from the edge (y = 0, z = 0) to the landing, its iron rail
    pts = []
    for i in range(6):
        y = 0.6 + i * 0.6
        z = -1.0 - i * 3.3
        x0, x1 = (-3.0, 3.0) if i % 2 == 0 else (3.0, -3.0)
        k.plate([(min(x0, x1), y - 0.35), (max(x0, x1), y - 0.35), (max(x0, x1), y + 0.35), (min(x0, x1), y + 0.35)], z - 0.4, z, 'graniteL', ink=False)
        pts += [(x0, y + 0.3, z + 0.9), (x1, y + 0.3, z - 2.3)]
    k.tube(pts, 0.025, 'iron', seg=4, ink=False)
    # surf round the rocks
    foam = []
    for i in range(14):
        a = i / 14 * 6.28
        r = rnd.uniform(5.0, 9.0)
        x, y = math.cos(a) * r * 1.2, 7.0 + math.sin(a) * r
        foam.append([(x, y, W + 0.05), (x + 1.6, y + 0.2, W + 0.05), (x + 1.2, y + 0.6, W + 0.05)])
    k.polys(foam, 'foam', (0, 0, 1))
    k.finish('Backdrop_Slip')


def build(k, ao):
    tors(k, ao)
    import lth_moor
    lth_moor.build(k, ao)
    flags(k, ao)
    garden(k, ao)
    nets(k, ao)
    winch(k, ao)
    slipway(k)
