"""INKBOLT shared modelling kit for maps 46-49 (kit-mesa, kit-bigkitchen, kit-titanworks, kit-jungleruins).

Not an asset family (no fam_ prefix). NKit is a kit_base.Kit with walkable collision (<Piece>_WCOL<n>), chamfered
and rounded solids sized per shape (no plain cuboids), lathed forms (pots, bottles, knobs, ribbed drums and cacti),
extruded profiles, swept tubes, and the small-thing helpers the upgrade brief asks for: framed illustrations drawn
in layers (an ink outline behind every shape, a highlight and a shadow on it, a border), signs with real lettering,
bolts, hinges, handles, rims. Organic forms come from upgrade_shapes_d / _e (lobed clumps, branching limbs,
faceted rock clusters, fronds, palms).

Conventions (src/game/zones.js): 1 cell = 1 m; origin = centre of the cell / footprint at floor level; Blender Z up;
the front of a one-sided piece faces Blender -Y (game +Z); wall modules span y -0.5 .. 0.5 with their face at
y = -0.5. Detail parts are ink=False, stand >= 3 mm proud and start 3 mm inside what they sit on.
"""
import math
import random  # noqa: F401

import bpy  # noqa: F401  (must load before bmesh/mathutils)
import bmesh
from mathutils import Matrix, Vector

from ib_lib import *  # noqa: F401,F403
import ib_lib
import ib_text
from kit_base import Kit, rz  # noqa: F401
import upgrade_shapes_d as UD  # noqa: F401
import upgrade_shapes_e as UE  # noqa: F401

EMB = 0.003
PRO = 0.004


class NKit(Kit):
    """kit_base.Kit plus walkable boxes, per-shape chamfers, lathes, profiles, tubes and a triangle tally."""

    def __init__(self, pal, prefix, hull_t=0.02):
        Kit.__init__(self, pal, prefix, hull_t)

    def begin(self, rot=0):
        Kit.begin(self, rot)
        self.walk = []
        return self

    # ------------------------------------------------------------------ collision
    def wcol(self, x0, x1, y0, y1, z0, z1):
        """walkable box (<Piece>_WCOL<n>): robots walk on its top (decks, steps, planks)"""
        self.cols.append((x0, x1, y0, y1, z0, z1))
        self.walk.append(len(self.cols) - 1)

    def finish(self, name, bevel=0.0, ao=False):
        cols, walk = self.cols, set(self.walk)
        self.cols = []
        obj = Kit.finish(self, name, bevel, ao)
        full = self.prefix + name
        P = self.base.to_3x3()
        for i, (x0, x1, y0, y1, z0, z1) in enumerate(cols):
            c = P @ Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
            h = P @ Vector(((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2))
            e = socket('%s_%sCOL%d' % (full, 'W' if i in walk else '', i), obj, tuple(c))
            e.empty_display_type = 'CUBE'
            e.scale = (abs(h.x), abs(h.y), abs(h.z))
        return obj

    def glow(self, name):
        """finish as a glow companion: no outline, no AO (drawn unlit by the engine, theme.glow)"""
        self.cols = []
        full = self.prefix + name
        m = self.m
        check_zfight(full, m.bm, m.shape)
        obj = build_object(full, m, 0.0, 0.0, ao=False)
        strip_hull(obj)
        self.tris[full] = sum(len(p.vertices) - 2 for p in obj.data.polygons)
        return obj

    # ------------------------------------------------------------------ solids
    def _bevel_new(self, verts, off, seg):
        if off <= 0:
            return verts
        es = list({e for v in verts for e in v.link_edges})
        r = bmesh.ops.bevel(self.m.bm, geom=es + list(verts), offset=off, offset_type='OFFSET', segments=seg, profile=0.5,
                            affect='EDGES', clamp_overlap=True)
        return list(verts) + list(r.get('verts', []))

    def rb(self, x0, x1, y0, y1, z0, z1, c, ch=0.02, seg=None, ink=True):
        """a box with chamfered edges (ch metres; 2 segments on near-cubes so no corner reads as a block)"""
        assert x1 > x0 and y1 > y0 and z1 > z0, (x0, x1, y0, y1, z0, z1)
        d = sorted((x1 - x0, y1 - y0, z1 - z0))
        ch = min(ch, d[0] * 0.45)
        if seg is None:
            seg = 2 if d[2] / max(1e-6, d[0]) < 1.7 else 1
        M = self.m.parent @ Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1.0))
        vs = bmesh.ops.create_cube(self.m.bm, size=1.0, matrix=M)['verts']
        vs = self._bevel_new(vs, ch, seg)
        faces = {f for v in vs if v.is_valid for f in v.link_faces}
        self._tag(list(faces), c)
        self._mark(ink)
        return faces

    def rbr(self, cx, cy, cz, sx, sy, sz, c, rot=(0, 0, 0), ch=0.02, seg=1, ink=True):
        """chamfered box by centre and size, turned (XYZ degrees)"""
        self.stack.append(self.m.parent)
        self.m.parent = self.m.parent @ mat_trs((cx, cy, cz), rot)
        f = self.rb(-sx / 2, sx / 2, -sy / 2, sy / 2, -sz / 2, sz / 2, c, ch=ch, seg=seg, ink=ink)
        self.m.parent = self.stack.pop()
        return f

    def cylr(self, x, y, z, r, h, c, seg=12, r2=None, ch=0.0, rot=(0, 0, 0), ink=True, caps=True):
        """a cylinder / frustum, the cap edges chamfered by ch"""
        M = self.m.parent @ mat_trs((x, y, z), rot) @ Matrix.Translation((0, 0, h / 2))
        vs = bmesh.ops.create_cone(self.m.bm, cap_ends=caps, cap_tris=False, segments=seg, radius1=r, radius2=r if r2 is None else r2,
                                   depth=h, matrix=M)['verts']
        if ch > 0 and caps:
            fs = {f for v in vs for f in v.link_faces}
            es = [e for e in {e for f in fs for e in f.edges} if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(50)]
            r_ = bmesh.ops.bevel(self.m.bm, geom=es, offset=min(ch, h * 0.3, r * 0.3), offset_type='OFFSET', segments=1, profile=0.5,
                                 affect='EDGES', clamp_overlap=True)
            vs = list(vs) + list(r_.get('verts', []))
        faces = {f for v in vs if v.is_valid for f in v.link_faces}
        self._tag(list(faces), c)
        self._mark(ink)
        return faces

    def lathe(self, prof, c, seg=12, x=0.0, y=0.0, z=0.0, rot=(0, 0, 0), rib=None, sx=1.0, sy=1.0, ink=True, a0=0.0, caps=True):
        """a solid of revolution: prof = [(r, z), ...] bottom to top (r = 0 ends close on the axis, other ends get a
        flat cap). rib = (n, depth): the radius dips by depth between n ribs (barrel cactus, fluted pot, drum ribs).
        color c: a name or fn(i_profile) -> name (bands along the profile)."""
        bm = self.m.bm
        M = self.m.parent @ mat_trs((x, y, z), rot)
        rings = []
        for i, (r, zz) in enumerate(prof):
            if r <= 1e-6:
                rings.append([bm.verts.new(M @ Vector((0, 0, zz)))])
                continue
            ring = []
            for j in range(seg):
                a = a0 + j / seg * 2 * math.pi
                k = 1.0
                if rib:
                    k = 1.0 - rib[1] * (0.5 - 0.5 * math.cos(rib[0] * a))
                ring.append(bm.verts.new(M @ Vector((math.cos(a) * r * k * sx, math.sin(a) * r * k * sy, zz))))
            rings.append(ring)
        groups = {}
        two = False
        if callable(c):
            try:
                c(0, 0)
                two = True
            except TypeError:
                two = False
        for i in range(len(rings) - 1):
            A, B = rings[i], rings[i + 1]
            col = c(i) if callable(c) and not two else c
            if len(A) == 1 and len(B) == 1:
                continue
            for j in range(seg):
                fl = groups.setdefault(c(i, j) if two else col, [])
                j2 = (j + 1) % seg
                if len(A) == 1:
                    fl.append(bm.faces.new((A[0], B[j], B[j2])))
                elif len(B) == 1:
                    fl.append(bm.faces.new((A[j], A[j2], B[0])))
                else:
                    fl.append(bm.faces.new((A[j], A[j2], B[j2], B[j])))
        for ring, end in ((rings[0], 0), (rings[-1], len(prof) - 2)):
            if len(ring) > 1 and caps:
                col = (c(end, 0) if two else c(end)) if callable(c) else c
                groups.setdefault(col, []).append(bm.faces.new(ring))
        allf = [f for fl in groups.values() for f in fl]
        bmesh.ops.recalc_face_normals(bm, faces=allf)
        self.m.nshape += 1
        for col, fl in groups.items():
            ci = self.pal.index(col)
            for f in fl:
                f[self.m.shape] = self.m.nshape
                f.material_index = ci
        self._mark(ink)
        return allf

    def prism(self, prof, x0, x1, c, ink=True, rot=None):
        """the polygon prof [(y, z), ...] extruded along X from x0 to x1 (one closed shape)"""
        bm = self.m.bm
        P = self.m.parent @ (mat_trs((0, 0, 0), rot) if rot else Matrix.Identity(4))
        a = [bm.verts.new(P @ Vector((x0, yy, zz))) for (yy, zz) in prof]
        b = [bm.verts.new(P @ Vector((x1, yy, zz))) for (yy, zz) in prof]
        n = len(prof)
        fs = [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for i in range(n)]
        fs.append(bm.faces.new(a))
        fs.append(bm.faces.new(list(reversed(b))))
        bmesh.ops.recalc_face_normals(bm, faces=fs)
        self._tag(fs, c)
        self._mark(ink)
        return fs

    def plate(self, pts, z0, z1, c, ink=True):
        """a flat polygon outline pts [(x, y), ...] extruded from z0 to z1 (a slab of any outline)"""
        bm = self.m.bm
        P = self.m.parent
        a = [bm.verts.new(P @ Vector((x, y, z0))) for (x, y) in pts]
        b = [bm.verts.new(P @ Vector((x, y, z1))) for (x, y) in pts]
        n = len(pts)
        fs = [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for i in range(n)]
        fs.append(bm.faces.new(a))
        fs.append(bm.faces.new(list(reversed(b))))
        bmesh.ops.recalc_face_normals(bm, faces=fs)
        self._tag(fs, c)
        self._mark(ink)
        return fs

    def tube(self, pts, r, c, seg=8, ink=True, r1=None):
        """a round tube through pts (straight runs between them, joints sunk 2 cm into the next run); one shape"""
        n = len(pts) - 1
        groups = {}
        for i in range(n):
            a, b = Vector(pts[i]), Vector(pts[i + 1])
            dv = b - a
            L = dv.length
            if L < 1e-5:
                continue
            ra = r if r1 is None else r + (r1 - r) * i / n
            rb_ = r if r1 is None else r + (r1 - r) * (i + 1) / n
            tilt = math.degrees(math.atan2(math.hypot(dv.x, dv.y), dv.z))
            az = math.degrees(math.atan2(dv.y, dv.x))
            ext = 0.02 if i < n - 1 else 0.0
            M = self.m.parent @ Matrix.Translation(a) @ Matrix.Rotation(math.radians(az), 4, 'Z') @ Matrix.Rotation(math.radians(tilt), 4, 'Y')
            vs = bmesh.ops.create_cone(self.m.bm, cap_ends=True, cap_tris=False, segments=seg, radius1=ra, radius2=rb_,
                                       depth=L + ext, matrix=M @ Matrix.Translation((0, 0, (L + ext) / 2)))['verts']
            groups.setdefault(c(i) if callable(c) else c, []).extend({f for v in vs for f in v.link_faces})
        if groups:
            self.m.nshape += 1
            for col, fl in groups.items():
                ci = self.pal.index(col)
                for f in fl:
                    f[self.m.shape] = self.m.nshape
                    f.material_index = ci
                    f.normal_update()
            self._mark(ink)

    def rope(self, a, b, sag, r, c, n=8, seg=5, ink=False):
        """a sagging rope / cable from a to b (catenary-ish parabola, sag metres at the middle)"""
        a, b = Vector(a), Vector(b)
        pts = []
        for i in range(n + 1):
            t = i / n
            p = a.lerp(b, t)
            p.z -= sag * 4 * t * (1 - t)
            pts.append(tuple(p))
        self.tube(pts, r, c, seg=seg, ink=ink)

    def polys(self, plist, c, normal):
        """several flat painted polygons as one shape (a spiral, a row of marks: parts that touch never z-fight)"""
        P = self.m.parent
        N = P.to_3x3() @ Vector(normal)
        fs = []
        for pts in plist:
            vs = [self.m.bm.verts.new(P @ Vector(p)) for p in pts]
            f = self.m.bm.faces.new(vs)
            f.normal_update()
            if f.normal.dot(N) < 0:
                f.normal_flip()
            fs.append(f)
        self._tag(fs, c)
        self._mark(False)
        return fs

    def quad(self, pts, c, normal):
        """a flat painted polygon (no outline)"""
        self.poly(pts, c, normal)

    def tri(self, a, b, c_, col, normal):
        self.poly([a, b, c_], col, normal)

    def text(self, word, cap, x, y, z, c, face='y-', font='display', maxw=None, align='c', valign='b', shadow=None, deep=False):
        if shadow and deep and face in ('y-', 'y+'):
            # a second ink layer 4 mm behind the plane, offset up and back along the line: the letters read as cut-outs
            s = 1 if face == 'y-' else -1
            ib_text.draw(self, word, x - s * 0.05 * cap, y + s * 0.004, z + 0.05 * cap, cap, shadow, face=face, font=font, align=align, valign=valign,
                         maxw=maxw)
        return ib_text.draw(self, word, x, y, z, cap, c, face=face, font=font, align=align, valign=valign, maxw=maxw, shadow=shadow)

    def hull(self, pts, c, ink=True):
        return UE.hull(self, pts, c, ink=ink)


