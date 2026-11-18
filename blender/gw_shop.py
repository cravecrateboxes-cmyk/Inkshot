"""kit-garage: the workshop (see gw_base.py).

The workbench run along a wall (prefab [4, 4] modules, sequence 'run': Landmark_BenchL, Landmark_BenchA,
Landmark_BenchB, Landmark_BenchR): a double plank top on 4x4 legs (x6: the top is 5.4 m up and walkable), an apron,
a lower shelf at the back with bins and cans, a pegboard on the wall behind with tools hung on hooks, and on the top
the bench vice, the radio, the mug and the jar of screws, an open toolbox, the drill on its charger, a clamp lamp.
Plank_A / Plank_B: a board leaning from the floor onto the bench top (a walkable ramp of steps, [2, 14] rising north).
Props: ToolChest_A / _B, Shelving_A / _B, Mower, Barrow, MopBucket (with water), ShopVac, Fridge, Heater, BoxFan,
Ladder, Sacks, Lumber, Cartons_A / _B, PaintStack, TyreStack, JerryCan, OilCans, Battery, Clutter_A / _B."""
import math
import random

from gw_base import *  # noqa: F401,F403
import gw_base as B
import mx_lib as X

S = SC
TOP = BENCH / S                # 0.9 m real
DEPTH = 0.6                    # real bench depth (x6: 3.6 m of the 4 m module)
MW = 4.0 / S                   # module width, real


# ================================================================ the workbench
def pegboard(m, x0, x1, z0, z1, y):
    """a pegboard sheet (real units) on the -Y face of the wall plane y: the brown board, its hole grid, a timber
    frame round it"""
    bb(m, x0, x1, y - 0.006, y + 0.002, z0, z1, 'pegB', ink=False)
    nx, nz = int((x1 - x0) / 0.13), int((z1 - z0) / 0.13)
    for i in range(nx):
        for j in range(nz):
            x = x0 + (i + 0.5) * (x1 - x0) / nx
            z = z0 + (j + 0.5) * (z1 - z0) / nz
            B.flat_y(m, x - 0.0035, x + 0.0035, y - 0.0068, z - 0.0035, z + 0.0035, 'pegD')


def hook(m, x, z, y, L=0.05):
    """a pegboard hook: the bent wire from the board"""
    X.tube(m, [(x, y, z), (x, y - 0.012, z), (x, y - 0.012 - L * 0.7, z - 0.008), (x, y - L, z + 0.012)], 0.0025, 'steel', seg=5, ink=False)


def bench_top(m, x0, x1, legs, shelf_items, rnd):
    """real units, the bench's front at y = -DEPTH / 2 + 0.0, the wall side at +DEPTH / 2"""
    y0, y1 = -DEPTH / 2, DEPTH / 2
    # the top: two thick planks with a gap, a darker front edge, stains
    for (ya, yb, c) in ((y0, -0.003, 'woodL'), (0.003, y1 - 0.01, 'wood')):
        bb(m, x0, x1, ya, yb, TOP - 0.05, TOP, c)
    B.flat_z(m, x0 + 0.05, x0 + 0.2, -0.2, -0.09, TOP + 0.003, 'grain')
    B.flat_z(m, x1 - 0.25, x1 - 0.12, 0.05, 0.12, TOP + 0.003, 'grain')
    disc(m, (x0 + x1) / 2 + 0.05, -0.05, TOP + 0.004, 0.035, 'woodD', seg=12)      # a ring stain from a can
    disc(m, (x0 + x1) / 2 + 0.05, -0.05, TOP + 0.0055, 0.028, 'woodL', seg=12)
    # apron and legs
    bb(m, x0, x1, y0 - 0.002, y0 + 0.025, TOP - 0.15, TOP - 0.054, 'wood', cull='')
    for lx in legs:
        for ly in (y0 + 0.045, y1 - 0.06):
            bb(m, lx - 0.045, lx + 0.045, ly - 0.045, ly + 0.045, 0.0, TOP - 0.05, 'woodD')
    # the lower shelf (back half) on its rails and what is kept on it
    bb(m, x0 + 0.002, x1 - 0.002, 0.02, y1 - 0.025, 0.13, 0.155, 'ply')
    for (fn, xx) in shelf_items:
        fn(m, xx, 0.15, 0.155, rnd)


