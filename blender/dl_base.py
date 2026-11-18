"""INKBOLT kit-derelictlab ("Abandoned Robot Research Facility", map 57): palette and shared parts for dl_struct.py
(the decayed wall finish with its pipes and cable trays, the factory window run onto the overgrown grounds, wall art,
corners, the roof bays -- intact, half fallen in, stripped to the trusses -- gate, trail, hatch, stand), dl_robots.py
(the dormant prototypes: the titan in its assembly gantry, the walker, the tracked mech, humanoid soldier frames) and
dl_props.py (test bays, workbenches and parts racks, the archive shelving, consoles, drafting tables, rubble, fallen
roof slabs, rain puddles, saplings and weeds, the mezzanine stair). Family module: fam_kit_derelictlab.py.

Look: a research facility abandoned for twenty years, late morning. Daylight pours through the broken roof bays and
the tall factory windows onto dust, rubble and rain puddles; saplings and moss grow where the roof is open. Faded
institutional teal and cream paint peels off the concrete; hazard stripes have faded to ochre; the prototypes are
grey primer and dull olive with rust bleeding from their joints. Normal scale (1 cell = 1 m), a 10 m roof.
"""
import math
import random

from mx_lib import *  # noqa: F401,F403
import mx_lib as X

FAM = 'kit-derelictlab'
PFX = 'KIT_DERELICTLAB_'
H = 10.0
F = X.Fam(FAM, PFX, [
    # concrete, plaster, paint (8 - 19)
    ('conc', '#B6B2A8'), ('concD', '#8C887F'), ('concL', '#CFCBC0'), ('stain', '#7E7668'), ('tealP', '#4E8A82'), ('tealD', '#35635E'),
    ('cream', '#DCD2B8'), ('creamD', '#B9AE92'), ('plasterR', '#C6A88A'), ('dust', '#C4B79C'), ('dustD', '#A2967E'), ('grime', '#4E463D'),
    # metal (20 - 27)
    ('steel', '#8F969C'), ('steelD', '#4E555C'), ('rust', '#8E4F2E'), ('rustD', '#5E3524'), ('galv', '#A8AFB2'), ('black', '#26282C'),
    ('chrome', '#C9CED2'), ('cable', '#2E2A2A'),
    # prototypes (28 - 33)
    ('primer', '#8A8F8D'), ('primerD', '#5E6462'), ('olive', '#6D7350'), ('oliveD', '#4A4F37'), ('servo', '#3C3F44'), ('visor', '#2E4650'),
    # paint, hazard, signs (34 - 41)
    ('hazY', '#D7A940'), ('hazK', '#2B2A2A'), ('signR', '#B5463A'), ('signB', '#36577A'), ('paperY', '#E2D29C'),
    ('card', '#B89A6E'), ('cardD', '#8E7350'),
    # wood, glass, screens (42 - 47)
    ('wood', '#8A6A4A'), ('woodD', '#5E4632'), ('glass', '#9DBFCB'), ('glassD', '#4F6C77'), ('scrDead', '#1E2A2E'), ('lightSky', '#E7F1F4'),
    # nature, water (48 - 55)
    ('moss', '#6E8A3E'), ('mossD', '#4F6A2E'), ('leaf', '#79A048'), ('leafD', '#557A36'), ('leafL', '#A3C163'), ('bark', '#6B5642'),
    ('pool', '#5F7F86'), ('poolD', '#425E66'),
    # outside view (56 - 63)
    ('sky', '#B9D8EA'), ('skyL', '#DCEBF3'), ('farTree', '#5E8A4A'), ('farTreeD', '#40663A'), ('farBld', '#9A9C98'), ('lawn', '#7EA052'),
    ('brick', '#9E5A44'), ('fence', '#5D6660'),
])
TRIS = F.TRIS
new, make, make_glow = F.new, F.make, F.make_glow


def bb(m, x0, x1, y0, y1, z0, z1, c, ink=None, ch=None):
    """a chamfered box; outline only on parts over 25 cm; thin or small un-inked parts are plain boxes"""
    big = max(x1 - x0, y1 - y0, z1 - z0) > 0.25
    if ink is None:
        ink = big
    if not ink and (not big or min(x1 - x0, y1 - y0, z1 - z0) < 0.08):
        return m.bx(x0, x1, y0, y1, z0, z1, c, hull='none')
    d = min(x1 - x0, y1 - y0, z1 - z0)
    return X.cbox(m, x0, x1, y0, y1, z0, z1, c, ch=ch if ch is not None else max(min(d * 0.15, 0.025), 0.002), ink=ink)


def rod(m, a, b, r, c, seg=8, ink=None):
    """a round bar from a to b: chamfered and outlined when thick, a plain low-sided tube when thin"""
    a, b = Vector(a), Vector(b)
    d = b - a
    if d.length < 1e-5:
        return
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    old = m.parent
    m.parent = old @ Matrix.Translation(a) @ q.to_matrix().to_4x4()
    thick = r >= 0.04
    if ink is None:
        ink = thick
    if thick or ink:
        X.ccyl(m, 0.0, 0.0, 0.0, r, d.length, c, ch=min(r, d.length) * 0.2, seg=seg, ink=ink)
    else:
        m.cy((0, 0, 0), r, r, d.length, c, seg=min(seg, 6 if r > 0.015 else 4), hull='none', caps=r > 0.03)
    m.parent = old


def flat_y(m, x0, x1, y, z0, z1, c, face=-1):
    return poly(m, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], c, (0, face, 0))


def flat_x(m, x, y0, y1, z0, z1, c, face=1):
    return poly(m, [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], c, (face, 0, 0))