# ====================================================================== small-thing helpers
def bolt(k, x, z, yf, c, s=0.022, d=0.008, face=-1):
    """a hex bolt head on a -Y (face -1) or +Y (face +1) facing plane at y = yf"""
    _bolt(k, x, z, yf, c, s, d, face)


def _bolt(k, x, z, yf, c, s, d, face):
    k.push(x, yf, 0 if face < 0 else 180, z=z)
    k.cylr(0, EMB, 0, s / 2, d + EMB, c, seg=6, rot=(90, 0, 0), ink=False)
    k.pop()


def bolts_rect(k, x0, x1, z0, z1, yf, c, inset=0.04, s=0.022, face=-1):
    for x in (x0 + inset, x1 - inset):
        for z in (z0 + inset, z1 - inset):
            _bolt(k, x, z, yf, c, s, 0.008, face)


def handle(k, x, z, yf, w, c, face=-1, vertical=False, r=0.012, off=0.045):
    """a bar handle on two stand-offs, on a -Y (or +Y) facing plane"""
    s = -1 if face < 0 else 1
    if vertical:
        a, b = (x, yf + s * off, z - w / 2), (x, yf + s * off, z + w / 2)
        for zz in (z - w / 2 + 0.01, z + w / 2 - 0.01):
            k.tube([(x, yf - s * EMB, zz), (x, yf + s * off, zz)], r * 0.8, c, seg=6, ink=False)
    else:
        a, b = (x - w / 2, yf + s * off, z), (x + w / 2, yf + s * off, z)
        for xx in (x - w / 2 + 0.01, x + w / 2 - 0.01):
            k.tube([(xx, yf - s * EMB, z), (xx, yf + s * off, z)], r * 0.8, c, seg=6, ink=False)
    k.tube([a, b], r, c, seg=8, ink=False)


def hinge(k, x, z0, z1, yf, c, face=-1):
    """a barrel hinge (knuckle and two leaves) standing on a door face"""
    s = -1 if face < 0 else 1
    k.cylr(x, yf + s * 0.016, z0, 0.016, z1 - z0, c, seg=8, ink=False)
    ya, yb = sorted((yf - s * EMB, yf + s * 0.01))
    for xx in (x - 0.05, x + 0.012):
        k.bx(xx, xx + 0.038, ya, yb, z0 + 0.01, z1 - 0.01, c, ink=False)


