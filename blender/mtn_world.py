"""kit-mountains open world: the alpine valley's natural edge (a slate rock shelf with the snow slope climbing behind
it, and on the valley's west side a rock lip over the drop to the far valley), its corners, cheap snowy spruces for the
slopes round the level and a far snow ridge for IB.Horizon (src/data/themes/mountains.js). Built on nm_kit.

Edge modules: Edge_<ka><a><kb><b> is one 1 m cell of edge; k is the kind at the module's -X / +X end (S the rock shelf,
L the lip over the drop), a / b the level there. Shelf levels 0 - 3 (face 1.35 / 1.9 / 2.7 / 4.2 m, by the gate cuts),
lip levels 0 - 1 (face 1.35 / 1.7 m). Neighbours share the kind and level at their common edge (the theme works them
out per grid vertex), so the shelf runs on without a seam, and a module may change kind along its length. The ring
cells collide to 1.2 m (theme.wall.height) and each face to its own height (_COL, wall.cols); movement-only bounds
keep everyone in above. EdgeC_<k><L> sweeps one profile a quarter turn round a convex corner of the play area."""
import math
import random

import nm_kit as N

# shelf level -> (face, ledge, top, depth) (nm_kit.edge_profile): the slope behind sinks into the code-built snow
SHELF = [(1.35, 1.75, 2.4, 4.5), (1.9, 2.2, 3.2, 5.0), (2.7, 3.1, 4.4, 5.5), (4.2, 4.7, 6.4, 6.5)]
LIP = [1.35, 1.7]
BANDS = [(0.55, 'rock2'), (0.3, 'rockd'), (0.8, 'rock'), (0.25, 'rock3'), (0.6, 'rock2'), (0.45, 'rock'), (0.2, 'rockd'), (0.7, 'rock3')]


def prof_shelf(L):
    f, l, t, d = SHELF[L]
    return N.edge_profile(f, l, t, depth=d, lip=0.22 + 0.05 * L, back=-0.6)


def prof_lip(L):
    """the rock lip at the valley's edge: the face, a flat snowy top, then the cliff falling away (the code-built
    ground drops 50 m beyond it)"""
    f = LIP[L]
    return [(-0.56, -0.6), (-0.55, f * 0.35), (-0.44, f * 0.7), (-0.52, f), (-0.32, f + 0.1), (0.35, f + 0.16), (1.1, f + 0.08),
            (1.65, f - 0.35), (2.05, f - 2.6), (2.45, -6.5), (2.9, -13.0), (3.0, -14.0)]


def prof(kind, L):
    """the face points (1 - 3) kept nearly in one plane: a module repeats every metre, so any in-and-out of the face would
    shade as a sawtooth along the whole shelf"""
    P = prof_lip(L) if kind == 'L' else prof_shelf(L)
    f = P[3][1]
    P[1], P[2], P[3] = (-0.54, f * 0.35), (-0.52, f * 0.7), (-0.51, f)
    return P


def face(kind, L):
    return LIP[L] if kind == 'L' else SHELF[L][0]


def rock_col(seed):
    """slate strata on the faces, snow on everything that faces up (ledges, the lip, the slope behind)"""
    st = N.Strata(seed, BANDS, warp=0.3, dip=(0.0, -0.02))

    def fn(x, y, z, nz):
        if nz > 0.62:
            return 'snow' if (z > 0.6 or nz > 0.85) else 'snow2'
        if nz > 0.38:
            return 'snow2'
        if nz < -0.35:
            return 'rockd'
        return st(0.0, y, z, nz)
    return fn


def edge_module(k, ka, a, kb, b, ao):
    k.begin()
    name = 'Edge_%s%d%s%d' % (ka, a, kb, b)
    rnd = random.Random(sum(ord(ch) * (i + 1) for i, ch in enumerate(name)))
    N.edge_bank(k, -0.5, 0.5, prof(ka, a), prof(kb, b), rock_col(11), rnd, n=1, jit=(0.0, 0.0), ink=False, both=True, quad=True, skew=0.0015,
                inset=0.003 + 0.004 * ((a * 3 + b + (ka == 'L') * 2 + (kb == 'L')) % 3))   # module types meeting on a grid line never share a cap plane
    fa, fb = face(ka, a), face(kb, b)
    # loose detail on a third of the modules: a snow-capped block on the ledge or a slab fallen at the foot
    r = random.Random(500 + a * 7 + b * 3 + (ka == 'L') * 11 + (kb == 'L') * 13)
    if r.random() < 0.34:
        if ka == 'S' and kb == 'S' and r.random() < 0.6:
            N.rock(k, r, (r.uniform(-0.25, 0.25), r.uniform(1.2, 2.2), (SHELF[a][1] + SHELF[b][1]) / 2 - 0.15), r.uniform(0.35, 0.5), 0.4, r.uniform(0.3, 0.55),
                   ('snow', 'rock', 'rockd'), n=7, top=3, ink=False)
        else:
            N.rock(k, r, (r.uniform(-0.25, 0.25), -0.55, r.uniform(-0.12, -0.04)), r.uniform(0.22, 0.32), 0.24, r.uniform(0.22, 0.4), ('snow', 'rock2', 'rockd'), n=7, top=3, ink=False)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, min(fa, fb))
    k.finish(name, ao=ao)


