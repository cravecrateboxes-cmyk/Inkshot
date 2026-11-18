"""kit-cruiseship: below decks. The grand atrium: Landmark_Chandelier (8 x 8 on the deckhead layer: the skylight's
oval coffer with its glowing glazing and gilded ribs, the three-tier crystal chandelier hung under it), the glass
lift (Lift_Shaft 3 x 3 with Lift_Cab, Lift_CabDoor, Lift_LandDoor), GrandStair (6 x 10: marble treads and a red
runner up to the gallery at 4.5 m, brass and glass balustrades, newel lamps), the galleries' rail (GRailHalf /
GRailFull / GRailPost) and columns (GColumn), Sofas_A / Sofas_B (3 x 2), Piano (3 x 3), CafeBar (5 x 2), InfoDesk
(5 x 2), ShipModel (3 x 2), on the floor layer Medallion (8 x 8) and Rug (4 x 6). The engine room: Genset_A / Genset_B
(5 x 12: diesel generator sets, B opened up for maintenance under its chain hoist), Console (4 x 2), Pump_A / Pump_B
(2 x 1), Purifier (2 x 2), Bench (4 x 1), Manifold (4 x 1), EStair (2 x 6, to the 4.5 m catwalk), the catwalk rail
(CRailHalf / CRailFull / CRailPost), on the floor layer Plates (4 x 4), on the deckhead layer WorkLamp and Ducts
(2 x 8)."""
import math
import random

import nm_kit as N
import nm58_kit as X
import nm66_kit as M
import upgrade_shapes_d as UD
from nm_kit import EMB
from cs_ship import rod_x, sign_plate, wheel


# ================================================================ the chandelier and the skylight (landmark)
def chandelier(k, ao):
    """origin on the deckhead (12 m), modelled downward"""
    k.begin()
    rnd = random.Random(12)
    # the skylight: an oval coffer recessed in the deckhead, gilded ribs radiating, glowing glazing in the middle
    R0, R1 = 3.9, 3.0
    k.lathe([(R0, -0.02), (R0, -0.35), (R0 - 0.12, -0.4), (R1 + 0.15, -0.4), (R1, -0.3), (R1, -0.05)], 'marble', seg=32, caps=False, ink=False)
    k.lathe([(R0 + 0.02, -0.33), (R0 + 0.06, -0.37), (R0 - 0.1, -0.42), (R0 - 0.12, -0.41)], 'gold', seg=32, caps=False, ink=False)
    k.cylr(0.0, 0.0, -0.06, R1, 0.02, 'lampC', seg=32, ink=False)
    for i in range(16):        # the ribs of the glazing and its coloured border panes
        a = i / 16 * 2 * math.pi
        k.rbr(math.cos(a) * R1 * 0.5, math.sin(a) * R1 * 0.5, -0.075, R1, 0.06, 0.03, 'gold', rot=(0, 0, math.degrees(a)), ch=0.0, ink=False)
        a2 = a + math.pi / 16
        pts = [(math.cos(a2 - 0.13) * R1 * 0.82, math.sin(a2 - 0.13) * R1 * 0.82, -0.068), (math.cos(a2 + 0.13) * R1 * 0.82, math.sin(a2 + 0.13) * R1 * 0.82, -0.068),
               (math.cos(a2 + 0.11) * R1 * 0.97, math.sin(a2 + 0.11) * R1 * 0.97, -0.068), (math.cos(a2 - 0.11) * R1 * 0.97, math.sin(a2 - 0.11) * R1 * 0.97, -0.068)]
        k.polys([pts], ('tileB', 'gold', 'coral', 'gold')[i % 4], (0, 0, -1))
    X.ring(k, 0.0, 0.0, -0.08, R1 * 0.78, 0.03, 'gold', seg=32, tseg=4)
    X.ring(k, 0.0, 0.0, -0.08, R1 * 0.4, 0.03, 'gold', seg=24, tseg=4)
    # the chandelier: a brass stem, three tiers of hoops with lamp arms, cascades of crystal drops
    k.lathe([(0.25, -0.08), (0.28, -0.14), (0.08, -0.25), (0.06, -0.3)], 'gold', seg=16, ink=False)
    k.lathe([(0.04, -0.3), (0.04, -1.3)], 'brass', seg=8, caps=False, ink=False)
    tiers = [(-1.4, 1.1, 6), (-2.3, 1.8, 10), (-3.1, 2.3, 12)]
    for (z, r, n) in tiers:
        X.ring(k, 0.0, 0.0, z, r, 0.04, 'gold', seg=max(16, n * 2), tseg=3, ink=True)
        k.tube([(0.0, 0.0, -1.3), (r * 0.7, 0.0, z + 0.25), (r, 0.0, z)], 0.02, 'brass', seg=5, ink=False)
        k.tube([(0.0, 0.0, -1.3), (-r * 0.7, 0.0, z + 0.25), (-r, 0.0, z)], 0.02, 'brass', seg=5, ink=False)
        for i in range(n):
            a = i / n * 2 * math.pi + rnd.uniform(-0.03, 0.03)
            x, y = math.cos(a) * r, math.sin(a) * r
            # a candle arm: a bobeche, a glowing frosted flame lamp
            k.lathe([(0.045, 0.0), (0.035, 0.07), (0.0, 0.17)], 'lampC', seg=5, x=x, y=y, z=z + 0.02, ink=False)
            # the crystal drops: a short string of prisms and a pendeloque
            xm, ym = math.cos(a + math.pi / n) * r, math.sin(a + math.pi / n) * r
            L = 0.32 + 0.12 * ((i + int(z * 3)) % 3)
            k.tube([(xm, ym, z), (xm, ym, z - L)], 0.006, 'chrome', seg=3, ink=False)
            if i % 2 == 0:
                k.lathe([(0.0, 0.0), (0.035, 0.06), (0.0, 0.16)], 'glass', seg=4, x=xm, y=ym, z=z - L - 0.16, ink=False)
    # a swag of crystal between the tiers and the bowl at the bottom with its finial
    for (z0, r0, z1, r1) in ((-1.4, 1.1, -2.3, 1.8), (-2.3, 1.8, -3.1, 2.3)):
        for i in range(5):
            a = i / 5 * 2 * math.pi
            k.tube([(math.cos(a) * r0, math.sin(a) * r0, z0), (math.cos(a) * (r0 + r1) / 2 * 1.02, math.sin(a) * (r0 + r1) / 2 * 1.02, (z0 + z1) / 2 - 0.2),
                    (math.cos(a) * r1, math.sin(a) * r1, z1)], 0.012, 'glass', seg=4, ink=False)
    k.lathe([(0.0, -4.1), (0.2, -3.95), (0.55, -3.55), (0.75, -3.25), (0.7, -3.15), (0.1, -3.1)], 'gold', seg=16, ink=True)
    k.lathe([(0.0, -4.35), (0.05, -4.3), (0.03, -4.12), (0.0, -4.1)], 'glass', seg=6, ink=False)
    for i in range(12):
        a = i / 12 * 2 * math.pi
        k.lathe([(0.0, 0.0), (0.03, 0.05), (0.0, 0.12)], 'glass', seg=4, x=math.cos(a) * 0.7, y=math.sin(a) * 0.7, z=-3.42, ink=False)
    k.finish('Landmark_Chandelier', ao=ao)


