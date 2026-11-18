"""kit-garage: the loose props of the car bay and the workshop (see gw_base.py), modelled at real size and built x6:
Mower, Barrow, MopBucket (with water), ShopVac, Fridge, Heater, BoxFan, Ladder, Sacks, Lumber, Cartons_A / _B,
PaintStack, TyreStack, JerryCan, OilCans, Battery, Clutter_A / _B (floor scatter, no collision), ToolSpill (a toolbox
opened out on the floor, its tools fanned round it), Hose (a coiled garden hose with its spray gun)."""
import math
import random

from gw_base import *  # noqa: F401,F403
import gw_base as B
import mx_lib as X

S = SC


def mower(m):
    """a push mower: the pressed deck with its side discharge, four wheels on height levers, the engine with its
    recoil starter and fuel cap, the folding handle with the bail bar, the grass bag"""
    X.soft_hull(m, [(sx * w, sy * d, z) for (w, d, z) in ((0.27, 0.24, 0.05), (0.26, 0.23, 0.16), (0.22, 0.19, 0.2)) for sx in (-1, 1) for sy in (-1, 1)], 'green', bulge=0.04)
    B.flat_y(m, -0.2, 0.2, -0.236, 0.09, 0.13, 'greenD')
    txt(m, 'LAWNPRO', 0.035, 0.0, -0.237, 0.095, 'yellow', font='display', maxw=0.3)
    for (x, y) in ((-0.24, -0.2), (0.24, -0.2), (-0.24, 0.2), (0.24, 0.2)):
        B.tyre(m, x + (0.03 if x > 0 else -0.03), y, 0.09, 0.09, 0.045, axis='x', seg=12, tread=False, nuts=0)
    X.ccyl(m, 0.0, 0.03, 0.2, 0.11, 0.14, 'black', ch=0.02, seg=14)
    X.ccyl(m, 0.0, 0.03, 0.34, 0.09, 0.05, 'steel', ch=0.012, seg=14)
    X.ccyl(m, 0.0, 0.03, 0.39, 0.03, 0.02, 'black', ch=0.005, seg=10)
    X.ccyl(m, 0.07, -0.05, 0.3, 0.025, 0.06, 'toolR', ch=0.005, seg=10)
    for sx in (-1, 1):
        X.tube(m, [(sx * 0.2, 0.18, 0.18), (sx * 0.2, 0.42, 0.55), (sx * 0.2, 0.62, 0.92)], 0.012, 'black', seg=8)
    B.rod(m, (-0.2, 0.62, 0.92), (0.2, 0.62, 0.92), 0.013, 'black', seg=10)
    X.tube(m, [(-0.18, 0.58, 0.88), (-0.18, 0.5, 0.9), (0.18, 0.5, 0.9), (0.18, 0.58, 0.88)], 0.007, 'toolR', seg=6)
    X.tube(m, [(0.15, 0.6, 0.9), (0.1, 0.4, 0.6), (0.06, 0.15, 0.3)], 0.003, 'black', seg=5, ink=False)
    # the grass bag behind the deck, on its frame
    X.soft_hull(m, [(sx * w, y, z) for (w, y, z) in ((0.2, 0.24, 0.1), (0.2, 0.24, 0.3), (0.23, 0.5, 0.08), (0.22, 0.55, 0.4)) for sx in (-1, 1)], 'greenD', bulge=0.1)
    for k in range(4):
        B.flat_x(m, 0.231, 0.26 + k * 0.07, 0.29 + k * 0.07, 0.12, 0.34, 'green', face=1)


