"""Shared shapes for the map asset upgrade pass, batch H (kit-arctic, kit-resort, kit-scrapyard, kit-seabase).

Two of these kits draw on kit_base.Kit (resort, scrapyard), two on the PM hull-mode model of fam_kit_smallcity
(arctic, seabase). `kk(obj)` gives both the kit_base.Kit interface (bx / bxr / cyl / sph / beam / poly / qx-qz /
hullp / push / pop, `ink=False` = no outline shell), so every helper here, and the batch C / D / E ones
(timber_crate, tyre, pallet, solid ...), draws into either. Small props get real sub-parts: rolled rims and hoops on
drums, lips and label bands on cans, taped flaps on cartons, chamfers on cases, rounded pads on furniture, faceted
shard clusters for ice and drift lobes with a cornice for snow. Fine detail is passed ink=False. Nothing here moves a
piece's origin, footprint, sockets or collision boxes.
"""
import math

import bmesh
from mathutils import Matrix, Vector


# ---------------------------------------------------------------------------------------------- the adapter
class PMK:
    """kit_base.Kit interface over a PM / AM / SM model (hull modes): ink=True -> 'full' shell, ink=False -> 'none'."""

    def __init__(self, m):
        self.m = m
        self.stack = []

    @staticmethod
    def _h(ink):
        return 'full' if ink is True else ('none' if ink is False else ink)

    def push(self, x, y, deg=0.0, z=0.0, sz=1.0, s=1.0):
        self.stack.append(self.m.parent)
        self.m.parent = self.m.parent @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(deg), 4, 'Z') @ Matrix.Diagonal((s, s, sz * s, 1.0))

    def pushm(self, M):
        self.stack.append(self.m.parent)
        self.m.parent = self.m.parent @ M

    def pop(self):
        self.m.parent = self.stack.pop()

    def _mark(self, ink):
        if ink is not True:
            self.m.hmode[self.m.nshape] = self._h(ink)

    def _tag(self, fs, color):
        m = self.m
        m.nshape += 1
        for f in fs:
            f[m.shape] = m.nshape
            f.normal_update()
            f.material_index = m.pal.index(color(f) if callable(color) else color)

    def bx(self, x0, x1, y0, y1, z0, z1, c, ink=True, bevel=False, cull=''):
        return self.m.bx(x0, x1, y0, y1, z0, z1, c, hull=self._h(ink), bevel=bevel, cull=cull)

    def bxr(self, cx, cy, cz, sx, sy, sz, c, rot=(0, 0, 0), ink=True):
        self.m.cur = self._h(ink)
        f = self.m.box((cx, cy, cz), (sx, sy, sz), c, rot=rot, bevel=False)
        self.m.cur = 'full'
        return f

    def cyl(self, x, y, z, r1, r2, h, c, seg=8, ink=True, bevel=False, rot=(0, 0, 0), caps=True):
        return self.m.cy((x, y, z), r1, r2, h, c, seg=seg, rot=rot, bevel=bevel, caps=caps, hull=self._h(ink))

    def sph(self, x, y, z, r, c, seg=(6, 4), scale=(1, 1, 1), ink=True):
        return self.m.sp((x, y, z), r, c, seg=seg, scale=scale, hull=self._h(ink))

    def beam(self, a, b, t, c, ink=True):
        return self.m.bm_(a, b, t, c, hull=self._h(ink))

    def poly(self, pts, c, normal):
        m = self.m
        vs = [m.bm.verts.new(m.parent @ Vector(p)) for p in pts]
        f = m.bm.faces.new(vs)
        f.normal_update()
        if f.normal.dot(m.parent.to_3x3() @ Vector(normal)) < 0:
            f.normal_flip()
        m.nshape += 1
        f[m.shape] = m.nshape
        f.material_index = m.pal.index(c)
        m.hmode[m.nshape] = 'none'
        return f

    def qy(self, x0, x1, z0, z1, y, s, c):
        self.poly([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], c, (0, s, 0))

    def qx(self, y0, y1, z0, z1, x, s, c):
        self.poly([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], c, (s, 0, 0))

    def qz(self, x0, x1, y0, y1, z, s, c):
        self.poly([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], c, (0, 0, s))

    def hullp(self, pts, color, ink=True):
        m = self.m
        P = m.parent
        vs = [m.bm.verts.new(P @ Vector(p)) for p in pts]
        res = bmesh.ops.convex_hull(m.bm, input=vs)
        junk = list({g for g in res['geom_interior'] + res['geom_unused'] if isinstance(g, bmesh.types.BMVert)})
        if junk:
            bmesh.ops.delete(m.bm, geom=junk, context='VERTS')
        fs = [g for g in res['geom'] if isinstance(g, bmesh.types.BMFace) and g.is_valid]
        bmesh.ops.recalc_face_normals(m.bm, faces=fs)
        self._tag(fs, color)
        self._mark(ink)
        return fs


