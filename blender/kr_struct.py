"""kit-secondcity structure: the house fronts (1 m modules facing -Y: a shopfront with its fascia, a recessed door
with a fanlight, a house window in a stone surround or a rusticated pier with its downpipe on the ground floor; tall
windows with depth, sills, lintels and keystones, cast-iron balconettes on the two floors above; a moulded cornice
and the slate mansard with dormers or a chimney stack), the corner piers, the market hall front (glass and iron
arches in three-module bays), the gate arch, the lane walls, the exit hatch, the weapon stand and the street floor
pieces (pavement slabs, kerbs, tram rails, puddles) -- see kr_base.py."""
import math

import nk_lib as N
from nk_lib import obox, frame_board, shape, circ
from kr_base import kit, H, G1, F1, F2, CORN, ROOF

YF = -0.5
BODY = -0.38   # the wall body behind the openings


def band(z):
    """the front's paint by height: the stone plinth, the wall, the stone course under the first floor"""
    if z < 0.5:
        return 'stoneD'
    if G1 - 0.25 < z < G1 + 0.05:
        return 'trimA'
    return 'wallA'


def upper_window(k, z0, balcony=False):
    """a tall first / second floor window: the opening's depth, the pane, sash bars, a sill and a lintel with its
    keystone; an iron balconette on the first floor of an entrance bay"""
    x0, x1, z1 = -0.27, 0.27, z0 + 2.05
    N.reveal(k, x0, x1, z0, z1, YF, 0.11, 'wallAD', back='glass')
    yb = YF + 0.105
    k.bx(-0.012, 0.012, yb - 0.012, yb, z0, z1, 'iron', ink=False)
    for z in (z0 + 0.95, z1 - 0.5):
        k.bx(x0, x1, yb - 0.012, yb, z - 0.012, z + 0.012, 'iron', ink=False)
    k.bx(x0 - 0.06, x1 + 0.06, YF - 0.06, YF + 0.02, z0 - 0.08, z0, 'trimA')
    k.bx(x0 - 0.05, x1 + 0.05, YF - 0.035, YF + 0.02, z1, z1 + 0.16, 'trimA', ink=False)
    k.prism([(YF - 0.05, z1 + 0.02), (YF + 0.02, z1 + 0.02), (YF + 0.02, z1 + 0.24), (YF - 0.06, z1 + 0.24)], -0.07, 0.07, 'stoneS', ink=False)
    if balcony:
        k.bx(-0.42, 0.42, YF - 0.34, YF + 0.02, z0 - 0.14, z0 - 0.04, 'trimA')
        for x in (-0.38, 0.38):
            k.tube((x, YF - 0.3, z0 - 0.04), (x, YF - 0.3, z0 + 0.86), 0.018, 'iron', seg=6)
        k.tube((-0.4, YF - 0.3, z0 + 0.86), (0.4, YF - 0.3, z0 + 0.86), 0.022, 'iron', seg=6)
        k.tube((-0.4, YF - 0.3, z0 + 0.1), (0.4, YF - 0.3, z0 + 0.1), 0.014, 'iron', seg=4, ink=False)
        for i in range(5):
            x = -0.3 + i * 0.15
            k.tube((x, YF - 0.3, z0 + 0.1), (x, YF - 0.3, z0 + 0.86), 0.008, 'iron', seg=4, ink=False)
        k.hull([(math.cos(a) * 0.1, YF - 0.3, z0 + 0.48 + math.sin(a) * 0.14) for a in [i / 8 * N.TAU for i in range(8)]]
               + [(math.cos(a) * 0.1, YF - 0.31, z0 + 0.48 + math.sin(a) * 0.14) for a in [i / 8 * N.TAU for i in range(8)]], 'iron', ink=False)


