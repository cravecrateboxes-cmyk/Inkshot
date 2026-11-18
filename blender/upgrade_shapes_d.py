"""Shared shapes for the map asset upgrade pass, batch D (kit-island, kit-mall, kit-police, kit-grove).

Works on kit_base.Kit pieces (k.m is the open Model, k.m.parent the current frame). Organic shapes are closed solids
so the baked ink shell wraps them like the convex hulls they replace; fine detail is passed ink=False by the caller.
Nothing here moves a piece's origin, footprint, sockets or collision boxes."""
import math

import bmesh
from mathutils import Matrix, Vector


# ---------------------------------------------------------------------------------------------- primitives
def solid(k, verts, faces, color, ink=True):
    """A closed mesh (piece frame verts, faces as index lists) as one shape; normals made consistent and outward.
    color: palette name or fn(face) -> name (faces carry their normal when the fn is called)."""
    P = k.m.parent
    bm = k.m.bm
    vs = [bm.verts.new(P @ Vector(p)) for p in verts]
    fs = []
    for f in faces:
        try:
            fs.append(bm.faces.new([vs[i] for i in f]))
        except ValueError:
            pass        # a duplicate face (degenerate tooth): skip it
    bmesh.ops.recalc_face_normals(bm, faces=fs)
    k._tag(fs, color)
    k._mark(ink)
    return fs


def _add(a, b, s=1.0):
    return (a[0] + b[0] * s, a[1] + b[1] * s, a[2] + b[2] * s)


def blade(k, T, az, L, W, rise=0.45, droop=0.55, teeth=4, notch=0.3, sweep=0.55, fold=0.3, th=0.028, color='leaf',
          ink=True, pitch=None, base_w=0.12):
    """A leaf blade as a thin closed solid (a keel under the midrib, knife edges): an arching midrib from T along azimuth `az` (radians, piece frame) that
    rises then droops (tip `droop`*L below T), the blade `W` wide at its widest, cut into `teeth` leaflets a side
    (notch: how far the cuts reach toward the midrib, 1 = a smooth edge; sweep: how far each leaflet tip runs ahead
    of its root), the two halves folded down by `fold` (a V section). A palm frond, a fern frond or (notch ~ 0.9,
    teeth 2) a banana / taro leaf. ~(12 teeth + 10) triangles before the ink shell."""
    d = (math.cos(az), math.sin(az), 0.0)
    s = (-math.sin(az), math.cos(az), 0.0)
    n = teeth + 0.5

    def P(t):
        f = L * t * (1.0 - 0.1 * t)
        z = L * (rise * t - (rise + droop) * t * t)
        return (T[0] + d[0] * f, T[1] + d[1] * f, T[2] + z)

    def w(t):
        if t >= 1.0:
            return 0.0
        return W * max(base_w, math.sin(math.pi * min(1.0, 0.08 + t * 0.92)) ** 0.7)

    def edge(t, side, frac):
        p, ww = P(t), w(t) * frac
        return (p[0] + s[0] * side * ww, p[1] + s[1] * side * ww, p[2] - fold * ww)

    top = []
    idx = {}

    def V(key, p):
        idx[key] = len(top)
        top.append(p)
    for j in range(teeth + 1):
        tj = j / n
        pc = P(tj)
        V(('c', j), (pc[0], pc[1], pc[2] + 0.008))
        for side in (-1, 1):
            V(('n', j, side), edge(tj, side, notch if j else max(notch, 0.5)))
            V(('t', j, side), edge(min(0.97, tj + sweep / n), side, 1.0))
    V('end', P(1.0))
    faces = []
    for side in (-1, 1):
        for j in range(teeth + 1):
            c, nn, tt = idx[('c', j)], idx[('n', j, side)], idx[('t', j, side)]
            if j < teeth:
                c2, n2 = idx[('c', j + 1)], idx[('n', j + 1, side)]
                faces += [(c, nn, tt), (c, tt, n2), (c, n2, c2)]
            else:
                faces += [(c, nn, tt), (c, tt, idx['end'])]
    # underside: a keel under the midrib (th below it); every top face is mirrored onto the keel, so the outline
    # edges are shared by one top and one under face and the blade closes into a thin solid with knife edges
    nt = len(top)
    keel = {}
    for j in range(teeth + 1):
        c = idx[('c', j)]
        keel[c] = nt + j
    bot = [(top[c][0], top[c][1], top[c][2] - th) for c in sorted(keel, key=lambda c: keel[c])]
    under = [tuple(keel.get(i, i) for i in reversed(f)) for f in faces]
    faces += under
    for side in (-1, 1):
        faces.append((idx[('c', 0)], idx[('n', 0, side)], keel[idx[('c', 0)]]))
    return solid(k, top + bot, faces, color, ink)


