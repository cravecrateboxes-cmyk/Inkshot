"""INKBOLT modelling helpers for maps 62-65 (kit-skiresort, kit-undersea, kit-windfarm, kit-nuclearplant), on top of
nm_kit.py / nm58_kit.py (not an asset family: no fam_ prefix).

Conifers with snow loads on every spray (never cones), grass tussocks drawn as fans of blades, post-and-wire fences
with real round posts, struts and staples, pillowed snow caps and wind drifts, corrugated and standing-seam sheeting,
flanged pipe runs on stand-offs, illustrated signs (trefoil, piste markers, arrows), the natural edge-bank set (one
call builds every Rim_<a><b> and Rim_Corner<L> of a kit), and far silhouettes (peaks with snow on their ribs,
forested ridges, low hills). Same conventions as nm_kit.py: 1 cell = 1 m, origin at the cell / footprint centre on the
floor, Blender Z up, the front of a one-sided piece faces -Y; detail parts are ink=False, 3 mm proud and 3 mm
embedded.
"""
import math
import random

from mathutils import Vector

import nm_kit as N
import upgrade_shapes_e as UE
from nm_kit import EMB


# ------------------------------------------------------------------ trees and plants
def spruce(k, rnd, x, y, z0, h, r, cols=('pineL', 'pine', 'pineD'), snow=None, tiers=None, sprays=6, bark='bark', ink=True, droop=1.0):
    """a spruce / fir: a tapered trunk showing under the lowest whorl, a dark core spire, `tiers` whorls of drooping
    branch sprays (faceted wedges with upturned tips, lengths and droop varied, each whorl twisted against the last),
    and, with snow = (top, shade), a pillow of snow lying along the upper side of every spray (thicker low down)"""
    tiers = tiers or max(4, int(h / 1.35))
    k.tube([(x, y, z0 - 0.05), (x, y, z0 + h * 0.5)], max(0.05, r * 0.09), bark, seg=7, ink=ink, r1=max(0.03, r * 0.05))
    k.hullp([(x + math.cos(i / 6 * 6.283) * r * 0.22, y + math.sin(i / 6 * 6.283) * r * 0.22, z0 + h * 0.12) for i in range(6)] +
            [(x, y, z0 + h * 0.98)], cols[2], ink=False)
    tw = rnd.uniform(0, 2 * math.pi)
    for t in range(tiers):
        f = t / max(1, tiers - 1)
        zb = z0 + h * 0.14 + h * 0.76 * f
        rr = r * (1.0 - 0.8 * f) * rnd.uniform(0.9, 1.08)
        n = max(3, sprays - (1 if f > 0.45 else 0) - (1 if f > 0.75 else 0))
        tw += math.pi / n * rnd.uniform(0.7, 1.3)
        col = cols[(t + 1) % len(cols)]
        for i in range(n):
            a = tw + (i + rnd.uniform(-0.2, 0.2)) / n * 2 * math.pi
            L = rr * rnd.uniform(1.0, 1.22)
            dr = L * rnd.uniform(0.28, 0.44) * droop
            half = math.pi / n * rnd.uniform(0.75, 0.95)
            ca, sa = math.cos(a), math.sin(a)
            th = h * 0.075 * (1.0 - 0.4 * f)
            P = [(x + ca * 0.05, y + sa * 0.05, zb + th), (x + ca * 0.05, y + sa * 0.05, zb - 0.03),
                 (x + math.cos(a - half) * L * 0.55, y + math.sin(a - half) * L * 0.55, zb - dr * 0.45),
                 (x + math.cos(a + half) * L * 0.55, y + math.sin(a + half) * L * 0.55, zb - dr * 0.45),
                 (x + ca * L * 0.5, y + sa * L * 0.5, zb - dr * 0.2 + th * 0.55),
                 (x + ca * L, y + sa * L, zb - dr), (x + ca * L * 1.03, y + sa * L * 1.03, zb - dr * 0.76)]
            k.hullp(P, UE.leafcol(cols[0], col, cols[2]), ink=ink)
            if snow and (f < 0.7 or rnd.random() < 0.3):
                st = (0.07 + 0.06 * (1 - f)) * min(1.0, r / 1.2 + 0.3)
                q = [(x + ca * 0.12, y + sa * 0.12, zb + th + 0.015),
                     (x + math.cos(a - half * 0.45) * L * 0.5, y + math.sin(a - half * 0.45) * L * 0.5, zb - dr * 0.2 + th * 0.55 + 0.02),
                     (x + math.cos(a + half * 0.45) * L * 0.5, y + math.sin(a + half * 0.45) * L * 0.5, zb - dr * 0.2 + th * 0.55 + 0.02),
                     (x + ca * L * 0.9, y + sa * L * 0.9, zb - dr * 0.82 + 0.02)]
                top = [(x + ca * L * 0.45, y + sa * L * 0.45, zb - dr * 0.2 + th * 0.55 + 0.02 + st)]
                k.hullp(q + top, lambda fc, s=snow: s[0] if fc.normal.z > 0.35 else s[1], ink=False)
    k.hullp([(x + math.cos(i * 2.1) * r * 0.1, y + math.sin(i * 2.1) * r * 0.1, z0 + h * 0.88) for i in range(3)] +
            [(x + rnd.uniform(-0.04, 0.04), y, z0 + h * 1.05)], cols[1], ink=ink)
    if snow:
        k.hullp([(x + math.cos(i * 2.1) * r * 0.08, y + math.sin(i * 2.1) * r * 0.08, z0 + h * 0.9) for i in range(3)] +
                [(x, y, z0 + h * 0.99)], snow[0], ink=False)


