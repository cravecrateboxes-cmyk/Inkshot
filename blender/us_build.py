"""kit-undersea set pieces and props (built with nm_kit.NKit).

The habitat dome: Landmark_Spine [6, 6] (the lift spine at the plaza's middle: its planter ring and benches, the lift
doors, the glazed shaft, the turning information ring, the NERIDA board; the shaft runs on up into the dome crown),
Pod [10, 8] (a two-storey habitat: porthole windows in deep frames, the door under its canopy, the upper deck and its
rail, the roof dome and vents, the unit number; repainted per placement), Cafe [6, 4] (the counter, its awning, the
coffee machine and the menu board, stools), Table_A [2, 2] (a round table, chairs, its lamp), Planter [4, 2] (a
hydroponic bed under its grow light), Aquarium [3, 3] (a column of water with fish and kelp in it, its base and crown),
Bench [2, 1], Lamp, Crates [2, 2] (sealed cargo cases), InfoBoard [2, 1] (the city's map drawn), O2Rack [2, 1].
The research dome: Landmark_MoonPool [12, 10] (the moon pool's coaming and railing, the water, the gantry crane with
its hoist and the ROV basket hanging), Sub [10, 4] (the survey submersible on its cradle: the hull, the acrylic bow
dome, thrusters, lights, the manipulator, skids), LabBench [4, 2], Tank [2, 2] (a specimen tank), Freezers [3, 1],
Racks [2, 1] (server racks), Lockers [3, 1] (dive lockers, suits and fins). Floor paint: Inlay [4, 4] (a mosaic),
HatchBox [3, 3], Walkway (run), Drain; floor dressing over the deck plating: Tiles_A / Tiles_B [4, 4], Grate [2, 2],
Rug_A / Rug_B [3, 2]."""
import math
import random

import nm_kit as N
import nm58_kit as X
import nm62_kit as Q
from nm_kit import EMB


def porthole(k, x, z, yf, r, frame='steel', glass='glassD', face=-1):
    """a round window in a -Y facing wall: a deep frame ring, the glass, the bolt ring"""
    s = -1 if face < 0 else 1
    rot = (90 * -s, 0, 0)
    k.lathe([(r * 1.3, 0.0), (r * 1.3, 0.05), (r, 0.07), (r, 0.0)], frame, seg=14, x=x, y=yf + s * 0.0, z=z, rot=rot, caps=False)
    k.cylr(x, yf + s * 0.004, z, r * 1.02, 0.006, glass, seg=14, rot=rot, ink=False)
    k.cylr(x + r * 0.35, yf + s * 0.014, z + r * 0.35, r * 0.18, 0.004, 'glint', seg=8, rot=rot, ink=False)


# ================================================================ the habitat dome
def spine(k, ao):
    """Landmark_Spine [6, 6]"""
    k.begin()
    rnd = random.Random(1101)
    # the base: an octagonal plinth with a planter ring and its benches
    oct8 = [(math.cos(i / 8 * 2 * math.pi + math.pi / 8) * 2.95, math.sin(i / 8 * 2 * math.pi + math.pi / 8) * 2.95) for i in range(8)]
    k.plate(oct8, 0.0, 0.45, 'shellW')
    oct7 = [(x * 0.93, y * 0.93) for (x, y) in oct8]
    k.plate(oct7, 0.45, 0.5, 'soil', ink=False)
    for i in range(8):
        a = i / 8 * 2 * math.pi + math.pi / 8
        N.leafy(k, rnd, (math.cos(a) * 2.35, math.sin(a) * 2.35, 0.75), 0.42, ('leafL', 'leaf', 'leafD'), lobes=3, n=8)
    for i in range(8):
        a0, a1 = i / 8 * 2 * math.pi + math.pi / 8, (i + 1) / 8 * 2 * math.pi + math.pi / 8
        if i % 2:
            continue
        p0, p1 = (math.cos(a0) * 2.96, math.sin(a0) * 2.96), (math.cos(a1) * 2.96, math.sin(a1) * 2.96)
        k.plate([p0, p1, (p1[0] * 1.06, p1[1] * 1.06), (p0[0] * 1.06, p0[1] * 1.06)], 0.42, 0.47, 'wood', ink=False)
    k.plate([(x * 0.62, y * 0.62) for (x, y) in oct8], 0.5, 0.56, 'shellG', ink=False)
    # the lift shaft: a white core with glazed bands, two lift doors, the information ring
    k.lathe([(1.6, 0.5), (1.6, 12.0)], 'shellW', seg=16, caps=False)
    for z in (3.6, 6.6, 9.6):
        k.lathe([(1.62, z), (1.62, z + 1.6)], 'glassD', seg=16, ink=False, caps=False)
    for s in (-1, 1):
        y = s * 1.6
        k.rb(-0.6, 0.6, *sorted((y, y + s * 0.05)), 0.56, 2.9, 'steelL', ch=0.01)
        k.rb(-0.005, 0.005, *sorted((y + s * 0.05, y + s * 0.056)), 0.6, 2.85, 'steelD', ch=0.0, ink=False)
        k.rb(-0.7, 0.7, *sorted((y, y + s * 0.08)), 2.9, 3.15, 'shellT', ch=0.01)
        k.text('LIFT', 0.12, 0.0, y + s * 0.084, 2.96, 'paper', face='y-' if s < 0 else 'y+', font='display')
    X.ring(k, 0.0, 0.0, 4.6, 2.4, 0.08, 'holoC', seg=24, tseg=4)
    X.ring(k, 0.0, 0.0, 5.1, 2.6, 0.05, 'holoC', seg=24, tseg=4)
    for i in range(4):
        a = i / 4 * 2 * math.pi + math.pi / 4
        k.tube([(math.cos(a) * 1.6, math.sin(a) * 1.6, 4.4), (math.cos(a) * 2.4, math.sin(a) * 2.4, 4.6)], 0.04, 'steel', seg=4, ink=False)
    k.rb(-1.2, 1.2, -1.64, -1.6 + EMB, 7.0, 8.0, 'shellBD', ch=0.0, ink=False)
    k.text('NERIDA', 0.6, 0.0, -1.645, 7.15, 'paper', face='y-', font='display', maxw=2.2)
    k.col(-2.95, 2.95, -2.95, 2.95, 0.0, 0.5)
    k.col(-1.6, 1.6, -1.6, 1.6, 0.0, 12.0)
    k.finish('Landmark_Spine', ao=ao)


