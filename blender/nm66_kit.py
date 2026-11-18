"""INKBOLT modelling helpers for maps 66-69 (kit-bazaar, kit-roboticslab, kit-cruiseship, kit-towersite), on top of
nm_kit.py / nm58_kit.py (not an asset family: no fam_ prefix).

Walls with real openings of any outline (a wall slab cut round round, horseshoe, pointed and square openings stacked
up a module: the reveal is the wall's own thickness), mouldings extruded along a run whose ends can stay open where
the next module carries them on (no end caps meeting back to back at a seam), crenellations, lattice screens,
louvred shutters, studded doors, far silhouettes (a block of houses, a tower with window bands, a dune, a range),
open-sea tiles. Same conventions as nm_kit.py: 1 cell = 1 m, origin at the cell / footprint centre on the floor,
Blender Z up, the front of a one-sided piece faces -Y; detail parts are ink=False, 3 mm proud and 3 mm embedded.
"""
import math
import random

import bmesh
from mathutils import Vector

import nm_kit as N
from nm_kit import EMB


def noink(k):
    """no outline on anything drawn so far in this piece (far backdrop: the outline is too thin to see)"""
    k.flat.update(range(0, k.m.nshape + 1))


def zcol(spec):
    """face colour by the face centre's height: spec [(z_below, cell), ...] -> fn(face)"""
    def fn(f):
        z = f.calc_center_median().z
        for zm, c in spec:
            if z < zm:
                return c
        return spec[-1][1]
    return fn


# ------------------------------------------------------------------ openings
def half_rect(w, zb, zt):
    """half profile [(half width, z), ...] bottom to top of a square-headed opening"""
    return [(w / 2, zb), (w / 2, zt), (0.0, zt)]


def half_round(w, zb, zs, n=6):
    """a round-headed opening: jambs to the springing zs, a semicircle over"""
    r = w / 2
    out = [(r, zb), (r, zs)]
    for i in range(1, n + 1):
        a = math.pi / 2 * i / n
        out.append((r * math.cos(a), zs + r * math.sin(a)))
    return out


def half_horseshoe(w, zb, zs, n=6, flare=0.18):
    """a horseshoe arch: the jambs, then the arc swelling `flare` wider than the jambs above the springing and closing
    over the top (the Maghreb door and window)"""
    r = w / 2
    R = r * (1.0 + flare)
    phi = math.asin(min(0.95, r / R))       # the jamb top meets the circle below its centre
    zc = zs + R * math.cos(phi)
    out = [(r, zb), (r, zs)]
    a0 = -math.pi / 2 + phi
    for i in range(1, n + 1):
        a = a0 + (math.pi / 2 - a0) * i / n
        out.append((R * math.cos(a), zc + R * math.sin(a)))
    out[-1] = (0.0, out[-1][1])
    return out


def half_pointed(w, zb, zs, n=5, lift=0.35):
    """a two-centred pointed arch (lift: how far the point rises over a semicircle, in widths)"""
    r = w / 2
    zt = zs + r + lift * w
    out = [(r, zb), (r, zs)]
    for i in range(1, n + 1):
        t = i / n
        a = math.pi / 2 * t
        out.append((r * math.cos(a) * (1 - 0.15 * t), zs + (zt - zs) * math.sin(a) ** 0.85))
    out[-1] = (0.0, zt)
    return out


def _half_top(h):
    return h[-1][1]


def clip_half(h, za, zb):
    """the part of a half profile between the heights za and zb (None when the opening misses the band)"""
    if h[-1][1] <= za + 1e-6 or h[0][1] >= zb - 1e-6:
        return None
    out = []
    for (p, q) in zip(h, h[1:]):
        (xa, z0_), (xb, z1_) = p, q
        lo, hi = max(min(z0_, z1_), za), min(max(z0_, z1_), zb)
        if hi < lo - 1e-9 or abs(z1_ - z0_) < 1e-9:
            if za - 1e-9 <= z0_ <= zb + 1e-9:
                out += [p, q] if za - 1e-9 <= z1_ <= zb + 1e-9 else [p]
            continue
        t0 = (lo - z0_) / (z1_ - z0_)
        t1 = (hi - z0_) / (z1_ - z0_)
        if t0 > t1:
            t0, t1 = t1, t0
        out.append((xa + (xb - xa) * t0, z0_ + (z1_ - z0_) * t0))
        out.append((xa + (xb - xa) * t1, z0_ + (z1_ - z0_) * t1))
    return _dedupe(out) if len(out) >= 2 else None