def frame_bars(k, x0, x1, z0, z1, yf, t, d, c, ch=0.008, face=-1):
    """four chamfered bars round an opening on a -Y facing plane (window / picture / door frame with depth)"""
    s = -1 if face < 0 else 1
    ya, yb = sorted((yf - s * EMB, yf + s * d))
    k.rb(x0 - t, x1 + t, ya, yb, z1, z1 + t, c, ch=ch, ink=False)
    k.rb(x0 - t, x1 + t, ya, yb, z0 - t, z0, c, ch=ch, ink=False)
    k.rb(x0 - t, x0, ya, yb, z0 + 0.002, z1 - 0.002, c, ch=ch, ink=False)
    k.rb(x1, x1 + t, ya, yb, z0 + 0.002, z1 - 0.002, c, ch=ch, ink=False)


def _scale(pts, cx, cz, k_, dx=0.0, dz=0.0):
    return [(cx + (x - cx) * k_ + dx, cz + (z - cz) * k_ + dz) for x, z in pts]


def _ctr(pts):
    return sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)


def shape(k, pts, yf, fill, ink='ink', hi=None, sh=None, out=0.012, face=-1, layer=0):
    """one illustrated shape on a -Y (or +Y) facing plane: an ink outline (the shape grown by `out`) at the plane,
    the fill 3 mm in front, a highlight (upper-left, shrunk) and a shadow (lower-right) 3 mm in front of the fill.
    pts: [(x, z), ...] convex or simple polygon; layer moves the whole stack forward in 9 mm steps."""
    s = -1 if face < 0 else 1
    y = yf + s * (0.0 + layer * 0.009)
    cx, cz = _ctr(pts)
    rad = max(math.hypot(x - cx, z - cz) for x, z in pts) or 1.0
    g = (rad + out) / rad
    nrm = (0, s, 0)

    def P(pp, yy):
        return [(x, yy, z) for x, z in pp]
    if ink:
        k.poly(P(_scale(pts, cx, cz, g), y), ink, nrm)
    k.poly(P(pts, y + s * 0.003), fill, nrm)
    if hi:
        k.poly(P(_scale(pts, cx, cz, 0.42, -rad * 0.22, rad * 0.24), y + s * 0.006), hi, nrm)
    if sh:
        k.poly(P(_scale(pts, cx, cz, 0.5, rad * 0.24, -rad * 0.26), y + s * 0.006), sh, nrm)


def drawing(k, parts, yf, ink='ink', face=-1, out=0.012):
    """an illustration on a -Y (face -1) or +Y facing plane at yf, drawn in layers like a comic panel: one ink layer
    under everything (every part grown by its outline width), then each part's fill on its own 3 mm step in order
    (later parts in front), then the highlights and shadows on top. parts: [{'pts': [(x, z), ...] | 'polys':
    [[(x, z), ...], ...], 'c': fill, 'hi': colour, 'sh': colour, 'out': m, 'ink': False}, ...]"""
    s = -1 if face < 0 else 1
    nrm = (0, s, 0)
    inks = []
    for p in parts:
        if p.get('ink', True) is False:
            continue
        o = p.get('out', out)
        for pts in ([p['pts']] if 'pts' in p else p['polys']):
            cx, cz = _ctr(pts)
            rad = max(math.hypot(x - cx, z - cz) for x, z in pts) or 1.0
            inks.append([(x, yf, z) for x, z in _scale(pts, cx, cz, (rad + o) / rad)])
    if inks and ink:
        k.polys(inks, ink, nrm)
    n = len(parts)
    for i, p in enumerate(parts):
        y = yf + s * 0.003 * (i + 1)
        k.polys([[(x, y, z) for x, z in pts] for pts in ([p['pts']] if 'pts' in p else p['polys'])], p['c'], nrm)
    for i, p in enumerate(parts):
        y = yf + s * 0.003 * (n + 1 + i)
        if 'pts' not in p:
            continue
        cx, cz = _ctr(p['pts'])
        rad = max(math.hypot(x - cx, z - cz) for x, z in p['pts']) or 1.0
        if p.get('hi'):
            k.polys([[(x, y, z) for x, z in _scale(p['pts'], cx, cz, 0.42, -rad * 0.22, rad * 0.24)]], p['hi'], nrm)
        if p.get('sh'):
            k.polys([[(x, y, z) for x, z in _scale(p['pts'], cx, cz, 0.5, rad * 0.24, -rad * 0.26)]], p['sh'], nrm)
    return yf + s * 0.003 * (2 * n + 2)


def circle(cx, cz, r, n=14, sx=1.0, sz=1.0, a0=0.0, bump=0.0, nb=0):
    """points of a circle / ellipse; bump with nb lobes makes a scalloped edge (a scoop, a cloud, a bush)"""
    out = []
    for i in range(n):
        a = a0 + i / n * 2 * math.pi
        rr = r * (1 + (bump * math.cos(nb * a) if nb else 0.0))
        out.append((cx + math.cos(a) * rr * sx, cz + math.sin(a) * rr * sz))
    return out


def picture(k, x0, x1, z0, z1, yf, frame_c, mat_c, art, d=0.03, t=0.05, face=-1, glass=None):
    """a framed picture on a wall plane: a chamfered moulding with depth, a mat, then art(k, x0, x1, z0, z1, y) paints
    the illustration on the plane y (mat + 6 mm), facing the same way."""
    s = -1 if face < 0 else 1
    frame_bars(k, x0, x1, z0, z1, yf, t, d, frame_c, face=face)
    k.rb(x0 - 0.004, x1 + 0.004, *sorted((yf - s * EMB, yf + s * 0.006)), z0 - 0.004, z1 + 0.004, mat_c, ch=0.002, ink=False)
    art(k, x0, x1, z0, z1, yf + s * 0.009)


def sign_board(k, x0, x1, z0, z1, yf, bg, rim, word, txt, cap=None, font='display', face=-1, d=0.03, screws='steel', sub=None,
               sub_c=None, shadow='ink', maxw=None, deep=False):
    """a sign: a chamfered board with a contrasting rim, lettering, screws in the corners (and an optional second line)"""
    s = -1 if face < 0 else 1
    ya, yb = sorted((yf - s * EMB, yf + s * d))
    k.rb(x0, x1, ya, yb, z0, z1, rim, ch=0.008)
    yt = yf + s * d
    k.rb(x0 + 0.03, x1 - 0.03, *sorted((yt - s * 0.012, yt + s * 0.004)), z0 + 0.03, z1 - 0.03, bg, ch=0.004, ink=False)
    yl = yt + s * 0.012
    cap = cap or (z1 - z0) * (0.42 if sub else 0.58)
    zb = z0 + (z1 - z0) * (0.42 if sub else 0.22)
    k.text(word, cap, (x0 + x1) / 2, yl, zb, txt, face='y-' if s < 0 else 'y+', font=font, maxw=maxw or (x1 - x0) * 0.84, shadow=shadow, deep=deep)
    if sub:
        k.text(sub, cap * 0.42, (x0 + x1) / 2, yl, z0 + (z1 - z0) * 0.12, sub_c or txt, face='y-' if s < 0 else 'y+', font='cond',
               maxw=(x1 - x0) * 0.8, shadow=shadow)
    if screws:
        for xx in (x0 + 0.06, x1 - 0.06):
            for zz in (z0 + 0.06, z1 - 0.06):
                _bolt(k, xx, zz, yl - s * 0.004, screws, 0.02, 0.006, face)


