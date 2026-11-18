"""kit-oilrig backdrop (placed by the theme's backdrop.build): the sea (welded swell tiles in three water tones), the
jacket legs and brace bays under every deck (ring stiffeners, anodes, the splash-zone band, a boat landing), the
bridge girders under the trails and the hatch platform, the flare boom with its tip and the flame (fire cells draw
unlit), a far platform on the horizon and the standby supply vessel (see or_base.py)."""
import math

import nk_lib as N
from nk_lib import obox, i_beam, railing, frame_board
from or_base import kit

TAU = N.TAU
SEA = -26.0


def sea_tile(k, seed, S=100.0, n=10):
    """an S x S m patch of sea at z = 0: one welded grid (gentle swells) with faces in three water tones"""
    rnd = N.seeded(seed)
    m = k.m
    P = m.parent
    hv = {}
    vs = {}
    for i in range(n + 1):
        for j in range(n + 1):
            x, y = -S / 2 + S * i / n, -S / 2 + S * j / n
            z = 0.0 if i in (0, n) or j in (0, n) else 0.18 * math.sin(x * 0.21 + y * 0.07) + rnd.uniform(-0.05, 0.05)
            vs[(i, j)] = m.bm.verts.new(P @ N.Vector((x, y, z)))
    fs = []
    for i in range(n):
        for j in range(n):
            f = m.bm.faces.new((vs[(i, j)], vs[(i + 1, j)], vs[(i + 1, j + 1)], vs[(i, j + 1)]))
            fs.append(f)
    m.nshape += 1
    for f in fs:
        f.normal_update()
        if f.normal.z < 0:
            f.normal_flip()
        c = f.calc_center_median()
        w = math.sin(c.x * 0.13 + c.y * 0.05 + seed) + rnd.uniform(-0.6, 0.6)
        f.material_index = m.pal.index('oceanL' if w > 1.05 else ('oceanD' if w < -0.9 else 'sea'))
        f[m.shape] = m.nshape
    k._mark(False)


def jacket_leg(k, landing=False):
    """one jacket leg from under the deck (z -1.5) into the sea: a battered tube with ring stiffeners, anodes,
    the splash-zone band at the waterline, brace stubs; optionally the boat landing with its fenders and ladder"""
    top, bot = -1.5, SEA - 14.0
    k.tube((0, 0, top), (0.4, 0.4, bot), 1.15, 'hazY', seg=16)
    k.bb(-1.6, 1.6, -1.6, 1.6, top - 0.2, top + 0.02, 'steelD')
    for z in (-6.0, -14.0, -20.0):
        t = (z - top) / (bot - top)
        x = 0.4 * t
        k.tube((x, x, z - 0.15), (x, x, z + 0.15), 1.22, 'orangeD', seg=16, ink=False)
    t = (SEA - top) / (bot - top)
    x = 0.4 * t
    k.tube((x, x, SEA - 1.5), (x, x, SEA + 1.8), 1.19, 'rustD', seg=16, ink=False)
    k.tube((x, x, SEA + 1.8), (x, x, SEA + 2.2), 1.2, 'rust', seg=16, ink=False)
    for (z, a) in ((-10.0, 0.3), (-17.0, 2.4)):
        t = (z - top) / (bot - top)
        x = 0.4 * t
        k.bb(x + math.cos(a) * 1.15 - 0.15, x + math.cos(a) * 1.15 + 0.15, x + math.sin(a) * 1.15 - 0.15, x + math.sin(a) * 1.15 + 0.15, z - 0.6, z + 0.6, 'steelD')
    if landing:
        t = (SEA - top) / (bot - top)
        x = 0.4 * t
        k.bb(x - 3.0, x - 1.0, x - 2.0, x + 2.0, SEA + 2.6, SEA + 2.9, 'grate')
        railing(k, x - 3.0, x - 1.0, x - 2.0, SEA + 2.9, 'hazY', h=1.0, posts=1.0, toe='hazY')
        for yy in (-1.6, 0.0, 1.6):
            k.tube((x - 3.1, x + yy, SEA - 1.0), (x - 3.1, x + yy, SEA + 2.6), 0.18, 'hazK', seg=6)
        N.ladder(k, x - 1.2, x + 2.05, SEA - 0.8, SEA + 2.9, 'hazY')


