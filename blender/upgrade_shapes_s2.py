"""Shared shapes for the second small-things pass on kit-island, kit-mall, kit-police and kit-grove (maps 13-16), and
the leftovers the first upgrade pass named for maps 9-24 (kit-parking, kit-downtown, kit-foundry, kit-datacenter,
kit-livingroom, kit-factory).

Not an asset family (no fam_ prefix). These kits draw through kit_base.Kit (k.m is the open Model of the piece,
k.flat the set of shapes without an outline shell), so a Pen is made per piece:

    p = pen(k)                      # upgrade_shapes_s1.Pen(k.m, noink=k.flat.add)

The 2D illustration kit (Picture, poster motifs, offset / lune / rrect ...) and the solids (cbox, log, lumpy, book)
come from upgrade_shapes_s1 and are re-exported here. New here:
  fern_clump      a sword-fern clump: a dark crown, two whorls of arching fronds cut into leaflets, a fiddlehead
  post / plank    chamfered timber (square-sawn post, a deck board with eased edges)
  brace           a chamfered timber strut between two points (an X brace, a knee brace)
Nothing here moves a piece's origin, footprint, sockets or collision boxes.
"""
import math

from mathutils import Matrix, Vector

import upgrade_shapes_d as US
from upgrade_shapes_s1 import (LAYER, Pen, T, RZ, RX, RY, cbox, ebox, log, lumpy, book, circle, rrect, star, bumpy,  # noqa: F401
                               area, ccw, offset, clip, lune, scale, move, Picture, wall_picture, round_poly, text_bars,
                               motif_icecream, motif_landscape, motif_star, poster, motif_shapes, motif_sun, heart, drop)


def pen(k):
    """A Pen on the piece the Kit has open (ink-free shapes go into k.flat)."""
    return Pen(k.m, noink=k.flat.add)


# ---------------------------------------------------------------------------------------------- ferns
def fern_clump(k, rnd, x, y, s=1.0, z0=0.0, n=9, teeth=7, cols=('fern', 'fern3', 'fern2'), crown='fern2', ink=False,
               fiddle=True):
    """A sword-fern clump about 1.1*s m across: a low dark crown, an inner whorl of steep fronds rising out of it and an
    outer whorl arching out and down, every frond a thin solid cut into `teeth` leaflets a side (upgrade_shapes_d.blade,
    notched almost to the midrib), the leaflets sweeping toward the tip; a coiled fiddlehead in the middle. The fronds
    alternate two greens on top with a dark underside. ~ n * (12 * teeth + 6) triangles (x2 with ink)."""
    top_a, top_b, under = cols
    # the crown: a squat lumpy boss the fronds spring from
    US.blob(k, rnd, (x, y, z0 + 0.05 * s), 0.12 * s, lambda f: crown if f.normal.z < 0.6 else top_a, n=9,
            squash=(1.0, 1.0, 0.55), jag=0.2, ink=ink)
    a0 = rnd.uniform(0, 2 * math.pi)
    for i in range(n):
        inner = i % 5 in (0, 3)
        az = a0 + i * 2.39996 + rnd.uniform(-0.15, 0.15)
        L = s * rnd.uniform(0.88, 1.08) * (0.85 if inner else 1.0)
        # the midrib is a parabola: it leaves the crown at atan(rise) and ends -droop*L from it. Inner fronds stand up
        # (tip about 0.55 L up), outer ones arch over (crest ~0.3 L, tip still ~0.12 L above the crown)
        rise = rnd.uniform(1.75, 2.0) if inner else rnd.uniform(0.95, 1.15)
        droop = -rnd.uniform(0.5, 0.6) if inner else -rnd.uniform(0.06, 0.16)
        r0 = 0.05 * s
        Tp = (x + math.cos(az) * r0, y + math.sin(az) * r0, z0 + 0.07 * s)
        top = top_b if (i % 2) else top_a
        # leaflets: deep notches (0.12 of the half width left at the midrib), each leaflet's tip swept forward
        US.blade(k, Tp, az, L, 0.1 * s * rnd.uniform(0.9, 1.1) + 0.02 * s, rise=rise, droop=droop, teeth=teeth, notch=0.14,
                 sweep=0.7, fold=0.22, th=0.012 * s + 0.004, ink=ink, base_w=0.2,
                 color=(lambda f, t=top: t if f.normal.z > 0.05 else under))
    if fiddle:   # a young frond still coiled: a short stalk and a tight crook
        ax = a0 + 1.1
        b = (x + math.cos(ax) * 0.03 * s, y + math.sin(ax) * 0.03 * s, z0 + 0.06 * s)
        c = (b[0] + math.cos(ax) * 0.05 * s, b[1] + math.sin(ax) * 0.05 * s, b[2] + 0.26 * s)
        log(Pen(k.m, noink=k.flat.add), b, c, 0.012 * s + 0.004, top_a, seg=5, ink=False)
        US.blob(k, rnd, (c[0] + math.cos(ax) * 0.03 * s, c[1] + math.sin(ax) * 0.03 * s, c[2]), 0.04 * s + 0.01, top_b, n=8,
                squash=(1.0, 0.7, 1.0), jag=0.1, ink=False)


