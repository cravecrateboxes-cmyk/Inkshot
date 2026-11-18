"""Shared shapes for the map asset upgrade, batch G (kit-highrise, kit-gemmine, kit-megastore, kit-townhomes).

Two of these kits (megastore, townhomes) are built on the smallcity PM model (m.bx(..., hull=, cull=), m.cy, m.sp)
rather than on kit_base.Kit. PMK wraps a PM so the batch C organic helpers in upgrade_shapes_c (broadleaf, fir,
leaf_face, leaf_crown: they only call k.hullp / k.push / k.pop) draw into it; hullp(ink=False) marks the shape
hull='none' (no outline shell). The PM helpers below draw straight into a PM: a lumpy shrub, a slatted litter bin,
an AC condenser, a hose reel, a carton with flaps and tape, a block pallet, a bottle, a can and a jar.

Nothing here adds collision. Fine detail is hull='none' / ink=False and sits 3 mm proud of what it is on.
"""
import math
import random

from mathutils import Matrix

import upgrade_shapes_c as C


class PMK:
    """Kit-style adapter over a PM / ib_lib Model: hullp, push, pop."""

    def __init__(self, m):
        self.m = m
        self._st = []

    def hullp(self, pts, color, ink=True):
        sid = C.model_hull(self.m, pts, color)
        if not ink and hasattr(self.m, 'hmode'):
            self.m.hmode[sid] = 'none'
        return sid

    def push(self, x, y, deg=0, z=0):
        self._st.append(self.m.parent)
        self.m.parent = self.m.parent @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(deg), 4, 'Z')

    def pop(self):
        self.m.parent = self._st.pop()


def seed(*v):
    return random.Random(int(sum((i + 1) * 977 * x for i, x in enumerate(v)) * 100) & 0xFFFFFF)


# ---------------------------------------------------------------- organic
def shrub_lumps(k, rnd, x, y, z, r, cols, core, squash=0.8, n=5, ink=True):
    """A clipped shrub as a cluster of shaded lumps round a dark core (instead of one squashed sphere). Sits on z,
    about 2 r wide and 1.5 r * squash tall."""
    top, mid, under = cols
    rz = r * squash
    R3 = ((-45, 5), (0, 6), (42, 5))
    k.hullp(C.ell_pts(rnd, (x, y, z + rz * 0.85), r * 0.78, r * 0.78, rz * 0.82, rings=((-30, 6), (30, 6))), core, ink=ink)
    k.hullp(C.ell_pts(rnd, (x + rnd.uniform(-0.08, 0.08) * r, y + rnd.uniform(-0.08, 0.08) * r, z + rz * 1.2),
                      r * 0.6, r * 0.6, rz * 0.55, rings=R3), C.shade(top, mid, under), ink=ink)
    a0 = rnd.uniform(0, 2 * math.pi)
    for i in range(n):
        a = a0 + (i + rnd.uniform(-0.2, 0.2)) / n * 2 * math.pi
        s = rnd.uniform(0.5, 0.6)
        zc = z + rz * rnd.uniform(0.72, 0.9)
        k.hullp(C.ell_pts(rnd, (x + math.cos(a) * r * 0.48, y + math.sin(a) * r * 0.48, zc), r * s, r * s,
                          min(rz * s * 1.3, zc - z + 0.03), rings=R3), C.shade(top, mid, under), ink=ink)