def blob(k, rnd, c, r, color, n=11, squash=(1.0, 1.0, 0.8), jag=0.18, ink=True):
    """Irregular faceted lump (a foliage clump): a jittered golden-spiral sphere, hulled."""
    pts = []
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        rr = math.sqrt(max(0.0, 1 - z * z))
        a = i * 2.39996 + rnd.uniform(-0.3, 0.3)
        kk = r * rnd.uniform(1 - jag, 1 + jag * 0.5)
        pts.append((c[0] + math.cos(a) * rr * kk * squash[0], c[1] + math.sin(a) * rr * kk * squash[1], c[2] + z * kk * squash[2]))
    return k.hullp(pts, color, ink=ink)


def leafcol(top, mid, low):
    def fn(f):
        nz = f.normal.z
        return top if nz > 0.45 else (low if nz < -0.25 else mid)
    return fn


def tube(k, pts, radii, color, seg=6, ink=True, flare=1.0):
    """A bent trunk / limb through pts (piece frame) as stacked frustums, each a little wider at its top (flare > 1:
    the ring ledges of a palm trunk) and sunk 4 cm into the next."""
    for i in range(len(pts) - 1):
        a, b = Vector(pts[i]), Vector(pts[i + 1])
        dv = b - a
        L = dv.length
        tilt = math.degrees(math.atan2(math.hypot(dv.x, dv.y), dv.z))
        azd = math.degrees(math.atan2(dv.y, dv.x))
        r0, r1 = radii[i], radii[i + 1]
        col = color(i) if callable(color) else color
        k.cyl(a.x, a.y, a.z, r0, r1 * flare, L + 0.04, col, seg=seg, rot=(0, tilt, azd), ink=ink)


# ---------------------------------------------------------------------------------------------- palm
def palm(k, rnd, x, y, h, lean=0.18, ang=None, r=1.7, z0=0.0, nuts=True, n=6, teeth=4, segs=7, dead=1,
         cols=('trunk', 'trunk2'), frond=('frond', 'leaf3', 'frond2'), dry='thatch2', husk='coco'):
    """A coconut palm: a curved trunk of stacked ring segments (each flared at its top, so the silhouette steps like
    real leaf scars) on a root bulb, a husk boss, a coconut cluster, n arching serrated fronds in two whorls (upper
    ones rise, lower ones droop) and `dead` dry fronds hanging against the trunk. Returns the crown top."""
    ang = rnd.uniform(0, 2 * math.pi) if ang is None else ang
    dx, dy = math.cos(ang), math.sin(ang)
    pts, radii = [], []
    for i in range(segs + 1):
        t = i / segs
        off = lean * h * t ** 1.6
        pts.append((x + dx * off, y + dy * off, z0 + h * t))
        radii.append(0.2 - 0.07 * t)
    tube(k, pts, radii, lambda i: cols[0] if i < segs - 2 else cols[1], seg=6, flare=1.12)
    # root bulb
    rb = []
    for i in range(6):
        a = i / 6 * 2 * math.pi + rnd.uniform(-0.2, 0.2)
        rb.append((x + math.cos(a) * 0.3, y + math.sin(a) * 0.3, z0))
        rb.append((x + math.cos(a + 0.5) * 0.19, y + math.sin(a + 0.5) * 0.19, z0 + 0.35))
    k.hullp(rb, cols[1])
    tx, ty, tz = pts[-1]
    # husk boss (leaf bases) and nuts
    hb = []
    for i in range(6):
        a = i / 6 * 2 * math.pi
        hb.append((tx + math.cos(a) * 0.16, ty + math.sin(a) * 0.16, tz - 0.3))
        hb.append((tx + math.cos(a + 0.5) * 0.26, ty + math.sin(a + 0.5) * 0.26, tz - 0.02))
    hb.append((tx, ty, tz + 0.16))
    k.hullp(hb, frond[2])
    if nuts:
        for i in range(3):
            a = ang + math.pi + (i - 1) * 0.9
            k.sph(tx + math.cos(a) * 0.24, ty + math.sin(a) * 0.24, tz - 0.22 - 0.05 * (i % 2), 0.12, husk, seg=(5, 3))
    T = (tx, ty, tz + 0.06)
    a0 = rnd.uniform(0, 2 * math.pi)
    fc = lambda f: frond[1] if f.normal.z > 0.3 else frond[0]
    for i in range(n):
        upper = i % 2 == 0
        a = a0 + (i + rnd.uniform(-0.15, 0.15)) / n * 2 * math.pi
        L = r * rnd.uniform(1.22, 1.42) * (0.9 if upper else 1.0)
        Ti = (T[0] + math.cos(a) * 0.05, T[1] + math.sin(a) * 0.05, T[2] + 0.006 * i)
        blade(k, Ti, a, L, L * 0.26, rise=0.42 if upper else 0.18, droop=rnd.uniform(0.3, 0.45) + (0 if upper else 0.22),
              teeth=teeth, notch=0.26, sweep=0.6, fold=0.35, th=0.03, color=fc)
    for i in range(dead):
        a = a0 + (i + 0.5) / max(1, dead) * 2 * math.pi + 0.3
        blade(k, (tx, ty, tz - 0.12), a, r * 0.8, r * 0.13, rise=0.05, droop=1.15, teeth=3, notch=0.4, sweep=0.5, fold=0.25,
              th=0.025, color=dry)
    return pts[-1]