# ================================================================ the glass lift
def lift_shaft(k, ao):
    """Lift_Shaft (3 x 3): a panoramic lift tower from the floor to 9.6 m: brass corner posts, glass on the sides and
    the back, the landing doorways at the floor and the gallery (4.5 m) in brass architraves with floor indicators,
    glass between them, the crown with its machine housing"""
    k.begin()
    H = 9.4
    k.rb(-1.5, 1.5, -1.5, 1.5, 0.0, 0.08, 'marbleD', ch=0.02)
    for x in (-1.45, 1.45):
        for y in (-1.45, 1.45):
            k.rb(x - 0.06, x + 0.06, y - 0.06, y + 0.06, 0.0, H, 'brass', ch=0.015)
    for (a, b, c_, d) in ((-1.43, -1.4, -1.4, 1.4), (1.4, 1.43, -1.4, 1.4), (-1.4, 1.4, 1.4, 1.43)):
        k.rb(a, b, c_, d, 0.08, H - 0.1, 'glassD', ch=0.0, ink=False)
    for t in (-0.47, 0.47):          # brass mullions on the glass
        for (a, b, c_, d) in ((-1.47, -1.43, t * 1.4 - 0.025, t * 1.4 + 0.025), (1.43, 1.47, t * 1.4 - 0.025, t * 1.4 + 0.025),
                              (t * 1.4 - 0.025, t * 1.4 + 0.025, 1.43, 1.47)):
            k.rb(a, b, c_, d, 0.08, H - 0.1, 'brass', ch=0.0, ink=False)
    for z in (0.08, 2.5, 4.5, 7.0, H - 0.4):
        for (a, b, c_, d) in ((-1.5, -1.4, -1.45, 1.45), (1.4, 1.5, -1.45, 1.45), (-1.45, 1.45, 1.4, 1.5), (-1.45, 1.45, -1.5, -1.4)):
            k.rb(a, b, c_, d, z, z + 0.08, 'gold', ch=0.0, ink=False)
    # the front: doorways at 0 and 4.5 m, glass between
    for z0 in (0.0, 4.5):
        for sx in (-1, 1):
            xa, xb = sorted((sx * 0.66, sx * 1.39))
            k.rb(xa, xb, -1.46, -1.4, z0 + 0.08, z0 + 2.45, 'glass', ch=0.0, ink=False)
            k.rb(sx * 0.65 - 0.06, sx * 0.65 + 0.06, -1.52, -1.4, z0, z0 + 2.5, 'gold', ch=0.01)
        k.rb(-0.75, 0.75, -1.52, -1.4, z0 + 2.4, z0 + 2.55, 'gold', ch=0.01)
        k.rb(-0.3, 0.3, -1.53, -1.5, z0 + 2.6, z0 + 2.8, 'ink', ch=0.004, ink=False)
        k.text('%d' % (5 if z0 == 0 else 6), 0.12, 0.0, -1.532, z0 + 2.64, 'lampW', face='y-', font='display')
    for z0, z1 in ((2.55, 4.5), (7.05, H - 0.1)):
        k.rb(-1.39, 1.39, -1.46, -1.4, z0, z1, 'glassD', ch=0.0, ink=False)
    # the crown
    k.rb(-1.6, 1.6, -1.6, 1.6, H, H + 0.25, 'gold', ch=0.03)
    k.rb(-1.2, 1.2, -1.2, 1.2, H + 0.25, H + 0.8, 'marble', ch=0.03)
    # collision: the side and back glass the full height, the front between the doorways
    k.col(-1.5, -1.36, -1.5, 1.5, 0.0, H)
    k.col(1.36, 1.5, -1.5, 1.5, 0.0, H)
    k.col(-1.5, 1.5, 1.36, 1.5, 0.0, H)
    k.col(-1.5, 1.5, -1.5, -1.38, 2.45, 4.5)
    k.col(-1.5, 1.5, -1.5, -1.38, 6.95, H)
    k.finish('Lift_Shaft', ao=ao)
    # the cab: floor, glass walls in brass frames, handrail, a lit ceiling ring
    k.begin()
    k.rb(-1.25, 1.25, -1.25, 1.25, -0.2, 0.06, 'gold', ch=0.02)
    k.rb(-1.2, 1.2, -1.2, 1.2, 0.06, 0.07, 'carpetR', ch=0.0, ink=False)
    for (a, b, c_, d) in ((-1.33, -1.27, -1.25, 1.25), (1.27, 1.33, -1.25, 1.25), (-1.25, 1.25, 1.27, 1.33)):
        k.rb(a, b, c_, d, 0.07, 2.4, 'glass', ch=0.0, ink=False)
    for (x, y) in ((-1.3, -1.28), (1.3, -1.28), (-1.3, 1.3), (1.3, 1.3)):
        k.rb(x - 0.04, x + 0.04, y - 0.04, y + 0.04, 0.0, 2.5, 'brass', ch=0.01)
    for (a, b, c_, d) in ((-1.33, 1.33, -1.3, 1.33),):
        k.rb(a, b, c_, d, 2.4, 2.5, 'gold', ch=0.02)
    k.cylr(0.0, 0.0, 2.36, 0.5, 0.04, 'lampW', seg=16, ink=False)
    X.ring(k, 0.0, 0.0, 2.38, 0.52, 0.03, 'gold', seg=16, tseg=4)
    k.tube([(-1.2, -1.0, 0.95), (-1.2, 1.2, 0.95), (1.2, 1.2, 0.95), (1.2, -1.0, 0.95)], 0.02, 'brass', seg=6, ink=False)
    k.finish('Lift_Cab', ao=False)
    for name in ('Lift_CabDoor', 'Lift_LandDoor'):
        k.begin()
        k.rb(-0.32, 0.32, -0.02, 0.02, 0.02, 2.38, 'glass', ch=0.0, ink=False)
        N.frame_bars(k, -0.29, 0.29, 0.05, 2.35, -0.02, 0.03, 0.02, 'brass')
        N.frame_bars(k, -0.29, 0.29, 0.05, 2.35, 0.02, 0.03, 0.02, 'brass', face=1)
        k.finish(name, ao=False)


# ================================================================ the grand stair
def _art_star():
    return [{'pts': [(0, 0), (1, 0), (1, 1), (0, 1)], 'c': 'navy', 'ink': False},
            {'pts': N.circle(0.5, 0.5, 0.36, n=20), 'c': 'gold', 'hi': 'fabY'},
            {'pts': N.circle(0.5, 0.5, 0.3, n=20), 'c': 'navyD'},
            {'pts': [(0.5 + math.cos(math.pi / 2 + i * math.pi / 5) * (0.26 if i % 2 == 0 else 0.1),
                      0.5 + math.sin(math.pi / 2 + i * math.pi / 5) * (0.26 if i % 2 == 0 else 0.1)) for i in range(10)], 'c': 'coral', 'hi': 'fabS'}]


def grand_stair(k, ao):
    """GrandStair (6 x 10, rising toward +Y to 4.5 m): a bullnose bottom step, 18 marble treads with a burgundy runner
    held by brass rods, solid marble flanks with a moulded string, brass-and-glass balustrades with a mahogany rail,
    newel posts with lamp globes and two flower urns at the foot"""
    k.begin()
    W = 2.1
    # the bullnose step (0.15 m) and the flight of 18
    pts = [(-W - 0.3, -5.0 + 0.5)] + [(math.cos(math.pi + math.pi * i / 10) * (W + 0.3), -4.5 - math.sin(math.pi * i / 10) * 0.5) for i in range(11)] + [(W + 0.3, -4.0)]
    pts = [(-W - 0.3, -4.0)] + [(math.cos(math.pi - math.pi * i / 10) * (W + 0.3), -4.0 - math.sin(math.pi * i / 10) * 0.9) for i in range(11)]
    k.plate(M._dedupe(pts), 0.0, 0.15, 'marble')
    k.wcol(-W - 0.3, W + 0.3, -4.9, -4.0, 0.0, 0.15)
    n = 17
    M.stairs_y(k, -W, W, -4.0, 4.6, 4.5, n, 'marble', riser='marbleD', z0=0.15)
    k.rb(-W, W, 4.6, 5.0, 4.3, 4.5, 'marble', ch=0.0)
    k.wcol(-W, W, 4.6, 5.0, 0.0, 4.5)
    # the stair's back under the cross gallery: mahogany panelling, a brass rail, the line's star in a frame
    k.rb(-W, W, 5.0, 5.03, 0.0, 4.25, 'wood', ch=0.0, ink=False)
    for (x0, x1) in ((-W + 0.15, -0.95), (0.95, W - 0.15)):
        N.frame_bars(k, x0, x1, 0.4, 3.9, 5.03, 0.04, 0.02, 'woodD', face=1)
    k.rb(-W, W, 5.03, 5.07, 1.0, 1.06, 'brass', ch=0.0, ink=False)
    X.poster(k, -0.8, 0.8, 1.5, 3.1, 5.03, 'gold', 'fabW', _art_star(), face=1, t=0.05)
    # the runner and its rods
    run = 8.6 / n
    rise = 4.35 / n
    for i in range(n):
        y0 = -4.0 + i * run
        z = 0.15 + (i + 1) * rise
        k.rb(-1.05, 1.05, y0 + 0.01, y0 + run - 0.02, z, z + 0.008, 'carpetR', ch=0.0, ink=False)
        k.rb(-1.05, 1.05, y0 - 0.006, y0 + 0.01, z - rise + 0.01, z + 0.006, 'carpetR', ch=0.0, ink=False)
        k.lathe([(0.008, 0.0), (0.008, 2.2)], 'brass', seg=5, x=-1.1, y=y0 + 0.02, z=z + 0.012, rot=(0, 90, 0), caps=False, ink=False)
    # the flanks: solid marble with a moulded string course, lit plinth
    for s in (-1, 1):
        x0, x1 = sorted((s * W, s * (W + 0.35)))
        side = [(-4.0, 0.0), (4.6, 0.0), (5.0, 0.0), (5.0, 4.5 + 0.25), (4.6, 4.5 + 0.25), (-4.0, 0.15 + rise + 0.25), (-4.0, 0.0)]
        k.prism(M._dedupe([(y, z) for (y, z) in side]), x0, x1, 'marble')
        k.prism([(-4.0, 0.15 + rise + 0.18), (4.6, 4.5 + 0.18), (4.6, 4.5 + 0.26), (-4.0, 0.15 + rise + 0.26)], x0 - 0.02, x1 + 0.02, 'gold', ink=False)
        # the balustrade: brass posts, glass panels, the mahogany rail
        xs = s * (W + 0.17)
        for i in range(0, n + 1, 3):
            y = -4.0 + i * run
            z = 0.15 + i * rise + 0.25
            k.cylr(xs, y, z, 0.025, 0.95, 'brass', seg=8, ink=False)
        k.tube([(xs, -4.3, 1.25), (xs, 4.6, 4.5 + 1.25), (xs, 5.0, 4.5 + 1.25)], 0.045, 'wood', seg=8)
        q = [(xs, -4.0, 0.4 + 0.25), (xs, 4.6, 4.5 + 0.3), (xs, 4.6, 4.5 + 1.15), (xs, -4.0, 0.4 + 1.1)]
        k.polys([q], 'glass', (s, 0, 0))
        k.polys([[(x + s * 0.004 * -1, y, z) for (x, y, z) in q]], 'glass', (-s, 0, 0))
        # the newel at the foot: a fluted marble post with a brass lamp globe
        k.lathe([(0.2, 0.0), (0.2, 0.12), (0.14, 0.2), (0.12, 1.1), (0.17, 1.18), (0.17, 1.25)], 'marble', seg=12, x=s * (W + 0.17), y=-4.45, z=0.15, rib=(12, 0.05))
        k.lathe([(0.04, 0.0), (0.04, 0.25), (0.08, 0.3)], 'gold', seg=8, x=s * (W + 0.17), y=-4.45, z=1.4, ink=False)
        k.lathe([(0.0, 0.0), (0.12, 0.05), (0.16, 0.2), (0.12, 0.35), (0.0, 0.4)], 'lampW', seg=12, x=s * (W + 0.17), y=-4.45, z=1.68, ink=False)
        # flower urns at the foot
        k.lathe([(0.0, 0.0), (0.18, 0.0), (0.12, 0.1), (0.1, 0.3), (0.3, 0.6), (0.34, 0.66), (0.0, 0.62)], 'marbleD', seg=12, x=s * 2.75, y=-4.5, z=0.0)
        rnd = random.Random(3 + s)
        for j in range(5):
            a = j / 5 * 2 * math.pi
            N.leafy(k, rnd, (s * 2.75 + math.cos(a) * 0.15, -4.5 + math.sin(a) * 0.15, 0.85), 0.2, ('leaf', 'leafD', 'leafD'), lobes=2, n=8)
            k.sph(s * 2.75 + math.cos(a + 0.6) * 0.2, -4.5 + math.sin(a + 0.6) * 0.2, 0.95, 0.07, ('fabW', 'coral')[j % 2], seg=(5, 3), ink=False)
        k.col(s * 2.75 - 0.35, s * 2.75 + 0.35, -4.85, -4.15, 0.0, 0.7)
        k.col(x0, x1, -4.0, 5.0, 0.0, 1.0)
    k.finish('GrandStair', ao=ao)


