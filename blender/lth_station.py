"""kit-lighthouse: the light station's buildings and props. The lighthouse (landmark: a granite plinth and the stair
house at the foot with its door, the tapering tower in courses with its windows in stone surrounds, the corbelled
gallery and its railing, the lantern with its astragals open on the great lens, the verdigris dome, ventilator and
vane), the keepers' cottages, the store, the fog signal house and its horns, the battery's casemate (an underground
room: the vaulted brick chamber behind its arched doorway, shell racks and a lamp niche inside, the turfed mound over
it), the gun pit and its cannon, the signal mast, rock outcrops, gorse, the upturned boat, the creels, the cistern,
the stone bench."""
import math
import random

import nm_kit as N
import nm58_kit as X
import upgrade_shapes_e as UE
from nm_kit import EMB
import upt_city as U

LEAF = UE.leafcol('turfL', 'turf', 'turf2')
GORSE = UE.leafcol('gorse', 'turf2', 'turf2')
HEATH = UE.leafcol('heather', 'turf2', 'earth')


# ================================================================ the lighthouse (10 x 10)
def lighthouse(k, ao):
    k.begin()
    rnd = random.Random(3)
    # the octagonal plinth and its steps
    k.lathe([(0.0, 0.0), (3.25, 0.0), (3.25, 0.5), (3.15, 0.6), (0.0, 0.6)], 'graniteD', seg=8, a0=math.pi / 8)
    for (a, b) in (((-3.0, 3.0), (-1.25, 1.25)), ((-1.25, 1.25), (-3.0, 3.0)), ((-2.2, 2.2), (-2.2, 2.2))):
        k.wcol(a[0], a[1], b[0], b[1], 0.0, 0.6)
    # the tower: courses of granite tapering up, a proud band every few courses
    prof = []
    H0, H1, R0, R1 = 0.6, 24.0, 2.6, 1.75
    nb = 10
    for i in range(nb + 1):
        z = H0 + (H1 - H0) * i / nb
        r = R0 + (R1 - R0) * (i / nb) ** 0.85
        prof.append((r, z))
        if 0 < i < nb:
            prof.append((r + 0.05, z + 0.02))
            prof.append((r + 0.05, z + 0.16))
            prof.append((r - 0.003, z + 0.18))
    prof = [(R0 + 0.08, H0), (R0 + 0.08, H0 + 0.5), (R0, H0 + 0.55)] + prof[1:]
    k.lathe(prof + [(0.0, H1)], lambda i: 'graniteL' if (i - 3) % 4 in (1, 2) else 'granite', seg=16)

    def rad(z):
        t = (z - H0) / (H1 - H0)
        return R0 + (R1 - R0) * max(0.0, t) ** 0.85
    # windows up the tower's front, in stone surrounds
    for z in (6.5, 11.5, 16.0, 20.0):
        r = rad(z)
        y = -r - 0.06
        k.rb(-0.42, 0.42, y - 0.06, y + 0.3, z - 0.75, z + 0.85, 'graniteL', ch=0.03)
        k.rb(-0.3, 0.3, y - 0.064, y - 0.058, z - 0.62, z + 0.72, 'glassD', ch=0.0, ink=False)
        U.frame4(k, -0.3, 0.3, z - 0.62, z + 0.72, y - 0.064, 0.035, 0.02, 'lime')
        k.rb(-0.012, 0.012, y - 0.08, y - 0.064, z - 0.62, z + 0.72, 'lime', ch=0.0, ink=False)
        k.rb(-0.5, 0.5, y - 0.16, y + 0.1, z - 0.85, z - 0.75, 'graniteL', ch=0.015)
    # the corbelled gallery, its deck and railing
    k.lathe([(R1 - 0.02, H1 - 0.6), (R1 + 0.15, H1 - 0.45), (R1 + 0.3, H1 - 0.2), (R1 + 0.55, H1), (R1 + 0.7, H1 + 0.05), (R1 + 0.7, H1 + 0.22),
             (0.0, H1 + 0.22)], 'graniteL', seg=16)
    G = H1 + 0.22
    k.wcol(-1.6, 1.6, -1.6, 1.6, G - 0.3, G)
    for i in range(16):
        a = i / 16 * 2 * math.pi
        k.tube([(math.cos(a) * 2.35, math.sin(a) * 2.35, G), (math.cos(a) * 2.38, math.sin(a) * 2.38, G + 1.05)], 0.02, 'iron', seg=5, ink=False)
    X.ring(k, 0.0, 0.0, G + 1.05, 2.38, 0.03, 'iron', seg=24, tseg=4)
    X.ring(k, 0.0, 0.0, G + 0.55, 2.37, 0.015, 'iron', seg=24, tseg=3, ink=False)
    # the lantern: pedestal, astragals open on the lens, the dome, ventilator, vane
    L0 = G
    k.lathe([(0.0, 0.0), (1.55, 0.0), (1.55, 0.85), (1.6, 0.9), (0.0, 0.9)], 'iron', seg=12, z=L0, a0=math.pi / 12)
    k.rb(-0.4, 0.4, -1.62, -1.5, L0 + 0.05, L0 + 0.8, 'tar', ch=0.01, ink=False)
    gz0, gz1 = L0 + 0.9, L0 + 2.9
    for i in range(12):
        a = i / 12 * 2 * math.pi
        k.tube([(math.cos(a) * 1.5, math.sin(a) * 1.5, gz0), (math.cos(a) * 1.5, math.sin(a) * 1.5, gz1)], 0.035, 'iron', seg=5, ink=False)
        b = a + 2 * math.pi / 12
        k.tube([(math.cos(a) * 1.49, math.sin(a) * 1.49, gz0 + 0.05), (math.cos(b) * 1.49, math.sin(b) * 1.49, gz1 - 0.05)], 0.012, 'iron', seg=5, ink=False)
    X.ring(k, 0.0, 0.0, gz0 + 1.0, 1.5, 0.02, 'iron', seg=12, tseg=3, ink=False)
    # the lens: tiered prism rings round the bull's eye
    lp = [(0.0, gz0 + 0.1), (0.35, gz0 + 0.12)]
    for j in range(7):
        z = gz0 + 0.25 + j * 0.22
        lp += [(0.62 - 0.02 * abs(j - 3), z), (0.7 - 0.03 * abs(j - 3), z + 0.11)]
    lp += [(0.4, gz0 + 1.95), (0.0, gz0 + 2.0)]
    k.lathe(lp, lambda i: 'lens' if i % 2 else 'brass', seg=12, rib=(6, 0.06))
    k.lathe([(0.0, 0.0), (0.4, 0.0), (0.38, 0.08), (0.0, 0.1)], 'brass', seg=10, z=gz0)
    k.lathe([(1.62, 0.0), (1.66, 0.06), (1.4, 0.45), (0.9, 0.9), (0.4, 1.12), (0.25, 1.15), (0.25, 1.3), (0.0, 1.32)], 'copper', seg=12, z=gz1,
            a0=math.pi / 12)
    k.lathe([(0.0, 0.0), (0.22, 0.04), (0.28, 0.2), (0.22, 0.36), (0.08, 0.42), (0.06, 0.5), (0.0, 0.52)], 'copper', seg=10, z=gz1 + 1.3)
    vz = gz1 + 1.82
    k.cylr(0.0, 0.0, vz, 0.018, 1.0, 'iron', seg=5, ink=False)
    k.push(0.0, 0.0, 30, z=vz + 0.75)
    N.side_poly(k, [(-0.55, -0.04), (0.35, -0.04), (0.35, -0.1), (0.6, 0.0), (0.35, 0.1), (0.35, 0.04), (-0.55, 0.04), (-0.65, 0.12), (-0.48, 0.0),
                    (-0.65, -0.12)], -0.008, 0.008, 'iron')
    k.pop()
    for (dx, dy) in ((0.3, 0.0), (-0.3, 0.0), (0.0, 0.3), (0.0, -0.3)):
        k.tube([(0.0, 0.0, vz + 0.45), (dx, dy, vz + 0.45)], 0.008, 'iron', seg=4, ink=False)
    k.text('N', 0.12, 0.0, 0.34, vz + 0.4, 'iron', face='y+', font='display')
    # the stair house at the foot (the front, -Y): granite walls, the slate roof, the door, its steps, the plaque
    k.rb(-1.6, 1.6, -3.9, -1.8, 0.004, 3.6, 'granite', ch=0.04)
    for z in (1.6, 2.6):
        k.rb(-1.62, 1.62, -3.92, -1.85, z, z + 0.05, 'graniteD', ch=0.0, ink=False)
    k.prism([(-4.1, 3.6), (-1.8, 4.9), (-1.8, 5.0), (-4.15, 3.7)], -1.75, 1.75, 'slate')
    k.rb(-1.74, 1.74, -4.15, -1.8, 3.55, 3.65, 'graniteL', ch=0.02, ink=False)
    U.frame4(k, -0.55, 0.55, 0.62, 2.6, -3.92, 0.1, 0.06, 'graniteL')
    k.rb(-0.55, 0.55, -3.93, -3.9, 0.62, 2.6, 'redOx', ch=0.004, ink=False)
    for (za, zb) in ((0.8, 1.55), (1.7, 2.45)):
        for (xa, xb) in ((-0.45, -0.04), (0.04, 0.45)):
            k.rb(xa, xb, -3.95, -3.93, za, zb, 'redOx', ch=0.006, ink=False)
    k.lathe([(0.0, 0.0), (0.03, 0.0), (0.035, 0.02), (0.0, 0.03)], 'brass', seg=8, x=0.32, y=-3.955, z=1.6, rot=(90, 0, 0), ink=False)
    for j in range(3):
        w = 0.9 - 0.05 * j
        ya, yb = -4.6 + j * 0.24, (-4.6 + (j + 1) * 0.24 if j < 2 else -3.9)
        k.rb(-w, w, ya, yb, 0.0, 0.2 * (j + 1), 'graniteD', ch=0.02)
        k.wcol(-w, w, ya, yb, 0.0, 0.2 * (j + 1))
    k.rb(-0.45, 0.45, -3.96, -3.92, 2.85, 3.3, 'brass', ch=0.008, ink=False)
    k.text('1858', 0.16, 0.0, -3.965, 2.95, 'tar', face='y-', font='display')
    k.col(-1.6, 1.6, -3.9, -1.8, 0.0, 3.6)
    for (a, b) in (((-2.6, 2.6), (-1.1, 1.1)), ((-1.1, 1.1), (-2.6, 2.6)), ((-1.85, 1.85), (-1.85, 1.85))):
        k.col(a[0], a[1], b[0], b[1], 0.6, H1)
    k.finish('Landmark_Lighthouse', ao=ao)


