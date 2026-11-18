"""Shared shapes for the map asset upgrade, batch C (kit-factory, kit-livingroom, kit-garden, kit-factory2).

Organic forms (park trees, firs, clipped hedge masses) are faceted convex hulls in several overlapping lumps, shaded
by facet direction (sunlit tops, mid sides, dark undersides) so they read as volumes instead of one coloured blob.
Hard-surface helpers build real sub-parts: the timber crate (corner posts, frame rails, braces, plank seams, skids),
the treaded tyre (shoulders, lugs, dished rim, bolt circle), cast-concrete lifts and tie holes, block joints, and the
front of a distant hall (pilasters, bands, framed windows).

Every helper draws through a kit_base.Kit `k` in its current push() frame (model_hull and pillow_pts serve kits built
on an ib_lib Model directly) and takes palette names from the caller, so it works in any kit that has those colours.
Nothing here adds collision.
"""
import math


def model_hull(m, pts, color):
    """Convex hull of points (in m.parent space) as one shape of an ib_lib Model (for kits built on Model directly,
    like kit-livingroom); color: palette name or fn(face) -> name. Returns the new shape id."""
    import bmesh
    from mathutils import Vector
    P = m.parent
    vs = [m.bm.verts.new(P @ Vector(p)) for p in pts]
    res = bmesh.ops.convex_hull(m.bm, input=vs)
    junk = list({g for g in res['geom_interior'] + res['geom_unused'] if isinstance(g, bmesh.types.BMVert)})
    if junk:
        bmesh.ops.delete(m.bm, geom=junk, context='VERTS')
    fs = [g for g in res['geom'] if isinstance(g, bmesh.types.BMFace) and g.is_valid]
    bmesh.ops.recalc_face_normals(m.bm, faces=fs)
    m.nshape += 1
    for f in fs:
        f[m.shape] = m.nshape
        f.normal_update()
        f.material_index = m.pal.index(color(f) if callable(color) else color)
    return m.nshape


def pillow_pts(hx, hy, h, base=0.0, corner_lift=0.14, edge=0.3, n=5):
    """Points of a floor cushion: a domed top over a flat-bottomed body whose corners lift and pinch to the seam."""
    pts = []
    for i in range(n):
        for j in range(n):
            u = -1 + 2 * i / (n - 1)
            v = -1 + 2 * j / (n - 1)
            dome = max(0.0, 1 - u * u) ** 0.5 * max(0.0, 1 - v * v) ** 0.5
            pinch = 1.0 - 0.07 * (abs(u) * abs(v))                       # corners pull in a little
            x, y = u * hx * pinch, v * hy * pinch
            zt = base + edge * h + (1 - edge) * h * dome
            zb = base + (corner_lift * h * (abs(u) * abs(v)) if abs(u) > 0.6 or abs(v) > 0.6 else 0.0)
            pts.append((x, y, zt))
            if zt - zb > 0.01:
                pts.append((x, y, zb))
    return pts


def shade(top, mid, under, up=0.42, down=-0.38):
    """Colour function for Kit.hullp: faces looking up get `top`, faces looking down `under`, the rest `mid`."""
    def f(face):
        z = face.normal.z
        return top if z > up else (under if z < down else mid)
    return f


def ell_pts(rnd, c, rx, ry, rz, rings=((-45, 5), (5, 6), (48, 5)), jit=0.14, caps=True):
    """Irregular points on an ellipsoid (convex hull input): a few rings of jittered points plus a top and bottom."""
    cx, cy, cz = c
    pts = []
    for el, n in rings:
        a0 = rnd.uniform(0, 2 * math.pi)
        for i in range(n):
            a = a0 + (i + rnd.uniform(-0.3, 0.3)) / n * 2 * math.pi
            e = math.radians(el + rnd.uniform(-7, 7))
            kk = rnd.uniform(1.0 - jit, 1.0 + jit * 0.35)
            pts.append((cx + math.cos(a) * math.cos(e) * rx * kk, cy + math.sin(a) * math.cos(e) * ry * kk, cz + math.sin(e) * rz * kk))
    if caps:
        pts.append((cx + rnd.uniform(-0.15, 0.15) * rx, cy + rnd.uniform(-0.15, 0.15) * ry, cz + rz * rnd.uniform(0.9, 1.0)))
        pts.append((cx + rnd.uniform(-0.15, 0.15) * rx, cy + rnd.uniform(-0.15, 0.15) * ry, cz - rz * rnd.uniform(0.8, 0.95)))
    return pts