def gallery_rail(k, ao):
    """the galleries' balustrade, in runs (GRailFull 1 m along Y, GRailHalf from the cell's -Y edge to its middle,
    GRailPost): a brass base channel, glass panels, a mahogany handrail on brass posts"""
    def run(y0, y1):
        k.rb(-0.04, 0.04, y0, y1, 0.0, 0.08, 'gold', ch=0.01, ink=False)
        k.rb(-0.012, 0.012, y0 + 0.02, y1 - 0.02, 0.08, 0.95, 'glass', ch=0.0, ink=False)
        k.push(0, 0, 90)
        prof = [(-0.05, 0.98), (-0.04, 1.04), (0.04, 1.04), (0.05, 0.98), (0.0, 0.95)]
        N.loft_x(k, [(y0, prof), (y1, prof)], 'wood', ink=False, caps=False)
        k.pop()
    k.begin()
    run(-0.5, 0.5)
    k.cylr(0.0, 0.0, 0.0, 0.025, 0.96, 'brass', seg=8, ink=False)
    k.col(-0.06, 0.06, -0.5, 0.5, 0.0, 1.05)
    k.finish('GRailFull', ao=ao)
    k.begin()
    run(-0.5, -0.06)
    k.col(-0.06, 0.06, -0.5, 0.0, 0.0, 1.05)
    k.finish('GRailHalf', ao=ao)
    k.begin()
    k.lathe([(0.05, 0.0), (0.05, 0.1), (0.035, 0.14), (0.03, 0.98), (0.05, 1.02), (0.05, 1.06), (0.0, 1.07)], 'brass', seg=10)
    k.finish('GRailPost', ao=ao)


def gallery_column(k, ao):
    """GColumn: a marble column under the gallery's edge: a moulded base, a fluted shaft, a gilded capital"""
    k.begin()
    k.rb(-0.32, 0.32, -0.32, 0.32, 0.0, 0.2, 'marbleD', ch=0.03)
    k.lathe([(0.26, 0.2), (0.24, 0.32), (0.21, 0.4), (0.2, 3.6), (0.24, 3.7), (0.3, 3.85), (0.34, 4.0), (0.34, 4.1)],
            lambda i: 'gold' if i >= 4 else 'marble', seg=16, rib=(16, 0.06))
    k.col(-0.32, 0.32, -0.32, 0.32, 0.0, 4.1)
    k.finish('GColumn', ao=ao)


# ================================================================ atrium furniture
def sofa(k, x, y, w, rot, c, rnd, arm=True):
    """a deep velvet sofa (w wide) facing -Y in its own frame: a plinth on turned feet, seat cushions, a buttoned back,
    rolled arms, scatter cushions"""
    k.push(x, y, rot)
    k.rb(-w / 2, w / 2, -0.42, 0.42, 0.1, 0.38, c, ch=0.04)
    n = max(1, int(w / 0.7))
    for i in range(n):
        x0 = -w / 2 + 0.12 + i * (w - 0.24) / n
        k.rb(x0 + 0.01, x0 + (w - 0.24) / n - 0.01, -0.42, 0.25, 0.38, 0.5, c, ch=0.05)
    k.rb(-w / 2, w / 2, 0.22, 0.42, 0.38, 0.95, c, ch=0.06)
    for i in range(n + 1):
        xb = -w / 2 + 0.2 + i * (w - 0.4) / max(1, n)
        k.sph(xb, 0.215, 0.75, 0.012, 'gold', seg=(5, 3), ink=False)
    if arm:
        for s in (-1, 1):
            k.cylr(s * (w / 2 - 0.08), -0.42, 0.62, 0.11, 0.84, c, seg=8, rot=(-90, 0, 0))
    for (fx, fy) in ((-w / 2 + 0.1, -0.35), (w / 2 - 0.1, -0.35), (-w / 2 + 0.1, 0.35), (w / 2 - 0.1, 0.35)):
        k.cylr(fx, fy, 0.0, 0.035, 0.1, 'gold', seg=5, r2=0.025, ink=False)
    for i in range(2 if w > 1.5 else 0):
        xx = -w / 2 + 0.4 + i * (w - 0.8)
        k.rbr(xx, 0.12, 0.66, 0.36, 0.12, 0.36, rnd.choice(('gold', 'fabW', 'coral')), rot=(-15, 0, 10 - 20 * i), ch=0.05)
    k.pop()


def sofas(k, name, ao, kind):
    """Sofas_A / _B (3 x 2): a sofa and a pair of armchairs round a marble coffee table with a tray, a vase of flowers,
    magazines; B in gold silk with a standard lamp"""
    k.begin()
    rnd = random.Random(kind + 40)
    c = 'fabV' if kind == 0 else 'gold'
    sofa(k, 0.0, 0.5, 2.2, 0, c, rnd)
    sofa(k, -1.15, -0.45, 0.85, -70, c if kind == 0 else 'fabV', rnd)
    if kind == 0:
        sofa(k, 1.15, -0.45, 0.85, 70, c, rnd)
    else:
        k.lathe([(0.18, 0.0), (0.18, 0.03), (0.03, 0.05), (0.02, 1.5), (0.04, 1.52)], 'gold', seg=10, x=1.2, y=-0.5, z=0.0, ink=False)
        k.lathe([(0.12, 0.0), (0.24, 0.0), (0.2, 0.32), (0.1, 0.32)], 'lampW', seg=12, x=1.2, y=-0.5, z=1.42, ink=False, caps=False)
    k.rb(-0.5, 0.5, -0.55, -0.05, 0.36, 0.42, 'marble', ch=0.02)
    for (x, y) in ((-0.42, -0.5), (0.42, -0.5), (-0.42, -0.1), (0.42, -0.1)):
        k.cylr(x, y, 0.0, 0.025, 0.36, 'gold', seg=6, ink=False)
    k.lathe([(0.0, 0.0), (0.06, 0.0), (0.08, 0.1), (0.04, 0.2), (0.05, 0.22)], 'tileB', seg=10, x=0.2, y=-0.3, z=0.42, ink=False)
    for j in range(5):
        a = j / 5 * 2 * math.pi
        k.sph(0.2 + math.cos(a) * 0.06, -0.3 + math.sin(a) * 0.06, 0.7 + 0.04 * (j % 2), 0.05, ('fabW', 'coral', 'fabY')[j % 3], seg=(5, 3), ink=False)
        k.tube([(0.2, -0.3, 0.6), (0.2 + math.cos(a) * 0.06, -0.3 + math.sin(a) * 0.06, 0.68)], 0.006, 'leafD', seg=3, ink=False)
    k.rbr(-0.22, -0.33, 0.43, 0.3, 0.22, 0.012, 'fabS', rot=(0, 0, 12), ch=0.0, ink=False)
    k.rbr(-0.2, -0.36, 0.445, 0.28, 0.21, 0.01, 'fabB', rot=(0, 0, -8), ch=0.0, ink=False)
    k.col(-1.1, 1.1, 0.1, 0.92, 0.0, 0.95)
    k.col(-1.5, -0.8, -0.95, 0.1, 0.0, 0.8)
    k.col(0.8, 1.5, -0.95, 0.1, 0.0, 0.8)
    k.col(-0.5, 0.5, -0.55, -0.05, 0.0, 0.42)
    k.finish(name, ao=ao)


def piano(k, ao):
    """Piano (3 x 3): a black grand piano on a round marble dais with a brass rail: the curved case on turned legs, the
    lid propped open on its stick, the keyboard, the music desk with a score, the bench, the lyre and pedals"""
    k.begin()
    k.cylr(0.0, 0.0, 0.0, 1.45, 0.2, 'marbleD', seg=24, ch=0.03)
    k.cylr(0.0, 0.0, 0.2, 1.38, 0.012, 'carpetR', seg=24, ink=False)
    for i in range(10):
        a = math.pi * 0.15 + i / 9 * math.pi * 1.7
        k.cylr(math.cos(a) * 1.38, math.sin(a) * 1.38, 0.2, 0.018, 0.65, 'brass', seg=6, ink=False)
    k.tube([(math.cos(math.pi * 0.15 + i / 18 * math.pi * 1.7) * 1.38, math.sin(math.pi * 0.15 + i / 18 * math.pi * 1.7) * 1.38, 0.85) for i in range(19)],
           0.025, 'brass', seg=6, ink=False)
    # the case outline (keyboard at -Y), extruded
    case = [(-0.75, -0.75), (0.75, -0.75), (0.75, 0.2), (0.6, 0.7), (0.2, 1.0), (-0.3, 1.1), (-0.65, 0.9), (-0.75, 0.5)]
    k.plate(case, 0.75, 1.02, 'ink')
    for (x, y) in ((-0.65, -0.65), (0.65, -0.65), (-0.2, 0.9)):
        k.lathe([(0.05, 0.0), (0.04, 0.1), (0.07, 0.35), (0.06, 0.5), (0.08, 0.55)], 'ink', seg=8, x=x, y=y, z=0.21)
    k.rb(-0.72, 0.72, -0.98, -0.72, 0.68, 0.76, 'ink', ch=0.02)
    for i in range(14):
        x = -0.68 + i * 1.36 / 14
        k.rb(x + 0.003, x + 1.36 / 26 - 0.003, -0.96, -0.76, 0.76, 0.785, 'fabW', ch=0.0, ink=False)
        if i % 7 not in (2, 6) and i < 13:
            k.rb(x + 0.06, x + 0.08, -0.88, -0.76, 0.785, 0.81, 'ink', ch=0.0, ink=False)
    # the lid propped open, its stick, the music desk with a score
    k.push(0.75, 0.0, 0)
    q = [(0.0, -0.75, 1.02), (0.0, 0.2, 1.02), (-0.15, 0.7, 1.02 + 0.55), (-0.55, 1.0, 1.02 + 1.1), (-1.05, 1.1, 1.02 + 1.2), (-1.4, 0.9, 1.02 + 1.0),
         (-1.5, 0.5, 1.02 + 0.65), (-1.5, -0.75, 1.02 + 0.3)]
    k.pop()
    k.hull([(0.75, -0.7, 1.02), (0.75, 0.2, 1.02), (0.6, 0.7, 1.02), (-0.75, -0.7, 1.75), (-0.75, 0.5, 1.95), (-0.3, 1.1, 2.0), (0.2, 1.0, 1.6),
            (0.75, -0.7, 1.05), (-0.75, -0.7, 1.78), (-0.75, 0.5, 1.98)], 'ink', ink=True)
    k.tube([(0.5, 0.2, 1.02), (0.4, 0.3, 1.7)], 0.012, 'ink', seg=4, ink=False)
    k.rbr(0.0, -0.62, 1.15, 0.8, 0.03, 0.25, 'ink', rot=(-15, 0, 0), ch=0.006)
    k.rbr(0.0, -0.64, 1.17, 0.4, 0.01, 0.22, 'fabW', rot=(-15, 0, 0), ch=0.0, ink=False)
    # the lyre and pedals, the bench
    k.rb(-0.08, 0.08, -0.55, -0.5, 0.25, 0.75, 'ink', ch=0.01)
    for x in (-0.05, 0.0, 0.05):
        k.rb(x - 0.012, x + 0.012, -0.62, -0.5, 0.26, 0.28, 'gold', ch=0.003, ink=False)
    k.rb(-0.4, 0.4, -1.45, -1.15, 0.65, 0.72, 'ink', ch=0.02)
    k.rb(-0.38, 0.38, -1.43, -1.17, 0.72, 0.78, 'fabV', ch=0.02)
    for (x, y) in ((-0.34, -1.4), (0.34, -1.4), (-0.34, -1.2), (0.34, -1.2)):
        k.cylr(x, y, 0.2, 0.022, 0.45, 'ink', seg=6, ink=False)
    k.col(-1.45, 1.45, -0.6, 0.6, 0.0, 0.2)
    k.col(-0.8, 0.8, -1.0, 1.1, 0.0, 1.1)
    k.finish('Piano', ao=ao)


