"""kit-derelictlab: the facility's furniture and decay (see dl_base.py).

TestBay [8, 6]: a blast-proof test cell open to the hall (thick concrete walls with scorched faces, a cracked
  observation window in the back wall, a target dummy on its post, shell casings, a hazard sill). Bench [4, 2]: a steel
  workbench with a vice, a prototype's head and hand on it, tools, a parts bin, a fallen stool. Rack [4, 1]: a parts
  rack hung with robot arms and legs, servo boxes on its shelves. Crates [2, 2]: parts crates, one burst open.
Shelf_A / _B [4, 1]: archive shelving with box files and binders (B half emptied, boxes on the floor).
  Shelf_Fallen [4, 2]: a toppled shelving unit, its files spilled. Files [2, 1]: filing cabinets, a drawer hanging
  open. Drafting [3, 2]: a drawing board with a robot leg blueprint and a lamp. Console [4, 2]: a dead control desk
  (dark screens, switch banks, a chair knocked back). Server [2, 1]: a dead server rack, its door open.
Rubble_A / _B [2, 2]: fallen concrete and rebar. Slab [4, 2]: a roof panel fallen and leaning on its own rubble.
Puddle [4, 4]: rainwater under the open roof (no collision). Sapling [2, 2]: a birch sapling and ferns growing out of
  the cracked floor. Weeds: grass and moss in a crack (no collision). Papers: loose sheets and a binder (no
  collision). Stair [2, 8]: a steel stair up to the mezzanine at 3.6 m. RailFull / RailHalf / RailPost: its railing."""
import math
import random

from dl_base import *  # noqa: F401,F403
import dl_base as B
import mx_lib as X


def test_bay(pal, ao):
    m = new(pal)
    rnd = random.Random(1)
    t = 0.45
    # back wall with the observation window, two side walls, all open to the hall (-Y)
    bb(m, -4.0, 4.0, 2.55, 3.0, 0.0, 3.6, 'conc', ch=0.03)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 4.0, sx * (4.0 - t)))
        bb(m, x0, x1, -3.0, 2.6, 0.0, 3.6, 'conc', ch=0.03)
        bb(m, x0 - 0.02, x1 + 0.02, -3.05, 2.65, 3.6, 3.75, 'concD', ch=0.02)
        hazard(m, x0 + 0.02, x1 - 0.02, 0.0, 0.5, -3.004, n=2)
        with at(m, sx * (4.0 - t), 0.0, 0.0, deg=90 * sx):
            for j in range(3):
                B.patch_y(m, rnd, rnd.uniform(-2.0, 2.0), rnd.uniform(0.6, 2.6), -0.004 - 0.004 * j, rnd.uniform(0.3, 0.6), rnd.uniform(0.2, 0.5), 'grime')
            for _ in range(5):
                B.chunk(m, rnd, rnd.uniform(-2.4, 2.4), -0.05, rnd.uniform(0.6, 3.0), 0.06, 'concD', flat=0.5)
            for k in range(3):
                flat_y(m, -2.95, 2.95, -0.02, 0.9 + k * 0.9, 0.93 + k * 0.9, 'concD')
            for xs in (-1.5, 0.0, 1.5):
                flat_y(m, xs - 0.015, xs + 0.015, -0.024, 0.5, 3.6, 'concD')
    bb(m, -4.05, 4.05, 2.5, 3.05, 3.605, 3.76, 'concD', ch=0.02)
    for sx in (-1, 1):
        bb(m, sx * 4.0 - 0.06, sx * 4.0 + 0.06, -3.07, -2.95, 0.0, 3.58, 'steelD', ink=False)
        bb(m, sx * (4.0 - 0.45) - 0.06, sx * (4.0 - 0.45) + 0.06, -3.07, -2.95, 0.0, 3.58, 'steelD', ink=False)
    for k in range(3):
        flat_y(m, -3.5, 3.5, 2.541, 0.9 + k * 0.9 if k != 1 else 1.45, 0.93 + k * 0.9 if k != 1 else 1.48, 'concD')
    # the observation window: a slot with a steel frame, cracked armoured glass
    with at(m, 0.0, 2.55, 1.6):
        bb(m, -1.4, 1.4, -0.06, 0.0, -0.08, 0.68, 'steelD', ink=False)
        flat_y(m, -1.3, 1.3, -0.063, 0.0, 0.6, 'glassD')
        for j, (a, b) in enumerate((((-0.3, 0.3), (0.2, 0.55)), ((-0.3, 0.3), (-0.8, 0.05)), ((-0.3, 0.3), (0.4, 0.02)))):
            poly(m, [(a[0], -0.066 - 0.004 * j, a[1]), (a[0] + 0.02, -0.066 - 0.004 * j, a[1]), (b[0] + 0.02, -0.066 - 0.004 * j, b[1]), (b[0], -0.066 - 0.004 * j, b[1])], 'chrome', (0, -1, 0))
        txt(m, 'OBSERVATION', 0.08, 0.0, -0.08, 0.7, 'hazK', font='display')
    B.patch_y(m, rnd, 0.0, 1.0, 2.546, 1.6, 1.2, 'grime')
    # the target dummy: a humanoid silhouette board on its post, holed and scorched
    with at(m, 0.0, 1.6, 0.0):
        X.ccyl(m, 0.0, 0.0, 0.0, 0.35, 0.08, 'steelD', ch=0.02, seg=10)
        rod(m, (0.0, 0.0, 0.08), (0.0, 0.0, 1.0), 0.04, 'steelD')
        A = X.art('black', 0.04)
        A.form([(-0.35, -0.9), (0.35, -0.9), (0.45, 0.2), (0.25, 0.35), (0.2, 0.5), (-0.2, 0.5), (-0.25, 0.35), (-0.45, 0.2)], 'paperY', lo='card')
        A.form(UK.circ(0.0, 0.72, 0.2, n=10), 'paperY', lo='card')
        A.form(UK.circ(0.0, -0.1, 0.22, n=12), 'signR', hi='paper')
        A.form(UK.circ(0.0, -0.1, 0.1, n=8), 'paper')
        for (hx, hz) in ((0.08, 0.6), (-0.15, -0.3), (0.2, 0.1)):
            A.flat(UK.circ(hx, hz, 0.035, n=6), 'black')
        bb(m, -0.42, 0.42, -0.02, 0.0, 0.95, 2.4, 'woodD', ink=False)
        X.draw_art(m, A, 0.0, 1.68, -0.022, 0.72)
    for _ in range(9):
        x, y = rnd.uniform(-2.5, 2.5), rnd.uniform(-1.5, 2.0)
        with at(m, x, y, 0.025, deg=rnd.uniform(0, 180), ry=90):
            m.cy((0, 0, -0.03), 0.012, 0.012, 0.06, 'paperY', seg=6, hull='none')
    B.patch_z(m, rnd, 0.0, 1.0, 0.004, 1.6, 1.0, 'grime')
    make('TestBay', m, ao, cols=[cb(-4.0, 2.55, 0.0, 4.0, 3.0, 3.75), cb(-4.0, -3.0, 0.0, -3.55, 2.6, 3.75), cb(3.55, -3.0, 0.0, 4.0, 2.6, 3.75),
                                  cb(-0.4, 1.4, 0.0, 0.4, 1.8, 2.4)])


