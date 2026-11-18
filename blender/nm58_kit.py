"""INKBOLT modelling helpers for maps 58-61 (kit-volcanoforge, kit-drydock, kit-uptown, kit-lighthouse), on top of
nm_kit.py (not an asset family: no fam_ prefix).

Railings with posts, foot plates and round rails; stair flights with stringers, nosings and one walkable box per step;
lattice girders; I-beams; windows with depth (reveals, a recessed pane, mullions, a sill and a head); valve wheels,
gauges, chains, rope coils, hazard bands, framed posters drawn in layers, awnings, potted topiary, lamp posts with
real lanterns. Same conventions as nm_kit.py: 1 cell = 1 m, origin at the cell / footprint centre on the floor,
Blender Z up, the front of a one-sided piece faces -Y; detail parts are ink=False, 3 mm proud and 3 mm embedded.
"""
import math

from mathutils import Vector

import nm_kit as N
from nm_kit import EMB


# ------------------------------------------------------------------ rails, stairs, steel
def railing(k, pts, h, post, rail, every=1.2, r=0.024, mid=True, z0=0.0, foot=True, ink=True, kick=None, pink=False):
    """a guard rail along the polyline pts [(x, y), ...] standing on z0: round posts at every corner and every
    `every` m, a top rail, a mid rail, square foot plates with two bolts, an optional kick plate (colour)"""
    posts = []
    for i in range(len(pts) - 1):
        a, b = Vector((*pts[i], 0)), Vector((*pts[i + 1], 0))
        L = (b - a).length
        n = max(1, int(round(L / every)))
        for j in range(n + (1 if i == len(pts) - 2 else 0)):
            p = a.lerp(b, j / n)
            posts.append((p.x, p.y))
    uniq = []
    for q in posts:
        if all(math.hypot(q[0] - u[0], q[1] - u[1]) > 0.05 for u in uniq):
            uniq.append(q)
    for (x, y) in uniq:
        pr = max(r * 1.25, 0.028)
        k.cylr(x, y, z0 - 2 * EMB, pr, h + 2 * EMB - r * 0.5, post, seg=6, ink=pink)
        if foot:
            k.cylr(x, y, z0 - 0.01, 0.055, 0.025, post, seg=6, ink=False)
    top = [(x, y, z0 + h) for (x, y) in pts]
    k.tube(top, r * 1.15, rail, seg=8, ink=ink)
    if mid:
        k.tube([(x, y, z0 + h * 0.52) for (x, y) in pts], r * 0.75, rail, seg=6, ink=False)
    if kick:
        for i in range(len(pts) - 1):
            (ax, ay), (bx, by) = pts[i], pts[i + 1]
            d = Vector((bx - ax, by - ay, 0))
            L = d.length
            ang = math.degrees(math.atan2(d.y, d.x))
            k.rbr((ax + bx) / 2, (ay + by) / 2, z0 + 0.06, L, 0.012, 0.12, kick, rot=(0, 0, ang), ch=0.003, ink=False)


def stairs(k, x0, x1, ys, ye, zt, n, tread, stringer, z0=0.0, wcol=True, nose=None, open_risers=False, sides=True):
    """a straight flight from the floor at y = ys up to y = ye (either direction) at height zt: n steps of equal rise
    (each tread a chamfered board with a nosing strip), a sloped stringer plate on both sides, a walkable box per
    step (solid to the floor, the rise <= 0.35 m keeps robots climbing)"""
    s = 1 if ye > ys else -1
    run = abs(ye - ys) / n
    rise = (zt - z0) / n
    for i in range(n):
        ya, yb = sorted((ys + s * i * run, ys + s * (i + 1) * run))
        zt_i = z0 + (i + 1) * rise
        zb = zt_i - (0.06 if open_risers else rise)
        k.rb(x0 + 0.04, x1 - 0.04, ya, yb, max(z0, zb), zt_i, tread, ch=0.012)
        if nose:
            yn = ya if s > 0 else yb
            k.rb(x0 + 0.06, x1 - 0.06, yn - 0.012, yn + 0.012, zt_i - 0.03, zt_i + 0.004, nose, ch=0.003, seg=1, ink=False)
        if wcol:
            k.wcol(x0, x1, ya, yb, z0, zt_i)
    if sides:
        for x in (x0 - 0.02, x1 - 0.02):
            _stringer(k, x, x + 0.04, ys, ye, z0, zt, rise, run, s, stringer)