# ---------------------------------------------------------------------------------------------- jungle plants
def broad_leaf(k, rnd, x, y, z, az, L, W, color, droop=0.45, rise=0.55, tatter=2):
    """A banana / taro leaf on a short stalk: a broad blade with a soft edge, torn into `tatter` lobes a side."""
    return blade(k, (x, y, z), az, L, W, rise=rise, droop=droop, teeth=tatter, notch=0.82, sweep=0.35, fold=0.18, th=0.03,
                 color=color, base_w=0.2)


def banana_plant(k, rnd, x, y, h=1.6, n=5, cols=('leaf', 'leaf3', 'leaf2')):
    """A banana / elephant-ear clump: a few stems and broad leaves fanning out of them."""
    k.cyl(x, y, 0, 0.09, 0.06, h * 0.55, cols[2], seg=5)
    a0 = rnd.uniform(0, 2 * math.pi)
    fc = leafcol(cols[1], cols[0], cols[2])
    for i in range(n):
        a = a0 + (i + rnd.uniform(-0.2, 0.2)) / n * 2 * math.pi
        L = h * rnd.uniform(0.55, 0.75)
        broad_leaf(k, rnd, x + math.cos(a) * 0.05, y + math.sin(a) * 0.05, h * rnd.uniform(0.42, 0.6), a, L, L * 0.34, fc,
                   droop=rnd.uniform(0.3, 0.6), rise=rnd.uniform(0.4, 0.8))


def lobed_bush(k, rnd, c, rx, ry, h, cols, lobes=4, n=10):
    """A bush built from several overlapping faceted lobes (not one balloon): a low wide base lobe, `lobes` lobes
    round it at varied heights and a crown lobe; each lobe is lit lighter on top."""
    fc = leafcol(*cols)
    R = max(rx, ry)
    sq = (rx / R, ry / R)
    blob(k, rnd, (c[0], c[1], c[2] + h * 0.4), R * 0.9, fc, n=n + 2, squash=(sq[0], sq[1], h * 0.44 / R), jag=0.12)
    a0 = rnd.uniform(0, 2 * math.pi)
    for i in range(lobes):
        a = a0 + (i + rnd.uniform(-0.25, 0.25)) / lobes * 2 * math.pi
        rr = R * rnd.uniform(0.5, 0.62)
        blob(k, rnd, (c[0] + math.cos(a) * rx * 0.45, c[1] + math.sin(a) * ry * 0.45, c[2] + h * rnd.uniform(0.38, 0.6)), rr, fc,
             n=n, squash=(sq[0], sq[1], h * 0.3 / rr), jag=0.16)
    blob(k, rnd, (c[0] + rnd.uniform(-0.1, 0.1) * rx, c[1] + rnd.uniform(-0.1, 0.1) * ry, c[2] + h * 0.74), R * 0.55, fc,
         n=n, squash=(sq[0], sq[1], h * 0.26 / (R * 0.55)), jag=0.16)


def rain_tree(k, rnd, x, y, h, r, cols=('leaf3', 'leaf', 'leafd'), trunk='trunk2'):
    """A broadleaf jungle tree: a leaning trunk with a root flare that forks into three limbs, a canopy of seven
    faceted leaf clumps at the limb ends and over the fork (instead of one stick and three balls)."""
    lean = (rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25))
    zf = h * 0.48
    fx, fy = x + lean[0], y + lean[1]
    tube(k, [(x, y, 0.0), ((x + fx) / 2, (y + fy) / 2, zf * 0.5), (fx, fy, zf)], [0.24, 0.19, 0.15], trunk, seg=6)
    fl = []
    for i in range(5):
        a = i / 5 * 2 * math.pi + rnd.uniform(-0.2, 0.2)
        fl.append((x + math.cos(a) * 0.38, y + math.sin(a) * 0.38, 0.0))
        fl.append((x + math.cos(a + 0.3) * 0.2, y + math.sin(a + 0.3) * 0.2, rnd.uniform(0.35, 0.5)))
    k.hullp(fl, trunk)
    fc = leafcol(*cols)
    a0 = rnd.uniform(0, 2 * math.pi)
    ends = []
    for i in range(3):
        a = a0 + i / 3 * 2 * math.pi + rnd.uniform(-0.3, 0.3)
        e = (fx + math.cos(a) * r * 0.62, fy + math.sin(a) * r * 0.55, zf + h * rnd.uniform(0.2, 0.28))
        tube(k, [(fx, fy, zf - 0.1), e], [0.12, 0.06], trunk, seg=5)
        ends.append(e)
    for e in ends:
        blob(k, rnd, (e[0], e[1], e[2] + r * 0.2), r * rnd.uniform(0.48, 0.58), fc, n=11, squash=(1.0, 1.0, 0.72))
    for i in range(3):
        a = a0 + (i + 0.5) / 3 * 2 * math.pi
        blob(k, rnd, (fx + math.cos(a) * r * 0.4, fy + math.sin(a) * r * 0.36, zf + h * 0.36), r * rnd.uniform(0.42, 0.5), fc, n=10,
             squash=(1.0, 1.0, 0.75))
    blob(k, rnd, (fx, fy, zf + h * 0.47), r * 0.5, fc, n=11, squash=(1.0, 1.0, 0.7))