def bench(pal, ao):
    m = new(pal)
    rnd = random.Random(2)
    bb(m, -1.9, 1.9, -0.8, 0.8, 0.86, 0.94, 'steel', ch=0.015)
    flat_z(m, -1.85, 1.85, -0.75, 0.75, 0.944, 'woodD')
    for (x, y) in ((-1.8, -0.7), (1.8, -0.7), (-1.8, 0.7), (1.8, 0.7)):
        bb(m, x - 0.04, x + 0.04, y - 0.04, y + 0.04, 0.0, 0.86, 'steelD', ink=False)
    bb(m, -1.8, 1.8, -0.7, 0.7, 0.15, 0.19, 'steelD', ink=False)
    # the vice, a prototype's head and a hand, a screwdriver and a spanner, a parts bin
    with at(m, -1.5, -0.6, 0.94):
        bb(m, -0.12, 0.12, -0.1, 0.1, 0.0, 0.14, 'signB', ink=False)
        bb(m, -0.15, 0.15, -0.14, -0.1, 0.06, 0.2, 'signB', ink=False)
        rod(m, (0.0, -0.2, 0.12), (0.0, -0.35, 0.12), 0.012, 'chrome', ink=False)
    with at(m, -0.3, 0.1, 0.94):
        X.soft_hull(m, [(sx * 0.13, sy * 0.15, z) for sx in (-1, 1) for sy in (-1, 1) for z in (0.0, 0.25)] + [(0.0, 0.0, 0.3)], 'primer', bulge=0.08)
        B.plate(m, [(sx * 0.09, -0.15, z) for sx in (-1, 1) for z in (0.12, 0.18)] + [(0.0, -0.165, 0.15)], 'visor', bulge=0.01, ink=False)
        X.tube(m, [(0.0, 0.1, 0.02), (0.15, 0.3, 0.02), (0.3, 0.35, 0.0)], 0.015, 'signR', seg=4, ink=False)
    with at(m, 0.7, -0.2, 0.94, deg=30):
        bb(m, -0.08, 0.08, -0.06, 0.06, 0.0, 0.08, 'servo', ink=False)
        for f in range(3):
            B.limb(m, (-0.05 + f * 0.05, -0.06, 0.04), (-0.05 + f * 0.06, -0.22, 0.03), 0.018, 0.015, 'primer', seg=6, ink=False)
    rod(m, (0.2, 0.4, 0.96), (0.5, 0.5, 0.96), 0.01, 'black', ink=False)
    rod(m, (1.0, 0.3, 0.96), (1.3, 0.1, 0.96), 0.012, 'chrome', ink=False)
    UH.carton(K(m), 1.2, 1.7, 0.2, 0.6, 0.94, 1.14, 'signB', 'black', label=None)
    for _ in range(5):
        m.cy((rnd.uniform(1.25, 1.65), rnd.uniform(0.25, 0.55), 1.14), 0.02, 0.02, 0.02, 'chrome', seg=6, hull='none')
    # the stool on its side
    with at(m, 1.2, -1.3, 0.22, rx=90):
        X.ccyl(m, 0.0, 0.0, -0.02, 0.18, 0.04, 'black', ch=0.01, seg=10)
        for i in range(3):
            a = i / 3 * 2 * math.pi
            rod(m, (0.0, 0.0, 0.0), (math.cos(a) * 0.2, math.sin(a) * 0.2, -0.5), 0.015, 'steelD', ink=False)
    make('Bench', m, ao, cols=[cb(-1.9, -0.8, 0.0, 1.9, 0.8, 0.95)])