def cornice_roof(k, dormer=False, chimney=False, x0=-0.5, x1=0.5):
    """the moulded cornice (an ogee profile and a fillet), the slate mansard with its copper ridge, a dormer with
    its own little roof and window, or a chimney stack with pots"""
    k.prism([(YF + 0.02, F2), (YF - 0.06, F2 + 0.08), (YF - 0.1, F2 + 0.25), (YF - 0.22, F2 + 0.42), (YF - 0.24, CORN - 0.06),
             (YF - 0.24, CORN - 0.025), (0.5, CORN), (0.5, F2)], x0, x1, 'trimA')
    k.prism([(YF - 0.12, F2 + 0.42), (YF - 0.2, F2 + 0.425), (YF - 0.2, F2 + 0.455), (YF - 0.12, F2 + 0.46)], x0, x1, 'stoneD', ink=False)
    k.prism([(YF - 0.16, CORN + 0.012), (0.5, CORN + 0.03), (0.5, ROOF), (YF + 0.6, ROOF), (YF - 0.02, CORN + 0.35)], x0, x1, 'slate')
    k.bx(x0, x1, YF + 0.52, 0.5, ROOF, ROOF + 0.16, 'copper')
    if dormer:
        z0 = CORN + 0.45
        k.bx(-0.3, 0.3, YF - 0.06, YF + 0.5, z0, z0 + 1.05, 'wallA')
        k.prism([(YF - 0.14, z0 + 1.0), (YF + 0.55, z0 + 1.0), (YF + 0.55, z0 + 1.32), (YF + 0.2, z0 + 1.55), (YF - 0.14, z0 + 1.32)], -0.36, 0.36, 'copper')
        k.pane(-0.2, 0.2, z0 + 0.15, z0 + 0.9, YF - 0.064, -1)
        k.bx(-0.012, 0.012, YF - 0.075, YF - 0.06, z0 + 0.15, z0 + 0.9, 'iron', ink=False)
        k.bx(-0.24, 0.24, YF - 0.1, YF - 0.05, z0 + 0.08, z0 + 0.15, 'trimA', ink=False)
    if chimney:
        k.bx(-0.32, 0.32, -0.05, 0.4, ROOF - 0.6, ROOF + 1.3, 'chimney')
        k.bx(-0.36, 0.36, -0.09, 0.44, ROOF + 1.3, ROOF + 1.42, 'stoneD')
        for x in (-0.15, 0.15):
            k.cylz(x, 0.17, ROOF + 1.42, ROOF + 1.75, 0.08, 'chimney', seg=8, r2=0.065)