# ---------------------------------------------------------------------------------------------- rocks and wood
def split_boulder(k, rnd, rock_pts, clamp_pts, color, h, rx, ry, lim=0.48, chips=2):
    """A boulder cluster instead of one lump: a main block, a leaning split slab against it, a broken chunk at the
    foot and loose chips (all faceted hulls, inside the old footprint)."""
    k.hullp(clamp_pts(rock_pts(rnd, (-0.05, 0.03), rx * 0.8, ry * 0.95, h, n=8, top=4, waist=(0.35, 0.6)), lim), color)
    k.hullp(clamp_pts(rock_pts(rnd, (0.16, -0.05), rx * 0.6, ry * 0.78, h * 0.74, n=7, top=3, waist=(0.4, 0.65)), lim), color)
    sx, sy = rnd.choice([(-0.26, -0.28), (0.28, -0.26), (-0.28, 0.26), (0.27, 0.28)])
    k.hullp(clamp_pts(rock_pts(rnd, (sx * rx / 0.46, sy * ry / 0.44), rx * 0.42, ry * 0.38, h * 0.36, n=6, top=2), lim + 0.01), color)
    for i in range(chips):
        a = rnd.uniform(0, 2 * math.pi)
        k.hullp(clamp_pts(rock_pts(rnd, (math.cos(a) * rx * 0.85, math.sin(a) * ry * 0.85), 0.08, 0.07, rnd.uniform(0.08, 0.14), n=5, top=1),
                          lim + 0.02), color)


def log(k, rnd, a, b, r0, r1, color, end_color, seg=7, ink=True, broken=True):
    """A tapered log from a to b: the body, a sawn / broken end (jagged hull) and the cut face rings."""
    tube(k, [a, b], [r0, r1], color, seg=seg, ink=ink)
    A, B = Vector(a), Vector(b)
    dv = (B - A).normalized()
    u = dv.orthogonal().normalized()
    v = dv.cross(u)
    if broken:
        pts = []
        for i in range(7):
            ang = i / 7 * 2 * math.pi
            o = (u * math.cos(ang) + v * math.sin(ang)) * r1 * 0.96
            pts.append(tuple(B + o - dv * 0.02))
            pts.append(tuple(B + o * 0.6 + dv * rnd.uniform(0.04, 0.16)))
        k.hullp(pts, end_color)


# ---------------------------------------------------------------------------------------------- kit-police (PM models)
def police_beam(m, cross=False):
    """The navy ceiling beam as a real I-section: a top flange against the slab, web stiffeners at mid-module and
    flange bolts under it (the old beam was a web on a plate). cross: the BeamX crossing gets them on both runs."""
    runs = ((0, 0.5),) if not cross else ((0, 0.5), (90, 0.5))
    for deg, half in runs:
        m.parent = Matrix.Rotation(math.radians(deg), 4, 'Z')
        if deg == 0:
            m.bx(-0.5, 0.5, -0.13, 0.13, -0.045, -0.005, 'navy2', cull='lrt', hull='noside')        # top flange
        else:
            for sy in (-1, 1):
                a, b = (0.13, 0.5) if sy > 0 else (-0.5, -0.13)
                m.bx(a, b, -0.13, 0.13, -0.044, -0.006, 'navy2', cull='t' + ('r' if sy > 0 else 'l'), hull='noside')
        x = 0.0 if deg == 0 else 0.3
        for xs in ((x,) if deg == 0 else (0.3, -0.3)):
            for sy in (-1, 1):                                                                       # stiffeners
                y0, y1 = sorted((sy * 0.067, sy * 0.124))
                m.bx(xs - 0.008, xs + 0.008, y0, y1, -0.368, -0.037, 'navy', hull='none')
            for dx in (-0.045, 0.045):                                                               # flange bolts
                for y in (-0.085, 0.085):
                    m.bx(xs + dx - 0.012, xs + dx + 0.012, y - 0.012, y + 0.012, -0.428, -0.415, 'steel', hull='none')
        m.parent = Matrix.Identity(4)


