"""Shared shapes for the map asset upgrade pass, batch K (kit-metro, kit-toyfactory, kit-airfield7, kit-riviera,
kit-observatory).

Two halves:
  * Art: posters, signs, logos, charts, crests and decals drawn as real illustrations instead of a disc and a
    triangle. A drawing is a list of forms in a unit space (u right, v up); every form gets an ink outline layer
    behind it, its fill, a shadow shape (the form cut on its lower-right side) and a highlight shape (a small inset
    copy toward the upper-left), so it reads as a shaded silhouette. Flat parts (lines, stripes, waffle grids) and
    lettering go on top. Each shape is put on the lowest plane above every earlier shape it overlaps, 3 mm a plane,
    so layers never share a plane (ib_lib.check_zfight) and the stack stays thin. `poster` adds the backing card
    and a moulded frame round it.
  * Props: small helpers for the bodies that were single blocks (chamfered cabinets, tube legs, handles, screens,
    solid rings, cans, bottles, cups).

Every shape draws into a "K": a kit_base.Kit (Kit.poly / bx / cyl / hullp / beam with ink=) or a PM model wrapped by
upgrade_shapes_f.PMX (box helpers with ink= mapped to hull modes). Fine detail is drawn ink=False. Nothing here
moves a piece's origin, footprint, sockets or collision."""
import math

from mathutils import Vector

import ib_text
import upgrade_shapes_i as UI
import upgrade_shapes_f as UF

cbox, slab_top, round_leg, wall_strip, framed_sign, louvre, screen = (UI.cbox, UI.slab_top, UI.round_leg, UI.wall_strip,
                                                                     UI.framed_sign, UI.louvre, UI.screen)
PMX = UF.PMX
LAYER = 0.003

# the office-style Kit (fam_kit_office.Kit: kit-spire / kit-hotel / kit-riviera) has no hullp: give it the one the
# office shapes use, so every shape here draws into it too
try:
    import fam_kit_office as _O
    import of_shapes as _OS
    if not hasattr(_O.Kit, 'hullp'):
        _O.Kit.hullp = lambda self, pts, color, ink=True: _OS.hullp(self, pts, color, ink)
except ImportError:
    pass


# ============================================================================================== 2D geometry
def circ(cx, cy, rx, ry=None, n=16, a0=0.0):
    ry = rx if ry is None else ry
    return [(cx + math.cos(a0 + i / n * 2 * math.pi) * rx, cy + math.sin(a0 + i / n * 2 * math.pi) * ry) for i in range(n)]


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def rrect(x0, y0, x1, y1, r, n=3):
    """a rectangle with rounded corners (n points a corner)"""
    r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
    out = []
    for (cx, cy, a0) in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            out.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    return out


def rot(pts, a, cx=0.0, cy=0.0):
    c, s = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for (x, y) in pts]


def move(pts, dx, dy, s=1.0, sy=None):
    sy = s if sy is None else sy
    return [(x * s + dx, y * sy + dy) for (x, y) in pts]


def star(cx, cy, r0, r1, n=5, a0=math.pi / 2):
    return [(cx + math.cos(a0 + i * math.pi / n) * (r0 if i % 2 == 0 else r1), cy + math.sin(a0 + i * math.pi / n) * (r0 if i % 2 == 0 else r1))
            for i in range(2 * n)]


def scallop(cx, cy, r, bumps=7, depth=0.12, n=4, a0=0.0, sy=1.0):
    """a bumpy round edge (a scoop, a cloud, a bush): `bumps` lobes"""
    out = []
    for i in range(bumps * n):
        a = a0 + i / (bumps * n) * 2 * math.pi
        k = 1.0 - depth + depth * abs(math.sin(math.pi * (i % n) / n + math.pi / (2 * n)))
        out.append((cx + math.cos(a) * r * k, cy + math.sin(a) * r * k * sy))
    return out


def centroid(pts):
    a = 0.0
    cx = cy = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        c = x0 * y1 - x1 * y0
        a += c
        cx += (x0 + x1) * c
        cy += (y0 + y1) * c
    if abs(a) < 1e-9:
        return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
    return (cx / (3 * a), cy / (3 * a))


def area(pts):
    return 0.5 * sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))


def ccw(pts):
    return pts if area(pts) > 0 else pts[::-1]


def grow(pts, d):
    """offset a simple polygon outward by d (mitred, clamped): the ink outline behind a form"""
    p = ccw(pts)
    n = len(p)
    out = []
    for i in range(n):
        a, b, c = Vector(p[i - 1]), Vector(p[i]), Vector(p[(i + 1) % n])
        e0 = (b - a)
        e1 = (c - b)
        if e0.length < 1e-9 or e1.length < 1e-9:
            out.append(tuple(b))
            continue
        n0 = Vector((e0.y, -e0.x)).normalized()
        n1 = Vector((e1.y, -e1.x)).normalized()
        m = (n0 + n1)
        if m.length < 1e-6:
            m = n0
        m.normalize()
        k = 1.0 / max(0.35, m.dot(n0))
        q = b + m * d * min(k, 2.5)
        out.append((q.x, q.y))
    return out


def hull2(pts):
    pts = sorted(set((round(x, 6), round(y, 6)) for x, y in pts))
    if len(pts) < 3:
        return pts

    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def clip_half(pts, nx, ny, d):
    """the part of a polygon where nx*x + ny*y >= d (Sutherland-Hodgman against one line)"""
    out = []
    for i in range(len(pts)):
        p, q = pts[i], pts[(i + 1) % len(pts)]
        fp, fq = nx * p[0] + ny * p[1] - d, nx * q[0] + ny * q[1] - d
        if fp >= 0:
            out.append(p)
        if (fp >= 0) != (fq >= 0):
            t = fp / (fp - fq)
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out if len(out) >= 3 else None


def clip_convex(pts, win):
    """pts clipped by a convex window (both ccw)"""
    win = ccw(win)
    out = pts
    for i in range(len(win)):
        a, b = win[i], win[(i + 1) % len(win)]
        nx, ny = -(b[1] - a[1]), b[0] - a[0]
        out = clip_half(out, nx, ny, nx * a[0] + ny * a[1])
        if not out:
            return None
    return out


def _bbox(p):
    xs, ys = [q[0] for q in p], [q[1] for q in p]
    return min(xs), min(ys), max(xs), max(ys)


def overlap(a, b):
    ba, bb = _bbox(a), _bbox(b)
    if ba[2] <= bb[0] + 1e-6 or bb[2] <= ba[0] + 1e-6 or ba[3] <= bb[1] + 1e-6 or bb[3] <= ba[1] + 1e-6:
        return False
    c = clip_convex(ccw(hull2(a)), hull2(b))
    return bool(c) and abs(area(c)) > 1e-7


# ============================================================================================== drawing into a K
def _poly3(K, pts, c, n):
    """one flat outline-free polygon (a Kit's poly, or parking_base.poly for a PM model behind PMX)"""
    if isinstance(K, PMX):
        import parking_base
        parking_base.poly(K.m, pts, c, n)
    elif hasattr(K, 'poly'):
        K.poly(pts, c, n)
    else:
        K.k.poly(pts, c, n)      # an OKit


def _text_target(K):
    if isinstance(K, PMX):
        return K.m
    if hasattr(K, 'k') and not hasattr(K, 'flat'):
        return K.k
    return K


