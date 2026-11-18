"""Shared shapes for the map asset upgrade pass, batch I (kit-stronghold, kit-airport, kit-frontier, kit-academy).

Every shape draws into a "K": a kit_base.Kit (kit-stronghold's SKit, kit-frontier's FKit, kit-academy's AKit) or,
for the PM models of kit-airport, upgrade_shapes_f.PMX(m). Only K.bx / K.cyl / K.hullp / K.beam are used. Bodies are
closed solids so the baked ink shell wraps them; fine detail (rims, straps, handles, seams, bolts) is drawn ink=False
and sits 3 mm proud of the face it is on. Nothing here moves a piece's origin, footprint, sockets or collision."""
import math

from mathutils import Vector

import upgrade_shapes_d as UD
import upgrade_shapes_e as UE
import upgrade_shapes_f as UF

blob, leafcol, tube = UD.blob, UD.leafcol, UD.tube
rock, rock_cluster, clump = UE.rock, UE.rock_cluster, UE.clump
soft_box = UF.soft_box


def shade(top, side, under, up=0.55, down=-0.35):
    """face colour by normal: lit top, side, shaded underside"""
    def fn(f):
        nz = f.normal.z
        return top if nz > up else (under if nz < down else side)
    return fn


# ---------------------------------------------------------------------------------------------- blocks
def cbox(K, x0, x1, y0, y1, z0, z1, c, ch=0.02, ink=True):
    """a box with every edge chamfered by ch (a cast or pressed body instead of a sharp cuboid)"""
    return soft_box(K, x0, x1, y0, y1, z0, z1, c, c=ch, ink=ink)


def slab_top(K, x0, x1, y0, y1, z0, z1, c, edge=None, ch=0.012, ink=True):
    """a table / bench / counter top: a chamfered slab with a darker edge band round it (3 mm proud)"""
    cbox(K, x0, x1, y0, y1, z0, z1, c, ch=ch, ink=ink)
    if edge:
        t = 0.003
        zm0, zm1 = z0 + (z1 - z0) * 0.22, z1 - (z1 - z0) * 0.22
        K.bx(x0 + ch, x1 - ch, y0 - t, y0 + 0.004, zm0, zm1, edge, ink=False)
        K.bx(x0 + ch, x1 - ch, y1 - 0.004, y1 + t, zm0, zm1, edge, ink=False)
        K.bx(x0 - t, x0 + 0.004, y0 + ch, y1 - ch, zm0, zm1, edge, ink=False)
        K.bx(x1 - 0.004, x1 + t, y0 + ch, y1 - ch, zm0, zm1, edge, ink=False)


def round_leg(K, x, y, z0, z1, r, c, foot=None, seg=6, ink=False):
    """a round tube leg with a flared foot (instead of a square stick)"""
    K.cyl(x, y, z0 + 0.02, r, r, z1 - z0 - 0.02, c, seg=seg, ink=ink)
    K.cyl(x, y, z0, r * 1.6, r * 1.15, 0.025, foot or c, seg=seg, ink=False)


# ---------------------------------------------------------------------------------------------- sacks, crates, drums
def sack(K, b0, b1, y, d, z, h, col, ink=True, k0=0):
    """a filled sack lying along X from b0 to b1 (depth d centred on y, base z, height h): flattened under its own
    weight (widest a little under mid height), rounded long edges, the tied ends pinched in"""
    d2 = d / 2
    e = min(0.07 + 0.02 * (k0 % 2), (b1 - b0) * 0.22)
    pts = []
    for (xx, sy, zz) in ((b0 + e, 0.84, 0.0), (b1 - e, 0.84, 0.0), (b0 + 0.02, 0.98, 0.42), (b1 - 0.02, 0.98, 0.42),
                         (b0 + e * 0.8, 0.78, 0.9), (b1 - e * 0.8, 0.78, 0.9)):
        for s in (-1, 1):
            pts.append((xx, y + s * d2 * sy, z + h * zz))
    pts += [(b0, y, z + h * 0.45), (b1, y, z + h * 0.4), ((b0 + b1) / 2 + 0.02 * ((k0 % 3) - 1), y, z + h)]
    return K.hullp(pts, col, ink=ink)


