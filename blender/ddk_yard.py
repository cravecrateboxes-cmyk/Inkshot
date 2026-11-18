"""kit-drydock boundary and surroundings: the quay edge on the harbour (coping, rubber fenders, chain posts, bollards,
ladders; the quay face drops to the water), the yard's sheds (plinth, ribbed cladding, a window band with depth, the
roof edge and gutters, doors, louvres, the yard's sign), the floating dock's wing walls (stiffened plating, catwalk,
ladders, fender tyres, the crane rail on top) and its open ends (a bulwark and rail over the water), the corners, the
gangway access tower (the gate), the gangway (the path between the zones, out over the water), the deck hatch, the
welding bench (stand), and the backdrop (the sea, the quay running on, the moored tug and barge, the city across the
bay, the hills, the yard's gantry crane)."""
import math
import random

import nm_kit as N
import nm58_kit as X
from nm_kit import EMB

WATER = -2.4      # the harbour's surface below the quay
SHED = 9.0        # the sheds' eaves
WING = 11.0       # the floating dock's wing walls


# ================================================================ the quay edge
def quay(k, name, ao, seed, extra=None):
    """1 m of quay edge (the zone side faces -Y): the coping kerb across the cell (0.45 m, chamfered, a yellow edge
    line), a chain post at the middle (the chain sags to the module ends, so runs join), the quay face dropping from
    the coping's back to below the water with a timber fender and a rubber fender, the wet line on the face"""
    k.begin()
    rnd = random.Random(seed)
    k.rb(-0.5, 0.5, -0.5, 0.42, 0.0, 0.42, 'coping', ch=0.04)
    k.rb(-0.5, 0.5, -0.47, -0.39, 0.42 - EMB, 0.425, 'paintY', ch=0.004, seg=1, ink=False)
    k.rb(-0.5, 0.5, 0.0, 0.5, WATER - 0.6, 0.0, 'conc', ch=0.02, seg=1)
    k.rb(-0.5, 0.5, 0.5 - EMB, 0.52, WATER + 0.05, WATER + 0.55, 'stain', ch=0.004, seg=1, ink=False)
    k.rb(-0.42, 0.42, 0.5, 0.64, WATER + 0.7, -0.3, 'woodD', ch=0.02, seg=1)
    k.cylr(-0.5, 0.6, -1.0, 0.16, 1.0, 'rubber', seg=8, rot=(0, 90, 0), caps=False)
    k.cylr(0.0, -0.2, 0.42 - EMB, 0.035, 0.85, 'iron', seg=6)
    k.lathe([(0.0, 0.0), (0.05, 0.0), (0.04, 0.03), (0.0, 0.05)], 'iron', seg=6, x=0.0, y=-0.2, z=1.27, ink=False)
    k.tube([(-0.5, -0.2, 0.95), (-0.25, -0.2, 1.06), (0.0, -0.2, 1.18), (0.25, -0.2, 1.06), (0.5, -0.2, 0.95)], 0.014, 'iron', seg=4, ink=False)
    if extra:
        extra(k, rnd)
    k.finish(name, ao=ao)


def _bollard(k, rnd):
    """a cast mooring bollard on the coping with a mooring line belayed round it and led out over the edge"""
    k.rb(-0.06, 0.38, -0.12, 0.28, 0.42 - EMB, 0.46, 'iron', ch=0.01)
    X.bollard(k, 0.15, 0.05, 'iron', 'paintK', h=0.62, r=0.14, z=0.455, seg=10)
    X.ring(k, 0.15, 0.05, 0.95, 0.17, 0.03, 'rope', seg=10, tseg=4, ink=True)
    k.rope((0.25, 0.15, 0.94), (0.35, 0.62, 0.4), 0.02, 0.03, 'rope', n=4, seg=5)
    k.rope((0.35, 0.62, 0.4), (0.4, 0.75, -1.6), 0.02, 0.03, 'rope', n=3, seg=5)


def _ladder(k, rnd):
    """a steel ladder down the quay face to the water, its grab hoops over the coping"""
    for x in (-0.22, 0.22):
        k.tube([(x, 0.5, WATER - 0.4), (x, 0.56, 0.0), (x, 0.4, 0.62), (x, 0.2, 0.62), (x, 0.1, 0.42)], 0.02, 'steelD', seg=6)
    for i in range(7):
        z = WATER + 0.1 + i * 0.32
        k.tube([(-0.22, 0.57, z), (0.22, 0.57, z)], 0.014, 'steel', seg=4, ink=False)


def quays(k, ao):
    quay(k, 'Wall_Quay', ao, 3)
    quay(k, 'Wall_Quay_Bollard', ao, 7, _bollard)
    quay(k, 'Wall_Quay_Ladder', ao, 11, _ladder)