def ring(x, y, z, r, n, a0=0.0, sx=1.0, sy=1.0):
    return [(x + math.cos(a0 + i / n * 2 * math.pi) * r * sx, y + math.sin(a0 + i / n * 2 * math.pi) * r * sy, z) for i in range(n)]


def trunk(k, rnd, h, r0, r1, bark, top=(0.0, 0.0), flare=5, flare_r=2.1, flare_h=0.38):
    """A tapered trunk (two 7-point rings, the top one offset by `top`) with root spurs splayed round its foot."""
    k.hullp(ring(0, 0, 0, r0, 7, rnd.uniform(0, 1)) + ring(top[0], top[1], h, r1, 7, rnd.uniform(0, 1)), bark)
    a0 = rnd.uniform(0, 2 * math.pi)
    for i in range(flare):
        a = a0 + (i + rnd.uniform(-0.2, 0.2)) / flare * 2 * math.pi
        ca, sa = math.cos(a), math.sin(a)
        rr = r0 * flare_r * rnd.uniform(0.85, 1.1)
        w = r0 * 0.45
        hh = flare_h * rnd.uniform(0.8, 1.15)
        k.hullp([(ca * r0 * 0.3 - sa * w, sa * r0 * 0.3 + ca * w, 0.0), (ca * r0 * 0.3 + sa * w, sa * r0 * 0.3 - ca * w, 0.0),
                 (ca * rr, sa * rr, 0.0), (ca * rr * 0.8, sa * rr * 0.8, 0.05),
                 (ca * r0 * 0.5, sa * r0 * 0.5, hh)], bark)


def limb(k, base, tip, r0, r1, c):
    """A tapering branch: a 4-point ring at the base, a 3-point ring at the tip."""
    bx, by, bz = base
    tx, ty, tz = tip
    k.hullp(ring(bx, by, bz - r0, r0, 4, 0.4) + ring(bx, by, bz + r0, r0, 4, 1.1) + ring(tx, ty, tz, r1, 3, 0.2) +
            [(bx, by, bz - r0 * 1.7)], c)   # pointed foot: no flat underside to meet another limb's