class Art:
    """A drawing in unit space. form(): a shaded silhouette (outline, fill, shadow, highlight); flat(): a plain
    shape (a line, a stripe, a grid bar, a star) drawn as given; word(): lettering. Shapes stack in call order."""

    def __init__(self, ink='black', outline=0.035, maxpts=12):
        self.maxpts = maxpts
        self.ink = ink
        self.ol = outline
        self.items = []

    def form(self, pts, c, lo=None, hi=None, ol=True, light=(-0.55, 0.65), sh=0.32, hs=0.3):
        """a form: ink outline (ol), fill c, shadow lo on the side away from the light, highlight hi toward it"""
        pts = ccw(pts)
        if ol:
            self.items.append(('p', grow(pts, self.ol), self.ink))
        self.items.append(('p', pts, c))
        lx, ly = light
        L = math.hypot(lx, ly)
        lx, ly = lx / L, ly / L
        if lo:
            # the far side: cut the form by a line across it, keep the part away from the light
            proj = [-(lx * x + ly * y) for (x, y) in pts]
            p0, p1 = min(proj), max(proj)
            d = p1 - (p1 - p0) * sh
            s = clip_half(pts, -lx, -ly, d)
            if s:
                self.items.append(('p', s, lo))
        if hi:
            cx, cy = centroid(pts)
            x0, y0, x1, y1 = _bbox(pts)
            r = min(x1 - x0, y1 - y0)
            ax, ay = cx + lx * r * 0.22, cy + ly * r * 0.22
            h = [(ax + (x - cx) * hs, ay + (y - cy) * hs) for (x, y) in pts]
            hc = clip_convex(h, hull2(pts)) if len(pts) > 2 else h
            if hc:
                self.items.append(('p', hc, hi))
        return pts

    def flat(self, pts, c, ol=False):
        if ol:
            self.items.append(('p', grow(ccw(pts), self.ol * 0.7), self.ink))
        self.items.append(('p', ccw(pts), c))

    def line(self, a, b, w, c, ol=False):
        """a straight stroke from a to b, w wide"""
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L * w / 2, dx / L * w / 2
        self.flat([(a[0] - nx, a[1] - ny), (b[0] - nx, b[1] - ny), (b[0] + nx, b[1] + ny), (a[0] + nx, a[1] + ny)], c, ol=ol)

    def path(self, pts, w, c, ol=False):
        """a stroke along a polyline as one polygon (gentle curves: staff lines, steam, routes)"""
        L, R = [], []
        n = len(pts)
        for i in range(n):
            a = pts[max(0, i - 1)]
            b = pts[min(n - 1, i + 1)]
            dx, dy = b[0] - a[0], b[1] - a[1]
            d = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / d * w / 2, dx / d * w / 2
            L.append((pts[i][0] + nx, pts[i][1] + ny))
            R.append((pts[i][0] - nx, pts[i][1] - ny))
        self.flat(L + R[::-1], c, ol=ol)

    def word(self, text, u, v, cap, c, font='display', maxw=None, align='c', shadow=None):
        self.items.append(('t', (text, u, v, cap, font, maxw, align, shadow), c))

    def draw(self, K, cx, cz, y, s, scale=None, face=-1, sx=None, clip=None):
        """paint on the plane y facing face*Y, unit (0, 0) at (cx, cz), 1 unit = s metres (sx: horizontal scale).
        clip (xa, xb): keep only that x range of the piece (a picture over several wall modules; face -1 only).
        Returns the plane just in front of the top layer."""
        sx = s if sx is None else sx
        f = face
        planes = []          # (polygon, level)
        top = 0
        for kind, data, c in self.items:
            if kind == 'p':
                if len(data) > self.maxpts and len(hull2(data)) >= len(data) - 1:
                    st = int(math.ceil(len(data) / self.maxpts))      # a convex round shape: fewer points
                    data = data[::st]
                lv = 1 + max([l for (q, l) in planes if overlap(q, data)] or [0])
                planes.append((data, lv))
                top = max(top, lv)
                yy = y + f * LAYER * lv
                xz = [(cx - f * u * sx, cz + v * s) for (u, v) in data]
                if clip:
                    xz = clip_half(xz, 1, 0, clip[0])
                    xz = xz and clip_half(xz, -1, 0, -clip[1])
                    if not xz or abs(area(xz)) < 1e-6:
                        continue
                _poly3(K, [(x, yy, z) for (x, z) in xz], c, (0, f, 0))
            else:
                text, u, v, cap, font, maxw, align, shadow = data
                lv = top + 1
                top = lv
                yy = y + f * LAYER * lv
                xt = cx - f * u * sx
                wd = ib_text.draw(_text_target(K), text, xt, yy, cz + v * s, cap * s, c, face='y-' if f < 0 else 'y+',
                             font=font, maxw=maxw * sx if maxw else None, align=align, valign='m',
                             clip=(clip[0] - xt, clip[1] - xt) if clip else None)
                hw = wd / sx
                u0 = {'c': u - hw / 2, 'l': u, 'r': u - hw}[align]
                planes.append((rect(u0, v - cap * 0.6, u0 + hw, v + cap * 0.6), lv))
        return y + f * LAYER * (top + 1)


def frame(K, x0, x1, z0, z1, y, face, c, w=0.035, d=0.022, inner=None, ink=False, sides='btlr', clip=None):
    """a moulded picture / poster frame on the plane y (face -1: toward -Y): mitred rails with a bevelled ridge, an
    inner lip in `inner` 3 mm proud of the card. sides: which rails; clip (xa, xb): cut the rails to that x range
    (a frame over several wall modules)"""
    f = face
    yb = y - f * 0.003          # embedded 3 mm into the card behind
    yo = y + f * d
    ym = y + f * d * 0.55
    rails = {'b': ((x0 - w, z0 - w), (x1 + w, z0 - w), (x1, z0), (x0, z0)),
             'r': ((x1 + w, z0 - w), (x1 + w, z1 + w), (x1, z1), (x1, z0)),
             't': ((x1 + w, z1 + w), (x0 - w, z1 + w), (x0, z1), (x1, z1)),
             'l': ((x0 - w, z1 + w), (x0 - w, z0 - w), (x0, z0), (x0, z1))}
    xa, xb = clip if clip else (-1e9, 1e9)
    for side in sides:
        o0, o1, i1, i0 = rails[side]
        quad = [o0, o1, i1, i0]
        ridge = [((o0[0] + i0[0]) / 2, (o0[1] + i0[1]) / 2), ((o1[0] + i1[0]) / 2, (o1[1] + i1[1]) / 2)]
        if clip:
            quad = [(min(max(x, xa), xb), z) for (x, z) in quad]
            ridge = [(min(max(x, xa), xb), z) for (x, z) in ridge]
            if max(q[0] for q in quad) - min(q[0] for q in quad) < 0.002:
                continue
        pts = [(x, yb, z) for (x, z) in quad] + [(x, ym, z) for (x, z) in quad] + [(x, yo, z) for (x, z) in ridge]
        K.hullp(pts, c, ink=ink)
    if inner:
        t = 0.008
        for (a, b, c0, c1) in ((x0, x1, z0, z0 + t), (x0, x1, z1 - t, z1), (x0, x0 + t, z0 + t, z1 - t), (x1 - t, x1, z0 + t, z1 - t)):
            a, b = max(a, xa), min(b, xb)
            if b - a > 0.002:
                K.bx(a, b, *sorted((y - f * 0.002, y + f * 0.004)), c0, c1, inner, ink=False)
    return y


def poster(K, art, x0, x1, z0, z1, y, face=-1, card='paper', frame_c='steelD', back=None, w=0.035, d=0.024,
           scale=None, cx=None, cz=None, inner=None):
    """a framed poster on the plane y (face -1: toward -Y): a backing board (back colour, 12 mm), the card 3 mm in front,
    the art on the card, the frame round it. art spans unit -1..1 across the card's smaller half-size by default."""
    f = face
    back = back or frame_c
    if back:
        K.bx(x0 - w, x1 + w, *sorted((y - f * 0.003, y + f * 0.009)), z0 - w, z1 + w, back, ink=False)
    yc = y + f * 0.012
    _poly3(K, [(x0, yc, z0), (x1, yc, z0), (x1, yc, z1), (x0, yc, z1)], card, (0, f, 0))
    s = scale or min(x1 - x0, z1 - z0) / 2
    art.draw(K, (x0 + x1) / 2 if cx is None else cx, (z0 + z1) / 2 if cz is None else cz, yc, s, s, face=f)
    frame(K, x0, x1, z0, z1, yc, f, frame_c, w=w, d=d, inner=inner)


# ============================================================================================== props
def ring_solid(K, cx, cz, r0, r1, y0, y1, c, seg=20, ink=True, axis='y'):
    """a solid ring (a roundel, a wheel rim, a porthole) in the XZ plane between y0 and y1 (axis 'x': YZ plane)"""
    for i in range(seg):
        a0, a1 = i / seg * 2 * math.pi, (i + 1) / seg * 2 * math.pi
        pts = []
        for a in (a0, a1):
            for r in (r0, r1):
                for yy in (y0, y1):
                    u, v = math.cos(a) * r, math.sin(a) * r
                    pts.append((cx + u, yy, cz + v) if axis == 'y' else (yy, cx + u, cz + v))
        K.hullp(pts, c, ink=ink)


def handle(K, x, y, z0, z1, c, face=-1, off=0.04, t=0.018, ink=False):
    """a bar pull handle on a -Y / +Y face: two stand-offs and the grip"""
    f = face
    K.bx(x - t / 2, x + t / 2, *sorted((y - f * 0.003, y + f * off)), z0, z0 + t, c, ink=ink)
    K.bx(x - t / 2, x + t / 2, *sorted((y - f * 0.003, y + f * off)), z1 - t, z1, c, ink=ink)
    K.bx(x - t / 2 - 0.004, x + t / 2 + 0.004, *sorted((y + f * (off - t), y + f * (off + 0.004))), z0 - 0.004, z1 + 0.004, c, ink=ink)


