"""kit-jungleruins open world: the rainforest margin the ring of wall cells wears instead of a square garden wall,
its corners, and the cheap jungle that IB.Horizon sets beyond it (src/data/themes/jungleruins.js).

Edge modules: Edge_<a><b> is one 1 m cell of jungle bank -- a root-bound earth bank thick with ferns and leaf litter,
the levels a / b (0 low 1.3 m, 1 1.8 m, 2 2.6 m, 3 by the gateway 4.2 m; the bank climbs 3 - 11 m behind) at its two
edges, |a - b| <= 1, so neighbouring modules share their edge profile exactly. EdgeW_<a><b> is the same bank with the
estate's old garden wall still standing in its face, broken along the top and buried in the jungle behind (the
ring is broken and overgrown, not a neat square). Edge_Corner<L> sweeps level L a quarter turn round a ring corner.
Every face fills its cell up to 1.3 m (the ring collides to 1.2 m) and carries its own _COL box to its face height.

Beyond: Jungle_Clump_A / B / C (two to four rainforest trees, layered crowns over an understory), Jungle_Under
(bananas, monstera and ferns), Jungle_Hill (a slice of forested hill for the mid distance) and Jungle_Far (a misty
far ridge), all low-poly and unlit by AO: the haze does the rest."""
import math
import random

import nm_kit as N
import upgrade_shapes_e as UE

LEVELS = [(1.35, 1.7, 3.2, 10.0), (1.8, 2.3, 5.0, 12.0), (2.6, 3.3, 7.8, 13.0), (4.2, 5.0, 11.0, 12.0)]
LEAF = ('leaf3', 'leaf', 'leafD')


def prof(L):
    f, l, t, d = LEVELS[L]
    return N.edge_profile(f, l, t, depth=d, lip=0.22 + 0.06 * L, back=-0.66)


def bank_col(seed, wall):
    """root-bound soil on the faces (masonry coursing where the old wall stands), moss and leaf litter on top"""
    r = random.Random(seed)
    ph = r.uniform(0, 6.28)

    def fn(x, y, z, nz):
        v = math.sin(z * 2.3 + y * 0.6 + ph) + 0.7 * math.sin(y * 1.1 + z * 0.8)
        if nz > 0.55:
            # leaf litter, moss and dark loam in small broken patches (long smooth bands along the slope read as
            # mown terraces)
            v = math.sin(y * 0.8 + ph) + 0.6 * math.sin(z * 0.9 - y * 0.5 + 1.3 * ph)
            return 'mossD' if v > -0.2 else 'leaf2'
        if nz < -0.3:
            return 'soilD'
        if wall and y < 0.25:
            # coursed rubble stone: courses 0.32 m high, joints offset course to course, moss creeping up from the foot
            c = int(z / 0.32)
            if z < 0.4 + 0.25 * math.sin(x * 3 + ph):
                return 'mossD'
            j = (x * 2.2 + (0.5 if c % 2 else 0.0)) % 1.0
            return 'mortar' if (z % 0.32) < 0.035 or j < 0.06 else ('stoneA' if (c + int(x * 2.2)) % 3 else ('stoneB' if c % 2 else 'stoneC'))
        return 'soil' if v > 0.3 else ('root' if v > -0.4 else 'soilD')
    return fn


def _fern(k, rnd, x, y, z, s):
    """a fern crown: arching fronds of paired leaflets (single triangles along a curved rib, no outline)"""
    for i in range(5):
        a = i / 5 * 2 * math.pi + rnd.uniform(-0.25, 0.25)
        L, rise, droop = s * rnd.uniform(0.8, 1.1), s * rnd.uniform(0.35, 0.55), s * rnd.uniform(0.5, 0.8)
        d = (math.cos(a), math.sin(a))
        sd = (-math.sin(a), math.cos(a))

        def at(u):
            return (x + d[0] * L * u, y + d[1] * L * u, z + rise * u - (rise + droop) * u * u)
        cols = ('frond', 'leaf3') if i % 2 else ('leaf3', 'frond')
        for j in range(1, 6):
            u = 0.1 + 0.85 * j / 6
            p, q = at(u), at(min(1.0, u + 0.09))
            ln = 0.16 * s * (1.0 - 0.55 * u)
            for sg in (-1, 1):
                tip = (p[0] + sd[0] * sg * ln + (q[0] - p[0]) * 0.6, p[1] + sd[1] * sg * ln + (q[1] - p[1]) * 0.6, p[2] - ln * 0.3 + 0.002 * j + 0.001 * sg)
                k.poly([p, q, tip], cols[(j + (sg > 0)) % 2], (0, 0, 1))


