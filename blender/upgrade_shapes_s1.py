"""Shared shapes for the small-things pass (second asset upgrade pass) on kit-mountains, kit-smallcity, kit-classroom,
kit-office, kit-bedroom, kit-coalmine, kit-castle and kit-city2.

Not an asset family (no fam_ prefix). The kits draw in different ways (a bare ib_lib.Model with a `flat` set, kit_base
.Kit, smallcity's PM with hull modes, classroom's K with `nh`, bedroom's two-model Kit), so every helper here draws
through a Pen: a thin adapter that knows how its kit marks a shape as having no outline shell (ink=False).

    p = Pen(m, noink=m.flat.add)          # mountains (after mtn_detail.det(m)), coalmine/office Kit: Pen(k.m, k.flat.add)
    p = Pen(m, noink=lambda i: m.hmode.__setitem__(i, 'none'))   # smallcity / castle / city2 PM
    p = Pen(m, noink=m.nh.add)            # classroom K
    p = Pen(k.m, fm=k.fm)                 # bedroom: ink-free shapes go to the flat model

Shapes (all in the model's current parent frame, Blender Z-up; one-sided things face -Y):
  cbox            a chamfered box (convex hull of 24 points): the plain cuboid with its edges cut
  log             a round log / tube between two points with coloured end caps
  lumpy           an irregular heaped lump (snow pillow, sack, scoop) as a jittered hull
  snow_pillow     a snow cap over a rectangle: rounded, overhanging a little, uneven top
  book            a book lying flat: two cover boards, a rounded spine, a page block set in
  picture         a Picture: a flat illustration on a wall plane, built layer by layer 3 mm apart, each form with an
                  ink outline behind it, a shadow and a highlight shape on it, inside a frame
Nothing here moves a piece's origin, footprint, sockets or collision boxes.
"""
import math

import bmesh
from mathutils import Matrix, Vector

LAYER = 0.003          # each illustration layer sits this far in front of the one under it


# ---------------------------------------------------------------------------------------------- the pen
class Pen:
    def __init__(self, m, noink=None, fm=None):
        self.m = m
        self.noink = noink
        self.fm = fm

    def _model(self, ink):
        if not ink and self.fm is not None:
            self.fm.parent = self.m.parent
            return self.fm
        return self.m

    def _done(self, ink, model):
        if not ink and self.fm is None and self.noink:
            self.noink(model.nshape)

    def _tag(self, model, fs, color):
        model.nshape += 1
        for f in fs:
            f[model.shape] = model.nshape
            f.normal_update()
            f.material_index = model.pal.index(color(f) if callable(color) else color)

    def box(self, c, s, color, rot=(0, 0, 0), ink=True, bevel=False):
        mo = self._model(ink)
        fs = mo.box(c, s, color, rot=rot, bevel=bevel)
        self._done(ink, mo)
        return fs

    def bx(self, x0, x1, y0, y1, z0, z1, color, ink=True):
        return self.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), color, ink=ink)

    def cyl(self, c, r1, r2, h, color, seg=8, rot=(0, 0, 0), ink=True, caps=True):
        mo = self._model(ink)
        fs = mo.cyl(c, r1, r2, h, color, seg=seg, rot=rot, bevel=False, caps=caps)
        self._done(ink, mo)
        return fs

    def hull(self, pts, color, ink=True):
        """Convex hull of points (parent frame) as one shape; color: palette name or fn(face) -> name."""
        mo = self._model(ink)
        P = mo.parent
        vs = [mo.bm.verts.new(P @ Vector(p)) for p in pts]
        res = bmesh.ops.convex_hull(mo.bm, input=vs)
        junk = list({g for g in res['geom_interior'] + res['geom_unused'] if isinstance(g, bmesh.types.BMVert)})
        if junk:
            bmesh.ops.delete(mo.bm, geom=junk, context='VERTS')
        fs = [g for g in res['geom'] if isinstance(g, bmesh.types.BMFace) and g.is_valid]
        bmesh.ops.recalc_face_normals(mo.bm, faces=fs)
        self._tag(mo, fs, color)
        self._done(ink, mo)
        return fs

    def solid(self, verts, faces, color, ink=True):
        """A closed mesh (parent frame verts, faces as index lists); normals made consistent and outward."""
        mo = self._model(ink)
        P = mo.parent
        vs = [mo.bm.verts.new(P @ Vector(p)) for p in verts]
        fs = []
        for f in faces:
            try:
                fs.append(mo.bm.faces.new([vs[i] for i in f]))
            except ValueError:
                pass
        bmesh.ops.recalc_face_normals(mo.bm, faces=fs)
        self._tag(mo, fs, color)
        self._done(ink, mo)
        return fs

    def poly(self, pts, color, normal):
        """One flat polygon (no outline shell), its face turned toward `normal` (parent frame)."""
        mo = self._model(False)
        P = mo.parent
        vs = [mo.bm.verts.new(P @ Vector(p)) for p in pts]
        f = mo.bm.faces.new(vs)
        f.normal_update()
        if f.normal.dot(P.to_3x3() @ Vector(normal)) < 0:
            f.normal_flip()
        self._tag(mo, [f], color)
        self._done(False, mo)
        return f

    def push(self, M):
        """Prepend a local transform (Matrix) to the parent frame; returns the old frame for pop()."""
        old = self.m.parent.copy()
        self.m.parent = self.m.parent @ M
        return old

    def pop(self, old):
        self.m.parent = old


