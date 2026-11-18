"""kit-icecream creamery composition pass: the pieces that make the creamery a working giant creamery.

  VatBig [3, 3]       a giant churning vat: a jacketed stainless drum on four legs with a coned foot and an outlet
                      valve, a flavour band and a sight glass (both repainted per copy: strawberry, mint, chocolate),
                      the gear motor and the paddle drive on the domed lid, a riser to the overhead pipe rack, a
                      cage ladder and a control box with two gauges
  PipeRack (run)      the overhead pipe rack at 4.6 m: three product lines (stainless, pink, mint) on hangers from
                      the ceiling, a flange every metre (floor-layer piece, no collision)
  ConeBake_A/B/C [3,1] the cone-baking line (sequence 'run'): batter hopper and the baking carousel of cone moulds; the
                      tunnel oven with its glowing window and the cones riding out; the cooling run with cones
                      stacking into a crate at the end
  MixStation [3, 2]   the flavour-mixing station: a stainless bench, three flavour hoppers on a gantry, a planetary
                      mixer, syrup bottles, a scale, the recipe board
  Pal_Tubs, Pal_ConeCrates   pallets of lidded tubs (three tiers) and of crates of cones
  floor (layer 0.01)  F_Wet / F_WetDrain [2, 2] mint epoxy wet floor round the vats (one with a drain), F_Spill /
                      F_SpillB melted ice-cream spills (repainted per copy), F_Trench a stainless trench drain (run),
                      F_Mat [2, 1] rubber standing mats at the stations
  walls               WK_Pipes (risers, a valve, a branch), WK_Gauge (a gauge board), WK_PosterA / B (illustrated
                      posters: a cone, a tub), WK_Cold (the cold-store door, a 3 m bay drawn by the centre module)
Everything follows ic_base's conventions: origin at the footprint centre, Blender -Y the front, small parts ink-free,
painted detail >= 3 mm proud."""
import math
import random

from mathutils import Vector

import ic_base as B
from ic_base import new, make, fq, uq, poly, disc, cb, text_front, fdisc
import upgrade_shapes_s1 as S1

H = B.H
RACK = 4.6           # overhead pipe rack centre height


def pen(m):
    return S1.Pen(m, noink=lambda i: m.hmode.__setitem__(i, 'none'))


def legs4(m, r, z1, c='steel'):
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        x, y = math.cos(a) * r, math.sin(a) * r
        m.cy((x, y, 0.0), 0.06, 0.06, z1, c, seg=6, caps=False, hull='none')
        m.cy((x, y, 0.0), 0.1, 0.1, 0.03, 'steelD', seg=6, hull='none')


def gauge(m, x, y, z, r=0.09, face=-1):
    """a round dial on a -Y face at y: steel bezel, white face, needle"""
    m.cy((x, y, z), r, r, 0.03, 'steel', seg=10, rot=(90, 0, 0), hull='none')
    fdisc(m, x, y - 0.033, z, r * 0.82, 'white', seg=10)
    fq(m, x - 0.006, x + 0.006, y - 0.036, z, z + r * 0.7, 'cherry')


