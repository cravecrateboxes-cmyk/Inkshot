"""kit-cruiseship: the lido deck. Landmark_Funnel (10 x 10: the deckhouse with its doors, portholes and vents, the
stair along its south face up to the sun terrace on its roof (3.2 m, walkable, railed), the flared funnel on the
terrace swept aft, coral-banded under a navy cap with the line's gold star, exhaust pipes, louvres, the whistle and a
ladder), Pool (8 x 14: a raised overflow pool brim-full, mosaic band, chrome ladders, the gutter grating, depth
marks), HotTub (3 x 3), PoolBar (6 x 3), Loungers_A / B / C (3 x 2: two loungers and a side table, towels, a hat, a
book, a drink), Parasol (2 x 2), Planter (2 x 2: a palm in a teak planter) and Planter_B (bougainvillea),
TowelStation (2 x 1), JacketBox (2 x 1), Cowls (2 x 2: two ship's cowl ventilators), PingPong (3 x 2); on the floor
layer PoolDeck (4 x 4 tiles), Compass (6 x 6 inlay)."""
import math
import random

import nm_kit as N
import nm58_kit as X
import nm66_kit as M
import upgrade_shapes_d as UD
from nm_kit import EMB
from cs_ship import lifebuoy, porthole, deck_lamp, sign_plate, rod_x


# ================================================================ the funnel (landmark)
def _oval(rx, ry, n=16, dy=0.0, tail=0.0):
    """an oval ring of points, its aft end (-Y) drawn out by `tail` (the funnel's teardrop plan)"""
    out = []
    for i in range(n):
        a = i / n * 2 * math.pi
        x, y = math.cos(a) * rx, math.sin(a) * ry
        if y < 0:
            y *= 1.0 + tail * (-math.sin(a)) ** 2
        out.append((x, y + dy))
    return out