def snow_pillow(k, rnd, pts, z, t, cols=('snow', 'snowB'), over=0.04, droop=0.03):
    """a pillowed layer of snow lying on a flat top outlined by the convex polygon pts [(x, y), ...] at height z: its
    rim bulges `over` past the edge and droops, its top swells t in the middle (one faceted hull)"""
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    P = []
    for (px, py) in pts:
        dx, dy = px - cx, py - cy
        L = math.hypot(dx, dy) or 1.0
        P.append((px + dx / L * over, py + dy / L * over, z - droop))
        P.append((px + dx / L * over * 0.6, py + dy / L * over * 0.6, z + t * 0.45 * rnd.uniform(0.8, 1.1)))
        P.append((cx + dx * 0.55, cy + dy * 0.55, z + t * rnd.uniform(0.9, 1.05)))
    k.hullp(P, lambda f: cols[0] if f.normal.z > 0.3 else cols[1], ink=False)


def snow_box(k, rnd, x0, x1, y0, y1, z, t, cols=('snow', 'snowB'), over=0.04, droop=0.03, n=3):
    """a pillowed snow cap on a rectangle (more points along the long sides so it sags between them)"""
    pts = []
    for i in range(n + 1):
        pts.append((x0 + (x1 - x0) * i / n, y0))
    for i in range(1, n):
        pts.append((x1 - (x1 - x0) * i / n, y1))
    pts.insert(n + 1, (x1, y1))
    pts.append((x0, y1))
    snow_pillow(k, rnd, pts, z, t, cols, over, droop)


def drift(k, rnd, cx, cy, rx, ry, h, cols=('snow', 'snowB', 'snowD'), crest=0.35, z=0.0):
    """a wind-sculpted snow drift: a long low mound whose windward (-Y) side slopes gently and whose lee side breaks
    off steeply under a sharp crest (a small cornice), rippled along its length"""
    P = []
    n = 9
    for i in range(n):
        u = -1 + 2 * i / (n - 1)
        xx = cx + u * rx
        w = math.sqrt(max(0.0, 1 - u * u * 0.92))
        hh = h * (0.25 + 0.75 * w) * rnd.uniform(0.85, 1.1)
        P.append((xx, cy - ry * w * rnd.uniform(0.9, 1.05), z))
        P.append((xx, cy + ry * w * 0.55, z))
        P.append((xx, cy - ry * w * 0.35, z + hh * 0.55))
        P.append((xx, cy + ry * crest * w, z + hh))
        P.append((xx, cy + ry * (crest + 0.12) * w, z + hh * 0.86))
    k.hullp(P, lambda f: cols[0] if f.normal.z > 0.55 else (cols[2] if f.normal.y > 0.45 else cols[1]), ink=False)


def tussock(k, rnd, x, y, z, r, h, cols=('grassL', 'grass', 'grassD'), n=11, lean=0.0, ink=False):
    """a moor-grass tussock: a domed base of dead thatch and a fan of narrow blades arching out of it (each blade a thin
    bent wedge in its own shade), so it reads as a clump of grass, not a ball"""
    UE.blob(k, rnd, (x, y, z + h * 0.12), r * 0.62, UE.leafcol(cols[2], cols[2], cols[2]), n=9, squash=(1.0, 1.0, 0.45), jag=0.25, ink=False)
    for i in range(n):
        a = i / n * 2 * math.pi + rnd.uniform(-0.25, 0.25)
        L = r * rnd.uniform(0.8, 1.35)
        hh = h * rnd.uniform(0.7, 1.15)
        ca, sa = math.cos(a), math.sin(a)
        px, py = -sa * 0.025, ca * 0.025
        b0 = (x + ca * r * 0.18, y + sa * r * 0.18, z + h * 0.12)
        mid = (x + ca * L * 0.45 + lean, y + sa * L * 0.45, z + hh * 0.85)
        tip = (x + ca * L + lean * 1.5, y + sa * L, z + hh * rnd.uniform(0.35, 0.7))
        c = cols[i % len(cols)]
        k.hullp([(b0[0] + px, b0[1] + py, b0[2]), (b0[0] - px, b0[1] - py, b0[2]), (mid[0] + px * 0.7, mid[1] + py * 0.7, mid[2]),
                 (mid[0] - px * 0.7, mid[1] - py * 0.7, mid[2]), (mid[0], mid[1], mid[2] + 0.02), tip], c, ink=ink)


def blades(k, rnd, x, y, z, r, h, cols, n=7, ink=False):
    """a sparse sprig of grass blades (no base): thin arching wedges"""
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        L = r * rnd.uniform(0.5, 1.0)
        hh = h * rnd.uniform(0.6, 1.1)
        ca, sa = math.cos(a), math.sin(a)
        px, py = -sa * 0.018, ca * 0.018
        mid = (x + ca * L * 0.4, y + sa * L * 0.4, z + hh)
        tip = (x + ca * L, y + sa * L, z + hh * 0.55)
        k.hullp([(x + px, y + py, z - 0.01), (x - px, y - py, z - 0.01), (mid[0] + px * 0.6, mid[1] + py * 0.6, mid[2]), (mid[0] - px * 0.6, mid[1] - py * 0.6, mid[2]),
                 tip], cols[i % len(cols)], ink=ink)


# ------------------------------------------------------------------ fences and posts
def round_post(k, x, y, z0, h, r, c, top='cut', ink=True, lean=(0.0, 0.0)):
    """a peeled round timber post with a chamfered or weathered top (and a sunk foot)"""
    k.lathe([(r * 0.96, -0.06), (r, 0.02), (r * 0.99, h * 0.5), (r * 0.97, h - 0.03), (r * 0.82, h)] + ([(r * 0.3, h + 0.01)] if top == 'cut' else []),
            c, seg=8, x=x, y=y, z=z0, ink=ink)