# ================================================================ buildings
def _window(k, x0, x1, z0, z1, yf, frame='lime', sill='graniteL'):
    """a sash window set deep in the wall: a dressed granite surround standing 0.14 m proud (the reveal's depth), the
    pane back at the wall, the painted sash (stiles, meeting rail, glazing bars), the lintel and the projecting sill"""
    d = 0.14
    for (a, b, c0, c1) in ((x0 - 0.12, x0, z0 - 0.07, z1 + 0.1), (x1, x1 + 0.12, z0 - 0.07, z1 + 0.1)):   # into the sill and the lintel
        k.rb(a, b, yf - d, yf + 0.004, c0, c1, 'graniteL', ch=0.012, ink=False)
    k.rb(x0 - 0.16, x1 + 0.16, yf - d - 0.02, yf + 0.008, z1 + 0.04, z1 + 0.22, 'granite', ch=0.015)
    k.rb(x0 - 0.1, x1 + 0.1, yf - d - 0.06, yf + 0.012, z0 - 0.1, z0 - 0.04, sill, ch=0.012, ink=False)
    k.rb(x0 + 0.004, x1 - 0.004, yf - 0.006, yf, z0 + 0.004, z1 - 0.004, 'glassD', ch=0.0, ink=False)
    U.frame4(k, x0 + 0.004, x1 - 0.004, z0 + 0.004, z1 - 0.004, yf - 0.006, 0.045, 0.03, frame)
    xm = (x0 + x1) / 2
    zm = (z0 + z1) / 2
    k.rb(x0 + 0.049, x1 - 0.049, yf - 0.05, yf - 0.013, zm - 0.022, zm + 0.022, frame, ch=0.0, ink=False)
    k.rb(xm - 0.012, xm + 0.012, yf - 0.03, yf - 0.017, z0 + 0.049, z1 - 0.049, frame, ch=0.0, ink=False)