# ---------------------------------------------------------------------------------------------- the vats
def build_vat(pal, ao):
    m = new(pal)
    P = pen(m)
    R, z0, z1 = 1.15, 0.75, 2.95
    legs4(m, 0.9, z0 + 0.1)
    m.cy((0, 0, z0 - 0.3), 0.22, R, 0.3, 'steel', seg=12, hull='none')          # coned foot
    m.cy((0, 0, z0), R, R, z1 - z0, 'chrome', seg=12)
    m.cy((0, 0, 1.55), R + 0.025, R + 0.025, 0.4, 'pinkD', seg=12, caps=False, hull='none')   # the flavour band (repainted)
    for z in (z0 + 0.12, z1 - 0.14):
        m.cy((0, 0, z), R + 0.018, R + 0.018, 0.05, 'steel', seg=12, caps=False, hull='none')
    m.cy((0, 0, z1), R, 0.42, 0.3, 'chrome', seg=12)                            # domed lid
    m.cy((0.55, -0.3, z1 + 0.15), 0.2, 0.2, 0.12, 'steel', seg=8)               # manway
    m.bx(0.42, 0.68, -0.33, -0.27, z1 + 0.27, z1 + 0.31, 'steelD', hull='none')
    # the drive: a gearbox and the motor lying on it, a guard over the shaft
    S1.cbox(P, (0.0, 0.0, z1 + 0.5), (0.5, 0.42, 0.42), 'white', ch=0.04)
    m.cy((0.25, 0.0, z1 + 0.55), 0.16, 0.16, 0.45, 'pinkD', seg=10, rot=(0, 90, 0))
    for k in range(4):
        m.cy((0.3 + k * 0.09, 0.0, z1 + 0.55), 0.172, 0.172, 0.025, 'steel', seg=10, rot=(0, 90, 0), hull='none', caps=False)
    m.cy((0, 0, z1 + 0.25), 0.1, 0.1, 0.06, 'steelD', seg=8, hull='none')
    # sight glass with the cream level, the gauge and the name plate on the front
    m.bx(-0.4, -0.26, -R - 0.06, -R + 0.1, 1.02, 2.5, 'steel', hull='none')
    fq(m, -0.37, -0.29, -R - 0.063, 1.08, 2.44, 'glassL')
    fq(m, -0.37, -0.29, -R - 0.066, 1.08, 1.8, 'strawb')                       # the level (repainted with the band)
    gauge(m, 0.32, -1.1, 2.35)
    # outlet: elbow from the foot to the front, the valve with its wheel
    S1.log(P, (0, 0, z0 - 0.3), (0, 0, 0.32), 0.07, 'steel', seg=8)
    S1.log(P, (0, 0.0, 0.32), (0, -R - 0.15, 0.32), 0.07, 'steel', seg=8)
    m.cy((0, -R - 0.2, 0.18), 0.1, 0.1, 0.28, 'steelD', seg=8)
    m.cy((0, -R - 0.2, 0.46), 0.15, 0.15, 0.03, 'cherry', seg=10, hull='none')
    # riser up to the overhead rack (it runs along the vat row over the vats' centres) with two flanges
    S1.log(P, (-0.6, 0.0, z1 + 0.1), (-0.6, 0.0, RACK - 0.05), 0.075, 'pinkD', seg=8)
    m.cy((-0.6, 0.0, z1 + 0.6), 0.11, 0.11, 0.04, 'steelD', seg=8, hull='none')
    m.cy((-0.6, 0.0, RACK - 0.2), 0.11, 0.11, 0.04, 'steelD', seg=8, hull='none')
    # cage ladder up the east side to the lid
    for sy in (-0.2, 0.2):
        m.bx(R + 0.02, R + 0.06, sy - 0.02, sy + 0.02, 0.0, z1 + 0.5, 'steel', hull='none')
    for k in range(7):
        z = 0.35 + k * 0.4
        m.bx(R + 0.025, R + 0.055, -0.18, 0.18, z, z + 0.03, 'steelD', hull='none')
    # the control box on the west leg with a stop button and a running light
    m.bx(-1.48, -1.2, -0.6, -0.35, 1.0, 1.4, 'white')
    fdisc(m, -1.34, -0.603, 1.28, 0.04, 'cherry', seg=8)
    fdisc(m, -1.34, -0.603, 1.12, 0.025, 'exitG', seg=6)
    m.bx(-1.36, -1.32, -0.5, -0.45, 0.0, 1.0, 'steelD', hull='none')
    m.bx(0.04, 0.46, -1.2, -1.1, 1.6, 1.86, 'white', hull='none')                 # the name plate on the band
    for k in range(3):                                                           # the plate's printed lines
        fq(m, 0.1, 0.4 - 0.08 * k, -1.203, 1.66 + k * 0.06, 1.69 + k * 0.06, 'pinkD')
    make('VatBig', m, ao, cols=[cb(-1.13, -0.5, 0.0, 1.13, 0.5, z1 + 0.3), cb(-0.5, -1.13, 0.0, 0.5, 1.13, z1 + 0.3),
                                cb(-0.86, -0.86, 0.0, 0.86, 0.86, z1 + 0.3), cb(-0.15, -R - 0.32, 0.0, 0.15, -R + 0.05, 0.5)])