# ---------------------------------------------------------------------------------------------- timber
def post(p, x, y, z0, z1, w, color, ch=None, ink=True, rot=0.0):
    """A square-sawn post w x w from z0 to z1 with its edges chamfered."""
    return cbox(p, (x, y, (z0 + z1) / 2), (w, w, z1 - z0), color, ch=ch if ch is not None else w * 0.16, rot=(0, 0, rot), ink=ink)


def plank(p, c, s, color, ink=True, ch=None):
    """A board (centre c, size s) with eased edges."""
    return cbox(p, c, s, color, ch=ch if ch is not None else min(s) * 0.3, ink=ink)


def brace(p, a, b, w, color, ink=True, d=None, mid=True):
    """A chamfered square timber from a to b (w wide, d deep)."""
    a, b = Vector(a), Vector(b)
    v = b - a
    L = v.length
    q = Vector((0, 0, 1)).rotation_difference(v.normalized())
    M = Matrix.Translation((a + b) / 2) @ q.to_matrix().to_4x4()
    d = d or w
    ch = min(w, d) * 0.18
    hx, hy, hz = w / 2, d / 2, L / 2
    ring = ((hx - ch, -hy), (hx, -hy + ch), (hx, hy - ch), (hx - ch, hy), (-hx + ch, hy), (-hx, hy - ch), (-hx, -hy + ch), (-hx + ch, -hy))
    return rings_solid(p, M, ring, (-hz, -hz * 0.1, hz) if mid else (-hz, hz), color, ink=ink)


def rings_solid(p, M, ring, zs, color, ink=True, scales=None):
    """A closed prism through rings: the 2D `ring` (CCW, local x/y) repeated at each local z in `zs` (optionally scaled
    per ring), end caps fanned, transformed by M. Mid rings keep a long timber from being one low-poly prism."""
    n = len(ring)
    vs, fs = [], []
    for j, z in enumerate(zs):
        k = scales[j] if scales else 1.0
        for (ux, uy) in ring:
            vs.append(tuple(M @ Vector((ux * k, uy * k, z))))
    for j in range(len(zs) - 1):
        for i in range(n):
            a, b = j * n + i, j * n + (i + 1) % n
            fs.append((a, b, b + n, a + n))
    fs.append(tuple(reversed(range(n))))
    last = (len(zs) - 1) * n
    fs.append(tuple(range(last, last + n)))
    return p.solid(vs, fs, color, ink=ink)