def column_tree(k, rnd, h, r, cols, core, bark='trunk', trunk_h=1.5, trunk_r=0.12):
    """A narrow columnar tree (hornbeam, cypress-like): tapered trunk, three tiers of lumps up a tall core, a top."""
    top, mid, under = cols
    C.trunk(k, rnd, trunk_h + 0.6, trunk_r, trunk_r * 0.6, bark, flare=4, flare_r=1.8, flare_h=0.22)
    zc = trunk_h + (h - trunk_h) / 2
    hz = (h - trunk_h) / 2
    k.hullp(C.ell_pts(rnd, (0, 0, zc), r * 0.7, r * 0.7, hz * 0.85, rings=((-50, 6), (0, 6), (50, 6))), core)
    for t in range(3):
        z = trunk_h + hz * (0.45 + 0.6 * t)
        rr = r * (1.0 - 0.18 * t)
        a0 = rnd.uniform(0, 2 * math.pi)
        for i in range(4):
            a = a0 + (i + rnd.uniform(-0.2, 0.2)) / 4 * 2 * math.pi
            s = rnd.uniform(0.5, 0.6)
            k.hullp(C.ell_pts(rnd, (math.cos(a) * rr * 0.45, math.sin(a) * rr * 0.45, z), rr * s, rr * s, hz * 0.42),
                    C.shade(top, mid, under))
    k.hullp(C.ell_pts(rnd, (0, 0, h - hz * 0.32), r * 0.42, r * 0.42, hz * 0.36), C.shade(top, mid, under))


# ---------------------------------------------------------------- PM props
def litter_bin(m, x, y, r, h, slat, liner, rim, base, n=14):
    """A slatted park litter bin: a dark liner, n vertical slats round it on a base ring, a top band, a domed lid with
    the throw-in opening."""
    m.cy((x, y, 0), r * 0.98, r * 0.98, 0.07, base, seg=10, bevel=False)
    m.cy((x, y, 0.07), r * 0.86, r * 0.86, h - 0.12, liner, seg=10, caps=False, bevel=False, hull='none')
    for i in range(n):
        a = (i + 0.5) / n * 2 * math.pi
        w = 2 * math.pi * r / n * 0.36
        M =Matrix.Translation((x + math.cos(a) * (r - 0.02), y + math.sin(a) * (r - 0.02), 0)) @ Matrix.Rotation(a, 4, 'Z')
        P = m.parent
        m.parent = P @ M
        m.bx(-0.02, 0.02, -w, w, 0.07, h - 0.06, slat, hull='none', cull='tb')
        m.parent = P
    for z in (0.22, h - 0.14):
        m.cy((x, y, z), r + 0.012, r + 0.012, 0.04, rim, seg=14, caps=False, bevel=False, hull='none')
    m.cy((x, y, h - 0.06), r + 0.03, r + 0.03, 0.06, rim, seg=14, bevel=False)
    m.cy((x, y, h), r + 0.02, r * 0.55, 0.1, rim, seg=14, bevel=False)
    m.cy((x, y, h + 0.1), r * 0.55, r * 0.5, 0.012, liner, seg=10, bevel=False, hull='none')


