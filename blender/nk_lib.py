"""INKBOLT shared modelling kit for the maps 50-53 kits (kit-oilrig, kit-secondcity, kit-bayou, kit-hydrodam).

Not an asset family itself (no fam_ prefix). NK extends kit_base.Kit (one piece at a time, outlined shapes plus
outline-free detail checked together for z-fighting, docs/tactical-look/KIT-BRIEF.md) with what these four kits share:
  * bevelled boxes (bb) for every main volume, tubes with a set number of sides (no low-sided cylinders), flanged pipe
    runs with elbows, profile extrusions (prism), convex hulls
  * real railings (posts, top / knee rails, toe boards), ladders with cages, stair flights with stringers and treads
    (walkable _WCOL steps), grating decks, windows with depth (reveal, sill, frame, mullions, glass)
  * framed signs whose lettering stands on an ink shadow and whose pictures are built from outlined, lit shapes
    (an ink layer behind each shape, a highlight and a shadow on it), so no sign is a few flat cards
  * small props in variants: drums with rims and ribs, crates with planks and straps, gas bottles, sacks, buckets,
    cable drums, lamp fixtures with a housing, guard and lens (the lens is a separate glow piece)
  * foliage and rocks from upgrade_shapes_e (lobed clumps, tapered limbs, faceted rock clusters)
Conventions (src/game/zones.js): 1 cell = 1 m; origin = centre of the cell / footprint at floor level; Blender -Y =
game +Z = the piece's front. Fine detail is ink=False and stands >= 3 mm proud of what it sits on.
"""
import math
import random

import bpy  # noqa: F401  (must load before bmesh/mathutils)
import bmesh
from mathutils import Matrix, Vector

import ib_lib
from ib_lib import Model, build_object, strip_hull, join_into, socket, check_zfight
import ib_text
from kit_base import Kit, rz, PROUD, EMBED  # noqa: F401
import kit_base as _KB
import upgrade_shapes_e as U

TAU = 2 * math.pi
SMALL = 0.13    # parts smaller than this get no outline shell (small detail must not thicken the comic line)
EDGE_GAP = 0.0015   # faces on a module boundary stop 1.5 mm short of it: neighbours meet without overlapping planes
                    # (the GLB's quantised positions would otherwise overlap a hair and flicker, ?zcheck=1)

if __import__('os').environ.get('NK_LAX'):
    # iteration only: list every z-fight of a piece (the strict build stops at the first piece instead)
    import inspect
    _src = inspect.getsource(ib_lib.check_zfight).replace("'\\n  '.join(bad[:6])", "'\\n  '.join(bad)")
    exec(_src, ib_lib.__dict__)
    check_zfight = ib_lib.check_zfight


