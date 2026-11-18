"""kit-titanworks floor props: crates, drums on a spill pallet, a cable spool, a welding cart with its gas bottles,
a control console, plastic barriers, a pallet of armour plates, folding weld screens, reactor cells on a cradle,
and in the test bays the precast blast walls and the sandbag berm with its targets."""
import math
import random

import nm_kit as N
from tw_titan import armor, by_normal


def crates(k, ao):
    k.begin()
    N.crate(k, -0.9, 0.3, -0.6, 0.6, 0.0, 1.2, 'crate', 'crateD', 'steelD', stencil='TITAN WORKS', sc='ink')
    N.crate(k, -0.75, 0.15, -0.48, 0.44, 1.2, 1.95, 'crateD', 'crate', 'steelD', planks=3, stencil='FRAGILE', sc='red')
    N.sack(k, 0.66, 0.0, 0.0, 0.3, 0.26, 0.62, 'sack', 'kraftD', random.Random(4))
    k.col(-0.9, 0.3, -0.6, 0.6, 0.0, 1.95)
    k.col(0.36, 0.96, -0.26, 0.26, 0.0, 0.66)
    k.finish('Crates_A', ao=ao)
    k.begin()
    N.crate(k, -1.4, 1.4, -0.55, 0.55, 0.0, 0.9, 'crate', 'crateD', 'steelD', planks=3, stencil='SERVO PACK - THIS WAY UP', sc='ink')
    N.crate(k, -1.0, 0.1, -0.45, 0.45, 0.9, 1.55, 'crateD', 'crate', 'steelD', planks=2, slats=False, stencil='SPARES', sc='mechOD')
    for x in (-1.1, 1.1):
        k.rb(x - 0.05, x + 0.05, -0.58, 0.58, 0.0, 0.91, 'hazK', ch=0.01, seg=1, ink=False)
    k.col(-1.4, 1.4, -0.55, 0.55, 0.0, 0.9)
    k.col(-1.0, 0.1, -0.45, 0.45, 0.9, 1.55)
    k.finish('Crates_B', ao=ao)


def drums(k, ao):
    """Drums [2, 2]: two steel drums and a sack of absorbent on a yellow spill pallet (its grate deck, the sump), a funnel"""
    k.begin()
    k.rb(-0.95, 0.95, -0.95, 0.95, 0.0, 0.28, 'hazY', ch=0.03)
    for i in range(7):
        y = -0.8 + i * 0.267
        k.rb(-0.88, 0.88, y - 0.04, y + 0.04, 0.28, 0.3, 'grate', ch=0.006, seg=1, ink=False)
    for (x, y, c, lab) in ((-0.45, -0.42, 'drumB', 'COOLANT'), (0.45, -0.38, 'drumR', 'HYDRAULIC')):
        N.drum(k, x, y, 0.36, 1.1, c, 'steel', z=0.3, label='white' if lab else None, bung='steelD')
    k.text('COOLANT', 0.09, -0.45, -0.791, 0.82, 'ink', face='y-', font='cond', maxw=0.4)
    k.text('HYDRAULIC', 0.09, 0.45, -0.751, 0.82, 'ink', face='y-', font='cond', maxw=0.4)
    k.lathe([(0.03, 0.0), (0.05, 0.06), (0.16, 0.2), (0.17, 0.22), (0.15, 0.22)], 'red', seg=12, x=-0.45, y=-0.42, z=1.4, ink=False)
    N.sack(k, 0.35, 0.5, 0.3, 0.32, 0.26, 0.5, 'sack', 'kraftD', random.Random(9))
    k.col(-0.95, 0.95, -0.95, 0.95, 0.0, 1.4)
    k.finish('Drums', ao=ao)