def rack(pal, ao):
    m = new(pal)
    rnd = random.Random(3)
    for x in (-1.9, 1.9):
        bb(m, x - 0.04, x + 0.04, -0.35, 0.35, 0.0, 2.6, 'hazY', ink=False)
    for z in (0.3, 1.1):
        bb(m, -1.9, 1.9, -0.33, 0.33, z, z + 0.04, 'steelD', ink=False)
        for k in range(3):
            x = -1.4 + k * 1.3
            UH.carton(K(m), x - 0.3, x + 0.3, -0.25, 0.25, z + 0.04, z + 0.3, 'servo' if k % 2 else 'primerD', 'black', label=None)
    rod(m, (-1.9, -0.3, 2.4), (1.9, -0.3, 2.4), 0.03, 'steelD', ink=False)
    for k in range(4):
        x = -1.5 + k * 1.0
        rod(m, (x, -0.3, 2.4), (x, -0.42, 2.3), 0.012, 'steel', ink=False)
        if k % 2:
            B.limb(m, (x, -0.42, 2.25), (x, -0.42, 1.65), 0.09, 0.08, 'primer', seg=8)
            B.joint(m, (x, -0.42, 1.62), 0.07, 'servo', axis='y')
            B.limb(m, (x, -0.42, 1.58), (x + 0.05, -0.42, 1.25), 0.075, 0.07, 'olive', seg=8)
        else:
            B.limb(m, (x, -0.42, 2.25), (x, -0.42, 1.55), 0.11, 0.1, 'olive', seg=8)
            B.joint(m, (x, -0.42, 1.52), 0.09, 'servo', axis='y')
    make('Rack', m, ao, cols=[cb(-1.95, -0.5, 0.0, 1.95, 0.4, 2.6)])


def crates(pal, ao):
    m = new(pal)
    rnd = random.Random(4)
    for (x, y, h, deg) in ((-0.45, -0.4, 0.8, 0), (0.45, -0.35, 0.7, 6), (0.0, 0.45, 0.9, -4)):
        with at(m, x, y, 0.0, deg=deg):
            bb(m, -0.42, 0.42, -0.38, 0.38, 0.0, h, 'wood', ch=0.02)
            for z in (0.08, h - 0.12):
                flat_y(m, -0.42, 0.42, -0.383, z, z + 0.06, 'woodD')
            flat_y(m, -0.38, -0.32, -0.387, 0.0, h, 'woodD')
            flat_y(m, 0.32, 0.38, -0.387, 0.0, h, 'woodD')
            txt(m, 'FRAGILE', 0.07, 0.0, -0.391, h * 0.45, 'signR', font='display')
    # the burst one: lid off, packing straw, a servo spilling out
    with at(m, 0.0, 0.45, 0.9):
        X.soft_hull(m, [(sx * 0.35, sy * 0.3, z) for sx in (-1, 1) for sy in (-1, 1) for z in (-0.02, 0.06)] + [(0.0, 0.0, 0.14)], 'paperY', bulge=0.1, ink=False)
    with at(m, 0.9, 0.5, 0.0, deg=60, rx=12):
        bb(m, -0.4, 0.4, -0.02, 0.02, 0.0, 0.76, 'wood', ink=False)
    X.ccyl(m, 0.6, 0.85, 0.0, 0.12, 0.14, 'servo', ch=0.02, seg=10)
    make('Crates', m, ao, cols=[cb(-0.9, -0.8, 0.0, 0.9, 0.85, 0.9)])