def barrow(m):
    """a wheelbarrow: the pressed steel tray (soil in it), two handles running back from the wheel fork, the
    pneumatic wheel, the legs with their feet"""
    X.soft_hull(m, [(x, sy * w, z) for (x, w, z) in ((-0.15, 0.2, 0.3), (0.25, 0.22, 0.3), (-0.35, 0.33, 0.58), (0.4, 0.36, 0.58), (0.45, 0.3, 0.52)) for sy in (-1, 1)], 'blue', bulge=0.05)
    X.soft_hull(m, [(x, sy * w, z) for (x, w, z) in ((-0.3, 0.28, 0.555), (0.36, 0.32, 0.555)) for sy in (-1, 1)] + [(0.0, 0.0, 0.64), (-0.15, 0.1, 0.6), (0.2, -0.12, 0.61), (0.1, 0.15, 0.62)], 'woodD', bulge=0.12)
    for sy in (-1, 1):
        X.tube(m, [(-0.62, sy * 0.06, 0.26), (-0.2, sy * 0.22, 0.32), (0.5, sy * 0.28, 0.45), (0.9, sy * 0.3, 0.55)], 0.016, 'grey', seg=8)
        B.rod(m, (0.82, sy * 0.3, 0.53), (0.98, sy * 0.3, 0.57), 0.02, 'black', seg=10)
        B.rod(m, (0.3, sy * 0.25, 0.4), (0.38, sy * 0.25, 0.0), 0.014, 'grey', seg=8)
        X.hullp(m, [(0.38 + dx, sy * 0.25 + dy, dz) for dx in (-0.05, 0.05) for dy in (-0.03, 0.03) for dz in (0.0, 0.015)], 'grey', ink=False)
    B.tyre(m, -0.62, 0.0, 0.2, 0.2, 0.09, axis='y', seg=14, nuts=0)


