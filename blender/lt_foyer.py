"""kit-lecturehall: the foyer (see lt_base.py).

Landmark_Orrery [6, 6]: the college's great brass orrery on a stepped marble plinth -- the sun on its column, the
  planets on jointed arms at their radii, a moon on the earth's arm, the ecliptic ring, a ring of zodiac plaques
  round the plinth. Kiosk [6, 3]: the coffee kiosk (an oak counter with a brass rail, the espresso machine, cups, a
  pastry case, a chalk menu). Bench [4, 1]: an oak slat bench on cast-iron ends. Case [3, 1]: a glazed display case
  on an oak plinth (a model robot, an old slide rule, a framed letter). Plant [2, 2]: a fiddle-leaf fig in a
  glazed pot. Column: a stone column with base and capital (to the 9 m ceiling). Sofa [4, 2]: a buttoned leather
  sofa. RailFull / RailHalf / RailPost: the gallery's brass rails."""
import math
import random

from lt_base import *  # noqa: F401,F403
import lt_base as B
import mx_lib as X
import upgrade_shapes_f as UF


def orrery(pal, ao):
    m = new(pal)
    # the plinth: three marble steps, the zodiac plaques round the top step
    for (r, z0, z1) in ((2.8, 0.0, 0.25), (2.4, 0.25, 0.5), (1.6, 0.5, 1.1)):
        X.ccyl(m, 0.0, 0.0, z0, r, z1 - z0, 'marble', ch=0.05, seg=24)
    for i in range(12):
        if i == 9:
            continue   # the front: the name plaque goes there
        a = i / 12 * 2 * math.pi
        with at(m, math.cos(a) * 1.605, math.sin(a) * 1.605, 0.8, deg=math.degrees(a) + 90, rx=0):
            bb(m, -0.18, 0.18, -0.012, 0.0, -0.18, 0.18, 'brass', ink=False)
            A = X.art('brassD', 0.0)
            A.form(UK.star(0, 0, 0.8, 0.35, n=4 + i % 4), 'gold', lo='brassD')
            X.draw_art(m, A, 0.0, 0.0, -0.013, 0.13)
    # the sun on its fluted column, the ecliptic ring on three stays
    rod(m, (0.0, 0.0, 1.1), (0.0, 0.0, 3.3), 0.12, 'brass')
    for i in range(8):
        a = i / 8 * 2 * math.pi
        rod(m, (math.cos(a) * 0.12, math.sin(a) * 0.12, 1.15), (math.cos(a) * 0.12, math.sin(a) * 0.12, 3.25), 0.018, 'brassD', ink=False)
    m.sp((0.0, 0.0, 3.6), 0.45, 'gold', seg=(14, 8))
    for i in range(12):
        a = i / 12 * 2 * math.pi
        X.hullp(m, [(math.cos(a) * r, math.sin(a) * r, 3.6 + dz) for r in (0.44, 0.68) for dz in (-0.05, 0.05)] + [(math.cos(a + 0.12) * 0.46, math.sin(a + 0.12) * 0.46, 3.6)], 'gold', ink=False)
    UH.band(K(m), 0.0, 0.0, 2.6, 2.3, 2.4, 0.06, 'brass', seg=22, ink=True)
    for i in range(3):
        a = i / 3 * 2 * math.pi + 0.5
        rod(m, (math.cos(a) * 0.12, math.sin(a) * 0.12, 1.6), (math.cos(a) * 2.35, math.sin(a) * 2.35, 2.6), 0.025, 'brassD', ink=False)
    # planets on arms from the column (radius, height, angle, size, colour, ring?)
    for (r, z, a, s, c, ring) in ((0.9, 2.2, 0.4, 0.12, 'stoneD', False), (1.3, 2.35, 2.2, 0.17, 'slideY', False), (1.75, 2.5, 4.0, 0.2, 'slideB', False),
                                  (2.1, 2.7, 5.4, 0.15, 'slideR', False), (2.6, 2.95, 1.2, 0.36, 'slideO', False), (2.75, 3.1, 3.3, 0.3, 'gold', True)):
        x, y = math.cos(a) * r, math.sin(a) * r
        rod(m, (0.0, 0.0, z), (x * (1 - 0.03 / r), y * (1 - 0.03 / r), z), 0.025, 'brass', ink=False)
        rod(m, (x, y, z), (x, y, z + 0.25), 0.02, 'brass', ink=False)
        m.sp((x, y, z + 0.25 + s), s, c, seg=(12, 8))
        if ring:
            UH.band(K(m), x, y, z + 0.25 + s - 0.02, s * 1.35, s * 1.9, 0.03, 'card', seg=18)
        if c == 'slideB':   # the moon on its little arm
            rod(m, (x, y, z + 0.25 + s), (x + 0.38, y, z + 0.3 + s), 0.012, 'brass', ink=False)
            m.sp((x + 0.38, y, z + 0.3 + s), 0.06, 'stone', seg=(10, 6))
    # a brass plaque on the plinth front
    with at(m, 0.0, -1.605, 0.8):
        bb(m, -0.5, 0.5, -0.03, 0.0, -0.2, 0.15, 'brassD', ink=False)
        txt(m, 'THE HALVERSEN ORRERY  1891', 0.06, 0.0, -0.033, -0.04, 'black', font='serif', maxw=0.9)
    make('Landmark_Orrery', m, ao, cols=[cb(-2.8, -2.8, 0.0, 2.8, 2.8, 0.25), cb(-2.4, -2.4, 0.25, 2.4, 2.4, 0.5), cb(-1.6, -1.6, 0.5, 1.6, 1.6, 1.1),
                                         cb(-0.2, -0.2, 1.1, 0.2, 0.2, 3.3)])


