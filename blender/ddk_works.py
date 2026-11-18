"""kit-drydock work sites and the sheds' openings: the welding bay behind its screens, pipe spools on their cradles,
loaded pallets for the forklift, the sheds' roller doors (a door four modules wide: its two jamb modules and two
middle modules) and the yard's name painted along the cladding a letter a module. On nm_kit.py / nm58_kit.py."""
import math
import random

import nm_kit as N
import nm58_kit as X
from ddk_yard import SHED, shed


def weld_bay(k, ao):
    """WeldBay [4, 3]: a welding bay: a steel bench with its vice and a part being welded, screens of red welding
    curtain on galvanised frames round three sides, the welding set's leads across the floor, an extractor arm"""
    k.begin()
    rnd = random.Random(71)
    # the screens (two panels each side, one along the back), curtains hung from their top rails
    for (x0, x1, y0, y1) in ((-1.9, -1.86, -1.2, 1.2), (1.86, 1.9, -1.2, 1.2), (-1.85, 1.85, 1.16, 1.2)):
        along_x = x1 - x0 > y1 - y0
        n = 2
        for i in range(n):
            if along_x:
                a, b = x0 + (x1 - x0) * i / n + 0.03, x0 + (x1 - x0) * (i + 1) / n - 0.03
                for x in (a, b):
                    k.rb(x - 0.025, x + 0.025, y0 - 0.02, y1 + 0.02, 0.0, 1.85, 'galv', ch=0.006, ink=False)
                k.rb(a, b, y0 - 0.015, y1 + 0.015, 1.8, 1.84, 'galv', ch=0.0, ink=False)
                N.side_poly(k, [(px, pz) for px, pz in [(a + 0.04, 0.12), (b - 0.04, 0.12), (b - 0.04, 1.78), (a + 0.04, 1.78)]], y0, y1, 'craneR', ink=i == 0)
            else:
                a, b = y0 + (y1 - y0) * i / n + 0.03, y0 + (y1 - y0) * (i + 1) / n - 0.03
                for y in (a, b):
                    k.rb(x0 - 0.02, x1 + 0.02, y - 0.025, y + 0.025, 0.0, 1.85, 'galv', ch=0.006, ink=False)
                k.rb(x0 - 0.015, x1 + 0.015, a, b, 1.8, 1.84, 'galv', ch=0.0, ink=False)
                k.rb(x0, x1, a + 0.04, b - 0.04, 0.12, 1.78, 'craneR', ch=0.0, ink=i == 0)
    # the bench, the vice, the part on it
    k.rb(-0.9, 0.9, 0.2, 0.9, 0.86, 0.92, 'steelD', ch=0.01)
    for (x, y) in ((-0.85, 0.25), (0.85, 0.25), (-0.85, 0.85), (0.85, 0.85)):
        k.rb(x - 0.03, x + 0.03, y - 0.03, y + 0.03, 0.0, 0.86, 'steel', ch=0.006, ink=False)
    k.rb(-0.85, 0.85, 0.25, 0.85, 0.2, 0.24, 'steel', ch=0.006, ink=False)
    k.rb(0.5, 0.75, 0.25, 0.4, 0.92, 1.08, 'paintB', ch=0.01, ink=False)
    k.prism([(0.3, 0.92), (0.75, 0.92), (0.75, 0.98), (0.52, 1.3), (0.3, 1.3)], -0.6, 0.1, 'primer')
    k.rb(-0.6, 0.1, 0.42, 0.46, 1.3, 1.34, 'weld', ch=0.0, ink=False)
    # the extractor arm off the back screen, its hood over the bench
    k.tube([(0.0, 1.15, 1.9), (0.0, 0.9, 2.1), (0.2, 0.55, 1.75)], 0.07, 'paintY', seg=8, ink=True)
    k.lathe([(0.0, 0.0), (0.18, 0.0), (0.12, 0.18), (0.07, 0.24), (0.0, 0.26)], 'paintY', seg=10, x=0.2, y=0.55, z=1.5)
    # the leads across the floor to the gap in the screens
    k.tube([(0.6, 0.3, 0.92), (0.9, 0.1, 0.4), (1.1, -0.5, 0.02), (0.4, -1.2, 0.02), (-0.6, -1.5, 0.02)], 0.018, 'cable', seg=4, ink=False)
    k.col(-1.92, -1.84, -1.2, 1.2, 0.0, 1.85)
    k.col(1.84, 1.92, -1.2, 1.2, 0.0, 1.85)
    k.col(-1.85, 1.85, 1.14, 1.22, 0.0, 1.85)
    k.col(-0.9, 0.9, 0.2, 0.9, 0.0, 0.92)
    k.finish('WeldBay', ao=ao)


def spools(k, ao):
    """Spools [3, 2]: pipe spools ready for the hull: lengths of flanged pipe and a bend in primer, stacked on timber
    cradles, chalked and tagged"""
    k.begin()
    rnd = random.Random(73)
    for y in (-0.55, 0.55):
        k.rb(-1.35, 1.35, y - 0.12, y + 0.12, 0.0, 0.16, 'wood', ch=0.02)
        for x in (-0.9, 0.0, 0.9):
            k.prism([(y - 0.12, 0.16), (y + 0.12, 0.16), (y + 0.12, 0.28), (y + 0.06, 0.24), (y - 0.06, 0.24), (y - 0.12, 0.28)], x - 0.08, x + 0.08, 'woodD',
                    ink=False)
    for i, (x, z, r, c) in enumerate(((-0.75, 0.48, 0.22, 'primer'), (0.0, 0.48, 0.22, 'hullG'), (0.75, 0.48, 0.22, 'primer'), (-0.38, 0.88, 0.2, 'primerD'),
                                      (0.38, 0.88, 0.2, 'primer'))):
        k.lathe([(r - 0.03, -1.25), (r + 0.07, -1.25), (r + 0.07, -1.18), (r, -1.18), (r, 1.18), (r + 0.07, 1.18), (r + 0.07, 1.25), (r - 0.03, 1.25)],
                c, seg=12, x=x, y=0.0, z=z, rot=(90, 0, 0), caps=False, ink=i in (0, 3))
        k.lathe([(0.0, -1.24), (r - 0.03, -1.24), (r - 0.03, 1.24), (0.0, 1.24)], 'rustD', seg=12, x=x, y=0.0, z=z, rot=(90, 0, 0), ink=False)
        k.rb(x - 0.06, x + 0.06, -1.1, -1.07, z + r - 0.05, z + r + 0.07, 'craneW', ch=0.0, ink=False)
    k.col(-1.35, 1.35, -1.3, 1.3, 0.0, 1.1)
    k.finish('Spools', ao=ao)