def mop_bucket(m):
    """a yellow janitor's mop bucket on castors, grey water in it, the side-press wringer, the mop leaning in it"""
    X.soft_hull(m, [(sx * w, sy * d, z) for (w, d, z) in ((0.2, 0.15, 0.06), (0.22, 0.165, 0.23), (0.24, 0.18, 0.4)) for sx in (-1, 1) for sy in (-1, 1)], 'yellow', bulge=0.05)
    for (sx, sy, w, d) in ((-1, 0, 0.012, 0.185), (1, 0, 0.012, 0.185), (0, -1, 0.245, 0.012), (0, 1, 0.245, 0.012)):   # the rolled rim
        B.rod(m, (sx * 0.233 - (0.233 if sy else 0) * 1, sy * 0.173 - (0.173 if sx else 0), 0.405), (sx * 0.233 + (0.233 if sy else 0), sy * 0.173 + (0.173 if sx else 0), 0.405), 0.02 if sx else 0.017, 'yellow', seg=8)
    poly(m, [(sx * 0.215, sy * 0.155, 0.34) for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 'water', (0, 0, 1))
    for (dx, dy, r) in ((0.08, 0.04, 0.03), (-0.1, -0.06, 0.02), (0.13, -0.08, 0.015)):
        disc(m, dx, dy, 0.343, r, 'waterD', seg=10)
    for (x, y) in ((-0.17, -0.13), (0.17, -0.13), (-0.17, 0.13), (0.17, 0.13)):
        B.rod(m, (x - 0.02, y, 0.03), (x + 0.02, y, 0.03), 0.03, 'black', seg=10)
    # the wringer: a grey press box on the rim with its lever
    X.hullp(m, [(x, sy * 0.12, z) for x in (0.08, 0.24) for sy in (-1, 1) for z in (0.42, 0.62)] + [(0.24, 0.0, 0.66)], 'grey')
    B.rod(m, (0.2, 0.0, 0.6), (-0.05, 0.0, 1.0), 0.014, 'grey', seg=8)
    B.flat_y(m, -0.12, 0.04, -0.186, 0.15, 0.3, 'label')
    txt(m, 'WET', 0.05, -0.04, -0.187, 0.19, 'toolR', font='display', maxw=0.12)
    # the mop: the handle leaning out, the strands in the water
    B.rod(m, (-0.05, 0.02, 0.32), (-0.25, 0.1, 1.35), 0.014, 'woodL', seg=8)
    for i in range(8):
        a = i / 8 * 2 * math.pi
        X.tube(m, [(-0.05, 0.02, 0.36), (-0.05 + math.cos(a) * 0.08, 0.02 + math.sin(a) * 0.07, 0.33)], 0.012, 'cream', seg=5, ink=False)


def shop_vac(m):
    """a wet/dry shop vac: the drum on its caster base, the motor head with the switch and handle, the hose coiled
    round it, the floor nozzle"""
    X.ccyl(m, 0.0, 0.0, 0.05, 0.2, 0.36, 'toolR', ch=0.03, seg=16, r_top=0.21)
    X.ccyl(m, 0.0, 0.0, 0.0, 0.22, 0.06, 'black', ch=0.015, seg=16)
    X.ccyl(m, 0.0, 0.0, 0.41, 0.2, 0.12, 'black', ch=0.03, seg=16, r_top=0.16)
    X.tube(m, [(-0.12, 0.0, 0.54), (-0.12, 0.0, 0.62), (0.12, 0.0, 0.62), (0.12, 0.0, 0.54)], 0.018, 'black', seg=8)
    X.hullp(m, [(dx, -0.16 + dy, 0.47 + dz) for dx in (-0.025, 0.025) for dy in (-0.02, 0.0) for dz in (0.0, 0.03)], 'yellow', ink=False)
    for k in range(3):
        r = 0.23 + k * 0.03
        X.tube(m, [(math.cos(a) * r, math.sin(a) * r, 0.25 + k * 0.03 + 0.03 * math.sin(a * 2)) for a in [i / 10 * 2 * math.pi for i in range(11)]], 0.025, 'grey', seg=6, ink=k == 2, caps=False)
    X.tube(m, [(0.0, -0.2, 0.3), (0.12, -0.3, 0.25), (0.25, -0.33, 0.1), (0.3, -0.33, 0.02)], 0.025, 'grey', seg=8)
    X.hullp(m, [(0.3 + dx, -0.33 + dy, dz) for dx in (-0.04, 0.04) for dy in (-0.12, 0.12) for dz in (0.0, 0.03)], 'black')
    txt(m, 'SHOPVAC', 0.05, 0.0, -0.2, 0.2, 'label', font='display', face='y-', maxw=0.25)


def fridge(m):
    """an old garage fridge (0.7 x 0.7 x 1.6 m): a rounded top, the chrome lever handle, the badge, the kick grille,
    magnets and a takeaway menu on the door"""
    X.soft_hull(m, [(sx * 0.35, sy * 0.33, z) for sx in (-1, 1) for sy in (-1, 1) for z in (0.06, 0.8, 1.5)] +
                [(sx * 0.3, sy * 0.3, 1.6) for sx in (-1, 1) for sy in (-1, 1)] + [(0, sy * 0.33, 1.58) for sy in (-1, 1)], 'cream', bulge=0.02)
    bb(m, -0.33, 0.33, -0.34, -0.31, 0.12, 1.52, 'cream')
    B.flat_y(m, -0.33, 0.33, -0.343, 1.05, 1.06, 'grey')
    X.hullp(m, [(0.24 + dx, -0.34 - dy, 0.9 + dz) for dx in (-0.025, 0.025) for dy in (0.0, 0.05) for dz in (0.0, 0.32)], 'chrome')
    B.flat_y(m, -0.12, 0.12, -0.345, 1.36, 1.42, 'chrome')
    txt(m, 'FROSTLINE', 0.035, 0.0, -0.346, 1.375, 'navy', font='display', maxw=0.22)
    bb(m, -0.33, 0.33, -0.345, -0.3, 0.0, 0.1, 'grey')
    UK.grille(UK.PMX(m), -0.3, 0.3, 0.015, 0.085, -0.345, -1, 'black', slat=0.01, pitch=0.022)
    # door clutter: a takeaway menu under two magnets, a child's drawing of the car, a calendar card
    with at(m, -0.15, -0.346, 0.8):
        B.flat_y(m, -0.1, 0.1, 0.0, 0.0, 0.28, 'paper')
        for j in range(6):
            B.flat_y(m, -0.08, 0.06 - 0.03 * (j % 2), -0.002, 0.04 + j * 0.035, 0.05 + j * 0.035, 'grey')
        txt(m, 'PIZZA', 0.035, 0.0, -0.002, 0.23, 'toolR', font='display')
        for xx in (-0.06, 0.06):
            with at(m, xx, -0.002, 0.27, rx=90):
                X.ccyl(m, 0.0, 0.0, 0.0, 0.015, 0.012, 'toolR' if xx < 0 else 'blue', ch=0.004, seg=10)
    with at(m, 0.05, -0.3465, 0.42):
        A = X.art('black', 0.06)
        A.flat(UK.rect(-1.2, -0.9, 1.2, 0.9), 'paper')
        A.form([(-0.9, -0.3), (0.9, -0.3), (0.85, 0.05), (0.4, 0.15), (0.2, 0.45), (-0.4, 0.45), (-0.6, 0.1), (-0.9, 0.0)], 'carB', lo='carBD')
        A.form(UK.circ(-0.5, -0.35, 0.2, n=10), 'black')
        A.form(UK.circ(0.5, -0.35, 0.2, n=10), 'black')
        A.form(UK.star(0.85, 0.6, 0.2, 0.09), 'yellow', lo='orange')
        A.flat(UK.rect(-1.2, -0.9, 1.2, -0.6), 'green')
        X.draw_art(m, A, 0.0, 0.0, 0.0, 0.08)


def heater(m):
    """a gas water heater: the tall jacket with its top pipes (cold in, hot out, the flue), the gas valve, the pressure
    relief valve and its drain pipe, the rating sticker"""
    X.ccyl(m, 0.0, 0.0, 0.0, 0.25, 1.4, 'cream', ch=0.03, seg=18)
    X.ccyl(m, 0.0, 0.0, 1.4, 0.22, 0.06, 'cream', ch=0.02, seg=18)
    B.rod(m, (0.0, 0.0, 1.45), (0.0, 0.0, 1.8), 0.05, 'steel', seg=12)
    for sx in (-1, 1):
        B.rod(m, (sx * 0.12, 0.05, 1.42), (sx * 0.12, 0.05, 1.8), 0.012, 'copper', seg=8)
        X.ccyl(m, sx * 0.12, 0.05, 1.6, 0.02, 0.03, 'brass' if sx > 0 else 'toolR', ch=0.004, seg=8)
    X.hullp(m, [(dx, -0.25 - dy, 0.25 + dz) for dx in (-0.06, 0.06) for dy in (0.0, 0.07) for dz in (0.0, 0.11)], 'black')
    B.rod(m, (0.0, -0.32, 0.3), (0.0, -0.36, 0.3), 0.03, 'toolR', seg=10)
    B.rod(m, (0.2, -0.16, 1.2), (0.26, -0.2, 1.2), 0.015, 'brass', seg=8)
    B.rod(m, (0.26, -0.2, 1.2), (0.26, -0.2, 0.1), 0.01, 'copper', seg=8, ink=False)
    with at(m, -0.12, -0.2, 0.7, deg=30):
        B.flat_y(m, -0.07, 0.07, -0.05, 0.0, 0.18, 'label')
        for j in range(5):
            B.flat_y(m, -0.06, 0.04 - 0.02 * (j % 2), -0.052, 0.02 + j * 0.03, 0.028 + j * 0.03, 'grey')
        B.flat_y(m, -0.06, 0.06, -0.052, 0.15, 0.17, 'toolR')


def box_fan(m):
    """a box fan on the floor: the square housing with a carry handle, the front grille rings and spokes, the blades
    behind, the speed knob"""
    bb(m, -0.27, 0.27, -0.07, 0.07, 0.0, 0.56, 'cream')
    for (r, c) in ((0.24, 'grey'), (0.17, 'grey'), (0.1, 'grey')):
        X.tube(m, [(math.cos(a) * r, -0.075, 0.28 + math.sin(a) * r) for a in [i / 14 * 2 * math.pi for i in range(15)]], 0.005, c, seg=5, ink=False, caps=False)
    for i in range(8):
        a = i / 8 * 2 * math.pi
        B.rod(m, (math.cos(a) * 0.03, -0.075, 0.28 + math.sin(a) * 0.03), (math.cos(a) * 0.245, -0.075, 0.28 + math.sin(a) * 0.245), 0.004, 'grey', seg=5, ink=False)
    for i in range(5):
        a = i / 5 * 2 * math.pi
        X.hullp(m, [(math.cos(a + da) * r, -0.035, 0.28 + math.sin(a + da) * r) for (da, r) in ((-0.2, 0.05), (0.25, 0.06), (0.35, 0.2), (-0.15, 0.21))] +
                [(math.cos(a) * 0.12, -0.025, 0.28 + math.sin(a) * 0.12)], 'blueL', ink=False)
    X.tube(m, [(-0.1, 0.0, 0.56), (-0.08, 0.0, 0.62), (0.08, 0.0, 0.62), (0.1, 0.0, 0.56)], 0.014, 'grey', seg=8)
    with at(m, 0.21, -0.07, 0.5, rx=90):
        X.ccyl(m, 0.0, 0.0, 0.0, 0.02, 0.02, 'black', ch=0.005, seg=10)


def ladder(m):
    """an aluminium step ladder standing open: two rails with flat steps and the back rails with braces, the top
    cap with its paint tray, the spreader bars, rubber feet"""
    h, w = 1.5, 0.25
    for sx in (-1, 1):
        B.rod(m, (sx * w, -0.3, 0.0), (sx * 0.2, 0.0, h), 0.014, 'steel', seg=8)
        B.rod(m, (sx * w, 0.45, 0.0), (sx * 0.2, 0.06, h - 0.05), 0.012, 'steel', seg=8)
        for (yy, zz) in ((-0.3, 0.0), (0.45, 0.0)):
            X.hullp(m, [(sx * w + dx, yy + dy, dz) for dx in (-0.025, 0.025) for dy in (-0.025, 0.025) for dz in (0.0, 0.04)], 'black', ink=False)
        X.tube(m, [(sx * 0.23, -0.15, 0.75), (sx * 0.23, 0.05, 0.72), (sx * 0.23, 0.25, 0.75)], 0.006, 'steelD', seg=5, ink=False)
    for k in range(4):
        t = (k + 1) / 5
        y = -0.3 + 0.3 * t
        bb(m, -w * (1 - 0.2 * t) + 0.01, w * (1 - 0.2 * t) - 0.01, y - 0.045, y + 0.045, h * t - 0.015, h * t + 0.012, 'steel')
    bb(m, -0.24, 0.24, -0.06, 0.12, h, h + 0.06, 'orange')
    bb(m, -0.2, 0.2, 0.12, 0.3, h - 0.25, h - 0.22, 'orange', ink=False)
    for k in range(2):
        B.rod(m, (-0.195, 0.15 + k * 0.1, h - 0.24), (0.195, 0.15 + k * 0.1, h - 0.24), 0.006, 'steel', seg=6, ink=False)


def sacks(m, rnd):
    """three bags of potting mix / cement / fertiliser stacked crosswise: woven sacks, printed fronts"""
    for i, (y, z, deg, c) in enumerate(((0.0, 0.0, 0.0, 'cardbL'), (0.02, 0.12, 8.0, 'green'), (-0.03, 0.235, -5.0, 'cream'))):
        with at(m, 0.0, y, z, deg):
            UI.sack(K(m), -0.32, 0.32, 0.0, 0.42, 0.0, 0.12, c, k0=i)
            B.flat_z(m, -0.15, 0.15, -0.12, 0.12, 0.12 * 0.98 + 0.004, 'label')
            word = ['CEMENT', 'POTTING', 'FEED'][i]
            txt(m, word, 0.05, 0.0, 0.0, 0.12 * 0.98 + 0.007, ['grey', 'greenD', 'orange'][i], face='up', font='display', valign='m', maxw=0.26)


def lumber(m, rnd):
    """a pile of 2x4 and 1x6 offcuts on two bearers: varied lengths, end grain painted on the cut ends"""
    for x in (-0.28, 0.28):
        bb(m, x - 0.04, x + 0.04, -0.25, 0.25, 0.0, 0.045, 'woodD')
    z = 0.045
    for row in range(3):
        y = -0.2
        while y < 0.2:
            wd = rnd.choice((0.09, 0.14))
            th = 0.038 if wd < 0.1 else 0.02
            L = rnd.uniform(0.7, 0.92)
            x0 = rnd.uniform(-0.48, -0.4)
            bb(m, x0, x0 + L, y, y + wd - 0.004, z, z + th, rnd.choice(['woodL', 'ply', 'wood']))
            for xe in (x0 - 0.003, x0 + L + 0.003):
                B.flat_x(m, xe, y + 0.004, y + wd - 0.008, z + 0.004, z + th - 0.004, 'grain', face=-1 if xe < 0 else 1)
            y += wd
        z += 0.04


def cartons(m, rnd, v):
    if v == 'A':
        B.carton(m, -0.2, 0.2, -0.15, 0.15, 0.0, 0.3, word='BRAKE PADS', art=lambda A: (A.form(UK.circ(0, 0, 0.9, n=14), 'steel', lo='steelD', hi='chrome'), A.flat(UK.circ(0, 0, 0.35, n=10), 'black')))
        B.carton(m, -0.15, 0.13, -0.11, 0.12, 0.3, 0.48, c='cardbL', word='FILTERS')
    else:
        B.carton(m, -0.22, 0.22, -0.15, 0.15, 0.0, 0.26, open_top=True, word='SPARES')
        B.oil_bottle(m, -0.1, 0.02, 0.26, c='yellow')
        B.oil_bottle(m, 0.05, -0.04, 0.26, c='blue', deg=15.0)
        B.carton(m, 0.24, 0.42, -0.12, 0.12, 0.0, 0.16, c='cardbL', label=None, word='BULBS')


def paint_stack(m, rnd):
    cols = ['toolR', 'blue', 'green', 'yellow', 'navy']
    for i, (x, y, z) in enumerate(((-0.09, -0.07, 0.0), (0.09, -0.07, 0.0), (0.0, 0.09, 0.0), (0.0, 0.0, 0.19), (0.02, 0.01, 0.38))):
        B.paint_can(m, x, y, z, art=cols[i], drip=cols[i] if i % 2 else None, handle=i in (3, 4), seg=10)


def tyre_stack(m, rnd):
    for i in range(3):
        dx, dy = rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03)
        B.tyre_flat(m, dx, dy, i * 0.205, 0.31, 0.2, seg=16, wheel=False)