def spool(k, ao):
    """Spool [2, 2]: a timber cable drum on its side: two flanges with their bolts, the wound cable, the axle bar"""
    k.begin()
    for x in (-0.62, 0.5):
        k.lathe([(0.0, 0.0), (0.95, 0.0), (0.95, 0.12), (0.0, 0.12)], lambda i: 'crate' if i == 1 else 'crateD', seg=12, x=x, y=0.0, z=0.95, rot=(0, 90, 0))
        for i in range(8):
            a = i / 8 * 2 * math.pi
            k.cylr(x + (0.12 if x > 0 else -0.012), math.cos(a) * 0.72, 0.95 + math.sin(a) * 0.72, 0.03, 0.014, 'steelD', seg=6, rot=(0, 90, 0), ink=False)
    k.lathe([(0.66, 0.0), (0.7, 0.05), (0.7, 1.02), (0.66, 1.07)], 'cable', seg=12, x=-0.5, y=0.0, z=0.95, rot=(0, 90, 0), rib=(12, 0.03), caps=False)
    k.tube([(0.2, -0.68, 1.0), (0.3, -0.9, 0.6), (0.2, -1.0, 0.06), (-0.4, -1.05, 0.05)], 0.05, 'cable', seg=8)
    k.cylr(-0.8, 0.0, 0.95, 0.07, 1.6, 'steel', seg=10, rot=(0, 90, 0))
    for x in (-0.82, 0.74):
        k.rb(x - 0.06, x + 0.06, -0.25, 0.25, 0.0, 0.14, 'hazY', ch=0.02, seg=1)
    k.text('20 KV', 0.14, 0.62 + 0.004, 0.0, 1.3, 'white', face='x+', font='display')
    k.col(-0.65, 0.65, -0.95, 0.95, 0.0, 1.9)
    k.finish('Spool', ao=ao)


def weld_cart(k, ao):
    """WeldCart [2, 1]: a two-wheeled trolley with oxygen and acetylene bottles chained on, the torch hoses coiled on
    the handle, and a welding set beside it"""
    k.begin()
    k.rb(-0.55, 0.15, -0.3, 0.3, 0.12, 0.2, 'steelD', ch=0.015)
    for y in (-0.32, 0.32):
        k.cylr(-0.55, y, 0.15, 0.15, 0.06, 'rubber', seg=12, rot=(90 if y < 0 else -90, 0, 0), ch=0.01)
    for (x, c) in ((-0.38, 'tankG'), (-0.02, 'red')):
        k.lathe([(0.0, 0.0), (0.12, 0.0), (0.13, 0.04), (0.13, 1.1), (0.1, 1.22), (0.05, 1.27), (0.0, 1.28)], c, seg=12, x=x, y=0.0, z=0.2)
        k.lathe([(0.03, 0.0), (0.035, 0.08), (0.05, 0.1), (0.05, 0.14), (0.0, 0.14)], 'brass', seg=8, x=x, y=0.0, z=1.48, ink=False)
    k.tube([(-0.6, -0.28, 0.2), (-0.62, -0.28, 1.3), (-0.62, 0.28, 1.3), (-0.6, 0.28, 0.2)], 0.022, 'steelD', seg=6)
    k.tube([(-0.6, -0.2, 1.0), (-0.3, -0.18, 1.02), (0.16, -0.2, 1.0)], 0.012, 'steel', seg=4, ink=False)
    for i, c in enumerate(('red', 'tankG')):
        d = 0.035 * i
        k.tube([(-0.38 + i * 0.36, 0.0, 1.62), (-0.2 + d, -0.15 - 2 * d, 1.6 - d), (-0.62 - d, -0.18, 1.2), (-0.66 - d, -0.1, 0.9 - d), (-0.66 - d, 0.1, 0.9 - d),
                (-0.64 - d, 0.18, 1.1)], 0.014, c, seg=5, ink=False)
    # the welding set
    k.rb(0.3, 0.92, -0.32, 0.3, 0.0, 0.72, 'mechB', ch=0.03)
    k.rb(0.36, 0.86, -0.335, -0.315, 0.38, 0.64, 'servoD', ch=0.005, seg=1, ink=False)
    for i in range(2):
        k.cylr(0.48 + i * 0.25, -0.345, 0.5, 0.045, 0.03, 'ink', seg=10, rot=(90, 0, 0), ink=False)
    for j in range(4):
        k.rb(0.36, 0.86, 0.295, 0.31, 0.12 + j * 0.06, 0.15 + j * 0.06, 'mechBD', ch=0.003, seg=1, ink=False)
    k.tube([(0.36, 0.3, 0.73), (0.36, 0.3, 0.86), (0.86, 0.3, 0.86), (0.86, 0.3, 0.73)], 0.02, 'ink', seg=6)
    k.tube([(0.6, -0.33, 0.25), (0.7, -0.5, 0.06), (0.3, -0.55, 0.03), (0.2, -0.4, 0.03)], 0.02, 'cable', seg=5, ink=False)
    k.col(-0.72, 0.15, -0.35, 0.35, 0.0, 1.65)
    k.col(0.3, 0.92, -0.32, 0.3, 0.0, 0.86)
    k.finish('WeldCart', ao=ao)


