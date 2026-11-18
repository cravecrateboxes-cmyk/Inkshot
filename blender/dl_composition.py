"""kit-derelictlab composition pass (see dl_base.py): the pieces that turn the proving hall's and the archives' open
concrete into a facility people once worked in.

  TestRig [3, 3]       a humanoid test rig: a hazard-yellow gantry with a humanoid frame hung in its harness (torso,
                       arms and legs, no head: a sensor collar on the neck), umbilical cables to an instrument cart
                       with a dead screen, a bolted floor plate
  TestRigB [3, 3]      a leg-actuator stand: a press frame with one walker leg (hip drum, thigh, knee, shin, foot)
                       bolted to its carriage, two hydraulic rams, an oil drum, a junction box and its cable bundle
  BenchB [4, 2]        a workbench island: a stripped humanoid arm in the vice, a red tool chest, parts bins, an
                       angle lamp, a dead monitor, a stool
  CratesFallen [2, 2]  toppled crates, one burst: packing straw, servos and a cable reel spilled
  ShelfSpill [4, 2]    archive shelving fallen forward onto its box files, binders and papers fanned out
  Ivy [2, 1]           overgrowth come in under a window: ivy mats climbing the wall, ferns and a moss spread (no
                       collision)
  layer 0 (no collision): Scorch [2, 2], Oil_A / Oil_B (1 m stains), BayMark [4, 4] (a faded test-bay box with its
                       number), HatchFloor [2, 2] (a worn keep-clear hatch), Cables (1 m of a floor cable bundle, run),
                       PuddleS [2, 2] (a small rain puddle under the open roof)
  walls (wall-art codes): WL_Panel (a distribution board with conduits up to the tray), WL_Riser (a pipe riser
                       with a valve and a hose reel), WL_Bay (a bay number stencil, a hazard plate, a dead lamp)
Robots are humanoid, tracked or walker only; none has a face."""
import math
import random

from dl_base import *  # noqa: F401,F403
import dl_base as B
import mx_lib as X
from dl_struct import wall_face, WF, TRAY, PIPE, COND
from dl_robots import shell


def harness_humanoid(m, x, y, z, kind):
    """a humanoid frame hanging in a harness: feet just off the floor at z, no head (a sensor collar on the neck)"""
    for sx in (-1, 1):
        lx = x + sx * 0.17
        B.limb(m, (lx, y, z + 0.08), (lx, y, z + 0.5), 0.08, 0.1, 'primer' if kind else 'olive', seg=8)
        B.joint(m, (lx, y, z + 0.53), 0.07, 'servo', axis='x')
        B.limb(m, (lx, y, z + 0.56), (lx * 1.0 + sx * 0.02, y, z + 0.95), 0.1, 0.12, 'primerD', seg=8)
        shell(m, lx, y - 0.04, z, z + 0.1, 0.18, 0.3, 0.14, 0.24, 'servo', bulge=0.02, ink=False)
    shell(m, x, y, z + 0.92, z + 1.12, 0.42, 0.26, 0.38, 0.24, 'servo', bulge=0.03)
    shell(m, x, y + 0.02, z + 1.1, z + 1.58, 0.42, 0.28, 0.56, 0.32, 'olive' if kind else 'primer', bulge=0.05)
    B.plate(m, [(x + sx * w, y + yy, zz) for sx in (-1, 1) for (w, yy, zz) in ((0.18, -0.17, z + 1.2), (0.24, -0.19, z + 1.5), (0.05, -0.21, z + 1.52), (0.05, -0.19, z + 1.18))],
            'primerD', bulge=0.03)
    for sx in (-1, 1):
        ax = x + sx * 0.34
        shell(m, ax, y, z + 1.4, z + 1.6, 0.18, 0.22, 0.14, 0.18, 'olive', bulge=0.04, ink=False)
        B.limb(m, (ax, y, z + 1.48), (ax + sx * 0.12, y - 0.05, z + 1.14), 0.06, 0.055, 'primer', seg=8)
        B.joint(m, (ax + sx * 0.12, y - 0.05, z + 1.12), 0.05, 'servo', axis='x')
        B.limb(m, (ax + sx * 0.12, y - 0.05, z + 1.1), (ax + sx * 0.1, y - 0.2, z + 0.82), 0.055, 0.05, 'primerD', seg=8)
    X.ccyl(m, x, y, z + 1.58, 0.08, 0.08, 'servo', ch=0.01, seg=8)
    X.ccyl(m, x, y, z + 1.66, 0.12, 0.05, 'steelD', ch=0.01, seg=10)          # the sensor collar where a head would go
    for k in range(3):
        a = k * 2.1
        X.tube(m, [(x + math.cos(a) * 0.08, y + math.sin(a) * 0.08, z + 1.7), (x + math.cos(a) * 0.16, y + math.sin(a) * 0.16 + 0.1, z + 1.85),
                   (x + math.cos(a) * 0.1, y + 0.3, z + 2.0)], 0.012, ('signR', 'hazY', 'cable')[k], seg=4, ink=False)