def wire_fence(k, x0, x1, y, h, post, wire, every=2.5, strainer=None, rnd=None, z0=0.0, wires=(0.35, 0.65, 0.95), mesh=None, staple=None):
    """a post-and-wire field fence along x from x0 to x1 at y: round posts every `every` m (alternate heights), a
    stouter strainer post with a diagonal strut at each end, the wires stapled to every post, an optional run of
    sheep netting along the bottom (a grid of thin wires)"""
    rnd = rnd or random.Random(int(x0 * 7 + x1 * 13))
    n = max(1, int(round((x1 - x0) / every)))
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    for i, x in enumerate(xs):
        end = i in (0, n)
        rr = 0.07 if end and strainer else 0.045
        hh = h + (0.12 if end else rnd.uniform(-0.04, 0.04))
        round_post(k, x, y + rnd.uniform(-0.01, 0.01), z0, hh, rr, strainer if end and strainer else post)
        if end and strainer:
            s = 1 if i == 0 else -1
            k.tube([(x + s * 0.06, y, z0 + hh * 0.72), (x + s * 1.2, y, z0 + 0.02)], 0.04, strainer, seg=6)
    for zz in wires:
        k.tube([(x0, y - 0.05, z0 + zz * h), (x1, y - 0.05, z0 + zz * h)], 0.005, wire, seg=3, ink=False)
        if staple:
            for x in xs:
                k.rb(x - 0.012, x + 0.012, y - 0.062, y - 0.04, z0 + zz * h - 0.006, z0 + zz * h + 0.006, staple, ch=0.002, ink=False)
    if mesh:
        top = wires[0] * h + 0.02
        for x in [x0 + (x1 - x0) * i / max(1, int((x1 - x0) / 0.3)) for i in range(int((x1 - x0) / 0.3) + 1)]:
            k.tube([(x, y - 0.048, z0 + 0.04), (x, y - 0.048, z0 + top)], 0.003, mesh, seg=3, ink=False)
        for zz in (0.04, top * 0.5):
            k.tube([(x0, y - 0.048, z0 + zz), (x1, y - 0.048, z0 + zz)], 0.003, mesh, seg=3, ink=False)


# ------------------------------------------------------------------ cheap bevelled parts (the budget: a fully
# chamfered nm_kit box costs 44 triangles; these keep the bevel where the eye reads it for 12 - 28)
def bar(k, x0, x1, y0, y1, z0, z1, c, ch=0.008, ink=False):
    """a bar / board with its four long edges chamfered (an octagonal section extruded along its longest axis, flat
    ends): 28 triangles"""
    d = [x1 - x0, y1 - y0, z1 - z0]
    ax = d.index(max(d))
    if max(d) < 0.4:
        ink = False          # small detail never carries an outline shell
    if ax == 0:
        a0, a1, b0, b1 = y0, y1, z0, z1
    elif ax == 1:
        a0, a1, b0, b1 = x0, x1, z0, z1
    else:
        a0, a1, b0, b1 = x0, x1, y0, y1
    c_ = min(ch, (a1 - a0) * 0.4, (b1 - b0) * 0.4)
    prof = [(a0 + c_, b0), (a1 - c_, b0), (a1, b0 + c_), (a1, b1 - c_), (a1 - c_, b1), (a0 + c_, b1), (a0, b1 - c_), (a0, b0 + c_)]
    if ax == 0:
        k.prism(prof, x0, x1, c, ink=ink)
    elif ax == 1:
        _bar_y(k, prof, y0, y1, c, ink)
    else:
        k.plate(prof, z0, z1, c, ink=ink)


def _bar_y(k, prof, y0, y1, c, ink):
    """a profile [(x, z), ...] extruded along y"""
    import bmesh
    bm = k.m.bm
    P = k.m.parent
    a = [bm.verts.new(P @ Vector((x, y0, z))) for (x, z) in prof]
    b = [bm.verts.new(P @ Vector((x, y1, z))) for (x, z) in prof]
    n = len(prof)
    fs = [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for i in range(n)]
    fs.append(bm.faces.new(a))
    fs.append(bm.faces.new(list(reversed(b))))
    bmesh.ops.recalc_face_normals(bm, faces=fs)
    k._tag(fs, c)
    k._mark(ink)


def log(k, a, b, r, bark, end, seg=6, ink=True):
    """a sawn log from a to b, cheap: bark with chamfered ends showing the pale cut faces (about 44 triangles)"""
    from mathutils import Matrix
    a, b = Vector(a), Vector(b)
    d = b - a
    L = d.length
    tilt = math.degrees(math.atan2(math.hypot(d.x, d.y), d.z))
    az = math.degrees(math.atan2(d.y, d.x))
    old = k.m.parent
    k.m.parent = old @ Matrix.Translation(a) @ Matrix.Rotation(math.radians(az), 4, 'Z') @ Matrix.Rotation(math.radians(tilt), 4, 'Y')
    k.lathe([(r * 0.82, 0.0), (r, min(0.03, L * 0.1)), (r, L - min(0.03, L * 0.1)), (r * 0.82, L)], lambda i: end if i != 1 else bark, seg=seg, ink=ink,
            a0=0.3)
    k.m.parent = old


def lantern(k, x, y, z, metal, glass, s=1.0):
    """a small hanging lantern, cheap: a cap with its ring, the glass, the base (plain glass: unlit by day)"""
    k.lathe([(0.0, 0.0), (0.06 * s, 0.0), (0.07 * s, 0.03 * s), (0.055 * s, 0.04 * s)], metal, seg=6, x=x, y=y, z=z, ink=False)
    k.lathe([(0.05 * s, 0.04 * s), (0.07 * s, 0.12 * s), (0.06 * s, 0.2 * s), (0.0, 0.2 * s)], glass, seg=6, x=x, y=y, z=z)
    k.lathe([(0.085 * s, 0.2 * s), (0.03 * s, 0.27 * s), (0.0, 0.29 * s)], metal, seg=6, x=x, y=y, z=z)


