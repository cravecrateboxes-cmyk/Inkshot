"""Shared shapes for the map asset upgrade, batch J (kit-icecream, kit-mossgarden, kit-pelagic, kit-venetian).

Two families of helpers, both drawing into an ib_lib Model / smallcity PM `m` in its current m.parent frame:

* 3D desserts and small solids (mesh, ring_solid, tube, scoop, waffle_cone, cherry, whip, swirl, sprinkles, wafer):
  lumpy scoops with a frilly lip ring and drips that run down the cone, waffle cones with a raised diamond lattice
  (ridges and sunk pockets) and a rolled lip, dimpled cherries on a stem, piped cream, soft-serve twists.
* Painted illustrations on a -Y facing plane (class Paint): every form is an outlined shape (an ink layer behind it),
  shaded (a darker under-shape, the lit colour offset up-left on it) with a highlight; cones carry a waffle grid of
  pockets and a rolled lip, scoops a bumpy edge with drips, cherries a stem and a leaf. Each layer sits 3 mm in front
  of the one under it (ib_lib.check_zfight tolerance is 2.5 mm); disjoint shapes share a layer.

Also: rock / boulder clusters, a planked crate and lobed foliage clumps for the outdoor kits. Nothing here adds
collision. Fine detail is hull='none' (no outline shell) and sits 3 mm proud of what it is on.
"""
import math
import random

import bmesh
from mathutils import Vector

from parking_base import poly

STEP = 0.003


# ============================================================================================ mesh primitives
def mesh(m, verts, faces, color, hull='full', recalc=True):
    """one shape from verts (piece frame) and faces (index lists); color: a palette name, a list (one per face) or
    fn(i) -> name"""
    bm, P = m.bm, m.parent
    vs = [bm.verts.new(P @ Vector(v)) for v in verts]
    fs = []
    for i, f in enumerate(faces):
        try:
            face = bm.faces.new([vs[j] for j in f])
        except ValueError:
            continue
        c = color[i] if isinstance(color, list) else (color(i) if callable(color) else color)
        face.material_index = m.pal.index(c)
        fs.append(face)
    if recalc and fs:
        bmesh.ops.recalc_face_normals(bm, faces=fs)
    m.nshape += 1
    for f in fs:
        f[m.shape] = m.nshape
    if hasattr(m, 'hmode') and hull != 'full':
        m.hmode[m.nshape] = hull
    return fs


def ring_solid(m, rings, color, bottom=None, top=None, hull='full'):
    """a closed solid from rings of equal length (lists of 3D points, bottom to top) capped by a bottom and a top
    point (or flat caps when None); color: name or fn(band) -> name (band -1 = bottom cap, len(rings) - 1 = top)"""
    n = len(rings[0])
    verts = [p for r in rings for p in r]
    faces, cols = [], []
    cf = color if callable(color) else (lambda b: color)
    for b in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n
            faces.append([b * n + i, b * n + j, (b + 1) * n + j, (b + 1) * n + i])
            cols.append(cf(b))
    if bottom is not None:
        verts.append(bottom)
        bi = len(verts) - 1
        for i in range(n):
            faces.append([bi, (i + 1) % n, i])
            cols.append(cf(-1))
    else:
        faces.append(list(range(n))[::-1])
        cols.append(cf(-1))
    L = (len(rings) - 1) * n
    if top is not None:
        verts.append(top)
        ti = len(verts) - 1
        for i in range(n):
            faces.append([L + i, L + (i + 1) % n, ti])
            cols.append(cf(len(rings) - 1))
    else:
        faces.append([L + i for i in range(n)])
        cols.append(cf(len(rings) - 1))
    return mesh(m, verts, faces, cols, hull=hull)


def circle(c, r, n, a0=0.0, z=None, sx=1.0, sy=1.0):
    x, y, zz = c
    return [(x + math.cos(a0 + 2 * math.pi * i / n) * r * sx, y + math.sin(a0 + 2 * math.pi * i / n) * r * sy,
             zz if z is None else z) for i in range(n)]


def tube(m, pts, radii, color, seg=6, hull='none', end=None):
    """a tube along a polyline (closed; capped flat, or to a point `end` past the last ring)"""
    rings = []
    P = [Vector(p) for p in pts]
    for k, p in enumerate(P):
        d = (P[min(k + 1, len(P) - 1)] - P[max(k - 1, 0)]).normalized()
        u = d.orthogonal().normalized()
        v = d.cross(u)
        r = radii[k] if isinstance(radii, (list, tuple)) else radii
        rings.append([tuple(p + (u * math.cos(2 * math.pi * i / seg) + v * math.sin(2 * math.pi * i / seg)) * r) for i in range(seg)])
    return ring_solid(m, rings, color, top=end, hull=hull)


# ============================================================================================ 3D desserts
SHADE = {'vanilla': 'wafL', 'strawb': 'rasp', 'chocF': 'choc', 'mintF': 'mintD', 'pista': 'leaf', 'blueb': 'grape',
         'mango': 'orange', 'rasp': 'pinkD', 'cookie': 'cardL', 'caramel': 'wafD', 'grape': 'blueb', 'bubble': 'sky',
         'coffee': 'choc', 'lime': 'pista', 'peach': 'mango', 'cotton': 'neonP', 'lemon': 'mango', 'cherry': 'chocD',
         'white': 'cookie', 'wallC': 'wafL', 'strawbD': 'rasp', 'lilac': 'grape', 'sky': 'blueb', 'waf': 'wafD'}


def scoop(m, x, y, z, r, c, rnd, drip=None, ndrip=3, cone_r=None, seg=None, hull=None, lumps=1.0, tall=1.0):
    """a scoop of ice cream on z: a tucked base, a frilly lip ring (the edge the scoop was pressed off with), a crease,
    a lumpy dome; drips (colour `drip`, default the scoop's own) run down from the lip -- over a cone of opening
    radius cone_r at z (it narrows 1 : 2.5 below) or straight down a dish rim"""
    seg = seg or (13 if r > 0.15 else 9 if r > 0.06 else 7)
    ph = [rnd.uniform(0, 2 * math.pi) for _ in range(4)]

    def lump(a, lv):
        return 1 + lumps * (0.055 * math.sin(3 * a + ph[0] + lv) + 0.035 * math.sin(5 * a + ph[1] - lv * 1.7) +
                            0.02 * math.sin(7 * a + ph[2] + lv * 0.6))
    prof = [(0.84, 0.0), (1.09, 0.13), (0.97, 0.25), (1.0, 0.5), (0.86, 0.86), (0.56, 1.12), (0.2, 1.27)]
    if seg <= 8:
        prof = [(0.84, 0.0), (1.08, 0.13), (0.98, 0.3), (0.86, 0.82), (0.36, 1.2)]
    rings = []
    for lv, (pf, hf) in enumerate(prof):
        ring = []
        for i in range(seg):
            a = 2 * math.pi * (i + 0.5 * (lv % 2)) / seg + rnd.uniform(-0.06, 0.06)
            k = lump(a, lv) * (1 + (0.06 * (-1) ** i if lv == 1 else 0.0))
            ring.append((x + math.cos(a) * r * pf * k, y + math.sin(a) * r * pf * k,
                         z + r * hf * tall * (1 + (0.04 * (k - 1) if lv > 1 else 0.0))))
        rings.append(ring)
    ring_solid(m, rings, c, bottom=(x, y, z - 0.02 * r), top=(x + r * 0.03, y - r * 0.02, z + r * 1.32 * tall),
               hull=hull or ('full' if r > 0.05 else 'none'))
    drip = drip or c
    for k in range(ndrip if (drip or cone_r) else 0):
        a = 2 * math.pi * (k + rnd.uniform(0.1, 0.5)) / max(1, ndrip) + ph[3]
        L = r * rnd.uniform(0.35, 0.75)
        rr = r * rnd.uniform(0.1, 0.14)
        pts, rad = [], []
        for t in (0.0, 0.45, 0.85, 1.0):
            zz = z + r * 0.12 - L * t
            if cone_r is not None:
                R = max(0.0, cone_r - (z - zz) / 2.5) + rr * (0.55 if t > 0 else 0.9)
            else:
                R = r * (1.04 - 0.02 * t)
            pts.append((x + math.cos(a) * R, y + math.sin(a) * R, zz))
            rad.append(rr * (1.0, 0.8, 0.95, 0.75)[[0.0, 0.45, 0.85, 1.0].index(t)])
        tube(m, pts, rad, drip, seg=5 if r > 0.08 else 4, end=(pts[-1][0], pts[-1][1], pts[-1][2] - rr * 0.8))