def wall_cut(k, x0, x1, z0, z1, y0, y1, c, cx=None, openings=(), ink=False, only=None):
    """a wall slab x0..x1 / z0..z1, y0 (front) .. y1 (back) with openings stacked up the line x = cx: openings is a list
    of half profiles (bottom to top, see half_*), each opening's outline symmetric about cx. Built as a left and a
    right slab whose inner edges follow the openings, so every reveal is the wall's own depth."""
    cx = (x0 + x1) / 2 if cx is None else cx
    ops = sorted(openings, key=lambda h: h[0][1])
    left = [(x0, z0)]
    for i, h in enumerate(ops):
        zb = h[0][1]
        if i == 0 and zb > z0 + 1e-6:
            left += [(cx, z0), (cx, zb)]
        elif i > 0:
            left.append((cx, zb))
        for (dx, z) in h:
            left.append((cx - dx, z))
    top = None
    if ops and ops[-1][-1][0] < 1e-6 and only is None and ops[-1][-1][1] < z1 - 1e-6 and ops[-1][-1][1] >= max(z for (_, z) in ops[-1]) - 1e-9:
        top = ops[-1][-1][1]        # the wall over the top opening belongs to the right slab: no seam up the middle
        # a flat head: the left slab stops at the head's corner (its last point on the centre line would double back)
        while len(left) > 2 and abs(left[-1][1] - top) < 1e-9 and abs(left[-2][1] - top) < 1e-9:
            left.pop()
    if top is None and (not ops or ops[-1][-1][0] < 1e-6):
        left.append((cx, z1))
    left.append((x0, top if top is not None else z1))
    left = _dedupe(left)
    right = []
    lower = left if top is None else left[:-1]
    for (x, z) in reversed(lower):
        xr = 2 * cx - x
        if abs(x - x0) < 1e-9:
            xr = x1
        right.append((xr, z))
    if top is not None:          # the far side up to the top, across, down to the crown, then down the openings
        right = [(x1, z1), (x0, z1), (x0, top)] + right
    if only != 'r':
        N.side_poly(k, left, y0, y1, c, ink=ink)
    if only != 'l':
        N.side_poly(k, _dedupe(right), y0, y1, c, ink=ink)


def _dedupe(pts):
    out = []
    for p in pts:
        if not out or abs(out[-1][0] - p[0]) > 1e-6 or abs(out[-1][1] - p[1]) > 1e-6:
            out.append(p)
    if len(out) > 2 and abs(out[0][0] - out[-1][0]) < 1e-6 and abs(out[0][1] - out[-1][1]) < 1e-6:
        out.pop()
    return out


def full_outline(cx, half):
    """the closed outline [(x, z), ...] of a symmetric opening from its half profile"""
    right = [(cx + dx, z) for (dx, z) in half]
    left = [(cx - dx, z) for (dx, z) in reversed(half)]
    return _dedupe([(cx - half[0][0], half[0][1])] + right + left[1:])


def grow_half(half, g):
    """a half profile grown outward by g: the jambs sideways, the head radially from its springing (so every slanted
    segment of an arch stands g off the original, never flush with it)"""
    def nrm(p, q):     # the outward normal of a segment going up the profile (the opening lies toward dx = 0)
        ex, ez = q[0] - p[0], q[1] - p[1]
        L = math.hypot(ex, ez) or 1.0
        return (ez / L, -ex / L)
    n = len(half)
    out = []
    for i, (dx, z) in enumerate(half):
        na = nrm(half[i - 1], half[i]) if i > 0 else None
        nb = nrm(half[i], half[i + 1]) if i < n - 1 else None
        if na is None:
            ox, oz = nb[0] * g, 0.0
        elif nb is None:
            ox, oz = na[0] * g, na[1] * g
        else:
            bx, bz = na[0] + nb[0], na[1] + nb[1]
            L = math.hypot(bx, bz) or 1.0
            bx, bz = bx / L, bz / L
            c = max(0.35, bx * na[0] + bz * na[1])      # mitre: keep the offset g from both segments
            ox, oz = bx * g / c, bz * g / c
        out.append((dx + ox, z + oz))
    out[0] = (out[0][0], half[0][1])
    out[-1] = (0.0, out[-1][1])
    return out


def opening_fill(k, cx, half, y, c, t=0.02, ink=False, shrink=0.0):
    """a flat slab filling an opening's outline at depth y (a door leaf, a pane, a dark interior)"""
    hh = [(max(0.0, dx - shrink), z + (shrink if i == 0 else -shrink if i == len(half) - 1 else 0.0)) for i, (dx, z) in enumerate(half)]
    N.side_poly(k, full_outline(cx, hh), y, y + t, c, ink=ink)


def opening_frame(k, cx, half, yf, c, w=0.06, d=0.03, ink=True, face=-1):
    """a moulded surround following an opening's outline on a -Y facing wall at yf: a band w wide standing d proud"""
    # one U-shaped solid: the outline grown by w outside, the opening's own outline (grown 3 mm, so the band's inner
    # face never lies in the reveal's plane) inside, open at the bottom (it stands on the sill or the floor)
    zb = half[0][1]
    out = grow_half(half, w)
    inn = grow_half(half, 0.006)
    pts = [(cx - dx, z) for (dx, z) in out] + [(cx + dx, z) for (dx, z) in reversed(out[:-1])]
    pts += [(cx + dx, z) for (dx, z) in inn] + [(cx - dx, z) for (dx, z) in reversed(inn[:-1])]
    s = -1 if face < 0 else 1
    ya, yb = sorted((yf + s * d, yf - s * EMB))
    N.side_poly(k, _dedupe(pts), ya, yb, c, ink=ink)