def house(k, kind):
    """one metre of a house front; kind: Shop, Shop2 (no dormer), Door, Res (a house window), Pier"""
    # the wall body behind the openings (its outline is the house's), the front face with its openings
    k.bx(-0.5, 0.5, BODY, 0.5, 0.0, F2, 'wallA')
    holes = []
    if kind in ('Shop', 'Shop2'):
        holes.append((-0.45, 0.45, 0.55, 3.25))
    elif kind == 'Door':
        holes.append((-0.38, 0.38, 0.16, 3.0))
    elif kind == 'Res':
        holes.append((-0.3, 0.3, 0.95, 3.0))
    if kind != 'Pier':
        holes += [(-0.27, 0.27, G1 + 0.7, G1 + 2.75), (-0.27, 0.27, F1 + 0.7, F1 + 2.75)]
    if kind == 'Pier':
        # the rusticated pier's deep joints are dark bands cut into the face itself
        J = [0.9 + i * 0.4 for i in range(int((F2 - 1.0) / 0.4))]
        N.sheet(k, -0.5, 0.5, 0.0, F2, YF, holes, lambda x, z: 'wallAD' if any(abs(z - j) < 0.012 for j in J) else band(z),
                zcuts=sorted([j - 0.012 for j in J] + [j + 0.012 for j in J]))
    else:
        N.sheet(k, -0.5, 0.5, 0.0, F2, YF, holes, lambda x, z: band(z))
    # the plinth and the string course stand proud of the front with weathered (sloping) tops and soffits: two fronts
    # meeting at an inner corner never share a flat band face
    k.prism([(YF + 0.02, 0.0), (YF - 0.05, 0.0), (YF - 0.05, 0.47), (YF + 0.02, 0.5)], -0.5, 0.5, 'stoneD')
    k.prism([(YF + 0.02, G1 - 0.06), (YF - 0.08, G1 - 0.04), (YF - 0.08, G1 + 0.02), (YF + 0.02, G1 + 0.04)], -0.5, 0.5, 'trimA')
    if kind in ('Shop', 'Shop2'):
        # shopfront: stall riser, the glazing with its transom, mullion posts at the module edges, the fascia
        N.reveal(k, -0.45, 0.45, 0.55, 3.25, YF, 0.2, 'shopG', back='glass')
        yb = YF + 0.195
        k.bx(-0.45, 0.45, yb - 0.02, yb, 2.66, 2.72, 'shopG', ink=False)
        k.bx(-0.02, 0.02, yb - 0.02, yb, 2.72, 3.25, 'shopG', ink=False)
        for x in (-0.47, 0.47):
            k.bx(x - 0.03, x + 0.03, YF - 0.05, YF + 0.004, 0.5, 3.3, 'shopG', ink=False)
        k.prism([(YF + 0.02, 3.3), (YF - 0.1, 3.32), (YF - 0.1, 3.93), (YF + 0.02, 3.95)], -0.5, 0.5, 'shopG')
        k.bx(-0.49, 0.49, YF - 0.104, YF - 0.097, 3.36, 3.39, 'gold', ink=False)
        k.bx(-0.49, 0.49, YF - 0.104, YF - 0.097, 3.86, 3.89, 'gold', ink=False)
        k.bx(-0.45, 0.45, YF - 0.035, YF + 0.004, 0.08, 0.5, 'shopG', ink=False)
    elif kind == 'Door':
        # the entrance: a recessed panelled door, the fanlight over it, a stone step, the house number
        N.reveal(k, -0.38, 0.38, 0.16, 3.0, YF, 0.32, 'stoneS')
        yd = YF + 0.315
        k.bx(-0.36, 0.36, yd - 0.04, yd, 0.16, 2.35, 'shopG')
        for (z0, z1) in ((0.35, 1.15), (1.35, 2.2)):
            for x0, x1 in ((-0.3, -0.04), (0.04, 0.3)):
                k.bx(x0, x1, yd - 0.05, yd - 0.04, z0, z1, 'shopR', ink=False)
        k.bx(0.2, 0.28, yd - 0.08, yd - 0.04, 1.2, 1.28, 'gold', ink=False)
        k.pane(-0.36, 0.36, 2.42, 2.98, yd - 0.001, -1)
        for x in (-0.12, 0.12):
            k.bx(x - 0.01, x + 0.01, yd - 0.012, yd - 0.002, 2.42, 2.98, 'iron', ink=False)
        k.bx(-0.36, 0.36, yd - 0.012, yd - 0.002, 2.36, 2.42, 'shopG', ink=False)
        k.bx(-0.46, 0.46, YF - 0.22, YF + 0.32, 0.0, 0.16, 'stoneD')
        k.bx(-0.06, 0.06, YF - 0.012, YF + 0.004, 3.08, 3.2, 'gold', ink=False)
        k.prism([(YF - 0.03, 3.0), (YF + 0.02, 3.0), (YF + 0.02, 3.38), (YF - 0.06, 3.38)], -0.1, 0.1, 'stoneS', ink=False)
    elif kind == 'Res':
        # a house window in a stone surround, a window box of geraniums
        N.reveal(k, -0.3, 0.3, 0.95, 3.0, YF, 0.11, 'wallAD', back='glass')
        yb = YF + 0.105
        k.bx(-0.012, 0.012, yb - 0.012, yb, 0.95, 3.0, 'iron', ink=False)
        k.bx(-0.3, 0.3, yb - 0.012, yb, 2.3, 2.33, 'iron', ink=False)
        for (x0, x1, z0, z1) in ((-0.38, -0.3, 0.9, 3.08), (0.3, 0.38, 0.9, 3.08), (-0.38, 0.38, 3.0, 3.12)):
            k.bx(x0, x1, YF - 0.04, YF + 0.004, z0, z1, 'trimA', ink=False)
        k.bx(-0.36, 0.36, YF - 0.22, YF + 0.02, 0.8, 0.95, 'woodD')
        rnd = N.seeded(3)
        for i in range(4):
            x = -0.26 + i * 0.17
            N.blob(k, rnd, (x, YF - 0.1, 1.0), 0.1, N.leafcol('leafL', 'leaf', 'leafD'), n=8, ink=False)
            k.sph(x + 0.03, YF - 0.16, 1.07, 0.035, 'apple' if i % 2 else 'awnR', seg=(5, 3), ink=False)
    else:
        # a rusticated pier: deep horizontal joints, the downpipe with its brackets and hopper head
        k.tube((0.32, YF - 0.09, 0.05), (0.32, YF - 0.09, F2 + 0.2), 0.045, 'iron', seg=8)
        k.bx(0.24, 0.4, YF - 0.2, YF + 0.01, F2 + 0.15, F2 + 0.36, 'iron')
        for z in (1.2, 4.6, 8.2):
            k.bx(0.27, 0.37, YF - 0.06, YF + 0.004, z, z + 0.05, 'iron', ink=False)
        k.bx(0.24, 0.4, YF - 0.2, YF - 0.0, 0.0, 0.14, 'iron')
    if kind != 'Pier':
        upper_window(k, G1 + 0.7, balcony=(kind == 'Door'))
        upper_window(k, F1 + 0.7)
    cornice_roof(k, dormer=kind in ('Shop', 'Res'), chimney=(kind == 'Pier'))
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, H)