def drum(k, x, y, r, h, body, rim, z=0.0, label=None, bung=None, seg=12):
    """a steel drum, cheap: rolled chimes top and bottom, two rolling hoops, the lid recessed in its chime, a label
    band, the bung (about 230 triangles)"""
    k.lathe([(r * 0.96, 0.0), (r, 0.025), (r, h - 0.025), (r * 0.96, h), (r * 0.9, h), (r * 0.9, h - 0.012), (0.0, h - 0.012)],
            body, seg=seg, x=x, y=y, z=z)
    for t in (0.33, 0.66):
        k.lathe([(r - 0.003, h * t - 0.022), (r + 0.011, h * t), (r - 0.003, h * t + 0.022)], rim, seg=seg, x=x, y=y, z=z, ink=False, caps=False)
    if label:
        k.lathe([(r + 0.004, h * 0.4), (r + 0.004, h * 0.58)], label, seg=seg, x=x, y=y, z=z, ink=False, caps=False)
    k.cylr(x + r * 0.5, y, z + h - 0.012, 0.035, 0.022, bung or rim, seg=6, ink=False)


def win_proud(k, x0, x1, z0, z1, yf, frame, glass, sill=None, mull=0, face=-1, t=0.045):
    """a window on a solid wall face at yf: the pane 6 mm proud, a chamfered frame with depth round it, mullions, a
    sill under it (the pane's back sits 1 mm in front of the frame's, so the two never share a plane)"""
    s = -1 if face < 0 else 1
    k.rb(x0, x1, *sorted((yf + s * 0.001, yf + s * 0.006)), z0, z1, glass, ch=0.0, ink=False)
    ya, yb = sorted((yf - s * EMB, yf + s * 0.035))
    bar(k, x0 - t, x1 + t, ya, yb, z1, z1 + t, frame)
    bar(k, x0 - t, x1 + t, ya, yb, z0 - t, z0, frame)
    bar(k, x0 - t, x0, ya, yb, z0 + 0.002, z1 - 0.002, frame)
    bar(k, x1, x1 + t, ya, yb, z0 + 0.002, z1 - 0.002, frame)
    for i in range(1, mull + 1):
        xx = x0 + (x1 - x0) * i / (mull + 1)
        bar(k, xx - t * 0.4, xx + t * 0.4, *sorted((yf + s * 0.008, yf + s * 0.028)), z0, z1, frame)
    if sill:
        bar(k, x0 - t - 0.04, x1 + t + 0.04, *sorted((yf - s * EMB, yf + s * 0.08)), z0 - t - 0.06, z0 - t - 0.004, sill, ch=0.01)


def banded_pole(k, x, y, z0, z1, r, cols, n, seg=8, ink=False):
    """a pole painted in n alternating bands (one lathe: no stacked caps that could fight)"""
    prof = [(r, z0 + (z1 - z0) * i / n) for i in range(n + 1)]
    prof = [(r * 0.7, z0 - 0.002)] + prof + [(r * 0.6, z1 + 0.012)]
    k.lathe(prof, lambda i: cols[max(0, i - 1) % len(cols)], seg=seg, x=x, y=y, ink=ink)


def handle(k, x, z, yf, w, c, face=-1, vertical=True, r=0.012, off=0.045):
    """a bar handle on two stand-offs set in from its ends (no caps share a plane)"""
    s = -1 if face < 0 else 1
    if vertical:
        k.tube([(x, yf + s * off, z - w / 2), (x, yf + s * off, z + w / 2)], r, c, seg=8, ink=False)
        for zz in (z - w / 2 + 0.035, z + w / 2 - 0.035):
            k.tube([(x, yf - s * EMB, zz), (x, yf + s * off, zz)], r * 0.75, c, seg=6, ink=False)
    else:
        k.tube([(x - w / 2, yf + s * off, z), (x + w / 2, yf + s * off, z)], r, c, seg=8, ink=False)
        for xx in (x - w / 2 + 0.035, x + w / 2 - 0.035):
            k.tube([(xx, yf - s * EMB, z), (xx, yf + s * off, z)], r * 0.75, c, seg=6, ink=False)


def side_bar(k, pts, x0, x1, c, ink=False):
    """a flat outline [(y, z), ...] extruded across x0..x1 (a ski in side view, a chair slat, a bracket): the silhouette
    carries the shape for a handful of triangles"""
    k.prism(pts, x0, x1, c, ink=ink)


def slat(k, x0, x1, y, z, w, t, ang, c, ink=False):
    """a louvre slat along x: a thin board w wide and t thick tilted `ang` degrees about x, centred on (y, z):
    12 triangles"""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    pts = [(-w / 2, -t / 2), (w / 2, -t / 2), (w / 2, t / 2), (-w / 2, t / 2)]
    k.prism([(y + px * ca - pz * sa, z + px * sa + pz * ca) for px, pz in pts], x0, x1, c, ink=ink)