def hhandle(K, x0, x1, y, z, c, face=-1, off=0.04, t=0.018, ink=False):
    """a horizontal bar pull on a -Y / +Y face"""
    f = face
    K.bx(x0, x0 + t, *sorted((y - f * 0.003, y + f * off)), z - t / 2, z + t / 2, c, ink=ink)
    K.bx(x1 - t, x1, *sorted((y - f * 0.003, y + f * off)), z - t / 2, z + t / 2, c, ink=ink)
    K.bx(x0 - 0.004, x1 + 0.004, *sorted((y + f * (off - t), y + f * (off + 0.004))), z - t / 2 - 0.004, z + t / 2 + 0.004, c, ink=ink)


def can(K, x, y, z, r, h, body, band, lid='chrome', seg=8, ink=False):
    """a drinks / food can: a tapered foot, the body, a label band, the rolled lid rim"""
    K.cyl(x, y, z, r * 0.82, r, h * 0.08, lid, seg=seg, ink=ink)
    K.cyl(x, y, z + h * 0.08, r, r, h * 0.82, body, seg=seg, ink=ink)
    K.cyl(x, y, z + h * 0.3, r + 0.003, r + 0.003, h * 0.34, band, seg=seg, ink=False, caps=False)
    K.cyl(x, y, z + h * 0.9, r, r * 0.86, h * 0.1, lid, seg=seg, ink=False)


def bottle(K, x, y, z, r, h, body, cap, label=None, seg=8, ink=False):
    """a bottle: the body, a shoulder, the neck and a cap, a label band"""
    K.cyl(x, y, z, r, r, h * 0.58, body, seg=seg, ink=ink)
    K.cyl(x, y, z + h * 0.58, r, r * 0.38, h * 0.16, body, seg=seg, ink=ink)
    K.cyl(x, y, z + h * 0.74, r * 0.38, r * 0.34, h * 0.18, body, seg=max(5, seg - 2), ink=ink)
    K.cyl(x, y, z + h * 0.9, r * 0.42, r * 0.42, h * 0.1, cap, seg=max(5, seg - 2), ink=False)
    if label:
        K.cyl(x, y, z + h * 0.18, r + 0.003, r + 0.003, h * 0.26, label, seg=seg, ink=False, caps=False)


def cup(K, x, y, z, r, h, c, sleeve=None, lid=None, seg=8, ink=False):
    """a tapered cup with a rolled rim, an optional sleeve and lid"""
    K.cyl(x, y, z, r * 0.74, r, h, c, seg=seg, ink=ink)
    K.cyl(x, y, z + h - 0.006, r + 0.003, r + 0.003, 0.008, c, seg=seg, ink=False, caps=False)
    if sleeve:
        K.cyl(x, y, z + h * 0.35, r * 0.88 + 0.003, r * 0.96 + 0.003, h * 0.35, sleeve, seg=seg, ink=False, caps=False)
    if lid:
        K.cyl(x, y, z + h, r + 0.004, r * 0.8, h * 0.12, lid, seg=seg, ink=False)


def castor(K, x, y, z_top, r, c='black', fork='steelD', ink=False):
    """a swivel castor under a cart / cabinet: the plate, the fork and the wheel (wheel bottom at z 0)"""
    K.bx(x - r * 1.1, x + r * 1.1, y - r * 1.1, y + r * 1.1, z_top - 0.012, z_top, fork, ink=ink)
    K.bx(x - r * 0.7, x + r * 0.7, y - 0.012, y + 0.012, r, z_top - 0.012, fork, ink=ink)
    K.cyl(x - r * 0.45, y, r, r, r, r * 0.9, c, seg=8, rot=(0, 90, 0), ink=ink)


def panel_lines(K, x0, x1, z0, z1, y, face, c, nx=1, nz=1, t=0.01, d=0.004):
    """recessed-look panel joints (proud strips) dividing a -Y / +Y face into nx x nz panels"""
    f = face
    for i in range(1, nx):
        x = x0 + (x1 - x0) * i / nx
        K.bx(x - t / 2, x + t / 2, *sorted((y - f * 0.003, y + f * d)), z0 + 0.005, z1 - 0.005, c, ink=False)
    for j in range(1, nz):
        z = z0 + (z1 - z0) * j / nz
        K.bx(x0 + 0.005, x1 - 0.005, *sorted((y - f * 0.003, y + f * d * 0.75)), z - t / 2, z + t / 2, c, ink=False)


def grille(K, x0, x1, z0, z1, y, face, c, slat=0.012, pitch=0.035, d=0.004, vertical=False):
    """parallel ventilation slots / bars on a -Y / +Y face"""
    f = face
    if vertical:
        n = max(1, int((x1 - x0) / pitch))
        for i in range(n):
            x = x0 + (i + 0.5) * (x1 - x0) / n
            K.bx(x - slat / 2, x + slat / 2, *sorted((y - f * 0.003, y + f * d)), z0, z1, c, ink=False)
    else:
        n = max(1, int((z1 - z0) / pitch))
        for i in range(n):
            z = z0 + (i + 0.5) * (z1 - z0) / n
            K.bx(x0, x1, *sorted((y - f * 0.003, y + f * d)), z - slat / 2, z + slat / 2, c, ink=False)


def screw_heads(K, pts, y, face, c, r=0.009):
    f = face
    for (x, z) in pts:
        K.cyl(x, y - f * 0.002, z, r, r * 0.8, 0.007, c, seg=6, rot=(-90 * f, 0, 0), ink=False)


# ============================================================================================== motifs
# Each adds forms to an Art in unit space, centred on (u, v), size s (about -s..s). Colours are palette names.
def m_sun_sea(A, u, v, s, sun, sun_lo, sun_hi, sea, sea_lo, sea_hi, sail='paper', hull_c='crim'):
    """a holiday view: a rayed sun low over the sea, wave crests, a sailing boat"""
    zs = v + 0.25 * s
    for i in range(10):
        a = i / 10 * 2 * math.pi + 0.15
        r0, r1 = 0.36 * s, 0.56 * s
        A.flat([(u + math.cos(a - 0.1) * r0, zs + math.sin(a - 0.1) * r0), (u + math.cos(a) * r1, zs + math.sin(a) * r1),
                (u + math.cos(a + 0.1) * r0, zs + math.sin(a + 0.1) * r0)], sun, ol=True)
    A.form(circ(u, zs, 0.32 * s, n=18), sun, lo=sun_lo, hi=sun_hi)
    sea_pts = [(u + s, v - s), (u + s, v - s * 0.2)]
    for i in range(8, -1, -1):
        x = u - s + i * s * 0.25
        sea_pts.append((x, v - s * 0.2 + (0.04 * s if i % 2 else 0.0)))
    sea_pts.append((u - s, v - s))
    A.form(sea_pts, sea, ol=False)
    A.flat(rect(u - s, v - s, u + s, v - 0.62 * s), sea_lo)
    for (x0, z0) in ((-0.8, -0.45), (-0.05, -0.68), (0.45, -0.42)):
        A.flat([(u + (x0 + dx) * s, v + (z0 + dz) * s) for (dx, dz) in ((0, 0), (0.12, 0.05), (0.24, 0.0), (0.24, 0.025), (0.12, 0.08), (0, 0.025))], sea_hi)
    bx, bz = u - 0.45 * s, v - 0.12 * s
    A.form([(bx - 0.26 * s, bz), (bx + 0.26 * s, bz), (bx + 0.18 * s, bz - 0.1 * s), (bx - 0.2 * s, bz - 0.1 * s)], hull_c)
    A.form([(bx - 0.02 * s, bz + 0.03 * s), (bx - 0.02 * s, bz + 0.5 * s), (bx - 0.24 * s, bz + 0.05 * s)], sail, lo=sea_hi)
    A.form([(bx + 0.02 * s, bz + 0.03 * s), (bx + 0.02 * s, bz + 0.42 * s), (bx + 0.2 * s, bz + 0.05 * s)], sail, lo=sea_hi)


def m_can(A, u, v, s, body, lo, hi, metal, metal_lo, mark='paper', bubbles=None, tilt=0.18):
    """a soda can, tilted: the body, the rims, a ring pull, a label swoosh, bubbles round it"""
    w, h = 0.32 * s, 0.62 * s

    def rt(p):
        return rot(p, tilt, u, v)
    A.form(rt(rrect(u - w, v - h, u + w, v + h, 0.06 * s)), body, lo=lo, hi=hi)
    A.form(rt([(u - w, v + h - 0.02 * s), (u + w, v + h - 0.02 * s), (u + w * 0.82, v + h + 0.12 * s), (u - w * 0.82, v + h + 0.12 * s)]), metal, lo=metal_lo)
    A.form(rt([(u - w * 0.82, v - h - 0.08 * s), (u + w * 0.82, v - h - 0.08 * s), (u + w, v - h + 0.02 * s), (u - w, v - h + 0.02 * s)]), metal, lo=metal_lo)
    A.flat(rt([(u - w, v - 0.05 * s), (u + w, v + 0.2 * s), (u + w, v + 0.34 * s), (u - w, v + 0.09 * s)]), mark)
    if bubbles:
        for (dx, dz, r) in ((-0.62, 0.5, 0.07), (-0.7, 0.1, 0.05), (0.62, 0.55, 0.06), (0.7, -0.2, 0.08), (-0.55, -0.45, 0.05), (0.5, 0.85, 0.04)):
            A.form(circ(u + dx * s, v + dz * s, r * s, n=10), bubbles, hi=mark, ol=False)