def _bands(base, band, idx):
    """a one-argument colour function for lathe(): profile segments in idx take `band`, the rest `base`"""
    def f(i):
        return band if i in idx else base
    return f


def cafe_bar(k, ao):
    """CafeBar (5 x 2): the atrium's espresso bar: a marble-topped wooden counter with brass inlay, the coffee machine,
    a glass cake case (layer cakes, tarts, macarons), cups stacked, stools, a menu board"""
    k.begin()
    rnd = random.Random(5)
    k.rb(-2.4, 2.4, -0.45, 0.25, 0.0, 1.0, 'wood', ch=0.03)
    for i in range(6):
        x = -2.0 + i * 0.8
        k.rb(x - 0.32, x + 0.32, -0.462, -0.45, 0.15, 0.85, 'woodD', ch=0.004, ink=False)
        k.rb(x - 0.28, x + 0.28, -0.47, -0.462, 0.48, 0.52, 'gold', ch=0.0, ink=False)
    k.rb(-2.45, 2.45, -0.52, 0.3, 1.0, 1.06, 'marble', ch=0.015)
    k.rb(-2.4, 2.4, 0.6, 0.95, 0.0, 1.2, 'woodD', ch=0.02)
    # the espresso machine
    k.rb(-1.9, -1.1, 0.35, 0.8, 1.2, 1.65, 'chrome', ch=0.04)
    k.rb(-1.85, -1.15, 0.3, 0.32, 1.25, 1.6, 'coral', ch=0.006, ink=False)
    for x in (-1.75, -1.5, -1.25):
        k.cylr(x, 0.32, 1.28, 0.035, 0.08, 'steelD', seg=8, ink=False)
        k.lathe([(0.0, 0.0), (0.035, 0.0), (0.04, 0.06), (0.0, 0.06)], 'fabW', seg=8, x=x, y=0.36, z=1.2, ink=False)
    for i in range(3):
        k.lathe([(0.0, 0.0), (0.04, 0.0), (0.05, 0.05), (0.0, 0.05)], 'fabW', seg=6, x=-1.65 + i * 0.12, y=0.5, z=1.65, ink=False)
    # the cake case: a glass box on the counter, three tiers of cakes
    k.rb(-0.2, 1.4, -0.4, 0.2, 1.06, 1.1, 'brass', ch=0.01)
    for (a, b, c_, d) in ((-0.2, 1.4, -0.42, -0.4), (-0.2, -0.18, -0.4, 0.2), (1.38, 1.4, -0.4, 0.2)):
        k.rb(a, b, c_, d, 1.1, 1.55, 'glass', ch=0.0, ink=False)
    k.rb(-0.2, 1.4, -0.42, 0.2, 1.55, 1.58, 'brass', ch=0.006)
    cakes = (('coral', 'fabW', 0.11), ('woodD', 'fabY', 0.1), ('fabW', 'coral', 0.12), ('fabY', 'woodD', 0.09))
    for i, (c1, c2, r) in enumerate(cakes):
        x = 0.05 + i * 0.36
        k.cylr(x, -0.1, 1.1, r + 0.03, 0.01, 'fabW', seg=12, ink=False)
        k.lathe([(r, 0.0), (r, 0.05), (r * 1.01, 0.055), (r, 0.11), (0.0, 0.13)],
                _bands(c1, c2, (2,)), seg=10, x=x, y=-0.1, z=1.112, ink=False)
        for j in range(3):
            a = j / 3 * 2 * math.pi
            k.sph(x + math.cos(a) * r * 0.7, -0.1 + math.sin(a) * r * 0.7, 1.25, 0.015, 'pipeR' if i % 2 else 'fabW', seg=(5, 3), ink=False)
    for i in range(4):          # macarons on the top shelf
        k.lathe([(0.0, 0.0), (0.022, 0.003), (0.025, 0.012), (0.02, 0.016), (0.025, 0.02), (0.022, 0.029), (0.0, 0.032)],
                ('fabS', 'leaf', 'fabY', 'tileP', 'coral')[i % 5], seg=8, x=0.0 + i * 0.18, y=0.05, z=1.38, ink=False)
    k.rb(-0.15, 1.35, -0.1, 0.15, 1.36, 1.38, 'glass', ch=0.0, ink=False)
    # stools and the menu board on the back counter
    for x in (-1.8, -0.9, 1.6):
        k.lathe([(0.18, 0.0), (0.18, 0.02), (0.035, 0.05), (0.03, 0.72), (0.05, 0.74)], 'brass', seg=10, x=x, y=-0.95, z=0.0, ink=False)
        k.lathe([(0.0, 0.0), (0.19, 0.0), (0.2, 0.06), (0.0, 0.08)], 'fabV', seg=12, x=x, y=-0.95, z=0.74)
        X.ring(k, x, -0.95, 0.3, 0.14, 0.01, 'brass', seg=10, tseg=3)
    N.sign_board(k, 0.6, 2.2, 1.3, 1.95, 0.6, 'ink', 'gold', 'CAFE', 'fabW', face=-1, d=0.02, screws='brass', font='serif', shadow=None)
    k.col(-2.45, 2.45, -0.52, 0.3, 0.0, 1.06)
    k.col(-2.4, 2.4, 0.6, 0.95, 0.0, 1.2)
    k.finish('CafeBar', ao=ao)


def info_desk(k, ao):
    """InfoDesk (5 x 2): guest services: a curved mahogany desk with a marble top and a gold band, two screens, a
    brass bell, brochures in a rack, the backlit sign on a marble wall behind with the line's star"""
    k.begin()
    pts = [(-2.3 + 4.6 * i / 10, -0.2 - 0.35 * math.sin(math.pi * i / 10)) for i in range(11)]
    k.plate(pts + [(x, y + 0.55) for (x, y) in reversed(pts)], 0.0, 1.05, 'wood')
    k.plate([(x, y - 0.06) for (x, y) in pts] + [(x, y + 0.6) for (x, y) in reversed(pts)], 1.05, 1.1, 'marble')
    k.tube([(x, y - 0.012, 0.85) for (x, y) in pts], 0.02, 'gold', seg=6, ink=False)
    k.tube([(x, y - 0.012, 0.12) for (x, y) in pts], 0.025, 'woodD', seg=6, ink=False)
    for x in (-1.2, 1.0):
        k.rbr(x, 0.2, 1.35, 0.5, 0.03, 0.32, 'ink', rot=(-10, 0, 0), ch=0.006)
        k.rbr(x, 0.185, 1.35, 0.45, 0.01, 0.27, 'scrE', rot=(-10, 0, 0), ch=0.0, ink=False)
        k.cylr(x, 0.25, 1.1, 0.08, 0.1, 'ink', seg=8, ink=False)
    k.lathe([(0.0, 0.0), (0.06, 0.0), (0.06, 0.01), (0.05, 0.03), (0.02, 0.07), (0.01, 0.1), (0.0, 0.11)], 'gold', seg=10, x=0.1, y=-0.3, z=1.1, ink=False)
    for i in range(3):
        k.rbr(-1.9 + i * 0.12, -0.35, 1.2, 0.1, 0.02, 0.22, ('fabB', 'coral', 'fabY')[i], rot=(-10, 0, 0), ch=0.004, ink=False)
    k.rb(-2.4, 2.4, 0.95, 1.1, 0.0, 3.2, 'marbleD', ch=0.03)
    N.sign_board(k, -1.6, 1.6, 2.3, 2.9, 0.95, 'navy', 'gold', 'GUEST SERVICES', 'gold', face=-1, d=0.02, screws=None, font='display', shadow=None)
    k.col(-2.3, 2.3, -0.62, 0.4, 0.0, 1.1)
    k.col(-2.4, 2.4, 0.95, 1.1, 0.0, 3.2)
    k.finish('InfoDesk', ao=ao)