def broadleaf(k, rnd, crown_c, crown_r, cols, bark=('trunk', 'trunk2'), trunk_h=2.5, trunk_r=0.2, limbs=4,
              clumps=6, low=3, core='leafD', lean=(0.0, 0.0)):
    """A park tree: tapered trunk with root spurs, `limbs` branches climbing into the crown, and a crown of overlapping
    leaf lumps (a top lump, a ring of `clumps` round the shoulders, `low` hanging lower ones) round a dark core, each
    lump shaded sunlit-top / mid / dark-under. crown_c: (x, y, z) of the crown centre; crown_r: (rx, ry, rz)."""
    cx, cy, cz = crown_c
    rx, ry, rz = crown_r
    trunk(k, rnd, trunk_h, trunk_r, trunk_r * 0.62, bark[0], top=(lean[0] * 0.5, lean[1] * 0.5))
    a0 = rnd.uniform(0, 2 * math.pi)
    for i in range(limbs):
        a = a0 + (i + rnd.uniform(-0.15, 0.15)) / limbs * 2 * math.pi
        bz = trunk_h * (0.66 + 0.26 * (i + rnd.uniform(0.15, 0.85)) / limbs)   # staggered: no two limb feet level
        L = rx * rnd.uniform(0.45, 0.62)
        f = bz / trunk_h * 0.5
        limb(k, (lean[0] * f, lean[1] * f, bz), (cx + math.cos(a) * L, cy + math.sin(a) * L, bz + rnd.uniform(0.7, 1.05)),
             trunk_r * 0.4, trunk_r * 0.16, bark[1])
    top, mid, under = cols
    # dark core: fills the gaps between the lumps so no daylight shows through the crown
    k.hullp(ell_pts(rnd, (cx, cy, cz), rx * 0.72, ry * 0.72, rz * 0.72, rings=((-30, 6), (30, 6))), core)
    k.hullp(ell_pts(rnd, (cx + rnd.uniform(-0.1, 0.1) * rx, cy + rnd.uniform(-0.1, 0.1) * ry, cz + rz * 0.4),
                    rx * 0.6, ry * 0.6, rz * 0.6), shade(top, mid, under))
    a0 = rnd.uniform(0, 2 * math.pi)
    for i in range(clumps):
        a = a0 + (i + rnd.uniform(-0.2, 0.2)) / clumps * 2 * math.pi
        d = rnd.uniform(0.5, 0.62)
        s = rnd.uniform(0.44, 0.56)
        k.hullp(ell_pts(rnd, (cx + math.cos(a) * rx * d, cy + math.sin(a) * ry * d, cz + rz * rnd.uniform(-0.12, 0.22)),
                        rx * s, ry * s, rz * s * rnd.uniform(0.85, 1.05)), shade(top, mid, under))
    a0 = rnd.uniform(0, 2 * math.pi)
    for i in range(low):
        a = a0 + (i + rnd.uniform(-0.2, 0.2)) / low * 2 * math.pi
        s = rnd.uniform(0.36, 0.44)
        k.hullp(ell_pts(rnd, (cx + math.cos(a) * rx * 0.5, cy + math.sin(a) * ry * 0.5, cz - rz * rnd.uniform(0.38, 0.5)),
                        rx * s, ry * s, rz * s * 0.85, rings=((-35, 5), (25, 6))), shade(top, mid, under))


def fir(k, rnd, h, r, trunk_h, tiers, cols, core, bark='trunk2', trunk_r=0.15, fronds=7, lit=None):
    """A conifer of drooping frond wedges: `tiers` whorls (twisted against each other, lengths and droops varied)
    round dark core cones, a tapered trunk with root spurs and a crooked leader on top."""
    trunk(k, rnd, trunk_h + 1.0, trunk_r, trunk_r * 0.6, bark, flare=4, flare_r=1.9, flare_h=0.3)
    span = h - trunk_h
    tw = rnd.uniform(0, 2 * math.pi)
    zb = th = 0.0
    for t in range(tiers):
        f = t / tiers
        zb = trunk_h + span * f * 0.78
        rr = r * (1.0 - f * 0.68)
        th = span * (0.48 - f * 0.1) if t < tiers - 1 else (h - zb) * 0.8
        col = cols[min(t, len(cols) - 1)]
        k.hullp(ring(0, 0, zb + th * 0.04 + 0.003 * t, rr * 0.42, 6, tw) + [(0, 0, zb + th * 0.95)], core)
        n = fronds - (1 if t >= tiers - 1 else 0)
        tw += math.pi / n * rnd.uniform(0.8, 1.2)
        for i in range(n):
            a = tw + (i + rnd.uniform(-0.22, 0.22)) / n * 2 * math.pi
            L = rr * rnd.uniform(0.82, 1.08)
            droop = L * rnd.uniform(0.18, 0.32)
            half = math.pi / n * rnd.uniform(0.7, 0.95)
            ca, sa = math.cos(a), math.sin(a)
            z0 = zb + th * 0.42
            P = [(ca * 0.06, sa * 0.06, z0), (ca * 0.06, sa * 0.06, zb - 0.02),
                 (math.cos(a - half) * L * 0.55, math.sin(a - half) * L * 0.55, zb + th * 0.08),
                 (math.cos(a + half) * L * 0.55, math.sin(a + half) * L * 0.55, zb + th * 0.08),
                 (math.cos(a - half * 0.6) * L * 0.5, math.sin(a - half * 0.6) * L * 0.5, zb + th * 0.2),
                 (math.cos(a + half * 0.6) * L * 0.5, math.sin(a + half * 0.6) * L * 0.5, zb + th * 0.2),
                 (ca * L, sa * L, zb - droop), (ca * L * 0.9, sa * L * 0.9, zb - droop + 0.09)]
            k.hullp(P, shade(lit, col, core) if lit else col)   # sunlit frond backs, dark undersides
    zt = zb + th * 0.55
    tx, ty = rnd.uniform(-0.06, 0.06), rnd.uniform(-0.06, 0.06)
    k.hullp(ring(0, 0, zt, 0.14, 3, 0.3) + [(tx, ty, h)], cols[-1])