def funnel(k, ao):
    k.begin()
    rnd = random.Random(4)
    HB = 3.2                       # the deckhouse roof (the sun terrace)
    Y0, Y1 = -3.8, 5.0             # the deckhouse; the stair runs along its south face (y -5 .. -3.8)
    # ---- the deckhouse: plated walls on a darker plinth, a fascia band, its roof deck
    k.rb(-5.0, 5.0, Y0, Y1, 0.0, HB - 0.2, 'hullW', ch=0.04)
    k.rb(-5.03, 5.03, Y0 - 0.03, Y1 + 0.03, 0.0, 0.2, 'hullWD', ch=0.01, ink=False)
    k.rb(-5.08, 5.08, Y0 - 0.08, Y1 + 0.08, HB - 0.22, HB, 'hullWD', ch=0.02)
    k.rb(-4.95, 4.95, Y0 + 0.05, Y1 - 0.05, HB, HB + 0.012, 'teak', ch=0.0, ink=False)
    pl = []
    for i in range(int((Y1 - Y0 - 0.1) / 0.3)):
        y = Y0 + 0.05 + i * 0.3
        pl.append([(-4.95, y + 0.01, HB + 0.016), (4.95, y + 0.01, HB + 0.016), (4.95, y + 0.022, HB + 0.016), (-4.95, y + 0.022, HB + 0.016)])
    k.polys(pl, 'caulk', (0, 0, 1))
    # its faces: portholes and doors west / east, louvred vents north, a door and a lamp under the stair on the south
    for sx in (-1, 1):
        k.push(sx * 5.0, 0.0, 90 if sx > 0 else -90)
        for i, yy in enumerate((-2.6, 2.6)):
            xx = yy * (1 if sx > 0 else -1)
            porthole(k, xx, 1.9, -0.0, 0.2, 'chrome', 'glassD')
        k.rb(-0.55, 0.55, -0.06, 0.0, 0.05, 2.25, 'hullWD', ch=0.02)
        k.rb(-0.45, 0.45, -0.075, -0.05, 0.1, 2.15, 'steel', ch=0.01)
        N.handle(k, 0.32, 1.05, -0.075, 0.18, 'chrome', vertical=True)
        for z in (0.4, 1.8):
            k.rbr(-0.5, -0.09, z, 0.08, 0.05, 0.18, 'steelD', ch=0.01, ink=False)
        k.pop()
    k.push(0.0, Y1, 180)
    for i in range(4):
        x = -3.6 + i * 2.4
        k.rb(x - 0.8, x + 0.8, -0.06, 0.0, 0.6, 2.4, 'steelD', ch=0.02)
        for j in range(6):
            z = 0.8 + j * 0.27
            k.rbr(x, -0.09, z, 1.5, 0.02, 0.09, 'steel', rot=(30, 0, 0), ch=0.0, ink=False)
    k.pop()
    k.rb(2.8, 3.8, Y0 - 0.06, Y0, 0.05, 2.25, 'hullWD', ch=0.02)
    k.rb(2.9, 3.7, Y0 - 0.075, Y0 - 0.05, 0.1, 2.15, 'steel', ch=0.01)
    N.handle(k, 3.55, 1.05, Y0 - 0.075, 0.18, 'chrome', vertical=True)
    deck_lamp(k, 4.4, Y0, 2.4)
    # ---- the stair along the south face: 13 rises of 0.246 m from x -4.8 up to x 0.6, the landing beyond
    n = 13
    M.stairs_x(k, -5.0, Y0, -4.8, 0.6, HB, n, 'teak', riser='hullW', nose='brass')
    k.rb(0.6, 2.4, -5.0, Y0, HB - 0.2, HB, 'hullW', ch=0.02)
    k.rb(0.62, 2.38, -4.98, Y0 - 0.02, HB, HB + 0.02, 'teak', ch=0.0, ink=False)
    k.wcol(0.6, 2.4, -5.0, Y0, 0.0, HB)
    # its stringer and the handrail on the outer side
    k.prism([(-5.05, 0.0), (-4.95, 0.0), (-4.95, HB + 0.03), (-5.05, HB + 0.03)], 0.6, 2.4, 'hullWD', ink=False)
    rise = HB / n
    run = 5.4 / n
    for i in range(0, n + 1, 3):
        x = -4.8 + run * i
        z = rise * i
        k.cylr(x, -4.95, z, 0.02, 1.0, 'hullW', seg=6)
    k.tube([(-4.8, -4.95, 1.0), (0.6, -4.95, HB + 1.0), (2.4, -4.95, HB + 1.0)], 0.03, 'teak', seg=8)
    k.tube([(-4.8, -4.95, 0.55), (0.6, -4.95, HB + 0.55), (2.4, -4.95, HB + 0.55)], 0.014, 'chrome', seg=6, ink=False)
    for x in (1.5, 2.4):
        k.cylr(x, -4.95, HB, 0.02, 1.0, 'hullW', seg=6)
    # ---- the terrace rail round the roof (open over the landing)
    rail_pts = [(2.4, Y0 + 0.08), (4.92, Y0 + 0.08), (4.92, Y1 - 0.08), (-4.92, Y1 - 0.08), (-4.92, Y0 + 0.08), (0.6, Y0 + 0.08)]
    X.railing(k, rail_pts[:4], 1.05, 'hullW', 'teak', every=2.2, r=0.022, z0=HB, foot=False)
    X.railing(k, rail_pts[3:], 1.05, 'hullW', 'teak', every=2.2, r=0.022, z0=HB, foot=False)
    # ---- the funnel: an oval teardrop casing swept aft (-Y), flared at the top under a navy cap
    zs = [HB, HB + 1.0, 8.0, 11.5, 13.2, 14.4, 15.6, 16.4, 16.6]
    rings = []
    for i, z in enumerate(zs):
        t = (z - HB) / (zs[-1] - HB)
        fl = 1.0 + 0.18 * max(0.0, (t - 0.72) / 0.28) ** 1.5
        rings.append((z, _oval(2.1 * fl, 1.35 * fl, n=18, dy=1.2 - 1.1 * t ** 1.4, tail=0.55)))
    rings.append((16.62, _oval(1.6, 1.0, n=18, dy=1.2 - 1.1, tail=0.4)))

    def fcol(zm):
        if zm > 16.55:
            return 'ink'
        if zm > 15.5:
            return 'navy'
        if 13.2 < zm < 14.4:
            return 'coral'
        if 12.9 < zm < 13.2 or 14.4 < zm < 14.7:
            return 'gold'
        return 'hullW'
    N.loft_rings(k, rings, fcol, ink=True, cap_top=True)
    # bands proud of the casing: the gold pinstripes (thin lathes following the oval)
    # the exhaust pipes poking from the top, black with heat-blued lips
    for (x, y, r, h) in ((-0.55, 0.0, 0.32, 1.6), (0.55, 0.0, 0.32, 1.6), (0.0, 0.75, 0.22, 1.1)):
        k.lathe([(r, 0.0), (r, h), (r * 1.12, h + 0.05), (r * 0.95, h + 0.08), (r * 0.9, h - 0.1)], lambda i: 'ink' if i < 2 else 'steelD', seg=12,
                x=x, y=y + 0.1 - 1.1 + 1.2, z=16.4, caps=False)
    # the line's star on both sides, drawn in layers on a round plaque in the coral band
    for sx in (-1, 1):
        k.push(sx * 2.32, 0.4, 90 if sx > 0 else -90, z=14.0)
        k.cylr(0.0, 0.03, 0.0, 0.62, 0.08, 'navy', seg=20, rot=(90, 0, 0), ch=0.01)
        X.ring(k, 0.0, -0.06, 0.0, 0.55, 0.035, 'gold', seg=20, tseg=4, rot=(90, 0, 0))
        st = [(math.cos(math.pi / 2 + i * math.pi / 5) * (0.42 if i % 2 == 0 else 0.17), math.sin(math.pi / 2 + i * math.pi / 5) * (0.42 if i % 2 == 0 else 0.17))
              for i in range(10)]
        N.drawing(k, [{'pts': st, 'c': 'gold', 'hi': 'fabY', 'sh': 'brassD'}], -0.055)
        k.pop()
        # louvre grilles low on the casing's sides
        k.push(sx * 2.1, 1.6, 90 if sx > 0 else -90, z=HB + 1.6)
        k.rb(-0.9, 0.9, -0.05, 0.12, -0.9, 0.9, 'steelD', ch=0.02)
        for j in range(6):
            k.rbr(0.0, -0.07, -0.72 + j * 0.29, 1.7, 0.02, 0.14, 'hullWD', rot=(35, 0, 0), ch=0.0, ink=False)
        k.pop()
    # the whistle on its bracket, a ladder up the forward face, a lamp
    k.tube([(1.2, 2.3, 12.0), (1.5, 2.9, 12.3)], 0.06, 'hullWD', seg=6)
    k.lathe([(0.0, 0.0), (0.09, 0.0), (0.1, 0.5), (0.18, 0.8), (0.22, 0.95), (0.0, 0.96)], 'brass', seg=12, x=1.5, y=2.9, z=12.3)
    for xx in (-0.22, 0.22):
        k.tube([(xx, 2.5, HB + 0.2), (xx, 2.42, 15.4)], 0.02, 'steel', seg=5)
    for i in range(1, 40):
        z = HB + 0.2 + i * 0.3
        if z > 15.3:
            break
        k.tube([(-0.22, 2.5 - (z - HB) * 0.007, z), (0.22, 2.5 - (z - HB) * 0.007, z)], 0.012, 'steel', seg=4, ink=False)
    # ---- collision: the deckhouse (walkable roof), the funnel, the terrace rails, the stair flank
    k.wcol(-5.0, 5.0, Y0, Y1, 0.0, HB)
    k.col(-2.2, 2.2, -1.2, 2.6, HB, 16.6)
    k.col(-1.6, 1.6, -2.4, -1.2, HB, 16.0)
    k.col(2.4, 5.0, Y0, Y0 + 0.16, HB, HB + 1.1)
    k.col(4.84, 5.0, Y0, Y1, HB, HB + 1.1)
    k.col(-5.0, 5.0, Y1 - 0.16, Y1, HB, HB + 1.1)
    k.col(-5.0, -4.84, Y0, Y1, HB, HB + 1.1)
    k.col(-5.0, 0.6, Y0, Y0 + 0.16, HB, HB + 1.1)
    k.col(-4.8, 2.4, -5.0, -4.9, 0.0, HB + 1.0)
    k.finish('Landmark_Funnel', ao=ao)