def _stringer(k, xa, xb, ys, ye, z0, zt, rise, run, s, c):
    """a sloped steel / timber stringer plate under the step ends (a parallelogram in the YZ plane, extruded in X)"""
    p = [(ys, z0), (ys + s * run, z0), (ye, zt - rise), (ye, zt + 0.06), (ye - s * run * 0.3, zt + 0.06), (ys, z0 + rise + 0.06)]
    k.prism([(y, z) for y, z in p], xa, xb, c)


def truss(k, a, b, h, chord, web, n=None, r=0.05, rw=0.03, ink=True, deep=0.0):
    """a Warren lattice girder from a to b (both at the bottom chord), h high, in the vertical plane through a, b;
    deep > 0 builds two such planes deep apart (a box girder) tied by cross struts"""
    a, b = Vector(a), Vector(b)
    L = (b - a).length
    n = n or max(2, int(L / max(0.6, h * 1.1)))
    d = (b - a) / L
    side = Vector((-d.y, d.x, 0.0)).normalized() if abs(d.z) < 0.9 else Vector((1, 0, 0))
    up = Vector((0, 0, h))
    planes = [Vector((0, 0, 0))] if deep <= 0 else [side * (-deep / 2), side * (deep / 2)]
    for off in planes:
        A, B = a + off, b + off
        k.tube([tuple(A), tuple(B)], r, chord, seg=6, ink=ink)
        k.tube([tuple(A + up), tuple(B + up)], r, chord, seg=6, ink=ink)
        for i in range(n):
            p0 = A + (B - A) * (i / n)
            p1 = A + (B - A) * ((i + 0.5) / n) + up
            p2 = A + (B - A) * ((i + 1) / n)
            k.tube([tuple(p0), tuple(p1)], rw, web, seg=4, ink=False)
            k.tube([tuple(p1), tuple(p2)], rw, web, seg=4, ink=False)
    if deep > 0:
        for i in range(n + 1):
            p = a + (b - a) * (i / n)
            for z in (0.0, h):
                k.tube([tuple(p + planes[0] + Vector((0, 0, z))), tuple(p + planes[1] + Vector((0, 0, z)))], rw, web, seg=4, ink=False)


def ibeam(k, x0, x1, y, z, w, h, c, tf=None, ink=True, axis='x'):
    """a rolled-steel I-beam along X (axis 'x') or standing up (axis 'z': x0..x1 is then z0..z1 at (y, z) = (x, y));
    flanges w wide, h deep"""
    tf = tf or max(0.012, h * 0.1)
    tw = max(0.01, w * 0.12)
    prof = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, -h / 2 + tf), (tw / 2, -h / 2 + tf), (tw / 2, h / 2 - tf), (w / 2, h / 2 - tf),
            (w / 2, h / 2), (-w / 2, h / 2), (-w / 2, h / 2 - tf), (-tw / 2, h / 2 - tf), (-tw / 2, -h / 2 + tf), (-w / 2, -h / 2 + tf)]
    if axis == 'x':
        k.prism([(y + p, z + q) for p, q in prof], x0, x1, c, ink=ink)
    else:   # vertical: profile in the XY plane, extruded up Z
        k.plate([(y + p, z + q) for p, q in prof], x0, x1, c, ink=ink)