def leaf_face(k, rnd, x0, x1, z0, z1, yf, s, cols, nx=3, nz=5, out=0.07, size=(0.17, 0.24), ink=False):
    """Clipped-hedge leaf masses on a face at y = yf looking toward s * Y: an nx x nz staggered grid of shaded lumps
    standing up to `out` proud of the face (half buried in it)."""
    top, mid, under = cols
    for j in range(nz):
        for i in range(nx):
            u = (i + 0.5 + (0.5 if j % 2 else 0.0) + rnd.uniform(-0.18, 0.18)) / nx
            if u > 1.02:
                u -= 1.0
            x = x0 + (x1 - x0) * u
            z = z0 + (z1 - z0) * (j + 0.5 + rnd.uniform(-0.2, 0.2)) / nz
            r = rnd.uniform(*size)
            rzz = r * rnd.uniform(0.85, 1.1)
            ry = out * rnd.uniform(0.8, 1.15) + 0.04
            x = min(max(x, x0 + r * 0.5), x1 - r * 0.5)
            z = min(max(z, z0 + rzz * 0.6), z1 - rzz * 0.4)
            k.hullp(ell_pts(rnd, (x, yf + s * (ry - 0.04 - out * 0.15), z), r, ry, rzz, rings=((-35, 4), (25, 4)),
                            jit=0.18), shade(top, mid, under), ink=ink)


def leaf_face_x(k, rnd, y0, y1, z0, z1, xf, s, cols, nx=3, nz=5, out=0.07, size=(0.17, 0.24)):
    """leaf_face on a face at x = xf looking toward s * X (the module's ends)."""
    k.push(0, 0, 90)
    leaf_face(k, rnd, y0, y1, z0, z1, -xf, -s, cols, nx=nx, nz=nz, out=out, size=size)
    k.pop()


def leaf_crown(k, rnd, x0, x1, y0, y1, z, cols, n=3, rise=0.13, ink=True):
    """A lumpy clipped top along a hedge: n shaded lumps whose tops stand `rise` above z."""
    top, mid, under = cols
    w = (x1 - x0) / n
    for i in range(n):
        x = x0 + w * (i + 0.5) + rnd.uniform(-0.06, 0.06) * w
        ry = (y1 - y0) / 2 * rnd.uniform(0.9, 1.0)
        rzz = rnd.uniform(0.2, 0.26)
        k.hullp(ell_pts(rnd, (x, (y0 + y1) / 2 + rnd.uniform(-0.02, 0.02), z + rise - rzz), w * rnd.uniform(0.58, 0.68), ry, rzz,
                        rings=((-30, 6), (20, 6), (60, 4))), shade(top, mid, under), ink=ink)