def cottages(k, ao):
    """Cottages (12 x 6): the keepers' terrace of three whitewashed cottages: granite plinth and quoins, the slate
    roof, three chimney stacks with their pots, each cottage's door (green, red, ochre) under its little gabled porch,
    sash windows, a skylight, a rain barrel, a bench by the door"""
    k.begin()
    rnd = random.Random(5)
    L, Y0, Y1, H = 5.6, -1.5, 2.4, 3.0
    k.rb(-L, L, Y0, Y1, 0.0, 0.35, 'granite', ch=0.03)
    k.rb(-L + 0.05, L - 0.05, Y0 + 0.05, Y1 - 0.05, 0.35, H, 'lime', ch=0.02)
    for x in (-L, -L / 3, L / 3, L):
        for j in range(5):
            z = 0.35 + j * 0.53
            w = 0.36 if j % 2 else 0.24
            k.rb(x - w / 2, x + w / 2, Y0 - 0.02, Y0 + 0.04, z, z + 0.48, 'graniteL', ch=0.015, ink=False)
    k.prism([(Y0 - 0.3, H - 0.05), ((Y0 + Y1) / 2, H + 2.0), (Y1 + 0.3, H - 0.05), (Y1 + 0.3, H - 0.15), ((Y0 + Y1) / 2, H + 1.9), (Y0 - 0.3, H - 0.15)],
            -L - 0.25, L + 0.25, 'slate')
    k.prism([((Y0 + Y1) / 2 - 0.12, H + 1.9), ((Y0 + Y1) / 2, H + 2.08), ((Y0 + Y1) / 2 + 0.12, H + 1.9)], -L - 0.24, L + 0.24, 'slateD', ink=False)
    for x in (-L, -L / 3, L / 3, L):
        x = max(-L + 0.4, min(L - 0.4, x))
        yc = (Y0 + Y1) / 2
        k.rb(x - 0.35, x + 0.35, yc - 0.3, yc + 0.3, H + 1.2, H + 2.9, 'granite', ch=0.03)
        k.rb(x - 0.4, x + 0.4, yc - 0.35, yc + 0.35, H + 2.9, H + 3.0, 'graniteL', ch=0.02, ink=False)
        for dx in (-0.15, 0.15):
            k.lathe([(0.07, 0.0), (0.08, 0.05), (0.06, 0.25), (0.075, 0.3), (0.0, 0.32)], 'brick', seg=6, x=x + dx, y=yc, z=H + 3.0, ink=False)
    for i, (xc, dc) in enumerate(((-L * 2 / 3, 'doorG'), (0.0, 'redOx'), (L * 2 / 3, 'ochre'))):
        dx = xc - 0.55
        U.frame4(k, dx - 0.42, dx + 0.42, 0.35, 2.2, Y0, 0.08, 0.05, 'graniteL')
        k.rb(dx - 0.42, dx + 0.42, Y0 - 0.03, Y0 + 0.01, 0.35, 2.2, dc, ch=0.004, ink=False)
        for (za, zb) in ((0.5, 1.2), (1.35, 2.05)):
            k.rb(dx - 0.34, dx + 0.34, Y0 - 0.05, Y0 - 0.03, za, zb, dc, ch=0.008, ink=False)
        k.lathe([(0.0, 0.0), (0.03, 0.0), (0.035, 0.02), (0.0, 0.03)], 'brass', seg=8, x=dx + 0.28, y=Y0 - 0.05, z=1.25, rot=(90, 0, 0), ink=False)
        # the porch: a little gabled slate hood with its bargeboards
        gab = [(dx - 0.66, 2.33), (dx - 0.62, 2.3), (dx - 0.3, 2.47), (dx, 2.63), (dx + 0.3, 2.47), (dx + 0.62, 2.3), (dx + 0.66, 2.33), (dx + 0.6, 2.38),
               (dx + 0.3, 2.55), (dx, 2.72), (dx - 0.3, 2.55), (dx - 0.6, 2.38)]
        N.side_poly(k, gab, Y0 - 0.9, Y0 + 0.002, 'slate')
        N.side_poly(k, [(dx - 0.5, 2.36), (dx, 2.6), (dx + 0.5, 2.36)], Y0 - 0.92, Y0 - 0.9, 'lime', ink=False)
        for s in (-1, 1):
            k.tube([(dx + s * 0.55, Y0, 2.0), (dx + s * 0.55, Y0 - 0.85, 2.38)], 0.025, 'woodD', seg=5, ink=False)
        k.rb(dx - 0.6, dx + 0.6, Y0 - 0.55, Y0, 0.0, 0.18, 'graniteD', ch=0.02)
        _window(k, xc + 0.35, xc + 1.15, 1.0, 2.3, Y0)
        # the skylight in the roof
        yc = Y0 + 0.9
        zc = H + 0.62
        k.rbr(xc + 0.6, yc, zc, 0.6, 0.06, 0.5, 'iron', rot=(-62, 0, 0), ch=0.01, ink=False)
        k.rbr(xc + 0.6, yc - 0.03, zc + 0.016, 0.5, 0.02, 0.4, 'glassD', rot=(-62, 0, 0), ch=0.0, ink=False)
    # the back: windows
    for xc in (-L * 2 / 3, 0.0, L * 2 / 3):
        k.push(0, 0, 180)
        _window(k, -xc - 0.4, -xc + 0.4, 1.1, 2.2, -Y1)
        k.pop()
    # the cast-iron gutters along both eaves on their brackets, a downpipe at each end
    for (yg, s) in ((Y0 - 0.38, -1), (Y1 + 0.38, 1)):
        k.lathe([(0.0, -L - 0.2), (0.07, -L - 0.2), (0.075, L + 0.2), (0.0, L + 0.2)], 'iron', seg=6, x=0.0, y=yg, z=H - 0.12, rot=(0, 90, 0), ink=False)
        for x in (-L + 0.4, -L / 3, L / 3, L - 0.4):
            k.rb(x - 0.015, x + 0.015, *sorted((yg, yg - s * 0.36)), H - 0.2, H - 0.16, 'iron', ch=0.0, ink=False)
        for x in (-L - 0.12, L + 0.12):
            k.tube([(x, yg, H - 0.14), (x, yg - s * 0.3, H - 0.4), (x, yg - s * 0.36, H - 0.6), (x, yg - s * 0.36, 0.1)], 0.035, 'iron', seg=6, ink=False)
    # a rain barrel and a bench
    N.barrel(k, L - 0.3, Y0 - 0.45, 0.32, 0.9, 'wood', 'iron', lid='woodD')
    k.tube([(L - 0.3, Y0 - 0.05, H - 0.1), (L - 0.3, Y0 - 0.2, H - 0.1), (L - 0.3, Y0 - 0.2, 0.9)], 0.03, 'iron', seg=5, ink=False)
    k.rb(-3.5, -2.5, Y0 - 0.5, Y0 - 0.15, 0.42, 0.48, 'woodD', ch=0.01)
    for x in (-3.4, -2.6):
        k.rb(x - 0.05, x + 0.05, Y0 - 0.48, Y0 - 0.17, 0.0, 0.42, 'graniteD', ch=0.0, ink=False)
    k.col(-L, L, Y0, Y1, 0.0, 3.4)
    k.col(L - 0.65, L + 0.05, Y0 - 0.8, Y0, 0.0, 0.95)
    k.finish('Cottages', ao=ao)


