"""kit-uptown: the square's frame and the city round it. The Beaux-Arts blocks round the square are built as one
continuous facade: a rusticated ground floor (V-jointed courses, a granite plinth), the string course, two floors of
tall windows with depth (reveals, sashes, sills, architraves, pediments and keystones), the floor band, pilasters with
capitals, the main cornice (frieze, bed mouldings, corona, cymatium) and the slate mansard with its dormers, ridge
roll and chimneys. Every moulding is one profile (z, projection) shared by the straight modules (extruded), the
outer corners and building ends (lofted round the corner: the mouldings return) and the inner corners (lofted as an
L, mitred into the valley); the straight modules next to an inner corner stop their mouldings short so the corner
piece can mitre them.

Modules (1 m, the zone side faces -Y): Wall_Pier / _Door / _Lamp (fillers), Wall_Stop_L / _R (next to an inner
corner), Corner_Out (outer corners and the building ends at the side streets), Corner_In (inner corners), the boutique
bays (5 m: Bay_Jewel, Bay_Perfume, Bay_Bags, Bay_Cafe, Bay_Bank, Bay_Office), the side-street gaps (Wall_Gap,
Wall_Gap_Planter), the gate arch and its iron gate, the arcaded passage between the squares (TrailWall*, TrailEnd),
the service hatch, the marble stand, and the backdrop (the side streets running on, the mansion blocks, the domes,
the glass towers)."""
import math
import random

import nm_kit as N
import nm58_kit as X
from nm_kit import EMB

FR = -0.5           # the facade's wall plane (the zone side faces -Y)
BODY = 0.95         # the masonry's depth behind it
GTOP = 4.3          # the rusticated ground floor's top
WTOP = 13.55        # the masonry body's top (the mansard's lower slope meets the wall plane here)
RIDGE = 14.9


def _rustic():
    pts = [(0.0, 0.17), (0.4, 0.17), (0.46, 0.1)]
    for i in range(7):
        zc = 0.95 + i * 0.475
        pts += [(zc - 0.04, 0.1), (zc, 0.06), (zc + 0.04, 0.1)]
    pts.append((GTOP, 0.1))
    return pts


# profiles: [(z, projection beyond the wall plane), ...] bottom to top
RUSTIC = _rustic()
STRING = [(4.3, 0.16), (4.36, 0.2), (4.52, 0.2), (4.6, 0.34), (4.76, 0.34), (4.8, 0.28), (4.9, 0.28)]
FLOOR = [(8.05, 0.05), (8.1, 0.09), (8.3, 0.09), (8.35, 0.05)]
TOP = [(11.3, 0.03), (11.6, 0.03), (11.6, 0.06), (11.68, 0.1), (11.84, 0.13), (11.88, 0.2), (11.98, 0.24), (12.02, 0.5), (12.06, 0.62),
       (12.28, 0.64), (12.32, 0.7), (12.44, 0.76), (12.5, 0.76)]
MANSA = [(12.5, 0.58), (12.56, 0.55), (WTOP, 0.0)]
MANSB = [(WTOP, 0.0), (RIDGE, -0.75)]
BANDS = [(RUSTIC, 0.17, 'stoneM'), (STRING, 0.34, 'stoneL'), (FLOOR, 0.09, 'stoneL'), (TOP, 0.76, 'stoneL'), (MANSA, 0.58, 'slate')]


def _dedupe(pts):
    out = []
    for p in pts:
        if not out or abs(out[-1][0] - p[0]) > 1e-6 or abs(out[-1][1] - p[1]) > 1e-6:
            out.append(p)
    return out


PROFILE = _dedupe(RUSTIC + STRING + [(4.9, 0.0), (8.05, 0.0)] + FLOOR + [(8.35, 0.0), (11.3, 0.0)] + TOP + MANSA + [(RIDGE, -0.75)])


def noink(k):
    """no outline on anything drawn so far in this piece (far backdrop: the outline is too thin to see)"""
    k.flat.update(range(0, k.m.nshape + 1))


def zsel(spec):
    """colour by height: spec [(z_below, cell), ...] -> fn(z)"""
    def fn(z):
        for zm, c in spec:
            if z < zm:
                return c
        return spec[-1][1]
    return fn


def zcol(spec):
    """face colour by the face centre's height: spec [(z_below, cell), ...]"""
    sel = zsel(spec)
    return lambda f: sel(f.calc_center_median().z)


RUSTCOL = zcol([(0.42, 'granite'), (99, 'stoneM')])


def band(k, front, x0, x1, c, back=0.0, yf=FR, ink=True):
    """a horizontal moulding run: the profile front [(z, p), ...] extruded along X from x0 to x1, closed at the back
    at p = -back (0: against the wall face)"""
    pts = [(yf - p, z) for z, p in front]
    if abs(front[-1][1] + back) > 1e-6:
        pts.append((yf + back, front[-1][0]))
    if abs(front[0][1] + back) > 1e-6:
        pts.append((yf + back, front[0][0]))
    k.prism(pts, x0, x1, c, ink=ink)


def wall_holes(k, x0, x1, z0, z1, holes, c, y0=FR, y1=FR + BODY):
    """the masonry from x0..x1, z0..z1 with rectangular openings holes [(xa, xb, za, zb), ...]: plain blocks that share
    their corners (one welded wall)"""
    xs = sorted(set([x0, x1] + [h[0] for h in holes] + [h[1] for h in holes]))
    for xa, xb in zip(xs, xs[1:]):
        cut = sorted((h[2], h[3]) for h in holes if h[0] <= xa + 1e-6 and h[1] >= xb - 1e-6)
        z = z0
        for (ha, hb) in cut:
            if ha > z + 1e-6:
                k.rb(xa, xb, y0, y1, z, ha, c, ch=0.0, ink=False)
            z = max(z, hb)
        if z1 > z + 1e-6:
            k.rb(xa, xb, y0, y1, z, z1, c, ch=0.0, ink=False)


def win(k, x0, x1, z0, z1, depth=0.16, frame='ivory', glass='glassD', rv='stoneM', tran=0.72, mull=True, sill='stoneD', yf=FR, streak=True):
    """a window in an opening of the wall (the stone of the opening is its reveal): the pane at the back, the painted
    sash over it (stiles, rails, a mullion and transom: one set of bars 3 cm proud of the glass), a projecting sill,
    two light streaks on the glass"""
    yb = yf + depth
    k.polys([[(x0, yb, z0), (x1, yb, z0), (x1, yb, z1), (x0, yb, z1)]], glass, (0, -1, 0))
    ys = yb - 0.03
    xm = (x0 + x1) / 2
    zt = z0 + (z1 - z0) * tran
    q = lambda a, b, c, d: [(a, ys, c), (b, ys, c), (b, ys, d), (a, ys, d)]
    bars = [q(x0, x0 + 0.05, z0, z1), q(x1 - 0.05, x1, z0, z1), q(x0 + 0.05, x1 - 0.05, z0, z0 + 0.07), q(x0 + 0.05, x1 - 0.05, z1 - 0.05, z1)]
    if mull:
        bars += [q(xm - 0.02, xm + 0.02, z0 + 0.07, z1 - 0.05), q(x0 + 0.05, xm - 0.02, zt - 0.02, zt + 0.02), q(xm + 0.02, x1 - 0.05, zt - 0.02, zt + 0.02)]
    else:
        bars.append(q(x0 + 0.05, x1 - 0.05, zt - 0.02, zt + 0.02))
    k.polys(bars, frame, (0, -1, 0))
    # the bars' inner edges in shade: the sash's depth read from the side
    k.polys([[(x0 + 0.05, ys, z0 + 0.07), (x0 + 0.05, yb - 0.002, z0 + 0.07), (x0 + 0.05, yb - 0.002, z1 - 0.05), (x0 + 0.05, ys, z1 - 0.05)],
             [(x1 - 0.05, ys, z0 + 0.07), (x1 - 0.05, yb - 0.002, z0 + 0.07), (x1 - 0.05, yb - 0.002, z1 - 0.05), (x1 - 0.05, ys, z1 - 0.05)]], rv, (1, 0, 0))
    if sill:
        k.rb(x0 - 0.08, x1 + 0.08, yf - 0.07, yf, z0 - 0.07, z0, sill, ch=0.0, ink=False)
    if streak:
        w = (x1 - x0)
        ya = yb - 0.004
        k.polys([[(x0 + w * 0.12, ya, zt + 0.05), (x0 + w * 0.26, ya, zt + 0.05), (x0 + w * 0.4, ya, zt + 0.3), (x0 + w * 0.26, ya, zt + 0.3)],
                 [(xm + w * 0.08, ya, z0 + 0.25), (xm + w * 0.16, ya, z0 + 0.25), (xm + w * 0.3, ya, z0 + 0.62), (xm + w * 0.22, ya, z0 + 0.62)]],
                'glassW', (0, -1, 0))


def architrave(k, x0, x1, z0, z1, c='stoneL', w=0.09, d=0.035, yf=FR):
    """the raised frame round a window on the wall face (jambs and head)"""
    k.rb(x0 - w, x0, yf - d, yf, z0, z1 + w, c, ch=0.0, ink=False)
    k.rb(x1, x1 + w, yf - d, yf, z0, z1 + w, c, ch=0.0, ink=False)
    k.rb(x0, x1, yf - d, yf, z1, z1 + w, c, ch=0.0, ink=False)


def frame4(k, x0, x1, z0, z1, yf, t, d, c, face=-1):
    """four bars round an opening x0..x1, z0..z1 on a plane at yf (standing d proud toward the face side): plain
    bars that share their corners (one welded frame)"""
    s = -1 if face < 0 else 1
    ya, yb = sorted((yf, yf + s * d))
    k.rb(x0 - t, x1 + t, ya, yb, z1, z1 + t, c, ch=0.0, ink=False)
    k.rb(x0 - t, x1 + t, ya, yb, z0 - t, z0, c, ch=0.0, ink=False)
    k.rb(x0 - t, x0, ya, yb, z0, z1, c, ch=0.0, ink=False)
    k.rb(x1, x1 + t, ya, yb, z0, z1, c, ch=0.0, ink=False)


def candelabra(k, x, y, h, arms=2, z0=0.0, top=True):
    """a cast-iron lamp standard: the fluted base with its collar, the tapering shaft, the scrolled cross arm, a
    lantern on each arm (and one on top): base, glass, cap and finial (plain glass: nothing lit in the day)"""
    k.lathe([(0.0, 0.0), (0.2, 0.0), (0.2, 0.08), (0.15, 0.13), (0.14, 0.5), (0.1, 0.58), (0.0, 0.6)], 'iron', seg=8, x=x, y=y, z=z0, rib=(4, 0.08))
    k.lathe([(0.07, 0.58), (0.045, h - 0.4), (0.0, h - 0.3)], 'iron', seg=6, x=x, y=y, z=z0)
    k.lathe([(0.07, 0.94), (0.09, 0.98), (0.07, 1.02)], 'gilt', seg=6, x=x, y=y, z=z0, ink=False, caps=False)
    spots = []
    if arms:
        for s in (-1, 1):
            k.tube([(x, y, z0 + h - 0.55), (x + s * 0.3, y, z0 + h - 0.42), (x + s * 0.45, y, z0 + h - 0.5)], 0.02, 'iron', seg=4, ink=False)
            spots.append((x + s * 0.45, z0 + h - 0.58))
    if top:
        spots.append((x, z0 + h - 0.32))
    for (lx, lz) in spots:
        k.lathe([(0.03, 0.0), (0.09, 0.04), (0.11, 0.3), (0.13, 0.33), (0.0, 0.34)], lambda i: 'glass' if i < 2 else 'iron', seg=6, x=lx, y=y, z=lz)
        k.lathe([(0.0, 0.0), (0.035, 0.0), (0.0, 0.12)], 'gilt', seg=5, x=lx, y=y, z=lz + 0.34, ink=False)


def pediment(k, x0, x1, z, c='stoneL', yf=FR):
    """a triangular pediment over a window head at z: the bed cornice, the raking cornices, the tympanum"""
    xc = (x0 + x1) / 2
    k.rb(x0 - 0.2, x1 + 0.2, yf - 0.12, yf, z, z + 0.1, c, ch=0.02, ink=False)
    N.side_poly(k, [(x0 - 0.22, z + 0.1), (x0 - 0.1, z + 0.1), (xc, z + 0.41), (x1 + 0.1, z + 0.1), (x1 + 0.22, z + 0.1), (xc, z + 0.53)], yf - 0.12, yf - 0.003, c, ink=False)
    N.side_poly(k, [(x0 - 0.1, z + 0.1), (x1 + 0.1, z + 0.1), (xc, z + 0.41)], yf - 0.05, yf - 0.006, 'stoneM', ink=False)


