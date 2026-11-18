"""Soft layered foliage for the late art passes (jungle ruins, robotics lab planters).

The older crowns were a few low-poly hulls (8 - 9 points, strong jag): from play distance they read as chunky
angular rocks on sticks. Here a crown is built the way a real one reads:
- rounded lobes: hulls of 14 - 18 golden-spiral points with little jag, squashed flat, lit top / side / underside by
  face normal (UE.leafcol), so the silhouette is a soft cushion, not a cut gem
- in tiers: a wide skirt of lobes at the bottom, a smaller ring over it, a cap; the inner lobes carry no outline, the
  outer skirt does (the ink line follows the crown's edge, not every lobe)
- drooping leaf clusters hanging from the skirt's rim: fans of two-sided leaf blades (a bent kite, two triangles a
  side) that break the hull's edge into leaves
Far crowns (`card_crown`) are crossed two-sided cards with a lobed outline in two tones: a handful of triangles each,
for the canopy beyond 30 m where a hull's facets cannot be seen anyway.
Everything is ink-free unless asked; the blades are thin polygons (no shell)."""
import math

from mathutils import Vector

import upgrade_shapes_e as UE


def soften(k, faces):
    """mark faces as one soft mass: ib_lib.build_object keeps every edge between them smooth (no 40-degree hard
    edges), so a low-poly lobe shades as a rounded cushion"""
    bm = k.m.bm
    lay = bm.faces.layers.int.get('soft') or bm.faces.layers.int.new('soft')
    for f in faces or ():
        if f.is_valid:
            f[lay] = 1
    return faces


def lobe(k, rnd, c, r, cols, n=16, squash=(1.0, 1.0, 0.75), jag=0.05, ink=False, tone=1):
    """one rounded leaf mass, smooth-shaded and in one colour (cols[tone]: 0 the lit tops, 1 the body, 2 the shade):
    the light rolls over it as a soft gradient instead of a patchwork of facet colours; tone=None colours it per facet
    (top / side / under)"""
    col = UE.leafcol(*cols) if tone is None else cols[tone]
    return soften(k, UE.blob(k, rnd, c, r, col, n=n, squash=squash, jag=jag, ink=ink))


def blade(k, base, d, L, W, droop, col, under=None):
    """a leaf blade from `base` along the (roughly level) direction d, its tip hanging `droop` below: a kite bent
    along its midrib, a top face and an underside (two-sided, no outline)"""
    b = Vector(base)
    d = Vector(d).normalized()
    side = Vector((-d.y, d.x, 0.0))
    if side.length < 1e-6:
        side = Vector((1.0, 0.0, 0.0))
    side.normalize()
    mid = b + d * (L * 0.48) + Vector((0, 0, -droop * 0.28))
    tip = b + d * L + Vector((0, 0, -droop))
    lft = mid + side * (W * 0.5) + Vector((0, 0, -W * 0.12))
    rgt = mid - side * (W * 0.5) + Vector((0, 0, -W * 0.12))
    for tri in ((b, lft, tip), (b, tip, rgt)):
        n = (tri[1] - tri[0]).cross(tri[2] - tri[0])
        if n.length < 1e-9:
            continue
        n.normalize()
        if n.z < 0:
            n = -n
        k.poly([tuple(p) for p in tri], col, tuple(n))
        k.poly([tuple(p) for p in tri], under or col, tuple(-n))


def droop_cluster(k, rnd, p, az, s, cols, n=4):
    """a fan of n drooping leaves hanging from p, spread round the azimuth az (radians), s = leaf length"""
    for i in range(n):
        a = az + (i - (n - 1) / 2) * 0.42 + rnd.uniform(-0.12, 0.12)
        L = s * rnd.uniform(0.8, 1.1)
        d = (math.cos(a), math.sin(a), 0.0)
        blade(k, (p[0], p[1], p[2] - 0.02 * i), d, L, L * rnd.uniform(0.3, 0.38), L * rnd.uniform(0.55, 0.9), cols[i % len(cols)], cols[-1])