# ------------------------------------------------------------------ mouldings
def bandx(k, prof, x0, x1, c, yf=-0.5, caps=(True, True), ink=True, back=0.0):
    """a horizontal moulding: prof [(z, projection), ...] bottom to top, extruded along X from x0 to x1 in front of
    the -Y facing plane yf, closed at the back (back m behind the plane). caps: close each end (an end where the next
    module carries the moulding on stays open, so no end caps meet back to back at a seam)"""
    pts = [(yf - p, z) for z, p in prof]
    pts.append((yf + back, prof[-1][0]))
    pts.append((yf + back, prof[0][0]))
    pts = _dedupe(pts)
    n = len(pts)
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    flip = (area < 0) != (x1 < x0)
    bm = k.m.bm
    P = k.m.parent
    a = [bm.verts.new(P @ Vector((x0, yy, zz))) for (yy, zz) in pts]
    b = [bm.verts.new(P @ Vector((x1, yy, zz))) for (yy, zz) in pts]
    fs = []
    for i in range(n):
        q = (a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])
        fs.append(bm.faces.new(tuple(reversed(q)) if flip else q))
    # caps: the x0 end faces away from x1, the x1 end away from x0
    for verts, cap, sgn in ((a, caps[0], -1), (b, caps[1], 1)):
        if not cap:
            continue
        f = bm.faces.new(verts)
        f.normal_update()
        want = (P.to_3x3() @ Vector((sgn * (1 if x1 > x0 else -1), 0, 0)))
        if f.normal.dot(want) < 0:
            f.normal_flip()
        fs.append(f)
    for f in fs:
        f.normal_update()
    k._tag(fs, c)
    k._mark(ink)
    return fs


def merlons(k, x0, x1, z, yf, yb, c, w=0.32, gap=0.18, h=0.42, kind='step', caps=True, ink=True):
    """crenellations along the top of a wall from x0 to x1 standing on z between yf (front) and yb (back): stepped
    Maghreb merlons (kind 'step': two tiers and a pointed cap), plain blocks ('block') or rounded ('round')"""
    n = max(1, int(round((x1 - x0) / (w + gap))))
    pitch = (x1 - x0) / n
    for i in range(n):
        xc = x0 + pitch * (i + 0.5)
        ww = min(w, pitch * 0.72)
        if kind == 'step':      # two tiers and a pointed cap
            pts = [(xc - ww / 2, z - 0.01), (xc + ww / 2, z - 0.01), (xc + ww / 2, z + h * 0.5), (xc + ww * 0.25, z + h * 0.5), (xc, z + h),
                   (xc - ww * 0.25, z + h * 0.5), (xc - ww / 2, z + h * 0.5)]
        elif kind == 'round':
            pts = [(xc - ww / 2, z - 0.01), (xc + ww / 2, z - 0.01)]
            for j in range(7):
                a = math.pi * j / 6
                pts.append((xc + math.cos(a) * ww / 2, z + h - ww / 2 + math.sin(a) * ww / 2))
        else:
            pts = [(xc - ww / 2, z - 0.01), (xc + ww / 2, z - 0.01), (xc + ww / 2, z + h), (xc - ww / 2, z + h)]
        N.side_poly(k, _dedupe(pts), yf, yb, c, ink=ink)
    del caps


# ------------------------------------------------------------------ screens, shutters, doors
def lattice(k, x0, x1, z0, z1, y, c, step=0.09, r=0.009, frame=None, diag=False):
    """a turned-wood lattice screen (mashrabiya) in the plane y: a frame and a grid of round spindles (or a diagonal
    trellis), each spindle a separate thin round bar"""
    if frame:
        N.frame_bars(k, x0, x1, z0, z1, y + 0.012, 0.035, 0.03, frame, face=-1)
    if diag:
        L = max(x1 - x0, z1 - z0)
        n = int(L * 2 / step)
        for s in (1, -1):
            for i in range(-n, n + 1):
                xa = x0 + i * step
                p0 = (xa, z0)
                p1 = (xa + s * (z1 - z0), z1)
                # clip to the frame
                seg = _clip(p0, p1, x0, x1, z0, z1)
                if seg:
                    (ax, az), (bx, bz) = seg
                    yy = y + (0.004 if s > 0 else 0.0)
                    k.tube([(ax, yy, az), (bx, yy, bz)], r, c, seg=4, ink=False)
        return
    nx = max(1, int((x1 - x0) / step))
    nz = max(1, int((z1 - z0) / step))
    for i in range(1, nx):          # the uprights behind, the rails 6 mm in front: square turned bars
        x = x0 + (x1 - x0) * i / nx
        k.rb(x - r, x + r, y - r, y + r, z0 + 0.005, z1 - 0.005, c, ch=0.0, ink=False)
    for j in range(1, nz):
        z = z0 + (z1 - z0) * j / nz
        k.rb(x0 + 0.005, x1 - 0.005, y - 0.006 - r, y - 0.006 + r * 0.9, z - r * 0.9, z + r * 0.9, c, ch=0.0, ink=False)