def T(x=0.0, y=0.0, z=0.0):
    return Matrix.Translation((x, y, z))


def RZ(deg):
    return Matrix.Rotation(math.radians(deg), 4, 'Z')


def RX(deg):
    return Matrix.Rotation(math.radians(deg), 4, 'X')


def RY(deg):
    return Matrix.Rotation(math.radians(deg), 4, 'Y')


# ---------------------------------------------------------------------------------------------- solids
def cbox(p, c, s, color, ch=0.03, rot=(0, 0, 0), ink=True, top=None):
    """Chamfered box: centre c, size s, every edge cut by ch (clamped to a third of the smallest side). `top` (a palette
    name) colours the upward faces (a painted lid, a snow cap) when color is a name."""
    ch = min(ch, min(s) / 3.0)
    hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2
    pts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                pts += [(sx * hx, sy * (hy - ch), sz * (hz - ch)), (sx * (hx - ch), sy * hy, sz * (hz - ch)),
                        (sx * (hx - ch), sy * (hy - ch), sz * hz)]
    M = Matrix.Translation(c) @ Matrix.Rotation(math.radians(rot[2]), 4, 'Z') @ Matrix.Rotation(math.radians(rot[1]), 4, 'Y') @ \
        Matrix.Rotation(math.radians(rot[0]), 4, 'X')
    pts = [tuple(M @ Vector(q)) for q in pts]
    col = color
    if top and not callable(color):
        col = (lambda f, a=color, b=top: b if f.normal.z > 0.9 else a)
    return p.hull(pts, col, ink=ink)


def ebox(p, c, s, color, ch=0.03, rot=(0, 0, 0), ink=True):
    """A box with only its four upright edges cut (an octagonal prism, 28 triangles): a book standing on a shelf,
    a post, a panel seen from the front; cheaper than cbox where the top and bottom edges never show."""
    ch = min(ch, min(s[0], s[1]) / 3.0)
    hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2
    ring = [(hx - ch, -hy), (hx, -hy + ch), (hx, hy - ch), (hx - ch, hy), (-hx + ch, hy), (-hx, hy - ch), (-hx, -hy + ch), (-hx + ch, -hy)]
    M = Matrix.Translation(c) @ Matrix.Rotation(math.radians(rot[2]), 4, 'Z') @ Matrix.Rotation(math.radians(rot[1]), 4, 'Y') @ \
        Matrix.Rotation(math.radians(rot[0]), 4, 'X')
    pts = [tuple(M @ Vector((x, y, z))) for z in (-hz, hz) for (x, y) in ring]
    return p.hull(pts, color, ink=ink)


def log(p, a, b, r, color, end=None, seg=10, ink=True, rnd=None, wob=0.0):
    """A round log (or tube, rod, pipe) from a to b; `end` colours the two end caps (cut log faces)."""
    a, b = Vector(a), Vector(b)
    d = b - a
    L = d.length
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    M = Matrix.Translation(a) @ q.to_matrix().to_4x4()
    pts = []
    for z in (0.0, L):
        for i in range(seg):
            t = i / seg * 2 * math.pi
            k = 1.0 + (rnd.uniform(-wob, wob) if rnd else 0.0)
            pts.append(tuple(M @ Vector((math.cos(t) * r * k, math.sin(t) * r * k, z))))
    dn = d.normalized()
    col = color
    if end:
        col = (lambda f, c=color, e=end, dn=dn: e if abs(f.normal.dot(p.m.parent.to_3x3() @ dn)) > 0.9 else c)
    return p.hull(pts, col, ink=ink)


def lumpy(p, rnd, c, r, color, n=22, squash=(1.0, 1.0, 0.7), jag=0.15, z_floor=None, ink=True):
    """An irregular heaped lump: jittered golden-spiral points round c, hulled; points below z_floor flatten onto it."""
    pts = []
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        rr = math.sqrt(max(0.0, 1 - z * z))
        a = i * 2.39996 + rnd.uniform(-0.25, 0.25)
        k = rnd.uniform(1 - jag, 1 + jag * 0.4)
        q = [c[0] + math.cos(a) * rr * r * k * squash[0], c[1] + math.sin(a) * rr * r * k * squash[1], c[2] + z * r * k * squash[2]]
        if z_floor is not None and q[2] < z_floor:
            q[2] = z_floor
        pts.append(tuple(q))
    return p.hull(pts, color, ink=ink)