def build_rigs(pal, ao):
    # ---- the humanoid rig
    m = new(pal)
    rnd = random.Random(31)
    flat_z(m, -1.45, 1.45, -1.45, 1.45, 0.013, 'concD')                       # the bolted floor plate (over a bay's painted marks)
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.cy((sx * 1.3, sy * 1.3, 0.013), 0.04, 0.04, 0.01, 'steelD', seg=6, hull='none')
    for sx in (-1, 1):                                                          # the gantry
        bb(m, sx * 1.3 - 0.08, sx * 1.3 + 0.08, 0.55, 0.71, 0.0, 3.0, 'hazY', ch=0.015)
        bb(m, sx * 1.3 - 0.2, sx * 1.3 + 0.2, 0.4, 0.86, 0.0, 0.06, 'steelD', ink=False)
    bb(m, -1.42, 1.42, 0.52, 0.74, 2.86, 3.08, 'hazY', ch=0.015)
    for sx in (-1, 1):                                                          # the harness chains and the yoke
        rod(m, (sx * 0.3, 0.63, 2.86), (sx * 0.25, 0.0, 2.05), 0.014, 'steelD', ink=False)
    bb(m, -0.45, 0.45, -0.12, 0.12, 1.98, 2.06, 'steelD', ink=False)
    harness_humanoid(m, 0.0, 0.0, 0.3, 1)
    # the instrument cart with its dead screen and the umbilicals running to the frame
    with at(m, 1.0, -0.95, 0.0, deg=-20):
        bb(m, -0.32, 0.32, -0.24, 0.24, 0.12, 0.85, 'signB', ch=0.015)
        for (x, y) in ((-0.26, -0.18), (0.26, -0.18), (-0.26, 0.18), (0.26, 0.18)):
            m.cy((x, y, 0.0), 0.05, 0.05, 0.12, 'black', seg=6, hull='none')
        bb(m, -0.26, 0.26, -0.1, 0.0, 0.85, 1.25, 'steelD', ink=False)
        flat_y(m, -0.22, 0.22, -0.103, 0.9, 1.2, 'scrDead')
        flat_y(m, -0.28, 0.28, -0.243, 0.6, 0.66, 'hazY')
    X.tube(m, [(0.8, -0.85, 0.7), (0.5, -0.6, 0.08), (0.1, -0.4, 0.06), (0.0, -0.1, 0.9), (0.0, -0.15, 1.3)], 0.025, 'cable', seg=5, ink=False)
    X.tube(m, [(1.1, -0.8, 0.6), (0.9, -0.3, 0.05), (0.3, 0.2, 0.05), (0.15, 0.1, 0.8)], 0.02, 'signR', seg=5, ink=False)
    B.patch_z(m, rnd, -0.6, -0.8, 0.0165, 0.35, 0.25, 'grime')
    make('TestRig', m, ao, cols=[cb(-1.42, 0.4, 0.0, 1.42, 0.86, 3.08), cb(-0.4, -0.3, 0.3, 0.4, 0.3, 2.0), cb(0.65, -1.35, 0.0, 1.35, -0.6, 1.25)])

    # ---- the leg-actuator stand: a walker leg on a press frame
    m = new(pal)
    rnd = random.Random(32)
    bb(m, -1.3, 1.3, -1.2, 1.2, 0.0, 0.14, 'steelD', ch=0.02)                  # bed plate
    B.hazard(m, -1.25, 1.25, 0.02, 0.12, -1.203, n=12)
    for sx in (-1, 1):                                                          # press columns and the crosshead
        bb(m, sx * 1.1 - 0.1, sx * 1.1 + 0.1, 0.5, 0.7, 0.14, 3.2, 'steel', ch=0.02)
    bb(m, -1.25, 1.25, 0.4, 0.8, 3.0, 3.35, 'hazY', ch=0.02)
    bb(m, -0.45, 0.45, 0.25, 0.75, 2.2, 2.6, 'steelD', ch=0.02)                 # the carriage the hip is bolted to
    X.ccyl(m, -0.55, 0.5, 2.6, 0.06, 0.4, 'chrome', ch=0.01, seg=8)           # rams
    X.ccyl(m, 0.55, 0.5, 2.6, 0.06, 0.4, 'chrome', ch=0.01, seg=8)
    m.cy((-0.25, 0.4, 2.0), 0.28, 0.28, 0.5, 'servo', seg=12, rot=(0, 90, 0))  # hip drum
    B.limb(m, (0.0, 0.3, 2.0), (0.05, -0.15, 1.15), 0.22, 0.17, 'olive', seg=10)   # thigh, knee, shin, foot (the walker's)
    B.joint(m, (0.05, -0.17, 1.1), 0.2, 'servo', axis='x')
    B.plate(m, [(0.05 + dx, y, z) for dx in (-0.2, 0.2) for (y, z) in ((-0.38, 1.0), (-0.4, 1.25), (-0.3, 1.3), (-0.28, 0.95))], 'oliveD', bulge=0.04)
    B.limb(m, (0.05, -0.15, 1.05), (0.0, 0.1, 0.36), 0.15, 0.12, 'primer', seg=10)
    shell(m, 0.0, 0.0, 0.14, 0.36, 0.55, 0.75, 0.42, 0.55, 'primerD', bulge=0.04)
    for k in range(2):
        rod(m, (-0.3 + 0.6 * k, 0.55, 1.0), (-0.12 + 0.24 * k, 0.05, 1.6), 0.035, 'chrome')
    txt(m, 'WK-2 LEG RIG', 0.08, 0.0, 0.396, 3.12, 'hazK', font='display', maxw=1.4)
    # oil drum, junction box, the bundle to it, a drip under the knee
    X.ccyl(m, -1.05, -0.85, 0.0, 0.28, 0.85, 'signB', ch=0.02, seg=12)
    for z in (0.28, 0.58):
        m.cy((-1.05, -0.85, z), 0.29, 0.29, 0.03, 'steelD', seg=12, caps=False, hull='none')
    bb(m, 0.8, 1.25, 0.82, 1.15, 0.14, 0.8, 'steel', ch=0.015)
    flat_y(m, 0.85, 1.2, 0.817, 0.5, 0.7, 'hazY')
    X.tube(m, [(1.0, 0.82, 0.3), (0.8, 0.6, 0.16), (0.3, 0.45, 0.17), (-0.1, 0.45, 1.6), (-0.25, 0.45, 1.9)], 0.03, 'cable', seg=5, ink=False)
    B.patch_z(m, rnd, 0.1, -0.5, 0.144, 0.25, 0.18, 'grime')
    make('TestRigB', m, ao, cols=[cb(-1.3, -1.2, 0.0, 1.3, 1.2, 0.14), cb(-1.3, 0.4, 0.14, 1.3, 0.8, 3.35), cb(-0.35, -0.55, 0.14, 0.4, 0.75, 2.3),
                                  cb(-1.33, -1.13, 0.0, -0.77, -0.57, 0.85)])