# ================================================================ the yard's sheds
def shed(k, name, ao, seed, extra=None, win=False, opening=None):
    """1 m of shed front: a concrete plinth, ribbed cladding (trapezoidal ribs every 0.25 m), a blue band, the eaves
    gutter and the roof edge; the window module opens the cladding round a recessed window (reveals, pane, frame,
    sill), so the band of windows has depth"""
    k.begin()
    rnd = random.Random(seed)
    if opening:     # a door opening from the ground to `opening` m: the cladding and its ribs over it only
        k.rb(-0.5, 0.5, -0.4, 0.5, opening, SHED, 'shed', ch=0.01, seg=1)
        k.rb(-0.5, 0.5, -0.3, 0.5, 0.0, opening, 'shedD', ch=0.0, seg=1, ink=False)
        spans = ((opening + 0.04, SHED - 0.4),)
    elif win:
        k.rb(-0.5, 0.5, -0.5, 0.5, 0.0, 0.8, 'conc', ch=0.03, seg=1)
        k.rb(-0.5, 0.5, -0.4, 0.5, 0.8, 5.55, 'shed', ch=0.01, seg=1)
        k.rb(-0.5, 0.5, -0.4, 0.5, 7.25, SHED, 'shed', ch=0.01, seg=1)
        for (a, b) in ((-0.5, -0.42), (0.42, 0.5)):
            k.rb(a, b, -0.4, 0.5, 5.55, 7.25, 'shed', ch=0.006, seg=1, ink=False)
        k.rb(-0.418, 0.418, -0.1, 0.5, 5.56, 7.24, 'shedD', ch=0.006, seg=1, ink=False)
        X.window(k, -0.42, 0.42, 5.6, 7.2, -0.4, 'steelD', 'glassD', 'galv', depth=0.14, mull=1)
        spans = ((0.84, 5.4), (7.4, SHED - 0.4))
    else:
        k.rb(-0.5, 0.5, -0.5, 0.5, 0.0, 0.8, 'conc', ch=0.03, seg=1)
        k.rb(-0.5, 0.5, -0.4, 0.5, 0.8, SHED, 'shed', ch=0.01, seg=1)
        spans = ((0.84, SHED - 0.4),)
    for i in range(4):
        xx = -0.375 + i * 0.25
        for (za, zb) in spans:
            k.prism([(-0.4 + EMB, za), (-0.44, za), (-0.44, zb), (-0.4 + EMB, zb)], xx - 0.05, xx + 0.05, 'shedD', ink=False)
    if not opening:
        k.rb(-0.497, 0.497, -0.45, -0.39, 3.4, 3.9, 'shedB', ch=0.006, seg=1, ink=False)
    # the gutter's lip and the roof's foot slope a little across the module: where two runs meet at a corner they
    # cross, never lying in one plane
    k.prism([(-0.62, SHED - 0.05), (-0.5, SHED - 0.25), (-0.405, SHED - 0.25), (-0.405, SHED + 0.06), (-0.62, SHED + 0.04)], -0.5, 0.5, 'galv')
    k.prism([(-0.36, SHED + 0.056), (-0.1, SHED + 0.32), (0.15, SHED + 0.6), (0.4, SHED + 0.88), (0.5, SHED + 0.95), (0.5, SHED + 1.0), (0.4, SHED + 0.93),
             (0.15, SHED + 0.65), (-0.1, SHED + 0.37), (-0.37, SHED + 0.1), (-0.39, SHED + 0.08), (-0.38, SHED + 0.05)], -0.5, 0.5, 'roofS')
    if extra:
        extra(k, rnd)
    k.finish(name, ao=ao)


def _door(k, rnd):
    """a steel personnel door in its frame with a canopy, a step and a lit sign (glass only: dark in the day)"""
    N.frame_bars(k, -0.4, 0.4, 0.88, 2.9, -0.44, 0.06, 0.05, 'steelD')
    k.rb(-0.4, 0.4, -0.45, -0.41, 0.88, 2.9, 'shedB', ch=0.01)
    for z in (1.2, 1.9, 2.5):
        k.rb(-0.34, 0.34, -0.46, -0.445, z, z + 0.04, 'steelD', ch=0.003, seg=1, ink=False)
    k.tube([(0.28, -0.45, 1.85), (0.28, -0.5, 1.85), (0.16, -0.5, 1.85)], 0.014, 'galv', seg=5, ink=False)
    k.rb(-0.55, 0.55, -1.0, -0.4, 0.0, 0.18, 'concD', ch=0.02)
    k.prism([(-0.4, 3.15), (-1.0, 3.05), (-1.0, 3.12), (-0.4, 3.25)], -0.58, 0.58, 'galv')
    for x in (-0.5, 0.5):
        k.tube([(x, -0.42, 3.0), (x, -0.95, 3.08)], 0.015, 'steelD', seg=5, ink=False)
    X.poster(k, -0.3, 0.3, 3.5, 3.85, -0.47, 'steelD', 'paintG', [
        {'pts': [(0.08, 0.2), (0.3, 0.2), (0.3, 0.75), (0.08, 0.75)], 'c': 'white'},
        {'pts': [(0.42, 0.25), (0.62, 0.48), (0.42, 0.72)], 'c': 'white'},
        {'pts': X.circ(0.78, 0.66, 0.08, n=10), 'c': 'white'},
        {'pts': [(0.7, 0.2), (0.86, 0.2), (0.84, 0.55), (0.72, 0.55)], 'c': 'white'},
    ], d=0.02, t=0.03)


def _louvre(k, rnd):
    """a louvred vent panel with its extractor hood and a downpipe"""
    N.frame_bars(k, -0.38, 0.38, 1.4, 2.6, -0.42, 0.05, 0.05, 'steelD')
    for i in range(7):
        z = 1.45 + i * 0.16
        k.rbr(0.0, -0.45, z + 0.06, 0.74, 0.03, 0.14, 'galv', rot=(35, 0, 0), ch=0.004, ink=False)
    k.tube([(0.42, -0.5, SHED - 0.25), (0.42, -0.52, 1.0), (0.42, -0.62, 0.84)], 0.05, 'galv', seg=8)
    for z in (2.5, 5.0, 7.5):
        k.rb(0.36, 0.48, -0.56, -0.4, z, z + 0.06, 'steelD', ch=0.006, ink=False)


def _sign(k, rnd):
    """the yard's painted sign board on the cladding: a ship's bow drawn over waves, the yard's name"""
    k.rb(-0.48, 0.48, -0.46, -0.42, 4.2, 5.3, 'craneW', ch=0.01)
    yf = -0.463
    X.drawing(k, [
        {'pts': [(-0.4, 4.62), (0.4, 4.62), (0.4, 4.72), (-0.4, 4.72)], 'c': 'paintB', 'ink': False},
        {'pts': [(-0.3, 4.66), (0.22, 4.66), (0.34, 4.95), (-0.26, 4.95)], 'c': 'hullN', 'hi': 'paintB', 'sh': 'hullND'},
        {'pts': [(-0.28, 4.66), (0.2, 4.66), (0.25, 4.76), (-0.27, 4.76)], 'c': 'hullR'},
        {'pts': [(-0.18, 4.95), (0.08, 4.95), (0.08, 5.12), (-0.18, 5.12)], 'c': 'white', 'sh': 'galv'},
        {'pts': [(-0.06, 5.12), (0.0, 5.12), (0.0, 5.2), (-0.06, 5.2)], 'c': 'craneR', 'ink': False},
        {'polys': [[(x, 4.58), (x + 0.09, 4.58), (x + 0.07, 4.62), (x + 0.02, 4.62)] for x in (-0.38, -0.16, 0.06, 0.28)], 'c': 'white', 'ink': False},
    ], yf)
    k.text('HARBOUR YARD', 0.08, 0.0, yf - 0.03, 4.27, 'paintK', face='y-', font='display', maxw=0.84)


