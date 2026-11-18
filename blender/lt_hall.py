"""kit-lecturehall: the theatre itself (see lt_base.py).

Row_1 .. Row_8 [4, 2]: one module of a seating tier (top TIER x k): the carpeted slab, its oak-panelled riser, the
  writing desk along the front edge on cast brackets with its modesty panel, six tip-up seats facing the stage (+Y);
  the back half is the row's walkway. Walkable slab, the desk and seats are cover.
Aisle_1 .. Aisle_8 [2, 2]: the aisle at tier k: two carpeted steps (TIER / 2 each) with brass nosings and step lights.
Cross [2, 2]: the cross aisle behind the top tier (TIER x 8), its panelled back face toward the rear foyer and a brass
  guard rail. Stair [2, 8]: a stone stair with oak handrails from the rear foyer up to the cross aisle (rising +Y).
Stage [4, 4]: the oak stage (0.9 m) with its panelled front and a brass nosing; StageStep [2, 2]: three steps up to it.
Landmark_Lectern [2, 2] and Landmark_Demo [6, 2]: the oak lectern with its lamp, microphone and the college crest; the
  demonstration bench with a Van de Graaff generator, a jointed robot arm model, glassware, a pendulum.
Partition: a double-sided glazed oak screen (runs) between the rake and the side corridors."""
import math
import random

from lt_base import *  # noqa: F401,F403
import lt_base as B
import mx_lib as X

STAGE = 0.9


def row(pal, ao, k):
    h = TIER * k
    m = new(pal)
    bb(m, -2.0, 2.0, -1.0, 1.0, 0.0, h, 'carpet', ink=False, ch=0.01)
    flat_y(m, -1.995, 1.995, 1.003, max(0.0, h - TIER), h - 0.004, 'oak', face=1)
    flat_y(m, -1.995, 1.995, 1.006, max(0.0, h - TIER) + 0.03, max(0.0, h - TIER) + 0.07, 'oakD', face=1)
    flat_z(m, -1.99, 1.99, -0.99, -0.95, h + 0.003, 'carpetL')
    # the desk: top, modesty panel down the front, cast brackets
    bb(m, -2.0, 2.0, 0.6, 1.0, h + 0.72, h + 0.77, 'oakL', ch=0.01)
    bb(m, -2.0, 2.0, 0.955, 0.995, h + 0.004, h + 0.72, 'oak', ink=False)
    flat_y(m, -1.9, 1.9, 0.998 + 0.003, h + 0.1, h + 0.62, 'oakD', face=1)
    flat_y(m, -1.85, 1.85, 1.001 + 0.006, h + 0.14, h + 0.58, 'oak', face=1)
    for x in (-1.98, -0.66, 0.66, 1.98):
        X.hullp(m, [(x + dx, y, z) for dx in (-0.015, 0.015) for (y, z) in ((0.95, h + 0.72), (0.62, h + 0.72), (0.95, h + 0.4))], 'steelD', ink=False)
    for i in range(6):
        B.theatre_seat(m, -1.65 + i * 0.66, 0.28, h, up=(i + k) % 3 == 0)
    # a few things left on the desks: notebooks, a cup, a pen
    rnd = random.Random(k)
    for i in range(2):
        x = (-1.3, 0.9)[i] + rnd.uniform(-0.25, 0.25)
        with at(m, x, 0.8, h + 0.77, deg=rnd.uniform(-25, 25)):
            bb(m, -0.11, 0.11, -0.15, 0.15, 0.0, 0.012, rnd.choice(['crimson', 'navy', 'green', 'slideY']), ink=False)
            flat_z(m, -0.1, 0.1, -0.14, 0.14, 0.0155, 'paper')
    make('Row_%d' % k, m, ao, cols=[cb(-2.0, -1.0, 0.0, 2.0, 1.0, h, True), cb(-2.0, -0.05, h, 2.0, 1.0, h + 1.0)])