def build_piperack(pal, ao):
    """1 m of the overhead rack along X (rotate: run); a floor-layer piece hung at RACK, no collision"""
    m = new(pal)
    z = RACK - 0.01
    for (y, r, c) in ((-0.22, 0.075, 'steel'), (0.0, 0.06, 'pinkD'), (0.2, 0.06, 'mintD')):
        m.cy((-0.5, y, z), r, r, 1.0, c, seg=8, rot=(0, 90, 0), caps=False)
        m.cy((0.42, y, z), r + 0.03, r + 0.03, 0.04, 'steelD', seg=8, rot=(0, 90, 0), hull='none')
    m.bx(-0.04, 0.04, -0.34, 0.32, z - 0.12, z - 0.09, 'steelD', hull='none')                  # the trapeze
    for y in (-0.33, 0.31):
        m.bx(-0.015, 0.015, y - 0.015, y + 0.015, z - 0.1, H - 0.02, 'steelD', hull='none')
    make('PipeRack', m, ao)


# ---------------------------------------------------------------------------------------------- cone-baking line
def cone(P, x, y, z, s=1.0, lie=None, c='waf'):
    """a waffle cone (tip down, or lying along +X when lie is set)"""
    if lie is None:
        P.cyl((x, y, z), 0.0, 0.055 * s, 0.16 * s, c, seg=6, ink=False)
    else:
        P.cyl((x, y, z), 0.0, 0.055 * s, 0.16 * s, c, seg=6, rot=(0, -90, lie), ink=False)