def window(k, x0, x1, z0, z1, yf, frame, glass, sill, depth=0.12, mull=1, tran=0, head=None, reveal=None, t=0.05, face=-1):
    """a window set in a -Y facing wall face at yf: the reveal (four jamb boards going back `depth`), the pane at the
    back, a frame with `mull` vertical mullions and `tran` transoms, a projecting sill below and a head moulding over
    (colour `head`, or none)"""
    s = -1 if face < 0 else 1
    yb = yf - s * depth          # the pane plane (behind the face)
    rv = reveal or frame
    ya, yb2 = sorted((yf + s * EMB, yb))
    k.rb(x0 - 0.02, x0 + 0.02, ya, yb2, z0 + 0.02, z1 - 0.02, rv, ch=0.004, seg=1, ink=False)
    k.rb(x1 - 0.02, x1 + 0.02, ya, yb2, z0 + 0.02, z1 - 0.02, rv, ch=0.004, seg=1, ink=False)
    k.rb(x0 + 0.02, x1 - 0.02, ya, yb2, z1 - 0.02, z1 + 0.02, rv, ch=0.004, seg=1, ink=False)
    k.rb(x0 + 0.02, x1 - 0.02, ya, yb2, z0 - 0.02, z0 + 0.02, rv, ch=0.004, seg=1, ink=False)
    k.rb(x0, x1, *sorted((yb, yb - s * 0.02)), z0, z1, glass, ch=0.003, seg=1, ink=False)
    yfr = yb + s * 0.008
    N.frame_bars(k, x0 + t, x1 - t, z0 + t, z1 - t, yfr, t, 0.035, frame, face=face)
    for i in range(1, mull + 1):
        x = x0 + (x1 - x0) * i / (mull + 1)
        k.rb(x - t * 0.4, x + t * 0.4, *sorted((yfr - s * EMB, yfr + s * 0.03)), z0 + t, z1 - t, frame, ch=0.004, seg=1, ink=False)
    for i in range(1, tran + 1):
        z = z0 + (z1 - z0) * i / (tran + 1)
        k.rb(x0 + t, x1 - t, *sorted((yfr - s * EMB, yfr + s * 0.028)), z - t * 0.4, z + t * 0.4, frame, ch=0.004, seg=1, ink=False)
    if sill:
        k.rb(x0 - 0.06, x1 + 0.06, *sorted((yf - s * 0.02, yf + s * 0.07)), z0 - 0.07, z0 - 0.01, sill, ch=0.012, seg=1, ink=False)
    if head:
        k.rb(x0 - 0.05, x1 + 0.05, *sorted((yf - s * EMB, yf + s * 0.05)), z1 + 0.01, z1 + 0.09, head, ch=0.012, seg=1, ink=False)


# ------------------------------------------------------------------ small mechanical things
def ring(k, x, y, z, R, r, c, seg=16, tseg=6, rot=(0, 0, 0), ink=False):
    """a torus (a wheel rim, a hose coil turn, a lifebuoy) lying in the XY plane, turned by rot"""
    prof = [(R + math.cos(t / tseg * 2 * math.pi) * r, math.sin(t / tseg * 2 * math.pi) * r) for t in range(tseg + 1)]
    k.lathe(prof, c, seg=seg, x=x, y=y, z=z, rot=rot, ink=ink, caps=False)


def valve_wheel(k, x, y, z, R, c, hub=None, face='y-', spokes=4):
    """a hand wheel on its spindle: a round rim, `spokes` spokes, a hub; facing -Y (face 'y-'), +Z ('up') or +X"""
    rot = {'y-': (90, 0, 0), 'y+': (-90, 0, 0), 'up': (0, 0, 0), 'x+': (0, 90, 0), 'x-': (0, -90, 0)}[face]
    ring(k, x, y, z, R, R * 0.09, c, seg=14, tseg=5, rot=rot, ink=True)
    k.push(x, y, 0, z=z)
    old = k.m.parent
    from ib_lib import mat_trs
    k.m.parent = old @ mat_trs((0, 0, 0), rot)
    for i in range(spokes):
        a = i / spokes * 2 * math.pi + 0.4
        k.tube([(0, 0, 0), (math.cos(a) * R * 0.95, math.sin(a) * R * 0.95, 0)], R * 0.05, c, seg=4, ink=False)
    k.cylr(0, 0, -R * 0.12, R * 0.16, R * 0.24, hub or c, seg=8, ch=R * 0.03, ink=False)
    k.m.parent = old
    k.pop()