def police_duct(m):
    """Rectangular duct: standing-seam stiffener rings, a trapeze hanger (two rods and an angle under the duct) and a
    screwed access panel on the room side."""
    for x in (-0.25, 0.18):
        m.bx(x - 0.012, x + 0.012, -0.31, 0.31, -0.51, -0.11, 'steel', hull='none')
    xh = -0.38
    for y in (-0.37, 0.37):
        m.cy((xh, y, -0.56), 0.009, 0.009, 0.555, 'steel2', seg=5, caps=False, hull='none')
    m.bx(xh - 0.025, xh + 0.025, -0.4, 0.4, -0.545, -0.505, 'steel2', hull='none')
    m.bx(-0.12, 0.08, -0.306, -0.297, -0.43, -0.2, 'steel', hull='none')
    for x in (-0.1, 0.06):
        for z in (-0.41, -0.22):
            m.bx(x - 0.008, x + 0.008, -0.311, -0.304, z - 0.008, z + 0.008, 'steel2', hull='none')


def police_highbay(m):
    """High-bay lamp: a driver box on the stem, cooling fins round the shade's neck, a rolled rim and a wire guard
    under the lens (the old one was a stick and a cone)."""
    m.bx(-0.07, 0.07, -0.05, 0.05, -0.5, -0.32, 'steel2')
    m.bx(-0.05, 0.05, -0.054, -0.048, -0.46, -0.36, 'yellow', hull='none')
    for z in (-0.66, -0.7, -0.74):
        m.cy((0, 0, z), 0.16, 0.16, 0.018, 'black', seg=12, caps=False, hull='none')
    m.cy((0, 0, -0.915), 0.39, 0.39, 0.035, 'navy', seg=12, caps=False, hull='none')
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        m.bm_((math.cos(a) * 0.3, math.sin(a) * 0.3, -0.91), (math.cos(a) * 0.06, math.sin(a) * 0.06, -1.04), 0.012, 'black', hull='none')
    m.cy((0, 0, -1.05), 0.07, 0.07, 0.015, 'black', seg=8, hull='none')


def police_louvres(m):
    """Recessed panel: a louvre grid under the diffuser."""
    for x in (-0.2, 0.0, 0.2):
        m.bx(x - 0.008, x + 0.008, -0.248, 0.248, -0.082, -0.071, 'steel', hull='none')
    m.bx(-0.398, 0.398, -0.008, 0.008, -0.088, -0.0835, 'steel', hull='none')


def police_booth(m):
    """Range booth: steel frame posts at the partition ends, quilted acoustic pads on both faces of each partition,
    counter brackets and a lane number plate."""
    for sx in (-1, 1):
        x = sx * 1.44
        for y0, y1 in ((-0.936, -0.87), (0.87, 0.976)):
            m.bx(x - 0.045, x + 0.045, y0, y1, 0.0, 1.845, 'steel2', hull='none')
        for f in (-1, 1):
            x0, x1 = sorted((x + f * 0.027, x + f * 0.042))
            for j in range(3):
                y0 = -0.84 + j * 0.58
                for z0 in (0.12, 1.0):
                    m.bx(x0, x1, y0, y0 + 0.52, z0, z0 + 0.8, 'acou2', hull='none')
        xs = x - sx * 0.042
        x0, x1 = sorted((xs, xs - sx * 0.006))
        m.bx(x0, x1, -0.7, -0.4, 1.55, 1.75, 'paper', hull='none')
        ia, ib = (x1 - 0.0015, x1 + 0.004) if sx < 0 else (x0 - 0.004, x0 + 0.0015)
        m.bx(ia, ib, -0.62, -0.48, 1.6, 1.7, 'ink', hull='none')
    for x in (-1.0, 0.0, 1.0):
        m.bx(x - 0.02, x + 0.02, 0.6, 0.9, 0.86, 0.98, 'steel2', hull='none')
    m.bx(-1.405, 1.405, 0.53, 0.555, 0.96, 1.05, 'oak2', hull='none')