def sheds(k, ao):
    shed(k, 'Wall_Shed', ao, 3)
    shed(k, 'Wall_Shed_Win', ao, 5, win=True)
    shed(k, 'Wall_Shed_Door', ao, 7, _door)
    shed(k, 'Wall_Shed_Louvre', ao, 11, _louvre)
    shed(k, 'Wall_Shed_Sign', ao, 13, _sign)


# ================================================================ the floating dock: wing walls and ends
def wing(k, name, ao, seed, extra=None):
    """1 m of wing wall (11 m): plating in strakes with weld seams, a stiffener flange down the middle, a catwalk on
    brackets at 6 m with its rail, the top deck edge with its rail and the crane rail, the dock's paint (navy over
    a red boot-topping band)"""
    k.begin()
    rnd = random.Random(seed)
    k.rb(-0.5, 0.5, -0.4, 0.5, 0.0, WING, 'hullND', ch=0.01, seg=1)
    k.rb(-0.5, 0.5, -0.4, 0.5, WATER - 0.5, 0.0, 'hullND', ch=0.0, ink=False)
    k.rb(-0.497, 0.497, 0.5 - EMB, 0.52, WATER - 0.2, WATER + 0.7, 'hullR', ch=0.0, ink=False)
    k.rb(-0.497, 0.497, -0.42, -0.38, 0.02, 0.9, 'hullR', ch=0.0, ink=False)
    for z in (2.2, 4.4, 8.6):
        k.rb(-0.497, 0.497, -0.42, -0.395, z - 0.012, z + 0.012, 'weld', ch=0.0, ink=False)
    k.rb(-0.04, 0.04, -0.52, -0.39, 0.9, WING - 0.2, 'hullN', ch=0.01, seg=1, ink=False)
    k.rb(-0.1, 0.1, -0.56, -0.5, 0.9, WING - 0.2, 'hullN', ch=0.01, seg=1, ink=False)
    # the catwalk
    k.rb(-0.5, 0.5, -1.1, -0.4, 5.9, 6.0, 'deck', ch=0.008, ink=False)
    k.rbr(0.0, -0.75, 5.7, 0.06, 0.7, 0.06, 'steelD', rot=(-30, 0, 0), ch=0.008, ink=False)
    k.cylr(0.0, -1.05, 6.0 - 2 * EMB, 0.026, 1.05, 'paintY', seg=6)
    k.tube([(-0.5, -1.05, 7.0), (0.5, -1.05, 7.0)], 0.024, 'paintY', seg=6)
    # the top edge
    k.rb(-0.497, 0.497, -0.55, 0.47, WING - 0.2, WING + 0.012, 'deck', ch=0.01, seg=1)
    k.cylr(0.0, -0.45, WING, 0.026, 1.05, 'paintY', seg=6)
    k.tube([(-0.5, -0.45, WING + 1.0), (0.5, -0.45, WING + 1.0)], 0.024, 'paintY', seg=6)
    k.rb(-0.5, 0.5, 0.0, 0.14, WING, WING + 0.2, 'steel', ch=0.01, ink=False)
    if extra:
        extra(k, rnd)
    k.finish(name, ao=ao)


def _wladder(k, rnd):
    """a caged ladder from the deck up to the catwalk"""
    for x in (-0.22, 0.22):
        k.tube([(x, -0.62, 0.0), (x, -0.62, 6.0), (x, -0.5, 6.9)], 0.02, 'paintY', seg=6)
    for i in range(17):
        k.tube([(-0.22, -0.62, 0.3 + i * 0.33), (0.22, -0.62, 0.3 + i * 0.33)], 0.012, 'steel', seg=4, ink=False)
    for i in range(5):
        z = 2.2 + i * 0.9
        k.tube([(-0.26, -0.45, z)] + [(math.cos(a) * 0.3, -0.75 + math.sin(a) * 0.32, z) for a in (math.pi, math.pi * 1.25, math.pi * 1.5, math.pi * 1.75, 0.0)] +
               [(0.26, -0.45, z)], 0.012, 'paintY', seg=4, ink=False)


def _tyres(k, rnd):
    """old tyres hung as fenders on chains, a draught mark painted on the plating"""
    for (x, z) in ((-0.2, 2.6), (0.22, 1.5)):
        X.ring(k, x, -0.52, z, 0.28, 0.11, 'rubber', seg=10, tseg=5, rot=(90, 0, 0), ink=True)
        k.tube([(x, -0.45, 4.2), (x, -0.5, z + 0.36)], 0.012, 'iron', seg=4, ink=False)
    for i in range(3):
        k.text(str(4 + i), 0.18, 0.3, -0.425, 3.3 + i * 1.0, 'white', face='y-', font='display')


def dockend(k, name, ao, seed, extra=None):
    """1 m of the pontoon deck's open end: the deck edge plate, a bulwark with its freeing port, a rail on top, the
    pontoon's side dropping to the water with its draught marks"""
    k.begin()
    rnd = random.Random(seed)
    k.rb(-0.5, 0.5, -0.5, -0.38, 0.0, 0.95, 'hullN', ch=0.01)
    k.rb(-0.5, 0.5, -0.56, -0.36, 0.95, 1.05, 'deck', ch=0.01)
    k.rb(-0.05, 0.05, -0.38, -0.08, 0.0, 0.9, 'hullN', ch=0.008, ink=False)
    k.rb(-0.5, 0.5, -0.38, 0.5, WATER - 0.4, 0.0, 'hullND', ch=0.0, ink=False)
    k.rb(-0.497, 0.497, 0.5 - EMB, 0.52, WATER - 0.1, WATER + 0.7, 'hullR', ch=0.0, ink=False)
    k.cylr(0.0, -0.47, 1.05, 0.024, 0.15, 'paintY', seg=6, ink=False)
    k.tube([(-0.5, -0.47, 1.2), (0.5, -0.47, 1.2)], 0.024, 'paintY', seg=8)
    if extra:
        extra(k, rnd)
    k.finish(name, ao=ao)