def condenser(m, hw, h, body, dark, grille, pad, pipe):
    """An AC condenser on a pad: corner posts, louvred fin coil on three sides, a top fan grille (ring, radial wires,
    hub), a service panel with screws, the refrigerant lines running into the wall behind (+Y)."""
    m.bx(-hw - 0.04, hw + 0.04, -hw - 0.04, hw + 0.04, 0.0, 0.08, pad, cull='b')
    m.bx(-hw + 0.03, hw - 0.03, -hw + 0.03, hw - 0.03, 0.08, h - 0.06, dark, cull='b')
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = sorted((sx * hw, sx * (hw - 0.06)))
            y0, y1 = sorted((sy * hw, sy * (hw - 0.06)))
            m.bx(x0, x1, y0, y1, 0.08, h - 0.06, body, cull='b')
    m.bx(-hw - 0.01, hw + 0.01, -hw - 0.01, hw + 0.01, h - 0.06, h, body)
    m.bx(-hw - 0.005, hw + 0.005, -hw - 0.005, hw + 0.005, 0.08, 0.16, body, cull='b')
    from parking_base import fq, lq, rq
    n = 12
    for k in range(n):                     # coil fins: slats on the louvred faces
        z = 0.2 + k * (h - 0.32) / n
        fq(m, -hw + 0.07, hw - 0.07, -hw + 0.027, z, z + 0.022, grille)
        lq(m, -hw + 0.027, -hw + 0.07, hw - 0.07, z, z + 0.022, grille)
        rq(m, hw - 0.027, -hw + 0.07, hw - 0.07, z, z + 0.022, grille)
    rr = hw * 0.8
    m.cy((0, 0, h), rr, rr, 0.012, dark, seg=14, bevel=False, hull='none')
    for rad in (rr, rr * 0.62, rr * 0.3):
        m.cy((0, 0, h + 0.012), rad, rad, 0.012, grille, seg=14, caps=False, bevel=False, hull='none')
    for i in range(4):                     # radial wires, each a little higher than the last (no coplanar crossings)
        a = i / 4 * math.pi + 0.2
        z = h + 0.02 + i * 0.005
        m.bm_((math.cos(a) * rr, math.sin(a) * rr, z), (-math.cos(a) * rr, -math.sin(a) * rr, z), 0.01, grille, hull='none')
    m.cy((0, 0, h + 0.012), 0.07, 0.05, 0.06, dark, seg=8, bevel=False, hull='none')
    # the service panel on the +X corner face, the line set into the wall
    m.bx(hw + 0.002, hw + 0.012, hw - 0.3, hw - 0.06, 0.2, h - 0.12, body, hull='none', cull='b')
    for (yy, zz) in ((hw - 0.28, 0.24), (hw - 0.08, 0.24), (hw - 0.28, h - 0.16), (hw - 0.08, h - 0.16)):
        m.cy((hw + 0.012, yy, zz), 0.012, 0.012, 0.008, grille, seg=6, rot=(0, 90, 0), bevel=False, hull='none')
    for (xx, yy, zt, r, ye) in ((hw + 0.035, hw - 0.14, 0.52, 0.022, hw + 0.14), (hw + 0.08, hw - 0.2, 0.44, 0.014, hw + 0.133)):
        m.bm_((xx, yy, 0.3), (xx, yy, zt + r), r * 2, pipe, hull='none')                     # up from the unit
        m.bm_((xx, yy + r * 0.6, zt), (xx, ye, zt), r * 1.4, pipe, hull='none')   # into the wall


def hose_reel(m, frame, drum, hose, metal):
    """A garden hose reel on an A-frame cart: two splayed side frames with feet, the drum between flanges with a
    wound hose (four coil bands), a crank handle, the hose's end lying on the ground."""
    from parking_base import uq
    for x in (-0.2, 0.2):
        m.bm_((x, -0.13, 0.0), (x, 0.0, 0.58), 0.04, frame, hull='full')
        m.bm_((x, 0.13, 0.0), (x, 0.0, 0.58), 0.03, frame, hull='full')
        m.bx(x - 0.025, x + 0.025, -0.15, 0.15, 0.0, 0.03, frame, cull='b')
    m.bm_((-0.2, 0.0, 0.56), (0.2, 0.0, 0.56), 0.035, frame)
    for x in (-0.17, 0.15):
        m.cy((x, 0.0, 0.42), 0.19, 0.19, 0.02, drum, seg=12, rot=(0, 90, 0), bevel=False)
    m.cy((-0.15, 0.0, 0.42), 0.06, 0.06, 0.3, metal, seg=8, rot=(0, 90, 0), bevel=False, hull='none')
    for k in range(4):
        x = -0.135 + k * 0.07
        m.cy((x, 0.0, 0.42), 0.15 - (k % 2) * 0.01, 0.15 - (k % 2) * 0.01, 0.066, hose, seg=12, rot=(0, 90, 0), bevel=False)
    m.bm_((0.17, 0.0, 0.42), (0.26, 0.0, 0.42), 0.025, metal, hull='none')
    m.bm_((0.264, 0.0, 0.445), (0.264, 0.0, 0.3), 0.017, metal, hull='none')
    m.cy((0.26, 0.0, 0.25), 0.02, 0.02, 0.06, frame, seg=6, bevel=False, hull='none')
    m.bm_((0.0, -0.12, 0.3), (0.05, -0.22, 0.02), 0.03, hose, hull='none')
    m.bm_((0.05, -0.22, 0.02), (-0.18, -0.24, 0.02), 0.03, hose, hull='none')
    uq(m, -0.21, -0.17, -0.27, -0.21, 0.04, metal)