def frame4(k, x0, x1, z0, z1, yf, t, d, c, face=-1, ink=False):
    """four plain bars round an opening on a -Y facing plane (a light window frame: the stiles run full height, the
    rails between them)"""
    s = -1 if face < 0 else 1
    ya, yb = sorted((yf - s * EMB, yf + s * d))
    k.rb(x0 - t, x0, ya, yb, z0 - t, z1 + t, c, ch=0.0, ink=ink)
    k.rb(x1, x1 + t, ya, yb, z0 - t, z1 + t, c, ch=0.0, ink=ink)
    k.rb(x0, x1, ya, yb, z1, z1 + t, c, ch=0.0, ink=False)
    k.rb(x0, x1, ya, yb, z0 - t, z0, c, ch=0.0, ink=False)


def _clip(p0, p1, x0, x1, z0, z1):
    (ax, az), (bx, bz) = p0, p1
    t0, t1 = 0.0, 1.0
    dx, dz = bx - ax, bz - az
    for p, q in ((-dx, ax - x0), (dx, x1 - ax), (-dz, az - z0), (dz, z1 - az)):
        if abs(p) < 1e-9:
            if q < 0:
                return None
            continue
        t = q / p
        if p < 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
    if t1 - t0 < 0.02:
        return None
    return (ax + dx * t0, az + dz * t0), (ax + dx * t1, az + dz * t1)


def shutter(k, x0, x1, z0, z1, y, c, slat=None, open_=0.0, hinge='l', face=-1, shade='woodD'):
    """a louvred shutter leaf: the board with its stiles and rails standing proud (a frame 8 mm proud of the louvre
    field), the louvres drawn as a ladder of shadow lines across the field; open_ swings it (degrees) about its hinge
    side out from the -Y facing wall"""
    hx = x0 if hinge == 'l' else x1
    k.push(hx, y, (-open_ if hinge == 'l' else open_))
    a, b = (0.0, x1 - x0) if hinge == 'l' else (x0 - x1, 0.0)
    t = 0.035
    k.rb(a + 0.004, b - 0.004, -0.017, 0.0, z0 + 0.004, z1 - 0.004, slat or c, ch=0.0, ink=False)
    k.rb(a, a + t, -0.025, -0.014, z0, z1, c, ch=0.0, ink=False)
    k.rb(b - t, b, -0.025, -0.014, z0, z1, c, ch=0.0, ink=False)
    k.rb(a + t, b - t, -0.025, -0.014, z0, z0 + t * 1.6, c, ch=0.0, ink=False)
    k.rb(a + t, b - t, -0.025, -0.014, z1 - t, z1, c, ch=0.0, ink=False)
    n = max(3, int((z1 - z0 - 3 * t) / 0.07))
    lines = []
    for i in range(n):
        z = z0 + t * 1.6 + (z1 - z0 - t * 2.6) * (i + 0.5) / n
        lines.append([(a + t, -0.0205, z - 0.008), (b - t, -0.0205, z - 0.008), (b - t, -0.0205, z + 0.006), (a + t, -0.0205, z + 0.006)])
    k.polys(lines, shade if shade in k.pal.names else c, (0, -1, 0))
    k.pop()


def studded_door(k, cx, half, y, wood, stud, band=None, leaves=2, rnd=None):
    """a planked door leaf (or a pair) filling an opening's outline at y (the face at y, standing toward -Y): vertical
    planks with seams, iron bands with rows of studs, a ring knocker on each leaf"""
    ol = full_outline(cx, half)
    N.side_poly(k, ol, y, y + 0.05, wood, ink=False)
    w = half[0][0] * 2
    zb, zt = half[0][1], half[-1][1]
    np_ = max(3, int(w / 0.13))
    for i in range(1, np_):
        x = cx - w / 2 + w * i / np_
        if leaves == 2 and abs(x - cx) < 0.03:
            continue
        zz = _zat(half, abs(x - cx))
        k.polys([[(x - 0.007, y - 0.003, zb + 0.01), (x + 0.007, y - 0.003, zb + 0.01), (x + 0.007, y - 0.003, zz - 0.03), (x - 0.007, y - 0.003, zz - 0.03)]],
                'woodD' if 'woodD' in k.pal.names else wood, (0, -1, 0))
    if leaves == 2:
        k.rb(cx - 0.012, cx + 0.012, y - 0.014, y + 0.012, zb + 0.01, zt - 0.05, band or stud, ch=0.002, ink=False)
    for zz in (zb + 0.25, zb + (zt - zb) * 0.55):
        k.rb(cx - w / 2 + 0.03, cx + w / 2 - 0.03, y - 0.008, y + 0.002, zz - 0.03, zz + 0.03, band or stud, ch=0.003, ink=False)
        m = max(3, int(w / 0.15))
        for i in range(m):
            x = cx - w / 2 + 0.06 + (w - 0.12) * (i + 0.5) / m
            k.cylr(x, y - 0.006, zz, 0.013, 0.014, stud, seg=4, r2=0.006, rot=(90, 0, 0), ink=False)
    for s in ((-1, 1) if leaves == 2 else (1,)):
        x = cx + s * w * 0.22
        k.cylr(x, y - 0.006, zb + 1.1, 0.03, 0.012, stud, seg=6, rot=(90, 0, 0), ink=False)