# ---------------------------------------------------------------- archives and control
def binders(m, rnd, x0, x1, y, z, h, cols=('signB', 'signR', 'olive', 'paperY', 'card')):
    x = x0
    while x < x1 - 0.06:
        w = rnd.uniform(0.05, 0.09)
        hh = h * rnd.uniform(0.75, 1.0)
        c = rnd.choice(cols)
        m.bx(x, x + w - 0.004, y - 0.15, y + 0.12, z, z + hh, c, hull='none', cull='k')
        flat_y(m, x + 0.01, x + w - 0.014, y - 0.153, z + hh * 0.7, z + hh * 0.8, 'paper')
        x += w


def shelf(pal, ao, kind):
    m = new(pal)
    rnd = random.Random(10 if kind == 'A' else 11)
    for x in (-1.95, 0.0, 1.95):
        bb(m, x - 0.03, x + 0.03, -0.4, 0.4, 0.0, 2.4, 'galv', ink=False)
    for z in (0.08, 0.6, 1.12, 1.64, 2.16):
        bb(m, -1.95, 1.95, -0.38, 0.38, z, z + 0.03, 'galv', ink=False)
        if kind == 'B' and z > 1.0 and rnd.random() < 0.6:
            continue
        for s in (-1, 1):
            if rnd.random() < 0.85:
                xa = -1.9 if s < 0 else 0.05
                if rnd.random() < 0.5:
                    binders(m, rnd, xa, xa + 1.85, -0.2, z + 0.03, 0.34)
                else:
                    for k in range(4):
                        bx_ = xa + 0.05 + k * 0.46
                        UH.carton(K(m), bx_, bx_ + 0.42, -0.35, 0.3, z + 0.03, z + 0.3, 'card' if k % 2 else 'cardD', 'paperY', label='paper')
    if kind == 'B':
        for (x, y) in ((0.6, -0.8), (-0.9, -0.95)):
            with at(m, x, y, 0.0, deg=rnd.uniform(-30, 30), rx=rnd.uniform(0, 15)):
                UH.carton(K(m), -0.21, 0.21, -0.32, 0.32, 0.0, 0.27, 'card', 'paperY', label='paper')
        for _ in range(4):
            px = rnd.uniform(-1.5, 1.5)
            poly(m, [(px + dx, -1.2 + dy, 0.004) for (dx, dy) in ((-0.1, -0.15), (0.12, -0.13), (0.1, 0.15), (-0.12, 0.13))], 'paper', (0, 0, 1))
    make('Shelf_' + kind, m, ao, cols=[cb(-1.98, -0.4, 0.0, 1.98, 0.4, 2.4)])


def shelf_fallen(pal, ao):
    m = new(pal)
    rnd = random.Random(12)
    with at(m, 0.0, 0.2, 0.0, rx=-74):
        for x in (-1.95, 0.0, 1.95):
            bb(m, x - 0.03, x + 0.03, -0.4, 0.4, 0.0, 2.4, 'galv', ink=False)
        for z in (0.08, 0.6, 1.12, 1.64, 2.16):
            bb(m, -1.95, 1.95, -0.38, 0.38, z, z + 0.03, 'galv', ink=False)
    for _ in range(9):
        x, y = rnd.uniform(-1.8, 1.8), rnd.uniform(-1.0, 0.3)
        with at(m, x, y, 0.0, deg=rnd.uniform(0, 180), rx=rnd.choice((0, 0, 90))):
            UH.carton(K(m), -0.2, 0.2, -0.15, 0.15, 0.0, 0.28, rnd.choice(('card', 'cardD', 'signB')), 'paperY', label='paper')
    for j in range(8):
        cx, cy = rnd.uniform(-1.8, 1.8), rnd.uniform(-1.0, 0.8)
        a = rnd.uniform(0, 3.1)
        poly(m, [(cx + math.cos(a + d) * 0.16, cy + math.sin(a + d) * 0.12, 0.004 + 0.003 * j) for d in (0.0, 1.6, 3.14, 4.7)], 'paper', (0, 0, 1))
    make('Shelf_Fallen', m, ao, cols=[cb(-1.98, -0.3, 0.0, 1.98, 1.0, 0.7)])


def files(pal, ao):
    m = new(pal)
    for (x, c) in ((-0.5, 'primer'), (0.5, 'tealP')):
        bb(m, x - 0.45, x + 0.45, -0.32, 0.32, 0.0, 1.35, c, ch=0.02)
        for k in range(4):
            z = 0.08 + k * 0.32
            if x > 0 and k == 2:
                bb(m, x - 0.4, x + 0.4, -0.75, -0.3, z + 0.02, z + 0.28, c, ink=False)
                binders(m, random.Random(5), x - 0.36, x + 0.36, -0.55, z + 0.05, 0.22, cols=('paperY', 'card', 'paper'))
                continue
            pframe(m, x - 0.42, x + 0.42, z, z + 0.29, -0.323, 'primerD' if c == 'primer' else 'tealD', w=0.015)
            bb(m, x - 0.1, x + 0.1, -0.35, -0.32, z + 0.2, z + 0.24, 'chrome', ink=False)
            bb(m, x - 0.06, x + 0.06, -0.33, -0.322, z + 0.1, z + 0.16, 'paper', ink=False)
    make('Files', m, ao, cols=[cb(-0.95, -0.35, 0.0, 0.95, 0.35, 1.35)])