def gauge(k, x, z, yf, r, rim, face_c, needle, face=-1):
    """a pressure gauge on a -Y facing plane: a bezel ring, the dial, tick marks and a needle (layered 3 mm apart)"""
    s = -1 if face < 0 else 1
    k.push(x, yf, 0 if face < 0 else 180, z=z)
    k.cylr(0, EMB, 0, r, 0.03 + EMB, rim, seg=14, rot=(90, 0, 0), ch=0.006, ink=False)
    k.cylr(0, -0.032, 0, r * 0.82, 0.006, face_c, seg=14, rot=(90, 0, 0), ink=False)
    ticks = []
    for i in range(7):
        a = math.radians(210 - i * 40)
        c, sn = math.cos(a), math.sin(a)
        ticks.append([(c * r * 0.62 - sn * 0.004, -0.041, sn * r * 0.62 + c * 0.004), (c * r * 0.62 + sn * 0.004, -0.041, sn * r * 0.62 - c * 0.004),
                      (c * r * 0.76 + sn * 0.004, -0.041, sn * r * 0.76 - c * 0.004), (c * r * 0.76 - sn * 0.004, -0.041, sn * r * 0.76 + c * 0.004)])
    k.polys(ticks, 'ink', (0, -1, 0))
    a = math.radians(70)
    k.poly([(-0.006, -0.044, -0.006), (0.006, -0.044, -0.006), (math.cos(a) * r * 0.7, -0.044, math.sin(a) * r * 0.7)], needle, (0, -1, 0))
    k.pop()
    del s


def chain(k, a, b, r, c, sag=0.0, link=None):
    """a chain of oval links (alternately turned 90 degrees) from a to b"""
    a, b = Vector(a), Vector(b)
    L = (b - a).length
    link = link or r * 7
    n = max(2, int(L / link))
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        p0, p1 = a.lerp(b, t0), a.lerp(b, t1)
        p0.z -= sag * 4 * t0 * (1 - t0)
        p1.z -= sag * 4 * t1 * (1 - t1)
        d = p1 - p0
        mid = (p0 + p1) / 2
        az = math.degrees(math.atan2(d.y, d.x))
        tilt = math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))
        k.push(mid.x, mid.y, az, z=mid.z)
        ring(k, 0, 0, 0, d.length * 0.42, r, c, seg=8, tseg=4, rot=(90 if i % 2 else 0, -tilt, 0), ink=False)
        k.pop()


def coil(k, x, y, z, R, r, c, turns=4, dz=None):
    """a coiled rope / hose lying on the floor: `turns` stacked rings, each a little smaller"""
    dz = dz or r * 1.7
    for i in range(turns):
        ring(k, x, y, z + r + i * dz, R * (1 - 0.06 * i), r, c, seg=14, tseg=5, ink=i == 0)


def hazard(k, x0, x1, z0, z1, yf, ca, cb, n=None, face=-1):
    """a hazard-striped band on a -Y facing plane: a base strip and slanted stripes as thin slabs (never cards)"""
    s = -1 if face < 0 else 1
    N.panel(k, x0, x1, z0, z1, yf, ca, t=0.005, face=face)
    h = z1 - z0
    w = h
    n = n or max(2, int((x1 - x0) / w))
    step = (x1 - x0) / n
    for i in range(0, n, 2):
        xa = x0 + i * step
        pts = [(max(x0, xa), z0), (min(x1, xa + step), z0), (min(x1, xa + step + h * 0.5), z1), (max(x0, xa + h * 0.5), z1)]
        if pts[1][0] - pts[0][0] > 0.01 and pts[2][0] - pts[3][0] > 0.01:
            N.slab_poly(k, pts, yf + s * 0.005, cb, t=0.004, face=face)