def m_phone(A, u, v, s, case, screen, scr_hi, accent, glow):
    """a smartphone at an angle: the case, the screen with app tiles and a glare band, the camera, signal arcs"""
    w, h = 0.36 * s, 0.7 * s

    def rt(p):
        return rot(p, -0.2, u, v)
    A.form(rt(rrect(u - w, v - h, u + w, v + h, 0.09 * s)), case, lo='black', hi=scr_hi)
    A.flat(rt(rrect(u - w * 0.84, v - h * 0.86, u + w * 0.84, v + h * 0.88, 0.04 * s)), screen)
    for j in range(3):
        for i in range(3):
            x = u - w * 0.55 + i * w * 0.55
            z = v + h * 0.45 - j * h * 0.32
            A.flat(rt(rrect(x - 0.08 * s, z - 0.08 * s, x + 0.08 * s, z + 0.08 * s, 0.025 * s)), (accent, glow, scr_hi)[(i + j) % 3])
    A.flat(rt(circ(u, v + h * 0.93, 0.03 * s, n=8)), 'black')
    for i in range(3):
        r = (0.95 + 0.18 * i) * s
        A.line((u + r * 0.62, v + r * 0.2), (u + r * 0.7, v + r * 0.02), 0.04 * s, glow)


def m_theatre(A, u, v, s, drape, drape_lo, drape_hi, star_c, star_lo, stage='woodD', star_hi='paper'):
    """a stage: swagged curtains either side, a scalloped pelmet, a spotlit star and the boards"""
    A.form([(u - s, v - 0.62 * s), (u + s, v - 0.62 * s), (u + s, v - 0.8 * s), (u - s, v - 0.8 * s)], stage, lo='black')
    A.flat([(u - 0.3 * s, v - 0.62 * s), (u + 0.3 * s, v - 0.62 * s), (u + 0.08 * s, v + 0.7 * s), (u - 0.08 * s, v + 0.7 * s)], star_lo)
    for e in (-1, 1):
        pts = [(u + e * s, v + s), (u + e * 0.35 * s, v + s), (u + e * 0.45 * s, v + 0.2 * s), (u + e * 0.62 * s, v - 0.3 * s),
               (u + e * 0.72 * s, v - 0.62 * s), (u + e * s, v - 0.62 * s)]
        A.form(pts, drape, lo=drape_lo, hi=drape_hi)
        for k in range(3):
            x = u + e * (0.55 + 0.14 * k) * s
            A.line((x, v + 0.9 * s), (x + e * 0.1 * s, v - 0.55 * s), 0.025 * s, drape_lo)
        A.form(circ(u + e * 0.5 * s, v + 0.05 * s, 0.05 * s, n=8), star_c)
    pel = [(u - s, v + s), (u + s, v + s), (u + s, v + 0.74 * s)]
    for i in range(1, 8):
        pel.append((u + s - i * 0.25 * s, v + (0.74 if i % 2 == 0 else 0.64) * s))
    pel.append((u - s, v + 0.74 * s))
    A.form(pel, drape, lo=drape_lo)
    A.form(star(u, v + 0.02 * s, 0.36 * s, 0.16 * s), star_c, lo=star_lo, hi=star_hi)


def m_plane(A, u, v, s, body, lo, hi, tail, window='blueD', trail=None):
    """an airliner climbing to the right: fuselage, swept wings, tail fin, an engine, a window row, vapour trails"""
    def rt(p):
        return rot(p, 0.28, u, v)
    if trail:
        for (y0, L) in ((-0.06, 0.6), (0.06, 0.45)):
            A.line((u - 1.0 * s, v + y0 * s), (u + (L - 1.05) * s, v + y0 * s), 0.035 * s, trail)
    A.form(rt([(u - 0.05 * s, v - 0.05 * s), (u + 0.25 * s, v - 0.05 * s), (u - 0.2 * s, v - 0.75 * s), (u - 0.38 * s, v - 0.75 * s)]), body, lo=lo)
    A.form(rt([(u - 0.72 * s, v + 0.1 * s), (u - 0.5 * s, v + 0.1 * s), (u - 0.78 * s, v + 0.62 * s), (u - 0.95 * s, v + 0.62 * s)]), tail, lo=lo)
    fus = [(u - 0.95 * s, v - 0.02 * s), (u - 0.8 * s, v - 0.12 * s), (u + 0.6 * s, v - 0.12 * s), (u + 0.88 * s, v - 0.07 * s), (u + 0.98 * s, v),
           (u + 0.88 * s, v + 0.08 * s), (u + 0.6 * s, v + 0.12 * s), (u - 0.7 * s, v + 0.12 * s), (u - 0.95 * s, v + 0.08 * s)]
    A.form(rt(fus), body, lo=lo, hi=hi)
    A.form(rt([(u + 0.0 * s, v + 0.02 * s), (u + 0.3 * s, v + 0.02 * s), (u - 0.08 * s, v + 0.5 * s), (u - 0.22 * s, v + 0.5 * s)]), body, lo=lo)
    A.form(rt(rrect(u - 0.18 * s, v - 0.42 * s, u + 0.06 * s, v - 0.3 * s, 0.04 * s)), lo)
    for i in range(9):
        x = u - 0.55 * s + i * 0.14 * s
        A.flat(rt(rrect(x - 0.025 * s, v + 0.02 * s, x + 0.025 * s, v + 0.07 * s, 0.01 * s)), window)
    A.flat(rt([(u + 0.78 * s, v + 0.02 * s), (u + 0.9 * s, v + 0.02 * s), (u + 0.86 * s, v + 0.07 * s), (u + 0.74 * s, v + 0.07 * s)]), window)


def m_notes(A, u, v, s, ink_c, staff, accent, accent_lo):
    """a music poster: a curving five-line staff, notes riding it, a sun-burst behind"""
    A.form(scallop(u - 0.55 * s, v + 0.55 * s, 0.3 * s, bumps=8, depth=0.2), accent, lo=accent_lo, hi='paper')
    for j in range(5):
        pts = []
        for i in range(11):
            t = i / 10
            pts.append((u - s + 2 * s * t, v - 0.3 * s + j * 0.1 * s + math.sin(t * math.pi * 1.4) * 0.2 * s))
        A.path(pts, 0.016 * s, staff)
    for (x, dz, flag) in ((-0.55, 0.1, True), (0.0, 0.42, False), (0.5, 0.3, True)):
        t = (x + 1) / 2
        z = v - 0.3 * s + math.sin(t * math.pi * 1.4) * 0.2 * s + dz * s
        A.form(rot(circ(u + x * s, z, 0.11 * s, 0.075 * s, n=12), 0.45, u + x * s, z), ink_c, hi=accent)
        A.flat([(u + x * s + 0.085 * s, z), (u + x * s + 0.115 * s, z), (u + x * s + 0.115 * s, z + 0.55 * s), (u + x * s + 0.085 * s, z + 0.55 * s)], ink_c)
        if flag:
            A.flat([(u + x * s + 0.1 * s, z + 0.55 * s), (u + x * s + 0.3 * s, z + 0.36 * s), (u + x * s + 0.28 * s, z + 0.3 * s), (u + x * s + 0.1 * s, z + 0.42 * s)], ink_c)


def m_cup(A, u, v, s, cup_c, cup_lo, cup_hi, coffee, steam, saucer):
    """a coffee cup on a saucer with a handle and rising steam curls"""
    A.form(circ(u, v - 0.5 * s, 0.62 * s, 0.12 * s, n=16), saucer, lo=cup_lo)
    A.form([(u + 0.36 * s, v + 0.1 * s), (u + 0.62 * s, v + 0.12 * s), (u + 0.68 * s, v - 0.08 * s), (u + 0.5 * s, v - 0.26 * s), (u + 0.3 * s, v - 0.22 * s),
            (u + 0.3 * s, v - 0.1 * s)], cup_c, lo=cup_lo)
    A.form([(u - 0.45 * s, v + 0.2 * s), (u + 0.45 * s, v + 0.2 * s), (u + 0.36 * s, v - 0.3 * s), (u + 0.2 * s, v - 0.45 * s),
            (u - 0.2 * s, v - 0.45 * s), (u - 0.36 * s, v - 0.3 * s)], cup_c, lo=cup_lo, hi=cup_hi)
    A.flat(circ(u, v + 0.2 * s, 0.42 * s, 0.07 * s, n=14), coffee)
    for e in (-1, 1):
        pts = [(u + e * 0.12 * s + math.sin(i / 7 * 5.5) * 0.09 * s, v + 0.35 * s + i / 7 * 0.55 * s) for i in range(8)]
        A.path(pts, 0.05 * s, steam)