def drafting(pal, ao):
    m = new(pal)
    for (x, y) in ((-1.2, -0.6), (1.2, -0.6), (-1.2, 0.6), (1.2, 0.6)):
        bb(m, x - 0.04, x + 0.04, y - 0.04, y + 0.04, 0.0, 0.95 + (0.25 if y > 0 else 0.0), 'steelD', ink=False)
    with at(m, 0.0, 0.0, 1.05, rx=12):
        bb(m, -1.35, 1.35, -0.8, 0.8, -0.05, 0.0, 'woodD', ch=0.01)
        flat_z(m, -1.2, 1.2, -0.7, 0.7, 0.004, 'signB')
        # the blueprint: a robot leg drawn in white line work
        A = X.art('paper', 0.0)
        A.flat(UK.rect(-1.0, -0.65, 1.0, 0.65), 'signB')
        A.path([(-0.6, 0.5), (-0.3, 0.0), (-0.5, -0.5)], 0.03, 'paper')
        A.path([(-0.62, 0.55), (-0.4, 0.55)], 0.03, 'paper')
        A.form(UK.circ(-0.3, 0.0, 0.08, n=10), 'signB', ol=False)
        A.path([(-0.6, -0.5), (-0.35, -0.5)], 0.03, 'paper')
        for k in range(5):
            A.line((0.2, 0.4 - k * 0.15), (0.85, 0.4 - k * 0.15), 0.02, 'paper')
        A.word('WK-3  LEG', 0.5, -0.45, 0.12, 'paper', font='display')
        with at(m, 0.0, 0.0, 0.006):
            with at(m, 0.0, 0.0, 0.0, rx=90):
                X.draw_art(m, A, 0.0, 0.0, 0.0, 1.1, face=1)
        rod(m, (-1.2, -0.75, 0.02), (1.2, -0.75, 0.02), 0.012, 'chrome', ink=False)
    # the angle lamp clamped to the board
    rod(m, (1.25, 0.65, 1.3), (1.0, 0.4, 2.0), 0.015, 'steelD', ink=False)
    rod(m, (1.0, 0.4, 2.0), (0.6, 0.1, 1.85), 0.015, 'steelD', ink=False)
    X.ccyl(m, 0.55, 0.05, 1.7, 0.12, 0.16, 'tealP', ch=0.02, seg=10, r_top=0.05)
    make('Drafting', m, ao, cols=[cb(-1.4, -0.85, 0.0, 1.4, 0.85, 1.25)])


