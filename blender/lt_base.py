"""INKBOLT kit-lecturehall ("College Lecture Theatre", map 55): palette and shared parts for lt_struct.py (walls,
windows with the campus outside, the screen run, gate, trail, hatch, stand, ceiling), lt_hall.py (the raked
seating: tier rows and aisle steps, the stage, its steps, the lectern, the demonstration bench, partitions) and
lt_foyer.py (the foyer: the brass orrery landmark, the gallery, the cafe kiosk, benches, display cases, plants).
Family module: fam_kit_lecturehall.py.

Look: an old university's big lecture theatre, mid-morning -- honey oak panelling to dado height under warm cream
plaster and blue-grey fabric acoustic panels, tall windows down the east side with the quad's trees outside, a deep
burgundy upholstered seat rake rising away from the stage, navy carpet, brass fittings; the projection screen over the
stage carries a robotics lecture slide. Normal scale (1 cell = 1 m), a 9 m ceiling.
"""
import math
import random

from mx_lib import *  # noqa: F401,F403
import mx_lib as X

FAM = 'kit-lecturehall'
PFX = 'KIT_LECTUREHALL_'
H = 9.0           # walls / ceiling
TIER = 0.45       # rise per seating tier
F = X.Fam(FAM, PFX, [
    # room (8 - 19)
    ('plaster', '#EFE4CC'), ('plasterD', '#D9CBAE'), ('oak', '#C08A4E'), ('oakL', '#D9A86A'), ('oakD', '#7E5328'),
    ('acou', '#7D8FA3'), ('acouD', '#5E6F82'), ('ceil', '#E8E1D2'), ('carpet', '#2E3B5E'), ('carpetL', '#46557A'),
    ('stone', '#C9C2B4'), ('stoneD', '#A39C8E'),
    # seats, fabric (20 - 23)
    ('seat', '#8E2B32'), ('seatD', '#651C23'), ('curtain', '#7A2630'), ('curtainD', '#561820'),
    # metal, glass (24 - 31)
    ('brass', '#D2A24A'), ('brassD', '#9A7330'), ('steel', '#A9B0B8'), ('steelD', '#5F666F'), ('black', '#1F2025'),
    ('glass', '#A7CFE0'), ('glassD', '#55798A'), ('chrome', '#DDE2E7'),
    # boards, screen, slide (32 - 41)
    ('chalk', '#2F4A3C'), ('chalkL', '#E9EEE6'), ('scrW', '#F4F3EE'), ('slideB', '#1E4F86'), ('slideL', '#4F9BD6'),
    ('slideO', '#E8892E'), ('slideY', '#F2C744'), ('slideG', '#4FA86A'), ('slideR', '#D24A3E'), ('navy', '#22304E'),
    # outside (42 - 49)
    ('sky', '#BFE0F2'), ('skyL', '#E3F1F8'), ('leaf', '#4E9A4C'), ('leafD', '#356F39'), ('lawn', '#7DBA5A'),
    ('brick', '#B5583F'), ('brickD', '#8C3F2D'), ('bark', '#6B4A30'),
    # misc (50 - 61)
    ('card', '#E7D7B5'), ('green', '#3E8E57'), ('cream', '#F4E9D2'), ('lampW', '#FFF3D4'),
    ('pot', '#B9653F'), ('potD', '#8D4A2C'), ('soil', '#4C3A2C'), ('marble', '#E4E0D8'), ('marbleD', '#B9B3A8'),
    ('crimson', '#B5303A'), ('gold', '#E3B84E'), ('teal2', '#2E8C86'),
])
TRIS = F.TRIS
new, make, make_glow = F.new, F.make, F.make_glow


def bb(m, x0, x1, y0, y1, z0, z1, c, ink=None, ch=None):
    """a chamfered box (24-point hull); outline only on parts over 25 cm"""
    if ink is None:
        ink = max(x1 - x0, y1 - y0, z1 - z0) > 0.25
    d = min(x1 - x0, y1 - y0, z1 - z0)
    return X.cbox(m, x0, x1, y0, y1, z0, z1, c, ch=ch if ch is not None else max(min(d * 0.15, 0.02), 0.002), ink=ink)


def rod(m, a, b, r, c, seg=10, ink=None, ch=None):
    a, b = Vector(a), Vector(b)
    d = b - a
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    old = m.parent
    m.parent = old @ Matrix.Translation(a) @ q.to_matrix().to_4x4()
    X.ccyl(m, 0.0, 0.0, 0.0, r, d.length, c, ch=ch if ch is not None else min(r, d.length) * 0.2, seg=seg, ink=r >= 0.03 if ink is None else ink)
    m.parent = old


