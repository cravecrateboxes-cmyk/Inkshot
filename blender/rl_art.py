"""kit-roboticslab, the art pass: contrast and life on the white floor.

Planter / Planter_B / Planter_C (2 x 2, the same white planter box and collision): an indoor fig with soft layered
crowns (foliage.py: rounded lobes in tiers, leaves hanging off the rims) on a forked trunk; a clump of three kentia
palms (arching pinnate fronds on slender ringed stems); a weeping fig whose crown hangs in curtains of leaf clusters.
Floor (layer 0, walked over, no collision): Inlay (4 x 4) a graphite epoxy pad with a teal border, yellow corner
brackets and its bay code (the work islands read darker than the aisles); KeepClear (4 x 1) a yellow and black hatched
keep-clear strip; Lane (1 x 1, runs) a green walkway with white edge lines.
Wall: WL_Screen a wall-hung status display (a dark bezel, the dashboard on its face: cell tiles, a bar chart, a
trace).
Hung (layer 4.6): SignHang_A / _B / _C overhead bay signs on drop rods (double-sided, teal / orange / blue, white
lettering)."""
import math
import random

import nm_kit as N
import upgrade_shapes_d as UD


def _box(k):
    """the planter box the three planters share: white composite on a dark plinth, an oak bench lip, mulch, pebbles"""
    k.rb(-0.9, 0.9, -0.9, 0.9, 0.0, 0.08, 'skirt', ch=0.01, ink=False)
    k.rb(-0.88, 0.88, -0.88, 0.88, 0.08, 0.5, 'panelW', ch=0.03)
    k.rb(-0.95, 0.95, -0.95, 0.95, 0.5, 0.56, 'wood', ch=0.015)
    for s in (-1, 1):     # a teal band round the box (the lab's accent), 3 mm proud
        k.rb(-0.84, 0.84, s * 0.883 - 0.003, s * 0.883 + 0.003, 0.3, 0.36, 'teal', ch=0.0, ink=False)
        k.rb(s * 0.883 - 0.003, s * 0.883 + 0.003, -0.84, 0.84, 0.3, 0.36, 'teal', ch=0.0, ink=False)
    k.lathe([(0.8, 0.505), (0.78, 0.58), (0.5, 0.62), (0.0, 0.63)], 'soil', seg=8, a0=math.pi / 8, sx=1.08, sy=1.08, ink=False)


def _pebbles(k, rnd):
    for i in range(7):
        a = 2 * math.pi * i / 7 + rnd.uniform(0, 0.4)
        rr = rnd.uniform(0.35, 0.68)
        k.sph(math.cos(a) * rr, math.sin(a) * rr, 0.59, rnd.uniform(0.03, 0.05), rnd.choice(('panelG', 'conc', 'panelW')), seg=(5, 3), ink=False)


def kentia(k, rnd, x, y, z0, h, lean, n):
    """a kentia palm: a slim grey-green stem with leaf-scar rings, a crown shaft, n long arching pinnate fronds"""
    import upgrade_shapes_e as UE
    a = rnd.uniform(0, 2 * math.pi)
    top = (x + math.cos(a) * lean * h * 0.3, y + math.sin(a) * lean * h * 0.3, z0 + h)
    mid = (x + (top[0] - x) * 0.35, y + (top[1] - y) * 0.35, z0 + h * 0.5)
    k.tube([(x, y, z0 - 0.02), mid, top], 0.045, 'robG', seg=7, r1=0.035, ink=False)
    for i in range(1, 6):          # leaf-scar rings up the stem
        t = i / 6
        px, py, pz = x + (top[0] - x) * t * t, y + (top[1] - y) * t * t, z0 + h * t
        k.cylr(px, py, pz, 0.05 - 0.01 * t, 0.025, 'leafD', seg=7, ink=False)
    k.tube([(top[0], top[1], top[2] - 0.31), top], 0.055, 'leafD', seg=7, r1=0.04, ink=False)   # the green crown shaft
    a0 = rnd.uniform(0, 2 * math.pi)
    for i in range(n):
        az = a0 + (i + rnd.uniform(-0.15, 0.15)) / n * 2 * math.pi
        L = rnd.uniform(1.0, 1.35) * (h / 3.0) ** 0.4
        UE.frond(k, top, az, L, rnd.uniform(0.25, 0.45), rnd.uniform(0.55, 0.85), 0.2, 8, 'leafD', ('leaf', 'leafL'))
    UE.frond(k, (top[0], top[1], top[2] + 0.05), a0 + 0.4, 0.7, 0.6, 0.15, 0.14, 5, 'leafD', ('leafL', 'leaf'))