def ship_model(k, ao):
    """ShipModel (3 x 2): a builder's model of the ship in a glass case on a mahogany plinth with a brass plaque: the
    navy hull, the white decks stepping up, the funnel, lifeboats"""
    k.begin()
    k.rb(-1.3, 1.3, -0.6, 0.6, 0.0, 0.8, 'wood', ch=0.03)
    k.rb(-1.35, 1.35, -0.65, 0.65, 0.8, 0.86, 'woodD', ch=0.015)
    for (a, b, c_, d) in ((-1.3, 1.3, -0.6, -0.58), (-1.3, 1.3, 0.58, 0.6), (-1.3, -1.28, -0.58, 0.58), (1.28, 1.3, -0.58, 0.58)):
        k.rb(a, b, c_, d, 0.86, 1.7, 'glass', ch=0.0, ink=False)
    k.rb(-1.32, 1.32, -0.62, 0.62, 1.7, 1.74, 'brass', ch=0.008)
    st = []
    for i in range(7):
        t = i / 6
        x = -1.0 + 2.0 * t
        b = 0.18 * min(1.0, (1 - t) * 4) ** 0.5 * (1.0 if t > 0.1 else 0.85) + 0.02
        st.append((x, [(-b * 0.7, 0.95), (-b, 1.08), (b, 1.08), (b * 0.7, 0.95)]))
    N.loft_x(k, st, 'navy', ink=True)
    for i in range(4):
        k.rb(-0.75 + i * 0.08, 0.55 - i * 0.12, -0.17 + i * 0.02, 0.17 - i * 0.02, 1.08 + i * 0.06, 1.14 + i * 0.06, 'fabW', ch=0.006)
    k.lathe([(0.05, 0.0), (0.045, 0.16), (0.055, 0.2), (0.0, 0.21)], lambda i: 'coral' if i == 1 else 'fabW', seg=8, x=-0.35, y=0.0, z=1.32, sy=0.6)
    for x in (-0.4, -0.1, 0.2):
        for s in (-1, 1):
            k.rb(x - 0.06, x + 0.06, s * 0.19 - 0.015, s * 0.19 + 0.015, 1.12, 1.15, 'orange', ch=0.004, ink=False)
    for x in (-0.6, 0.6):
        k.lathe([(0.03, 0.0), (0.02, 0.1)], 'brass', seg=6, x=x, y=0.0, z=0.86, ink=False)
    k.rb(-0.3, 0.3, -0.62, -0.6, 0.45, 0.6, 'gold', ch=0.003, ink=False)
    k.col(-1.35, 1.35, -0.65, 0.65, 0.0, 1.74)
    k.finish('ShipModel', ao=ao)


def medallion(k, ao):
    """Medallion (8 x 8, floor layer): the atrium's marble inlay: rings of dark marble, brass and navy, a sixteen-point
    star in coral and gold (each point a lit and a shaded half), gilded rays between the rings"""
    from nm6869_kit import inlay_star, disc_ring
    k.begin()
    z = 0.01
    disc_ring(k, 3.6, 3.8, z, 'marbleD')
    disc_ring(k, 3.5, 3.6, z, 'gold')
    disc_ring(k, 2.6, 3.5, z, 'marble')
    disc_ring(k, 2.45, 2.6, z, 'navy')
    inlay_star(k, 16, lambda i: 2.35 if i % 2 == 0 else 1.5, 0.4, z, lambda i: 'coral' if i % 2 == 0 else 'gold', lambda i: 'coralD' if i % 2 == 0 else 'brassD',
               r0=0.3)
    k.polys([[(math.cos(i / 16 * 2 * math.pi) * 0.3, math.sin(i / 16 * 2 * math.pi) * 0.3, z) for i in range(16)]], 'navy', (0, 0, 1))
    rays = []
    for i in range(24):
        a = i / 24 * 2 * math.pi
        rays.append([(math.cos(a - 0.05) * 2.9, math.sin(a - 0.05) * 2.9, z + 0.004), (math.cos(a + 0.05) * 2.9, math.sin(a + 0.05) * 2.9, z + 0.004),
                     (math.cos(a) * 3.3, math.sin(a) * 3.3, z + 0.004)])
    k.polys(rays, 'gold', (0, 0, 1))
    k.finish('Medallion', ao=ao)


def rug(k, ao):
    """Rug (4 x 6, floor layer): a burgundy carpet with a gold border, a navy field band and a pattern of medallions,
    its fringe at both ends (a thin slab, never a card)"""
    k.begin()
    k.rb(-1.8, 1.8, -2.8, 2.8, 0.0, 0.014, 'carpetR', ch=0.004, ink=False)
    q = []
    for (a, b, c_, d) in ((-1.7, 1.7, -2.7, -2.6), (-1.7, 1.7, 2.6, 2.7), (-1.7, -1.6, -2.6, 2.6), (1.6, 1.7, -2.6, 2.6)):
        q.append([(a, c_, 0.016), (b, c_, 0.016), (b, d, 0.016), (a, d, 0.016)])
    k.polys(q, 'gold', (0, 0, 1))
    q = []
    for (a, b, c_, d) in ((-1.5, 1.5, -2.5, -2.35), (-1.5, 1.5, 2.35, 2.5), (-1.5, -1.35, -2.35, 2.35), (1.35, 1.5, -2.35, 2.35)):
        q.append([(a, c_, 0.016), (b, c_, 0.016), (b, d, 0.016), (a, d, 0.016)])
    k.polys(q, 'fabV', (0, 0, 1))
    for (x, y) in ((0.0, 0.0), (0.0, -1.5), (0.0, 1.5), (-0.8, -0.75), (0.8, -0.75), (-0.8, 0.75), (0.8, 0.75)):
        r = 0.32 if (x, y) == (0.0, 0.0) else 0.18
        k.polys([[(x + math.cos(i / 8 * 2 * math.pi) * r * (1.0 if i % 2 == 0 else 0.6), y + math.sin(i / 8 * 2 * math.pi) * r * (1.0 if i % 2 == 0 else 0.6),
                   0.017) for i in range(8)]], 'gold', (0, 0, 1))
        k.polys([[(x + math.cos(i / 8 * 2 * math.pi) * r * 0.35, y + math.sin(i / 8 * 2 * math.pi) * r * 0.35, 0.018) for i in range(8)]], 'carpetRD', (0, 0, 1))
    fr = []
    for s in (-1, 1):
        for i in range(18):
            x = -1.7 + i * 0.2
            y0, y1 = sorted((s * 2.8, s * 2.88))
            fr.append([(x - 0.015, y0, 0.006), (x + 0.015, y0, 0.006), (x + 0.015, y1, 0.006), (x - 0.015, y1, 0.006)])
    k.polys(fr, 'fabW', (0, 0, 1))
    k.finish('Rug', ao=ao)


