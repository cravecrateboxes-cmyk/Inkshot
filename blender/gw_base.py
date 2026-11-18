"""INKBOLT kit-garage ("Giant Garage Workshop", map 54): palette, constants and the real-size prop helpers shared by
gw_struct.py (walls, the sectional garage door, gate, trail, hatch, stand, ceiling bays, floor marks), gw_car.py (the
landmark: a classic car up on jack stands with its hood open and a wheel off, the floor jack, the creeper, the drain
pan, the loose wheel) and gw_shop.py (the workbench run with its pegboard of tools, rolling tool chests, steel
shelving, the lawnmower, the wheelbarrow, the mop bucket, cans, cartons, tyres ...). Family module:
fam_kit_garage.py.

Scale: the player and the robots are toy sized in a real double garage, about x6 (SC): a 2.7 m ceiling is 16 m, a
0.9 m workbench top 5.4 m, the car 25 m long. Props are modelled at real size inside `with at(m, x, y, z, deg,
s=SC)` (mx_lib.at), so every millimetre of detail scales with them.

Look: a lived-in suburban workshop on a warm afternoon -- grey concrete floor with oil spots, walls of painted pale
grey block to 1.2 m (7.2 m) under cream drywall with taped joints, exposed ceiling joists with twin-tube shop lights
on chains, brown pegboard over a long wooden bench, red rolling tool chests, a mint-green classic coupe, yellow and
black hazard paint on the jack. Low sun comes in through the garage door's window row.

Audit notes (tools/primitive_audit.py): at x6 a 2 mm strip is 12 mm, so visible parts are bevelled boxes
(bevel=True, the piece built with a bevel width), chamfered cylinders of 12+ sides, hulls and tubes; painted marks
are zero-thickness quads 3 mm (x6: 18 mm) proud.
"""
import math
import random

from mx_lib import *  # noqa: F401,F403
import mx_lib as X

FAM = 'kit-garage'
PFX = 'KIT_GARAGE_'
SC = 6.0          # giant scale
H = 16.0          # wall height / ceiling
BENCH = 5.4       # workbench top (0.9 m real)
F = X.Fam(FAM, PFX, [
    # room (8 - 20)
    ('blockW', '#B7C0C2'), ('blockD', '#959FA2'), ('wallU', '#E7DFCC'), ('wallUD', '#CFC5AE'), ('pegB', '#B98953'),
    ('pegD', '#4E351D'), ('trimW', '#F1EDE2'), ('ceil', '#E3DFD4'), ('joist', '#C89B63'), ('concP', '#B4B1A8'),
    ('concD', '#8D8A82'), ('doorW', '#EAE6DC'), ('doorS', '#C7C1B3'),
    # glow / glass (21 - 23)
    ('sky', '#C4E6F6'), ('glassC', '#A3D0DF'), ('glassD', '#4F7889'),
    # wood (24 - 28)
    ('wood', '#C08A51'), ('woodL', '#DDB27B'), ('woodD', '#83582E'), ('ply', '#D8BA85'), ('grain', '#A97644'),
    # tools, metal (29 - 37)
    ('toolR', '#D3352B'), ('toolRD', '#9B241D'), ('steel', '#A2AAB2'), ('steelD', '#616972'), ('chrome', '#DCE2E7'),
    ('black', '#222226'), ('rubber', '#2B2A2E'), ('hazY', '#F2C12E'), ('blue', '#2F6CC0'),
    # the car (38 - 42)
    ('carB', '#5DB6A5'), ('carBD', '#3D8B7E'), ('carBL', '#97DACB'), ('seatR', '#A63A31'), ('tyre', '#29282B'),
    # goods (43 - 58)
    ('hub', '#C8CDD2'), ('cardb', '#C89C62'), ('cardbD', '#A07644'), ('cardbL', '#E1C18D'), ('label', '#F4EEDD'),
    ('green', '#3E9B55'), ('greenD', '#2A6D3B'), ('orange', '#EE8628'), ('navy', '#263452'), ('blueL', '#80B4E5'),
    ('yellow', '#F6D448'), ('water', '#5BA9CF'), ('waterD', '#3F87AD'), ('brass', '#D2A54A'), ('copper', '#C5723E'),
    ('rust', '#9A5A33'),
    # lights, misc (59 - 62)
    ('lampW', '#FFF4D6'), ('tubeW', '#EEF8FF'), ('cream', '#F1E3C5'), ('grey', '#7B8189'), ('oil', '#2F2B27'),
])
TRIS = F.TRIS
new, make, make_glow = F.new, F.make, F.make_glow