# ---------------------------------------------------------------- goods (PM): small, shell-less, cheap
def bottle(m, x, y, z, r, h, body, cap, label=None, seg=6):
    """A bottle: body, a tapered shoulder, a neck with a cap, a label band (all hull='none')."""
    hb = h * 0.62
    m.cy((x, y, z), r, r, hb, body, seg=seg, bevel=False, caps=False, hull='none')    # top under the shoulder, foot unseen
    m.cy((x, y, z + hb), r, r * 0.4, h * 0.18, body, seg=seg, bevel=False, caps=False, hull='none')
    m.cy((x, y, z + hb + h * 0.18), r * 0.4, r * 0.38, h * 0.2, cap, seg=seg, bevel=False, hull='none')
    if label:
        m.cy((x, y, z + hb * 0.3), r + 0.0045 / math.cos(math.pi / seg), r + 0.0045 / math.cos(math.pi / seg), hb * 0.45, label, seg=seg, bevel=False, caps=False, hull='none')


def jug(m, x0, x1, y0, y1, z, h, body, cap, label=None):
    """A square jug (milk, detergent): a body with a cut shoulder, a cap, a handle and a label on the -Y face."""
    from parking_base import fq
    hb = h * 0.72
    m.bx(x0, x1, y0, y1, z, z + hb, body, hull='none', cull='bk')
    m.prism([(y0, z + hb), (y1, z + hb), (y1 - (y1 - y0) * 0.3, z + h * 0.88), (y0 + (y1 - y0) * 0.3, z + h * 0.88)],
            x0, x1, [body], hull='none')
    xm = (x0 + x1) / 2
    w = (x1 - x0) * 0.16
    m.bx(xm - w, xm + w, y0 + (y1 - y0) * 0.35, y0 + (y1 - y0) * 0.65, z + h * 0.88, z + h, cap, hull='none', cull='b')
    if label:
        fq(m, x0 + (x1 - x0) * 0.12, x1 - (x1 - x0) * 0.12, y0 - 0.003, z + hb * 0.25, z + hb * 0.7, label)


def carton(m, x0, x1, y0, y1, z0, z1, c, tape, flap=None, label=None, side=-1, hull='full', cull='b'):
    """A shipping carton: the box, tape over the top and down the faces, the flap seam on the top, a label."""
    from parking_base import fq, bq, uq
    m.bx(x0, x1, y0, y1, z0, z1, c, hull=hull, cull=cull)
    xm = (x0 + x1) / 2
    w = min(0.03, (x1 - x0) * 0.12)
    uq(m, xm - w, xm + w, y0, y1, z1 + 0.003, tape)
    fq(m, xm - w, xm + w, y0 - 0.003, z1 - min(0.08, (z1 - z0) * 0.3), z1, tape)
    bq(m, xm - w, xm + w, y1 + 0.003, z1 - min(0.08, (z1 - z0) * 0.3), z1, tape)
    if flap:
        ym = (y0 + y1) / 2
        uq(m, x0 + 0.01, xm - w - 0.004, ym - 0.004, ym + 0.004, z1 + 0.003, flap)
        uq(m, xm + w + 0.004, x1 - 0.01, ym - 0.004, ym + 0.004, z1 + 0.003, flap)
    if label:
        lw, lh = (x1 - x0) * 0.2, (z1 - z0) * 0.18
        xl, zl = x0 + (x1 - x0) * 0.28, z0 + (z1 - z0) * 0.55
        if side < 0:
            fq(m, xl - lw, xl + lw, y0 - 0.003, zl - lh, zl + lh, label)
        else:
            bq(m, xl - lw, xl + lw, y1 + 0.003, zl - lh, zl + lh, label)