# ---------------------------------------------------------------------------------------------- PM adapter
class PMKit:
    """Lets the Kit-based shapes above (palm, blade, blob, lobed_bush) draw into a PM model (kit-mall, kit-police):
    ink=False maps to hull='none'."""

    def __init__(self, m):
        self.m = m
        self.pal = m.pal

    def cyl(self, x, y, z, r1, r2, h, c, seg=8, ink=True, bevel=False, rot=(0, 0, 0), caps=True):
        self.m.cy((x, y, z), r1, r2, h, c, seg=seg, rot=rot, caps=caps, hull='full' if ink else 'none')

    def sph(self, x, y, z, r, c, seg=(6, 4), scale=(1, 1, 1), ink=True):
        self.m.sp((x, y, z), r, c, seg=seg, scale=scale, hull='full' if ink else 'none')

    def hullp(self, pts, color, ink=True):
        m = self.m
        vs = [m.bm.verts.new(m.parent @ Vector(p)) for p in pts]
        res = bmesh.ops.convex_hull(m.bm, input=vs)
        junk = list({g for g in res['geom_interior'] + res['geom_unused'] if isinstance(g, bmesh.types.BMVert)})
        if junk:
            bmesh.ops.delete(m.bm, geom=junk, context='VERTS')
        fs = [g for g in res['geom'] if isinstance(g, bmesh.types.BMFace) and g.is_valid]
        bmesh.ops.recalc_face_normals(m.bm, faces=fs)
        self._tag(fs, color)
        self._mark(ink)
        return fs

    def _tag(self, fs, color):
        m = self.m
        m.nshape += 1
        for f in fs:
            f[m.shape] = m.nshape
            f.normal_update()
            f.material_index = m.pal.index(color(f) if callable(color) else color)

    def _mark(self, ink):
        if not ink:
            self.m.hmode[self.m.nshape] = 'none'


# ---------------------------------------------------------------------------------------------- kit-mall (PM models)
def mall_sconce(m, x, yw, z, deg=0.0, metal='brass', glass='light'):
    """Wall sconce on a wall plane y = yw facing -Y (the whole frame turned by deg about the piece origin): a round back plate, a
    swan-neck arm, a cup and a flared glass shade with a rim (instead of a ball on a bar). No ink: fine detail."""
    P0 = m.parent
    m.parent = P0 @ Matrix.Rotation(math.radians(deg), 4, 'Z') @ Matrix.Translation((x, yw, 0))
    m.cy((0, 0.004, z - 0.02), 0.07, 0.07, 0.03, metal, seg=10, rot=(90, 0, 0), hull='none')       # back plate (grows to -Y)
    m.bm_((0, -0.03, z - 0.05), (0, -0.16, z - 0.1), 0.026, metal, hull='none')
    m.bm_((0, -0.16, z - 0.1), (0, -0.25, z - 0.02), 0.018, metal, hull='none')
    m.cy((0, -0.27, z - 0.04), 0.035, 0.055, 0.05, metal, seg=8, hull='none')                      # cup
    m.cy((0, -0.27, z + 0.01), 0.06, 0.11, 0.17, glass, seg=8, hull='none')                        # shade
    m.cy((0, -0.27, z + 0.18), 0.112, 0.112, 0.016, metal, seg=8, caps=False, hull='none')         # rim
    m.parent = P0


def mall_flutes(m, w, yf, spans):
    """Raised fillets either side of the pilaster's inlay (the flat shaft reads as dressed stone)."""
    xs = [0.2, 0.29] if w > 0.3 else [0.16]
    for z0, z1 in spans:
        for x in xs:
            for sx in (-1, 1):
                m.bx(sx * x - 0.012, sx * x + 0.012, yf - 0.005, yf + 0.003, z0, z1, 'stone2', hull='none')


def mall_palm(m, rnd, x, y, z0, h):
    """The atrium planter palm: the shared ringed coconut palm in the mall palette."""
    k = PMKit(m)
    palm(k, rnd, x, y, h, lean=0.06, ang=0.0, r=1.15, z0=z0, nuts=True, n=8, teeth=3, segs=6, dead=1,
         cols=('wood', 'wood2'), frond=('leaf', 'leafL', 'leaf2'), dry='woodL', husk='wood2')


def mall_ground_cover(m, rnd, pts, z):
    k = PMKit(m)
    for i, (x, y) in enumerate(pts):
        lobed_bush(k, rnd, (x, y, z - 0.06), 0.3, 0.3, 0.42, ('leafL', 'leaf', 'leaf2') if i % 2 else ('leafL', 'leaf2', 'leaf2'),
                   lobes=3, n=8)


def mall_pot_plant(m, x, y, z, s=1.0, pot='terra'):
    """Small potted plant: a pot with a rim, a leafy clump and four leaves fanning out (was two balls)."""
    import random
    rnd = random.Random(int(abs(x * 1000 + y * 100 + z * 10)))
    k = PMKit(m)
    m.cy((x, y, z), 0.09 * s, 0.12 * s, 0.2 * s, pot, seg=8, hull='none')
    m.cy((x, y, z + 0.18 * s), 0.13 * s, 0.13 * s, 0.035 * s, pot, seg=8, caps=False, hull='none')
    blob(k, rnd, (x, y, z + 0.33 * s), 0.15 * s, leafcol('leafL', 'leaf', 'leaf2'), n=8, squash=(1.0, 1.0, 0.85), ink=False)
    a0 = rnd.uniform(0, 6.28)
    for i in range(4):
        a = a0 + i * 1.57
        blade(k, (x, y, z + 0.3 * s), a, 0.26 * s, 0.09 * s, rise=0.6, droop=0.7, teeth=1, notch=0.9, sweep=0.3, fold=0.15,
              th=0.012, color='leaf' if i % 2 else 'leafL', ink=False, base_w=0.25)