def battery(m):
    """a car battery: the black case with its lid ribs, the red and black terminal posts with caps, the carry strap,
    the label"""
    bb(m, -0.13, 0.13, -0.085, 0.085, 0.0, 0.17, 'black')
    bb(m, -0.135, 0.135, -0.09, 0.09, 0.17, 0.19, 'black')
    for (x, c) in ((-0.09, 'toolR'), (0.09, 'black')):
        X.ccyl(m, x, -0.04, 0.19, 0.017, 0.025, 'steel', ch=0.004, seg=10)
        X.ccyl(m, x, -0.04, 0.208, 0.022, 0.02, c, ch=0.005, seg=10)
    X.tube(m, [(-0.13, 0.03, 0.17), (-0.1, 0.03, 0.27), (0.1, 0.03, 0.27), (0.13, 0.03, 0.17)], 0.008, 'black', seg=6)
    B.flat_y(m, -0.1, 0.1, -0.0905, 0.04, 0.13, 'blue')
    for k in range(3):   # the maker's flash: three slanted stripes
        poly(m, [(-0.08 + k * 0.05, -0.0915, 0.092), (-0.05 + k * 0.05, -0.0915, 0.092), (-0.03 + k * 0.05, -0.0915, 0.122), (-0.06 + k * 0.05, -0.0915, 0.122)], 'label', (0, -1, 0))
    flat_y(m, -0.06, 0.06, -0.0915, 0.05, 0.07, 'yellow')   # the voltage band


