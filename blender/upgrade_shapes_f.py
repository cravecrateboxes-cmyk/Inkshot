"""Shared shapes for the map asset upgrade pass, batch F (kit-techhq, kit-cargoship, kit-datacenter, kit-downtown).

Builds on the batch D shapes (upgrade_shapes_d: blade, blob, tube, lobed_bush, grass_tuft) through two adapters:
OKit for a fam_kit_office Kit (kit-techhq's TKit) and upgrade_shapes_d.PMKit for the PM models of the other three
kits. Organic shapes are closed solids so the ink shell wraps them; fine detail is passed ink=False (thin parts with
an outline read as scratches at distance). Nothing here moves a piece's origin, footprint, sockets or collision."""
import math

from mathutils import Vector

import of_shapes as OS
import upgrade_shapes_d as U
from upgrade_shapes_d import PMKit, blade, blob, leafcol, tube  # noqa: F401


# ---------------------------------------------------------------------------------------------- adapters
class OKit:
    """Lets the upgrade_shapes_d shapes draw into a fam_kit_office Kit (k.m is the open Model, k._mark(ink) files a
    shape into the hull-less mesh). The model is looked up on every call (k.begin() opens a new one per piece)."""

    def __init__(self, k):
        self.k = k

    @property
    def m(self):
        return self.k.m

    @property
    def pal(self):
        return self.k.pal

    def cyl(self, x, y, z, r1, r2, h, c, seg=8, ink=True, bevel=False, rot=(0, 0, 0), caps=True):
        self.k.cyl(x, y, z, r1, r2, h, c, seg=seg, ink=ink, bevel=bevel, rot=rot, caps=caps)

    def sph(self, x, y, z, r, c, seg=(6, 4), scale=(1, 1, 1), ink=True):
        self.k.sph(x, y, z, r, c, seg=seg, scale=scale, ink=ink)

    def bx(self, x0, x1, y0, y1, z0, z1, c, ink=True):
        self.k.bx(x0, x1, y0, y1, z0, z1, c, ink=ink)

    def beam(self, a, b, t, c, ink=True):
        self.k.beam(a, b, t, c, ink=ink)

    def hullp(self, pts, color, ink=True):
        return OS.hullp(self.k, pts, color, ink)

    def _tag(self, fs, color):
        m = self.k.m
        m.nshape += 1
        for f in fs:
            f[m.shape] = m.nshape
            f.normal_update()
            f.material_index = m.pal.index(color(f) if callable(color) else color)

    def _mark(self, ink):
        self.k._mark(ink)


class PMX(PMKit):
    """upgrade_shapes_d.PMKit plus the box and beam calls the shapes below use (PM models: kit-downtown, cargoship,
    datacenter)."""

    def bx(self, x0, x1, y0, y1, z0, z1, c, ink=True):
        self.m.bx(x0, x1, y0, y1, z0, z1, c, hull='full' if ink else 'none')

    def beam(self, a, b, t, c, ink=True):
        self.m.bm_(a, b, t, c, hull='full' if ink else 'none')


def soft_box(K, x0, x1, y0, y1, z0, z1, color, c=0.035, ink=True):
    """Upholstered block: every edge chamfered by c (a cushion, a pad, a sack)."""
    c = min(c, (x1 - x0) / 3, (y1 - y0) / 3, (z1 - z0) / 3)
    pts = []
    for x, sx in ((x0, 1), (x1, -1)):
        for y, sy in ((y0, 1), (y1, -1)):
            for z, sz in ((z0, 1), (z1, -1)):
                pts += [(x + sx * c, y, z + sz * c), (x, y + sy * c, z + sz * c), (x + sx * c, y + sy * c, z)]
    return K.hullp(pts, color, ink=ink)


# ---------------------------------------------------------------------------------------------- foliage
def stem(K, a, b, r0, r1, color, bend=(0.0, 0.0, 0.0), seg=5, ink=False):
    """A tapered stem / limb from a to b through a bent midpoint (two frustums)."""
    mid = ((a[0] + b[0]) / 2 + bend[0], (a[1] + b[1]) / 2 + bend[1], (a[2] + b[2]) / 2 + bend[2])
    rm = (r0 + r1) / 2
    tube(K, [a, mid], [r0, rm], color, seg=seg, ink=ink)
    tube(K, [mid, b], [rm * 0.9, r1], color, seg=seg, ink=ink)      # a little thinner past the bend: never coplanar