def police_fig(m):
    """Potted fig canopy: a forked stem with three limbs and leafy lobes at their ends (was four balls on a stick)."""
    import random
    rnd = random.Random(1044)
    k = PMKit(m)
    fc = leafcol('green', 'leaf', 'leaf')
    ends = []
    for i, (a, L) in enumerate(((0.4, 0.26), (2.5, 0.24), (4.4, 0.22))):
        e = (math.cos(a) * L * 0.8, math.sin(a) * L * 0.8, 1.1 + i * 0.12)
        m.bm_((0, 0, 1.0), e, 0.03, 'oak2')
        ends.append(e)
    for e in ends:
        lobed_bush(k, rnd, (e[0], e[1], e[2] - 0.12), 0.24, 0.24, 0.42, ('green', 'leaf', 'leaf'), lobes=3, n=8)
    lobed_bush(k, rnd, (0.0, 0.02, 1.32), 0.26, 0.26, 0.38, ('green', 'leaf', 'leaf'), lobes=3, n=8)
    for i in range(5):                                    # a few broad leaves breaking the outline
        a = i / 5 * 2 * math.pi + 0.3
        blade(k, (math.cos(a) * 0.22, math.sin(a) * 0.22, 1.18 + 0.08 * (i % 3)), a, 0.22, 0.09, rise=0.4, droop=0.8, teeth=1,
              notch=0.9, sweep=0.3, fold=0.15, th=0.015, color=fc, ink=False, base_w=0.25)


def police_snake_plant(m):
    """Snake plant: seven pointed, slightly twisted sword leaves of different heights fanning out of the soil."""
    k = PMKit(m)
    for i in range(7):
        a = i * 2.4
        r = 0.05 + 0.05 * (i % 3)
        h = 0.62 + 0.14 * ((i * 3) % 4) / 3
        x, y = math.cos(a) * r, math.sin(a) * r
        lx, ly = math.cos(a) * 0.12, math.sin(a) * 0.12          # lean outward
        w, t = 0.05, 0.022
        sx, sy = -math.sin(a + 0.4), math.cos(a + 0.4)
        zb = 0.39 - 0.004 * i
        k.hullp([(x + sx * w, y + sy * w, zb), (x - sx * w, y - sy * w, zb), (x + math.cos(a) * t, y + math.sin(a) * t, zb),
                 (x + lx * 0.5 + sx * w * 1.2, y + ly * 0.5 + sy * w * 1.2, 0.42 + h * 0.5),
                 (x + lx * 0.5 - sx * w * 1.2, y + ly * 0.5 - sy * w * 1.2, 0.42 + h * 0.5),
                 (x + lx * 0.5 + math.cos(a) * t, y + ly * 0.5 + math.sin(a) * t, 0.42 + h * 0.5),
                 (x + lx, y + ly, 0.42 + h)], 'leaf' if i % 2 else 'green', ink=False)


# ---------------------------------------------------------------------------------------------- kit-grove
def spray_conifer(k, rnd, x, y, z0, h, r, tiers=6, sprays=6, cols=('leaf', 'leaf3', 'leaf2'), core='leaf2'):
    """A young redwood crown: a dark core spire and `tiers` whorls of drooping branch sprays (each a faceted wedge
    with an upturned tip, lengths and droops varied, the whorls twisted against each other), narrowing to a leader.
    Replaces stacked cones."""
    zc = z0 + h
    k.hullp([(x + math.cos(i / 6 * 6.283) * r * 0.3, y + math.sin(i / 6 * 6.283) * r * 0.3, z0 + h * 0.04) for i in range(6)] +
            [(x, y, zc)], core)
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
            k.hullp(P, leafcol(cols[1], col, cols[2]))
    # leader
    k.hullp([(x + math.cos(i * 2.1) * r * 0.12, y + math.sin(i * 2.1) * r * 0.12, zc - h * 0.12) for i in range(3)] +
            [(x + rnd.uniform(-0.05, 0.05), y, zc + h * 0.06)], cols[0])