def planter(k, ao, name, kind):
    import foliage as FO
    k.begin()
    rnd = random.Random(641 + 7 * kind)
    _box(k)
    _pebbles(k, rnd)
    cols = ('leafL', 'leaf', 'leafD')
    if kind == 0:
        # an indoor fig: a forked trunk, three limbs, a soft layered crown on each and one over the fork
        FO.soft_tree(k, rnd, 0.0, 0.0, 2.6, 1.5, cols, 'bark', limbs=3, lean=(0.06, -0.04), z0=0.55, tr=0.07, droops=6, n=14, skirt=4)
    elif kind == 1:
        # a clump of three kentia palms: slender ringed stems, crowns of arching pinnate fronds
        for j, (x, y, h, lean) in enumerate(((0.0, 0.05, 3.3, 0.12), (0.28, -0.22, 2.6, 0.2), (-0.3, -0.18, 2.1, 0.22))):
            kentia(k, rnd, x, y, 0.575 + 0.008 * j, h, lean, 7 if j == 0 else 6)
    else:
        # a weeping fig: a slim trunk, a high rounded crown, curtains of leaf clusters hanging off it
        k.tube([(0.0, 0.0, 0.55), (0.04, 0.02, 1.5), (-0.03, 0.0, 2.3)], 0.06, 'bark', seg=7, r1=0.035)
        FO.crown(k, rnd, (-0.03, 0.0, 2.3), 0.85, 0.75, cols, skirt=5, ring=2, droops=10, n=14)
        for i in range(8):
            a = i / 8 * 2 * math.pi + rnd.uniform(-0.2, 0.2)
            p = (math.cos(a) * 0.62, math.sin(a) * 0.62, 2.05)
            FO.droop_cluster(k, rnd, (p[0], p[1], p[2] - 0.25), a, 0.26, ('leaf', 'leafL', 'leafD'), n=3)
    k.col(-0.95, 0.95, -0.95, 0.95, 0.0, 0.56)
    k.col(-0.12, 0.12, -0.12, 0.12, 0.0, 2.0)
    k.finish(name, ao=ao)


# ================================================================ the floor (layer 0, walked over)
# heights over the floor: the code-built lane lines lie at 8 and 10.5 mm, so the pads start 3 mm over them
Z0, Z1, Z2 = 0.0135, 0.0165, 0.0195