def flat_z(m, x0, x1, y0, y1, z, c, face=1):
    return poly(m, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], c, (0, 0, face))


def blob_pts(rnd, cx, cy, rx, ry, n=9, jag=0.25):
    return [(cx + math.cos(a) * rx * (1 + rnd.uniform(-jag, jag)), cy + math.sin(a) * ry * (1 + rnd.uniform(-jag, jag))) for a in [i / n * 2 * math.pi for i in range(n)]]


def patch_y(m, rnd, cx, cz, y, rx, rz, c, face=-1, n=9, jag=0.3):
    """an irregular flat patch on the plane y (peeled paint, a damp stain, moss)"""
    pts = blob_pts(rnd, cx, cz, rx, rz, n, jag)
    poly(m, [(x, y, z) for (x, z) in pts], c, (0, face, 0))


def patch_z(m, rnd, cx, cy, z, rx, ry, c, n=9, jag=0.3):
    pts = blob_pts(rnd, cx, cy, rx, ry, n, jag)
    poly(m, [(x, y, z) for (x, y) in pts], c, (0, 0, 1))


def chunk(m, rnd, cx, cy, cz, r, c, ink=False, flat=0.6):
    """a broken concrete chunk: an irregular faceted hull, flatter than tall"""
    pts = []
    for i in range(7):
        a = i / 7 * 2 * math.pi + rnd.uniform(-0.3, 0.3)
        rr = r * rnd.uniform(0.7, 1.1)
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr, cz + rnd.uniform(0.0, 0.05) * r))
        pts.append((cx + math.cos(a + 0.4) * rr * 0.7, cy + math.sin(a + 0.4) * rr * 0.7, cz + r * flat * rnd.uniform(0.7, 1.2)))
    return X.hullp(m, pts, c, ink=ink)


def rebar(m, rnd, a, n=3, L=0.8, c='rust'):
    """bent reinforcing bars sticking out of a broken edge at a"""
    for i in range(n):
        dx, dy = rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3)
        X.tube(m, [a, (a[0] + dx * 0.5, a[1] + dy * 0.5, a[2] + L * 0.5), (a[0] + dx, a[1] + dy, a[2] + L * rnd.uniform(0.6, 1.0))], 0.012, c, seg=4, ink=False)


def pframe(m, x0, x1, z0, z1, y, c, w=0.03, face=-1):
    for (a, b, za, zb) in ((x0, x1, z0, z0 + w), (x0, x1, z1 - w, z1), (x0, x0 + w, z0 + w, z1 - w), (x1 - w, x1, z0 + w, z1 - w)):
        flat_y(m, a, b, y, za, zb, c, face=face)


def hazard(m, x0, x1, z0, z1, y, n=6, a='hazY', b='hazK', face=-1):
    """faded diagonal hazard stripes on the plane y"""
    flat_y(m, x0, x1, y, z0, z1, b, face=face)
    w = (x1 - x0) / n
    for k in range(n):
        xa = x0 + k * w
        pts = [(xa, z0), (min(x1, xa + w * 0.5), z0), (min(x1, xa + w * 0.5 + (z1 - z0) * 0.6), z1), (min(x1, xa + (z1 - z0) * 0.6), z1)]
        pts = [(min(max(px, x0), x1), pz) for (px, pz) in pts]
        if abs(pts[1][0] - pts[0][0]) > 0.005:
            poly(m, [(px, y + face * 0.003, pz) for (px, pz) in pts], a, (0, face, 0))


def tuft(m, rnd, x, y, z, h, cols=('leaf', 'leafD', 'moss'), n=5, w=0.05):
    for i in range(n):
        a = i / n * math.pi + rnd.uniform(-0.3, 0.3)
        lean = rnd.uniform(0.05, 0.22) * h
        dx, dy = math.cos(a), math.sin(a)
        hh = h * rnd.uniform(0.6, 1.0)
        b0 = (x - dy * w, y + dx * w, z)
        b1 = (x + dy * w, y - dx * w, z)
        tip = (x + dx * lean, y + dy * lean, z + hh)
        c = cols[i % len(cols)]
        poly(m, [b0, b1, tip], c, (dx, dy, 0.3))
        poly(m, [b1, b0, tip], c, (-dx, -dy, 0.3))


# ---------------------------------------------------------------- robot parts (prototypes)
def limb(m, a, b, r0, r1, c, seg=10, ink=True):
    """a tapered armoured limb segment from a to b (a frustum, chamfered)"""
    a, b = Vector(a), Vector(b)
    d = b - a
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    old = m.parent
    m.parent = old @ Matrix.Translation(a) @ q.to_matrix().to_4x4()
    X.ccyl(m, 0.0, 0.0, 0.0, r0, d.length, c, ch=min(r0, r1) * 0.25, seg=seg, ink=ink, r_top=r1)
    m.parent = old


def joint(m, p, r, c='servo', axis='x', ink=False):
    """an actuator joint: a short drum across the axis with a bright hub cap"""
    x, y, z = p
    rot = {'x': (0, 90, 0), 'y': (90, 0, 0), 'z': (0, 0, 0)}[axis]
    m.cy((x, y, z), r, r, r * 1.1, c, seg=10, rot=rot, hull='none' if not ink else 'full')
    with at(m, x, y, z, rx=rot[0], ry=rot[1]):
        disc(m, 0.0, 0.0, r * 1.1 + 0.004, r * 0.55, 'chrome', seg=8)


def plate(m, pts, c, ink=True, bulge=0.04):
    """an armour plate: a softly faceted hull through the given corner points"""
    return X.soft_hull(m, pts, c, ink=ink, bulge=bulge)