def build_bench_b(pal, ao):
    m = new(pal)
    rnd = random.Random(33)
    bb(m, -1.9, 1.9, -0.8, 0.8, 0.86, 0.94, 'steel', ch=0.015)
    flat_z(m, -1.85, 1.85, -0.75, 0.75, 0.944, 'tealD')
    for (x, y) in ((-1.8, -0.7), (1.8, -0.7), (-1.8, 0.7), (1.8, 0.7)):
        bb(m, x - 0.04, x + 0.04, y - 0.04, y + 0.04, 0.0, 0.86, 'steelD', ink=False)
    bb(m, -1.8, 1.8, -0.7, 0.7, 0.15, 0.19, 'steelD', ink=False)
    # a stripped humanoid arm across the bench, its shoulder in the vice
    with at(m, -1.2, -0.2, 0.94):
        bb(m, -0.14, 0.14, -0.1, 0.1, 0.0, 0.16, 'signB', ink=False)
    B.limb(m, (-1.15, -0.2, 1.08), (-0.55, -0.1, 1.04), 0.08, 0.07, 'olive', seg=8)
    B.joint(m, (-0.5, -0.1, 1.04), 0.07, 'servo', axis='y')
    B.limb(m, (-0.46, -0.1, 1.03), (0.05, 0.05, 1.0), 0.065, 0.055, 'primer', seg=8)
    for f in range(3):
        B.limb(m, (0.08, 0.02 + f * 0.04, 0.99), (0.25, 0.0 + f * 0.06, 0.97), 0.016, 0.013, 'primerD', seg=5, ink=False)
    X.tube(m, [(-0.8, -0.16, 1.1), (-0.6, -0.4, 0.96), (-0.3, -0.45, 0.95)], 0.01, 'signR', seg=4, ink=False)
    # the red tool chest on the bench's east end, parts bins, the angle lamp, a dead monitor
    bb(m, 1.15, 1.75, 0.1, 0.62, 0.94, 1.36, 'signR', ch=0.015)
    for k in range(3):
        flat_y(m, 1.2, 1.7, 0.097, 1.0 + k * 0.12, 1.09 + k * 0.12, 'rustD')
    for k in range(4):
        bb(m, 0.3 + k * 0.2, 0.47 + k * 0.2, 0.4, 0.7, 0.94, 1.06, ('signB', 'hazY', 'signB', 'olive')[k], ink=False)
    rod(m, (-1.6, 0.6, 0.94), (-1.5, 0.5, 1.45), 0.015, 'black', ink=False)
    rod(m, (-1.5, 0.5, 1.45), (-1.2, 0.35, 1.55), 0.015, 'black', ink=False)
    X.ccyl(m, -1.2, 0.35, 1.45, 0.09, 0.1, 'tealP', ch=0.01, seg=8)
    with at(m, 0.2, 0.5, 0.94, deg=-10):
        bb(m, -0.3, 0.3, -0.04, 0.04, 0.1, 0.5, 'black', ch=0.01)
        flat_y(m, -0.27, 0.27, -0.043, 0.13, 0.47, 'scrDead')
        bb(m, -0.06, 0.06, -0.06, 0.06, 0.0, 0.1, 'steelD', ink=False)
    for _ in range(4):
        m.cy((rnd.uniform(-0.3, 0.1), rnd.uniform(-0.6, -0.4), 0.944), 0.02, 0.02, 0.02, 'chrome', seg=6, hull='none')
    # a stool pulled up to it
    X.ccyl(m, -0.2, -1.15, 0.6, 0.18, 0.05, 'black', ch=0.01, seg=10)
    for i in range(3):
        a = i / 3 * 2 * math.pi + 0.3
        rod(m, (-0.2, -1.15, 0.6), (-0.2 + math.cos(a) * 0.22, -1.15 + math.sin(a) * 0.22, 0.0), 0.015, 'steelD', ink=False)
    make('BenchB', m, ao, cols=[cb(-1.9, -0.8, 0.0, 1.9, 0.8, 0.95)])