def m_cog(A, u, v, r, c, lo, hi, hole, teeth=10):
    """a cog wheel: a toothed rim and a hub hole"""
    pts = []
    for i in range(teeth * 4):
        a = i / (teeth * 4) * 2 * math.pi
        rr = r if (i % 4) in (1, 2) else r * 0.8
        pts.append((u + math.cos(a) * rr, v + math.sin(a) * rr))
    A.form(pts, c, lo=lo, hi=hi)
    A.flat(circ(u, v, r * 0.35, n=12), hole)


def m_cone(A, u, v, s, cone, cone_lo, waffle, scoops, cherry='crim', cherry_lo=None, stem='leaf'):
    """an ice cream cone: the waffle cone with its grid, bumpy scoops with a drip, a cherry on a stem"""
    A.form([(u - 0.3 * s, v - 0.05 * s), (u + 0.3 * s, v - 0.05 * s), (u, v - 0.95 * s)], cone, lo=cone_lo)
    for k in range(-2, 3):
        A.line((u + k * 0.1 * s - 0.06 * s, v - 0.1 * s), (u + k * 0.04 * s + 0.05 * s, v - 0.5 * s + abs(k) * 0.06 * s), 0.018 * s, waffle)
        A.line((u + k * 0.1 * s + 0.06 * s, v - 0.1 * s), (u + k * 0.04 * s - 0.05 * s, v - 0.5 * s + abs(k) * 0.06 * s), 0.018 * s, waffle)
    zc = v + 0.12 * s
    for i, (c, clo, chi) in enumerate(scoops):
        r = 0.34 * s - i * 0.04 * s
        A.form(scallop(u, zc, r, bumps=7, depth=0.14, sy=0.8, a0=0.3 * i), c, lo=clo, hi=chi)
        A.flat([(u - 0.2 * s + i * 0.25 * s, zc - r * 0.55), (u - 0.11 * s + i * 0.25 * s, zc - r * 0.55),
                (u - 0.13 * s + i * 0.25 * s, zc - r * 1.0), (u - 0.18 * s + i * 0.25 * s, zc - r * 1.0)], c)
        zc += r * 1.05
    A.line((u, zc - 0.02 * s), (u + 0.12 * s, zc + 0.22 * s), 0.025 * s, stem)
    A.form(circ(u, zc, 0.1 * s, n=10), cherry, lo=cherry_lo, hi='paper')


def m_arrow(A, u, v, s, c, deg=0.0, ol=False):
    """a sign arrow pointing right (deg turns it)"""
    p = [(-0.8, -0.18), (0.2, -0.18), (0.2, -0.5), (0.85, 0.0), (0.2, 0.5), (0.2, 0.18), (-0.8, 0.18)]
    A.flat(rot([(u + x * s, v + y * s) for (x, y) in p], math.radians(deg), u, v), c, ol=ol)


def m_person(A, u, v, s, c, run=False):
    """a pictogram figure (standing, or running for WAY OUT)"""
    A.flat(circ(u + (0.12 if run else 0) * s, v + 0.72 * s, 0.17 * s, n=12), c)
    if not run:
        A.flat(rrect(u - 0.24 * s, v - 0.15 * s, u + 0.24 * s, v + 0.5 * s, 0.08 * s), c)
        A.flat(rect(u - 0.2 * s, v - 0.9 * s, u - 0.04 * s, v - 0.1 * s), c)
        A.flat(rect(u + 0.04 * s, v - 0.9 * s, u + 0.2 * s, v - 0.1 * s), c)
        return
    A.flat(rot(rrect(u - 0.14 * s, v - 0.15 * s, u + 0.14 * s, v + 0.5 * s, 0.06 * s), -0.3, u, v), c)
    A.line((u - 0.05 * s, v - 0.1 * s), (u - 0.45 * s, v - 0.5 * s), 0.15 * s, c)
    A.line((u - 0.45 * s, v - 0.5 * s), (u - 0.4 * s, v - 0.92 * s), 0.13 * s, c)
    A.line((u + 0.05 * s, v - 0.1 * s), (u + 0.35 * s, v - 0.45 * s), 0.15 * s, c)
    A.line((u + 0.35 * s, v - 0.45 * s), (u + 0.62 * s, v - 0.62 * s), 0.13 * s, c)
    A.line((u + 0.08 * s, v + 0.42 * s), (u + 0.45 * s, v + 0.2 * s), 0.12 * s, c)
    A.line((u - 0.05 * s, v + 0.4 * s), (u - 0.42 * s, v + 0.3 * s), 0.12 * s, c)


def m_woman(A, u, v, s, c):
    A.flat(circ(u, v + 0.72 * s, 0.17 * s, n=12), c)
    A.flat([(u - 0.16 * s, v + 0.5 * s), (u + 0.16 * s, v + 0.5 * s), (u + 0.4 * s, v - 0.4 * s), (u - 0.4 * s, v - 0.4 * s)], c)
    A.flat(rect(u - 0.18 * s, v - 0.9 * s, u - 0.05 * s, v - 0.38 * s), c)
    A.flat(rect(u + 0.05 * s, v - 0.9 * s, u + 0.18 * s, v - 0.38 * s), c)


def m_train(A, u, v, s, body, lo, hi, window, light='foodY', stripe='crim'):
    """a metro train head-on: rounded body, the windscreen with a glare, the destination blind, lamps, the line stripe"""
    A.form(rrect(u - 0.62 * s, v - 0.8 * s, u + 0.62 * s, v + 0.85 * s, 0.25 * s), body, lo=lo, hi=hi)
    A.flat(rrect(u - 0.48 * s, v + 0.05 * s, u + 0.48 * s, v + 0.6 * s, 0.1 * s), window)
    A.flat([(u - 0.44 * s, v + 0.35 * s), (u - 0.2 * s, v + 0.58 * s), (u - 0.05 * s, v + 0.58 * s), (u - 0.44 * s, v + 0.18 * s)], hi)
    A.flat(rect(u - 0.3 * s, v + 0.66 * s, u + 0.3 * s, v + 0.78 * s), 'black')
    A.flat(rect(u - 0.62 * s, v - 0.3 * s, u + 0.62 * s, v - 0.18 * s), stripe)
    for e in (-1, 1):
        A.form(circ(u + e * 0.4 * s, v - 0.5 * s, 0.08 * s, n=10), light)
    A.flat(rect(u - 0.75 * s, v - 0.95 * s, u + 0.75 * s, v - 0.86 * s), 'black')


def m_info(A, u, v, s, c):
    """the information 'i'"""
    A.flat(circ(u, v + 0.55 * s, 0.14 * s, n=12), c)
    A.flat([(u - 0.2 * s, v + 0.25 * s), (u + 0.1 * s, v + 0.25 * s), (u + 0.1 * s, v - 0.6 * s), (u + 0.22 * s, v - 0.6 * s),
            (u + 0.22 * s, v - 0.75 * s), (u - 0.22 * s, v - 0.75 * s), (u - 0.22 * s, v - 0.6 * s), (u - 0.1 * s, v - 0.6 * s),
            (u - 0.1 * s, v + 0.12 * s), (u - 0.2 * s, v + 0.12 * s)], c)


def m_flame(A, u, v, s, c, lo, hi):
    """a flame (fire point, a heater, a hot drink)"""
    pts = [(u, v + s)]
    for i in range(1, 12):
        a = math.pi / 2 + i / 12 * 2 * math.pi
        r = s * (0.5 + 0.1 * math.sin(i * 2.3))
        pts.append((u + math.cos(a) * r * 0.85, v - 0.25 * s + math.sin(a) * r))
    A.form(pts, c, lo=lo, hi=hi)


def m_roundel(A, u, v, r, ring, ring_lo, bar, bar_lo, word=None, word_c='paper', cap=None):
    """the network roundel: a ring (lit side and shade side), a bar across it with the word"""
    n = 16
    outer = circ(u, v, r, n=n)
    inner = circ(u, v, r * 0.66, n=n)
    A.flat(grow(outer, A.ol), A.ink)
    for i in range(n):          # the ring as convex segments
        q = [outer[i], outer[(i + 1) % n], inner[(i + 1) % n], inner[i]]
        A.flat(q, ring if math.sin((i + 0.5) / n * 2 * math.pi + 0.8) > -0.6 else ring_lo)
    A.form(rect(u - r * 1.25, v - r * 0.21, u + r * 1.25, v + r * 0.21), bar, lo=bar_lo)
    if word:
        A.word(word, u, v, cap or r * 0.28, word_c, maxw=r * 2.2)