# ================================================================ the engine room
def genset(k, name, ao, open_):
    """Genset_A / _B (5 x 12 along Y): a diesel generator set: the base frame on its mounts, the engine block (green)
    with eight crankcase doors a side, eight cylinder heads with their rocker covers, the lagged exhaust manifold
    to the turbocharger at the -Y end and its uptake to the deckhead, the coupling and the alternator at the +Y end
    (ribbed, its terminal box), the local panel, pipes; open_: one rocker cover off (the overhaul beside it is
    GensetService)"""
    k.begin()
    rnd = random.Random(60 + open_)
    # base frame and mounts
    k.rb(-1.9, 1.9, -5.6, 5.6, 0.0, 0.42, 'engGD', ch=0.04)
    for y in (-5.0, -2.5, 0.0, 2.5, 5.0):
        for sx in (-1, 1):
            k.rb(sx * 1.9 - 0.14, sx * 1.9 + 0.14, y - 0.18, y + 0.18, 0.0, 0.3, 'steelD', ch=0.0)
    # the engine block (y -5 .. 1.6) and its crankcase doors
    k.rb(-1.2, 1.2, -4.9, 1.6, 0.42, 2.0, 'engG', ch=0.08)
    k.rb(-0.95, 0.95, -4.8, 1.5, 2.0, 2.6, 'engG', ch=0.06)
    for i in range(6):
        y = -4.3 + i * 1.04
        for sx in (-1, 1):
            k.push(sx * 1.2, y, 90 if sx > 0 else -90, z=1.1)
            k.cylr(0.0, 0.0, 0.0, 0.26, 0.04, 'engGD', seg=8, rot=(90, 0, 0), ink=False)
            k.rb(-0.04, 0.04, -0.06, -0.035, -0.12, 0.12, 'steel', ch=0.006, ink=False)
            k.pop()
        # the cylinder head and its rocker cover
        k.rb(-0.55, 0.55, y - 0.34, y + 0.34, 2.6, 2.95, 'engGD', ch=0.0, ink=False)
        if not (open_ and i == 2):
            k.rb(-0.42, 0.42, y - 0.28, y + 0.28, 2.95, 3.22, 'steel', ch=0.06)
            for bx in (-0.32, 0.32):
                k.cylr(bx, y, 3.21, 0.025, 0.03, 'steelD', seg=5, ink=False)
        else:
            for j in range(4):
                k.cylr(-0.2 + (j % 2) * 0.4, y - 0.12 + (j // 2) * 0.24, 2.95, 0.07, 0.18, 'chrome', seg=8, ink=False)
        # fuel pump and injection pipe
        k.rb(0.95, 1.25, y - 0.12, y + 0.12, 1.9, 2.3, 'steelD', ch=0.0)
        k.tube([(1.1, y, 2.3), (1.1, y, 2.5), (0.55, y + 0.1, 2.8)], 0.015, 'steel', seg=4, ink=False)
    # the exhaust manifold along the top (-X side), lagged in silver, the turbocharger at -Y and its uptake
    k.lathe([(0.2, 0.0), (0.2, 6.4)], lambda i: 'chrome', seg=12, x=-0.85, y=-4.75, z=3.2, rot=(-90, 0, 0), caps=False)
    for i in range(6):
        y = -4.3 + i * 1.04
        k.tube([(-0.5, y, 2.8), (-0.85, y, 3.1)], 0.09, 'chrome', seg=8, ink=False)
    k.lathe([(0.0, 0.0), (0.6, 0.0), (0.65, 0.3), (0.55, 0.6), (0.0, 0.62)], 'steel', seg=16, x=0.0, y=-5.2, z=2.4, rot=(90, 0, 0))
    k.lathe([(0.45, 0.0), (0.45, 0.5), (0.5, 0.55), (0.0, 0.56)], 'chrome', seg=16, x=-0.3, y=-5.2, z=3.3)
    k.tube([(-0.85, -4.75, 3.2), (-0.6, -5.1, 3.0), (-0.3, -5.2, 2.7)], 0.2, 'chrome', seg=10, ink=False)
    k.tube([(-0.3, -5.2, 3.8), (-0.3, -5.2, 12.0)], 0.38, 'chrome', seg=14)
    for z in (5.0, 8.0, 11.0):
        k.lathe([(0.44, -0.06), (0.47, 0.0), (0.44, 0.06)], 'steel', seg=14, x=-0.3, y=-5.2, z=z, ink=False, caps=False)
    k.lathe([(0.0, 0.0), (0.35, 0.0), (0.4, 0.5), (0.36, 0.9), (0.0, 0.92)], 'pipeB', seg=14, x=0.75, y=-5.25, z=2.0, rot=(0, 0, 0))
    k.rb(-0.6, 0.6, -5.4, -4.9, 0.42, 1.6, 'engGD', ch=0.04)
    # the coupling and the alternator
    k.cylr(0.0, 1.8, 1.3, 0.45, 0.4, 'steelD', seg=16, rot=(-90, 0, 0), ch=0.02)
    k.lathe([(1.25, 0.0), (1.3, 0.1), (1.3, 3.0), (1.2, 3.1), (0.5, 3.15), (0.0, 3.15)], 'engG', seg=24, x=0.0, y=2.2, z=1.55, rot=(-90, 0, 0), rib=(24, 0.04))
    k.rb(-0.5, 0.5, 2.6, 4.6, 2.75, 3.2, 'engGD', ch=0.05)
    k.rb(-1.0, 1.0, 2.2, 5.3, 0.42, 0.6, 'engGD', ch=0.03)
    for y in (2.4, 5.1):
        k.lathe([(1.33, -0.05), (1.36, 0.0), (1.33, 0.05)], 'steelD', seg=24, x=0.0, y=y, z=1.55, rot=(-90, 0, 0), caps=False, ink=False)
    k.push(1.31, 3.7, 90, z=1.55)
    k.text('DIESEL GENERATOR', 0.22, 0.0, -0.004, 0.0, 'fabW', face='y-', font='display', maxw=2.2)
    k.pop()
    # the local panel on its stand at -Y, and pipes along the base
    k.rb(1.3, 1.9, -5.9, -5.6, 0.0, 1.7, 'steel', ch=0.02)
    for i in range(2):
        X.gauge(k, 1.47 + i * 0.26, 1.4, -5.9, 0.08, 'chrome', 'fabW', 'ink')
    k.rb(1.35, 1.85, -5.91, -5.9, 0.5, 0.75, 'fabW', ch=0.0, ink=False)
    for (z, c) in ((0.6, 'pipeY'), (0.85, 'pipeB')):
        k.lathe([(0.05, 0.0), (0.05, 11.0)], c, seg=8, x=1.45, y=-5.5, z=z, rot=(-90, 0, 0), caps=False, ink=False)
    k.col(-1.9, 1.9, -5.6, 5.6, 0.0, 0.42)
    k.col(-1.2, 1.2, -5.5, 1.6, 0.42, 3.3)
    k.col(-1.32, 1.32, 1.6, 5.4, 0.42, 2.9)
    k.col(1.3, 1.9, -5.9, -5.6, 0.0, 1.7)
    k.col(-0.7, 0.1, -5.6, -4.8, 0.0, 12.0)
    k.finish(name, ao=ao)


def genset_service(k, ao):
    """GensetService (4 x 2): an overhaul in progress beside a generator: a cylinder head on a pallet with its rocker
    cover, a tool trolley with its drawers and tools, the tool mat with spanners, an oil drip tray, barrier posts
    with a yellow-and-black chain round the work"""
    k.begin()
    k.rb(-1.7, -0.5, -0.6, 0.6, 0.0, 0.12, 'teakL', ch=0.01)
    for x in (-1.6, -1.1, -0.6):
        k.rb(x - 0.05, x + 0.05, -0.6, 0.6, 0.0, 0.1, 'teakD', ch=0.0, ink=False)
    k.rb(-1.5, -0.7, -0.4, 0.4, 0.12, 0.5, 'engGD', ch=0.04)
    for j in range(4):
        k.cylr(-1.3 + (j % 2) * 0.4, -0.15 + (j // 2) * 0.3, 0.5, 0.07, 0.16, 'chrome', seg=8, ink=False)
    k.rbr(-1.1, 0.0, 0.62, 0.84, 0.56, 0.22, 'steel', rot=(0, 18, 0), ch=0.05)
    # the tool trolley
    k.rb(0.2, 0.9, -0.3, 0.3, 0.15, 1.0, 'pipeR', ch=0.03)
    for i in range(4):
        k.rb(0.24, 0.86, -0.315, -0.3, 0.2 + i * 0.2, 0.36 + i * 0.2, 'pipeR', ch=0.0, ink=False)
        k.rb(0.45, 0.65, -0.33, -0.315, 0.3 + i * 0.2, 0.32 + i * 0.2, 'chrome', ch=0.0, ink=False)
    for (x, y) in ((0.25, -0.25), (0.85, -0.25), (0.25, 0.25), (0.85, 0.25)):
        k.cylr(x, y, 0.0, 0.06, 0.04, 'rubber', seg=8, rot=(90, 0, 0), ink=False)
    for j in range(3):
        k.rbr(0.55, -0.1 + j * 0.1, 1.02, 0.3, 0.04, 0.025, ('steel', 'steelD', 'hazY')[j], rot=(0, 0, 15 * j), ch=0.0, ink=False)
    # the mat and the drip tray
    k.rb(1.05, 1.85, -0.6, 0.4, 0.0, 0.012, 'rubber', ch=0.0, ink=False)
    for j in range(4):
        k.rbr(1.45, -0.4 + j * 0.22, 0.02, 0.36, 0.05, 0.02, ('steel', 'steelD', 'pipeR', 'steel')[j], rot=(0, 0, 25 * j), ch=0.0, ink=False)
    k.rb(-0.35, 0.05, 0.25, 0.65, 0.0, 0.06, 'steelD', ch=0.01)
    k.polys([[(-0.3, 0.3, 0.05), (0.0, 0.3, 0.05), (0.0, 0.6, 0.05), (-0.3, 0.6, 0.05)]], 'ink', (0, 0, 1))
    # barrier posts and their chain
    posts = [(-1.9, -0.9), (1.95, -0.9)]
    for (px, py) in posts:
        k.lathe([(0.15, 0.0), (0.15, 0.04), (0.03, 0.06), (0.025, 1.0), (0.04, 1.04), (0.0, 1.05)], _bands('ink', 'hazY', (2, 3)), seg=8, x=px, y=py, z=0.0,
                ink=False)
    k.rope((-1.9, -0.9, 0.95), (1.95, -0.9, 0.95), 0.25, 0.014, 'hazY', n=10, seg=4)
    k.col(-1.7, -0.5, -0.6, 0.6, 0.0, 0.73)
    k.col(0.2, 0.9, -0.3, 0.3, 0.0, 1.05)
    k.col(-2.05, -1.75, -1.05, -0.75, 0.0, 1.05)
    k.col(1.8, 2.1, -1.05, -0.75, 0.0, 1.05)
    k.finish('GensetService', ao=ao)


def console(k, ao):
    """Console (4 x 2): the engine control console: a steel desk with a sloped mimic panel (the plant drawn in
    coloured lines, indicator lamps), three screens, keyboards, telephones, an alarm beacon, the chair"""
    k.begin()
    k.rb(-1.9, 1.9, -0.3, 0.6, 0.0, 0.78, 'steel', ch=0.03)
    k.rb(-1.95, 1.95, -0.4, 0.62, 0.78, 0.82, 'steelD', ch=0.01)
    k.prism([(0.1, 0.82), (0.62, 0.82), (0.62, 1.45), (0.45, 1.45)], -1.9, 1.9, 'steel')
    k.push(0.0, 0.275, 0, z=1.135)
    k.m.parent = k.m.parent @ __import__('mathutils').Matrix.Rotation(math.radians(-50.8), 4, 'X')
    k.rb(-1.85, 1.85, -0.012, 0.0, -0.3, 0.3, 'navyD', ch=0.0, ink=False)
    lines = [[(-1.7, -0.008, 0.1), (-0.4, -0.008, 0.1), (-0.4, -0.008, 0.115), (-1.7, -0.008, 0.115)],
             [(-0.4, -0.008, -0.15), (-0.385, -0.008, -0.15), (-0.385, -0.008, 0.115), (-0.4, -0.008, 0.115)],
             [(-0.4, -0.008, -0.15), (1.6, -0.008, -0.15), (1.6, -0.008, -0.135), (-0.4, -0.008, -0.135)],
             [(0.4, -0.008, 0.2), (1.6, -0.008, 0.2), (1.6, -0.008, 0.215), (0.4, -0.008, 0.215)]]
    k.polys(lines[:2], 'pipeY', (0, -1, 0))
    k.polys(lines[2:], 'pipeB', (0, -1, 0))
    for i in range(12):
        k.cylr(-1.6 + i * 0.28, -0.006, -0.22 + (i % 3) * 0.17, 0.022, 0.012, ('leaf', 'pipeR', 'fabY')[i % 3], seg=8, rot=(90, 0, 0), ink=False)
    k.pop()
    for x in (-1.2, 0.0, 1.2):
        k.rbr(x, 0.52, 1.75, 0.95, 0.06, 0.55, 'ink', rot=(-8, 0, 0), ch=0.01)
        k.rbr(x, 0.488, 1.75, 0.86, 0.01, 0.46, 'scrE', rot=(-8, 0, 0), ch=0.0, ink=False)
        k.rbr(x, 0.0, 0.83, 0.5, 0.18, 0.025, 'ink', ch=0.006)
    k.rb(1.55, 1.8, 0.0, 0.2, 0.82, 0.9, 'fabW', ch=0.02)
    k.lathe([(0.0, 0.0), (0.07, 0.0), (0.07, 0.04), (0.05, 0.16), (0.0, 0.18)], lambda i: 'steelD' if i < 2 else 'pipeR', seg=10, x=-1.75, y=0.5, z=1.45,
            ink=False)
    # the chair
    k.lathe([(0.3, 0.0), (0.32, 0.03), (0.04, 0.06), (0.04, 0.45)], 'steelD', seg=5, x=0.3, y=-0.85, z=0.0, ink=False)
    k.rb(0.08, 0.52, -1.08, -0.62, 0.45, 0.55, 'ink', ch=0.04)
    k.rbr(0.3, -1.1, 0.85, 0.42, 0.08, 0.55, 'ink', rot=(-10, 0, 0), ch=0.04)
    k.col(-1.95, 1.95, -0.4, 0.62, 0.0, 1.5)
    k.col(0.05, 0.55, -1.15, -0.6, 0.0, 1.1)
    k.finish('Console', ao=ao)


def pump(k, name, ao, kind):
    """Pump_A / _B (2 x 1, along X): a centrifugal pump and its motor on a bedplate: the volute casing with flanged
    suction and discharge, the coupling guard, the ribbed motor with its terminal box; B: a vertical pump with a
    strainer"""
    k.begin()
    k.rb(-0.95, 0.95, -0.4, 0.4, 0.0, 0.18, 'engGD', ch=0.02)
    if kind == 0:
        k.lathe([(0.0, 0.0), (0.28, 0.0), (0.3, 0.18), (0.28, 0.3), (0.0, 0.32)], 'pipeB', seg=14, x=-0.55, y=0.0, z=0.55, rot=(0, 90, 0))
        k.tube([(-0.55, 0.0, 0.85), (-0.55, 0.0, 1.3)], 0.1, 'pipeB', seg=10)
        k.cylr(-0.55, 0.0, 1.25, 0.16, 0.05, 'steel', seg=12, ch=0.006)
        k.tube([(-0.85, 0.0, 0.55), (-0.98, 0.0, 0.55)], 0.11, 'pipeB', seg=10)
        k.rb(-0.2, 0.05, -0.18, 0.18, 0.35, 0.75, 'hazY', ch=0.03)
        k.lathe([(0.25, 0.0), (0.28, 0.05), (0.28, 0.6), (0.24, 0.65), (0.0, 0.66)], 'engG', seg=16, x=0.1, y=0.0, z=0.55, rot=(0, 90, 0), rib=(16, 0.05))
        k.rb(0.3, 0.55, -0.2, 0.2, 0.8, 0.95, 'engGD', ch=0.02)
    else:
        k.lathe([(0.0, 0.0), (0.3, 0.0), (0.32, 0.2), (0.25, 0.45), (0.2, 0.5)], 'pipeB', seg=14, x=-0.4, y=0.0, z=0.18)
        k.lathe([(0.2, 0.0), (0.22, 0.3), (0.26, 0.35), (0.26, 1.0), (0.2, 1.05), (0.0, 1.06)], 'engG', seg=16, x=-0.4, y=0.0, z=0.68, rib=(16, 0.05))
        k.cylr(0.45, 0.0, 0.18, 0.2, 0.6, 'steel', seg=14, ch=0.02)
        k.cylr(0.45, 0.0, 0.78, 0.24, 0.06, 'steelD', seg=14, ch=0.01)
        k.tube([(-0.1, 0.0, 0.35), (0.25, 0.0, 0.35)], 0.09, 'pipeB', seg=10)
        wheel(k, 0.45, 0.0, 0.95, 0.12, 'pipeR', face='up')
    k.col(-0.95, 0.95, -0.4, 0.4, 0.0, 1.0)
    k.finish(name, ao=ao)


def purifier(k, ao):
    """Purifier (2 x 2): two fuel purifiers on a common frame: the bowl hoods with their swing-bolts, the motors under,
    the control box with its screen, pipes and valves"""
    k.begin()
    k.rb(-0.95, 0.95, -0.8, 0.8, 0.0, 0.25, 'engGD', ch=0.02)
    for x in (-0.45, 0.45):
        k.lathe([(0.32, 0.0), (0.34, 0.5), (0.3, 0.55), (0.32, 0.6), (0.34, 0.95), (0.25, 1.15), (0.1, 1.25), (0.0, 1.26)],
                lambda i: 'steel' if i >= 3 else 'engG', seg=16, x=x, y=-0.15, z=0.25)
        for j in range(6):
            a = j / 6 * 2 * math.pi
            k.cylr(x + math.cos(a) * 0.36, -0.15 + math.sin(a) * 0.36, 0.78, 0.025, 0.12, 'steelD', seg=6, ink=False)
        k.tube([(x, -0.15, 1.5), (x, 0.4, 1.5), (x, 0.55, 0.25)], 0.04, 'pipeY', seg=6)
    k.rb(-0.9, 0.9, 0.45, 0.75, 0.25, 1.65, 'steel', ch=0.02)
    k.rb(-0.3, 0.3, 0.44, 0.46, 1.2, 1.5, 'ink', ch=0.0, ink=False)
    k.rb(-0.26, 0.26, 0.435, 0.445, 1.23, 1.47, 'scrE', ch=0.0, ink=False)
    k.col(-0.95, 0.95, -0.8, 0.8, 0.0, 1.4)
    k.col(-0.9, 0.9, 0.45, 0.8, 0.0, 1.65)
    k.finish('Purifier', ao=ao)


def bench(k, ao):
    """Bench (4 x 1): the workshop bench: a steel-topped bench on drawer pedestals, a vice and a pedestal drill, a tool
    board on the back with the outlines of its tools, a grinder, a parts tray"""
    k.begin()
    k.rb(-1.9, 1.9, -0.4, 0.4, 0.86, 0.92, 'steelD', ch=0.01)
    for x0 in (-1.85, 1.15):
        k.rb(x0, x0 + 0.7, -0.38, 0.38, 0.0, 0.86, 'pipeB', ch=0.02)
        for i in range(4):
            k.rb(x0 + 0.05, x0 + 0.65, -0.39, -0.38, 0.06 + i * 0.2, 0.22 + i * 0.2, 'steel', ch=0.004, ink=False)
            k.rb(x0 + 0.27, x0 + 0.43, -0.41, -0.39, 0.17 + i * 0.2, 0.19 + i * 0.2, 'chrome', ch=0.004, ink=False)
    k.rb(-1.9, 1.9, 0.38, 0.42, 0.92, 2.0, 'steel', ch=0.01)
    rnd = random.Random(8)
    tools = []
    for i in range(10):
        x = -1.7 + i * 0.36
        k.rb(x - 0.06, x + 0.06, 0.36, 0.38, 1.3, 1.75, 'fabW', ch=0.0, ink=False)
        c = rnd.choice(('pipeR', 'steelD', 'hazY'))
        k.rb(x - 0.025, x + 0.025, 0.33, 0.36, 1.35, 1.7, c, ch=0.008, ink=False)
        k.rb(x - 0.05, x + 0.05, 0.33, 0.36, 1.62, 1.72, 'steel', ch=0.008, ink=False)
    k.rb(-0.6, -0.3, -0.25, 0.05, 0.92, 1.1, 'pipeB', ch=0.02)
    k.rb(-0.62, -0.28, -0.3, -0.24, 1.0, 1.15, 'steelD', ch=0.01)
    k.tube([(-0.45, -0.32, 1.12), (-0.45, -0.55, 1.12)], 0.015, 'chrome', seg=6, ink=False)
    k.lathe([(0.12, 0.0), (0.12, 0.04), (0.04, 0.06), (0.035, 0.7)], 'steelD', seg=10, x=0.7, y=0.1, z=0.92, ink=False)
    k.rb(0.55, 0.85, -0.15, 0.25, 1.5, 1.72, 'engG', ch=0.03)
    k.cylr(0.7, -0.05, 1.3, 0.012, 0.2, 'chrome', seg=6, ink=False)
    k.cylr(-1.2, 0.0, 0.92, 0.11, 0.18, 'engG', seg=12, rot=(0, 90, 0), ch=0.01)
    for s in (-1, 1):
        k.cylr(-1.2 + s * 0.2, 0.0, 1.03, 0.1, 0.03, 'steelD', seg=14, rot=(0, 90, 0), ink=False)
    k.text('WORKSHOP', 0.1, 0.0, 0.375, 1.85, 'ink', face='y-', font='display', maxw=1.0)
    k.col(-1.9, 1.9, -0.4, 0.42, 0.0, 0.95)
    k.finish('Bench', ao=ao)


def manifold(k, ao):
    """Manifold (4 x 1): a valve manifold at knee height: a header pipe on stands with eight branches, each with its
    gate valve and hand wheel, a label tag, colour bands"""
    k.begin()
    rod_x(k, -1.9, 1.9, 0.0, 0.55, 0.11, 'pipeY', seg=12)
    for x in (-1.9, 1.9):
        k.cylr(x, 0.0, 0.55, 0.12, 0.04, 'steel', seg=12, rot=(0, 90, 0), ink=False)
    for x in (-1.5, 0.0, 1.5):
        k.rb(x - 0.15, x + 0.15, -0.25, 0.25, 0.0, 0.05, 'steelD', ch=0.01)
        k.rb(x - 0.04, x + 0.04, -0.04, 0.04, 0.05, 0.44, 'steelD', ch=0.006)
    for i in range(5):
        x = -1.5 + i * 0.75
        k.tube([(x, 0.0, 0.55), (x, 0.0, 1.0)], 0.06, 'pipeY', seg=8)
        k.cylr(x, 0.0, 0.82, 0.09, 0.14, 'steelD', seg=8, ch=0.01)
        wheel(k, x, 0.0, 1.12, 0.12, 'pipeR' if i % 2 else 'leaf', face='up')
        k.cylr(x, 0.0, 0.96, 0.02, 0.16, 'chrome', seg=6, ink=False)
        k.rb(x - 0.05, x + 0.05, -0.08, -0.07, 0.62, 0.7, 'fabW', ch=0.0, ink=False)
    k.col(-1.95, 1.95, -0.25, 0.25, 0.0, 1.15)
    k.finish('Manifold', ao=ao)


def estair(k, ao):
    """EStair (2 x 8, rising toward +Y to the catwalk at 4.5 m over 7.2 m): a steel stair: grating treads on channel
    stringers, yellow handrails on both sides"""
    k.begin()
    n = 20
    X.stairs(k, -0.85, 0.85, -4.0, 3.2, 4.5, n, 'grate', 'hazY', nose=None, open_risers=True)
    k.rb(-0.85, 0.85, 3.2, 4.0, 4.38, 4.5, 'grate', ch=0.01)
    k.wcol(-0.85, 0.85, 3.2, 4.0, 0.0, 4.5)
    for s in (-1, 1):
        x = s * 0.9
        k.tube([(x, -4.0, 1.0), (x, 3.2, 5.5), (x, 4.0, 5.5)], 0.025, 'hazY', seg=6)
        k.tube([(x, -4.0, 0.5), (x, 3.2, 5.0), (x, 4.0, 5.0)], 0.018, 'hazY', seg=6, ink=False)
        for i in range(0, n + 1, 5):
            y = -4.0 + i * 7.2 / n
            z = i * 4.5 / n
            k.cylr(x, y, z, 0.022, 1.0, 'hazY', seg=6, ink=False)
        k.col(x - 0.06, x + 0.06, -4.0, -1.6, 0.0, 1.0)
    k.finish('EStair', ao=ao)


def catwalk_rail(k, ao):
    """the catwalk's rail: yellow steel stanchions, a top rail and a knee rail, a toe board"""
    def run(y0, y1):
        k.push(0, 0, 90)
        for z, r in ((1.0, 0.025), (0.5, 0.018)):
            rod_x(k, y0, y1, 0.0, z, r, 'hazY', seg=6)
        k.rb(y0 + 0.003, y1 - 0.003, -0.02, 0.0, 0.0, 0.12, 'hazY', ch=0.0, ink=False)
        k.pop()
    k.begin()
    run(-0.5, 0.5)
    k.col(-0.05, 0.05, -0.5, 0.5, 0.0, 1.05)
    k.finish('CRailFull', ao=ao)
    k.begin()
    run(-0.5, -0.05)
    k.col(-0.05, 0.05, -0.5, 0.0, 0.0, 1.05)
    k.finish('CRailHalf', ao=ao)
    k.begin()
    k.lathe([(0.04, 0.0), (0.03, 0.02), (0.025, 1.0), (0.03, 1.03), (0.0, 1.04)], 'hazY', seg=8)
    k.rb(-0.05, 0.05, -0.05, 0.05, 0.0, 0.012, 'steelD', ch=0.003, ink=False)
    k.finish('CRailPost', ao=ao)


def plates(k, ao):
    """Plates (4 x 4, floor layer): chequer floor plates: four 2 x 2 m plates with their raised diamond tread, the
    countersunk bolts, a drain grating in one, oil and wear"""
    k.begin()
    rnd = random.Random(14)
    for (cx, cy) in ((-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0), (1.0, 1.0)):
        k.polys([[(cx - 0.99, cy - 0.99, 0.008), (cx + 0.99, cy - 0.99, 0.008), (cx + 0.99, cy + 0.99, 0.008), (cx - 0.99, cy + 0.99, 0.008)]],
                'steel' if (cx + cy) else 'grate', (0, 0, 1))
        d = []
        for i in range(6):
            for j in range(6):
                x = cx - 0.83 + i * 0.32 + (0.16 if j % 2 else 0.0)
                y = cy - 0.83 + j * 0.32
                if x > cx + 0.92:
                    continue
                d.append([(x - 0.07, y, 0.012), (x, y - 0.016, 0.012), (x + 0.07, y, 0.012), (x, y + 0.016, 0.012)])
        k.polys(d, 'steelD', (0, 0, 1))
    k.polys([[(-0.5, 0.6, 0.014), (0.0, 0.5, 0.014), (0.35, 0.8, 0.014), (-0.1, 1.2, 0.014), (-0.6, 1.0, 0.014)]], 'ink', (0, 0, 1))
    k.polys([[(0.6, -1.6, 0.014), (1.6, -1.6, 0.014), (1.6, -0.6, 0.014), (0.6, -0.6, 0.014)]], 'ink', (0, 0, 1))
    for i in range(6):
        y = -1.55 + i * 0.17
        k.polys([[(0.65, y, 0.016), (1.55, y, 0.016), (1.55, y + 0.06, 0.016), (0.65, y + 0.06, 0.016)]], 'grate', (0, 0, 1))
    k.finish('Plates', ao=ao)


def work_lamp(k, ao):
    """WorkLamp (deckhead layer, hung from 12 m): a twin-tube work light in a steel housing with a wire guard, on two
    chains, its cable to a junction box"""
    k.begin()
    z = -2.6
    k.rb(-0.65, 0.65, -0.14, 0.14, z, z + 0.12, 'steel', ch=0.02)
    k.rb(-0.6, 0.6, -0.1, 0.1, z - 0.01, z + 0.005, 'lampE', ch=0.0, ink=False)
    for i in range(7):
        x = -0.6 + i * 0.2
        k.tube([(x, -0.12, z + 0.01), (x, -0.12, z - 0.05), (x, 0.12, z - 0.05), (x, 0.12, z + 0.01)], 0.006, 'steelD', seg=3, ink=False)
    for x in (-0.5, 0.5):
        k.tube([(x, 0.0, -0.02), (x, 0.0, z + 0.12)], 0.008, 'steelD', seg=3, ink=False)
        X.ring(k, x, 0.0, z + 0.14, 0.03, 0.006, 'steelD', seg=6, tseg=3, rot=(90, 0, 0))
    k.rb(-0.15, 0.15, -0.12, 0.12, -0.18, -0.01, 'steelD', ch=0.02)
    k.rope((0.6, 0.0, z + 0.08), (0.15, 0.0, -0.1), -0.3, 0.008, 'ink', n=6, seg=3)
    k.finish('WorkLamp', ao=ao)


def ducts(k, ao):
    """Ducts (2 x 8 along Y, deckhead layer): a rectangular ventilation duct with its flanged joints and hangers, two
    pipes beside it on trapeze hangers"""
    k.begin()
    k.rb(-0.55, 0.15, -4.0, 4.0, -1.5, -0.9, 'chrome', ch=0.02)
    for i in range(5):
        y = -4.0 + i * 2.0
        k.rb(-0.58, 0.18, y - 0.03, y + 0.03, -1.53, -0.87, 'steel', ch=0.006, ink=False)
        for x in (-0.6, 0.85):
            k.tube([(x, y, -0.02), (x, y, -1.6 if x < 0 else -1.0)], 0.012, 'steelD', seg=4, ink=False)
        k.rb(-0.62, 0.9, y - 0.03, y + 0.03, -1.6, -1.55, 'steelD', ch=0.005, ink=False)
        k.rb(0.3, 0.9, y - 0.03, y + 0.03, -1.05, -1.0, 'steelD', ch=0.005, ink=False)
    for (x, r, c) in ((0.45, 0.08, 'pipeB'), (0.72, 0.06, 'pipeR')):
        k.lathe([(r, 0.0), (r, 8.0)], c, seg=10, x=x, y=-4.0, z=-0.92, rot=(-90, 0, 0), caps=False, ink=False)
    k.finish('Ducts', ao=ao)


def deckhead(k, ao):
    """Deckhead (2 x 2, laid at 11.9 m over the engine room): the painted steel deckhead under the 12 m ceiling: the
    plating, a deep deck beam along X with its flange, a stiffener along Y, a cable run clipped to the beam"""
    k.begin()
    k.polys([[(-1.0, -1.0, 0.08), (1.0, -1.0, 0.08), (1.0, 1.0, 0.08), (-1.0, 1.0, 0.08)]], 'grate', (0, 0, -1))
    k.rb(-0.999, 0.999, -0.04, 0.04, -0.34, 0.075, 'steelD', ch=0.0, ink=False)
    k.rb(-0.999, 0.999, -0.13, 0.13, -0.38, -0.34, 'steelD', ch=0.0, ink=False)
    k.rb(-0.03, 0.03, -0.999, -0.045, -0.06, 0.075, 'steel', ch=0.0, ink=False)
    k.rb(-0.03, 0.03, 0.045, 0.999, -0.06, 0.075, 'steel', ch=0.0, ink=False)
    for x in (-0.6, 0.0, 0.6):
        k.rb(x - 0.02, x + 0.02, 0.04, 0.12, -0.3, -0.22, 'steel', ch=0.0, ink=False)
    k.rb(-0.999, 0.999, 0.05, 0.11, -0.29, -0.23, 'rubber', ch=0.0, ink=False)
    k.finish('Deckhead', ao=ao)


def rosette(k, ao):
    """Rosette (4 x 4, floor layer): a marble inlay set in the atrium's floor: a dark marble square on the diagonal, a
    brass ring, an eight-point star in navy and gold (lit and shaded halves), a border of dark marble"""
    from nm6869_kit import inlay_star, disc_ring
    k.begin()
    z = 0.01
    k.polys([[(-1.85, -1.85, z), (1.85, -1.85, z), (1.85, 1.85, z), (-1.85, 1.85, z)]], 'marbleD', (0, 0, 1))
    k.polys([[(0.0, -1.7, z + 0.004), (1.7, 0.0, z + 0.004), (0.0, 1.7, z + 0.004), (-1.7, 0.0, z + 0.004)]], 'marble', (0, 0, 1))
    disc_ring(k, 1.05, 1.15, z + 0.008, 'gold', n=24)
    inlay_star(k, 8, lambda i: 1.0 if i % 2 == 0 else 0.62, 0.24, z + 0.008, lambda i: 'navy' if i % 2 == 0 else 'gold',
               lambda i: 'navyD' if i % 2 == 0 else 'brassD')
    for (x, y) in ((-1.55, -1.55), (1.55, -1.55), (-1.55, 1.55), (1.55, 1.55)):
        k.polys([[(x - 0.12, y, z + 0.004), (x, y - 0.12, z + 0.004), (x + 0.12, y, z + 0.004), (x, y + 0.12, z + 0.004)]], 'gold', (0, 0, 1))
    k.finish('Rosette', ao=ao)


def build(k, ao):
    deckhead(k, ao)
    rosette(k, ao)
    chandelier(k, ao)
    lift_shaft(k, ao)
    grand_stair(k, ao)
    gallery_rail(k, ao)
    gallery_column(k, ao)
    sofas(k, 'Sofas_A', ao, 0)
    piano(k, ao)
    cafe_bar(k, ao)
    info_desk(k, ao)
    ship_model(k, ao)
    medallion(k, ao)
    rug(k, ao)
    genset(k, 'Genset', ao, False)
    genset_service(k, ao)
    console(k, ao)
    pump(k, 'Pump_A', ao, 0)
    pump(k, 'Pump_B', ao, 1)
    purifier(k, ao)
    bench(k, ao)
    manifold(k, ao)
    estair(k, ao)
    catwalk_rail(k, ao)
    plates(k, ao)
    work_lamp(k, ao)
    ducts(k, ao)