def waffle_cone(m, x, y, zt, z1, r, n=10, rows=3, c='waf', pocket='caramel', lip='wafL', full=True, hull='full',
                lip_r=0.1, a0=0.0, r0=0.0):
    """a waffle cone standing on its tip (zt) opening to radius r at z1 (or a frustum from radius r0): a diamond
    lattice of ridges round sunk pockets (full) or flat diamonds with pocket panels 2 mm proud (lite), and a rolled
    lip ring"""
    K = 2 * rows
    pts = []
    idx = {}
    for k in range(K + 1):
        zz = zt + (z1 - zt) * k / K
        rk = r0 + (r - r0) * k / K
        if k == 0 and r0 <= 0:
            idx[(0, 0)] = len(pts)
            pts.append((x, y, zt))
            continue
        for i in range(n):
            a = a0 + 2 * math.pi * (i + 0.5 * (k % 2)) / n
            idx[(k, i)] = len(pts)
            pts.append((x + math.cos(a) * rk, y + math.sin(a) * rk, zz))

    def V(k, i):
        return idx[(0, 0)] if (k == 0 and r0 <= 0) else idx[(k, i % n)]
    faces, cols, pockets = [], [], []
    for k in range(1, K):
        o = k % 2
        for i in range(n):
            j = i if o == 0 else i + 1          # ring k +- 1 vertex between ring-k vertices i and i + 1
            dn, rt, up, lt = V(k - 1, j), V(k, i + 1), V(k + 1, j), V(k, i)
            quad = [dn, rt, up, lt]
            if full:
                Q = [Vector(pts[q]) for q in quad]
                cen = sum(Q, Vector()) / 4
                ax = Vector((x, y, cen.z))
                sink = (cen - ax).normalized() * (-0.07 * (cen - ax).length)
                inner = []
                for q in Q:
                    inner.append(len(pts))
                    pts.append(tuple(q.lerp(cen, 0.42) + sink))
                for e in range(4):
                    faces.append([quad[e], quad[(e + 1) % 4], inner[(e + 1) % 4], inner[e]])
                    cols.append(c)
                faces.append(inner)
                cols.append(pocket)
            else:   # lite: each diamond split across, a toasted lower half under a pale upper half (a woven read)
                faces.append([dn, rt, lt])
                cols.append(pocket)
                faces.append([lt, rt, up])
                cols.append(c)
    for i in range(n):          # the rim teeth: the bottom halves of the diamonds the rim cuts (K is even: ring K - 1
        faces.append([V(K, i), V(K, i + 1), V(K - 1, i)])     # vertex i sits between ring-K vertices i and i + 1)
        cols.append(c)
    faces.append([V(K, i) for i in range(n)])     # the open top, closed (the scoop sits on it)
    cols.append(pocket)
    if r0 > 0:                                     # a frustum: the bottom teeth and the base
        for i in range(n):
            faces.append([V(0, i + 1), V(0, i), V(1, i)])
            cols.append(c)
        faces.append([V(0, i) for i in range(n)][::-1])
        cols.append(c)
    mesh(m, pts, faces, cols, hull=hull)
    if not full and pockets:
        vs, fs = [], []
        for Q in pockets:
            cen = sum(Q, Vector()) / 4
            out = (cen - Vector((x, y, cen.z))).normalized() * 0.0034
            b = len(vs)
            vs += [tuple(q.lerp(cen, 0.45) + out) for q in Q]
            fs.append([b, b + 1, b + 2, b + 3])
        mesh(m, vs, fs, pocket, hull='none', recalc=False)
        _face_out(m, x, y)
    # rolled lip: a lumpy torus at the rim
    tr = max(0.006, r * lip_r)
    nseg = max(10, n * 2) if r > 0.1 else max(6, n)
    rings = []
    sides = 5 if r > 0.3 else 4 if r > 0.1 else 3
    for s in range(sides):
        b = 2 * math.pi * s / sides
        rings.append([(x + math.cos(2 * math.pi * i / nseg + a0) * (r + tr * 0.3 + tr * math.cos(b)),
                       y + math.sin(2 * math.pi * i / nseg + a0) * (r + tr * 0.3 + tr * math.cos(b)),
                       z1 + tr * 0.4 + tr * math.sin(b)) for i in range(nseg)])
    _torus_rings(m, rings, lip, hull='none')


def _face_out(m, x, y):
    """turn the newest shape's faces away from the axis (x, y) in piece space (flat panels on a cone)"""
    sid = m.nshape
    Pi = m.parent.inverted()
    for f in m.bm.faces:
        if f[m.shape] != sid:
            continue
        f.normal_update()
        c = Pi @ f.calc_center_median()
        nl = (Pi.to_3x3() @ f.normal)
        if nl.x * (c.x - x) + nl.y * (c.y - y) < 0:
            f.normal_flip()


def _torus_rings(m, rings, color, hull='none'):
    """a closed torus from cross-section rings (each a ring round the big circle): rings[s][i]"""
    S, N = len(rings), len(rings[0])
    verts = [p for r in rings for p in r]
    faces = []
    for s in range(S):
        t = (s + 1) % S
        for i in range(N):
            j = (i + 1) % N
            faces.append([s * N + i, s * N + j, t * N + j, t * N + i])
    return mesh(m, verts, faces, color, hull=hull)


def cherry(m, x, y, z, r, stem='leaf', seg=None, hull=None, lean=0.0):
    """a cherry resting on z: a round fruit with a dimple at the top, a curved stem (ink-free)"""
    seg = seg or (9 if r > 0.05 else 7 if r > 0.03 else 5)
    nr = 4 if r > 0.05 else 3 if r > 0.03 else 2
    rings = []
    for k in range(1, nr + 1):
        e = -math.pi / 2 + math.pi * k / (nr + 1)
        rings.append(circle((x, y, z + r + math.sin(e) * r), math.cos(e) * r * (1.04 if k == nr else 1.0), seg))
    ring_solid(m, rings, 'cherry', bottom=(x, y, z + 0.04 * r), top=(x, y, z + 1.78 * r),
               hull=hull or ('full' if r > 0.04 else 'none'))
    if stem:
        p0 = (x, y, z + 1.76 * r)
        p1 = (x + r * (0.25 + lean), y - r * 0.1, z + 2.6 * r)
        p2 = (x + r * (0.75 + lean), y - r * 0.15, z + 3.2 * r)
        tube(m, [p0, p1, p2], [r * 0.11, r * 0.09, r * 0.07], stem, seg=4)