def timber_crate(k, hx, hy, h, wood, wood2, metal, lid=True, brace=True, skid=0.06, post=0.065, front=None):
    """A nailed-up timber crate: a plank body set back between square corner posts, frame rails round every face,
    a diagonal brace on the long faces, plank seams, two skids underneath and steel corner brackets at the top.
    Stays inside +-hx, +-hy and below h. `front(yf)` draws the front-face marking (stencil) on the body plane."""
    b = post
    k.bx(-hx + 0.022, hx - 0.022, -hy + 0.022, hy - 0.022, skid - 0.01, h - 0.03, wood)               # body
    for s in (-1, 1):                                                                                     # skids
        k.bx(-hx + 0.012, hx - 0.012, s * (hy - 0.08) - 0.05, s * (hy - 0.08) + 0.05, 0.0, skid, wood2)
    for sx in (-1, 1):                                                                                    # corner posts
        for sy in (-1, 1):
            x0, x1 = sorted((sx * hx, sx * (hx - b)))
            y0, y1 = sorted((sy * hy, sy * (hy - b)))
            k.bx(x0, x1, y0, y1, skid, h, wood2)
    for s in (-1, 1):
        yf = s * (hy - 0.006)
        y0, y1 = sorted((yf, s * (hy - 0.04)))
        for z0, z1 in ((skid + 0.004, skid + b), (h - b, h - 0.004)):                                     # rails
            k.bx(-hx + b - 0.004, hx - b + 0.004, y0, y1, z0, z1, wood2, ink=False)
        if brace:
            k.beam((-hx + b, s * (hy - 0.032), skid + b), (hx - b, s * (hy - 0.032), h - b), 0.04, wood2, ink=False)
        yb = s * (hy - 0.022 + 0.004)
        for z in [skid + b + (h - 2 * b - skid) * f for f in (0.25, 0.5, 0.75)]:                         # plank seams
            k.qy(-hx + b, hx - b, z - 0.006, z + 0.006, yb, s, wood2)
    for s in (-1, 1):
        xf = s * (hx - 0.006)
        x0, x1 = sorted((xf, s * (hx - 0.04)))
        for z0, z1 in ((skid + 0.004, skid + b), (h - b, h - 0.004)):
            k.bx(x0, x1, -hy + b - 0.004, hy - b + 0.004, z0, z1, wood2, ink=False)
        xb = s * (hx - 0.022 + 0.004)
        for z in [skid + b + (h - 2 * b - skid) * f for f in (0.33, 0.67)]:
            k.qx(-hy + b, hy - b, z - 0.006, z + 0.006, xb, s, wood2)
    if lid:
        zt = h - 0.03 + 0.003
        n = max(3, int(round((2 * hx - 2 * b) / 0.2)))
        for i in range(1, n):
            x = -hx + b + (2 * hx - 2 * b) * i / n
            k.qz(x - 0.006, x + 0.006, -hy + b, hy - b, zt, 1, wood2)
    # steel corner brackets over the post tops (L plates on both faces of each top corner)
    for sx in (-1, 1):
        for sy in (-1, 1):
            xa, xb = sorted((sx * (hx + 0.004), sx * (hx - b - 0.05)))
            ya, yb = sorted((sy * (hy + 0.004), sy * (hy - 0.01)))
            k.bx(xa, xb, ya, yb, h - b - 0.04, h - 0.01, metal, ink=False)
            xa, xb = sorted((sx * (hx + 0.007), sx * (hx - 0.01)))
            ya, yb = sorted((sy * (hy + 0.007), sy * (hy - b - 0.05)))
            k.bx(xa, xb, ya, yb, h - b - 0.035, h - 0.015, metal, ink=False)
    if front:
        front(-hy + 0.022)


def concrete_lifts(k, x0, x1, z0, z1, yf, s, line_c, tie_c, lift=1.2, ties=(-0.25, 0.25)):
    """Cast-in-place concrete on a face at y = yf looking toward s * Y: horizontal lift joints every `lift` m from z0
    to z1 and a pair of formwork tie holes in each lift (flat, 3 and 6 mm proud; ends 5 mm short of the sides)."""
    n = max(1, int((z1 - z0) / lift + 1e-6))
    for i in range(n + 1):
        z = z0 + i * lift
        if z0 < z < z1 - 0.05:
            k.qy(x0 + 0.005, x1 - 0.005, z - 0.011, z + 0.011, yf + s * 0.003, s, line_c)
        zt = z + lift / 2
        if i < n and zt < z1 - 0.1:
            for tx in ties:
                if x0 + 0.05 < tx < x1 - 0.05:
                    k.qy(tx - 0.022, tx + 0.022, zt - 0.022, zt + 0.022, yf + s * 0.006, s, tie_c)