def _bitts(k, rnd):
    """a pair of mooring bitts on the deck edge with a line made fast in figure eights"""
    for x in (-0.22, 0.22):
        k.lathe([(0.0, 0.0), (0.12, 0.0), (0.1, 0.05), (0.09, 0.45), (0.12, 0.5), (0.12, 0.55), (0.0, 0.56)], 'iron', seg=12, x=x, y=-0.75)
    k.rb(-0.4, 0.4, -0.92, -0.58, 0.0, 0.06, 'iron', ch=0.012)
    for i in range(3):
        z = 0.2 + i * 0.09
        k.tube([(-0.32, -0.75, z), (0.0, -0.66, z + 0.04), (0.32, -0.75, z + 0.08), (0.0, -0.84, z + 0.06), (-0.32, -0.75, z + 0.09)], 0.025, 'rope', seg=6,
               ink=i == 0)
    k.rope((0.3, -0.7, 0.5), (0.3, -0.45, 1.0), -0.05, 0.025, 'rope', n=4, seg=6)


def walls(k, ao):
    quays(k, ao)
    sheds(k, ao)
    wing(k, 'Wall_Wing', ao, 3)
    wing(k, 'Wall_Wing_Ladder', ao, 7, _wladder)
    wing(k, 'Wall_Wing_Tyres', ao, 11, _tyres)
    dockend(k, 'Wall_DockEnd', ao, 3)
    dockend(k, 'Wall_DockEnd_Bitts', ao, 5, _bitts)
    corners(k, ao)


def corners(k, ao):
    """Corner_Quay (a big bollard on a coping block), Corner_Shed (a cladding pilaster to the roof), Corner_Wing (the
    wing wall's end: a round stair tower with its winch house)"""
    k.begin()
    k.rb(-0.62, 0.62, -0.62, 0.62, 0.0, 0.45, 'coping', ch=0.05)
    k.rb(-0.6, 0.6, -0.6, 0.6, WATER - 0.64, -0.01, 'conc', ch=0.02, seg=1)   # its foot and top clear of the quay walls' (they meet under it)
    X.bollard(k, 0.0, 0.0, 'iron', 'paintK', h=0.75, r=0.18)
    k.rb(-0.62, 0.62, -0.62, 0.62, 0.45 - EMB, 0.47, 'iron', ch=0.01, ink=False)
    k.col(-0.62, 0.62, -0.62, 0.62, 0.0, 1.2)
    k.finish('Corner_Quay', ao=ao)
    k.begin()
    # the pilaster's plinth and bands stand 2 cm proud of the walls' own at both edges (never in their planes)
    k.rb(-0.6, 0.6, -0.6, 0.6, 0.0, 0.82, 'conc', ch=0.03)
    k.rb(-0.55, 0.55, -0.55, 0.55, 0.82, SHED + 0.2, 'shedD', ch=0.04)
    for z in (3.4, SHED - 0.3):
        k.rb(-0.6, 0.6, -0.6, 0.6, z - 0.02, z + 0.27, 'shedB' if z < 5 else 'galv', ch=0.02)
    k.lathe([(0.0, SHED + 0.2), (0.6, SHED + 0.2), (0.0, SHED + 1.0)], 'roofS', seg=4, a0=math.pi / 4)
    k.col(-0.6, 0.6, -0.6, 0.6, 0.0, 4.5)
    k.finish('Corner_Shed', ao=ao)
    k.begin()
    k.lathe([(0.0, 0.0), (0.8, 0.0), (0.8, WING + 0.2), (0.85, WING + 0.3), (0.85, WING + 0.4), (0.0, WING + 0.4)],
            lambda i: 'hullN' if i < 2 else 'deck', seg=16)
    k.rb(-0.85, 0.85, -0.85, 0.85, 0.0, 0.93, 'hullR', ch=0.03)
    k.rb(-0.5, 0.5, -0.4, 0.4, WING + 0.4, WING + 2.6, 'craneW', ch=0.05)
    k.prism([(-0.5, WING + 2.6), (0.5, WING + 2.6), (0.0, WING + 3.1)], -0.55, 0.55, 'craneR')
    X.window_proud(k, -0.3, 0.3, WING + 1.3, WING + 2.2, -0.4, 'steelD', 'glassD', 'galv')
    for i in range(6):
        a = i / 6 * 2 * math.pi
        k.cylr(math.cos(a) * 0.82, math.sin(a) * 0.82, 0.9, 0.04, WING - 1.0, 'hullND', seg=6, ink=False)
    k.col(-0.85, 0.85, -0.85, 0.85, 0.0, 4.5)
    k.finish('Corner_Wing', ao=ao)