def aisle(pal, ao, k):
    h = TIER * k
    m = new(pal)
    g = new(pal)
    lo = h - TIER / 2
    bb(m, -1.0, 1.0, 0.0, 1.0, 0.0, lo, 'carpet', ink=False, ch=0.01)
    bb(m, -1.0, 1.0, -1.0, 0.0, 0.0, h, 'carpet', ink=False, ch=0.01)
    for (y0, z, zb) in ((0.0, h, lo), (1.0, lo, max(0.0, h - TIER))):
        flat_z(m, -0.95, 0.95, y0 - 0.06, y0 - 0.006, z + 0.003, 'brass')
        flat_y(m, -0.97, 0.97, y0 + 0.003, zb + 0.004, z - 0.004, 'oak', face=1)
        for x in (-0.6, 0.6):
            flat_y(m, x - 0.05, x + 0.05, y0 + 0.006, zb + 0.03, zb + 0.07, 'steelD', face=1)
            flat_y(g, x - 0.04, x + 0.04, y0 + 0.009, zb + 0.035, zb + 0.065, 'lampW', face=1)
    make('Aisle_%d' % k, m, ao, cols=[cb(-1.0, 0.0, 0.0, 1.0, 1.0, lo, True), cb(-1.0, -1.0, 0.0, 1.0, 0.0, h, True)])
    make_glow('Aisle_%d_LED' % k, g)


def cross(pal, ao):
    """the cross aisle at the top of the rake: its slab, the panelled back face (toward -Y, the rear foyer), a brass
    rail along the back edge"""
    h = TIER * 8
    m = new(pal)
    bb(m, -1.0, 1.0, -1.0, 1.0, 0.0, h, 'carpet', ink=False, ch=0.01)
    flat_y(m, -0.995, 0.995, -1.003, 0.0, h - 0.004, 'oak')
    for x in (-0.5, 0.5):
        flat_y(m, x - 0.42, x + 0.42, -1.006, 0.3, h - 0.4, 'oakL')
        flat_y(m, x - 0.36, x + 0.36, -1.009, 0.36, h - 0.46, 'oak')
    X.moulding(m, -1.0, 1.0, -1.0, h - 0.18, h - 0.004, 0.06, 'oakD', hull='noside')
    rod(m, (0.0, -0.92, h), (0.0, -0.92, h + 1.0), 0.025, 'brass', ink=False)
    rod(m, (-1.0, -0.92, h + 1.02), (1.0, -0.92, h + 1.02), 0.035, 'brass')
    rod(m, (-1.0, -0.92, h + 0.5), (1.0, -0.92, h + 0.5), 0.018, 'brass', ink=False)
    make('Cross', m, ao, cols=[cb(-1.0, -1.0, 0.0, 1.0, 1.0, h, True), cb(-1.0, -0.97, h, 1.0, -0.87, h + 1.05)])
    # the open module over a stair head: no rail, a brass nosing where the stair arrives
    m = new(pal)
    bb(m, -1.0, 1.0, -1.0, 1.0, 0.0, h, 'carpet', ink=False, ch=0.01)
    flat_z(m, -0.95, 0.95, -0.995, -0.93, h + 0.003, 'brass')
    rod(m, (-0.98, -0.92, h), (-0.98, -0.92, h + 1.02), 0.03, 'brass', ink=False)
    rod(m, (0.98, -0.92, h), (0.98, -0.92, h + 1.02), 0.03, 'brass', ink=False)
    make('CrossOpen', m, ao, cols=[cb(-1.0, -1.0, 0.0, 1.0, 1.0, h, True)])


def stair(pal, ao):
    """a stone stair [2, 8] from the rear foyer up to the cross aisle (rising +Y), oak handrails on iron balusters"""
    top = TIER * 8
    m = new(pal)
    cols = X.stair(m, 1.7, 8.0, top, 12, 0.6, 'stone', 'oakD', 'oak', nose='brass')
    make('Stair', m, ao, cols=cols)