def sandbag_course(K, x0, x1, y, z, h, d, cols, n=None, w=0.5, stagger=False, ink=True, k0=0):
    """one course of sacks along X (stagger: half bags at both ends, the bond of a laid wall)"""
    L = x1 - x0
    n = n or max(1, int(round(L / w)))
    bw = L / n
    cuts = [x0 + i * bw for i in range(n + 1)]
    if stagger and n > 1:
        cuts = [x0] + [x0 + (i + 0.5) * bw for i in range(n)] + [x1]
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        a, b = a + 0.012, b - 0.012
        if b - a < 0.1:
            continue
        sack(K, a, b, y, d, z, h, cols[(i + k0) % len(cols)], ink=ink, k0=i + k0)


def mil_crate(K, cx, cy, z, sx, sy, sz, c, band, latch='steelD', handles=True, ink=True):
    """a military ammo / supply crate: a chamfered body, a lid seam with a lip, two battens, end handles, latches
    on the front (-Y)"""
    x0, x1, y0, y1 = cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2
    ch = min(0.02, sx * 0.08, sy * 0.08, sz * 0.08)
    cbox(K, x0, x1, y0, y1, z, z + sz, c, ch=ch, ink=ink)
    zl = z + sz * 0.8
    t = 0.003
    # the lid lip: a band round the body just under the lid
    K.bx(x0 + ch, x1 - ch, y0 - t, y0 + 0.006, zl, zl + 0.03, band, ink=False)
    K.bx(x0 + ch, x1 - ch, y1 - 0.006, y1 + t, zl, zl + 0.03, band, ink=False)
    K.bx(x0 - t, x0 + 0.006, y0 + ch, y1 - ch, zl, zl + 0.03, band, ink=False)
    K.bx(x1 - 0.006, x1 + t, y0 + ch, y1 - ch, zl, zl + 0.03, band, ink=False)
    # two battens over the lid and down the faces
    bw = min(0.05, sx * 0.08)
    for f in (-0.3, 0.3):
        x = cx + f * sx
        K.bx(x - bw / 2, x + bw / 2, y0 - 0.006, y0 + 0.004, z + 0.02, zl - 0.004, band, ink=False)
        K.bx(x - bw / 2, x + bw / 2, y1 - 0.004, y1 + 0.006, z + 0.02, zl - 0.004, band, ink=False)
        K.bx(x - bw / 2, x + bw / 2, y0 + ch, y1 - ch, z + sz - 0.004, z + sz + 0.006, band, ink=False)
    if latch and sx > 0.3:
        for f in (-0.12, 0.12):
            x = cx + f * sx
            K.bx(x - 0.025, x + 0.025, y0 - 0.012, y0 + 0.002, zl - 0.06, zl + 0.04, latch, ink=False)
    if handles and sy > 0.18 and sx >= 0.4:
        zh0 = z + sz * 0.55
        zh1 = zh0 + 0.045
        for s in (-1, 1):
            xx = x0 if s < 0 else x1
            for (ya, yb) in ((cy - sy * 0.22, cy - sy * 0.22 + 0.025), (cy + sy * 0.22 - 0.025, cy + sy * 0.22)):
                K.bx(min(xx, xx + s * 0.035), max(xx, xx + s * 0.035), ya, yb, zh0, zh1, latch or band, ink=False)
            K.bx(min(xx + s * 0.028, xx + s * 0.045), max(xx + s * 0.028, xx + s * 0.045), cy - sy * 0.22 + 0.004, cy + sy * 0.22 - 0.004,
                 zh0 + 0.008, zh1 - 0.008, latch or band, ink=False)