# ---------------------------------------------------------------------------------------------- triangle diet
def lite_bush(k, rnd, c, rx, ry, h, cols, lobes=1, n=7, ink=True):
    """upgrade_shapes_d.lobed_bush for far or repeated foliage: a base lobe, `lobes` side lobes and a crown lobe, fewer
    facets, optionally without the outline shell (crest and slope bushes on the ridges behind the wall modules)."""
    fc = US.leafcol(*cols)
    R = max(rx, ry)
    sq = (rx / R, ry / R)
    US.blob(k, rnd, (c[0], c[1], c[2] + h * 0.4), R * 0.9, fc, n=n + 1, squash=(sq[0], sq[1], h * 0.44 / R), jag=0.12, ink=ink)
    a0 = rnd.uniform(0, 2 * math.pi)
    for i in range(lobes):
        a = a0 + (i + rnd.uniform(-0.25, 0.25)) / max(1, lobes) * 2 * math.pi
        rr = R * rnd.uniform(0.5, 0.62)
        US.blob(k, rnd, (c[0] + math.cos(a) * rx * 0.45, c[1] + math.sin(a) * ry * 0.45, c[2] + h * rnd.uniform(0.38, 0.6)), rr, fc,
                n=n, squash=(sq[0], sq[1], h * 0.3 / rr), jag=0.16, ink=ink)
    US.blob(k, rnd, (c[0] + rnd.uniform(-0.1, 0.1) * rx, c[1] + rnd.uniform(-0.1, 0.1) * ry, c[2] + h * 0.74), R * 0.55, fc,
            n=n, squash=(sq[0], sq[1], h * 0.26 / (R * 0.55)), jag=0.16, ink=ink)


def cull(k, hidden):
    """Delete the faces of the open piece that no player can see (hidden(face) -> True: inside a hill, under the
    ground); they cost a triangle and its outline shell each. Returns the number removed. k: a Kit (k.m is the open
    model) or a model itself (a PM)."""
    bm = k.m.bm if hasattr(k, 'm') else k.bm
    bm.normal_update()
    dead = [f for f in bm.faces if hidden(f)]
    if dead:
        import bmesh
        bmesh.ops.delete(bm, geom=dead, context='FACES')
    return len(dead)


def ground_bottoms(f, z=0.02):
    """a downward face lying at or under the ground plane"""
    return f.normal.z < -0.95 and max(v.co.z for v in f.verts) < z


def spray_conifer(k, rnd, x, y, z0, h, r, tiers=6, sprays=6, cols=('leaf', 'leaf3', 'leaf2'), core='leaf2', ink_below=1e9, ink=True):
    """upgrade_shapes_d.spray_conifer with an outline budget: sprays whose whorl sits above `ink_below` (piece frame,
    m) carry no outline shell (beyond play distance the lower whorls and the leader draw the silhouette); ink=False
    drops it everywhere (backdrop trees)."""
    zc = z0 + h
    k.hullp([(x + math.cos(i / 8 * 6.283) * r * 0.3, y + math.sin(i / 8 * 6.283) * r * 0.3, z0 + h * 0.04) for i in range(8)] +
            [(x, y, zc)], core, ink=ink)
    tw = rnd.uniform(0, 2 * math.pi)
    for t in range(tiers):
        f = t / max(1, tiers - 1)
        zb = z0 + h * 0.06 + h * 0.8 * f
        rr = r * (1.0 - 0.75 * f) * rnd.uniform(0.92, 1.06)
        n = max(3, sprays - (1 if f > 0.5 else 0) - (1 if f > 0.8 else 0))
        tw += math.pi / n * rnd.uniform(0.7, 1.3)
        col = cols[t % len(cols)]
        for i in range(n):
            a = tw + (i + rnd.uniform(-0.2, 0.2)) / n * 2 * math.pi
            L = rr * rnd.uniform(1.0, 1.25)
            droop = L * rnd.uniform(0.25, 0.42)
            half = math.pi / n * rnd.uniform(0.72, 0.95)
            ca, sa = math.cos(a), math.sin(a)
            th = h * 0.09 * (1.0 - 0.4 * f)
            P = [(x + ca * 0.05, y + sa * 0.05, zb + th), (x + ca * 0.05, y + sa * 0.05, zb - 0.02),
                 (x + math.cos(a - half) * L * 0.55, y + math.sin(a - half) * L * 0.55, zb - droop * 0.45),
                 (x + math.cos(a + half) * L * 0.55, y + math.sin(a + half) * L * 0.55, zb - droop * 0.45),
                 (x + math.cos(a - half * 0.5) * L * 0.5, y + math.sin(a - half * 0.5) * L * 0.5, zb - droop * 0.2 + th * 0.4),
                 (x + math.cos(a + half * 0.5) * L * 0.5, y + math.sin(a + half * 0.5) * L * 0.5, zb - droop * 0.2 + th * 0.4),
                 (x + ca * L, y + sa * L, zb - droop), (x + ca * L * 1.02, y + sa * L * 1.02, zb - droop * 0.78)]
            k.hullp(P, US.leafcol(cols[1], col, cols[2]), ink=ink and zb < ink_below)
    k.hullp([(x + math.cos(i * 2.1) * r * 0.12, y + math.sin(i * 2.1) * r * 0.12, zc - h * 0.12) for i in range(3)] +
            [(x + rnd.uniform(-0.05, 0.05), y, zc + h * 0.06)], cols[0], ink=ink)