# ================================================================ the pool
def pool(k, ao):
    """Pool (8 x 14, along Y): a raised overflow pool brim-full: tiled walls 0.55 m high with a teak cap, the water
    5 cm under the brim over a mosaic band, the gutter grating round it, chrome ladders, a depth mark, a float"""
    k.begin()
    W, L, H = 3.9, 6.9, 0.55
    k.rb(-W, W, -L, L, 0.0, H - 0.06, 'tileP', ch=0.03)
    k.rb(-W - 0.04, W + 0.04, -L - 0.04, L + 0.04, H - 0.06, H, 'teak', ch=0.015)
    k.rb(-W - 0.02, W + 0.02, -L - 0.02, L + 0.02, 0.0, 0.08, 'tileB', ch=0.0, ink=False)
    # the basin: the water and the inside of the coping (a ring of slabs so the water sits in a tub)
    wi, li = W - 0.3, L - 0.3
    k.polys([[(-wi, -li, H - 0.05), (wi, -li, H - 0.05), (wi, li, H - 0.05), (-wi, li, H - 0.05)]], 'pool', (0, 0, 1))
    for (a, b, c_, d) in ((-W + 0.02, -wi, -L + 0.02, L - 0.02), (wi, W - 0.02, -L + 0.02, L - 0.02), (-wi, wi, -L + 0.02, -li), (-wi, wi, li, L - 0.02)):
        k.rb(a, b, c_, d, H - 0.07, H + 0.005, 'tileW', ch=0.0, ink=False)
    # a ring of dark-blue mosaic just over the water's line, inside the coping
    for (a, b, c_, d) in ((-wi - 0.004, -wi + 0.012, -li, li), (wi - 0.012, wi + 0.004, -li, li), (-wi, wi, -li - 0.004, -li + 0.012), (-wi, wi, li - 0.012, li + 0.004)):
        k.rb(a, b, c_, d, H - 0.052, H - 0.02, 'tileB', ch=0.0, ink=False)
    # lane-like mosaic dolphins under the water (drawn shapes on the pool floor would not show: the water is opaque)
    # the overflow gutter grating round the foot
    for (a, b, c_, d) in ((-W - 0.32, -W - 0.04, -L - 0.32, L + 0.32), (W + 0.04, W + 0.32, -L - 0.32, L + 0.32), (-W - 0.04, W + 0.04, -L - 0.32, -L - 0.04),
                          (-W - 0.04, W + 0.04, L + 0.04, L + 0.32)):
        k.rb(a, b, c_, d, 0.0, 0.016, 'grate', ch=0.0, ink=False)
    sl = []
    for i in range(int(2 * L / 0.25)):
        y = -L - 0.3 + i * 0.25
        for xx in (-W - 0.18, W + 0.18):
            sl.append([(xx - 0.12, y, 0.02), (xx + 0.12, y, 0.02), (xx + 0.12, y + 0.035, 0.02), (xx - 0.12, y + 0.035, 0.02)])
    k.polys(sl, 'steelD', (0, 0, 1))
    # chrome ladders over the coping (two), the depth marks on the coping's face
    for (x, y, rot) in ((-W + 0.6, -L, 0), (W - 0.6, L, 180)):
        k.push(x, y, rot)
        for sx in (-0.22, 0.22):
            k.tube([(sx, -0.25, 0.0), (sx, -0.25, H + 0.4), (sx, 0.05, H + 0.75), (sx, 0.45, H + 0.55), (sx, 0.45, H - 0.05)], 0.022, 'chrome', seg=8)
        for z in (0.18, 0.38):
            k.rb(-0.22, 0.22, -0.32, -0.18, z, z + 0.03, 'chrome', ch=0.008, ink=False)
        k.pop()
    for (x, y, f) in ((0.0, -L, 'y-'), (0.0, L, 'y+')):
        k.text('1.4 M', 0.16, x, y - 0.006 if f == 'y-' else y + 0.006, 0.2, 'navy', face=f, font='display')
        k.text('NO DIVING', 0.09, x + (1.6 if f == 'y-' else -1.6), y - 0.006 if f == 'y-' else y + 0.006, 0.22, 'coralD', face=f, font='cond')
    # a ring float and a beach ball on the water
    X.ring(k, 1.2, 2.0, H - 0.04, 0.32, 0.09, 'fabS', seg=14, tseg=6)
    k.lathe([(0.0, 0.0), (0.12, 0.03), (0.17, 0.12), (0.12, 0.22), (0.0, 0.25)], lambda i: 'fabY' if i % 2 else 'fabB', seg=8, x=-1.5, y=-3.0, z=H - 0.08,
            ink=False)
    k.col(-W - 0.04, W + 0.04, -L - 0.04, L + 0.04, 0.0, H)
    k.finish('Pool', ao=ao)


def hot_tub(k, ao):
    """HotTub (3 x 3): a round whirlpool tub clad in teak staves, a tiled rim, its water near the brim, two steps and a
    chrome grab rail, a stack of towels on the step"""
    k.begin()
    R, H = 1.3, 0.75
    k.lathe([(R - 0.02, 0.0), (R, 0.06), (R, H - 0.08), (R - 0.03, H - 0.06)], lambda i: 'teak', seg=20, rib=(20, 0.02))
    k.lathe([(R + 0.04, H - 0.08), (R + 0.05, H - 0.02), (R - 0.2, H), (R - 0.22, H - 0.04)], 'tileW', seg=20)
    k.cylr(0.0, 0.0, H - 0.07, R - 0.21, 0.02, 'pool', seg=20, ink=False)
    for i in range(6):          # the jets' chrome rings
        a = i / 6 * 2 * math.pi
        X.ring(k, math.cos(a) * (R - 0.32), math.sin(a) * (R - 0.32), H - 0.045, 0.05, 0.01, 'chrome', seg=8, tseg=3)
    for i, z in enumerate((0.25, 0.5)):
        k.rb(-0.45, 0.45, -R - 0.42 + i * 0.2, -R + 0.05, 0.0, z, 'teakD', ch=0.02)
    for sx in (-0.35, 0.35):
        k.tube([(sx, -R - 0.3, 0.25), (sx, -R - 0.3, 1.2), (sx, -R + 0.15, 1.35), (sx, -R + 0.25, H)], 0.02, 'chrome', seg=8)
    for i in range(3):
        k.rb(0.12, 0.42, -R - 0.36, -R - 0.08, 0.25 + i * 0.07, 0.31 + i * 0.07, ('fabW', 'fabB', 'fabW')[i], ch=0.02, ink=False)
    k.col(-R, R, -R * 0.42, R * 0.42, 0.0, H)
    k.col(-R * 0.42, R * 0.42, -R, R, 0.0, H)
    k.col(-R * 0.82, R * 0.82, -R * 0.82, R * 0.82, 0.0, H)
    k.col(-0.45, 0.45, -R - 0.42, -R, 0.0, 0.5)
    k.finish('HotTub', ao=ao)