def snow_pillow(p, rnd, x0, x1, y0, y1, z, h=0.07, over=0.025, top='snow', side='snow2', ink=True, n=3):
    """A snow cap over the rectangle x0..x1, y0..y1 (base at z): overhangs the edges by `over`, rolls over in a soft
    rounded bulge (four rounded-rectangle rings, each point lifted a little at random), so its rim reads as a heavy
    pillow, not a slab. ~70-100 triangles."""
    w, d = x1 - x0, y1 - y0
    rr = min(w, d) * 0.3
    pts = []
    for (grow, hz) in ((over, 0.0), (over * 0.75, 0.42), (over * 0.1 - rr * 0.15, 0.78), (-rr * 0.55, 0.97)):
        ax0, ax1, ay0, ay1 = x0 - grow, x1 + grow, y0 - grow, y1 + grow
        if ax1 - ax0 < 0.01 or ay1 - ay0 < 0.01:
            continue
        rc = min(rr, (ax1 - ax0) / 2.01, (ay1 - ay0) / 2.01)
        for (cx, cy, a0) in ((ax1 - rc, ay0 + rc, -90), (ax1 - rc, ay1 - rc, 0), (ax0 + rc, ay1 - rc, 90), (ax0 + rc, ay0 + rc, 180)):
            for i in range(n):
                a = math.radians(a0 + 90 * (i + 0.5) / n)
                zz = z + (h * hz * rnd.uniform(0.85, 1.12) if hz else 0.0)
                pts.append((cx + math.cos(a) * rc, cy + math.sin(a) * rc, zz))
    for i in range(3):
        pts.append((rnd.uniform(x0 + w * 0.3, x1 - w * 0.3), rnd.uniform(y0 + d * 0.3, y1 - d * 0.3), z + h * rnd.uniform(0.98, 1.06)))
    return p.hull(pts, lambda f: top if f.normal.z > 0.45 else side, ink=ink)


def book(p, x, y, z, w, d, t, yaw, cover, pages='paper', spine=None, ink=True, board=None, seg=4):
    """A book lying flat (spine along local -x): two cover boards overhanging a page block, a rounded spine.
    w (spine length, along y), d (width, along x), t (thickness)."""
    board = board or max(0.008, t * 0.12)
    old = p.push(T(x, y, z) @ RZ(yaw))
    o = 0.012 * (w + d)
    # page block, set in from the boards on three sides
    p.box((o * 0.5, 0, t / 2), (d - o * 1.5, w - 2 * o, t - 2 * board + 0.004), pages, ink=False)
    # spine: a half-round swept along y (its profile bulges out past the boards' back edge)
    prof = []
    xs = -d / 2
    for i in range(seg + 1):
        a = math.pi / 2 + i / seg * math.pi
        prof.append((xs + 0.6 * board + math.cos(a) * t * 0.28, t / 2 + math.sin(a) * t / 2))
    # simpler, robust build: three solids (two boards and a half-round spine)
    p.box((o * 0.25, 0, board / 2 + 0.0005), (d - o * 0.5, w, board), cover, ink=ink)
    p.box((o * 0.25, 0, t - board / 2 - 0.0005), (d - o * 0.5, w, board), cover, ink=ink)
    sp = spine or cover
    vs, fs = [], []
    n = seg + 1
    for yy in (-w / 2 + 0.004, w / 2 - 0.004):
        for (u, v) in prof:
            vs.append((u, yy, v))
    for i in range(seg):
        fs.append((i, i + 1, n + i + 1, n + i))
    fs.append(tuple(range(n)))
    fs.append(tuple(range(2 * n - 1, n - 1, -1)))
    p.solid(vs, fs, sp, ink=ink)
    p.pop(old)


# ---------------------------------------------------------------------------------------------- 2D polygons
def circle(cx, cy, r, n=16, a0=0.0, sx=1.0, sy=1.0):
    return [(cx + math.cos(a0 + i / n * 2 * math.pi) * r * sx, cy + math.sin(a0 + i / n * 2 * math.pi) * r * sy) for i in range(n)]


def rrect(x0, y0, x1, y1, r, n=3):
    """A rounded rectangle (CCW)."""
    r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
    out = []
    for (cx, cy, a0) in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            out.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    return out


def star(cx, cy, R, n=5, inner=0.45, a0=90.0):
    out = []
    for i in range(2 * n):
        a = math.radians(a0 + i * 180.0 / n)
        rr = R if i % 2 == 0 else R * inner
        out.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    return out


def bumpy(cx, cy, r, n=10, k=0.16, seg=3, a0=0.0, sy=1.0):
    """A cloud / scoop rim: n scallops round a circle (each `seg` points)."""
    out = []
    for i in range(n * seg):
        t = i / (n * seg)
        a = a0 + t * 2 * math.pi
        bump = 1.0 + k * math.sin(math.pi * ((i % seg) / seg))
        out.append((cx + math.cos(a) * r * bump, cy + math.sin(a) * r * bump * sy))
    return out


def area(poly):
    return 0.5 * sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))


def ccw(poly):
    return poly if area(poly) >= 0 else list(reversed(poly))