def _root(k, rnd, x, f):
    """a buttress root spilling over the lip and down the face to the ground (kept inside the cell's face)"""
    pts = [(x, 0.9, f + 0.25), (x + rnd.uniform(-0.1, 0.1), -0.2, f + 0.12), (x + rnd.uniform(-0.15, 0.15), -0.46, f * 0.55), (x + rnd.uniform(-0.1, 0.1), -0.47, 0.05)]
    k.tube(pts, rnd.uniform(0.06, 0.09), 'root', seg=6, r1=0.04)


def _surf(prof_a, prof_b, x, y):
    """the bank's surface height at (x, y) of a module lofted from prof_a (x = -0.5) to prof_b (x = +0.5)"""
    t = min(1.0, max(0.0, x + 0.5))
    pts = [(pa[0] + (pb[0] - pa[0]) * t, pa[1] + (pb[1] - pa[1]) * t) for pa, pb in zip(prof_a, prof_b)]
    best = None
    for (y0, z0), (y1, z1) in zip(pts, pts[1:]):
        if y1 > y0 and y0 <= y <= y1:
            z = z0 + (z1 - z0) * (y - y0) / (y1 - y0)
            best = z if best is None else max(best, z)
    return best if best is not None else 0.0


def _bank_lobe(k, rnd, c, r, cols, n, squash, tone=1):
    """a shrub cushion on the bank, tilted a few degrees about Y: a cushion wider than its 1 m module overlaps the same
    module's copy next door, and a level top face would lie in that copy's plane (they would flicker); tilted, the
    two tops sit centimetres apart"""
    import foliage as FO
    from ib_lib import mat_trs
    old = k.m.parent
    k.m.parent = old @ mat_trs(c, (0, rnd.choice((-1, 1)) * rnd.uniform(3.0, 6.0), 0))
    FO.lobe(k, rnd, (0.0, 0.0, 0.0), r, cols, n=n, squash=squash, tone=tone)
    k.m.parent = old


def _tilted(k, rnd, c, draw):
    """draw(k) at c, tilted a few degrees about Y: a fern or a boulder pair wider than its 1 m module overlaps the
    same module's copy next door, and a level face would lie in the copy's plane; tilted, they sit centimetres apart"""
    from ib_lib import mat_trs
    old = k.m.parent
    k.m.parent = old @ mat_trs(c, (0, rnd.choice((-1, 1)) * rnd.uniform(3.0, 6.0), 0))
    draw(k)
    k.m.parent = old


def _boulders(k, rnd, x, y, z, s):
    """a mossy boulder pair half sunk in the bank: faceted stone, moss on the tops"""
    for i in range(2):
        N.rock(k, rnd, (x + i * s * 0.7, y + i * s * 0.3, z - s * 0.25 - 0.012 * i), s * (1.0 - 0.35 * i), s * 0.8 * (1.0 - 0.3 * i), s * 0.7, ('stoneB', 'stoneC', 'mossD'),
               n=9, top=4, ink=False)


def _slope_root(k, rnd, x, pa, pb, y0, y1):
    """a surface root snaking down the bank from y1 to y0, following the ground"""
    pts = []
    for i in range(4):
        y = y1 + (y0 - y1) * i / 3
        xx = x + rnd.uniform(-0.15, 0.15)
        pts.append((xx, y, _surf(pa, pb, xx, y) + 0.04))
    k.tube(pts, 0.07, 'root', seg=5, r1=0.04, ink=False)