def hood(k, x0, x1, z, c='stoneL', yf=FR):
    """a flat cornice hood over a window head at z, on two small scrolled consoles"""
    band(k, [(z, 0.035), (z + 0.03, 0.08), (z + 0.08, 0.1), (z + 0.11, 0.15), (z + 0.15, 0.15), (z + 0.17, 0.1)], x0 - 0.2, x1 + 0.2, c, yf=yf, ink=False)


def keystone(k, xc, z, c='stoneL', yf=FR):
    N.side_poly(k, [(xc - 0.07, z - 0.04), (xc + 0.07, z - 0.04), (xc + 0.1, z + 0.2), (xc - 0.1, z + 0.2)], yf - 0.065, yf - 0.003, c, ink=False)


def pilaster(k, x0, x1, z0, c='stoneL', yf=FR, half=None):
    """a flat pilaster (or the half at a module edge) with its capital under the frieze; the floor band runs across
    it"""
    x0 += 0.003 if half == 'l' else 0.0
    x1 -= 0.003 if half == 'r' else 0.0
    k.rb(x0, x1, yf - 0.05, yf - 0.003, z0, 11.1, c, ch=0.0, ink=False)
    ca, cb = x0 - (0.04 if half != 'l' else 0.0), x1 + (0.04 if half != 'r' else 0.0)
    k.rb(ca, cb, yf - 0.09, yf - 0.003, 11.1, 11.3, c, ch=0.01 if not half else 0.0, ink=False)


def grille(k, x0, x1, z0, z1, y, c='iron', step=0.14, w=0.018, face=-1):
    """a wrought-iron grille as one comb: the bottom bar and the uprights (one flat shape, many corners)"""
    n = max(2, int(round((x1 - x0) / step)))
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    pts = [(x0, z0), (x1, z0)]
    for i in range(n, -1, -1):
        xa, xb = max(x0, xs[i] - w / 2), min(x1, xs[i] + w / 2)
        pts += [(xb, z0 + 0.06 if i > 0 else z0), (xb, z1), (xa, z1), (xa, z0 + 0.06)] if i > 0 else [(xb, z1), (xa, z1)]
    pts = _dedupe([(round(a, 5), round(b, 5)) for a, b in pts])
    k.polys([[(px, y, pz) for px, pz in pts]], c, (0, face, 0))


def balcony(k, x0, x1, z=4.9, d=0.72, yf=FR):
    """a stone balcony on the string course: the slab, scrolled consoles under its overhang, an iron railing (the
    comb of uprights, mid and top rails, a medallion, ball finials) and its returns"""
    k.rb(x0, x1, yf - d, yf, z, z + 0.15, 'stoneL', ch=0.02, ink=False)
    n = 1
    for i in range(n + 1):
        x = x0 + 0.12 + (x1 - x0 - 0.24) * i / n
        k.prism([(yf - 0.3, z), (yf - d + 0.06, z), (yf - d + 0.08, z - 0.04), (yf - d + 0.13, z - 0.1), (yf - d + 0.12, z - 0.16), (yf - d + 0.2, z - 0.2),
                 (yf - 0.48, z - 0.24), (yf - 0.4, z - 0.32), (yf - 0.33, z - 0.36), (yf - 0.3, z - 0.36), (yf - 0.29, z - 0.3), (yf - 0.29, z - 0.1)],
                x - 0.05, x + 0.05, 'stoneL', ink=False)
    yr = yf - d + 0.06
    zt = z + 0.15
    grille(k, x0 + 0.06, x1 - 0.06, zt, zt + 0.92, yr, step=0.15)
    k.tube([(x0 + 0.05, yr, zt + 0.94), (x1 - 0.05, yr, zt + 0.94)], 0.026, 'iron', seg=6)
    k.tube([(x0 + 0.06, yr - 0.004, zt + 0.42), (x1 - 0.06, yr - 0.004, zt + 0.42)], 0.012, 'iron', seg=4, ink=False)
    xm = (x0 + x1) / 2
    for x in (x0 + 0.05, x1 - 0.05):
        k.cylr(x, yr, zt, 0.024, 1.0, 'iron', seg=8)
        k.tube([(x, yr, zt + 0.94), (x, yf + 0.02, zt + 0.94)], 0.022, 'iron', seg=6, ink=False)
        k.push(x, 0, 0)
        k.prism([(yr, zt + 0.06), (yf - 0.02, zt + 0.06), (yf - 0.02, zt + 0.92), (yr, zt + 0.92)], -0.008, 0.008, 'iron', ink=False)
        k.pop()


# ================================================================ the facade's upper part, top and bodies
def upper(k, x0, x1, wins, bay=False, cut=(0.0, 0.0)):
    """the floors over the ground floor from x0..x1: the masonry with its window openings (wins: [(xc, half), ...]),
    the windows, their architraves (floor 1: a pediment over the middle window and hoods over the others on a bay;
    floor 2: keystones), the string course, floor band, main cornice and mansard; cut (l, r): the projecting
    mouldings stop that far short of the module's ends (next to an inner corner)"""
    F1, F2 = (5.15, 7.45), (8.75, 10.55)
    holes = []
    for xc, hw in wins:
        holes.append((xc - hw, xc + hw) + F1)
        holes.append((xc - hw, xc + hw) + F2)
    wall_holes(k, x0, x1, GTOP, WTOP, holes, 'stoneL')
    for i, (xc, hw) in enumerate(wins):
        a, b = xc - hw, xc + hw
        win(k, a, b, F1[0], F1[1], tran=0.78)
        win(k, a, b, F2[0], F2[1], tran=0.74, streak=False, mull=False)
        architrave(k, a, b, F1[0], F1[1])
        if bay and abs(xc) < 0.01:
            pediment(k, a, b, F1[1] + 0.09)
        elif bay:
            hood(k, a, b, F1[1] + 0.09)
        keystone(k, xc, F2[1])
    for prof, P, c in BANDS[1:]:
        band(k, prof, x0 + (cut[0] and P), x1 - (cut[1] and P), c, ink=prof is not FLOOR)
    band(k, MANSB, x0, x1, 'slate', back=BODY)
    k.tube([(x0, FR + 0.75, RIDGE + 0.042), (x1, FR + 0.75, RIDGE + 0.042)], 0.04, 'ironL', seg=6, ink=False)


def ground_body(k, x0, x1, cut=(0.0, 0.0), z1=GTOP):
    """the rusticated ground floor (the V-jointed courses on a granite plinth) and the masonry behind it"""
    k.rb(x0, x1, FR, FR + BODY, 0.0, z1, 'stoneM', ch=0.0, ink=False)
    band(k, [q for q in RUSTIC if q[0] <= z1 + 1e-6], x0 + (cut[0] and 0.17), x1 - (cut[1] and 0.17), RUSTCOL)


def dormer(k, xc, w=0.5, round_top=False):
    """a dormer on the mansard: cheeks back into the slope, a window, a pediment (or a segmental hood)"""
    yf = FR - 0.35
    z0, z1 = 12.92, 14.2
    k.rb(xc - w, xc + w, yf, FR + 0.55, z0, z1, 'stoneL', ch=0.015)
    k.rb(xc - w + 0.12, xc + w - 0.12, yf - 0.006, yf, z0 + 0.12, z1 - 0.12, 'glassD', ch=0.0, ink=False)
    frame4(k, xc - w + 0.12, xc + w - 0.12, z0 + 0.12, z1 - 0.12, yf, 0.05, 0.035, 'ivory')
    if round_top:
        pts = [(xc + math.cos(math.pi * i / 10) * (w + 0.08), z1 + math.sin(math.pi * i / 10) * 0.4) for i in range(11)]
        N.side_poly(k, pts, yf - 0.06, FR + 0.4, 'slate')
    else:
        N.side_poly(k, [(xc - w - 0.12, z1 - 0.04), (xc + w + 0.12, z1 - 0.04), (xc + w + 0.12, z1), (xc, z1 + 0.42), (xc - w - 0.12, z1)], yf - 0.06, FR + 0.4,
                    'stoneL')


def chimney(k, x, y=FR + 0.95 - 0.36):
    k.rb(x - 0.5, x + 0.5, y - 0.18, y + 0.32, 13.9, 15.9, 'stoneD', ch=0.03)
    k.rb(x - 0.56, x + 0.56, y - 0.24, y + 0.38, 15.9, 16.05, 'stoneL', ch=0.02)


# ================================================================ fillers, stops, corners
def filler(k, name, ao, seed, kind='pier', cut=(0.0, 0.0)):
    """1 m of the facade's ground floor between bays (the upper floors are Upper_Pier, stacked on it by the wall
    chooser): the rusticated courses on the granite plinth; kind 'door': the residents' entrance (a panelled door in
    a moulded surround, the fanlight, the number); 'lamp': a wall lantern on a scrolled bracket; 'pier': a bronze
    plaque; cut (l, r): the rustication stops short of that end (next to an inner corner)"""
    k.begin()
    rnd = random.Random(seed)
    if kind == 'door':
        k.rb(-0.5, 0.5, FR, FR + BODY, 3.2, GTOP, 'stoneM', ch=0.0, ink=False)
        for (a, b) in ((-0.5, -0.38), (0.38, 0.5)):
            k.rb(a, b, FR, FR + BODY, 0.0, 3.2, 'stoneM', ch=0.0, ink=False)
        band(k, [(3.2, 0.1)] + [q for q in RUSTIC if q[0] > 3.2], -0.5 + (cut[0] and 0.17), 0.5 - (cut[1] and 0.17),
             RUSTCOL)
        for (a, b) in ((-0.5 + (cut[0] and 0.17), -0.38), (0.38, 0.5 - (cut[1] and 0.17))):
            band(k, [q for q in RUSTIC if q[0] <= 3.2] + [(3.2, 0.1)], a, b, RUSTCOL)
        # the door in its surround: the moulded architrave, the panelled leaf, the fanlight, the number, the step
        k.rb(-0.38, 0.38, FR - 0.02, FR + 0.25, 0.0, 0.12, 'granite', ch=0.02)
        k.rb(-0.38, -0.32, FR - 0.08, FR + 0.25, 0.12, 3.2, 'stoneL', ch=0.01)
        k.rb(0.32, 0.38, FR - 0.08, FR + 0.25, 0.12, 3.2, 'stoneL', ch=0.01)
        k.rb(-0.32, 0.32, FR + 0.2, FR + 0.25, 0.12, 3.15, 'wood', ch=0.0, ink=False)
        for (za, zb) in ((0.3, 1.2), (1.35, 2.45)):
            k.rb(-0.24, -0.03, FR + 0.17, FR + 0.2, za, zb, 'wood', ch=0.012, ink=False)
            k.rb(0.03, 0.24, FR + 0.17, FR + 0.2, za, zb, 'wood', ch=0.012, ink=False)
        k.rb(-0.32, 0.32, FR + 0.12, FR + 0.2, 2.6, 2.66, 'stoneL', ch=0.008, ink=False)
        pts = [(math.cos(math.pi * i / 10) * 0.28, 2.68 + math.sin(math.pi * i / 10) * 0.28) for i in range(11)]
        N.side_poly(k, pts, FR + 0.17, FR + 0.2, 'glassD', ink=False)
        for i in range(5):
            a = math.pi * (i + 0.5) / 5
            k.tube([(math.cos(a) * 0.04, FR + 0.165, 2.68 + math.sin(a) * 0.04), (math.cos(a) * 0.27, FR + 0.165, 2.68 + math.sin(a) * 0.27)], 0.008, 'gilt',
                   seg=4, ink=False)
        k.lathe([(0.0, 0.0), (0.03, 0.0), (0.035, 0.02), (0.0, 0.03)], 'gilt', seg=10, x=0.0, y=FR + 0.165, z=1.25, rot=(90, 0, 0), ink=False)
        k.rb(-0.12, 0.12, FR - 0.085, FR - 0.075, 2.98, 3.12, 'navy', ch=0.004, ink=False)
        k.text(str(rnd.choice((12, 14, 16, 18, 22))), 0.08, 0.0, FR - 0.089, 3.01, 'gilt', face='y-', font='serif')
    else:
        ground_body(k, -0.5, 0.5, cut)
        if kind == 'lamp':
            yb = FR - 0.1
            k.rb(-0.08, 0.08, yb - 0.02, yb + EMB, 2.7, 3.0, 'iron', ch=0.01)
            k.tube([(0.0, yb, 2.95), (0.0, yb - 0.3, 2.98), (0.0, yb - 0.42, 2.9)], 0.016, 'iron', seg=6)
            k.tube([(0.0, yb, 2.75), (0.0, yb - 0.2, 2.82), (0.0, yb - 0.3, 2.98)], 0.01, 'iron', seg=5, ink=False)
            X.ring(k, 0.0, yb - 0.18, 2.86, 0.05, 0.008, 'iron', seg=10, tseg=4, rot=(90, 0, 90))
            N.lamp_fixture(k, 0.0, yb - 0.42, 2.52, 'iron', 'glass', kind='lantern', s=1.6)
        else:
            yb = FR - 0.1
            k.rb(-0.2, 0.2, yb - 0.025, yb + EMB, 1.6, 1.9, 'bronze', ch=0.01, ink=False)
            k.rb(-0.17, 0.17, yb - 0.03, yb - 0.022, 1.63, 1.87, 'giltD', ch=0.003, ink=False)
            k.text(rnd.choice(('ATELIER', 'CABINET', 'SALON', 'MAISON')), 0.07, 0.0, yb - 0.034, 1.71, 'bronze', face='y-', font='display', maxw=0.3)
            for x in (-0.185, 0.185):
                for z in (1.615, 1.885):
                    k.cylr(x, yb - 0.025, z, 0.008, 0.006, 'gilt', seg=6, rot=(90, 0, 0), ink=False)
    k.finish(name, ao=ao)