class KitK:
    """thin wrapper adding pushm() / cull to a kit_base.Kit (everything else passes through)"""

    def __init__(self, k):
        self.__dict__['k'] = k

    def __getattr__(self, n):
        return getattr(self.k, n)

    def __setattr__(self, n, v):
        setattr(self.k, n, v)

    def bx(self, x0, x1, y0, y1, z0, z1, c, ink=True, bevel=False, cull=''):
        return self.k.bx(x0, x1, y0, y1, z0, z1, c, ink=ink, bevel=bevel)

    def pushm(self, M):
        self.k.stack.append(self.k.m.parent)
        self.k.m.parent = self.k.m.parent @ M
        if hasattr(self.k, '_sync'):
            self.k._sync()

    def pop(self):
        self.k.pop()


def kk(obj):
    """the kit_base.Kit interface for a Kit or a PM-family model"""
    if isinstance(obj, (PMK, KitK)):
        return obj
    return KitK(obj) if hasattr(obj, 'finish') and hasattr(obj, '_mark') else PMK(obj)


def solid(k, verts, faces, color, ink=True):
    """a closed mesh (verts in the current frame, faces as index lists) as one shape, normals made outward"""
    m = k.m
    P = m.parent
    vs = [m.bm.verts.new(P @ Vector(p)) for p in verts]
    fs = []
    for f in faces:
        try:
            fs.append(m.bm.faces.new([vs[i] for i in f]))
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(m.bm, faces=fs)
    k._tag(fs, color)
    k._mark(ink)
    return fs


def _axis(axis):
    """matrix turning local +Z onto the given axis ('x', 'y', '-y' ...)"""
    return {'z': Matrix.Identity(4), 'x': Matrix.Rotation(math.radians(90), 4, 'Y'), '-x': Matrix.Rotation(math.radians(-90), 4, 'Y'),
            'y': Matrix.Rotation(math.radians(-90), 4, 'X'), '-y': Matrix.Rotation(math.radians(90), 4, 'X')}[axis]


# ---------------------------------------------------------------------------------------------- primitives
def band(k, x, y, z0, r_in, r_out, h, c, seg=12, ink=False, axis='z'):
    """a closed annular ring (a rolled rim, a hoop, a flange, a gasket) round the local axis, from z0 up h"""
    M = Matrix.Translation((x, y, 0)) @ _axis(axis)
    pts = []
    for (r, z) in ((r_in, z0), (r_out, z0), (r_out, z0 + h), (r_in, z0 + h)):
        for i in range(seg):
            a = i / seg * 2 * math.pi
            pts.append(tuple(M @ Vector((math.cos(a) * r, math.sin(a) * r, z))))
    faces = []
    for q in range(4):
        a0, a1 = q * seg, ((q + 1) % 4) * seg
        for i in range(seg):
            j = (i + 1) % seg
            faces.append((a0 + i, a0 + j, a1 + j, a1 + i))
    return solid(k, pts, faces, c, ink)


def cbox(k, x0, x1, y0, y1, z0, z1, c, ch=0.02, ink=True, top=True):
    """a box with chamfered edges (a hull of 24 points); top=False keeps the top edges sharp (a lid sits there)"""
    ch = min(ch, (x1 - x0) * 0.3, (y1 - y0) * 0.3, (z1 - z0) * 0.3)
    pts = []
    for x, sx in ((x0, 1), (x1, -1)):
        for y, sy in ((y0, 1), (y1, -1)):
            for z, sz in ((z0, 1), (z1, -1)):
                c_ = ch if (top or sz > 0) else 0.0
                pts += [(x + sx * ch, y + sy * ch, z), (x, y + sy * ch, z + sz * c_), (x + sx * ch, y, z + sz * c_)]
    return k.hullp(pts, c, ink=ink)


def ccyl(k, x, y, z0, r, h, c, ch=0.02, seg=12, ink=True, axis='z', r_top=None, top=True, bottom=True):
    """a cylinder (or frustum, r_top) with chamfered rims (a hull of four rings) along the local axis"""
    rt = r if r_top is None else r_top
    ch = min(ch, h * 0.3, r * 0.3)
    M = Matrix.Translation((x, y, 0)) @ (_axis(axis) if axis != 'z' else Matrix.Identity(4))
    rings = [(r - ch if bottom else r, z0), (r, z0 + (ch if bottom else 0)), (rt, z0 + h - (ch if top else 0)), (rt - ch if top else rt, z0 + h)]
    pts = []
    for (rr, z) in rings:
        for i in range(seg):
            a = (i + 0.5) / seg * 2 * math.pi
            pts.append(tuple(M @ Vector((math.cos(a) * rr, math.sin(a) * rr, z))))
    return k.hullp(pts, c, ink=ink)


