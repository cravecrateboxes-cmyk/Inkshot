"""kit-hydrodam backdrop (placed by the theme's backdrop.build): the arch dam's face in 24 m segments (lift joints,
the drainage gallery portholes, the crest with its parapet and lamp posts), the spillway bays (piers, radial gates,
the chute with white water thundering down it, spray), the river in 40 m tiles, the canyon walls with pines, the
powerhouse roof over the hall, transmission towers leaving across the river (see hd_base.py)."""
import math

import nk_lib as N
from hd_base import kit
from hd_struct import pine

TAU = N.TAU
DAM_H = 84.0


def face_y(z):
    """the downstream face's profile: leaning back as it rises, flaring out toward its toe (the arch's curve in
    section), so the light rolls over it from the crest's shadow to the bright toe"""
    t = max(0.0, min(1.0, z / DAM_H))
    return 0.1 * z - 9.0 * (1.0 - t) ** 2.4


def _face_quad(k, x0, x1, z0, z1, c, dy=0.0):
    k.quad([(x0, face_y(z0) + dy, z0), (x1, face_y(z0) + dy, z0), (x1, face_y(z1) + dy, z1), (x0, face_y(z1) + dy, z1)], c, (0, -1, 0.15))


def _crest(k, W, lamps=True):
    """the crest road: the deck out over the face on corbels, its downstream parapet (coping, balusters between
    piers), the road surface, lamp posts with lantern heads every 6 m, the upstream parapet"""
    yc = face_y(DAM_H)
    k.bx(-W, W, yc - 1.4, yc + 8.0, DAM_H, DAM_H + 0.55, 'concL', ink=False)
    k.bx(-W, W, yc - 1.42, yc - 1.36, DAM_H - 0.25, DAM_H + 0.05, 'concD', ink=False)
    for i in range(8):        # corbels under the overhang
        x = -W + 1.5 + i * (2 * W - 3.0) / 7
        k.hull([(x - 0.35, yc - 1.36, DAM_H), (x + 0.35, yc - 1.36, DAM_H), (x - 0.35, yc + 0.02, DAM_H), (x + 0.35, yc + 0.02, DAM_H),
                (x - 0.3, yc + 0.02, DAM_H - 1.6), (x + 0.3, yc + 0.02, DAM_H - 1.6)], 'concS', ink=False)
    # the downstream parapet: piers with a coping, the balustrade between them
    k.bx(-W, W, yc - 1.4, yc - 1.0, DAM_H + 0.55, DAM_H + 0.75, 'concS', ink=False)
    k.bx(-W, W, yc - 1.45, yc - 0.95, DAM_H + 1.55, DAM_H + 1.72, 'concL', ink=False)
    for i in range(9):
        x = -W + i * W / 4
        k.bx(x - 0.3, x + 0.3, yc - 1.42, yc - 0.98, DAM_H + 0.75, DAM_H + 1.55, 'conc', ink=False)
    for i in range(24):
        x = -W + 0.5 + i * (2 * W - 1.0) / 23
        if any(abs(x - (-W + j * W / 4)) < 0.45 for j in range(9)):
            continue
        k.cylz(x, yc - 1.2, DAM_H + 0.75, DAM_H + 1.55, 0.09, 'concS', seg=5, ink=False)
    k.bx(-W, W, yc + 1.2, yc + 7.0, DAM_H + 0.55, DAM_H + 0.58, 'rubber', ink=False)
    k.bx(-W, W, yc + 7.0, yc + 7.6, DAM_H + 0.55, DAM_H + 1.6, 'conc', ink=False)
    if lamps:
        for i in range(4):
            x = -W + 3.0 + i * 6.0
            k.cylz(x, yc - 0.6, DAM_H + 0.55, DAM_H + 6.2, 0.11, 'steelD', seg=6, ink=False)
            k.cylz(x, yc - 0.6, DAM_H + 0.55, DAM_H + 1.1, 0.2, 'steelD', seg=6, ink=False)
            k.tube((x, yc - 0.6, DAM_H + 6.1), (x, yc + 0.5, DAM_H + 6.5), 0.05, 'steelD', seg=5, ink=False)
            k.hull([(x + dx, yc + 0.5 + dy, DAM_H + 6.05) for dx in (-0.22, 0.22) for dy in (-0.18, 0.18)] +
                   [(x + dx, yc + 0.5 + dy, DAM_H + 6.6) for dx in (-0.14, 0.14) for dy in (-0.12, 0.12)], 'steelD', ink=False)
            k.bx(x - 0.16, x + 0.16, yc + 0.36, yc + 0.64, DAM_H + 5.98, DAM_H + 6.05, 'lens', ink=False)