def block_pallet(m, x0, x1, y0, y1, z0, deck, dark, face=None, top=True):
    """A block pallet 0.14 m tall: three bottom boards, blocks at the corners and middles (fork openings between
    them), stringer boards, five gapped deck boards on top. face: the aisle side (-1 / 1) only needs its blocks drawn
    in full; None draws all round. Cheap: most faces culled (never seen)."""
    h = 0.14
    wx = x1 - x0
    for y in (y0 + 0.04, (y0 + y1) / 2, y1 - 0.04):                                          # bottom boards
        m.bx(x0 + 0.01, x1 - 0.01, y - 0.04, y + 0.04, z0, z0 + 0.022, dark, hull='none', cull='b')
    for xb in (x0 + 0.05, (x0 + x1) / 2, x1 - 0.05):
        for yb in (y0 + 0.05, (y0 + y1) / 2, y1 - 0.05):                                      # blocks
            m.bx(xb - 0.05, xb + 0.05, yb - 0.045, yb + 0.045, z0 + 0.022, z0 + 0.1, deck, hull='none', cull='tb')
    for xb in (x0 + 0.05, (x0 + x1) / 2, x1 - 0.05):                                          # stringers
        m.bx(xb - 0.055, xb + 0.055, y0 + 0.005, y1 - 0.005, z0 + 0.1, z0 + 0.118, dark, hull='none', cull='b')
    n = 5
    w = wx / n
    for i in range(n):                                                                         # deck boards
        x = x0 + w * (i + 0.5)
        m.bx(x - w * 0.42, x + w * 0.42, y0, y1, z0 + 0.118, z0 + h, deck, hull='none', cull='b' if top else 'bt')


TYPES = {'grocery': ('box', 'box', 'tall', 'case'), 'bottles': ('bottle', 'bottle', 'jug'), 'paper': ('pack',),
         'bulk': ('case', 'case', 'pack'), 'pharmacy': ('box', 'tall', 'tall', 'bottle')}