def concrete_lifts_x(k, y0, y1, z0, z1, xf, s, line_c, tie_c, lift=1.2, ties=(-0.25, 0.25)):
    """concrete_lifts on a face at x = xf looking toward s * X."""
    n = max(1, int((z1 - z0) / lift + 1e-6))
    for i in range(n + 1):
        z = z0 + i * lift
        if z0 < z < z1 - 0.05:
            k.qx(y0 + 0.005, y1 - 0.005, z - 0.011, z + 0.011, xf + s * 0.003, s, line_c)
        zt = z + lift / 2
        if i < n and zt < z1 - 0.1:
            for ty in ties:
                if y0 + 0.05 < ty < y1 - 0.05:
                    k.qx(ty - 0.022, ty + 0.022, zt - 0.022, zt + 0.022, xf + s * 0.006, s, tie_c)


def block_joints(k, x0, x1, courses, yf, s, c, blk=0.4, t=0.012, skip=None):
    """Staggered vertical block joints between the coursing lines at heights `courses` (flat, 3 mm proud). skip:
    (x0, x1, z0, z1) of a painted sign the joints must not cross."""
    for i, (za, zb) in enumerate(zip(courses, courses[1:])):
        x = x0 + (0.0 if i % 2 else blk / 2) + blk / 2
        while x < x1 - 0.03:
            hit = skip and skip[0] - 0.02 < x < skip[1] + 0.02 and za < skip[3] and zb > skip[2]
            if x > x0 + 0.03 and not hit:
                k.qy(x - t / 2, x + t / 2, za + t, zb - t, yf + s * 0.003, s, c)
            x += blk


def far_facade(k, x0, x1, yf, h, wins, lit, frame, band, pil_every=4.5, pil=0.5, z0=0.0):
    """Front of a distant industrial hall (a box whose face is at y = yf, looking toward -Y): pilasters standing
    0.3 m out at the ends and between the windows, a plinth and an eaves band, and lit windows `wins` [(xa, xb, za, zb)] with a
    frame, mullions and a transom (all ink=False: they read as shading at range, not as outline noise)."""
    ws = sorted(wins)
    xs = [x0 + 0.3, x1 - 0.3 - pil] + [(a[1] + b[0]) / 2 - pil / 2 for a, b in zip(ws, ws[1:])]
    for x in xs:                                                                                          # pilasters
        k.bx(x, x + pil, yf - 0.3, yf + 0.05, z0, h - 0.45, band, ink=False)
    k.bx(x0 + 0.05, x1 - 0.05, yf - 0.18, yf + 0.03, z0 - 0.05, z0 + 1.8, band, ink=False)                # plinth
    k.bx(x0 + 0.05, x1 - 0.05, yf - 0.42, yf + 0.07, h - 0.9, h - 0.4, band, ink=False)                    # eaves band
    for (xa, xb, za, zb) in wins:
        k.qy(xa, xb, za, zb, yf - 0.03, -1, lit)
        k.bx(xa - 0.18, xb + 0.18, yf - 0.16, yf + 0.05, za - 0.25, za, frame, ink=False)                 # sill
        k.bx(xa - 0.12, xb + 0.12, yf - 0.1, yf + 0.05, zb, zb + 0.15, frame, ink=False)                  # head
        for t in (1, 2):                                                                                  # mullions
            xm = xa + (xb - xa) * t / 3
            k.qy(xm - 0.06, xm + 0.06, za, zb, yf - 0.06, -1, frame)
        k.qy(xa, xb, (za + zb) / 2 - 0.05, (za + zb) / 2 + 0.05, yf - 0.09, -1, frame)                     # transom