def plank_crate(K, cx, cy, z, sx, sy, sz, c, c2, ink=True, brace=True):
    """a nailed timber crate: a slightly inset body (plank seams on the faces), edge battens framing every face and
    a diagonal brace across the front and the sides"""
    x0, x1, y0, y1, z1 = cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2, z + sz
    b = min(0.05, sx * 0.1, sy * 0.1, sz * 0.12)
    K.bx(x0 + 0.01, x1 - 0.01, y0 + 0.01, y1 - 0.01, z + 0.009, z1 - 0.01, c, ink=ink)
    # vertical corner battens and the top / bottom rings (ink-less: the body carries the outline)
    for (x, y) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        K.bx(x - 0.002 if x == x0 else x - b, x + b if x == x0 else x + 0.002, y - 0.002 if y == y0 else y - b, y + b if y == y0 else y + 0.002,
             z, z1, c2, ink=False)
    for zz in (z, z1 - b):
        K.bx(x0 + b, x1 - b, y0 - 0.002, y0 + b * 0.6, zz, zz + b, c2, ink=False)
        K.bx(x0 + b, x1 - b, y1 - b * 0.6, y1 + 0.002, zz, zz + b, c2, ink=False)
        K.bx(x0 - 0.002, x0 + b * 0.6, y0 + b, y1 - b, zz + 0.003, zz + b - 0.003, c2, ink=False)
        K.bx(x1 - b * 0.6, x1 + 0.002, y0 + b, y1 - b, zz + 0.003, zz + b - 0.003, c2, ink=False)
    if brace:
        for (y, s) in ((y0, -1), (y1, 1)):
            a = Vector((x0 + b, y + s * 0.004, z + b))
            bb = Vector((x1 - b, y + s * 0.004, z1 - b))
            K.beam(tuple(a), tuple(bb), b * 0.9, c2, ink=False)
        for (x, s) in ((x0, -1), (x1, 1)):
            K.beam((x + s * 0.004, y0 + b, z1 - b), (x + s * 0.004, y1 - b, z + b), b * 0.9, c2, ink=False)


def drum(K, x, y, z, r, h, c, ring, seg=12, bungs=True, ink=True, rim=None):
    """a steel drum: the shell, a rolled chime at the top and the foot, two rolling hoops, two bungs on the lid"""
    rim = rim or ring
    K.cyl(x, y, z + 0.02, r, r, h - 0.04, c, seg=seg, ink=ink)
    K.cyl(x, y, z, r * 0.97, r + 0.004, 0.024, rim, seg=seg, ink=False)
    K.cyl(x, y, z + h - 0.024, r + 0.004, r * 0.985, 0.03, rim, seg=seg, ink=False, caps=False)
    K.cyl(x, y, z + h - 0.021, r * 0.92, r * 0.92, 0.012, c, seg=seg, ink=False)     # the lid, sunk under the chime
    for f in (0.34, 0.66):
        K.cyl(x, y, z + h * f - 0.018, r + 0.014, r + 0.014, 0.036, ring, seg=seg, ink=False, caps=False)
    if bungs:
        for (dx, dy, rr) in ((r * 0.55, 0.0, 0.045), (-r * 0.5, r * 0.25, 0.03)):
            K.cyl(x + dx, y + dy, z + h - 0.012, rr, rr * 0.9, 0.02, rim, seg=6, ink=False)