def edge(k, name, a, b, wall, ao, var=0):
    """one module of the bank; var > 0: a look-alike with its own planting (the theme picks one per cell, so the ring
    never repeats a module's ferns and stones metre after metre)"""
    import foliage as FO
    k.begin()
    seed = 500 + a * 10 + b + (50 if wall else 0) + 97 * var
    rnd = random.Random(seed)
    pa, pb = prof(a), prof(b)
    N.edge_bank(k, -0.5, 0.5, pa, pb, bank_col(3, wall), random.Random(500 + a * 10 + b + (50 if wall else 0)), n=2, jit=(0.0, 0.0), ink=False, quad=True)
    la, lb = LEVELS[a], LEVELS[b]
    f = min(la[0], lb[0])
    led = (la[1] + lb[1]) / 2
    if wall:
        # the broken top of the old wall: a few coping stones left on it, a fallen one on the bank
        for i in range(2):
            x = -0.3 + 0.6 * i + rnd.uniform(-0.08, 0.08)
            N.rock(k, rnd, (x, -0.3, f - 0.06 + 0.004 * i), 0.24, 0.2, 0.18, ('stoneA', 'stoneB', 'stoneC'), n=8, top=4)
    elif rnd.random() < 0.4:
        _root(k, rnd, rnd.uniform(-0.3, 0.3), f)
    # the slope's planting: one or two things on the ledge, one or two up the slope, a shrub near the crest; each
    # variant draws its own mix (ferns, boulders, a root down the slope, a soft shrub, a young palm's fronds)
    d = LEVELS[max(a, b)][3]
    spots = ([(rnd.uniform(0.7, 1.5), 'ledge')] if var or rnd.random() < 0.5 else []) + [(rnd.uniform(1.9, d * 0.5), 'high'),
                                                                                       (rnd.uniform(2.0, d * 0.55), 'shrub')]
    if var:
        spots.append((rnd.uniform(d * 0.3, d * 0.55), 'shrub'))
    if max(a, b) >= 3:    # the tall banks by the gateways: their long slopes covered in understorey
        spots += [(rnd.uniform(2.0, d * 0.3), 'shrubL'), (rnd.uniform(d * 0.3, d * 0.55), 'shrubL'), (rnd.uniform(d * 0.15, d * 0.45), 'low')]
    if var:
        spots += [(rnd.uniform(2.2, d * 0.32), 'low')] + ([(rnd.uniform(d * 0.3, d * 0.5), 'high')] if rnd.random() < 0.6 else [])
    for (y, band) in spots:
        x = rnd.uniform(-0.45, 0.45)
        z = _surf(pa, pb, x, y)
        r_ = rnd.random()
        if band == 'ledge':
            if r_ < 0.45:
                _tilted(k, rnd, (x, y, z - 0.05), lambda k_: _fern(k_, rnd, 0.0, 0.0, 0.0, rnd.uniform(0.7, 1.05)))
            elif r_ < 0.75:
                _tilted(k, rnd, (x, y, z), lambda k_: _boulders(k_, rnd, 0.0, 0.0, 0.0, rnd.uniform(0.3, 0.45)))
            else:
                _bank_lobe(k, rnd, (x, y + 0.2, z + 0.25), rnd.uniform(0.4, 0.55), LEAF, 9, (1.1, 1.0, 0.7))
        elif band == 'low':
            if r_ < 0.4:
                _tilted(k, rnd, (x, y, z - 0.05), lambda k_: _fern(k_, rnd, 0.0, 0.0, 0.0, rnd.uniform(0.9, 1.3)))
            elif r_ < 0.6:
                _tilted(k, rnd, (x, y, z), lambda k_: _boulders(k_, rnd, 0.0, 0.0, 0.0, rnd.uniform(0.4, 0.6)))
            elif r_ < 0.8:
                _slope_root(k, rnd, x, pa, pb, max(0.7, y - 1.6), y + 0.4)
            else:
                _bank_lobe(k, rnd, (x, y, z + 0.35), rnd.uniform(0.55, 0.75), LEAF, 9, (1.15, 1.0, 0.7))
                FO.droop_cluster(k, rnd, (x, y - 0.5, z + 0.3), -math.pi / 2, 0.35, ('leaf3', 'leaf', 'leaf2'), n=3)
        elif band == 'shrubL':
            _bank_lobe(k, rnd, (x, y, z + 0.35), rnd.uniform(1.1, 1.5), LEAF if r_ < 0.5 else ('leaf', 'leaf2', 'leafD'), 9, (1.2, 1.1, 0.5),
                       tone=1 if r_ < 0.75 else 0)
        elif band == 'shrub':     # ground cover: a broad low cushion of understorey
            _bank_lobe(k, rnd, (x, y, z + 0.25), rnd.uniform(0.75, 1.1), ('leaf', 'leaf2', 'leafD') if r_ < 0.5 else LEAF, 8, (1.3, 1.1, 0.5),
                       tone=1 if r_ < 0.7 else 2)
        else:
            if r_ < 0.85:
                _bank_lobe(k, rnd, (x, y, z + 0.35), rnd.uniform(0.6, 0.95), LEAF if r_ > 0.3 else ('leaf', 'leaf2', 'leafD'), 9, (1.25, 1.0, 0.65))
            else:
                _tilted(k, rnd, (x, y, z - 0.05), lambda k_: _fern(k_, rnd, 0.0, 0.0, 0.0, rnd.uniform(1.1, 1.5)))
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, f)
    k.finish(name, ao=ao)


def corner(k, L, ao):
    k.begin()
    rnd = random.Random(600 + L)
    N.edge_corner(k, prof(L), bank_col(3, False), rnd, n=3, ink=False)
    _fern(k, rnd, -0.6, 0.6, LEVELS[L][1], 1.1)
    UE.blob(k, rnd, (-2.0, 2.0, LEVELS[L][1] + 0.6), 0.8, UE.leafcol(*LEAF), n=9, squash=(1, 1, 0.7))
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, LEVELS[L][0])
    k.finish('Edge_Corner%d' % L, ao=ao)