def win(k, x0, x1, z0, z1, yf, depth, frame, glass, sill=None, reveal=None, mull=0, tran=0, t=0.05, face=-1, head=None):
    """a window set in an opening of a -Y (face -1) facing wall at yf: the reveals going back `depth`, the pane at the
    back, a frame with chamfered bars, mullions and transoms, a projecting sill and an optional head (about half the
    triangles of nm58_kit.window)"""
    s = -1 if face < 0 else 1
    yb = yf - s * depth
    ya, yb2 = sorted((yf + s * EMB, yb))
    rv = reveal or frame
    k.rb(x0, x1, ya, yb2, z0 - 0.004, z0 + 0.016, rv, ch=0.0, ink=False)
    k.rb(x0, x1, ya, yb2, z1 - 0.016, z1 + 0.004, rv, ch=0.0, ink=False)
    k.rb(x0 - 0.004, x0 + 0.016, ya, yb2, z0 + 0.016, z1 - 0.016, rv, ch=0.0, ink=False)
    k.rb(x1 - 0.016, x1 + 0.004, ya, yb2, z0 + 0.016, z1 - 0.016, rv, ch=0.0, ink=False)
    yg = yb + s * 0.0
    k.rb(x0 + 0.01, x1 - 0.01, *sorted((yg, yg - s * 0.02)), z0 + 0.01, z1 - 0.01, glass, ch=0.0, ink=False)
    yfr = yb + s * 0.006
    fy0, fy1 = sorted((yfr - s * EMB, yfr + s * 0.04))
    bar(k, x0 + 0.016, x1 - 0.016, fy0, fy1, z1 - 0.016 - t, z1 - 0.016, frame)
    bar(k, x0 + 0.016, x1 - 0.016, fy0, fy1, z0 + 0.016, z0 + 0.016 + t, frame)
    bar(k, x0 + 0.016, x0 + 0.016 + t, fy0, fy1, z0 + 0.016 + t + 0.002, z1 - 0.016 - t - 0.002, frame)
    bar(k, x1 - 0.016 - t, x1 - 0.016, fy0, fy1, z0 + 0.016 + t + 0.002, z1 - 0.016 - t - 0.002, frame)
    m0, m1 = sorted((yfr, yfr + s * 0.03))
    for i in range(1, mull + 1):
        x = x0 + (x1 - x0) * i / (mull + 1)
        bar(k, x - t * 0.35, x + t * 0.35, m0, m1, z0 + 0.016 + t + 0.004, z1 - 0.016 - t - 0.004, frame)
    for i in range(1, tran + 1):
        z = z0 + (z1 - z0) * i / (tran + 1)
        bar(k, x0 + 0.016 + t + 0.004, x1 - 0.016 - t - 0.004, *sorted((yfr - s * 0.004, yfr + s * 0.018)), z - t * 0.35, z + t * 0.35, frame)
    if sill:
        bar(k, x0 - 0.06, x1 + 0.06, *sorted((yf - s * EMB, yf + s * 0.07)), z0 - 0.07, z0 - 0.005, sill, ch=0.012)
    if head:
        bar(k, x0 - 0.06, x1 + 0.06, *sorted((yf - s * EMB, yf + s * 0.06)), z1 + 0.005, z1 + 0.1, head, ch=0.012)


# ------------------------------------------------------------------ walls with real openings
def holed_wall(k, x0, x1, z0, z1, y0, y1, holes, c, ch=0.01, ink=True):
    """a wall slab x0..x1, y0..y1 (thickness), z0..z1 built round rectangular openings holes [(hx0, hx1, hz0, hz1), ...]
    (not overlapping in x): full-height piers between the openings, a spandrel under and a head over each one, so a
    window set into an opening has real depth"""
    hs = sorted(holes)
    x = x0
    for (hx0, hx1, hz0, hz1) in hs:
        if hx0 - x > 0.005:
            k.rb(x, hx0, y0, y1, z0, z1, c, ch=ch, ink=ink)
        if hz0 - z0 > 0.005:
            k.rb(hx0, hx1, y0, y1, z0, hz0, c, ch=ch * 0.5, ink=ink)
        if z1 - hz1 > 0.005:
            k.rb(hx0, hx1, y0, y1, hz1, z1, c, ch=ch * 0.5, ink=ink)
        x = hx1
    if x1 - x > 0.005:
        k.rb(x, x1, y0, y1, z0, z1, c, ch=ch, ink=ink)


def rubble(k, rnd, x0, x1, z0, z1, yf, cols, size=(0.32, 0.22), face=-1, gap=0.025, skip=()):
    """coursed rubble stonework on a -Y (or +Y) facing plane: courses of irregular stones (each a thin faceted slab
    in one of `cols`, 4 mm proud) with mortar joints showing between them; `skip` = [(x0, x1, z0, z1), ...] openings"""
    z = z0 + gap
    while z < z1 - 0.06:
        hh = min(size[1] * rnd.uniform(0.8, 1.25), z1 - z - gap)
        x = x0 + gap + rnd.uniform(0.0, size[0] * 0.5)
        while x < x1 - 0.08:
            w = min(size[0] * rnd.uniform(0.6, 1.5), x1 - x - gap)
            if w < 0.06:
                break
            if not any(sx0 - 0.16 < x + w and x < sx1 + 0.16 and sz0 - 0.12 < z + hh and z < sz1 + 0.26 for (sx0, sx1, sz0, sz1) in skip):
                j = 0.025
                pts = [(x + rnd.uniform(0, j), z + rnd.uniform(0, j)), (x + w - rnd.uniform(0, j), z + rnd.uniform(0, j)),
                       (x + w, z + hh * rnd.uniform(0.4, 0.6)), (x + w - rnd.uniform(0, j), z + hh - rnd.uniform(0, j)),
                       (x + rnd.uniform(0, j), z + hh - rnd.uniform(0, j)), (x - 0.004, z + hh * rnd.uniform(0.4, 0.6))]
                N.slab_poly(k, pts, yf, rnd.choice(cols), t=0.004 + rnd.uniform(0, 0.012), face=face)
            x += w + gap
        z += hh + gap


# ------------------------------------------------------------------ sheeting, roofs, pipes
def corrugated(k, x0, x1, yf, z0, z1, c, pitch=0.152, depth=0.03, face=-1, c2=None, ink=False, vertical=True):
    """a corrugated (trapezoidal) sheet on a -Y (face -1) or +Y facing plane: ridges every pitch m, standing out depth
    m (an extruded zig-zag profile, one shape): never a flat card"""
    s = -1 if face < 0 else 1
    n = max(1, int(round((x1 - x0) / pitch)))
    p = (x1 - x0) / n
    prof = []
    for i in range(n):
        a = x0 + i * p
        prof += [(a, 0.0), (a + p * 0.18, depth), (a + p * 0.5, depth), (a + p * 0.68, 0.0)]
    prof.append((x1, 0.0))
    bm = k.m.bm
    P = k.m.parent
    A = [bm.verts.new(P @ Vector((u, yf + s * (d - EMB), z0))) for (u, d) in prof]
    B = [bm.verts.new(P @ Vector((u, yf + s * (d - EMB), z1))) for (u, d) in prof]
    fs = [bm.faces.new((A[i], A[i + 1], B[i + 1], B[i])) for i in range(len(prof) - 1)]
    for f in fs:
        f.normal_update()
        if f.normal.dot(P.to_3x3() @ Vector((0, s, 0))) < -1e-3:
            f.normal_flip()
    k._tag(fs, (lambda f: c if f.normal.dot(P.to_3x3() @ Vector((0, s, 0))) > 0.9 else (c2 or c)) if c2 else c)
    k._mark(ink)