def shelf_bin(m, x, y, z, rnd):
    """a stacking parts bin (open front lip) with screws in it"""
    X.hullp(m, [(x + sx * w, y + sy * d, zz) for (w, d, zz) in ((0.07, 0.1, 0.0), (0.075, 0.11, 0.09)) for sx in (-1, 1) for sy in (-1, 1)], 'blue')
    X.hullp(m, [(x + sx * 0.06, y - 0.11 - dy, zz) for sx in (-1, 1) for (dy, zz) in ((0.0, 0.0), (0.035, 0.0), (0.035, 0.06), (0.0, 0.07))], 'blue')
    B.flat_y(m, x - 0.035, x + 0.035, y - 0.1465, 0.02 + z, 0.045 + z, 'label')


def shelf_can(m, x, y, z, rnd):
    B.paint_can(m, x, y, z, art=rnd.choice(['toolR', 'green', 'navy', 'yellow']), seg=10)


def shelf_box(m, x, y, z, rnd):
    B.carton(m, x - 0.09, x + 0.09, y - 0.12, y + 0.12, z, z + 0.14, label='label')


def vise(m, x, y):
    """a bench vise bolted near the front: the swivel base, the fixed jaw body with its anvil, the sliding jaw, the
    screw and its T-bar handle, the jaw plates"""
    z = TOP
    X.ccyl(m, x, y + 0.03, z, 0.08, 0.025, 'blue', ch=0.006, seg=14)
    bb(m, x - 0.06, x + 0.06, y - 0.02, y + 0.12, z + 0.025, z + 0.13, 'blue')
    bb(m, x - 0.05, x + 0.05, y + 0.08, y + 0.17, z + 0.13, z + 0.16, 'steelD')
    bb(m, x - 0.06, x + 0.06, y - 0.12, y - 0.035, z + 0.06, z + 0.13, 'blue')
    bb(m, x - 0.058, x + 0.058, y - 0.026, y - 0.017, z + 0.1, z + 0.135, 'steel', ink=False)
    bb(m, x - 0.058, x + 0.058, y - 0.038, y - 0.029, z + 0.1, z + 0.135, 'steel', ink=False)
    B.rod(m, (x, y + 0.05, z + 0.085), (x, y - 0.22, z + 0.085), 0.012, 'chrome', seg=10)
    B.rod(m, (x - 0.09, y - 0.22, z + 0.085), (x + 0.09, y - 0.22, z + 0.085), 0.008, 'chrome', seg=8)
    for sx in (-1, 1):
        X.ccyl(m, x + sx * 0.095, y - 0.22, z + 0.073, 0.014, 0.024, 'chrome', ch=0.004, seg=10)


def radio(m, x, y, deg=0.0):
    """a site radio: the rounded case with the roll cage, a speaker grille, the dial window, two knobs, the antenna"""
    with at(m, x, y, TOP, deg):
        bb(m, -0.15, 0.15, -0.06, 0.06, 0.012, 0.18, 'orange')
        UK.grille(UK.PMX(m), -0.13, -0.01, 0.03, 0.16, -0.06, -1, 'black', slat=0.01, pitch=0.024)
        B.flat_y(m, 0.01, 0.13, -0.064, 0.11, 0.155, 'cream')
        for k in range(6):
            B.flat_y(m, 0.02 + k * 0.02, 0.022 + k * 0.02, -0.067, 0.115, 0.15, 'black')
        for kx in (0.04, 0.1):
            with at(m, kx, -0.06, 0.07, rx=90):
                X.ccyl(m, 0.0, 0.0, 0.0, 0.018, 0.016, 'black', ch=0.004, seg=12)
        for sx in (-1, 1):
            X.tube(m, [(sx * 0.16, -0.07, 0.0), (sx * 0.17, -0.07, 0.19), (sx * 0.17, 0.07, 0.19), (sx * 0.16, 0.07, 0.0)], 0.009, 'black', seg=6)
        B.rod(m, (0.12, 0.05, 0.18), (0.18, 0.06, 0.45), 0.004, 'chrome', seg=6, ink=False)


def toolbox_open(m, x, y, deg=0.0):
    """a red cantilever toolbox with its trays folded open, hand tools in them"""
    with at(m, x, y, TOP, deg):
        bb(m, -0.22, 0.22, -0.1, 0.1, 0.0, 0.18, 'toolR')
        bb(m, -0.2, 0.2, -0.205, -0.1, 0.16, 0.22, 'toolR')
        bb(m, -0.2, 0.2, 0.1, 0.205, 0.16, 0.22, 'toolR')
        for yy in (-0.15, 0.15):
            B.flat_z(m, -0.19, 0.19, yy - 0.045, yy + 0.045, 0.2205, 'black')
        B.screwdriver(m, -0.15, -0.15, 0.2, 10.0, c='yellow')
        B.pliers(m, 0.1, 0.15, 0.212, -20.0)
        B.flat_y(m, -0.18, 0.18, -0.1035, 0.05, 0.13, 'toolRD')
        txt(m, 'IRONHAND', 0.04, 0.0, -0.104, 0.075, 'label', font='display', maxw=0.3)
        X.hullp(m, [(dx, dy, 0.18 + dz) for dx in (-0.025, 0.025) for dy in (-0.1, 0.1) for dz in (0.0, 0.015)], 'black', ink=False)


