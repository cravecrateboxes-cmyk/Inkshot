"""kit-hydrodam yard dressing (the art pass; walked over, no collision; the theme lays them out in its yard pass):
F_Bund (a transformer bay [6, 5]: the oil bund's kerb, its gravel fill, the sump grating, the HV danger stencil),
F_Bay (a parking bay [4, 6] painted round a service car), F_Keep (a KEEP CLEAR box [4, 3] before a powerhouse door),
F_Rails (1 m of the gantry crane's travel rails let into the slab, the yellow hatched margin along them), F_Work (a
work site [4, 3]: a hatched area, cones and a chain round it, cement bags on a pallet, a coil of cable, a toolbox, a
manhole cover lifted aside)."""
import math

import nk_lib as N
from hd_base import kit


def bund(k):
    z = 0.004
    W, D = 2.95, 2.45
    for (x0, x1, y0, y1) in ((-W, W, -D, -D + 0.22), (-W, W, D - 0.22, D), (-W, -W + 0.22, -D + 0.22, D - 0.22), (W - 0.22, W, -D + 0.22, D - 0.22)):
        k.bb(x0, x1, y0, y1, 0.0, 0.16, 'concL')
    rnd = N.seeded(71)
    N.grid_paint(k, -W + 0.22, W - 0.22, -D + 0.22, D - 0.22, z + 0.004, 8, 6, lambda i, j, u, v: ('rockL', 'rock', 'rockD', 'rockL')[(i * 3 + j * 5) % 4])
    for i in range(26):
        x, y = rnd.uniform(-W + 0.4, W - 0.4), rnd.uniform(-D + 0.4, D - 0.4)
        s = rnd.uniform(0.03, 0.06)
        k.hull([(x + math.cos(a) * s, y + math.sin(a) * s * 0.8, 0.0) for a in (0.0, 2.1, 4.2)] + [(x, y, s * 0.9)], 'rockL' if i % 2 else 'rock', ink=False)
    k.bb(W - 0.9, W - 0.4, -D + 0.4, -D + 0.9, 0.0, 0.03, 'galvD')
    N.grid_paint(k, W - 0.88, W - 0.42, -D + 0.42, -D + 0.88, 0.034, 1, 5, lambda i, j, u, v: 'hazK' if j % 2 else 'galv')
    k.text('DANGER  HV', 0.2, 0.0, -D + 0.08, 0.162, 'hazY', face='up', font='display', shadow=None)


def bay(k):
    z = 0.004
    for (x0, x1, y0, y1) in ((-2.0, -1.88, -3.0, 3.0), (1.88, 2.0, -3.0, 3.0), (-2.0, 2.0, 2.88, 3.0)):
        k.quad([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], 'paperW', (0, 0, 1))
    for i in range(3):
        y = -2.6 + i * 0.1
        k.quad([(-0.6, y, z), (0.6, y, z), (0.6, y + 0.05, z), (-0.6, y + 0.05, z)], 'paperW', (0, 0, 1))


def keep(k):
    z = 0.004
    N.grid_paint(k, -2.0, 2.0, -1.5, 1.5, z, 10, 8, lambda i, j, u, v: 'hazY' if (i in (0, 9) or j in (0, 7)) or (i + j) % 3 == 0 else 'concS')
    k.text('KEEP CLEAR', 0.38, 0.0, -0.3, z + 0.003, 'paperW', face='up', font='display', shadow='ink')


def rails(k):
    z = 0.004
    N.grid_paint(k, -0.5, 0.5, -0.6, 0.6, z, 4, 5, lambda i, j, u, v: 'hazY' if j in (0, 4) and (i % 2 == 0) else ('hazK' if j in (0, 4) else 'concD'))
    for y in (-0.25, 0.25):
        k.bx(-0.5, 0.5, y - 0.04, y + 0.04, 0.0, 0.012, 'steelL', ink=False)
        k.bx(-0.5, 0.5, y - 0.07, y - 0.04, 0.0, 0.009, 'steelD', ink=False)


def work(k):
    rnd = N.seeded(81)
    z = 0.004
    N.grid_paint(k, -2.0, 2.0, -1.5, 1.5, z, 12, 9, lambda i, j, u, v: 'hazY' if (i in (0, 11) or j in (0, 8)) and (i + j) % 2 == 0 else 'concS')
    cones = [(-1.85, -1.35), (1.85, -1.35), (1.85, 1.35), (-1.85, 1.35)]
    for (x, y) in cones:
        k.bb(x - 0.16, x + 0.16, y - 0.16, y + 0.16, 0.0, 0.03, 'hazK')
        k.cylz(x, y, 0.03, 0.6, 0.12, 'redP', r2=0.03, seg=8)
        k.cylz(x, y, 0.28, 0.38, 0.09, 'paperW', r2=0.07, seg=8, ink=False)
    for (a, b) in zip(cones, cones[1:] + cones[:1]):
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        k.tube((a[0], a[1], 0.5), (mx, my, 0.38), 0.012, 'hazY', seg=4, ink=False)
        k.tube((mx, my, 0.38), (b[0], b[1], 0.5), 0.012, 'hazY', seg=4, ink=False)
    # cement bags on a pallet, a coil of cable, a toolbox, the manhole cover lifted aside
    k.bb(-1.2, -0.2, -0.9, -0.1, 0.0, 0.14, 'wood')
    for i in range(3):
        for j in range(2):
            N.sack(k, rnd, -1.0 + i * 0.32, -0.7 + j * 0.38, 0.14 + 0.002 * (i + j), 0.15, 0.17, 0.14, 'paperW')
    for i in range(3):
        k.tube((0.9 + 0.3 * math.cos(i * 2.1), -0.6 + 0.3 * math.sin(i * 2.1), 0.03 + 0.045 * i), (0.9 + 0.3 * math.cos(i * 2.1 + 2.1), -0.6 + 0.3 * math.sin(i * 2.1 + 2.1), 0.03 + 0.045 * i),
               0.03, 'cableO', seg=5, ink=False)
    k.bb(0.4, 0.95, 0.5, 0.78, 0.0, 0.26, 'redP')
    k.bx(0.38, 0.97, 0.48, 0.8, 0.26, 0.29, 'redD', ink=False)
    k.cylz(-0.5, 0.75, 0.0, 0.04, 0.38, 'steelD', seg=12)
    k.cylz(-0.5, 0.75, 0.04, 0.05, 0.3, 'steel', seg=12, ink=False)
    k.cylz(0.3, 0.0, 0.0, 0.012, 0.4, 'hazK', seg=12, ink=False)


def build(pal, ao):
    for name, fn in (('F_Bund', bund), ('F_Bay', bay), ('F_Keep', keep), ('F_Rails', rails), ('F_Work', work)):
        k = kit(pal).begin()
        k.edge_x = (-99, 99)
        k.edge_y = (-99, 99)
        fn(k)
        k.finish(name, ao=False)