# ================================================================ the gate: the gangway access tower
def gate(k, ao):
    """GateFrame (half width 2.5): a steel access tower either side of the 3 m opening (four legs braced, a stair
    flight drawn in each), a box girder over the opening carrying the gangway's sign, a lamp cage either side, a
    lookout cabin on top; tall enough to close the shed line"""
    k.begin()
    OW = 1.5
    for s in (-1, 1):
        x0, x1 = sorted((s * OW, s * 2.5))
        for (x, y) in ((x0 + 0.08, -0.62), (x1 - 0.08, -0.62), (x0 + 0.08, 0.62), (x1 - 0.08, 0.62)):
            X.ibeam(k, 0.0, SHED + 0.6, x, y, 0.14, 0.14, 'craneY', axis='z')
        for z0 in (0.2, 3.2, 6.2):
            for y in (-0.62, 0.62):
                k.tube([(x0 + 0.1, y, z0), (x1 - 0.1, y, z0 + 2.8)], 0.035, 'craneY', seg=6, ink=False)
                k.tube([(x0 + 0.1, y, z0 + 2.8), (x1 - 0.1, y, z0)], 0.035, 'craneY', seg=6, ink=False)
            k.rb(x0, x1, -0.68, 0.68, z0 + 2.8, z0 + 2.9, 'deck', ch=0.01)
        k.rb(x0 - 0.05, x1 + 0.05, -0.75, 0.75, 0.0, 0.2, 'conc', ch=0.03)
        for y in (-0.68, 0.68):
            k.rb(x0 + 0.06, x1 - 0.06, *sorted((y, y + (0.04 if y > 0 else -0.04))), 0.2, 2.6, 'shedD', ch=0.006)
    k.rb(-2.5, 2.5, -0.7, 0.7, 3.4, 4.2, 'craneW', ch=0.04)
    for face in (-1, 1):
        X.hazard(k, -2.4, 2.4, 3.45, 3.62, face * 0.7, 'paintY', 'paintK', face=face)
        k.text('GANGWAY  DOCK 3', 0.34, 0.0, face * 0.72, 3.68, 'paintK', face='y-' if face < 0 else 'y+', font='display', maxw=4.2)
        for s in (-1, 1):
            N.lamp_fixture(k, s * 2.0, face * 0.85, 4.3, 'iron', 'glass', kind='cage', s=1.2)
    k.rb(-2.6, 2.6, -1.0, 1.0, SHED + 0.6, SHED + 0.75, 'deck', ch=0.02)
    k.rb(-1.4, 1.4, -0.9, 0.9, SHED + 0.75, SHED + 3.0, 'craneW', ch=0.04)
    for face in (-1, 1):
        X.window_proud(k, -1.1, 1.1, SHED + 1.6, SHED + 2.6, face * 0.9, 'steelD', 'glassD', 'galv', mull=2, face=face)
    k.prism([(-1.0, SHED + 3.0), (1.0, SHED + 3.0), (1.0, SHED + 3.15), (-1.0, SHED + 3.2)], -1.55, 1.55, 'roofS')
    X.railing(k, [(-2.55, -0.95), (2.55, -0.95), (2.55, 0.95), (-2.55, 0.95), (-2.55, -0.95)], 1.0, 'craneY', 'craneY', every=1.3, z0=SHED + 0.75,
              foot=False)
    k.col(-2.5, -OW, -0.75, 0.75, 0.0, SHED + 3.2)
    k.col(OW, 2.5, -0.75, 0.75, 0.0, SHED + 3.2)
    k.col(-OW, OW, -0.7, 0.7, 3.4, SHED + 3.2)
    k.finish('GateFrame', ao=ao)
    # the shutter: a sliding mesh gate in its frame
    k.begin()
    k.rb(-1.49, 1.49, -0.04, 0.04, 0.0, 0.08, 'craneY', ch=0.01)
    k.rb(-1.49, 1.49, -0.04, 0.04, 2.97, 3.05, 'craneY', ch=0.01)
    for x in (-1.46, 1.46, 0.0):
        k.rb(x - 0.04, x + 0.04, -0.046, 0.046, 0.0, 3.04, 'craneY', ch=0.01)
    k.rb(-1.42, 1.42, -0.012, 0.012, 0.08, 2.97, 'galv', ch=0.002, seg=1, ink=False)
    for i in range(14):
        x = -1.4 + i * 0.215
        k.rb(x - 0.008, x + 0.008, -0.02, 0.02, 0.09, 2.96, 'steelD', ch=0.002, seg=1, ink=False)
    for face in (-1, 1):
        k.rb(-0.6, 0.6, *sorted((face * 0.04, face * 0.05)), 1.3, 1.7, 'white', ch=0.003, seg=1, ink=False)
        k.text('NO ENTRY', 0.18, 0.0, face * 0.055, 1.38, 'craneR', face='y-' if face < 0 else 'y+', font='display', maxw=1.1)
    obj = k.finish('GateShutter', ao=False)
    from kit_base import shutter_hull
    shutter_hull(k.pal, obj)
    k.tris[k.prefix + 'GateShutter'] = sum(len(p.vertices) - 2 for p in obj.data.polygons)


# ================================================================ the gangway (the path between the zones)
def trail_wall(k, name, ao, seed, extra=None):
    """1 m of gangway side (along Blender Y, the walkway toward +X): the girder under the walkway's edge (a lattice
    to the pontoon below), toe board, posts and rails; the water open beyond"""
    k.begin()
    rnd = random.Random(seed)
    k.push(0, 0, 90)
    k.rb(-0.497, 0.497, -0.52, -0.2, -1.1, -0.004, 'paintK', ch=0.01, seg=1)
    k.tube([(-0.47, -0.35, -0.92), (0.0, -0.35, -0.18), (0.47, -0.35, -0.92)], 0.025, 'craneY', seg=5, ink=False)
    k.rb(-0.497, 0.497, -0.5, -0.38, 0.0, 0.15, 'craneY', ch=0.008)
    k.cylr(0.0, -0.44, 0.0, 0.028, 1.1, 'craneY', seg=6)
    k.tube([(-0.5, -0.44, 1.1), (0.5, -0.44, 1.1)], 0.026, 'craneY', seg=8)
    k.tube([(-0.5, -0.44, 0.6), (0.5, -0.44, 0.6)], 0.018, 'craneY', seg=6, ink=False)
    if extra:
        extra(k, rnd)
    k.pop()
    k.finish(name, ao=ao)


def _tlamp(k, rnd):
    k.cylr(0.0, -0.44, 1.1, 0.025, 1.4, 'galv', seg=6)
    k.tube([(0.0, -0.44, 2.5), (0.0, -0.2, 2.6)], 0.02, 'galv', seg=5, ink=False)
    N.lamp_fixture(k, 0.0, -0.2, 2.35, 'iron', 'glass', kind='cage', s=1.0)