def dam_wall(k, spill=False):
    """a 24 m segment of the arch dam (front -Y, the river side): the downstream face curving out to its toe in
    lifts of 3 m, four buttresses standing out of it and dying into it toward the crest, the drainage gallery's
    portholes in two rows, rain and seepage streaks, the crest road on its corbels with a balustraded parapet and lamp
    posts; or a spillway bay: two round-nosed piers, the radial gate between them under its hoist house, the white
    water pouring over the ogee crest and down the curved chute in sheets and foam, spray over the plunge pool"""
    W = 12.0
    ZS = [-8.0, 0.0, 8.0, 18.0, 30.0, 44.0, 58.0, 70.0, 80.0, DAM_H]
    if not spill:
        # the face: horizontal lifts (two greys alternating in bands, as the pours weathered), joints between them
        for i in range(len(ZS) - 1):
            z0, z1 = ZS[i], ZS[i + 1]
            for j in range(4):
                x0, x1 = -W + j * W / 2, -W + (j + 1) * W / 2
                _face_quad(k, x0, x1, z0, z1, 'concD' if (i + j // 2) % 2 else 'concW')
        for z in range(3, int(DAM_H), 6):
            _face_quad(k, -W, W, z - 0.08, z + 0.08, 'rockD', dy=-0.03)
        rs = N.seeded(31)
        for i in range(7):        # seepage and rain streaks down from the gallery drains
            x = -W + 1.5 + i * (2 * W - 3.0) / 6 + rs.uniform(-0.8, 0.8)
            z1 = DAM_H - rs.uniform(6.0, 24.0)
            z0 = max(-6.0, z1 - rs.uniform(18.0, 40.0))
            w = rs.uniform(0.35, 1.0)
            k.quad([(x - w, face_y(z0) - 0.05, z0), (x + w, face_y(z0) - 0.05, z0), (x + w * 0.5, face_y(z1) - 0.05, z1), (x - w * 0.5, face_y(z1) - 0.05, z1)],
                   'concW', (0, -1, 0.15))
        # buttresses: wedges standing 3.5 m out at the toe, dying into the face at 64 m, lit on the sun side
        for xb in (-9.0, -3.0, 3.0, 9.0):
            pts = []
            for z, out in ((-8.0, 4.0), (10.0, 3.0), (34.0, 1.8), (64.0, 0.05)):
                y = face_y(z) + 0.02
                for dx in (-0.9, 0.9):
                    pts.append((xb + dx * (0.6 + 0.4 * out / 4.0), y + 0.3, z))
                    pts.append((xb + dx * (0.45 + 0.3 * out / 4.0), y - out, z))
            k.hull(pts, lambda f: 'concD' if f.normal.x > 0.3 else ('rockD' if f.normal.x < -0.3 else 'concS' if f.normal.z > 0.5 else 'concS'), ink=False)
        # the gallery portholes in two rows between the buttresses
        for z in (22.0, 46.0):
            for x in (-6.0, 0.0, 6.0):
                y = face_y(z) - 0.04
                k.quad([(x - 0.55, y, z), (x + 0.55, y, z), (x + 0.55, y + 0.12, z + 1.3), (x - 0.55, y + 0.12, z + 1.3)], 'hazK', (0, -1, 0.15))
                k.quad([(x - 0.45, y - 0.01, z - 3.5), (x + 0.45, y - 0.01, z - 3.5), (x + 0.35, y - 0.01, z), (x - 0.35, y - 0.01, z)], 'concW', (0, -1, 0.15))
        _crest(k, W)
    else:
        # two piers with rounded noses running down the face, the gate bay between them
        for sx in (-1, 1):
            x = sx * (W - 1.6)
            k.hull([(x + dx, face_y(z) + dy, z) for dx in (-1.6, 1.6) for dy in (-0.5, 9.0) for z in (-8.0, DAM_H + 4.0)], 'conc', ink=False)
            # the hoist house on the pier tops: walls, a pitched roof, a door
            k.bb(x - 1.8, x + 1.8, face_y(DAM_H) - 1.0, face_y(DAM_H) + 6.0, DAM_H + 4.0, DAM_H + 8.0, 'brick')
            k.hull([(x - 2.0, face_y(DAM_H) - 1.2, DAM_H + 8.0), (x + 2.0, face_y(DAM_H) - 1.2, DAM_H + 8.0), (x - 2.0, face_y(DAM_H) + 6.2, DAM_H + 8.0),
                    (x + 2.0, face_y(DAM_H) + 6.2, DAM_H + 8.0), (x - 2.0, face_y(DAM_H) + 2.5, DAM_H + 9.6), (x + 2.0, face_y(DAM_H) + 2.5, DAM_H + 9.6)],
                   lambda f: 'steelD' if f.normal.z > 0.2 else 'brickD')
            k.bx(x - 0.5, x + 0.5, face_y(DAM_H) - 1.03, face_y(DAM_H) - 1.0, DAM_H + 4.0, DAM_H + 6.2, 'steelD', ink=False)
        # the crest bridge over the bay between the hoist houses
        yc = face_y(DAM_H)
        k.bx(-W + 3.4, W - 3.4, yc - 1.0, yc + 7.0, DAM_H + 2.9, DAM_H + 3.5, 'concL', ink=False)
        k.bx(-W + 3.4, W - 3.4, yc - 1.05, yc - 0.85, DAM_H + 3.5, DAM_H + 4.6, 'galv', ink=False)
        # the radial gate (raised: the water runs under its lip): skin plate in strakes, ribs, the arms to the trunnions
        zg = DAM_H - 4.0
        for i in range(6):
            a0, a1 = -0.2 + i * 0.11, -0.2 + (i + 1) * 0.11
            r = 9.0
            ya, za = math.cos(a0) * -r, math.sin(a0) * r
            yb, zb = math.cos(a1) * -r, math.sin(a1) * r
            k.quad([(-W + 3.3, face_y(zg) + 9.0 + ya, zg + 3 + za), (W - 3.3, face_y(zg) + 9.0 + ya, zg + 3 + za),
                    (W - 3.3, face_y(zg) + 9.0 + yb, zg + 3 + zb), (-W + 3.3, face_y(zg) + 9.0 + yb, zg + 3 + zb)], 'craneY' if i % 2 else 'craneYD', (0, -1, 0))
        for sx in (-1, 1):
            k.tube((sx * (W - 3.5), face_y(zg) + 9.0, zg + 3.0), (sx * (W - 3.5), face_y(zg) + 1.2, zg + 2.0), 0.3, 'craneYD', seg=6, ink=False)
            k.tube((sx * (W - 3.5), face_y(zg) + 9.0, zg + 3.0), (sx * (W - 3.5), face_y(zg) + 0.6, zg + 4.6), 0.25, 'craneYD', seg=6, ink=False)
        # the chute and the water: the concrete ogee and chute, the water sheet over it in streaming bands, foam
        prof = [(DAM_H - 3.0, -0.6), (DAM_H - 8.0, 0.9), (60.0, 2.8), (36.0, 4.2), (14.0, 5.5), (0.0, 8.0), (-6.0, 13.0)]
        for (za, da), (zb, db) in zip(prof, prof[1:]):
            ya, yb = face_y(za) - da, face_y(zb) - db
            k.quad([(-W + 3.2, ya, za), (W - 3.2, ya, za), (W - 3.2, yb, zb), (-W + 3.2, yb, zb)], 'concD', (0, -1, 0.3))
            n = 8
            for j in range(n):
                x0 = -W + 3.2 + j * (2 * W - 6.4) / n
                x1 = x0 + (2 * W - 6.4) / n
                c = ['foam', 'waterL', 'foam', 'water', 'foam', 'waterL', 'foam', 'waterL'][(j + int(za / 7)) % 8]
                bump = 0.35 + 0.15 * ((j * 7 + int(za)) % 3)
                k.quad([(x0, ya - bump, za), (x1, ya - bump, za), (x1, yb - bump, zb), (x0, yb - bump, zb)], c, (0, -1, 0.3))
        rnd = N.seeded(11)
        for i in range(9):        # spray boiling up off the plunge pool
            x = rnd.uniform(-W + 3.5, W - 3.5)
            N.U.blob(k, rnd, (x, face_y(0) - 15.0 + rnd.uniform(-3, 3), rnd.uniform(-2.0, 5.0)), rnd.uniform(2.5, 5.0), 'foam', n=9, ink=False)


def river(k, seed):
    rnd = N.seeded(seed)
    N.grid_paint(k, -20.0, 20.0, -20.0, 20.0, 0.0, 5, 5, lambda i, j, u, w: ['water', 'waterD', 'water', 'waterL', 'water'][int(rnd.random() * 5)])
    for i in range(6):
        x, y = rnd.uniform(-18, 18), rnd.uniform(-18, 18)
        L = rnd.uniform(2.0, 5.0)
        k.quad([(x - L, y - 0.1, 0.02), (x + L, y - 0.1, 0.02), (x + L, y + 0.1, 0.02), (x - L, y + 0.1, 0.02)], 'foam', (0, 0, 1))


def cliff(k, seed):
    """a 20 m stretch of canyon wall (front -Y): stepped rock benches leaning back to 45 m, pines on the benches"""
    rnd = N.seeded(seed)
    pts = []
    for (z, yb) in ((-8.0, 0.0), (12.0, 3.0), (26.0, 7.0), (40.0, 13.0)):
        for x in (-10.0, -5.0, 0.0, 5.0, 10.0):
            jit = 0.0 if abs(x) > 9.9 else rnd.uniform(-1.5, 1.5)
            pts.append((x, yb + jit, z + (rnd.uniform(-2.0, 2.0) if abs(x) < 9.9 else 0.0)))
    pts += [(x, 22.0, z) for x in (-10.0, 10.0) for z in (-8.0, 40.0)]
    k.hull(pts, lambda f: 'pineD' if f.normal.z > 0.6 else ('pine' if f.normal.z > 0.35 else ('rockD' if f.calc_center_median().z < 10 else 'rock')), ink=False)
    for i in range(6):
        x = -8.5 + i * 3.4 + rnd.uniform(-1, 1)
        z = rnd.choice((12.0, 26.0, 40.0))
        yb = {12.0: 3.0, 26.0: 7.0, 40.0: 13.0}[z]
        pine(k, rnd, x, yb + 1.0, z - 0.5, rnd.uniform(6.0, 9.0), r=1.3)


def ridge(k, seed, W=220.0, Hm=110.0):
    """a far forested ridge line (front -Y) for the layers of the valley: a jagged crest over wooded flanks, bare rock
    near the top, flattened by the haze (no outline)"""
    rnd = N.seeded(seed)
    n = 9
    pts = []
    for i in range(n + 1):
        x = -W / 2 + i * W / n
        h = Hm * (0.55 + 0.45 * math.sin(i / n * math.pi)) * rnd.uniform(0.75, 1.1)
        pts += [(x, 0.0, -10.0), (x, 40.0 + rnd.uniform(-10, 10), h), (x, 120.0, -10.0)]
    k.hull(pts, lambda f: 'rockL' if f.calc_center_median().z > Hm * 0.75 else ('pine' if f.normal.z > 0.45 else 'pineD'), ink=False)


def ph_roof(k, sky):
    """an 8 x 8 m bay of the powerhouse roof seen from the yard: the roof slab with its edge, felt seams, a rooftop
    monitor with louvres (sky) or vents"""
    k.bx(-4.0, 4.0, -4.0, 4.0, 0.0, 0.3, 'concD', ink=False)
    for i in range(1, 4):
        y = -4.0 + i * 2.0
        k.quad([(-4.0, y - 0.03, 0.302), (4.0, y - 0.03, 0.302), (4.0, y + 0.03, 0.302), (-4.0, y + 0.03, 0.302)], 'rubber', (0, 0, 1))
    if sky:
        k.bx(-3.0, 3.0, -1.0, 1.0, 0.3, 1.6, 'steelD', ink=False)
        k.hull([(x, y, 1.6) for x in (-3.1, 3.1) for y in (-1.1, 1.1)] + [(x, 0.0, 2.2) for x in (-3.1, 3.1)], 'steel', ink=False)
        for i in range(6):
            x = -2.5 + i
            k.quad([(x - 0.35, -1.004, 0.5), (x + 0.35, -1.004, 0.5), (x + 0.35, -1.004, 1.4), (x - 0.35, -1.004, 1.4)], 'glass', (0, -1, 0))
    else:
        for x in (-2.0, 2.0):
            k.cylz(x, 0.0, 0.3, 1.2, 0.35, 'galv', seg=8, ink=False)
            k.cylz(x, 0.0, 1.2, 1.35, 0.5, 'galvD', seg=8, ink=False)


def far_pylon(k):
    """a transmission tower: four legs tapering to the waist, the cross arms with insulator strings, the peak"""
    for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        k.tube((sx * 3.0, sy * 3.0, 0.0), (sx * 0.9, sy * 0.9, 30.0), 0.2, 'galv', seg=4, ink=False)
    for z in (8.0, 16.0, 24.0):
        w = 3.0 - 2.1 * z / 30.0
        for s in range(4):
            a, b = [(-1, -1), (1, -1), (1, 1), (-1, 1)][s], [(-1, -1), (1, -1), (1, 1), (-1, 1)][(s + 1) % 4]
            k.tube((a[0] * w, a[1] * w, z), (b[0] * w, b[1] * w, z), 0.12, 'galvD', seg=4, ink=False)
            k.tube((a[0] * (w + 0.6), a[1] * (w + 0.6), z - 8.0), (b[0] * w, b[1] * w, z), 0.08, 'galvD', seg=3, ink=False)
    for z, L in ((26.0, 7.0), (31.0, 5.0)):
        k.tube((-L, 0.0, z), (L, 0.0, z), 0.22, 'galv', seg=4, ink=False)
        for x in (-L + 0.5, L - 0.5):
            k.tube((x, 0.0, z), (x, 0.0, z - 2.5), 0.15, 'porc', seg=5, ink=False)
    k.tube((0, 0, 30.0), (0, 0, 35.0), 0.25, 'galv', seg=4, ink=False)


def build_back(pal, ao):
    for spill in (False, True):
        k = kit(pal).begin(); k.edge_x = (-99, 99); dam_wall(k, spill); k.finish('Dam_Spill' if spill else 'Dam_Wall', ao=False)
    for v in range(2):
        k = kit(pal).begin(); k.edge_x = (-99, 99); k.edge_y = (-99, 99); river(k, 400 + v); k.finish('River_' + 'AB'[v], ao=False)
        k = kit(pal).begin(); cliff(k, 420 + v * 9); k.finish('Backdrop_Cliff_' + 'AB'[v], ao=False)
        k = kit(pal).begin(); k.edge_x = (-999, 999); ridge(k, 460 + v * 5); k.finish('Backdrop_Ridge_' + 'AB'[v], ao=False)
        k = kit(pal).begin(); k.edge_x = (-99, 99); k.edge_y = (-99, 99); ph_roof(k, v == 0); k.finish('PH_Roof' + ('' if v == 0 else '_B'), ao=False)
    k = kit(pal).begin(); far_pylon(k); k.finish('Pylon_Far', ao=False)