def seam_roof(k, x0, x1, y0, y1, z0, z1, c, seam, every=0.5, eave=None, ink=True, t=0.06):
    """a mono-pitch roof plane from the eave (y0, z0) up to the ridge (y1, z1) as a sheet t thick, with standing seams
    every `every` m running down the slope (thin raised ribs) and a fascia board along the eave"""
    k.prism([(y0, z0 - t), (y1, z1 - t), (y1, z1), (y0, z0)], x0, x1, c, ink=ink)
    L = math.hypot(y1 - y0, z1 - z0)
    ny, nz = -(z1 - z0) / L, (y1 - y0) / L
    if ny * (y1 - y0) > 0:
        ny, nz = -ny, -nz
    if nz < 0:
        ny, nz = -ny, -nz
    n = max(1, int((x1 - x0) / every))
    for i in range(1, n):
        x = x0 + (x1 - x0) * i / n
        a = (y0 + ny * -0.003, z0 + nz * -0.003)
        b = (y1 - (y1 - y0) * 0.04 + ny * -0.003, z1 - (z1 - z0) * 0.04 + nz * -0.003)
        k.prism([(a[0], a[1]), (b[0], b[1]), (b[0] + ny * 0.03, b[1] + nz * 0.03), (a[0] + ny * 0.03, a[1] + nz * 0.03)], x - 0.012, x + 0.012, seam, ink=False)
    if eave:
        k.rb(x0 - 0.02, x1 + 0.02, y0 - 0.04, y0 + 0.02, z0 - t - 0.18, z0 + 0.01, eave, ch=0.01, ink=False)


def flange(k, p, d, r, c, t=0.03):
    """a bolted pipe flange at point p across direction d (a short fat disc with a ring of bolt heads)"""
    d = Vector(d).normalized()
    a = Vector(p) - d * t / 2
    b = Vector(p) + d * t / 2
    k.tube([tuple(a), tuple(b)], r * 1.45, c, seg=12, ink=False)


def pipe(k, pts, r, c, flange_c=None, every=3.0, seg=10, ink=True, elbows=True):
    """a pipe through pts with bolted flanges every `every` m along each straight run and fat elbow collars at the
    bends (one tube, flanges ink=False)"""
    k.tube(pts, r, c, seg=seg, ink=ink)
    if not flange_c:
        return
    for i in range(len(pts) - 1):
        a, b = Vector(pts[i]), Vector(pts[i + 1])
        L = (b - a).length
        if L < 0.3:
            continue
        d = (b - a) / L
        n = max(1, int(L / every))
        for j in range(1, n + 1):
            t = j / (n + 1)
            flange(k, a + d * L * t, d, r, flange_c)
        if elbows and 0 < i:
            flange(k, a + d * min(0.12, L * 0.2), d, r * 0.92, flange_c, t=0.05)


def pipe_rack_post(k, x, y, z1, c, w=0.25, foot='conc', ink=True):
    """a steel H-column standing on a concrete pedestal (a pipe rack's leg)"""
    k.rb(x - 0.32, x + 0.32, y - 0.32, y + 0.32, -0.05, 0.3, foot, ch=0.03)
    k.rb(x - w / 2, x + w / 2, y - 0.02, y + 0.02, 0.3, z1, c, ch=0.004, ink=ink)
    for s in (-1, 1):
        k.rb(x - w / 2, x + w / 2, y + s * w / 2 - 0.015, y + s * w / 2 + 0.015, 0.3, z1, c, ch=0.004, ink=ink)
    k.rb(x - w / 2 - 0.04, x + w / 2 + 0.04, y - w / 2 - 0.04, y + w / 2 + 0.04, 0.3, 0.33, c, ch=0.005, ink=False)


# ------------------------------------------------------------------ illustrated signs
def arrow_pts(cx, cz, L, w, d=1):
    """an arrow outline pointing +x (d = 1) or -x (d = -1): shaft and a proper head"""
    h = w * 1.9
    pts = [(-L / 2, -w / 2), (L / 2 - h * 0.9, -w / 2), (L / 2 - h * 0.9, -h / 2), (L / 2, 0.0), (L / 2 - h * 0.9, h / 2), (L / 2 - h * 0.9, w / 2), (-L / 2, w / 2)]
    return [(cx + d * px, cz + pz) for px, pz in pts]


def trefoil(k, cx, cz, yf, r, c='ink', bg='hazY', face=-1, ring=True):
    """the radiation trefoil drawn properly: a yellow disc (bg) with an ink rim, three 60-degree blades round a hub
    with a gap, every shape a thin plate standing 3 mm off the one under it"""
    s = -1 if face < 0 else 1
    N.slab_poly(k, N.circle(cx, cz, r * 1.12, n=24), yf, c, t=0.004, face=face)
    N.slab_poly(k, N.circle(cx, cz, r, n=24), yf + s * 0.004, bg, t=0.004, face=face)
    y2 = yf + s * 0.008
    N.slab_poly(k, N.circle(cx, cz, r * 0.2, n=12), y2, c, t=0.004, face=face)
    for i in range(3):
        a0 = math.radians(90 + i * 120 - 30)
        a1 = math.radians(90 + i * 120 + 30)
        pts = []
        for j in range(7):
            a = a0 + (a1 - a0) * j / 6
            pts.append((cx + math.cos(a) * r * 0.32, cz + math.sin(a) * r * 0.32))
        for j in range(7):
            a = a1 - (a1 - a0) * j / 6
            pts.append((cx + math.cos(a) * r * 0.86, cz + math.sin(a) * r * 0.86))
        N.slab_poly(k, pts, y2, c, t=0.004, face=face)