# ================================================================ the pool bar
def pool_bar(k, ao):
    """PoolBar (6 x 3): the Splash Bar: a curved counter faced with a wave mosaic, its teak top and brass foot rail,
    stools, the back bar with bottles and the taps, the tensioned sail shade on four masts, its sign"""
    k.begin()
    rnd = random.Random(9)
    # the counter: a lofted curve (front toward -Y)
    pts = []
    for i in range(6):
        t = i / 5
        x = -2.6 + 5.2 * t
        y = -0.35 - 0.35 * math.sin(math.pi * t)
        pts.append((x, y))
    front = [(x, y) for (x, y) in pts]
    back = [(x, y + 0.6) for (x, y) in reversed(pts)]
    k.plate(front + back, 0.0, 1.05, 'tileB')
    k.plate([(x, y - 0.05) for (x, y) in front] + [(x, y + 0.04) for (x, y) in back], 1.05, 1.12, 'teak')
    for i in range(5):             # the wave mosaic: white crests on the blue
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        mx, my = (ax + bx) / 2, (ay + by) / 2
        ang = math.degrees(math.atan2(by - ay, bx - ax))
        k.push(mx, my, ang)
        hw = math.hypot(bx - ax, by - ay) / 2 - 0.02
        wave = [(-hw + 2 * hw * j / 6, 0.45 + 0.08 * math.sin(j * 1.4 + i)) for j in range(7)]
        N.slab_poly(k, wave + [(hw, 0.38), (-hw, 0.38)], -0.004, 'fabW', t=0.006)
        N.slab_poly(k, [(x, z - 0.25) for (x, z) in wave] + [(hw, 0.13), (-hw, 0.13)], -0.004, 'tileW', t=0.006)
        k.pop()
    k.tube([(x, y - 0.25, 0.22) for (x, y) in pts], 0.025, 'brass', seg=8, ink=False)
    # stools
    for i, x in enumerate((-2.0, -0.8, 0.5, 1.8)):
        y = -0.35 - 0.35 * math.sin(math.pi * (x + 2.6) / 5.2) - 0.55
        k.lathe([(0.2, 0.0), (0.2, 0.02), (0.04, 0.05), (0.03, 0.7), (0.06, 0.72)], 'chrome', seg=10, x=x, y=y, z=0.0, ink=False)
        k.lathe([(0.0, 0.0), (0.2, 0.0), (0.21, 0.05), (0.18, 0.1), (0.0, 0.11)], 'fabB' if i % 2 else 'fabS', seg=12, x=x, y=y, z=0.72)
    # the back bar: shelves, bottles, the taps and a blender, a fruit bowl on the counter
    k.rb(-2.5, 2.5, 1.0, 1.4, 0.0, 0.95, 'teakD', ch=0.02)
    k.rb(-2.5, 2.5, 1.25, 1.4, 0.95, 1.9, 'teak', ch=0.015)
    for z in (1.2, 1.55):
        k.rb(-2.4, 2.4, 1.05, 1.27, z, z + 0.03, 'glass', ch=0.004, ink=False)
        for i in range(3):
            x = -1.6 + i * 1.6 + rnd.uniform(-0.1, 0.1)
            c = rnd.choice(('leafD', 'fabY', 'coralD', 'glass', 'teakL'))
            h = rnd.uniform(0.2, 0.3)
            k.lathe([(0.0, 0.0), (0.04, 0.0), (0.042, h * 0.62), (0.015, h * 0.82), (0.013, h), (0.0, h)], c, seg=6, x=x, y=1.16, z=z + 0.03, ink=False)
    for x in (-0.6, -0.3):
        k.lathe([(0.03, 0.0), (0.03, 0.3), (0.06, 0.32), (0.06, 0.36), (0.0, 0.36)], 'chrome', seg=8, x=x, y=0.0, z=1.12, ink=False)
    k.lathe([(0.06, 0.0), (0.07, 0.12), (0.05, 0.14), (0.07, 0.36), (0.075, 0.38), (0.0, 0.4)], lambda i: 'ink' if i < 2 else 'glass', seg=8, x=0.6, y=0.0,
            z=1.12, ink=False)
    k.lathe([(0.0, 0.0), (0.16, 0.0), (0.2, 0.08), (0.18, 0.1)], 'fabW', seg=12, x=1.6, y=-0.2, z=1.12, ink=False)
    for i in range(5):
        a = i / 5 * 2 * math.pi
        k.sph(1.6 + math.cos(a) * 0.08, -0.2 + math.sin(a) * 0.08, 1.22, 0.06, ('fabY', 'leaf', 'coral', 'fabS', 'fabY')[i], seg=(6, 4), ink=False)
    # the sail shade: four masts and a tensioned triangle pair
    masts = [(-2.9, -1.4), (2.9, -1.4), (-2.9, 1.45), (2.9, 1.45)]
    for (x, y) in masts:
        k.cylr(x, y, 0.0, 0.18, 0.05, 'steelD', seg=8)
        k.lathe([(0.05, 0.0), (0.045, 2.9), (0.035, 3.1), (0.05, 3.15), (0.0, 3.2)], 'chrome', seg=8, x=x, y=y, z=0.05)
    sail = [(-2.85, -1.38, 2.75), (2.85, -1.38, 3.05), (2.85, 1.42, 2.75), (-2.85, 1.42, 3.05)]
    k.polys([[sail[0], sail[1], (0.0, 0.0, 2.75)], [sail[1], sail[2], (0.0, 0.0, 2.75)]], 'fabW', (0, 0, -1))
    k.polys([[sail[2], sail[3], (0.0, 0.0, 2.75)], [sail[3], sail[0], (0.0, 0.0, 2.75)]], 'fabS', (0, 0, -1))
    k.polys([[sail[0], sail[1], (0.0, 0.0, 2.76)], [sail[1], sail[2], (0.0, 0.0, 2.76)]], 'fabW', (0, 0, 1))
    k.polys([[sail[2], sail[3], (0.0, 0.0, 2.76)], [sail[3], sail[0], (0.0, 0.0, 2.76)]], 'fabS', (0, 0, 1))
    # the sign on the back bar
    N.sign_board(k, -1.4, 1.4, 1.95, 2.45, 1.24, 'fabW', 'coral', 'SPLASH BAR', 'navy', face=-1, d=0.02, screws='brass', font='display', shadow=None)
    N.drawing(k, [{'pts': N.circle(-1.15, 2.2, 0.15, n=12), 'c': 'fabY', 'hi': 'fabW'},
                  {'pts': [(1.0, 2.05), (1.3, 2.05), (1.2, 2.32), (1.1, 2.32)], 'c': 'pool', 'sh': 'tileB'}], 1.215)
    k.col(-2.6, 2.6, -0.75, 0.3, 0.0, 1.12)
    k.col(-2.5, 2.5, 1.0, 1.4, 0.0, 1.9)
    k.finish('PoolBar', ao=ao)