def tube_path(k, pts, r, c, seg=6, ink=True, caps=True):
    """a round tube along a polyline of points (one shape; mitred rings at the bends)"""
    rings = []
    n = len(pts)
    for i, p in enumerate(pts):
        a = Vector(pts[max(0, i - 1)])
        b = Vector(pts[min(n - 1, i + 1)])
        t = (b - a).normalized()
        up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
        u = t.cross(up).normalized()
        v = t.cross(u).normalized()
        rings.append([tuple(Vector(p) + (u * math.cos(j / seg * 2 * math.pi) + v * math.sin(j / seg * 2 * math.pi)) * r) for j in range(seg)])
    verts = [q for ring in rings for q in ring]
    faces = []
    for i in range(n - 1):
        for j in range(seg):
            j2 = (j + 1) % seg
            faces.append((i * seg + j, i * seg + j2, (i + 1) * seg + j2, (i + 1) * seg + j))
    if caps:
        faces.append(tuple(reversed(range(seg))))
        faces.append(tuple((n - 1) * seg + j for j in range(seg)))
    return solid(k, verts, faces, c, ink)


def bulge_box(k, x0, x1, y0, y1, z0, z1, c, b=0.012, ink=True):
    """a slightly bellied box (a filled carton, a sack-like bale): the face centres pushed out by b"""
    cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
    pts = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    pts += [(x0 - b, cy, cz), (x1 + b, cy, cz), (cx, y0 - b, cz), (cx, y1 + b, cz), (cx, cy, z1 + b * 0.5)]
    return k.hullp(pts, c, ink=ink)


# ---------------------------------------------------------------------------------------------- containers
def drum(k, x, y, z0, r, h, body, rim, lid=None, label=None, hoops=True, bungs=True, seg=12, ink=True, hoop_dz=0.0):
    """a 200 l steel drum: a chamfered body, rolled chimes standing proud at top and bottom, two rolling hoops, the
    lid recessed inside the top chime with a bung and a vent, an optional label band"""
    k.cyl(x, y, z0 + 0.004, r, r, h - 0.016, body, seg=seg, ink=ink)
    k.cyl(x, y, z0, r + 0.01, r + 0.01, 0.03, rim, seg=seg, ink=False, caps=False)    # bottom chime
    k.cyl(x, y, z0 + h - 0.03, r + 0.01, r + 0.01, 0.034, rim, seg=seg, ink=False, caps=False)   # top chime, past the lid
    if hoops:   # rolling hoops: open rings standing proud of the body
        for f in (0.34, 0.66):
            k.cyl(x, y, z0 + h * f - 0.014 + hoop_dz, r + 0.012, r + 0.012, 0.028, rim if label is None else body, seg=seg, ink=False, caps=False)
    if label:
        k.cyl(x, y, z0 + h * 0.42, r + 0.004, r + 0.004, h * 0.2, label, seg=seg, ink=False, caps=False)
    zt = z0 + h
    if lid:   # the lid's pressed ring, painted on the body's top
        k.poly([(x + math.cos(i / 8 * 2 * math.pi) * (r - 0.05), y + math.sin(i / 8 * 2 * math.pi) * (r - 0.05), zt - 0.009) for i in range(8)], lid, (0, 0, 1))
    if bungs:
        k.cyl(x + r * 0.55, y + r * 0.2, zt - 0.012, 0.034, 0.03, 0.03, rim, seg=6, ink=False)


def drum_lying(k, x, y, z0, r, h, deg, body, rim, label=None, seg=12):
    """a drum on its side along local X turned deg about Z (its centre at x, y; resting on z0)"""
    k.pushm(Matrix.Translation((x, y, z0 + r)) @ Matrix.Rotation(math.radians(deg), 4, 'Z') @ Matrix.Rotation(math.radians(90), 4, 'Y'))
    drum(k, 0.0, 0.0, -h / 2, r, h, body, rim, label=label, bungs=False, seg=seg)
    k.pop()


def can(k, x, y, z0, r, h, body, lip, label=None, seg=6, ink=False, bottom=False):
    """a tin can: a rolled lip round the lid (and the base), a label band"""
    k.cyl(x, y, z0, r, r, h - 0.006, body, seg=seg, ink=ink)
    if bottom:
        band(k, x, y, z0 + 0.003, r * 0.9, r + 0.004, 0.009, lip, seg=seg)
    k.cyl(x, y, z0 + h - 0.012, r + 0.004, r + 0.004, 0.012, lip, seg=seg, ink=False, caps=False)
    if label:
        k.cyl(x, y, z0 + h * 0.22, r + 0.003, r + 0.003, h * 0.52, label, seg=seg, ink=False, caps=False)