def pod(k, ao):
    """Pod [10, 8]: a two-storey habitat (its front -Y)"""
    k.begin()
    rnd = random.Random(1201)
    x0, x1, y0, y1 = -4.9, 4.9, -3.6, 3.9
    k.rb(x0, x1, y0, y1, 0.0, 0.3, 'conc', ch=0.03)
    # the lower storey: a rounded shell with its accent band, portholes, the door
    k.rb(x0 + 0.1, x1 - 0.1, y0 + 0.1, y1 - 0.1, 0.3, 3.3, 'shellW', ch=0.35, seg=3)
    k.rb(x0 + 0.06, x1 - 0.06, y0 + 0.06, y1 - 0.06, 2.75, 2.95, 'shellB', ch=0.08, ink=False)
    for x in (-3.4, -1.8, 1.8, 3.4):
        porthole(k, x, 1.7, y0 + 0.1, 0.38)
    k.rb(-0.6, 0.6, y0 + 0.04, y0 + 0.1, 0.3, 2.45, 'shellBD', ch=0.01)
    k.rb(-0.5, 0.5, y0 + 0.02, y0 + 0.04, 0.35, 2.35, 'shellG', ch=0.0, ink=False)
    k.rb(-0.15, 0.15, y0 + 0.014, y0 + 0.02, 1.55, 1.95, 'glassD', ch=0.0, ink=False)
    Q.handle(k, 0.38, 1.1, y0 + 0.02, 0.24, 'steel', vertical=True)
    k.prism([(y0 - 0.9, 2.6), (y0 + 0.1, 2.7), (y0 + 0.1, 2.8), (y0 - 0.9, 2.66)], -1.0, 1.0, 'shellT')
    k.rb(-0.4, 0.4, y0 + 0.06, y0 + 0.1, 3.0, 3.25, 'paper', ch=0.0, ink=False)
    k.text('B-12', 0.16, 0.0, y0 + 0.056, 3.05, 'shellBD', face='y-', font='display')
    for s in (-1, 1):
        k.cylr(s * 0.9, y0 + 0.02, 2.35, 0.08, 0.1, 'lampW', seg=8, rot=(90, 0, 0), ink=False)
    # the upper storey set back, its deck and rail, the roof dome, vents
    k.rb(x0 + 1.2, x1 - 1.2, y0 + 1.4, y1 - 0.6, 3.3, 5.6, 'shellW', ch=0.3, seg=2)
    k.rb(x0 + 1.16, x1 - 1.16, y0 + 1.36, y1 - 0.56, 5.0, 5.15, 'shellT', ch=0.06, ink=False)
    for x in (-2.2, 0.0, 2.2):
        porthole(k, x, 4.4, y0 + 1.4, 0.32)
    X.railing(k, [(x0 + 0.25, y0 + 0.25), (x1 - 0.25, y0 + 0.25)], 1.0, 'steel', 'steel', every=1.4, z0=3.3, foot=False, ink=False)
    k.lathe([(3.0, 0.0), (2.6, 0.6), (1.6, 1.05), (0.0, 1.2)], 'shellG', seg=16, x=0.0, y=0.45, z=5.6, sx=1.0, sy=0.62)
    for x in (-2.6, 2.6):
        k.cylr(x, 2.8, 5.6, 0.18, 0.5, 'steel', seg=8)
        k.cylr(x, 2.8, 6.1, 0.24, 0.06, 'steelD', seg=8, ink=False)
    # pipes and a cable feed down the side, a planter by the door
    k.tube([(x1 - 0.06, -1.0, 3.2), (x1 + 0.08, -1.0, 3.0), (x1 + 0.08, -1.0, 0.3)], 0.06, 'steel', seg=6, ink=False)
    k.rb(1.1, 1.9, y0 - 0.5, y0 + 0.08, 0.3, 0.75, 'shellG', ch=0.03)
    N.leafy(k, rnd, (1.5, y0 - 0.2, 1.0), 0.4, ('leafL', 'leaf', 'leafD'), lobes=3, n=8)
    k.col(x0 + 0.1, x1 - 0.1, y0 + 0.1, y1 - 0.1, 0.0, 3.3)
    k.col(x0 + 1.2, x1 - 1.2, y0 + 1.4, y1 - 0.6, 3.3, 6.6)
    k.col(1.1, 1.9, y0 - 0.5, y0 + 0.1, 0.0, 0.8)
    k.finish('Pod', ao=ao)


def cafe(k, ao):
    """Cafe [6, 4]: the counter (its front -Y), the awning, the coffee machine, the menu board, stools"""
    k.begin()
    rnd = random.Random(1301)
    k.rb(-2.9, 2.9, -0.4, 1.9, 0.0, 1.05, 'wood', ch=0.03)
    k.rb(-2.95, 2.95, -0.48, 1.95, 1.05, 1.12, 'shellW', ch=0.02)
    for i in range(10):
        x = -2.7 + i * 0.6
        k.rb(x - 0.24, x + 0.24, -0.404, -0.4 + EMB, 0.12, 0.95, 'woodD', ch=0.0, ink=False)
    k.rb(-2.8, 2.8, 1.5, 1.9, 1.12, 3.0, 'shellW', ch=0.04)
    k.rb(-2.5, 2.5, 1.44, 1.5 + EMB, 1.6, 2.7, 'signK', ch=0.0, ink=False)
    for i, t in enumerate(('KELP TEA', 'COFFEE', 'SEA SALT CAKE')):
        k.text(t, 0.13, -0.6, 1.436, 2.4 - i * 0.28, 'paper', face='y-', font='display', maxw=2.4)
    X.drawing(k, [{'pts': N.circle(1.6, 2.15, 0.36, n=16), 'c': 'shellO'}, {'pts': [(1.42, 2.0), (1.78, 2.0), (1.74, 2.3), (1.46, 2.3)], 'c': 'paper', 'ink': False},
                  {'pts': N.circle(1.8, 2.16, 0.07, n=8), 'c': 'paper', 'ink': False}], 1.434)
    k.rb(-2.0, -1.2, 0.8, 1.4, 1.12, 1.62, 'steelL', ch=0.03)
    k.rb(-1.9, -1.3, 0.78, 0.8 + EMB, 1.3, 1.45, 'signK', ch=0.0, ink=False)
    for x in (-1.75, -1.45):
        k.cylr(x, 0.85, 1.14, 0.06, 0.1, 'shellW', seg=8, ink=False)
    X.awning(k, -3.0, 3.0, -0.5, 3.1, 1.1, 0.35, 'shellT', 'shellW', stripes=8)
    for x in (-2.2, -0.8, 0.6, 2.0):
        k.cylr(x, -0.8, 0.0, 0.18, 0.04, 'steelD', seg=8, ink=False)
        k.cylr(x, -0.8, 0.04, 0.03, 0.66, 'steel', seg=6, ink=False)
        k.cylr(x, -0.8, 0.7, 0.2, 0.06, 'fabO', seg=10)
    k.col(-2.95, 2.95, -0.48, 1.95, 0.0, 1.12)
    k.col(-2.8, 2.8, 1.5, 1.95, 1.12, 3.0)
    k.finish('Cafe', ao=ao)