# ================================================================ bevelled parts (x6 safe)
def bb(m, x0, x1, y0, y1, z0, z1, c, ink=None, cull='', ch=None):
    """a box with chamfered edges (a hull of 24 points): never reads as a plain block; cheaper than a bevel. ink None:
    an outline only on parts with a size over 6 cm (in the current frame)"""
    d = min(x1 - x0, y1 - y0, z1 - z0)
    if ink is None:
        ink = max(x1 - x0, y1 - y0, z1 - z0) > 0.06
    return X.cbox(m, x0, x1, y0, y1, z0, z1, c, ch=ch if ch is not None else max(d * 0.12, min(x1 - x0, y1 - y0, z1 - z0, 0.012)), ink=ink)


def rc(m, x, y, z0, r, h, c, seg=10, ink=None, axis='z', ch=None, r_top=None):
    """a round part with chamfered rims (12+ sides); ink None: an outline only from 4 cm radius up"""
    if ink is None:
        ink = r >= 0.04
    return X.ccyl(m, x, y, z0, r, h, c, ch=ch if ch is not None else min(r, h) * 0.18, seg=seg, ink=ink, axis=axis, r_top=r_top)


def rod(m, a, b, r, c, seg=10, ink=None, ch=None, r2=None):
    """a chamfered round rod / cylinder from point a to point b (any direction); ink None: outline from 2 cm radius"""
    if ink is None:
        ink = r >= 0.02
    a, b = Vector(a), Vector(b)
    d = b - a
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    old = m.parent
    m.parent = old @ Matrix.Translation(a) @ q.to_matrix().to_4x4()
    X.ccyl(m, 0.0, 0.0, 0.0, r, d.length, c, ch=ch if ch is not None else min(r, d.length) * 0.18, seg=seg, ink=ink, r_top=r2)
    m.parent = old


def flat_y(m, x0, x1, y, z0, z1, c, face=-1):
    """a zero-thickness painted quad on a -Y (face -1) / +Y plane"""
    return poly(m, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], c, (0, face, 0))


def flat_x(m, x, y0, y1, z0, z1, c, face=-1):
    return poly(m, [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], c, (face, 0, 0))


def flat_z(m, x0, x1, y0, y1, z, c, face=1):
    return poly(m, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], c, (0, 0, face))


# ================================================================ small things, real size (model inside at(.., s=SC))
def tyre(m, x, y, z, r, w, axis='x', hubc='hub', nut='steelD', tread=True, seg=14, nuts=5):
    """a tyre standing on its tread, centre (x, y, z): a rounded carcass, the steel wheel, nuts, tread blocks"""
    UI.tyre(K(m), x, y, z, r, w, axis=axis, c='tyre', hub=hubc, nut=nut, seg=seg, tread=tread, nuts=nuts)