def whip(m, x, y, z, r, h, c='white', seg=None, tiers=4, twist=0.5, hull=None):
    """piped whipped cream: star-section rings narrowing and twisting up to a curled peak"""
    seg = seg or (16 if r > 0.1 else 10 if r > 0.05 else 6)
    rings = []
    for k in range(tiers + 1):
        t = k / (tiers + 0.6)
        rr = r * (1 - t) ** 0.85 * (1.0 if k else 0.92)
        rings.append([(x + math.cos(a) * rr * (1 + 0.14 * math.cos(seg // 2 * a + twist * k * 3)),
                       y + math.sin(a) * rr * (1 + 0.14 * math.cos(seg // 2 * a + twist * k * 3)),
                       z + h * (k / (tiers + 1)) + (0.04 * h * math.sin(a * 2 + k) if k else 0.0))
                      for a in [2 * math.pi * i / seg for i in range(seg)]])
    ring_solid(m, rings, c, bottom=(x, y, z), top=(x + r * 0.12, y, z + h), hull=hull or ('full' if r > 0.05 else 'none'))


def swirl(m, x, y, z, r, h, cols=('vanilla', 'strawb'), turns=2.6, tube_r=None, seg=6, steps=26):
    """a soft-serve twist: two tubes winding up a narrowing helix (half a turn apart) to a curled tip"""
    tube_r = tube_r or r * 0.42
    for s, c in enumerate(cols):
        pts, rad = [], []
        for k in range(steps + 1):
            t = k / steps
            a = 2 * math.pi * turns * t + math.pi * s
            R = r * (1 - 0.82 * t)
            pts.append((x + math.cos(a) * R, y + math.sin(a) * R, z + tube_r * 0.7 + h * 0.86 * t + 0.07 * h * s / len(cols)))
            rad.append(tube_r * (1 - 0.55 * t))
        tip = (x + math.cos(2 * math.pi * turns + math.pi * s) * r * 0.05, y, z + h)
        tube(m, pts, rad, c, seg=seg, hull='full' if s == 0 else 'none', end=tip)


SCOOP_DOME = [(0.97, 0.25), (1.0, 0.5), (0.86, 0.86), (0.56, 1.12), (0.2, 1.27), (0.0, 1.32)]


def sprinkles(m, rnd, x, y, z, r, n, cols=('cherry', 'lemon', 'sky', 'mintD', 'lilac', 'white'), tall=1.0, s=None, tmin=0.12):
    """little rods lying on the dome of a scoop (base x, y, z, radius r: the scoop() profile)"""
    s = s or r * 0.13
    for k in range(n):
        t = rnd.uniform(tmin, 0.95) * (len(SCOOP_DOME) - 1)
        i = min(int(t), len(SCOOP_DOME) - 2)
        f = t - i
        pf = SCOOP_DOME[i][0] * (1 - f) + SCOOP_DOME[i + 1][0] * f
        hf = SCOOP_DOME[i][1] * (1 - f) + SCOOP_DOME[i + 1][1] * f
        a = rnd.uniform(0, 2 * math.pi)
        p = Vector((x + math.cos(a) * r * pf * 1.03, y + math.sin(a) * r * pf * 1.03, z + r * hf * tall + s * 0.15))
        t_ = Vector((-math.sin(a), math.cos(a), rnd.uniform(-0.7, 0.7))).normalized() * s
        m.bm_(tuple(p - t_), tuple(p + t_), s * 0.42, cols[k % len(cols)], hull='none')


def wafer(m, x, y, z, w, h, a=0.25, c='wafL', dark='waf'):
    """a fan wafer stuck in a sundae: a thin slab tilted back, scored (painted stripes both faces)"""
    sa, ca = math.sin(a), math.cos(a)
    t = 0.008
    corners = []
    for (u, v, d) in ((-w, 0, -t), (w, 0, -t), (w, h, -t), (-w, h, -t), (-w, 0, t), (w, 0, t), (w, h, t), (-w, h, t)):
        corners.append((x + u, y + d * ca + v * sa, z + v * ca - d * sa))
    mesh(m, corners, [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], c, hull='none')


def dish(m, x, y, z, rads, hgts, c='glassL', seg=12, sy=1.0, hull='none'):
    """a round (or oval: sy) dish / bowl / glass from radii at heights (a closed solid)"""
    rings = [circle((x, y, z + h), r, seg, sy=sy) for (r, h) in zip(rads, hgts)]
    return ring_solid(m, rings, c, hull=hull)


def shake3d(m, x, y, z, c, top, rnd):
    """a milkshake: a footed flared glass full of shake, a glass rim, piped cream and a topping (a cherry and a
    striped straw / a chocolate drizzle ring and wafer rolls / sprinkles)"""
    dish(m, x, y, z, [0.04, 0.04, 0.012, 0.012], [0.0, 0.012, 0.016, 0.08], 'glassL', seg=10)
    dish(m, x, y, z + 0.08, [0.042, 0.06, 0.068], [0.0, 0.12, 0.2], c, seg=12, hull='full')
    m.cy((x, y, z + 0.192), 0.071, 0.071, 0.016, 'glassL', seg=12, caps=False, hull='none')
    whip(m, x, y, z + 0.2, 0.062, 0.085, seg=10, tiers=3)
    if top == 'cherry':
        cherry(m, x + 0.005, y, z + 0.272, 0.018, seg=6)
        pts = [(x + 0.02 + 0.005 * k, y - 0.005 - 0.002 * k, z + 0.12 + 0.045 * k) for k in range(7)]
        tube(m, pts, 0.0065, lambda b: ('cherry', 'white')[b % 2], seg=5)
    elif top == 'wafer':
        rings = []
        for t in range(4):
            b = 2 * math.pi * t / 4
            rings.append([(x + math.cos(2 * math.pi * i / 10) * (0.045 + 0.007 * math.cos(b)),
                           y + math.sin(2 * math.pi * i / 10) * (0.045 + 0.007 * math.cos(b)), z + 0.232 + 0.007 * math.sin(b)) for i in range(10)])
        _torus_rings(m, rings, 'chocD')
        for k in range(2):
            tube(m, [(x - 0.01 + k * 0.02, y, z + 0.22), (x - 0.025 + k * 0.05, y - 0.01, z + 0.33)], 0.008, 'wafL', seg=5)
    else:
        sprinkles(m, rnd, x, y, z + 0.2, 0.05, 8, s=0.008, tall=1.2)


def sundae3d(m, x, y, z, flavours, rnd, sauce='chocF'):
    """a sundae in a footed tulip dish: two scoops, sauce over them with drips, piped cream and a cherry"""
    dish(m, x, y, z, [0.045, 0.045, 0.012, 0.012], [0.0, 0.01, 0.014, 0.06], 'glassL', seg=10)
    dish(m, x, y, z + 0.06, [0.025, 0.06, 0.078, 0.074], [0.0, 0.03, 0.06, 0.062], 'glassL', seg=12, hull='full')
    for k, c in enumerate(flavours[:2]):
        scoop(m, x + (k - 0.5) * 0.05, y + 0.005 * k, z + 0.1, 0.045, c, rnd, seg=8)
    if sauce:
        dish(m, x, y, z + 0.155, [0.06, 0.052, 0.03], [0.0, 0.015, 0.028], sauce, seg=10)
        for k in range(3):
            a = 2 * math.pi * k / 3 + 0.4
            tube(m, [(x + math.cos(a) * 0.058, y + math.sin(a) * 0.058, z + 0.16), (x + math.cos(a) * 0.066, y + math.sin(a) * 0.066, z + 0.125)],
                 [0.008, 0.006], sauce, seg=4, end=(x + math.cos(a) * 0.066, y + math.sin(a) * 0.066, z + 0.115))
    whip(m, x, y, z + 0.175, 0.04, 0.06, seg=8, tiers=3)
    cherry(m, x + 0.004, y, z + 0.228, 0.016, seg=6)


def cup3d(m, x, y, z, flav, rnd, cup='pinkD', band='wallC'):
    """a paper cup of ice cream: a tapered cup with a printed band, a heaped scoop, sprinkles, a wooden spoon"""
    dish(m, x, y, z, [0.036, 0.048], [0.0, 0.075], cup, seg=10, hull='full')
    m.cy((x, y, z + 0.038), 0.0435, 0.0455, 0.018, band, seg=10, caps=False, hull='none')
    scoop(m, x, y, z + 0.068, 0.047, flav, rnd, seg=9)
    sprinkles(m, rnd, x, y, z + 0.068, 0.047, 6, s=0.007)
    tube(m, [(x + 0.012, y - 0.01, z + 0.1), (x + 0.03, y - 0.025, z + 0.16)], [0.006, 0.009], 'woodL', seg=4)


def banana_split3d(m, x, y, z, rnd):
    """a banana split: an oval glass boat, banana halves along its sides, three scoops, sauces, cream and cherries"""
    dish(m, x, y, z, [0.16, 0.19, 0.2], [0.0, 0.035, 0.045], 'glassL', seg=14, sy=0.38, hull='full')
    for s in (-1, 1):
        pts = [(x + t * 0.17, y + s * 0.05 - s * 0.012 * (1 - (t * t)), z + 0.055 + 0.012 * (1 - t * t)) for t in (-1.0, -0.5, 0.0, 0.5, 1.0)]
        tube(m, pts, [0.01, 0.017, 0.019, 0.017, 0.01], 'lemon', seg=5, hull='full')
    for k, (c, sc) in enumerate((('chocF', 'caramel'), ('vanilla', 'chocF'), ('strawb', 'rasp'))):
        px = x + (k - 1) * 0.1
        scoop(m, px, y, z + 0.045, 0.048, c, rnd, seg=8)
        dish(m, px, y, z + 0.1, [0.034, 0.028, 0.012], [0.0, 0.01, 0.018], sc, seg=8)
        whip(m, px + 0.004, y, z + 0.112, 0.022, 0.035, seg=8, tiers=2)
        cherry(m, px + 0.006, y, z + 0.143, 0.012, seg=6, stem='leaf' if k == 1 else None)


def cake3d(m, x, y, z, r, h, c, kind, rnd, top='white', board=True):
    """an ice cream cake on a board: a ganache cap dripping down the side and cherries ('drip'), a piped rosette
    border, a piped skirt and a cherry ('rosette'), or a sprinkled top with a scoop and a wafer ('scoop')"""
    sg = 12 if r > 0.25 else 10
    if board:
        dish(m, x, y, z, [r * 1.12, r * 1.12], [0.0, 0.008], 'chrome', seg=sg - 2)
    dish(m, x, y, z + 0.008, [r, r, r * 0.97], [0.0, h * 0.94, h], c, seg=sg, hull='none')
    if kind == 'drip':
        dish(m, x, y, z + h - 0.004, [r * 1.01, r * 0.99, r * 0.8], [0.0, 0.012, 0.018], 'chocF', seg=sg)
        for k in range(5):
            a = 2 * math.pi * k / 5 + rnd.uniform(0, 0.4)
            L = h * rnd.uniform(0.2, 0.5)
            tube(m, [(x + math.cos(a) * r * 1.0, y + math.sin(a) * r * 1.0, z + h), (x + math.cos(a) * r * 1.01, y + math.sin(a) * r * 1.01, z + h - L)],
                 [0.012, 0.01], 'chocF', seg=3, end=(x + math.cos(a) * r * 1.01, y + math.sin(a) * r * 1.01, z + h - L - 0.01))
        for k in range(3):
            a = 2 * math.pi * k / 3
            cherry(m, x + math.cos(a) * r * 0.45, y + math.sin(a) * r * 0.45, z + h + 0.012, 0.022, stem=None)
    elif kind == 'rosette':
        for k in range(6):
            a = 2 * math.pi * k / 6
            whip(m, x + math.cos(a) * r * 0.76, y + math.sin(a) * r * 0.76, z + h, 0.03, 0.04, c=top, seg=5, tiers=1)
        m.cy((x, y, z + 0.008), r * 1.02, r * 1.02, 0.025, top, seg=sg, caps=False, hull='none')
        cherry(m, x, y, z + h, 0.028, stem=None)
    else:
        sprinkles(m, rnd, x, y, z + h - r * 0.35, r * 0.95, 8, s=0.012, tall=0.28, tmin=0.5)
        scoop(m, x, y, z + h, 0.06, top, rnd, seg=7)
        wafer(m, x + 0.03, y + 0.02, z + h + 0.03, 0.025, 0.07, a=0.4)


def topping_heap(m, x, y, z, hx, hy, c, kind, rnd):
    """a heaped topping bin: a low lumpy mound; balls, sprinkle rods or crumbs over it"""
    rings = []
    for k, (f, dz) in enumerate(((1.0, 0.0), (0.75, 0.018), (0.35, 0.03))):
        rings.append([(x + math.cos(a) * hx * f * rnd.uniform(0.9, 1.05), y + math.sin(a) * hy * f * rnd.uniform(0.9, 1.05), z + dz * rnd.uniform(0.8, 1.25))
                      for a in [2 * math.pi * i / 8 for i in range(8)]])
    ring_solid(m, rings, c, bottom=(x, y, z - 0.003), top=(x, y, z + 0.036), hull='none')
    cols = ('cherry', 'lemon', 'sky', 'mintD', 'lilac', 'orange')
    done = []

    def spot(minimum, tries=12):
        for _ in range(tries):
            a = rnd.uniform(0, 2 * math.pi)
            rr = rnd.uniform(0.0, 0.62)
            px, py = x + math.cos(a) * hx * rr, y + math.sin(a) * hy * rr
            if all(math.hypot(px - u, py - v) > minimum for (u, v) in done):
                done.append((px, py))
                return px, py, rr
        return None
    if kind == 'balls':
        for k in range(5):
            s_ = spot(0.036)
            if s_:
                m.sp((s_[0], s_[1], z + 0.026 - 0.01 * s_[2] + 0.001 * k), 0.016, c, seg=(5, 3), hull='none')
    elif kind == 'dots':
        for k in range(7):
            s_ = spot(0.022)
            if s_:
                px, py, rr = s_
                a = rnd.uniform(0, math.pi)
                d = (math.cos(a) * 0.008, math.sin(a) * 0.008)
                zz = z + 0.031 - 0.012 * rr + 0.0007 * k
                m.bm_((px - d[0], py - d[1], zz), (px + d[0], py + d[1], zz + 0.002), 0.006, cols[k % 6], hull='none')


def topiary(m, rnd, x, y, z, r, cols, lobes=6):
    """a clipped topiary ball made of lobes: overlapping jittered clumps round a core, lit tops, shaded undersides"""
    from upgrade_shapes_c import model_hull, ell_pts, shade
    f = shade(*cols)
    model_hull(m, ell_pts(rnd, (x, y, z), r * 0.8, r * 0.8, r * 0.75), f)
    for k in range(lobes):
        a = 2 * math.pi * k / lobes + rnd.uniform(-0.3, 0.3)
        e = rnd.uniform(-0.5, 0.9)
        c = (x + math.cos(a) * math.cos(e) * r * 0.48, y + math.sin(a) * math.cos(e) * r * 0.48, z + math.sin(e) * r * 0.45)
        rr = r * rnd.uniform(0.48, 0.6)
        model_hull(m, ell_pts(rnd, c, rr, rr, rr * 0.85, rings=((-40, 5), (10, 6), (50, 4)), jit=0.18), f)


def flower(m, x, y, z, r, c, centre='lemon'):
    """a little five-petal flower facing out and up, ink-free"""
    out = Vector((x, y, 0.0)).normalized() if abs(x) + abs(y) > 1e-6 else Vector((0, -1, 0))
    nrm = (out + Vector((0, 0, 0.8))).normalized()
    u = nrm.orthogonal().normalized()
    v = nrm.cross(u)
    c0 = Vector((x, y, z)) + nrm * 0.01
    for k in range(5):
        a = 2 * math.pi * k / 5
        d = (u * math.cos(a) + v * math.sin(a))
        p = c0 + d * r * 0.55
        poly(m, [tuple(p + (u * math.cos(2 * math.pi * i / 6) + v * math.sin(2 * math.pi * i / 6)) * r * 0.3) for i in range(6)], c, tuple(nrm))
    poly(m, [tuple(c0 + nrm * 0.003 + (u * math.cos(2 * math.pi * i / 6) + v * math.sin(2 * math.pi * i / 6)) * r * 0.25) for i in range(6)],
         centre, tuple(nrm))


# ============================================================================================ painted pictures
def offset(pts, d):
    """grow a polygon (2D, either winding) by d (negative: shrink); mitred, clamped"""
    n = len(pts)
    A = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    s = 1 if A > 0 else -1
    out = []
    for i in range(n):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % n]
        e1 = (p1[0] - p0[0], p1[1] - p0[1])
        e2 = (p2[0] - p1[0], p2[1] - p1[1])
        l1, l2 = math.hypot(*e1) or 1e-9, math.hypot(*e2) or 1e-9
        n1 = (e1[1] / l1 * s, -e1[0] / l1 * s)
        n2 = (e2[1] / l2 * s, -e2[0] / l2 * s)
        b = (n1[0] + n2[0], n1[1] + n2[1])
        lb = math.hypot(*b)
        b = n1 if lb < 1e-6 else (b[0] / lb, b[1] / lb)
        k = max(0.45, b[0] * n1[0] + b[1] * n1[1])
        out.append((p1[0] + b[0] * d / k, p1[1] + b[1] * d / k))
    return out


def ellipse(cx, cz, rx, rz, n=12, rot=0.0):
    c, s = math.cos(rot), math.sin(rot)
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        u, v = math.cos(a) * rx, math.sin(a) * rz
        out.append((cx + u * c - v * s, cz + u * s + v * c))
    return out


def shift(pts, du, dv):
    return [(u + du, v + dv) for (u, v) in pts]


def clip(poly_, clipper):
    """Sutherland-Hodgman: a polygon clipped by a convex CCW clipper (2D)"""
    out = poly_
    for i in range(len(clipper)):
        a, b = clipper[i], clipper[(i + 1) % len(clipper)]
        inp, out = out, []
        if not inp:
            break

        def inside(p):
            return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= 0

        def cut(p, q):
            x1, y1, x2, y2 = p[0], p[1], q[0], q[1]
            x3, y3, x4, y4 = a[0], a[1], b[0], b[1]
            den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
            t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
            return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))
        for j in range(len(inp)):
            p, q = inp[j - 1], inp[j]
            if inside(q):
                if not inside(p):
                    out.append(cut(p, q))
                out.append(q)
            elif inside(p):
                out.append(cut(p, q))
    return out


def scoop_pts(cx, cz, r, rnd, drips=(0.25, 0.7), bumps=5, scallops=5, lumpy=1.0):
    """a painted scoop: a lumpy dome over a scalloped bottom edge with rounded drips"""
    pts = []
    ph = rnd.uniform(0, 2 * math.pi)
    N = 20 if r > 0.08 else 12
    for i in range(N + 1):
        a = math.radians(-14 + 208 * i / N)
        k = 1 + lumpy * (0.045 * math.sin(bumps * a + ph) + rnd.uniform(-0.012, 0.012))
        pts.append((cx + math.cos(a) * r * 1.03 * k, cz + math.sin(a) * r * 0.9 * k))
    xl, xr = pts[-1][0], pts[0][0]
    zb = cz - r * 0.22
    for s in range(scallops):
        x0 = xl + (xr - xl) * s / scallops
        x1 = xl + (xr - xl) * (s + 1) / scallops
        w = x1 - x0
        xm = (x0 + x1) / 2
        t0 = (s + 0.5) / scallops
        if any(abs(t0 - t) < 0.5 / scallops for t in drips):
            L = r * rnd.uniform(0.38, 0.6)
            hw = w * 0.3
            pts += [(x0 + w * 0.12, zb - w * 0.2), (xm - hw, zb - w * 0.3), (xm - hw, zb - L + hw)]
            for i in range(1, 6):
                a = math.pi + math.pi * i / 6
                pts.append((xm + math.cos(a) * hw, zb - L + hw + math.sin(a) * hw * 1.1))
            pts += [(xm + hw, zb - L + hw), (xm + hw, zb - w * 0.3), (x1 - w * 0.12, zb - w * 0.2)]
        else:
            for j in (1, 2, 3):
                t = j / 4
                pts.append((x0 + w * t, zb - math.sin(math.pi * t) * w * 0.32))
        if s < scallops - 1:
            pts.append((x1, zb))
    return pts


class Paint:
    """painted illustration on a -Y facing plane at y0 (layers step 3 mm toward -Y)"""

    def __init__(self, m, y0, ink='chocD', face=-1):
        self.m, self.y0, self.ink, self.face = m, y0, ink, face
        self.top = 0

    def y(self, L):
        self.top = max(self.top, L)
        return self.y0 + self.face * STEP * L

    def fill(self, pts, c, L):
        if len(pts) >= 3:
            yy = self.y(L)
            poly(self.m, [(u, yy, v) for (u, v) in pts], c, (0, self.face, 0))

    def outlined(self, pts, c, L, w):
        self.fill(offset(pts, w), self.ink, L)
        self.fill(pts, c, L + 1)

    # ------------------------------------------------------------------ forms (each returns its next free layer)
    def cone(self, cx, ztop, w, h, L, w_ink, lip=True, grid=5):
        """a waffle cone (top width w, tip h below): outline, body, a grid of pockets (shaded darker on the right),
        a lit left edge, a rolled lip band"""
        tri = [(cx - w / 2, ztop), (cx, ztop - h), (cx + w / 2, ztop)]
        tri = cone_pts(cx, ztop, w, h)
        self.fill(offset(tri, w_ink), self.ink, L)
        self.fill(tri, 'waf', L + 1)
        # pockets: the cells of a criss-cross grid clipped to the cone (gaps between them are the ridges)
        ccw = [(cx - w / 2, ztop), (cx, ztop - h), (cx + w / 2, ztop)]
        if (ccw[1][0] - ccw[0][0]) * (ccw[2][1] - ccw[0][1]) - (ccw[1][1] - ccw[0][1]) * (ccw[2][0] - ccw[0][0]) < 0:
            ccw = ccw[::-1]
        inner = offset(ccw, -w * 0.05)
        s = math.hypot(w / 2, h)
        eL = (w / 2 / s, -h / s)
        eR = (-w / 2 / s, -h / s)
        d = s / grid
        O = (cx - w / 2, ztop)
        for i in range(-1, grid + 2):
            for j in range(-grid - 2, 2):
                # a rhombus cell of the lattice whose lines run parallel to the two sides of the cone
                cell = []
                for (a, b) in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                    cell.append((O[0] + (a * eL[0] + b * eR[0]) * d, O[1] + (a * eL[1] + b * eR[1]) * d))
                cen = (sum(p[0] for p in cell) / 4, sum(p[1] for p in cell) / 4)
                cell = [(cen[0] + (p[0] - cen[0]) * 0.7, cen[1] + (p[1] - cen[1]) * 0.7) for p in cell]
                cell = cell[::-1] if _area(cell) < 0 else cell
                cc = clip(cell, inner)
                if len(cc) >= 3 and abs(_area(cc)) > (d * 0.16) ** 2:
                    self.fill(cc, 'wafD' if cen[0] > cx + w * 0.1 else 'caramel', L + 2)
        # lit left edge
        self.fill(lit_band(cx, ztop, w, h), 'wafL', L + 3)
        nxt = L + 4
        if lip:
            band = rounded_rect(cx, ztop + w * 0.02, w * 0.56, w * 0.085, w * 0.08, n=6)
            self.fill(offset(band, w_ink), self.ink, nxt)
            self.fill(band, 'wafL', nxt + 1)
            self.fill(rounded_rect(cx + w * 0.03, ztop - w * 0.01, w * 0.5, w * 0.03, w * 0.03), 'waf', nxt + 2)
            nxt += 3
        return nxt

    def scoop(self, cx, cz, r, c, rnd, L, w_ink, drips=(0.25, 0.7), sprink=0, hi='white', shade=None, scallops=5):
        pts = scoop_pts(cx, cz, r, rnd, drips=drips, scallops=scallops)
        self.fill(offset(pts, w_ink), self.ink, L)
        self.fill(pts, shade or SHADE.get(c, 'chocD'), L + 1)
        lit = shift(offset(pts, -r * 0.09), -r * 0.06, r * 0.07)
        self.fill(lit, c, L + 2)
        # highlight: a slanted gleam and a dot on the upper left
        self.fill(ellipse(cx - r * 0.42, cz + r * 0.36, r * 0.24, r * 0.1, n=10, rot=0.7), hi, L + 3)
        self.fill(ellipse(cx - r * 0.12, cz + r * 0.62, r * 0.065, r * 0.065, n=8), hi, L + 3)
        if sprink:     # sprinkles on their own layer, never touching each other
            cols = ('cherry', 'lemon', 'sky', 'mintD', 'lilac', 'white', 'orange')
            done = []
            for k in range(sprink * 3):
                a = rnd.uniform(0.15, math.pi - 0.15)
                rr = r * rnd.uniform(0.25, 0.72)
                px, pz = cx + math.cos(a) * rr + r * 0.15, cz + math.sin(a) * rr * 0.8
                if any(math.hypot(px - u, pz - v) < r * 0.26 for (u, v) in done) or len(done) >= sprink:
                    continue
                done.append((px, pz))
                self.fill(rounded_rect(px, pz, r * 0.1, r * 0.035, r * 0.03, rot=rnd.uniform(0, math.pi)), cols[len(done) % len(cols)], L + 4)
            return L + 5
        return L + 4

    def cherry(self, cx, cz, r, L, w_ink, lean=1.0):
        """a cherry with a curved stem and a leaf"""
        stem = []
        for i in range(6):
            t = i / 5
            stem.append((cx + lean * r * (0.1 + 0.9 * t * t), cz + r * 0.8 + r * 1.5 * t))
        sw = r * 0.13
        sp = [(u - sw, v) for (u, v) in stem] + [(u + sw, v) for (u, v) in stem[::-1]]
        leaf = [(stem[3][0], stem[3][1]), (stem[3][0] + lean * r * 0.5, stem[3][1] + r * 0.45),
                (stem[3][0] + lean * r * 1.05, stem[3][1] + r * 0.32), (stem[3][0] + lean * r * 0.55, stem[3][1] - r * 0.02)]
        body = ellipse(cx, cz, r, r * 0.94, n=14)
        self.fill(offset(leaf if _area(leaf) > 0 else leaf[::-1], w_ink * 0.7), self.ink, L)
        self.fill(leaf, 'leaf', L + 1)
        self.fill(offset(sp, w_ink * 0.7), self.ink, L + 2)
        self.fill(sp, 'chocD' if self.ink != 'chocD' else 'wood', L + 3)
        self.fill(offset(body, w_ink), self.ink, L + 4)
        self.fill(body, 'cherry', L + 5)
        self.fill(ellipse(cx - r * 0.12, cz + r * 0.12, r * 0.72, r * 0.68, n=12), 'red', L + 6)
        self.fill(ellipse(cx - r * 0.38, cz + r * 0.38, r * 0.2, r * 0.12, n=8, rot=0.7), 'white', L + 7)
        return L + 8

    def cream(self, cx, cz, w, h, L, w_ink, c='white', shade='cookie', bumps=4):
        """a dollop of whipped cream: bumpy tiers to a curled peak"""
        # outline: a stacked silhouette (bottom tier widest)
        pts = []
        tiers = 3
        for t in range(tiers):
            ww = w / 2 * (1 - t * 0.3)
            z0 = cz + h * 0.8 * t / tiers
            z1 = cz + h * 0.8 * (t + 1) / tiers
            pts.append((cx + ww, z0))
            pts.append((cx + ww * 1.02, (z0 + z1) / 2 + h * 0.03))
            pts.append((cx + ww * 0.82, z1))
        pts.append((cx + w * 0.12, cz + h * 0.92))
        pts.append((cx + w * 0.02, cz + h))
        pts.append((cx - w * 0.08, cz + h * 0.88))
        right = pts[:]
        left = [(2 * cx - u, v) for (u, v) in right[::-1][3:]]
        pts = right + left
        bottom = []
        for i in range(1, bumps * 2):
            t = i / (bumps * 2)
            bottom.append((cx - w / 2 + w * t, cz - (h * 0.06 if i % 2 else 0.0)))
        pts = pts + bottom
        if _area(pts) < 0:
            pts = pts[::-1]
        self.fill(offset(pts, w_ink), self.ink, L)
        self.fill(pts, shade, L + 1)
        self.fill(shift(offset(pts, -w * 0.06), -w * 0.04, h * 0.04), c, L + 2)
        for t in range(1, 3):   # the piping grooves
            zz = cz + h * 0.8 * t / 3
            ww = w / 2 * (1 - t * 0.3) * 0.75
            self.fill(rounded_rect(cx + w * 0.04, zz - h * 0.02, ww, h * 0.022, h * 0.02), shade, L + 3)
        return L + 4

    def glass(self, cx, zb, w_top, h, L, w_ink, kind='tulip', fill=None, fill_h=0.7):
        """a sundae tulip glass or a shake glass: foot, stem, a bowl, a glint; `fill` colours the bowl contents"""
        q = w_top
        if kind == 'tulip':   # one silhouette: foot, stem, bowl
            sil = [(cx - q * 0.32, zb), (cx + q * 0.32, zb), (cx + q * 0.3, zb + h * 0.05), (cx + q * 0.05, zb + h * 0.07),
                   (cx + q * 0.05, zb + h * 0.28), (cx + q * 0.14, zb + h * 0.31), (cx + q * 0.42, zb + h * 0.55), (cx + q * 0.5, zb + h),
                   (cx - q * 0.5, zb + h), (cx - q * 0.42, zb + h * 0.55), (cx - q * 0.14, zb + h * 0.31), (cx - q * 0.05, zb + h * 0.28),
                   (cx - q * 0.05, zb + h * 0.07), (cx - q * 0.3, zb + h * 0.05)]
            bowl = sil[5:11]
        else:                 # a tall flared shake glass on a short foot
            sil = [(cx - q * 0.3, zb), (cx + q * 0.3, zb), (cx + q * 0.28, zb + h * 0.05), (cx + q * 0.06, zb + h * 0.07),
                   (cx + q * 0.06, zb + h * 0.12), (cx + q * 0.28, zb + h * 0.14), (cx + q * 0.5, zb + h), (cx - q * 0.5, zb + h),
                   (cx - q * 0.28, zb + h * 0.14), (cx - q * 0.06, zb + h * 0.12), (cx - q * 0.06, zb + h * 0.07), (cx - q * 0.28, zb + h * 0.05)]
            bowl = sil[5:9]
        self.fill(offset(sil, w_ink), self.ink, L)
        self.fill(sil, 'glassL', L + 1)
        if fill:
            inner = offset(bowl if _area(bowl) > 0 else bowl[::-1], -w_top * 0.05)
            zc = zb + h * (0.3 if kind == 'tulip' else 0.13) + (h * (1 - (0.3 if kind == 'tulip' else 0.13))) * fill_h
            lo = clip(inner if _area(inner) > 0 else inner[::-1], [(cx - 9, zb - 9), (cx + 9, zb - 9), (cx + 9, zc), (cx - 9, zc)])
            self.fill(lo, fill, L + 2)
        # glints on the glass
        self.fill([(cx - w_top * 0.36, zb + h * 0.62), (cx - w_top * 0.3, zb + h * 0.62), (cx - w_top * 0.36, zb + h * 0.95), (cx - w_top * 0.42, zb + h * 0.95)],
                  'white', L + 3)
        return L + 4


def cone_pts(cx, ztop, w, h, n=10, bulge=0.035):
    """a painted cone's outline: slightly bowed sides from the rim corners to a rounded tip"""
    left, right = [], []
    for i in range(n + 1):
        t = i / n
        b = math.sin(math.pi * t) * bulge * w
        left.append((cx - w / 2 * (1 - t) - b, ztop - h * t))
        right.append((cx + w / 2 * (1 - t) + b, ztop - h * t))
    return left[:-1] + [(cx, ztop - h * 1.01)] + right[::-1][1:]


def lit_band(cx, ztop, w, h, n=10):
    """the lit strip down the left side of a painted cone"""
    a, b = [], []
    for i in range(n):
        t = i / n * 0.85
        x = cx - w / 2 * (1 - t) - math.sin(math.pi * t) * 0.035 * w
        a.append((x + w * 0.05 * (1 - t) + 0.01 * w, ztop - h * t - w * 0.03))
        b.append((x + w * 0.15 * (1 - t) + 0.012 * w, ztop - h * t - w * 0.03))
    return a + b[::-1]


def rounded_rect(cx, cz, hw, hh, r, rot=0.0, n=3):
    r = min(r, hw, hh)
    pts = []
    for (qx, qz, a0) in ((hw - r, hh - r, 0.0), (-hw + r, hh - r, 90.0), (-hw + r, -hh + r, 180.0), (hw - r, -hh + r, 270.0)):
        for i in range(n + 1):
            a = math.radians(a0 + 90.0 * i / n)
            pts.append((qx + math.cos(a) * r, qz + math.sin(a) * r))
    c, s = math.cos(rot), math.sin(rot)
    return [(cx + u * c - v * s, cz + u * s + v * c) for (u, v) in pts]


def _area(p):
    return 0.5 * sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))