def _zat(half, dx):
    """the opening's top height at half-width offset dx"""
    best = half[-1][1]
    for (a, za), (b, zb) in zip(half, half[1:]):
        lo, hi = min(a, b), max(a, b)
        if lo - 1e-6 <= dx <= hi + 1e-6 and abs(a - b) > 1e-6:
            t = (dx - a) / (b - a)
            return za + (zb - za) * t
    return best


# ------------------------------------------------------------------ stairs (walkable boxes in piece coordinates:
# never call these inside k.push, the collision empties only take the piece's base turn)
def stairs_x(k, y0, y1, xs, xe, zt, n, tread, riser=None, z0=0.0, solid=True, nose=None, wcol=True):
    """a straight flight along X from the floor at x = xs up to x = xe (either direction) at height zt over y0..y1:
    n steps of equal rise, each a chamfered tread on a solid riser block (solid=False: open treads), a nosing strip,
    one walkable box per step (rise <= 0.35 m keeps robots climbing)"""
    s = 1 if xe > xs else -1
    run = abs(xe - xs) / n
    rise = (zt - z0) / n
    for i in range(n):
        xa, xb = sorted((xs + s * i * run, xs + s * (i + 1) * run))
        zi = z0 + (i + 1) * rise
        if solid:
            k.rb(xa, xb, y0, y1, z0, zi - 0.04, riser or tread, ch=0.0, ink=False)
            k.rb(xa - (0.02 if s > 0 else -0.003), xb + (0.02 if s < 0 else -0.003), y0 + 0.01, y1 - 0.01, zi - 0.045, zi, tread, ch=0.0)
        else:
            k.rb(xa, xb, y0 + 0.04, y1 - 0.04, zi - 0.06, zi, tread, ch=0.01)
        if nose:
            xn = xa if s > 0 else xb
            k.rb(xn - 0.012, xn + 0.012, y0 + 0.03, y1 - 0.03, zi - 0.03, zi + 0.004, nose, ch=0.0, ink=False)
        if wcol:
            k.wcol(xa, xb, y0, y1, z0, zi)


def stairs_y(k, x0, x1, ys, ye, zt, n, tread, riser=None, z0=0.0, solid=True, nose=None, wcol=True):
    """stairs_x along Y (from y = ys up to y = ye)"""
    s = 1 if ye > ys else -1
    run = abs(ye - ys) / n
    rise = (zt - z0) / n
    for i in range(n):
        ya, yb = sorted((ys + s * i * run, ys + s * (i + 1) * run))
        zi = z0 + (i + 1) * rise
        if solid:
            k.rb(x0, x1, ya, yb, z0, zi - 0.04, riser or tread, ch=0.0, ink=False)
            k.rb(x0 + 0.01, x1 - 0.01, ya - (0.02 if s > 0 else -0.003), yb + (0.02 if s < 0 else -0.003), zi - 0.045, zi, tread, ch=0.0)
        else:
            k.rb(x0 + 0.04, x1 - 0.04, ya, yb, zi - 0.06, zi, tread, ch=0.01)
        if nose:
            yn = ya if s > 0 else yb
            k.rb(x0 + 0.03, x1 - 0.03, yn - 0.012, yn + 0.012, zi - 0.03, zi + 0.004, nose, ch=0.0, ink=False)
        if wcol:
            k.wcol(x0, x1, ya, yb, z0, zi)