def tyre_flat(m, x, y, z, r, w, hubc='hub', seg=16, wheel=True):
    """a tyre lying on its sidewall (axle vertical), base at z"""
    pts = []
    for i in range(seg):
        a = (i + 0.5) / seg * 2 * math.pi
        for (u, rr) in ((0.0, r * 0.8), (w * 0.12, r * 0.97), (w * 0.88, r * 0.97), (w, r * 0.8)):
            pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr, z + u))
    hullp(m, pts, 'tyre')
    if wheel:
        rc(m, x, y, z + w, r * 0.6, 0.012, hubc, seg=seg, ink=False, ch=0.004)
        rc(m, x, y, z + w + 0.01, r * 0.22, 0.03, 'chrome', seg=10, ink=False, ch=0.006)
        for i in range(5):
            a = i / 5 * 2 * math.pi + 0.3
            m.cy((x + math.cos(a) * r * 0.36, y + math.sin(a) * r * 0.36, z + w + 0.01), 0.016, 0.014, 0.02, 'steelD', seg=6, hull='none')
    else:
        disc(m, x, y, z + w + 0.004, r * 0.62, 'black', seg=seg)
    # sidewall lettering ring (a lighter band, painted)
    ring = [(x + math.cos(i / seg * 2 * math.pi) * r * 0.9, y + math.sin(i / seg * 2 * math.pi) * r * 0.9) for i in range(seg)]
    for i in range(0, seg, 8):
        a0, a1 = i / seg * 2 * math.pi, (i + 1.6) / seg * 2 * math.pi
        poly(m, [(x + math.cos(a0) * r * 0.84, y + math.sin(a0) * r * 0.84, z + w + 0.004), (x + math.cos(a1) * r * 0.84, y + math.sin(a1) * r * 0.84, z + w + 0.004),
                 (x + math.cos(a1) * r * 0.9, y + math.sin(a1) * r * 0.9, z + w + 0.004), (x + math.cos(a0) * r * 0.9, y + math.sin(a0) * r * 0.9, z + w + 0.004)], 'grey', (0, 0, 1))
    return ring


def paint_can(m, x, y, z, r=0.085, h=0.19, body='steel', label='label', art=None, lid='chrome', drip=None, handle=True, seg=12):
    """a gallon paint can: rolled rims top and bottom, a label wrapper with a colour swatch, the lid ring, the wire
    bail handle in its ears, a drip down the side"""
    rc(m, x, y, z, r, h - 0.01, body, seg=seg, ch=0.006)
    band(m, x, y, z + h - 0.014, r - 0.004, r + 0.004, 0.016, lid, seg=seg)
    m.cy((x, y, z + h * 0.2), r + 0.002, r + 0.002, h * 0.56, label, seg=seg, caps=False, hull='none')
    if art:
        m.cy((x, y, z + h * 0.34), r + 0.004, r + 0.004, h * 0.24, art, seg=seg, caps=False, hull='none')
    disc(m, x, y, z + h + 0.002, r * 0.82, lid, seg=seg)
    if handle:
        for s in (-1, 1):
            hullp(m, [(x + s * (r + 0.002), y + dy, z + h * 0.86 + dz) for dy in (-0.012, 0.012) for dz in (-0.015, 0.015)] +
                  [(x + s * (r + 0.012), y + dy, z + h * 0.86 + dz) for dy in (-0.01, 0.01) for dz in (-0.012, 0.012)], 'steelD', ink=False)
        pts = [(x + math.cos(a) * (r + 0.008), y, z + h * 0.86 + math.sin(a) * r * 0.9) for a in [math.pi * k / 6 for k in range(7)]]
        tube(m, pts, 0.004, 'steelD', seg=5, ink=False)
    if drip:
        a = 0.7
        hullp(m, [(x + math.cos(a + da) * (r + 0.002), y + math.sin(a + da) * (r + 0.002), zz) for da in (-0.12, 0.12) for zz in (z + h - 0.01, z + h * 0.6)] +
              [(x + math.cos(a) * (r + 0.006), y + math.sin(a) * (r + 0.006), z + h * 0.5)], drip, ink=False)


def oil_bottle(m, x, y, z, c='blue', cap='black', label='label', deg=0.0):
    """a 1 qt motor-oil bottle: a rounded flat-sided body with a grip notch, the shoulder, a screw cap, the label"""
    with at(m, x, y, z, deg):
        hullp(m, [(sx * 0.05, sy * 0.032, zz) for sx in (-1, 1) for sy in (-1, 1) for zz in (0.004, 0.17)] +
              [(sx * 0.054, 0.0, zz) for sx in (-1, 1) for zz in (0.02, 0.15)] + [(0, sy * 0.036, 0.09) for sy in (-1, 1)], c)
        hullp(m, [(-0.05, sy * 0.03, 0.17) for sy in (-1, 1)] + [(0.02, sy * 0.02, 0.215) for sy in (-1, 1)] + [(0.05, sy * 0.03, 0.17) for sy in (-1, 1)] +
              [(0.034, sy * 0.016, 0.215) for sy in (-1, 1)], c)
        rc(m, 0.026, 0.0, 0.212, 0.015, 0.026, cap, seg=10, ch=0.003)
        flat_y(m, -0.04, 0.04, -0.0362, 0.04, 0.13, label)
        flat_y(m, -0.034, 0.034, -0.0372, 0.1, 0.122, c)