# ------------------------------------------------------------------ composed treats (painted)
def paint_cone_treat(P, cx, ztop, w, flavours, rnd, L=0, ink_w=None, cherry=True, sprink=0, dipped=None):
    """a waffle cone with a stack of scoops (bottom first), drips, and a cherry on a stem on top"""
    iw = ink_w or w * 0.045
    L1 = P.cone(cx, ztop, w, w * 1.45, L, iw)
    if dipped:   # a chocolate-dipped rim (a wavy band over the lip)
        band = [(cx - w * 0.53, ztop + w * 0.05), (cx + w * 0.53, ztop + w * 0.05)]
        for i in range(7):
            t = i / 6
            band.append((cx + w * 0.5 - w * t, ztop - w * (0.12 + 0.08 * (i % 2))))
        P.fill(band[::-1] if _area(band) < 0 else band, dipped, L1)
        L1 += 1
    z = ztop + w * 0.12
    r = w * 0.56
    top = ztop
    for k, c in enumerate(flavours):
        L1 = P.scoop(cx + (w * 0.03 if k % 2 else -w * 0.02), z + r * 0.5, r, c, rnd, L1, iw, sprink=sprink if k == len(flavours) - 1 else 0,
                     drips=(0.2, 0.75) if k == 0 else (0.5,))
        top = z + r * 0.5 + r * 0.82
        z += r * 1.05
        r *= 0.88
    if cherry:
        L1 = P.cherry(cx + w * 0.05, top + w * 0.06, w * 0.15, L1, iw * 0.8)
    return L1