def corner(k):
    """a corner cell: a quoined stone pier rising to a corner turret cap of copper (seen from both streets)"""
    # the pier stands 12 mm inside its cell and its quoins 4 mm: neither lies in the plane of a neighbouring front
    k.bb(-0.488, 0.488, -0.488, 0.488, 0.0, F2, 'wallA')
    for i in range(14):
        z = 0.63 + i * 0.75
        w = 0.55 if i % 2 else 0.4
        for (sx, sy) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            xa = sx * 0.488
            ya = sy * 0.488
            k.bx(min(xa, xa - sx * w), max(xa, xa - sx * w), min(ya, ya + sy * 0.008), max(ya, ya + sy * 0.008), z, z + 0.32, 'trimA', ink=False)
    k.bb(-0.56, 0.56, -0.56, 0.56, F2, CORN, 'trimA')
    k.cylz(0.0, 0.0, CORN, ROOF - 0.4, 0.5, 'slate', seg=8)
    N.dome(k, (0.0, 0.0, ROOF - 0.4), (0, 0, 1), 0.52, 1.0, 'copper', seg=8, rings=3)
    k.tube((0, 0, ROOF + 0.55), (0, 0, ROOF + 1.4), 0.03, 'iron', seg=6)
    k.sph(0, 0, ROOF + 1.0, 0.07, 'gold', seg=(8, 4), ink=False)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, H)


# ================================================================ the market hall front (zone 2, north)
MH_TOP = 12.5


def market(k, part):
    """one metre of a three-module arched bay of the market hall: an iron frame and a glass arch (part 0 the left
    leg, 1 the crown, 2 the right leg), the stone plinth, the iron entablature with the gilt band and its lamps"""
    x_c = {0: 1.0, 1: 0.0, 2: -1.0}[part]      # the bay's centre in this module's frame
    k.bx(-0.5, 0.5, BODY + 0.1, 0.5, 0.0, MH_TOP, 'stoneS')
    R = 1.35
    zc = 4.6
    # glazing: below the arch's springing and the arch itself, as one sheet of panes with the iron bars over it
    def inside(x, z):
        dx = x - x_c
        return abs(dx) < R and (z < zc or (dx * dx + (z - zc) ** 2) < R * R)
    holes = []
    xs = [-0.5 + i / 3 for i in range(4)]
    zs = [0.6 + i * 0.6 for i in range(int((zc + R - 0.6) / 0.6) + 1)]
    for i in range(3):
        for j in range(len(zs) - 1):
            cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            if inside(cx, cz):
                holes.append((xs[i], xs[i + 1], zs[j], zs[j + 1]))
    N.sheet(k, -0.5, 0.5, 0.0, MH_TOP, YF, holes, lambda x, z: 'stoneD' if z < 0.6 else ('stoneS' if z < 8.0 else 'wallA'))
    for (a0, a1, b0, b1) in holes:
        k.pane(a0 + 0.012, a1 - 0.012, b0 + 0.012, b1 - 0.012, YF + 0.12, -1)
        k.bx(a0, a1, YF + 0.0, YF + 0.11, b0, b0 + 0.024, 'iron', ink=False)
        k.bx(a0, a0 + 0.024, YF + 0.0, YF + 0.11, b0 + 0.024, b1, 'iron', ink=False)
    # the arch's iron rim (segments of the circle in this module), the plinth, the entablature and its lamps
    pts = [(x_c + R * math.cos(t), zc + R * math.sin(t)) for t in [i / 16 * math.pi for i in range(17)]]
    for (a, b) in zip(pts, pts[1:]):
        if -0.5 <= a[0] <= 0.5 or -0.5 <= b[0] <= 0.5:
            ax = min(0.47, max(-0.47, a[0]))
            bx_ = min(0.47, max(-0.47, b[0]))
            if abs(ax - bx_) > 1e-3 or abs(a[1] - b[1]) > 1e-3:
                obox(k, (ax, YF - 0.03, a[1]), (bx_, YF - 0.03, b[1]), 0.08, 0.08, 'iron', up=(0, 1, 0))
    k.prism([(YF + 0.02, 0.0), (YF - 0.06, 0.0), (YF - 0.06, 0.575), (YF + 0.02, 0.6)], -0.496, 0.496, 'stoneD')
    k.prism([(YF + 0.02, 8.0), (YF - 0.16, 8.02), (YF - 0.16, 8.86), (YF + 0.02, 8.9)], -0.496, 0.496, 'iron')
    k.bx(-0.496, 0.496, YF - 0.164, YF - 0.156, 8.25, 8.65, 'gold', ink=False)
    k.prism([(YF - 0.2, MH_TOP - 0.5), (0.5, MH_TOP - 0.5), (0.5, MH_TOP), (YF - 0.1, MH_TOP)], -0.5, 0.5, 'copper')
    N.ib_text.draw(k, 'MARKTHALLE', x_c, YF - 0.168, 8.32, 0.36, 'iron', face='y-', font='display', maxw=2.7, clip=(-0.5 - x_c, 0.5 - x_c), shadow=None)
    if part == 1:
        k.bb(-0.25, 0.25, YF - 0.25, YF - 0.16, 9.0, 9.7, 'clockW')
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, H)