def _tbuoy(k, rnd):
    X.ring(k, 0.0, -0.5, 0.75, 0.24, 0.06, 'craneR', seg=14, tseg=6, rot=(90, 0, 0), ink=True)
    for i in range(4):
        a = i / 4 * 2 * math.pi + 0.4
        k.rb(math.cos(a) * 0.24 - 0.03, math.cos(a) * 0.24 + 0.03, -0.58, -0.44, 0.75 + math.sin(a) * 0.24 - 0.05, 0.75 + math.sin(a) * 0.24 + 0.05, 'white',
             ch=0.01, ink=False)
    k.rope((-0.2, -0.47, 1.05), (0.2, -0.47, 1.05), 0.08, 0.008, 'rope', n=5, seg=4)


def trail(k, ao):
    trail_wall(k, 'TrailWall', ao, 3)
    trail_wall(k, 'TrailWall_Lamp', ao, 7, _tlamp)
    trail_wall(k, 'TrailWall_Buoy', ao, 11, _tbuoy)


def hatch(k, ao):
    """the exit: a deck hatch: a raised coaming, the cover with its stiffeners, quick-acting dogs and a hand wheel"""
    k.begin()
    k.rb(-1.3, 1.3, -1.0, 1.0, 0.0, 0.35, 'hullN', ch=0.04)
    k.rb(-1.15, 1.15, -0.85, 0.85, 0.35, 0.45, 'deck', ch=0.02)
    for x in (-0.6, 0.0, 0.6):
        k.rb(x - 0.04, x + 0.04, -0.8, 0.8, 0.45, 0.5, 'steelD', ch=0.006, ink=False)
    for (x, y) in ((-1.2, -0.5), (-1.2, 0.5), (1.2, -0.5), (1.2, 0.5), (0.0, -0.95), (0.0, 0.95)):
        k.rb(x - 0.06, x + 0.06, y - 0.06, y + 0.06, 0.3, 0.5, 'iron', ch=0.01, ink=False)
    X.valve_wheel(k, 0.3, 0.3, 0.56, 0.18, 'craneR', hub='iron', face='up')
    k.text('ESCAPE', 0.16, -0.4, -0.86, 0.457, 'white', face='up', font='display')
    k.finish('Hatch', ao=ao)


def stand(k, ao):
    """the stand: a welder's bench: a steel top on angle legs, a vice, a grinder, a box of rods"""
    k.begin()
    k.rb(-0.6, 0.6, -0.35, 0.35, 0.86, 0.92, 'steelD', ch=0.01)
    for x in (-0.55, 0.55):
        for y in (-0.3, 0.3):
            k.rb(x - 0.025, x + 0.025, y - 0.025, y + 0.025, 0.0, 0.86, 'paintB', ch=0.006)
    k.rb(-0.56, 0.56, -0.3, 0.3, 0.2, 0.24, 'paintB', ch=0.006)
    k.rb(0.3, 0.5, -0.12, 0.12, 0.92, 1.05, 'paintB', ch=0.01)
    k.rb(0.3, 0.5, -0.2, -0.12, 1.0, 1.08, 'iron', ch=0.008)
    k.tube([(0.4, -0.2, 1.04), (0.4, -0.36, 1.04)], 0.012, 'galv', seg=5, ink=False)
    k.rb(-0.5, -0.2, -0.2, 0.0, 0.92, 1.0, 'craneR', ch=0.01)
    k.cylr(-0.35, 0.18, 0.92, 0.06, 0.12, 'craneK', seg=10, ch=0.01)
    k.col(-0.6, 0.6, -0.35, 0.35, 0.0, 1.0)
    k.finish('Stand', ao=ao)


# ================================================================ the backdrop
def sea_tile(k):
    """a 120 m square of harbour water, its swell drawn as long dark bands and foam flecks (placed in a grid)"""
    k.begin()
    rnd = random.Random(3)
    st = []
    for i in range(7):
        x = -60 + 120 * i / 6
        prof = [(-59.7, -0.4)]
        for j in range(9):
            y = -60 + 120 * j / 8
            prof.append((y, 0.0 if j in (0, 8) or i in (0, 6) else 0.08 * math.sin(i * 1.9 + j * 2.1)))
        prof.append((59.7, -0.4))
        st.append((x, prof))
    # the edges level so the tiles meet edge to edge; the skirts under them lean in (never in the next tile's plane)
    N.loft_x(k, st, lambda i, j: 'sea', ink=False, caps=True)
    bands = []
    for i in range(14):
        y = -55 + i * 8 + rnd.uniform(-2, 2)
        x = rnd.uniform(-50, 30)
        L = rnd.uniform(8, 22)
        bands.append([(x, y, 0.11), (x + L, y + 0.4, 0.11), (x + L, y + 1.0, 0.11), (x, y + 0.8, 0.11)])
    k.polys(bands, 'seaD', (0, 0, 1))
    flecks = []
    for i in range(10):
        x, y = rnd.uniform(-55, 55), rnd.uniform(-55, 55)
        flecks.append([(x, y, 0.13), (x + 2.4, y + 0.1, 0.13), (x + 2.2, y + 0.35, 0.13), (x - 0.1, y + 0.25, 0.13)])
    k.polys(flecks, 'foam', (0, 0, 1))
    k.finish('Backdrop_Sea')


def quay_run(k):
    """20 m of quay face for the coast past the zones (seen from the gangway and the dock): coping, face, fenders"""
    k.begin()
    k.rb(-10, 10, -0.5, 0.5, -0.02, 0.4, 'coping', ch=0.04, seg=1)
    k.rb(-10, 10, 0.0, 0.5, WATER - 0.6, -0.02, 'conc', ch=0.02, seg=1)
    for i in range(5):
        x = -8 + i * 4
        k.rb(x - 0.4, x + 0.4, 0.5, 0.66, WATER + 0.7, -0.3, 'woodD', ch=0.02, seg=1)
        if i % 2 == 0:
            X.bollard(k, x + 2, -0.1, 'iron', 'paintK', h=0.6, r=0.13, z=0.4, seg=8)
    k.finish('Backdrop_Quay')