def pallets(k, ao):
    """Pallets [2, 2]: two loaded pallets: one stacked with bagged welding flux under a strapped tarp, one with boxed
    fittings, both on timber pallets the forklift has set down"""
    k.begin()
    rnd = random.Random(79)
    for (x, y) in ((-0.5, 0.0), (0.55, 0.05)):
        k.push(x, y, rnd.uniform(-6, 6))
        for yy in (-0.4, 0.0, 0.4):
            k.rb(-0.45, 0.45, yy - 0.05, yy + 0.05, 0.0, 0.1, 'wood', ch=0.01, ink=False)
        k.rb(-0.48, 0.48, -0.48, 0.48, 0.1, 0.14, 'woodD', ch=0.01)
        k.pop()
    k.push(-0.5, 0.0, 0)
    for j in range(3):
        for i in range(2):
            X.crag(k, rnd, (-0.2 + i * 0.4, 0.0, 0.14 + j * 0.2), 0.2, 0.4, 0.2, ('tarp', 'tarp', 'crateD'), rings=3, n=6, ink=False)
    k.tube([(-0.45, 0.2, 0.14), (-0.45, 0.2, 0.8), (0.45, 0.2, 0.8), (0.45, 0.2, 0.14)], 0.012, 'paintK', seg=4, ink=False)
    k.pop()
    k.push(0.55, 0.05, 0)
    for j in range(2):
        for i in range(2):
            k.rb(-0.44 + i * 0.45, -0.01 + i * 0.45, -0.42, 0.42, 0.14 + j * 0.35, 0.47 + j * 0.35 + 0.004 * i, 'crate' if (i + j) % 2 else 'crateD', ch=0.02,
                 ink=i == 0 and j == 1)
    k.pop()
    k.col(-0.98, 1.05, -0.5, 0.55, 0.0, 0.85)
    k.finish('Pallets', ao=ao)


# ================================================================ the sheds' roller doors and their painted name
def _roll(k, rnd, left, right):
    """a quarter of a roller door four modules wide: the cladding opened to 4.6 m, the shutter's slats across the
    module, its bottom rail, the coil box over it, a guide channel and a kerb post at a jamb module's outer side"""
    k.rb(-0.497, 0.497, -0.44, -0.39, 0.0, 4.6, 'galv', ch=0.0, ink=False)
    q = []
    for i in range(27):
        z = 0.12 + i * 0.165
        q.append([(-0.497, -0.445, z), (0.497, -0.445, z), (0.497, -0.445, z + 0.012), (-0.497, -0.445, z + 0.012)])
    k.polys(q, 'steelD', (0, -1, 0))
    k.rb(-0.493, 0.493, -0.47, -0.394, 0.0, 0.1, 'paintY', ch=0.0, ink=False)
    k.rb(-0.497, 0.497, -0.62, -0.39, 4.6, 5.0, 'shedB', ch=0.0, ink=False)
    for side, on in ((-1, left), (1, right)):
        if not on:
            continue
        x = side * 0.42
        k.rb(x - 0.06, x + 0.06, -0.5, -0.398, 0.0, 4.64, 'steelD', ch=0.006, ink=False)
        k.lathe([(0.0, 0.0), (0.09, 0.0), (0.09, 1.0), (0.07, 1.06), (0.0, 1.08)], lambda i: 'paintY' if i % 2 == 0 else 'paintK', seg=10, x=x, y=-0.7, z=0.0)


def roller(k, ao):
    """Wall_Shed_RollL / _RollA / _RollB / _RollR: the four modules of a shed's roller door (the cladding over it and
    the roof run on as the plain shed module's)"""
    for name, seed, left, right in (('Wall_Shed_RollL', 81, True, False), ('Wall_Shed_RollA', 83, False, False), ('Wall_Shed_RollB', 85, False, False),
                                    ('Wall_Shed_RollR', 87, False, True)):
        shed(k, name, ao, seed, extra=lambda kk, rnd, l=left, r=right: _roll(kk, rnd, l, r), opening=4.6)


def letters(k, ao):
    """Wall_Shed_Ltr<X>: the yard's name painted on the cladding a letter a module, white on a blue band, high up"""
    for ch in 'HARBOU':
        shed(k, 'Wall_Shed_Ltr' + ch, ao, 90 + ord(ch), extra=lambda kk, rnd, c=ch: _letter(kk, c))


def _letter(k, ch):
    k.rb(-0.5, 0.5, -0.43, -0.4, 5.9, 7.3, 'shedB', ch=0.0, ink=False)
    k.text(ch, 1.0, 0.0, -0.433, 6.08, 'craneW', face='y-', font='display', maxw=0.8)


def build(k, ao):
    weld_bay(k, ao)
    spools(k, ao)
    pallets(k, ao)
    roller(k, ao)
    letters(k, ao)