# ================================================================ gate, lane walls, hatch, stand
def build_gate(pal, ao):
    """the gate: a stone arch over the 3 m opening (rusticated piers, voussoirs, the keystone), the KESSEL ROW
    cartouche over it, iron lanterns (unlit, morning); the shutter is a wrought-iron gate"""
    k = kit(pal).begin()
    for sx in (-1, 1):
        a, b = sorted((sx * 1.5, sx * 2.5))
        k.bb(a, b, -0.55, 0.55, 0.0, 3.4, 'trimA')
        for z in [0.4 + i * 0.5 for i in range(6)]:
            k.bx(a + 0.02, b - 0.02, -0.558, -0.548, z, z + 0.04, 'stoneD', ink=False)
        k.bb(a - 0.06, b + 0.06, -0.6, 0.6, 0.0, 0.5, 'stoneD')
    for i in range(9):
        t0, t1 = i / 9 * math.pi, (i + 1) / 9 * math.pi
        r0, r1 = 1.5, 2.3
        pts = [(math.cos(t) * r, z, 3.4 + math.sin(t) * r) for t in (t0, t1) for r in (r0, r1) for z in (-0.55, 0.55)]
        k.hull(pts, 'trimA' if i % 2 else 'stoneS')
    k.bb(-2.5, 2.5, -0.55, 0.55, 5.7, 6.4, 'trimA')
    k.bb(-2.6, 2.6, -0.62, 0.62, 6.4, 6.6, 'stoneD')
    for sx in (-1, 1):
        k.bb(sx * 1.6 - 0.9 if sx > 0 else sx * 2.5, sx * 2.5 if sx > 0 else sx * 1.6 + 0.9, -0.55, 0.55, 3.4, 5.7, 'trimA')
    k.bb(-0.22, 0.22, -0.6, 0.55, 5.1, 5.75, 'stoneS')
    yb = frame_board(k, -1.3, 1.3, 6.65, 7.6, -0.62, 'shopG', 'gold', d=0.04, bw=0.06)
    k.text('KESSEL ROW', 0.42, 0.0, yb - 0.006, 6.9, 'gold', font='serif', maxw=2.3)
    for sx in (-1, 1):
        with k.at(sx * 2.0, -0.55, 0, 0):
            k.tube((0, 0, 3.0), (0, -0.35, 3.0), 0.025, 'iron', seg=6)
            k.cylz(0, -0.38, 2.6, 2.95, 0.12, 'lens', seg=6, ink=False)
            k.cylz(0, -0.38, 2.95, 3.1, 0.16, 'iron', seg=6, r2=0.05)
            k.cylz(0, -0.38, 2.5, 2.6, 0.1, 'iron', seg=6)
    k.col(-2.5, -1.5, -0.55, 0.55, 0.0, 3.6)
    k.col(1.5, 2.5, -0.55, 0.55, 0.0, 3.6)
    k.finish('GateFrame', ao=ao)
    # a wrought-iron gate: bars with spear tops, two rails, scrolls, the lock plate
    k = kit(pal).begin()
    for i in range(15):
        x = -1.4 + i * 0.2
        k.bx(x - 0.016, x + 0.016, -0.016, 0.016, 0.0, 2.9, 'iron')
        k.hull([(x - 0.04, 0, 2.9), (x + 0.04, 0, 2.9), (x, 0.0, 3.04), (x, -0.02, 2.95), (x, 0.02, 2.95)], 'gold', ink=False)
    for z in (0.25, 2.5):
        k.bx(-1.5, 1.5, -0.03, 0.03, z - 0.04, z + 0.04, 'iron')
    for i in range(7):
        x = -1.2 + i * 0.4
        pts = [(x + math.cos(t) * 0.12, -0.024, 2.25 + math.sin(t) * 0.12) for t in [j / 8 * N.TAU for j in range(9)]]
        for a, b in zip(pts, pts[1:]):
            k.tube(a, b, 0.01, 'iron', seg=4, ink=False, caps=False)
    k.bb(-0.12, 0.12, -0.05, 0.05, 1.0, 1.3, 'gold')
    obj = k.finish('GateShutter', ao=False, bevel=0.0)
    N.ib_lib.strip_hull(obj)
    from kit_base import shutter_hull
    shutter_hull(pal, obj, h=3.05, w=3.0, d=0.08)
    # lane walls (1 m along Blender Y, inner face +X): brick with a stone plinth, a window or a door, a lamp
    for name in ('TrailWall', 'TrailWall_B', 'TrailWall_C'):
        k = kit(pal).begin()
        k.edge_x = (-9, 9)
        k.bx(-0.25, 0.25, -0.5, 0.5, 0.0, 6.0, 'brick')
        k.bx(0.25, 0.29, -0.5, 0.5, 0.0, 0.5, 'stoneD')
        k.bx(0.25, 0.28, -0.5, 0.5, 2.9, 3.0, 'trimA', ink=False)
        k.bb(-0.3, 0.32, -0.5, 0.5, 6.0, 6.18, 'trimA')
        if name == 'TrailWall_B':
            with k.at(0.25, 0.0, 0, 90):
                N.reveal(k, -0.25, 0.25, 3.5, 5.0, 0.0, 0.1, 'brickD', back='glass')
                k.bx(-0.32, 0.32, -0.06, 0.02, 3.42, 3.5, 'trimA', ink=False)
        elif name == 'TrailWall_C':
            with k.at(0.25, 0.0, 0, 90):
                N.reveal(k, -0.35, 0.35, 0.0, 2.3, 0.0, 0.12, 'brickD')
                k.bb(-0.34, 0.34, 0.08, 0.12, 0.02, 2.28, 'shopR')
                k.bx(-0.42, 0.42, -0.06, 0.02, 2.3, 2.42, 'trimA', ink=False)
                k.tube((0, 0.0, 3.2), (0, -0.3, 3.2), 0.02, 'iron', seg=6)
                k.cylz(0, -0.32, 2.9, 3.15, 0.09, 'lens', seg=6, ink=False)
                k.cylz(0, -0.32, 3.15, 3.25, 0.12, 'iron', seg=6, r2=0.04)
        k.finish(name, ao=ao)
    # the exit hatch: a cast-iron sewer cover in a stone surround
    k = kit(pal).begin()
    k.cylz(0, 0, 0.0, 0.06, 1.25, 'stoneD', seg=20)
    k.cylz(0, 0, 0.06, 0.1, 1.0, 'iron', seg=20)
    for i in range(6):
        r = 0.2 + i * 0.13
        pts = [(math.cos(t) * r, math.sin(t) * r, 0.103) for t in [j / 20 * N.TAU for j in range(21)]]
        for a, b in zip(pts, pts[1:]):
            k.tube(a, b, 0.012, 'ironL', seg=4, ink=False, caps=False)
    N.ib_text.draw(k, 'KESSEL', 0.0, 0.0, 0.106, 0.16, 'gold', face='up', font='serif', valign='m', shadow=None)
    k.finish('Hatch', ao=ao)
    # the weapon stand: a market crate of apples on a pallet
    k = kit(pal).begin()
    k.bb(-0.48, 0.48, -0.48, 0.48, 0.0, 0.12, 'woodD')
    N.crate(k, -0.44, 0.44, -0.38, 0.38, 0.12, 0.52, 'wood', 'woodD', word='KESSEL')
    k.col(-0.48, 0.48, -0.48, 0.48, 0.0, 0.52)
    k.finish('Stand', ao=ao)