def console(k, ao):
    """Console [3, 1]: a sloped control desk: two screens (dark glass with their traces painted on), button banks,
    a keyboard, a stack light on its mast (unlit), cable glands"""
    k.begin()
    k.prism([(-0.45, 0.0), (0.45, 0.0), (0.45, 1.21), (0.43, 1.25), (0.0, 1.25), (-0.04, 1.245), (-0.3, 1.04), (-0.32, 1.02), (-0.34, 0.99), (-0.42, 0.96),
             (-0.45, 0.93), (-0.45, 0.05), (-0.43, 0.05), (-0.43, 0.02)], -1.4, 1.4, 'servo')
    k.rb(-1.38, 1.38, -0.48, -0.42, 0.06, 0.88, 'servoD', ch=0.01, seg=1, ink=False)
    for x in (-0.7, 0.7):
        k.rb(x - 0.5, x + 0.5, -0.5, -0.47, 0.15, 0.8, 'servo', ch=0.006, seg=1, ink=False)
        N.handle(k, x + 0.38, 0.5, -0.5, 0.16, 'steel', vertical=True, off=0.03, r=0.008)
    # the upright back panel with its two screens, the button banks on the sloped desk
    k.rb(-1.3, 1.3, -0.08, 0.06, 1.15, 2.02, 'servo', ch=0.02)
    for x in (-0.65, 0.65):
        N.frame_bars(k, x - 0.48, x + 0.48, 1.42, 1.96, -0.08, 0.04, 0.03, 'servoD')
        k.rb(x - 0.48, x + 0.48, -0.1, -0.078, 1.42, 1.96, 'scrdead', ch=0.004, seg=1, ink=False)
        tr = []
        for i in range(6):
            xx = x - 0.4 + i * 0.16
            h = 0.06 + 0.05 * ((i * 7) % 5)
            tr.append([(xx, -0.104, 1.5), (xx + 0.1, -0.104, 1.5), (xx + 0.1, -0.104, 1.5 + h), (xx, -0.104, 1.5 + h)])
        k.polys(tr, 'teal' if x < 0 else 'amber', (0, -1, 0))
        k.text('TW-02 LOAD' if x > 0 else 'SERVO TEMP', 0.05, x, -0.104, 1.86, 'white', face='y-', font='cond', maxw=0.8)
    for i in range(8):
        x = -1.05 + i * 0.3
        k.cylr(x, -0.12, 1.12, 0.035, 0.04, ('red', 'hazY', 'teal', 'white')[i % 4], seg=10, rot=(-38, 0, 0), ink=False)
    k.rb(-0.45, 0.45, -0.38, -0.2, 0.98, 1.05, 'ink', ch=0.01, seg=1, ink=False)
    k.cylr(1.2, 0.0, 2.0, 0.025, 0.5, 'steel', seg=8, ink=False)
    for i, c in enumerate(('red', 'amber', 'tankG')):
        k.cylr(1.2, 0.0, 2.5 + i * 0.1, 0.05, 0.09, c, seg=12, ink=False)
    k.col(-1.4, 1.4, -0.45, 0.45, 0.0, 2.0)
    k.finish('Console', ao=ao)