def tables(k, ao):
    """Table_A [2, 2]: a round cafe table on its pedestal, three chairs, a table lamp"""
    k.begin()
    rnd = random.Random(1401)
    k.cylr(0.0, 0.0, 0.0, 0.28, 0.04, 'steelD', seg=10, ink=False)
    k.cylr(0.0, 0.0, 0.04, 0.04, 0.68, 'steel', seg=6, ink=False)
    k.cylr(0.0, 0.0, 0.72, 0.5, 0.04, 'shellW', seg=16)
    k.cylr(0.0, 0.0, 0.76, 0.06, 0.18, 'shellT', seg=8, ink=False)
    k.lathe([(0.0, 0.0), (0.14, 0.0), (0.08, 0.12), (0.0, 0.14)], 'lampW', seg=10, x=0.0, y=0.0, z=0.94, ink=False)
    for i in range(3):
        a = i / 3 * 2 * math.pi + 0.4
        cx, cy = math.cos(a) * 0.78, math.sin(a) * 0.78
        k.cylr(cx, cy, 0.0, 0.2, 0.03, 'steelD', seg=8, ink=False)
        k.cylr(cx, cy, 0.03, 0.025, 0.4, 'steel', seg=5, ink=False)
        k.cylr(cx, cy, 0.43, 0.22, 0.05, 'fabB', seg=10)
        k.rbr(cx + math.cos(a) * 0.2, cy + math.sin(a) * 0.2, 0.68, 0.36, 0.04, 0.36, 'fabB', rot=(0, 0, math.degrees(a) + 90), ch=0.0)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, 0.76)
    k.finish('Table_A', ao=ao)


def planter(k, ao):
    """Planter [4, 2]: a hydroponic bed: the trough, three rows of greens and herbs, the grow light on its arms"""
    k.begin()
    rnd = random.Random(1501)
    k.rb(-1.9, 1.9, -0.8, 0.8, 0.0, 0.7, 'shellW', ch=0.04)
    k.rb(-1.92, 1.92, -0.82, 0.82, 0.08, 0.2, 'shellT', ch=0.0, ink=False)
    k.rb(-1.8, 1.8, -0.7, 0.7, 0.7, 0.74, 'soil', ch=0.0, ink=False)
    for j in range(3):
        y = -0.45 + j * 0.45
        for i in range(6):
            x = -1.5 + i * 0.6 + (0.3 if j == 1 else 0.0)
            if x > 1.6:
                continue
            N.leafy(k, rnd, (x, y, 0.88), 0.2 + 0.04 * ((i + j) % 2), ('leafL', 'grass', 'leaf') if j != 1 else ('leafL', 'leaf', 'leafD'), lobes=2, n=6, ink=False)
    for x in (-1.7, 1.7):
        k.tube([(x, 0.0, 0.74), (x, 0.0, 2.05)], 0.03, 'steel', seg=6, ink=False)
    k.rb(-1.8, 1.8, -0.18, 0.18, 2.0, 2.1, 'steelD', ch=0.01)
    k.rb(-1.7, 1.7, -0.12, 0.12, 1.994, 2.0, 'lampC', ch=0.0, ink=False)
    k.col(-1.9, 1.9, -0.8, 0.8, 0.0, 0.9)
    k.finish('Planter', ao=ao)


def aquarium(k, ao):
    """Aquarium [3, 3]: a column of sea water (the fish and kelp painted on its glass), its base and lit crown"""
    k.begin()
    rnd = random.Random(1601)
    k.lathe([(1.45, 0.0), (1.45, 0.6), (1.3, 0.7), (0.0, 0.7)], 'shellW', seg=18)
    k.lathe([(1.2, 0.7), (1.2, 4.4)], 'pool', seg=18, caps=False)
    for z in (0.75, 4.35):
        k.lathe([(1.24, z - 0.05), (1.24, z + 0.05)], 'alu', seg=18, ink=False, caps=False)
    k.lathe([(1.4, 4.4), (1.4, 4.8), (1.1, 5.0), (0.0, 5.0)], 'shellW', seg=18)
    k.lathe([(1.406, 4.55), (1.406, 4.65)], 'lampC', seg=18, ink=False, caps=False)
    # fish and kelp on the water's surface (thin plates following the column)
    for i in range(14):
        a = rnd.uniform(0, 2 * math.pi)
        z = rnd.uniform(1.2, 4.0)
        s = rnd.uniform(0.12, 0.2)
        c = ('shellY', 'shellO', 'fishS', 'coralP')[i % 4]
        ca, sa = math.cos(a), math.sin(a)
        r = 1.206
        pts = [(-s, 0.0), (s * 0.7, 0.0), (0.0, s * 0.35), (-s * 1.4, s * 0.3), (-s * 1.4, -s * 0.3), (0.0, -s * 0.35)]
        quad = [(ca * r - sa * px, sa * r + ca * px, z + pz) for (px, pz) in pts]
        k.polys([quad], c, (ca, sa, 0.0))
    for i in range(8):
        a = i / 8 * 2 * math.pi + rnd.uniform(-0.2, 0.2)
        ca, sa = math.cos(a), math.sin(a)
        r = 1.206
        h = rnd.uniform(1.6, 3.2)
        k.polys([[(ca * r - sa * 0.05, sa * r + ca * 0.05, 0.75), (ca * r + sa * 0.05, sa * r - ca * 0.05, 0.75), (ca * r + sa * 0.12, sa * r - ca * 0.12, 0.75 + h),
                  (ca * r + sa * 0.02, sa * r - ca * 0.02, 0.75 + h * 1.05)]], 'leafK', (ca, sa, 0.0))
    k.col(-1.2, 1.2, -1.2, 1.2, 0.0, 5.0)
    k.col(-1.45, 1.45, -0.6, 0.6, 0.0, 0.7)
    k.col(-0.6, 0.6, -1.45, 1.45, 0.0, 0.7)
    k.finish('Aquarium', ao=ao)