def tyre(k, x, y, z, r, w, rub, lug, rim, hub, bolt, standing=False, n=14, rim_r=None, seg=16):
    """A big tyre with rounded shoulders, chunky tread lugs round the crown, a dished rim with a hub and a bolt
    circle on the open face(s). Lying (axis Z): from z up to z + w, rim on top. Standing (axis Y): from y to y + w,
    centre height z, rims on both faces."""
    rr = rim_r or r * 0.56
    sh = min(0.09, w * 0.2)
    if standing:
        R = lambda s: (-90 * s, 0, 0)       # s = +1: grows toward +Y; -1: toward -Y
        k.cyl(x, y, z, r - 0.07, r, sh, rub, seg=seg, rot=R(1))
        k.cyl(x, y + sh, z, r, r, w - 2 * sh, rub, seg=seg, rot=R(1), caps=False)
        k.cyl(x, y + w - sh, z, r, r - 0.07, sh, rub, seg=seg, rot=R(1))
        for i in range(n):
            a = (i + 0.5) / n * 2 * math.pi
            tw = 2 * math.pi * r / n * 0.48
            k.bxr(x + math.sin(a) * (r + 0.012), y + w / 2 + (0.03 if i % 2 else -0.03), z + math.cos(a) * (r + 0.012),
                  tw, w - 2 * sh - 0.08, 0.05, lug, rot=(0, math.degrees(a), 0), ink=False)
        for yf, s in ((y, -1), (y + w, 1)):
            k.cyl(x, yf, z, rr, rr, 0.006, rim, seg=12, rot=R(s), ink=False)
            k.cyl(x, yf + s * 0.006, z, rr * 0.42, rr * 0.34, 0.06, hub, seg=10, rot=R(s), ink=False)
            for i in range(6):
                a = i / 6 * 2 * math.pi
                k.cyl(x + math.cos(a) * rr * 0.68, yf + s * 0.006, z + math.sin(a) * rr * 0.68, 0.035, 0.035, 0.025, bolt, seg=6, rot=R(s), ink=False)
        return
    k.cyl(x, y, z, r - 0.07, r, sh, rub, seg=seg)
    k.cyl(x, y, z + sh, r, r, w - 2 * sh, rub, seg=seg, caps=False)
    k.cyl(x, y, z + w - sh, r, r - 0.07, sh, rub, seg=seg)
    for i in range(n):
        a = (i + 0.5) / n * 2 * math.pi
        tw = 2 * math.pi * r / n * 0.48
        k.bxr(x + math.cos(a) * (r + 0.012), y + math.sin(a) * (r + 0.012), z + w / 2 + (0.03 if i % 2 else -0.03),
              0.05, tw, w - 2 * sh - 0.08, lug, rot=(0, 0, math.degrees(a)), ink=False)
    k.cyl(x, y, z + w, rr, rr, 0.006, rim, seg=12, ink=False)
    k.cyl(x, y, z + w + 0.006, rr * 0.42, rr * 0.34, 0.06, hub, seg=10, ink=False)
    for i in range(6):
        a = i / 6 * 2 * math.pi
        k.cyl(x + math.cos(a) * rr * 0.68, y + math.sin(a) * rr * 0.68, z + w + 0.006, 0.035, 0.035, 0.025, bolt, seg=6, ink=False)


def pallet(k, hx, hy, deck, wood2, ink_c=None):
    """A wooden block pallet (+-hx, +-hy, top at 0.14): three bottom boards, nine blocks, three stringer boards and
    seven deck boards with gaps, instead of a solid slab. deck / wood2: the light and dark timber colours."""
    for y in (-hy + 0.07, 0.0, hy - 0.07):                                         # bottom boards (along x)
        k.bx(-hx + 0.01, hx - 0.01, y - 0.07, y + 0.07, 0.0, 0.022, wood2, ink=False)
    for x in (-hx + 0.07, 0.0, hx - 0.07):
        for y in (-hy + 0.07, 0.0, hy - 0.07):                                     # blocks
            k.bx(x - 0.065, x + 0.065, y - 0.06, y + 0.06, 0.018, 0.1, wood2)
        k.bx(x - 0.07, x + 0.07, -hy + 0.02, hy - 0.02, 0.097, 0.12, wood2, ink=False)   # stringers (along y)
    n = 7
    w = (2 * hx - 0.02) / n
    for i in range(n):                                                             # deck boards with gaps
        x = -hx + 0.01 + w * (i + 0.5)
        k.bx(x - w * 0.42, x + w * 0.42, -hy, hy, 0.117, 0.14, deck)