def tyre(K, x, y, z, r, w, axis='x', c='tire', hub='steel2', nut='steelD', seg=12, tread=True, ink=True, nuts=5):
    """a tyre standing on its tread (centre x, y, z; width w along the axis): a rounded carcass (sidewalls bulge
    past the tread), a steel wheel with a hub boss and wheel nuts on the outer face, tread blocks round the tread.
    axis 'x': the axle runs along X, the outer face toward the sign of x; 'y': along Y, outer face toward sign(y)."""
    s = 1 if (x if axis == 'x' else y) >= 0 else -1

    def P(u, a, rr):        # u along the axle (from the centre), a round the axle
        if axis == 'x':
            return (x + u, y + math.cos(a) * rr, z + math.sin(a) * rr)
        return (x + math.cos(a) * rr, y + u, z + math.sin(a) * rr)
    pts = []
    for i in range(seg):
        a = (i + 0.5) / seg * 2 * math.pi
        for (u, rr) in ((-w / 2, r * 0.8), (-w * 0.38, r * 0.97), (w * 0.38, r * 0.97), (w / 2, r * 0.8)):
            pts.append(P(u, a, rr))
    K.hullp(pts, c, ink=ink)
    rot = (0, 90 * s, 0) if axis == 'x' else (-90 * s, 0, 0)
    o = s * w / 2
    cx, cy = (x + o, y) if axis == 'x' else (x, y + o)
    K.cyl(cx, cy, z, r * 0.6, r * 0.56, 0.017, hub, seg=max(8, seg - 4), rot=rot, ink=False)
    hx, hy = (x + o + s * 0.011, y) if axis == 'x' else (x, y + o + s * 0.011)
    K.cyl(hx, hy, z, r * 0.22, r * 0.17, 0.04, nut, seg=8, rot=rot, ink=False)
    for i in range(nuts):
        a = i / nuts * 2 * math.pi + 0.3
        if axis == 'x':
            K.cyl(x + o + s * 0.013, y + math.cos(a) * r * 0.34, z + math.sin(a) * r * 0.34, 0.018, 0.016, 0.02, nut, seg=5, rot=rot, ink=False)
        else:
            K.cyl(x + math.cos(a) * r * 0.34, y + o + s * 0.013, z + math.sin(a) * r * 0.34, 0.018, 0.016, 0.02, nut, seg=5, rot=rot, ink=False)
    if tread:
        for i in range(seg):
            a = (i + 0.5) / seg * 2 * math.pi
            u = w * (0.2 if i % 2 else -0.2)
            p = Vector(P(u, a, r * 0.975))
            if axis == 'x':
                K.bxr(p.x, p.y, p.z, w * 0.3, 0.06, r * 0.09, c, rot=(math.degrees(a) - 90, 0, 0), ink=False)
            else:
                K.bxr(p.x, p.y, p.z, 0.06, w * 0.3, r * 0.09, c, rot=(0, 90 - math.degrees(a), 0), ink=False)


def ammo_can(K, x, y, z, sx, sy, sz, c, lid='steelD', ink=True):
    """a steel ammo can (long side along Y): a chamfered body, the lid lip, a folding handle, the latch"""
    cbox(K, x - sx / 2, x + sx / 2, y - sy / 2, y + sy / 2, z, z + sz * 0.86, c, ch=0.01, ink=ink)
    cbox(K, x - sx / 2 - 0.006, x + sx / 2 + 0.006, y - sy / 2 - 0.006, y + sy / 2 + 0.006, z + sz * 0.84, z + sz, c, ch=0.008, ink=False)
    K.bx(x - 0.012, x + 0.012, y - sy * 0.3, y + sy * 0.3, z + sz + 0.002, z + sz + 0.022, lid, ink=False)
    K.bx(x - sx / 2 - 0.016, x - sx / 2 - 0.004, y - 0.03, y + 0.03, z + sz * 0.62, z + sz * 0.92, lid, ink=False)


# ---------------------------------------------------------------------------------------------- weapons, gear
def rifle(K, x, y, z0, h, wood='wood', metal='gunmetal', mag='steelD', face=-1):
    """a rifle standing muzzle up in a rack (front toward face*Y): a shaped butt stock, the receiver, a magazine, the
    hand guard and the barrel with a front sight"""
    f = face
    zs = z0 + h * 0.3
    K.hullp([(x - 0.022, y, z0), (x + 0.022, y, z0), (x - 0.022, y + f * 0.11, z0), (x + 0.022, y + f * 0.11, z0),
             (x - 0.02, y + f * 0.02, zs), (x + 0.02, y + f * 0.02, zs), (x - 0.02, y + f * 0.07, zs), (x + 0.02, y + f * 0.07, zs)], wood, ink=False)
    zr = zs + h * 0.18
    K.bx(x - 0.024, x + 0.024, y + (f * 0.085 if f < 0 else 0.0), y + (0.0 if f < 0 else 0.085), zs - 0.01, zr, metal, ink=False)
    K.bxr(x, y + f * 0.11, zs + h * 0.07, 0.03, 0.05, h * 0.11, mag, rot=(f * -18, 0, 0), ink=False)
    zh = zr + h * 0.22
    K.cyl(x, y + f * 0.045, zr, 0.024, 0.02, zh - zr, wood, seg=6, ink=False)
    K.cyl(x, y + f * 0.045, zh, 0.009, 0.009, z0 + h - zh, metal, seg=5, ink=False)
    K.bx(x - 0.005, x + 0.005, *sorted((y + f * 0.049, y + f * 0.068)), z0 + h - 0.08, z0 + h - 0.045, metal, ink=False)