def spray_can(m, x, y, z, c='toolR', band_c='label', cap=None):
    """an aerosol can: domed shoulder, a rolled rim, the actuator, a label band"""
    rc(m, x, y, z, 0.033, 0.17, 'chrome', seg=12, ch=0.004)
    m.cy((x, y, z + 0.02), 0.0334, 0.0334, 0.13, c, seg=12, caps=False, hull='none')
    m.cy((x, y, z + 0.07), 0.0345, 0.0345, 0.04, band_c, seg=12, caps=False, hull='none')
    rc(m, x, y, z + 0.17, 0.03, 0.05, cap or c, seg=12, ch=0.008, r_top=0.026)
    rc(m, x + 0.006, y - 0.006, z + 0.22, 0.008, 0.012, 'black', seg=8, ch=0.002)


def jerry_can(m, x, y, z, c='toolR', deg=0.0):
    """a 20 l jerry can: pressed X on both faces, the three-bar handle, the spout cap, a weld seam"""
    with at(m, x, y, z, deg):
        hullp(m, [(sx * 0.17, sy * 0.08, zz) for sx in (-1, 1) for sy in (-1, 1) for zz in (0.01, 0.43)] +
              [(sx * 0.165, sy * 0.085, zz) for sx in (-1, 1) for sy in (-1, 1) for zz in (0.03, 0.41)], c)
        for sy in (-1, 1):
            y0 = sy * 0.0855
            for di, (a, b) in enumerate((((-0.14, 0.05), (0.14, 0.39)), ((0.14, 0.05), (-0.14, 0.39)))):
                L = math.hypot(b[0] - a[0], b[1] - a[1])
                ux, uz = (b[0] - a[0]) / L * 0.015, (b[1] - a[1]) / L * 0.015
                yy = y0 + sy * (0.003 + 0.0007 * di)
                poly(m, [(a[0] - uz, yy, a[1] + ux), (b[0] - uz, yy, b[1] + ux), (b[0] + uz, yy, b[1] - ux),
                         (a[0] + uz, yy, a[1] - ux)], 'toolRD', (0, sy, 0))
            flat_y(m, -0.16, 0.16, y0 + sy * 0.006, 0.2, 0.215, 'toolRD', face=sy)
        for k, xx in enumerate((-0.09, 0.0, 0.09)):
            tube(m, [(xx, -0.02, 0.43), (xx, -0.02, 0.5), (xx, 0.02, 0.5), (xx, 0.02, 0.43)], 0.01, c, seg=6, ink=k == 1)
        hullp(m, [(-0.1, sy * 0.02, 0.495) for sy in (-1, 1)] + [(0.1, sy * 0.02, 0.495) for sy in (-1, 1)] +
              [(-0.1, sy * 0.02, 0.51) for sy in (-1, 1)] + [(0.1, sy * 0.02, 0.51) for sy in (-1, 1)] + [(0, 0, 0.515)], c, ink=False)
        rc(m, 0.13, 0.0, 0.42, 0.03, 0.05, c, seg=10, ch=0.006)
        rc(m, 0.13, 0.0, 0.465, 0.034, 0.02, 'black', seg=10, ch=0.004)