def console(pal, ao):
    m = new(pal)
    rnd = random.Random(6)
    X.hullp(m, [(x, y, z) for x in (-1.9, 1.9) for (y, z) in ((-0.5, 0.0), (-0.5, 0.75), (-0.6, 0.85), (0.5, 0.0), (0.5, 1.0))], 'creamD')
    with at(m, 0.0, 0.0, 0.0):
        X.hullp(m, [(x, y, z) for x in (-1.85, 1.85) for (y, z) in ((0.2, 1.0), (0.45, 1.0), (0.2, 1.7), (0.45, 1.75))], 'creamD')
    for k in range(3):
        x = -1.2 + k * 1.2
        with at(m, x, 0.19, 1.15, rx=-8):
            bb(m, -0.5, 0.5, -0.04, 0.0, 0.0, 0.45, 'black', ink=False)
            flat_y(m, -0.45, 0.45, -0.043, 0.03, 0.42, 'scrDead')
            if k == 1:
                poly(m, [(-0.3, -0.046, 0.35), (-0.25, -0.046, 0.35), (0.1, -0.046, 0.05), (0.05, -0.046, 0.05)], 'chrome', (0, -1, 0))
    # switch banks on the sloping desk, a red mushroom stop, labels
    with at(m, 0.0, -0.55, 0.8, rx=-63):
        for i in range(18):
            x = -1.6 + (i % 9) * 0.38
            z = 0.06 + (i // 9) * 0.12
            bb(m, x - 0.04, x + 0.04, -0.02, 0.0, z, z + 0.05, ('signR', 'hazY', 'black', 'signB')[i % 4], ink=False)
        bb(m, 1.52, 1.82, -0.012, 0.0, 0.02, 0.08, 'paperY', ink=False)
    m.cy((1.6, -0.35, 0.95), 0.06, 0.06, 0.06, 'signR', seg=8, hull='none')
    txt(m, 'TEST CONTROL', 0.08, -1.0, -0.505, 0.5, 'hazK', font='display')
    # the chair, rolled back and tipped
    with at(m, -0.6, -1.3, 0.0, deg=25):
        X.ccyl(m, 0.0, 0.0, 0.42, 0.25, 0.08, 'black', ch=0.02, seg=10)
        with at(m, 0.0, 0.25, 0.5, rx=15):
            bb(m, -0.22, 0.22, -0.04, 0.04, 0.0, 0.5, 'black', ch=0.02)
        rod(m, (0.0, 0.0, 0.05), (0.0, 0.0, 0.42), 0.025, 'chrome', ink=False)
        for i in range(5):
            a = i / 5 * 2 * math.pi
            rod(m, (0.0, 0.0, 0.06), (math.cos(a) * 0.3, math.sin(a) * 0.3, 0.04), 0.018, 'black', ink=False)
    # the back (seen from the arena side): the kick plinth, three louvred access panels with their screws, the
    # cooling-fan grille and the asset stencil on the screen housing, cables out of a gland to the floor ducts
    flat_y(m, -1.88, 1.88, 0.504, 0.0, 0.1, 'black', face=1)
    for k in range(3):
        x = -1.22 + k * 1.22
        flat_y(m, x - 0.5, x + 0.5, 0.504, 0.18, 0.9, 'cream', face=1)
        for j in range(6):
            flat_y(m, x - 0.36, x + 0.36, 0.508, 0.5 + j * 0.06, 0.53 + j * 0.06, 'black', face=1)
        for (sx, sz) in ((-0.44, 0.24), (0.44, 0.24), (-0.44, 0.84), (0.44, 0.84)):
            flat_y(m, x + sx - 0.015, x + sx + 0.015, 0.508, sz - 0.015, sz + 0.015, 'steelD', face=1)
        flat_y(m, x - 0.3, x + 0.3, 0.508, 0.26, 0.4, 'paperY' if k != 1 else 'hazY', face=1)
    for x in (-1.0, 1.0):
        flat_y(m, x - 0.32, x + 0.32, 0.454, 1.12, 1.62, 'steelD', face=1)
        for j in range(5):
            flat_y(m, x - 0.26, x + 0.26, 0.458, 1.17 + j * 0.09, 1.21 + j * 0.09, 'black', face=1)
    txt(m, 'TC-04', 0.16, 0.0, 0.456, 1.3, 'tealD', face='y+', font='display')
    for (x, dx) in ((-0.3, -0.5), (0.25, 0.6)):
        rod(m, (x, 0.49, 0.25), (x, 0.56, 0.25), 0.05, 'galv', seg=8)
        X.tube(m, [(x, 0.56, 0.28), (x + dx * 0.2, 0.75, 0.12), (x + dx * 0.6, 0.95, 0.03), (x + dx, 1.25, 0.03)], 0.025, 'cable', seg=5, ink=False)
    for sx in (-1, 1):   # the end panels: a recessed service door, its latch, a warning label
        flat_x(m, sx * 1.904, -0.4, 0.4, 0.12, 0.8, 'cream', face=sx)
        flat_x(m, sx * 1.908, -0.1, 0.1, 0.62, 0.74, 'hazY', face=sx)
        flat_x(m, sx * 1.908, 0.22, 0.3, 0.4, 0.6, 'steelD', face=sx)
    make('Console', m, ao, cols=[cb(-1.9, -0.6, 0.0, 1.9, 0.5, 1.0), cb(-1.85, 0.2, 1.0, 1.85, 0.45, 1.75)])


def server(pal, ao):
    m = new(pal)
    for x in (-0.45, 0.45):
        bb(m, x - 0.42, x + 0.42, -0.45, 0.45, 0.0, 2.1, 'black', ch=0.02)
        for k in range(12):
            z = 0.15 + k * 0.15
            flat_y(m, x - 0.38, x + 0.38, -0.453, z, z + 0.11, 'servo')
            flat_y(m, x + 0.25, x + 0.3, -0.456, z + 0.03, z + 0.06, 'glassD')
    with at(m, 0.87, -0.45, 0.0, deg=-110):
        bb(m, -0.84, 0.0, -0.03, 0.0, 0.05, 2.05, 'steelD', ink=False)
        for k in range(10):
            flat_y(m, -0.8, -0.04, -0.033, 0.2 + k * 0.18, 0.24 + k * 0.18, 'black')
    for k in range(4):
        X.tube(m, [(-0.6 + k * 0.1, -0.46, 1.2), (-0.55 + k * 0.12, -0.7, 0.6), (-0.5 + k * 0.15, -0.8, 0.02)], 0.012, ('cable', 'signB', 'hazY', 'cable')[k], seg=4, ink=False)
    make('Server', m, ao, cols=[cb(-0.88, -0.45, 0.0, 0.88, 0.45, 2.1)])


# ---------------------------------------------------------------- decay
def rubble(pal, ao, kind):
    m = new(pal)
    rnd = random.Random(20 if kind == 'A' else 21)
    n = 9 if kind == 'A' else 6
    for i in range(n):
        x, y = rnd.uniform(-0.75, 0.75), rnd.uniform(-0.75, 0.75)
        r = rnd.uniform(0.18, 0.42)
        B.chunk(m, rnd, x, y, 0.005 * i, r, rnd.choice(('conc', 'concL', 'concD')), ink=r > 0.3, flat=0.55)
    B.rebar(m, rnd, (0.1, 0.0, 0.15), n=3, L=0.9)
    if kind == 'B':
        with at(m, 0.0, 0.1, 0.0, deg=20, rx=18):
            bb(m, -0.7, 0.7, -0.5, 0.5, 0.0, 0.18, 'concL', ch=0.02)
            flat_z(m, -0.65, 0.65, -0.45, 0.45, 0.184, 'stain')
    for _ in range(5):
        B.patch_z(m, rnd, rnd.uniform(-0.9, 0.9), rnd.uniform(-0.9, 0.9), 0.004, 0.25, 0.15, 'dust')
    B.tuft(m, rnd, 0.7, 0.6, 0.0, 0.3)
    make('Rubble_' + kind, m, ao, cols=[cb(-0.8, -0.8, 0.0, 0.8, 0.8, 0.6)])


def slab(pal, ao):
    """a roof panel fallen through: leaning on its own rubble, rebar curling out of the broken end"""
    m = new(pal)
    rnd = random.Random(22)
    for i in range(6):
        B.chunk(m, rnd, rnd.uniform(0.8, 1.8), rnd.uniform(-0.8, 0.8), 0.0, rnd.uniform(0.2, 0.4), rnd.choice(('conc', 'concL')), flat=0.6)
    with at(m, -0.2, 0.0, 0.0, ry=-22):
        bb(m, -1.8, 1.8, -0.85, 0.85, 0.0, 0.25, 'concL', ch=0.02)
        flat_z(m, -1.75, 1.75, -0.8, 0.8, 0.254, 'stain')
        B.patch_z(m, rnd, -0.5, 0.2, 0.258, 0.5, 0.3, 'moss')
        for y in (-0.6, -0.2, 0.2, 0.6):
            X.tube(m, [(1.8, y, 0.12), (2.1, y + rnd.uniform(-0.1, 0.1), 0.2), (2.3, y + rnd.uniform(-0.2, 0.2), 0.05)], 0.012, 'rust', seg=4, ink=False)
        poly(m, [(-1.0, -0.854, 0.03), (0.6, -0.854, 0.03), (0.4, -0.854, 0.22), (-0.8, -0.854, 0.2)], 'concD', (0, -1, 0))
    make('Slab', m, ao, cols=[cb(-1.9, -0.9, 0.0, 1.5, 0.9, 1.0), cb(0.5, -0.9, 0.0, 2.0, 0.9, 0.5)])


def puddle(pal, ao):
    m = new(pal)
    rnd = random.Random(23)
    pts = B.blob_pts(rnd, 0.0, 0.0, 1.7, 1.3, n=14, jag=0.18)
    poly(m, [(x, y, 0.008) for (x, y) in pts], 'pool', (0, 0, 1))
    for _ in range(3):
        cx, cy = rnd.uniform(-1.0, 1.0), rnd.uniform(-0.7, 0.7)
        poly(m, [(x, y, 0.012) for (x, y) in B.blob_pts(rnd, cx, cy, 0.35, 0.25, n=9)], 'poolD', (0, 0, 1))
    for (x, y) in pts[::3]:
        B.tuft(m, rnd, x * 1.08, y * 1.08, 0.0, 0.18, cols=('moss', 'mossD', 'leaf'))
    poly(m, [(x * 1.12, y * 1.12, 0.004) for (x, y) in pts], 'grime', (0, 0, 1))
    make('Puddle', m, ao)


def sapling(pal, ao):
    """a birch sapling and ferns out of the cracked floor where the roof is open"""
    m = new(pal)
    rnd = random.Random(24)
    X.tube(m, [(0.0, 0.0, 0.0), (0.05, 0.05, 1.2), (-0.05, 0.1, 2.4), (0.1, 0.05, 3.2)], 0.05, 'paper', seg=6)
    for (a, z, L) in ((0.5, 1.6, 0.8), (2.6, 2.1, 0.7), (4.3, 2.6, 0.6), (1.5, 2.9, 0.5)):
        e = (math.cos(a) * L, math.sin(a) * L, z + 0.4)
        X.tube(m, [(0.0, 0.05, z), e], 0.02, 'bark', seg=4, ink=False)
        UE_clump(m, rnd, e, 0.42)
    UE_clump(m, rnd, (0.1, 0.05, 3.3), 0.5)
    for k in range(6):
        a = k / 6 * 2 * math.pi + rnd.uniform(-0.2, 0.2)
        L = rnd.uniform(0.5, 0.8)
        for s in (-1, 1):
            pts = [(0.0, 0.0, 0.05)] + [(math.cos(a) * L * t + math.cos(a + s * 0.3) * 0.12 * math.sin(t * 3.1), math.sin(a) * L * t + math.sin(a + s * 0.3) * 0.12 * math.sin(t * 3.1), 0.05 + 0.45 * math.sin(t * 2.4)) for t in (0.3, 0.6, 1.0)]
            poly(m, [p for p in pts], 'leaf' if s > 0 else 'leafD', (0, 0, 1))
    B.patch_z(m, rnd, 0.0, 0.0, 0.004, 0.9, 0.8, 'moss')
    make('Sapling', m, ao, cols=[cb(-0.12, -0.12, 0.0, 0.12, 0.12, 2.5)])


def UE_clump(m, rnd, c, r):
    """a lobed leaf clump: a core and three lobes, each a jagged hull, lit by facet colour"""
    for i in range(4):
        if i == 0:
            cc, rr = c, r
        else:
            a = i / 3 * 2 * math.pi + rnd.uniform(-0.3, 0.3)
            cc, rr = (c[0] + math.cos(a) * r * 0.55, c[1] + math.sin(a) * r * 0.55, c[2] + rnd.uniform(-0.1, 0.15) * r), r * 0.6
        pts = []
        for j in range(9):
            a = j / 9 * 2 * math.pi
            for (zz, k) in ((-0.5, 0.75), (0.0, 1.0), (0.5, 0.7)):
                q = rnd.uniform(0.85, 1.12)
                pts.append((cc[0] + math.cos(a) * rr * k * q, cc[1] + math.sin(a) * rr * k * q, cc[2] + zz * rr * 0.8))
        pts.append((cc[0], cc[1], cc[2] + rr * 0.65))
        X.hullp(m, pts, ('leafL' if i % 2 else 'leaf'), ink=i == 0)


def weeds(pal, ao):
    m = new(pal)
    rnd = random.Random(25)
    for _ in range(6):
        B.tuft(m, rnd, rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), 0.0, rnd.uniform(0.15, 0.4))
    B.patch_z(m, rnd, 0.0, 0.0, 0.004, 0.45, 0.3, 'moss')
    poly(m, [(-0.45, -0.05, 0.007), (0.45, 0.02, 0.007), (0.45, 0.04, 0.007), (-0.45, -0.03, 0.007)], 'grime', (0, 0, 1))
    make('Weeds', m, ao)


