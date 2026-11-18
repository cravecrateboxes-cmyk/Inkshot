"""INKBOLT helpers shared by the map 54-57 kits: kit-garage (gw_*.py), kit-lecturehall (lt_*.py), kit-railyard
(ry_*.py) and kit-derelictlab (dl_*.py). Not an asset family itself (no fam_ prefix).

Conventions are those of kit-toyfactory (tf_base.py): 1 cell = 1 m, a piece's origin is the centre of its cell /
footprint at floor level, Blender -Y = game +Z = the piece's front, Z up. Models are fam_kit_smallcity.PM (per-shape
outline modes: 'full', 'noside', 'noend', 'none'); painted detail is flat with no outline shell and stands >= 3 mm
proud of what it sits on (ib_lib z-fight check). Every drawing helper of the upgrade pass (upgrade_shapes_h / _i /
_k: chamfered boxes, tubes, bands, drums, tyres, Art illustrations, frames) draws into a PM model through K(m).

`at(m, x, y, z, deg, s=...)` models a sub-assembly in a moved, turned and scaled frame. The giant garage models its
props at real size inside `with at(m, ..., s=6)`: every helper's millimetre offsets scale with it, so nothing
z-fights and the proportions stay true.
"""
import math
import random  # noqa: F401

import bpy  # noqa: F401
import bmesh  # noqa: F401
from mathutils import Matrix, Vector

from ib_lib import *  # noqa: F401,F403
import ib_lib
import ib_text
from fam_kit_smallcity import PM, post_hull
from parking_base import fq, bq, uq, dq, lq, rq, poly, disc, cb  # noqa: F401
import upgrade_shapes_h as UH
import upgrade_shapes_k as UK
import upgrade_shapes_i as UI  # noqa: F401

HT = 0.02


# ---------------------------------------------------------------- the family
class Fam:
    """palette registration, piece naming, triangle tally, make / make_glow for one kit family"""

    def __init__(self, fam, pfx, palette, glb=None):
        self.FAM, self.PFX = fam, pfx
        ib_lib.GLB[fam] = glb or 'fps-%s.glb' % fam
        ib_lib.CFG[fam] = (0.02, 0.02)
        ib_lib.PALETTES[fam] = BASE + palette
        assert len(ib_lib.PALETTES[fam]) <= 64, (fam, len(ib_lib.PALETTES[fam]))
        names = [n for n, _ in ib_lib.PALETTES[fam]]
        assert len(set(names)) == len(names), (fam, 'duplicate palette names')
        self.TRIS = {}

    def new(self, pal):
        return PM(pal)

    def make(self, name, m, ao, bevel=0.0, cols=None, hull=HT):
        """build the piece; cols: [cb(...)] boxes (centre, half sizes, walk) -> <Piece>_COL<n> / _WCOL<n> empties"""
        full = self.PFX + name
        obj = build_object(full, m, bevel, hull, ao=ao)
        post_hull(obj, m.hmode)
        self.TRIS[full] = sum(len(p.vertices) - 2 for p in obj.data.polygons)
        for i, col in enumerate(cols or []):
            c, hlf = col[0], col[1]
            walk = len(col) > 2 and col[2]
            e = bpy.data.objects.new('%s_%sCOL%d' % (full, 'W' if walk else '', i), None)
            e.empty_display_type = 'CUBE'
            e.empty_display_size = 1.0
            bpy.context.scene.collection.objects.link(e)
            e.parent = obj
            e.location = c
            e.scale = hlf
        return obj

    def make_glow(self, name, m):
        """a glow companion: no outline shell (drawn unlit by the engine, theme.glow)"""
        full = self.PFX + name
        obj = build_object(full, m, 0.0, 0.0, ao=False)
        strip_hull(obj)
        self.TRIS[full] = sum(len(p.vertices) - 2 for p in obj.data.polygons)
        return obj

    def report(self):
        T = self.TRIS
        print('%s: %d pieces, %d triangles' % (self.FAM, len(T), sum(T.values())))
        for n in sorted(T, key=lambda k: -T[k])[:40]:
            print('  %-44s %6d' % (n, T[n]))