def stage(pal, ao):
    m = new(pal)
    bb(m, -1.996, 1.996, -2.0, 2.0, 0.0, STAGE, 'oakD', ink=False, ch=0.01)   # ends off the module joints (the wall mouldings end there)
    for i in range(9):   # the stage boards, alternating tones, joints between
        y = -1.995 + i * 0.443
        flat_z(m, -1.995, 1.995, y + 0.006, y + 0.437, STAGE + 0.003, 'oak' if i % 2 else 'oakL')
    flat_z(m, -1.99, 1.99, -1.995, -1.93, STAGE + 0.009, 'brass')
    for x in (-1.5, -0.5, 0.5, 1.5):
        flat_y(m, x - 0.42, x + 0.42, -2.003, 0.12, STAGE - 0.12, 'oak')
        flat_y(m, x - 0.36, x + 0.36, -2.006, 0.18, STAGE - 0.18, 'oakL')
    make('Stage', m, ao, cols=[cb(-2.0, -2.0, 0.0, 2.0, 2.0, STAGE, True)])
    m = new(pal)
    cols = []
    for k in range(3):
        y0 = -1.0 + k * 0.6
        zt = (k + 1) * 0.3
        bb(m, -0.9, 0.9, y0, (y0 + 0.597) if k < 2 else 1.0, 0.0, zt, 'oak', ch=0.01)
        flat_z(m, -0.88, 0.88, y0 + 0.01, y0 + 0.07, zt + 0.003, 'brass')
        cols.append(cb(-0.9, y0, 0.0, 0.9, y0 + 0.6 if k < 2 else 1.0, zt, True))
    rod(m, (0.95, -0.9, 0.0), (0.95, -0.9, 1.0), 0.025, 'brass', ink=False)
    rod(m, (0.95, 0.95, 0.9), (0.95, 0.95, 1.9), 0.025, 'brass', ink=False)
    rod(m, (0.95, -0.9, 1.0), (0.95, 0.95, 1.9), 0.03, 'brass')
    make('StageStep', m, ao, cols=cols)