def carton(m, x0, x1, y0, y1, z0, z1, c='cardb', tape='cardbL', label='label', word=None, word_c='navy', open_top=False, art=None):
    """a parts carton: a bellied body, taped flaps (or open flaps standing up), a shipping label, a printed word and
    picture on the front"""
    UH.bulge_box(K(m), x0, x1, y0, y1, z0, z1, c, b=min(0.012, (z1 - z0) * 0.05))
    cx = (x0 + x1) / 2
    w = min(0.05, (x1 - x0) * 0.12)
    if open_top:
        for (ya, yb, s) in ((y0, y0 + 0.006, -1), (y1 - 0.006, y1, 1)):
            hullp(m, [(xx, yy, z1) for xx in (x0 + 0.01, x1 - 0.01) for yy in (ya, yb)] +
                  [(xx, yy + s * (z1 - z0) * 0.22, z1 + (z1 - z0) * 0.32) for xx in (x0 + 0.02, x1 - 0.02) for yy in (ya, yb)], c, ink=False)
        uq(m, x0 + 0.02, x1 - 0.02, y0 + 0.02, y1 - 0.02, z1 - (z1 - z0) * 0.3, 'cardbD')
    else:
        flat_z(m, cx - w / 2, cx + w / 2, y0 + 0.004, y1 - 0.004, z1 + 0.004, tape)
        for (yy, s) in ((y0, -1), (y1, 1)):
            flat_y(m, cx - w / 2, cx + w / 2, yy + s * 0.004, z1 - (z1 - z0) * 0.3, z1 - 0.002, tape, face=s)
    if label:
        lw, lh = (x1 - x0) * 0.3, (z1 - z0) * 0.24
        lx = x1 - (x1 - x0) * 0.24
        flat_y(m, lx - lw / 2, lx + lw / 2, y0 - 0.006, z0 + (z1 - z0) * 0.16, z0 + (z1 - z0) * 0.16 + lh, label)
        for j in range(3):
            zz = z0 + (z1 - z0) * (0.2 + j * 0.05)
            flat_y(m, lx - lw * 0.4, lx + lw * (0.2 if j % 2 else 0.4), y0 - 0.008, zz, zz + 0.006, 'grey')
    if word:
        txt(m, word, (z1 - z0) * 0.16, x0 + (x1 - x0) * 0.36, y0 - 0.007, z0 + (z1 - z0) * 0.62, word_c, maxw=(x1 - x0) * 0.6)
    if art:
        A = X.art('ink', 0.05)
        art(A)
        X.draw_art(m, A, x0 + (x1 - x0) * 0.3, z0 + (z1 - z0) * 0.36, y0 - 0.008, (z1 - z0) * 0.14)


# ---------------------------------------------------------------- hand tools (lying flat unless hung)
def ring_band(m, P, r0, r1, w0, w1, c, n=12):
    """a flat ring with no underside, built as one connected band: P(angle, radius, height) -> point. The inner wall,
    the face and the outer wall share their vertices round the ring (a fraction of the cost of n hull segments)"""
    rows = ((r0, w0), (r0, w1), (r1, w1), (r1, w0))
    vs = [[m.bm.verts.new(m.parent @ Vector(P(i / n * 2 * math.pi, rr, w))) for (rr, w) in rows] for i in range(n)]
    m.nshape += 1
    for i in range(n):
        a, b = vs[i], vs[(i + 1) % n]
        for j in range(3):
            f = m.bm.faces.new((a[j + 1], b[j + 1], b[j], a[j]))   # inner wall in, face up, outer wall out
            f.normal_update()
            f[m.shape] = m.nshape
            f.material_index = m.pal.index(c)
    m.hmode[m.nshape] = 'none'


def wrench(m, x, y, z, L=0.22, deg=0.0, c='chrome', up=False):
    """a combination spanner: a tapered I-section shank, the open jaw end, the 12-point ring end (lying flat, or hung
    flat on the -Y face of a board when up=True)"""
    T = (lambda u, v, w: (x + u, y - w, z + v)) if up else (lambda u, v, w: (x + u, y + v, z + w))
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    R = lambda u, v: (u * ca - v * sa, u * sa + v * ca)
    t = 0.008
    hw = L * 0.06
    shank = []
    for (u, v) in ((-L * 0.36, -hw * 0.8), (L * 0.36, -hw), (L * 0.36, hw), (-L * 0.36, hw * 0.8)):
        for w in (0.0, t):
            uu, vv = R(u, v)
            shank.append(T(uu, vv, w))
    hullp(m, shank, c)
    # ring end: one connected band (inner wall, face, outer wall) round 12 sides
    rr0, rr1 = L * 0.075, L * 0.13
    cu, cv = R(L * 0.44, 0.0)
    ring_band(m, lambda a, rr, w: T(cu + math.cos(a) * rr, cv + math.sin(a) * rr, w), rr0, rr1, 0.0006, t * 1.2, c)
    # open end: two jaws round a slot, turned 15 degrees
    ou, ov = R(-L * 0.44, 0.0)
    b = a + math.radians(15)
    cb_, sb = math.cos(b), math.sin(b)
    for s in (-1, 1):
        pts = []
        for (u, v) in ((L * 0.04, s * hw * 0.8), (-L * 0.06, s * L * 0.06), (-L * 0.12, s * L * 0.07), (-L * 0.12, s * L * 0.11), (L * 0.02, s * L * 0.1)):
            uu, vv = u * cb_ - v * sb, u * sb + v * cb_
            for w in (0.0006, t * 1.2):
                pts.append(T(ou + uu, ov + vv, w))
        hullp(m, pts, c)