# ---------------------------------------------------------------- frames
class at:
    """with at(m, x, y, z, deg, rx, ry, s): a sub-assembly in a moved / turned / scaled frame (degrees; Z, then X, then Y)"""

    def __init__(self, m, x=0.0, y=0.0, z=0.0, deg=0.0, rx=0.0, ry=0.0, s=1.0, sx=None):
        sxx = s if sx is None else sx
        self.m, self.T = m, (Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(deg), 4, 'Z')
                             @ Matrix.Rotation(math.radians(rx), 4, 'X') @ Matrix.Rotation(math.radians(ry), 4, 'Y')
                             @ Matrix.Diagonal(Vector((sxx, s, s, 1.0))))

    def __enter__(self):
        self.old = self.m.parent
        self.m.parent = self.old @ self.T
        return self.m

    def __exit__(self, *a):
        self.m.parent = self.old


def K(m):
    """the kit_base.Kit interface (bx / cyl / sph / beam / poly / hullp / push / pop, ink=) over a PM model"""
    return UH.PMK(m)


# ---------------------------------------------------------------- lettering
def txt(m, word, cap, x, y, z, c, face='y-', font='display', maxw=None, align='c', valign='b', shadow=None, clip=None):
    """lettering on an axis plane (face 'y-' front, 'y+' back, 'x-', 'x+', 'up', 'upr'); returns the width"""
    return ib_text.draw(m, word, x, y, z, cap, c, face=face, font=font, maxw=maxw, align=align, valign=valign,
                        shadow=shadow, clip=clip)


# ---------------------------------------------------------------- shapes
def cbox(m, x0, x1, y0, y1, z0, z1, c, ch=0.02, ink=True, top=True):
    """a chamfered box (a hull of 24 points)"""
    return UH.cbox(K(m), x0, x1, y0, y1, z0, z1, c, ch=ch, ink=ink, top=top)


def ccyl(m, x, y, z0, r, h, c, ch=0.02, seg=12, ink=True, axis='z', r_top=None):
    return UH.ccyl(K(m), x, y, z0, r, h, c, ch=ch, seg=seg, ink=ink, axis=axis, r_top=r_top)


def band(m, x, y, z0, r_in, r_out, h, c, seg=12, ink=False, axis='z'):
    return UH.band(K(m), x, y, z0, r_in, r_out, h, c, seg=seg, ink=ink, axis=axis)


def tube(m, pts, r, c, seg=6, ink=True, caps=True):
    """a round tube along a polyline"""
    return UH.tube_path(K(m), pts, r, c, seg=seg, ink=ink, caps=caps)


def pipe(m, a, b, r, c, seg=8, hull='full', caps=True):
    """a straight round pipe from point a to point b"""
    a, b = Vector(a), Vector(b)
    d = b - a
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    old = m.parent
    m.parent = old @ Matrix.Translation(a) @ q.to_matrix().to_4x4()
    m.cy((0, 0, 0), r, r, d.length, c, seg=seg, caps=caps, hull=hull)
    m.parent = old


def hullp(m, pts, c, ink=True):
    return K(m).hullp(pts, c, ink=ink)


def soft_hull(m, pts, c, ink=True, bulge=0.06, near=0.7):
    """a hull rounded off: every pair of points closer than `near` x the set's size gets a midpoint pushed out from
    the centre by `bulge` x their distance, so a few-point body (a hood, a tub, a cab) becomes a softly faceted solid"""
    P = [Vector(p) for p in pts]
    cen = sum(P, Vector((0, 0, 0))) / len(P)
    size = max((a - b).length for a in P for b in P) or 1.0
    extra = []
    for i in range(len(P)):
        for j in range(i + 1, len(P)):
            d = (P[i] - P[j]).length
            if 1e-6 < d < near * size:
                mid = (P[i] + P[j]) / 2
                out = mid - cen
                if out.length > 1e-6:
                    extra.append(tuple(mid + out.normalized() * bulge * d))
    return K(m).hullp(list(pts) + extra, c, ink=ink)


def wedge(m, x0, x1, prof, c, hull='full'):
    """a profile [(y, z), ...] extruded along X (one colour)"""
    return m.prism(prof, x0, x1, [c], hull=hull)