def build_conebake(pal, ao):
    # A: the batter hopper over the baking carousel of cone moulds
    m = new(pal)
    P = pen(m)
    m.bx(-1.45, 1.45, -0.45, 0.45, 0.0, 0.85, 'steel', cull='b')
    fq(m, -1.4, 1.4, -0.453, 0.1, 0.75, 'chrome')
    m.cy((-0.2, 0.0, 0.85), 0.42, 0.42, 0.12, 'black', seg=12)                     # the carousel
    for k in range(6):
        a = k * math.pi / 3
        m.cy((-0.2 + math.cos(a) * 0.3, math.sin(a) * 0.3, 0.97), 0.06, 0.06, 0.025, 'wafD', seg=6, hull='none')
    m.cy((-0.2, 0.0, 0.97), 0.08, 0.08, 0.35, 'steelD', seg=6)
    m.cy((0.85, 0.05, 1.2), 0.12, 0.3, 0.45, 'steel', seg=10)                     # batter hopper on a stand
    m.cy((0.85, 0.05, 1.65), 0.31, 0.31, 0.04, 'steelD', seg=10, hull='none')
    m.cy((0.85, 0.05, 0.85), 0.04, 0.04, 0.35, 'steel', seg=6, hull='none')
    m.bx(0.6, 1.1, -0.47, -0.45, 1.0, 1.15, 'lemon', hull='none')
    fq(m, 0.66, 1.04, -0.473, 1.05, 1.1, 'chocD')                                 # the label's printed line
    make('ConeBake_A', m, ao, cols=[cb(-1.45, -0.45, 0.0, 1.45, 0.45, 1.2)])
    # B: the tunnel oven, its glowing window, cones riding out on the belt
    m = new(pal)
    g = m          # the window and the display are painted on the piece itself (no glow companion: one draw call less)
    P = pen(m)
    m.bx(-1.45, 1.45, -0.45, 0.45, 0.0, 0.75, 'steel', cull='b')
    S1.cbox(P, (0.0, 0.0, 1.25), (2.9, 0.9, 1.0), 'chrome', ch=0.06)
    m.bx(-1.3, 1.3, -0.47, -0.452, 1.02, 1.42, 'steelD', hull='none')
    fq(g, -1.22, 1.22, -0.474, 1.08, 1.36, 'orange')
    for k in range(5):
        fq(g, -1.15 + k * 0.5, -1.05 + k * 0.5, -0.477, 1.1, 1.18, 'lemon')
    m.cy((0.9, 0.2, 1.75), 0.12, 0.12, 0.6, 'steelD', seg=8)                       # flue
    m.cy((0.9, 0.2, 2.35), 0.17, 0.17, 0.05, 'steel', seg=8, hull='none')
    fq(m, -1.4, 1.4, -0.453, 0.1, 0.7, 'pinkD')
    for k in range(3):                                                             # the oven's cream lining stripes
        fq(m, -1.3, 1.3, -0.456, 0.22 + k * 0.16, 0.28 + k * 0.16, 'white')
    make('ConeBake_B', m, ao, cols=[cb(-1.45, -0.45, 0.0, 1.45, 0.45, 1.75)])
    # C: the cooling run: an open belt with cones laid on it, a crate filling at the end
    m = new(pal)
    P = pen(m)
    m.bx(-1.45, 1.45, -0.42, 0.42, 0.72, 0.8, 'steel')
    for x in (-1.35, 1.35):
        for y in (-0.36, 0.36):
            m.bx(x - 0.03, x + 0.03, y - 0.03, y + 0.03, 0.0, 0.72, 'steel', hull='none')
    uq(m, -1.42, 0.9, -0.36, 0.36, 0.803, 'black')
    rnd = random.Random(5)
    for i in range(9):
        cone(P, -1.3 + i * 0.24, rnd.uniform(-0.18, 0.18), 0.86, lie=rnd.uniform(-30, 30))
    m.bx(0.95, 1.42, -0.32, 0.32, 0.8, 1.08, 'sky')                                # the crate
    uq(m, 0.98, 1.39, -0.29, 0.29, 1.083, 'black')
    for i in range(6):
        cone(P, 1.04 + (i % 3) * 0.14, -0.15 + (i // 3) * 0.3, 1.0, lie=90)
    make('ConeBake_C', m, ao, cols=[cb(-1.45, -0.42, 0.0, 1.45, 0.42, 1.1)])


# ---------------------------------------------------------------------------------------------- flavour mixing
def build_mixstation(pal, ao):
    m = new(pal)
    P = pen(m)
    B_ = 0.92
    m.bx(-1.42, 1.42, -0.9, 0.9, B_ - 0.05, B_, 'chrome')
    for x in (-1.36, 1.36):
        for y in (-0.84, 0.84):
            m.bx(x - 0.03, x + 0.03, y - 0.03, y + 0.03, 0.0, B_ - 0.05, 'steel', hull='none')
    m.bx(-1.36, 1.36, -0.84, 0.84, 0.18, 0.22, 'steel', hull='none')               # undershelf with tubs on it
    for k in range(3):
        m.cy((-0.9 + k * 0.7, -0.3, 0.22), 0.16, 0.18, 0.24, 'white', seg=7, hull='none')
        m.cy((-0.9 + k * 0.7, -0.3, 0.46), 0.185, 0.185, 0.025, ('pinkD', 'mintD', 'choc')[k], seg=7, hull='none')
    # the gantry of three flavour hoppers along the back
    for x in (-1.3, 1.3):
        m.bx(x - 0.04, x + 0.04, 0.6, 0.68, B_, 2.28, 'steel')
    m.bx(-1.37, 1.37, 0.58, 0.7, 2.24, 2.34, 'steelD')
    for k, (x, c) in enumerate(((-0.8, 'strawb'), (0.0, 'chocF'), (0.8, 'mintF'))):
        m.cy((x, 0.45, 1.55), 0.08, 0.28, 0.25, 'steel', seg=8, hull='none')
        m.cy((x, 0.45, 1.8), 0.28, 0.28, 0.4, c, seg=8)
        m.cy((x, 0.45, 2.2), 0.29, 0.29, 0.03, 'steel', seg=10, hull='none')
        m.cy((x, 0.45, 1.35), 0.03, 0.03, 0.2, 'steelD', seg=6, hull='none')
        fq(m, x - 0.07, x + 0.07, 0.45 - 0.285, 1.92, 2.04, 'white')
    # the planetary mixer (bowl, head, a whisk) and a jug of base
    m.cy((-0.75, -0.35, B_), 0.17, 0.22, 0.28, 'steel', seg=8)
    m.bx(-1.05, -0.95, -0.42, -0.28, B_, 1.6, 'white')
    S1.cbox(P, (-0.82, -0.35, 1.58), (0.5, 0.2, 0.18), 'white', ch=0.04)
    m.cy((-0.75, -0.35, 1.2), 0.03, 0.03, 0.3, 'steelD', seg=6, hull='none')
    m.cy((-0.75, -0.35, B_ + 0.25), 0.2, 0.2, 0.01, 'vanilla', seg=10, hull='none')
    # syrup bottles in a row, a scale with a tub on it
    for k, c in enumerate(('rasp', 'caramel', 'blueb')):
        x = 0.2 + k * 0.22
        m.cy((x, -0.55, B_), 0.06, 0.06, 0.24, c, seg=6, hull='none')
        m.cy((x, -0.55, B_ + 0.24), 0.025, 0.02, 0.07, 'white', seg=5, hull='none')
    m.bx(0.95, 1.3, -0.3, 0.05, B_, B_ + 0.06, 'white')
    fq(m, 1.0, 1.25, -0.303, B_ + 0.015, B_ + 0.05, 'screen')
    m.cy((1.12, -0.12, B_ + 0.06), 0.13, 0.12, 0.18, 'white', seg=8, hull='none')
    # the recipe board on the gantry
    m.bx(-1.25, 1.25, 0.7, 0.72, 2.32, 2.62, 'white', hull='none')
    for k, (c, w) in enumerate((('strawb', 0.7), ('chocF', 0.5), ('mintF', 0.6))):   # today's three batches, colour-coded bars
        fq(m, -1.1, -1.1 + w, 0.697, 2.38 + k * 0.08, 2.43 + k * 0.08, c)
    make('MixStation', m, ao, cols=[cb(-1.42, -0.9, 0.0, 1.42, 0.9, B_), cb(-1.34, 0.58, B_, 1.34, 0.72, 2.3)])


# ---------------------------------------------------------------------------------------------- pallets
def build_pallet_loads(pal, ao):
    from ic_kitchen import pallet
    m = new(pal)
    pallet(m, -0.47, 0.47, -0.47, 0.47)
    lids = ('pinkD', 'mintD', 'choc', 'lemon', 'sky', 'pinkD')
    for t in range(2):
        z = 0.144 + t * 0.27
        for i, (x, y) in enumerate(((-0.22, -0.22), (0.22, -0.22), (-0.22, 0.22), (0.22, 0.22))):
            m.cy((x, y, z), 0.19, 0.205, 0.24, 'white', seg=7, hull='none' if t < 1 else 'full')
            m.cy((x, y, z + 0.24), 0.21, 0.21, 0.025, lids[(i + t) % 6], seg=7, hull='none')
    make('Pal_Tubs', m, ao, cols=[cb(-0.47, -0.47, 0.0, 0.47, 0.47, 0.69)])
    m = new(pal)
    P = pen(m)
    pallet(m, -0.47, 0.47, -0.47, 0.47)
    for t in range(2):
        for (x, c) in ((-0.235, 'sky'), (0.235, 'mintD' if t else 'sky')):
            z = 0.144 + t * 0.36
            m.bx(x - 0.225, x + 0.225, -0.45, 0.45, z, z + 0.34, c, cull='')
            uq(m, x - 0.2, x + 0.2, -0.42, 0.42, z + 0.343, 'black')
            fq(m, x - 0.12, x + 0.12, -0.453, z + 0.2, z + 0.28, 'white')
    for i in range(5):                                                               # cones showing in the top crates
        cone(P, -0.38 + (i % 2) * 0.12, -0.3 + i * 0.15, 0.9, lie=0)
        cone(P, 0.1 + (i % 2) * 0.12, -0.3 + i * 0.15, 0.9, lie=0)
    make('Pal_ConeCrates', m, ao, cols=[cb(-0.47, -0.47, 0.0, 0.47, 0.47, 0.88)])


# ---------------------------------------------------------------------------------------------- floor marks (layer 0.01)
def build_floor_marks(pal, ao):
    m = new(pal)
    uq(m, -0.995, 0.995, -0.995, 0.995, 0.004, 'wallM')
    make('F_Wet', m, ao)
    m = new(pal)
    uq(m, -0.995, 0.995, -0.995, 0.995, 0.004, 'wallM')
    disc(m, 0, 0, 0.0075, 0.2, 'steelD', seg=10)
    for k in range(-2, 3):
        uq(m, -0.13, 0.13, k * 0.06 - 0.015, k * 0.06 + 0.015, 0.011, 'black')
    make('F_WetDrain', m, ao)
    for name, seed in (('F_Spill', 3), ('F_SpillB', 4)):
        m = new(pal)
        rnd = random.Random(seed)
        if seed == 3:   # a puddle with a bubbled edge and splashes
            pts = [(math.cos(a) * r, math.sin(a) * r * 0.75) for a, r in ((i * 2 * math.pi / 12, rnd.uniform(0.25, 0.4)) for i in range(12))]
            poly(m, [(x, y, 0.006) for x, y in pts], 'strawb', (0, 0, 1))
            poly(m, [(x * 0.45 - 0.06, y * 0.4 + 0.04, 0.0095) for x, y in pts], 'cotton', (0, 0, 1))
            for (x, y) in ((0.44, 0.3), (-0.44, -0.32), (0.3, -0.44)):
                disc(m, x, y, 0.006, rnd.uniform(0.03, 0.045), 'strawb', seg=6)
        else:           # a dragged smear with drips
            poly(m, [(-0.42, -0.1, 0.006), (0.1, -0.16, 0.006), (0.4, -0.05, 0.006), (0.36, 0.08, 0.006), (0.0, 0.12, 0.006), (-0.4, 0.05, 0.006)],
                 'strawb', (0, 0, 1))
            poly(m, [(-0.3, -0.03, 0.0095), (0.2, -0.06, 0.0095), (0.24, 0.0, 0.0095), (-0.28, 0.03, 0.0095)], 'cotton', (0, 0, 1))
            for k in range(4):
                disc(m, -0.35 + k * 0.22, rnd.uniform(0.18, 0.35), 0.006, rnd.uniform(0.025, 0.05), 'strawb', seg=6)
        make(name, m, ao)
    m = new(pal)
    uq(m, -0.5, 0.5, -0.13, 0.13, 0.004, 'steel')
    for k in range(10):
        x = -0.45 + k * 0.1
        uq(m, x - 0.025, x + 0.025, -0.09, 0.09, 0.0075, 'steelD')
    make('F_Trench', m, ao)
    m = new(pal)
    uq(m, -0.95, 0.95, -0.4, 0.4, 0.004, 'black')
    for k in range(9):
        x = -0.8 + k * 0.2
        uq(m, x - 0.05, x + 0.05, -0.32, 0.32, 0.0075, 'steelD')
    make('F_RubberMat', m, ao)
    m = new(pal)   # the mixing room's tiles: 4 x 4 small mint tiles a cell, a dark mint one on the diagonal, cream grout
    uq(m, -0.5, 0.5, -0.5, 0.5, 0.004, 'cookie')
    for i in range(4):
        for j in range(4):
            x0, y0 = -0.5 + i * 0.25 + 0.012, -0.5 + j * 0.25 + 0.012
            uq(m, x0, x0 + 0.226, y0, y0 + 0.226, 0.0075, 'mintD' if (i + j) % 4 == 0 else 'wallM')
    make('F_TileMix', m, ao)


# ---------------------------------------------------------------------------------------------- wall modules
def build_wall_detail(pal, ao):
    from ic_struct import wall_kitchen
    m = new(pal)   # product risers coming down the wall, a valve, a branch toward the rack
    P = pen(m)
    wall_kitchen(m)
    for (x, r, c) in ((-0.22, 0.07, 'steel'), (0.12, 0.055, 'pinkD')):
        m.cy((x, -0.62, 0.0), r, r, H - 0.02, c, seg=8, caps=False)
        for z in (0.9, 3.2, 5.6):
            m.bx(x - r - 0.02, x + r + 0.02, -0.63, -0.503, z, z + 0.05, 'steelD', hull='none', cull='k')
    m.cy((-0.22, -0.62, 1.35), 0.1, 0.1, 0.16, 'steelD', seg=8, hull='none')
    m.cy((-0.22, -0.8, 1.43), 0.16, 0.16, 0.03, 'cherry', seg=10, rot=(90, 0, 0), hull='none')
    S1.log(P, (-0.22, -0.62, 1.43), (-0.22, -0.8, 1.43), 0.025, 'steelD', seg=6, ink=False)
    S1.log(P, (0.12, -0.62, RACK), (0.4, -0.62, RACK), 0.055, 'pinkD', seg=8, ink=False)
    m.cy((0.4, -0.62, RACK), 0.09, 0.09, 0.04, 'steelD', seg=8, rot=(0, 90, 0), hull='none')     # a blind flange
    gauge(m, 0.12, -0.68, 2.0, r=0.08)
    make('WK_Pipes', m, ao)
    m = new(pal)   # a gauge board: three dials, a pressure chart, conduit up to the high rail
    wall_kitchen(m)
    m.bx(-0.42, 0.42, -0.55, -0.503, 1.35, 2.15, 'white', cull='k')
    fq(m, -0.4, 0.4, -0.553, 2.02, 2.12, 'mintD')
    for k, x in enumerate((-0.25, 0.0, 0.25)):
        gauge(m, x, -0.553, 1.78, r=0.1)
    fq(m, -0.32, 0.32, -0.553, 1.42, 1.58, 'panel')
    for k in range(5):
        fq(m, -0.28 + k * 0.12, -0.2 + k * 0.12, -0.556, 1.45, 1.47 + 0.02 * (k % 3 + 1), 'pinkD')
    m.bx(-0.04, 0.04, -0.56, -0.503, 2.15, H, 'steel', cull='kt')
    make('WK_Gauge', m, ao)
    build_posters(pal, ao, wall_kitchen)
    # the cold-store door: a 3 m bay drawn by its centre module (the cells either side are '_'), a sliding insulated
    # door on its top rail, a strip-curtain hood, frost round the seals, the thermometer and the sign
    m = new(pal)
    g = m          # the window and the display are painted on the piece itself (no glow companion: one draw call less)
    wall_kitchen(m, z0=3.3, x0=-1.5, x1=1.5)
    fq(m, -1.5, 1.5, -0.5, 0.0, 3.3, 'panel')
    m.bx(-1.1, 1.1, -0.62, -0.5, 0.05, 2.75, 'frost', bevel=True)
    for x in (-1.0, 1.0):
        fq(m, x - 0.04, x + 0.04, -0.623, 0.42, 2.7, 'white')
    fq(m, -1.05, 1.05, -0.623, 0.06, 0.4, 'hazY')
    for k in range(5):
        fq(m, -1.0 + k * 0.42, -0.85 + k * 0.42, -0.626, 0.08, 0.38, 'black')
    m.bx(-1.45, 1.45, -0.72, -0.5, 2.8, 2.95, 'steelD', cull='k')
    m.bx(0.75, 0.82, -0.72, -0.62, 1.0, 1.7, 'steel')
    m.bx(-1.42, -1.18, -0.56, -0.5, 1.9, 2.3, 'black', cull='k')
    fq(g, -1.38, -1.22, -0.563, 1.96, 2.12, 'screen')
    text_front(g, '-25', 0.08, -0.566, -1.3, 2.0, 'neonB', font='cond')
    m.bx(-0.75, 0.75, -0.65, -0.62, 1.95, 2.45, 'sky', hull='none')
    text_front(m, 'COLD STORE', 0.18, -0.653, 0.0, 2.08, 'white', maxw=1.3)
    m.bx(-1.5, 1.5, -0.6, -0.5, 0.0, 0.05, 'black', hull='none', cull='kb')
    make('WK_Cold', m, ao)


def build_posters(pal, ao, wall_kitchen):
    """two framed illustrations (S1.Picture: an outline behind every form, shadow and highlight shapes on it)"""
    C = {'cone': 'waf', 'cone2': 'wafD', 'waffle': 'wafL', 'scoop': 'strawb', 'scoop2': 'rasp', 'light': 'white',
         'cherry': 'cherry', 'stem': 'leaf'}
    for name in ('WK_PosterA', 'WK_PosterB'):
        m = new(pal)
        wall_kitchen(m)
        P = pen(m)
        pic = S1.wall_picture(P, 0.0, 1.8, -0.522, ink='chocD')
        x0, y0, x1, y1 = -0.34, -0.5, 0.34, 0.5
        L = pic.frame(x0, y0, x1, y1, 'pinkD' if name.endswith('A') else 'mintD', 0.04, 1, back='vanilla' if name.endswith('A') else 'wallM')
        if name.endswith('A'):
            L = S1.motif_icecream(pic, x0 + 0.06, y0 + 0.18, x1 - 0.06, y1 - 0.04, L + 1, C)
            S1.text_bars(pic, x0 + 0.08, x1 - 0.08, y0 + 0.06, 0.06, 'pinkD', L + 1, words=(0.3, 0.42))
        else:
            # a tub of mint chip with a scoop lifting out of it: the tub (outline, shadow, highlight), its lid
            # leaning behind, the bumpy scoop with chips, a spoon
            tub = [(-0.2, -0.22), (0.2, -0.22), (0.24, 0.1), (-0.24, 0.1)]
            lid = S1.round_poly([(-0.02, 0.05), (0.28, 0.12), (0.26, 0.2), (-0.04, 0.13)], 0.02)
            L1 = pic.form(lid, 'pinkD', L + 2, outline=0.012, shadow='rasp')
            L2 = pic.form(tub, 'white', L1 + 1, outline=0.012, shadow='panel', light='white')
            band = [(-0.215, -0.1), (0.215, -0.1), (0.222, -0.03), (-0.222, -0.03)]
            pic.shape(band, 'mintD', L2)
            sc = S1.bumpy(0.0, 0.17, 0.17, n=9, k=0.13, seg=3, a0=0.2, sy=0.85)
            L3 = pic.form(sc, 'mintF', L2 + 2, outline=0.012, shadow='mintD', light='white')
            for (x, y) in ((-0.07, 0.2), (0.05, 0.13), (0.08, 0.24), (-0.03, 0.08)):
                pic.shape(S1.circle(x, y, 0.016, 5), 'chocD', L3)
            S1.text_bars(pic, x0 + 0.08, x1 - 0.08, y0 + 0.06, 0.06, 'mintD', L3 + 1, words=(0.36, 0.3))
        make(name, m, ao)


def build_creamery(pal, ao):
    build_vat(pal, ao)
    build_piperack(pal, ao)
    build_conebake(pal, ao)
    build_mixstation(pal, ao)
    build_pallet_loads(pal, ao)
    build_floor_marks(pal, ao)
    build_wall_detail(pal, ao)