def offset(poly, d):
    """Grow (d > 0) or shrink (d < 0) a CCW polygon by moving each vertex along its mitred normal (miter capped)."""
    poly = ccw(poly)
    n = len(poly)
    out = []
    for i in range(n):
        a, b, c = poly[i - 1], poly[i], poly[(i + 1) % n]
        e1 = (b[0] - a[0], b[1] - a[1]); e2 = (c[0] - b[0], c[1] - b[1])
        l1 = math.hypot(*e1) or 1e-9; l2 = math.hypot(*e2) or 1e-9
        n1 = (e1[1] / l1, -e1[0] / l1); n2 = (e2[1] / l2, -e2[0] / l2)
        m = (n1[0] + n2[0], n1[1] + n2[1]); lm = math.hypot(*m)
        if lm < 1e-6:
            m = n1; lm = 1.0
        m = (m[0] / lm, m[1] / lm)
        cosh = max(0.35, m[0] * n1[0] + m[1] * n1[1])
        out.append((b[0] + m[0] * d / cosh, b[1] + m[1] * d / cosh))
    return out


def clip(poly, a, b):
    """Keep the part of the polygon left of the directed line a -> b (Sutherland-Hodgman)."""
    def side(q):
        return (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])
    out = []
    n = len(poly)
    for i in range(n):
        p0, p1 = poly[i], poly[(i + 1) % n]
        s0, s1 = side(p0), side(p1)
        if s0 >= 0:
            out.append(p0)
        if (s0 >= 0) != (s1 >= 0):
            t = s0 / (s0 - s1)
            out.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t))
    return out


def lune(poly, ang, frac=0.35, shrink=0.0):
    """The rim of a form on the side facing angle `ang` (deg): the polygon minus itself shifted away from that side.
    Approximated as the polygon clipped by a line across it (frac of its extent from the lit edge), then inset.
    Gives the highlight (ang ~ 120) or the shadow (ang ~ -60) shape of a form."""
    a = math.radians(ang)
    dx, dy = math.cos(a), math.sin(a)
    proj = [q[0] * dx + q[1] * dy for q in poly]
    hi, lo = max(proj), min(proj)
    cut = hi - (hi - lo) * frac
    # line perpendicular to (dx, dy) at distance cut: keep the side where proj > cut
    px, py = dx * cut, dy * cut
    a_ = (px - dy, py + dx)
    b_ = (px + dy, py - dx)
    out = clip(ccw(poly), a_, b_)
    if shrink and len(out) >= 3:
        out = offset(out, -shrink)
    return out


def scale(poly, k, cx=None, cy=None):
    if cx is None:
        cx = sum(q[0] for q in poly) / len(poly)
        cy = sum(q[1] for q in poly) / len(poly)
    return [(cx + (q[0] - cx) * k, cy + (q[1] - cy) * k) for q in poly]


def move(poly, dx, dy):
    return [(q[0] + dx, q[1] + dy) for q in poly]


# ---------------------------------------------------------------------------------------------- illustrations
class Picture:
    """A flat illustration on a plane: origin o, right axis u, up axis v (unit vectors, parent frame), drawn toward
    the viewer along n = u x v ... given explicitly. Layers stack LAYER (3 mm) apart from `base` (the plane of the
    first layer). form() draws a filled shape with its ink outline one layer behind it, plus optional shadow and
    highlight shapes one and two layers in front; every call takes an explicit layer index so overlapping shapes
    never share a plane (ib_lib.check_zfight)."""

    def __init__(self, pen, o, u, v, n, ink='ink'):
        self.p = pen
        self.o, self.u, self.v, self.n = Vector(o), Vector(u), Vector(v), Vector(n)
        self.ink = ink
        self.top = 0

    def at(self, q, layer):
        w = self.o + self.u * q[0] + self.v * q[1] + self.n * (LAYER * layer)
        return (w.x, w.y, w.z)

    def shape(self, poly, color, layer):
        poly = ccw(poly)
        if len(poly) < 3 or abs(area(poly)) < 1e-6:
            return None
        self.top = max(self.top, layer)
        return self.p.poly([self.at(q, layer) for q in poly], color, tuple(self.n))

    def form(self, poly, color, layer, outline=0.012, shadow=None, light=None, sh_ang=-55, li_ang=125, sh_frac=0.32,
             li_frac=0.22, ink=None):
        """A form at `layer` with its outline at layer-1, a shadow (colour `shadow`) at layer+1 and a highlight
        (colour `light`) at layer+2. Returns the next free layer."""
        if outline:
            self.shape(offset(poly, outline), ink or self.ink, layer - 1)
        self.shape(poly, color, layer)
        nxt = layer + 1
        if shadow:
            sp = lune(poly, sh_ang, sh_frac, shrink=outline * 0.25)
            if len(sp) >= 3:
                self.shape(sp, shadow, layer + 1)
            nxt = layer + 2
        if light:
            lp = lune(poly, li_ang, li_frac, shrink=max(outline, 0.01) * 0.9)
            if len(lp) >= 3:
                self.shape(lp, light, layer + 2)
            nxt = layer + 3
        return nxt

    def frame(self, x0, y0, x1, y1, color, w, layer, back=None, ink_w=0.01):
        """A picture frame (four mitred bars around x0..x1, y0..y1) with an ink line outside it and an optional
        backing card (colour `back`) under the picture area."""
        self.shape(rrect(x0 - w - ink_w, y0 - w - ink_w, x1 + w + ink_w, y1 + w + ink_w, 0.0, 1), self.ink, layer - 1)
        for poly in (((x0 - w, y0 - w), (x1 + w, y0 - w), (x1, y0), (x0, y0)), ((x1, y0), (x1 + w, y0 - w), (x1 + w, y1 + w), (x1, y1)),
                     ((x0, y1), (x1, y1), (x1 + w, y1 + w), (x0 - w, y1 + w)), ((x0 - w, y0 - w), (x0, y0), (x0, y1), (x0 - w, y1 + w))):
            self.shape(list(poly), color, layer)
        if back:
            self.shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], back, layer)
        return layer + 1