def drill(m, x, y, deg=0.0):
    """a cordless drill lying on its side by its charger: the motor body, the pistol grip, the battery, the chuck"""
    with at(m, x, y, TOP, deg):
        bb(m, -0.12, 0.12, -0.08, 0.08, 0.0, 0.05, 'black')
        B.flat_y(m, -0.08, 0.0, -0.0805, 0.02, 0.04, 'green')
        with at(m, 0.0, 0.0, 0.05):
            bb(m, -0.07, 0.07, -0.052, 0.052, 0.0, 0.102, 'black')
            X.hullp(m, [(x2, y2, z2) for (x2, z2) in ((-0.06, 0.1), (0.04, 0.1), (0.07, 0.165), (-0.05, 0.165)) for y2 in (-0.043, 0.043)], 'green')
        with at(m, 0.0, 0.0, 0.22, rx=90):
            X.ccyl(m, -0.0, 0.0, -0.11, 0.05, 0.16, 'green', ch=0.012, seg=12)
            X.ccyl(m, 0.0, 0.0, 0.05, 0.025, 0.06, 'black', ch=0.006, seg=12)
            X.ccyl(m, 0.0, 0.0, 0.11, 0.008, 0.06, 'chrome', ch=0.002, seg=8)


def clamp_lamp(m, g, x, y):
    """a clamp-on desk lamp: the clamp on the back edge, two arms with springs, the shade with its bulb (glow)"""
    z = TOP
    X.hullp(m, [(x + dx, y + dy, z + dz) for dx in (-0.025, 0.025) for dy in (-0.02, 0.03) for dz in (-0.06, 0.03)], 'steelD')
    B.rod(m, (x, y, z + 0.03), (x - 0.04, y - 0.1, z + 0.32), 0.008, 'steel', seg=8)
    B.rod(m, (x - 0.04, y - 0.1, z + 0.32), (x + 0.06, y - 0.26, z + 0.4), 0.008, 'steel', seg=8)
    for k in range(6):
        t = k / 6
        X.ccyl(m, x - 0.04 * t + 0.008, y - 0.1 * t, z + 0.06 + 0.26 * t, 0.006, 0.02, 'steelD', ch=0.002, seg=6)
    with at(m, x + 0.08, y - 0.29, z + 0.38, rx=35):
        X.ccyl(m, 0.0, 0.0, -0.1, 0.03, 0.1, 'green', ch=0.006, seg=14, r_top=0.08)
        band(m, 0.0, 0.0, -0.1, 0.075, 0.082, 0.012, 'chrome', seg=14)
    with at(g, x + 0.08, y - 0.29, z + 0.38, rx=35):
        disc(g, 0.0, 0.0, -0.098, 0.07, 'lampW', seg=14)