def jacket_bay(k, L=32.0):
    """a 32 m bay between two legs (along X): the horizontal braces at -8 and -18 m and the X-braces between them"""
    for z in (-8.0, -18.0):
        k.tube((-L / 2 + 1.1, 0, z), (L / 2 - 1.1, 0, z), 0.55, 'hazY', seg=8)
    k.tube((-L / 2 + 1.0, 0, -8.6), (L / 2 - 1.0, 0, -17.4), 0.45, 'hazY', seg=8)
    k.tube((-L / 2 + 1.0, 0, -17.4), (L / 2 - 1.0, 0, -8.6), 0.45, 'hazY', seg=8)
    k.tube((-L / 2 + 1.0, 0, -18.6), (0.0, 0, SEA - 6.0), 0.4, 'hazY', seg=7)
    k.tube((L / 2 - 1.0, 0, -18.6), (0.0, 0, SEA - 6.0), 0.4, 'hazY', seg=7)
    # the cellar deck girders under the deck plate (seen from the bridges and the sea)
    i_beam(k, (-L / 2 + 1.3, 0, -2.4), (L / 2 - 1.3, 0, -2.4), 1.6, 0.6, 'steel')
    # risers and a conductor clamped along the bay
    for (x, r) in ((-6.0, 0.35), (8.0, 0.3)):
        k.tube((x, 1.4, -1.5), (x, 1.4, SEA - 4.0), r, 'steelD' if r < 0.3 else 'pipeY', seg=8)
        for z in (-8.0, -18.0):
            k.bb(x - r - 0.15, x + r + 0.15, 0.4, 1.4 + r + 0.15, z - 0.25, z + 0.25, 'steelD')


def bridge_under(k, L=2.0):
    """2 m of a bridge's underside (along Y; the theme lays them end to end under every trail): two box girders, a
    floor beam, the deck plate's underside, a cable tray"""
    for s in (-1, 1):
        k.bb(s * 2.25 - 0.3, s * 2.25 + 0.3, -L / 2, L / 2, -1.2, -0.02, 'orange')
        k.bb(s * 2.25 - 0.32, s * 2.25 + 0.32, -L / 2 + 0.01, L / 2 - 0.01, -1.24, -1.18, 'orangeD', ink=False)
    i_beam(k, (-1.95, 0.0, -0.32), (1.95, 0.0, -0.32), 0.56, 0.2, 'orangeD')
    k.bb(-1.95, 1.95, -L / 2, L / 2, -0.06, -0.025, 'steelD')
    k.bb(1.2, 1.7, -L / 2 + 0.05, L / 2 - 0.05, -0.9, -0.75, 'galvD')
    for i in range(3):
        k.tube((1.3 + i * 0.15, -L / 2 + 0.05, -0.72), (1.3 + i * 0.15, L / 2 - 0.05, -0.72), 0.03, 'rubber', seg=6, ink=False)


def hatch_under(k):
    """the little platform under the hatch room: a 7 x 7 m cellar deck on two legs, girders, a ladder down"""
    i_beam(k, (-3.4, -3.4, -0.7), (3.4, -3.4, -0.7), 1.3, 0.4, 'steel')
    i_beam(k, (-3.4, 3.4, -0.7), (3.4, 3.4, -0.7), 1.3, 0.4, 'steel')
    i_beam(k, (-3.4, -3.4, -0.71), (-3.4, 3.4, -0.71), 1.24, 0.36, 'steel')
    i_beam(k, (3.4, -3.4, -0.71), (3.4, 3.4, -0.71), 1.24, 0.36, 'steel')
    k.bb(-3.4, 3.4, -3.4, 3.4, -0.075, -0.04, 'steelD')
    for x in (-2.8, 2.8):
        k.tube((x, 0, -1.4), (x * 1.1, 0, SEA - 10.0), 0.9, 'hazY', seg=14)
        k.tube((x * 1.08, 0, SEA - 1.0), (x * 1.08, 0, SEA + 1.6), 0.94, 'rustD', seg=14, ink=False)
    k.tube((-2.8, 0, -9.0), (2.8, 0, -9.0), 0.4, 'hazY', seg=10)