def filler_upper(k, name, ao, cut=(0.0, 0.0)):
    """1 m of the facade's upper floors over a filler: a narrow window per floor with a Juliet rail on floor 1, half
    pilasters at the ends (none at a cut end), the cornice and mansard with a small round-headed dormer"""
    k.begin()
    upper(k, -0.5, 0.5, [(0.0, 0.22)], cut=cut)
    yr = FR - 0.18
    k.rb(-0.3, 0.3, yr - 0.02, FR, 5.0, 5.08, 'stoneL', ch=0.0, ink=False)
    grille(k, -0.28, 0.28, 5.08, 5.85, yr, step=0.09)
    k.tube([(-0.3, yr, 5.86), (0.3, yr, 5.86)], 0.018, 'iron', seg=6, ink=False)
    if not cut[0]:
        pilaster(k, -0.5, -0.38, 4.9, half='l')
    if not cut[1]:
        pilaster(k, 0.38, 0.5, 4.9, half='r')
    k.finish(name, ao=ao)


def ring_out(p):
    return [(-0.5, -0.5 - p), (0.5 + p, -0.5 - p), (0.5 + p, 0.5), (-0.5, 0.5)]


def ring_in(p, P):
    p = max(p, 0.004)
    return [(0.5, -0.5), (0.5 + P, -0.5), (0.5 + P, -0.5 - p), (0.5 + p, -0.5 - p), (0.5 + p, -0.5 - P), (0.5, -0.5 - P)]


def ring_valley(q):
    q = max(q, 0.004)
    return [(-0.5, -0.5), (0.5 - q, -0.5), (0.5 - q, -0.5 + q), (0.5, -0.5 + q), (0.5, 0.5), (-0.5, 0.5)]


PCOL = zsel([(0.42, 'granite'), (GTOP, 'stoneM'), (12.5, 'stoneL'), (99, 'slate')])


def _bandcol(prof, c):
    if prof is RUSTIC:
        return lambda zm: 'granite' if zm < 0.42 else 'stoneM'
    return lambda zm: c


def corners(k, ao):
    """Corner_Out: an outer corner (open to -Y and +X), also a building's end at a side street: every moulding
    lofted round the corner (the rusticated quoins, the string course, the cornice returning, the mansard hipped), the
    ridge roll turning. Corner_In: an inner corner (open toward +X, -Y): each projecting moulding lofted as an L,
    mitred into the valley, the mansard's upper slope filled to its valley, the ridge roll turning."""
    k.begin()
    N.loft_rings(k, [(z, ring_out(p)) for z, p in PROFILE], PCOL, ink=True, cap_top=True, cap_bottom=False)
    k.tube([(-0.5, FR + 0.75, RIDGE + 0.042), (-0.25, FR + 0.75, RIDGE + 0.042), (-0.25, 0.5, RIDGE + 0.042)], 0.04, 'ironL', seg=6, ink=False)
    # a lamp bracket on the quoin and the street name plate
    k.rb(-0.32, 0.12, -0.5 - 0.1 - 0.012, -0.5 - 0.1 + EMB, 3.0, 3.24, 'navy', ch=0.01, ink=False)
    k.rb(-0.3, 0.1, -0.5 - 0.1 - 0.016, -0.5 - 0.1 - 0.011, 3.02, 3.22, 'ivory', ch=0.003, ink=False)
    k.text('PLACE AURELIA', 0.085, -0.1, -0.5 - 0.1 - 0.019, 3.07, 'navy', face='y-', font='display', maxw=0.36)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, 4.5)
    k.finish('Corner_Out', ao=ao)
    k.begin()
    for prof, P, c in BANDS:
        N.loft_rings(k, [(z, ring_in(p, P)) for z, p in prof], _bandcol(prof, c),
                     ink=True, cap_top=True, cap_bottom=prof is not RUSTIC)
    mb = [(WTOP + (RIDGE - WTOP) * t / 4, -0.75 * t / 4) for t in range(5)]
    N.loft_rings(k, [(z, ring_valley(-p)) for z, p in mb], lambda zm: 'slate', ink=True, cap_top=True, cap_bottom=True)
    k.tube([(0.5, FR + 0.75, RIDGE + 0.042), (-0.25, FR + 0.75, RIDGE + 0.042), (-0.25, -0.5, RIDGE + 0.042)], 0.04, 'ironL', seg=6, ink=False)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, 4.5)
    k.finish('Corner_In', ao=ao)


# ================================================================ the boutique bays (5 m)
def emblem(k, kind, cx, cz, yf, s, c, cd):
    """a brand's little drawing (in a gilt oval cartouche): drawn in layers on a plane at yf facing -Y"""
    parts = [{'pts': X.circ(cx, cz, 0.21 * s, n=12, sz=1.18), 'c': 'gilt', 'sh': 'giltD'},
             {'pts': X.circ(cx, cz, 0.17 * s, n=12, sz=1.18), 'c': c, 'ink': False}]
    S = 0.16 * s
    if kind == 'ring':
        parts += [{'pts': X.circ(cx, cz - S * 0.3, S * 0.55, n=14), 'c': 'gilt', 'hi': 'ivory', 'out': 0.006},
                  {'pts': X.circ(cx, cz - S * 0.3, S * 0.36, n=14), 'c': c, 'ink': False},
                  {'pts': [(cx - S * 0.3, cz + S * 0.25), (cx + S * 0.3, cz + S * 0.25), (cx + S * 0.18, cz + S * 0.55), (cx - S * 0.18, cz + S * 0.55)],
                   'c': 'glassW', 'hi': 'white', 'sh': 'glass'},
                  {'pts': [(cx - S * 0.3, cz + S * 0.25), (cx + S * 0.3, cz + S * 0.25), (cx, cz + S * 0.02)], 'c': 'glass', 'hi': 'glassW'}]
    elif kind == 'bottle':
        parts += [{'pts': [(cx - S * 0.45, cz - S * 0.7), (cx + S * 0.45, cz - S * 0.7), (cx + S * 0.55, cz - S * 0.1), (cx + S * 0.3, cz + S * 0.2),
                           (cx - S * 0.3, cz + S * 0.2), (cx - S * 0.55, cz - S * 0.1)], 'c': 'glassW', 'hi': 'white', 'sh': 'glass'},
                  {'pts': [(cx - S * 0.12, cz + S * 0.2), (cx + S * 0.12, cz + S * 0.2), (cx + S * 0.12, cz + S * 0.4), (cx - S * 0.12, cz + S * 0.4)], 'c': 'gilt'},
                  {'pts': X.circ(cx, cz + S * 0.62, S * 0.24, n=10), 'c': 'gilt', 'hi': 'ivory'},
                  {'pts': [(cx - S * 0.3, cz - S * 0.45), (cx + S * 0.3, cz - S * 0.45), (cx + S * 0.3, cz - S * 0.2), (cx - S * 0.3, cz - S * 0.2)], 'c': cd,
                   'ink': False}]
    elif kind == 'bag':
        parts += [{'pts': [(cx - S * 0.65, cz - S * 0.6), (cx + S * 0.65, cz - S * 0.6), (cx + S * 0.5, cz + S * 0.2), (cx - S * 0.5, cz + S * 0.2)],
                   'c': 'blush', 'hi': 'ivory', 'sh': 'burgD'},
                  {'polys': [[(cx - S * 0.35, cz + S * 0.2), (cx - S * 0.25, cz + S * 0.2), (cx - S * 0.15, cz + S * 0.55), (cx - S * 0.25, cz + S * 0.6)],
                             [(cx + S * 0.25, cz + S * 0.2), (cx + S * 0.35, cz + S * 0.2), (cx + S * 0.25, cz + S * 0.6), (cx + S * 0.15, cz + S * 0.55)],
                             [(cx - S * 0.25, cz + S * 0.6), (cx - S * 0.15, cz + S * 0.55), (cx + S * 0.15, cz + S * 0.55), (cx + S * 0.25, cz + S * 0.6)]],
                   'c': 'gilt'},
                  {'pts': [(cx - S * 0.12, cz - S * 0.05), (cx + S * 0.12, cz - S * 0.05), (cx + S * 0.12, cz + S * 0.1), (cx - S * 0.12, cz + S * 0.1)], 'c': 'gilt'}]
    elif kind == 'cup':
        parts += [{'pts': [(cx - S * 0.5, cz - S * 0.2), (cx + S * 0.5, cz - S * 0.2), (cx + S * 0.38, cz - S * 0.6), (cx - S * 0.38, cz - S * 0.6)],
                   'c': 'ivory', 'hi': 'white', 'sh': 'linen'},
                  {'pts': X.circ(cx + S * 0.55, cz - S * 0.36, S * 0.16, n=10), 'c': 'ivory', 'ink': True},
                  {'pts': [(cx - S * 0.7, cz - S * 0.66), (cx + S * 0.7, cz - S * 0.66), (cx + S * 0.6, cz - S * 0.74), (cx - S * 0.6, cz - S * 0.74)], 'c': 'ivory'},
                  {'polys': [[(cx - S * 0.2 + d, cz - S * 0.1), (cx - S * 0.1 + d, cz - S * 0.1), (cx + d, cz + S * 0.3), (cx - S * 0.12 + d, cz + S * 0.55),
                              (cx - S * 0.2 + d, cz + S * 0.5), (cx - S * 0.1 + d, cz + S * 0.3)] for d in (0.0, S * 0.3)], 'c': 'linen', 'ink': False}]
    elif kind == 'temple':
        parts += [{'pts': [(cx - S * 0.7, cz + S * 0.25), (cx + S * 0.7, cz + S * 0.25), (cx, cz + S * 0.65)], 'c': 'ivory', 'sh': 'linen'},
                  {'polys': [[(cx + d - S * 0.08, cz - S * 0.45), (cx + d + S * 0.08, cz - S * 0.45), (cx + d + S * 0.08, cz + S * 0.2), (cx + d - S * 0.08, cz + S * 0.2)]
                             for d in (-S * 0.48, -S * 0.16, S * 0.16, S * 0.48)], 'c': 'ivory'},
                  {'pts': [(cx - S * 0.75, cz - S * 0.62), (cx + S * 0.75, cz - S * 0.62), (cx + S * 0.75, cz - S * 0.48), (cx - S * 0.75, cz - S * 0.48)],
                   'c': 'ivory', 'sh': 'linen'}]
    else:   # globe
        parts += [{'pts': X.circ(cx, cz, S * 0.62, n=16), 'c': 'bronzeV', 'hi': 'ivory', 'sh': 'emeraldD'},
                  {'polys': [[(cx - S * 0.62, cz - 0.004), (cx + S * 0.62, cz - 0.004), (cx + S * 0.62, cz + 0.004), (cx - S * 0.62, cz + 0.004)],
                             [(cx - 0.004, cz - S * 0.62), (cx + 0.004, cz - S * 0.62), (cx + 0.004, cz + S * 0.62), (cx - 0.004, cz + S * 0.62)]], 'c': 'gilt',
                   'ink': False},
                  {'pts': [(cx - S * 0.3, cz + S * 0.1), (cx - S * 0.05, cz + S * 0.4), (cx + S * 0.2, cz + S * 0.2), (cx + S * 0.05, cz - S * 0.25),
                           (cx - S * 0.25, cz - S * 0.2)], 'c': 'emerald', 'ink': False}]
    X.drawing(k, parts, yf)


