"""kit-towersite slab dressing (the art pass; walked over, no collision, all under 0.35 m; the theme lays them out in
work-site clusters round the formwork, the rebar and the columns going up, and in drifts over the open slab):

  Mat_A / _B (a rebar mat laid out ready to lift: bars both ways tied at the crossings, on chairs; B half-tied with
  the loose bars beside it), Sheets_A / _B (formwork stacked flat on bearers: plywood with a strap round it, or the
  yellow-faced panels), Skid_A / _B (empty pallets stacked; a pallet with a few blocks and a broken one by it),
  Cables (a power cable and an air hose snaking over the slab through a yellow cable protector), Puddle_A / _B (rain
  standing in the slab's low spots, its wet margin), Marks_A / _B (the setting-out painted on the slab: grid-line
  crosses, a column outline and its ref, chalk lines, a cut-line with arrows)."""
import math
import random

import nm_kit as N


def _bar(k, a, b, c='rebar', r=0.012):
    k.tube([a, b], r, c, seg=4, ink=False)


def mat(k, v):
    rnd = random.Random(9101 + v)
    W, D = 1.5, 1.0
    z0 = 0.06
    for (x, y) in ((-1.2, -0.7), (1.2, -0.7), (1.2, 0.7), (-1.2, 0.7), (0.0, 0.0)):
        k.rb(x - 0.04, x + 0.04, y - 0.04, y + 0.04, 0.0, z0 - 0.012, 'concD', ch=0.006, ink=False)
    nx = 9 if v == 0 else 6
    for i in range(nx):
        x = -W + (2 * W) * i / (nx - 1)
        _bar(k, (x, -D - 0.08, z0), (x, D + 0.08, z0))
    for j in range(7):
        y = -D + 2 * D * j / 6
        _bar(k, (-W - 0.08, y, z0 + 0.024), (W + 0.08, y, z0 + 0.024))
    if v == 1:      # the loose bars waiting to go in, a coil of tie wire
        for i in range(4):
            y = D + 0.3 + i * 0.05
            _bar(k, (-W, y, 0.012 + 0.0031 * i), (W - rnd.uniform(0, 0.3), y + 0.02, 0.012 + 0.0031 * i))
        k.lathe([(0.05, 0.0), (0.09, 0.0), (0.09, 0.05), (0.05, 0.05)], 'steelD', seg=8, x=W + 0.3, y=-D, z=0.0, ink=False)


def sheets(k, v):
    rnd = random.Random(9111 + v)
    for y in (-0.45, 0.45):
        k.rb(-1.3, 1.3, y - 0.05, y + 0.05, 0.0, 0.08, 'wood', ch=0.01)
    n = 5 if v == 0 else 4
    z = 0.08
    for i in range(n):
        t = 0.03 if v == 0 else 0.05
        dx, dy = rnd.uniform(-0.04, 0.04), rnd.uniform(-0.03, 0.03)
        top = 'ply' if v == 0 else ('plyY' if i % 2 == 0 else 'plyYD')
        k.rb(-1.2 + dx, 1.2 + dx, -0.6 + dy, 0.6 + dy, z + 0.002, z + t, top, ch=0.004, ink=i == 0)
        z += t + 0.002
    for x in (-0.7, 0.7):      # the strap round the stack
        k.rb(x - 0.02, x + 0.02, -0.645, 0.645, z + 0.003, z + 0.009, 'hiviz', ch=0.0, ink=False)
        k.rb(x - 0.02, x + 0.02, -0.645, -0.635, 0.1, z + 0.006, 'hiviz', ch=0.0, ink=False)
        k.rb(x - 0.02, x + 0.02, 0.635, 0.645, 0.1, z + 0.006, 'hiviz', ch=0.0, ink=False)


def _pallet(k, x, y, z, yaw=0.0):
    k.push(x, y, yaw, z=z)
    for xx in (-0.5, 0.0, 0.5):
        k.rb(xx - 0.05, xx + 0.05, -0.4, 0.4, 0.0, 0.1, 'woodD', ch=0.006, ink=False)
    for i in range(5):
        yy = -0.36 + i * 0.18
        k.rb(-0.6, 0.6, yy - 0.05, yy + 0.05, 0.1, 0.122, 'wood', ch=0.004, ink=False)
    k.pop()