# ================================================================ street floor pieces
def build_floor(pal, ao):
    # pavement: 2 x 2 m of granite slabs with joints, a few odd slabs (layer 0.01, under props)
    for v in range(2):
        rnd = N.seeded(31 + v)
        odd = {(i, j) for i in range(4) for j in range(4) if rnd.random() < 0.2}
        k = kit(pal).begin()
        N.grid_paint(k, -1.0, 1.0, -1.0, 1.0, 0.004, 4, 4, lambda i, j, u, w: 'paveD' if (i, j) in odd else 'pave',
                     jit=lambda i, j: (rnd.uniform(-0.02, 0.02), 0.0))
        k.finish('Pave_' + 'AB'[v])
    # a granite kerb run (1 m along X): the stone, its arris, the gutter
    k = kit(pal).begin()
    k.bb(-0.5, 0.5, -0.15, 0.15, 0.0, 0.14, 'kerb', ink=False)
    k.bx(-0.5, 0.5, -0.32, -0.15, 0.0, 0.012, 'cobbleD', ink=False)
    k.finish('Kerb')
    # tram rails (1 m along X, a track of two grooved rails set in the cobbles, the sleepers' setts between)
    k = kit(pal).begin()
    for y in (-0.72, 0.72):
        k.bx(-0.5, 0.5, y - 0.05, y + 0.05, 0.0, 0.016, 'steel', ink=False)
        k.bx(-0.5, 0.5, y - 0.012, y + 0.012, 0.004, 0.02, 'iron', ink=False)
    N.grid_paint(k, -0.5, 0.5, -0.66, 0.66, 0.006, 2, 6, lambda i, j, u, w: 'cobbleD' if (i + j) % 2 else 'cobble')
    k.finish('Rails')
    # puddles (water: they mirror the sky) in two shapes
    for v in range(2):
        rnd = N.seeded(51 + v)
        k = kit(pal).begin()
        pts = []
        for i in range(14):
            a = i / 14 * N.TAU
            r = (0.45 if v == 0 else 0.7) * rnd.uniform(0.7, 1.05)
            pts.append((math.cos(a) * r, math.sin(a) * r * (0.6 if v else 0.8), 0.006))
        k.poly(pts, 'puddle', (0, 0, 1))
        k.poly([(x * 1.06, y * 1.06, 0.004) for (x, y, z) in pts], 'cobbleD', (0, 0, 1))
        k.finish('Puddle_' + 'AB'[v])