def store(k, ao):
    """Store (5 x 4): a granite store with a slate roof, the tarred plank door on strap hinges, a slit window, barrels
    and a coal heap against its wall, a coil of rope on a peg"""
    k.begin()
    rnd = random.Random(7)
    L, Y0, Y1, H = 1.9, -1.0, 1.4, 2.4
    k.rb(-L, L, Y0, Y1, 0.0, H, 'granite', ch=0.04)
    for z in (0.6, 1.2, 1.8):
        k.rb(-L - 0.01, L + 0.01, Y0 - 0.01, Y1 + 0.01, z, z + 0.04, 'graniteD', ch=0.006, ink=False)
    k.prism([(Y0 - 0.25, H - 0.05), ((Y0 + Y1) / 2, H + 1.0), (Y1 + 0.25, H - 0.05), (Y1 + 0.25, H - 0.13), ((Y0 + Y1) / 2, H + 0.92),
             (Y0 - 0.25, H - 0.13)], -L - 0.2, L + 0.2, 'slate')
    N.side_poly(k, [(-L, H), (L, H), (0.0, H + 0.95)], (Y0 + Y1) / 2 - 0.01, (Y0 + Y1) / 2 + 0.01, 'granite', ink=False)
    for i in range(5):
        x = -0.7 + i * 0.28
        k.rb(x + 0.005, x + 0.275, Y0 - 0.05, Y0 + 0.002, 0.05, 2.0, 'tar', ch=0.01, ink=i == 0)
    for z in (0.4, 1.6):
        k.rb(-0.7, 0.55, Y0 - 0.07, Y0 - 0.05, z, z + 0.07, 'iron', ch=0.004, ink=False)
    U.frame4(k, 0.95, 1.25, 1.3, 1.9, Y0, 0.05, 0.03, 'graniteL')
    k.rb(0.95, 1.25, Y0 - 0.004, Y0, 1.3, 1.9, 'glassD', ch=0.0, ink=False)
    for i, (x, y) in enumerate(((-1.45, Y0 - 0.5), (-0.8, Y0 - 0.56))):
        N.barrel(k, x, y, 0.3, 0.85, 'wood' if i else 'woodD', 'iron', lid='woodD')
    X.crag(k, rnd, (1.4, Y0 - 0.6, -0.05), 0.55, 0.45, 0.5, ('coal', 'coal', 'tar'), rings=3, n=9)
    X.coil(k, -1.6, Y0 - 0.06, 1.5, 0.18, 0.02, 'rope', turns=4)
    k.col(-L, L, Y0, Y1, 0.0, H + 0.5)
    k.col(-1.75, -0.6, Y0 - 0.9, Y0, 0.0, 0.9)
    k.col(0.9, 1.95, Y0 - 1.1, Y0, 0.0, 0.5)
    k.finish('Store', ao=ao)


def foghorn(k, ao):
    """Foghorn (6 x 5): the fog signal house: a whitewashed engine house with a granite plinth and a flat roof behind
    its parapet, the two great horns on the roof turned seaward (+Y), the air receiver on its cradle, the stack"""
    k.begin()
    rnd = random.Random(11)
    L, Y0, Y1, H = 2.3, -1.6, 1.4, 3.2
    k.rb(-L, L, Y0, Y1, 0.0, 0.4, 'granite', ch=0.03)
    k.rb(-L + 0.05, L - 0.05, Y0 + 0.05, Y1 - 0.05, 0.4, H, 'lime', ch=0.02)
    k.rb(-L - 0.05, L + 0.05, Y0, Y1, H, H + 0.35, 'graniteL', ch=0.03)
    U.frame4(k, -0.5, 0.5, 0.48, 2.3, Y0 + 0.05, 0.08, 0.05, 'graniteL')
    k.rb(-0.5, 0.5, Y0 + 0.02, Y0 + 0.05, 0.48, 2.3, 'doorG', ch=0.0, ink=False)
    for xc in (-1.5, 1.5):
        _window(k, xc - 0.35, xc + 0.35, 1.2, 2.3, Y0 + 0.05)
    k.text('FOG SIGNAL', 0.22, 0.0, Y0 - 0.002, 2.6, 'tar', face='y-', font='display', maxw=2.6)
    # the horns: trumpets on a turntable pedestal
    for s in (-1, 1):
        x = s * 0.9
        k.lathe([(0.0, 0.0), (0.3, 0.0), (0.3, 0.1), (0.15, 0.2), (0.12, 0.7), (0.0, 0.72)], 'iron', seg=10, x=x, y=0.0, z=H + 0.35)
        k.lathe([(0.12, 0.0), (0.13, 0.6), (0.18, 1.2), (0.3, 1.7), (0.55, 2.0), (0.62, 2.04), (0.55, 2.06)], lambda i: 'brass' if i < 4 else 'iron', seg=12,
                x=x, y=-0.4, z=H + 1.0, rot=(-80, 0, 0), caps=False)
        k.lathe([(0.0, 0.0), (0.18, 0.0), (0.2, 0.12), (0.0, 0.14)], 'brass', seg=10, x=x, y=-0.5, z=H + 1.0, rot=(-80, 0, 0), ink=False)
    # the air receiver
    k.push(-1.2, Y0 - 0.65, 0)
    k.lathe([(0.0, 0.0), (0.32, 0.06), (0.36, 0.2), (0.36, 1.5), (0.32, 1.64), (0.0, 1.7)], 'iron', seg=12, x=0.0, y=0.0, z=0.45, rot=(0, 90, 0))
    for x in (0.3, 1.4):
        k.rb(x - 0.06, x + 0.06, -0.3, 0.3, 0.0, 0.3, 'graniteD', ch=0.02)
    k.tube([(1.0, 0.0, 0.8), (1.0, 0.0, 1.2), (1.0, 0.55, 1.2)], 0.03, 'iron', seg=5, ink=False)
    X.gauge(k, 0.5, 0.95, -0.36, 0.06, 'brass', 'white', 'tar')
    k.pop()
    k.rb(L - 0.8, L - 0.4, Y1 - 0.6, Y1 - 0.2, H + 0.35, H + 2.0, 'brick', ch=0.02)
    k.col(-L, L, Y0, Y1, 0.0, H + 0.4)
    k.col(-1.35, 0.6, Y0 - 1.0, Y0, 0.0, 0.85)
    k.finish('Foghorn', ao=ao)