def flare_boom(k):
    """the flare boom: a triangular lattice boom rising 20 degrees out over the sea from its foot (local origin)
    for 60 m, the walkway along it, the flare tip with its heat shield and pilot lines, and the flame (fire cells
    are unlit: they burn in any light)"""
    a = math.radians(20)
    L = 60.0
    d = N.Vector((0.0, -math.cos(a), math.sin(a)))
    tip = d * L
    w0, w1 = 2.2, 0.8
    chords = []
    for (x, z) in ((-1, 0.0), (1, 0.0), (0, 1.0)):
        a0 = N.Vector((x * w0, 0.0, z * w0 * 1.4))
        a1 = tip + N.Vector((x * w1, 0.0, z * w1 * 1.4))
        chords.append((a0, a1))
        k.tube(a0, a1, 0.18, 'steel', seg=8)
    n = 10
    for i in range(n + 1):
        t = i / n
        pts = [c0.lerp(c1, t) for (c0, c1) in chords]
        for j in range(3):
            k.tube(pts[j], pts[(j + 1) % 3], 0.07, 'steel', seg=4, caps=False)
        if i < n:
            q = [c0.lerp(c1, (i + 1) / n) for (c0, c1) in chords]
            for j in range(3):
                k.tube(pts[j], q[(j + 1) % 3], 0.06, 'steel', seg=4, caps=False)
    for (x, r, c) in ((-0.4, 0.3, 'pipeY'), (0.35, 0.2, 'steelD')):
        k.tube(N.Vector((x, 0, 0.6)), tip + N.Vector((x * 0.5, 0, 0.6)), r, c, seg=10)
    # tip: the heat shield plate, the flare stack and its flame
    k.bb(tip.x - 2.0, tip.x + 2.0, tip.y - 0.3, tip.y + 0.3, tip.z - 1.0, tip.z + 2.5, 'steelD')
    k.tube(tip + N.Vector((0, -0.8, 0.0)), tip + N.Vector((0, -0.8, 6.0)), 0.6, 'steel', seg=14)
    k.tube(tip + N.Vector((0, -0.8, 6.0)), tip + N.Vector((0, -0.8, 6.6)), 0.75, 'rustD', seg=14)
    k.tube(N.Vector((-0.9, 0, 1.6)), tip + N.Vector((-0.4, 0, 1.6)), 0.04, 'hazY', seg=5, ink=False)


FLARE_TIP = N.Vector((0.0, -60.0 * math.cos(math.radians(20)) - 0.8, 60.0 * math.sin(math.radians(20)) + 6.6))


def flare_flame(k):
    """the flame at the flare tip (its own piece, so the theme can make it flicker): three nested tongues
    leaning downwind, fire cells (unlit, they burn in any light)"""
    fl = N.Vector((0, 0, 0))
    rnd = N.seeded(7)
    for i, (r, h, c) in enumerate(((2.3, 7.5, 'fire2'), (1.6, 6.5, 'fire'), (0.9, 4.5, 'flameW'))):
        pts = []
        for j in range(14):
            ang = j / 14 * TAU + rnd.uniform(-0.2, 0.2)
            pts.append((fl.x + math.cos(ang) * r * rnd.uniform(0.7, 1.0), fl.y - 0.3 * i + math.sin(ang) * r * 0.8, fl.z + 0.3 * i))
        for j in range(9):
            ang = j / 9 * TAU
            pts.append((fl.x + math.cos(ang) * r * 0.7 - 0.8, fl.y + math.sin(ang) * r * 0.5 - 0.6, fl.z + h * 0.5))
        pts.append((fl.x - 1.6 - i * 0.2, fl.y - 1.0, fl.z + h))
        pts.append((fl.x - 0.6, fl.y - 0.4, fl.z + h * 0.82))
        k.hull(pts, c, ink=(i == 0))