def edges(k, ao):
    for a in range(4):
        for b in range(4):
            if abs(a - b) <= 1:
                edge(k, 'Edge_%d%d' % (a, b), a, b, False, ao)
                if (a, b) in ((0, 1), (1, 0), (1, 1), (1, 2), (2, 1)):
                    edge(k, 'Edge_%d%dv' % (a, b), a, b, False, ao, var=1)
                if a <= 2 and b <= 2:
                    edge(k, 'EdgeW_%d%d' % (a, b), a, b, True, ao)
    for L in range(4):
        corner(k, L, ao)


# ================================================================ the jungle beyond (IB.Horizon bands)
CROWNS = (('leaf3', 'leaf', 'leafD'), ('leaf', 'leaf2', 'leafD'), ('frond', 'frond2', 'leafD'))


def rain_crown(k, rnd, c, r, h, ink=True, lobes=5):
    """a rainforest crown: soft rounded lobes in tiers (a wide skirt, a ring, a cap) with leaf clusters hanging off
    the skirt's rim (foliage.crown); one of three greens"""
    import foliage as FO
    x, y, z = c
    FO.crown(k, rnd, (x, y, z + h * 0.2), r, h * 0.75, CROWNS[rnd.randrange(3)], skirt=3, ring=1 if lobes > 4 else 0,
             droops=max(2, lobes - 2), n=12, ink=False, under=False, flat=0.7)


def _tree(k, rnd, x, y, h, r, crowns=3, far=False):
    """a rainforest tree: a tapering trunk, a buttress flare, a layered crown, a liana; far=True: the crown as crossed
    two-sided cards with a lobed outline (the canopy beyond 30 m: a handful of triangles, no facets to see)"""
    import foliage as FO
    if far:
        k.cylr(x, y, -0.3, 0.3 * (h / 14) + 0.1, h * 0.75, 'trunk2', seg=4, r2=0.1, ink=False)
        cols = (('leaf', 'leafD'), ('leaf3', 'leaf2'), ('frond', 'leafD'))[rnd.randrange(3)]
        FO.card_crown(k, rnd, (x, y, h * 0.62), r * 1.05, r * 1.0, cols, planes=2, n=8)
        return
    k.cylr(x, y, -0.3, 0.32 * (h / 14) + 0.12, h * 0.8, 'trunk', seg=6, r2=0.12, ink=False)
    for i in range(3):
        a = i / 3 * 2 * math.pi + rnd.uniform(0, 1)
        k.tube([(x + math.cos(a) * 0.9, y + math.sin(a) * 0.9, -0.1), (x + math.cos(a) * 0.25, y + math.sin(a) * 0.25, 1.4)], 0.1, 'root', seg=4, ink=False, r1=0.05)
    rain_crown(k, rnd, (x, y, h * 0.6), r * 0.85, h * 0.45, lobes=crowns + 1)
    k.tube([(x + r * 0.5, y, h * 0.7), (x + r * 0.55, y + 0.2, h * 0.35), (x + r * 0.5, y + 0.1, 0.3)], 0.04, 'liana', seg=4, ink=False)


def _under(k, rnd, x, y, s):
    for i in range(3):
        a = rnd.uniform(0, 2 * math.pi)
        UE.blob(k, rnd, (x + math.cos(a) * s * 0.7, y + math.sin(a) * s * 0.7, s * 0.55), s * rnd.uniform(0.6, 0.9), UE.leafcol('leaf3', 'leaf', 'leaf2'), n=8,
                squash=(1, 1, 0.75), ink=False)


def _bromeliad(k, x, y, z, s=0.35):
    """an epiphyte rosette on a limb: strap leaves round a red heart"""
    for i in range(6):
        a = i / 6 * 2 * math.pi
        k.poly([(x, y, z), (x + math.cos(a - 0.25) * s * 0.3, y + math.sin(a - 0.25) * s * 0.3, z + s * 0.2),
                (x + math.cos(a) * s, y + math.sin(a) * s, z + s * 0.45)], 'leaf3' if i % 2 else 'leaf', (0, 0, 1))
    k.cylr(x, y, z, s * 0.15, s * 0.35, 'bloom', seg=5, ink=False)