class NK(Kit):
    """A kit_base.Kit with walkable collision, glow pieces and the shared shapes below."""

    def __init__(self, pal, prefix, hull_t=0.02, bevel=0.02):
        Kit.__init__(self, pal, prefix, hull_t)
        self.bevel_w = bevel

    def begin(self, rot=0):
        Kit.begin(self, rot)
        self.cols = []
        self._jn = 0
        self.edge_x = (-0.5, 0.5)     # module boundaries: faces on them are never shrunk (neighbours meet there)
        self.edge_y = (-0.5, 0.5)
        return self

    def _ex(self, v, axis):
        if self.m.parent != self.base:
            return False
        return any(abs(v - b) < 1e-4 for b in (self.edge_x if axis == 0 else self.edge_y))

    # ------------------------------------------------------------------ z-fight guard
    def _shrink(self, *dims):
        """each new solid shape is drawn 0 / 2.7 / 5.4 / 8.1 mm smaller than asked (in turn, at most a tenth of its
        thinnest side), so two parts that meet or cross never leave coplanar faces (ib_lib.check_zfight) -- a size
        error far below anything the eye or the outline sees. Ground contact (z0 = 0) is kept."""
        self._jn = (self._jn + 1) % 4
        return min(0.0027 * self._jn, 0.1 * min(dims))

    def _box_in(self, x0, x1, y0, y1, z0, z1):
        e = self._shrink(x1 - x0, y1 - y0, z1 - z0)
        G = EDGE_GAP
        return (x0 + (G if self._ex(x0, 0) else e), x1 - (G if self._ex(x1, 0) else e), y0 + (G if self._ex(y0, 1) else e),
                y1 - (G if self._ex(y1, 1) else e), z0 + (e if abs(z0) > 1e-6 else 0.0), z1 - e)

    def bx(self, x0, x1, y0, y1, z0, z1, c, ink=True, bevel=False):
        Kit.bx(self, *self._box_in(x0, x1, y0, y1, z0, z1), c, ink=ink, bevel=bevel)

    # ------------------------------------------------------------------ collision
    def col(self, x0, x1, y0, y1, z0, z1, walk=False):
        """collision box in the piece frame; walk: a box robots may walk on (_WCOL)"""
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        M = self.base.inverted() @ self.m.parent      # the current at() / push() frame, in the piece frame
        if M != Matrix.Identity(4):
            cs = [M @ Vector((x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
            x0, x1 = min(c.x for c in cs), max(c.x for c in cs)
            y0, y1 = min(c.y for c in cs), max(c.y for c in cs)
            z0, z1 = min(c.z for c in cs), max(c.z for c in cs)
        self.cols.append((x0, x1, y0, y1, z0, z1, walk))

    def finish(self, name, ao=False, bevel=None):
        full = self.prefix + name
        m = self.m
        edges = [(Vector((1 if e > 0 else -1, 0, 0)), abs(e) - EDGE_GAP) for e in self.edge_x if abs(e) < 50] + \
                [(Vector((0, 1 if e > 0 else -1, 0)), abs(e) - EDGE_GAP) for e in self.edge_y if abs(e) < 50]
        resolve_zfight(m.bm, m.shape, edges=edges)
        cb = drop_edge_faces(m.bm, edges)
        check_zfight(full, cb, cb.faces.layers.int.get(m.shape.name))
        cb.free()
        flat = self.flat
        fb = m.bm.copy()
        bmesh.ops.delete(m.bm, geom=[f for f in m.bm.faces if f[m.shape] in flat], context='FACES')
        fm = Model(self.pal)
        fm.bm.free()
        fm.bm = fb
        fm.bw = fb.edges.layers.float['bevel_weight_edge']
        fm.shape = fb.faces.layers.int['shape_id']
        bmesh.ops.delete(fb, geom=[f for f in fb.faces if f[fm.shape] not in flat], context='FACES')
        obj = None
        # checked above, without the end faces on the module boundaries: build_object's own check is skipped
        ib_lib.check_zfight = _no_check
        try:
            if len(m.bm.faces):
                obj = build_object(full, m, self.bevel_w if bevel is None else bevel, self.hull_t, ao=ao)
            else:
                m.bm.free()
            o2 = build_object(full + '_flat', fm, 0, 0.0) if len(fb.faces) else None
        finally:
            ib_lib.check_zfight = check_zfight
        if o2 is not None:
            strip_hull(o2)
            if obj is None:
                obj = o2
                obj.name = full
                obj.data.name = full
            else:
                join_into(obj, o2)
        else:
            fb.free()
        P = self.base.to_3x3()
        for i, (x0, x1, y0, y1, z0, z1, walk) in enumerate(self.cols):
            c = P @ Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
            h = P @ Vector(((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2))
            e = socket('%s_%sCOL%d' % (full, 'W' if walk else '', i), obj, tuple(c))
            e.empty_display_type = 'CUBE'
            e.scale = (abs(h.x), abs(h.y), abs(h.z))
        self.tris[full] = sum(len(p.vertices) - 2 for p in obj.data.polygons)
        return obj

    def glow(self, name):
        """a glow companion (theme.glow): drawn unlit by the engine, no outline shell, no AO"""
        full = self.prefix + name
        obj = build_object(full, self.m, 0.0, 0.0, ao=False)
        strip_hull(obj)
        self.tris[full] = sum(len(p.vertices) - 2 for p in obj.data.polygons)
        return obj

    # ------------------------------------------------------------------ frames
    def at(self, x=0.0, y=0.0, z=0.0, deg=0.0, s=1.0):
        return _At(self, x, y, z, deg, s)

    # ------------------------------------------------------------------ primitives
    def bb(self, x0, x1, y0, y1, z0, z1, c, ink=True, ch=None):
        """a chamfered box: every edge cut at 45 degrees (ch, default 2 cm or a fifth of the thinnest side), every
        corner a small facet -- the main volume of anything (44 triangles, cheaper than a bevel modifier pass)"""
        x0, x1, y0, y1, z0, z1 = self._box_in(x0, x1, y0, y1, z0, z1)
        ink = ink and max(x1 - x0, y1 - y0, z1 - z0) >= SMALL
        d = ch if ch is not None else min(0.02, 0.2 * min(x1 - x0, y1 - y0, z1 - z0))
        if d < 0.002:
            return self.bx(x0, x1, y0, y1, z0, z1, c, ink=ink)
        dims = sorted((x1 - x0, y1 - y0, z1 - z0))
        cubic = dims[2] < 1.65 * dims[0] and dims[2] > 0.5
        # each corner -> three points, one pulled in along each axis on the two faces it does not lie on
        pts = []
        for x in (x0, x1):
            for y in (y0, y1):
                for z in (z0, z1):
                    sx = d if x == x0 else -d
                    sy = d if y == y0 else -d
                    sz = d if z == z0 else -d
                    pts += [(x, y + sy, z + sz), (x + sx, y, z + sz), (x + sx, y + sy, z)]
                    if cubic:   # a near-cube gets rounder corners (a second ring of facets): it reads as cast, not a ball
                        q = 0.3
                        pts += [(x + sx * q, y + sy * q, z + sz), (x + sx * q, y + sy, z + sz * q), (x + sx, y + sy * q, z + sz * q)]
        return self.hullp(pts, c, ink=ink)

    def pane(self, x0, x1, z0, z1, y, s, c='glass', hi='glassL', yaxis=True):
        """a glass pane on a +-Y facing plane at y (s: -1 faces -Y): one welded sheet, the glass with a slanted
        highlight band across it (a reflection), never a flat one-colour card"""
        m = self.m
        P = m.parent
        w, h = x1 - x0, z1 - z0
        t0, t1 = 0.42, 0.62
        pts = [(x0, z0), (x1, z0), (x1, z0 + h * (t0 - 0.25)), (x0, z0 + h * t0), (x0, z0 + h * t1), (x1, z0 + h * (t1 - 0.25)), (x1, z1), (x0, z1)]
        vs = [m.bm.verts.new(P @ Vector((u, y, v))) for (u, v) in pts]
        fl = [(0, 1, 2, 3, c), (3, 2, 5, 4, hi), (4, 5, 6, 7, c)]
        m.nshape += 1
        N_ = P.to_3x3() @ Vector((0, s, 0))
        for (a_, b_, c_, d_, col) in fl:
            f = m.bm.faces.new((vs[a_], vs[b_], vs[c_], vs[d_]))
            f.normal_update()
            if f.normal.dot(N_) < 0:
                f.normal_flip()
            f[m.shape] = m.nshape
            f.material_index = m.pal.index(col)
        self.flat.add(m.nshape)

    def tube(self, a, b, r, c, seg=10, ink=True, caps=True, r2=None, bevel=False):
        """a round tube from point a to point b (seg sides; 12+ for anything that reads as a cylinder)"""
        a, b = Vector(a), Vector(b)
        d = b - a
        e = self._shrink(r * 2, d.length)
        ink = ink and max(r * 2, d.length) >= SMALL
        dn = d.normalized()
        ea = EDGE_GAP if (self._ex(a.x, 0) and abs(dn.x) > 0.99) or (self._ex(a.y, 1) and abs(dn.y) > 0.99) else e
        eb = EDGE_GAP if (self._ex(b.x, 0) and abs(dn.x) > 0.99) or (self._ex(b.y, 1) and abs(dn.y) > 0.99) else e
        a, b = a + dn * ea, b - dn * eb
        d = b - a
        q = Vector((0, 0, 1)).rotation_difference(d.normalized())
        old = self.m.parent
        self.m.parent = old @ Matrix.Translation(a) @ q.to_matrix().to_4x4()
        self.m.cyl((0, 0, 0), r - e, (r if r2 is None else r2) - e, d.length, c, seg=seg, bevel=bevel, caps=caps)
        self.m.parent = old
        self._mark(ink)

    def cylz(self, x, y, z0, z1, r, c, seg=10, ink=True, r2=None, bevel=False, caps=True):
        """an upright cylinder from z0 to z1"""
        e = self._shrink(r * 2, z1 - z0)
        ink = ink and max(r * 2, z1 - z0) >= SMALL
        z0b = z0 + (e if abs(z0) > 1e-6 else 0.0)
        self.m.cyl((x, y, z0b), r - e, (r if r2 is None else r2) - e, z1 - e - z0b, c, seg=seg, bevel=bevel, caps=caps)
        self._mark(ink)

    def disc_v(self, p, n, r, c, seg=12, t=0.006, ink=False):
        """a thin round plate (flange face, gauge dial, lens) centred on p, facing direction n"""
        n = Vector(n).normalized()
        p = Vector(p)
        self.tube(p - n * (t / 2), p + n * (t / 2), r, c, seg=seg, ink=ink)

    def prism(self, prof, x0, x1, c, ink=True, axis='x'):
        """profile [(u, v), ...] (counter-clockwise) extruded from x0 to x1 along axis 'x' (prof in y, z), 'y' (prof in
        x, z) or 'z' (prof in x, y); one shape, capped"""
        m = self.m
        P = m.parent
        ax = {'x': 0, 'y': 1}.get(axis)
        if ax is not None:   # ends on a module boundary stop EDGE_GAP short of it, as a box's do
            x0, x1 = sorted((x0, x1))
            x0 += EDGE_GAP if self._ex(x0, ax) else 0.0
            x1 -= EDGE_GAP if self._ex(x1, ax) else 0.0

        def pt(s, u, v):
            if axis == 'x':
                return Vector((s, u, v))
            if axis == 'y':
                return Vector((u, s, v))
            return Vector((u, v, s))
        A = [m.bm.verts.new(P @ pt(x0, u, v)) for (u, v) in prof]
        B = [m.bm.verts.new(P @ pt(x1, u, v)) for (u, v) in prof]
        n = len(prof)
        fs = [m.bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i])) for i in range(n)]
        fs.append(m.bm.faces.new(list(reversed(A))))
        fs.append(m.bm.faces.new(B))
        bmesh.ops.recalc_face_normals(m.bm, faces=fs)
        fl = [f for f in fs if len(f.verts) > 4]
        if fl:
            fs = [f for f in fs if len(f.verts) <= 4] + bmesh.ops.triangulate(m.bm, faces=fl, quad_method='BEAUTY', ngon_method='EAR_CLIP')['faces']
        self._tag(fs, c)
        self._mark(ink)
        return fs

    def hull(self, pts, c, ink=True):
        return self.hullp(pts, c, ink=ink)

    def quad(self, pts, c, normal):
        """one flat polygon (outline-free) through pts, facing `normal`"""
        self.poly(pts, c, normal)

    # ------------------------------------------------------------------ lettering
    def text(self, word, cap, x, y, z, c, face='y-', font='sans', maxw=None, shadow='ink', align='c', valign='b', slant=0.0):
        """lettering on an axis plane; by default on an ink drop shadow 4 mm behind (the comic look, and every letter
        reads as an outlined shape)"""
        return ib_text.draw(self, word, x, y, z, cap, c, face=face, font=font, maxw=maxw, align=align, valign=valign,
                            shadow=shadow, slant=slant)

    # ------------------------------------------------------------------ detail
    def bolts(self, x0, x1, z, yf, n, c, s=0.024):
        for i in range(n):
            x = x0 + (x1 - x0) * (i + 0.5) / n
            self.bx(x - s / 2, x + s / 2, yf - PROUD - 0.006, yf + EMBED, z - s / 2, z + s / 2, c, ink=False)

    def seam_v(self, x, z0, z1, yf, c, t=0.016, d=0.004):
        self.bx(x - t / 2, x + t / 2, yf - d, yf + EMBED, z0, z1, c, ink=False)

    def seam_h(self, x0, x1, z, yf, c, t=0.016, d=0.004):
        self.bx(x0, x1, yf - d, yf + EMBED, z - t / 2, z + t / 2, c, ink=False)


def _zpairs(bm, layer):
    """the coplanar, same-facing, overlapping face pairs of different shapes (ib_lib.check_zfight's test)"""
    bm.normal_update()
    buckets = {}
    for f in bm.faces:
        if f.calc_area() < 1e-8:
            continue
        n = f.normal
        if n.z < -0.99 and all(abs(p.co.z) < 1e-4 for p in f.verts):
            continue
        key = (round(n.x, 2), round(n.y, 2), round(n.z, 2))
        buckets.setdefault(key, []).append((n.dot(f.verts[0].co), f))
    out = []
    for key, lst in buckets.items():
        if len(lst) < 2:
            continue
        lst.sort(key=lambda t: t[0])
        n = Vector(key).normalized()
        u = n.orthogonal().normalized()
        v = n.cross(u)
        proj = {}
        for i in range(len(lst)):
            di, fi = lst[i]
            for j in range(i + 1, len(lst)):
                dj, fj = lst[j]
                if dj - di > ib_lib.ZFIGHT_TOL:
                    break
                if fi[layer] == fj[layer]:
                    continue
                for f in (fi, fj):
                    if f not in proj:
                        proj[f] = ib_lib._ccw([(p.co.dot(u), p.co.dot(v)) for p in f.verts])
                inter = proj[fi]
                pb = proj[fj]
                for kk in range(len(pb)):
                    inter = ib_lib._clip(inter, pb[kk], pb[(kk + 1) % len(pb)])
                    if len(inter) < 3:
                        break
                if len(inter) >= 3 and ib_lib._area(inter) > ib_lib.ZFIGHT_AREA:
                    out.append((fi[layer], fj[layer], Vector(fi.normal), di))
    return out


def _no_check(*a):
    return None


def on_edge(n, d, edges):
    """a face plane on one of the module's boundary planes (the end faces two neighbouring modules meet with)"""
    return any((n - en).length < 0.02 and abs(d - eo) < 0.003 for (en, eo) in edges)


def drop_edge_faces(bm, edges):
    """a copy of the mesh without its faces on the boundary planes (for the z-fight check: two end faces that meet on
    a boundary are hidden inside the joint with the neighbouring module)"""
    c = bm.copy()
    c.normal_update()
    dead = [f for f in c.faces if on_edge(f.normal, f.normal.dot(f.verts[0].co), edges)]
    bmesh.ops.delete(c, geom=dead, context='FACES_ONLY')
    return c


def resolve_zfight(bm, layer, step=0.0037, passes=30, edges=()):
    """Separate coplanar faces of different shapes before the z-fight check: the smaller of the two shapes moves
    3.7 mm out along the shared face normal (a detail standing a hair prouder), repeated until none are left.
    edges: the module's boundary planes [(normal, offset)]; two end faces meeting on one of them are separated by
    pulling only the smaller shape's end in (moving the whole shape would push its other end over the boundary,
    into the neighbouring module)."""
    count = {}
    for _ in range(passes):
        pairs = [p for p in _zpairs(bm, layer) if not on_edge(p[2], p[3], edges)]
        if not pairs:
            return
        size = {}
        for f in bm.faces:
            size[f[layer]] = size.get(f[layer], 0) + f.calc_area()
        moved = set()
        for (a, b, n, d) in pairs:
            if a in moved or b in moved or on_edge(n, d, edges):
                continue
            s = a if size.get(a, 0) <= size.get(b, 0) else b
            if count.get(s, 0) >= 3:      # it keeps landing on something: move the other one this time
                s = b if s == a else a
            count[s] = count.get(s, 0) + 1
            vs = {v for f in bm.faces if f[layer] == s for v in f.verts}
            # a whole-shape move that would carry it over a boundary plane goes the other way (inward) instead
            out = any((n - en).length < 0.02 and max(n.dot(v.co) for v in vs) + step > eo + 1e-4 for (en, eo) in edges)
            for v in vs:
                v.co += n * (-step if out else step)
            moved.add(s)


class _At:
    def __init__(self, k, x, y, z, deg, s):
        self.k = k
        self.T = Matrix.Translation((x, y, z)) @ rz(deg) @ Matrix.Diagonal(Vector((s, s, s, 1.0)))

    def __enter__(self):
        self.old = self.k.m.parent
        self.k.m.parent = self.old @ self.T
        return self.k

    def __exit__(self, *a):
        self.k.m.parent = self.old


def vent(k, x, z, yf, w, h, frame_c, slat_c, n=None):
    """a louvred vent (kit_base.vent with a slat every 9 cm)"""
    _KB.vent(k, x, z, yf, w, h, frame_c, slat_c, n=n or max(3, int(h / 0.09)))


def sheet(k, x0, x1, z0, z1, yf, holes, colfn, s=-1, cuts=(), zcuts=()):
    """a wall face on the plane y = yf (s = -1 faces -Y) with rectangular openings: one welded grid over the
    breakpoints of the holes, the cells inside a hole left out; colfn(x, z) paints each cell (bands, plinths).
    holes: [(hx0, hx1, hz0, hz1), ...]. One outline-free shape (the body behind carries the outline)."""
    x0, x1 = x0 + EDGE_GAP, x1 - EDGE_GAP
    xs = sorted({x0, x1} | {h[0] for h in holes} | {h[1] for h in holes} | {c for c in cuts if x0 < c < x1})
    zs = sorted({z0, z1} | {h[2] for h in holes} | {h[3] for h in holes} | {c for c in zcuts if z0 < c < z1})
    m = k.m
    P = m.parent
    vs = {}

    def v(i, j):
        if (i, j) not in vs:
            vs[(i, j)] = m.bm.verts.new(P @ Vector((xs[i], yf, zs[j])))
        return vs[(i, j)]
    m.nshape += 1
    N_ = P.to_3x3() @ Vector((0, s, 0))
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            if any(h[0] <= cx <= h[1] and h[2] <= cz <= h[3] for h in holes):
                continue
            f = m.bm.faces.new((v(i, j), v(i + 1, j), v(i + 1, j + 1), v(i, j + 1)))
            f.normal_update()
            if f.normal.dot(N_) < 0:
                f.normal_flip()
            f[m.shape] = m.nshape
            f.material_index = m.pal.index(colfn(cx, cz))
    k.flat.add(m.nshape)


def reveal(k, x0, x1, z0, z1, yf, depth, c, back=None, s=-1):
    """the four inner faces of an opening in a wall at yf going `depth` in (and an optional back face): a window's
    depth for 8 triangles"""
    y1 = yf - s * depth
    k.poly([(x0, yf, z0), (x1, yf, z0), (x1, y1, z0), (x0, y1, z0)], c, (0, 0, 1))
    k.poly([(x0, yf, z1), (x1, yf, z1), (x1, y1, z1), (x0, y1, z1)], c, (0, 0, -1))
    k.poly([(x0, yf, z0), (x0, y1, z0), (x0, y1, z1), (x0, yf, z1)], c, (1, 0, 0))
    k.poly([(x1, yf, z0), (x1, y1, z0), (x1, y1, z1), (x1, yf, z1)], c, (-1, 0, 0))
    if back:
        k.pane(x0, x1, z0, z1, y1, s, back, 'glassL' if back == 'glass' else back)


def grid_paint(k, x0, x1, y0, y1, z, nu, nv, colfn, jit=None):
    """a welded sheet on the +Z plane at z, nu x nv faces, each painted colfn(i, j, u, v) (u, v: the face centre in
    0..1); jit(i, j) -> (dx, dy) nudges inner vertices (a worn, hand-painted edge). One outline-free shape."""
    x0, x1, y0, y1 = x0 + EDGE_GAP, x1 - EDGE_GAP, y0 + EDGE_GAP, y1 - EDGE_GAP
    m = k.m
    P = m.parent
    vs = {}
    for i in range(nu + 1):
        for j in range(nv + 1):
            dx, dy = jit(i, j) if (jit and 0 < i < nu) else (0.0, 0.0)   # the end columns stay true: runs join
            vs[(i, j)] = m.bm.verts.new(P @ Vector((x0 + (x1 - x0) * i / nu + dx, y0 + (y1 - y0) * j / nv + dy, z)))
    m.nshape += 1
    for i in range(nu):
        for j in range(nv):
            f = m.bm.faces.new((vs[(i, j)], vs[(i + 1, j)], vs[(i + 1, j + 1)], vs[(i, j + 1)]))
            f.normal_update()
            if f.normal.z < 0:
                f.normal_flip()
            f[m.shape] = m.nshape
            f.material_index = m.pal.index(colfn(i, j, (i + 0.5) / nu, (j + 0.5) / nv))
    k.flat.add(m.nshape)


def dome(k, c, axis, r, h, col, seg=16, rings=3, ink=True):
    """a vessel head / dome: rings shrinking toward the apex along `axis` from the rim at c (a convex hull)"""
    ax = Vector(axis).normalized()
    c = Vector(c)
    side = Vector((1, 0, 0)) if abs(ax.x) < 0.9 else Vector((0, 1, 0))
    side = (side - ax * side.dot(ax)).normalized()
    up = ax.cross(side)
    pts = []
    for j in range(rings):
        t = j / rings
        rr = r * math.cos(t * math.pi / 2)
        hh = h * math.sin(t * math.pi / 2)
        for i in range(seg):
            a = (i + 0.5 * (j % 2)) / seg * TAU
            pts.append(tuple(c + ax * hh + (side * math.cos(a) + up * math.sin(a)) * rr))
    pts.append(tuple(c + ax * h))
    k.hull(pts, col, ink=ink)


# ====================================================================== structural shapes
def i_beam(k, a, b, h, w, c, web=None, ink=True, up=(0, 0, 1)):
    """an I-beam from a to b: two flanges and a web (h deep, w wide); `up` is the web direction"""
    a, b = Vector(a), Vector(b)
    ax = (b - a)
    L = ax.length
    ax.normalize()
    upv = Vector(up)
    upv = (upv - ax * upv.dot(ax)).normalized()
    side = ax.cross(upv)
    tf = min(0.03, h * 0.12)
    for s in (-1, 1):
        cpt = (a + b) / 2 + upv * s * (h / 2 - tf / 2)
        _obox(k, cpt, ax, side, upv, L, w, tf, c, ink)
    _obox(k, (a + b) / 2, ax, side, upv, L - 0.004, max(0.012, w * 0.12), h - 2 * tf + 0.004, web or c, ink)


def _obox(k, ctr, ax, side, upv, L, W, H, c, ink):
    M = Matrix(((ax.x, side.x, upv.x, ctr.x), (ax.y, side.y, upv.y, ctr.y), (ax.z, side.z, upv.z, ctr.z), (0, 0, 0, 1)))
    old = k.m.parent
    k.m.parent = old @ M
    k.bx(-L / 2, L / 2, -W / 2, W / 2, -H / 2, H / 2, c, ink=ink)
    k.m.parent = old


def obox(k, a, b, w, h, c, ink=True, up=(0, 0, 1), bevel=False):
    """a box beam from a to b (w across, h along `up`)"""
    a, b = Vector(a), Vector(b)
    ax = b - a
    L = ax.length
    ax.normalize()
    upv = Vector(up)
    if abs(upv.dot(ax)) > 0.95:
        upv = Vector((1, 0, 0)) if abs(ax.x) < 0.9 else Vector((0, 1, 0))
    upv = (upv - ax * upv.dot(ax)).normalized()
    side = upv.cross(ax)
    ctr = (a + b) / 2
    M = Matrix(((ax.x, side.x, upv.x, ctr.x), (ax.y, side.y, upv.y, ctr.y), (ax.z, side.z, upv.z, ctr.z), (0, 0, 0, 1)))
    old = k.m.parent
    k.m.parent = old @ M
    k.bx(-L / 2, L / 2, -w / 2, w / 2, -h / 2, h / 2, c, ink=ink, bevel=bevel)
    k.m.parent = old


def angle_iron(k, a, b, s, c, ink=False):
    """an L-section steel angle from a to b (legs s)"""
    obox(k, a, b, s, 0.008, c, ink=ink)
    a2 = (a[0], a[1], a[2] + s / 2 - 0.004)
    b2 = (b[0], b[1], b[2] + s / 2 - 0.004)
    obox(k, a2, b2, 0.008, s, c, ink=ink)


def lattice(k, p0, p1, p2, p3, n, r, c, seg=6, ink=True, diag=True):
    """a lattice panel between two chords p0 -> p1 and p3 -> p2 (corners in order): n bays of struts and diagonals"""
    P = [Vector(p) for p in (p0, p1, p2, p3)]
    for i in range(n + 1):
        t = i / n
        a = P[0].lerp(P[1], t)
        b = P[3].lerp(P[2], t)
        k.tube(a, b, r, c, seg=seg, ink=ink, caps=False)
        if diag and i < n:
            t2 = (i + 1) / n
            a2 = P[0].lerp(P[1], t2)
            b2 = P[3].lerp(P[2], t2)
            k.tube(a, b2 if i % 2 == 0 else b, r * 0.8, c, seg=seg, ink=ink, caps=False) if i % 2 == 0 else k.tube(b, a2, r * 0.8, c, seg=seg, ink=ink, caps=False)


def flange(k, p, axis, r, c, t=0.03, bolt_c=None, nb=6, seg=10):
    """a pipe flange (a thicker ring) at p across `axis`, with bolt heads round it"""
    ax = Vector(axis).normalized()
    p = Vector(p)
    k.tube(p - ax * t / 2, p + ax * t / 2, r * 1.55, c, seg=seg, ink=False)
    if bolt_c and r >= 0.16:      # bolt heads only where they read (big flanges)
        side = Vector((1, 0, 0)) if abs(ax.x) < 0.9 else Vector((0, 1, 0))
        side = (side - ax * side.dot(ax)).normalized()
        up = ax.cross(side)
        nb = nb if r >= 0.12 else 4
        for i in range(nb):
            a = (i + 0.5) / nb * TAU
            q = p + (side * math.cos(a) + up * math.sin(a)) * r * 1.3
            k.tube(q - ax * (t / 2 + 0.012), q + ax * (t / 2 + 0.012), max(0.008, r * 0.12), bolt_c, seg=4, ink=False)


def pipe(k, pts, r, c, fc=None, bolt_c=None, seg=10, ink=True, flanges=True, ends=True):
    """a pipe along a polyline: straight runs, a round elbow knuckle at each bend, flanges at the ends and joints"""
    P = [Vector(p) for p in pts]
    for i in range(len(P) - 1):
        k.tube(P[i], P[i + 1], r, c, seg=seg, ink=ink, caps=(i == 0 or i == len(P) - 2) and not flanges)
    for i in range(1, len(P) - 1):
        # the elbow: a short collar along the bisector of the two runs, over the joint
        d0 = (P[i] - P[i - 1]).normalized()
        d1 = (P[i + 1] - P[i]).normalized()
        b = (d0 + d1)
        b = b.normalized() if b.length > 1e-6 else d0
        k.tube(P[i] - b * r * 0.75, P[i] + b * r * 0.75, r * 1.08, c, seg=seg, ink=ink)
    if flanges and fc:
        for i in range(len(P) - 1):
            d = P[i + 1] - P[i]
            if d.length < 0.3:
                continue
            dn = d.normalized()
            if ends or i > 0:
                flange(k, P[i] + dn * 0.04, dn, r, fc, bolt_c=bolt_c)
            if ends or i < len(P) - 2:
                flange(k, P[i + 1] - dn * 0.04, dn, r, fc, bolt_c=bolt_c)


def valve_wheel(k, p, axis, r, c, spokes=3, seg=8):
    """a handwheel: a rim of short tubes, spokes and a hub, facing `axis`"""
    ax = Vector(axis).normalized()
    p = Vector(p)
    side = Vector((1, 0, 0)) if abs(ax.x) < 0.9 else Vector((0, 1, 0))
    side = (side - ax * side.dot(ax)).normalized()
    up = ax.cross(side)
    pts = [p + (side * math.cos(i / seg * TAU) + up * math.sin(i / seg * TAU)) * r for i in range(seg)]
    t = max(0.008, r * 0.09)
    for i in range(seg):
        k.tube(pts[i], pts[(i + 1) % seg], t, c, seg=4, ink=False, caps=False)
    for i in range(spokes):
        a = i / spokes * TAU
        k.tube(p, p + (side * math.cos(a) + up * math.sin(a)) * r, t * 0.7, c, seg=4, ink=False, caps=False)
    k.tube(p - ax * 0.02, p + ax * 0.02, t * 2.2, c, seg=6, ink=False)


def gauge(k, x, z, yf, r, rim, face, needle, seg=12):
    """a round pressure gauge on a -Y facing plane at y = yf: a case, a white dial, a needle and a stem"""
    k.tube((x, yf + 0.003, z), (x, yf - 0.035, z), r, rim, seg=seg, ink=False)
    k.tube((x, yf - 0.035, z), (x, yf - 0.039, z), r * 0.84, face, seg=seg, ink=False)
    k.poly([(x - r * 0.05, yf - 0.043, z - r * 0.1), (x + r * 0.05, yf - 0.043, z - r * 0.1), (x + r * 0.55, yf - 0.043, z + r * 0.45)], needle, (0, -1, 0))


# ====================================================================== access: railings, ladders, stairs, grating
def railing(k, x0, x1, y, z0, c, h=1.1, posts=1.0, toe='steelD', knee=True, r=0.025, post_c=None, end_posts=(True, True), seg=6):
    """a guard railing along X at y: tube posts every `posts` m (end posts optional), a round top rail, a knee rail
    and a toe board; all outlined except the toe board"""
    n = max(1, int(round((x1 - x0) / posts)))
    pc = post_c or c
    for i in range(n + 1):
        if (i == 0 and not end_posts[0]) or (i == n and not end_posts[1]):
            continue
        x = x0 + (x1 - x0) * i / n
        x = min(max(x, x0 + r), x1 - r)
        k.tube((x, y, z0), (x, y, z0 + h - r), r * 0.9, pc, seg=seg)
        k.bx(x - 0.04, x + 0.04, y - 0.04, y + 0.04, z0, z0 + 0.008, pc, ink=False)
    k.tube((x0, y, z0 + h - r), (x1, y, z0 + h - r), r, c, seg=seg, caps=True)
    if knee:
        k.tube((x0 + 0.01, y, z0 + h * 0.52), (x1 - 0.01, y, z0 + h * 0.52), r * 0.75, c, seg=seg, caps=True)
    if toe:
        k.bx(x0 + 0.004, x1 - 0.004, y - 0.006, y + 0.006, z0 + 0.004, z0 + 0.15, toe, ink=False)


def ladder(k, x, y, z0, z1, c, w=0.46, cage=False, seg=8):
    """a fixed steel ladder on a -Y facing face at y: stiles, rungs every 0.28 m, stand-off brackets, optional cage"""
    for s in (-1, 1):
        k.bx(x + s * w / 2 - 0.02, x + s * w / 2 + 0.02, y - 0.2, y - 0.16, z0, z1, c)
        for zz in (z0 + 0.4, (z0 + z1) / 2, z1 - 0.3):
            k.bx(x + s * w / 2 - 0.015, x + s * w / 2 + 0.015, y - 0.16, y + EMBED, zz - 0.03, zz + 0.03, c, ink=False)
    nr = int((z1 - z0 - 0.2) / 0.28)
    for i in range(nr):
        zz = z0 + 0.25 + i * 0.28
        k.tube((x - w / 2 + 0.02, y - 0.18, zz), (x + w / 2 - 0.02, y - 0.18, zz), 0.014, c, seg=6, ink=False, caps=False)
    if cage and z1 - z0 > 3.0:
        for zz in [z0 + 2.4 + i * 1.2 for i in range(int((z1 - z0 - 2.4) / 1.2) + 1)]:
            pts = [(x + 0.36 * math.cos(a), y - 0.18 - 0.36 * math.sin(a) - 0.18, zz) for a in [i / 6 * math.pi for i in range(7)]]
            for a, b in zip(pts, pts[1:]):
                k.tube(a, b, 0.012, c, seg=4, ink=False, caps=False)
        for a in (0.0, math.pi / 3, 2 * math.pi / 3, math.pi):
            p0 = (x + 0.36 * math.cos(a), y - 0.36 - 0.36 * math.sin(a), z0 + 2.4)
            k.tube(p0, (p0[0], p0[1], z1), 0.012, c, seg=4, ink=False, caps=False)


def stair(k, W, L, top, n, tread, stringer, rail_c, landing=0.55, rails=(True, True), nose=None, open_risers=True, x=0.0, y=0.0, z=0.0, cols=True):
    """a steel stair flight rising toward +Y over L to `top` (n steps + a top landing): checker treads with a nosing,
    channel stringers both sides, tube handrails with posts; walkable _WCOL steps and side collision"""
    run = (L - landing) / n
    for i in range(n):
        y0 = y - L / 2 + i * run
        y1 = y0 + run if i < n - 1 else y + L / 2
        zt = z + (i + 1) * (top / n)
        k.bb(x - W / 2 + 0.06, x + W / 2 - 0.06, y0 + 0.01, y1 - 0.004, zt - 0.05, zt, tread)
        if nose:
            k.bx(x - W / 2 + 0.07, x + W / 2 - 0.07, y0 + 0.002, y0 + 0.05, zt + 0.002, zt + 0.006, nose, ink=False)
        if not open_risers:
            k.bx(x - W / 2 + 0.07, x + W / 2 - 0.07, y0 + 0.01, y0 + 0.03, zt - top / n, zt - 0.05, tread)
        if cols:
            k.col(x - W / 2, x + W / 2, y0, y1, z, zt, True)
    for s in (-1, 1):
        xa, xb = sorted((x + s * (W / 2 - 0.06), x + s * (W / 2 + 0.02)))
        prof = [(y - L / 2, z), (y - L / 2 + 0.3, z), (y + L / 2 - landing, z + top - 0.32), (y + L / 2, z + top - 0.32),
                (y + L / 2, z + top), (y + L / 2 - landing - 0.12, z + top), (y - L / 2, z + 0.32)]
        k.prism(prof, xa, xb, stringer)
        if rails[(s + 1) // 2]:
            xr = x + s * (W / 2 + 0.06)
            ya, za = y - L / 2 + 0.12, z + 1.0
            yb, zb = y + L / 2 - landing, z + top + 1.0
            k.tube((xr, ya, za), (xr, yb, zb), 0.024, rail_c, seg=8)
            k.tube((xr, yb, zb), (xr, y + L / 2 - 0.04, zb), 0.024, rail_c, seg=8)
            k.tube((xr, ya, za - 0.45), (xr, yb, zb - 0.45), 0.018, rail_c, seg=8)
            npst = max(2, int(L / 2.2))
            for i in range(npst + 1):
                t = i / npst
                yy = ya + t * (yb - ya)
                zz = za + t * (zb - za)
                zs = z + max(0.0, (yy - (y - L / 2)) / (L - landing)) * top
                k.tube((xr, yy, zs + 0.05), (xr, yy, zz), 0.02, rail_c, seg=6)
            if cols:
                for i in range(n + 1):
                    y0 = y - L / 2 + i * run
                    y1 = y + L / 2 if i == n else y0 + run
                    k.col(xa - 0.04 if s < 0 else xb - 0.08, xa + 0.08 if s < 0 else xb + 0.04, y0, y1, z, z + min(top, (i + 1) * top / n) + 1.0)


def grating(k, x0, x1, y0, y1, z, frame, bar, pitch=0.12, along='x'):
    """a bar-grating panel lying flat at z: a frame and parallel bearing bars (detail, 3 mm proud strips)"""
    k.bx(x0, x1, y0, y0 + 0.04, z - 0.03, z, frame, ink=False)
    k.bx(x0, x1, y1 - 0.04, y1, z - 0.03, z, frame, ink=False)
    k.bx(x0, x0 + 0.04, y0 + 0.04, y1 - 0.04, z - 0.03, z - 0.002, frame, ink=False)
    k.bx(x1 - 0.04, x1, y0 + 0.04, y1 - 0.04, z - 0.03, z - 0.002, frame, ink=False)
    if along == 'x':
        n = int((y1 - y0 - 0.08) / pitch)
        for i in range(n):
            yy = y0 + 0.04 + (i + 0.5) * (y1 - y0 - 0.08) / n
            k.bx(x0 + 0.04, x1 - 0.04, yy - 0.008, yy + 0.008, z - 0.03, z - 0.004, bar, ink=False)
    else:
        n = int((x1 - x0 - 0.08) / pitch)
        for i in range(n):
            xx = x0 + 0.04 + (i + 0.5) * (x1 - x0 - 0.08) / n
            k.bx(xx - 0.008, xx + 0.008, y0 + 0.04, y1 - 0.04, z - 0.03, z - 0.004, bar, ink=False)


# ====================================================================== windows, doors
def window(k, x0, x1, z0, z1, yf, frame, glass, sill, reveal='ink', depth=0.12, mull=None, transom=None, head=None, t=0.05):
    """a window with depth on a -Y facing wall at y = yf: a dark reveal set `depth` into the wall, the glass at the
    back, a frame with mullions / a transom, a projecting sill and an optional head moulding"""
    k.bx(x0, x1, yf - 0.002, yf + depth, z0, z0 + 0.01, reveal, ink=False)
    k.bx(x0, x0 + 0.01, yf - 0.002, yf + depth, z0, z1, reveal, ink=False)
    k.bx(x1 - 0.01, x1, yf - 0.002, yf + depth, z0, z1, reveal, ink=False)
    k.bx(x0, x1, yf - 0.002, yf + depth, z1 - 0.01, z1, reveal, ink=False)
    k.pane(x0 + 0.01, x1 - 0.01, z0 + 0.01, z1 - 0.01, yf + depth - 0.001, -1, glass, 'glassL' if glass == 'glass' else glass)
    yg = yf + depth - 0.03
    k.bx(x0 + 0.01, x1 - 0.01, yg - 0.02, yg, z0 + 0.01, z0 + 0.01 + t, frame, ink=False)
    k.bx(x0 + 0.01, x1 - 0.01, yg - 0.02, yg, z1 - 0.01 - t, z1 - 0.01, frame, ink=False)
    k.bx(x0 + 0.01, x0 + 0.01 + t, yg - 0.02, yg, z0 + 0.01 + t, z1 - 0.01 - t, frame, ink=False)
    k.bx(x1 - 0.01 - t, x1 - 0.01, yg - 0.02, yg, z0 + 0.01 + t, z1 - 0.01 - t, frame, ink=False)
    for mx in (mull or []):
        k.bx(mx - t * 0.4, mx + t * 0.4, yg - 0.024, yg - 0.004, z0 + 0.01 + t, z1 - 0.01 - t, frame, ink=False)
    if transom:
        k.bx(x0 + 0.01 + t, x1 - 0.01 - t, yg - 0.026, yg - 0.006, transom - t * 0.4, transom + t * 0.4, frame, ink=False)
    if sill:
        k.bb(x0 - 0.06, x1 + 0.06, yf - 0.08, yf + 0.03, z0 - 0.07, z0 + 0.004, sill)
    if head:
        k.bb(x0 - 0.07, x1 + 0.07, yf - 0.07, yf + 0.03, z1 - 0.004, z1 + 0.11, head)


# ====================================================================== signs and pictures
def glazing(k, x0, x1, z0, z1, yf, frame, t=0.04, mull=None):
    """a glazed window laid on a -Y facing face at yf (a cab, a cabin): the pane with its reflection band and a
    raised frame (3 mm and 9 mm proud) with optional mullions"""
    k.pane(x0, x1, z0, z1, yf - 0.003, -1)
    k.bx(x0 - t, x1 + t, yf - 0.012, yf + EMBED, z0 - t, z0, frame, ink=False)
    k.bx(x0 - t, x1 + t, yf - 0.012, yf + EMBED, z1, z1 + t, frame, ink=False)
    k.bx(x0 - t, x0, yf - 0.012, yf + EMBED, z0, z1, frame, ink=False)
    k.bx(x1, x1 + t, yf - 0.012, yf + EMBED, z0, z1, frame, ink=False)
    for mx in (mull or []):
        k.bx(mx - t * 0.3, mx + t * 0.3, yf - 0.01, yf + EMBED, z0, z1, frame, ink=False)


def frame_board(k, x0, x1, z0, z1, yf, bg, border, d=0.03, bw=0.04, ink=True):
    """a sign board on a -Y face: a bevelled backing with a raised border frame (the picture goes at yf - d - 0.004)"""
    k.bb(x0, x1, yf - d, yf + EMBED, z0, z1, border, ink=ink)
    k.qy(x0 + bw, x1 - bw, z0 + bw, z1 - bw, yf - d - 0.003, -1, bg)
    return yf - d - 0.003


def shape(k, pts, c, yf, lit=None, dark=None, ink='ink', inkw=0.012, normal=(0, -1, 0), lift=0.003):
    """an illustration shape on a -Y facing plane yf, drawn as a real picture: an ink outline layer behind it, the
    shape, a highlight band along its top edge and a shadow band along its bottom edge (each 3 mm in front of the
    one under it). pts: [(x, z), ...] convex-ish polygon, counter-clockwise seen from the front."""
    cx = sum(p[0] for p in pts) / len(pts)
    cz = sum(p[1] for p in pts) / len(pts)
    if ink:
        o = []
        for (x, z) in pts:
            dx, dz = x - cx, z - cz
            L = math.hypot(dx, dz) or 1.0
            o.append((x + dx / L * inkw, z + dz / L * inkw))
        k.poly([(x, yf, z) for (x, z) in o], ink, normal)
    k.poly([(x, yf - lift, z) for (x, z) in pts], c, normal)
    if lit:
        hi = [(cx + (x - cx) * 0.78, cz + (z - cz) * 0.78 + (max(p[1] for p in pts) - cz) * 0.12) for (x, z) in pts]
        top = max(z for _, z in hi)
        hi = [(x, max(z, top - (top - cz) * 0.55)) for (x, z) in hi]
        k.poly([(x, yf - 2 * lift, z) for (x, z) in _clean(hi)], lit, normal)
    if dark:
        lo = [(cx + (x - cx) * 0.86, cz + (z - cz) * 0.86 - (cz - min(p[1] for p in pts)) * 0.06) for (x, z) in pts]
        bot = min(z for _, z in lo)
        lo = [(x, min(z, bot + (cz - bot) * 0.45)) for (x, z) in lo]
        k.poly([(x, yf - 2 * lift - (0.001 if lit else 0), z) for (x, z) in _clean(lo)], dark, normal)


def _clean(pts):
    out = []
    for p in pts:
        if not out or abs(p[0] - out[-1][0]) > 1e-4 or abs(p[1] - out[-1][1]) > 1e-4:
            out.append(p)
    if len(out) > 2 and abs(out[0][0] - out[-1][0]) < 1e-4 and abs(out[0][1] - out[-1][1]) < 1e-4:
        out.pop()
    return out if len(out) >= 3 else [(0, 0), (0.0001, 0), (0, 0.0001)]


def circ(cx, cz, r, n=16, sx=1.0, sz=1.0, a0=0.0, a1=TAU):
    full = abs(a1 - a0 - TAU) < 1e-6
    m = n if full else n + 1
    return [(cx + math.cos(a0 + (a1 - a0) * i / n) * r * sx, cz + math.sin(a0 + (a1 - a0) * i / n) * r * sz) for i in range(m)]


def ring_shape(k, cx, cz, r0, r1, c, yf, n=16, ink='ink', normal=(0, -1, 0), seg_c=None, lift=0.003):
    """a ring (life ring, dial, wheel rim) as quads: an ink ring behind, the coloured ring, optional alternate
    segment colour (the life ring's bands)"""
    for i in range(n):
        a0, a1 = i / n * TAU, (i + 1) / n * TAU
        if ink:
            k.poly([(cx + math.cos(a0) * (r0 - 0.01), yf, cz + math.sin(a0) * (r0 - 0.01)), (cx + math.cos(a1) * (r0 - 0.01), yf, cz + math.sin(a1) * (r0 - 0.01)),
                    (cx + math.cos(a1) * (r1 + 0.01), yf, cz + math.sin(a1) * (r1 + 0.01)), (cx + math.cos(a0) * (r1 + 0.01), yf, cz + math.sin(a0) * (r1 + 0.01))], ink, normal)
        cc = seg_c if (seg_c and (i // max(1, n // 8)) % 2) else c
        k.poly([(cx + math.cos(a0) * r0, yf - lift, cz + math.sin(a0) * r0), (cx + math.cos(a1) * r0, yf - lift, cz + math.sin(a1) * r0),
                (cx + math.cos(a1) * r1, yf - lift, cz + math.sin(a1) * r1), (cx + math.cos(a0) * r1, yf - lift, cz + math.sin(a0) * r1)], cc, normal)


# ====================================================================== small props
def drum(k, x, y, z, r, h, c, rim='steelD', label=None, lid=None, ribs=1, seg=12, bung=True):
    """a steel drum: a body, rolled rims top and bottom, rolling hoops, a lid with two bungs, an optional label band"""
    k.cylz(x, y, z + 0.01, z + h - 0.01, r, c, seg=seg)
    for zz in (z, z + h - 0.025):
        k.cylz(x, y, zz, zz + 0.025, r + 0.012, rim, seg=seg, bevel=False, ink=False)
    for i in range(ribs):
        zz = z + h * (i + 1) / (ribs + 1)
        k.cylz(x, y, zz - 0.012, zz + 0.012, r + 0.008, c, seg=seg, bevel=False, ink=False)
    k.poly([(x + math.cos(i / seg * TAU) * (r - 0.02), y + math.sin(i / seg * TAU) * (r - 0.02), z + h - 0.006) for i in range(seg)], lid or rim, (0, 0, 1))
    if bung:
        for s in (-1, 1):
            k.cylz(x + s * r * 0.55, y, z + h - 0.008, z + h + 0.012, 0.025, rim, seg=6, bevel=False, ink=False)
    if label:
        k.cylz(x, y, z + h * 0.4, z + h * 0.62, r + 0.011, label, seg=seg, bevel=False, ink=False)


def crate(k, x0, x1, y0, y1, z0, z1, wood, dark, strap=None, stencil=None, word=None, lid=True):
    """a timber crate: a bevelled body, framing battens round every face, diagonal braces on the front and back, a
    planked lid, optional steel straps and a stencil on the front"""
    k.bb(x0 + 0.02, x1 - 0.02, y0 + 0.02, y1 - 0.02, z0, z1 - 0.01, wood)
    t = 0.045
    for (yy, s) in ((y0, -1), (y1, 1)):
        yb = yy + (0.022 if s < 0 else -0.022)
        yo = yy
        a, b = sorted((yb, yo))
        k.bx(x0, x1, a, b, z0 + 0.004, z0 + t, dark, ink=False)
        k.bx(x0, x1, a, b, z1 - t, z1 - 0.004, dark, ink=False)
        k.bx(x0, x0 + t, a, b, z0 + t + 0.003, z1 - t - 0.003, dark, ink=False)
        k.bx(x1 - t, x1, a, b, z0 + t + 0.003, z1 - t - 0.003, dark, ink=False)
        obox(k, (x0 + t, (a + b) / 2, z0 + t), (x1 - t, (a + b) / 2, z1 - t), b - a - 0.003, 0.05, dark, ink=False, up=(-(z1 - z0), 0, x1 - x0))
    for (xx, s) in ((x0, -1), (x1, 1)):
        a, b = sorted((xx + (0.022 if s < 0 else -0.022), xx))
        k.bx(a, b, y0 + 0.024, y1 - 0.024, z0 + 0.01, z0 + t - 0.006, dark, ink=False)
        k.bx(a, b, y0 + 0.024, y1 - 0.024, z1 - t + 0.006, z1 - 0.01, dark, ink=False)
    if lid:
        n = max(2, int((x1 - x0) / 0.18))
        for i in range(1, n):
            xx = x0 + 0.02 + (x1 - x0 - 0.04) * i / n
            k.bx(xx - 0.004, xx + 0.004, y0 + 0.05, y1 - 0.05, z1 - 0.01, z1 - 0.006, dark, ink=False)
    if strap:
        for xx in (x0 + (x1 - x0) * 0.3, x0 + (x1 - x0) * 0.7):
            k.bx(xx - 0.02, xx + 0.02, y0 - 0.004, y1 + 0.004, z1 - 0.004, z1 + 0.002, strap, ink=False)
    if word:
        k.text(word, min(0.12, (z1 - z0) * 0.22), (x0 + x1) / 2, y0 - 0.026, z0 + (z1 - z0) * 0.42, stencil or 'ink',
               font='display', maxw=(x1 - x0) * 0.6, shadow=None)


def gas_bottle(k, x, y, z, r, h, body, cap, band=None, seg=10):
    """a gas cylinder: body, domed shoulder, valve guard cap, a colour band"""
    k.cylz(x, y, z, z + h - r * 0.6, r, body, seg=seg)
    dome(k, (x, y, z + h - r * 0.6), (0, 0, 1), r * 0.98, r * 0.62, body, seg=seg, rings=2)
    k.cylz(x, y, z + h - r * 0.2, z + h + r * 0.55, r * 0.42, cap, seg=10)
    if band:
        k.cylz(x, y, z + h * 0.62, z + h * 0.7, r + 0.012, band, seg=seg, bevel=False, ink=False)


def sack(k, rnd, x, y, z, rx, ry, h, c, tie=None):
    """a filled sack lying flat: a faceted body slumped at the bottom, a gathered neck and tie"""
    pts = []
    for i in range(10):
        a = i / 10 * TAU + rnd.uniform(-0.15, 0.15)
        pts.append((x + math.cos(a) * rx * rnd.uniform(0.92, 1.0), y + math.sin(a) * ry * rnd.uniform(0.92, 1.0), z))
        pts.append((x + math.cos(a + 0.3) * rx * rnd.uniform(0.95, 1.05), y + math.sin(a + 0.3) * ry * rnd.uniform(0.95, 1.05), z + h * 0.35))
    for i in range(6):
        a = i / 6 * TAU
        pts.append((x + math.cos(a) * rx * 0.62, y + math.sin(a) * ry * 0.62, z + h * rnd.uniform(0.9, 1.0)))
    k.hull(pts, c)
    if tie:
        k.cylz(x + rx * 0.82, y, z + h * 0.3, z + h * 0.62, min(rx, ry) * 0.16, tie, seg=8, bevel=False, ink=False)


def bucket(k, x, y, z, r, h, c, rim, handle=None):
    k.cylz(x, y, z, z + h, r * 0.86, c, seg=12, r2=r)
    k.cylz(x, y, z + h - 0.02, z + h + 0.004, r + 0.01, rim, seg=12, bevel=False, ink=False)
    if handle:
        pts = [(x + math.cos(a) * r, y, z + h + math.sin(a) * r * 0.8) for a in [i / 6 * math.pi for i in range(7)]]
        for a, b in zip(pts, pts[1:]):
            k.tube(a, b, 0.006, handle, seg=4, ink=False, caps=False)


def cable_drum(k, x, y, z, r, w, flange_c, core_c, cable_c, seg=14):
    """a cable drum on its side (axis along X): two flanges with spoke battens, the wound cable between them"""
    for s in (-1, 1):
        k.tube((x + s * w / 2 - 0.02, y, z + r), (x + s * w / 2 + 0.02, y, z + r), r, flange_c, seg=seg)
        for i in range(3):
            a = i / 3 * TAU + 0.3
            p = (x + s * (w / 2 + 0.024), y + math.cos(a) * r * 0.5, z + r + math.sin(a) * r * 0.5)
            k.bx(p[0] - 0.006, p[0] + 0.006, p[1] - 0.03, p[1] + 0.03, p[2] - 0.03, p[2] + 0.03, core_c, ink=False)
    k.tube((x - w / 2 + 0.02, y, z + r), (x + w / 2 - 0.02, y, z + r), r * 0.78, cable_c, seg=seg)
    k.tube((x - w / 2 - 0.05, y, z + r), (x + w / 2 + 0.05, y, z + r), r * 0.14, core_c, seg=8)


def lamp_fixture(k, x, z, yf, body, guard, lens_k=None, lens='lightW', w=0.3, h=0.16, d=0.14):
    """a bulkhead / flood lamp on a -Y facing wall: a wall plate, a cast housing, a wire guard over the lens; the
    lens itself goes on the glow companion kit lens_k (unlit by the engine, so it never lights a daytime floor)"""
    k.bx(x - w / 2 - 0.03, x + w / 2 + 0.03, yf - 0.012, yf + EMBED, z - h / 2 - 0.03, z + h / 2 + 0.03, guard, ink=False)
    k.bb(x - w / 2, x + w / 2, yf - d, yf - 0.012, z - h / 2, z + h / 2, body)
    for i in range(3):
        xx = x - w / 2 + 0.05 + i * (w - 0.1) / 2
        k.bx(xx - 0.006, xx + 0.006, yf - d - 0.03, yf - d + 0.004, z - h / 2 + 0.02, z + h / 2 - 0.02, guard, ink=False)
    k.bx(x - w / 2 + 0.03, x + w / 2 - 0.03, yf - d - 0.03, yf - d + 0.004, z - 0.006, z + 0.006, guard, ink=False)
    if lens_k is not None:
        lens_k.qy(x - w / 2 + 0.03, x + w / 2 - 0.03, z - h / 2 + 0.025, z + h / 2 - 0.025, yf - d - 0.004, -1, lens)


def hose_coil(k, x, y, z, r, c, turns=4, tube=0.03, seg=14):
    """a coiled hose lying flat: stacked rings of tube"""
    for t in range(turns):
        rr = r - t * tube * 0.4
        zz = z + tube + t * tube * 1.7
        pts = [(x + math.cos(i / seg * TAU) * rr, y + math.sin(i / seg * TAU) * rr, zz) for i in range(seg)]
        for i in range(seg):
            k.tube(pts[i], pts[(i + 1) % seg], tube, c, seg=6, ink=(t == turns - 1), caps=False)


def rope_coil(k, x, y, z, r, c, turns=3, t=0.035):
    hose_coil(k, x, y, z, r, c, turns=turns, tube=t)


# ====================================================================== plants and rocks (upgrade_shapes_e)
clump = U.clump
limb = U.limb
blob = U.blob
leafcol = U.leafcol
rock = U.rock
rock_cluster = U.rock_cluster


def seeded(seed):
    return random.Random(seed)


# ====================================================================== triangle profile (iteration only: NK_PROF=1)
PROF = {}
if __import__('os').environ.get('NK_PROF'):
    import sys as _sys
    import atexit as _atexit
    _depth = [0]

    def _wrap(name):
        fn = getattr(NK, name)

        def w(self, *a, **kw):
            _depth[0] += 1
            c0 = self.m.nshape
            try:
                return fn(self, *a, **kw)
            finally:
                _depth[0] -= 1
                if _depth[0] == 0:
                    tris = 0
                    for f in self.m.bm.faces:
                        if f[self.m.shape] > c0:
                            tris += (len(f.verts) - 2) * (1 if f[self.m.shape] in self.flat else 2)
                    fr = _sys._getframe(1)
                    while fr and fr.f_code.co_filename.endswith('nk_lib.py'):
                        fr = fr.f_back
                    key = '%s:%d' % (fr.f_code.co_filename.split('/')[-1], fr.f_lineno) if fr else '?'
                    PROF[key] = PROF.get(key, 0) + tris
        setattr(NK, name, w)
    for _n in ('bb', 'bx', 'tube', 'cylz', 'hullp', 'prism', 'sph', 'poly', 'text'):
        _wrap(_n)

    @_atexit.register
    def _dump():
        print('NK_PROF total %d' % sum(PROF.values()))
        for k_, v in sorted(PROF.items(), key=lambda t: -t[1])[:90]:
            print('  %-24s %7d' % (k_, v))