def piste_marker(k, cx, cz, yf, s, kind, face=-1):
    """the difficulty symbols of a ski area: green circle, blue square, black diamond, red (European) disc with a white
    rim, each over an ink outline"""
    out = {'green': ('signG', 'c'), 'blue': ('signB', 's'), 'black': ('signK', 'd'), 'red': ('red', 'c')}[kind]
    c, shp = out
    sg = -1 if face < 0 else 1
    if shp == 'c':
        o, f = N.circle(cx, cz, s * 0.56, n=18), N.circle(cx, cz, s * 0.5, n=18)
    elif shp == 's':
        o = [(cx - s * 0.54, cz - s * 0.54), (cx + s * 0.54, cz - s * 0.54), (cx + s * 0.54, cz + s * 0.54), (cx - s * 0.54, cz + s * 0.54)]
        f = [(cx - s * 0.48, cz - s * 0.48), (cx + s * 0.48, cz - s * 0.48), (cx + s * 0.48, cz + s * 0.48), (cx - s * 0.48, cz + s * 0.48)]
    else:
        o = [(cx, cz - s * 0.66), (cx + s * 0.5, cz), (cx, cz + s * 0.66), (cx - s * 0.5, cz)]
        f = [(cx, cz - s * 0.54), (cx + s * 0.4, cz), (cx, cz + s * 0.54), (cx - s * 0.4, cz)]
    N.slab_poly(k, o, yf, 'paper' if kind == 'black' else 'ink', t=0.003, face=face)
    N.slab_poly(k, f, yf + sg * 0.003, c, t=0.003, face=face)


# ------------------------------------------------------------------ the natural edge set
def edge_set(k, ao, levels, colfn, dress=None, seed=500, n_levels=4, corner_dress=None, prefix='Rim_'):
    """every Rim_<a><b> (|a - b| <= 1) and Rim_Corner<L> of a kit: levels [(face, ledge, top, depth), ...] (see
    nm_kit.edge_profile), colfn(x, y, z, nz) colours by height and depth only; dress(k, rnd, face, ledge) puts loose
    detail on about a third of the modules. Every module collides over its cell up to its face height."""
    def prof(L):
        f, l, t, d = levels[L]
        return N.edge_profile(f, l, t, depth=d, lip=0.22 + 0.06 * L, back=-0.67)
    for a in range(n_levels):
        for b in range(n_levels):
            if abs(a - b) > 1:
                continue
            k.begin()
            rnd = random.Random(seed + a * 10 + b)
            N.edge_bank(k, -0.5, 0.5, prof(a), prof(b), colfn, rnd, n=2, jit=(0.0, 0.0), ink=False)
            la, lb = levels[a], levels[b]
            if dress:
                dress(k, rnd, (la[0] + lb[0]) / 2, (la[1] + lb[1]) / 2)
            k.col(-0.5, 0.5, -0.5, 0.5, 0.0, min(la[0], lb[0]))
            k.finish('%s%d%d' % (prefix, a, b), ao=ao)
    for L in range(n_levels):
        k.begin()
        rnd = random.Random(seed + 100 + L)
        N.edge_corner(k, prof(L), colfn, rnd, n=3, ink=False)
        if corner_dress:
            corner_dress(k, rnd, levels[L][0], levels[L][1])
        k.col(-0.5, 0.5, -0.5, 0.5, 0.0, levels[L][0])
        k.finish('%sCorner%d' % (prefix, L), ao=ao)


# ------------------------------------------------------------------ far silhouettes
SUN = Vector((0.42, -0.48, 0.66)).normalized()     # the themes' sun in Blender axes (game z = -Blender y)