def paint_sundae(P, cx, zb, w, flavours, rnd, L=0, ink_w=None, sauce='chocD', wafer=True):
    """a tulip glass sundae: three scoops in the bowl, sauce running over them, a cream swirl, a wafer, a cherry"""
    iw = ink_w or w * 0.04
    h = w * 0.8
    Lg = P.glass(cx, zb, w, h, L, iw, kind='tulip', fill=flavours[0], fill_h=0.5)
    ztop = zb + h
    r = w * 0.27
    Ls = Lg
    for k in (0, 2, 1):      # the outer two share layers (they do not touch); the middle one sits over them
        c = flavours[k % len(flavours)]
        x = cx + (k - 1) * r * 1.25
        Ls2 = P.scoop(x, ztop + r * 0.25 + (r * 0.25 if k == 1 else 0.0), r, c, rnd, Lg + (4 if k == 1 else 0), iw, drips=(0.5,), scallops=4)
        Ls = max(Ls, Ls2)
    # sauce poured over: a wavy cap with drips
    if sauce:
        cap = [(cx - r * 1.6, ztop + r * 0.8)]
        for i in range(9):
            t = i / 8
            dz = (0.5 if i % 2 else 0.0) * r
            cap.append((cx - r * 1.6 + r * 3.2 * t, ztop + r * 0.55 - dz))
        cap += [(cx + r * 1.45, ztop + r * 1.1), (cx, ztop + r * 1.5), (cx - r * 1.45, ztop + r * 1.1)]
        if _area(cap) < 0:
            cap = cap[::-1]
        P.fill(cap, sauce, Ls)
        Ls += 1
    if wafer:
        wp = rounded_rect(cx + r * 1.1, ztop + r * 1.6, r * 0.18, r * 0.75, r * 0.04, rot=-0.45)
        P.fill(offset(wp, iw), P.ink, Ls)
        P.fill(wp, 'wafL', Ls + 1)
        for k in range(3):
            P.fill(rounded_rect(cx + r * 1.1 + (k - 1) * r * 0.06 * math.cos(-0.45) * 1.8, ztop + r * 1.6 + (k - 1) * r * 0.06 * math.sin(-0.45) * 1.8,
                                r * 0.02, r * 0.68, r * 0.01, rot=-0.45), 'waf', Ls + 2)
        Ls += 3
    Lc = P.cream(cx, ztop + r * 1.2, r * 1.5, r * 1.1, Ls, iw)
    return P.cherry(cx + r * 0.05, ztop + r * 2.35, r * 0.32, Lc, iw * 0.8)