def clutter(m, rnd, v):
    if v == 'A':    # a spanner, nuts and a washer on an oily rag
        poly(m, [(-0.12, -0.08, 0.002), (0.13, -0.1, 0.002), (0.16, 0.06, 0.002), (0.02, 0.12, 0.002), (-0.15, 0.07, 0.002)], 'grey', (0, 0, 1))
        B.wrench(m, 0.0, 0.0, 0.003, L=0.22, deg=25.0)
        for (x, y) in ((0.12, 0.1), (-0.1, 0.11), (0.15, -0.08)):
            X.hullp(m, [(x + math.cos(k / 6 * 2 * math.pi) * 0.012, y + math.sin(k / 6 * 2 * math.pi) * 0.012, dz) for k in range(6) for dz in (0.0, 0.01)], 'chrome', ink=False)
    else:           # a screwdriver, a socket, a screw, a pencil
        B.screwdriver(m, -0.05, 0.03, 0.0, -15.0, c='toolR')
        X.ccyl(m, 0.12, -0.06, 0.0, 0.016, 0.03, 'chrome', ch=0.003, seg=12)
        B.rod(m, (-0.12, -0.08, 0.004), (0.02, -0.12, 0.004), 0.004, 'yellow', seg=6)


def tool_spill(m, rnd):
    """a cantilever toolbox put down in a hurry: the red box with its lid flung back against the rear, the top tray
    lifted out onto the floor in front, and the tools fanned out round it -- a spanner, a screwdriver, loose
    sockets"""
    X.cbox(m, -0.24, 0.24, -0.02, 0.19, 0.0, 0.22, 'toolR', ch=0.012)
    flat_z(m, -0.225, 0.225, -0.005, 0.175, 0.2208, 'black')                        # the open top: dark inside
    for (x0, x1, y0, y1) in ((-0.235, 0.235, -0.015, -0.005), (-0.235, 0.235, 0.175, 0.185), (-0.235, -0.225, -0.005, 0.175), (0.225, 0.235, -0.005, 0.175)):
        m.bx(x0, x1, y0, y1, 0.212, 0.226, 'toolRD', hull='none')                     # the rolled rim
    rod(m, (0.06, 0.04, 0.2), (0.18, 0.13, 0.25), 0.012, 'toolR', seg=8)                # a handle showing inside
    # the lid, hinged at the back top edge and flung back to hang against the rear, its carry handle out
    bb(m, -0.238, 0.238, 0.195, 0.212, 0.012, 0.222, 'toolR')
    rod(m, (-0.23, 0.198, 0.224), (0.23, 0.198, 0.224), 0.006, 'steel', seg=6, ink=False)
    X.tube(m, [(-0.09, 0.213, 0.1), (-0.075, 0.25, 0.1), (0.075, 0.25, 0.1), (0.09, 0.213, 0.1)], 0.008, 'black', seg=6)
    for sx in (-1, 1):                                                               # the end handles, the latches
        X.tube(m, [(sx * 0.241, 0.03, 0.15), (sx * 0.262, 0.04, 0.155), (sx * 0.262, 0.14, 0.155), (sx * 0.241, 0.15, 0.15)], 0.007, 'steelD', seg=6, ink=False)
        m.bx(sx * 0.16 - 0.02, sx * 0.16 + 0.02, -0.03, -0.019, 0.17, 0.215, 'chrome', hull='none')
    flat_y(m, -0.12, 0.12, -0.0235, 0.05, 0.13, 'label')                            # the maker's badge: a red chevron
    poly(m, [(-0.09, -0.0245, 0.07), (0.0, -0.0245, 0.112), (0.09, -0.0245, 0.07), (0.09, -0.0245, 0.085), (0.0, -0.0245, 0.124), (-0.09, -0.0245, 0.085)], 'toolRD', (0, -1, 0))
    flat_y(m, -0.1, 0.1, -0.0245, 0.056, 0.062, 'black')
    flat_y(m, -0.235, 0.235, -0.0235, 0.015, 0.03, 'black')                         # the kick strip
    # the top tray on the floor in front: its base, the four low walls, what is left in it
    m.bx(-0.2, 0.1, -0.2, -0.08, 0.0, 0.008, 'toolR', hull='none')
    for (x0, x1, y0, y1) in ((-0.2, 0.1, -0.2, -0.19), (-0.2, 0.1, -0.09, -0.08), (-0.2, -0.19, -0.19, -0.09), (0.09, 0.1, -0.19, -0.09)):
        m.bx(x0, x1, y0, y1, 0.008, 0.045, 'toolRD', hull='none')
    for (x, y, r) in ((-0.16, -0.13, 0.014), (-0.11, -0.15, 0.017), (-0.03, -0.13, 0.02)):
        m.cy((x, y, 0.008), r, r, 0.036, 'chrome', seg=8, hull='none')
    # spilled round it
    B.wrench(m, -0.36, -0.16, 0.0, L=0.22, deg=25.0)
    B.screwdriver(m, -0.38, 0.12, 0.0, 70.0, c='toolR')
    for (x, y, r) in ((0.15, -0.06, 0.013), (-0.3, -0.03, 0.016), (0.24, -0.24, 0.019)):
        m.cy((x, y, 0.0), r, r, 0.034, 'chrome', seg=8, hull='none')
        poly(m, [(x + math.cos(k / 6 * 2 * math.pi) * r * 0.6, y + math.sin(k / 6 * 2 * math.pi) * r * 0.6, 0.0345) for k in range(6)], 'black', (0, 0, 1))