def hammer(m, x, y, z, deg=0.0, handle='wood', head='steelD', grip=None):
    """a claw hammer lying on its side: a tapered handle (rubber grip), the forged head with the round face, the cheek
    and the split curved claw"""
    with at(m, x, y, z, deg):
        hullp(m, [(u, sv * w, h) for (u, w) in ((-0.17, 0.016), (0.1, 0.012)) for sv in (-1, 1) for h in (0.0, 0.026)], handle)
        if grip:
            hullp(m, [(u, sv * w, h) for (u, w) in ((-0.173, 0.019), (-0.06, 0.017)) for sv in (-1, 1) for h in (-0.002, 0.029)], grip, ink=False)
        hullp(m, [(0.09 + du, sv * 0.03, h) for du in (0.0, 0.036) for sv in (-1, 1) for h in (-0.004, 0.032)], head)
        rod(m, (0.108, -0.028, 0.014), (0.108, -0.05, 0.014), 0.017, head, ch=0.003)
        for s in (-1, 1):
            tube(m, [(0.108, 0.03, 0.014 + s * 0.006), (0.108, 0.07, 0.016 + s * 0.008), (0.12, 0.1, 0.018 + s * 0.011)], 0.006, head, seg=6, ink=False)


def screwdriver(m, x, y, z, deg=0.0, c='toolR', tip='flat', L=0.24):
    """a screwdriver lying down: a six-sided handle with a dark grip band, the ferrule, the shaft and the tip"""
    with at(m, x, y, z, deg):
        rod(m, (-L * 0.25, 0.0, 0.016), (L * 0.17, 0.0, 0.016), 0.017, c, seg=6, ch=0.005)
        rod(m, (-L * 0.2, 0.0, 0.016), (-L * 0.05, 0.0, 0.016), 0.0176, 'toolRD' if c == 'toolR' else 'black', seg=6, ch=0.003, ink=False)
        rod(m, (L * 0.165, 0.0, 0.016), (L * 0.19, 0.0, 0.016), 0.009, 'chrome', seg=10, ch=0.002)
        m.cy((L * 0.19, 0.0, 0.016), 0.0035, 0.0035, L * 0.28, 'chrome', seg=8, rot=(0, 90, 0), hull='none')
        if tip == 'flat':
            hullp(m, [(L * 0.47, sy * 0.0035, 0.016 + sz * 0.0035) for sy in (-1, 1) for sz in (-1, 1)] +
                  [(L * 0.5, sy * 0.005, 0.016 + sz * 0.001) for sy in (-1, 1) for sz in (-1, 1)], 'chrome', ink=False)
        else:
            m.cy((L * 0.47, 0.0, 0.016), 0.0035, 0.0005, L * 0.03, 'chrome', seg=6, rot=(0, 90, 0), hull='none')