def small_props(k, ao):
    """Bench [2, 1], Lamp, Crates [2, 2], InfoBoard [2, 1], O2Rack [2, 1]"""
    k.begin()
    for x in (-0.75, 0.75):
        k.prism([(-0.25, 0.0), (0.25, 0.0), (0.2, 0.42), (-0.2, 0.42)], x - 0.05, x + 0.05, 'shellG')
    for i in range(4):
        y = -0.24 + i * 0.12
        k.rb(-0.95, 0.95, y, y + 0.1, 0.42, 0.47, 'wood' if i % 2 else 'woodD', ch=0.008, ink=False)
    for i in range(3):
        k.rbr(0.0, 0.3, 0.62 + i * 0.13, 1.9, 0.1, 0.03, 'wood', rot=(-12, 0, 0), ch=0.006, ink=False)
    k.col(-0.95, 0.95, -0.3, 0.32, 0.0, 0.5)
    k.finish('Bench', ao=ao)
    k.begin()
    k.cylr(0.0, 0.0, 0.0, 0.2, 0.15, 'shellG', seg=10)
    k.cylr(0.0, 0.0, 0.15, 0.06, 3.6, 'shellW', seg=8)
    k.tube([(0.0, 0.0, 3.7), (0.0, -0.3, 3.95), (0.0, -0.6, 3.95)], 0.04, 'shellW', seg=6, ink=False)
    k.lathe([(0.0, 0.0), (0.26, -0.04), (0.2, -0.18), (0.0, -0.22)], 'shellT', seg=10, x=0.0, y=-0.75, z=3.95)
    k.cylr(0.0, -0.75, 3.75, 0.17, 0.02, 'lampW', seg=10, ink=False)
    k.col(-0.15, 0.15, -0.15, 0.15, 0.0, 3.0)
    k.finish('Lamp', ao=ao)
    k.begin()
    rnd = random.Random(1701)
    for (x, y, z, c) in ((-0.42, -0.4, 0.0, 'shellO'), (0.45, -0.35, 0.0, 'shellB'), (-0.4, 0.45, 0.0, 'shellB'), (-0.42, -0.4, 0.7, 'shellY')):
        k.rb(x - 0.4, x + 0.4, y - 0.35, y + 0.35, z, z + 0.66, c, ch=0.06)
        for xx in (x - 0.25, x + 0.25):
            k.rb(xx - 0.03, xx + 0.03, y - 0.356, y - 0.35 + EMB, z + 0.08, z + 0.58, 'steelD', ch=0.0, ink=False)
        k.rb(x - 0.12, x + 0.12, y - 0.358, y - 0.35 + EMB, z + 0.42, z + 0.56, 'paper', ch=0.0, ink=False)
    k.col(-0.85, 0.85, -0.78, 0.82, 0.0, 1.36)
    k.finish('Crates', ao=ao)
    k.begin()
    for x in (-0.8, 0.8):
        k.rb(x - 0.05, x + 0.05, -0.05, 0.05, 0.0, 2.3, 'shellW', ch=0.01)
    k.rb(-0.95, 0.95, 0.02, 0.08, 0.9, 2.2, 'shellBD', ch=0.02)
    yb = 0.016
    parts = [{'pts': [(-0.88, 0.97), (0.88, 0.97), (0.88, 2.13), (-0.88, 2.13)], 'c': 'tileB', 'ink': False}]
    for (cx, cz, r) in ((-0.45, 1.6, 0.28), (0.4, 1.75, 0.22), (0.25, 1.22, 0.16)):
        parts.append({'pts': N.circle(cx, cz, r, n=14), 'c': 'shellW', 'hi': 'glass'})
    parts.append({'pts': [(-0.17, 1.58), (0.18, 1.73), (0.18, 1.77), (-0.17, 1.62)], 'c': 'paper', 'ink': False})
    parts.append({'pts': [(0.36, 1.53), (0.28, 1.38), (0.32, 1.37), (0.4, 1.52)], 'c': 'paper', 'ink': False})
    parts.append({'pts': N.circle(-0.45, 1.6, 0.06, n=8), 'c': 'shellO', 'ink': False})
    X.drawing(k, parts, yb)
    k.text('YOU ARE HERE', 0.05, -0.45, yb - 0.03, 1.22, 'paper', face='y-', font='display', maxw=0.6)
    k.text('NERIDA', 0.1, 0.0, yb - 0.03, 2.0, 'paper', face='y-', font='display', maxw=1.2)
    k.col(-0.95, 0.95, -0.1, 0.1, 0.0, 2.3)
    k.finish('InfoBoard', ao=ao)
    k.begin()
    k.rb(-0.95, 0.95, -0.35, 0.35, 0.0, 0.08, 'steelD', ch=0.01)
    for x in (-0.9, 0.9):
        k.rb(x - 0.03, x + 0.03, 0.25, 0.31, 0.08, 1.7, 'steel', ch=0.004)
    k.tube([(-0.9, 0.28, 1.1), (0.9, 0.28, 1.1)], 0.02, 'steel', seg=5, ink=False)
    for i in range(6):
        x = -0.75 + i * 0.3
        k.lathe([(0.12, 0.08), (0.13, 0.12), (0.13, 1.25), (0.08, 1.38), (0.04, 1.48)], lambda j: 'shellB' if j < 3 else 'steelL', seg=8, x=x, y=0.05)
        k.cylr(x, 0.05, 1.48, 0.035, 0.08, 'steelD', seg=6, ink=False)
    k.col(-0.95, 0.95, -0.35, 0.35, 0.0, 1.6)
    k.finish('O2Rack', ao=ao)