def m_mountain(A, u, v, s, rock, rock_lo, snow, snow_lo, sun=None):
    """a peak with a snow cap and a smaller one behind (a summit / ski poster)"""
    A.form([(u - s, v - 0.7 * s), (u - 0.1 * s, v + 0.25 * s), (u + 0.5 * s, v - 0.7 * s)], rock_lo)
    A.form([(u - 0.6 * s, v - 0.7 * s), (u + 0.25 * s, v + 0.75 * s), (u + s, v - 0.7 * s)], rock, lo=rock_lo)
    A.form([(u + 0.04 * s, v + 0.38 * s), (u + 0.25 * s, v + 0.75 * s), (u + 0.47 * s, v + 0.38 * s), (u + 0.36 * s, v + 0.44 * s),
            (u + 0.26 * s, v + 0.33 * s), (u + 0.15 * s, v + 0.44 * s)], snow, lo=snow_lo)
    if sun:
        A.form(circ(u - 0.55 * s, v + 0.55 * s, 0.16 * s, n=12), sun)


# ---------------------------------------------------------------------------------------------- toys, goods, trades
def m_duck(A, u, v, s, body, lo, hi, beak='pOrange', eye='black'):
    """a rubber duck: a round body with a lifted tail, the head, a wing, the beak, an eye with a glint"""
    A.form([(u - 0.75 * s, v - 0.05 * s), (u - 0.9 * s, v + 0.3 * s), (u - 0.6 * s, v + 0.12 * s)] +
           [(u + math.cos(math.pi + i / 10 * math.pi) * 0.75 * s, v - 0.15 * s + math.sin(math.pi + i / 10 * math.pi) * 0.55 * s) for i in range(11)] +
           [(u + 0.62 * s, v + 0.1 * s), (u + 0.1 * s, v + 0.12 * s)], body, lo=lo, hi=hi)
    A.form(circ(u + 0.25 * s, v + 0.45 * s, 0.36 * s, n=14), body, lo=lo, hi=hi)
    A.form([(u + 0.55 * s, v + 0.45 * s), (u + 0.92 * s, v + 0.38 * s), (u + 0.55 * s, v + 0.28 * s)], beak, lo='crimD' if beak == 'crim' else None)
    A.form([(u - 0.45 * s, v - 0.05 * s), (u + 0.1 * s, v + 0.0 * s), (u + 0.05 * s, v - 0.3 * s), (u - 0.3 * s, v - 0.32 * s)], body, lo=lo)
    A.flat(circ(u + 0.35 * s, v + 0.55 * s, 0.07 * s, n=8), eye)
    A.flat(circ(u + 0.37 * s, v + 0.58 * s, 0.025 * s, n=6), 'paper' if eye != 'paper' else 'black')


def m_bear(A, u, v, s, fur, lo, hi, muzzle, nose='black'):
    """a teddy bear's head: round ears with inner pads, the face, a muzzle, the nose, eyes with glints, a smile"""
    for e in (-1, 1):
        A.form(circ(u + e * 0.55 * s, v + 0.55 * s, 0.27 * s, n=12), fur, lo=lo)
        A.flat(circ(u + e * 0.55 * s, v + 0.55 * s, 0.14 * s, n=10), muzzle)
    A.form(circ(u, v, 0.75 * s, 0.68 * s, n=18), fur, lo=lo, hi=hi)
    A.form(circ(u, v - 0.25 * s, 0.32 * s, 0.24 * s, n=14), muzzle)
    A.flat([(u - 0.12 * s, v - 0.1 * s), (u + 0.12 * s, v - 0.1 * s), (u, v - 0.24 * s)], nose)
    A.path([(u - 0.15 * s, v - 0.38 * s), (u - 0.05 * s, v - 0.42 * s), (u, v - 0.36 * s), (u + 0.05 * s, v - 0.42 * s), (u + 0.15 * s, v - 0.38 * s)], 0.035 * s, nose)
    for e in (-1, 1):
        A.flat(circ(u + e * 0.28 * s, v + 0.15 * s, 0.075 * s, n=8), nose)
        A.flat(circ(u + e * 0.28 * s + 0.025 * s, v + 0.18 * s, 0.025 * s, n=6), 'paper' if nose != 'paper' else 'black')


def m_brick(A, u, v, s, c, lo, hi):
    """a toy building brick in a three-quarter view: the top with four studs, the front and the side"""
    top = [(u - 0.8 * s, v + 0.05 * s), (u + 0.2 * s, v + 0.05 * s), (u + 0.75 * s, v + 0.4 * s), (u - 0.25 * s, v + 0.4 * s)]
    A.form([(u - 0.8 * s, v - 0.6 * s), (u + 0.2 * s, v - 0.6 * s), (u + 0.2 * s, v + 0.05 * s), (u - 0.8 * s, v + 0.05 * s)], c, hi=hi)
    A.form([(u + 0.2 * s, v - 0.6 * s), (u + 0.75 * s, v - 0.25 * s), (u + 0.75 * s, v + 0.4 * s), (u + 0.2 * s, v + 0.05 * s)], lo)
    A.form(top, hi, ol=True)
    for (a, b) in ((0.25, 0.3), (0.75, 0.3), (0.25, 0.75), (0.75, 0.75)):
        px = top[0][0] + (top[1][0] - top[0][0]) * a + (top[3][0] - top[0][0]) * b
        pz = top[0][1] + (top[1][1] - top[0][1]) * a + (top[3][1] - top[0][1]) * b
        A.form(circ(px, pz + 0.04 * s, 0.11 * s, 0.07 * s, n=10), c, lo=lo)


def m_robot(A, u, v, s, body, lo, hi, trim='chrome', eye='scrC', accent=('crim', 'gC', 'gD')):
    """a wind-up tin robot standing on two legs: a box head with an antenna and two lamp eyes, a chest dial, arms"""
    A.line((u, v + 0.62 * s), (u, v + 0.82 * s), 0.04 * s, trim)
    A.form(circ(u, v + 0.86 * s, 0.06 * s, n=8), accent[0])
    A.form(rrect(u - 0.32 * s, v + 0.28 * s, u + 0.32 * s, v + 0.64 * s, 0.06 * s), body, lo=lo, hi=hi)
    for e in (-1, 1):
        A.flat(circ(u + e * 0.14 * s, v + 0.47 * s, 0.07 * s, n=10), eye)
        A.line((u + e * 0.42 * s, v + 0.15 * s), (u + e * 0.62 * s, v - 0.25 * s), 0.12 * s, trim, ol=True)
        A.form(rect(u + e * 0.22 * s - 0.09 * s, v - 0.9 * s, u + e * 0.22 * s + 0.09 * s, v - 0.38 * s), trim, lo=lo)
        A.form(rrect(u + e * 0.22 * s - 0.14 * s, v - 0.98 * s, u + e * 0.22 * s + 0.14 * s, v - 0.86 * s, 0.03 * s), body)
    A.flat(rect(u - 0.2 * s, v + 0.24 * s, u + 0.2 * s, v + 0.3 * s), trim)
    A.form(rrect(u - 0.42 * s, v - 0.42 * s, u + 0.42 * s, v + 0.24 * s, 0.08 * s), body, lo=lo, hi=hi)
    A.flat(circ(u, v - 0.1 * s, 0.15 * s, n=12), 'paper')
    A.line((u, v - 0.1 * s), (u + 0.1 * s, v - 0.0 * s), 0.03 * s, accent[0])
    for j in range(3):
        A.flat(rect(u - 0.3 * s + j * 0.12 * s, v + 0.1 * s, u - 0.24 * s + j * 0.12 * s, v + 0.16 * s), accent[j % 3])


def m_top(A, u, v, s, c, lo, hi, band):
    """a spinning top: a handle, the striped body, the point"""
    A.line((u, v + 0.45 * s), (u, v + 0.85 * s), 0.08 * s, 'woodD', ol=True)
    body = [(u - 0.8 * s, v + 0.1 * s), (u - 0.6 * s, v + 0.4 * s), (u + 0.6 * s, v + 0.4 * s), (u + 0.8 * s, v + 0.1 * s), (u, v - 0.8 * s)]
    A.form(body, c, lo=lo, hi=hi)
    A.flat(clip_half(clip_half(body, 0, 1, v - 0.05 * s), 0, -1, -(v + 0.12 * s)) or rect(u, v, u, v), band)