def inlay(k, ao, name, code):
    """Inlay (4 x 4): a graphite epoxy pad, a teal border, yellow corner brackets, the bay's code stencilled in a corner"""
    k.begin()
    k.polys([[(-1.92, -1.92, Z0), (1.92, -1.92, Z0), (1.92, 1.92, Z0), (-1.92, 1.92, Z0)]], 'inlay', (0, 0, 1))
    b = 0.07
    k.polys([[(-1.86, -1.86, Z1), (1.86, -1.86, Z1), (1.86, -1.86 + b, Z1), (-1.86, -1.86 + b, Z1)],
             [(-1.86, 1.86 - b, Z1), (1.86, 1.86 - b, Z1), (1.86, 1.86, Z1), (-1.86, 1.86, Z1)],
             [(-1.86, -1.86 + b, Z1), (-1.86 + b, -1.86 + b, Z1), (-1.86 + b, 1.86 - b, Z1), (-1.86, 1.86 - b, Z1)],
             [(1.86 - b, -1.86 + b, Z1), (1.86, -1.86 + b, Z1), (1.86, 1.86 - b, Z1), (1.86 - b, 1.86 - b, Z1)]], 'teal', (0, 0, 1))
    L, w = 0.42, 0.06
    br = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, y0 = sx * 1.7, sy * 1.7
            br.append([(x0, y0, Z2), (x0 - sx * L, y0, Z2), (x0 - sx * L, y0 - sy * w, Z2), (x0, y0 - sy * w, Z2)][::sx * sy])
            br.append([(x0, y0 - sy * w, Z2), (x0 - sx * w, y0 - sy * w, Z2), (x0 - sx * w, y0 - sy * L, Z2), (x0, y0 - sy * L, Z2)][::sx * sy])
    k.polys(br, 'yellow', (0, 0, 1))
    k.text(code, 0.26, -1.15, -1.45, Z2, 'panelW', face='up', font='display')
    k.finish(name, ao=ao)


def keep_clear(k, ao):
    """KeepClear (4 x 1): a hatched keep-clear strip: black ground, yellow diagonal bars, a white edge line"""
    k.begin()
    k.polys([[(-1.95, -0.42, Z0), (1.95, -0.42, Z0), (1.95, 0.42, Z0), (-1.95, 0.42, Z0)]], 'black', (0, 0, 1))
    bars = []
    for i in range(12):
        x = -1.85 + i * 0.32
        bars.append([(x, -0.38, Z1), (x + 0.14, -0.38, Z1), (min(1.9, x + 0.14 + 0.5), 0.38, Z1), (min(1.9, x + 0.5), 0.38, Z1)])
    bars = [q for q in bars if q[3][0] < 1.9 and q[0][0] > -1.9]
    k.polys(bars, 'yellow', (0, 0, 1))
    k.finish('KeepClear', ao=ao)


def lane(k, ao):
    """Lane (1 x 1, runs along X): a green painted walkway with white edge lines"""
    k.begin()
    k.polys([[(-0.5, -0.45, Z0), (0.5, -0.45, Z0), (0.5, 0.45, Z0), (-0.5, 0.45, Z0)]], 'green', (0, 0, 1))
    k.polys([[(-0.5, -0.41, Z1), (0.5, -0.41, Z1), (0.5, -0.37, Z1), (-0.5, -0.37, Z1)],
             [(-0.5, 0.37, Z1), (0.5, 0.37, Z1), (0.5, 0.41, Z1), (-0.5, 0.41, Z1)]], 'panelW', (0, 0, 1))
    # a walking-figure arrow every metre (a chevron)
    k.polys([[(-0.12, -0.16, Z1), (0.0, -0.16, Z1), (0.16, 0.0, Z1), (0.0, 0.16, Z1), (-0.12, 0.16, Z1), (0.04, 0.0, Z1)]], 'panelW', (0, 0, 1))
    k.finish('Lane', ao=ao)