def lq_block(k, L=65.0, D=13.0):
    """the accommodation block behind the quarters front (local -X is the front, at x = 0; it runs along Y): the end
    walls with their windows and an external stair, the roof with its edge, the HVAC units, the radio mast, the
    lifeboat-muster sign on the end"""
    k.bb(0.0, D, -L / 2, L / 2, 0.0, 13.2, 'clad')
    k.bb(-0.04, D + 0.04, -L / 2 - 0.04, L / 2 + 0.04, 13.2, 13.5, 'cladS')
    for s in (-1, 1):
        y = s * (L / 2 + 0.002)
        for st in range(4):
            z0 = st * 3.2
            k.bx(0.2, D - 0.2, y - 0.003 if s < 0 else y, y if s < 0 else y + 0.003, z0 + 3.14, z0 + 3.26, 'cladS', ink=False)
            for i in range(4):
                x = 1.6 + i * 3.1
                if s < 0:
                    k.pane(x - 0.45, x + 0.45, z0 + 1.0, z0 + 2.2, y - 0.004, -1)
                else:
                    k.pane(x - 0.45, x + 0.45, z0 + 1.0, z0 + 2.2, y + 0.004, 1)
    # roof: HVAC units with their fans, the radio mast and its guys, a satellite dome
    for (x, y) in ((4.0, -18.0), (8.0, -6.0), (4.5, 10.0), (9.0, 22.0)):
        k.bb(x - 1.4, x + 1.4, y - 2.0, y + 2.0, 13.5, 15.0, 'cladD')
        k.cylz(x, y, 15.0, 15.12, 0.6, 'steelD', seg=8, ink=False)
    k.tube((6.5, 2.0, 13.5), (6.5, 2.0, 26.0), 0.12, 'redP', seg=8)
    for i in range(3):
        k.tube((6.5, 2.0, 18.0 + i * 3.5), (6.5, 2.0, 18.3 + i * 3.5), 0.5 - i * 0.12, 'paperW', seg=10)
    # an external stair tower on the south end: landings, flights, corner posts
    with k.at(D * 0.5, -L / 2 - 1.6, 0.0, 0):
        for st in range(4):
            z0 = st * 3.2
            k.bb(-2.0, 2.0, -1.5, 1.5, z0 + 3.0, z0 + 3.2, 'grate')
            k.tube((-2.0, -1.5, z0 + 4.3), (2.0, -1.5, z0 + 4.3), 0.03, 'galv', seg=5)
            obox(k, (-1.6, -1.2, z0 + 0.2), (1.2, -1.2, z0 + 3.0), 0.9, 0.12, 'grate', up=(0, 0, 1))
        for (x, y) in ((-1.9, -1.4), (1.9, -1.4)):
            k.tube((x, y, 0.0), (x, y, 13.2), 0.08, 'orangeD', seg=6)


FAR = lambda f: 'farC' if f.normal.z > 0.5 or f.normal.x > 0.6 else 'farD'   # lit tops and sun side, shaded rest


def far_rig(k):
    """a platform on the horizon (seen through the haze): four legs, two deck levels with modules, a derrick, a
    flare boom and its flame; faceted and lean, outlined thick for the distance"""
    for (x, y) in ((-14, -12), (14, -12), (14, 12), (-14, 12)):
        k.tube((x, y, 0.0), (x * 1.08, y * 1.08, SEA - 4), 1.6, 'farD', seg=10)
    k.bb(-17, 17, -15, 15, 0.0, 3.0, FAR)
    k.bb(-15, 4, -13, 13, 3.0, 11.0, FAR)
    k.bb(4, 15, -13, 2, 3.0, 8.0, FAR)
    k.bb(6, 15, 4, 13, 3.0, 16.0, FAR)
    for (x0, x1, z) in ((-13, 3, 6.0), (-13, 3, 9.0)):
        k.bx(x0, x1, -13.05, -13.0, z, z + 0.6, 'farD', ink=False)
    for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        k.tube((-6 + sx * 4, sy * 4, 11.0), (-6 + sx * 1.0, sy * 1.0, 40.0), 0.35, 'farD', seg=6)
    k.bb(-8, -4, -2, 2, 39.0, 41.0, FAR)
    k.tube((15, 0, 8.0), (45, 0, 22.0), 0.6, 'farD', seg=6)
    k.hull([(45 + math.cos(a) * 1.6, math.sin(a) * 1.6, 23.0) for a in [i / 7 * TAU for i in range(7)]] + [(44.0, 0.0, 29.0)], 'fire')