def peg_set(m, kind, y, x0, x1):
    """the tools hung on the pegboard of one module (real units, board plane y, z from TOP + 0.05)"""
    zb = TOP + 0.08
    if kind == 'L':      # a panel saw and a claw hammer
        hook(m, x0 + 0.12, zb + 0.6, y)
        hook(m, x0 + 0.22, zb + 0.6, y)
        with at(m, x0 + 0.17, y - 0.03, zb + 0.32, deg=0, rx=0):
            B.saw(m, 0.0, 0.0, 0.0, 0.0, up=True)
        with at(m, x0 + 0.47, y - 0.012, zb + 0.5, rx=90):
            B.hammer(m, 0.0, 0.0, 0.0, 90.0, grip='black')
        hook(m, x0 + 0.47, zb + 0.66, y)
    elif kind == 'A':    # five spanners on a row of hooks, slip-joint pliers
        for i in range(5):
            xx = x0 + 0.1 + i * 0.07
            hook(m, xx, zb + 0.62, y)
            B.wrench(m, xx, y - 0.016, zb + 0.5 - i * 0.01, L=0.16 + i * 0.03, deg=90.0, up=True)
        with at(m, x0 + 0.52, y - 0.012, zb + 0.4, rx=90):
            B.pliers(m, 0.0, 0.0, 0.0, 90.0, grip='blue')
        hook(m, x0 + 0.52, zb + 0.55, y)
    elif kind == 'B':    # a row of screwdrivers in a rack, a tape measure, a level
        bb(m, x0 + 0.08, x0 + 0.45, y - 0.05, y - 0.006, zb + 0.5, zb + 0.53, 'woodL')
        for i in range(6):
            xx = x0 + 0.11 + i * 0.06
            with at(m, xx, y - 0.028, zb + 0.54, ry=90):
                B.screwdriver(m, 0.0, -0.0, 0.0, 0.0, c=['toolR', 'yellow', 'blue', 'toolR', 'green', 'black'][i], L=0.2 + 0.02 * (i % 3))
        bb(m, x0 + 0.05, x0 + 0.6, y - 0.035, y - 0.007, zb + 0.15, zb + 0.2, 'yellow')
        for xx in (x0 + 0.2, x0 + 0.33, x0 + 0.46):
            B.flat_y(m, xx - 0.02, xx + 0.02, y - 0.0355, zb + 0.16, zb + 0.19, 'green')
        hook(m, x0 + 0.15, zb + 0.22, y)
        hook(m, x0 + 0.5, zb + 0.22, y)
    else:                # 'R': a coil of wire, a mallet, a hacksaw frame
        for k in range(3):
            r = 0.06 + k * 0.006
            X.tube(m, [(x0 + 0.16 + math.cos(a) * r, y - 0.02 - k * 0.006, zb + 0.45 + math.sin(a) * r) for a in [i / 10 * 2 * math.pi for i in range(11)]],
                   0.004, 'copper', seg=5, ink=False, caps=False)
        hook(m, x0 + 0.16, zb + 0.52, y)
        with at(m, x0 + 0.38, y - 0.04, zb + 0.35):
            B.rod(m, (0.0, 0.0, -0.18), (0.0, 0.0, 0.1), 0.012, 'woodL', seg=8)
            B.rod(m, (-0.06, 0.0, 0.12), (0.06, 0.0, 0.12), 0.03, 'black', seg=12)
        hook(m, x0 + 0.38, zb + 0.5, y)
        X.tube(m, [(x0 + 0.5, y - 0.02, zb + 0.15), (x0 + 0.5, y - 0.02, zb + 0.45), (x0 + 0.62, y - 0.02, zb + 0.45), (x0 + 0.62, y - 0.02, zb + 0.15)], 0.006, 'steelD', seg=6)
        X.hullp(m, [(x0 + 0.5 + dx, y - 0.02 + dy, zb + 0.157 + dz) for dx in (0.0, 0.12) for dy in (-0.001, 0.001) for dz in (0.0, 0.012)], 'steel', ink=False)
        hook(m, x0 + 0.56, zb + 0.5, y)