def jar(k, x, y, z0, r, h, body, cap, seg=8, ink=False):
    """a jar / bottle: a rounded body, shoulder, neck and a screw cap"""
    ccyl(k, x, y, z0, r, h * 0.72, body, ch=r * 0.25, seg=seg, ink=ink)
    k.cyl(x, y, z0 + h * 0.72, r * 0.9, r * 0.5, h * 0.12, body, seg=seg, ink=ink)
    k.cyl(x, y, z0 + h * 0.83, r * 0.52, r * 0.52, h * 0.17, cap, seg=seg, ink=ink)


def carton(k, x0, x1, y0, y1, z0, z1, card, tape, label=None, ink=True):
    """a filled cardboard box: a slightly bellied body, the top flaps' seam with a tape strip running over it and
    down both ends, a shipping label on the front"""
    bulge_box(k, x0, x1, y0, y1, z0, z1, card, b=min(0.012, (z1 - z0) * 0.05), ink=ink)
    cx = (x0 + x1) / 2
    w = min(0.05, (x1 - x0) * 0.12)
    zt = z1 + 0.009
    k.bx(cx - w / 2, cx + w / 2, y0 + 0.004, y1 - 0.004, z1 - 0.004, zt, tape, ink=False)         # tape over the seam
    for yy, s in ((y0, -1), (y1, 1)):                                                              # down the ends
        ya, yb = sorted((yy + s * 0.004, yy - s * 0.01))
        k.bx(cx - w / 2, cx + w / 2, ya, yb, z1 - (z1 - z0) * 0.3, z1 - 0.006, tape, ink=False)
    if label:
        lw, lh = (x1 - x0) * 0.32, (z1 - z0) * 0.26
        lx = x0 + (x1 - x0) * 0.3
        lz = z0 + (z1 - z0) * 0.42
        k.bx(lx - lw / 2, lx + lw / 2, y0 - 0.006, y0 + 0.01, lz, lz + lh, label, ink=False)


def steel_case(k, x0, x1, y0, y1, z0, z1, body, trim, latch, ink=True, ribs=2):
    """a ribbed steel transport case: chamfered body, a lid split line with a proud lip, pressed ribs on the long
    faces, two latches on the front and fold-down end handles"""
    cbox(k, x0, x1, y0, y1, z0, z1, body, ch=0.025, ink=ink)
    zl = z0 + (z1 - z0) * 0.72
    k.bx(x0 - 0.006, x1 + 0.006, y0 - 0.006, y1 + 0.006, zl - 0.012, zl + 0.012, trim, ink=False)        # lid lip
    for s, yy in ((-1, y0), (1, y1)):
        ya, yb = sorted((yy + s * 0.008, yy - s * 0.004))
        for i in range(ribs):
            zz = z0 + (zl - z0) * (i + 1) / (ribs + 1)
            k.bx(x0 + 0.06, x1 - 0.06, ya, yb, zz - 0.015, zz + 0.015, trim, ink=False)
    for xx in (x0 + (x1 - x0) * 0.25, x1 - (x1 - x0) * 0.25):                                          # latches
        k.bx(xx - 0.035, xx + 0.035, y0 - 0.02, y0 + 0.004, zl - 0.06, zl + 0.04, latch, ink=False)
    for s, xx in ((-1, x0), (1, x1)):                                                                   # end handles
        cy = (y0 + y1) / 2
        xa, xb = sorted((xx + s * 0.026, xx - s * 0.004))
        k.bx(xa, xb, cy - 0.09, cy + 0.09, zl - 0.07, zl - 0.045, latch, ink=False)


def gas_cylinder(k, x, y, z0, r, h, body, collar, valve, seg=10, ink=True):
    """a gas bottle: a rounded shoulder, a collar ring, the valve with its guard cap"""
    k.cyl(x, y, z0, r * 0.94, r, 0.03, body, seg=seg, ink=ink)
    k.cyl(x, y, z0 + 0.03, r, r, h * 0.78 - 0.03, body, seg=seg, ink=ink)
    k.cyl(x, y, z0 + h * 0.78, r, r * 0.42, h * 0.12, body, seg=seg, ink=ink)
    band(k, x, y, z0 + h * 0.6, r - 0.01, r + 0.006, 0.03, collar, seg=seg)
    k.cyl(x, y, z0 + h * 0.9, r * 0.3, r * 0.3, h * 0.05, collar, seg=8, ink=False)
    k.cyl(x, y, z0 + h * 0.95 - 0.002, r * 0.16, r * 0.16, h * 0.05, valve, seg=6, ink=False)
    k.cyl(x + r * 0.16, y, z0 + h * 0.965, 0.012, 0.012, r * 0.25, valve, seg=5, ink=False, rot=(0, 90, 0))