def wall_picture(pen, x, z, yf, ink='ink'):
    """A Picture on a wall face facing -Y at y = yf, centred on (x, z): u = +x, v = +z, drawn toward -y."""
    return Picture(pen, (x, yf, z), (1, 0, 0), (0, 0, 1), (0, -1, 0), ink=ink)


# ---------------------------------------------------------------------------------------------- poster motifs
# Each motif draws inside the box x0..x1, y0..y1 of a Picture (u right, v up), starting at layer L, and returns the
# next free layer. `c` maps roles to palette names (see each function). Every form has an ink outline behind it and,
# where it reads as a solid, a shadow and a highlight shape on it; shapes that overlap never share a layer.
def round_poly(pts, r, n=3, keep=()):
    """Fillet the corners of a polygon (indices in `keep` stay sharp) with n + 1 points per corner."""
    out = []
    N = len(pts)
    for i in range(N):
        if i in keep:
            out.append(tuple(pts[i]))
            continue
        a, b, c = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % N])
        d1, d2 = (a - b), (c - b)
        l1, l2 = d1.length, d2.length
        if l1 < 1e-6 or l2 < 1e-6:
            out.append(tuple(pts[i]))
            continue
        d1.normalize()
        d2.normalize()
        ang = d1.angle(d2)
        t = min(r / max(1e-6, math.tan(ang / 2)), l1 * 0.45, l2 * 0.45)
        p0, p1 = b + d1 * t, b + d2 * t
        for k in range(n + 1):
            s = k / n
            q = (p0 * (1 - s) + b * s) * (1 - s) + (b * (1 - s) + p1 * s) * s      # quadratic Bezier through the corner
            out.append((q.x, q.y))
    return out


def text_bars(pic, x0, x1, y, h, color, layer, words=(0.3, 0.22, 0.34), gap=0.04):
    """A line of 'lettering': word blocks of relative widths fitted across x0..x1."""
    tot = sum(words) + gap * (len(words) - 1)
    k = (x1 - x0) / tot
    x = x0
    for w in words:
        pic.shape(rrect(x, y, x + w * k, y + h, h * 0.35, 2), color, layer)
        x += (w + gap) * k
    return layer


def _clip_to(poly, hull_poly):
    hp = ccw(hull_poly)
    for i in range(len(hp)):
        poly = clip(poly, hp[i], hp[(i + 1) % len(hp)])
        if len(poly) < 3:
            return []
    return poly