def barrier(k, ao):
    """Barrier [2, 1]: a plastic water-filled barrier in red and white sections, its fill cap and the pin lugs"""
    k.begin()
    prof = [(-0.3, 0.0), (0.3, 0.0), (0.3, 0.12), (0.12, 0.35), (0.1, 0.78), (0.06, 0.82), (-0.06, 0.82), (-0.1, 0.78), (-0.12, 0.35), (-0.3, 0.12)]
    st = [(x, [(y * (0.96 if abs(x) > 0.9 else 1.0), z * (0.98 if abs(x) > 0.9 else 1.0)) for y, z in prof]) for x in (-0.98, -0.92, -0.33, 0.33, 0.92, 0.98)]
    N.loft_x(k, st, lambda i, j: 'white' if i == 2 else 'red')
    k.cylr(0.6, 0.0, 0.82, 0.06, 0.03, 'white', seg=10, ink=False)
    for x in (-0.96, 0.96):
        k.cylr(x, 0.0, 0.42, 0.04, 0.42, 'ink', seg=8, ink=False)
    k.text('KEEP OUT', 0.12, 0.0, -0.335, 0.5, 'ink', face='y-', font='display', maxw=0.6)
    k.col(-0.98, 0.98, -0.3, 0.3, 0.0, 0.82)
    k.finish('Barrier', ao=ao)


def plates(k, ao):
    """Plates [3, 2]: a steel pallet stacked with armour plates (machined, chamfered, primer and finished paint), the
    strap over them, a chalked part number"""
    k.begin()
    k.rb(-1.35, 1.35, -0.85, 0.85, 0.12, 0.22, 'steelD', ch=0.02)
    for x in (-1.15, 0.0, 1.15):
        k.rb(x - 0.12, x + 0.12, -0.85, 0.85, 0.0, 0.12, 'steelD', ch=0.02, seg=1)
    z = 0.22
    rnd = random.Random(7)
    for i, c in enumerate(('mechW2', 'mechG', 'mechW', 'mechO', 'mechW')):
        t = 0.14
        dx, dy = rnd.uniform(-0.06, 0.06), rnd.uniform(-0.05, 0.05)
        w, d = 1.25 - 0.06 * i, 0.78 - 0.04 * i
        armor(k, [(dx - w, dy - d, z), (dx + w, dy - d, z), (dx - w, dy + d, z), (dx + w, dy + d, z), (dx - w + 0.25, dy - d + 0.1, z + t),
                  (dx + w - 0.1, dy - d + 0.1, z + t), (dx - w + 0.1, dy + d - 0.1, z + t), (dx + w - 0.25, dy + d - 0.1, z + t)], by_normal(c, c), ch=0.03)
        z += t + 0.004
    for x in (-0.7, 0.7):
        k.tube([(x, -0.86, 0.15), (x, -0.86, z + 0.02), (x, 0.86, z + 0.02), (x, 0.86, 0.15)], 0.012, 'mechB', seg=4, ink=False)
    k.text('PLATE 14B', 0.12, 0.0, -0.1, z + 0.003, 'white', face='up', font='cond')
    k.col(-1.35, 1.35, -0.85, 0.85, 0.0, z)
    k.finish('Plates', ao=ao)


def weld_screen(k, ao):
    """WeldScreen [3, 1]: three folding weld screens (tube frames on feet, orange curtains in folds)"""
    k.begin()
    for i, (x, a) in enumerate(((-1.0, 12), (0.0, 0), (1.0, -12))):
        k.push(x, 0.0, a)
        for xx in (-0.48, 0.48):
            k.tube([(xx, 0.0, 0.05), (xx, 0.0, 1.9)], 0.022, 'steelD', seg=6)
            k.rb(xx - 0.04, xx + 0.04, -0.3, 0.3, 0.0, 0.04 + 0.004 * i, 'steelD', ch=0.01, seg=1, ink=False)
        k.tube([(-0.48, 0.0, 1.9), (0.48, 0.0, 1.9)], 0.02, 'steelD', seg=6)
        xs = [-0.45 + j * 0.1 for j in range(10)]
        N.relief_slab(k, xs, [0.15, 0.7, 1.3, 1.85], lambda xx, zz: (0.03 if int(round((xx + 0.45) / 0.1)) % 2 else 0.0) + 0.02 * math.sin(zz * 2.0 + xx * 3.0), 0.03,
                      lambda xm, zm: 'mechO' if i != 1 else 'mechOD', yf=0.0, top=False, sides=False, ink=False)
        k.pop()
    k.col(-1.5, 1.5, -0.2, 0.2, 0.0, 1.9)
    k.finish('WeldScreen', ao=ao)