def bxc(m, x0, x1, y0, y1, z0, z1, c, clip=None, hull='none', cull=''):
    """an axis-aligned box cut to the x range clip=(a, b) (a picture or a door over several wall modules); nothing if
    it falls outside"""
    if clip:
        x0, x1 = max(x0, clip[0]), min(x1, clip[1])
        if x1 - x0 < 0.002:
            return None
    return m.bx(x0, x1, y0, y1, z0, z1, c, hull=hull, cull=cull)


def fqc(m, x0, x1, y, z0, z1, c, clip=None):
    """a flat painted quad on the -Y plane y, cut to the clip range"""
    if clip:
        x0, x1 = max(x0, clip[0]), min(x1, clip[1])
        if x1 - x0 < 0.002:
            return None
    return fq(m, x0, x1, y, z0, z1, c)


def polyc(m, pts, c, normal, clip=None):
    """a flat polygon [(x, y, z)] on a -Y / +Y plane cut to the x range clip"""
    if clip:
        P2 = [(p[0], p[2]) for p in pts]
        P2 = UK.clip_half(P2, 1, 0, clip[0])
        P2 = P2 and UK.clip_half(P2, -1, 0, -clip[1])
        if not P2 or abs(UK.area(P2)) < 1e-6:
            return None
        y = pts[0][1]
        pts = [(x, y, z) for (x, z) in P2]
    return poly(m, pts, c, normal)


def bolts(m, pts, y, c, s=0.03, d=0.012, face=-1):
    """hex-ish bolt heads (short 6-sided cylinders) on a -Y (face -1) / +Y plane y"""
    for (x, z) in pts:
        y0 = y - 0.003 if face < 0 else y + 0.003
        m.cy((x, y0, z), s / 2, s / 2 * 0.9, d + 0.003, c, seg=6, rot=(90 if face < 0 else -90, 0, 0), hull='none')


def rivets(m, x0, x1, z, y, c, every=0.12, s=0.018, face=-1):
    n = max(2, int(round((x1 - x0) / every)))
    bolts(m, [(x0 + (x1 - x0) * (i + 0.5) / n, z) for i in range(n)], y, c, s=s, d=0.006, face=face)


def chain(m, a, b, c, link=0.05, t=0.008):
    """a hanging chain of alternating links from a to b"""
    a, b = Vector(a), Vector(b)
    d = b - a
    n = max(2, int(d.length / link))
    for i in range(n):
        p = a + d * ((i + 0.5) / n)
        if i % 2:
            m.bx(p.x - t, p.x + t, p.y - link * 0.3, p.y + link * 0.3, p.z - link * 0.55, p.z + link * 0.55, c, hull='none')
        else:
            m.bx(p.x - link * 0.3, p.x + link * 0.3, p.y - t, p.y + t, p.z - link * 0.55, p.z + link * 0.55, c, hull='none')


# ---------------------------------------------------------------- illustrations
def art(ink='ink', outline=0.04):
    return UK.Art(ink, outline=outline)


def draw_art(m, A, cx, cz, y, s, face=-1, sx=None, clip=None):
    """paint an Art drawing on the plane y (face -1: toward -Y) centred at (cx, cz), 1 unit = s metres"""
    return A.draw(UK.PMX(m), cx, cz, y, s, face=face, sx=sx, clip=clip)


def poster(m, A, x0, x1, z0, z1, y, face=-1, card='paper', frame_c='steelD', back=None, w=0.035, d=0.024, scale=None,
           cx=None, cz=None, inner=None):
    """a framed poster: backing board, card, the drawing, a moulded frame"""
    UK.poster(UK.PMX(m), A, x0, x1, z0, z1, y, face=face, card=card, frame_c=frame_c, back=back, w=w, d=d, scale=scale,
              cx=cx, cz=cz, inner=inner)


def frame(m, x0, x1, z0, z1, y, face, c, w=0.035, d=0.022, inner=None, sides='btlr', clip=None):
    return UK.frame(UK.PMX(m), x0, x1, z0, z1, y, face, c, w=w, d=d, inner=inner, sides=sides, clip=clip)