def hose(m, rnd):
    """a garden hose coiled loosely on the floor: four slumped turns and a bit, the tail run out to a brass
    connector and the spray gun lying off the end"""
    r0, pts, n = 0.012, [], 10
    for i in range(int(4.25 * n) + 1):
        a = i / n * 2 * math.pi
        k = i / n
        R = 0.26 - 0.011 * math.sin(a * 0.5 + k) + 0.006 * math.sin(a * 3 + k * 2)
        z = r0 + 0.019 * k * (0.75 + 0.25 * math.cos(a - 1.0))
        pts.append((math.cos(a) * R + 0.012 * math.sin(k * 2), math.sin(a) * R * 0.96, z))
    # off the top turn, down to the floor and out to the side
    ex, ey, ez = pts[-1]
    pts += [(ex + 0.01, ey + 0.035, ez - 0.03), (0.04, 0.31, r0), (0.16, 0.36, r0), (0.22, 0.37, r0)]
    X.tube(m, pts, r0, 'green', seg=10, ink=False, caps=True)
    # the brass connector, the spray gun
    rod(m, (0.22, 0.37, r0), (0.25, 0.375, r0), 0.016, 'brass', seg=10, ch=0.003)
    with at(m, 0.255, 0.375, 0.0, deg=-35.0):
        X.hullp(m, [(u, sv * 0.016, h) for (u, h0, h1) in ((0.0, 0.0, 0.035), (0.13, 0.004, 0.04)) for sv in (-1, 1) for h in (h0, h1)], 'black')
        rod(m, (0.13, 0.0, 0.022), (0.2, 0.0, 0.022), 0.01, 'green', seg=10, ch=0.003)
        X.hullp(m, [(u, sv * 0.014, h) for (u, h) in ((0.03, 0.035), (0.05, 0.035), (0.04, 0.09), (0.0, 0.1)) for sv in (-1, 1)], 'black')
        X.hullp(m, [(u, sv * 0.008, h) for (u, h) in ((0.06, 0.03), (0.08, 0.03), (0.075, 0.075), (0.055, 0.07)) for sv in (-1, 1)], 'green', ink=False)