def blade_sign(k, x, B):
    """the hanging sign on its scrolled iron bracket out from the pier: an oval board, the emblem on both faces"""
    y0 = FR - 0.1
    k.rb(x - 0.06, x + 0.06, y0 - 0.02, y0 + EMB, 2.93, 3.6, 'iron', ch=0.01)
    k.tube([(x, y0, 3.55), (x, y0 - 0.9, 3.55)], 0.018, 'iron', seg=6, ink=False)
    k.tube([(x, y0, 3.0), (x, y0 - 0.3, 3.3), (x, y0 - 0.55, 3.5), (x, y0 - 0.7, 3.55)], 0.011, 'iron', seg=5, ink=False)
    X.ring(k, x, y0 - 0.32, 3.42, 0.08, 0.01, 'iron', seg=8, tseg=3, rot=(90, 0, 90))
    for yy in (y0 - 0.28, y0 - 0.78):
        k.tube([(x, yy, 3.55), (x, yy, 3.42)], 0.006, 'iron', seg=4, ink=False)
    cy, cz = y0 - 0.53, 3.1
    k.push(x, cy, 90, z=cz)
    k.lathe([(0.0, -0.02), (0.3, -0.02), (0.33, 0.0), (0.3, 0.02), (0.0, 0.02)], 'gilt', seg=12, rot=(90, 0, 0), sx=1.0, sy=1.0, ink=False)
    k.pop()
    for face in (-1, 1):
        k.push(x, cy, 90 if face < 0 else -90, z=0)
        emblem(k, B['emblem'], 0.0, cz, -0.023, 1.15, B['c'], B['cd'])
        k.pop()


def display(k, kind, x0, x1, rnd, B):
    """the window display between the glazing bars and the dark shop inside, on the stall riser's top (z 0.75); no
    outline on these small things behind the bars"""
    n0 = k.m.nshape
    _display(k, kind, x0, x1, rnd, B)
    k.flat.update(range(n0 + 1, k.m.nshape + 1))


def _display(k, kind, x0, x1, rnd, B):
    z = 0.75
    yc = -0.4
    xs = [x0 + (x1 - x0) * f for f in (0.25, 0.5, 0.75)]
    if kind == 'jewel':
        for i, x in enumerate(xs[:2] if rnd.random() < 0.5 else xs[1:]):
            if i == 1:
                k.lathe([(0.0, 0.0), (0.1, 0.0), (0.1, 0.03), (0.04, 0.05), (0.035, 0.35), (0.09, 0.42), (0.13, 0.52), (0.1, 0.6), (0.05, 0.64),
                         (0.04, 0.7), (0.0, 0.72)], 'navy', seg=8, x=x, y=yc, z=z, sy=0.6)
                X.ring(k, x, yc - 0.01, z + 0.5, 0.1, 0.01, 'gilt', seg=10, tseg=3, rot=(70, 0, 0))
                k.lathe([(0.0, 0.0), (0.025, 0.0), (0.0, 0.04)], 'glassW', seg=6, x=x, y=yc - 0.09, z=z + 0.38, ink=False)
            else:
                k.rb(x - 0.11, x + 0.11, yc - 0.07, yc + 0.09, z, z + 0.1, 'navy', ch=0.012)
                k.rb(x - 0.1, x + 0.1, yc + 0.01, yc + 0.09, z + 0.1, z + 0.22, 'navy', ch=0.01, ink=False)
                X.ring(k, x, yc - 0.03, z + 0.13, 0.03, 0.007, 'gilt', seg=8, tseg=3, rot=(90, 0, 0))
                k.lathe([(0.0, 0.0), (0.012, 0.0), (0.0, 0.02)], 'glassW', seg=6, x=x, y=yc - 0.03, z=z + 0.16, ink=False)
    elif kind == 'perfume':
        for i, x in enumerate(xs):
            h = (0.12, 0.3, 0.18)[i]
            k.lathe([(0.0, 0.0), (0.14, 0.0), (0.14, 0.02), (0.03, 0.03), (0.03, h), (0.1, h + 0.01), (0.1, h + 0.03), (0.0, h + 0.03)], 'gilt', seg=8, x=x,
                    y=yc, z=z)
            zz = z + h + 0.03
            for j, (dx, s) in enumerate(((-0.04, 1.0), (0.05, 0.8))):
                k.lathe([(0.0, 0.0), (0.04 * s, 0.0), (0.05 * s, 0.05 * s), (0.035 * s, 0.1 * s), (0.012, 0.11 * s), (0.012, 0.13 * s), (0.0, 0.13 * s)],
                        'glassW' if j == 0 else B['c'], seg=8, x=x + dx, y=yc, z=zz)
                k.lathe([(0.0, 0.0), (0.025 * s, 0.0), (0.03 * s, 0.03), (0.0, 0.05 * s)], 'gilt', seg=8, x=x + dx, y=yc, z=zz + 0.13 * s, ink=False)
    elif kind == 'bags':
        for i, x in enumerate(xs[::2]):
            k.rb(x - 0.2, x + 0.2, yc - 0.12, yc + 0.12, z, z + 0.172 + 0.1 * i, 'marble', ch=0.015)
            zz = z + 0.172 + 0.1 * i
            c = ('burg', 'blush')[i]
            k.hull([(x - 0.16, yc - 0.05, zz), (x + 0.16, yc - 0.05, zz), (x - 0.16, yc + 0.05, zz), (x + 0.16, yc + 0.05, zz),
                    (x - 0.12, yc - 0.035, zz + 0.2), (x + 0.12, yc - 0.035, zz + 0.2), (x - 0.12, yc + 0.035, zz + 0.2), (x + 0.12, yc + 0.035, zz + 0.2),
                    (x - 0.14, yc - 0.05, zz + 0.1), (x + 0.14, yc + 0.05, zz + 0.1)], c)
            k.tube([(x - 0.08, yc, zz + 0.19), (x - 0.06, yc, zz + 0.3), (x + 0.06, yc, zz + 0.3), (x + 0.08, yc, zz + 0.19)], 0.008, 'gilt', seg=4)
            k.rb(x - 0.03, x + 0.03, yc - 0.042, yc - 0.03, zz + 0.12, zz + 0.16, 'gilt', ch=0.0, ink=False)
        x = xs[1]
        k.cylr(x, yc + 0.04, z, 0.012, 0.6, 'bronze', seg=6)
        k.lathe([(0.0, 0.0), (0.18, 0.0), (0.18, 0.012), (0.09, 0.02), (0.085, 0.1), (0.07, 0.12), (0.0, 0.125)], 'navy', seg=10, x=x, y=yc + 0.04,
                z=z + 0.6)
        k.lathe([(0.088, 0.03), (0.09, 0.045), (0.088, 0.06)], 'burg', seg=10, x=x, y=yc + 0.04, z=z + 0.6, ink=False, caps=False)
    elif kind == 'cafe':
        for i, x in enumerate(xs[:1]):
            k.lathe([(0.0, 0.0), (0.07, 0.0), (0.02, 0.02), (0.02, 0.14), (0.16, 0.15), (0.16, 0.165), (0.0, 0.165)], 'ivory', seg=10, x=x, y=yc, z=z)
            for j, (rr, hh, cc) in enumerate(((0.12, 0.07, 'blush'), (0.09, 0.06, 'cream'), (0.06, 0.05, 'bloom'))):
                zz = z + 0.165 + sum((0.07, 0.06, 0.05)[:j])
                k.lathe([(0.0, 0.0), (rr, 0.0), (rr, hh * 0.8), (rr * 0.85, hh), (0.0, hh)], cc if i == 0 else ('crate', 'cream', 'blush')[j], seg=10, x=x, y=yc,
                        z=zz, ink=j == 0)
        x = xs[1]
        x += 0.02
        k.rb(x - 0.2, x + 0.2, yc + 0.063, yc + 0.1, z, z + 0.55, 'menu', ch=0.0, ink=False)
        k.rb(x - 0.22, x + 0.22, yc + 0.05, yc + 0.11, z + 0.55, z + 0.59, 'wood', ch=0.0, ink=False)
        k.polys([[(x - 0.14, yc + 0.056, z + 0.42 - j * 0.07), (x + 0.12 - 0.04 * j, yc + 0.056, z + 0.42 - j * 0.07),
                  (x + 0.12 - 0.04 * j, yc + 0.056, z + 0.44 - j * 0.07), (x - 0.14, yc + 0.056, z + 0.44 - j * 0.07)] for j in range(5)], 'linen', (0, -1, 0))
    else:   # office: a potted palm and a bronze plaque
        x = xs[1]
        k.lathe([(0.0, 0.0), (0.14, 0.0), (0.18, 0.3), (0.19, 0.32), (0.0, 0.32)], 'navy', seg=12, x=x, y=yc, z=z)
        k.lathe([(0.17, 0.3), (0.195, 0.31), (0.195, 0.34), (0.17, 0.33)], 'gilt', seg=12, x=x, y=yc, z=z, ink=False, caps=False)
        import upgrade_shapes_e as UE
        fc = UE.leafcol('leaf3', 'leaf', 'leaf2')
        for j in range(5):
            a = j / 5 * 2 * math.pi
            UE.clump(k, rnd, (x + math.cos(a) * 0.12, yc + math.sin(a) * 0.06, z + 0.62 + 0.05 * (j % 2)), 0.13, fc, lobes=2, n=8, flat=0.6, ink=j == 0)
        k.tube([(x, yc, z + 0.3), (x + 0.02, yc, z + 0.62)], 0.02, 'trunk', seg=6)


BRANDS = {
    'Jewel': {'name': 'AURELIE', 'sub': 'JOAILLIER', 'font': 'serif', 'c': 'navy', 'cd': 'navyD', 'ca': 'navy', 'cb': 'cream', 'emblem': 'ring',
              'inside': 'navyD', 'display': 'jewel', 'door': 0.0},
    'Perfume': {'name': 'VERDANT', 'sub': 'PARFUMS DE PARIS', 'font': 'serif', 'c': 'emerald', 'cd': 'emeraldD', 'ca': 'emerald', 'cb': 'ivory',
                'emblem': 'bottle', 'inside': 'emeraldD', 'display': 'perfume', 'door': -1.2},
    'Bags': {'name': 'BORDEAUX', 'sub': 'MAROQUINIER', 'font': 'serif', 'c': 'burg', 'cd': 'burgD', 'ca': 'burg', 'cb': 'blush', 'emblem': 'bag',
             'inside': 'burgD', 'display': 'bags', 'door': 1.2},
    'Cafe': {'name': 'Cafe Lumiere', 'sub': 'PATISSERIE', 'font': 'script', 'c': 'umbr', 'cd': 'emeraldD', 'ca': 'umbr', 'cb': 'umbrS', 'emblem': 'cup',
             'inside': 'wood', 'display': 'cafe', 'door': 0.0},
    'Office': {'name': 'ATLAS', 'sub': 'CHAMBERS', 'font': 'serif', 'c': 'slateD', 'cd': 'iron', 'emblem': 'globe', 'inside': 'slateD',
               'display': 'office', 'door': 0.0},
}