def giant(k):
    """Jungle_Giant: an emergent rainforest giant for the near band: a 26 m trunk on plank buttresses, two layers of wide
    flat crowns, lianas hanging from the limbs, bromeliads in the forks (about 700 triangles)"""
    k.begin()
    rnd = random.Random(31)
    H = 26.0
    k.cylr(0.0, 0.0, -0.4, 0.95, H * 0.82, 'trunk', seg=8, r2=0.45)
    for i in range(5):
        a = i / 5 * 2 * math.pi + 0.3
        k.push(0, 0, math.degrees(a))
        N.side_poly(k, [(0.4, -0.1), (2.6, -0.1), (1.6, 0.6), (0.9, 1.8), (0.5, 3.6), (0.4, 3.8)], -0.1, 0.1, 'root')
        k.pop()
    limbs = []
    for i in range(4):
        a = i / 4 * 2 * math.pi + 0.6
        e = (math.cos(a) * 5.0, math.sin(a) * 5.0, H * 0.86)
        k.tube([(0.0, 0.0, H * 0.7), (e[0] * 0.5, e[1] * 0.5, H * 0.8), e], 0.32, 'trunk2', seg=5, ink=False, r1=0.16)
        limbs.append(e)
        rain_crown(k, rnd, (e[0], e[1], e[2]), 3.0, 4.5, ink=i == 0, lobes=3)
        _bromeliad(k, e[0] * 0.5, e[1] * 0.5, H * 0.8 + 0.25)
        k.tube([(e[0] * 0.8, e[1] * 0.8, H * 0.84), (e[0] * 0.78 + 0.3, e[1] * 0.8, H * 0.5), (e[0] * 0.75, e[1] * 0.8 + 0.4, 0.4)], 0.06, 'liana', seg=4, ink=False)
    rain_crown(k, rnd, (0.0, 0.0, H - 1.0), 4.0, 6.5, lobes=4)
    k.finish('Jungle_Giant')


def tree_fern(k, ao):
    """TreeFern [2, 2]: a tree fern 3.6 m tall: a shaggy trunk, a crown of arching fronds"""
    k.begin()
    rnd = random.Random(43)
    k.tube([(0.0, 0.0, -0.05), (0.08, 0.05, 1.8), (0.0, 0.1, 3.4)], 0.17, 'trunk2', seg=7, r1=0.13)
    _fern(k, rnd, 0.0, 0.1, 3.4, 1.9)
    _fern(k, rnd, 0.02, 0.12, 3.5, 1.3)
    k.col(-0.25, 0.25, -0.25, 0.25, 0.0, 3.0)
    k.finish('TreeFern', ao=ao)


def jungle_pieces(k):
    giant(k)
    for name, seed, trees in (('Jungle_Clump_A', 1, ((0, 0, 15, 4.0), (5, 3, 11, 3.2), (-4, 4, 9, 2.8))),
                              ('Jungle_Clump_B', 2, ((0, 0, 19, 4.6), (-5, -2, 12, 3.4))),
                              ('Jungle_Clump_C', 3, ((0, 0, 12, 3.4), (4, -3, 14, 3.8), (-3, -4, 8, 2.6), (2, 5, 10, 3.0)))):
        k.begin()
        rnd = random.Random(seed)
        for (x, y, h, r) in trees:
            _tree(k, rnd, x, y, h, r)
        for i in range(3):
            _under(k, rnd, rnd.uniform(-5, 5), rnd.uniform(-5, 5), rnd.uniform(1.4, 2.2))
        k.finish(name)
    # the far canopy (32 - 60 m): the same clumps with card crowns
    for name, seed, trees in (('Jungle_ClumpF_A', 4, ((0, 0, 15, 4.0), (5, 3, 11, 3.2), (-4, 4, 9, 2.8))),
                              ('Jungle_ClumpF_B', 5, ((0, 0, 19, 4.6), (-5, -2, 12, 3.4), (4, -3, 14, 3.8)))):
        k.begin()
        rnd = random.Random(seed)
        for (x, y, h, r) in trees:
            _tree(k, rnd, x, y, h, r, far=True)
        k.finish(name)
    k.begin()
    rnd = random.Random(7)
    _under(k, rnd, 0, 0, 1.8)
    _under(k, rnd, 2.2, 1.0, 1.3)
    _fern(k, rnd, -1.5, 0.8, 0.0, 1.2)
    k.finish('Jungle_Under')
    # a slice of forested hill: a lofted ridge with a lumpy canopy skin of crowns along its crest and flanks
    for name, seed, W, Hh, cols in (('Jungle_Hill', 11, 70.0, 26.0, ('leaf2', 'leafD', 'leaf')), ('Jungle_Far', 12, 140.0, 44.0, ('far1', 'far1', 'far2'))):
        k.begin()
        rnd = random.Random(seed)
        st = []
        n = 9
        for i in range(n):
            x = -W / 2 + W * i / (n - 1)
            u = 1 - abs(x) / (W / 2)
            top = Hh * (0.35 + 0.65 * math.sin(math.pi * (0.5 * u)) ** 1.2) * rnd.uniform(0.85, 1.1)
            st.append((x, [(W * 0.18, -2.0), (W * 0.1, top * 0.55), (0.0, top), (-W * 0.1, top * 0.8), (-W * 0.2, -2.0)]))
        N.loft_x(k, st, lambda i, j: cols[0] if j in (1, 2) else cols[1], ink=False, caps=False, skip=(4,))
        for i in range(14 if seed == 11 else 10):
            x = rnd.uniform(-W * 0.45, W * 0.45)
            u = 1 - abs(x) / (W / 2)
            top = Hh * (0.35 + 0.65 * math.sin(math.pi * (0.5 * u)) ** 1.2)
            UE.blob(k, rnd, (x, rnd.uniform(-W * 0.06, W * 0.04), top * rnd.uniform(0.8, 0.98)), Hh * rnd.uniform(0.14, 0.22),
                    UE.leafcol(cols[2], cols[0], cols[1]), n=8, squash=(1.3, 1, 0.6), ink=False)
        k.finish(name)