# ================================================================ the research dome
def moon_pool(k, ao):
    """Landmark_MoonPool [12, 10]: the moon pool's coaming (1 m up) and railing, its water with a light in the depths,
    the gantry crane over it (legs, beam, hoist) with the ROV basket hanging, the control desk"""
    k.begin()
    rnd = random.Random(1801)
    x0, x1, y0, y1, T = -5.9, 5.9, -4.9, 4.9, 0.4
    for j, (a, b, c, d) in enumerate(((x0, x1, y0, y0 + T), (x0, x1, y1 - T, y1), (x0, x0 + T, y0 + T, y1 - T), (x1 - T, x1, y0 + T, y1 - T))):
        k.rb(a, b, c, d, 0.0, 0.9, 'shellW', ch=0.02)
        if j < 2:
            k.rb(a - 0.02, b + 0.02, c - 0.02, d + 0.02, 0.9, 0.98, 'shellT', ch=0.01)
        else:
            k.rb(a - 0.016 * (j == 2), b + 0.016 * (j == 3), c + 0.02, d - 0.02, 0.9, 0.98, 'shellT', ch=0.0)
        if j < 2:
            X.hazard(k, a + 0.1, b - 0.1, 0.1, 0.3, c if j == 0 else d, 'hazY', 'hazK', n=10, face=-1 if j == 0 else 1)
    k.rb(x0 + T, x1 - T, y0 + T, y1 - T, 0.0, 0.7, 'poolD', ch=0.0, ink=False)
    k.rb(x0 + T + 0.002, x1 - T - 0.002, y0 + T + 0.002, y1 - T - 0.002, 0.7, 0.76, 'pool', ch=0.0, ink=False)
    k.cylr(1.0, -0.5, 0.762, 1.4, 0.004, 'poolD', seg=16, ink=False)
    k.cylr(1.0, -0.5, 0.766, 0.6, 0.004, 'glass', seg=12, ink=False)
    e = 0.06
    X.railing(k, [(x0 + e, y0 + e), (x1 - e, y0 + e), (x1 - e, y1 - e), (x0 + e, y1 - e), (x0 + e, y0 + e + 0.3)], 1.0, 'shellO', 'shellO', every=2.0, z0=0.98,
              foot=False, ink=False)
    # the gantry: two A-frame legs on the coaming ends, the beam, the hoist, the ROV basket on its cable
    for x in (x0 + 0.2, x1 - 0.2):
        for s in (-1, 1):
            k.tube([(x, s * 1.2, 0.98), (x, 0.0, 6.2)], 0.12, 'shellY', seg=8)
        k.rb(x - 0.25, x + 0.25, -1.4, 1.4, 0.98, 1.1, 'steelD', ch=0.02)
    k.rb(x0, x1, -0.3, 0.3, 6.2, 6.9, 'shellY', ch=0.04)
    X.hazard(k, -1.5, 1.5, 6.3, 6.8, -0.3, 'hazY', 'hazK', n=6)
    k.rb(0.4, 1.6, -0.5, 0.5, 5.6, 6.2, 'steelD', ch=0.03)
    k.cylr(0.45, 0.0, 5.9, 0.25, 1.1, 'steel', seg=10, rot=(0, 90, 0))
    k.tube([(1.0, 0.0, 5.6), (1.0, 0.0, 3.0)], 0.015, 'steelD', seg=4, ink=False)
    k.rb(0.4, 1.6, -0.5, 0.5, 2.0, 2.9, 'shellO', ch=0.04)
    for z in (2.2, 2.6):
        k.tube([(0.35, -0.55, z), (1.65, -0.55, z)], 0.02, 'steelD', seg=4, ink=False)
    k.cylr(0.6, -0.52, 2.45, 0.08, 0.06, 'lampW', seg=8, rot=(90, 0, 0), ink=False)
    k.cylr(1.4, -0.52, 2.45, 0.08, 0.06, 'lampW', seg=8, rot=(90, 0, 0), ink=False)
    # the control desk at the south coaming
    k.rb(-3.2, -1.8, y0 - 0.8, y0 - 0.1, 0.0, 1.0, 'shellG', ch=0.03)
    k.rbr(-2.5, y0 - 0.45, 1.05, 1.3, 0.6, 0.1, 'shellW', rot=(-15, 0, 0), ch=0.01)
    k.rbr(-2.5, y0 - 0.45, 1.115, 0.9, 0.4, 0.01, 'scrB', rot=(-15, 0, 0), ch=0.0, ink=False)
    k.text('MOON POOL 1', 0.2, 2.6, y0 - 0.004, 0.45, 'signK', face='y-', font='display', maxw=2.8)
    k.col(x0, x1, y0, y1, 0.0, 2.0)
    k.col(-3.2, -1.8, y0 - 0.8, y0, 0.0, 1.0)
    k.finish('Landmark_MoonPool', ao=ao)


def sub(k, ao):
    """Sub [10, 4]: the survey submersible on its cradle (bow toward -X)"""
    k.begin()
    prof = [(0.0, -4.6), (0.6, -4.5), (1.05, -4.0), (1.25, -3.2), (1.3, -1.0), (1.3, 2.4), (1.15, 3.4), (0.8, 4.1), (0.0, 4.4)]
    k.lathe(prof, lambda i: 'shellY', seg=16, x=0.0, y=0.0, z=2.0, rot=(0, 90, 0))
    k.lathe([(1.1, -3.6), (0.9, -4.3), (0.5, -4.62), (0.0, -4.72)], 'glassD', seg=14, x=0.0, y=0.0, z=2.0, rot=(0, 90, 0), ink=False)
    k.lathe([(1.312, -1.0), (1.312, -0.6)], 'hazK', seg=16, x=0.0, y=0.0, z=2.0, rot=(0, 90, 0), ink=False, caps=False)
    k.lathe([(1.312, 1.8), (1.312, 2.0)], 'shellO', seg=16, x=0.0, y=0.0, z=2.0, rot=(0, 90, 0), ink=False, caps=False)
    k.rb(-1.0, 1.6, -0.55, 0.55, 3.15, 3.7, 'shellY', ch=0.12)
    k.cylr(0.3, 0.0, 3.7, 0.4, 0.12, 'steel', seg=12)
    X.valve_wheel(k, 0.3, 0.0, 3.86, 0.24, 'steelD', face='up')
    for s in (-1, 1):
        k.lathe([(0.4, 0.0), (0.4, 0.5), (0.34, 0.5), (0.34, 0.0)], 'steelD', seg=12, x=3.4, y=s * 1.45, z=2.0, rot=(0, 90, 0))
        k.cylr(3.42, s * 1.45, 2.0, 0.1, 0.36, 'steel', seg=6, rot=(0, 90, 0), ink=False)
        k.tube([(3.0, s * 1.2, 2.0), (3.2, s * 1.45, 2.0)], 0.06, 'steelD', seg=5, ink=False)
        k.cylr(-3.9, s * 0.9, 2.9, 0.16, 0.2, 'lampW', seg=10, rot=(0, -90, 0), ink=False)
        k.cylr(-3.75, s * 0.9, 2.9, 0.2, 0.15, 'steelD', seg=10, rot=(0, -90, 0))
    k.text('NERIDA SURVEY 2', 0.24, 0.0, -1.31, 2.15, 'shellBD', face='y-', font='display', maxw=4.4)
    # the manipulator, the skids, the cradle
    k.tube([(-3.2, -0.8, 1.2), (-3.9, -1.0, 0.95), (-4.4, -1.1, 1.3)], 0.07, 'steelD', seg=6)
    k.tube([(-4.4, -1.1, 1.3), (-4.6, -1.0, 1.15), (-4.65, -1.2, 1.1)], 0.03, 'steel', seg=4, ink=False)
    for s in (-1, 1):
        k.tube([(-3.4, s * 0.8, 0.9), (3.4, s * 0.8, 0.9)], 0.08, 'shellO', seg=6)
        for x in (-2.0, 2.0):
            k.tube([(x, s * 0.8, 0.9), (x, s * 0.6, 1.0)], 0.06, 'shellO', seg=5, ink=False)
    for x in (-2.8, 0.0, 2.8):
        k.prism([(-1.6, 0.0), (1.6, 0.0), (1.2, 0.84), (-1.2, 0.84)], x - 0.18, x + 0.18, 'steelD')
        k.rb(x - 0.2, x + 0.2, -1.65, 1.65, 0.0, 0.1, 'hazK', ch=0.0, ink=False)
    k.col(-4.7, 4.4, -1.4, 1.4, 0.8, 3.9)
    for x in (-2.8, 0.0, 2.8):
        k.col(x - 0.2, x + 0.2, -1.6, 1.6, 0.0, 0.84)
    k.finish('Sub', ao=ao)