# ================================================================ the wall display
def screen_wall(k, ao):
    """WL_Screen: the composite wall with a status display at eye height: a dark bezel on a bracket, its lit face in
    WL_Screen_LED (drawn unlit), a label strip under it"""
    import rl_hall as Hh
    k.begin()
    k.rb(-0.5, 0.5, -0.44, 0.5, 0.0, Hh.H, 'conc', ch=0.0, ink=False)
    Hh._panels(k)
    Hh._services(k)
    k.rb(-0.46, 0.46, -0.6, -0.5, 1.45, 2.45, 'black', ch=0.02)
    k.rb(-0.1, 0.1, -0.52, -0.48, 1.35, 1.45, 'aluD', ch=0.0, ink=False)
    k.rb(-0.3, 0.3, -0.52, -0.5, 1.2, 1.32, 'teal', ch=0.0, ink=False)
    k.text('CELL STATUS', 0.06, 0.0, -0.524, 1.23, 'panelW', face='y-', font='display', maxw=0.55)
    # the display's face: dark navy ground, cell tiles (green / orange / teal), a bar chart, a trace (the halls take no
    # lamp emitters: the face is painted, lit by the daylight like the rest)
    y = -0.604
    k.polys([[(-0.42, y, 1.5), (0.42, y, 1.5), (0.42, y, 2.4), (-0.42, y, 2.4)]], 'screen', (0, -1, 0))
    y2 = y - 0.003
    tiles = []
    for i in range(3):
        for j in range(2):
            x0, z0 = -0.38 + i * 0.14, 1.98 + j * 0.2
            tiles.append(([(x0, y2, z0), (x0 + 0.12, y2, z0), (x0 + 0.12, y2, z0 + 0.17), (x0, y2, z0 + 0.17)], ('green', 'orange', 'teal', 'green', 'green', 'red')[i * 2 + j]))
    for q, c in tiles:
        k.polys([q], c, (0, -1, 0))
    bars = []
    for i in range(6):
        x0, hh = 0.04 + i * 0.06, (0.12, 0.22, 0.18, 0.3, 0.26, 0.34)[i]
        bars.append([(x0, y2, 1.98), (x0 + 0.04, y2, 1.98), (x0 + 0.04, y2, 1.98 + hh), (x0, y2, 1.98 + hh)])
    k.polys(bars, 'screenL', (0, -1, 0))
    tr = []
    pts = [(-0.38 + 0.08 * i, 1.62 + 0.1 * math.sin(i * 1.3) + 0.05 * (i % 2)) for i in range(10)]
    for (a, b) in zip(pts, pts[1:]):
        tr.append([(a[0], y2, a[1] - 0.012), (b[0], y2, b[1] - 0.012), (b[0], y2, b[1] + 0.012), (a[0], y2, a[1] + 0.012)])
    k.polys(tr, 'yellow', (0, -1, 0))
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, Hh.H)
    k.finish('WL_Screen', ao=ao)


# ================================================================ the overhead bay signs (layer 4.6)
def sign_hang(k, ao, name, word, sub, c):
    """an overhead bay sign: a double-sided panel on two drop rods to the roof (2.4 m up), coloured ground, white
    lettering both sides, an aluminium frame"""
    k.begin()
    for x in (-0.6, 0.6):
        k.cylr(x, 0.0, 0.5, 0.012, 1.95, 'aluD', seg=6, ink=False)
    k.rb(-0.75, 0.75, -0.04, 0.04, -0.35, 0.5, 'alu', ch=0.01)
    k.rb(-0.72, 0.72, -0.046, 0.046, -0.32, 0.47, c, ch=0.0, ink=False)
    for face, yy in (('y-', -0.05), ('y+', 0.05)):
        k.text(word, 0.2, 0.0, yy, 0.12, 'panelW', face=face, font='display', maxw=1.3)
        k.text(sub, 0.09, 0.0, yy, -0.2, 'panelW', face=face, font='display', maxw=1.2)
    k.finish(name, ao=ao)


def build(k, ao):
    planter(k, ao, 'Planter', 0)
    planter(k, ao, 'Planter_B', 1)
    planter(k, ao, 'Planter_C', 2)
    for (n, code) in (('Inlay_A', 'A1'), ('Inlay_B', 'B2'), ('Inlay_C', 'C3')):
        inlay(k, ao, n, code)
    keep_clear(k, ao)
    lane(k, ao)
    screen_wall(k, ao)
    sign_hang(k, ao, 'SignHang_A', 'ASSEMBLY', 'BAY A  HX-7', 'teal')
    sign_hang(k, ao, 'SignHang_B', 'TEST CELLS', 'AUTHORISED ONLY', 'orange')
    sign_hang(k, ao, 'SignHang_C', 'CONTROL', 'SERVERS  DESKS', 'blue')