def pliers(m, x, y, z, deg=0.0, grip='toolR'):
    """slip-joint pliers lying down: two crossed handles in dipped grips, the jaws, the pivot bolt"""
    with at(m, x, y, z, deg):
        for s in (-1, 1):
            h0 = 0.0 if s < 0 else 0.0012
            ue = -0.12 if s < 0 else -0.116
            hullp(m, [(u, s * w + s * 0.004, h) for (u, w) in ((ue, 0.022), (0.0, 0.008)) for h in (h0, h0 + 0.012)] +
                  [(u, s * w * 0.5, h) for (u, w) in ((ue, 0.018), (0.0, 0.005)) for h in (h0, h0 + 0.012)], grip)
            u0 = 0.0 if s < 0 else 0.004
            hullp(m, [(u, -s * w, h + h0) for (u, w) in ((u0, 0.006), (0.06, 0.012), (0.075 - u0 * 0.5, 0.002)) for h in (0.002, 0.012)] +
                  [(u0, s * 0.004, 0.002 + h0), (u0, s * 0.004, 0.012 + h0)], 'steelD', ink=False)
        rc(m, 0.0, 0.0, 0.012, 0.008, 0.004, 'chrome', seg=10, ch=0.001)


def saw(m, x, y, z, deg=0.0, blade='chrome', handle='wood', up=False):
    """a panel saw: the tapered blade with its tooth line, the wooden pistol handle with the hand hole and brass screws
    (lying flat, or hung on a -Y board face when up=True)"""
    Tm = (lambda u, v, w: (u, -w, v)) if up else (lambda u, v, w: (u, v, w))
    with at(m, x, y, z, deg):
        blade_pts = [(-0.3, -0.04), (0.2, -0.055), (0.2, 0.06), (-0.3, 0.012)]
        hullp(m, [Tm(u, v, w) for (u, v) in blade_pts for w in (0.0, 0.0025)], blade)
        for i in range(25):
            u0 = -0.3 + i * 0.02
            vv = -0.04 - (u0 + 0.3) * 0.03
            poly(m, [Tm(u0, vv, 0.003), Tm(u0 + 0.02, vv - 0.0006, 0.003), Tm(u0 + 0.01, vv - 0.007, 0.003)], 'steelD', Tm(0, 0, 1))
        hp = [(0.19, -0.06), (0.32, -0.07), (0.34, 0.02), (0.3, 0.09), (0.18, 0.08)]
        hullp(m, [Tm(u, v, w) for (u, v) in hp for w in (-0.008, 0.012)], handle)
        hole = UK.circ(0.265, 0.01, 0.035, 0.022, n=10)
        poly(m, [Tm(u, v, 0.0125) for (u, v) in hole], 'woodD', Tm(0, 0, 1))
        for (u, v) in ((0.2, -0.03), (0.21, 0.04)):
            m.cy(Tm(u, v, 0.0105), 0.006, 0.005, 0.005, 'brass', seg=8, rot=(90, 0, 0) if up else (0, 0, 0), hull='none')


def tape_measure(m, x, y, z, deg=0.0, c='yellow'):
    """a tape measure: a rounded case, the belt clip, the lock button, the blade's hook"""
    with at(m, x, y, z, deg):
        hullp(m, [(u, v, h) for (u, v) in UK.rrect(-0.035, -0.035, 0.035, 0.035, 0.018) for h in (0.0, 0.03)], c)
        rc(m, 0.0, 0.0, 0.03, 0.022, 0.004, 'black', seg=12, ch=0.001)
        UH.cbox(K(m), 0.036, 0.042, -0.012, 0.012, 0.002, 0.026, 'chrome', ch=0.002)
        hullp(m, [(-0.036 - du, sv * 0.012, h) for du in (0.0, 0.006) for sv in (-1, 1) for h in (0.002, 0.008)], 'black', ink=False)