def goods_row(m, rnd, x0, x1, y0, y1, z0, z1, colors, face=-1, kind='grocery', labels=('paper', 'pWhite', 'cardL', 'pBlack'),
              nb=2, card=('card', 'cardL', 'cardD')):
    """A shelf of goods as rows of single facings (instead of two coloured blocks): the shelf from x0 to x1 is cut into
    nb runs, each run one product (a colour from `colors`) of a type that suits the aisle `kind` -- grocery: boxes with
    a brand band and a label, tall packs, cases; bottles: bottles with caps and label bands, square jugs; paper:
    wrapped multipacks with print bands; bulk: printed cartons with tape. Facings stand a few mm apart and a little
    staggered off the shelf front; the odd gap is sold out. Everything hull='none' (no shell on the small parts); faces
    never seen (the back, the bottom) culled. face -1: the aisle is at -Y (y0 is the front)."""
    from parking_base import fq, bq, uq
    S = fq if face < 0 else bq
    cull = 'bk' if face < 0 else 'bf'
    cuts = sorted(rnd.uniform(0.25, 0.75) for _ in range(nb - 1))
    xs = [x0] + [x0 + (x1 - x0) * c for c in cuts] + [x1]
    H = z1 - z0
    yf, yb = (y0, y1) if face < 0 else (y1, y0)
    sgn = -1 if face < 0 else 1               # toward the aisle
    for k in range(nb):
        a, b = xs[k] + 0.01, xs[k + 1] - 0.01
        if b - a < 0.12:
            continue
        c = rnd.choice(colors)
        lab = rnd.choice(labels)
        typ = rnd.choice(TYPES[kind])
        fw = {'box': rnd.uniform(0.2, 0.26), 'tall': rnd.uniform(0.13, 0.17), 'case': rnd.uniform(0.3, 0.42),
              'pack': rnd.uniform(0.3, 0.4), 'bottle': rnd.uniform(0.11, 0.14), 'jug': rnd.uniform(0.17, 0.2)}[typ]
        n = max(1, int((b - a) / fw))
        fw = (b - a) / n
        hgt = H * {'box': rnd.uniform(0.62, 0.85), 'tall': rnd.uniform(0.8, 0.95), 'case': rnd.uniform(0.42, 0.5),
                   'pack': rnd.uniform(0.75, 0.95), 'bottle': rnd.uniform(0.6, 0.85), 'jug': rnd.uniform(0.5, 0.62)}[typ]
        band = rnd.choice([cc for cc in ('pWhite', 'pBlack', 'gC', 'gA', 'paper') if cc != c])
        if typ in ('bottle', 'jug'):          # the rows behind the front one: a block, a little lower
            ya, yb2 = sorted((yf - sgn * (0.2 if typ == 'jug' else 0.13), yb))
            m.bx(a, b, ya, yb2, z0, z0 + hgt * 0.62, c, hull='none', cull=cull)
        for j in range(n):
            if rnd.random() < 0.06:           # sold out
                continue
            xa, xb = a + j * fw + 0.004, a + (j + 1) * fw - 0.004
            yfa = yf - sgn * rnd.uniform(0.0, 0.035)  # the facing's front plane
            ya, yb2 = sorted((yfa, yb))
            yl = yfa + sgn * 0.003
            if typ in ('box', 'tall', 'pack'):
                hh = hgt * rnd.uniform(0.97, 1.0)
                m.bx(xa, xb, ya, yb2, z0, z0 + hh, c, hull='none', cull=cull)
                if typ == 'pack':             # wrapped multipack: two print bands, a handle strip on top
                    for f in (0.2, 0.62):
                        S(m, xa, xb, yl, z0 + hh * f, z0 + hh * (f + 0.16), band)
                    uq(m, (xa + xb) / 2 - 0.02, (xa + xb) / 2 + 0.02, ya + 0.02, yb2 - 0.02, z0 + hh + 0.003, band)
                else:                         # carton pack: a brand band across the top, a label
                    S(m, xa, xb, yl, z0 + hh * 0.78, z0 + hh * 0.93, band)
                    S(m, xa + (xb - xa) * 0.18, xb - (xb - xa) * 0.18, yl, z0 + hh * 0.3, z0 + hh * 0.58, lab)
            elif typ == 'case':
                cc = rnd.choice(card)
                m.bx(xa, xb, ya, yb2, z0, z0 + hgt, cc, hull='none', cull=cull)
                S(m, xa + 0.02, xb - 0.02, yl, z0 + hgt * 0.2, z0 + hgt * 0.8, c)            # the printed panel
                S(m, xa + 0.05, xa + (xb - xa) * 0.45, yl + sgn * 0.003, z0 + hgt * 0.35, z0 + hgt * 0.6, lab)
                if hgt * 2.05 < H and rnd.random() < 0.6:                                 # a second case on top
                    m.bx(xa + 0.012, xb - 0.012, ya + 0.006, yb2 - 0.006, z0 + hgt, z0 + hgt * 2, cc, hull='none', cull=cull)
                    S(m, xa + 0.032, xb - 0.032, yfa + sgn * 0.003 - sgn * 0.006, z0 + hgt * 1.2, z0 + hgt * 1.8, c)
                    uq(m, (xa + xb) / 2 - 0.025, (xa + xb) / 2 + 0.025, ya + 0.006, yb2 - 0.006, z0 + hgt * 2 + 0.003, 'cardD' if cc != 'cardD' else 'cardL')
                else:
                    uq(m, (xa + xb) / 2 - 0.025, (xa + xb) / 2 + 0.025, ya, yb2, z0 + hgt + 0.003, 'cardD' if cc != 'cardD' else 'cardL')
            elif typ == 'bottle':
                r = min(fw * 0.4, 0.055)
                bottle(m, (xa + xb) / 2, yf - sgn * (r + 0.01), z0, r, hgt, c, band, label=lab, seg=5 if r > 0.04 else 4)
            elif typ == 'jug':
                y_a, y_b = sorted((yf, yf - sgn * 0.17))
                jug(m, xa + 0.005, xb - 0.005, y_a, y_b, z0, hgt, c, band, label=lab if face < 0 else None)


# ---------------------------------------------------------------- sign pictograms
def _circ(cx, cy, rx, ry=None, n=16, a0=0.0):
    ry = rx if ry is None else ry
    return [(cx + math.cos(a0 + i / n * 2 * math.pi) * rx, cy + math.sin(a0 + i / n * 2 * math.pi) * ry) for i in range(n)]


def _grow(pts, d):
    """pts pushed out from their centroid by d (an outline for a convex-ish shape)"""
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    out = []
    for (x, y) in pts:
        L = math.hypot(x - cx, y - cy) or 1.0
        out.append((x + (x - cx) / L * d, y + (y - cy) / L * d))
    return out