def build_spills(pal, ao):
    # ---- toppled crates, one burst open
    m = new(pal)
    rnd = random.Random(34)
    with at(m, -0.35, 0.3, 0.0, deg=12):
        bb(m, -0.42, 0.42, -0.38, 0.38, 0.0, 0.8, 'wood', ch=0.02)
        for z in (0.08, 0.68):
            flat_y(m, -0.42, 0.42, -0.383, z, z + 0.06, 'woodD')
        txt(m, 'SERVO UNITS', 0.06, 0.0, -0.388, 0.35, 'signR', font='display', maxw=0.7)
    with at(m, 0.45, -0.3, 0.0, deg=-35, ry=88):                                # on its side, lid burst
        bb(m, 0.0, 0.7, -0.35, 0.35, -0.38, 0.38, 'wood', ch=0.02)
    for i in range(5):                                                         # servos, a reel, straw spilled toward the front
        x, y = 0.2 + i * 0.15, -0.65 - (i % 2) * 0.15
        X.ccyl(m, x, y, 0.0, 0.07, 0.09, 'servo', ch=0.01, seg=8, ink=False)
    X.ccyl(m, -0.6, -0.55, 0.0, 0.18, 0.14, 'cable', ch=0.02, seg=10)
    X.ccyl(m, -0.6, -0.55, 0.14, 0.06, 0.02, 'steel', ch=0.005, seg=8, ink=False)
    B.patch_z(m, rnd, 0.5, -0.6, 0.006, 0.4, 0.25, 'paperY')
    make('CratesFallen', m, ao, cols=[cb(-0.8, -0.15, 0.0, 0.1, 0.75, 0.8), cb(0.0, -0.75, 0.0, 0.9, 0.15, 0.72)])
    # ---- a shelving unit fallen forward onto its contents, files fanned out over the floor
    m = new(pal)
    rnd = random.Random(35)
    with at(m, 0.0, 0.35, 0.0, rx=-74):
        for x in (-1.85, 1.85):
            bb(m, x - 0.03, x + 0.03, -0.18, 0.18, 0.0, 2.2, 'galv', ink=False)
        for z in (0.1, 0.6, 1.1, 1.6, 2.1):
            bb(m, -1.85, 1.85, -0.2, 0.2, z, z + 0.03, 'galv', ink=False)
    for i in range(14):                                                        # box files and binders slid out
        x, y = rnd.uniform(-1.7, 1.7), rnd.uniform(-0.9, -0.3)
        with at(m, x, y, 0.0, deg=rnd.uniform(-60, 60)):
            bb(m, -0.04, 0.04, -0.16, 0.16, 0.0, (0.28 if i % 3 else 0.06) + 0.004 * i, ('signB', 'signR', 'olive', 'card')[i % 4], ink=False)
    for i in range(10):                                                        # papers fanned out, each its own height
        cx, cy = rnd.uniform(-1.8, 1.8), rnd.uniform(-1.0, -0.2)
        a = rnd.uniform(0, 3.1)
        poly(m, [(cx + math.cos(a + d) * 0.17, cy + math.sin(a + d) * 0.13, 0.005 + i * 0.003) for d in (0.0, 1.6, 3.14, 4.7)], 'paper' if i % 3 else 'paperY', (0, 0, 1))
    make('ShelfSpill', m, ao, cols=[cb(-1.9, -0.4, 0.0, 1.9, 1.0, 0.75)])


def build_ivy(pal, ao):
    """[2, 1] against the wall under a window (front -Y, the wall plane at y = 0.5): ivy climbing, ferns, moss"""
    m = new(pal)
    rnd = random.Random(36)
    for k in range(5):                                                         # ivy mats on the wall, stepped out 3 mm each
        cx, cz = rnd.uniform(-0.8, 0.8), rnd.uniform(0.3, 2.2)
        B.patch_y(m, rnd, cx, cz, 0.497 - 0.004 * k, rnd.uniform(0.25, 0.45), rnd.uniform(0.3, 0.6), ('leafD', 'leaf', 'moss')[k % 3], face=-1)
    for k in range(3):                                                         # stems up the wall
        x = -0.7 + k * 0.6
        X.tube(m, [(x, 0.47, 0.0), (x + 0.1, 0.47, 0.9), (x - 0.05, 0.46, 1.8), (x + 0.08, 0.47, 2.5)], 0.012, 'bark', seg=4, ink=False)
    for (x, y, h) in ((-0.6, 0.15, 0.5), (0.1, 0.25, 0.4), (0.7, 0.1, 0.55), (-0.15, -0.15, 0.3)):   # ferns
        B.tuft(m, rnd, x, y, 0.0, h, cols=('leaf', 'leafD', 'leafL'), n=7, w=0.06)
    B.patch_z(m, rnd, 0.0, 0.1, 0.004, 0.95, 0.42, 'moss')
    B.patch_z(m, rnd, 0.3, -0.25, 0.008, 0.4, 0.2, 'mossD')
    make('Ivy', m, ao)