def lectern(pal, ao):
    """the lectern: an oak pedestal with fielded panels and the college crest, the sloped reading desk with a lip, a
    brass reading lamp with a green shade, a gooseneck microphone, a laptop, lecture notes"""
    m = new(pal)
    g = new(pal)
    X.soft_hull(m, [(sx * w, sy * d, z) for (w, d, z) in ((0.42, 0.32, 0.0), (0.38, 0.28, 0.95)) for sx in (-1, 1) for sy in (-1, 1)], 'oak', bulge=0.03)
    X.moulding(m, -0.44, 0.44, -0.34, 0.0, 0.12, 0.04, 'oakD', hull='full')
    X.hullp(m, [(sx * 0.46, y, z) for sx in (-1, 1) for (y, z) in ((-0.38, 1.02), (0.36, 1.2), (0.36, 1.25), (-0.38, 1.07))] + [(sx * 0.4, 0.0, 0.95) for sx in (-1, 1)], 'oakD')
    with at(m, 0.0, -0.32, 0.5):
        A = X.art('black', 0.05)
        A.form([(-0.8, 0.9), (0.8, 0.9), (0.8, 0.0), (0.0, -0.9), (-0.8, 0.0)], 'navy', lo='black', hi='slideB')
        A.form(UK.star(0.0, 0.15, 0.45, 0.2), 'gold', lo='brassD')
        A.form([(-0.6, -0.15), (0.6, -0.15), (0.45, -0.45), (-0.45, -0.45)], 'crimson', lo='seatD')
        X.draw_art(m, A, 0.0, 0.0, -0.003, 0.2)
        txt(m, 'SCIENTIA ET MACHINA', 0.035, 0.0, -0.005, -0.3, 'gold', font='serif', maxw=0.6)
    with at(m, 0.0, 0.0, 1.135, rx=13.67):
        bb(m, -0.22, 0.12, -0.28, 0.1, 0.03, 0.045, 'black')
        flat_z(m, -0.2, 0.1, -0.26, 0.08, 0.0485, 'navy')
        X.hullp(m, [(-0.22, 0.1, 0.045), (0.12, 0.1, 0.045), (-0.22, 0.13, 0.25), (0.12, 0.13, 0.25), (-0.22, 0.12, 0.045), (0.12, 0.12, 0.045)], 'black', ink=False)
        bb(m, 0.16, 0.38, -0.25, 0.05, 0.03, 0.036, 'paper', ink=False)
        for j in range(5):
            flat_z(m, 0.18, 0.34 - 0.04 * (j % 2), -0.22 + j * 0.05, -0.21 + j * 0.05, 0.0395, 'steelD')
    # the reading lamp and the microphone
    rod(m, (0.3, 0.25, 1.22), (0.3, 0.25, 1.5), 0.012, 'brass', ink=False)
    X.ccyl(m, 0.3, 0.25, 1.2, 0.06, 0.03, 'brass', ch=0.01, seg=12)
    with at(m, 0.3, 0.12, 1.5, rx=70):
        X.ccyl(m, 0.0, 0.0, -0.05, 0.05, 0.1, 'green', ch=0.015, seg=14, r_top=0.07)
    with at(g, 0.3, 0.12, 1.5, rx=70):
        disc(g, 0.0, 0.0, -0.052, 0.045, 'lampW', seg=12)
    X.tube(m, [(-0.3, 0.25, 1.2), (-0.32, 0.18, 1.4), (-0.28, 0.0, 1.52), (-0.24, -0.12, 1.48)], 0.008, 'black', seg=6, ink=False)
    X.ccyl(m, -0.24, -0.14, 1.44, 0.02, 0.06, 'black', ch=0.006, seg=10)
    make('Landmark_Lectern', m, ao, bevel=0.01, cols=[cb(-0.46, -0.4, 0.0, 0.46, 0.38, 1.3)])
    make_glow('Landmark_Lectern_LED', g)