# ================================================================ blade signs (hung from a house front)
def blade_sign(k, kind):
    """a hanging shop sign on a scrolled iron bracket 3.6 m up, the board edge-on to the front (faces +-X), the
    same picture on both faces: a framed, outlined, lit illustration and its lettering"""
    k.bb(-0.05, 0.05, YF - 0.02, YF + 0.02, 3.3, 4.1, 'iron')
    k.tube((0, YF, 4.0), (0, YF - 0.95, 4.0), 0.025, 'iron', seg=6)
    pts = [(0, YF - 0.1 - 0.25 * (1 - math.cos(t)), 4.0 - 0.32 * math.sin(t)) for t in [i / 6 * math.pi / 2 for i in range(7)]]
    for a, b in zip(pts, pts[1:]):
        k.tube(a, b, 0.015, 'iron', seg=4, ink=False, caps=False)
    k.sph(0, YF - 0.97, 4.0, 0.04, 'gold', seg=(6, 4), ink=False)
    for y in (YF - 0.3, YF - 0.85):
        k.tube((0, y, 4.0), (0, y, 3.9), 0.008, 'iron', seg=3, ink=False)
    z0, z1, y0, y1 = 3.1, 3.9, YF - 0.95, YF - 0.2
    k.bb(-0.03, 0.03, y0, y1, z0, z1, 'gold')
    yc, zc = (y0 + y1) / 2, (z0 + z1) / 2
    hw = (y1 - y0) / 2 - 0.05
    for s in (-1, 1):
        with k.at(s * 0.034, yc, 0, 90 * s):
            # in this frame the board face is the -Y plane at y = 0 (world +-X), centred on x = 0
            k.quad([(-hw, 0.0, z0 + 0.05), (hw, 0.0, z0 + 0.05), (hw, 0.0, z1 - 0.05), (-hw, 0.0, z1 - 0.05)], 'shopG', (0, -1, 0))
            yf = -0.003
            if kind == 'Cafe':
                shape(k, [(-0.16, zc - 0.05), (0.12, zc - 0.05), (0.09, zc + 0.15), (-0.13, zc + 0.15)], 'clockW', yf, lit='paperW', dark='stoneS')
                shape(k, circ(0.15, zc + 0.06, 0.05, 8), 'clockW', yf, ink='iron')
                shape(k, circ(-0.02, zc - 0.08, 0.2, 10, sz=0.25), 'gold', yf - 0.004, lit='posterY', dark='goldD')
                for i in range(3):
                    shape(k, circ(-0.1 + i * 0.08, zc + 0.24 + (i % 2) * 0.04, 0.025, 6, sz=1.7), 'stoneS', yf - 0.004, ink=None)
                word = 'CAFE'
            elif kind == 'Bakery':
                shape(k, [(-0.22, zc), (-0.14, zc + 0.1), (0.14, zc + 0.1), (0.22, zc), (0.14, zc - 0.09), (-0.14, zc - 0.09)], 'orangeF', yf, lit='lemon', dark='woodD')
                for i in range(3):
                    shape(k, [(-0.12 + i * 0.1, zc + 0.08), (-0.08 + i * 0.1, zc + 0.08), (-0.1 + i * 0.1, zc - 0.07)], 'gold', yf - 0.008, ink=None)
                shape(k, circ(0.0, zc + 0.2, 0.06, 8), 'orangeF', yf, lit='lemon', dark='woodD')
                word = 'BAKERY'
            elif kind == 'Books':
                shape(k, [(-0.22, zc - 0.08), (0.0, zc - 0.12), (0.0, zc + 0.14), (-0.22, zc + 0.18)], 'paperW', yf, lit='clockW', dark='stoneS')
                shape(k, [(0.0, zc - 0.12), (0.22, zc - 0.08), (0.22, zc + 0.18), (0.0, zc + 0.14)], 'paperW', yf, lit='clockW', dark='stoneS')
                for i in range(3):
                    for sx in (-1, 1):
                        z = zc + 0.08 - i * 0.06
                        k.poly([(sx * 0.04, yf - 0.012, z), (sx * 0.18, yf - 0.012, z + 0.02), (sx * 0.18, yf - 0.012, z + 0.03), (sx * 0.04, yf - 0.012, z + 0.01)], 'iron', (0, -1, 0))
                shape(k, [(-0.24, zc - 0.13), (0.24, zc - 0.13), (0.24, zc - 0.1), (-0.24, zc - 0.1)], 'shopR', yf - 0.004, ink=None)
                word = 'BOOKS'
            else:
                shape(k, [(-0.06, zc - 0.2), (0.06, zc - 0.2), (0.06, zc + 0.2), (-0.06, zc + 0.2)], 'awnG', yf, lit='leafG', dark='shopG')
                shape(k, [(-0.2, zc - 0.06), (0.2, zc - 0.06), (0.2, zc + 0.06), (-0.2, zc + 0.06)], 'awnG', yf - 0.004, lit='leafG', dark='shopG')
                shape(k, circ(0.0, zc, 0.03, 6), 'paperW', yf - 0.012, ink=None)
                word = 'APOTHEKE'
            k.text(word, 0.07, 0.0, yf - 0.006, z0 + 0.07, 'gold', font='display', maxw=0.6)