def board_deck(p, x0, x1, boards, zt, th, groove='woodd', depth=0.022, ink=True):
    """A deck of boards as one welded slab (not a row of loose boxes): boards = [(y0, y1, colour)] across y, running
    along x from x0 to x1; each board's top is a strip at zt with its edges rolled down into a V groove between it and
    the next (the groove strip in `groove`), the slab th deep. A board then costs ~6 triangles instead of a box's 12
    and its outline, and the deck reads as planks laid side by side."""
    prof = []          # (y, z, colour of the strip that starts here)
    for i, (y0, y1, c) in enumerate(boards):
        e = min(0.012, (y1 - y0) * 0.1)
        if i == 0:
            prof.append((y0, zt - depth * 0.6, c))
        prof.append((y0 + e, zt, c))
        prof.append((y1 - e, zt, groove))
        if i < len(boards) - 1:
            yn = boards[i + 1][0]
            prof.append(((y1 + yn) / 2, zt - depth, groove))
        else:
            prof.append((y1, zt - depth * 0.6, c))
    n = len(prof)
    zb = zt - th
    vs = [(x, y, z) for x in (x0, x1) for (y, z, _c) in prof]
    vs += [(x0, prof[-1][0], zb), (x0, prof[0][0], zb), (x1, prof[-1][0], zb), (x1, prof[0][0], zb)]
    b0, b1, b2, b3 = 2 * n, 2 * n + 1, 2 * n + 2, 2 * n + 3
    faces, cols = [], []
    for i in range(n - 1):
        faces.append((i, i + 1, n + i + 1, n + i)); cols.append(prof[i][2])
    faces.append(tuple(range(n)) + (b0, b1)); cols.append(boards[0][2])                       # end cap at x0
    faces.append((b3, b2) + tuple(range(2 * n - 1, n - 1, -1))); cols.append(boards[0][2])  # end cap at x1
    faces.append((n - 1, b0, b2, 2 * n - 1)); cols.append(groove)                           # long side at the last board
    faces.append((0, n, b3, b1)); cols.append(groove)                                        # long side at the first board
    faces.append((b0, b1, b3, b2)); cols.append(groove)                                      # bottom
    it = iter(cols)
    fs = p.solid(vs, faces, lambda f: next(it), ink=ink)
    return fs


def sheet(p, a, b, c, d, color, sag=0.08, th=0.03, nu=4, nv=3, ink=True, sag_dir=None):
    """A cloth / canvas / tarp panel over the quad a-b-c-d (a->b along u, a->d along v) as a thin closed solid that
    sags `sag` m toward `sag_dir` (default: the panel's inward normal) in the middle, so a tent side or an awning is
    no longer a flat slab."""
    a, b, c, d = Vector(a), Vector(b), Vector(c), Vector(d)
    nrm = (b - a).cross(d - a).normalized()
    sd = Vector(sag_dir).normalized() if sag_dir is not None else -nrm
    grid = []
    for j in range(nv + 1):
        v = j / nv
        for i in range(nu + 1):
            u = i / nu
            q = a.lerp(b, u).lerp(d.lerp(c, u), v)
            q = q + sd * sag * math.sin(math.pi * u) * math.sin(math.pi * v)
            grid.append(q)
    W = nu + 1
    n = len(grid)
    vs = [tuple(q) for q in grid] + [tuple(q - nrm * th) for q in grid]
    fs = []
    for j in range(nv):
        for i in range(nu):
            q0 = j * W + i
            fs.append((q0, q0 + 1, q0 + W + 1, q0 + W))
            fs.append((n + q0 + W, n + q0 + W + 1, n + q0 + 1, n + q0))
    ring = [i for i in range(nu)] + [nu + j * W for j in range(nv)] + [nv * W + nu - i for i in range(nu)] + [(nv - j) * W for j in range(nv)]
    for t in range(len(ring)):
        q0, q1 = ring[t], ring[(t + 1) % len(ring)]
        fs.append((q1, q0, n + q0, n + q1))
    return p.solid(vs, fs, color, ink=ink)