def build_bench(pal, ao):
    rnd = random.Random(54)
    specs = {
        'L': ([-MW / 2 + 0.05, 0.0], [(shelf_bin, -0.2), (shelf_can, 0.0), (shelf_box, 0.2)]),
        'A': ([0.0], [(shelf_can, -0.24), (shelf_can, -0.04), (shelf_bin, 0.18)]),
        'B': ([0.0], [(shelf_box, -0.18), (shelf_bin, 0.05), (shelf_can, 0.22)]),
        'R': ([0.0, MW / 2 - 0.05], [(shelf_bin, -0.2), (shelf_box, 0.0), (shelf_can, 0.22)]),
    }
    yb = 2.0 / S             # the wall face (the piece's back edge) in real units
    for kind in ('L', 'A', 'B', 'R'):
        m = new(pal)
        g = new(pal)
        legs, items = specs[kind]
        with at(m, 0.0, 0.0, 0.0, s=S):
            with at(m, 0.0, -0.0167, 0.0):
                bench_top(m, -MW / 2, MW / 2, legs, items, rnd)
            pegboard(m, -MW / 2 + 0.004, MW / 2 - 0.004, TOP + 0.05, TOP + 1.05, yb - 0.004)
            peg_set(m, kind, yb - 0.011, -MW / 2, MW / 2)
            if kind == 'L':
                vise(m, -0.18, -0.2)
                B.flat_z(m, 0.05, 0.25, -0.15, -0.12, TOP + 0.0035, 'steel')
            elif kind == 'A':
                radio(m, -0.12, 0.1, deg=-8.0)
                B.mug(m, 0.13, -0.1, TOP, 'cream', 'toolR', deg=40.0)
                B.jar(m, 0.22, 0.12, TOP, rnd=rnd)
            elif kind == 'B':
                toolbox_open(m, 0.0, 0.0, deg=6.0)
                B.tape_measure(m, 0.22, -0.18, TOP, deg=20.0)
            else:
                drill(m, -0.12, -0.08, deg=-25.0)
                B.socket_set(m, 0.12, 0.14, TOP, deg=10.0)
        if kind == 'R':
            with at(m, 0.0, 0.0, 0.0, s=S):
                clamp_lamp(m, g, 0.25, 0.22)
        y0 = -DEPTH / 2 * S - 0.1
        cols = [cb(-2.0, -2.0, BENCH - 0.3, 2.0, 1.98, BENCH, True)]
        for lx in legs:
            for ly in (-DEPTH / 2 + 0.045, DEPTH / 2 - 0.06):
                cols.append(cb(lx * S - 0.3, (ly - 0.0167) * S - 0.3, 0.0, lx * S + 0.3, (ly - 0.0167) * S + 0.3, BENCH - 0.3))
        cols.append(cb(-2.0, 0.1, 0.0, 2.0, 1.9, 1.95))                              # the lower shelf and its stock
        if kind == 'L':
            cols.append(cb(-1.5, -2.55, BENCH, -0.65, -0.8, BENCH + 1.0))           # the vise
        elif kind == 'A':
            cols.append(cb(-1.7, -0.2, BENCH, 0.0, 1.0, BENCH + 1.2))               # the radio
        elif kind == 'B':
            cols.append(cb(-1.4, -1.3, BENCH, 1.4, 1.3, BENCH + 1.35))              # the toolbox
        make('Landmark_Bench' + kind, m, ao, bevel=0.03, cols=cols)
        if len(g.bm.faces):
            make_glow('Landmark_Bench' + kind + '_LED', g)


def build_planks(pal, ao):
    """a 2x12 board leaning from the floor up onto the bench top (rising toward +Y over 14 m): grain, nail holes, a
    paint drip, a strip of tape; walkable steps under it"""
    L, rise = 14.0, BENCH
    n = 24
    for v in ('A', 'B'):
        m = new(pal)
        ang = math.atan2(rise, L - 0.6)
        with at(m, 0.0, -L / 2, 0.0, rx=math.degrees(ang)):
            bb(m, -1.0, 1.0, 0.0, math.hypot(rise, L - 0.6) + 0.45, -0.24, 0.0, 'ply' if v == 'A' else 'woodL')
            for k in range(5):
                xx = -0.8 + k * 0.4
                B.flat_z(m, xx - 0.01, xx + 0.01, 0.3, math.hypot(rise, L) - 0.3, 0.004, 'grain')
            for yy in (0.6, 7.0, 13.4):
                for xx in (-0.6, 0.6):
                    disc(m, xx, yy, 0.006, 0.05, 'steelD', seg=8)
            for sx in (-1, 1):   # battens screwed along both edges (they keep feet and wheels on the board)
                bb(m, sx * 0.86 - 0.07, sx * 0.86 + 0.07, 0.4, math.hypot(rise, L - 0.6) - 0.5, -0.02, 0.32, 'woodD', ch=0.03)
            if v == 'B':
                poly(m, [(-0.3, 4.0, 0.007), (0.4, 3.8, 0.007), (0.5, 4.6, 0.007), (0.1, 5.1, 0.007), (-0.4, 4.7, 0.007)], 'blue', (0, 0, 1))
                B.flat_z(m, -0.9, 0.9, 9.2, 9.5, 0.009, 'chrome')
            else:
                B.flat_z(m, -0.88, 0.88, 2.0, 2.35, 0.008, 'hazY')
                B.flat_z(m, -0.88, 0.88, 10.0, 10.35, 0.008, 'hazY')
        # what the foot rests on: a paint can turned over (A) or a brick (B)
        with at(m, 0.0, -L / 2 + 0.2, 0.0, s=S):
            if v == 'A':
                X.ccyl(m, 0.0, 0.0, 0.0, 0.08, 0.02, 'steel', ch=0.004, seg=12)
            else:
                bb(m, -0.1, 0.1, -0.05, 0.05, 0.0, 0.02, 'rust')
        cols = []
        run = (L - 0.6) / n
        for k in range(n):
            y0 = -L / 2 + k * run
            top = (k + 1) * rise / n
            cols.append(cb(-1.0, y0, 0.0, 1.0, y0 + run, top, True))
            if 0 < k < n - 1:
                for sx in (-1, 1):
                    cols.append(cb(sx * 0.79, y0, top, sx * 0.93, y0 + run, top + 0.55))
        cols.append(cb(-1.0, L / 2 - 0.6, 0.0, 1.0, L / 2, rise, True))
        make('Plank_' + v, m, ao, bevel=0.03, cols=cols)