def power_cells(k, ao):
    """PowerCells [3, 2]: two reactor cells for the titans on a steel cradle: banded canisters with sight glasses,
    hazard labels, lifting eyes, the cradle's chocks"""
    k.begin()
    k.rb(-1.4, 1.4, -0.75, 0.75, 0.0, 0.18, 'steelD', ch=0.03)
    for x in (-0.7, 0.7):
        k.push(x, 0.0, 0)
        k.lathe([(0.0, 0.0), (0.42, 0.0), (0.48, 0.08), (0.48, 1.42), (0.42, 1.5), (0.2, 1.56), (0.0, 1.56)], lambda i: 'servoD' if i in (0, 5) else 'servo',
                seg=12, z=0.18)
        for zz in (0.45, 1.05):
            k.lathe([(0.49, zz - 0.06), (0.51, zz - 0.04), (0.51, zz + 0.04), (0.49, zz + 0.06)], 'hazY', seg=12, z=0.18, ink=False, caps=False)
        k.lathe([(0.0, 0.0), (0.16, 0.0), (0.16, 0.06), (0.0, 0.06)], 'servoD', seg=12, y=-0.47, z=0.98, rot=(90, 0, 0))
        k.cylr(0.0, -0.532, 0.98, 0.12, 0.025, 'core', seg=12, rot=(90, 0, 0), ink=False)
        k.tube([(-0.1, 0.0, 1.72), (-0.1, 0.0, 1.84), (0.1, 0.0, 1.84), (0.1, 0.0, 1.72)], 0.025, 'steel', seg=6, ink=False)
        N.drawing(k, [{'pts': [(-0.1, 0.56), (0.1, 0.56), (0.0, 0.74)], 'c': 'hazY', 'out': 0.015},
                      {'pts': [(-0.015, 0.6), (0.015, 0.6), (0.015, 0.68), (-0.015, 0.68)], 'c': 'ink', 'ink': False}], -0.484, ink='ink')
        k.pop()
    for x in (-0.7, 0.7):
        for s in (-1, 1):
            k.rb(x + s * 0.38 - 0.08, x + s * 0.38 + 0.08, -0.6, 0.6, 0.17, 0.38, 'hazY', ch=0.02)
    k.text('CORE CELLS - HANDLE WITH CARE', 0.08, 0.0, -0.755, 0.05, 'ink', face='y-', font='cond', maxw=2.4)
    k.col(-1.4, 1.4, -0.75, 0.75, 0.0, 1.85)
    k.finish('PowerCells', ao=ao)


def blast_wall(k, ao):
    """BlastWall [4, 1]: two precast T-wall units with their steel capping, lifting loops, hazard banding, chipped
    edges and bolted joint plates"""
    k.begin()
    for (x0, x1) in ((-2.0, -0.01), (0.01, 2.0)):
        sec = [(-0.32, 0.0), (0.32, 0.0), (0.32, 0.25), (0.14, 0.4), (0.12, 3.4), (-0.12, 3.4), (-0.14, 0.4), (-0.32, 0.25)]
        chip = [(-0.31, 0.0), (0.31, 0.0), (0.31, 0.24), (0.135, 0.39), (0.115, 3.36), (-0.115, 3.36), (-0.135, 0.39), (-0.31, 0.24)]
        st = [(x0, chip), (x0 + 0.04, sec), ((x0 + x1) / 2, sec), (x1 - 0.04, sec), (x1, chip)]
        N.loft_x(k, st, lambda i, j: 'concW' if j in (4, 5) else 'block')
        k.rb(x0 + 0.02, x1 - 0.02, -0.15, 0.15, 3.38, 3.5, 'steelD', ch=0.02, seg=1)
        for xx in (x0 + 0.5, x1 - 0.5):
            k.tube([(xx - 0.12, 0.0, 3.45), (xx - 0.12, 0.0, 3.65), (xx + 0.12, 0.0, 3.65), (xx + 0.12, 0.0, 3.45)], 0.025, 'steel', seg=6, ink=False)
        for zz in (0.5, 0.9):
            k.rb(x0 + 0.06, x1 - 0.06, -0.148, 0.148, zz, zz + 0.2, 'hazY' if zz < 0.7 else 'hazK', ch=0.006, seg=1, ink=False)
    for (y, f) in ((-0.124, 'y-'), (0.124, 'y+')):
        k.rb(-0.15, 0.15, *sorted((y, y - 0.02 if y < 0 else y + 0.02)), 1.6, 2.4, 'steel', ch=0.006, seg=1, ink=False)
    k.text('BAY 2 - FIRING LANE', 0.22, 0.0, -0.13, 2.7, 'ink', face='y-', font='display', maxw=3.5)
    k.col(-2.0, 2.0, -0.32, 0.32, 0.0, 3.5)
    k.finish('BlastWall', ao=ao)