def hip_roof(p, cx, cy, z0, hw, hd, h, colors=('thatch', 'thatch2'), under=None, rings=4, belly=0.06, tip=0.08, ink=True):
    """A hipped thatch / shingle roof as one solid: rings of eight points (corners and mid-edges, the mid-edges pushed
    out a little so the slopes belly like bundled thatch) rising from the eave (z0, half sizes hw x hd) to a short ridge
    knob, each ring band in the next colour of `colors` (courses), a flat soffit underneath."""
    vs = []
    for j in range(rings + 1):
        t = j / rings
        sx = hw * (1 - t) + tip * t
        sy = hd * (1 - t) + tip * t
        z = z0 + h * (1 - (1 - t) ** 1.25)
        b = 1.0 + belly * math.sin(math.pi * t)
        for (ux, uy, mid) in ((1, 1, 0), (0, 1, 1), (-1, 1, 0), (-1, 0, 1), (-1, -1, 0), (0, -1, 1), (1, -1, 0), (1, 0, 1)):
            k = b if mid else 1.0
            vs.append((cx + ux * sx * k, cy + uy * sy * k, z))
    apex = len(vs)
    vs.append((cx, cy, z0 + h + 0.12))
    fs, cols = [], []
    for j in range(rings):
        for i in range(8):
            a, b2 = j * 8 + i, j * 8 + (i + 1) % 8
            fs.append((a, b2, b2 + 8, a + 8)); cols.append(colors[j % len(colors)])
    top = rings * 8
    for i in range(8):
        fs.append((top + i, top + (i + 1) % 8, apex)); cols.append(colors[-1])
    fs.append(tuple(reversed(range(8)))); cols.append(under or colors[-1])
    it = iter(cols)
    return p.solid(vs, fs, lambda f: next(it), ink=ink)


def sweep(m, profile, xs, color, hull='full', centre=None):
    """An open extrusion along x for a PM model: the 2D `profile` [(y, z)] (an open polyline, outward normals pointing
    away from `centre`) swept through the stations `xs`; no end caps and no closing face (a run of identical modules
    hides its own ends, a beam's top sits on the slab). color: a name, or fn(i_profile_segment, j_station_band).
    The extra stations let one module carry its formwork joints in its own mesh."""
    from kit_util import tag
    P = m.parent
    cy = centre[0] if centre else sum(q[0] for q in profile) / len(profile)
    cz = centre[1] if centre else sum(q[1] for q in profile) / len(profile)
    rows = [[m.bm.verts.new(P @ Vector((x, y, z))) for (y, z) in profile] for x in xs]
    faces = []
    for j in range(len(xs) - 1):
        for i in range(len(profile) - 1):
            f = m.bm.faces.new((rows[j][i], rows[j + 1][i], rows[j + 1][i + 1], rows[j][i + 1]))
            f.normal_update()
            (ya, za), (yb, zb) = profile[i], profile[i + 1]
            out = Vector((0.0, (ya + yb) / 2 - cy, (za + zb) / 2 - cz))
            if f.normal.dot(P.to_3x3() @ out) < 0:
                f.normal_flip()
            faces.append((f, i, j))
    tag(m, [f for f, _i, _j in faces])
    for f, i, j in faces:
        f.material_index = m.pal.index(color(i, j) if callable(color) else color)
    if hull != 'full':
        m.hmode[m.nshape] = hull
    return [f for f, _i, _j in faces]