def _rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def _rot(pts, a, cx=0.0, cy=0.0):
    c, s = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for (x, y) in pts]


def icon_layers(kind):
    """A department pictogram in unit space (fits a radius-1 disc) as layers, back to front; each layer is a list of
    (points, colour) that do not overlap each other. Every icon: an ink outline, the fills, a shade and a highlight."""
    ink = 'black'
    if kind == 'apple':
        body = []
        for i in range(20):
            t = i / 20 * 2 * math.pi
            x, y = 0.6 * math.cos(t), 0.56 * math.sin(t) - 0.1
            if y > -0.1:
                y -= 0.16 * math.exp(-(x / 0.22) ** 2)
            body.append((x, y))
        shade = [p for p in body if p[0] > 0.05 and p[1] < 0.15]
        shade = shade + [(0.42 * (x - 0.05) + 0.05, 0.6 * (y + 0.1) - 0.1) for (x, y) in reversed(shade)]
        leaf = _rot(_circ(0, 0, 0.2, 0.08, n=8), 0.5, 0, 0)
        leaf = [(x + 0.2, y + 0.6) for (x, y) in leaf]
        return [[(_grow(body, 0.07), ink), (_grow([(-0.03, 0.3), (0.05, 0.3), (0.1, 0.66), (0.03, 0.68)], 0.04), ink),
                 (_grow(leaf, 0.04), ink)],
                [(body, 'brandR'), ([(-0.03, 0.3), (0.05, 0.3), (0.1, 0.66), (0.03, 0.68)], 'woodD'), (leaf, 'leaf')],
                [(shade, 'pBrown'), (_circ(-0.27, 0.06, 0.08, 0.15, n=8), 'paper'),
                 ([(0.1, 0.6), (0.33, 0.62), (0.33, 0.64), (0.1, 0.62)], 'gD')]]
    if kind == 'tv':
        frame = _rect(-0.72, -0.3, 0.72, 0.52)
        stand = [(-0.08, -0.3), (0.08, -0.3), (0.12, -0.5), (-0.12, -0.5)]
        base = _rect(-0.36, -0.6, 0.36, -0.5)
        return [[(_rect(-0.78, -0.36, 0.78, 0.58), ink), (_rect(-0.42, -0.66, 0.42, -0.44), ink)],
                [(frame, 'pBlack'), (base, 'steelD')],
                [(_rect(-0.64, -0.22, 0.64, 0.44), 'brand'), ([(-0.1, -0.44), (0.1, -0.44), (0.08, -0.3), (-0.08, -0.3)], 'steelD')],
                [([(-0.64, 0.1), (-0.3, 0.44), (-0.12, 0.44), (-0.64, -0.08)], 'glassL'), ([(0.2, -0.22), (0.64, -0.22), (0.64, 0.0)], 'navy'),
                 (_circ(0.62, -0.26, 0.025, n=6), 'exitG')]]
    if kind == 'shirt':
        shirt = [(-0.32, -0.62), (0.32, -0.62), (0.32, 0.1), (0.48, -0.02), (0.68, 0.28), (0.34, 0.52), (0.14, 0.52),
                 (0.0, 0.4), (-0.14, 0.52), (-0.34, 0.52), (-0.68, 0.28), (-0.48, -0.02), (-0.32, 0.1)]
        out = [(-0.38, -0.68), (0.38, -0.68), (0.38, 0.0), (0.5, -0.1), (0.78, 0.3), (0.36, 0.6), (-0.36, 0.6), (-0.78, 0.3),
               (-0.5, -0.1), (-0.38, 0.0)]
        return [[(out, ink)],
                [(shirt, 'brand')],
                [([(-0.14, 0.52), (0.14, 0.52), (0.0, 0.36)], 'navy'), ([(0.12, -0.62), (0.32, -0.62), (0.32, 0.08), (0.12, 0.22)], 'rackB'),
                 ([(-0.62, 0.26), (-0.56, 0.3), (-0.42, 0.06), (-0.48, 0.02)], 'pSky')],
                [([(-0.24, -0.5), (-0.06, -0.5), (-0.06, -0.44), (-0.24, -0.44)], 'pSky')]]
    if kind == 'flake':
        def star(R, w, r_in):
            pts = []
            for k in range(6):
                a = k * math.pi / 3
                da = math.atan2(w / 2, R)
                pts += [(r_in * math.cos(a - math.pi / 6), r_in * math.sin(a - math.pi / 6)),
                        (R * math.cos(a - da), R * math.sin(a - da)), (R * math.cos(a + da), R * math.sin(a + da))]
            return pts
        v = [(0.36, 0.0), (0.58, 0.22), (0.62, 0.18), (0.45, 0.0), (0.62, -0.18), (0.58, -0.22)]   # a branch chevron
        chev = [(_rot(v, k * math.pi / 3), 'brand') for k in range(6)]
        return [[(star(0.86, 0.22, 0.2), ink)], [(star(0.8, 0.12, 0.13), 'brand')], chev,
                [(_circ(0, 0, 0.12, n=6), 'pSky')]]
    if kind == 'box':
        top = [(-0.6, 0.2), (0.0, 0.48), (0.6, 0.2), (0.0, -0.08)]
        left = [(-0.6, 0.2), (0.0, -0.08), (0.0, -0.72), (-0.6, -0.44)]
        right = [(0.0, -0.08), (0.6, 0.2), (0.6, -0.44), (0.0, -0.72)]
        return [[(_grow([(-0.6, 0.2), (0.0, 0.48), (0.6, 0.2), (0.6, -0.44), (0.0, -0.72), (-0.6, -0.44)], 0.07), ink)],
                [(top, 'cardL'), (left, 'card'), (right, 'cardD')],
                [([(-0.33, 0.33), (-0.25, 0.37), (0.33, 0.07), (0.25, 0.03)], 'cardD'),
                 ([(-0.48, -0.06), (-0.14, -0.22), (-0.14, -0.42), (-0.48, -0.26)], 'paper')],
                [([(-0.42, -0.14), (-0.2, -0.24), (-0.2, -0.27), (-0.42, -0.17)], 'black')]]
    # 'pallet': two cartons on a pallet
    return [[([(-0.76, -0.72), (0.76, -0.72), (0.76, -0.4), (0.6, -0.4), (0.6, 0.62), (-0.6, 0.62), (-0.6, -0.4), (-0.76, -0.4)], ink)],
            [(_rect(-0.7, -0.56, 0.7, -0.46), 'wood'), (_rect(-0.7, -0.66, -0.52, -0.56), 'woodD'), (_rect(-0.09, -0.66, 0.09, -0.56), 'woodD'),
             (_rect(0.52, -0.66, 0.7, -0.56), 'woodD'), (_rect(-0.54, -0.46, 0.54, 0.06), 'card'), (_rect(-0.44, 0.06, 0.44, 0.56), 'cardL')],
            [(_rect(-0.05, -0.46, 0.05, 0.06), 'cardD'), (_rect(-0.04, 0.06, 0.04, 0.56), 'card'), (_rect(0.3, -0.46, 0.54, 0.06), 'cardD'),
             (_rect(-0.36, 0.2, -0.12, 0.34), 'paper')]]


def draw_icon(P, kind, cx, cz, y, s, r=0.32, bg='paper', ring='black'):
    """Draw a pictogram on a plane at y facing s * Y (s = -1: the -Y face) centred at (cx, cz), radius r: an ink ring,
    a light disc, then the icon's layers, each 3 mm over the last. P(points3d, colour, normal) draws one flat polygon."""
    layers = [[(_circ(0, 0, 1.0, n=20), ring)], [(_circ(0, 0, 0.9, n=20), bg)]] + icon_layers(kind)
    k = 0.82 * r                                       # the icon fits inside the disc
    n = 0
    for i, layer in enumerate(layers):
        for (pts, c) in layer:            # every shape its own plane, 3 mm over the one before (shapes may overlap)
            yy = y + s * 0.003 * n
            n += 1
            sc = r if i < 2 else k
            P([(cx - s * u * sc, yy, cz + v * sc) for (u, v) in pts], c, (0, s, 0))