def crown(K, rnd, c, r, h, cols, n=7, lobe_n=10):
    """A layered tree crown: a wide lower ring of n lobes, a smaller upper ring and a top lobe (each a faceted clump
    lit lighter on top, darker underneath), so the silhouette is broken and the canopy has depth."""
    fc = leafcol(*cols)
    a0 = rnd.uniform(0, 2 * math.pi)
    for i in range(n):
        a = a0 + (i + rnd.uniform(-0.2, 0.2)) / n * 2 * math.pi
        d = r * rnd.uniform(0.55, 0.7)
        rr = r * rnd.uniform(0.42, 0.52)
        blob(K, rnd, (c[0] + math.cos(a) * d, c[1] + math.sin(a) * d, c[2] + h * rnd.uniform(0.2, 0.36)), rr, fc, n=lobe_n,
             squash=(1.0, 1.0, 0.78))
    m2 = max(3, n // 2)
    for i in range(m2):
        a = a0 + (i + 0.5) / m2 * 2 * math.pi + rnd.uniform(-0.3, 0.3)
        d = r * rnd.uniform(0.25, 0.38)
        blob(K, rnd, (c[0] + math.cos(a) * d, c[1] + math.sin(a) * d, c[2] + h * rnd.uniform(0.55, 0.68)), r * rnd.uniform(0.4, 0.48), fc,
             n=lobe_n, squash=(1.0, 1.0, 0.8))
    blob(K, rnd, (c[0], c[1], c[2] + h * 0.84), r * 0.38, fc, n=lobe_n, squash=(1.0, 1.0, 0.85))


def broadleaf_tree(K, rnd, x, y, z0, h, r, cols, trunk, fork=0.5, limbs=3, tr=0.1, lobes=7, lobe_n=10, ink_limbs=True):
    """A broadleaf tree: a tapered trunk with a root flare that forks at `fork` of its height into `limbs` limbs
    reaching into a layered crown (instead of a stick and a ball)."""
    zf = z0 + h * fork
    lean = (rnd.uniform(-0.06, 0.06) * h, rnd.uniform(-0.06, 0.06) * h)
    fx, fy = x + lean[0], y + lean[1]
    mid = ((x + fx) / 2, (y + fy) / 2, (z0 + zf) / 2)
    tube(K, [(x, y, z0 - 0.02), mid], [tr, tr * 0.86], trunk, seg=6)
    tube(K, [mid, (fx, fy, zf)], [tr * 0.8, tr * 0.72], trunk, seg=6)       # thinner past the joint: never coplanar
    fl = []
    for i in range(5):
        a = i / 5 * 2 * math.pi + rnd.uniform(-0.2, 0.2)
        fl.append((x + math.cos(a) * tr * 1.7, y + math.sin(a) * tr * 1.7, z0 - 0.01))
        fl.append((x + math.cos(a + 0.3) * tr * 1.05, y + math.sin(a + 0.3) * tr * 1.05, z0 + tr * 2.4))
    K.hullp(fl, trunk, ink=ink_limbs)
    cz = zf + (h - (zf - z0)) * 0.12
    a0 = rnd.uniform(0, 2 * math.pi)
    for i in range(limbs):
        a = a0 + i / limbs * 2 * math.pi + rnd.uniform(-0.3, 0.3)
        e = (fx + math.cos(a) * r * 0.55, fy + math.sin(a) * r * 0.55, cz + (h - (zf - z0)) * rnd.uniform(0.3, 0.42))
        stem(K, (fx, fy, zf - 0.05), e, tr * 0.6, tr * 0.3, trunk, bend=(0, 0, 0.05 * h), seg=5, ink=ink_limbs)
    crown(K, rnd, (fx, fy, cz), r, h - (cz - z0), cols, n=lobes, lobe_n=lobe_n)


def monstera(K, rnd, x, y, zt, s, cols, stalk='leaf2', n=8):
    """Monstera: n leaf stalks fanning out of the soil, each ending in a broad leaf cut into lobes (the split
    leaves), held at different heights and turned outward."""
    fc = leafcol(*cols)
    a0 = rnd.uniform(0, 2 * math.pi)
    for i in range(n):
        a = a0 + (i + rnd.uniform(-0.25, 0.25)) / n * 2 * math.pi
        up = (0.3 + 0.3 * ((i * 5) % 3) / 2 + rnd.uniform(-0.04, 0.04)) * s
        rr = (0.12 + 0.1 * (i % 2)) * s
        tip = (x + math.cos(a) * rr, y + math.sin(a) * rr, zt + up)
        stem(K, (x + math.cos(a) * 0.03 * s, y + math.sin(a) * 0.03 * s, zt - 0.01), tip, 0.012 * s, 0.008 * s, stalk,
             bend=(math.cos(a) * -0.03 * s, math.sin(a) * -0.03 * s, 0.0), seg=4)
        L = rnd.uniform(0.25, 0.31) * s
        blade(K, tip, a + rnd.uniform(-0.25, 0.25), L, L * 0.66, rise=0.35, droop=0.4, teeth=3, notch=0.5, sweep=0.25, fold=0.08,
              th=0.018 * s, color=fc, base_w=0.35)


def sword_leaves(K, rnd, x, y, zt, s, cols, n=9, r=0.1, h=(0.75, 1.05), w=0.085):
    """Snake plant: n stiff pointed sword leaves of different heights fanning a little out of the soil, two-tone."""
    a0 = rnd.uniform(0, 2 * math.pi)
    for i in range(n):
        a = a0 + (i + rnd.uniform(-0.3, 0.3)) / n * 2 * math.pi
        d = r * s * (0.3 + 0.7 * (i % 3) / 2)
        base = (x + math.cos(a) * d, y + math.sin(a) * d, zt - 0.02 - 0.002 * i)
        top = rnd.uniform(*h) * s
        tip = (x + math.cos(a) * (d + 0.09 * s), y + math.sin(a) * (d + 0.09 * s), zt + top)
        OS.blade(K.k if isinstance(K, OKit) else K, base, tip, w * s, cols[i % len(cols)],
                 bend=(math.cos(a) * 0.025 * s, math.sin(a) * 0.025 * s))


def fronds(K, rnd, x, y, zt, s, cols, stalk='leaf2', n=7):
    """Areca / kentia palm: n slim canes rising out of the pot, each arching into a serrated frond."""
    fc = leafcol(*cols)
    a0 = rnd.uniform(0, 2 * math.pi)
    for i in range(n):
        a = a0 + (i + rnd.uniform(-0.25, 0.25)) / n * 2 * math.pi
        up = (0.45 + 0.15 * (i % 3)) * s
        T = (x + math.cos(a) * 0.1 * s, y + math.sin(a) * 0.1 * s, zt + up)
        stem(K, (x + math.cos(a) * 0.02 * s, y + math.sin(a) * 0.02 * s, zt - 0.01), T, 0.014 * s, 0.009 * s, stalk, seg=4)
        L = rnd.uniform(0.5, 0.62) * s
        blade(K, T, a, L, 0.13 * s, rise=0.6, droop=0.9, teeth=7, notch=0.12, sweep=0.7, fold=0.25, th=0.014 * s, color=fc, ink=False)


def fiddle_fig(K, rnd, x, y, z0, h, cols, trunk='bark'):
    """Fiddle-leaf fig: a slim, slightly bent stem with two side shoots, big paddle leaves set along the upper
    stem pointing out and up in a spiral (instead of four balls)."""
    fc = leafcol(*cols)
    top = (x + 0.04, y - 0.03, z0 + h)
    stem(K, (x, y, z0 - 0.01), top, 0.035, 0.018, trunk, bend=(0.04, 0.03, 0.0), seg=5)
    shoots = [((x, y, z0 + h * 0.55), (x + 0.24, y + 0.1, z0 + h * 0.8)), ((x, y, z0 + h * 0.62), (x - 0.22, y - 0.12, z0 + h * 0.86))]
    for a, b in shoots:
        stem(K, a, b, 0.02, 0.012, trunk, seg=4)
    pts = [(top, 9, 0.0), (shoots[0][1], 5, 1.0), (shoots[1][1], 5, 2.5)]
    for (p, nl, ph) in pts:
        for j in range(nl):
            a = ph + j * 2.4
            f = j / max(1, nl - 1)
            z = p[2] - 0.42 * (1 - f) * (0.6 if nl < 6 else 1.0)
            T = (p[0] + math.cos(a) * 0.02, p[1] + math.sin(a) * 0.02, z)
            L = rnd.uniform(0.26, 0.32)
            blade(K, T, a, L, L * 0.55, rise=0.8 - 0.4 * f, droop=0.5, teeth=1, notch=0.96, sweep=0.2, fold=0.08, th=0.016,
                  color=fc, base_w=0.25)


def lavender(K, rnd, x, y, z0, r, mound=('leafL', 'leaf', 'leaf2'), spike='violet', n=9):
    """A lavender bush: a low grey-green mound and n thin flower spikes standing out of it."""
    blob(K, rnd, (x, y, z0 + r * 0.45), r, leafcol(*mound), n=10, squash=(1.0, 1.0, 0.62), jag=0.14)
    for i in range(n):
        a = i * 2.39996 + rnd.uniform(-0.2, 0.2)
        d = r * rnd.uniform(0.2, 0.75)
        b = (x + math.cos(a) * d, y + math.sin(a) * d, z0 + r * 0.6)
        t = (x + math.cos(a) * (d + r * 0.35), y + math.sin(a) * (d + r * 0.35), z0 + r * rnd.uniform(1.35, 1.7))
        K.beam(b, t, 0.008, 'leaf2', ink=False)
        u = (t[0] - b[0], t[1] - b[1], t[2] - b[2])
        K.hullp([(t[0] - u[0] * 0.32 + 0.016, t[1] - u[1] * 0.32, t[2] - u[2] * 0.32), (t[0] - u[0] * 0.32 - 0.016, t[1] - u[1] * 0.32 + 0.012, t[2] - u[2] * 0.32),
                 (t[0] - u[0] * 0.32, t[1] - u[1] * 0.32 - 0.016, t[2] - u[2] * 0.32), (t[0] + u[0] * 0.04, t[1] + u[1] * 0.04, t[2] + u[2] * 0.04)], spike, ink=False)


def vine(K, rnd, pts, leaf_cols, flower=None, every=0.28, r=0.11, stem_c='leaf2'):
    """A climbing vine along a path (piece-frame points): a thin stem and leafy clumps along it, a few small
    flowers on the clumps."""
    fc = leafcol(*leaf_cols)
    for i in range(len(pts) - 1):
        a, b = Vector(pts[i]), Vector(pts[i + 1])
        K.beam(tuple(a), tuple(b), 0.012, stem_c, ink=False)
        L = (b - a).length
        n = max(1, int(L / every))
        for j in range(n):
            p = a + (b - a) * ((j + rnd.uniform(0.2, 0.8)) / n)
            q = (p.x + rnd.uniform(-0.04, 0.04), p.y + rnd.uniform(-0.04, 0.04), p.z + rnd.uniform(-0.03, 0.03))
            blob(K, rnd, q, r * rnd.uniform(0.8, 1.2), fc, n=8, squash=(1.0, 1.0, 0.75), jag=0.2, ink=False)
            if flower and j % 2 == 0:
                K.hullp([(q[0] + 0.03, q[1], q[2] + r * 0.8), (q[0] - 0.02, q[1] + 0.025, q[2] + r * 0.8), (q[0] - 0.02, q[1] - 0.025, q[2] + r * 0.8),
                         (q[0], q[1], q[2] + r * 0.8 + 0.035)], flower, ink=False)


# ---------------------------------------------------------------------------------------------- signs (PM models)
def sign_panel(m, x0, x1, y, z0, z1, bg, border='ink', rim=0.025, rivet='steelD'):
    """A sign on a face looking toward -Y at the plane y (PM model): a dark border plate behind, the panel 3 mm in
    front of it, a rivet in each corner 3 mm in front of the panel. Returns the y for whatever is drawn on it."""
    fq, _ = _quads()
    fq(m, x0 - rim, x1 + rim, y - 0.003, z0 - rim, z1 + rim, border)
    fq(m, x0, x1, y - 0.006, z0, z1, bg)
    if rivet:
        for xx in (x0 + 0.03, x1 - 0.03):
            for zz in (z0 + 0.03, z1 - 0.03):
                fq(m, xx - 0.012, xx + 0.012, y - 0.009, zz - 0.012, zz + 0.012, rivet)
    return y - 0.009


def hazard_triangle(m, x, y, z, s, fill='yel', edge='ink', mark='ink'):
    """A warning triangle (side s, centred x, base z) on a -Y face at plane y: a dark outline triangle, the yellow
    one 3 mm in front, a lightning bolt 3 mm in front of that."""
    from parking_base import poly
    h = s * 0.866
    poly(m, [(x - s / 2 - 0.03, y, z - 0.02), (x + s / 2 + 0.03, y, z - 0.02), (x, y, z + h + 0.035)], edge, (0, -1, 0))
    poly(m, [(x - s / 2, y - 0.003, z), (x + s / 2, y - 0.003, z), (x, y - 0.003, z + h)], fill, (0, -1, 0))
    b = s * 0.32
    poly(m, [(x + b * 0.15, y - 0.006, z + h * 0.78), (x - b * 0.35, y - 0.006, z + h * 0.38), (x - b * 0.02, y - 0.006, z + h * 0.42),
             (x - b * 0.2, y - 0.006, z + h * 0.1), (x + b * 0.38, y - 0.006, z + h * 0.52), (x + b * 0.04, y - 0.006, z + h * 0.48)],
         mark, (0, -1, 0))


def _quads():
    from parking_base import fq, bq
    return fq, bq