def skid(k, v):
    rnd = random.Random(9121 + v)
    if v == 0:
        for i in range(3):
            _pallet(k, rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03), i * 0.125, rnd.uniform(-4, 4))
    else:
        _pallet(k, 0.0, 0.0, 0.0)
        for i, (x, y) in enumerate(((-0.3, -0.15), (0.15, -0.15), (-0.3, 0.2))):
            k.rb(x - 0.2, x + 0.2, y - 0.1, y + 0.1, 0.122, 0.33, 'concL' if i % 2 else 'conc', ch=0.01)
        k.push(0.9, 0.5, 25.0, z=0.0)
        for xx in (-0.5, 0.0, 0.5):
            k.rb(xx - 0.05, xx + 0.05, -0.4, 0.4, 0.0, 0.1, 'woodD', ch=0.006, ink=False)
        for i in (0, 2, 4):
            yy = -0.36 + i * 0.18
            k.rb(-0.6, 0.45 - 0.2 * (i == 2), yy - 0.05, yy + 0.05, 0.1, 0.122, 'wood', ch=0.004, ink=False)
        k.pop()


def cables(k):
    pts = [(-2.0, 0.3, 0.02), (-1.2, 0.1, 0.02), (-0.5, 0.0, 0.02), (0.5, 0.0, 0.02), (1.3, -0.2, 0.02), (2.0, 0.1, 0.02)]
    k.tube(pts, 0.02, 'cable', seg=5, ink=False)
    k.tube([(x, y + 0.12, z + 0.003) for (x, y, z) in pts], 0.015, 'hiviz', seg=5, ink=False)
    # the protector ramp over both
    k.hull([(-0.35, -0.3, 0.0), (0.35, -0.3, 0.0), (-0.35, 0.45, 0.0), (0.35, 0.45, 0.0), (-0.12, -0.3, 0.07), (0.12, -0.3, 0.07), (-0.12, 0.45, 0.07),
            (0.12, 0.45, 0.07)], lambda f: 'hazY' if f.normal.z > 0.9 else 'rubber', ink=False)
    for y in (-0.15, 0.15, 0.3):
        k.rb(-0.11, 0.11, y - 0.02, y + 0.02, 0.06, 0.074, 'rubber', ch=0.0, ink=False)


def puddle(k, v):
    rnd = random.Random(9131 + v)
    L, W = (1.6, 0.7) if v == 0 else (1.0, 0.85)
    rim = [(math.cos(a) * L * rnd.uniform(0.8, 1.05), math.sin(a) * W * rnd.uniform(0.75, 1.05)) for a in [i / 14 * 2 * math.pi for i in range(14)]]
    k.polys([[(x * 1.12, y * 1.18, 0.003) for (x, y) in rim]], 'concW', (0, 0, 1))
    k.polys([[(x, y, 0.006) for (x, y) in rim]], 'slabWet', (0, 0, 1))


def marks(k, v):
    z = 0.003
    q = []
    if v == 0:      # a grid-line cross with its letter and a column outline
        for (x0, x1, y0, y1) in ((-1.4, 1.4, -0.015, 0.015), (-0.015, 0.015, -1.4, 1.4)):
            q.append([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)])
        k.polys(q, 'paintB', (0, 0, 1))
        sq = []
        for (x0, x1, y0, y1) in ((0.4, 1.0, 0.4, 0.43), (0.4, 1.0, 0.97, 1.0), (0.4, 0.43, 0.43, 0.97), (0.97, 1.0, 0.43, 0.97)):
            sq.append([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)])
        k.polys(sq, 'paintR', (0, 0, 1))
        k.text('C7', 0.2, -0.6, -0.5, z + 0.003, 'paintR', face='up', font='display', shadow=None)
    else:           # a cut line with its arrows, a chalk line
        k.polys([[(-1.6, -0.02, z), (1.6, -0.02, z), (1.6, 0.02, z), (-1.6, 0.02, z)]], 'hiviz', (0, 0, 1))
        ar = []
        for x in (-1.2, 0.0, 1.2):
            ar.append([(x - 0.12, 0.06, z), (x + 0.12, 0.06, z), (x, 0.24, z)])
        k.polys(ar, 'hiviz', (0, 0, 1))
        k.polys([[(-1.8, 0.7, z), (1.8, 0.62, z), (1.8, 0.635, z), (-1.8, 0.715, z)]], 'paintB', (0, 0, 1))
        k.text('CUT', 0.18, 0.7, -0.35, z + 0.003, 'hiviz', face='up', font='display', shadow=None)


def build(k, ao):
    for v in (0, 1):
        k.begin(); mat(k, v); k.finish('Mat_' + 'AB'[v])
        k.begin(); sheets(k, v); k.finish('Sheets_' + 'AB'[v])
        k.begin(); skid(k, v); k.finish('Skid_' + 'AB'[v])
        k.begin(); puddle(k, v); k.finish('Puddle_' + 'AB'[v])
        k.begin(); marks(k, v); k.finish('Marks_' + 'AB'[v])
    k.begin(); cables(k); k.finish('Cables')