def motif_icecream(pic, x0, y0, x1, y1, L, c):
    """A waffle cone with a scoop (bumpy rim, a drip), a cherry with a stem. c: cone, cone2 (shadow), waffle (grid
    lines), scoop, scoop2 (shadow), light, cherry, stem. Uses layers L .. L+14."""
    W, H = x1 - x0, y1 - y0
    cx = (x0 + x1) / 2
    ow = min(W, H) * 0.025
    top = y0 + H * 0.58
    cone = [(cx, y0 + H * 0.04), (cx + W * 0.2, top), (cx - W * 0.2, top)]
    pic.form(cone, c['cone'], L + 1, outline=ow)
    pic.shape(lune(cone, 0.0, 0.42, ow * 0.3), c['cone2'], L + 2)
    for k in range(-4, 5):                      # waffle grid: thin diagonal bars both ways, clipped to the cone
        for j, sgn in enumerate((-1, 1)):
            bx = cx + k * W * 0.075
            band = [(bx - W * 0.01, y0), (bx + W * 0.01, y0), (bx + sgn * H * 0.6 + W * 0.01, top), (bx + sgn * H * 0.6 - W * 0.01, top)]
            poly = _clip_to(band, offset(cone, -ow * 0.5))
            if len(poly) >= 3:
                pic.shape(poly, c['waffle'], L + 3 + j)
    sr = W * 0.24                               # scoop: a bumpy round with a drip lobe over the cone rim
    sy = top + sr * 0.55
    scoop = bumpy(cx, sy, sr, n=9, k=0.12, seg=3, a0=0.3, sy=0.9)
    drip = [(cx + sr * 0.2, top + sr * 0.02), (cx + sr * 0.5, top + sr * 0.02), (cx + sr * 0.46, top - sr * 0.5),
            (cx + sr * 0.38, top - sr * 0.62), (cx + sr * 0.3, top - sr * 0.5)]
    pic.form(drip, c['scoop'], L + 6, outline=ow)
    pic.form(scoop, c['scoop'], L + 8, outline=ow, shadow=c['scoop2'], light=c['light'], sh_frac=0.3, li_frac=0.2)
    cr = W * 0.07                               # cherry with a stem and a shine
    cy_ = sy + sr * 0.92 + cr * 0.6
    stem = [(cx + cr * 0.05, cy_ + cr * 0.8), (cx + cr * 0.3, cy_ + cr * 0.8), (cx + cr * 1.3, cy_ + cr * 2.6), (cx + cr * 1.05, cy_ + cr * 2.7)]
    pic.shape(offset(stem, ow * 0.7), pic.ink, L + 11)
    pic.shape(stem, c['stem'], L + 12)
    berry = circle(cx, cy_, cr, 12)
    pic.shape(offset(berry, ow), pic.ink, L + 13)           # the berry covers the stem's foot
    pic.shape(berry, c['cherry'], L + 14)
    pic.shape(circle(cx - cr * 0.35, cy_ + cr * 0.35, cr * 0.28, 8), c['light'], L + 15)
    return L + 16


def motif_landscape(pic, x0, y0, x1, y1, L, c):
    """A travel-poster view: sky, a sun with rays, two hills (shadow and lit ridge), a little house.
    c: sky, sun, hill, hill2 (shadow), hillB, light, house, roof. Uses layers L .. L+14."""
    W, H = x1 - x0, y1 - y0
    ow = min(W, H) * 0.022
    pic.shape([(x0, y0 + H * 0.25), (x1, y0 + H * 0.25), (x1, y1), (x0, y1)], c['sky'], L)
    scx, scy, sR = x0 + W * 0.68, y0 + H * 0.72, min(W, H) * 0.13
    for k in range(8):
        a = k / 8 * 2 * math.pi + 0.2
        r0, r1 = sR * 1.25, sR * 1.8
        ray = [(scx + math.cos(a - 0.1) * r0, scy + math.sin(a - 0.1) * r0), (scx + math.cos(a) * r1, scy + math.sin(a) * r1),
               (scx + math.cos(a + 0.1) * r0, scy + math.sin(a + 0.1) * r0)]
        pic.shape(ray, c['sun'], L + 1)
    pic.form(circle(scx, scy, sR, 14), c['sun'], L + 2, outline=ow, light=c['light'], li_frac=0.3)
    back = [(x0, y0 + H * 0.25)] + [(x0 + W * t, y0 + H * (0.42 + 0.14 * math.sin(math.pi * t * 1.2 + 0.4))) for t in [i / 8 for i in range(9)]] + [(x1, y0 + H * 0.25)]
    pic.form(back, c['hillB'], L + 6, outline=ow, shadow=c['hill2'], sh_ang=-30, sh_frac=0.35)
    front = [(x0, y0)] + [(x0 + W * t, y0 + H * (0.2 + 0.13 * math.sin(math.pi * (1.0 - t) * 1.1))) for t in [i / 8 for i in range(9)]] + [(x1, y0)]
    pic.form(front, c['hill'], L + 9, outline=ow, shadow=c['hill2'], light=c['light'], sh_ang=-40, li_ang=110, li_frac=0.12)
    hx, hy, hw = x0 + W * 0.3, y0 + H * 0.29, W * 0.12
    house = [(hx - hw / 2, hy), (hx + hw / 2, hy), (hx + hw / 2, hy + hw * 0.7), (hx - hw / 2, hy + hw * 0.7)]
    pic.form(house, c['house'], L + 13, outline=ow * 0.8)
    pic.shape(rrect(hx - hw * 0.12, hy + hw * 0.02, hx + hw * 0.12, hy + hw * 0.4, 0.0, 1), pic.ink, L + 14)
    roof = [(hx - hw * 0.65, hy + hw * 0.7), (hx + hw * 0.65, hy + hw * 0.7), (hx, hy + hw * 1.2)]
    pic.shape(offset(roof, ow * 0.8), pic.ink, L + 14)
    pic.shape(roof, c['roof'], L + 15)
    return L + 16