def lab(k, ao):
    """LabBench [4, 2], Tank [2, 2], Freezers [3, 1], Racks [2, 1], Lockers [3, 1]"""
    k.begin()
    rnd = random.Random(1901)
    k.rb(-1.95, 1.95, -0.9, 0.9, 0.85, 0.92, 'shellW', ch=0.02)
    for x in (-1.85, 1.85):
        k.rb(x - 0.06, x + 0.06, -0.85, 0.85, 0.0, 0.85, 'shellG', ch=0.01)
    k.rb(-1.75, -0.4, -0.8, 0.8, 0.1, 0.8, 'shellG', ch=0.02)
    for i in range(3):
        k.rb(-1.7, -0.45, -0.806, -0.8 + EMB, 0.15 + i * 0.22, 0.33 + i * 0.22, 'shellW', ch=0.0, ink=False)
        Q.handle(k, -1.075, 0.29 + i * 0.22, -0.806, 0.2, 'steel', vertical=False)
    k.rb(0.6, 1.2, -0.4, 0.2, 0.92, 0.95, 'steelD', ch=0.0, ink=False)
    k.tube([(0.9, 0.0, 0.95), (0.9, 0.0, 1.35), (0.82, -0.08, 1.45)], 0.04, 'shellW', seg=6, ink=False)
    k.cylr(0.82, -0.08, 1.2, 0.05, 0.2, 'steelD', seg=8, ink=False)
    for (x, c) in ((-1.2, 'scrB'), (-0.3, 'scrG')):
        k.rb(x - 0.32, x + 0.32, 0.5, 0.56, 1.0, 1.42, 'signK', ch=0.01)
        k.rb(x - 0.29, x + 0.29, 0.494, 0.5 + EMB, 1.03, 1.39, c, ch=0.0, ink=False)
        k.rb(x - 0.04, x + 0.04, 0.53, 0.58, 0.92, 1.0, 'steelD', ch=0.0, ink=False)
    for i in range(6):
        k.cylr(1.5 + (i % 3) * 0.12, -0.5 + (i // 3) * 0.12, 0.92, 0.04, 0.16, ('coralP', 'glass', 'shellY')[i % 3], seg=6, ink=False)
    for (x, y) in ((-1.0, -1.3), (0.6, -1.3)):
        k.cylr(x, y, 0.0, 0.2, 0.03, 'steelD', seg=8, ink=False)
        k.cylr(x, y, 0.03, 0.025, 0.55, 'steel', seg=5, ink=False)
        k.cylr(x, y, 0.58, 0.19, 0.06, 'fabB', seg=10)
    k.col(-1.95, 1.95, -0.9, 0.9, 0.0, 0.95)
    k.finish('LabBench', ao=ao)
    k.begin()
    rnd = random.Random(1911)
    k.lathe([(0.85, 0.0), (0.85, 0.5), (0.7, 0.55), (0.0, 0.55)], 'shellW', seg=14)
    k.lathe([(0.62, 0.55), (0.62, 2.3)], 'pool', seg=14, caps=False)
    k.lathe([(0.75, 2.3), (0.75, 2.5), (0.0, 2.55)], 'shellW', seg=14)
    k.lathe([(0.752, 0.38), (0.752, 0.46)], 'lampC', seg=14, ink=False, caps=False)
    for i in range(7):
        a = rnd.uniform(0, 2 * math.pi)
        z = rnd.uniform(0.9, 2.0)
        s = rnd.uniform(0.07, 0.12)
        ca, sa, r = math.cos(a), math.sin(a), 0.626
        pts = [(-s, 0.0), (s * 0.7, 0.0), (0.0, s * 0.35), (-s * 1.4, s * 0.3), (-s * 1.4, -s * 0.3), (0.0, -s * 0.35)]
        k.polys([[(ca * r - sa * px, sa * r + ca * px, z + pz) for (px, pz) in pts]], ('shellY', 'coralP', 'fishS')[i % 3], (ca, sa, 0.0))
    for i in range(5):
        a = i / 5 * 2 * math.pi
        ca, sa, r = math.cos(a), math.sin(a), 0.626
        k.polys([[(ca * r - sa * 0.03, sa * r + ca * 0.03, 0.56), (ca * r + sa * 0.03, sa * r - ca * 0.03, 0.56), (ca * r + sa * 0.07, sa * r - ca * 0.07, 1.6),
                  (ca * r, sa * r, 1.65)]], 'leafK', (ca, sa, 0.0))
    k.rb(-0.2, 0.2, -0.856, -0.85 + EMB, 0.2, 0.4, 'paper', ch=0.0, ink=False)
    k.text('SPECIMEN 07', 0.04, 0.0, -0.861, 0.27, 'signK', face='y-', font='display', maxw=0.36)
    k.col(-0.75, 0.75, -0.75, 0.75, 0.0, 2.55)
    k.finish('Tank', ao=ao)
    k.begin()
    for i in range(3):
        x = -1.0 + i
        k.rb(x - 0.48, x + 0.48, -0.4, 0.4, 0.0, 2.0, 'shellW', ch=0.03)
        k.rb(x - 0.44, x + 0.44, -0.406, -0.4 + EMB, 0.1, 1.9, 'shellG', ch=0.0, ink=False)
        Q.handle(k, x + 0.34, 1.1, -0.406, 0.5, 'steel', vertical=True)
        k.rb(x - 0.2, x + 0.1, -0.41, -0.406 + EMB, 1.6, 1.72, 'signK', ch=0.0, ink=False)
        k.text('-80 C', 0.06, x - 0.05, -0.415, 1.63, 'scrG', face='y-', font='display', maxw=0.26)
        k.rb(x - 0.3, x + 0.2, -0.41, -0.406 + EMB, 1.3, 1.45, 'paper', ch=0.0, ink=False)
    k.col(-1.5, 1.5, -0.42, 0.4, 0.0, 2.0)
    k.finish('Freezers', ao=ao)
    k.begin()
    for i in range(2):
        x = -0.5 + i
        k.rb(x - 0.45, x + 0.45, -0.45, 0.45, 0.0, 2.1, 'signK', ch=0.02)
        k.rb(x - 0.41, x + 0.41, -0.456, -0.45 + EMB, 0.1, 2.0, 'steelD', ch=0.0, ink=False)
        for j in range(12):
            z = 0.2 + j * 0.15
            k.rb(x - 0.38, x + 0.38, -0.46, -0.456 + EMB, z, z + 0.1, 'deckD', ch=0.0, ink=False)
            k.rb(x - 0.34, x - 0.3, -0.466, -0.46 + EMB, z + 0.04, z + 0.06, 'scrG' if (i + j) % 4 else 'shellO', ch=0.0, ink=False)
    k.col(-1.0, 1.0, -0.46, 0.45, 0.0, 2.1)
    k.finish('Racks', ao=ao)
    k.begin()
    rnd = random.Random(1931)
    k.rb(-1.5, 1.5, -0.2, 0.4, 0.0, 2.1, 'shellG', ch=0.02)
    for i in range(3):
        x = -1.0 + i
        k.rb(x - 0.46, x + 0.46, -0.24, -0.2, 0.05, 2.05, 'shellTD', ch=0.0, ink=False)
        k.rb(x - 0.44, x + 0.44, -0.244, -0.24 + EMB, 0.08, 2.02, 'shellG', ch=0.0, ink=False)
        # a dive suit on its hanger, fins, a tank
        k.hullp([(x - 0.25, -0.3, 1.9), (x + 0.25, -0.3, 1.9), (x - 0.22, -0.32, 1.1), (x + 0.22, -0.32, 1.1), (x - 0.18, -0.3, 0.55), (x + 0.18, -0.3, 0.55),
                 (x, -0.42, 1.5)], 'signK' if i % 2 else 'shellBD')
        k.lathe([(0.1, 0.0), (0.12, 0.05), (0.12, 0.62), (0.06, 0.7)], 'shellO', seg=8, x=x + 0.3, y=-0.38, z=0.0)
        k.rbr(x - 0.25, -0.38, 0.25, 0.22, 0.08, 0.5, 'hazK', rot=(12, 0, 8), ch=0.01)
    k.col(-1.5, 1.5, -0.45, 0.4, 0.0, 2.1)
    k.finish('Lockers', ao=ao)


def floor_marks(k, ao):
    """floor paint (no collision, clear of the floor's joint lines): Inlay [4, 4] (a mosaic: a compass rose with a fish
    in the middle), HatchBox [3, 3], Walkway (run), Drain"""
    T = 0.014
    k.begin()
    k.cylr(0.0, 0.0, 0.0, 1.95, T, 'tileB', seg=24, ink=False)
    k.cylr(0.0, 0.0, T, 1.7, 0.004, 'tileW', seg=24, ink=False)
    for i in range(8):
        a = i / 8 * 2 * math.pi
        L = 1.6 if i % 2 == 0 else 1.1
        pts = [(0.0, 0.0), (math.cos(a + 0.18) * 0.4, math.sin(a + 0.18) * 0.4), (math.cos(a) * L, math.sin(a) * L), (math.cos(a - 0.18) * 0.4, math.sin(a - 0.18) * 0.4)]
        k.polys([[(x, y, T + 0.008) for (x, y) in pts]], 'tileG' if i % 2 else 'shellT', (0, 0, 1))
    k.polys([[(x, y, T + 0.012) for (x, y) in [(-0.5, 0.0), (0.0, 0.22), (0.35, 0.0), (0.0, -0.22)]]], 'shellO', (0, 0, 1))
    k.polys([[(x, y, T + 0.012) for (x, y) in [(-0.5, 0.0), (-0.75, 0.2), (-0.75, -0.2)]]], 'shellO', (0, 0, 1))
    k.finish('Inlay')
    k.begin()
    for (x0, x1, y0, y1) in ((-1.45, 1.45, -1.45, -1.33), (-1.45, 1.45, 1.33, 1.45), (-1.45, -1.33, -1.33, 1.33), (1.33, 1.45, -1.33, 1.33)):
        k.rb(x0, x1, y0, y1, 0.0, T + 0.004, 'hazY', ch=0.0, ink=False)
    for i in range(9):
        o = -2.0 + i * 0.5
        L = 2.66 * math.sqrt(2) - abs(o) * 1.0
        if L > 0.3:
            k.rbr(o * 0.7071, o * 0.7071, T / 2, 0.12, L - 0.15, T, 'hazY', rot=(0, 0, 45), ch=0.0, ink=False)
    k.finish('HatchBox')
    k.begin()
    k.rb(-0.5, 0.5, -0.5, 0.5, 0.0, T, 'tileG', ch=0.0, ink=False)
    for y in (-0.47, 0.47):
        k.rb(-0.5, 0.5, y - 0.03, y + 0.03, T, T + 0.004, 'shellT', ch=0.0, ink=False)
    k.rb(-0.1, 0.1, -0.1, 0.1, T, T + 0.004, 'tileB', ch=0.0, ink=False)
    k.cylr(0.0, 0.0, T + 0.004, 0.035, 0.003, 'lampC', seg=8, ink=False)
    k.finish('Walkway')
    k.begin()
    k.cylr(0.0, 0.0, 0.0, 0.32, T, 'steelD', seg=14, ink=False)
    for i in range(5):
        y = -0.2 + i * 0.1
        w = math.sqrt(max(0.0, 0.26 ** 2 - y ** 2))
        k.rb(-w, w, y - 0.02, y + 0.02, T, T + 0.006, 'steel', ch=0.0, ink=False)
    k.finish('Drain')
    floor_dress(k, ao)


def floor_dress(k, ao):
    """floor dressing laid over the deck plating ("@layer 0", walked over, no collision): Tiles_A / Tiles_B [4, 4] (a
    field of sea-green ceramic tiles in 1 m squares with their grout, a blue border; A with diamond insets at the
    joints, B with a round mosaic medallion), Grate [2, 2] (a service grating in its frame over the dark pit), Rug_A /
    Rug_B [3, 2] (a woven rug: border bands, a diamond motif, fringed ends)"""
    T = 0.014
    E = 1.995
    for v in ('A', 'B'):
        k.begin()
        k.rb(-E, E, -E, E, 0.0, T, 'tileG', ch=0.0, ink=False)
        B = 0.22
        for (x0, x1, y0, y1) in ((-E, E, -E, -E + B), (-E, E, E - B, E), (-E, -E + B, -E + B, E - B), (E - B, E, -E + B, E - B)):
            k.rb(x0, x1, y0, y1, T, T + 0.004, 'tileB', ch=0.0, ink=False)
        I = E - B
        # the grout: one flat shape, the cross joints split at the long ones (no two faces over each other)
        g, zg, us = 0.012, T + 0.003, (-1.0, 0.0, 1.0)
        quads = [[(-I, u - g, zg), (I, u - g, zg), (I, u + g, zg), (-I, u + g, zg)] for u in us]
        cuts = [-I] + [w for u in us for w in (u - g, u + g)] + [I]
        for u in us:
            for a, b in zip(cuts[0::2], cuts[1::2]):
                quads.append([(u - g, a, zg), (u + g, a, zg), (u + g, b, zg), (u - g, b, zg)])
        k.polys(quads, 'deckD', (0, 0, 1))
        if v == 'A':
            for x in (-1.0, 0.0, 1.0):
                for y in (-1.0, 0.0, 1.0):
                    s = 0.13 if (x, y) != (0.0, 0.0) else 0.22
                    c = 'shellT' if (x + y) % 2 == 0 else 'tileW'
                    k.polys([[(x + s, y, T + 0.008), (x, y + s, T + 0.008), (x - s, y, T + 0.008), (x, y - s, T + 0.008)]], c, (0, 0, 1))
        else:
            k.cylr(0.0, 0.0, T, 1.25, 0.006, 'tileB', seg=24, ink=False)
            k.cylr(0.0, 0.0, T + 0.006, 1.05, 0.004, 'tileW', seg=24, ink=False)
            for i in range(8):
                a = i / 8 * 2 * math.pi + math.pi / 8
                L = 0.95 if i % 2 == 0 else 0.6
                pts = [(0.0, 0.0), (math.cos(a + 0.22) * 0.28, math.sin(a + 0.22) * 0.28), (math.cos(a) * L, math.sin(a) * L), (math.cos(a - 0.22) * 0.28, math.sin(a - 0.22) * 0.28)]
                k.polys([[(x, y, T + 0.014) for (x, y) in pts]], 'shellT' if i % 2 == 0 else 'tileG', (0, 0, 1))
            k.cylr(0.0, 0.0, T + 0.017, 0.16, 0.004, 'shellO', seg=12, ink=False)
        k.finish('Tiles_' + v)
    # the service grating over its pit: a heavy frame, bearing bars, two cross bars, a lifting slot
    k.begin()
    G = 0.995
    k.rb(-G, G, -G, G, 0.0, 0.006, 'deckD', ch=0.0, ink=False)
    for (x0, x1, y0, y1) in ((-G, G, -G, -G + 0.08), (-G, G, G - 0.08, G), (-G, -G + 0.08, -G + 0.08, G - 0.08), (G - 0.08, G, -G + 0.08, G - 0.08)):
        k.rb(x0, x1, y0, y1, 0.006, T + 0.004, 'steelD', ch=0.0, ink=False)
    for i in range(10):
        y = -G + 0.16 + i * 0.185
        k.rb(-G + 0.085, G - 0.085, y - 0.016, y + 0.016, 0.006, T, 'steel', ch=0.0, ink=False)
    for x in (-0.33, 0.33):
        k.rb(x - 0.012, x + 0.012, -G + 0.085, G - 0.085, 0.009, T - 0.003, 'steelD', ch=0.0, ink=False)
    k.rb(0.55, 0.75, -0.06, 0.06, T + 0.003, T + 0.006, 'hazY', ch=0.0, ink=False)
    k.finish('Grate')
    # rugs: a field, two border bands, a diamond medallion with smaller diamonds either side, fringes
    for v, (fc, bc, mc) in (('A', ('fabB', 'fabO', 'paper')), ('B', ('fabO', 'woodD', 'fabB'))):
        k.begin()
        X0, Y0 = 1.38, 0.9
        k.rb(-X0, X0, -Y0, Y0, 0.0, 0.008, fc, ch=0.0, ink=False)
        for (b, c, z) in ((0.06, bc, 0.011), (0.2, mc, 0.013)):
            w = 0.07
            for (x0, x1, y0, y1) in ((-X0 + b, X0 - b, -Y0 + b, -Y0 + b + w), (-X0 + b, X0 - b, Y0 - b - w, Y0 - b),
                                     (-X0 + b, -X0 + b + w, -Y0 + b + w, Y0 - b - w), (X0 - b - w, X0 - b, -Y0 + b + w, Y0 - b - w)):
                k.rb(x0, x1, y0, y1, 0.008, z, c, ch=0.0, ink=False)
        k.polys([[(0.62, 0.0, 0.013), (0.0, 0.46, 0.013), (-0.62, 0.0, 0.013), (0.0, -0.46, 0.013)]], bc, (0, 0, 1))
        k.polys([[(0.34, 0.0, 0.016), (0.0, 0.25, 0.016), (-0.34, 0.0, 0.016), (0.0, -0.25, 0.016)]], mc, (0, 0, 1))
        for s in (-1, 1):
            x = s * 0.88
            k.polys([[(x + 0.16, 0.0, 0.013), (x, 0.2, 0.013), (x - 0.16, 0.0, 0.013), (x, -0.2, 0.013)]], mc, (0, 0, 1))
            for i in range(9):
                y = -0.8 + i * 0.2
                k.rb(*sorted((s * X0, s * (X0 + 0.09))), y - 0.025, y + 0.025, 0.0, 0.004, mc, ch=0.0, ink=False)
        k.finish('Rug_' + v)


def build(k, ao):
    spine(k, ao)
    pod(k, ao)
    cafe(k, ao)
    tables(k, ao)
    planter(k, ao)
    aquarium(k, ao)
    small_props(k, ao)
    moon_pool(k, ao)
    sub(k, ao)
    lab(k, ao)
    floor_marks(k, ao)