# ====================================================================== props
def barrel(k, x, y, r, h, wood, hoop, lid=None, z=0.0, staves=14, lying=False, wood2=None):
    """a coopered barrel: bulged staves (ribbed lathe), two pairs of hoops, a sunk lid with its rim"""
    rot = (90, 0, 0) if lying else (0, 0, 0)
    wood2 = wood2 or wood
    prof = [(r * 0.86, 0.0), (r * 0.97, h * 0.18), (r, h * 0.5), (r * 0.97, h * 0.82), (r * 0.86, h)]
    k.lathe(prof, lambda i, j: wood2 if j % 2 else wood, seg=staves, x=x, y=y, z=z + (r if lying else 0), rot=rot, rib=(staves // 2, 0.02))
    for t in (0.1, 0.24, 0.76, 0.9):
        rr = r * (0.89 + 0.1 * math.sin(math.pi * t)) + 0.006
        k.lathe([(rr, h * t - 0.02), (rr + 0.006, h * t), (rr, h * t + 0.02)], hoop, seg=staves, x=x, y=y, z=z + (r if lying else 0), rot=rot,
                ink=False, caps=False)
    if not lying:
        k.cylr(x, y, z + h - 0.03, r * 0.8, 0.02, lid or wood, seg=staves, ink=False)


def drum(k, x, y, r, h, body, rim, z=0.0, label=None, bung=None):
    """a steel drum: two rolling hoops, top and bottom chimes, a label band, the bung"""
    k.lathe([(r * 0.97, 0.0), (r, 0.03), (r, h - 0.03), (r * 0.97, h), (r * 0.92, h), (r * 0.92, h - 0.012), (0, h - 0.012)],
            body, seg=16, x=x, y=y, z=z)
    for t in (0.33, 0.66):
        k.lathe([(r - 0.004, h * t - 0.025), (r + 0.012, h * t - 0.01), (r + 0.012, h * t + 0.01), (r - 0.004, h * t + 0.025)], rim, seg=16, x=x, y=y, z=z,
                ink=False, caps=False)
    if label:
        k.lathe([(r + 0.004, h * 0.42), (r + 0.004, h * 0.58)], label, seg=16, x=x, y=y, z=z, ink=False, caps=False)
    k.cylr(x + r * 0.5, y, z + h - 0.012, 0.035, 0.022, bung or rim, seg=8, ink=False)


def crate(k, x0, x1, y0, y1, z0, z1, wood, wood2, metal, planks=4, slats=True, stencil=None, sc=None):
    """a timber crate: a chamfered body, plank seams on every side, corner battens, a diagonal brace, corner irons"""
    k.rb(x0, x1, y0, y1, z0, z1, wood, ch=0.015)
    w, d, h = x1 - x0, y1 - y0, z1 - z0
    for i in range(1, planks):
        zz = z0 + h * i / planks
        for (ya, s) in ((y0, -1), (y1, 1)):
            k.bx(x0 + 0.02, x1 - 0.02, *sorted((ya - s * EMB, ya + s * 0.004)), zz - 0.006, zz + 0.006, wood2, ink=False)
        for (xa, s) in ((x0, -1), (x1, 1)):
            k.bx(*sorted((xa - s * EMB, xa + s * 0.004)), y0 + 0.02, y1 - 0.02, zz - 0.006, zz + 0.006, wood2, ink=False)
    bt = min(0.07, w * 0.12)
    for (ya, s) in ((y0, -1), (y1, 1)):
        for xa in (x0, x1 - bt):
            k.rb(xa, xa + bt, *sorted((ya - s * 0.006, ya + s * 0.022)), z0 + 0.01, z1 - 0.01, wood2, ch=0.006, ink=False)
        if slats:
            L = math.hypot(w - 2 * bt, h - 0.1)
            ang = math.degrees(math.atan2(h - 0.1, w - 2 * bt))
            k.rbr((x0 + x1) / 2, ya + s * 0.009, (z0 + z1) / 2, L, 0.016, bt * 0.8, wood2, rot=(0, -ang, 0),
                  ch=0.004, ink=False)
    for xa in (x0, x1):
        for za in (z0, z1):
            ir = bt * 0.7
            k.bx(xa - 0.006 if xa == x0 else xa - ir, xa + ir if xa == x0 else xa + 0.006, y0 - 0.006, y0 + ir,
                 za - 0.006 if za == z0 else za - ir, za + ir if za == z0 else za + 0.006, metal, ink=False)
    if stencil:
        k.text(stencil, min(h * 0.12, 0.08), (x0 + x1) / 2, y0 - 0.026, z0 + h * 0.4, sc or 'ink', font='cond', maxw=w * 0.7)


def sack(k, x, y, z, rx, ry, h, c, tie, rnd):
    """a filled sack: a pillowed belly (lathe, squashed), gathered neck, tie cord"""
    prof = [(0.0, 0.0), (0.7, 0.02), (0.95, 0.18), (1.0, 0.42), (0.85, 0.7), (0.45, 0.88), (0.22, 0.94), (0.0, 0.95)]
    k.lathe([(r * rx, zz * h) for r, zz in prof], c, seg=10, x=x, y=y, z=z, sy=ry / rx, a0=rnd.uniform(0, 1))
    k.lathe([(0.2 * rx, h * 0.9), (0.24 * rx, h * 0.93), (0.2 * rx, h * 0.96)], tie, seg=8, x=x, y=y, z=z, ink=False, caps=False)
    k.lathe([(0.16 * rx, h * 0.95), (0.26 * rx, h * 1.05), (0.12 * rx, h * 1.12), (0.0, h * 1.13)], c, seg=8, x=x, y=y, z=z)


def pot(k, x, y, z, r, h, body, band=None, rim=None, kind=0, seg=10):
    """a clay pot / olla / jar (kind 0 round olla, 1 tall jar, 2 bowl), a painted band and a rolled rim"""
    if kind == 0:
        prof = [(0.0, 0.0), (0.45, 0.0), (0.85, 0.2), (1.0, 0.48), (0.88, 0.74), (0.55, 0.88), (0.5, 0.94), (0.58, 1.0), (0.48, 1.0), (0.42, 0.9)]
    elif kind == 1:
        prof = [(0.0, 0.0), (0.5, 0.0), (0.8, 0.18), (0.9, 0.5), (0.8, 0.8), (0.5, 0.92), (0.56, 1.0), (0.46, 1.0), (0.42, 0.93)]
    else:
        prof = [(0.0, 0.0), (0.55, 0.0), (0.85, 0.35), (1.0, 0.85), (1.02, 1.0), (0.94, 1.0), (0.84, 0.6), (0.0, 0.62)]
    bands = None
    if band:
        bands = lambda i: band if i in ((2, 3) if kind < 2 else (2,)) else body
    k.lathe([(rr * r, zz * h) for rr, zz in prof], bands or body, seg=seg, x=x, y=y, z=z)
    if rim:
        top = prof[-3 if kind < 2 else -4]
        k.lathe([(top[0] * r + 0.004, top[1] * h - 0.012), (top[0] * r + 0.01, top[1] * h), (top[0] * r + 0.004, top[1] * h + 0.006)], rim,
                seg=seg, x=x, y=y, z=z, ink=False, caps=False)


def lamp_fixture(k, x, y, z, metal, glass, kind='cage', s=1.0):
    """a lamp head with its fixture (a cage lamp on a bracket, a lantern): never a lit blob on a stick"""
    if kind == 'cage':
        k.cylr(x, y, z + 0.16 * s, 0.07 * s, 0.05 * s, metal, seg=10, ch=0.006)
        k.lathe([(0.05 * s, 0.0), (0.07 * s, 0.04 * s), (0.065 * s, 0.13 * s), (0.04 * s, 0.16 * s)], glass, seg=10, x=x, y=y, z=z)
        for i in range(4):
            a = i / 4 * 2 * math.pi
            k.tube([(x + math.cos(a) * 0.072 * s, y + math.sin(a) * 0.072 * s, z + 0.01 * s),
                    (x + math.cos(a) * 0.076 * s, y + math.sin(a) * 0.076 * s, z + 0.15 * s)], 0.006 * s, metal, seg=4, ink=False)
        k.lathe([(0.074 * s, 0.07 * s), (0.08 * s, 0.075 * s), (0.074 * s, 0.08 * s)], metal, seg=10, x=x, y=y, z=z, ink=False, caps=False)
    else:   # lantern: base, glass chimney, cap and bail
        k.cylr(x, y, z, 0.07 * s, 0.04 * s, metal, seg=10, ch=0.008)
        k.lathe([(0.04 * s, 0.04 * s), (0.06 * s, 0.1 * s), (0.055 * s, 0.17 * s), (0.035 * s, 0.21 * s)], glass, seg=10, x=x, y=y, z=z)
        k.lathe([(0.06 * s, 0.2 * s), (0.065 * s, 0.215 * s), (0.02 * s, 0.26 * s), (0.0, 0.265 * s)], metal, seg=10, x=x, y=y, z=z)
        for sx in (-1, 1):
            k.tube([(x + sx * 0.07 * s, y, z + 0.03 * s), (x + sx * 0.075 * s, y, z + 0.22 * s)], 0.005 * s, metal, seg=4, ink=False)
        k.rope((x - 0.05 * s, y, z + 0.27 * s), (x + 0.05 * s, y, z + 0.27 * s), -0.05 * s, 0.005 * s, metal, n=5, seg=4)


def ladder(k, x, y, z0, z1, w, wood, rung=None, lean=0.0, rungs=None, r=0.035):
    """a pole ladder: two rails (rough round poles) with lashed rungs; lean tips the top toward +Y by `lean` m"""
    n = rungs or max(3, int((z1 - z0) / 0.32))
    for sx in (-1, 1):
        k.tube([(x + sx * w / 2, y, z0), (x + sx * w / 2 * 0.92, y + lean, z1)], r * (1.0 + 0.08 * sx), wood, seg=12)
    for i in range(1, n + 1):
        t = i / (n + 1)
        yy, zz = y + lean * t, z0 + (z1 - z0) * t
        ww = w / 2 * (1 - 0.08 * t)
        k.tube([(x - ww - 0.03, yy, zz), (x + ww + 0.03, yy, zz)], r * 0.7, rung or wood, seg=5, ink=False)


def plank_deck(k, x0, x1, y0, y1, z, t, cols, along='x', w=0.18, gap=0.012, rnd=None, ch=0.006):
    """a deck of separate planks (alternating colours, a little height jitter so no two tops share a plane)"""
    if along == 'x':
        n = max(1, int((y1 - y0) / w))
        pw = (y1 - y0) / n
        for i in range(n):
            dz = (rnd.uniform(-0.004, 0.004) if rnd else 0.0) + 0.0035 * (i % 3)
            k.rb(x0, x1, y0 + i * pw + gap / 2, y0 + (i + 1) * pw - gap / 2, z - t, z + dz, cols[i % len(cols)], ch=ch)
    else:
        n = max(1, int((x1 - x0) / w))
        pw = (x1 - x0) / n
        for i in range(n):
            dz = (rnd.uniform(-0.004, 0.004) if rnd else 0.0) + 0.0035 * (i % 3)
            k.rb(x0 + i * pw + gap / 2, x0 + (i + 1) * pw - gap / 2, y0, y1, z - t, z + dz, cols[i % len(cols)], ch=ch)


def strata(k, rnd, x0, x1, yf, z0, z1, cols, bands=None, out=0.05, face=-1, ledge='ledge'):
    """sedimentary bands on a cliff face (a -Y facing plane at yf): each band a faceted slab standing out a different
    amount, with a ragged top edge, so the face reads as layered rock (not one painted card)"""
    s = -1 if face < 0 else 1
    zz = z0
    i = 0
    bands = bands or []
    while zz < z1 - 0.05:
        hh = bands[i % len(bands)] if bands else rnd.uniform(0.5, 1.4)
        top = min(z1, zz + hh)
        o = out * rnd.uniform(0.2, 1.0)
        pts = []
        nseg = max(2, int((x1 - x0) / 0.35))
        for j in range(nseg + 1):
            xx = x0 + (x1 - x0) * j / nseg
            pts.append((xx, top - rnd.uniform(0.0, 0.08) * (0 if j in (0, nseg) else 1)))
        poly = [(x0, zz)] + pts + [(x1, zz)]
        # extrude the band outline along -Y (front) as a thin slab, back 3 mm into the face
        bm = k.m.bm
        P = k.m.parent
        a = [bm.verts.new(P @ Vector((px, yf - s * EMB, pz))) for px, pz in poly]
        b = [bm.verts.new(P @ Vector((px, yf + s * o, pz))) for px, pz in poly]
        n = len(poly)
        fs = [bm.faces.new((a[q], a[(q + 1) % n], b[(q + 1) % n], b[q])) for q in range(n)]
        fs.append(bm.faces.new(a))
        fs.append(bm.faces.new(list(reversed(b))))
        bmesh.ops.recalc_face_normals(bm, faces=fs)
        k._tag(fs, cols[i % len(cols)])
        k._mark(False)
        zz = top + 0.004
        i += 1


def leafy(k, rnd, c, r, cols, lobes=4, n=9, flat=0.75, ink=True):
    """a lobed foliage clump lit by facet (top / side / under)"""
    UE.clump(k, rnd, c, r, UE.leafcol(*cols), lobes=lobes, n=n, flat=flat, ink=ink)


def branchy_tree(k, rnd, x, y, h, r, cols, bark, limbs=4, lean=(0.0, 0.0), z0=0.0, tr=0.14, gnarl=0.25, bark2=None, dense=False, leaf_n=14):
    """a branching tree: a tapered, crooked trunk with a root flare, `limbs` limbs forking off it (each with a twig),
    a lobed clump at every limb end and one on top"""
    fx, fy, fz = x + lean[0], y + lean[1], z0 + h * 0.5
    mid = (x + lean[0] * 0.4 + rnd.uniform(-gnarl, gnarl) * 0.4, y + lean[1] * 0.4 + rnd.uniform(-gnarl, gnarl) * 0.4, z0 + h * 0.26)
    k.tube([(x, y, z0 - 0.05), mid, (fx, fy, fz)], tr, bark, seg=12 if dense else 7, r1=tr * 0.62)
    fl = []
    for i in range(24 if dense else 12):
        a = i / (24 if dense else 12) * 2 * math.pi + rnd.uniform(-0.1, 0.1)
        fl.append((x + math.cos(a) * tr * (2.2 if i % 2 else 1.7), y + math.sin(a) * tr * (2.2 if i % 2 else 1.7), z0 - 0.02))
        fl.append((x + math.cos(a + 0.2) * tr * 1.1, y + math.sin(a + 0.2) * tr * 1.1, z0 + tr * (2.4 if i % 3 else 1.6)))
    UE.hull(k, fl, lambda f: bark if f.normal.z > 0.3 else bark2 if bark2 else bark)
    ends = []
    a0 = rnd.uniform(0, 2 * math.pi)
    for i in range(limbs):
        a = a0 + (i + rnd.uniform(-0.2, 0.2)) / limbs * 2 * math.pi
        e = (fx + math.cos(a) * r * rnd.uniform(0.55, 0.75), fy + math.sin(a) * r * rnd.uniform(0.55, 0.75), fz + h * rnd.uniform(0.18, 0.34))
        el = ((fx + e[0]) / 2 + rnd.uniform(-0.2, 0.2), (fy + e[1]) / 2 + rnd.uniform(-0.2, 0.2), (fz + e[2]) / 2 + rnd.uniform(-0.1, 0.25))
        k.tube([(fx, fy, fz - 0.15), el, e], tr * 0.6, bark, seg=12 if dense else 5, r1=tr * 0.28)
        tw = (el[0] + rnd.uniform(-0.5, 0.5), el[1] + rnd.uniform(-0.5, 0.5), el[2] + rnd.uniform(0.4, 0.8))
        k.tube([el, tw], tr * 0.22, bark, seg=4, ink=False, r1=tr * 0.1)
        ends.append(e)
    if dense:      # a big crown: each limb end carries a cluster of smaller many-faceted leaf masses (never one ball)
        for e in ends:
            for j in range(3):
                a = rnd.uniform(0, 2 * math.pi)
                q = (e[0] + math.cos(a) * r * 0.3, e[1] + math.sin(a) * r * 0.3, e[2] + r * (0.05 + 0.12 * j))
                leafy(k, rnd, q, r * rnd.uniform(0.26, 0.32), cols, lobes=3, n=leaf_n)
        for j in range(4):
            a = j / 4 * 2 * math.pi + rnd.uniform(-0.3, 0.3)
            leafy(k, rnd, (fx + math.cos(a) * r * 0.25, fy + math.sin(a) * r * 0.25, fz + h * 0.42), r * 0.3, cols, lobes=3, n=leaf_n)
        return
    for e in ends:
        leafy(k, rnd, (e[0], e[1], e[2] + r * 0.15), r * rnd.uniform(0.42, 0.52), cols, lobes=3, n=9)
    leafy(k, rnd, (fx, fy, fz + h * 0.42), r * 0.5, cols, lobes=4, n=10)


# ====================================================================== rock surfaces
def relief_slab(k, xs, zs, d, yb, colfn, ink=True, top=True, yf=-0.5, sides=True):
    """a closed slab whose front (facing -Y) is a relief surface: the vertex at (x, z) stands d(x, z) metres in
    front of the plane y = yf; the back is the plane y = yb; the top is capped, the sides x = xs[0] / xs[-1] are
    closed, the bottom is open (it stands on the ground). colfn(xm, zm) -> palette name per front quad. Modules that
    share the same d() along their edge x columns join without a step."""
    bm = k.m.bm
    P = k.m.parent
    F = [[bm.verts.new(P @ Vector((x, yf - d(x, z), z))) for x in xs] for z in zs]
    groups = {}

    def add(col, f):
        groups.setdefault(col, []).append(f)
    for j in range(len(zs) - 1):
        zm = (zs[j] + zs[j + 1]) / 2
        for i in range(len(xs) - 1):
            xm = (xs[i] + xs[i + 1]) / 2
            add(colfn(xm, zm), bm.faces.new((F[j][i], F[j][i + 1], F[j + 1][i + 1], F[j + 1][i])))
    zt = zs[-1]
    if top:
        B = [bm.verts.new(P @ Vector((x, yb, zt))) for x in xs]
        for i in range(len(xs) - 1):
            add(colfn((xs[i] + xs[i + 1]) / 2, zt + 1.0), bm.faces.new((F[-1][i], F[-1][i + 1], B[i + 1], B[i])))
    if sides:
        for side, ii in ((0, 0), (1, len(xs) - 1)):
            x = xs[ii]
            back = [bm.verts.new(P @ Vector((x, yb, z))) for z in zs]
            for j in range(len(zs) - 1):
                add(colfn(x, (zs[j] + zs[j + 1]) / 2), bm.faces.new((F[j][ii], F[j + 1][ii], back[j + 1], back[j])))
    allf = [f for fl in groups.values() for f in fl]
    bmesh.ops.recalc_face_normals(bm, faces=allf)
    # recalc can flip an open shell inward: make the front face toward -Y
    fr = allf[0]
    fr.normal_update()
    if (P.to_3x3() @ Vector((0, -1, 0))).dot(fr.normal) < 0:
        for f in allf:
            f.normal_flip()
    k.m.nshape += 1
    for col, fl in groups.items():
        ci = k.pal.index(col)
        for f in fl:
            f[k.m.shape] = k.m.nshape
            f.material_index = ci
    k._mark(ink)
    return allf


def loft_rings(k, rings, colfn, ink=True, cap_top=True, cap_bottom=False, by_col=False):
    """a solid lofted through stacked closed rings [(z, [(x, y), ...]), ...] (same point count, counter-clockwise),
    colfn(zm) -> palette name per band (strata), the top capped flat (a walkable plateau keeps its height)"""
    bm = k.m.bm
    P = k.m.parent
    R = [[bm.verts.new(P @ Vector((x, y, z))) for (x, y) in pts] for z, pts in rings]
    n = len(rings[0][1])
    groups = {}
    two = by_col
    for j in range(len(R) - 1):
        zm = (rings[j][0] + rings[j + 1][0]) / 2
        col = colfn(zm) if not two else None
        for i in range(n):
            groups.setdefault(col if not two else colfn(zm, i), []).append(bm.faces.new((R[j][i], R[j][(i + 1) % n], R[j + 1][(i + 1) % n], R[j + 1][i])))
    if cap_top:
        groups.setdefault(colfn(rings[-1][0] + 100.0) if not two else colfn(rings[-1][0] + 100.0, -1), []).append(bm.faces.new(R[-1]))
    if cap_bottom:
        groups.setdefault(colfn(rings[0][0]) if not two else colfn(rings[0][0], -1), []).append(bm.faces.new(list(reversed(R[0]))))
    allf = [f for fl in groups.values() for f in fl]
    bmesh.ops.recalc_face_normals(bm, faces=allf)
    k.m.nshape += 1
    for col, fl in groups.items():
        ci = k.pal.index(col)
        for f in fl:
            f[k.m.shape] = k.m.nshape
            f.material_index = ci
    k._mark(ink)
    return allf


def sweep_rings(k, path, radius, colfn, n=8, rnd=None, jit=0.12, ink=True, sy=1.0, caps=True):
    """a rock limb swept along path [(x, y, z), ...] with jittered cross-section rings of radius(t) (an arch span,
    a hoodoo neck); colfn(z) -> palette name by height (strata)"""
    bm = k.m.bm
    P = k.m.parent
    pts = [Vector(p) for p in path]
    rings = []
    for i, p in enumerate(pts):
        t = i / (len(pts) - 1)
        tg = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        side = Vector((0, 1, 0)) if abs(tg.y) < 0.9 else Vector((1, 0, 0))
        side = (side - tg * side.dot(tg)).normalized()
        up = tg.cross(side)
        r = radius(t)
        ring = []
        for j in range(n):
            a = j / n * 2 * math.pi
            kk = 1.0 + (rnd.uniform(-jit, jit) if rnd else 0.0)
            q = p + side * (math.cos(a) * r * kk * sy) + up * (math.sin(a) * r * kk)
            ring.append(bm.verts.new(P @ q))
        rings.append(ring)
    groups = {}
    for i in range(len(rings) - 1):
        for j in range(n):
            a, b = rings[i][j], rings[i][(j + 1) % n]
            c, d = rings[i + 1][(j + 1) % n], rings[i + 1][j]
            zc = (a.co.z + b.co.z + c.co.z + d.co.z) / 4
            groups.setdefault(colfn(zc), []).append(bm.faces.new((a, b, c, d)))
    if caps:
        for ring in (rings[0], rings[-1]):
            groups.setdefault(colfn(sum(v.co.z for v in ring) / n), []).append(bm.faces.new(ring))
    allf = [f for fl in groups.values() for f in fl]
    bmesh.ops.recalc_face_normals(bm, faces=allf)
    k.m.nshape += 1
    for col, fl in groups.items():
        ci = k.pal.index(col)
        for f in fl:
            f[k.m.shape] = k.m.nshape
            f.material_index = ci
    k._mark(ink)
    return allf


def rock(k, rnd, c, rx, ry, h, cols, n=10, top=5, ink=True, waist=(0.35, 0.65)):
    """a faceted rock lit by facet: cols = (top, side, under) or one name (side = it, top = it); a base ring of n
    points, a waist ring and a cap of `top` points (>= 24 corners, so it reads as a cut stone, not a lump)"""
    if isinstance(cols, str):
        cols = (cols, cols, cols)
    dims = (2 * rx, 2 * ry, h)
    big = max(rx, ry) > 0.3 and max(dims) / min(dims) < 1.7
    if big:
        n, top = 14, 8         # a big chunky block: three rings of facets, it never reads as a lump
    pts = []
    a0 = rnd.uniform(0, 2 * math.pi)
    for i in range(n):
        a = a0 + i / n * 2 * math.pi + rnd.uniform(-0.15, 0.15)
        s = rnd.uniform(0.82, 1.0)
        pts.append((c[0] + math.cos(a) * rx * s, c[1] + math.sin(a) * ry * s, c[2]))
        s2 = rnd.uniform(0.86, 1.06)
        pts.append((c[0] + math.cos(a + 0.3) * rx * s2, c[1] + math.sin(a + 0.3) * ry * s2, c[2] + h * rnd.uniform(*waist)))
        if big:
            s3 = rnd.uniform(0.7, 0.86)
            pts.append((c[0] + math.cos(a + 0.15) * rx * s3, c[1] + math.sin(a + 0.15) * ry * s3, c[2] + h * rnd.uniform(0.7, 0.82)))
    for i in range(top):
        a = a0 + i / top * 2 * math.pi + rnd.uniform(-0.3, 0.3)
        r = rnd.uniform(0.3, 0.62)
        pts.append((c[0] + math.cos(a) * rx * r, c[1] + math.sin(a) * ry * r, c[2] + h * rnd.uniform(0.82, 1.0)))

    def fc(f):
        nz = f.normal.z
        return cols[0] if nz > 0.55 else (cols[2] if nz < -0.3 else cols[1])
    return UE.hull(k, pts, fc, ink=ink)


def loft_x(k, stations, c, ink=True, caps=True, skip=()):
    """a closed solid lofted along X through profiles stations [(x, [(y, z), ...]), ...] (same point count);
    c: a name or fn(i_station, j_point) -> name"""
    bm = k.m.bm
    P = k.m.parent
    R = [[bm.verts.new(P @ Vector((x, y, z))) for (y, z) in prof] for x, prof in stations]
    n = len(stations[0][1])
    groups = {}
    for i in range(len(R) - 1):
        for j in range(n):
            if j in skip:
                continue
            col = c(i, j) if callable(c) else c
            groups.setdefault(col, []).append(bm.faces.new((R[i][j], R[i][(j + 1) % n], R[i + 1][(j + 1) % n], R[i + 1][j])))
    if caps:
        for ring, i in ((R[0], 0), (R[-1], len(R) - 2)):
            col = c(i, -1) if callable(c) else c
            groups.setdefault(col, []).append(bm.faces.new(ring))
    allf = [f for fl in groups.values() for f in fl]
    bmesh.ops.recalc_face_normals(bm, faces=allf)
    k.m.nshape += 1
    for col, fl in groups.items():
        ci = k.pal.index(col)
        for f in fl:
            f[k.m.shape] = k.m.nshape
            f.material_index = ci
    k._mark(ink)
    return allf


def rounded(y0, y1, z0, z1, r, n=2):
    """a rounded-rectangle profile [(y, z), ...] (n points per corner arc), counter-clockwise from the bottom"""
    r = min(r, (y1 - y0) / 2 - 1e-4, (z1 - z0) / 2 - 1e-4)
    pts = []
    for (cy, cz, a0) in ((y1 - r, z0 + r, -90), (y1 - r, z1 - r, 0), (y0 + r, z1 - r, 90), (y0 + r, z0 + r, 180)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cy + math.cos(a) * r, cz + math.sin(a) * r))
    return pts


def panel(k, x0, x1, z0, z1, yf, c, t=0.006, face=-1, ink=False):
    """a thin chamfered plate standing on a -Y (or +Y) facing plane (a painted area that must not read as a card)"""
    s = -1 if face < 0 else 1
    k.rb(x0, x1, *sorted((yf - s * 0.002, yf + s * t)), z0, z1, c, ch=0.0025, seg=1, ink=ink)


def slab_poly(k, pts, yf, c, t=0.005, face=-1, ink=False, embed=0.002):
    """a polygon outline [(x, z), ...] on a -Y (face -1) or +Y facing plane at yf, as a thin slab t thick standing
    out of the plane (an inlay, a patch of varnish, a cut-out board): a solid, never a painted card"""
    s = -1 if face < 0 else 1
    ya, yb = sorted((yf - s * embed, yf + s * t))
    old = k.m.parent
    k.m.parent = old @ mat_trs((0, 0, 0), (90, 0, 0))
    k.plate([(x, z) for x, z in pts], -yb, -ya, c, ink=ink)
    k.m.parent = old


def side_poly(k, pts, y0, y1, c, ink=True):
    """a side outline [(x, z), ...] extruded across y0 .. y1 (a stair flank, a gable, a bracket)"""
    old = k.m.parent
    k.m.parent = old @ mat_trs((0, 0, 0), (90, 0, 0))
    k.plate([(x, z) for x, z in pts], -y1, -y0, c, ink=ink)
    k.m.parent = old


def log(k, a, b, r, bark, end, ink=True, seg=12):
    """a sawn log from a to b: bark with a slight taper and a swell, pale cut ends (rings of the end colour)"""
    a, b = Vector(a), Vector(b)
    d = b - a
    L = d.length
    tilt = math.degrees(math.atan2(math.hypot(d.x, d.y), d.z))
    az = math.degrees(math.atan2(d.y, d.x))
    old = k.m.parent
    k.m.parent = old @ Matrix.Translation(a) @ Matrix.Rotation(math.radians(az), 4, 'Z') @ Matrix.Rotation(math.radians(tilt), 4, 'Y')
    k.lathe([(r * 0.9, 0.0), (r * 0.97, 0.012), (r, 0.03), (r * 1.02, L * 0.45), (r * 0.94, L - 0.03), (r * 0.9, L - 0.012), (r * 0.84, L)],
            lambda i: end if i in (0, 5) else bark, seg=seg, ink=ink)
    k.m.parent = old


def book(k, x0, x1, y0, y1, z0, z1, cover, pages, band=None, ink=True):
    """a closed book lying flat, its spine on the -X side: two cover boards, the spine, the page block showing on the
    three other edges (inset under the boards), optional title bands on the spine"""
    t = min(0.04, (z1 - z0) * 0.18)
    k.rb(x0, x1, y0, y1, z0, z0 + t, cover, ch=t * 0.4, seg=1, ink=ink)
    k.rb(x0, x1, y0, y1, z1 - t, z1, cover, ch=t * 0.4, seg=1, ink=ink)
    k.rb(x0 - 0.004, x0 + t * 1.6, y0 + 0.004, y1 - 0.004, z0 + t * 0.5, z1 - t * 0.5, cover, ch=t * 0.5, seg=1, ink=False)
    k.rb(x0 + t * 1.2, x1 - 0.025, y0 + 0.025, y1 - 0.025, z0 + t - 0.004, z1 - t + 0.004, pages, ch=0.006, seg=1, ink=False)
    if band:
        for zb in (z0 + (z1 - z0) * 0.32, z0 + (z1 - z0) * 0.68):
            k.rb(x0 - 0.009, x0 + t, y0 + 0.06, y1 - 0.06, zb - 0.018, zb + 0.018, band, ch=0.003, seg=1, ink=False)


# ====================================================================== open-world edges (docs/NEW-MAP-BRIEF.md,
# "World, composition and light"): natural boundary modules for the zone ring instead of a wall of boards. The ring
# cells keep their collision up to theme.wall.height (keep it low, 1-1.5 m: the module must fill its cell up to that
# height) and zones.js adds movement-only bounds above, so the player can look out over the edge at the land beyond.
def edge_profile(face, ledge, top, depth=14.0, lip=0.35, back=-0.6):
    """a stepped bank profile [(y, z), ...] (12 points, same count for every call, so modules with different heights
    loft into one another): a near face `face` m high standing at the module's face (y = -0.5), an overhanging lip, a
    ledge rising to `ledge` m, the slope climbing outward to `top` m at about 0.55 * depth, and the back falling away
    below the ground at y = depth (the code-built terrain of IB.Horizon takes over there)"""
    f = max(face, 0.4)
    return [(-0.56, back), (-0.55, f * 0.35), (-0.5 + 0.06, f * 0.7), (-0.5 - 0.02, f), (-0.5 + lip, f + 0.12),
            (0.6, max(f + 0.2, ledge * 0.92)), (1.6, ledge), (depth * 0.3, ledge + (top - ledge) * 0.55),
            (depth * 0.55, top), (depth * 0.75, top * 0.9), (depth, top * 0.35), (depth + 1.0, back)]


def edge_bank(k, x0, x1, prof_a, prof_b, colfn, rnd, n=6, jit=(0.10, 0.12), keep=(0, 1, 11), ink=True, both=False, quad=False, skew=0.0, inset=0.003):
    """an edge module's body: a solid lofted along X from profile prof_a (at x0) to prof_b (at x1) through n - 1
    jittered inner stations (y jitter jit[0] scaled by height, z jitter jit[1] * height; the points listed in `keep`
    stay put, the near face points 1-3 keep their y, the end stations are exact, so modules whose shared edge uses the same profile join without a seam);
    colfn(xm, ym, zm, nz) -> palette name per face (nz: the face normal's up component), e.g. strata warped by noise.
    Closed at both ends (a run end shows rock, not a hole). Use ink=False on modules laid in long runs: each module's
    outline shell would draw a dark line at every seam."""
    import bmesh as _bm
    bm = k.m.bm
    P = k.m.parent
    npt = len(prof_a)
    st = []
    for i in range(n + 1):
        t = i / n
        x = x0 + (x1 - x0) * t
        prof = []
        for j in range(npt):
            y = prof_a[j][0] + (prof_b[j][0] - prof_a[j][0]) * t
            z = prof_a[j][1] + (prof_b[j][1] - prof_a[j][1]) * t
            if 0 < i < n and j not in keep:
                w = math.sin(math.pi * t)
                if j >= 4:     # the near face (points 1-3) stays in its cell: the ring's collision box matches it
                    y += rnd.uniform(-1, 1) * jit[0] * (0.5 + min(abs(z), 6.0) * 0.25) * w
                z += rnd.uniform(-0.6, 1.0) * jit[1] * max(0.3, abs(z)) * 0.25 * w
            prof.append((y, z))
        if 0 < i < n:
            x += rnd.uniform(-0.25, 0.25) * (x1 - x0) / n
        if i == n:
            x -= (inset if both else 0.003) * (1 if x1 > x0 else -1)   # the +X end 3 mm short: a module turned to face this one (the next zone's
            #                                        bank across a trail) never puts its end cap in this one's plane
        if i == 0 and both:
            x += inset * (1 if x1 > x0 else -1)   # both=True: the -X end too (rings with notches, where modules facing
            #                                        all four ways meet on one grid line)
        st.append((x, prof))
    # skew (m per m of depth): the end caps lean inward with depth, so two modules of one run stacked a few rows apart
    # (a ring with notches) never put their caps in one plane, and neighbours never overlap behind the face
    R = [[bm.verts.new(P @ Vector((x - (skew * max(0.0, y + 0.5) * (1 if i == n else -1) if i in (0, n) else 0.0), y, z))) for (y, z) in prof]
         for i, (x, prof) in enumerate(st)]
    groups = {}
    pair = {}      # quad=True: both triangles of a loft quad take the quad's colour (strata bands stay horizontal
    #                instead of splitting every face along its diagonal into a sawtooth)
    for i in range(n):
        for j in range(npt - 1):
            q = (R[i][j], R[i][j + 1], R[i + 1][j + 1], R[i + 1][j])
            tris = [bm.faces.new(tri) for tri in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))]
            groups.setdefault(None, []).extend(tris)
            if quad:
                pair[tris[0]] = q
                pair[tris[1]] = q
    for ring in (R[0], R[-1]):
        groups.setdefault(None, []).append(bm.faces.new(ring))
    allf = groups.pop(None)
    _bm.ops.recalc_face_normals(bm, faces=allf)
    top = max(allf, key=lambda f: f.calc_center_median().z)     # an open shell can come out inside out
    top.normal_update()
    if top.normal.z < 0:
        for f in allf:
            f.normal_flip()
    Pi = P.inverted()
    for f in allf:
        f.normal_update()
        q = pair.get(f)
        c = Pi @ (sum((v.co for v in q), Vector((0, 0, 0))) / 4 if q else f.calc_center_median())
        nz = (Pi.to_3x3() @ f.normal).normalized().z
        groups.setdefault(colfn(c.x, c.y, c.z, nz), []).append(f)
    k.m.nshape += 1
    for col, fl in groups.items():
        ci = k.pal.index(col)
        for f in fl:
            f[k.m.shape] = k.m.nshape
            f.material_index = ci
    k._mark(ink)
    return allf