def motif_star(pic, x0, y0, x1, y1, L, c):
    """A gig poster: a burst behind a big star (outline, shadow half, highlight), a lightning bolt.
    c: burst, star, star2, light, bolt. Uses layers L .. L+9."""
    W, H = x1 - x0, y1 - y0
    ow = min(W, H) * 0.022
    cx, cy = (x0 + x1) / 2, y0 + H * 0.55
    R = min(W, H) * 0.36
    pic.form(star(cx, cy, R * 1.22, n=12, inner=0.8, a0=0), c['burst'], L + 1, outline=ow)
    st = star(cx, cy, R * 0.85, n=5, inner=0.48)
    pic.form(st, c['star'], L + 3, outline=ow, shadow=c['star2'], light=c['light'], sh_ang=-60, sh_frac=0.45, li_frac=0.22)
    bolt = [(cx + R * 0.55, cy + R * 0.65), (cx + R * 0.25, cy + R * 0.1), (cx + R * 0.45, cy + R * 0.12), (cx + R * 0.2, cy - R * 0.5),
            (cx + R * 0.72, cy + R * 0.25), (cx + R * 0.52, cy + R * 0.23)]
    pic.form(bolt, c['bolt'], L + 7, outline=ow * 0.8)
    return L + 9


def poster(pic, x0, y0, x1, y1, L, motif, c, frame=None, title=True, fw=None):
    """A framed poster: an ink line and a frame (or a paper border), a backing card, the motif in the upper part and
    a title line of lettering under it. Returns the next free layer."""
    W, H = x1 - x0, y1 - y0
    fw = fw if fw is not None else min(W, H) * 0.05
    pic.frame(x0 + fw, y0 + fw, x1 - fw, y1 - fw, frame or c['bg'], fw, L + 1, back=c['bg'])
    m0 = y0 + fw + (H * 0.2 if title else H * 0.04)
    if title:
        text_bars(pic, x0 + fw + W * 0.1, x1 - fw - W * 0.1, y0 + fw + H * 0.06, H * 0.055, c.get('text', pic.ink), L + 2, words=(0.32, 0.18, 0.36))
    return motif(pic, x0 + fw + W * 0.05, m0, x1 - fw - W * 0.05, y1 - fw - H * 0.04, L + 2, c)