def vault(k, ao):
    """Vault (8 x 6): the battery's casemate, an underground room: the turfed mound over it, the granite face with its
    arched doorway and the iron gate swung open, the painted number; inside, the brick barrel vault, the flagged floor,
    shell racks, cartridge boxes, a lamp in its glazed niche"""
    k.begin()
    rnd = random.Random(13)
    Y0, Y1, Wd, ZS, R = -2.0, 2.6, 2.0, 1.8, 2.0
    # the mound: earth and turf over the vault (no outline: it is walked inside)
    pts = []
    for i in range(9):
        x = -4.0 + i
        for (y, z) in ((Y0 - 0.1, 0.0), (Y0 - 0.1, 2.0 + 0.4 * math.cos(x / 4 * math.pi / 2)), (Y0 + 1.0, 4.3), (Y1 - 0.4, 4.3), (Y1 + 0.4, 0.0)):
            jit = 0 if z == 0 else rnd.uniform(-0.15, 0.15)
            pts.append((x, y, -0.02 if z == 0 else max(0.0, z + jit - 0.25 * abs(x) ** 1.2)))
    UE.hull(k, pts, lambda f: 'turf' if f.normal.z > 0.55 else ('turf2' if f.normal.z > 0.2 else 'earth'), ink=False)
    for i in range(5):
        UE.clump(k, rnd, (rnd.uniform(-3, 3), rnd.uniform(-0.5, 1.5), 3.6 + rnd.uniform(0, 0.4)), rnd.uniform(0.3, 0.5), HEATH if i % 2 else GORSE, lobes=2, n=7,
                 flat=0.6, ink=False)
    # the face: granite with the arched doorway
    pts = [(-3.2, 0.0), (-3.2, 3.4), (-2.6, 3.9), (2.6, 3.9), (3.2, 3.4), (3.2, 0.0), (1.0, 0.0), (1.0, 2.0)]
    for i in range(1, 8):
        a = math.pi * i / 8
        pts.append((math.cos(a) * 1.0, 2.0 + math.sin(a) * 1.0))
    pts += [(-1.0, 2.0), (-1.0, 0.0)]
    N.side_poly(k, pts, Y0 - 0.25, Y0 + 0.15, U.zcol([(0.4, 'graniteD'), (99, 'granite')]))
    ring = [(math.cos(math.pi * i / 8) * 1.25, 2.0 + math.sin(math.pi * i / 8) * 1.25) for i in range(9)]
    ring += [(math.cos(math.pi * i / 8) * 1.02, 2.0 + math.sin(math.pi * i / 8) * 1.02) for i in range(8, -1, -1)]
    N.side_poly(k, ring, Y0 - 0.3, Y0 - 0.25, 'graniteL', ink=False)
    k.rb(-3.3, 3.3, Y0 - 0.32, Y0 + 0.2, 3.9, 4.1, 'graniteL', ch=0.03)
    k.rb(-0.75, 0.75, Y0 - 0.33, Y0 - 0.3, 3.35, 3.7, 'white', ch=0.0, ink=False)
    k.text('MAGAZINE', 0.2, 0.0, Y0 - 0.335, 3.43, 'tar', face='y-', font='display', maxw=1.4)
    # the iron gate swung open against the face
    for z in (0.1, 1.1, 2.0):
        k.tube([(1.05, Y0 - 0.28, z), (1.05, Y0 - 1.2, z)], 0.02, 'iron', seg=4, ink=False)
    for i in range(5):
        y = Y0 - 0.32 - i * 0.22
        k.tube([(1.05, y, 0.05), (1.05, y, 2.25)], 0.012, 'iron', seg=4, ink=False)
    # inside: the barrel vault (faces turned inward), the walls, the floor
    n = 10
    q = []
    for i in range(n):
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
        q.append([(math.cos(a0) * Wd, Y0 + 0.15, ZS + math.sin(a0) * R), (math.cos(a1) * Wd, Y0 + 0.15, ZS + math.sin(a1) * R),
                  (math.cos(a1) * Wd, Y1, ZS + math.sin(a1) * R), (math.cos(a0) * Wd, Y1, ZS + math.sin(a0) * R)])
    for j, quad in enumerate(q):
        c = 'brick' if j % 2 else 'brickD'
        xm = sum(p[0] for p in quad) / 4
        zm = sum(p[2] for p in quad) / 4
        k.polys([quad], c, (-xm, 0, -(zm - ZS)))
    for s in (-1, 1):
        k.polys([[(s * Wd, Y0 + 0.15, 0.0), (s * Wd, Y1, 0.0), (s * Wd, Y1, ZS), (s * Wd, Y0 + 0.15, ZS)]], 'brickD', (-s, 0, 0))
    back = [(math.cos(math.pi * i / n) * Wd, Y1, ZS + math.sin(math.pi * i / n) * R) for i in range(n + 1)] + [(-Wd, Y1, 0.0), (Wd, Y1, 0.0)]
    k.polys([back], 'brick', (0, -1, 0))
    k.polys([[(-Wd, Y0 + 0.15, 0.012), (Wd, Y0 + 0.15, 0.012), (Wd, Y1, 0.012), (-Wd, Y1, 0.012)]], 'graniteD', (0, 0, 1))
    k.polys([[(-Wd + 0.05 + 0.6 * i, Y0 + 0.2, 0.015), (-Wd + 0.6 * i + 0.6, Y0 + 0.2, 0.015), (-Wd + 0.6 * i + 0.6, Y1 - 0.05, 0.015),
              (-Wd + 0.05 + 0.6 * i, Y1 - 0.05, 0.015)] for i in range(0, 7, 2)], 'granite', (0, 0, 1))
    # shell racks along the side walls, cartridge boxes, the lamp niche
    for s in (-1, 1):
        x = s * (Wd - 0.3)
        for z in (0.5, 1.15):
            k.rb(x - 0.28, x + 0.28, Y0 + 0.8, Y1 - 0.4, z, z + 0.05, 'wood', ch=0.008, ink=False)
        for y in (Y0 + 0.85, Y1 - 0.45):
            k.rb(x - 0.31, x + 0.31, y - 0.04, y + 0.04, 0.0, 1.25, 'woodD', ch=0.008, ink=False)
        for j in range(5):
            y = Y0 + 1.1 + j * 0.55
            for z in (0.55, 1.2):
                k.lathe([(0.0, 0.0), (0.09, 0.0), (0.09, 0.34), (0.06, 0.44), (0.0, 0.5)], 'brass' if z < 1 else 'iron', seg=8, x=x, y=y, z=z, ink=False)
    for (x, y) in ((0.6, Y1 - 0.5), (-0.5, Y1 - 0.45)):
        N.crate(k, x - 0.3, x + 0.3, y - 0.2, y + 0.2, 0.0, 0.4, 'wood', 'woodD', 'iron', planks=3, slats=False)
    k.rb(-0.3, 0.3, Y1 - 0.02, Y1 + 0.001, 1.2, 1.7, 'glassD', ch=0.0, ink=False)
    U.frame4(k, -0.3, 0.3, 1.2, 1.7, Y1 - 0.02, 0.04, 0.03, 'brass')
    N.lamp_fixture(k, 0.0, Y1 - 0.12, 1.3, 'brass', 'glass', kind='lantern', s=1.1)
    # collision: the mound's flanks, the back, the roof over the room, the face either side of the door
    for s in (-1, 1):
        k.col(*sorted((s * Wd, s * 4.0)), Y0 - 0.3, Y1 + 0.4, 0.0, 4.3)
        k.col(*sorted((s * 1.0, s * Wd)), Y0 - 0.3, Y0 + 0.15, 0.0, 4.3)
    k.col(-Wd, Wd, Y1, Y1 + 0.4, 0.0, 4.3)
    k.col(-Wd, Wd, Y0 - 0.3, Y1, 3.0, 4.3)
    k.finish('Vault', ao=ao)