# ------------------------------------------------------------------ small props
def crate(k, x0, x1, y0, y1, z0, z1, wood, wood2, stencil=None, sc=None, ink=True):
    """a light timber crate: the box, plank seams across its front and back, end battens on the front, a stencil"""
    k.rb(x0, x1, y0, y1, z0, z1, wood, ch=0.0, ink=ink)
    h = z1 - z0
    for zz in (z0 + h / 3, z0 + 2 * h / 3):
        for (ya, s) in ((y0, -1), (y1, 1)):
            k.rb(x0 + 0.02, x1 - 0.02, *sorted((ya - s * EMB, ya + s * 0.004)), zz - 0.006, zz + 0.006, wood2, ch=0.0, ink=False)
    bt = min(0.06, (x1 - x0) * 0.12)
    for xa in (x0 + 0.01, x1 - 0.01 - bt):
        k.rb(xa, xa + bt, y0 - 0.014, y0, z0 + 0.01, z1 - 0.01, wood2, ch=0.0, ink=False)
    if stencil:
        k.text(stencil, min(h * 0.14, 0.08), (x0 + x1) / 2, y0 - 0.008, z0 + h * 0.4, sc or 'ink', font='cond', maxw=(x1 - x0) * 0.6)


def basket(k, x, y, z, r, h, c, rim=None, seg=8, fill=None, fill_h=0.0, cone=0.0):
    """a woven basket (ribbed lathe, a rolled rim) with its contents: a heaped fill colour and an optional cone of
    spice standing up from it (cone = its height)"""
    k.lathe([(0.0, 0.0), (r * 0.78, 0.0), (r * 0.95, h * 0.4), (r, h), (r * 0.9, h), (0.0, h * 0.4)], c, seg=seg, x=x, y=y, z=z, rib=(seg, 0.06), ink=False)
    if rim:
        k.lathe([(r * 0.98, h - 0.015), (r * 1.04, h), (r * 0.98, h + 0.015)], rim, seg=seg, x=x, y=y, z=z, ink=False, caps=False)
    if fill:
        if cone > 0:
            prof = [(r * 0.93, h - 0.01), (r * 0.78, h + fill_h), (r * 0.42, h + fill_h + cone * 0.45), (r * 0.16, h + fill_h + cone * 0.85),
                    (0.0, h + fill_h + cone)]
            k.lathe(prof, fill, seg=seg, x=x, y=y, z=z, rib=(seg // 2, 0.05), ink=False)
        else:
            k.lathe([(r * 0.93, h - 0.01), (r * 0.82, h + fill_h * 0.7), (r * 0.45, h + fill_h), (0.0, h + fill_h * 1.05)], fill, seg=seg, x=x, y=y, z=z,
                    ink=False)


def jar(k, x, y, z, r, h, body, band=None, kind=0, seg=8, handles=False, ink=False):
    """an amphora / water jar / vase (kind 0 big belly, 1 tall neck, 2 squat bowl), a painted band, a rolled lip,
    optional loop handles"""
    import nm58_kit as X
    if kind == 0:
        prof = [(0.0, 0.0), (0.32, 0.0), (0.7, 0.12), (0.98, 0.42), (1.0, 0.55), (0.82, 0.78), (0.42, 0.9), (0.36, 0.96), (0.44, 1.0), (0.36, 1.0),
                (0.3, 0.94)]
    elif kind == 1:
        prof = [(0.0, 0.0), (0.45, 0.0), (0.82, 0.18), (0.9, 0.38), (0.6, 0.6), (0.28, 0.74), (0.25, 0.94), (0.36, 1.0), (0.26, 1.0), (0.2, 0.95)]
    else:
        prof = [(0.0, 0.0), (0.5, 0.0), (0.92, 0.3), (1.0, 0.62), (0.9, 0.86), (0.8, 0.94), (0.86, 1.0), (0.76, 1.0), (0.7, 0.92)]
    sel = None
    if band:
        bi = {0: (3, 4), 1: (2, 3), 2: (2, 3)}[kind]
        sel = lambda i: band if i in bi else body
    k.lathe([(rr * r, zz * h) for rr, zz in prof], sel or body, seg=seg, x=x, y=y, z=z, ink=ink)
    if handles:
        for s in (-1, 1):
            zh = h * (0.72 if kind != 2 else 0.8)
            X.ring(k, x + s * r * (0.62 if kind == 0 else 0.5), y, z + zh, r * 0.18, r * 0.05, body, seg=6, tseg=3, rot=(90, 0, 0))


def sack(k, rnd, x, y, z, r, h, c, tie, fill=None, open_=False):
    """a filled burlap sack: a pillowed belly; open_: the mouth rolled down over the filling (grain, beans, spice),
    otherwise a gathered neck and tie"""
    prof = [(0.0, 0.0), (0.72, 0.02), (0.97, 0.2), (1.0, 0.45), (0.92, 0.72)]
    if open_:
        prof += [(0.96, 0.84), (1.02, 0.9), (0.96, 0.95), (0.88, 0.93)]
        k.lathe([(pr * r, pz * h) for pr, pz in prof], c, seg=8, x=x, y=y, z=z, a0=rnd.uniform(0, 1), rib=(8, 0.05), ink=False)
        if fill:
            k.lathe([(0.9 * r, 0.86 * h), (0.75 * r, 0.96 * h), (0.35 * r, 1.04 * h), (0.0, 1.07 * h)], fill, seg=8, x=x, y=y, z=z, ink=False)
        return
    prof += [(0.5, 0.88), (0.24, 0.94), (0.0, 0.95)]
    k.lathe([(pr * r, pz * h) for pr, pz in prof], c, seg=8, x=x, y=y, z=z, a0=rnd.uniform(0, 1), rib=(8, 0.05), ink=False)
    k.lathe([(0.2 * r, h * 0.9), (0.26 * r, h * 0.93), (0.2 * r, h * 0.96)], tie, seg=6, x=x, y=y, z=z, ink=False, caps=False)
    k.lathe([(0.16 * r, h * 0.95), (0.27 * r, h * 1.05), (0.12 * r, h * 1.12), (0.0, h * 1.13)], c, seg=6, x=x, y=y, z=z, ink=False)


def pierced_lantern(k, x, y, z, r, h, metal, glass, kind=0, hang=None):
    """a pierced brass lantern (unlit: coloured glass panes in a metal cage): kind 0 a tall onion, 1 a hexagonal box,
    2 a star globe; a cap, a hanging ring and a finial; hang: the height its chain comes down from (it ends through
    the ring)"""
    import nm58_kit as X
    if kind == 0:
        prof = [(0.0, 0.0), (r * 0.35, 0.0), (r * 0.9, h * 0.22), (r, h * 0.45), (r * 0.7, h * 0.7), (r * 0.25, h * 0.85), (0.0, h * 0.86)]
        k.lathe(prof, glass, seg=8, x=x, y=y, z=z, ink=False)
        for i in range(4):
            a = i / 4 * 2 * math.pi + math.pi / 8
            pts = [(x + math.cos(a) * pr * 1.03, y + math.sin(a) * pr * 1.03, z + pz) for pr, pz in prof[1:-1]]
            k.tube(pts, r * 0.035, metal, seg=3, ink=False)
    elif kind == 1:
        prof = [(0.0, 0.0), (r * 0.7, 0.0), (r, h * 0.15), (r, h * 0.7), (r * 0.6, h * 0.85), (0.0, h * 0.86)]
        k.lathe(prof, glass, seg=6, x=x, y=y, z=z, ink=False)
        for i in range(6):
            a = i / 6 * 2 * math.pi
            k.tube([(x + math.cos(a) * r * 1.02, y + math.sin(a) * r * 1.02, z + h * 0.15), (x + math.cos(a) * r * 1.02, y + math.sin(a) * r * 1.02, z + h * 0.7)],
                   r * 0.05, metal, seg=3, ink=False)
        for zz in (h * 0.16, h * 0.69):
            k.lathe([(r * 1.012, zz - 0.012), (r * 1.07, zz), (r * 1.012, zz + 0.012)], metal, seg=6, x=x, y=y, z=z, ink=False, caps=False)
    else:
        k.lathe([(0.0, 0.0), (r * 0.5, h * 0.06), (r, h * 0.42), (r * 0.5, h * 0.8), (0.0, h * 0.86)], glass, seg=8, x=x, y=y, z=z, ink=False)
        for i in range(4):
            a = i / 4 * 2 * math.pi + math.pi / 8
            k.tube([(x, y, z + h * 0.02), (x + math.cos(a) * r * 1.04, y + math.sin(a) * r * 1.04, z + h * 0.42), (x, y, z + h * 0.84)], r * 0.035, metal, seg=3,
                   ink=False)
    k.lathe([(r * 0.3, h * 0.84), (r * 0.42, h * 0.9), (r * 0.12, h), (0.0, h * 1.02)], metal, seg=6, x=x, y=y, z=z, ink=False)
    X.ring(k, x, y, z + h * 1.06, r * 0.14, r * 0.03, metal, seg=5, tseg=3, rot=(90, 0, 0))
    if hang is not None:
        k.tube([(x, y, hang), (x, y, z + h * 1.06)], 0.005, metal, seg=3, ink=False)


# ------------------------------------------------------------------ far silhouettes (no outline, cheap)
def far_block(k, rnd, x0, x1, y0, y1, z0, h, wall, shade, win=None, roof=None, parapet=True, dome=None):
    """a far flat-roofed house: a body with a shaded side, an optional parapet lip, a few dark window slots on its
    front (-Y), an optional dome on top (colour)"""
    k.rb(x0, x1, y0, y1, z0, z0 + h, wall, ch=0.0, ink=False)
    k.rb(x1 - 0.004, x1 + 0.006, y0 + 0.02, y1 - 0.02, z0 + 0.02, z0 + h - 0.02, shade, ch=0.0, ink=False)
    if parapet:
        k.rb(x0 - 0.05, x1 + 0.05, y0 - 0.05, y1 + 0.05, z0 + h, z0 + h + 0.35, roof or wall, ch=0.0, ink=False)
    if win:
        n = max(1, int((x1 - x0) / 1.6))
        for fl in range(max(1, int(h / 3.2))):
            for i in range(n):
                if rnd.random() < 0.3:
                    continue
                xc = x0 + (x1 - x0) * (i + 0.5) / n
                zc = z0 + 1.4 + fl * 3.2
                if zc + 0.6 > z0 + h:
                    continue
                k.rb(xc - 0.28, xc + 0.28, y0 - 0.006, y0 + 0.004, zc, zc + 0.9, win, ch=0.0, ink=False)
    if dome:
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        r = min(x1 - x0, y1 - y0) * 0.42
        prof = [(r, 0.0)] + [(r * math.cos(math.pi / 2 * i / 5), r * 0.95 * math.sin(math.pi / 2 * i / 5)) for i in range(1, 6)]
        prof[-1] = (0.0, prof[-1][1])
        k.lathe(prof, dome, seg=10, x=cx, y=cy, z=z0 + h + (0.35 if parapet else 0.0), ink=False)


def far_tower(k, rnd, x, y, w, d, h, wall, glass, band=None, crown=None, step=3.6, setback=None):
    """a far office tower: a body, window bands every `step` m on its four faces (thin slabs standing 6 mm proud),
    an optional setback crown and a roof plant box"""
    k.rb(x - w / 2, x + w / 2, y - d / 2, y + d / 2, 0.0, h, wall, ch=0.0, ink=False)
    n = int(h / step)
    for i in range(n):
        z = i * step + step * 0.35
        if z + step * 0.45 > h - 0.4:
            break
        k.rb(x - w / 2 - 0.006, x + w / 2 + 0.006, y - d / 2 - 0.006, y + d / 2 + 0.006, z, z + step * 0.45, glass, ch=0.0, ink=False)
    if setback:
        w2, d2, h2 = w * setback[0], d * setback[0], setback[1]
        k.rb(x - w2 / 2, x + w2 / 2, y - d2 / 2, y + d2 / 2, h - 0.01, h + h2, crown or wall, ch=0.0, ink=False)
    k.rb(x - w * 0.25, x + w * 0.2, y - d * 0.2, y + d * 0.25, h - 0.01 + (setback[1] if setback else 0.0), h + 1.6 + (setback[1] if setback else 0.0),
         band or wall, ch=0.0, ink=False)


def sea_tile(k, rnd, name, sea, dark, foam, size=120.0, swell=0.12):
    """a square of open sea: a gentle swell lofted over the square, long darker bands and scattered white caps"""
    k.begin()
    h = size / 2
    st = []
    for i in range(7):
        x = -h + size * i / 6
        prof = [(-h, -0.4)]
        for j in range(9):
            y = -h + size * j / 8
            prof.append((y, 0.0 if j in (0, 8) or i in (0, 6) else swell * math.sin(i * 1.7 + j * 2.3)))
        prof.append((h, -0.4))
        st.append((x, prof))
    N.loft_x(k, st, lambda i, j: sea, ink=False, caps=True)
    q = []
    for i in range(16):
        x, y = rnd.uniform(-h + 5, h - 5), rnd.uniform(-h + 5, h - 5)
        L, w = rnd.uniform(10, 22) * size / 120, rnd.uniform(0.6, 1.4)
        q.append([(x - L / 2, y, swell + 0.04), (x + L / 2, y + 0.3, swell + 0.04), (x + L / 2, y + 0.3 + w, swell + 0.04), (x - L / 2, y + w, swell + 0.04)])
    k.polys(q, dark, (0, 0, 1))
    f = []
    for i in range(24):
        x, y = rnd.uniform(-h + 2, h - 2), rnd.uniform(-h + 2, h - 2)
        L = rnd.uniform(0.8, 2.5)
        f.append([(x, y, swell + 0.06), (x + L, y + 0.15, swell + 0.06), (x + L * 0.6, y + 0.4, swell + 0.06)])
    k.polys(f, foam, (0, 0, 1))
    noink(k)
    k.finish(name)


def ridge(k, rnd, name, L, H, D, cols, n=14, seed_shape=0.0):
    """a far range of hills or dunes: a lofted silhouette L long (X), H high, D deep, its crest wandering; cols =
    fn(z, nz) -> palette name"""
    k.begin()
    st = []
    for i in range(n + 1):
        x = -L / 2 + L * i / n
        e = 0.0 if i in (0, n) else 1.0
        c1 = H * e * (0.55 + 0.45 * math.sin(i * 0.9 + seed_shape) * math.cos(i * 0.37 + 1.1 * seed_shape)) + 0.5
        pk = rnd.uniform(-0.25, 0.25) * D
        st.append((x, [(-D / 2, -1.0), (-D / 2 + D * 0.2, c1 * 0.45), (pk, c1), (D / 2 - D * 0.25, c1 * 0.55), (D / 2, -1.0)]))
    N.loft_x(k, st, lambda i, j: cols(j), ink=False, caps=True)
    noink(k)
    k.finish(name)