def shopfront(k, B, rnd):
    """the boutique's front between the piers (x -2.05..2.05): granite step, the painted surround, the fascia with
    its gilt lettering and emblems, the stall risers with their panels, the display windows with bronze glazing bars,
    the transom lettering, the glass door in its recess with brass push bars and the fanlight number, the awning"""
    c, cd = B['c'], B['cd']
    k.rb(-2.05, 2.05, -0.72, -0.1, 0.0, 0.12, 'granite', ch=0.02)
    for s in (-1, 1):
        a, b = sorted((s * 2.05, s * 1.93))
        k.rb(a, b, -0.64, -0.1, 0.3, 3.55, c, ch=0.01, ink=False)
        k.rb(a - 0.02, b + 0.02, -0.66, -0.14, 3.08, 3.16, 'gilt', ch=0.008, ink=False)
        k.rb(a - 0.02, b + 0.02, -0.66, -0.14, 0.12, 0.3, cd, ch=0.01, ink=False)
    k.rb(-2.05, 2.05, -0.64, -0.1, 3.55, 4.24, c, ch=0.015)
    band(k, [(4.24, 0.16), (4.27, 0.2), (4.3, 0.2)], -2.05, 2.05, cd, ink=False)
    yf = -0.646
    k.rb(-1.5, 1.5, -0.644, -0.638, 3.6, 4.2, cd, ch=0.002, ink=False)
    k.text(B['name'], 0.3 if B['font'] != 'script' else 0.36, 0.0, yf - 0.002, 3.73, 'gilt', face='y-', font=B['font'], maxw=2.7)
    for s in (-1, 1):
        emblem(k, B['emblem'], s * 1.74, 3.9, -0.645, 1.0, c, cd)
    d0 = B['door']
    da, db = d0 - 0.5, d0 + 0.5
    spans = [(-1.93, da), (db, 1.93)]
    spans = [(a, b) for a, b in spans if b - a > 0.3]
    for si, (wa, wb) in enumerate(spans):
        k.rb(wa, wb, -0.6, -0.2, 0.12, 0.75, 'marble', ch=0.015, ink=False)
        frame4(k, wa + 0.12, wb - 0.12, 0.3, 0.6, -0.6, 0.03, 0.012, 'marbleV')
        k.rb(wa, wb, -0.2, -0.18, 0.75, 3.55, B['inside'], ch=0.0, ink=False)
        frame4(k, wa + 0.04, wb - 0.04, 0.79, 3.5, -0.6, 0.04, 0.03, 'bronze')
        k.rb(wa + 0.04, wb - 0.04, -0.63, -0.59, 2.73, 2.78, 'bronze', ch=0.006, ink=False)
        n = max(1, int((wb - wa) / 0.7))
        for i in range(1, n):
            x = wa + (wb - wa) * i / n
            k.rb(x - 0.02, x + 0.02, -0.63, -0.59, 2.78, 3.5, 'bronze', ch=0.004, ink=False)
        if si == len(spans) - 1:
            k.text(B['sub'], 0.09, (wa + wb) / 2, -0.204, 3.0, 'gilt', face='y-', font='display', maxw=(wb - wa) * 0.8)
        k.cylr((wa + wb) / 2, -0.4, 2.3, 0.006, 0.42, 'bronze', seg=4, ink=False)
        k.lathe([(0.0, 0.0), (0.12, 0.0), (0.06, 0.1), (0.0, 0.13)], 'gilt', seg=8, x=(wa + wb) / 2, y=-0.4, z=2.18, ink=False)
        if si == len(spans) - 1:
            display(k, B['display'], wa + 0.05, wb - 0.05, rnd, B)
    # the door: reveal, two glazed leaves with brass push bars, the fanlight with the number, a brass threshold
    for x in (da, db - 0.04):
        k.rb(x, x + 0.04, -0.62, -0.3, 0.12, 3.55, c, ch=0.006, ink=False)
    k.rb(da + 0.04, db - 0.04, -0.62, -0.3, 3.2, 3.55, c, ch=0.006, ink=False)
    k.rb(da + 0.04, db - 0.04, -0.32, -0.3, 2.96, 3.2, 'glassD', ch=0.0, ink=False)
    k.rb(da + 0.04, db - 0.04, -0.62, -0.34, 0.12, 0.135, 'gilt', ch=0.003, ink=False)
    for (xa, xb) in ((da + 0.04, d0 - 0.005), (d0 + 0.005, db - 0.04)):
        k.rb(xa, xb, -0.33, -0.3, 0.135, 2.96, 'glass', ch=0.0, ink=False)
        frame4(k, xa + 0.06, xb - 0.06, 0.3, 2.82, -0.33, 0.06, 0.03, cd)
        xm = (xa + xb) / 2 + (0.1 if xa > d0 - 0.1 else -0.1)
        k.tube([(xm, -0.37, 0.95), (xm, -0.42, 0.98), (xm, -0.42, 1.62), (xm, -0.37, 1.65)], 0.014, 'gilt', seg=6, ink=False)
    if 'ca' in B:
        X.awning(k, -1.95, 1.95, -0.64, 3.5, 1.05, 0.42, B['ca'], B['cb'], stripes=8, arms='bronze')


def bank_front(k, rnd):
    """the bank's front: granite steps, two fluted Doric columns in antis, the recessed bronze revolving door in its
    drum, bronze grilles each side, the granite entablature with the gilt name, a clock, the plaque"""
    k.rb(-2.05, 2.05, -1.05, -0.1, 0.0, 0.12, 'granite', ch=0.02)
    k.rb(-2.05, 2.05, -0.8, -0.1, 0.12, 0.24, 'granite', ch=0.02)
    k.rb(-2.05, 2.05, -0.3, -0.1, 0.24, 3.55, 'granite', ch=0.0, ink=False)
    for x in (-1.3, 1.3):
        k.lathe([(0.0, 0.0), (0.26, 0.0), (0.26, 0.08), (0.22, 0.12), (0.2, 0.2), (0.17, 3.0), (0.2, 3.08), (0.25, 3.14), (0.25, 3.2), (0.0, 3.2)],
                lambda i: 'granite' if i in (0, 1, 7, 8) else 'stoneL', seg=16, x=x, y=-0.62, z=0.24, rib=(16, 0.012))
        k.rb(x - 0.28, x + 0.28, -0.9, -0.34, 3.44, 3.55, 'granite', ch=0.015, ink=False)
    for s in (-1, 1):
        a, b = sorted((s * 1.98, s * 1.62))
        k.rb(a, b, -0.34, -0.3, 0.24, 3.4, 'slateD', ch=0.0, ink=False)
        grille(k, a + 0.03, b - 0.03, 0.3, 3.3, -0.345, 'bronze', step=0.07, w=0.014)
        k.rb(a + 0.01, b - 0.01, -0.36, -0.34, 3.3, 3.36, 'bronze', ch=0.0, ink=False)
        k.rb(a + 0.01, b - 0.01, -0.36, -0.34, 0.243, 0.3, 'bronze', ch=0.0, ink=False)
    # the revolving door: the drum (canopy, floor ring), three glazed wings
    k.lathe([(0.0, 0.0), (0.72, 0.0), (0.72, 0.06), (0.0, 0.06)], 'bronze', seg=20, x=0.0, y=-0.45, z=2.71)
    k.lathe([(0.74, 0.0), (0.78, 0.0), (0.78, 0.5), (0.74, 0.5)], 'bronze', seg=20, x=0.0, y=-0.45, z=2.7, caps=False)
    k.lathe([(0.0, 0.0), (0.7, 0.0), (0.7, 0.03), (0.0, 0.03)], 'gilt', seg=20, x=0.0, y=-0.45, z=0.243, ink=False)
    k.cylr(0.0, -0.45, 0.24, 0.04, 2.46, 'bronze', seg=8)
    for i in range(3):
        a = math.radians(30 + 120 * i)
        k.push(0.0, -0.45, math.degrees(a), z=0.0)
        k.rb(0.046, 0.68, -0.015, 0.015, 0.32, 2.64, 'glass', ch=0.0, ink=False)
        k.rb(0.04, 0.7, -0.025, 0.025, 0.27, 0.36, 'bronze', ch=0.005, ink=False)
        k.rb(0.04, 0.7, -0.025, 0.025, 2.6, 2.68, 'bronze', ch=0.005, ink=False)
        k.rb(0.64, 0.7, -0.025, 0.025, 0.36, 2.6, 'bronze', ch=0.005, ink=False)
        k.tube([(0.3, -0.03, 1.1), (0.55, -0.03, 1.1)], 0.012, 'gilt', seg=5, ink=False)
        k.pop()
    for x in (-0.78, 0.78):
        k.rb(x - 0.02, x + 0.02, -0.36, -0.3, 0.24, 3.4, 'bronze', ch=0.004, ink=False)
    k.rb(-2.05, 2.05, -0.9, -0.1, 3.55, 4.24, 'granite', ch=0.02)
    band(k, [(4.24, 0.42), (4.27, 0.46), (4.3, 0.46)], -2.05, 2.05, 'granite')
    k.text('MERIDIAN BANK', 0.26, 0.0, -0.905, 3.74, 'gilt', face='y-', font='serif', maxw=3.4)
    # the clock over the drum
    k.lathe([(0.0, 0.0), (0.26, 0.0), (0.28, 0.03), (0.26, 0.06), (0.0, 0.06)], 'gilt', seg=20, x=0.0, y=-0.36, z=3.15, rot=(90, 0, 0))
    k.cylr(0.0, -0.426, 3.15, 0.22, 0.006, 'ivory', seg=20, rot=(90, 0, 0), ink=False)
    tk = []
    for i in range(12):
        a = i / 12 * 2 * math.pi
        sa, ca = math.sin(a), math.cos(a)
        tk.append([(sa * 0.16 - ca * 0.008, -0.437, 3.15 + ca * 0.16 + sa * 0.008), (sa * 0.16 + ca * 0.008, -0.437, 3.15 + ca * 0.16 - sa * 0.008),
                   (sa * 0.2 + ca * 0.008, -0.437, 3.15 + ca * 0.2 - sa * 0.008), (sa * 0.2 - ca * 0.008, -0.437, 3.15 + ca * 0.2 + sa * 0.008)])
    k.polys(tk, 'ink', (0, -1, 0))
    k.tube([(0.0, -0.44, 3.15), (0.08, -0.44, 3.26)], 0.008, 'ink', seg=4, ink=False)
    k.tube([(0.0, -0.442, 3.15), (-0.13, -0.442, 3.12)], 0.006, 'ink', seg=4, ink=False)
    k.rb(1.55, 1.95, -0.65, -0.62, 1.4, 1.8, 'bronze', ch=0.006, ink=False)
    k.text('EST. 1888', 0.07, 1.75, -0.653, 1.56, 'gilt', face='y-', font='display', maxw=0.34)


def office_front(k, rnd):
    """the office entrance: a glass and iron marquise canopy on scrolled brackets, bronze double doors, side lights
    with a directory board and potted palms, the building's name in bronze letters"""
    B = BRANDS['Office']
    shopfront(k, B, rnd)
    # the marquise: an iron frame sloping out, glazed panels, a fringe of scallops, scrolled brackets to the piers
    z = 3.5
    pts = [(-0.64, z + 0.04), (-1.7, z - 0.18), (-1.7, z - 0.24), (-0.64, z - 0.04)]
    k.prism(pts, -2.0, 2.0, 'iron')
    k.prism([(-0.66, z + 0.06), (-0.9, z + 0.012), (-1.17, z - 0.044), (-1.43, z - 0.098), (-1.68, z - 0.15), (-1.68, z - 0.13), (-1.43, z - 0.078),
             (-1.17, z - 0.024), (-0.9, z + 0.032), (-0.66, z + 0.08), (-0.64, z + 0.08), (-0.64, z + 0.06)], -1.95, 1.95, 'glassW', ink=False)
    for i in range(1, 9):
        x = -1.9 + i * 0.475
        k.tube([(x, -0.66, z + 0.09), (x, -1.68, z - 0.12)], 0.012, 'iron', seg=4, ink=False)
    pts = [(-2.0, z - 0.24)]
    for i in range(16):
        x = -2.0 + 4.0 * (i + 0.5) / 16
        pts += [(x - 0.06, z - 0.24), (x, z - 0.36), (x + 0.06, z - 0.24)]
    pts.append((2.0, z - 0.24))
    k.polys([[(px, -1.705, pz) for px, pz in [(-2.0, z - 0.18)] + pts + [(2.0, z - 0.18)]]], 'iron', (0, -1, 0))
    for x in (-1.95, 1.95):
        k.tube([(x, -0.64, 2.6), (x, -0.9, 2.9), (x, -1.3, 3.2), (x, -1.7, z - 0.22)], 0.018, 'iron', seg=6)
        X.ring(k, x, -0.86, 3.12, 0.12, 0.012, 'iron', seg=12, tseg=4, rot=(90, 0, 90))
    # the directory board on the right stall riser's place
    # the directory board: a bronze frame, the ivory board, the gilt globe, the tenants' name bars, the title
    yd = -0.62
    frame4(k, 1.1, 1.78, 1.05, 2.15, yd, 0.04, 0.03, 'bronze')
    k.rb(1.1, 1.78, yd - 0.006, yd, 1.05, 2.15, 'ivory', ch=0.0, ink=False)
    k.rb(1.1, 1.78, yd - 0.009, yd - 0.006, 1.05, 1.27, 'navy', ch=0.0, ink=False)
    k.text('DIRECTORY', 0.12, 1.44, yd - 0.012, 1.1, 'gilt', face='y-', font='display', maxw=0.6)
    k.polys([[(1.16, yd - 0.0095, 1.33 + 0.1 * i), (1.72 - 0.06 * (i % 3), yd - 0.0095, 1.33 + 0.1 * i), (1.72 - 0.06 * (i % 3), yd - 0.0095, 1.37 + 0.1 * i),
              (1.16, yd - 0.0095, 1.37 + 0.1 * i)] for i in range(6)], 'navy', (0, -1, 0))
    X.drawing(k, [{'pts': X.circ(1.44, 2.02, 0.07, n=12), 'c': 'gilt', 'hi': 'ivory', 'sh': 'giltD'}], yd - 0.0095)


def bay(k, name, ao, seed, kind):
    """a 5 m bay of the facade's ground floor: a boutique, the café, the bank or an office entrance between two
    rusticated piers, a blade sign on the right pier (the floors above are Upper_Bay, stacked on it)"""
    k.begin()
    rnd = random.Random(seed)
    for (a, b) in ((-2.5, -2.05), (2.05, 2.5)):
        ground_body(k, a, b)
    if kind == 'Bank':
        bank_front(k, rnd)
    elif kind == 'Office':
        office_front(k, rnd)
    else:
        B = BRANDS[kind]
        shopfront(k, B, rnd)
    k.finish(name, ao=ao)


def bay_upper(k, name, ao):
    """the floors over a 5 m bay: three windows per floor (a pediment over the middle one and hoods over the others on
    floor 1, keystones on floor 2), the balcony on floor 1, pilasters, the frieze's garlands, the cornice, the mansard
    with its dormers (the middle one round-headed) and a chimney stack"""
    k.begin()
    upper(k, -2.5, 2.5, [(-1.65, 0.45), (0.0, 0.45), (1.65, 0.45)], bay=True)
    balcony(k, -2.42, 2.42)
    for x in (-0.825, 0.825):
        pilaster(k, x - 0.12, x + 0.12, 5.05)
    pilaster(k, -2.5, -2.38, 5.05, half='l')
    pilaster(k, 2.38, 2.5, 5.05, half='r')
    for x in (-1.65, 1.65):
        dormer(k, x, 0.42, round_top=x > 0)
    chimney(k, 0.0)
    k.finish(name, ao=ao)