def gun_pit(k, ao):
    """GunPit (8 x 8): a gun emplacement: an octagonal granite parapet open to the rear, the iron racer ring, the old
    muzzle-loader on its traversing slide and carriage, a stack of shot, a rammer"""
    k.begin()
    rnd = random.Random(17)
    R = 3.4
    for i in range(8):
        if i == 6:
            continue
        a = (i + 0.5) / 8 * 2 * math.pi
        L = 2 * R * math.tan(math.pi / 8)
        k.rbr(math.cos(a) * R, math.sin(a) * R, 0.5 + 0.004 * (i % 2), 0.6, L + 0.02, 1.0, 'granite', rot=(0, 0, math.degrees(a)), ch=0.04)
        k.rbr(math.cos(a) * (R - 0.02), math.sin(a) * (R - 0.02), 1.04 + 0.006 * (i % 2), 0.7, L + 0.1, 0.1, 'graniteL', rot=(0, 0, math.degrees(a)), ch=0.02,
              ink=False)
        # the parapet's collision: small boxes strung along the slanted wall (one box per segment would stand out of it)
        for t in (-1.18, -0.71, -0.24, 0.24, 0.71, 1.18):
            cx, cy = math.cos(a) * R - math.sin(a) * t, math.sin(a) * R + math.cos(a) * t
            k.col(cx - 0.275, cx + 0.275, cy - 0.275, cy + 0.275, 0.0, 1.1)
    X.ring(k, 0.0, 0.0, 0.02, 1.6, 0.04, 'iron', seg=20, tseg=3, ink=False)
    # the carriage on its slide, the gun
    k.push(0.0, 0.0, 15)
    for s in (-1, 1):
        k.rb(s * 0.35 - 0.08, s * 0.35 + 0.08, -1.7, 1.2, 0.08 + 0.004 * (s > 0), 0.3 + 0.004 * (s > 0), 'woodD', ch=0.02)
        k.prism([(-0.7, 0.3), (0.5, 0.3), (0.5, 0.65), (0.1, 0.9), (-0.4, 0.9), (-0.7, 0.6)], s * 0.28 - 0.05, s * 0.28 + 0.05, 'wood')
    for (y, s) in ((-1.5, 1), (1.0, 1)):
        for x in (-0.45, 0.45):
            k.cylr(x, y, 0.1, 0.1, 0.06, 'iron', seg=8, rot=(0, 90, 0), ch=0.01, ink=False)
    k.lathe([(0.0, 0.0), (0.2, 0.0), (0.24, 0.1), (0.26, 0.5), (0.24, 0.6), (0.2, 1.4), (0.17, 2.2), (0.19, 2.3), (0.15, 2.35), (0.1, 2.35)],
            lambda i: 'iron' if i not in (2, 7) else 'ironL', seg=12, x=0.0, y=-0.5, z=0.95, rot=(-88, 0, 0), caps=True)
    k.lathe([(0.0, 0.0), (0.12, 0.0), (0.0, 0.18)], 'iron', seg=8, x=0.0, y=-0.55, z=0.95, rot=(92, 0, 0), ink=False)
    k.cylr(-0.32, -0.5, 0.95, 0.06, 0.64, 'iron', seg=8, rot=(0, 90, 0), ink=False)
    k.pop()
    for i in range(6):
        x, y = -2.0 + (i % 3) * 0.24, -2.1 + (i // 3) * 0.24
        k.lathe([(0.0, 0.0), (0.11, 0.04), (0.12, 0.12), (0.11, 0.2), (0.0, 0.24)], 'iron', seg=8, x=x, y=y, z=0.0 + 0.2 * (i // 5), ink=i == 0)
    k.tube([(1.8, -2.0, 0.05), (2.4, -0.4, 1.2)], 0.025, 'wood', seg=5)
    k.lathe([(0.0, 0.0), (0.09, 0.0), (0.09, 0.2), (0.0, 0.2)], 'canvas', seg=8, x=2.4, y=-0.4, z=1.1, rot=(-70, 0, 20), ink=False)
    # the carriage's collision: boxes strung along it, turned with it (15 degrees)
    ca, sa = math.cos(math.radians(15)), math.sin(math.radians(15))
    for t in (-1.35, -0.6, 0.15, 0.9):
        cx, cy = -sa * t, ca * t
        k.col(cx - 0.4, cx + 0.4, cy - 0.4, cy + 0.4, 0.0, 1.2)
    k.finish('GunPit', ao=ao)


def mast(k, ao):
    """Mast (3 x 3): the signal mast: a lattice of four legs braced, the yard and gaff, halyards, two signal flags, the
    stays to granite anchors"""
    k.begin()
    H = 9.0
    for (x, y) in ((-0.35, -0.35), (0.35, -0.35), (0.35, 0.35), (-0.35, 0.35)):
        k.tube([(x, y, 0.0), (x * 0.25, y * 0.25, H)], 0.04, 'iron', seg=5, ink=True)
    for j in range(6):
        z0, z1 = j * H / 6, (j + 1) * H / 6
        f0, f1 = 1 - 0.75 * z0 / H, 1 - 0.75 * z1 / H
        for (a, b) in (((-0.35, -0.35), (0.35, -0.35)), ((0.35, -0.35), (0.35, 0.35)), ((0.35, 0.35), (-0.35, 0.35)), ((-0.35, 0.35), (-0.35, -0.35))):
            k.tube([(a[0] * f0, a[1] * f0, z0), (b[0] * f1, b[1] * f1, z1)], 0.015, 'iron', seg=4, ink=False)
    k.tube([(-1.4, 0.0, H - 1.2), (1.4, 0.0, H - 1.2)], 0.035, 'woodD', seg=6)
    k.tube([(0.0, 0.0, H - 2.4), (0.0, 1.6, H - 1.5)], 0.03, 'woodD', seg=6, ink=False)
    k.lathe([(0.0, 0.0), (0.09, 0.0), (0.1, 0.06), (0.0, 0.14)], 'white', seg=8, z=H)
    for (x, c, d) in ((-1.3, 'flagR', 'white'), (1.3, 'flagB', 'white')):
        k.tube([(x, 0.0, H - 1.2), (x, 0.0, H - 2.4)], 0.004, 'rope', seg=3, ink=False)
        k.rb(x - 0.02, x + 0.62, -0.006, 0.006, H - 2.35, H - 1.85, c, ch=0.0, ink=False)
        k.rb(x + 0.15, x + 0.45, -0.012, -0.006, H - 2.22, H - 1.98, d, ch=0.0, ink=False)
        k.rb(x + 0.15, x + 0.45, 0.006, 0.012, H - 2.22, H - 1.98, d, ch=0.0, ink=False)
    for (x, y) in ((1.4, 1.4), (-1.4, 1.4), (1.4, -1.4), (-1.4, -1.4)):
        k.tube([(x * 0.1, y * 0.1, H * 0.8), (x, y, 0.2)], 0.006, 'ironL', seg=3, ink=False)
        k.rb(x - 0.15, x + 0.15, y - 0.15, y + 0.15, 0.0, 0.22, 'graniteD', ch=0.03)
    k.col(-0.45, 0.45, -0.45, 0.45, 0.0, 3.0)
    k.finish('Mast', ao=ao)


def outcrops(k, ao):
    """Outcrop_A (3 x 3), Outcrop_B (2 x 2): granite tors breaking the turf, lichen on their tops, thrift in the
    cracks"""
    for name, seed, sz in (('Outcrop_A', 19, 1.35), ('Outcrop_B', 23, 0.9)):
        k.begin()
        rnd = random.Random(seed)
        X.crag(k, rnd, (0.0, 0.0, -0.1), sz, sz * 0.8, sz * 1.25, ('lichenG', 'granite', 'graniteD'), rings=5, n=13)
        X.crag(k, rnd, (sz * 0.55, -sz * 0.35, -0.14), sz * 0.55, sz * 0.45, sz * 0.74, ('lichen', 'graniteL', 'graniteD'), rings=3, n=9)
        X.crag(k, rnd, (-sz * 0.5, sz * 0.4, -0.18), sz * 0.45, sz * 0.4, sz * 0.58, ('lichenG', 'granite', 'rockW'), rings=3, n=8, ink=False)
        for i in range(3):
            a = rnd.uniform(0, 6.28)
            UE.clump(k, rnd, (math.cos(a) * sz * 0.9, math.sin(a) * sz * 0.8, 0.05), 0.18, LEAF, lobes=2, n=7, flat=0.5, ink=False)
        k.col(-sz, sz, -sz * 0.8, sz * 0.8, 0.0, sz * 1.15)
        k.finish(name, ao=ao)


def gorse(k, ao):
    """Gorse_A, Gorse_B (2 x 2): gorse bushes of lobed clumps on woody stems, the yellow flowers scattered over them;
    B half heather"""
    for name, seed in (('Gorse_A', 29), ('Gorse_B', 31)):
        k.begin()
        rnd = random.Random(seed)
        for i in range(3):
            a = i / 3 * 2 * math.pi + rnd.uniform(-0.3, 0.3)
            k.tube([(0.0, 0.0, 0.0), (math.cos(a) * 0.3, math.sin(a) * 0.3, 0.35)], 0.04, 'woodD', seg=4, ink=False)
        cols = GORSE if name == 'Gorse_A' else HEATH
        UE.clump(k, rnd, (0.0, 0.0, 0.55), 0.62, cols, lobes=4, n=10, flat=0.7)
        UE.clump(k, rnd, (0.45, -0.3, 0.35), 0.35, GORSE, lobes=2, n=8, flat=0.7, ink=False)
        for i in range(10):
            a = rnd.uniform(0, 6.28)
            z = rnd.uniform(0.5, 0.95)
            r = 0.55 * math.sqrt(max(0.05, 1 - ((z - 0.55) / 0.5) ** 2))
            k.lathe([(0.0, 0.0), (0.03, 0.01), (0.0, 0.035)], 'gorse' if name == 'Gorse_A' else 'heatherL', seg=4, x=math.cos(a) * r, y=math.sin(a) * r, z=z,
                    ink=False, a0=rnd.uniform(0, 1.5))
        k.col(-0.7, 0.7, -0.7, 0.7, 0.0, 1.0)
        k.finish(name, ao=ao)


def boat(k, ao):
    """Boat (4 x 2): a clinker rowing boat turned keel-up on two trestles, its oars against it"""
    k.begin()
    st = []
    for i in range(9):
        t = i / 8
        y = -1.8 + 3.6 * t
        w = 0.7 * math.sin(math.pi * min(1.0, 0.08 + t * 0.92)) + 0.05
        st.append((y, [(-w, 1.2), (w, 1.2), (w * 0.85, 0.95), (w * 0.4, 0.78), (0.0, 0.74), (-w * 0.4, 0.78), (-w * 0.85, 0.95)]))
    k.push(0, 0, 90)
    N.loft_x(k, [(y, [(-p, z) for p, z in prof]) for y, prof in st], lambda i, j: 'flagB' if j in (0, 6) else ('white' if j in (1, 5) else 'woodD'), caps=True)
    k.pop()
    k.rb(-0.05, 0.05, -1.82, 1.82, 0.7, 0.76, 'woodD', ch=0.01, ink=False)
    for y in (-1.0, 1.0):
        for s in (-1, 1):
            k.tube([(s * 0.7, y - 0.15, 0.0), (s * 0.5, y, 1.0)], 0.03, 'wood', seg=4, ink=False)
            k.tube([(s * 0.7, y + 0.15, 0.0), (s * 0.5, y, 1.0)], 0.03, 'wood', seg=4, ink=False)
        k.rb(-0.75, 0.75, y - 0.06, y + 0.06, 0.96, 1.04, 'wood', ch=0.01)
    for x in (0.95, 1.05):
        k.tube([(x, -1.4, 0.0), (x + 0.05, 1.1, 0.95)], 0.025, 'wood', seg=5, ink=False)
        k.rbr(x + 0.01, -1.35, 0.06, 0.03, 0.4, 0.12, 'wood', rot=(-20, 0, 0), ch=0.01, ink=False)
    k.col(-0.8, 1.1, -1.85, 1.85, 0.0, 1.25)
    k.finish('Boat', ao=ao)


def creels(k, ao):
    """Creels (2 x 2): lobster creels stacked (half-round netted frames on wooden bases), floats and a coil of rope"""
    k.begin()
    rnd = random.Random(37)
    for i, (x, y, z, a) in enumerate(((-0.35, -0.2, 0.0, 0), (0.35, -0.15, 0.0, 8), (0.0, 0.2, 0.42, -12))):
        k.push(x, y, a, z=z)
        k.rb(-0.32, 0.32, -0.22, 0.22, 0.0, 0.05, 'wood', ch=0.01)
        for j in range(3):
            xx = -0.28 + j * 0.28
            arc = [(xx, math.cos(math.pi * t / 6) * 0.2, 0.05 + math.sin(math.pi * t / 6) * 0.32) for t in range(7)]
            k.tube(arc, 0.012, 'creel', seg=4, ink=j == 0)
        net = []
        for j in range(6):
            a0, a1 = math.pi * j / 6, math.pi * (j + 1) / 6
            net.append([(-0.28, math.cos(a0) * 0.2, 0.05 + math.sin(a0) * 0.32), (0.28, math.cos(a0) * 0.2, 0.05 + math.sin(a0) * 0.32),
                        (0.28, math.cos(a1) * 0.2, 0.05 + math.sin(a1) * 0.32), (-0.28, math.cos(a1) * 0.2, 0.05 + math.sin(a1) * 0.32)])
        k.polys(net[::2], 'creel', (0, 0, 1))
        k.pop()
    for (x, y, c) in ((0.65, 0.5, 'flagR'), (0.75, 0.25, 'ochre')):
        k.lathe([(0.0, 0.0), (0.11, 0.03), (0.13, 0.12), (0.11, 0.21), (0.0, 0.24)], c, seg=10, x=x, y=y, z=0.0)
    X.coil(k, -0.6, 0.55, 0.06, 0.2, 0.025, 'rope', turns=4)
    k.col(-0.7, 0.7, -0.45, 0.45, 0.0, 0.8)
    k.finish('Creels', ao=ao)


def cistern(k, ao):
    """Cistern (2 x 2): the station's rainwater cistern: a granite tank with an iron lid, the hand pump and its spout,
    a bucket"""
    k.begin()
    k.rb(-0.75, 0.75, -0.6, 0.6, 0.0, 0.9, 'granite', ch=0.04)
    k.rb(-0.8, 0.8, -0.65, 0.65, 0.9, 1.0, 'graniteL', ch=0.03)
    k.rb(-0.45, 0.45, -0.35, 0.35, 1.0, 1.04, 'iron', ch=0.01)
    X.ring(k, 0.0, 0.0, 1.06, 0.06, 0.012, 'iron', seg=8, tseg=3)
    k.lathe([(0.0, 0.0), (0.07, 0.0), (0.06, 0.8), (0.08, 0.86), (0.0, 0.9)], 'iron', seg=8, x=0.55, y=-0.4, z=1.0)
    k.tube([(0.55, -0.4, 1.65), (0.55, -0.75, 1.6), (0.55, -0.78, 1.5)], 0.03, 'iron', seg=5)
    k.tube([(0.55, -0.4, 1.85), (0.2, -0.4, 2.05), (-0.1, -0.4, 2.0)], 0.02, 'iron', seg=5, ink=False)
    k.lathe([(0.0, 0.0), (0.13, 0.0), (0.16, 0.25), (0.15, 0.26), (0.0, 0.24)], 'ironL', seg=10, x=0.55, y=-0.95, z=0.0)
    k.col(-0.8, 0.8, -0.65, 0.65, 0.0, 1.1)
    k.finish('Cistern', ao=ao)


def bench(k, ao):
    """Bench (2 x 1): a slate slab on two granite blocks, facing the sea"""
    k.begin()
    k.rb(-0.9, 0.9, -0.24, 0.24, 0.4, 0.48, 'slate', ch=0.015)
    for x in (-0.7, 0.7):
        k.rb(x - 0.14, x + 0.14, -0.2, 0.2, 0.0, 0.4, 'granite', ch=0.03)
    k.col(-0.9, 0.9, -0.25, 0.25, 0.0, 0.5)
    k.finish('Bench', ao=ao)


def build(k, ao):
    lighthouse(k, ao)
    cottages(k, ao)
    store(k, ao)
    foghorn(k, ao)
    vault(k, ao)
    gun_pit(k, ao)
    mast(k, ao)
    outcrops(k, ao)
    gorse(k, ao)
    boat(k, ao)
    creels(k, ao)
    cistern(k, ao)
    bench(k, ao)