def demo_bench(pal, ao):
    """the demonstration bench [6, 2]: a black-topped oak bench with cupboards and a gas tap, on it a Van de Graaff
    generator (the polished sphere on its column), a jointed robot arm model on a base, glassware in a rack, a
    pendulum in a brass frame"""
    m = new(pal)
    bb(m, -2.8, 2.8, -0.6, 0.6, 0.0, 0.88, 'oak')
    bb(m, -2.85, 2.85, -0.65, 0.65, 0.88, 0.94, 'black')
    for i in range(4):
        x = -2.1 + i * 1.4
        flat_y(m, x - 0.6, x + 0.6, -0.603, 0.1, 0.8, 'oakL')
        flat_y(m, x - 0.54, x + 0.54, -0.606, 0.16, 0.74, 'oak')
        rod(m, (x + 0.4, -0.6, 0.62), (x + 0.4, -0.66, 0.62), 0.015, 'brass', ink=False)
    # Van de Graaff
    X.ccyl(m, -2.0, 0.0, 0.94, 0.22, 0.12, 'black', ch=0.03, seg=14)
    rod(m, (-2.0, 0.0, 1.06), (-2.0, 0.0, 1.75), 0.08, 'glass')
    m.sp((-2.0, 0.0, 1.95), 0.27, 'chrome', seg=(14, 8))
    # the robot arm model: base, shoulder, upper and fore arm, a gripper
    X.ccyl(m, -0.6, 0.0, 0.94, 0.2, 0.08, 'slideO', ch=0.02, seg=14)
    X.ccyl(m, -0.6, 0.0, 1.02, 0.12, 0.14, 'steelD', ch=0.02, seg=12)
    rod(m, (-0.6, 0.0, 1.16), (-0.35, 0.0, 1.62), 0.06, 'slideO')
    m.sp((-0.35, 0.0, 1.62), 0.08, 'steelD', seg=(10, 6))
    rod(m, (-0.35, 0.0, 1.62), (0.05, 0.0, 1.45), 0.05, 'slideO')
    for s in (-1, 1):
        X.hullp(m, [(0.05 + dx, s * 0.04 + dy, 1.45 + dz) for dx in (0.0, 0.14) for dy in (-0.012, 0.012) for dz in (-0.02, 0.02)], 'steelD', ink=False)
    # glassware rack, flasks and a pendulum frame
    bb(m, 0.6, 1.3, -0.2, 0.2, 0.94, 0.98, 'oakD', ink=False)
    for i, (c, r, hh) in enumerate((('glass', 0.07, 0.24), ('slideL', 0.05, 0.3), ('glass', 0.09, 0.2), ('slideG', 0.05, 0.28))):
        x = 0.7 + i * 0.18
        X.ccyl(m, x, 0.0, 0.98, r, hh * 0.6, 'glass', ch=0.02, seg=12, r_top=r * 0.5)
        X.ccyl(m, x, 0.0, 0.98 + hh * 0.6, r * 0.35, hh * 0.4, 'glass', ch=0.005, seg=10)
        X.ccyl(m, x, 0.0, 0.985, r * 0.85, hh * 0.25, c, ch=0.01, seg=12, r_top=r * 0.7) if c != 'glass' else None
    for x in (1.7, 2.6):
        rod(m, (x, 0.0, 0.94), (x, 0.0, 1.9), 0.02, 'brass', ink=False)
    rod(m, (1.7, 0.0, 1.9), (2.6, 0.0, 1.9), 0.025, 'brass')
    rod(m, (2.15, 0.0, 1.9), (2.3, 0.0, 1.3), 0.004, 'black', ink=False)
    m.sp((2.31, 0.0, 1.26), 0.06, 'brass', seg=(10, 6))
    make('Landmark_Demo', m, ao, bevel=0.01, cols=[cb(-2.85, -0.65, 0.0, 2.85, 0.65, 0.94), cb(-2.3, -0.3, 0.94, -1.7, 0.3, 2.2)])


def partition(pal, ao):
    """a double-sided oak and glass screen module (1 m along Blender Y, runs): oak lower panels, frosted glass to 3 m
    in an oak frame, a moulded cap"""
    m = new(pal)
    bb(m, -0.06, 0.06, -0.497, 0.497, 0.0, 1.08, 'oak', ink=False)
    for s in (-1, 1):
        poly(m, [(s * 0.063, -0.42, 0.15), (s * 0.063, 0.42, 0.15), (s * 0.063, 0.42, 0.95), (s * 0.063, -0.42, 0.95)], 'oakL', (s, 0, 0))
    bb(m, -0.05, 0.05, -0.47, 0.47, 1.12, 2.98, 'glass', ink=False)
    for y in (-0.497, 0.497):
        m.bx(-0.07, 0.07, y - 0.045 if y > 0 else y, y if y > 0 else y + 0.045, 1.14, 2.995, 'oakD', hull='none')
    m.bx(-0.08, 0.08, -0.5, 0.5, 1.08, 1.14, 'oakD', hull='noend')
    m.bx(-0.08, 0.08, -0.5, 0.5, 3.0, 3.12, 'oakD', hull='noend')
    for s in (-1, 1):
        poly(m, [(s * 0.053, -0.4, 2.0), (s * 0.053, 0.4, 2.0), (s * 0.053, 0.4, 2.12), (s * 0.053, -0.4, 2.12)], 'skyL', (s, 0, 0))
    make('Partition', m, ao, cols=[cb(-0.08, -0.5, 0.0, 0.08, 0.5, 3.12)])


def build_hall(pal, ao):
    for k in range(1, 9):
        row(pal, ao, k)
        aisle(pal, ao, k)
    cross(pal, ao)
    stair(pal, ao)
    stage(pal, ao)
    lectern(pal, ao)
    demo_bench(pal, ao)
    partition(pal, ao)