def poster(k, x0, x1, z0, z1, yf, frame, bg, parts, face=-1, d=0.025, t=0.04, title=None, title_c='ink', title_bg=None, font='display'):
    """a framed illustration: a chamfered frame with depth, a background board, then `parts` drawn in layers (an
    ink outline under every shape, each fill on its own step, highlights and shadows on top: nm_kit.drawing); parts
    are given in 0..1 units of the inner picture and scaled in; an optional title band with lettering under it"""
    s = -1 if face < 0 else 1
    N.frame_bars(k, x0, x1, z0, z1, yf, t, d, frame, face=face)
    k.rb(x0 - 0.004, x1 + 0.004, *sorted((yf - s * EMB, yf + s * 0.006)), z0 - 0.004, z1 + 0.004, bg, ch=0.002, seg=1, ink=False)
    y = yf + s * 0.009
    zt = z0
    if title:
        th = (z1 - z0) * 0.2
        k.rb(x0 + 0.01, x1 - 0.01, *sorted((y - s * 0.004, y + s * 0.002)), z0 + 0.01, z0 + th, title_bg or frame, ch=0.002, seg=1, ink=False)
        k.text(title, th * 0.62, (x0 + x1) / 2, y + s * 0.005, z0 + th * 0.2, title_c, face='y-' if s < 0 else 'y+', font=font, maxw=(x1 - x0) * 0.86)
        zt = z0 + th
    W, H = x1 - x0, z1 - zt

    def sc(pts):
        return [(x0 + px * W, zt + pz * H) for px, pz in pts]
    out = []
    for p in parts:
        q = dict(p)
        if 'pts' in q:
            q['pts'] = sc(q['pts'])
        else:
            q['polys'] = [sc(pp) for pp in q['polys']]
        q['out'] = p.get('out', 0.012)
        out.append(q)
    drawing(k, out, y + s * 0.009, face=face)


def drawing(k, parts, yf, ink='ink', face=-1, out=0.012):
    """nm_kit.drawing with the shadows one 3 mm step behind the highlights (round parts: their highlight and shadow
    overlap, so they must not share a plane): an ink layer under everything, the fills in order, every shadow, then
    every highlight on top. parts as nm_kit.drawing."""
    s = -1 if face < 0 else 1
    nrm = (0, s, 0)
    inks = []
    for p in parts:
        if p.get('ink', True) is False:
            continue
        o = p.get('out', out)
        for pts in ([p['pts']] if 'pts' in p else p['polys']):
            cx, cz = N._ctr(pts)
            rad = max(math.hypot(x - cx, z - cz) for x, z in pts) or 1.0
            inks.append([(x, yf, z) for x, z in N._scale(pts, cx, cz, (rad + o) / rad)])
    if inks and ink:
        k.polys(inks, ink, nrm)
    n = len(parts)
    for i, p in enumerate(parts):
        y = yf + s * 0.003 * (i + 1)
        k.polys([[(x, y, z) for x, z in pts] for pts in ([p['pts']] if 'pts' in p else p['polys'])], p['c'], nrm)
    for key, base, f, dx, dz in (('sh', n + 1, 0.5, 0.24, -0.26), ('hi', 2 * n + 2, 0.42, -0.22, 0.24)):
        for i, p in enumerate(parts):
            if 'pts' not in p or not p.get(key):
                continue
            y = yf + s * 0.003 * (base + i)
            cx, cz = N._ctr(p['pts'])
            rad = max(math.hypot(x - cx, z - cz) for x, z in p['pts']) or 1.0
            k.polys([[(x, y, z) for x, z in N._scale(p['pts'], cx, cz, f, rad * dx, rad * dz)]], p[key], nrm)
    return yf + s * 0.003 * (3 * n + 3)