def berm(k, ao):
    """Berm [6, 2]: a sandbag berm (two courses of bags, laid in bond) with two target frames behind it: painted
    boards with rings and the scoring numbers, shot through"""
    k.begin()
    rnd = random.Random(19)
    for row in range(2):
        n = 8 - row
        w = 5.6 / 8
        z = row * 0.34
        y = -0.15 + row * 0.12
        for i in range(n):
            x = -2.8 + w * (i + 0.5) + row * w * 0.5
            st = []
            for t in (-0.5, -0.42, 0.0, 0.42, 0.5):
                sq = 0.8 if abs(t) > 0.45 else 1.0
                st.append((x + t * w * 0.96, [(y - 0.32 * sq, z), (y + 0.32 * sq, z), (y + 0.3 * sq, z + 0.24 * sq), (y, z + 0.36 * sq), (y - 0.3 * sq, z + 0.24 * sq)]))
            N.loft_x(k, st, 'sack' if (i + row) % 3 else 'cardb', ink=row == 0)
    for x in (-1.6, 1.6):
        for s in (-1, 1):
            k.rb(x + s * 0.55 - 0.05, x + s * 0.55 + 0.05, 0.6, 0.7, 0.0, 2.6, 'crateD', ch=0.012, seg=1)
        k.rb(x - 0.62, x + 0.62, 0.52, 0.6, 1.1, 2.5, 'paper', ch=0.012, seg=1)

        prof = [(0.0, 0.0), (0.55, 0.0)]
        for j, r in enumerate((0.55, 0.45, 0.35, 0.25, 0.15)):
            prof += [(r, 0.004 * (j + 1)), ((r - 0.1) if r > 0.15 else 0.0, 0.004 * (j + 1))]
        k.lathe(prof, lambda i: ('ink', 'white', 'ink', 'white', 'red')[min(4, max(0, (i - 1) // 2))], seg=14, x=x, y=0.52, z=1.8, rot=(90, 0, 0), ink=False)
        for j in range(5):
            a = rnd.uniform(0, 2 * math.pi)
            r = rnd.uniform(0.05, 0.5)
            k.cylr(x + math.cos(a) * r, 0.506, 1.8 + math.sin(a) * r, 0.025, 0.012, 'ink', seg=8, rot=(90, 0, 0), ink=False)
        k.text('TEN', 0.06, x, 0.495, 1.77, 'white', face='y-', font='display')
    k.col(-2.8, 2.8, -0.48, 0.3, 0.0, 0.7)
    k.col(-2.3, 2.3, 0.5, 0.72, 0.0, 2.6)
    k.finish('Berm', ao=ao)


def build(k, ao):
    crates(k, ao)
    drums(k, ao)
    spool(k, ao)
    weld_cart(k, ao)
    console(k, ao)
    barrier(k, ao)
    plates(k, ao)
    weld_screen(k, ao)
    power_cells(k, ao)
    blast_wall(k, ao)
    berm(k, ao)