def screen(K, x0, x1, y, z0, z1, bezel, face=-1, d=0.03):
    """a flat screen's housing on a -Y (face=-1) or +Y plane at y: a bezel frame (the glow goes inside it)"""
    s = face
    t = 0.035
    ya, yb = sorted((y, y + s * d))
    for (a, b, c0, c1) in ((x0, x1, z0, z0 + t), (x0, x1, z1 - t, z1), (x0, x0 + t, z0 + t, z1 - t), (x1 - t, x1, z0 + t, z1 - t)):
        K.bx(a, b, ya, yb, c0, c1, bezel, ink=False)


# ---------------------------------------------------------------------------------------------- trees
def conifer(K, rnd, x, y, z0, h, r, cols, trunk='log2', tiers=6, sprays=7, core=None, trunk_r=None, ink=True, droop=0.5):
    """a conifer read as layered, drooping branch sprays round a tapered trunk (not a stack of cones): every tier
    is a ring of `sprays` flat, jagged branch hulls hanging off the trunk, longer at the bottom; the gaps between
    sprays and tiers show the trunk and the shade inside; a pointed leader at the top."""
    tr = trunk_r or max(0.06, r * 0.07)
    K.cyl(x, y, z0 - 0.03, tr * 1.25, tr * 0.35, h * 0.92, trunk, seg=6, ink=ink)
    K.cyl(x, y, z0 - 0.02, tr * 1.9, tr * 1.1, h * 0.05, trunk, seg=6, ink=False)
    fc = shade(cols[1], cols[0], cols[2], up=0.6, down=-0.2)
    zb = z0 + h * 0.2
    a0 = rnd.uniform(0, 2 * math.pi)
    for t in range(tiers):
        f = t / max(1, tiers - 1)
        zt = zb + (h * 0.88 - (zb - z0)) * f
        rr = r * (1.0 - 0.82 * f) * rnd.uniform(0.92, 1.05)
        n = max(4, int(round(sprays * (1.0 - 0.45 * f))))
        for i in range(n):
            a = a0 + (i + 0.5 * (t % 2) + rnd.uniform(-0.18, 0.18)) / n * 2 * math.pi
            L = rr * rnd.uniform(0.88, 1.08)
            w = L * rnd.uniform(0.42, 0.55) * (1.0 if n > 4 else 1.15)
            ca, sa = math.cos(a), math.sin(a)
            px, py = -sa, ca
            dz = L * droop * 0.55
            th = max(0.06, L * 0.16)
            base = (x + ca * tr * 0.4, y + sa * tr * 0.4, zt + th * 0.6)
            mid = (x + ca * L * 0.5, y + sa * L * 0.5, zt - dz * 0.3)
            tip = (x + ca * L, y + sa * L, zt - dz)
            pts = [base, (base[0], base[1], base[2] + th),
                   (mid[0] + px * w / 2, mid[1] + py * w / 2, mid[2]), (mid[0] - px * w / 2, mid[1] - py * w / 2, mid[2]),
                   (mid[0] + px * w * 0.32, mid[1] + py * w * 0.32, mid[2] + th * 0.9), (mid[0] - px * w * 0.32, mid[1] - py * w * 0.32, mid[2] + th * 0.9),
                   (mid[0], mid[1], mid[2] - th * 0.5),
                   (tip[0] + px * w * 0.12, tip[1] + py * w * 0.12, tip[2]), (tip[0] - px * w * 0.12, tip[1] - py * w * 0.12, tip[2]),
                   (x + ca * L * 1.04, y + sa * L * 1.04, tip[2] - th * 0.3)]
            K.hullp(pts, fc, ink=ink and t < tiers - 1)
    # leader
    K.hullp([(x + math.cos(a) * r * 0.12, y + math.sin(a) * r * 0.12, z0 + h * 0.84) for a in (0.3, 2.4, 4.5)] + [(x, y, z0 + h * 1.02)],
            cols[1], ink=False)