def crag(k, rnd, c, rx, ry, h, cols, ink=True, rings=4, n=11):
    """a big faceted rock: `rings` jittered rings of n points from the foot to a cracked top, a few points pushed out
    as knobs; lit by facet (cols = top, side, under)"""
    pts = []
    a0 = rnd.uniform(0, 2 * math.pi)
    for j in range(rings):
        t = j / (rings - 1)
        rr = 1.0 - 0.45 * t ** 1.6
        for i in range(n):
            a = a0 + (i + 0.5 * (j % 2)) / n * 2 * math.pi + rnd.uniform(-0.12, 0.12)
            q = rr * rnd.uniform(0.84, 1.06)
            pts.append((c[0] + math.cos(a) * rx * q, c[1] + math.sin(a) * ry * q, c[2] + h * t * rnd.uniform(0.92, 1.0)))
    for i in range(5):
        a = rnd.uniform(0, 2 * math.pi)
        pts.append((c[0] + math.cos(a) * rx * 0.35, c[1] + math.sin(a) * ry * 0.35, c[2] + h * rnd.uniform(1.0, 1.08)))

    def fc(f):
        nz = f.normal.z
        return cols[0] if nz > 0.55 else (cols[2] if nz < -0.3 else cols[1])
    return k.hull(pts, fc, ink=ink)


def circ(cx, cz, r, n=12, sx=1.0, sz=1.0, a0=0.0, bump=0.0, nb=0):
    return N.circle(cx, cz, r, n=n, sx=sx, sz=sz, a0=a0, bump=bump, nb=nb)


def awning(k, x0, x1, yf, z, depth, drop, ca, cb, stripes=6, valance=True, arms='steel'):
    """a striped fabric awning out from a -Y facing wall at yf: a sloped canopy of alternate stripes (each a thin
    slab), a scalloped valance and two folding arms"""
    n = stripes
    w = (x1 - x0) / n
    for i in range(n):
        xa, xb = x0 + i * w, x0 + (i + 1) * w
        c = ca if i % 2 == 0 else cb
        k.prism([(yf + EMB, z + 0.02), (yf - depth, z - drop + 0.02), (yf - depth, z - drop - 0.012), (yf + EMB, z - 0.012)], xa, xb, c,
                ink=(i == 0))
        if valance:
            pts = [(xa, z - drop), (xb, z - drop)]
            for j in range(4, -1, -1):
                xx = xa + (xb - xa) * j / 4
                pts.append((xx, z - drop - 0.16 - (0.05 if j % 2 else 0.0)))
            N.slab_poly(k, [(px, pz) for px, pz in pts[:2]] + pts[2:][::-1][::-1], yf - depth - 0.004, c, t=0.006)
    for x in (x0 + 0.15, x1 - 0.15):
        k.tube([(x, yf + EMB, z - drop * 1.6), (x, yf - depth * 0.96, z - drop + 0.0)], 0.014, arms, seg=6, ink=False)
    k.tube([(x0 + 0.01, yf - depth, z - drop - 0.005), (x1 - 0.01, yf - depth, z - drop - 0.005)], 0.018, arms, seg=6, ink=False)