# ---------------------------------------------------------------------------------------------- furniture
def pad(k, x0, x1, y0, y1, z0, z1, c, ch=0.03, ink=True):
    """an upholstered pad (seat, back, mattress): a box whose top edges round off and whose top crowns a little"""
    ch = min(ch, (z1 - z0) * 0.45, (x1 - x0) * 0.3, (y1 - y0) * 0.3)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    pts = []
    for x in (x0, x1):
        for y in (y0, y1):
            pts.append((x, y, z0))
            pts.append((x, y, z1 - ch))
            pts.append((x + (ch if x == x0 else -ch), y + (ch if y == y0 else -ch) * 0.5, z1))
            pts.append((x + (ch if x == x0 else -ch) * 0.5, y + (ch if y == y0 else -ch), z1))
    for u in (0.25, 0.5, 0.75):   # the stuffed top crowns a little toward the middle
        for v in (0.3, 0.7):
            pts.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, z1 + ch * 0.3))
    pts += [(cx, cy, z1 + ch * 0.35), (cx, y0 + ch * 0.4, z1 - ch * 0.1), (cx, y1 - ch * 0.4, z1 - ch * 0.1)]
    return k.hullp(pts, c, ink=ink)


def pillow(k, cx, cy, z0, hx, hy, h, c, ink=True):
    """a bed pillow: a plump lens with pinched corners"""
    pts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            pts.append((cx + sx * hx, cy + sy * hy, z0 + h * 0.25))
            pts.append((cx + sx * hx * 0.8, cy + sy * hy * 0.75, z0 + h * 0.75))
            pts.append((cx + sx * hx * 0.85, cy + sy * hy * 0.8, z0))
    pts += [(cx + sx * hx * 0.98, cy, z0 + h * 0.4) for sx in (-1, 1)] + [(cx, cy + sy * hy * 0.98, z0 + h * 0.4) for sy in (-1, 1)]
    pts += [(cx, cy, z0 + h)]
    return k.hullp(pts, c, ink=ink)


def tube_leg(k, x, y, z0, z1, r, c, foot=None, seg=6, ink=False):
    """a round tube leg with a rubber foot (or a glide)"""
    k.cyl(x, y, z0 + 0.025, r, r, z1 - z0 - 0.025, c, seg=seg, ink=ink)
    k.cyl(x, y, z0, r * 1.35, r * 1.1, 0.026, foot or c, seg=seg, ink=False)


def boot(k, x, y, deg, c, sole, s=1.0, tall=0.22):
    """a pair-half boot standing on the floor: a moulded sole with a heel, the foot and the shaft, a collar"""
    k.push(x, y, deg)
    L, W = 0.15 * s, 0.055 * s
    k.hullp([(-L, -W * 0.9, 0.0), (L * 0.6, -W, 0.0), (L, -W * 0.6, 0.0), (L, W * 0.6, 0.0), (L * 0.6, W, 0.0), (-L, W * 0.9, 0.0),
             (-L, -W * 0.9, 0.035), (L, -W * 0.6, 0.035), (L, W * 0.6, 0.035), (-L, W * 0.9, 0.035)], sole, ink=True)
    k.hullp([(-L * 0.95, -W * 0.85, 0.03), (L * 0.95, -W * 0.55, 0.03), (L * 0.95, W * 0.55, 0.03), (-L * 0.95, W * 0.85, 0.03),
             (L * 0.7, 0, 0.1 * s), (L * 0.2, -W * 0.8, 0.11 * s), (L * 0.2, W * 0.8, 0.11 * s),
             (-L * 0.85, -W * 0.85, tall * s), (-L * 0.85, W * 0.85, tall * s), (-L * 0.1, -W * 0.85, tall * s), (-L * 0.1, W * 0.85, tall * s)], c, ink=True)
    k.bx(-L * 0.9, -L * 0.05, -W * 0.92, W * 0.92, tall * s - 0.025, tall * s + 0.006, sole, ink=False)
    k.pop()


def plate(k, x, y, z, r, c, rim=None, food=None):
    """a dished plate (foot ring, flared rim) with an optional food heap; z = the table top"""
    k.cyl(x, y, z, r * 0.55, r * 0.55, 0.008, c, seg=10, ink=False)
    k.cyl(x, y, z + 0.008, r * 0.62, r, 0.016, c, seg=12, ink=False)
    if rim:
        k.cyl(x, y, z + 0.0275, r * 0.66, r * 0.66, 0.0015, rim, seg=10, ink=False)
    if food:
        k.hullp([(x + math.cos(a) * r * 0.32, y + math.sin(a) * r * 0.32, z + 0.012) for a in (0, 2.1, 4.2)] +
                [(x + 0.01, y, z + 0.045), (x - r * 0.15, y + r * 0.1, z + 0.03)], food, ink=False)