def build_floor(pal, ao):
    # scorch: a burnt star round a darker heart, soot fingers (a test that went wrong)
    m = new(pal)
    rnd = random.Random(41)
    pts = [(math.cos(a) * r, math.sin(a) * r) for a, r in ((i / 16 * 2 * math.pi, rnd.uniform(0.55, 0.95) if i % 2 else rnd.uniform(0.3, 0.5)) for i in range(16))]
    poly(m, [(x, y, 0.006) for x, y in pts], 'stain', (0, 0, 1))
    poly(m, [(x, y, 0.0095) for x, y in B.blob_pts(rnd, 0.05, -0.05, 0.4, 0.35, n=10)], 'grime', (0, 0, 1))
    poly(m, [(x, y, 0.013) for x, y in B.blob_pts(rnd, 0.0, 0.0, 0.16, 0.14, n=8)], 'black', (0, 0, 1))
    make('Scorch', m, ao)
    for name, seed, r in (('Oil_A', 42, 0.42), ('Oil_B', 43, 0.3)):
        m = new(pal)
        rnd = random.Random(seed)
        poly(m, [(x, y, 0.006) for x, y in B.blob_pts(rnd, 0.0, 0.0, r, r * 0.75, n=11, jag=0.3)], 'grime', (0, 0, 1))
        poly(m, [(x, y, 0.0095) for x, y in B.blob_pts(rnd, 0.05, 0.03, r * 0.4, r * 0.3, n=8)], 'black', (0, 0, 1))
        for k in range(2):
            disc(m, rnd.choice((-1, 1)) * (r + 0.05), rnd.uniform(-0.3, 0.3), 0.006, 0.04, 'grime', seg=6)
        make(name, m, ao)
    # the faded box of a test bay: corner brackets, a dashed edge, the bay number
    m = new(pal)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = sorted((sx * 1.92, sx * 1.3))
            y0, y1 = sorted((sy * 1.92, sy * 1.8))
            flat_z(m, x0, x1, y0, y1, 0.006, 'hazY')
            x0, x1 = sorted((sx * 1.92, sx * 1.8))
            y0, y1 = sorted((sy * 1.8, sy * 1.3))
            flat_z(m, x0, x1, y0, y1, 0.006, 'hazY')
    for k in range(3):
        x = -0.75 + k * 0.6
        for sy in (-1, 1):
            y0, y1 = sorted((sy * 1.92, sy * 1.8))
            flat_z(m, x, x + 0.3, y0, y1, 0.006, 'hazY')
    txt(m, '07', 0.6, 0.0, -1.15, 0.0095, 'hazY', face='up', font='display')
    make('BayMark', m, ao)
    # keep-clear hatch, worn through in places
    m = new(pal)
    rnd = random.Random(44)
    flat_z(m, -0.95, 0.95, -0.95, 0.95, 0.006, 'hazK')
    for k in range(7):
        a = -0.95 + k * 0.3
        pts = [(max(-0.95, min(0.95, x)), max(-0.95, min(0.95, y))) for x, y in ((a, -0.95), (a + 0.14, -0.95), (a + 0.14 + 0.8, -0.15), (a + 0.8, -0.15))]
        poly(m, [(x, y, 0.0095) for x, y in pts], 'hazY', (0, 0, 1))
    for _ in range(3):
        B.patch_z(m, rnd, rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), 0.013, 0.25, 0.15, 'conc')
    make('HatchFloor', m, ao)
    # 1 m of a floor cable bundle along X (rotate: run): three cables side by side
    m = new(pal)
    for k, (y0, c) in enumerate(((-0.06, 'cable'), (0.0, 'black'), (0.06, 'tealD'))):
        X.tube(m, [(-0.497, y0, 0.026 + 0.004 * k), (0.497, y0, 0.026 + 0.004 * k)],
               0.025, c, seg=5, ink=False, caps=False)
    make('Cables', m, ao)
    # a small rain puddle (water only where it is water: the puddle's own cells)
    m = new(pal)
    rnd = random.Random(45)
    pts = B.blob_pts(rnd, 0.0, 0.0, 0.85, 0.65, n=12, jag=0.2)
    poly(m, [(x * 1.12, y * 1.12, 0.004) for (x, y) in pts], 'grime', (0, 0, 1))
    poly(m, [(x, y, 0.008) for (x, y) in pts], 'pool', (0, 0, 1))
    poly(m, [(x, y, 0.012) for (x, y) in B.blob_pts(rnd, 0.2, 0.1, 0.25, 0.18, n=8)], 'poolD', (0, 0, 1))
    make('PuddleS', m, ao)