# ================================================================ second pass: a closed canopy, understory, water
def lean(k, name, seed, h):
    """Jungle_Lean_A / B: a big tree outside the margin leaning in over the garden (placed facing the level: its front,
    Blender -Y, is the play area): a trunk on buttresses, two stacked crowns 8 - 13 m in over the edge at 15 - 24 m
    (they close the sky over the margin and throw dappled shade), lianas hanging from them to the ground, bromeliads"""
    import foliage as FO
    k.begin()
    rnd = random.Random(seed)
    top = (0.0, -6.0, h)
    k.tube([(0.0, 0.0, -0.4), (0.0, -1.5, h * 0.45), top], 0.7, 'trunk', seg=7, r1=0.35)
    for i in range(4):
        a = i / 4 * 2 * math.pi + 0.5
        k.push(0, 0, math.degrees(a))
        N.side_poly(k, [(0.35, -0.1), (2.2, -0.1), (1.2, 0.8), (0.5, 2.8), (0.35, 3.0)], -0.09, 0.09, 'root')
        k.pop()
    for j, (cy, cz, r) in enumerate(((-7.0, h + 1.0, 4.2), (-11.5, h - 2.0, 3.4), (-3.0, h + 3.5, 3.0))):
        if j:
            k.tube([top, (rnd.uniform(-1, 1), cy, cz - 0.5)], 0.3, 'trunk2', seg=5, ink=False, r1=0.15)
        rain_crown(k, rnd, (rnd.uniform(-1.5, 1.5), cy, cz - r * 0.4), r, r * 1.3, ink=j == 0, lobes=3)
    for i in range(5):
        x, y = rnd.uniform(-3.5, 3.5), rnd.uniform(-12.5, -5.0)
        zt = h - rnd.uniform(0.5, 3.0)
        k.tube([(x, y, zt), (x + rnd.uniform(-0.4, 0.4), y + rnd.uniform(-0.4, 0.4), zt * 0.55), (x + rnd.uniform(-0.6, 0.6), y, rnd.uniform(0.6, 3.5))],
               0.045, 'liana', seg=4, ink=False)
        if i % 2 == 0:
            FO.droop_cluster(k, rnd, (x, y, zt * 0.5), rnd.uniform(0, 6.28), 0.3, ('leaf3', 'leaf', 'leaf2'), n=3)
    _bromeliad(k, 0.0, -3.0, h * 0.8)
    k.finish(name)


def heliconia(k, ao):
    """Heliconia [2, 2]: a clump of lobster-claw heliconia 2.4 m high: paddle leaves on long stalks, hanging bracts
    in red and orange zigzags"""
    k.begin()
    rnd = random.Random(61)
    for i in range(7):
        a = i / 7 * 2 * math.pi + rnd.uniform(-0.3, 0.3)
        L = rnd.uniform(1.4, 2.2)
        b = (math.cos(a) * 0.15, math.sin(a) * 0.15, 0.0)
        t = (math.cos(a) * 0.45, math.sin(a) * 0.45, L)
        k.tube([b, t], 0.03, 'leaf2', seg=4, ink=False)
        d, sd = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        lw, ll = 0.26, 1.1
        pts = [t, (t[0] + d[0] * ll * 0.5 + sd[0] * lw, t[1] + d[1] * ll * 0.5 + sd[1] * lw, t[2] + 0.35),
               (t[0] + d[0] * ll, t[1] + d[1] * ll, t[2] + 0.25), (t[0] + d[0] * ll * 0.5 - sd[0] * lw, t[1] + d[1] * ll * 0.5 - sd[1] * lw, t[2] + 0.3)]
        k.poly(pts, 'leaf' if i % 2 else 'leaf3', (0, 0, 1))
    for i in range(3):
        a = i / 3 * 2 * math.pi + 1.0
        x, y = math.cos(a) * 0.3, math.sin(a) * 0.3
        k.tube([(x, y, 0.0), (x * 1.3, y * 1.3, 1.5)], 0.025, 'leaf2', seg=4, ink=False)
        for j in range(5):
            z = 1.45 - j * 0.16
            sg = 1 if j % 2 else -1
            k.poly([(x * 1.3, y * 1.3, z), (x * 1.3 + sg * 0.18, y * 1.3, z - 0.03), (x * 1.3, y * 1.3 + 0.02, z - 0.14)], 'bloom' if i != 1 else 'clay',
                   (0, -1, 0))
    k.col(-0.35, 0.35, -0.35, 0.35, 0.0, 1.4)
    k.finish('Heliconia', ao=ao)