def paint_shake(P, cx, zb, w, c, rnd, L=0, ink_w=None):
    """a milkshake: a flared glass of shake, cream, a cherry and a striped straw"""
    iw = ink_w or w * 0.04
    h = w * 1.5
    straw = [(cx + w * 0.08, zb + h * 0.6), (cx + w * 0.16, zb + h * 0.6), (cx + w * 0.42, zb + h * 1.45), (cx + w * 0.34, zb + h * 1.47)]
    P.fill(offset(straw, iw), P.ink, L)
    P.fill(straw, 'white', L + 1)
    for k in range(4):
        t0 = 0.6 + k * 0.2
        stripe = [(cx + w * (0.08 + (t0 - 0.6) * 0.3), zb + h * t0), (cx + w * (0.16 + (t0 - 0.6) * 0.3), zb + h * t0),
                  (cx + w * (0.18 + (t0 - 0.52) * 0.3), zb + h * (t0 + 0.08)), (cx + w * (0.1 + (t0 - 0.52) * 0.3), zb + h * (t0 + 0.08))]
        P.fill(stripe if _area(stripe) > 0 else stripe[::-1], 'cherry', L + 2)
    Lg = P.glass(cx, zb, w, h, L + 3, iw, kind='shake', fill=c, fill_h=0.86)
    Lc = P.cream(cx, zb + h * 0.97, w * 0.9, w * 0.55, Lg, iw)
    return P.cherry(cx - w * 0.02, zb + h * 0.97 + w * 0.5, w * 0.12, Lc, iw * 0.8)