# ---------------------------------------------------------------- stairs, rails
def stair(m, W, L, top, n, landing, tread, stringer, rail, rail_h=1.0, open_rail=True, cols=None, nose=None, x=0.0):
    """a straight stair rising toward Blender +Y over L (from y = -L/2 to +L/2) to a landing at `top`: n pressed treads
    with nosings, closed stringers both sides, sloped handrails on posts; walkable step boxes appended to cols"""
    run = (L - landing) / n
    cols = cols if cols is not None else []
    for k in range(n):
        y0 = -L / 2 + k * run
        y1 = y0 + run if k < n - 1 else L / 2
        zt = (k + 1) * top / n
        K(m).hullp([(xx, yy, zz) for xx in (x - W / 2, x + W / 2) for (yy, zz) in ((y0, zt - 0.06), (y0 - 0.02, zt - 0.03), (y0 - 0.015, zt),
                                                                                    (y1, zt), (y1, zt - 0.03), (y1 - 0.05, zt - 0.06))], tread)
        if nose:
            uq(m, x - W / 2 + 0.03, x + W / 2 - 0.03, y0 + 0.005, y0 + 0.06, zt + 0.003, nose)
        # risers below each tread (closed stair): a thin plate set back
        m.bx(x - W / 2 + 0.01, x + W / 2 - 0.01, y0 + 0.004, y0 + 0.024, zt - top / n, zt - 0.06, stringer, hull='none', cull='')
        cols.append(cb(x - W / 2, y0, 0.0, x + W / 2, y1, zt, True))
    for sx in (-1, 1):
        a, b = sorted((x + sx * W / 2, x + sx * (W / 2 + 0.07)))
        prof = [(-L / 2, 0.0), (-L / 2 + 0.25, 0.0), (L / 2 - landing, top - 0.35), (L / 2, top - 0.35), (L / 2, top), (L / 2 - landing - 0.1, top), (-L / 2, 0.3)]
        m.prism(prof, a, b, [stringer])
        if open_rail:
            xr = x + sx * (W / 2 + 0.035)
            m.bm_((xr, -L / 2 + 0.12, 0.3 + rail_h), (xr, L / 2 - landing, top + rail_h), 0.05, rail)
            m.bm_((xr, L / 2 - landing, top + rail_h), (xr, L / 2 - 0.05, top + rail_h), 0.038, rail)
            npost = max(3, int((L - landing) / 1.4))
            for k in range(npost + 1):
                t = k / npost
                yy = -L / 2 + 0.12 + t * (L - landing - 0.12)
                zz = 0.3 + t * (top - 0.3) - 0.02
                m.bx(xr - 0.012, xr + 0.012, yy - 0.012, yy + 0.012, zz, zz + rail_h + 0.02, rail, hull='none', cull='b')
            # a mid rail
            m.bm_((xr, -L / 2 + 0.12, 0.3 + rail_h * 0.5), (xr, L / 2 - landing, top + rail_h * 0.5), 0.03, rail, hull='none')
    return cols


def guard_rails(F, pal, ao, c, kick=None, post_c=None, h=1.08, prefix='Rail'):
    """link-run guard rail modules (modelled along Blender Y): <prefix>Full (a straight cell), <prefix>Half (cell centre
    to one side), <prefix>Post; a top rail, a mid rail, a kick plate, a round-tube look"""
    kick = kick or c
    post_c = post_c or c

    def rail(m, y0, y1):
        m.cy((0, y0, h - 0.03), 0.03, 0.03, y1 - y0, c, seg=8, rot=(-90, 0, 0), hull='noend')
        m.cy((0, y0, h * 0.5), 0.02, 0.02, y1 - y0, c, seg=6, rot=(-90, 0, 0), hull='none')
        m.bx(-0.01, 0.01, y0, y1, 0.0, 0.12, kick, hull='none', cull='b')
    m = F.new(pal); rail(m, -0.5, 0.5)
    m.bx(-0.02, 0.02, -0.02, 0.02, 0.0, h - 0.06, post_c, hull='none', cull='b')
    F.make(prefix + 'Full', m, ao, cols=[cb(-0.04, -0.5, 0.0, 0.04, 0.5, h)])
    m = F.new(pal); rail(m, -0.5, -0.035); F.make(prefix + 'Half', m, ao, cols=[cb(-0.04, -0.5, 0.0, 0.04, 0.0, h)])
    m = F.new(pal)
    ccyl(m, 0, 0, 0.0, 0.04, h + 0.04, post_c, ch=0.01, seg=10)
    band(m, 0, 0, 0.0, 0.035, 0.07, 0.02, post_c, seg=10)
    F.make(prefix + 'Post', m, ao)