# ---------------------------------------------------------------------------------------------- frames, steel
def push_rot(k, loc, rx=0.0, rz=0.0):
    """kit_base.Kit only: open a frame at loc turned rz degrees about Z, then rx about X (a tilted lamp head, a
    hinged lid); k.pop() closes it"""
    from mathutils import Matrix
    k.stack.append(k.m.parent)
    k.m.parent = k.m.parent @ Matrix.Translation(loc) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Rotation(math.radians(rx), 4, 'X')


def _frame(a, b):
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    side = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
    u = (side - d * side.dot(d)).normalized()
    v = d.cross(u)
    return a, b, u, v


def angle_iron(K, a, b, w, t, c, ink=True, turn=0.0):
    """a steel angle (L section, legs w, thickness t) from a to b: two flanges; `turn` spins the section (radians)"""
    a, b, u, v = _frame(a, b)
    if turn:
        u, v = u * math.cos(turn) + v * math.sin(turn), v * math.cos(turn) - u * math.sin(turn)
    dd = (b - a).normalized()
    for j, (u0, u1, v0, v1) in enumerate(((-t / 2, w - t / 2, -t / 2, t / 2), (-t / 2 + 0.004, t / 2 - 0.004, -t / 2 + 0.004, w - t / 2))):
        pts = []
        for p in (a + dd * (0.004 * j), b - dd * (0.004 * j)):
            for (su, sv) in ((u0, v0), (u1, v0), (u0, v1), (u1, v1)):
                pts.append(tuple(p + u * su + v * sv))
        K.hullp(pts, c, ink=ink)


def i_beam(K, x0, x1, y, z0, z1, flange, c, web=None, ink=True):
    """an I-section beam along X (depth z0..z1, flange width `flange` centred on y): two flanges and a web"""
    tf = min(0.03, (z1 - z0) * 0.14)
    tw = max(0.012, flange * 0.14)
    K.bx(x0, x1, y - flange / 2, y + flange / 2, z0, z0 + tf, c, ink=ink)
    K.bx(x0, x1, y - flange / 2, y + flange / 2, z1 - tf, z1, c, ink=ink)
    K.bx(x0 + 0.003, x1 - 0.003, y - tw / 2, y + tw / 2, z0 + tf - 0.004, z1 - tf + 0.004, web or c, ink=False)


def framed_sign(K, x0, x1, y, z0, z1, bg, rim, face=-1, rivets='steelD', rim_w=0.03):
    """a sign plate on a -Y (face=-1) / +Y (face=1) face at the plane y: a rim plate behind, the panel 3 mm in front
    of it, a rivet in each corner 3 mm in front of the panel. Returns the y for lettering on it."""
    s = face
    K.bx(x0 - rim_w, x1 + rim_w, *sorted((y, y + s * 0.012)), z0 - rim_w, z1 + rim_w, rim, ink=False)
    K.bx(x0, x1, *sorted((y + s * 0.012, y + s * 0.016)), z0, z1, bg, ink=False)
    if rivets:
        for xx in (x0 + 0.03, x1 - 0.03):
            for zz in (z0 + 0.03, z1 - 0.03):
                K.bx(xx - 0.01, xx + 0.01, *sorted((y + s * 0.016, y + s * 0.02)), zz - 0.01, zz + 0.01, rivets, ink=False)
    return y + s * 0.02


def louvre(K, x0, x1, y, z0, z1, frame, slat, face=-1, n=None):
    """a louvred grille on a -Y / +Y face at y: a frame and slanted slats (each a thin tilted plate)"""
    s = face
    t = 0.025
    for (a, b, c0, c1) in ((x0, x1, z0, z0 + t), (x0, x1, z1 - t, z1), (x0, x0 + t, z0 + t, z1 - t), (x1 - t, x1, z0 + t, z1 - t)):
        K.bx(a, b, *sorted((y, y + s * 0.02)), c0, c1, frame, ink=False)
    n = n or max(2, int((z1 - z0 - 2 * t) / 0.05))
    for i in range(n):
        zc = z0 + t + (i + 0.5) * (z1 - z0 - 2 * t) / n
        K.hullp([(x0 + t, y + s * 0.004, zc - 0.016), (x1 - t, y + s * 0.004, zc - 0.016), (x0 + t, y + s * 0.016, zc + 0.012),
                 (x1 - t, y + s * 0.016, zc + 0.012), (x0 + t, y + s * 0.01, zc - 0.018), (x1 - t, y + s * 0.01, zc - 0.018)], slat, ink=False)