def kiosk(pal, ao):
    """the coffee kiosk [6, 3]: a panelled oak counter (front -Y), brass foot rail, the espresso machine and grinder,
    cups stacked, a pastry case, a chalkboard menu on a post"""
    m = new(pal)
    g = new(pal)
    bb(m, -2.8, 2.8, -1.0, 0.4, 0.0, 1.05, 'oak')
    bb(m, -2.9, 2.9, -1.1, 0.5, 1.05, 1.12, 'marble')
    for i in range(5):
        x = -2.3 + i * 1.15
        flat_y(m, x - 0.45, x + 0.45, -1.003, 0.15, 0.9, 'oakL')
        flat_y(m, x - 0.39, x + 0.39, -1.006, 0.21, 0.84, 'oak')
    rod(m, (-2.8, -1.15, 0.2), (2.8, -1.15, 0.2), 0.03, 'brass')
    for x in (-2.4, 0.0, 2.4):
        rod(m, (x, -1.0, 0.2), (x, -1.15, 0.2), 0.02, 'brass', ink=False)
    # espresso machine: a chrome body with group heads, the cup warmer
    bb(m, -1.6, -0.6, -0.2, 0.35, 1.12, 1.62, 'chrome')
    bb(m, -1.55, -0.65, -0.21, 0.3, 1.62, 1.66, 'steelD', ink=False)
    for x in (-1.35, -0.85):
        X.ccyl(m, x, -0.26, 1.3, 0.07, 0.08, 'black', ch=0.01, seg=10)
        rod(m, (x, -0.26, 1.33), (x, -0.45, 1.33), 0.015, 'black', ink=False)
    for i in range(6):
        X.ccyl(m, -1.5 + (i % 3) * 0.12, 0.1 + (i // 3) * 0.12, 1.66, 0.045, 0.08, 'cream', ch=0.006, seg=10)
    # pastry case: a curved glass hood over a tray of pastries
    bb(m, 0.4, 1.8, -0.4, 0.3, 1.12, 1.18, 'oakD', ink=False)
    X.soft_hull(m, [(x, y, z) for x in (0.42, 1.78) for (y, z) in ((-0.38, 1.18), (0.28, 1.18), (0.28, 1.58), (-0.1, 1.55))], 'glass', ink=False, bulge=0.04)
    for i in range(5):
        m.sp((0.6 + i * 0.25, -0.05, 1.23), 0.07, 'slideO' if i % 2 else 'card', seg=(10, 6), scale=(1.3, 1.0, 0.6))
    # the menu board on its post (behind the counter, facing -Y)
    rod(m, (2.2, 0.2, 0.0), (2.2, 0.2, 2.2), 0.04, 'oakD')
    bb(m, 1.6, 2.8, 0.15, 0.22, 1.7, 2.6, 'oakD')
    flat_y(m, 1.66, 2.74, 0.147, 1.76, 2.54, 'chalk')
    txt(m, 'COFFEE', 0.12, 2.2, 0.144, 2.35, 'chalkL', font='script', maxw=1.0)
    for j, w in enumerate(('ESPRESSO 2', 'LATTE 3', 'SCONE 2')):
        txt(m, w, 0.06, 2.2, 0.144, 2.15 - j * 0.12, 'chalkL', font='cond', maxw=0.9)
    flat_y(g, -1.5, -0.7, -0.212, 1.45, 1.55, 'lampW')
    make('Kiosk', m, ao, cols=[cb(-2.9, -1.15, 0.0, 2.9, 0.5, 1.12)])
    make_glow('Kiosk_LED', g)


def bench(pal, ao):
    """an oak slat bench [4, 1] on three cast-iron ends with scrolled arms"""
    m = new(pal)
    for x in (-1.85, 0.0, 1.85):
        X.soft_hull(m, [(x + dx, y, z) for dx in (-0.03, 0.03) for (y, z) in ((-0.28, 0.0), (0.28, 0.0), (0.24, 0.45), (0.3, 0.9), (0.22, 0.92), (-0.25, 0.45))], 'black', bulge=0.02)
        if abs(x) > 1:
            X.tube(m, [(x, -0.25, 0.45), (x, -0.32, 0.6), (x, -0.26, 0.68), (x, -0.18, 0.62)], 0.025, 'black', seg=6)
    for i in range(5):
        y = -0.24 + i * 0.1
        bb(m, -2.0, 2.0, y, y + 0.08, 0.43, 0.47, 'oakL' if i % 2 else 'oak', ink=i in (0, 4))
    for i in range(3):
        z = 0.58 + i * 0.12
        bb(m, -2.0, 2.0, 0.24 + i * 0.02, 0.3 + i * 0.02, z, z + 0.08, 'oak', ink=i == 2)
    with at(m, 0.0, 0.252, 0.74):   # a small brass dedication plate on the lowest back slat
        bb(m, -0.2, 0.2, -0.012, 0.0, -0.025, 0.025, 'brass', ink=False)
    make('Bench', m, ao, cols=[cb(-2.0, -0.3, 0.0, 2.0, 0.4, 0.5)])


def case(pal, ao):
    """a glazed display case [3, 1]: an oak plinth with drawers, a glass hood in a brass frame, inside a jointed tin
    robot model on a stand, a slide rule, a framed letter"""
    m = new(pal)
    bb(m, -1.4, 1.4, -0.4, 0.4, 0.0, 0.9, 'oakD')
    for x in (-0.7, 0.7):
        flat_y(m, x - 0.6, x + 0.6, -0.403, 0.2, 0.7, 'oak')
        rod(m, (x, -0.4, 0.45), (x, -0.46, 0.45), 0.02, 'brass', ink=False)
    flat_z(m, -1.36, 1.36, -0.36, 0.36, 0.903, 'crimson')
    X.soft_hull(m, [(x, y, z) for x in (-1.36, 1.36) for y in (-0.36, 0.36) for z in (0.91, 1.7)], 'glass', ink=False, bulge=0.0)
    for (x, y) in ((-1.37, -0.37), (1.37, -0.37), (-1.37, 0.37), (1.37, 0.37)):
        rod(m, (x, y, 0.9), (x, y, 1.72), 0.02, 'brass', ink=False)
    # the tin robot on a stand: boxy body, a dial, a domed head, jointed arms
    with at(m, -0.6, 0.0, 0.906):
        X.ccyl(m, 0.0, 0.0, 0.0, 0.12, 0.04, 'oakD', ch=0.01, seg=12)
        bb(m, -0.1, 0.1, -0.07, 0.07, 0.25, 0.48, 'steel')
        for sx in (-1, 1):
            rod(m, (sx * 0.05, 0.0, 0.04), (sx * 0.05, 0.0, 0.25), 0.025, 'steelD', ink=False)
            rod(m, (sx * 0.11, 0.0, 0.45), (sx * 0.17, -0.03, 0.32), 0.02, 'steelD', ink=False)
        m.sp((0.0, 0.0, 0.55), 0.07, 'steel', seg=(10, 6))
        flat_y(m, -0.05, 0.05, -0.074, 0.33, 0.42, 'slideY')
    with at(m, 0.2, 0.0, 0.906, deg=20):
        bb(m, -0.3, 0.3, -0.02, 0.02, 0.0, 0.012, 'cream', ink=False)
        bb(m, -0.28, 0.28, -0.025, 0.025, 0.012, 0.018, 'oakL', ink=False)
    with at(m, 0.9, 0.2, 0.906):
        X.hullp(m, [(x, y, z) for x in (-0.18, 0.18) for (y, z) in ((0.0, 0.0), (0.02, 0.0), (0.12, 0.3), (0.1, 0.3))], 'gold', ink=False)
        poly(m, [(-0.15, 0.085, 0.04), (0.15, 0.085, 0.04), (0.15, 0.03 + 0.085 - 0.02, 0.26), (-0.15, 0.095, 0.26)], 'paper', (0, -1, 0.3))
    make('Case', m, ao, cols=[cb(-1.4, -0.4, 0.0, 1.4, 0.4, 1.72)])


def plant(pal, ao):
    m = new(pal)
    X.ccyl(m, 0.0, 0.0, 0.0, 0.32, 0.6, 'pot', ch=0.04, seg=16, r_top=0.4)
    UH.band(K(m), 0.0, 0.0, 0.56, 0.38, 0.44, 0.07, 'potD', seg=16)
    disc(m, 0.0, 0.0, 0.58, 0.37, 'soil', seg=14)
    UF.fiddle_fig(UF.PMX(m), random.Random(4), 0.0, 0.0, 0.58, 1.6, ('leaf', 'leafD', 'green'), trunk='bark')
    make('Plant', m, ao, cols=[cb(-0.45, -0.45, 0.0, 0.45, 0.45, 1.4)])


def column(pal, ao):
    """a stone column (to the 9 m ceiling): a square base with a torus, a slightly tapered shaft with flutes, a
    moulded capital"""
    m = new(pal)
    bb(m, -0.42, 0.42, -0.42, 0.42, 0.0, 0.3, 'stone')
    X.ccyl(m, 0.0, 0.0, 0.3, 0.34, 0.12, 'stone', ch=0.05, seg=16)
    X.ccyl(m, 0.0, 0.0, 0.42, 0.28, 7.6, 'stone', ch=0.0, seg=16, r_top=0.25)
    for i in range(16):
        a = (i + 0.5) / 16 * 2 * math.pi
        poly(m, [(math.cos(a - 0.06) * 0.284, math.sin(a - 0.06) * 0.284, 0.6), (math.cos(a + 0.06) * 0.284, math.sin(a + 0.06) * 0.284, 0.6),
                 (math.cos(a + 0.06) * 0.254, math.sin(a + 0.06) * 0.254, 7.8), (math.cos(a - 0.06) * 0.254, math.sin(a - 0.06) * 0.254, 7.8)], 'stoneD', (math.cos(a), math.sin(a), 0))
    X.ccyl(m, 0.0, 0.0, 8.0, 0.27, 0.15, 'stone', ch=0.05, seg=16, r_top=0.36)
    bb(m, -0.42, 0.42, -0.42, 0.42, 8.15, 8.96, 'stone')   # the abacus stops short of the beams' tops
    make('Column', m, ao, cols=[cb(-0.42, -0.42, 0.0, 0.42, 0.42, 9.0)])


def sofa(pal, ao):
    """a buttoned leather sofa [4, 2] (front -Y): the base, the seat cushions, the rolled arms, the deep back"""
    m = new(pal)
    X.hullp(m, [(sx * 1.8, y, z) for sx in (-1, 1) for (y, z) in ((-0.45, 0.08), (0.45, 0.08), (0.45, 0.4), (-0.45, 0.4), (0.0, 0.41))], 'oakD')
    for i in range(3):
        x = -1.15 + i * 1.15
        z0 = 0.43 + 0.006 * i
        X.soft_hull(m, [(x + sx * 0.54, y, z) for sx in (-1, 1) for (y, z) in ((-0.48, z0), (0.22, z0), (0.22, z0 + 0.16), (-0.46, z0 + 0.18))], 'seatD', bulge=0.06)
    X.soft_hull(m, [(sx * 1.8, y, z) for sx in (-1, 1) for (y, z) in ((0.2, 0.42), (0.5, 0.42), (0.5, 1.0), (0.3, 1.02))], 'seatD', bulge=0.06)
    for sx in (-1, 1):
        X.soft_hull(m, [(sx * x, y, z) for x in (1.62, 1.85) for (y, z) in ((-0.5, 0.4), (0.5, 0.4), (0.5, 0.78), (-0.5, 0.78))], 'seatD', bulge=0.1)
    for i in range(7):   # the buttons across the back
        for j in range(2):
            poly(m, [(-1.5 + i * 0.5 + math.cos(a) * 0.025, 0.2, 0.62 + j * 0.16 + math.sin(a) * 0.025) for a in [k / 6 * 2 * math.pi for k in range(6)]], 'black', (0, -1, 0))
    for x in (-1.7, 1.7):
        for y in (-0.38, 0.38):
            X.ccyl(m, x, y, 0.0, 0.05, 0.08, 'brass', ch=0.01, seg=8)
    make('Sofa', m, ao, cols=[cb(-1.85, -0.5, 0.0, 1.85, 0.5, 0.6), cb(-1.85, 0.2, 0.6, 1.85, 0.5, 1.0)])


def flags(pal, ao):
    """[4, 4] of the foyer's marble flag floor (an overlay on the carpet, "@layer 0"): a stone bed with a moulded
    edge, sixteen 1 m flags in a chequer of pale and grey-veined marble, a brass strip on the bay's +X / +Y joints;
    Flags_B carries a compass-star inlay in its middle four flags"""
    for v in ('', '_B'):
        m = new(pal)
        X.hullp(m, [(x, y, z) for x in (-2.0, 2.0) for y in (-2.0, 2.0) for z in (0.0, 0.012)] +
                [(x * 1.995, y * 1.995, 0.016) for x in (-1, 1) for y in (-1, 1)], 'stoneD', ink=False)
        rnd = random.Random(7 if v else 3)
        for i in range(4):
            for j in range(4):
                x0, y0 = -2.0 + i, -2.0 + j
                if v and 1 <= i <= 2 and 1 <= j <= 2:
                    continue
                c = 'marble' if (i + j) % 2 == 0 else 'marbleD'
                uq(m, x0 + 0.012, x0 + 0.988, y0 + 0.012, y0 + 0.988, 0.02, c)
                if c == 'marble':   # a few grey veins
                    a = rnd.uniform(0.15, 0.85)
                    poly(m, [(x0 + 0.1, y0 + a, 0.0235), (x0 + 0.5, y0 + a + 0.08, 0.0235), (x0 + 0.9, y0 + a - 0.04, 0.0235), (x0 + 0.9, y0 + a - 0.025, 0.0235),
                             (x0 + 0.5, y0 + a + 0.095, 0.0235), (x0 + 0.1, y0 + a + 0.012, 0.0235)][::-1], 'stone', (0, 0, 1))
        uq(m, 1.99, 2.0, -2.0, 2.0, 0.021, 'brass')
        uq(m, -2.0, 1.99, 1.99, 2.0, 0.021, 'brass')
        if v:   # the compass star: a navy disc, a brass ring, an eight-point star
            uq(m, -1.0 + 0.012, 1.0 - 0.012, -1.0 + 0.012, 1.0 - 0.012, 0.02, 'marble')
            disc(m, 0.0, 0.0, 0.0235, 0.9, 'brassD', seg=24)
            disc(m, 0.0, 0.0, 0.0265, 0.84, 'navy', seg=24)
            pts = []
            for k in range(16):
                a = k / 16 * 2 * math.pi + math.pi / 2
                r = 0.8 if k % 2 == 0 else (0.22 if k % 4 == 1 or k % 4 == 3 else 0.3)
                pts.append((math.cos(a) * r, math.sin(a) * r, 0.0295))
            for k in range(16):   # fan from the centre so the concave star stays clean
                q = pts[k], pts[(k + 1) % 16]
                poly(m, [(0.0, 0.0, 0.0295), q[0], q[1]], 'gold' if k % 2 == 0 else 'brass', (0, 0, 1))
            disc(m, 0.0, 0.0, 0.0325, 0.08, 'crimson', seg=10)
        make('Flags' + v, m, ao)


def rug(pal, ao):
    """[6, 4] a large patterned wool rug (an overlay, "@layer 0"): a field with a lozenge medallion and corner
    spandrels inside a guarded border of small diamonds, fringes on the short ends; two colourways"""
    for v, (field, border, mot, guard) in (('', ('crimson', 'navy', 'gold', 'cream')), ('_B', ('navy', 'crimson', 'gold', 'cream'))):
        m = new(pal)
        L, W = 2.7, 1.8
        X.hullp(m, [(x, y, z) for x in (-L, L) for y in (-W, W) for z in (0.0, 0.004)] +
                [(x * (L - 0.01), y * (W - 0.01), 0.012) for x in (-1, 1) for y in (-1, 1)], border, ink=False)
        uq(m, -L + 0.08, L - 0.08, -W + 0.08, W - 0.08, 0.015, guard)
        uq(m, -L + 0.12, L - 0.12, -W + 0.12, W - 0.12, 0.018, border)
        uq(m, -L + 0.36, L - 0.36, -W + 0.36, W - 0.36, 0.021, guard)
        uq(m, -L + 0.4, L - 0.4, -W + 0.4, W - 0.4, 0.024, field)
        # the border's diamonds
        for (n, a0, a1, fixed, horiz) in ((18, -L + 0.3, L - 0.3, W - 0.24, True), (18, -L + 0.3, L - 0.3, -W + 0.24, True),
                                          (10, -W + 0.3, W - 0.3, L - 0.24, False), (10, -W + 0.3, W - 0.3, -L + 0.24, False)):
            for k in range(n):
                t = a0 + (a1 - a0) * (k + 0.5) / n
                d = [(t, fixed + 0.08), (t + 0.08, fixed), (t, fixed - 0.08), (t - 0.08, fixed)]
                poly(m, [((x, y, 0.027) if horiz else (y, x, 0.027)) for (x, y) in (d if horiz else d[::-1])], mot, (0, 0, 1))
        # the medallion: two nested lozenges and a rosette
        for (r, c, z) in ((1.0, guard, 0.027), (0.85, border, 0.030), (0.5, mot, 0.033)):
            poly(m, [(r * 1.5, 0.0, z), (0.0, r, z), (-r * 1.5, 0.0, z), (0.0, -r, z)], c, (0, 0, 1))
        for k in range(8):
            a = k / 8 * 2 * math.pi
            disc(m, math.cos(a) * 0.22, math.sin(a) * 0.22, 0.036, 0.07, field, seg=8)
        disc(m, 0.0, 0.0, 0.036, 0.1, guard, seg=10)
        for sx in (-1, 1):   # corner spandrels
            for sy in (-1, 1):
                poly(m, [(sx * (L - 0.4), sy * (W - 0.4), 0.027), (sx * (L - 1.1), sy * (W - 0.4), 0.027), (sx * (L - 0.4), sy * (W - 0.9), 0.027)][::(1 if sx * sy > 0 else -1)], mot, (0, 0, 1))
        for sx in (-1, 1):   # fringes
            for k in range(24):
                y = -W + 0.1 + k * (2 * W - 0.2) / 23
                uq(m, *((L, L + 0.1) if sx > 0 else (-L - 0.1, -L)), y - 0.015, y + 0.015, 0.004, 'cream')
        make('Rug' + v, m, ao)


def easel(pal, ao):
    """[2, 1] an oak A-frame easel (front -Y) holding a lettered sign board for the day's lectures, a chalk tray"""
    m = new(pal)
    for sx in (-1, 1):
        rod(m, (sx * 0.42, -0.25, 0.0), (sx * 0.2, 0.0, 1.9), 0.025, 'oakD')
    rod(m, (0.0, 0.45, 0.0), (0.0, 0.03, 1.85), 0.022, 'oakD')
    rod(m, (-0.32, -0.19, 0.6), (0.32, -0.19, 0.6), 0.015, 'brass', ink=False)
    bb(m, -0.45, 0.45, -0.24, -0.12, 0.62, 0.66, 'oak')
    with at(m, 0.0, -0.13, 0.68, rx=-8):
        bb(m, -0.42, 0.42, -0.02, 0.0, 0.0, 1.1, 'oakD')
        A = X.art('black', 0.02)
        A.flat(UK.rect(-1, -1.3, 1, 1.3), 'cream')
        A.flat(UK.rect(-1, 0.75, 1, 1.3), 'navy')
        A.word('TODAY', 0.0, 0.92, 0.26, 'gold', font='display', maxw=1.6)
        A.word('10:00  ROBOTICS 101', 0.0, 0.35, 0.15, 'navy', font='cond', maxw=1.8)
        A.word('12:00  OPTICS', 0.0, 0.0, 0.15, 'navy', font='cond', maxw=1.8)
        A.word('15:00  CALCULUS', 0.0, -0.35, 0.15, 'navy', font='cond', maxw=1.8)
        A.form([(-0.5, -0.8), (0.3, -0.8), (0.3, -0.65), (0.6, -0.95), (0.3, -1.25), (0.3, -1.1), (-0.5, -1.1)], 'crimson', lo='curtainD')
        X.poster(m, A, -0.38, 0.38, 0.04, 1.06, -0.02, frame_c='oak', card='cream', w=0.03, d=0.02)
    for x in (-0.25, 0.1):
        rod(m, (x, -0.2, 0.665), (x + 0.1, -0.2, 0.67), 0.008, 'paper', ink=False)
    make('Easel', m, ao, cols=[cb(-0.45, -0.3, 0.0, 0.45, 0.45, 1.8)])


def trolley(pal, ao):
    """[2, 1] a library book trolley: oak ends, two sloped shelves of mixed books, a push bar, castors"""
    m = new(pal)
    rnd = random.Random(11)
    SEED = 21
    for sx in (-1, 1):
        X.hullp(m, [(sx * x, y, z) for x in (0.72, 0.75) for (y, z) in ((-0.3, 0.12), (0.3, 0.12), (0.3, 0.95), (0.0, 1.0), (-0.3, 0.95))], 'oak')
        rod(m, (sx * 0.73, 0.0, 1.0), (sx * 0.73, 0.0, 1.12), 0.02, 'brass', ink=False)
        for y in (-0.24, 0.24):
            X.ccyl(m, sx * 0.62, y, 0.0, 0.05, 0.04, 'black', ch=0.01, seg=10)
            rod(m, (sx * 0.62, y, 0.05), (sx * 0.62, y, 0.12), 0.015, 'steelD', ink=False)
    rod(m, (-0.73, 0.0, 1.12), (0.73, 0.0, 1.12), 0.018, 'brass', ink=False)
    bb(m, -0.72, 0.72, -0.3, 0.3, 0.12, 0.16, 'oakD')
    cols = ('crimson', 'navy', 'green', 'oakD', 'cream', 'teal2', 'gold', 'slideB', 'brassD')
    for side in (-1, 1):
        rnd = random.Random(SEED + side)
        with at(m, 0.0, side * 0.15, 0.16, rx=side * 12):
            bb(m, -0.716, 0.716, -0.14, 0.14, 0.0, 0.025, 'oak', ink=False)
            x = -0.7 + (0.0 if side < 0 else 0.0045)
            while x < 0.66:
                t = rnd.uniform(0.05, 0.09)
                h = rnd.uniform(0.2, 0.3)
                if rnd.random() < 0.12 and x < 0.4:   # a book leaning over
                    with at(m, x + 0.12, 0.0, 0.025, ry=-70):
                        bb(m, 0.0, h, -0.1, 0.1, -t, 0.0, rnd.choice(cols), ink=False)
                    x += 0.26
                    continue
                bb(m, x, x + t, -0.11, 0.11, 0.025, 0.025 + h, rnd.choice(cols), ink=False)
                x += t + 0.003
        with at(m, 0.0, side * 0.15, 0.55, rx=side * 12):
            bb(m, -0.716, 0.716, -0.14, 0.14, 0.0, 0.025, 'oak', ink=False)
            x = -0.7 + (0.0 if side < 0 else 0.0045)
            while x < 0.66:
                t = rnd.uniform(0.05, 0.09)
                h = rnd.uniform(0.18, 0.28)
                bb(m, x, x + t, -0.11, 0.11, 0.025, 0.025 + h, rnd.choice(cols), ink=False)
                x += t + 0.003
    make('Trolley', m, ao, cols=[cb(-0.76, -0.32, 0.0, 0.76, 0.32, 1.12)])


def build_foyer(pal, ao):
    orrery(pal, ao)
    kiosk(pal, ao)
    bench(pal, ao)
    case(pal, ao)
    plant(pal, ao)
    column(pal, ao)
    sofa(pal, ao)
    flags(pal, ao)
    rug(pal, ao)
    easel(pal, ao)
    trolley(pal, ao)
    X.guard_rails(F, pal, ao, 'brass', kick='oakD', post_c='brassD')