def m_horse(A, u, v, s, c, lo, mane, rocker='crim'):
    """a rocking horse: the body on legs, the head with an ear and an eye, a mane, the curved rocker"""
    A.path([(u - 0.95 * s, v - 0.55 * s), (u - 0.5 * s, v - 0.82 * s), (u, v - 0.9 * s), (u + 0.5 * s, v - 0.82 * s), (u + 0.95 * s, v - 0.55 * s)], 0.12 * s, rocker, ol=True)
    for x in (-0.55, -0.3, 0.3, 0.5):
        A.line((u + x * s, v - 0.1 * s), (u + x * 1.25 * s, v - 0.78 * s), 0.11 * s, c, ol=True)
    A.form(rrect(u - 0.65 * s, v - 0.2 * s, u + 0.45 * s, v + 0.2 * s, 0.18 * s), c, lo=lo)
    A.form([(u + 0.3 * s, v + 0.1 * s), (u + 0.55 * s, v + 0.75 * s), (u + 0.75 * s, v + 0.8 * s), (u + 0.95 * s, v + 0.5 * s), (u + 0.85 * s, v + 0.42 * s),
            (u + 0.62 * s, v + 0.45 * s), (u + 0.48 * s, v + 0.05 * s)], c, lo=lo)
    A.form([(u + 0.52 * s, v + 0.78 * s), (u + 0.58 * s, v + 0.95 * s), (u + 0.64 * s, v + 0.8 * s)], c)
    A.form([(u + 0.3 * s, v + 0.12 * s), (u + 0.48 * s, v + 0.78 * s), (u + 0.38 * s, v + 0.6 * s), (u + 0.22 * s, v + 0.2 * s)], mane)
    A.line((u - 0.65 * s, v + 0.1 * s), (u - 0.85 * s, v - 0.3 * s), 0.08 * s, mane, ol=True)
    A.flat(circ(u + 0.72 * s, v + 0.62 * s, 0.04 * s, n=6), 'black')


def m_carton(A, u, v, s, c, lo, hi, tape='cardD', label='paper'):
    """a taped carton in a three-quarter view"""
    A.form([(u - 0.75 * s, v - 0.65 * s), (u + 0.25 * s, v - 0.65 * s), (u + 0.25 * s, v + 0.15 * s), (u - 0.75 * s, v + 0.15 * s)], c)
    A.form([(u + 0.25 * s, v - 0.65 * s), (u + 0.75 * s, v - 0.35 * s), (u + 0.75 * s, v + 0.45 * s), (u + 0.25 * s, v + 0.15 * s)], lo)
    A.form([(u - 0.75 * s, v + 0.15 * s), (u + 0.25 * s, v + 0.15 * s), (u + 0.75 * s, v + 0.45 * s), (u - 0.25 * s, v + 0.45 * s)], hi)
    A.flat([(u - 0.3 * s, v + 0.15 * s), (u - 0.18 * s, v + 0.15 * s), (u + 0.32 * s, v + 0.45 * s), (u + 0.2 * s, v + 0.45 * s)], tape)
    A.flat(rect(u - 0.3 * s, v - 0.05 * s, u - 0.18 * s, v + 0.15 * s), tape)
    A.flat(rect(u - 0.65 * s, v - 0.5 * s, u - 0.35 * s, v - 0.3 * s), label)


def m_truck(A, u, v, s, body, lo, cab, window='glassL', wheel='black'):
    """a delivery truck in side view: the box body, the cab with its window, two wheels with hubs"""
    A.form(rect(u - 0.95 * s, v - 0.35 * s, u + 0.2 * s, v + 0.55 * s), body, lo=lo)
    A.form([(u + 0.2 * s, v - 0.35 * s), (u + 0.92 * s, v - 0.35 * s), (u + 0.92 * s, v + 0.05 * s), (u + 0.7 * s, v + 0.35 * s), (u + 0.2 * s, v + 0.35 * s)], cab, lo=lo)
    A.flat([(u + 0.3 * s, v + 0.05 * s), (u + 0.72 * s, v + 0.05 * s), (u + 0.62 * s, v + 0.27 * s), (u + 0.3 * s, v + 0.27 * s)], window)
    for x in (-0.6, 0.6):
        A.form(circ(u + x * s, v - 0.38 * s, 0.2 * s, n=12), wheel)
        A.flat(circ(u + x * s, v - 0.38 * s, 0.08 * s, n=8), 'paper')


def m_brush(A, u, v, s, handle, ferrule, paint, paint_lo):
    """a paint brush with a drip of paint off its bristles"""
    A.form(rot([(u - 0.1 * s, v + 0.1 * s), (u + 0.1 * s, v + 0.1 * s), (u + 0.07 * s, v + 0.95 * s), (u - 0.07 * s, v + 0.95 * s)], -0.5, u, v), handle)
    A.form(rot(rect(u - 0.14 * s, v - 0.15 * s, u + 0.14 * s, v + 0.12 * s), -0.5, u, v), ferrule)
    A.form(rot([(u - 0.16 * s, v - 0.15 * s), (u + 0.16 * s, v - 0.15 * s), (u + 0.12 * s, v - 0.55 * s), (u - 0.12 * s, v - 0.55 * s)], -0.5, u, v), paint, lo=paint_lo)
    A.form([(u - 0.42 * s, v - 0.55 * s), (u - 0.3 * s, v - 0.55 * s), (u - 0.32 * s, v - 0.8 * s), (u - 0.36 * s, v - 0.92 * s), (u - 0.4 * s, v - 0.8 * s)], paint)


def m_sack(A, u, v, s, c, lo, hi, tie='brass'):
    """a filled sack tied at the neck"""
    A.form([(u - 0.6 * s, v - 0.8 * s), (u + 0.6 * s, v - 0.8 * s), (u + 0.7 * s, v - 0.2 * s), (u + 0.4 * s, v + 0.4 * s), (u + 0.12 * s, v + 0.5 * s),
            (u - 0.12 * s, v + 0.5 * s), (u - 0.4 * s, v + 0.4 * s), (u - 0.7 * s, v - 0.2 * s)], c, lo=lo, hi=hi)
    A.form([(u - 0.12 * s, v + 0.5 * s), (u + 0.12 * s, v + 0.5 * s), (u + 0.25 * s, v + 0.85 * s), (u - 0.25 * s, v + 0.85 * s)], c, lo=lo)
    A.flat(rect(u - 0.16 * s, v + 0.48 * s, u + 0.16 * s, v + 0.58 * s), tie)


def m_trophy(A, u, v, s, c, lo, hi, base='woodD'):
    """a trophy cup on a plinth (a showpiece)"""
    A.form(rect(u - 0.45 * s, v - 0.9 * s, u + 0.45 * s, v - 0.65 * s), base)
    A.form([(u - 0.12 * s, v - 0.65 * s), (u + 0.12 * s, v - 0.65 * s), (u + 0.05 * s, v - 0.25 * s), (u - 0.05 * s, v - 0.25 * s)], c, lo=lo)
    for e in (-1, 1):
        A.path([(u + e * 0.45 * s, v + 0.6 * s), (u + e * 0.7 * s, v + 0.5 * s), (u + e * 0.65 * s, v + 0.2 * s), (u + e * 0.3 * s, v + 0.05 * s)], 0.08 * s, c, ol=True)
    A.form([(u - 0.5 * s, v + 0.75 * s), (u + 0.5 * s, v + 0.75 * s), (u + 0.4 * s, v + 0.1 * s), (u, v - 0.25 * s), (u - 0.4 * s, v + 0.1 * s)], c, lo=lo, hi=hi)
    A.form(star(u, v + 0.35 * s, 0.2 * s, 0.09 * s), 'paper')


def m_hardhat(A, u, v, s, c, lo, hi):
    """a hard hat: the dome with a centre ridge and the brim"""
    A.form([(u - 0.9 * s, v - 0.35 * s), (u + 0.9 * s, v - 0.35 * s), (u + 0.85 * s, v - 0.18 * s), (u - 0.85 * s, v - 0.18 * s)], c, lo=lo)
    A.form([(u - 0.65 * s, v - 0.18 * s)] + [(u + math.cos(math.pi - i / 10 * math.pi) * 0.65 * s, v - 0.18 * s + math.sin(math.pi - i / 10 * math.pi) * 0.6 * s)
                                             for i in range(1, 10)] + [(u + 0.65 * s, v - 0.18 * s)], c, lo=lo, hi=hi)
    A.flat([(u - 0.08 * s, v - 0.18 * s), (u + 0.08 * s, v - 0.18 * s), (u + 0.06 * s, v + 0.42 * s), (u - 0.06 * s, v + 0.42 * s)], lo)


def m_drop(A, u, v, s, c, lo, hi):
    """a drop of molten plastic (moulding)"""
    pts = [(u, v + s)]
    for i in range(1, 12):
        a = math.pi / 2 + i / 12 * 2 * math.pi
        pts.append((u + math.cos(a) * 0.55 * s, v - 0.3 * s + math.sin(a) * 0.55 * s))
    A.form(pts, c, lo=lo, hi=hi)