def flat_y(m, x0, x1, y, z0, z1, c, face=-1):
    return poly(m, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], c, (0, face, 0))


def flat_z(m, x0, x1, y0, y1, z, c, face=1):
    return poly(m, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], c, (0, 0, face))


def theatre_seat(m, x, y, z, deg=0.0, up=False):
    """a fixed upholstered theatre seat facing +Y (toward the stage): the curved padded back on its steel stem, the
    tip-up pan (folded up when up=True), the oak armrests on their standards"""
    with at(m, x, y, z, deg):
        X.hullp(m, [(sx * w, yy, zz) for sx in (-1, 1) for (w, yy, zz) in ((0.24, -0.26, 0.42), (0.25, -0.3, 0.95), (0.22, -0.24, 1.0), (0.24, -0.2, 0.45))] + [(0.0, -0.31, 0.7), (0.0, -0.19, 0.7)], 'seat')
        X.hullp(m, [(sx * w, yy, zz) for sx in (-1, 1) for (w, yy, zz) in ((0.2, -0.32, 0.6), (0.2, -0.34, 0.9), (0.21, -0.3, 0.98))], 'seatD', ink=False)
        if up:
            X.hullp(m, [(sx * 0.22, yy, zz) for sx in (-1, 1) for (yy, zz) in ((-0.16, 0.38), (-0.12, 0.38), (-0.12, 0.8), (-0.16, 0.8))] + [(0.0, -0.11, 0.6)], 'seat')
        else:
            X.hullp(m, [(sx * 0.22, yy, zz) for sx in (-1, 1) for (yy, zz) in ((-0.2, 0.42), (0.22, 0.4), (0.22, 0.5), (-0.2, 0.52))] + [(0.0, 0.0, 0.53)], 'seat')
        for sx in (-1, 1):
            bb(m, sx * 0.27 - 0.025, sx * 0.27 + 0.025, -0.28, 0.12, 0.0, 0.62, 'steelD', ink=False)
            bb(m, sx * 0.27 - 0.03, sx * 0.27 + 0.03, -0.3, 0.2, 0.62, 0.67, 'oak', ink=False)
        rod(m, (0.0, -0.22, 0.0), (0.0, -0.22, 0.42), 0.035, 'steelD', ink=False)


def view(g, x0, x1, z0, z1, y, scene, face=-1):
    """paint a scene (x, z; entries polygon, colour, layer) clipped to the pane on the plane y"""
    win = UK.rect(x0, z0, x1, z1)
    for (pts, c, lv) in scene:
        q = UK.clip_convex(UK.ccw(pts), win)
        if q and abs(UK.area(q)) > 1e-5:
            poly(g, [(px, y + face * 0.003 * lv, pz) for (px, pz) in q], c, (0, face, 0))


def campus_scene(x0, x1, seed=0):
    """the quad outside (x in the pane's frame, z in metres): sky, the old brick range across the lawn with its
    windows and roofline, trees, the lawn"""
    rnd = random.Random(seed)
    out = [(UK.rect(x0 - 1, 0.0, x1 + 1, 12.0), 'sky', 0), (UK.rect(x0 - 1, 6.6, x1 + 1, 12.0), 'skyL', 1)]
    out.append((UK.rect(x0 - 1, 1.0, x1 + 1, 5.2), 'brick', 2))
    out.append((UK.rect(x0 - 1, 5.2, x1 + 1, 5.5), 'stone', 3))
    xx = math.floor(x0) - 1.0
    while xx < x1 + 1:
        for zz in (1.8, 3.6):
            out.append((UK.rect(xx + 0.3, zz, xx + 0.9, zz + 1.0), 'glassD', 3))
        xx += 1.5
    for k in range(int(x1 - x0) // 3 + 2):
        tx = x0 - 0.5 + k * 3.1 + rnd.uniform(-0.4, 0.4)
        out.append((UK.rect(tx - 0.12, 0.0, tx + 0.12, 3.0), 'bark', 4))
        out.append((UK.circ(tx, 4.0, 1.3, 1.1, n=10), 'leafD', 5))
        out.append((UK.circ(tx + 0.4, 4.4, 0.9, 0.8, n=10), 'leaf', 6))
    out.append((UK.rect(x0 - 1, 0.0, x1 + 1, 1.2), 'lawn', 7))
    return out