def papers(pal, ao):
    m = new(pal)
    rnd = random.Random(26)
    for i in range(6):
        cx, cy = rnd.uniform(-0.35, 0.35), rnd.uniform(-0.35, 0.35)
        a = rnd.uniform(0, 3.1)
        poly(m, [(cx + math.cos(a + d) * 0.16, cy + math.sin(a + d) * 0.12, 0.004 + i * 0.003) for d in (0.0, 1.6, 3.14, 4.7)], 'paper' if i % 3 else 'paperY', (0, 0, 1))
    with at(m, 0.2, -0.2, 0.0, deg=35):
        bb(m, -0.15, 0.15, -0.12, 0.12, 0.0, 0.05, 'signB', ink=False)
    make('Papers', m, ao)


def stair(pal, ao):
    """Stair [2, 8]: a steel stair rising north to the mezzanine at 3.6 m (12 steps), handrails both sides"""
    m = new(pal)
    cols = X.stair(m, 1.8, 8.0, 3.6, 12, 1.2, 'steelD', 'steel', 'hazY', rail_h=1.0)
    make('Stair', m, ao, cols=cols)


def build_props(pal, ao):
    test_bay(pal, ao)
    bench(pal, ao)
    rack(pal, ao)
    crates(pal, ao)
    shelf(pal, ao, 'A')
    shelf(pal, ao, 'B')
    shelf_fallen(pal, ao)
    files(pal, ao)
    drafting(pal, ao)
    console(pal, ao)
    server(pal, ao)
    rubble(pal, ao, 'A')
    rubble(pal, ao, 'B')
    slab(pal, ao)
    puddle(pal, ao)
    sapling(pal, ao)
    weeds(pal, ao)
    papers(pal, ao)
    stair(pal, ao)
    X.guard_rails(F, pal, ao, 'hazY', kick='steelD', post_c='steelD')