def edge_corner(k, kind, L, ao):
    k.begin()
    rnd = random.Random(700 + L + (kind == 'L') * 10)
    N.edge_corner(k, prof(kind, L), rock_col(11), rnd, n=3, ink=False)
    if kind == 'S':
        N.rock(k, rnd, (-1.0, 1.0, SHELF[L][1] - 0.1), 0.5, 0.45, 0.55, ('snow', 'rock', 'rockd'), n=8, top=4, ink=False)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, face(kind, L))
    k.finish('EdgeC_%s%d' % (kind, L), ao=ao)


def edges(k, ao):
    kinds = [('S', 4), ('L', 2)]
    for ka, na in kinds:
        for kb, nb in kinds:
            for a in range(na):
                for b in range(nb):
                    if abs(a - b) <= 1:
                        edge_module(k, ka, a, kb, b, ao)
    for kind, n in kinds:
        for L in range(n):
            edge_corner(k, kind, L, ao)


# ================================================================ cheap snowy spruces for the slopes (IB.Horizon)
def spruce_lathe(k, rnd, x, y, h, r, tiers, z0=0.0):
    """one spruce as a single lathe: a trunk foot, then `tiers` drooping tiers, each dark green below and snow-laden
    on its upper face (7 sides, no outline: hundreds of them stand round the valley)"""
    prof = [(0.16 * r / 1.8, z0 - rnd.uniform(0.25, 0.5)), (0.16 * r / 1.8, z0 + 0.45)]
    cols = ['trunk', 'trunk']
    zt = z0 + 0.45
    th = (h - 0.45) / (tiers + 0.35)
    for t in range(tiers):
        rr = r * (1.0 - t / (tiers + 0.6)) * rnd.uniform(0.92, 1.06)
        prof += [(rr, zt + th * 0.12), (rr * 0.55, zt + th * 0.55), (rr * 0.28, zt + th * 1.05)]
        cols += ['pine2', 'snow2' if t < tiers - 1 else 'snow', 'pine']
        zt += th * 0.78
    prof.append((0.0, z0 + h))
    cols.append('snow')

    def c(i):
        return cols[min(i, len(cols) - 1)]
    k.lathe(prof, c, seg=7, x=x, y=y, a0=rnd.uniform(0, 1), ink=False)


def trees(k, ao):
    for name, seed, h, r, tiers in (('Spruce_Lo_A', 1, 8.5, 2.2, 3), ('Spruce_Lo_B', 2, 12.0, 2.7, 4)):
        k.begin()
        spruce_lathe(k, random.Random(seed), 0, 0, h, r, tiers)
        k.finish(name)
    # a stand of spruces on a snow knoll (a mid-distance clump: one piece instead of seven)
    k.begin()
    rnd = random.Random(9)
    pts = []
    for i in range(10):
        a = i / 10 * 2 * math.pi
        pts.append((math.cos(a) * 9 * rnd.uniform(0.85, 1.1), math.sin(a) * 6 * rnd.uniform(0.85, 1.1), -0.6))
    for i in range(6):
        a = (i + 0.5) / 6 * 2 * math.pi
        pts.append((math.cos(a) * 5, math.sin(a) * 3.2, 1.3 * rnd.uniform(0.8, 1.1)))
    k.hullp(pts, lambda f: 'snow' if f.normal.z > 0.55 else 'snow2', ink=False)
    for i in range(7):
        a = i / 7 * 2 * math.pi + rnd.uniform(-0.3, 0.3)
        rr = rnd.uniform(0, 4.5) if i else 0.0
        spruce_lathe(k, rnd, math.cos(a) * rr, math.sin(a) * rr * 0.6, rnd.uniform(8, 13), rnd.uniform(2.0, 2.7), 3, z0=0.6)
    k.finish('Spruce_Stand')