def bays(k, ao):
    for i, kind in enumerate(('Jewel', 'Bags', 'Cafe', 'Bank', 'Office')):
        bay(k, 'Bay_' + kind, ao, 31 + i * 7, kind)
    bay_upper(k, 'Upper_Bay', ao)


def fillers(k, ao):
    filler(k, 'Wall_Pier', ao, 3, 'pier')
    filler(k, 'Wall_Door', ao, 5, 'door')
    filler(k, 'Wall_Lamp', ao, 7, 'lamp')
    filler(k, 'Wall_Stop_L', ao, 9, 'pier', cut=(1.0, 0.0))
    filler(k, 'Wall_Stop_R', ao, 11, 'pier', cut=(0.0, 1.0))
    filler_upper(k, 'Upper_Pier', ao)
    filler_upper(k, 'Upper_Stop_L', ao, cut=(1.0, 0.0))
    filler_upper(k, 'Upper_Stop_R', ao, cut=(0.0, 1.0))


# ================================================================ the side-street gaps
def gap(k, name, ao, seed, planter=False):
    """1 m of the line across a side street's mouth: the kerb of the square's paving, a cast bollard with gilt
    collars and the chain swung to the next; or a long stone planter of clipped box and flowers"""
    k.begin()
    rnd = random.Random(seed)
    k.rb(-0.497, 0.497, 0.36, 0.497, -0.012, 0.03, 'granite', ch=0.008, ink=False)   # its foot under the paving, its ends and back clear of the next piece's
    if planter:
        k.rb(-0.46, 0.46, -0.32, 0.32, -0.012, 0.56, 'stoneL', ch=0.03)
        k.rb(-0.497, 0.497, -0.36, 0.36, 0.5, 0.6, 'stoneM', ch=0.02)
        k.rb(-0.42, 0.42, -0.28, 0.28, 0.59, 0.612, 'soil', ch=0.004, ink=False)
        frame4(k, -0.34, 0.34, 0.12, 0.42, -0.32, 0.03, 0.012, 'stoneM')
        import upgrade_shapes_e as UE
        fc = UE.leafcol('leaf3', 'leaf', 'leaf2')
        for j in range(2):
            UE.clump(k, rnd, (-0.2 + j * 0.4, rnd.uniform(-0.05, 0.05), 0.8), 0.26, fc, lobes=3, n=9, flat=0.7, ink=True)
        for j in range(5):
            x, y = rnd.uniform(-0.38, 0.38), rnd.choice((-0.2, 0.2)) + rnd.uniform(-0.04, 0.04)
            k.lathe([(0.0, 0.0), (0.04, 0.02), (0.05, 0.05), (0.0, 0.07)], rnd.choice(('bloom', 'bloomY', 'ivory')), seg=6, x=x, y=y, z=0.7, ink=False)
    else:
        X.bollard(k, 0.0, 0.0, 'iron', 'gilt', h=0.95, r=0.1, seg=8)
        for z in (0.34,):
            k.lathe([(0.105, z - 0.015), (0.115, z), (0.105, z + 0.015)], 'gilt', seg=12, x=0.0, y=0.0, ink=False, caps=False)
        for s in (-1, 1):
            X.ring(k, s * 0.1, 0.0, 0.78, 0.025, 0.008, 'iron', seg=8, tseg=4, rot=(0, 90, 0))
            k.rope((s * 0.12, 0.0, 0.78), (s * 0.5, 0.0, 0.62), 0.04, 0.012, 'iron', n=5, seg=4)
    k.finish(name, ao=ao)


def gaps(k, ao):
    gap(k, 'Wall_Gap', ao, 3)
    gap(k, 'Wall_Gap_Planter', ao, 5, planter=True)


# ================================================================ the gate arch
def gate(k, ao):
    """GateFrame (half width 2.5, deep piers to take the facade's mouldings): a triumphal gateway, rusticated piers
    with niches and urns, the round arch with its archivolt and keystone, the entablature, the attic with the
    passage's name, a gilt cartouche and urns on top; the iron gate (GateShutter) under the arch"""
    k.begin()
    Y0, Y1 = -1.35, 0.55
    OW, SP, TOPZ = 1.5, 4.2, 15.2
    pts = [(-2.5, 0.0), (-2.5, TOPZ), (2.5, TOPZ), (2.5, 0.0), (OW, 0.0), (OW, SP)]
    for i in range(1, 16):
        a = math.pi * i / 16
        pts.append((math.cos(a) * OW, SP + math.sin(a) * OW))
    pts += [(-OW, SP), (-OW, 0.0)]
    N.side_poly(k, pts, Y0 + 0.1, Y1, zcol([(GTOP, 'stoneM'), (99, 'stoneL')]))
    # the piers' rusticated faces, both sides (front and back)
    for face in (-1, 1):
        yf = Y0 + 0.1 if face < 0 else Y1
        for (a, b) in ((-2.5, -OW), (OW, 2.5)):
            if face < 0:
                band(k, RUSTIC, a, b, RUSTCOL, yf=yf)
            else:
                k.push(0, 0, 180)
                band(k, RUSTIC, -b, -a, RUSTCOL, yf=-yf)
                k.pop()
        # the archivolt (the moulded ring round the arch) and keystone
        ring = [(math.cos(math.pi * i / 16) * (OW + 0.22), SP + math.sin(math.pi * i / 16) * (OW + 0.22)) for i in range(17)]
        ring += [(math.cos(math.pi * i / 16) * (OW + 0.02), SP + math.sin(math.pi * i / 16) * (OW + 0.02)) for i in range(16, -1, -1)]
        ya, yb = (yf - 0.06, yf - 0.003) if face < 0 else (yf + 0.003, yf + 0.06)
        N.side_poly(k, ring, ya, yb, 'stoneL')
        ks = [(-0.16, SP + OW - 0.05), (0.16, SP + OW - 0.05), (0.24, SP + OW + 0.45), (-0.24, SP + OW + 0.45)]
        N.side_poly(k, ks, *(((yf - 0.12, yf - 0.006) if face < 0 else (yf + 0.006, yf + 0.12))), 'stoneL')
        # imposts and the niche with its urn on each pier
        for s in (-1, 1):
            xc = s * 2.0
            k.rb(min(s * OW, s * (OW - 0.12)), max(s * OW, s * (OW - 0.12)), *(sorted((yf, yf + face * 0.1))),
                 SP - 0.2, SP, 'stoneL', ch=0.015, ink=False)
            k.rb(xc - 0.3, xc + 0.3, *(sorted((yf, yf + face * 0.04))), 5.8, 8.6, 'stoneM', ch=0.01, ink=False)
            arc = [(xc + math.cos(math.pi * i / 10) * 0.26, 7.9 + math.sin(math.pi * i / 10) * 0.26) for i in range(11)]
            N.side_poly(k, [(xc - 0.26, 6.0)] + [(xc + 0.26, 6.0)] + arc, *(sorted((yf + face * 0.04, yf + face * 0.045))), 'stoneD', ink=False)
            if face < 0:
                k.lathe([(0.0, 0.0), (0.14, 0.0), (0.08, 0.14), (0.22, 0.42), (0.16, 0.66), (0.1, 0.7), (0.0, 0.8)], 'bronzeV', seg=8, x=xc,
                        y=yf + face * 0.25, z=6.1, ink=False)
            k.rb(xc - 0.24, xc + 0.24, *(sorted((yf + face * 0.043, yf + face * 0.42))), 5.95, 6.1, 'stoneL', ch=0.012)
        # the entablature over the arch, the attic and its inscription
        if face < 0:
            band(k, STRING, -2.5, 2.5, 'stoneL', yf=yf)
            band(k, TOP, -2.5, 2.5, 'stoneL', yf=yf)
            k.rb(-2.2, 2.2, yf - 0.05, yf, 12.9, 14.6, 'stoneL', ch=0.012, ink=False)
            k.text('PASSAGE', 0.5, 0.0, yf - 0.054, 13.9, 'giltD', face='y-', font='display', maxw=3.8)
            k.text('DES LUMIERES', 0.38, 0.0, yf - 0.054, 13.2, 'giltD', face='y-', font='display', maxw=3.8)
        else:
            k.push(0, 0, 180)
            band(k, STRING, -2.5, 2.5, 'stoneL', yf=-yf)
            band(k, TOP, -2.5, 2.5, 'stoneL', yf=-yf)
            k.pop()
    k.rb(-2.6, 2.6, Y0, Y1 + 0.1, TOPZ, TOPZ + 0.25, 'stoneL', ch=0.03)
    # the crest: a gilt cartouche with the city's arms, urns at the corners
    yc = Y0 + 0.4
    k.rb(-0.9, 0.9, yc - 0.2, yc + 0.6, TOPZ + 0.25, TOPZ + 0.75, 'stoneL', ch=0.03)
    k.push(0, yc - 0.214, 0, z=0)
    X.drawing(k, [
        {'pts': X.circ(0.0, TOPZ + 1.35, 0.55, n=20, sz=1.25), 'c': 'gilt', 'sh': 'giltD', 'hi': 'ivory'},
        {'pts': X.circ(0.0, TOPZ + 1.35, 0.42, n=18, sz=1.25), 'c': 'navy', 'ink': False},
        {'pts': [(-0.2, TOPZ + 1.15), (0.2, TOPZ + 1.15), (0.25, TOPZ + 1.5), (0.0, TOPZ + 1.7), (-0.25, TOPZ + 1.5)], 'c': 'gilt', 'hi': 'ivory'},
        {'pts': [(-0.08, TOPZ + 1.25), (0.08, TOPZ + 1.25), (0.08, TOPZ + 1.45), (-0.08, TOPZ + 1.45)], 'c': 'navy', 'ink': False},
    ], 0.0)
    k.pop()
    N.side_poly(k, [(math.cos(2 * math.pi * i / 20) * 0.58, TOPZ + 1.35 + math.sin(2 * math.pi * i / 20) * 0.72) for i in range(20)], yc - 0.21, yc, 'stoneL')
    for x in (-2.25, 2.25):
        k.lathe([(0.0, 0.0), (0.2, 0.0), (0.2, 0.1), (0.12, 0.16), (0.1, 0.3), (0.28, 0.6), (0.3, 0.85), (0.2, 1.1), (0.12, 1.15), (0.15, 1.22),
                 (0.06, 1.3), (0.08, 1.4), (0.0, 1.5)], lambda i: 'stoneL' if i < 3 else 'bronzeV', seg=10, x=x, y=-0.4, z=TOPZ + 0.25, ink=False)
    k.col(-2.5, -OW, Y0, Y1, 0.0, TOPZ + 0.25)
    k.col(OW, 2.5, Y0, Y1, 0.0, TOPZ + 0.25)
    k.col(-OW, OW, Y0 + 0.1, Y1, 3.4, TOPZ + 0.25)
    k.finish('GateFrame', ao=ao)
    # the iron gate: two leaves, a frame, uprights with spear tops, a lock rail, a gilt medallion
    k.begin()
    for s in (-1, 1):
        a, b = sorted((s * 1.49, s * 0.01))
        k.rb(a + 0.08, b - 0.08, -0.04, 0.04, 0.0, 0.08, 'iron', ch=0.01)
        k.rb(a + 0.08, b - 0.08, -0.04, 0.04, 1.3, 1.38, 'iron', ch=0.01)
        k.rb(a + 0.08, b - 0.08, -0.04, 0.04, 2.7, 2.78, 'iron', ch=0.01)
        for x in (a + 0.04, b - 0.04):
            k.rb(x - 0.04, x + 0.04, -0.046, 0.046, 0.0, 3.04, 'iron', ch=0.01)
        n = 9
        pts = [(a + 0.08, 0.08), (b - 0.08, 0.08)]
        for i in range(n, 0, -1):
            x = a + 0.08 + (b - a - 0.16) * (i - 0.5) / n
            pts += [(x + 0.012, 0.08 if i == n else 0.12), (x + 0.012, 2.86), (x + 0.03, 2.9), (x, 3.0), (x - 0.03, 2.9), (x - 0.012, 2.86), (x - 0.012, 0.12)]
        pts[-1] = (pts[-1][0], 0.08)
        for face in (-1, 1):
            k.polys([[(px, face * 0.004, pz) for px, pz in pts]], 'iron', (0, face, 0))
        xm = (a + b) / 2
        for face in (-1, 1):
            X.ring(k, xm, face * 0.05, 2.0, 0.22, 0.02, 'gilt', seg=12, tseg=3, rot=(90, 0, 0))
            k.cylr(xm, face * 0.05, 2.0, 0.08, 0.012, 'gilt', seg=8, rot=(90, 0, 0), ink=False)
    for face in (-1, 1):
        k.rb(-0.1, 0.1, face * 0.04 - 0.02, face * 0.04 + 0.02, 1.25, 1.5, 'gilt', ch=0.006, ink=False)
    obj = k.finish('GateShutter', ao=False)
    from kit_base import shutter_hull
    shutter_hull(k.pal, obj)
    k.tris[k.prefix + 'GateShutter'] = sum(len(p.vertices) - 2 for p in obj.data.polygons)