# ================================================================ loungers, parasol, planters
def lounger(k, x, y, rnd, back=0.0, cushion='fabB', towel=None, wheels=True):
    """one sun lounger along X (head at +X): a chrome frame on four legs (wheels at the head), teak slats, a cushion,
    the backrest raised by `back` degrees, an optional towel draped over it"""
    L, Wd, z = 1.95, 0.66, 0.34
    x0, x1 = x - L / 2, x + L / 2
    xb = x1 - 0.62
    for sy in (-1, 1):
        k.tube([(x0, y + sy * Wd / 2, z), (xb, y + sy * Wd / 2, z)], 0.016, 'chrome', seg=6, ink=False)
        for xx in (x0 + 0.08, xb - 0.05):
            k.tube([(xx, y + sy * Wd / 2, z), (xx, y + sy * Wd / 2, 0.02)], 0.014, 'chrome', seg=6, ink=False)
        k.cylr(x0 + 0.08, y + sy * Wd / 2, 0.0, 0.03, 0.02, 'rubber', seg=6, ink=False)
        if wheels:
            k.cylr(x1 - 0.1, y + sy * (Wd / 2 + 0.02), 0.08, 0.075, 0.03, 'rubber', seg=10, rot=(90, 0, 0), ink=False)
    for i in range(5):
        xx = x0 + 0.06 + i * (xb - x0 - 0.12) / 4
        k.rb(xx - 0.06, xx + 0.06, y - Wd / 2 + 0.02, y + Wd / 2 - 0.02, z, z + 0.025, 'teakL' if i % 2 else 'teak', ch=0.0, ink=False)
    k.rb(x0 + 0.03, xb - 0.01, y - Wd / 2 + 0.05, y + Wd / 2 - 0.05, z + 0.025, z + 0.09, cushion, ch=0.03)
    # the backrest: hinged at xb, raised by `back`
    a = math.radians(back)
    Lb = 0.68
    cx, cz = xb + math.cos(a) * Lb / 2, z + 0.05 + math.sin(a) * Lb / 2
    k.rbr(cx, y, cz, Lb, Wd - 0.08, 0.08, cushion, rot=(0, -back, 0), ch=0.03)
    k.rbr(cx + math.sin(a) * 0.05, y, cz - math.cos(a) * 0.05, Lb, Wd - 0.02, 0.025, 'teak', rot=(0, -back, 0), ch=0.006, ink=False)
    if back > 5:
        k.tube([(xb + math.cos(a) * 0.45, y - Wd / 2 + 0.05, z + 0.04 + math.sin(a) * 0.45), (xb + 0.5, y - Wd / 2 + 0.05, z)], 0.01, 'chrome', seg=4,
               ink=False)
        k.tube([(xb + math.cos(a) * 0.45, y + Wd / 2 - 0.05, z + 0.04 + math.sin(a) * 0.45), (xb + 0.5, y + Wd / 2 - 0.05, z)], 0.01, 'chrome', seg=4,
               ink=False)
    else:
        k.rbr(cx, y, cz + 0.06, Lb * 0.3, Wd - 0.2, 0.08, 'fabW', rot=(0, -back, 0), ch=0.03)    # a rolled pillow
    if towel:     # a towel draped over the cushion and hanging over the side, its stripes
        k.rb(x0 + 0.3, xb - 0.1, y - Wd / 2 + 0.02, y + Wd / 2 - 0.02, z + 0.09, z + 0.105, towel, ch=0.005, ink=False)
        k.rb(x0 + 0.31, xb - 0.11, y + Wd / 2 - 0.03, y + Wd / 2 - 0.012, z - 0.22, z + 0.096, towel, ch=0.004, ink=False)
        for xx in (x0 + 0.45, xb - 0.25):
            k.rb(xx - 0.03, xx + 0.03, y - Wd / 2 + 0.018, y + Wd / 2 - 0.008, z + 0.103, z + 0.11, 'fabW', ch=0.0, ink=False)


def side_table(k, x, y, rnd, drink=True, book=False):
    k.lathe([(0.2, 0.0), (0.2, 0.02), (0.03, 0.04), (0.025, 0.5), (0.24, 0.52), (0.24, 0.55), (0.0, 0.55)], 'chrome', seg=12, x=x, y=y, z=0.0, ink=False)
    k.cylr(x, y, 0.55, 0.23, 0.012, 'teak', seg=12, ink=False)
    if drink:     # a cocktail glass with a straw and a lime slice
        k.lathe([(0.0, 0.0), (0.035, 0.0), (0.04, 0.13), (0.045, 0.14), (0.0, 0.14)], 'fabS', seg=8, x=x + 0.08, y=y - 0.05, z=0.562, ink=False)
        k.tube([(x + 0.09, y - 0.05, 0.6), (x + 0.11, y - 0.07, 0.76)], 0.004, 'fabY', seg=4, ink=False)
        k.cylr(x + 0.05, y - 0.05, 0.69, 0.025, 0.006, 'leaf', seg=8, rot=(70, 0, 0), ink=False)
    if book:
        k.rb(x - 0.2, x - 0.02, y - 0.16, y - 0.02, 0.562, 0.592, 'coral', ch=0.0, ink=False)     # a paperback: cover, page edge
        k.rb(x - 0.19, x - 0.015, y - 0.155, y - 0.025, 0.567, 0.587, 'fabW', ch=0.0, ink=False)
    else:
        k.lathe([(0.0, 0.0), (0.03, 0.0), (0.03, 0.12), (0.01, 0.15), (0.0, 0.16)], 'fabW', seg=8, x=x - 0.1, y=y + 0.06, z=0.562, ink=False)