def socket_set(m, x, y, z, deg=0.0):
    """a socket set case: the blow-moulded case with its hinged lid open, the ratchet and a row of sockets in it"""
    with at(m, x, y, z, deg):
        bb(m, -0.2, 0.2, -0.07, 0.07, 0.0, 0.05, 'blue')
        flat_z(m, -0.19, 0.19, -0.065, 0.065, 0.053, 'black')
        for i in range(8):
            r = 0.009 + i * 0.0018
            xx = -0.17 + i * 0.04
            rc(m, xx, 0.03, 0.05, r, 0.03, 'chrome', seg=8, ch=0.002)
            poly(m, [(xx + math.cos(k / 6 * 2 * math.pi) * r * 0.6, 0.03 + math.sin(k / 6 * 2 * math.pi) * r * 0.6, 0.0805) for k in range(6)], 'black', (0, 0, 1))
        hullp(m, [(u, -0.03 + v, h) for (u, v) in ((-0.16, -0.008), (0.1, -0.01), (0.1, 0.01), (-0.16, 0.008)) for h in (0.05, 0.064)], 'chrome')
        rc(m, 0.12, -0.03, 0.05, 0.02, 0.016, 'chrome', seg=12, ch=0.003)
        hullp(m, [(xx, 0.07 + dy, zz) for xx in (-0.2, 0.2) for (dy, zz) in ((0.0, 0.05), (0.012, 0.05), (0.02, 0.18), (0.008, 0.18))], 'blue')
        txt(m, 'IRONHAND', 0.024, 0.0, 0.069, 0.11, 'label', face='y-', maxw=0.2)


def mug(m, x, y, z, c='cream', band_c='toolR', deg=0.0, coffee='woodD'):
    """a workshop mug: a slightly tapered body, a rim, a colour band, the loop handle, coffee inside"""
    with at(m, x, y, z, deg):
        rc(m, 0.0, 0.0, 0.0, 0.04, 0.095, c, seg=14, ch=0.006, r_top=0.042)
        band(m, 0.0, 0.0, 0.09, 0.037, 0.0425, 0.008, c, seg=14)
        disc(m, 0.0, 0.0, 0.085, 0.036, coffee, seg=14)
        m.cy((0.0, 0.0, 0.03), 0.0438, 0.0444, 0.024, band_c, seg=14, caps=False, hull='none')
        tube(m, [(0.038, 0.0, 0.078), (0.066, 0.0, 0.072), (0.07, 0.0, 0.045), (0.06, 0.0, 0.025), (0.038, 0.0, 0.022)], 0.008, c, seg=8)


def jar(m, x, y, z, r=0.045, h=0.13, lid='toolR', fill='brass', rnd=None):
    """a jam jar of screws: glass body (pale), a lid with a knurled rim, the screws and nuts heaped inside"""
    rnd = rnd or random.Random(7)
    rc(m, x, y, z, r, h * 0.8, 'glassC', seg=14, ch=r * 0.2)
    rc(m, x, y, z + h * 0.78, r * 0.82, h * 0.08, 'glassC', seg=14, ch=0.003)
    rc(m, x, y, z + h * 0.84, r * 0.86, h * 0.16, lid, seg=14, ch=0.004)
    for i in range(7):
        a = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(0, r * 0.55)
        t = i * 0.41 + 0.2
        ct, st = math.cos(t), math.sin(t)
        X.hullp(m, [(x + math.cos(a) * rr + dx * ct - dy * st, y + math.sin(a) * rr + dx * st + dy * ct, z + h * (0.1 + i * 0.07) + dz)
                    for dx in (-0.008, 0.008) for dy in (-0.008, 0.008) for dz in (0.0, 0.012)], fill if i % 2 else 'steel', ink=False)


def bucket(m, x, y, z, r=0.15, h=0.3, c='orange', handle='steel', fill=None, rim=None):
    """a pail: a tapered body with a rolled rim and a moulded ring, ears and the wire bail, optional contents"""
    rc(m, x, y, z, r * 0.84, h, c, seg=16, ch=0.008, r_top=r)
    band(m, x, y, z + h - 0.02, r - 0.004, r + 0.012, 0.022, rim or c, seg=16)
    band(m, x, y, z + h * 0.35, r * 0.9, r * 0.9 + 0.01, 0.014, rim or c, seg=16)
    if fill:
        disc(m, x, y, z + h - 0.03, r * 0.96, fill, seg=16)
    for s in (-1, 1):
        rod(m, (x + s * (r - 0.01), y, z + h - 0.06), (x + s * (r + 0.012), y, z + h - 0.06), 0.016, rim or c, seg=10, ch=0.003)
    pts = [(x + math.cos(a) * (r + 0.01), y, z + h - 0.045 + math.sin(a) * r * 0.95) for a in [math.pi * k / 10 for k in range(11)]]
    tube(m, pts, 0.004, handle, seg=6, ink=False)