# ---------------------------------------------------------------- gate shutter, hatch
def shutter(F, pal, name, slat_a, slat_b, bar_a, bar_b, label=None, label_c='paper', label_bg=None, Hs=3.05, n=9):
    """the gate's roll-up shutter (3 m wide, Hs tall): curved slats in two colours with end locks, a striped bottom bar,
    a label plate; flat detail with one outline box (hull only) so it reads as a solid leaf"""
    m = F.new(pal)
    for i in range(n):
        z0 = 0.3 + i * (Hs - 0.3) / n
        z1 = z0 + (Hs - 0.3) / n - 0.012
        c = slat_a if i % 2 else slat_b
        m.prism([(-0.05, z0), (-0.06, (z0 + z1) / 2), (-0.05, z1), (0.03, z1), (0.03, z0)], -1.5, 1.5, [c], hull='none')
        for (lx0, lx1) in ((-1.495, -1.455), (1.455, 1.495)):   # end locks
            m.bx(lx0, lx1, -0.068, -0.061, z0 + 0.01, z1 - 0.01, bar_b, hull='none')
    for k in range(10):
        m.bx(-1.5 + k * 0.3, -1.5 + (k + 1) * 0.3, -0.07, 0.04, 0.0, 0.3, bar_a if k % 2 else bar_b, hull='none')
    m.bx(-1.49, 1.49, -0.075, 0.045, 0.28, 0.32, 'ink', hull='none')
    if label:
        lb = label_bg or bar_a
        m.bx(-1.0, 1.0, -0.075, -0.06, 1.7, 2.2, lb, hull='none')
        txt(m, label, 0.26, 0.0, -0.079, 1.82, label_c, maxw=1.8)
    build_object(F.PFX + name, m, 0, 0.0)
    obj = bpy.data.objects[F.PFX + name]
    strip_hull(obj)
    hm = Model(pal)
    hm.box((0, 0, Hs / 2), (3.0, 0.14, Hs), 'HULL', bevel=False)
    tmp = build_object('tmp_shutter_hull_' + name, hm, 0, 0.02)
    hull_only(tmp)
    join_into(obj, tmp)
    F.TRIS[F.PFX + name] = sum(len(p.vertices) - 2 for p in obj.data.polygons)
    return obj


def hatch(F, pal, ao, plate, ring_c, grip, name='Hatch', r=1.25, word=None, word_c='paper'):
    """the exit pad: a round steel plate on a chamfered rim, a hazard ring, tread bars, bolt heads, an optional word"""
    m = F.new(pal)
    ccyl(m, 0, 0, 0.0, r, 0.1, plate, ch=0.03, seg=24)
    UH.band(K(m), 0, 0, 0.098, r * 0.76, r * 0.9, 0.012, ring_c, seg=24)
    for k in range(-3, 4):
        uq(m, -0.55, 0.55, k * 0.18 - 0.03, k * 0.18 + 0.03, 0.106, grip)
    for i in range(12):
        a = i / 12 * 2 * math.pi
        m.cy((math.cos(a) * r * 0.95, math.sin(a) * r * 0.95, 0.098), 0.025, 0.022, 0.018, grip, seg=6, hull='none')
    if word:
        txt(m, word, 0.16, 0.0, -0.78, 0.11, word_c, face='up', valign='m', maxw=1.0)
    F.make(name, m, ao, bevel=0.015)


def moulding(m, x0, x1, y_face, z0, z1, proud, c, hull='noside', cut=(0.0, 0.0)):
    """a moulded strip along X with a 12-point ogee profile standing `proud` off the face plane y_face (toward -Y)"""
    h = z1 - z0
    prof = []
    for i in range(7):
        t = i / 6
        prof.append((y_face - proud * (0.55 + 0.45 * math.sin(t * math.pi * 0.5 + 0.2) - 0.25 * t * t), z0 + h * t))
    prof = [(y_face + 0.004, z0)] + prof + [(y_face - proud * 0.4, z1 - h * 0.08), (y_face - proud * 0.2, z1), (y_face + 0.004, z1)]
    m.prism(prof, x0 + cut[0], x1 - cut[1], [c], hull=hull)