# ================================================================ the passage between the squares
def trail_wall(k, name, ao, seed, extra=None, ribs=True):
    """1 m of the arcaded passage's side (along Blender Y, the walkway toward -Y after the turn): pilasters, a small
    shop window or a door, the entablature, the mezzanine with an oval window, the cornice, and an iron arched rib
    over the walkway to its middle (the passage's open iron vault), with purlins and a hanging lantern"""
    k.begin()
    rnd = random.Random(seed)
    k.push(0, 0, 90)
    yf = -0.3
    k.rb(-0.5, 0.5, yf, 0.25, 0.0, 5.3, 'stoneL', ch=0.0, ink=False)
    band(k, [(0.0, 0.08), (0.25, 0.08), (0.3, 0.05)], -0.5, 0.5, 'granite', yf=yf)
    band(k, [(3.4, 0.08), (3.46, 0.12), (3.86, 0.12), (3.92, 0.18), (4.0, 0.18)], -0.5, 0.5, 'stoneL', yf=yf)
    band(k, [(5.1, 0.05), (5.18, 0.12), (5.3, 0.2), (5.38, 0.2)], -0.5, 0.5, 'stoneL', yf=yf)
    for x in (-0.5, 0.42):
        k.rb(x, x + 0.08, yf - 0.06, yf, 0.3, 3.4, 'stoneM', ch=0.006, ink=False)
    if extra:
        extra(k, rnd, yf)
    # mezzanine oval window
    k.lathe([(0.0, 0.0), (0.24, 0.0), (0.24, 0.04), (0.0, 0.04)], 'stoneM', seg=16, x=0.0, y=yf + 0.03, z=4.55, rot=(90, 0, 0), sx=1.0, sy=0.72)
    k.lathe([(0.0, 0.0), (0.18, 0.0), (0.18, 0.012), (0.0, 0.012)], 'glassD', seg=16, x=0.0, y=yf - 0.015, z=4.55, rot=(90, 0, 0), sy=0.72, ink=False)
    if ribs:
        # the rib stops 1 cm short of the passage's middle (the opposite side's rib meets it there)
        rib = [(0.0, yf - 0.2 - (1.74 * i / 8), 5.38 + 1.5 * math.sin(math.pi / 2 * i / 8)) for i in range(9)]
        N.sweep_rings(k, rib, lambda t: 0.045 - 0.012 * t, lambda z: 'iron', n=5, ink=True)
        k.tube([(0.0, yf, 5.2), (0.0, yf - 0.25, 5.36), (0.0, yf - 0.5, 5.75)], 0.018, 'iron', seg=4, ink=False)
        for t in (0.25, 0.6, 0.875):     # the top purlin one rib-segment short of the middle (the other side's has its own)
            i = int(t * 8)
            p = rib[i]
            k.tube([(-0.497, p[1], p[2] + 0.05), (0.497, p[1], p[2] + 0.05)], 0.02, 'iron', seg=5, ink=False)   # end caps clear of the next module's
        if rnd.random() < 0.5:
            k.tube([(0.0, yf - 1.0, rib[5][2]), (0.0, yf - 1.0, 5.1)], 0.006, 'iron', seg=4, ink=False)
            N.lamp_fixture(k, 0.0, yf - 1.0, 4.75, 'iron', 'glass', kind='lantern', s=1.4)
    k.pop()
    k.finish(name, ao=ao)


def _tshop(k, rnd, yf):
    k.rb(-0.42, 0.42, yf - 0.04, yf + 0.02, 0.3, 0.8, 'marble', ch=0.012)
    k.rb(-0.42, 0.42, yf + 0.06, yf + 0.08, 0.8, 3.2, 'glassD', ch=0.0, ink=False)
    frame4(k, -0.38, 0.38, 0.84, 3.16, yf, 0.04, 0.03, 'bronze')
    k.rb(-0.38, 0.38, yf - 0.03, yf + EMB, 2.5, 2.55, 'bronze', ch=0.005, ink=False)
    for x in (-0.2, 0.15):
        k.lathe([(0.0, 0.0), (0.05, 0.0), (0.06, 0.08), (0.03, 0.14), (0.015, 0.16), (0.0, 0.17)], rnd.choice(('glassW', 'blush', 'emerald')), seg=8, x=x,
                y=yf + 0.03, z=0.803)
    k.rb(-0.42, 0.42, yf - 0.08, yf, 3.2, 3.4, rnd.choice(('navy', 'burg', 'emerald')), ch=0.008)
    k.text(rnd.choice(('GANTS', 'CHAPEAUX', 'MONTRES', 'PAPETERIE')), 0.1, 0.0, yf - 0.083, 3.25, 'gilt', face='y-', font='display', maxw=0.7)


def _tdoor(k, rnd, yf):
    k.rb(-0.42, 0.42, yf + 0.06, yf + 0.08, 0.005, 3.2, 'wood', ch=0.0, ink=False)
    frame4(k, -0.36, 0.36, 0.07, 3.1, yf - 0.004, 0.06, 0.04, 'wood')
    for (za, zb) in ((0.3, 1.3), (1.5, 2.6)):
        k.rb(-0.3, -0.02, yf + 0.03, yf + 0.06, za, zb, 'wood', ch=0.012, ink=False)
        k.rb(0.02, 0.3, yf + 0.03, yf + 0.06, za, zb, 'wood', ch=0.012, ink=False)
    k.rb(-0.36, 0.36, yf + 0.02, yf + 0.06, 2.75, 3.04, 'glassD', ch=0.0, ink=False)
    for x in (-0.12, 0.12):
        k.tube([(x, yf - 0.02, 1.2), (x, yf - 0.06, 1.22), (x, yf - 0.06, 1.5), (x, yf - 0.02, 1.52)], 0.01, 'gilt', seg=5, ink=False)


def _bill(k, x0, x1, z0, z1, yf, parts, title):
    """a playbill's drawing (parts in 0..1 of the picture) with its title in the band under it"""
    W, H = x1 - x0, z1 - z0
    th = H * 0.18
    k.text(title, th * 0.55, (x0 + x1) / 2, yf - 0.003, z0 + th * 0.25, 'gilt', face='y-', font='display', maxw=W * 0.85)
    out = []
    for p in parts:
        q = dict(p)
        q['pts'] = [(x0 + px * W, z0 + th + pz * (H - th)) for px, pz in p['pts']]
        out.append(q)
    X.drawing(k, out, yf - 0.003)


def _tlamp(k, rnd, yf):
    k.rb(-0.42, 0.42, yf - 0.03, yf, 0.3, 3.4, 'stoneM', ch=0.0, ink=False)
    frame4(k, -0.32, 0.32, 1.1, 2.5, yf - 0.03, 0.04, 0.025, 'gilt')
    k.rb(-0.32, 0.32, yf - 0.036, yf - 0.03, 1.1, 2.5, 'navy', ch=0.0, ink=False)
    _bill(k, -0.32, 0.32, 1.1, 2.5, yf - 0.036, [
        {'pts': X.circ(0.5, 0.62, 0.22, n=16), 'c': 'gilt', 'sh': 'giltD', 'hi': 'ivory'},
        {'pts': [(0.3, 0.2), (0.7, 0.2), (0.62, 0.38), (0.38, 0.38)], 'c': 'blush', 'hi': 'ivory'},
        {'pts': [(0.44, 0.38), (0.56, 0.38), (0.56, 0.42), (0.44, 0.42)], 'c': 'gilt'},
        {'pts': [(0.2, 0.86), (0.8, 0.86), (0.8, 0.9), (0.2, 0.9)], 'c': 'gilt', 'ink': False},
    ], 'SOIREE')
    k.tube([(0.0, yf - 0.03, 2.95), (0.0, yf - 0.25, 3.0), (0.0, yf - 0.32, 2.92)], 0.012, 'iron', seg=5)
    N.lamp_fixture(k, 0.0, yf - 0.32, 2.6, 'iron', 'glass', kind='lantern', s=1.3)


def trail(k, ao):
    trail_wall(k, 'TrailWall', ao, 3, _tshop)
    trail_wall(k, 'TrailWall_Door', ao, 7, _tdoor)
    trail_wall(k, 'TrailWall_Lamp', ao, 11, _tlamp)
    trail_wall(k, 'TrailEnd', ao, 13, _tshop, ribs=False)


def hatch(k, ao):
    """the exit: a cast-iron service hatch in a granite frame, its cover cast with rings and the city's star, a lifting
    ring, two brass hinges and the word SERVICE"""
    k.begin()
    k.rb(-1.3, 1.3, -1.0, 1.0, 0.0, 0.1, 'granite', ch=0.03)
    k.rb(-1.12, 1.12, -0.82, 0.82, 0.1, 0.13, 'iron', ch=0.01)
    import upt_plaza as UP
    for i in range(3):
        r = 0.25 + i * 0.22
        UP.annulus(k, r - 0.02, r + 0.02, 0.1335, 'ironL', seg=24)
    star = []
    for i in range(16):
        a = math.pi * i / 8
        rr = 0.2 if i % 2 == 0 else 0.08
        star.append((math.cos(a) * rr, math.sin(a) * rr, 0.1375))
    k.polys([star], 'gilt', (0, 0, 1))
    X.ring(k, 0.75, 0.55, 0.16, 0.07, 0.014, 'gilt', seg=12, tseg=4, rot=(0, 0, 0))
    for x in (-0.6, 0.6):
        k.rb(x - 0.12, x + 0.12, -0.86, -0.74, 0.12, 0.15, 'gilt', ch=0.008, ink=False)
    k.text('SERVICE', 0.15, 0.0, -0.66, 0.137, 'gilt', face='up', font='display')
    k.finish('Hatch', ao=ao)


def stand(k, ao):
    """the stand: a marble pedestal with a moulded base and top, a gilt rim and a velvet pad"""
    k.begin()
    k.lathe([(0.0, 0.0), (0.42, 0.0), (0.42, 0.08), (0.36, 0.12), (0.3, 0.2), (0.27, 0.82), (0.32, 0.86), (0.4, 0.9), (0.4, 0.96), (0.0, 0.96)],
            lambda i: 'marbleV' if i < 2 else 'marble', seg=16, rib=(16, 0.01))
    k.lathe([(0.41, 0.94), (0.43, 0.96), (0.41, 0.98)], 'gilt', seg=16, ink=False, caps=False)
    k.cylr(0.0, 0.0, 0.96, 0.3, 0.04, 'burg', seg=16, ch=0.01, ink=False)
    k.col(-0.42, 0.42, -0.42, 0.42, 0.0, 1.0)
    k.finish('Stand', ao=ao)


# ================================================================ the backdrop
def _flat_facade(k, x0, x1, yf, h, rnd, face=-1, shops=True, c='stoneL'):
    """a block's front far down a side street, as cheap as it can read: the body, rustic base, string course,
    window rows (dark glass with a sill line), cornice and mansard; shopfronts with awnings at street level"""
    s = -1 if face < 0 else 1
    yb = yf - s * 3.0
    k.rb(x0, x1, *sorted((yf, yb)), 0.0, h - 0.004, c, ch=0.0, ink=False)
    if s < 0:
        band(k, [(0.0, 0.12), (4.0, 0.12)], x0, x1, 'stoneM', yf=yf)
        band(k, [(4.0, 0.2), (4.3, 0.2)], x0, x1, 'stoneL', yf=yf)
        band(k, [(h - 0.6, 0.06), (h - 0.3, 0.35), (h, 0.45)], x0, x1, 'stoneL', yf=yf)
        band(k, [(h, 0.3), (h + 0.06, 0.32), (h + 1.2, -0.2), (h + 1.26, -0.24), (h + 2.0, -0.85), (h + 2.2, -0.9)], x0, x1, 'slate', yf=yf, back=1.0)
        rows = []
        nx = int((x1 - x0) / 1.7)
        for j in range(nx):
            xa = x0 + (x1 - x0) * (j + 0.5) / nx - 0.4
            for z in [5.0 + 3.2 * i for i in range(int((h - 5.5) / 3.2))]:
                rows.append([(xa, yf - 0.01, z), (xa + 0.8, yf - 0.01, z), (xa + 0.8, yf - 0.01, z + 2.0), (xa, yf - 0.01, z + 2.0)])
            if shops:
                rows.append([(xa - 0.2, yf - 0.13, 0.5), (xa + 1.0, yf - 0.13, 0.5), (xa + 1.0, yf - 0.13, 3.2), (xa - 0.2, yf - 0.13, 3.2)])
        k.polys(rows, 'glassD', (0, -1, 0))
        for z in [4.95 + 3.2 * i for i in range(int((h - 5.5) / 3.2))]:
            band(k, [(z - 0.06, 0.05), (z, 0.06)], x0, x1, 'stoneM', yf=yf)


