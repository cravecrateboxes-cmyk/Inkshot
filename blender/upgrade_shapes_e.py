"""Shared shapes for the map asset upgrade pass, batch E (kit-spire, kit-foundry, kit-parking, kit-hotel).

Works on any kit whose `k` keeps the open Model in k.m (k.m.parent = the current frame) and marks outline-free shapes
with k._mark(ink): kit_base.Kit and the kit-office Kit (kit-spire's SKit) both do. Organic shapes are convex hulls of
jittered points, so the baked ink shell wraps them like the spheres they replace; fine detail is passed ink=False by
the caller. Nothing here moves a piece's origin, footprint, sockets or collision boxes."""
import math

import bmesh
from mathutils import Vector


# ---------------------------------------------------------------------------------------------- primitives
def hull(k, pts, color, ink=True):
    """Convex hull of points (piece frame) as one shape; color: palette name or fn(face) -> name."""
    m = k.m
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
        f.normal_update()
        f[m.shape] = m.nshape
        f.material_index = m.pal.index(color(f) if callable(color) else color)
    k._mark(ink)
    return fs


def leafcol(top, mid, low):
    """Foliage shading by face normal: the lit top, the side, the shaded underside."""
    def fn(f):
        nz = f.normal.z
        return top if nz > 0.45 else (low if nz < -0.25 else mid)
    return fn


def blob(k, rnd, c, r, color, n=11, squash=(1.0, 1.0, 0.8), jag=0.18, ink=True):
    """Irregular faceted lump (a foliage clump, a clipped lobe): a jittered golden-spiral sphere, hulled."""
    pts = []
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        rr = math.sqrt(max(0.0, 1 - z * z))
        a = i * 2.39996 + rnd.uniform(-0.3, 0.3)
        kk = r * rnd.uniform(1 - jag, 1 + jag * 0.5)
        pts.append((c[0] + math.cos(a) * rr * kk * squash[0], c[1] + math.sin(a) * rr * kk * squash[1], c[2] + z * kk * squash[2]))
    return hull(k, pts, color, ink=ink)


def limb(k, a, b, r0, r1, color, seg=5, ink=True):
    """A tapered limb from a to b (a frustum hull of two rings, r0 at a, r1 at b)."""
    a, b = Vector(a), Vector(b)
    ax = (b - a).normalized()
    side = Vector((1, 0, 0)) if abs(ax.x) < 0.9 else Vector((0, 1, 0))
    side = (side - ax * side.dot(ax)).normalized()
    up = ax.cross(side)
    pts = []
    for p, r in ((a, r0), (b, r1)):
        for i in range(seg):
            t = i / seg * 2 * math.pi
            q = p + side * math.cos(t) * r + up * math.sin(t) * r
            pts.append(tuple(q))
    return hull(k, pts, color, ink=ink)


# ---------------------------------------------------------------------------------------------- plants
def clump(k, rnd, c, r, fc, lobes=3, n=9, flat=0.72, ink=True):
    """A foliage clump read as several leaf masses, not one ball: a core lobe and `lobes` smaller lobes pushed out
    round it (alternating up and down), each a faceted hull lit by `fc`."""
    blob(k, rnd, c, r * 0.82, fc, n=n + 2, squash=(1.0, 1.0, flat), jag=0.16, ink=ink)
    a0 = rnd.uniform(0, 2 * math.pi)
    for i in range(lobes):
        a = a0 + (i + rnd.uniform(-0.2, 0.2)) / lobes * 2 * math.pi
        d = r * rnd.uniform(0.45, 0.6)
        dz = r * (0.22 if i % 2 == 0 else -0.12) * rnd.uniform(0.6, 1.2)
        blob(k, rnd, (c[0] + math.cos(a) * d, c[1] + math.sin(a) * d, c[2] + dz), r * rnd.uniform(0.5, 0.62), fc,
             n=n, squash=(1.0, 1.0, flat), jag=0.2, ink=ink)


def crown_tree(k, rnd, fork, ends, fc, bark, r_end=0.9, lobes=3, twig=0.07, top=None):
    """A broadleaf crown from a fork point: a limb to each end point (a crooked elbow halfway, a twig off it) and a
    lobed clump at every end, plus an optional top clump (x, y, z, r) over the fork."""
    for (x, y, z) in ends:
        mid = ((fork[0] + x) / 2 + rnd.uniform(-0.15, 0.15), (fork[1] + y) / 2 + rnd.uniform(-0.15, 0.15),
               (fork[2] + z) / 2 + rnd.uniform(0.05, 0.25))
        limb(k, fork, mid, 0.11, 0.08, bark)
        limb(k, mid, (x, y, z), 0.08, 0.045, bark)
        tw = (mid[0] + (x - fork[0]) * 0.25 + rnd.uniform(-0.3, 0.3), mid[1] + (y - fork[1]) * 0.25 + rnd.uniform(-0.3, 0.3), mid[2] + 0.55)
        limb(k, mid, tw, 0.045, 0.02, bark, seg=4, ink=False)
    for (x, y, z) in ends:
        clump(k, rnd, (x, y, z + r_end * 0.25), r_end * rnd.uniform(0.92, 1.08), fc, lobes=lobes)
    if top:
        clump(k, rnd, top[:3], top[3], fc, lobes=lobes + 1)