def build_walls(pal, ao):
    # a distribution board: steel cabinet, two isolators, conduits up into the tray, a peeling DANGER plate
    m = new(pal)
    rnd = random.Random(51)
    wall_face(m, rnd)
    bb(m, -0.36, 0.36, WF - 0.2, WF + 0.004, 0.9, 2.1, 'tealD', ch=0.015)
    flat_y(m, -0.32, 0.32, WF - 0.203, 0.95, 2.05, 'tealP')
    for x in (-0.18, 0.18):
        bb(m, x - 0.06, x + 0.06, WF - 0.26, WF - 0.2, 1.55, 1.75, 'black', ink=False)
        bb(m, x - 0.015, x + 0.015, WF - 0.3, WF - 0.26, 1.62, 1.68, 'signR', ink=False)
    bb(m, -0.2, 0.2, WF - 0.21, WF - 0.203, 1.1, 1.3, 'hazY', ink=False)
    txt(m, 'DANGER', 0.06, 0.0, WF - 0.214, 1.16, 'hazK', font='display', maxw=0.36)
    for x in (-0.25, -0.1, 0.25):
        m.cy((x, WF - 0.08, 2.1), 0.022, 0.022, TRAY - 2.17, 'galv', seg=6, hull='none', caps=False)
    B.patch_y(m, rnd, 0.2, 1.3, WF - 0.207, 0.08, 0.06, 'rust')
    make('WL_Panel', m, ao)
    # a pipe riser with a gate valve and a fire hose reel
    m = new(pal)
    rnd = random.Random(52)
    wall_face(m, rnd)
    m.cy((-0.25, WF - 0.18, 0.0), 0.08, 0.08, PIPE - 0.1, 'rust', seg=10, caps=False)
    for z in (0.6, 2.7):
        bb(m, -0.36, -0.14, WF - 0.29, WF + 0.004, z, z + 0.05, 'steelD', ink=False)
    m.cy((-0.25, WF - 0.18, 1.2), 0.12, 0.12, 0.22, 'steelD', seg=10, hull='none')
    m.cy((-0.25, WF - 0.42, 1.31), 0.15, 0.15, 0.03, 'signR', seg=10, rot=(90, 0, 0), hull='none')
    rod(m, (-0.25, WF - 0.26, 1.31), (-0.25, WF - 0.42, 1.31), 0.02, 'steelD', ink=False)
    X.ccyl(m, 0.22, WF - 0.12, 1.25, 0.32, 0.03, 'signR', ch=0.01, seg=14, axis='y')   # hose reel drum
    m.cy((0.22, WF - 0.2, 1.25), 0.26, 0.26, 0.08, 'signR', seg=14, rot=(90, 0, 0), hull='none')
    flat_y(m, 0.02, 0.42, WF - 0.012, 1.75, 1.95, 'signR')
    txt(m, 'HOSE REEL', 0.06, 0.22, WF - 0.016, 1.8, 'paper', font='display', maxw=0.36)
    make('WL_Riser', m, ao)
    # a bay sign: the bay number stencilled high, a hazard plate, a dead bulkhead lamp
    m = new(pal)
    rnd = random.Random(53)
    wall_face(m, rnd)
    txt(m, 'BAY 3', 0.55, 0.0, WF - 0.012, 5.2, 'hazY', font='display', maxw=0.92)
    B.hazard(m, -0.45, 0.45, 0.15, 0.95, WF - 0.016, n=5)
    with at(m, 0.0, WF, 2.75):
        bb(m, -0.16, 0.16, -0.08, 0.0, -0.1, 0.1, 'galv', ink=False)
        X.hullp(m, [(sx * 0.13, y, z) for sx in (-1, 1) for y in (-0.08, -0.13) for z in (-0.08, 0.08)], 'glassD', ink=False)
    make('WL_Bay', m, ao)


def build_composition(pal, ao):
    build_rigs(pal, ao)
    build_bench_b(pal, ao)
    build_spills(pal, ao)
    build_ivy(pal, ao)
    build_floor(pal, ao)
    build_walls(pal, ao)
    build_floor_fields(pal, ao)   # art pass: stain fields, debris drifts, test-bay outlines, broken panels, moss


# ================================================================ art pass: large-scale floor variation
LIFT = 0.012   # the art pass's floor pieces sit 12 mm up: over the walls' own floor moss and grime, the floor's painted lines