# ---------------------------------------------------------------------------------------------- paintings
def m_lemons(A, u, v, s, bowl, bowl_lo, bowl_hi, fruit, fruit_lo, fruit_hi, leaf, leaf_lo, cloth, cloth_lo):
    """a still life: a draped cloth on a table edge, a footed bowl, lemons heaped in it, two leaves"""
    A.form([(u - s, v - s), (u + s, v - s), (u + s, v - 0.45 * s), (u - s, v - 0.5 * s)], cloth, lo=cloth_lo, ol=False)
    A.flat([(u - s, v - 0.5 * s), (u + s, v - 0.45 * s), (u + s, v - 0.52 * s), (u - s, v - 0.57 * s)], cloth_lo)
    A.form([(u - 0.25 * s, v - 0.62 * s), (u + 0.25 * s, v - 0.62 * s), (u + 0.12 * s, v - 0.48 * s), (u - 0.12 * s, v - 0.48 * s)], bowl, lo=bowl_lo)
    for (dx, dz, r, a) in ((-0.35, 0.02, 0.24, 0.3), (0.3, 0.0, 0.25, -0.2), (-0.02, 0.22, 0.26, 0.1), (0.5, 0.3, 0.2, 0.6)):
        pts = rot(circ(u + dx * s, v + dz * s, r * s, r * 0.72 * s, n=12), a, u + dx * s, v + dz * s)
        tip = (u + dx * s + math.cos(a) * r * 1.15 * s, v + dz * s + math.sin(a) * r * 1.15 * s)
        A.form(hull2(pts + [tip]), fruit, lo=fruit_lo, hi=fruit_hi)
    A.form([(u - 0.65 * s, v - 0.05 * s), (u + 0.65 * s, v - 0.05 * s), (u + 0.5 * s, v - 0.4 * s), (u - 0.5 * s, v - 0.4 * s)], bowl, lo=bowl_lo, hi=bowl_hi)
    A.flat([(u - 0.65 * s, v - 0.05 * s), (u + 0.65 * s, v - 0.05 * s), (u + 0.62 * s, v - 0.1 * s), (u - 0.62 * s, v - 0.1 * s)], bowl_lo)
    for (x0, z0, a) in ((0.1, 0.42, 0.9), (0.62, 0.48, 0.2)):
        lf = rot([(0, 0), (0.18, 0.08), (0.36, 0), (0.18, -0.08)], a)
        A.form([(u + (x0 + px) * s, v + (z0 + pz) * s) for (px, pz) in lf], leaf, lo=leaf_lo)


def m_village(A, u, v, s, sky, sea, hill, hill_lo, wall, wall_lo, roof, roof_lo, tree, tree_lo):
    """a coastal village: the sea, a green headland, white houses with terracotta roofs stepping up it, cypresses"""
    A.flat(rect(u - s, v - s, u + s, v - 0.35 * s), sea)
    A.form([(u - s, v - 0.35 * s), (u - 0.6 * s, v + 0.1 * s), (u - 0.1 * s, v + 0.35 * s), (u + 0.5 * s, v + 0.15 * s), (u + s, v - 0.1 * s),
            (u + s, v - 0.35 * s)], hill, lo=hill_lo, ol=False)
    for (x, z, w, h) in ((-0.55, -0.3, 0.3, 0.25), (-0.2, -0.15, 0.28, 0.3), (0.15, -0.25, 0.32, 0.22), (0.5, -0.35, 0.26, 0.24), (-0.05, 0.05, 0.22, 0.2)):
        bx = [(u + x * s, v + z * s), (u + (x + w) * s, v + z * s), (u + (x + w) * s, v + (z + h) * s), (u + x * s, v + (z + h) * s)]
        A.form(bx, wall, lo=wall_lo)
        A.form([(u + (x - 0.03) * s, v + (z + h) * s), (u + (x + w + 0.03) * s, v + (z + h) * s), (u + (x + w * 0.5) * s, v + (z + h + 0.12) * s)], roof, lo=roof_lo)
        A.flat(rect(u + (x + w * 0.35) * s, v + (z + 0.03) * s, u + (x + w * 0.6) * s, v + (z + h * 0.6) * s), 'navy')
    for (x, z, hgt) in ((-0.8, -0.3, 0.55), (0.82, -0.32, 0.45), (0.3, 0.05, 0.35)):
        A.form([(u + (x - 0.06) * s, v + z * s), (u + (x + 0.06) * s, v + z * s), (u + x * s, v + (z + hgt) * s)], tree, lo=tree_lo)
    for k in range(3):
        A.flat([(u - 0.9 * s + k * 0.6 * s, v - 0.62 * s - k * 0.1 * s), (u - 0.7 * s + k * 0.6 * s, v - 0.6 * s - k * 0.1 * s),
                (u - 0.5 * s + k * 0.6 * s, v - 0.62 * s - k * 0.1 * s), (u - 0.7 * s + k * 0.6 * s, v - 0.64 * s - k * 0.1 * s)], 'ivory')


# ---------------------------------------------------------------------------------------------- sky
def m_sparkle(A, u, v, r, c):
    """a four-point star"""
    A.flat([(u, v + r), (u + r * 0.22, v + r * 0.22), (u + r, v), (u + r * 0.22, v - r * 0.22), (u, v - r), (u - r * 0.22, v - r * 0.22),
            (u - r, v), (u - r * 0.22, v + r * 0.22)], c)


def m_galaxy(A, u, v, s, arm, arm2, core, tilt=0.45):
    """a spiral galaxy seen at a slant: two curving arms (each a tapering band), a bright core with a halo"""
    for k in range(2):
        pts = []
        for i in range(14):
            t = i / 13
            a = k * math.pi + t * 3.6
            r = (0.12 + 0.85 * t) * s
            pts.append((u + math.cos(a) * r, v + math.sin(a) * r * tilt))
        A.path(pts, 0.11 * s, arm)
        A.path(pts[2:11], 0.04 * s, arm2)
    A.form(circ(u, v, 0.2 * s, 0.2 * s * tilt * 1.4, n=12), arm2, ol=False)
    A.form(circ(u, v, 0.11 * s, 0.11 * s * tilt * 1.4, n=10), core, ol=False)


def m_saturn(A, u, v, s, body, lo, hi, band, ring, ring_lo, tilt=-0.35):
    """a ringed planet: the back half of the ring, the banded globe, the front half of the ring over it"""
    def ell(r0, r1, a0, a1, n=12):
        o = [(math.cos(a0 + (a1 - a0) * i / n) * r1, math.sin(a0 + (a1 - a0) * i / n) * r1 * 0.32) for i in range(n + 1)]
        i_ = [(math.cos(a1 - (a1 - a0) * i / n) * r0, math.sin(a1 - (a1 - a0) * i / n) * r0 * 0.32) for i in range(n + 1)]
        return [(u + x * math.cos(tilt) - y * math.sin(tilt), v + x * math.sin(tilt) + y * math.cos(tilt)) for (x, y) in o + i_]
    A.flat(ell(0.62 * s, 0.98 * s, 0, math.pi), ring_lo, ol=True)
    globe = circ(u, v, 0.52 * s, n=18)
    A.form(globe, body, lo=lo, hi=hi)
    for (z0, z1) in ((-0.2, -0.12), (0.06, 0.12), (0.26, 0.31)):
        b = clip_half(clip_half(globe, 0, 1, v + z0 * s) or globe, 0, -1, -(v + z1 * s))
        if b:
            A.flat(rot(b, tilt * 0.5, u, v), band)
    A.flat(ell(0.62 * s, 0.98 * s, math.pi, 2 * math.pi), ring, ol=True)


def m_dome(A, u, v, s, wall, wall_lo, dome, dome_lo, dome_hi, slit, beam=None):
    """an observatory: a drum wall, the dome with its open slit, a beam of light (optional) out of the slit"""
    A.form(rect(u - 0.45 * s, v - 0.5 * s, u + 0.45 * s, v), wall, lo=wall_lo)
    d = [(u - 0.5 * s, v)] + [(u + math.cos(math.pi - i / 12 * math.pi) * 0.5 * s, v + math.sin(math.pi - i / 12 * math.pi) * 0.5 * s) for i in range(1, 12)] + [(u + 0.5 * s, v)]
    A.form(d, dome, lo=dome_lo, hi=dome_hi)
    A.flat([(u - 0.05 * s, v + 0.02 * s), (u + 0.08 * s, v + 0.02 * s), (u + 0.1 * s, v + 0.48 * s), (u + 0.0 * s, v + 0.5 * s)], slit)
    if beam:
        A.flat([(u + 0.0 * s, v + 0.5 * s), (u + 0.1 * s, v + 0.48 * s), (u + 0.75 * s, v + 1.5 * s), (u + 0.45 * s, v + 1.55 * s)], beam)
    A.flat(rect(u - 0.12 * s, v - 0.5 * s, u + 0.12 * s, v - 0.22 * s), slit)