def tug(k):
    """a harbour tug moored off the quay: the hull with its fender belt, the wheelhouse, the funnel, the towing bitts"""
    k.begin()
    st = []
    for i, (x, w, top) in enumerate(((-7, 2.4, 2.4), (-5, 3.2, 2.2), (0, 3.6, 2.1), (4, 3.3, 2.3), (6.5, 2.2, 2.7), (7.6, 0.6, 2.9))):
        st.append((x, [(-w * 0.6, -1.2), (w * 0.6, -1.2), (w, 0.6), (w * 1.02, top), (-w * 1.02, top), (-w, 0.6)]))
    N.loft_x(k, st, lambda i, j: 'hullR' if j in (0, 5) else ('craneW' if j == 3 else 'hullN'))
    k.rb(-3.0, 1.5, -1.7, 1.7, 2.2, 4.4, 'craneW', ch=0.06)
    k.rb(-2.4, 1.0, -1.4, 1.4, 4.4, 6.2, 'craneW', ch=0.06)
    for face in (-1, 1):
        X.window_proud(k, -2.2, 0.8, 4.9, 5.8, face * 1.4, 'craneK', 'glassD', mull=3, face=face)
    k.rb(-2.6, 1.2, -1.6, 1.6, 6.2, 6.35, 'craneK', ch=0.03)
    k.lathe([(0.0, 0.0), (0.45, 0.0), (0.42, 1.8), (0.48, 1.9), (0.48, 2.3), (0.0, 2.3)], lambda i: 'craneK' if i >= 3 else 'craneR', seg=10, x=-3.4, z=4.4)
    for y in (-0.6, 0.6):
        k.lathe([(0.0, 0.0), (0.18, 0.0), (0.16, 0.5), (0.2, 0.56), (0.0, 0.6)], 'iron', seg=10, x=-6.0, y=y, z=2.2)
    k.tube([(-7.2, -2.0, 2.0), (7.6, -1.3, 2.4)], 0.18, 'rubber', seg=8)
    k.tube([(-7.2, 2.0, 2.0), (7.6, 1.3, 2.4)], 0.18, 'rubber', seg=8)
    k.finish('Backdrop_Tug')


def city(k, seed):
    """a 160 m slice of the city across the bay: towers and blocks in haze tones with their window grids, a low
    waterfront, a crane or two"""
    k.begin()
    rnd = random.Random(seed)
    k.rb(-80, 80, -6, 6, -0.5, 2.0, 'far1', ch=0.2, seg=1, ink=False)
    x = -78.0
    while x < 76:
        w = rnd.uniform(6, 14)
        h = rnd.uniform(10, 46) if rnd.random() < 0.7 else rnd.uniform(48, 72)
        y = rnd.uniform(-4, 4)
        c = 'far2' if rnd.random() < 0.5 else ('far1' if rnd.random() < 0.6 else 'far3')
        k.rb(x, x + w, y - w * 0.4, y + w * 0.4, 0.0, h, c, ch=0.3, seg=1, ink=False)
        rows = []
        for i in range(int(h / 4)):
            z = 3 + i * 4
            rows.append([(x + 0.8, y - w * 0.4 - 0.05, z), (x + w - 0.8, y - w * 0.4 - 0.05, z), (x + w - 0.8, y - w * 0.4 - 0.05, z + 1.2),
                         (x + 0.8, y - w * 0.4 - 0.05, z + 1.2)])
        if rows:
            k.polys(rows, 'farW' if h > 40 else 'far3', (0, -1, 0))
        if h > 50:
            k.prism([(y - w * 0.3, h), (y + w * 0.3, h), (y, h + 6)], x + w * 0.3, x + w * 0.7, c, ink=False)
        x += w + rnd.uniform(1, 5)
    return k


def hills(k):
    """a 240 m slice of the green hills behind the town and the yard"""
    k.begin()
    rnd = random.Random(9)
    st = []
    for i in range(14):
        x = -120 + 240 * i / 13
        h = 18 + 10 * math.sin(i * 0.8) + rnd.uniform(-3, 4)
        st.append((x, [(10.0, -0.5), (10.0, h * 0.3), (0.0, h), (-10.0, h * 0.6), (-10.0, -0.5)]))
    N.loft_x(k, st, lambda i, j: 'hill' if j in (1, 2) else 'far2', ink=False, caps=False, skip=(4,))
    return k


def yard_crane(k):
    """the yard's goliath gantry crane far behind the sheds: two legs, the box girder, the trolley"""
    k.begin()
    for x in (-30, 30):
        k.prism([(-6, 0.0), (-4.5, 0.0), (-4.2, 1.0), (4.2, 1.0), (4.5, 0.0), (6, 0.0), (4.0, 15.0), (2.4, 30.0), (1.2, 46.0), (-1.2, 46.0), (-2.4, 30.0),
                 (-4.0, 15.0)], x - 1.0, x + 1.0, 'craneW', ink=False)
    k.rb(-36, 36, -2.0, 2.0, 46.0, 52.0, 'craneW', ch=0.3, seg=1, ink=False)
    k.rb(-35.9, 35.9, -2.05, 2.05, 48.5, 49.5, 'craneR', ch=0.1, seg=1, ink=False)
    k.rb(-6, 2, -3.0, 3.0, 52.0, 56.0, 'craneR', ch=0.3, seg=1, ink=False)
    k.text('HARBOUR YARD', 3.0, 0.0, -2.1, 46.6, 'craneK', face='y-', font='display', maxw=40)
    k.finish('Backdrop_Goliath')


def build_backdrop(k):
    sea_tile(k)
    quay_run(k)
    tug(k)
    for i, seed in enumerate((21, 23)):
        city(k, seed).finish('Backdrop_City' + ('_B' if i else ''))
    hills(k).finish('Backdrop_Hills')
    yard_crane(k)