def loungers(k, name, ao, kind):
    """Loungers_A / _B (3 x 2, along X): two loungers side by side and a side table at their heads; A flat with
    folded towels, B one raised and draped, a sun hat on it"""
    k.begin()
    rnd = random.Random(kind * 7 + 1)
    if kind == 0:
        lounger(k, -0.45, -0.46, rnd, back=8.0, cushion='fabB')
        lounger(k, -0.45, 0.46, rnd, back=8.0, cushion='fabB')
        for (y, c) in ((-0.46, 'fabY'), (0.46, 'fabW')):
            for j in range(2):
                k.rb(-1.25, -0.95, y - 0.18, y + 0.18, 0.43 + j * 0.06, 0.49 + j * 0.06, c if j == 0 else 'fabB', ch=0.02, ink=False)
        side_table(k, 1.1, 0.0, rnd)
    elif kind == 1:
        lounger(k, -0.45, -0.46, rnd, back=45.0, cushion='fabS', towel='fabY')
        lounger(k, -0.45, 0.46, rnd, back=8.0, cushion='fabS')
        k.lathe([(0.0, 0.0), (0.26, 0.0), (0.26, 0.012), (0.14, 0.025), (0.12, 0.1), (0.0, 0.11)], 'sand', seg=14, x=-0.9, y=0.46, z=0.43, ink=False)
        k.lathe([(0.125, 0.04), (0.13, 0.06), (0.125, 0.07)], 'coral', seg=14, x=-0.9, y=0.46, z=0.43, ink=False, caps=False)
        side_table(k, 1.1, 0.0, rnd, drink=True)
        k.rb(0.9, 1.25, -0.9, -0.6, 0.0, 0.08, 'fabW', ch=0.02, ink=False)     # flip-flops by the table
    else:
        lounger(k, -0.45, -0.46, rnd, back=40.0, cushion='fabW', towel='fabB')
        lounger(k, -0.45, 0.46, rnd, back=40.0, cushion='fabW')
        side_table(k, 1.1, 0.0, rnd, drink=False, book=True)
        k.cylr(1.1, 0.0, 0.565, 0.02, 1.9, 'chrome', seg=6, ink=False)
        _canopy(k, 1.1, 0.0, 2.25, 1.15, 'navy', 'fabW', n=8)
    k.col(-1.42, 0.55, -0.82, 0.82, 0.0, 0.5)
    k.col(0.85, 1.35, -0.25, 0.25, 0.0, 0.6)
    k.finish(name, ao=ao)


def _canopy(k, x, y, z, R, ca, cb, n=8):
    """a parasol's canopy: n panels in alternating colours (a shallow cone), ribs under it, a scalloped valance, a finial"""
    for i in range(n):
        a0, a1 = i / n * 2 * math.pi, (i + 1) / n * 2 * math.pi
        c = ca if i % 2 else cb
        p0 = (x + math.cos(a0) * R, y + math.sin(a0) * R, z - 0.32)
        p1 = (x + math.cos(a1) * R, y + math.sin(a1) * R, z - 0.32)
        top = (x, y, z)
        k.polys([[p0, p1, top]], c, (0, 0, 1))
        k.polys([[(p0[0], p0[1], p0[2] - 0.006), (p1[0], p1[1], p1[2] - 0.006), (x, y, z - 0.006)]], c, (0, 0, -1))
        am = (a0 + a1) / 2
        val = [(x + math.cos(a0) * R, y + math.sin(a0) * R, z - 0.32), (x + math.cos(a1) * R, y + math.sin(a1) * R, z - 0.32),
               (x + math.cos(a1) * R * 0.995, y + math.sin(a1) * R * 0.995, z - 0.42), (x + math.cos(am) * R, y + math.sin(am) * R, z - 0.47),
               (x + math.cos(a0) * R * 0.995, y + math.sin(a0) * R * 0.995, z - 0.42)]
        k.polys([val], cb if i % 2 else ca, (math.cos(am), math.sin(am), 0))
        k.polys([[(px - math.cos(am) * 0.004, py - math.sin(am) * 0.004, pz) for (px, py, pz) in val]], cb if i % 2 else ca, (-math.cos(am), -math.sin(am), 0))
        k.tube([(x, y, z - 0.6), (x + math.cos(a0) * R * 0.55, y + math.sin(a0) * R * 0.55, z - 0.2)], 0.008, 'chrome', seg=4, ink=False)
        k.tube([(x, y, z - 0.02), (x + math.cos(a0) * R * 0.99, y + math.sin(a0) * R * 0.99, z - 0.33)], 0.008, 'chrome', seg=4, ink=False)
    k.lathe([(0.0, 0.0), (0.04, 0.0), (0.05, 0.05), (0.02, 0.12), (0.0, 0.13)], 'chrome', seg=8, x=x, y=y, z=z - 0.01, ink=False)


def parasol(k, ao):
    """Parasol (2 x 2): a big deck parasol: a weighted round base, the pole with its crank and tilt joint, eight ribs,
    the striped canopy with a scalloped valance and a finial"""
    k.begin()
    k.lathe([(0.0, 0.0), (0.38, 0.0), (0.4, 0.05), (0.32, 0.12), (0.08, 0.15), (0.06, 0.25), (0.0, 0.25)], 'steelD', seg=16)
    k.lathe([(0.03, 0.0), (0.03, 2.5)], 'chrome', seg=8, x=0.0, y=0.0, z=0.2, caps=False, ink=False)
    k.cylr(0.0, 0.0, 1.1, 0.045, 0.14, 'steel', seg=8, ink=False)
    k.tube([(0.04, 0.0, 1.17), (0.16, 0.0, 1.17)], 0.01, 'steel', seg=4, ink=False)
    k.cylr(0.17, 0.0, 1.12, 0.02, 0.1, 'ink', seg=6, ink=False)
    _canopy(k, 0.0, 0.0, 2.8, 1.5, 'coral', 'fabW', n=8)
    k.col(-0.4, 0.4, -0.4, 0.4, 0.0, 0.25)
    k.col(-0.06, 0.06, -0.06, 0.06, 0.0, 2.4)
    k.finish('Parasol', ao=ao)