class Strata:
    """believable sedimentary strata for rock faces: bands of uneven thickness whose boundaries wander with a smooth
    noise (and dip a little), occasional lenses of a third colour, desert varnish below ledges; call
    s(x, y, z, nz) -> palette name. bands = [(thickness m, name), ...] repeated upward; tops = name for up-facing faces."""

    def __init__(self, seed, bands, tops=None, warp=0.35, dip=(0.02, -0.015), varnish=None, lens=None):
        self.r = random.Random(seed)
        self.bands = bands
        self.tops = tops
        self.warp = warp
        self.dip = dip
        self.varnish = varnish
        self.lens = lens
        self.ph = [self.r.uniform(0, 6.28) for _ in range(6)]
        edges, z = [], -1.0
        i = 0
        while z < 60.0:
            th, nm = bands[i % len(bands)]
            th *= self.r.uniform(0.7, 1.35)
            edges.append((z, nm))
            z += th
            i += 1
        self.edges = edges

    def _w(self, x, y):
        p = self.ph
        return self.warp * (0.6 * math.sin(x * 0.53 + p[0]) * math.cos(y * 0.41 + p[1]) + 0.4 * math.sin(x * 1.37 + y * 0.9 + p[2]))

    def __call__(self, x, y, z, nz=0.0):
        if self.tops and nz > 0.72:
            return self.tops
        zz = z + self._w(x, y) + self.dip[0] * x + self.dip[1] * y
        nm = self.edges[0][1]
        for z0, n2 in self.edges:
            if zz >= z0:
                nm = n2
            else:
                break
        if self.lens and math.sin(x * 0.8 + self.ph[3]) * math.sin(zz * 1.7 + self.ph[4]) > 0.86:
            return self.lens
        if self.varnish and nz < 0.2 and math.sin(x * 2.3 + self.ph[5]) > 0.55 and (zz % 1.9) < 0.75:
            return self.varnish
        return nm