def build_more(pal, ao):
    rnd = random.Random(11)
    specs = [
        ('Mower', lambda m: mower(m), [cb(-1.8, -1.6, 0.0, 1.8, 1.6, 2.5), cb(-1.4, 1.6, 0.0, 1.4, 3.9, 5.6)]),
        ('Barrow', lambda m: barrow(m), [cb(-4.0, -2.2, 0.0, 3.0, 2.2, 3.9), cb(3.0, -2.0, 0.0, 6.0, 2.0, 3.5)]),
        ('MopBucket', lambda m: mop_bucket(m), [cb(-1.5, -1.15, 0.0, 1.5, 1.15, 2.6)]),
        ('ShopVac', lambda m: shop_vac(m), [cb(-1.5, -1.5, 0.0, 1.5, 1.5, 3.8)]),
        ('Fridge', lambda m: fridge(m), [cb(-2.1, -2.1, 0.0, 2.1, 2.0, 9.6)]),
        ('Heater', lambda m: heater(m), [cb(-1.5, -1.5, 0.0, 1.5, 1.5, 9.0)]),
        ('BoxFan', lambda m: box_fan(m), [cb(-1.65, -0.45, 0.0, 1.65, 0.45, 3.4)]),
        ('Ladder', lambda m: ladder(m), [cb(-1.6, -1.9, 0.0, 1.6, 2.8, 9.4)]),
        ('Sacks', lambda m: sacks(m, rnd), [cb(-2.0, -1.4, 0.0, 2.0, 1.4, 2.2)]),
        ('Lumber', lambda m: lumber(m, rnd), [cb(-3.0, -1.5, 0.0, 3.0, 1.5, 1.3)]),
        ('Cartons_A', lambda m: cartons(m, rnd, 'A'), [cb(-1.25, -0.95, 0.0, 1.25, 0.95, 1.8), cb(-0.9, -0.7, 1.8, 0.8, 0.75, 2.9)]),
        ('Cartons_B', lambda m: cartons(m, rnd, 'B'), [cb(-1.35, -0.95, 0.0, 2.55, 0.95, 1.6)]),
        ('PaintStack', lambda m: paint_stack(m, rnd), [cb(-1.1, -1.0, 0.0, 1.1, 1.1, 3.4)]),
        ('TyreStack', lambda m: tyre_stack(m, rnd), [cb(-1.9, -1.9, 0.0, 1.9, 1.9, 3.7)]),
        ('JerryCan', lambda m: B.jerry_can(m, 0.0, 0.0, 0.0), [cb(-1.05, -0.55, 0.0, 1.05, 0.55, 3.1)]),
        ('OilCans', lambda m: (B.oil_bottle(m, -0.04, -0.02, 0.0, c='blue'), B.oil_bottle(m, 0.07, 0.05, 0.0, c='yellow', deg=30.0), B.spray_can(m, -0.06, 0.08, 0.0, c='toolR')), [cb(-0.55, -0.55, 0.0, 0.7, 0.75, 1.4)]),
        ('Battery', lambda m: battery(m), [cb(-0.85, -0.55, 0.0, 0.85, 0.55, 1.65)]),
        ('Clutter_A', lambda m: clutter(m, rnd, 'A'), None),
        ('ToolSpill', lambda m: tool_spill(m, rnd), [cb(-1.44, -0.12, 0.0, 1.44, 1.3, 1.36)]),
        ('Hose', lambda m: hose(m, rnd), [cb(-1.7, -1.6, 0.0, 1.75, 1.6, 0.62)]),
    ]
    for name, fn, cols in specs:
        m = new(pal)
        with at(m, 0, 0, 0, s=S):
            fn(m)
        make(name, m, ao, bevel=0.03, cols=cols)