def build_floor_fields(pal, ao):
    """StainField (8 x 8, layer 0) the water-stained field under an open roof bay: damp concrete in a ragged blob, a
    darker tide line inside it, rust-brown streaks, standing water in the low spots, leaves washed in. StainFieldS
    (4 x 4) a smaller one. Debris (4 x 2, layer 0) a drift of grit, broken concrete and plaster swept against
    something by twenty years of wind: a dust blanket, chunks, a few bricks and a bent bar. TestBayLine (8 x 6, layer
    0) the painted outline of a big test bay: a dashed yellow border worn away in places, corner ticks, the bay
    number and TEST AREA stencilled. Trench (4 x 2, layer 0) broken floor panels round an open cable trench: the
    trench's dark channel with its steel edge angles, the cables lying in it, a grating left on one end, two cracked
    panels tilted up beside it. MossEdge (4 x 2, against the wall: the wall at +Y) moss creeping in from the wall foot
    in tongues, grass tufts in the joint."""
    for name, seed, R in (('StainField', 51, 3.75), ('StainFieldS', 52, 1.85)):
        m = new(pal)
        m.parent = Matrix.Translation((0.0, 0.0, LIFT))
        rnd = random.Random(seed)
        n = 22 if R > 3 else 14
        pts = [(math.cos(a) * R * rnd.uniform(0.72, 1.0), math.sin(a) * R * rnd.uniform(0.72, 1.0)) for a in [i / n * 2 * math.pi for i in range(n)]]
        poly(m, [(x, y, 0.004) for x, y in pts], 'stain', (0, 0, 1))
        inner = [(x * 0.74 + rnd.uniform(-0.08, 0.08), y * 0.72 + rnd.uniform(-0.08, 0.08)) for x, y in pts]
        poly(m, [(x, y, 0.007) for x, y in inner], 'concD', (0, 0, 1))      # the tide line: the dark rim left round the drying field
        for k in range(3 if R > 3 else 1):            # standing water in the low spots
            cx, cy = rnd.uniform(-R * 0.35, R * 0.35), rnd.uniform(-R * 0.35, R * 0.35)
            poly(m, [(x, y, 0.010 + 0.0035 * k) for x, y in B.blob_pts(rnd, cx, cy, R * 0.18, R * 0.13, n=10, jag=0.25)], 'pool', (0, 0, 1))
        for k in range(4 if R > 3 else 2):            # rust streaks run off toward the edge
            a = rnd.uniform(0, 2 * math.pi)
            r0, r1 = R * 0.3, R * 0.85
            d, s_ = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
            w = rnd.uniform(0.08, 0.16)
            poly(m, [(d[0] * r0 + s_[0] * w, d[1] * r0 + s_[1] * w, 0.038), (d[0] * r1, d[1] * r1, 0.038), (d[0] * r0 - s_[0] * w, d[1] * r0 - s_[1] * w, 0.038)],
                 'rust', (0, 0, 1))
        for k in range(5 if R > 3 else 3):            # moss and algae taking hold on the wet side (tongues in two greens)
            a = rnd.uniform(-0.9, 0.9) + (0.0 if k % 2 else 0.4)
            cx, cy = math.cos(a) * R * 0.62, math.sin(a) * R * 0.62
            poly(m, [(x, y, 0.0205 + 0.0035 * k) for x, y in B.blob_pts(rnd, cx, cy, R * rnd.uniform(0.16, 0.26), R * rnd.uniform(0.1, 0.18), n=10, jag=0.3)],
                 'moss' if k % 2 else 'mossD', (0, 0, 1))
        for k in range(10 if R > 3 else 5):           # leaves washed in
            cx, cy = rnd.uniform(-R * 0.8, R * 0.8), rnd.uniform(-R * 0.8, R * 0.8)
            a = rnd.uniform(0, 6.28)
            poly(m, [(cx + math.cos(a) * 0.09, cy + math.sin(a) * 0.09, 0.0415), (cx + math.cos(a + 2.4) * 0.05, cy + math.sin(a + 2.4) * 0.05, 0.0415),
                     (cx + math.cos(a + 3.9) * 0.05, cy + math.sin(a + 3.9) * 0.05, 0.0415)], ('leafD', 'bark', 'leaf')[k % 3], (0, 0, 1))
        make(name, m, ao)
    # debris drift
    m = new(pal)
    m.parent = Matrix.Translation((0.0, 0.0, LIFT))
    rnd = random.Random(53)
    poly(m, [(x, y, 0.005) for x, y in B.blob_pts(rnd, 0.0, 0.0, 1.6, 0.75, n=16, jag=0.18)], 'dust', (0, 0, 1))   # kept inside its 4 x 2 cells
    poly(m, [(x, y, 0.0085) for x, y in B.blob_pts(rnd, 0.2, 0.15, 1.2, 0.5, n=12, jag=0.25)], 'dustD', (0, 0, 1))
    for k in range(12):
        B.chunk(m, rnd, rnd.uniform(-1.6, 1.6), rnd.uniform(-0.6, 0.6), 0.0, rnd.uniform(0.05, 0.13), ('concD', 'conc', 'plasterR', 'creamD')[k % 4])
    for k in range(3):
        x, y = rnd.uniform(-1.4, 1.4), rnd.uniform(-0.5, 0.5)
        m.bx(x - 0.1, x + 0.1, y - 0.05, y + 0.05, 0.0, 0.06, 'brick', hull='none')
    X.tube(m, [(-1.2, -0.3, 0.02), (-0.4, -0.15, 0.03), (0.1, 0.2, 0.025)], 0.008, 'rustD', seg=4, ink=False)
    make('Debris', m, ao)
    # the painted outline of a test bay (8 x 6), worn
    m = new(pal)
    m.parent = Matrix.Translation((0.0, 0.0, LIFT))
    rnd = random.Random(54)
    q = []
    for (a, b, horiz, fixed) in ((-3.9, 3.9, True, -2.9), (-3.9, 3.9, True, 2.9), (-2.9, 2.9, False, -3.9), (-2.9, 2.9, False, 3.9)):
        t = a
        while t < b - 0.1:
            L = min(0.6, b - t)
            if rnd.random() > 0.18:          # a dash worn away now and then
                if horiz:
                    q.append((t, t + L, fixed - 0.06, fixed + 0.06))
                else:
                    q.append((fixed - 0.06, fixed + 0.06, t, t + L))
            t += 0.9
    for (x0, x1, y0, y1) in q:
        flat_z(m, x0, x1, y0, y1, 0.006 if x1 - x0 > y1 - y0 else 0.0095, 'hazY')   # the long sides under the short ones
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = sorted((sx * 3.75, sx * 3.25))
            y0, y1 = sorted((sy * 2.75, sy * 2.62))
            flat_z(m, x0, x1, y0, y1, 0.0095, 'hazY')
            x0, x1 = sorted((sx * 3.75, sx * 3.62))
            y0, y1 = sorted((sy * 2.62, sy * 2.2))
            flat_z(m, x0, x1, y0, y1, 0.0095, 'hazY')
    txt(m, 'TEST AREA', 0.42, 0.0, -2.35, 0.0095, 'hazY', face='up', font='display')
    txt(m, '12', 1.1, 0.0, 0.6, 0.0095, 'hazY', face='up', font='display')
    for k in range(4):                     # scuffs worn through the paint
        B.patch_z(m, rnd, rnd.uniform(-1.5, 1.5), rnd.uniform(0.5, 1.6), 0.013 + 0.003 * k, 0.3, 0.15, 'conc')
    make('TestBayLine', m, ao)
    # broken panels round an open cable trench (4 x 2)
    m = new(pal)
    m.parent = Matrix.Translation((0.0, 0.0, LIFT))
    rnd = random.Random(55)
    flat_z(m, -1.95, 1.95, -0.3, 0.3, 0.004, 'black')
    for s in (-1, 1):                      # the steel edge angles
        y0, y1 = sorted((s * 0.3, s * 0.36))
        m.bx(-1.95, 1.95, y0, y1, 0.0, 0.016, 'steelD', hull='none')
    for k, (y, c) in enumerate(((-0.15, 'cable'), (-0.03, 'tealD'), (0.1, 'black'), (0.2, 'signR'))):
        X.tube(m, [(-1.95, y, 0.03), (-0.6, y + 0.03, 0.035 + 0.01 * k), (0.7, y - 0.02, 0.03), (1.6, y + 0.15, 0.05 + 0.02 * k), (1.85, y + 0.3, 0.07)],
               0.022, c, seg=5, ink=False, caps=False)
    m.bx(-1.95, -1.2, -0.3, 0.3, 0.016, 0.03, 'galv', hull='none')          # a grating left over one end
    for k in range(6):
        x = -1.9 + k * 0.12
        m.bx(x, x + 0.02, -0.29, 0.29, 0.03, 0.036, 'steelD', hull='none')
    for (y0, y1, tilt) in ((-1.0, -0.38, 3.0), (0.38, 1.0, -4.0)):    # two cracked panels, lifted a few centimetres at the trench
        x0, x1 = rnd.uniform(-1.5, -0.8), rnd.uniform(0.6, 1.4)
        lo, hi = (0.01, 0.055) if tilt > 0 else (0.055, 0.01)
        zf = lambda y: lo + (hi - lo) * (y - y0) / (y1 - y0)
        poly(m, [(x0, y0, zf(y0)), (x1, y0, zf(y0)), (x1, y1, zf(y1)), (x0, y1, zf(y1))], 'concL', (0, 0, 1))
        for (ya, xa, xb) in ((y0, x0, x1), (y1, x0, x1)):
            zz = zf(ya)
            poly(m, [(xa, ya, 0.0), (xb, ya, 0.0), (xb, ya, zz), (xa, ya, zz)], 'concD', (0, -1 if ya == y0 else 1, 0))
        for xa in (x0, x1):
            poly(m, [(xa, y0, 0.0), (xa, y1, 0.0), (xa, y1, zf(y1)), (xa, y0, zf(y0))], 'concD', (-1 if xa == x0 else 1, 0, 0))
        cx = rnd.uniform(x0 + 0.2, x1 - 0.2)    # a crack across the panel
        poly(m, [(cx - 0.02, y0 + 0.01, zf(y0 + 0.01) + 0.004), (cx + 0.02, y0 + 0.01, zf(y0 + 0.01) + 0.004),
                 (cx + 0.12, y1 - 0.01, zf(y1 - 0.01) + 0.004), (cx + 0.08, y1 - 0.01, zf(y1 - 0.01) + 0.004)], 'grime', (0, 0, 1))
    for k in range(5):
        B.chunk(m, rnd, rnd.uniform(-1.8, 1.8), rnd.choice((-1, 1)) * rnd.uniform(0.42, 0.7), 0.0, rnd.uniform(0.04, 0.08), 'concD')
    make('Trench', m, ao)
    # moss creeping in from the wall (wall at +Y)
    m = new(pal)
    rnd = random.Random(56)
    for k, c in enumerate(('mossD', 'moss', 'leafD')):
        for j in range(3):
            cx = -1.6 + j * 1.6 + rnd.uniform(-0.3, 0.3)
            depth = rnd.uniform(0.8, 1.7) * (1.0 - 0.25 * k)
            pts = [(cx - 0.7 + 0.1 * k, 0.99)] + [(cx + math.cos(a) * 0.65 * (1 - 0.2 * k), 0.99 - depth * math.sin(a) * rnd.uniform(0.7, 1.0))
                                                    for a in [i / 8 * math.pi for i in range(1, 8)]][::-1] + [(cx + 0.7 - 0.1 * k, 0.99)]
            poly(m, [(max(-1.99, min(1.99, x)), y, 0.016 + 0.0035 * k + 0.0105 * j) for x, y in pts], c, (0, 0, 1))   # over the walls' own floor moss
    for k in range(7):
        B.tuft(m, rnd, rnd.uniform(-1.8, 1.8), rnd.uniform(0.6, 0.92), 0.0, rnd.uniform(0.12, 0.28), cols=('leaf', 'leafD', 'moss'), n=5, w=0.04)
    make('MossEdge', m, ao)