def supply_ship(k):
    """the standby / supply vessel holding station off the platform: hull with its boot top, the forward bridge
    house with windows and a mast, the long open cargo deck with containers and a pipe stack, the stern rails"""
    L, B = 70.0, 16.0
    st = []
    for i in range(11):
        t = i / 10
        y = -L / 2 + t * L
        w = B / 2 * (min(1.0, (1.0 - t) * 4.0) ** 0.5 if t > 0.75 else 1.0)
        st.append((y, max(0.6, w)))
    pts = []
    for (y, w) in st:
        for (u, z) in ((0.85, -3.0), (1.0, 0.5), (1.0, 4.0 + (2.0 if y > L / 2 - 14 else 0.0))):
            pts.append((w * u, y, z))
            pts.append((-w * u, y, z))
    k.hull(pts, 'redP')
    k.hull([(x * 1.01, y, z) for (x, y, z) in pts if z < 1.0], lambda f: 'redD' if f.normal.z < -0.5 else 'hazK')
    k.bb(-B / 2 + 1.0, B / 2 - 1.0, -L / 2 + 1.0, 18.0, 3.9, 4.2, 'steelD')
    k.bb(-6.5, 6.5, 18.0, 30.0, 4.0, 13.0, 'paperW')
    k.bb(-7.0, 7.0, 21.0, 30.5, 13.0, 16.5, 'paperW')
    for i in range(9):
        x = -6.0 + i * 1.5
        k.pane(x - 0.5, x + 0.5, 14.0, 15.8, 20.99, -1)
    for i in range(5):
        x = -5.0 + i * 2.5
        k.pane(x - 0.6, x + 0.6, 7.0, 8.4, 17.99, -1)
        k.pane(x - 0.6, x + 0.6, 10.0, 11.4, 17.99, -1)
    k.tube((0, 26.0, 16.5), (0, 26.0, 26.0), 0.3, 'paperW', seg=8)
    k.bb(-2.5, 2.5, 25.6, 26.4, 22.0, 22.4, 'paperW')
    N.ib_text.draw(k, 'NORTHERN WREN', 0.0, 17.98, 4.6, 1.3, 'blueD', face='y-', font='display', shadow=None)
    for (x, y, c) in ((-4.0, -20.0, 'blueP'), (4.0, -14.0, 'hazY')):
        k.bb(x - 1.2, x + 1.2, y - 3.0, y + 3.0, 4.2, 6.8, c)
    for i in range(4):
        k.tube((-6.0, -30.0 + i * 0.7, 4.6), (6.0, -30.0 + i * 0.7, 4.6), 0.3, 'pipeG', seg=8)
    for s in (-1, 1):
        k.tube((s * (B / 2 - 0.3), -L / 2 + 1.0, 5.2), (s * (B / 2 - 0.3), 18.0, 5.2), 0.08, 'paperW', seg=6)


def build_back(pal, ao):
    for i in range(2):
        k = kit(pal).begin(); sea_tile(k, 11 + i); k.finish('Sea_' + 'AB'[i], ao=False)
    k = kit(pal).begin(); jacket_leg(k); k.finish('Jacket_Leg', ao=ao)
    k = kit(pal).begin(); jacket_leg(k, landing=True); k.finish('Jacket_Landing', ao=ao)
    k = kit(pal).begin(); jacket_bay(k); k.finish('Jacket_Bay', ao=ao)
    k = kit(pal).begin(); k.edge_y = (-1.0, 1.0); bridge_under(k); k.finish('Bridge_Under', ao=ao)
    k = kit(pal).begin(); hatch_under(k); k.finish('Hatch_Under', ao=ao)
    k = kit(pal).begin(); flare_boom(k); k.finish('Flare_Boom', ao=ao)
    k = kit(pal).begin(); flare_flame(k); k.finish('Flare_Flame', ao=False)
    k = kit(pal).begin(); lq_block(k); k.finish('LQ_Block', ao=ao)
    k = kit(pal).begin(); far_rig(k); k.finish('Far_Rig', ao=False)
    k = kit(pal).begin(); supply_ship(k); k.finish('Supply_Ship', ao=ao)