def planter(k, name, ao, kind):
    """Planter / Planter_B (2 x 2): a teak-clad planter box with brass corners and a top rim to sit on, the soil with
    pebbles; a coconut palm, or a mounded bougainvillea with its pink bracts"""
    k.begin()
    rnd = random.Random(31 + kind)
    k.rb(-0.85, 0.85, -0.85, 0.85, 0.0, 0.58, 'teak', ch=0.02)
    for i in (2, 4):
        z = i * 0.097
        for (ax, ay, nx, ny, w) in ((0, -0.85, 0, -1, 0.85), (0, 0.85, 0, 1, 0.85), (-0.85, 0, -1, 0, 0.85), (0.85, 0, 1, 0, 0.85)):
            if nx:
                k.rb(ax - 0.004 if nx < 0 else ax - 0.002, ax + 0.002 if nx < 0 else ax + 0.004, -0.8, 0.8, z - 0.004, z + 0.004, 'teakD', ch=0.0, ink=False)
            else:
                k.rb(-0.8, 0.8, ay - 0.004 if ny < 0 else ay - 0.002, ay + 0.002 if ny < 0 else ay + 0.004, z - 0.004, z + 0.004, 'teakD', ch=0.0, ink=False)
    for (x, y) in ((-0.85, -0.85), (0.85, -0.85), (-0.85, 0.85), (0.85, 0.85)):
        k.rbr(x, y, 0.3, 0.1, 0.1, 0.62, 'brass', ch=0.012, ink=False)
    k.rb(-0.92, 0.92, -0.92, 0.92, 0.58, 0.64, 'teakD', ch=0.015)
    k.polys([[(-0.8, -0.8, 0.6), (0.8, -0.8, 0.6), (0.8, 0.8, 0.6), (-0.8, 0.8, 0.6)]], 'caulk', (0, 0, 1))
    for i in range(6):
        k.sph(rnd.uniform(-0.65, 0.65), rnd.uniform(-0.65, 0.65), 0.61, rnd.uniform(0.03, 0.05), rnd.choice(('fabW', 'sand', 'hullWD')), seg=(5, 3), ink=False)
    if kind == 0:
        UD.palm(k, rnd, 0.0, 0.0, 3.4, lean=0.12, r=1.5, z0=0.6, n=7, cols=('trunk', 'teakD'), frond=('leaf', 'leafD', 'trunk'), dry='sand', husk='teakD')
    else:
        for i in range(6):
            a = i / 6 * 2 * math.pi
            c = (0.0 + math.cos(a) * 0.35, 0.0 + math.sin(a) * 0.35, 1.0 + rnd.uniform(0, 0.25))
            N.leafy(k, rnd, c, 0.42, ('leaf', 'leafD', 'leafD'), lobes=3, n=9)
            for j in range(4):
                b = rnd.uniform(0, 2 * math.pi)
                k.sph(c[0] + math.cos(b) * 0.36, c[1] + math.sin(b) * 0.36, c[2] + rnd.uniform(-0.1, 0.25), 0.09, rnd.choice(('fabS', 'coral')), seg=(5, 3),
                      ink=False)
        N.leafy(k, rnd, (0.0, 0.0, 1.5), 0.48, ('leaf', 'leafD', 'leafD'), lobes=3, n=9)
    k.col(-0.92, 0.92, -0.92, 0.92, 0.0, 0.64)
    k.finish(name, ao=ao)


# ================================================================ deck furniture
def towel_station(k, ao):
    """TowelStation (2 x 1): a teak cabinet: open shelves of rolled striped towels, a wicker hamper for used ones, the
    attendant's sign"""
    k.begin()
    k.rb(-0.95, 0.95, -0.2, 0.42, 0.0, 1.35, 'teakD', ch=0.025)
    for z in (0.12, 0.5, 0.88):
        k.rb(-0.9, 0.5, -0.25, 0.4, z, z + 0.03, 'teak', ch=0.006, ink=False)
        for i in range(5):
            x = -0.78 + i * 0.26
            for j in range(1):
                c = 'fabB' if (i + j) % 2 else 'fabW'
                k.cylr(x, -0.2, z + 0.03 + 0.08 + j * 0.15, 0.075, 0.5, c, seg=6, rot=(90, 0, 0), ink=False)
                if (i + j) % 2:
                    k.cylr(x, -0.204, z + 0.11 + j * 0.15, 0.04, 0.004, 'fabW', seg=6, rot=(90, 0, 0), ink=False)
    k.lathe([(0.18, 0.0), (0.22, 0.6), (0.24, 0.62), (0.0, 0.62)], 'sand', seg=10, x=0.72, y=0.05, z=0.03, rib=(10, 0.06), ink=False)
    k.rb(0.5, 0.92, -0.2, 0.42, 0.68, 0.72, 'teak', ch=0.006, ink=False)
    N.sign_board(k, -0.85, 0.85, 1.38, 1.7, -0.08, 'navy', 'gold', 'TOWELS', 'fabW', face=-1, d=0.02, screws='brass', font='display', shadow=None)
    k.rb(-0.9, -0.86, -0.1, -0.06, 1.35, 1.38, 'gold', ch=0.0, ink=False)
    k.col(-0.95, 0.95, -0.25, 0.42, 0.0, 1.35)
    k.finish('TowelStation', ao=ao)


def jacket_box(k, ao):
    """JacketBox (2 x 1): a white GRP lifejacket chest on feet, its domed lid on hinges, latches, the orange
    lifejackets showing through a louvred vent, its label and number"""
    k.begin()
    k.rb(-0.92, 0.92, -0.35, 0.35, 0.08, 0.72, 'hullW', ch=0.05)
    N.loft_x(k, [(x, [(-0.36, 0.72), (-0.3, 0.84), (0.3, 0.84), (0.36, 0.72)]) for x in (-0.93, 0.93)], 'hullW', ink=True, caps=True)
    for x in (-0.8, 0.8):
        k.rb(x - 0.08, x + 0.08, -0.3, 0.3, 0.0, 0.08, 'steelD', ch=0.01)
        k.rb(x - 0.03, x + 0.03, -0.375, -0.35, 0.58, 0.76, 'steel', ch=0.006, ink=False)
    for x in (-0.6, 0.6):
        N.hinge(k, x, 0.66, 0.78, 0.35, 'steel', face=1)
    k.rb(-0.45, 0.45, -0.37, -0.35, 0.22, 0.5, 'steelD', ch=0.006, ink=False)
    for i in range(6):
        k.rb(-0.42, 0.42, -0.385, -0.37, 0.25 + i * 0.04, 0.26 + i * 0.04, 'orange', ch=0.0, ink=False)
    k.text('LIFEJACKETS', 0.08, 0.0, -0.355, 0.55, 'navy', face='y-', font='display', maxw=0.9)
    k.text('ADULT 24', 0.05, 0.0, -0.355, 0.12, 'coralD', face='y-', font='cond', maxw=0.6)
    k.col(-0.92, 0.92, -0.35, 0.35, 0.0, 0.84)
    k.finish('JacketBox', ao=ao)