def massif(k, rnd, cx, cy, w, d, h, cols, snowline=0.45, n=11, ridges=5, summits=2, tree=0.0, sun=SUN):
    """a far mountain massif as a small height field (n x n vertices over an ellipse w x d): a main summit and
    `summits` - 1 subsidiary tops, `ridges` ridges running down from them with couloirs between, the rim sunk under the
    ground. Faces are coloured by slope, height and their angle to the sun: steep faces rock (lit / shaded), gentle
    faces above the snow line snow (lit / shaded), low gentle faces forest (with tree > 0). cols = {'rockL', 'rockD',
    'rock', 'snowL', 'snowD', 'forest'} palette names."""
    import bmesh as _bm
    tops = [(0.0, 0.0, 1.0)] + [(rnd.uniform(-0.45, 0.45), rnd.uniform(-0.35, 0.35), rnd.uniform(0.55, 0.8)) for _ in range(summits - 1)]
    ph = [rnd.uniform(0, 6.28) for _ in range(4)]

    def H(u, v):
        r = math.hypot(u, v)
        if r >= 0.98:
            return -4.0
        z = 0.0
        for (tu, tv, th) in tops:
            q = math.hypot(u - tu, v - tv)
            z = max(z, th * max(0.0, 1.0 - q / 0.95) ** 1.25)
        a = math.atan2(v, u)
        rid = abs(math.sin(a * ridges * 0.5 + ph[0])) ** 0.6
        z *= 0.78 + 0.22 * rid
        z += 0.04 * math.sin(u * 9 + ph[1]) * math.sin(v * 7 + ph[2]) * (1 - r)
        return h * z * min(1.0, (0.98 - r) * 6)
    bm = k.m.bm
    P = k.m.parent
    V = [[None] * n for _ in range(n)]
    for j in range(n):
        for i in range(n):
            u, v = -1 + 2 * i / (n - 1), -1 + 2 * j / (n - 1)
            uu, vv = u + rnd.uniform(-0.04, 0.04) * (abs(u) < 0.99), v + rnd.uniform(-0.04, 0.04) * (abs(v) < 0.99)
            V[j][i] = bm.verts.new(P @ Vector((cx + uu * w / 2, cy + vv * d / 2, H(uu, vv))))
    fs = []
    for j in range(n - 1):
        for i in range(n - 1):
            a, b, c, e = V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]
            if max(p.co.z for p in (a, b, c, e)) < -3.5 + P.translation.z:
                continue
            for tri in ((a, b, c), (a, c, e)) if (i + j) % 2 else ((a, b, e), (b, c, e)):
                fs.append(bm.faces.new(tri))
    _bm.ops.recalc_face_normals(bm, faces=fs)
    Pi = P.inverted()
    groups = {}
    for f in fs:
        f.normal_update()
        nrm = (Pi.to_3x3() @ f.normal).normalized()
        if nrm.z < 0:
            f.normal_flip()
            nrm = -nrm
        zc = (Pi @ f.calc_center_median()).z
        lit = nrm.dot(sun) > 0.45
        if nrm.z < 0.62 - 0.12 * (zc / h):
            c = cols['rockL'] if lit else (cols['rock'] if nrm.dot(sun) > 0.15 else cols['rockD'])
        elif zc > h * snowline or tree <= 0 or nrm.z > 0.93:
            c = cols['snowL'] if lit else cols['snowD']
        else:
            c = cols['forest']
        groups.setdefault(c, []).append(f)
    k.m.nshape += 1
    for c, fl in groups.items():
        ci = k.pal.index(c)
        for f in fl:
            f[k.m.shape] = k.m.nshape
            f.material_index = ci
    k._mark(False)


def far_mass(k, rnd, cx, cy, w, d, h, colfn, n=10, taper=0.5, rings=6, jag=0.12, z0=-2.0):
    """a far hill / peak: a lofted mass of `rings` jittered rings narrowing upward; colfn(zm) -> palette name"""
    R = []
    for j in range(rings):
        t = j / (rings - 1)
        z = z0 + (h - z0) * t
        kk = (1.0 - taper * t ** 0.8)
        pts = []
        for i in range(n):
            a = i / n * 2 * math.pi
            rr = kk * (1 + rnd.uniform(-jag, jag))
            pts.append((cx + math.cos(a) * w / 2 * rr, cy + math.sin(a) * d / 2 * rr))
        R.append((z, pts))
    N.loft_rings(k, R, colfn, ink=False)


def peak(k, rnd, cx, cy, w, h, rock=('far1', 'farR', 'farD'), snow=('farsnow', 'far3'), snowline=0.55, ribs=7):
    """a far alpine peak: a faceted pyramid with rock ribs running down its faces and snow lying in the couloirs
    between them (faces above the snow line and gentle faces white, steep ribs rock); one hull per rib so the
    silhouette is jagged"""
    top = (cx + rnd.uniform(-w * 0.05, w * 0.05), cy + rnd.uniform(-w * 0.05, w * 0.05), h)

    def fc(f):
        c = f.calc_center_median()
        z = c.z
        if f.normal.z < -0.2:
            return rock[2]
        if z > h * snowline or f.normal.z > 0.62:
            return snow[0] if f.normal.y < 0.2 else snow[1]
        return rock[0] if f.normal.x > 0 else rock[1]
    pts = [top]
    for i in range(ribs):
        a = i / ribs * 2 * math.pi + rnd.uniform(-0.2, 0.2)
        rr = w / 2 * rnd.uniform(0.75, 1.05)
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr, -3.0))
        m = rnd.uniform(0.35, 0.6)
        pts.append((cx + math.cos(a + 0.2) * rr * (1 - m) * 1.05, cy + math.sin(a + 0.2) * rr * (1 - m) * 1.05, h * m * rnd.uniform(0.9, 1.1)))
    k.hullp(pts, fc, ink=False)
    for i in range(ribs // 2 + 1):
        a = rnd.uniform(0, 2 * math.pi)
        rr = w * rnd.uniform(0.25, 0.42)
        hh = h * rnd.uniform(0.3, 0.6)
        c = (cx + math.cos(a) * rr, cy + math.sin(a) * rr)
        k.hullp([(c[0] + math.cos(b) * w * 0.2, c[1] + math.sin(b) * w * 0.2, -3.0) for b in (0, 2.1, 4.2)] +
                [(c[0] + math.cos(b + 0.6) * w * 0.08, c[1] + math.sin(b + 0.6) * w * 0.08, hh * 0.7) for b in (0, 2.1, 4.2)] +
                [(c[0] * 0.9 + top[0] * 0.1, c[1] * 0.9 + top[1] * 0.1, hh)], fc, ink=False)


def ridge(k, rnd, L, top, depth, colfn, step=(7, 12), z0=-2.0):
    """a long far ridge along x (length L, height top +- variation): lofted profiles; colfn(i, j) -> name"""
    st = []
    x = -L / 2
    while x <= L / 2 + 1e-6:
        t = top * (0.75 + 0.25 * math.sin(x * 0.045 + 1.0)) + rnd.uniform(-top * 0.08, top * 0.08)
        st.append((x, [(depth * 0.55, z0), (depth * 0.4, t * 0.45), (depth * 0.2, t * 0.78), (0.0, t), (-depth * 0.3, t * rnd.uniform(0.92, 1.04)),
                       (-depth * 0.6, t * 0.75), (-depth * 0.7, z0)]))
        x += rnd.uniform(*step)
    N.loft_x(k, st, colfn, ink=False, caps=True, skip=(6,))