def mug(k, x, y, z, c, deg=0.0, r=0.04, h=0.09):
    """a mug with a handle"""
    k.cyl(x, y, z, r * 0.9, r, h, c, seg=8, ink=False)
    a = math.radians(deg)
    hx, hy = x + math.cos(a) * (r + 0.018), y + math.sin(a) * (r + 0.018)
    k.bxr(hx, hy, z + h * 0.55, 0.03 if abs(math.cos(a)) > 0.5 else 0.012, 0.012 if abs(math.cos(a)) > 0.5 else 0.03, h * 0.55, c, rot=(0, 0, 0), ink=False)


# ---------------------------------------------------------------------------------------------- snow and ice
def drift(k, rnd, cx, cy, rx, ry, h, cols, wind=0.0, lobes=3, ink=True, sink=0.0):
    """a wind-blown snow drift: a long low tail, a main body whose windward side slopes and whose lee side drops
    under a sharp cornice lip, two or three secondary lobes and loose snow clods. cols: (lit top, side, shade)."""
    def col(f):
        nz = f.normal.z
        return cols[0] if nz > 0.55 else (cols[2] if nz < 0.1 else cols[1])
    ca, sa = math.cos(wind), math.sin(wind)

    def P(u, v, z):
        return (cx + u * ca - v * sa, cy + u * sa + v * ca, z)
    pts = []
    n = 9
    for i in range(n):
        a = i / n * 2 * math.pi + rnd.uniform(-0.15, 0.15)
        u, v = math.cos(a) * rx * rnd.uniform(0.9, 1.05), math.sin(a) * ry * rnd.uniform(0.9, 1.05)
        pts.append(P(u, v, 0.0))
    for i in range(6):                                      # the windward slope (-u) rises gently to the crest
        a = math.pi + (i - 2.5) / 6 * 1.6
        pts.append(P(math.cos(a) * rx * 0.55, math.sin(a) * ry * 0.7, h * rnd.uniform(0.4, 0.55)))
    crest_u = rx * 0.32
    for i in range(5):                                      # the crest line, overhanging the lee side
        v = (i - 2) / 2 * ry * 0.62
        pts.append(P(crest_u + rnd.uniform(-0.05, 0.05) * rx, v, h * (1.0 - 0.25 * abs(i - 2) / 2) * rnd.uniform(0.93, 1.0)))
    fs = k.hullp(pts, col, ink=ink)
    a0 = rnd.uniform(0, 2 * math.pi)
    for i in range(lobes):                                  # secondary lobes round the foot
        a = a0 + i / lobes * 2 * math.pi + rnd.uniform(-0.3, 0.3)
        lr = rnd.uniform(0.32, 0.45)
        lc = (math.cos(a) * rx * 0.72, math.sin(a) * ry * 0.72)
        q = []
        for j in range(7):
            b = j / 7 * 2 * math.pi
            q.append(P(lc[0] + math.cos(b) * rx * lr, lc[1] + math.sin(b) * ry * lr, -0.004 - 0.006 * i - sink))
        for j in range(4):
            b = j / 4 * 2 * math.pi + 0.4
            q.append(P(lc[0] + math.cos(b) * rx * lr * 0.5, lc[1] + math.sin(b) * ry * lr * 0.5, h * rnd.uniform(0.3, 0.5)))
        k.hullp(q, col, ink=ink)
    for i in range(3):                                      # clods
        a = rnd.uniform(0, 2 * math.pi)
        d = rnd.uniform(1.02, 1.2)
        s = rnd.uniform(0.05, 0.1)
        x, y, _ = P(math.cos(a) * rx * d, math.sin(a) * ry * d, 0)
        k.hullp([(x + math.cos(b) * s * rnd.uniform(0.7, 1.1), y + math.sin(b) * s * rnd.uniform(0.7, 1.1), -0.02 - 0.009 * i - sink) for b in (0, 2.1, 4.2)] +
                [(x + rnd.uniform(-0.02, 0.02), y, s * 0.9)], cols[0], ink=False)
    return fs


def shard(k, rnd, x, y, z0, r, h, tilt, az, col, n=5, ink=True):
    """one ice crystal: an n-sided prism with a faceted point, leaning `tilt` degrees toward azimuth az (radians)"""
    t = math.radians(tilt)
    dx, dy = math.sin(t) * math.cos(az), math.sin(t) * math.sin(az)
    pts = []
    for i in range(n):
        a = i / n * 2 * math.pi + rnd.uniform(-0.2, 0.2)
        rr = r * rnd.uniform(0.8, 1.0)
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr, z0))
        hh = h * rnd.uniform(0.62, 0.74)
        pts.append((x + math.cos(a) * rr * 0.9 + dx * hh, y + math.sin(a) * rr * 0.9 + dy * hh, z0 + hh * math.cos(t)))
    pts.append((x + dx * h + rnd.uniform(-0.03, 0.03), y + dy * h, z0 + h * math.cos(t)))
    return k.hullp(pts, col, ink=ink)