def crown(k, rnd, c, R, H, cols, skirt=5, ring=3, droops=8, n=16, ink=True, leaf=None, flat=0.62, under=True):
    """a layered crown centred on c (its skirt's level), radius R, height H: a skirt of `skirt` wide lobes, a ring of
    `ring` over it, a cap, `droops` hanging leaf clusters round the skirt's rim. cols: (top, side, under);
    leaf: the hanging leaves' colours (default the top and side colours, the underside the last)."""
    x, y, z = c
    a0 = rnd.uniform(0, 2 * math.pi)
    for i in range(skirt):
        a = a0 + (i + rnd.uniform(-0.18, 0.18)) / skirt * 2 * math.pi
        d = R * rnd.uniform(0.5, 0.62)
        lobe(k, rnd, (x + math.cos(a) * d, y + math.sin(a) * d, z + rnd.uniform(-0.06, 0.08) * H), R * rnd.uniform(0.42, 0.5), cols, n=n,
             squash=(1.0, 1.0, flat), ink=ink, tone=1)
    if under:
        lobe(k, rnd, (x, y, z - 0.05 * H), R * 0.55, cols, n=max(8, n - 4), squash=(1.0, 1.0, 0.5), tone=2)   # the dark underside filling the ring
    for i in range(ring):
        a = a0 + 0.6 + (i + rnd.uniform(-0.2, 0.2)) / ring * 2 * math.pi
        d = R * rnd.uniform(0.25, 0.34)
        lobe(k, rnd, (x + math.cos(a) * d, y + math.sin(a) * d, z + H * rnd.uniform(0.38, 0.5)), R * rnd.uniform(0.36, 0.42), cols, n=n,
             squash=(1.0, 1.0, flat + 0.06), tone=i % 2)
    lobe(k, rnd, (x + rnd.uniform(-0.1, 0.1) * R, y + rnd.uniform(-0.1, 0.1) * R, z + H * 0.78), R * 0.32, cols, n=n, squash=(1.0, 1.0, 0.8), ink=ink, tone=0)
    lc = leaf or (cols[0], cols[1], cols[2])
    for i in range(droops):
        a = a0 + (i + 0.5 + rnd.uniform(-0.25, 0.25)) / droops * 2 * math.pi
        rr = R * rnd.uniform(0.86, 1.0)
        p = (x + math.cos(a) * rr, y + math.sin(a) * rr, z - R * rnd.uniform(0.08, 0.2))
        droop_cluster(k, rnd, p, a, R * rnd.uniform(0.34, 0.44), lc, n=3 + (i % 2))