# ================================================================ the yard's floor
def floor_bay(k, ao, name='Floor_Bay', seed=91, label='BAY 3', corners=((-1, -1), (1, 1))):
    """Floor_Bay (6 x 6): a laydown bay on a newer slab of concrete (2 cm proud, its edges arrised): the yellow bay
    line, black and yellow hatching in two corners, the bay's number stencilled white, oil stains and a drain gully;
    walked over. Each paint its own layer, 3 mm over the last."""
    k.begin()
    rnd = random.Random(seed)
    S = 2.95
    k.rb(-S, S, -S, S, -0.01, 0.022, 'concL', ch=0.006, ink=False)
    Z = 0.026
    w, o = 0.12, 0.22
    k.polys([[(-S + o, -S + o, Z), (S - o, -S + o, Z), (S - o, -S + o + w, Z), (-S + o, -S + o + w, Z)],
             [(-S + o, S - o - w, Z), (S - o, S - o - w, Z), (S - o, S - o, Z), (-S + o, S - o, Z)],
             [(-S + o, -S + o + w, Z), (-S + o + w, -S + o + w, Z), (-S + o + w, S - o - w, Z), (-S + o, S - o - w, Z)],
             [(S - o - w, -S + o + w, Z), (S - o, -S + o + w, Z), (S - o, S - o - w, Z), (S - o - w, S - o - w, Z)]], 'paintY', (0, 0, 1))
    # the hatched corners: a black triangle with yellow bars across it
    a0 = -S + o + w + 0.06
    L = 1.3
    tri_k, bars = [], []
    for (sx, sy) in corners:
        cx, cy = sx * -a0, sy * -a0
        tri_k.append([(cx, cy, Z + 0.003), (cx - sx * L, cy, Z + 0.003), (cx, cy - sy * L, Z + 0.003)])
        for j in range(4):
            t0, t1 = 0.12 + j * 0.3, 0.27 + j * 0.3
            bars.append([(cx - sx * t0, cy, Z + 0.006), (cx - sx * t1, cy, Z + 0.006), (cx, cy - sy * t1, Z + 0.006), (cx, cy - sy * t0, Z + 0.006)])
    k.polys(tri_k, 'paintK', (0, 0, 1))
    k.polys(bars, 'paintY', (0, 0, 1))
    k.text(label, 0.5, 0.0, -1.6, Z + 0.009, 'craneW', face='up', font='display', valign='m')
    # oil stains (soft-edged blots) and a slot drain across the bay's mouth
    blots = []
    for j in range(3):
        x, y, r = rnd.uniform(-1.5, 1.5), rnd.uniform(-0.8, 1.6), rnd.uniform(0.22, 0.45)
        pts = []
        for i in range(10):
            a = i / 10 * 2 * math.pi
            rr = r * rnd.uniform(0.7, 1.15)
            pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr * 0.8, Z + 0.012))
        blots.append(pts)
    k.polys(blots, 'stain', (0, 0, 1))
    k.rb(-1.2, 1.2, 2.25, 2.45, 0.0, 0.041, 'iron', ch=0.006, ink=False)
    slots = [[(-1.15 + i * 0.12, 2.29, 0.0445), (-1.08 + i * 0.12, 2.29, 0.0445), (-1.08 + i * 0.12, 2.41, 0.0445), (-1.15 + i * 0.12, 2.41, 0.0445)]
             for i in range(19)]
    k.polys(slots, 'cable', (0, 0, 1))
    k.finish(name, ao=ao)


def floor_plates(k, ao):
    """Floor_Plates (4 x 4): steel road plates laid over a service trench: four chequer plates 3 cm thick (bevelled),
    their weld runs, lifting lugs, rust along the edges, a painted arrow; walked over"""
    k.begin()
    rnd = random.Random(93)
    S = 1.95
    for (x0, x1, y0, y1) in ((-S, -0.02, -S, -0.02), (0.02, S, -S, -0.02), (-S, -0.02, 0.02, S), (0.02, S, 0.02, S)):
        k.rb(x0, x1, y0, y1, -0.01, 0.03, 'steelD' if (x0 + y0) < 0 else 'steel', ch=0.008, ink=False)
        # the chequer: raised lozenges in rows, one shape a plate
        q = []
        for i in range(7):
            for j in range(7):
                cx = x0 + 0.16 + i * (x1 - x0 - 0.32) / 6
                cy = y0 + 0.16 + j * (y1 - y0 - 0.32) / 6
                a = 0.5 if (i + j) % 2 else -0.5
                dx, dy = math.cos(a) * 0.06, math.sin(a) * 0.06
                q.append([(cx - dx + dy * 0.2, cy - dy - dx * 0.2, 0.034), (cx + dx + dy * 0.2, cy + dy - dx * 0.2, 0.034), (cx + dx - dy * 0.2, cy + dy + dx * 0.2, 0.034),
                          (cx - dx - dy * 0.2, cy - dy + dx * 0.2, 0.034)])
        k.polys(q, 'galv', (0, 0, 1))
        # rust creeping in from the edges
        r = []
        for e in range(3):
            ex = rnd.uniform(x0 + 0.2, x1 - 0.5)
            r.append([(ex, y0 + 0.01, 0.037), (ex + 0.35, y0 + 0.01, 0.037), (ex + 0.25, y0 + 0.12, 0.037), (ex + 0.05, y0 + 0.09, 0.037)])
        k.polys(r, 'rust', (0, 0, 1))
        for (lx, ly) in ((x0 + 0.25, y1 - 0.25), (x1 - 0.25, y1 - 0.25)):
            k.tube([(lx - 0.06, ly, 0.03), (lx - 0.05, ly, 0.08), (lx + 0.05, ly, 0.08), (lx + 0.06, ly, 0.03)], 0.012, 'iron', seg=5, ink=False)
    k.polys([[(-0.25, -1.0, 0.04), (0.25, -1.0, 0.04), (0.25, 0.3, 0.04), (0.55, 0.3, 0.04), (0.0, 1.1, 0.04), (-0.55, 0.3, 0.04), (-0.25, 0.3, 0.04)]],
            'paintY', (0, 0, 1))
    k.finish('Floor_Plates', ao=ao)


def build(k, ao):
    walls(k, ao)
    gate(k, ao)
    trail(k, ao)
    hatch(k, ao)
    stand(k, ao)
    floor_bay(k, ao)
    floor_bay(k, ao, 'Floor_Bay_B', 97, 'BAY 7', ((1, -1), (-1, 1)))
    floor_plates(k, ao)
    build_backdrop(k)