def poster_frame(m, x0, x1, z0, z1, yf, c='wafD', lit='wafL', dark='choc', w=0.035, d=0.003):
    """a moulded picture frame face: a lit top / left bevel, a dark bottom / right bevel and corner blocks (drawn on
    the frame's front face at yf, 3 mm proud: level with the picture, so they do not shade it in the AO bake)"""
    y = yf
    x0, x1, z0, z1 = x0 + 0.004, x1 - 0.004, z0 + 0.004, z1 - 0.004
    q = w
    m.bx(x0 + q, x1 - q, y - d, y + 0.003, z1 - w, z1, lit, hull='none', cull='k')
    m.bx(x0, x0 + w, y - d, y + 0.003, z0 + q, z1 - q, lit, hull='none', cull='k')
    m.bx(x0 + q, x1 - q, y - d, y + 0.003, z0, z0 + w, dark, hull='none', cull='k')
    m.bx(x1 - w, x1, y - d, y + 0.003, z0 + q, z1 - q, dark, hull='none', cull='k')
    for (x, z) in ((x0, z0), (x1 - q, z0), (x0, z1 - q), (x1 - q, z1 - q)):
        m.bx(x, x + q, y - d, y + 0.003, z, z + q, c, hull='none', cull='k')


# ============================================================================================ vehicles, stairs, crates
def lug_wheel(m, x, y, z, r, w, c='tire', hub='steel', seg=14, lug=None, rim='steelD'):
    """a tyre turning about X: lugged tread (alternate blocks proud), rounded shoulders, a dished rim with a hub cap
    and wheel nuts on the outer face (+X for x > 0)"""
    s = 1 if x >= 0 else -1
    rings = []
    prof = [(-0.5, 0.72), (-0.46, 0.95), (-0.2, 1.0), (0.2, 1.0), (0.46, 0.95), (0.5, 0.72)]
    for k, (u, f) in enumerate(prof):
        ring_ = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            ff = f * (1.0 + (0.04 if (i % 2 == 0 and k in (2, 3) and (k == 2) == (i % 4 == 0)) else 0.0))
            ring_.append((x + u * w, y + math.cos(a) * r * ff, z + math.sin(a) * r * ff))
        rings.append(ring_)
    ring_solid(m, rings, c)
    xo = x + s * w * 0.5

    def xc(a, b, yy, zz, rr, rr1, col, sg):     # a cylinder along X from x = a to x = b (either order)
        lo, hi = min(a, b), max(a, b)
        m.cy((lo, yy, zz), rr if a <= b else rr1, rr1 if a <= b else rr, hi - lo, col, seg=sg, rot=(0, 90, 0), hull='none')
    xc(xo - s * 0.002, xo + s * 0.006, y, z, r * 0.68, r * 0.62, rim, seg)                # the dished rim, 6 mm proud
    xc(xo + s * 0.003, xo + s * 0.03, y, z, r * 0.26, r * 0.18, hub, 8)                  # the hub cap
    for i in range(4):
        a = 2 * math.pi * i / 4 + 0.4
        xc(xo + s * 0.004, xo + s * 0.016, y + math.cos(a) * r * 0.42, z + math.sin(a) * r * 0.42, r * 0.045, r * 0.035,
           'steelD' if hub != 'steelD' else 'steel', 4)