def tier_crown(k, rnd, c, R, cols, tiers=2, droops=6, n=14, ink=True):
    """a rainforest crown in flat stacked shelves (the layered look of a canopy tree): each tier a ring of flattened
    lobes, smaller going up, leaves hanging off every tier's rim"""
    x, y, z = c
    for t in range(tiers):
        rr = R * (1.0 - 0.3 * t)
        zz = z + R * 0.5 * t
        m = 5 - t
        a0 = rnd.uniform(0, 2 * math.pi)
        for i in range(m):
            a = a0 + (i + rnd.uniform(-0.2, 0.2)) / m * 2 * math.pi
            d = rr * rnd.uniform(0.45, 0.58)
            lobe(k, rnd, (x + math.cos(a) * d, y + math.sin(a) * d, zz + rnd.uniform(-0.05, 0.05) * R), rr * rnd.uniform(0.44, 0.52), cols, n=n,
                 squash=(1.0, 1.0, 0.5), ink=ink and t == 0, tone=1 if t == 0 else 0)
        lobe(k, rnd, (x, y, zz + 0.06 * R), rr * 0.5, cols, n=n, squash=(1.0, 1.0, 0.55), tone=2 if t == 0 else 1)
        for i in range(droops if t == 0 else droops // 2):
            a = a0 + (i + 0.5) / (droops if t == 0 else droops // 2) * 2 * math.pi + rnd.uniform(-0.2, 0.2)
            p = (x + math.cos(a) * rr * 0.92, y + math.sin(a) * rr * 0.92, zz - rr * 0.12)
            droop_cluster(k, rnd, p, a, rr * 0.3, (cols[0], cols[1], cols[2]), n=3)
    lobe(k, rnd, (x, y, z + R * 0.5 * tiers), R * 0.3, cols, n=n, squash=(1.0, 1.0, 0.75), ink=ink, tone=0)


def card_crown(k, rnd, c, R, H, cols, planes=3, n=12):
    """a far crown: `planes` crossed vertical cards round c, each a two-sided lobed outline (a scalloped dome over a
    hanging fringe), the lower half in the shade tone; cols: (light, shade)"""
    x, y, z = c
    a0 = rnd.uniform(0, math.pi)
    for p in range(planes):
        a = a0 + p * math.pi / planes
        u = Vector((math.cos(a), math.sin(a), 0.0))
        outline = []
        for i in range(n + 1):
            t = math.pi * i / n
            bump = 1.0 + 0.12 * math.sin(t * 7 + rnd.uniform(0, 1.0))
            outline.append((math.cos(t) * R * bump, math.sin(t) * H * bump))
        # fringe: the lower edge hangs in scallops (leaves) between the ends
        fringe = []
        for i in range(1, 6):
            s = 2 * i / 6 - 1          # from the left end (-R) to the right (+R), after the dome's last point
            fringe.append((s * R * 0.9, -H * (0.18 if i % 2 else 0.32)))
        top = [Vector((x, y, z)) + u * px + Vector((0, 0, pz)) for (px, pz) in outline]
        low = [Vector((x, y, z)) + u * px + Vector((0, 0, pz)) for (px, pz) in fringe]
        nrm = Vector((-u.y, u.x, 0.0))
        ctr = Vector((x, y, z + H * 0.35))
        for i in range(len(top) - 1):
            for s, col in ((1, cols[0]), (-1, cols[0])):
                k.poly([tuple(ctr), tuple(top[i]), tuple(top[i + 1])], col, tuple(nrm * s))
        ring = [top[-1]] + low + [top[0]]
        for i in range(len(ring) - 1):
            for s in (1, -1):
                k.poly([tuple(ctr), tuple(ring[i]), tuple(ring[i + 1])], cols[1], tuple(nrm * s))


def soft_tree(k, rnd, x, y, h, r, cols, bark, limbs=3, lean=(0.0, 0.0), z0=0.0, tr=0.14, bark2=None, droops=6, n=14, ink=True, skirt=4):
    """a branching tree with soft crowns: a crooked tapered trunk with a root flare, `limbs` limbs forking off it (a
    twig each), a layered crown (crown()) at every limb end and one over the fork"""
    fx, fy, fz = x + lean[0], y + lean[1], z0 + h * 0.5
    mid = (x + lean[0] * 0.4 + rnd.uniform(-0.06, 0.06), y + lean[1] * 0.4 + rnd.uniform(-0.06, 0.06), z0 + h * 0.26)
    k.tube([(x, y, z0 - 0.05), mid, (fx, fy, fz)], tr, bark, seg=8, r1=tr * 0.62)
    fl = []
    for i in range(10):
        a = i / 10 * 2 * math.pi + rnd.uniform(-0.1, 0.1)
        fl.append((x + math.cos(a) * tr * (2.1 if i % 2 else 1.6), y + math.sin(a) * tr * (2.1 if i % 2 else 1.6), z0 - 0.02))
        fl.append((x + math.cos(a + 0.2) * tr * 1.1, y + math.sin(a + 0.2) * tr * 1.1, z0 + tr * (2.4 if i % 3 else 1.6)))
    UE.hull(k, fl, lambda f: bark if f.normal.z > 0.3 else (bark2 or bark))
    a0 = rnd.uniform(0, 2 * math.pi)
    for i in range(limbs):
        a = a0 + (i + rnd.uniform(-0.2, 0.2)) / limbs * 2 * math.pi
        e = (fx + math.cos(a) * r * rnd.uniform(0.55, 0.72), fy + math.sin(a) * r * rnd.uniform(0.55, 0.72), fz + h * rnd.uniform(0.16, 0.3))
        el = ((fx + e[0]) / 2 + rnd.uniform(-0.15, 0.15), (fy + e[1]) / 2 + rnd.uniform(-0.15, 0.15), (fz + e[2]) / 2 + rnd.uniform(0.0, 0.2))
        k.tube([(fx, fy, fz - 0.12), el, e], tr * 0.58, bark, seg=6, r1=tr * 0.26)
        tw = (el[0] + rnd.uniform(-0.4, 0.4), el[1] + rnd.uniform(-0.4, 0.4), el[2] + rnd.uniform(0.3, 0.6))
        k.tube([el, tw], tr * 0.2, bark, seg=4, ink=False, r1=tr * 0.08)
        R = r * rnd.uniform(0.4, 0.48)
        crown(k, rnd, (e[0], e[1], e[2] + R * 0.1), R, R * 0.8, cols, skirt=skirt, ring=2, droops=droops, n=n, ink=ink)
    crown(k, rnd, (fx, fy, fz + h * 0.36), r * 0.48, r * 0.42, cols, skirt=skirt, ring=2, droops=max(3, droops - 2), n=n, ink=ink)