# ================================================================ big props (real units inside at(.., s=S))
def tool_chest(m, open_=False):
    """a rolling tool chest (0.68 x 0.46 x 1.0 m) with a top box: ball-bearing drawers with full-width pulls, a side
    handle, castors, the top box with its lid (open, with a tray, when open_)"""
    w, d = 0.34, 0.23
    bb(m, -w, w, -d, d, 0.11, 0.95, 'toolR')
    hs = [0.08, 0.08, 0.08, 0.12, 0.12, 0.16, 0.16]
    z = 0.14
    for i, h in enumerate(hs):
        pull = open_ and i == 2
        yo = -0.16 if pull else 0.0
        if pull:   # an open drawer: the box and the sockets inside it
            bb(m, -w + 0.03, w - 0.03, -d + yo, -d + 0.02, z + 0.01, z + h - 0.012, 'steelD')
            for k in range(6):
                X.ccyl(m, -w + 0.08 + k * 0.1, -d + yo + 0.08, z + h - 0.012, 0.016 + 0.003 * k, 0.012, 'chrome', ch=0.002, seg=8, ink=False)
        if pull:
            bb(m, -w + 0.012, w - 0.012, -d - 0.012 + yo, -d + 0.003 + yo, z + 0.006, z + h - 0.006, 'toolR', ink=False)
        else:
            B.flat_y(m, -w + 0.012, w - 0.012, -d - 0.003, z + h - 0.008, z + h - 0.003, 'toolRD')
        X.hullp(m, [(xx, -d - dy + yo - (0.012 if pull else 0.0), z + h - 0.03 + dz) for xx in (-w + 0.04, w - 0.04) for dy in (0.004, 0.02) for dz in (-0.008, 0.008)], 'chrome', ink=False)
        z += h
    B.flat_y(m, -0.25, 0.25, -d - 0.016, 0.88, 0.92, 'black')
    txt(m, 'IRONHAND', 0.03, 0.0, -d - 0.017, 0.885, 'label', font='display', maxw=0.3)
    for sy in (-1, 1):
        B.rod(m, (w + 0.002, sy * 0.15, 0.78), (w + 0.05, sy * 0.15, 0.78), 0.01, 'chrome', seg=8, ink=False)
    B.rod(m, (w + 0.05, -0.16, 0.78), (w + 0.05, 0.16, 0.78), 0.012, 'black', seg=10)
    for (cx, cy) in ((-w + 0.06, -d + 0.06), (w - 0.06, -d + 0.06), (-w + 0.06, d - 0.06), (w - 0.06, d - 0.06)):
        X.hullp(m, [(cx + dx, cy + dy, 0.09 + dz) for dx in (-0.04, 0.04) for dy in (-0.04, 0.04) for dz in (0.0, 0.02)], 'steelD', ink=False)
        B.rod(m, (cx - 0.02, cy - 0.01, 0.045), (cx + 0.02, cy - 0.01, 0.045), 0.045, 'black', seg=12)
    # the top box
    bb(m, -w + 0.01, w - 0.01, -d + 0.02, d - 0.01, 0.955, 1.25, 'toolR')
    for i in range(3):
        zz = 0.97 + i * 0.07
        B.flat_y(m, -w + 0.02, w - 0.02, -d + 0.017, zz + 0.055, zz + 0.06, 'toolRD')
        X.hullp(m, [(xx, -d + 0.02 - dy, zz + 0.035 + dz) for xx in (-w + 0.06, w - 0.06) for dy in (0.002, 0.014) for dz in (-0.006, 0.006)], 'chrome', ink=False)
    if open_:
        with at(m, 0.0, d - 0.01, 1.25, rx=-100):
            bb(m, -w + 0.01, w - 0.01, -0.44, 0.0, -0.04, 0.0, 'toolR')
            txt(m, 'KEEP OUT', 0.04, 0.0, -0.3, -0.045, 'label', face='up', font='display', maxw=0.4)
        bb(m, -w + 0.03, w - 0.03, -d + 0.04, d - 0.04, 1.2, 1.215, 'black', ink=False)
        B.wrench(m, -0.1, 0.0, 1.216, L=0.18, deg=10.0)
        B.screwdriver(m, 0.08, -0.06, 1.216, -5.0, c='yellow')
    else:
        bb(m, -w, w, -d + 0.01, d, 1.25, 1.29, 'toolRD')
        B.rod(m, (-0.12, 0.0, 1.31), (0.12, 0.0, 1.31), 0.012, 'black', seg=10)
        for sx in (-1, 1):
            B.rod(m, (sx * 0.12, 0.0, 1.29), (sx * 0.12, 0.0, 1.31), 0.01, 'chrome', seg=8, ink=False)