def motif_shapes(pic, x0, y0, x1, y1, L, c):
    """A shapes chart: a ball, a block, a tent (triangle) and a star in a 2 x 2 grid, each a solid with an outline, a
    shadow and a highlight, and a word bar under it. c: a, b, d, e (the four colours), shade, light, text."""
    W, H = x1 - x0, y1 - y0
    ow = min(W, H) * 0.02
    cw, chh = W / 2, H / 2
    r = min(cw, chh) * 0.32
    for i, kind in enumerate(('circle', 'square', 'tri', 'star')):
        cx = x0 + cw * (0.5 + i % 2)
        cy = y0 + chh * (1.58 - i // 2) - chh * 0.02
        if kind == 'circle':
            poly = circle(cx, cy, r, 16)
        elif kind == 'square':
            poly = rrect(cx - r * 0.9, cy - r * 0.9, cx + r * 0.9, cy + r * 0.9, r * 0.12, 2)
        elif kind == 'tri':
            poly = round_poly([(cx - r, cy - r * 0.85), (cx + r, cy - r * 0.85), (cx, cy + r)], r * 0.1, n=2)
        else:
            poly = star(cx, cy, r * 1.1, n=5, inner=0.5)
        pic.form(poly, c['abde'[i]], L + 1, outline=ow, shadow=c['shade'], light=c['light'], sh_frac=0.3, li_frac=0.2)
        text_bars(pic, cx - r, cx + r, cy - r * 1.4, chh * 0.07, c['text'], L + 1, words=(0.5, 0.3))
    return L + 4


def motif_crayons(pic, x0, y0, x1, y1, L, c, colors):
    """A colour chart: a row of crayons (wrapped body, a band, a sharpened tip, outline, a shine down one side) with a
    swatch scribble beside each. colors: the crayon colours (palette names), one per row, two columns."""
    W, H = x1 - x0, y1 - y0
    rows = (len(colors) + 1) // 2
    rh = H / rows
    ow = min(W, H) * 0.012
    for i, col in enumerate(colors):
        cx0 = x0 + (i % 2) * W / 2 + W * 0.03
        cy = y1 - rh * (i // 2 + 0.5)
        L1 = W * 0.2
        th = rh * 0.32
        body = [(cx0, cy - th / 2), (cx0 + L1, cy - th / 2), (cx0 + L1 + th * 0.9, cy), (cx0 + L1, cy + th / 2), (cx0, cy + th / 2)]
        pic.form(round_poly(body, th * 0.12, n=2, keep=(2,)), col, L + 1, outline=ow, light=c['light'], li_ang=90, li_frac=0.25)
        pic.shape(rrect(cx0 + L1 * 0.2, cy - th / 2 + ow * 0.3, cx0 + L1 * 0.32, cy + th / 2 - ow * 0.3, 0.0, 1), c['band'], L + 4)
        pic.shape(rrect(cx0 + L1 * 0.6, cy - th / 2 + ow * 0.3, cx0 + L1 * 0.72, cy + th / 2 - ow * 0.3, 0.0, 1), c['band'], L + 4)
        sx = cx0 + L1 + th * 1.4                                        # the swatch: a scribbled blob of the colour
        pic.form(bumpy(sx + W * 0.05, cy, min(W * 0.04, rh * 0.36), n=7, k=0.18, seg=2), col, L + 1, outline=ow)
    return L + 5


def motif_apples(pic, x0, y0, x1, y1, L, c, n):
    """n apples in a row: a round with a dimpled top, a stem, a leaf, a shine and a shadow, each outlined."""
    W, H = x1 - x0, y1 - y0
    r = min(W / (n * 2.4), H * 0.36)
    ow = r * 0.09
    for i in range(n):
        cx = x0 + W * (i + 0.5) / n
        cy = y0 + H * 0.45
        ap = []
        for k in range(22):                      # a round, a little wider than tall, with a dimple at the stem
            a = k / 22 * 2 * math.pi
            dim = 1.0 - 0.16 * math.exp(-((a - math.pi / 2) / 0.32) ** 2)
            ap.append((cx + math.cos(a) * r * 1.04 * dim, cy + math.sin(a) * r * 0.94 * dim))
        pic.form(ap, c['apple'], L + 1, outline=ow, shadow=c['shade'], light=c['light'], sh_frac=0.3, li_frac=0.18)
        stem = [(cx - r * 0.04, cy + r * 0.82), (cx + r * 0.06, cy + r * 0.82), (cx + r * 0.12, cy + r * 1.25), (cx + r * 0.02, cy + r * 1.27)]
        pic.shape(offset(stem, ow * 0.6), pic.ink, L + 4)
        pic.shape(stem, c['stem'], L + 5)
        leaf = [(cx + r * 0.12, cy + r * 1.05), (cx + r * 0.45, cy + r * 1.25), (cx + r * 0.75, cy + r * 1.2), (cx + r * 0.45, cy + r * 1.02)]
        pic.shape(offset(leaf, ow * 0.6), pic.ink, L + 6)
        pic.shape(leaf, c['leaf'], L + 7)
    return L + 8


def motif_sun(pic, x0, y0, x1, y1, L, c):
    """A weather picture: a sun with pointed rays, a shine and a shade, a puffy cloud in front of its corner."""
    W, H = x1 - x0, y1 - y0
    R = min(W, H) * 0.24
    cx, cy = x0 + W * 0.55, y0 + H * 0.58
    ow = R * 0.07
    rays = star(cx, cy, R * 1.65, n=10, inner=0.62, a0=9)
    pic.form(rays, c['ray'], L + 1, outline=ow)
    pic.form(circle(cx, cy, R, 18), c['sun'], L + 3, outline=ow, shadow=c['shade'], light=c['light'], sh_frac=0.3)
    cl = bumpy(x0 + W * 0.33, y0 + H * 0.3, R * 0.9, n=6, k=0.3, seg=3, a0=0.4, sy=0.55)
    pic.form(cl, c['cloud'], L + 7, outline=ow, shadow=c['cloud2'], sh_ang=-90, sh_frac=0.3)
    return L + 9


def heart(cx, cy, r, n=10):
    """A heart outline (CCW): two lobes and a point."""
    pts = []
    for i in range(n + 1):                     # right lobe, from the notch round to the side
        a = math.radians(140 - i * 210 / n)
        pts.append((cx + r * 0.5 + math.cos(a) * r * 0.52, cy + r * 0.25 + math.sin(a) * r * 0.52))
    pts.append((cx, cy - r * 0.95))
    for i in range(n + 1):
        a = math.radians(-110 - i * 210 / n + 360)
        pts.append((cx - r * 0.5 + math.cos(a) * r * 0.52, cy + r * 0.25 + math.sin(a) * r * 0.52))
    return ccw(pts)


def doodle_heart(pic, cx, cy, r, L, color, light):
    """A drawn heart: ink outline, fill, a shine. Layers L-1 .. L+2."""
    pic.form(heart(cx, cy, r), color, L, outline=r * 0.12, light=light, li_frac=0.25)


def doodle_smiley(pic, cx, cy, r, L, face, light):
    """A smiley: outlined face with a shine, two eyes and a smile. Layers L-1 .. L+3."""
    pic.form(circle(cx, cy, r, 14), face, L, outline=r * 0.12, light=light, li_frac=0.2, li_ang=135)
    for sx in (-1, 1):
        pic.shape(circle(cx + sx * r * 0.35, cy + r * 0.25, r * 0.12, 6), pic.ink, L + 3)
    sm = [(cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.55) for a in [math.radians(d) for d in range(200, 341, 20)]]
    sm += [(cx + math.cos(a) * r * 0.42, cy + math.sin(a) * r * 0.42) for a in [math.radians(d) for d in range(340, 199, -20)]]
    pic.shape(sm, pic.ink, L + 3)


def drop(cx, cy, r):
    """A raindrop: round foot, pointed top."""
    return ccw([(cx + math.cos(a) * r, cy + math.sin(a) * r) for a in [math.radians(d) for d in range(-30, 211, 30)]] + [(cx, cy + r * 2.2)])