def shard_cluster(k, rnd, cx, cy, r, h, cols, n=5, ink=True):
    """a cluster of ice crystals: a tall central shard and smaller ones leaning out round it, each a different ice
    colour, their feet sunk a few mm apart; a cracked ice skirt round the foot"""
    shard(k, rnd, cx, cy, -0.02, r * 0.5, h, rnd.uniform(0, 8), rnd.uniform(0, 6.28), cols[0], n=6, ink=ink)
    a0 = rnd.uniform(0, 2 * math.pi)
    for i in range(n - 1):
        a = a0 + i / (n - 1) * 2 * math.pi + rnd.uniform(-0.3, 0.3)
        d = r * rnd.uniform(0.45, 0.65)
        shard(k, rnd, cx + math.cos(a) * d, cy + math.sin(a) * d, -0.025 - 0.004 * i, r * rnd.uniform(0.22, 0.32), h * rnd.uniform(0.35, 0.7),
              rnd.uniform(18, 34), a, cols[(i + 1) % len(cols)], n=5, ink=ink)
    sk = []
    for i in range(8):
        a = i / 8 * 2 * math.pi + rnd.uniform(-0.2, 0.2)
        sk.append((cx + math.cos(a) * r * rnd.uniform(0.85, 1.0), cy + math.sin(a) * r * rnd.uniform(0.85, 1.0), -0.01))
        sk.append((cx + math.cos(a + 0.4) * r * 0.55, cy + math.sin(a + 0.4) * r * 0.55, h * 0.08 * rnd.uniform(0.6, 1.2)))
    k.hullp(sk, cols[-1], ink=ink)


# ---------------------------------------------------------------------------------------------- flags and signs
def cloth_flag(k, x, y, z0, z1, L, c, c2=None, deg=0.0, waves=3, ink=False):
    """a cloth pennant on a pole (pole drawn by the caller): a waving strip of quads from z0..z1 at the pole, tapering
    to a point at L, both faces painted (c on the front, c2 on the back)"""
    k.push(x, y, deg)
    n = waves * 2
    top, bot = [], []
    for i in range(n + 1):
        u = i / n
        off = math.sin(u * math.pi * waves) * 0.05 * u
        zt = z1 - (z1 - z0) * 0.5 * u
        zb = z0 + (z1 - z0) * 0.5 * u - 0.02 * math.sin(u * math.pi)
        top.append((L * u, off, zt))
        bot.append((L * u, off, zb))
    for i in range(n):
        q = [bot[i], bot[i + 1], top[i + 1], top[i]]
        k.poly(q, c, (0, -1, 0))
        k.poly([(p[0], p[1] + 0.003, p[2]) for p in q], c2 or c, (0, 1, 0))
    k.pop()


# ---------------------------------------------------------------------------------------------- wall runs
def mitre_rail(k, x0, x1, yf, d, z0, z1, c, emb=0.003, ink=False, corner=0.0):
    """a horizontal rail / plate on a face at y = yf (looking toward -Y), d proud, with its ends mitred at 45 degrees:
    the back runs x0..x1 on the face, the front edge stops d short at each end. Two modules meeting at an inside
    corner then close on the diagonal instead of overlapping (no cross-piece z-fight); in a straight run the
    neighbours' rails meet at the face with a small V joint. corner: how far the face plane stands in front of the
    module's edge plane (a perpendicular module's face is that far inside the module edge); the mitre passes through
    that inside-corner line."""
    a, b = x0 + corner, x1 - corner
    pts = [(x, y, z) for (x, y) in ((a - emb, yf + emb), (b + emb, yf + emb), (a + d, yf - d), (b - d, yf - d)) for z in (z0, z1)]
    return k.hullp(pts, c, ink=ink)