def edge_corner(k, prof, colfn, rnd, n=4, pivot=(0.5, -0.5), ink=True):
    """the outer corner of a ring of edge modules: profile `prof` (the level both runs share at the corner) swept a
    quarter turn round the inner corner point `pivot` (the cell's corner toward the play area), from the run along
    +Y (the module's own north run, its face at y = -0.5) to the run along -X. Inner stations jitter like edge_bank."""
    import bmesh as _bm
    bm = k.m.bm
    P = k.m.parent
    px, py = pivot
    R = []
    for i in range(n + 1):
        phi = math.pi / 2 * i / n
        ring = []
        for j, (y, z) in enumerate(prof):
            rho = y + 0.5
            if 0 < i < n and j >= 4 and j < len(prof) - 1:
                rho *= 1.0 + rnd.uniform(-0.08, 0.12)
                z *= 1.0 + rnd.uniform(-0.05, 0.12)
            ring.append(bm.verts.new(P @ Vector((px - rho * math.sin(phi) - 0.0, py + rho * math.cos(phi), z))))
        R.append(ring)
    groups = {}
    npt = len(prof)
    for i in range(n):
        for j in range(npt - 1):
            q = (R[i][j], R[i][j + 1], R[i + 1][j + 1], R[i + 1][j])
            for tri in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                if len({v.index if v.index >= 0 else id(v) for v in tri}) < 3:
                    continue
                try:
                    groups.setdefault(None, []).append(bm.faces.new(tri))
                except ValueError:
                    continue
    allf = groups.pop(None)
    _bm.ops.recalc_face_normals(bm, faces=allf)
    top = max(allf, key=lambda f: f.calc_center_median().z)     # an open shell can come out inside out
    top.normal_update()
    if top.normal.z < 0:
        for f in allf:
            f.normal_flip()
    Pi = P.inverted()
    for f in allf:
        f.normal_update()
        c = Pi @ f.calc_center_median()
        nz = (Pi.to_3x3() @ f.normal).normalized().z
        groups.setdefault(colfn(c.x, c.y, c.z, nz), []).append(f)
    k.m.nshape += 1
    for col, fl in groups.items():
        ci = k.pal.index(col)
        for f in fl:
            f[k.m.shape] = k.m.nshape
            f.material_index = ci
    k._mark(ink)
    return allf