def shelving(m, rnd, stock):
    """boltless steel shelving (0.9 x 0.45 x 1.8 m): angle uprights with slots, four particle-board shelves on
    beams, stocked"""
    w, d, h = 0.45, 0.22, 1.8
    for (x, y) in ((-w, -d), (w, -d), (-w, d), (w, d)):
        sx_, sy_ = (1 if x > 0 else -1), (1 if y > 0 else -1)
        # a slotted steel angle: the flange along X (outer face on the y side) and the one along Y set in behind it
        X.hullp(m, [(xx, yy, z) for xx in (x, x - 0.035 * sx_) for yy in (y, y - 0.004 * sy_) for z in (0.0, h)], 'grey')
        X.hullp(m, [(xx, yy, z) for xx in (x - 0.0006 * sx_, x - 0.0046 * sx_) for yy in (y - 0.0046 * sy_, y - 0.035 * sy_) for z in (0.0, h)], 'grey')
        for k in range(8):
            zz = 0.12 + k * 0.21
            B.flat_y(m, x - 0.024 * sx_ - 0.004, x - 0.024 * sx_ + 0.004, y + 0.0006 * sy_, zz, zz + 0.03, 'black', face=sy_)
    levels = (0.08, 0.6, 1.12, 1.64)
    for zz in levels:
        bb(m, -w + 0.01, w - 0.01, -d + 0.01, d - 0.01, zz, zz + 0.022, 'ply')
        for yy in (-d + 0.01, d - 0.03):
            bb(m, -w + 0.005, w - 0.005, yy - 0.004, yy + 0.022, zz - 0.04, zz + 0.002, 'grey', ink=False)
    for li, zz in enumerate(levels[1:3] if stock else levels[1:2]):
        x = -w + 0.04
        while x < w - 0.1:
            k = rnd.random()
            if k < 0.35:
                B.paint_can(m, x + 0.09, 0.0, zz + 0.022, art=rnd.choice(['toolR', 'green', 'blue', 'yellow']), seg=8, handle=False)
                x += 0.19
            elif k < 0.7:
                ww = rnd.uniform(0.15, 0.24)
                B.carton(m, x, x + ww, -0.17, 0.17, zz + 0.022, zz + 0.022 + rnd.uniform(0.18, 0.34), word='PARTS' if ww > 0.2 else None)
                x += ww + 0.02
            else:
                B.oil_bottle(m, x + 0.06, -0.05, zz + 0.022, c=rnd.choice(['blue', 'yellow', 'black']), deg=rnd.uniform(-20, 20))
                B.spray_can(m, x + 0.14, 0.06, zz + 0.022, c=rnd.choice(['toolR', 'blue', 'green']))
                x += 0.2
    # on top: a coiled hose reel box (cardboard) or a fan box
    B.carton(m, -0.4, 0.05, -0.2, 0.2, levels[3] + 0.022, levels[3] + 0.3, word='FAN', art=lambda A: A.form(UK.circ(0, 0, 0.9, n=12), 'blueL', lo='blue'))


def build_props(pal, ao):
    rnd = random.Random(7)
    for v, op in (('A', False), ('B', True)):
        m = new(pal)
        with at(m, 0, 0, 0, s=S):
            tool_chest(m, open_=op)
        make('ToolChest_' + v, m, ao, bevel=0.03, cols=[cb(-2.2, -1.5 if not op else -2.5, 0.0, 2.2, 1.5, 7.8)])
    for v, st in (('A', True),):
        m = new(pal)
        with at(m, 0, 0, 0, s=S):
            shelving(m, rnd, st)
        make('Shelving_' + v, m, ao, bevel=0.03, cols=[cb(-2.85, -1.45, 0.0, 2.85, 1.45, 10.9)])


def build_shop(pal, ao):
    build_bench(pal, ao)
    build_planks(pal, ao)
    build_props(pal, ao)
    build_landing(pal, ao)
    build_cable(pal, ao)
    import gw_props as P
    P.build_more(pal, ao)