# ---------------------------------------------------------------------------------------------- vehicles and junk
def car_shell(k, body, glass, tire, L=3.6, W=1.7, H=1.1, wheels=4, ink=True):
    """a wrecked car's shell in the current frame (length along Y, front -Y, sitting on z = 0): a lower body with a
    sloped bonnet and boot, a cabin whose sides and screens are glass (by face direction), wheels in the arches"""
    hl, hw = L / 2, W / 2
    zb, zm = 0.22, H * 0.58
    k.hullp([(sx * hw, y, z) for sx in (-1, 1) for (y, z) in ((-hl, zb + 0.1), (-hl + 0.1, zb), (hl - 0.1, zb), (hl, zb + 0.12),
                                                                (-hl, zm - 0.12), (-hl + 0.55, zm), (hl - 0.4, zm), (hl, zm - 0.08))], body, ink=ink)
    cab = [(sx * hw * 0.88, y, zm - 0.02) for sx in (-1, 1) for y in (-hl * 0.45, hl * 0.42)]
    cab += [(sx * hw * 0.72, y, H) for sx in (-1, 1) for y in (-hl * 0.18, hl * 0.25)]
    k.hullp(cab, lambda f: body if f.normal.z > 0.6 else glass, ink=ink)
    for i in range(wheels):
        sx = -1 if i % 2 else 1
        y = (-hl * 0.6) if i < 2 else (hl * 0.6)
        k.cyl(sx * (hw - 0.17), y, 0.3, 0.3, 0.3, 0.2, tire, seg=8, rot=(0, sx * 90, 0), ink=ink)


def joint_flanges(k, r, L, axis, c, seg=12, bolts=None):
    """flange rings standing proud at both ends of a joint drum of radius r and length L centred on the current
    frame's origin along local 'x' or 'y', and a bolt circle on each end face"""
    h = max(0.04, L * 0.07)
    for s in (-1, 1):
        z0 = (L / 2 - h + 0.004) if s > 0 else (-L / 2 - 0.004)
        band(k, 0, 0, z0, r - 0.05, r + 0.045, h, c, seg=seg, axis=axis)
    if bolts:
        M = _axis(axis)
        for s in (-1, 1):
            for i in range(8):
                a = i / 8 * 2 * math.pi
                p = M @ Vector((math.cos(a) * r * 0.62, math.sin(a) * r * 0.62, s * (L / 2 + 0.002)))
                k.cyl(p.x, p.y, p.z, 0.035, 0.03, 0.03, bolts, seg=6, ink=False,
                      rot=(0, s * 90, 0) if axis == 'x' else ((-90 * s, 0, 0) if axis == 'y' else (0, 0, 0)))


def skid(k, x0, x1, y0, y1, h, c, pocket='black', ink=True):
    """a steel equipment skid instead of a slab: two channel runners along X, cross members between them and a
    chequer deck plate on top set back from the edges, fork pockets in the runners' faces"""
    w = min(0.12, (y1 - y0) * 0.15)
    for (a, b) in ((y0, y0 + w), (y1 - w, y1)):
        cbox(k, x0, x1, a, b, 0.0, h, c, ch=0.012, ink=ink)
    n = max(2, int((x1 - x0) / 0.6))
    for i in range(n):
        x = x0 + 0.08 + (x1 - x0 - 0.16) * i / (n - 1)
        k.bx(x - 0.04, x + 0.04, y0 + w - 0.004, y1 - w + 0.004, h * 0.25, h * 0.8, c, ink=False)
    k.bx(x0 + 0.03, x1 - 0.03, y0 + w * 0.5, y1 - w * 0.5, h * 0.8, h * 0.92, c, ink=False)
    for yy, s in ((y0, -1), (y1, 1)):
        for xx in (x0 + (x1 - x0) * 0.25, x1 - (x1 - x0) * 0.25):
            ya, yb = sorted((yy + s * 0.004, yy - s * 0.01))
            k.bx(xx - 0.12, xx + 0.12, ya, yb, h * 0.2, h * 0.7, pocket, ink=False)


def lean_crate(k, hx, hy, h, wood, dark, ink=True):
    """a nailed plank crate for props placed in numbers: a chamfered body, a batten frame round the top and the foot
    (one strip per face), a diagonal brace and two plank seams on the front and back; about a third of
    upgrade_shapes_c.timber_crate's triangles"""
    cbox(k, -hx, hx, -hy, hy, 0.0, h, wood, ch=0.015, ink=ink)
    for (z0, z1) in ((0.012, 0.09), (h - 0.08, h - 0.012)):
        for s in (-1, 1):
            k.bx(-hx + 0.006, hx - 0.006, min(s * hy, s * (hy + 0.012)), max(s * hy, s * (hy + 0.012)), z0, z1, dark, ink=False)
            k.bx(min(s * hx, s * (hx + 0.012)), max(s * hx, s * (hx + 0.012)), -hy + 0.006, hy - 0.006, z0 + 0.004, z1 - 0.004, dark, ink=False)
    for s in (-1, 1):
        y = s * (hy + 0.006)
        k.beam((-hx + 0.06, y, 0.1), (hx - 0.06, y, h - 0.09), 0.05, dark, ink=False)
        for z in (h * 0.4, h * 0.65):
            k.qy(-hx + 0.02, hx - 0.02, z - 0.006, z + 0.006, s * (hy + 0.003), s, dark)