def topiary(k, rnd, c, r, fc, n=8):
    """A clipped topiary ball as a cluster of tight faceted lobes (the shears' facets), not a smooth sphere."""
    blob(k, rnd, c, r * 0.9, fc, n=14, squash=(1.0, 1.0, 0.95), jag=0.08)
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        rr = math.sqrt(max(0.0, 1 - z * z))
        a = i * 2.39996
        blob(k, rnd, (c[0] + math.cos(a) * rr * r * 0.55, c[1] + math.sin(a) * rr * r * 0.55, c[2] + z * r * 0.5), r * 0.48, fc,
             n=7, squash=(1.0, 1.0, 0.9), jag=0.1, ink=False)


# ---------------------------------------------------------------------------------------------- rocks
def rock(k, rnd, c, rx, ry, h, color, n=8, top=3, ink=True):
    """A faceted rock: a jittered ring at the base, a waist ring and a small cap (flat-ish top), hulled."""
    pts = []
    a0 = rnd.uniform(0, 2 * math.pi)
    for i in range(n):
        a = a0 + i / n * 2 * math.pi + rnd.uniform(-0.2, 0.2)
        s = rnd.uniform(0.85, 1.0)
        pts.append((c[0] + math.cos(a) * rx * s, c[1] + math.sin(a) * ry * s, c[2]))
        if i % 2 == 0:
            s2 = rnd.uniform(0.8, 1.05)
            pts.append((c[0] + math.cos(a + 0.3) * rx * s2, c[1] + math.sin(a + 0.3) * ry * s2, c[2] + h * rnd.uniform(0.35, 0.6)))
    for i in range(top):
        a = a0 + i / top * 2 * math.pi + rnd.uniform(-0.4, 0.4)
        pts.append((c[0] + math.cos(a) * rx * 0.45, c[1] + math.sin(a) * ry * 0.45, c[2] + h * rnd.uniform(0.85, 1.0)))
    return hull(k, pts, color, ink=ink)


def rock_cluster(k, rnd, cx, cy, rx, ry, h, cols, chips=2):
    """A boulder cluster: a main block, a leaning split slab against it, a broken chunk at the foot and loose chips
    (each sunk a different few cm, so no two bottoms share a plane)."""
    rock(k, rnd, (cx - rx * 0.12, cy + ry * 0.05, -0.04), rx * 0.78, ry * 0.85, h, cols[0], n=9, top=4)
    rock(k, rnd, (cx + rx * 0.38, cy - ry * 0.2, -0.047), rx * 0.5, ry * 0.55, h * 0.72, cols[1 % len(cols)], n=7, top=3)
    rock(k, rnd, (cx - rx * 0.5, cy - ry * 0.55, -0.033), rx * 0.32, ry * 0.3, h * 0.36, cols[0], n=6, top=2)
    for i in range(chips):
        a = rnd.uniform(0, 2 * math.pi)
        rock(k, rnd, (cx + math.cos(a) * rx * 0.95, cy + math.sin(a) * ry * 0.95, -0.02 - 0.004 * i), 0.07, 0.06, rnd.uniform(0.06, 0.1),
             cols[i % len(cols)], n=5, top=1, ink=False)


def frond(k, base, az, L, rise, droop, w, n, rib, cols, t=0.016):
    """A pinnate palm frond: an arching midrib from `base` along azimuth `az` (radians), rising `rise` and drooping
    `droop` at the tip, with n pairs of narrow leaflets (single triangles, no outline) swept toward the tip and
    hanging a little; leaflets shorten toward the tip. cols: leaflet colours, alternated."""
    d = Vector((math.cos(az), math.sin(az), 0.0))
    side = Vector((-math.sin(az), math.cos(az), 0.0))
    b = Vector(base)

    def at(u):
        return b + d * (L * u) + Vector((0, 0, rise * u - (rise + droop) * u * u))
    prev = at(0.0)
    for u in (0.35, 0.7, 1.0):
        q = at(u)
        k.beam(tuple(prev), tuple(q), t * (1.2 - u * 0.5), rib, ink=False)
        prev = q
    for i in range(1, n + 1):
        u = 0.12 + 0.86 * i / (n + 1)
        p, p2 = at(u), at(min(1.0, u + 0.06))
        tg = (p2 - p).normalized()
        ln = w * (1.0 - 0.55 * u)
        for s in (-1, 1):
            tip = p + side * (s * ln) + tg * (ln * 0.55) + Vector((0, 0, -ln * 0.35))
            k.poly([tuple(p - tg * 0.035), tuple(p + tg * 0.035), tuple(tip)], cols[(i + (s > 0)) % len(cols)], (0, 0, 1))