def elephant_ear(k, ao):
    """ElephantEar [2, 2]: giant heart-shaped leaves on arching stalks, 1.8 m high"""
    k.begin()
    rnd = random.Random(67)
    for i in range(6):
        a = i / 6 * 2 * math.pi + rnd.uniform(-0.25, 0.25)
        h = rnd.uniform(1.1, 1.8)
        d, sd = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        t = (d[0] * 0.5, d[1] * 0.5, h)
        k.tube([(0.0, 0.0, 0.0), (d[0] * 0.2, d[1] * 0.2, h * 0.6), t], 0.035, 'leaf2', seg=4, ink=False)
        L, W = rnd.uniform(0.9, 1.2), rnd.uniform(0.7, 0.9)
        tip = (t[0] + d[0] * L, t[1] + d[1] * L, t[2] - 0.45)
        pts = [t, (t[0] + d[0] * L * 0.3 + sd[0] * W * 0.55, t[1] + d[1] * L * 0.3 + sd[1] * W * 0.55, t[2] + 0.05), tip,
               (t[0] + d[0] * L * 0.3 - sd[0] * W * 0.55, t[1] + d[1] * L * 0.3 - sd[1] * W * 0.55, t[2] + 0.05),
               (t[0] - d[0] * 0.25, t[1] - d[1] * 0.25, t[2] + 0.12)]
        k.poly(pts, 'leaf3' if i % 2 else 'frond', (0, 0, 1))
    k.col(-0.3, 0.3, -0.3, 0.3, 0.0, 1.2)
    k.finish('ElephantEar', ao=ao)


def log_mossy(k, ao):
    """LogMossy [4, 1]: a fallen trunk 3.8 m long, moss along its top, a broken end, a fern sprouting from it"""
    k.begin()
    rnd = random.Random(71)
    N.log(k, (-1.9, 0.0, 0.34), (1.9, 0.05, 0.3), 0.34, 'bark', 'woodD', seg=9)
    N.rock(k, rnd, (0.2, 0.0, 0.5), 1.4, 0.24, 0.16, ('moss', 'mossD', 'mossD'), n=9, top=4, ink=False)
    _fern(k, rnd, 1.0, 0.0, 0.62, 0.6)
    k.col(-1.9, 1.9, -0.36, 0.36, 0.0, 0.66)
    k.finish('LogMossy', ao=ao)


def stream(k):
    """Stream: 1 m of a muddy jungle stream (flat, wadeable, no collision): murky water between mud banks, a stone,
    floating leaves; laid as runs"""
    k.begin()
    rnd = random.Random(73)
    k.poly([(-0.5, -0.5, 0.025), (0.5, -0.5, 0.025), (0.5, 0.5, 0.025), (-0.5, 0.5, 0.025)], 'pool', (0, 0, 1))
    for i in range(3):
        x, y = rnd.uniform(-0.4, 0.4), rnd.uniform(-0.3, 0.3)
        a = rnd.uniform(0, 6.28)
        k.poly([(x, y, 0.029 + 0.001 * i), (x + math.cos(a) * 0.12, y + math.sin(a) * 0.12, 0.029 + 0.001 * i),
                (x + math.cos(a + 1.2) * 0.1, y + math.sin(a + 1.2) * 0.1, 0.029 + 0.001 * i)], 'clay' if i % 2 else 'leaf', (0, 0, 1))
    k.finish('Stream')