def tyre_flat(K, x, y, z, r, w, c='tire', rim='steelD', seg=12, ink=True):
    """a tyre lying flat (base z, height w): a rounded carcass and the dark wheel well in the middle"""
    pts = []
    for i in range(seg):
        a = (i + 0.5) / seg * 2 * math.pi
        for (zz, rr) in ((0.0, r * 0.84), (w * 0.12, r * 0.97), (w * 0.88, r * 0.97), (w, r * 0.84)):
            pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr, z + zz))
    K.hullp(pts, c, ink=ink)
    K.cyl(x, y, z + w - 0.002, r * 0.62, r * 0.6, 0.006, rim, seg=seg, ink=False)
    K.cyl(x, y, z + w + 0.001, r * 0.46, r * 0.46, 0.006, 'ink', seg=seg, ink=False)


def conifer_skirts(K, rnd, x, y, h, r, z0=0.0, tiers=4, n=7, cols=('pine', 'pine3', 'pine2'), trunk='log2', trunk_on=True,
                   ink=True, under=True, droop=0.22):
    """a conifer as stacked drooping bough skirts (not smooth cones): each tier is a star of n bough tips hanging
    below the notches between them, lit on top and shaded underneath, the underside drawn up into the tier (the
    dark hollow under the boughs); tiers overlap and each turns a little; a tapered trunk shows between them.
    About (4n) triangles a tier."""
    fc = shade(cols[1], cols[0], cols[2], up=0.5, down=-0.3)
    if trunk_on:
        K.cyl(x, y, z0 - 0.05, r * 0.11, r * 0.05, h * 0.8, trunk, seg=5, ink=ink, caps=False)
    base = z0 + min(h * 0.16, 1.3) - rnd.uniform(0.0, 0.12)
    span = h - (base - z0)
    a0 = rnd.uniform(0, 2 * math.pi)
    for t in range(tiers):
        f = t / tiers
        zb = base + span * f * 0.84
        rr = r * (1.0 - 0.7 * f) * rnd.uniform(0.94, 1.04)
        top = h + z0 if t == tiers - 1 else zb + span * (0.42 - 0.05 * t)
        ox, oy = rnd.uniform(-0.04, 0.04) * r, rnd.uniform(-0.04, 0.04) * r
        cx, cy = x + ox, y + oy
        aa = a0 + t * 0.9
        verts = [(cx, cy, top)]
        for i in range(2 * n):
            a = aa + i * math.pi / n + rnd.uniform(-0.08, 0.08)
            if i % 2 == 0:
                q = rr * rnd.uniform(0.92, 1.06)
                verts.append((cx + math.cos(a) * q, cy + math.sin(a) * q, zb - rr * droop * rnd.uniform(0.8, 1.2)))
            else:
                q = rr * 0.7
                verts.append((cx + math.cos(a) * q, cy + math.sin(a) * q, zb + rr * 0.06))
        m = len(verts)
        faces = [(0, 1 + i, 1 + (i + 1) % (2 * n)) for i in range(2 * n)]
        if under:
            verts.append((cx, cy, zb + (top - zb) * 0.22))
            faces += [(m, 1 + (i + 1) % (2 * n), 1 + i) for i in range(2 * n)]
        UD.solid(K, verts, faces, fc, ink=ink)


def wall_strip(K, x0, x1, yf, d, z0, z1, c, tilt=0.004, embed=0.003):
    """a horizontal trim strip on a -Y wall face at yf (d proud, embed into the wall), its top and bottom faces
    tilted a few mm toward the room: identical wall modules meeting at a corner then never share a horizontal
    plane where their strips overlap (a cross-piece z-fight), and the top reads as a weathered chamfer"""
    yb, yfr = yf + embed, yf - d
    K.hullp([(x, yb, z0) for x in (x0, x1)] + [(x, yb, z1) for x in (x0, x1)] +
            [(x, yfr, z0 + tilt) for x in (x0, x1)] + [(x, yfr, z1 - tilt) for x in (x0, x1)], c, ink=False)