def nosed_tread(m, x0, x1, ya, yb, z, c, nose='yellow', segs=2):
    """a stair tread: a grating plank with a rounded nosing and a down-turned front lip (top face level at z), the
    nosing wrapped in a hazard-colour strip"""
    prof = [(yb, z - 0.05), (yb, z), (ya + 0.04, z), (ya + 0.02, z - 0.008), (ya + 0.012, z - 0.025), (ya + 0.012, z - 0.06),
            (ya + 0.03, z - 0.065), (ya + 0.05, z - 0.04), (yb - 0.03, z - 0.04)]
    m.prism(prof, x0, x1, [c] * segs, hull='none')
    m.prism([(ya + 0.006, z - 0.03), (ya + 0.0075, z - 0.012), (ya + 0.025, z + 0.003), (ya + 0.06, z + 0.003), (ya + 0.06, z - 0.004),
             (ya + 0.03, z - 0.004)], x0 + 0.02, x1 - 0.02, [nose], hull='none')


# ============================================================================================ outdoor solids
def rock(m, rnd, x, y, z, rx, ry, h, color, n=9, top_c=None, hull='full', flat=0.35):
    """a faceted rock: an irregular hull of jittered points, flattened base, a flatter weathered top face"""
    from upgrade_shapes_c import model_hull
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n + rnd.uniform(-0.2, 0.2)
        k = rnd.uniform(0.78, 1.12)
        pts.append((x + math.cos(a) * rx * k, y + math.sin(a) * ry * k, z))
        k2 = rnd.uniform(0.6, 0.95)
        pts.append((x + math.cos(a + 0.3) * rx * k2 * 0.95, y + math.sin(a + 0.3) * ry * k2 * 0.95, z + h * rnd.uniform(0.45, 0.75)))
    for i in range(max(3, n // 2)):
        a = 2 * math.pi * i / max(3, n // 2) + rnd.uniform(0, 0.8)
        pts.append((x + math.cos(a) * rx * flat * rnd.uniform(0.6, 1.2), y + math.sin(a) * ry * flat * rnd.uniform(0.6, 1.2), z + h * rnd.uniform(0.88, 1.0)))
    tc = top_c or color

    def col(f):
        return tc if f.normal.z > 0.7 else color
    sid = model_hull(m, pts, col)
    if hasattr(m, 'hmode') and hull != 'full':
        m.hmode[sid] = hull
    return sid


def plank_crate(m, x0, x1, y0, y1, z0, z1, wood, dark, metal=None, planks=4):
    """a timber crate: a dark core, proud planks on every side face (gaps between), corner battens, a planked lid"""
    m.bx(x0 + 0.01, x1 - 0.01, y0 + 0.01, y1 - 0.01, z0, z1 - 0.01, dark, cull='b')
    hgt = (z1 - z0) / planks
    for k in range(planks):
        za, zb = z0 + k * hgt + 0.006, z0 + (k + 1) * hgt - 0.006
        m.bx(x0 + 0.03, x1 - 0.03, y0, y0 + 0.012, za, zb, wood, hull='none', cull='k')
        m.bx(x0 + 0.03, x1 - 0.03, y1 - 0.012, y1, za, zb, wood, hull='none', cull='f')
        m.bx(x0, x0 + 0.012, y0 + 0.03, y1 - 0.03, za, zb, wood, hull='none', cull='r')
        m.bx(x1 - 0.012, x1, y0 + 0.03, y1 - 0.03, za, zb, wood, hull='none', cull='l')
    for (x, y) in ((x0, y0), (x1 - 0.045, y0), (x0, y1 - 0.045), (x1 - 0.045, y1 - 0.045)):
        m.bx(x - 0.004, x + 0.049, y - 0.004, y + 0.049, z0, z1, metal or wood, hull='none', cull='b')
    n = max(3, int((x1 - x0) / 0.14))
    w = (x1 - x0 - 0.02) / n
    for k in range(n):
        m.bx(x0 + 0.01 + k * w + 0.004, x0 + 0.01 + (k + 1) * w - 0.004, y0 + 0.01, y1 - 0.01, z1 - 0.012, z1 + 0.012, wood, hull='none', cull='b')