def cowls(k, ao):
    """Cowls (2 x 2): two ship's cowl ventilators of different heights: a swan-neck trunk on a flanged coaming, the
    bell mouth with its red throat and a grille, turned two ways"""
    k.begin()
    for (x, y, h, az, r) in ((-0.4, -0.3, 1.5, 0.0, 0.28), (0.45, 0.4, 1.0, 140.0, 0.22)):
        k.cylr(x, y, 0.0, r + 0.08, 0.12, 'hullWD', seg=14, ch=0.02)
        for j in range(8):
            a = j / 8 * 2 * math.pi
            k.cylr(x + math.cos(a) * (r + 0.05), y + math.sin(a) * (r + 0.05), 0.12, 0.012, 0.015, 'steelD', seg=5, ink=False)
        ca, sa = math.cos(math.radians(az)), math.sin(math.radians(az))
        pts = [(x, y, 0.1), (x, y, h * 0.7), (x + ca * r * 0.4, y + sa * r * 0.4, h * 0.95), (x + ca * r * 1.2, y + sa * r * 1.2, h * 1.05)]
        k.tube(pts, r, 'hullW', seg=14)
        mx, my, mz = x + ca * r * 1.25, y + sa * r * 1.25, h * 1.05
        k.lathe([(r * 0.95, 0.0), (r * 1.25, 0.12), (r * 1.4, 0.2), (r * 1.3, 0.21), (r * 1.15, 0.12), (r * 0.85, 0.02)], 'hullW', seg=14, x=mx, y=my, z=mz,
                rot=(0, 90, az), caps=False)
        k.cylr(mx - ca * 0.02, my - sa * 0.02, mz, r * 0.92, 0.01, 'pipeR', seg=14, rot=(0, 90, az), ink=False)
        for j in (-1, 1):
            k.tube([(mx + ca * 0.06 - sa * j * r * 0.3, my + sa * 0.06 + ca * j * r * 0.3, mz - r), (mx + ca * 0.06 - sa * j * r * 0.3,
                    my + sa * 0.06 + ca * j * r * 0.3, mz + r)], 0.006, 'steelD', seg=4, ink=False)
    k.col(-0.76, -0.04, -0.66, 0.06, 0.0, 1.5)
    k.col(0.15, 0.75, 0.1, 0.7, 0.0, 1.0)
    k.finish('Cowls', ao=ao)


def ping_pong(k, ao):
    """PingPong (3 x 2): an outdoor table-tennis table: the navy top with white lines on its folding undercarriage and
    wheels, the net on its posts, two bats and a ball, a bench with a towel"""
    k.begin()
    k.rb(-1.37, 1.37, -0.76, 0.76, 0.71, 0.76, 'navy', ch=0.01)
    for (a, b, c_, d) in ((-1.35, 1.35, -0.74, -0.72), (-1.35, 1.35, 0.72, 0.74), (-1.35, -1.33, -0.72, 0.72), (1.33, 1.35, -0.72, 0.72),
                          (-1.33, 1.33, -0.005, 0.005)):
        k.rb(a, b, c_, d, 0.76, 0.763, 'fabW', ch=0.0, ink=False)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.tube([(sx * 1.1, sy * 0.6, 0.71), (sx * 0.9, sy * 0.62, 0.05)], 0.022, 'steelD', seg=6)
            k.cylr(sx * 0.9, sy * 0.62, 0.0, 0.05, 0.03, 'rubber', seg=10, rot=(90, 0, 0), ink=False)
        k.tube([(sx * 0.9, -0.62, 0.3), (sx * 0.9, 0.62, 0.3)], 0.015, 'steelD', seg=6, ink=False)
    for sy in (-1, 1):
        k.cylr(0.0, sy * 0.8, 0.7, 0.015, 0.22, 'chrome', seg=6, ink=False)
    k.rb(-0.004, 0.004, -0.8, 0.8, 0.77, 0.9, 'fabW', ch=0.0, ink=False)
    k.rb(-0.008, 0.008, -0.8, 0.8, 0.885, 0.905, 'fabW', ch=0.002, ink=False)
    for (x, y, c) in ((-0.8, 0.3, 'coral'), (0.7, -0.4, 'pipeR')):
        k.cylr(x, y, 0.765, 0.08, 0.012, c, seg=12, ink=False)
        k.rb(x + 0.07, x + 0.18, y - 0.015, y + 0.015, 0.765, 0.785, 'teakL', ch=0.005, ink=False)
    k.sph(0.3, 0.2, 0.785, 0.02, 'fabW', seg=(6, 4), ink=False)
    k.col(-1.37, 1.37, -0.8, 0.8, 0.0, 0.9)
    k.finish('PingPong', ao=ao)


# ================================================================ floor layer pieces (walked over)
def pool_deck(k, ao):
    """PoolDeck (2 x 2): the non-slip tiles round the pool: pale aqua squares (a few white) on a grout bed"""
    k.begin()
    rnd = random.Random(2)
    q, g = [], []
    for i in range(4):
        for j in range(4):
            x0, y0 = -1.0 + i * 0.5, -1.0 + j * 0.5
            (q if rnd.random() < 0.8 else g).append([(x0 + 0.012, y0 + 0.012, 0.012), (x0 + 0.488, y0 + 0.012, 0.012), (x0 + 0.488, y0 + 0.488, 0.012),
                                                     (x0 + 0.012, y0 + 0.488, 0.012)])
    k.polys([[(-1.0, -1.0, 0.008), (1.0, -1.0, 0.008), (1.0, 1.0, 0.008), (-1.0, 1.0, 0.008)]], 'hullWD', (0, 0, 1))
    k.polys(q, 'tileP', (0, 0, 1))
    if g:
        k.polys(g, 'tileW', (0, 0, 1))
    k.finish('PoolDeck', ao=ao)


def compass(k, ao):
    """Compass (6 x 6): a compass rose inlaid in the teak: a dark ring with a holly band, a sixteen-point star in two
    woods and gilded brass (each point a lit and a shaded half), a navy boss, the cardinal letters"""
    from nm6869_kit import inlay_star, disc_ring
    k.begin()
    z = 0.009
    disc_ring(k, 2.55, 2.7, z, 'teakD', n=32)
    disc_ring(k, 2.35, 2.55, z, 'teakL', n=32)
    disc_ring(k, 2.2, 2.35, z, 'teakD', n=32)
    inlay_star(k, 16, lambda i: 2.2 if i % 4 == 0 else (1.5 if i % 2 == 0 else 1.0), 0.3, z, lambda i: 'gold' if i % 4 == 0 else 'teakL',
               lambda i: 'brassD' if i % 4 == 0 else 'caulk', r0=0.12)
    k.polys([[(math.cos(a) * 0.12, math.sin(a) * 0.12, z) for a in [i / 16 * 2 * math.pi for i in range(16)]]], 'navy', (0, 0, 1))
    for (lt, a) in (('N', 90), ('E', 0), ('S', 270), ('W', 180)):
        r = 2.45
        k.text(lt, 0.15, math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r - 0.075, z + 0.004, 'navy', face='up', font='display')
    k.finish('Compass', ao=ao)


def build(k, ao):
    funnel(k, ao)
    pool(k, ao)
    hot_tub(k, ao)
    pool_bar(k, ao)
    for i, n in enumerate(('Loungers_A', 'Loungers_B')):
        loungers(k, n, ao, i)
    parasol(k, ao)
    planter(k, 'Planter', ao, 0)
    towel_station(k, ao)
    jacket_box(k, ao)
    cowls(k, ao)
    ping_pong(k, ao)
    pool_deck(k, ao)
    compass(k, ao)