# ================================================================ the house-door landing (a real garage's step up)
def build_landing(pal, ao):
    """the concrete landing outside the door into the house ([10, 5], back to the wall, x6: 1.2 m up): a chamfered
    slab with four steps down its front (nosings painted yellow), a tube handrail on its open end, a coir doormat, a
    pair of boots on a tray, a blue recycling bin; the landing and the steps are walkable"""
    m = new(pal)
    top, n = 1.2, 4
    bb(m, -5.0, 5.0, -0.5, 2.42, 0.0, top, 'concP', ch=0.06)
    run = 0.5
    cols = [cb(-5.0, -0.5, 0.0, 5.0, 2.42, top, True)]
    for k in range(n - 1):
        y0 = -0.5 - (n - 1 - k) * run
        zt = (k + 1) * top / n
        bb(m, -3.0, 3.0, y0, y0 + run - 0.003, 0.0, zt, 'concP', ch=0.04)
        B.flat_z(m, -2.95, 2.95, y0 + 0.02, y0 + 0.14, zt + 0.004, 'hazY')
        cols.append(cb(-3.0, y0, 0.0, 3.0, y0 + run, zt, True))
    B.flat_z(m, -4.95, 4.95, -0.48, -0.36, top + 0.004, 'hazY')
    # the handrail on the open east end: posts and a sloped top rail
    for (yy, zz) in ((2.2, top), (0.5, top), (-1.9, 0.3)):
        B.rod(m, (4.75, yy, zz), (4.75, yy, zz + 1.1), 0.05, 'steel', seg=10)
    X.tube(m, [(4.75, 2.2, top + 1.1), (4.75, 0.5, top + 1.1), (4.75, -1.9, 1.4)], 0.06, 'steel', seg=8)
    with at(m, 0.0, 0.0, top, s=SC):
        # the doormat (coir with a border and lettering), boots on a tray, the recycling bin
        bb(m, -0.35, 0.35, 0.02, 0.32, 0.0, 0.012, 'cardbD')
        B.flat_z(m, -0.32, 0.32, 0.05, 0.29, 0.0135, 'cardb')
        txt(m, 'HOME', 0.06, 0.0, 0.17, 0.014, 'woodD', face='up', font='display', valign='m', maxw=0.4)
        bb(m, -0.75, -0.42, 0.05, 0.3, 0.0, 0.015, 'black')
        for k, dx in enumerate((-0.68, -0.55)):
            with at(m, dx, 0.17, 0.015, deg=8 * k):
                X.soft_hull(m, [(sx * 0.045, y, z) for sx in (-1, 1) for (y, z) in ((-0.13, 0.0), (0.12, 0.0), (0.13, 0.05), (0.06, 0.06), (0.05, 0.3), (-0.05, 0.3), (-0.06, 0.08), (-0.13, 0.06))], 'green', bulge=0.04)
                bb(m, -0.05, 0.05, -0.14, 0.14, -0.003, 0.02, 'black', ink=False)
        X.soft_hull(m, [(0.55 + sx * w, 0.17 + sy * d, z) for (w, d, z) in ((0.2, 0.17, 0.0), (0.23, 0.19, 0.62)) for sx in (-1, 1) for sy in (-1, 1)], 'blue', bulge=0.03)
        X.soft_hull(m, [(0.55 + sx * 0.245, 0.17 + sy * 0.205, z) for sx in (-1, 1) for sy in (-1, 1) for z in (0.62, 0.66)] + [(0.55, 0.17, 0.68)], 'blue', bulge=0.05)
        A = X.art('ink', 0.06)
        A.form([(0.0, 0.8), (0.7, -0.4), (-0.7, -0.4)], 'paper', lo='blueL')
        A.flat([(0.0, 0.42), (0.36, -0.2), (-0.36, -0.2)], 'blue')
        X.draw_art(m, A, 0.55, 0.34, -0.022, 0.09)
    cols += [cb(4.65, -2.0, 0.0, 4.85, 2.3, top + 1.15), cb(1.9, -0.25, top, 4.6, 2.3, top + 4.0)]
    make('Landing', m, ao, bevel=0.03, cols=cols)


def build_cable(pal, ao):
    """an orange extension cord lying on the floor (1 m along X, a lazy S), for floor-mark runs"""
    m = new(pal)
    pts = [(-0.5 + i / 8, 0.12 * math.sin(i / 8 * 2 * math.pi), 0.045) for i in range(9)]
    X.tube(m, pts, 0.04, 'orange', seg=6, ink=False, caps=False)
    make('F_Cable', m, ao)