# ================================================================ far snow ridge (a 120 m slice of the far ranges)
def far_ridge(k):
    k.begin()
    rnd = random.Random(21)
    st = []
    x = -60.0
    while x <= 60.0:
        top = 30 + 14 * math.sin(x * 0.045 + 0.6) + 6 * math.sin(x * 0.13 + 2.0) + rnd.uniform(-3, 3)
        st.append((x, [(14.0, -2.0), (10.0, top * 0.35), (5.0, top * 0.7), (1.5, top), (-4.0, top * 0.8 + rnd.uniform(-1, 1)), (-12.0, top * 0.45),
                       (-18.0, -2.0)]))
        x += rnd.uniform(7, 12)

    def c(i, j):
        return 'farsnow' if j in (2, 3) else ('far' if j in (1, 4) else 'rock2')
    N.loft_x(k, st, c, ink=False, caps=True, skip=(6,))
    k.finish('Far_Ridge')


def rail_fence(k, ao):
    """Rail_Fence: 2 m of split-rail fence along X (two weathered posts, two rails), stood on the lip over the drop"""
    k.begin()
    rnd = random.Random(31)
    for x in (-0.92, 0.92):
        k.cyl(x, rnd.uniform(-0.03, 0.03), -0.25, 0.075, 0.065, 1.45, 'log2', seg=6)
        k.cyl(x, 0.0, 1.2, 0.08, 0.02, 0.12, 'snow', seg=6, ink=False)
    for z, lean in ((0.55, 0.04), (1.0, -0.03)):
        k.bxr(0.0, 0.07, z + lean, 2.05, 0.08, 0.11, 'log', rot=(math.degrees(lean * 0.3), 0, 0))
        k.bxr(0.0, 0.07, z + lean + 0.075, 1.9, 0.09, 0.04, 'snow', ink=False)
    k.finish('Rail_Fence', ao=ao)


def far_peak(k, name, seed, H, R, lobes):
    """Far_Peak_A / B: a snow peak for the far ranges as a shaded heightfield (ridges running down from the summit,
    gullies between them, rock where it is steep, snow where it lies), no outline: a few hundred triangles that read as
    a mountain at 250 m, not a paper pyramid"""
    import bmesh as _bm
    from mathutils import Vector
    k.begin()
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(4)]
    n = 12
    P = k.m.parent
    vs = {}

    def hgt(x, y):
        r = math.hypot(x, y) / R
        a = math.atan2(y, x)
        ridge = 0.78 + 0.22 * math.cos(lobes * a + ph[0]) + 0.1 * math.cos((lobes + 2) * a + ph[1])
        base = max(0.0, 1.0 - r / ridge)
        return H * base ** 1.35 * (0.9 + 0.1 * math.sin(x * 0.05 + ph[2]) * math.cos(y * 0.06 + ph[3])) - 3.0 * (r > 0.98)
    for i in range(n + 1):
        for j in range(n + 1):
            x, y = -R + 2 * R * i / n, -R + 2 * R * j / n
            vs[i, j] = k.m.bm.verts.new(P @ Vector((x, y, hgt(x, y) - 2.0)))
    fs = []
    for i in range(n):
        for j in range(n):
            a, b, c, d = vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1]
            if max(v.co.z for v in (a, b, c, d)) <= -1.9:
                continue
            fs += [k.m.bm.faces.new((a, b, c)), k.m.bm.faces.new((a, c, d))]
    _bm.ops.recalc_face_normals(k.m.bm, faces=fs)
    for f in fs:
        f.normal_update()
        if f.normal.z < 0:
            f.normal_flip()

    def col(f):
        z = f.calc_center_median().z
        if f.normal.z > 0.62 and z > H * 0.22:
            return 'farsnow'
        if f.normal.z > 0.5 and z > H * 0.55:
            return 'snow2'
        return 'far' if z > H * 0.3 else 'rock2'
    k._tag(fs, col)
    k._mark(False)
    k.finish(name)


def build(k, ao):
    far_peak(k, 'Far_Peak_A', 51, 120.0, 150.0, 3)
    far_peak(k, 'Far_Peak_B', 57, 85.0, 120.0, 4)
    edges(k, ao)
    rail_fence(k, ao)
    trees(k, ao)
    far_ridge(k)