def lantern_post(k, x, y, h, post, glass, cap, arms=1, base=None):
    """a cast-iron lamp post: a fluted base, a tapering shaft with collars, a crook / cross arm and lanterns with their
    glass, cap and finial (the glass is plain glass: nothing glows in the day)"""
    base = base or post
    k.lathe([(0.0, 0.0), (0.2, 0.0), (0.2, 0.08), (0.16, 0.12), (0.15, 0.5), (0.1, 0.58), (0.09, 0.62), (0.0, 0.62)], base, seg=12, x=x, y=y, rib=(12, 0.06))
    k.lathe([(0.075, 0.6), (0.06, h * 0.6), (0.045, h - 0.25), (0.0, h - 0.25)], post, seg=10, x=x, y=y)
    for z in (0.95, h * 0.62):
        k.lathe([(0.075, z - 0.03), (0.095, z), (0.075, z + 0.03)], post, seg=10, x=x, y=y, ink=False, caps=False)
    offs = [(0, 0)] if arms == 1 else [(-0.45, 0), (0.45, 0)]
    for (dx, dy) in offs:
        if arms > 1:
            k.tube([(x, y, h - 0.35), (x + dx * 0.5, y, h - 0.2), (x + dx, y, h - 0.3)], 0.022, post, seg=6)
        lx = x + dx
        zl = h - 0.3 - (0.0 if arms == 1 else 0.38)
        if arms == 1:
            zl = h - 0.25
        k.lathe([(0.04, 0.0), (0.09, 0.03), (0.12, 0.08), (0.0, 0.08)], cap, seg=8, x=lx, y=y, z=zl, ink=False)
        k.lathe([(0.08, 0.08), (0.14, 0.26), (0.13, 0.4), (0.0, 0.4)], glass, seg=8, x=lx, y=y, z=zl, ink=True)
        k.lathe([(0.16, 0.4), (0.19, 0.44), (0.1, 0.55), (0.03, 0.6), (0.0, 0.66)], cap, seg=8, x=lx, y=y, z=zl)
        for i in range(4):
            a = i / 4 * 2 * math.pi + math.pi / 4
            k.tube([(lx + math.cos(a) * 0.1, y + math.sin(a) * 0.1, zl + 0.08), (lx + math.cos(a) * 0.15, y + math.sin(a) * 0.15, zl + 0.4)], 0.008, cap,
                   seg=4, ink=False)


def bollard(k, x, y, c, cap, h=0.9, r=0.11, z=0.0, seg=12):
    """a cast bollard: a domed cap, a collar and a flared foot"""
    k.lathe([(0.0, 0.0), (r * 1.3, 0.0), (r * 1.25, 0.06), (r, 0.12), (r * 0.92, h - 0.2), (r * 1.08, h - 0.16), (r * 1.08, h - 0.1), (r * 0.95, h - 0.08),
             (r * 0.7, h - 0.02), (0.0, h)], lambda i: cap if i >= 4 else c, seg=seg, x=x, y=y, z=z)


def window_proud(k, x0, x1, z0, z1, yf, frame, glass, sill=None, mull=0, face=-1, t=0.045):
    """a window on a solid wall face at yf: the pane standing 6 mm proud, a frame with depth round it, mullions, a sill
    under it (for boxes that cannot take an opening: a cabin, a crane house, a tug's wheelhouse)"""
    s = -1 if face < 0 else 1
    k.rb(x0, x1, *sorted((yf - s * EMB, yf + s * 0.006)), z0, z1, glass, ch=0.002, seg=1, ink=False)
    N.frame_bars(k, x0, x1, z0, z1, yf, t, 0.035, frame, face=face)
    for i in range(1, mull + 1):
        xx = x0 + (x1 - x0) * i / (mull + 1)
        k.rb(xx - t * 0.4, xx + t * 0.4, *sorted((yf + s * 0.004, yf + s * 0.028)), z0, z1, frame, ch=0.004, seg=1, ink=False)
    if sill:
        k.rb(x0 - t - 0.04, x1 + t + 0.04, *sorted((yf - s * EMB, yf + s * 0.08)), z0 - t - 0.06, z0 - t, sill, ch=0.01, seg=1, ink=False)