def bank_dressing(k, rnd, rock_pts, rockcol, face_x=0.2, top=2.45, half=0.42):
    """Trail bank face (1 m along Y, face toward +X, sloping back as it rises): stones bedded in the earth, a root
    coming out of it, so the bank stops reading as one flat wedge."""
    for i in range(2):
        yc = rnd.uniform(-half + 0.15, half - 0.15)
        zc = rnd.uniform(0.5, 1.7)
        xf = 0.28 - 0.08 * zc / 1.3 if zc < 1.3 else 0.2 - 0.15 * (zc - 1.3) / 1.15
        pts = rock_pts(rnd, (0.0, 0.0), 0.16, 0.2, 0.22, n=6, top=2)
        k.hullp([(xf - 0.1 + pz, yc + py, zc + px) for (px, py, pz) in pts], rockcol)     # bedded: 12 cm out of the face
    a = rnd.uniform(-0.3, 0.3)
    z1 = rnd.uniform(1.6, 2.1)
    k.beam((0.12, a, z1), (0.31, a + rnd.uniform(-0.2, 0.2), z1 - 0.9), 0.05, 'bark2', ink=False)
    k.beam((0.31, a, z1 - 0.9), (0.34, a + rnd.uniform(-0.15, 0.15), z1 - 1.3), 0.035, 'bark2', ink=False)


def mall_flower_shrub(m, rnd, z, fl):
    """Flower planter shrub: a lobed leafy mound with seven open flowers (five petals round a centre) sitting on it
    (was a ball with marbles)."""
    k = PMKit(m)
    lobed_bush(k, rnd, (0, 0, z - 0.06), 0.38, 0.38, 0.5, ('leafL', 'leaf', 'leaf2'), lobes=4, n=8)
    for i in range(7):
        a = i / 7 * 2 * math.pi + rnd.uniform(-0.2, 0.2)
        r = 0.2 if i % 2 else 0.3
        x, y = math.cos(a) * r, math.sin(a) * r
        zz = z + 0.5 - r * 0.35 + rnd.uniform(0.0, 0.05)
        c = fl if i % 3 else 'paper'
        p0 = rnd.uniform(0, 1.2)
        for j in range(5):
            b = p0 + j / 5 * 2 * math.pi
            blade(k, (x, y, zz), b, 0.1, 0.065, rise=0.35, droop=0.25, teeth=1, notch=0.95, sweep=0.2, fold=0.05, th=0.01,
                  color=c, ink=False, base_w=0.3)
        m.cy((x, y, zz - 0.005), 0.022, 0.018, 0.03, 'gold' if c != 'paper' else 'yellow', seg=6, hull='none')
        m.cy((x * 0.8, y * 0.8, zz - 0.22), 0.009, 0.009, 0.215, 'leaf2', seg=4, caps=False, hull='none')     # stalk into the mound


# ---------------------------------------------------------------------------------------------- ground plants
def grass_tuft(k, rnd, x, y, r, z0=0.0, col='grass3', dark='grass2', n=7):
    """A clump of grass: n thin tapered blades fanning out of one root, of different lengths and lean, every other
    one in the darker green (replaces the spiky star pyramid). No ink: thin blades would read as black scratches."""
    base = 0.01 + rnd.uniform(0.0, 0.05)
    a0 = rnd.uniform(0, 2 * math.pi)
    for i in range(n):
        a = a0 + (i + rnd.uniform(-0.3, 0.3)) / n * 2 * math.pi
        lean = r * rnd.uniform(0.5, 1.0)
        h = r * rnd.uniform(1.6, 2.6) * (0.75 if i % 2 else 1.0)
        ca, sa = math.cos(a), math.sin(a)
        w = r * 0.22
        bx, by = x + ca * r * 0.15, y + sa * r * 0.15
        zb = z0 - base - 0.0035 * i          # each blade's root on its own plane
        k.hullp([(bx - sa * w, by + ca * w, zb), (bx + sa * w, by - ca * w, zb), (bx - ca * w * 0.6, by - sa * w * 0.6, zb),
                 (bx + ca * lean * 0.5 - sa * w * 0.5, by + sa * lean * 0.5 + ca * w * 0.5, z0 + h * 0.55),
                 (bx + ca * lean, by + sa * lean, z0 + h)], dark if i % 2 else col, ink=False)


def flower(k, rnd, x, y, z, s, petal, centre, ink=False):
    """A small open flower on a stalk: five petals round a centre."""
    k.cyl(x, y, 0.0, 0.012 * s / 0.1, 0.01 * s / 0.1, z, 'grass2', seg=4, ink=False)
    p0 = rnd.uniform(0, 1.2)
    for j in range(5):
        blade(k, (x, y, z), p0 + j / 5 * 2 * math.pi, s, s * 0.6, rise=0.4, droop=0.3, teeth=1, notch=0.95, sweep=0.2, fold=0.05,
              th=0.012, color=petal, ink=ink, base_w=0.3)
    k.cyl(x, y, z - 0.008, s * 0.28, s * 0.22, s * 0.35, centre, seg=6, ink=False)