def rails_curve(k, wire=False):
    """a quarter turn of the tram track [4, 4] (from the north-east edge round to the south-west edge, radius 3.5 m
    about the block's south-east corner) -- or the overhead wire over it at 6.1 m"""
    cx, cy, R = 2.0, -2.0, 3.5
    n = 10
    for i in range(n):
        t0, t1 = math.pi / 2 + i / n * math.pi / 2, math.pi / 2 + (i + 1) / n * math.pi / 2
        if wire:
            p0 = (cx + math.cos(t0) * R, cy + math.sin(t0) * R, 6.1)
            p1 = (cx + math.cos(t1) * R, cy + math.sin(t1) * R, 6.1)
            k.tube(p0, p1, 0.012, 'iron', seg=4, ink=False, caps=False)
            k.tube((p0[0], p0[1], 6.42), (p1[0], p1[1], 6.42), 0.01, 'iron', seg=4, ink=False, caps=False)
            continue
        for (r, c, h) in ((R - 0.72, 'steel', 0.016), (R + 0.72, 'steel', 0.016)):
            a = (cx + math.cos(t0) * (r - 0.05), cy + math.sin(t0) * (r - 0.05))
            b = (cx + math.cos(t1) * (r - 0.05), cy + math.sin(t1) * (r - 0.05))
            cc = (cx + math.cos(t1) * (r + 0.05), cy + math.sin(t1) * (r + 0.05))
            d = (cx + math.cos(t0) * (r + 0.05), cy + math.sin(t0) * (r + 0.05))
            k.poly([(a[0], a[1], h), (b[0], b[1], h), (cc[0], cc[1], h), (d[0], d[1], h)], c, (0, 0, 1))
            a = (cx + math.cos(t0) * (r - 0.012), cy + math.sin(t0) * (r - 0.012))
            b = (cx + math.cos(t1) * (r - 0.012), cy + math.sin(t1) * (r - 0.012))
            cc = (cx + math.cos(t1) * (r + 0.012), cy + math.sin(t1) * (r + 0.012))
            d = (cx + math.cos(t0) * (r + 0.012), cy + math.sin(t0) * (r + 0.012))
            k.poly([(a[0], a[1], h + 0.004), (b[0], b[1], h + 0.004), (cc[0], cc[1], h + 0.004), (d[0], d[1], h + 0.004)], 'iron', (0, 0, 1))
        for (r0, r1) in ((R - 0.66, R), (R, R + 0.66)):
            pts = [(cx + math.cos(t) * r, cy + math.sin(t) * r, 0.006) for (t, r) in ((t0, r0), (t1, r0), (t1, r1), (t0, r1))]
            k.poly(pts, 'cobbleD' if (i + (r0 > R - 0.1)) % 2 else 'cobble', (0, 0, 1))


def build_struct(pal, ao):
    for kind in ('Cafe', 'Bakery', 'Books', 'Pharmacy'):
        k = kit(pal).begin()
        blade_sign(k, kind)
        k.finish('Sign_' + kind, ao=ao)
    k = kit(pal).begin(); k.edge_x = (-9, 9); k.edge_y = (-9, 9); rails_curve(k); k.finish('Rails_Curve')
    k = kit(pal).begin(); rails_curve(k, wire=True); k.finish('Wire_Curve')
    for kind in ('Shop', 'Shop2', 'Door', 'Res', 'Pier'):
        k = kit(pal).begin()
        house(k, kind)
        k.finish('F_' + kind, ao=ao)
    k = kit(pal).begin()
    corner(k)
    k.finish('F_Corner', ao=ao)
    for part in range(3):
        k = kit(pal).begin()
        market(k, part)
        k.finish('MH_%d' % part, ao=ao)
    build_gate(pal, ao)
    build_floor(pal, ao)