def topiary_pot(k, rnd, x, y, r, h, pot, rim, leaf, kind=0):
    """a square planter box with a rim and feet holding a clipped shrub (kind 0 a ball of lobes, 1 a cone of three
    stacked lobed tiers, 2 a lollipop standard with a real stem and a lobed crown)"""
    k.rb(x - r, x + r, y - r, y + r, 0.08, h, pot, ch=0.03)
    k.rb(x - r - 0.04, x + r + 0.04, y - r - 0.04, y + r + 0.04, h - 0.06, h + 0.02, rim, ch=0.015)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.rb(x + sx * (r - 0.1) - 0.06, x + sx * (r - 0.1) + 0.06, y + sy * (r - 0.1) - 0.06, y + sy * (r - 0.1) + 0.06, 0.0, 0.1, rim, ch=0.01,
                 ink=False)
    k.rb(x - r + 0.03, x + r - 0.03, y - r + 0.03, y + r - 0.03, h - 0.02, h + 0.006, 'soil' if 'soil' in k.pal.names else rim, ch=0.004, seg=1,
         ink=False)
    import upgrade_shapes_e as UE
    fc = UE.leafcol(*leaf)
    if kind == 0:
        UE.topiary(k, rnd, (x, y, h + r * 0.95), r * 0.95, fc, n=7)
    elif kind == 1:
        for i, (zz, rr) in enumerate(((0.55, 0.95), (1.15, 0.72), (1.65, 0.48))):
            UE.clump(k, rnd, (x, y, h + zz * r * 1.6), rr * r * 1.05, fc, lobes=4, n=10, flat=0.62, ink=True)
    else:
        k.tube([(x, y, h), (x + 0.02, y, h + r * 2.2)], 0.035, 'trunk' if 'trunk' in k.pal.names else rim, seg=8)
        UE.topiary(k, rnd, (x, y, h + r * 2.6), r * 0.85, fc, n=7)


# ------------------------------------------------------------------ build debugging (NM_ZDBG=1): name the colours and
# boxes of every z-fighting pair (the strict check itself still runs in ib_lib)
def _zdbg_install():
    import os
    if not os.environ.get('NM_ZDBG'):
        return
    import ib_lib
    import kit_base
    orig = ib_lib.check_zfight

    def dbg(name, bm, shape_layer):
        bm.normal_update()
        pal = ib_lib.PALETTES[ib_lib.CURRENT_FAMILY[0]]
        by = {}
        for f in bm.faces:
            if f.calc_area() < 1e-8:
                continue
            n = f.normal
            by.setdefault((round(n.x, 2), round(n.y, 2), round(n.z, 2)), []).append((n.dot(f.verts[0].co), f))
        out = 0
        for key, lst in by.items():
            lst.sort(key=lambda t: t[0])
            for i in range(len(lst)):
                for j in range(i + 1, len(lst)):
                    if lst[j][0] - lst[i][0] > ib_lib.ZFIGHT_TOL:
                        break
                    a, b = lst[i][1], lst[j][1]
                    if a[shape_layer] == b[shape_layer]:
                        continue
                    ba = [min(v.co[q] for v in a.verts) for q in range(3)] + [max(v.co[q] for v in a.verts) for q in range(3)]
                    bb = [min(v.co[q] for v in b.verts) for q in range(3)] + [max(v.co[q] for v in b.verts) for q in range(3)]
                    if all(ba[q] < bb[q + 3] - 1e-4 and bb[q] < ba[q + 3] - 1e-4 for q in range(3) if abs(key[q]) < 0.5) and out < 6:
                        out += 1
                        print('ZDBG %s %s %s/%s %s | %s' % (name, key, pal[a.material_index][0], pal[b.material_index][0],
                                                            ' '.join('%.3f' % v for v in ba), ' '.join('%.3f' % v for v in bb)))
        return orig(name, bm, shape_layer)
    kit_base.check_zfight = dbg
    ib_lib.check_zfight = dbg


_zdbg_install()