def waterfall(k, ao):
    """Waterfall [3, 3] (back to the margin): the stream's source: a mossy outcrop of stacked boulders 3 m high against
    the bank, the water spilling from a notch in its lip as a curved sheet (water class, streaked with white water)
    into a plunge pool at its foot (flat, wadeable: no hole), foam round the splash, ferns and a root over the rocks.
    Only the outcrop collides (the strip along the back)."""
    import foliage as FO
    k.begin()
    rnd = random.Random(141)
    # the outcrop: boulders stacked in two courses, the notch between the upper ones
    for (x, y, z, rx, ry, h) in ((-1.05, 0.95, 0.0, 0.62, 0.55, 1.5), (1.05, 0.9, 0.0, 0.6, 0.58, 1.6), (0.0, 1.05, 0.0, 0.7, 0.45, 1.4),
                                 (-0.95, 1.0, 1.35, 0.55, 0.5, 1.3), (0.95, 1.0, 1.4, 0.5, 0.5, 1.4), (0.0, 1.2, 1.3, 0.45, 0.35, 1.25),
                                 (-1.2, 0.6, 0.0, 0.38, 0.35, 0.7), (1.25, 0.55, 0.0, 0.4, 0.32, 0.65)):
        N.rock(k, rnd, (x, y, z), rx, ry, h, ('stoneC', 'stoneB', 'mossD'), n=8, top=4, ink=rx > 0.5)
    for (x, z) in ((-0.95, 2.6), (0.95, 2.75)):
        FO.lobe(k, rnd, (x, 1.0, z), 0.4, ('moss', 'mossD', 'mossD'), n=9, squash=(1.2, 1.0, 0.4), jag=0.1)
    # the sheet: from the lip (z 2.55) curving out and down to the pool, in three bands across, white-water streaks
    def at(u, x):
        return (x * (1.0 + 0.25 * u), 0.62 - 0.9 * u * u, 2.55 - 2.5 * u + 0.35 * u * (1 - u))
    xs = (-0.36, -0.12, 0.12, 0.36)
    us = (0.0, 0.2, 0.45, 0.7, 1.0)
    quads = []
    for i in range(len(us) - 1):
        for j in range(len(xs) - 1):
            quads.append([at(us[i], xs[j]), at(us[i], xs[j + 1]), at(us[i + 1], xs[j + 1]), at(us[i + 1], xs[j])])
    k.polys(quads, 'pool', (0, -1, 0.3))
    for x in (-0.28, -0.05, 0.2):
        pts = []
        for u in (0.1, 0.4, 0.75, 0.98):
            p = at(u, x)
            pts.append((p[0], p[1] - 0.012, p[2]))
        for (a, b) in zip(pts, pts[1:]):
            k.polys([[a, (a[0] + 0.05, a[1], a[2]), (b[0] + 0.06, b[1], b[2]), b]], 'mortar', (0, -1, 0.3))
    # the plunge pool (flat, 6 cm over the ground, past the stream's level) and its foam, stones round it
    pts = [(math.cos(a) * rr * 1.25, -0.45 + math.sin(a) * rr * 0.85) for a, rr in ((i / 14 * 2 * math.pi, rnd.uniform(0.85, 1.0)) for i in range(14))]
    k.polys([[(x, y, 0.06) for (x, y) in pts]], 'pool', (0, 0, 1))
    k.polys([[(x * 0.55, y * 0.6 + 0.08, 0.065) for (x, y) in pts]], 'poolD', (0, 0, 1))
    for i in range(4):
        a = -math.pi / 2 + (i - 1.5) * 0.5
        cx, cy = math.cos(a) * 0.45, 0.3 + math.sin(a) * 0.35
        k.polys([[(cx + math.cos(t) * 0.16, cy + math.sin(t) * 0.1, 0.07 + 0.003 * i) for t in [j / 6 * 2 * math.pi for j in range(6)]]], 'mortar', (0, 0, 1))
    for i in range(6):
        a = i / 6 * 2 * math.pi + 0.3
        if math.sin(a) > 0.5:
            continue
        N.rock(k, rnd, (math.cos(a) * 1.35, -0.45 + math.sin(a) * 1.0, -0.05), 0.24, 0.2, 0.22, ('stoneB', 'stoneC', 'mossD'), n=8, top=3, ink=False)
    # planting: ferns on the outcrop's shoulders, a root over the top, leaves hanging by the fall
    _fern(k, rnd, -1.2, 1.1, 2.4, 0.9)
    _fern(k, rnd, 1.25, 1.0, 2.6, 0.8)
    k.tube([(0.7, 1.5, 3.1), (0.75, 0.9, 2.95), (1.0, 0.45, 1.9), (1.2, 0.3, 0.6), (1.3, 0.1, -0.05)], 0.07, 'root', seg=6, r1=0.04, ink=False)
    FO.droop_cluster(k, rnd, (-0.55, 0.55, 2.5), -math.pi / 2, 0.4, ('leaf3', 'leaf', 'leaf2'), n=4)
    FO.droop_cluster(k, rnd, (0.6, 0.55, 2.6), -math.pi / 2, 0.35, ('leaf', 'leaf3', 'leaf2'), n=3)
    k.col(-1.5, 1.5, 0.3, 1.5, 0.0, 2.6)
    k.finish('Waterfall', ao=ao)


def second_pass(k, ao):
    lean(k, 'Jungle_Lean_A', 81, 19.0)
    lean(k, 'Jungle_Lean_B', 82, 23.0)
    heliconia(k, ao)
    elephant_ear(k, ao)
    log_mossy(k, ao)
    stream(k)
    waterfall(k, ao)
    k.begin()
    rnd = random.Random(91)
    _tree(k, rnd, 0, 0, 16, 3.8, crowns=4)
    _tree(k, rnd, 4, -3, 11, 3.0, crowns=3)
    for i in range(2):
        _under(k, rnd, rnd.uniform(-4, 4), rnd.uniform(-4, 4), rnd.uniform(1.4, 2.0))
    k.finish('Jungle_Clump_D')