def street(k, name, seed, vista='dome'):
    """a side street running on from a gap in the square (Blender +Y away from the square, 7 m wide): the road with
    its kerbs and lane line, the pavements, a block either side (rustic bases, window rows, cornices, mansards,
    shops), plane trees, lamp posts, parked cars, and the vista closing it 46 m on (a domed opera house or a church
    spire on its block)"""
    k.begin()
    rnd = random.Random(seed)
    L = 46.0
    k.push(0, 0, 90)
    k.prism([(-2.2, -0.03), (-2.2, 0.0), (-2.05, -0.01), (-1.6, 0.012), (-0.8, 0.03), (0.0, 0.036), (0.8, 0.03), (1.6, 0.012), (2.05, -0.01), (2.2, 0.0),
             (2.2, -0.03)], 0.5, L, 'slateD', ink=False)
    k.pop()
    for s in (-1, 1):
        a, b = sorted((s * 2.32, s * 3.497))
        k.rb(a, b, 0.5, L, -0.03, 0.14, 'paveB', ch=0.0, ink=False)
        k.rb(min(s * 2.2, s * 2.32), max(s * 2.2, s * 2.32), 0.5, L, 0.0, 0.15, 'granite', ch=0.01, ink=False)
    k.polys([[(-0.06, 2.0 + 3.0 * i, 0.003), (0.06, 2.0 + 3.0 * i, 0.003), (0.06, 3.5 + 3.0 * i, 0.003), (-0.06, 3.5 + 3.0 * i, 0.003)] for i in range(14)],
            'ivory', (0, 0, 1))
    for s in (-1, 1):
        k.push(s * 3.5, 0, -90 * s)
        x = 0.52
        while x < L - 2:
            w = rnd.uniform(9, 14)
            h = rnd.uniform(13.5, 16.5)
            a, b = x, min(L, x + w)
            if s > 0:      # turned -90: the module's +X runs back toward the square, so build it at -x
                a, b = -b, -a
            _flat_facade(k, a, b, 0.0, h, rnd, c=rnd.choice(('stoneL', 'cream', 'stoneM')))
            x += w
        k.pop()
    # plane trees and lamp posts on the pavements, parked cars
    cols = ('leaf3', 'leaf', 'leaf2')
    for i, y in enumerate((10.0, 28.0)):
        s = -1 if i % 2 else 1
        N.branchy_tree(k, rnd, s * 2.85, y, 5.5, 2.4, cols, 'trunk', limbs=3, tr=0.12)
        candelabra(k, -s * 2.75, y + 5.0, 4.2, arms=0)
    for i, y in enumerate((6.0, 22.0)):
        s = 1 if i % 2 else -1
        _car(k, s * 1.4, y, rnd.choice(('carR', 'carK', 'carS', 'navy')), cheap=True)
    # the vista
    yv = L
    k.prism([(yv, -0.03), (yv, 0.0), (yv + 2.0, 0.02), (yv + 5.0, 0.036), (yv + 8.0, 0.02), (yv + 10.0, 0.0), (yv + 10.0, -0.03)], -13.9, 13.9, 'slateD', ink=False)
    k.push(0, yv + 4.0, 0)
    _flat_facade(k, -14, 14, 0.0, 18.0, rnd, shops=False, c='cream')
    k.pop()
    if vista == 'dome':
        k.lathe([(0.0, 0.0), (5.2, 0.0), (5.2, 4.0), (5.6, 4.2), (5.6, 4.6), (5.0, 4.7), (4.9, 6.6), (4.2, 8.6), (3.0, 10.0), (1.2, 10.8), (0.8, 11.0),
                 (0.8, 12.6), (0.5, 13.0), (0.0, 13.6)], lambda i: 'stoneL' if i < 6 else ('bronzeV' if i < 11 else 'gilt'), seg=16, x=0.0, y=yv + 10.0,
                z=19.5, rib=(20, 0.08))
    else:
        k.rb(-2.0, 2.0, yv + 6.0, yv + 10.0, 18.0, 26.0, 'stoneL', ch=0.1)
        k.lathe([(0.0, 0.0), (2.2, 0.0), (2.2, 0.4), (1.6, 0.6), (0.0, 14.0)], lambda i: 'stoneL' if i < 2 else 'slate', seg=8, x=0.0, y=yv + 8.0, z=26.0)
        k.lathe([(0.0, 0.0), (0.08, 0.0), (0.08, 1.4), (0.0, 1.5)], 'gilt', seg=6, x=0.0, y=yv + 8.0, z=40.0, ink=False)
    noink(k)
    k.finish(name)


def _car(k, x, y, c, cheap=False, yaw=0.0):
    """a parked saloon, nose along +Y: the lower body as one lofted shell (bumpers, wheel arches, sills), the glass
    house, the wheels with their rims, lights, grille"""
    k.push(x, y, yaw)
    st = []
    for i, (yy, zl, zh, w) in enumerate(((-2.3, 0.3, 0.62, 0.8), (-2.2, 0.22, 0.78, 0.86), (-1.6, 0.22, 0.86, 0.9), (-0.9, 0.22, 0.9, 0.9), (0.6, 0.22, 0.9, 0.9),
                                         (1.5, 0.22, 0.84, 0.88), (2.15, 0.25, 0.7, 0.84), (2.3, 0.32, 0.56, 0.76))):
        st.append((yy, [(-w, zl), (w, zl), (w, zh - 0.08), (w - 0.06, zh), (-w + 0.06, zh), (-w, zh - 0.08)]))
    k.push(0, 0, 90)
    N.loft_x(k, [(yy, [(-px, pz) for px, pz in prof]) for yy, prof in st], c, ink=True, caps=True)
    k.pop()
    house = []
    for yy, zb, zt, w in ((-1.1, 0.88, 0.9, 0.84), (-0.6, 0.88, 1.34, 0.76), (0.45, 0.88, 1.34, 0.76), (1.0, 0.88, 0.9, 0.84)):
        house.append((yy, [(-w, zb), (w, zb), (w * 0.94, zt), (-w * 0.94, zt)]))
    k.push(0, 0, 90)
    N.loft_x(k, [(yy, [(-px, pz) for px, pz in prof]) for yy, prof in house], lambda i, j: 'glassD' if j in (1, 3) or i != 1 else c, ink=True, caps=True)
    k.pop()
    for yy in (-1.45, 1.45):
        for s in (-1, 1):
            k.cylr(s * 0.82, yy, 0.33, 0.33, 0.2, 'tyre', seg=10 if not cheap else 7, rot=(0, 90, 0), ch=0.0)
            if not cheap:
                k.cylr(s * (0.92 + 0.001), yy, 0.33, 0.19, 0.02, 'chrome', seg=8, rot=(0, 90, 0), ink=False)
    for s in (-1, 1):
        k.rb(s * 0.62 - 0.16, s * 0.62 + 0.16, 2.28, 2.33, 0.5, 0.6, 'ivory', ch=0.01, ink=False)
        k.rb(s * 0.62 - 0.16, s * 0.62 + 0.16, -2.32, -2.27, 0.5, 0.58, 'red', ch=0.01, ink=False)
    k.rb(-0.36, 0.36, 2.29, 2.33, 0.34, 0.5, 'chrome', ch=0.01, ink=False)
    k.pop()


def skyline(k):
    """the city beyond: Backdrop_Blocks (a 40 m row of tall mansion blocks: rustic bases, window rows, cornices,
    mansards, domed corner pavilions, chimneys), Backdrop_Dome (a great domed church on its drum and colonnade),
    Backdrop_Towers (glass towers with their mullion grids and crowns, set back)"""
    rnd = random.Random(41)
    k.begin()
    x = -20.0
    while x < 20:
        w = rnd.uniform(8, 12)
        h = rnd.uniform(22, 28)
        _flat_facade(k, x, min(20.0, x + w), 0.0, h, rnd, shops=False, c=rnd.choice(('stoneL', 'cream', 'farS')))
        x += w
    for xc in (-19.0, 19.0):
        k.lathe([(0.0, 0.0), (2.4, 0.0), (2.4, 1.6), (2.2, 1.8), (2.0, 3.0), (1.4, 4.0), (0.5, 4.6), (0.3, 5.4), (0.0, 5.8)],
                lambda i: 'stoneL' if i < 3 else ('slate' if i < 7 else 'gilt'), seg=12, x=xc, y=1.5, z=26.0)
    for xx in (-15.3, -7.1, 2.4, 9.7, 15.9):
        k.rb(xx - 0.5, xx + 0.5, 1.2, 1.8, 26.0 + (xx % 1.0) * 0.4, 28.0, 'stoneD', ch=0.04, ink=False)
    noink(k)
    k.finish('Backdrop_Blocks')
    k.begin()
    k.rb(-14, 14, -10, 10, 0.0, 20.0, 'stoneL', ch=0.2, ink=False)
    band(k, [(20.0, 0.0), (20.1, 0.08), (20.3, 0.12), (20.36, 0.3), (20.5, 0.45), (20.6, 0.62), (20.9, 0.62), (21.0, 0.5)], -14.2, 14.2, 'stoneL', yf=-10.0,
         back=-20.0)
    k.lathe([(0.0, 0.0), (9.0, 0.0), (9.0, 7.0), (9.6, 7.4), (9.6, 8.2), (8.4, 8.4), (8.2, 11.0), (7.0, 14.0), (5.0, 16.4), (2.0, 17.8), (1.4, 18.0),
             (1.4, 21.0), (0.9, 21.6), (0.0, 22.6)], lambda i: 'stoneL' if i < 6 else ('bronzeV' if i < 11 else 'gilt'), seg=24, x=0.0, y=0.0, z=21.0,
            rib=(24, 0.12))
    for i in range(24):
        a = i / 24 * 2 * math.pi
        k.cylr(math.cos(a) * 9.4, math.sin(a) * 9.4, 21.004, 0.32, 7.0, 'stoneL', seg=6, ink=False, rot=(0, 0, 11 * i))
    noink(k)
    k.finish('Backdrop_Dome')
    for tag, seed in (('', 43), ('_B', 47)):
        k.begin()
        rnd = random.Random(seed)
        for (dx, dy, w, h) in ((-14, 0, 12, rnd.uniform(70, 95)), (2.13, 6, 14, rnd.uniform(95, 125)), (18.37, -4, 10, rnd.uniform(55, 75))):
            c = rnd.choice(('far1', 'far2', 'farG'))
            k.rb(dx - w / 2, dx + w / 2, dy - w / 2, dy + w / 2, 0.0, h, c, ch=0.3, seg=1, ink=False)
            rows = []
            for j in range(int(h / 3.6)):
                z = 2.0 + j * 3.6
                rows.append([(dx - w / 2 + 0.4, dy - w / 2 - 0.05, z), (dx + w / 2 - 0.4, dy - w / 2 - 0.05, z), (dx + w / 2 - 0.4, dy - w / 2 - 0.05, z + 0.35),
                             (dx - w / 2 + 0.4, dy - w / 2 - 0.05, z + 0.35)])
            k.polys(rows, 'farW', (0, -1, 0))
            cols_ = []
            for j in range(int(w / 1.6)):
                xx = dx - w / 2 + 0.8 + j * 1.6
                cols_.append([(xx - 0.06, dy - w / 2 - 0.06, 0.5), (xx + 0.06, dy - w / 2 - 0.06, 0.5), (xx + 0.06, dy - w / 2 - 0.06, h - 0.5),
                              (xx - 0.06, dy - w / 2 - 0.06, h - 0.5)])
            k.polys(cols_, 'farG' if c != 'farG' else 'far1', (0, -1, 0))
            k.rb(dx - w / 2 + 1.0, dx + w / 2 - 1.0, dy - w / 2 + 1.0, dy + w / 2 - 1.0, h, h + 4.0, 'far3', ch=0.3, seg=1, ink=False)
            k.lathe([(0.0, 0.0), (0.4, 0.0), (0.05, 9.0), (0.0, 9.2)], 'far3', seg=6, x=dx, y=dy, z=h + 4.0, ink=False)
        noink(k)
        k.finish('Backdrop_Towers' + tag)


def build(k, ao):
    fillers(k, ao)
    corners(k, ao)
    bays(k, ao)
    gaps(k, ao)
    gate(k, ao)
    trail(k, ao)
    hatch(k, ao)
    stand(k, ao)
    street(k, 'Backdrop_Street', 51, 'dome')
    skyline(k)
