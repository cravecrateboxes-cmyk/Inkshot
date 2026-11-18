"""kit-oilrig props: wellhead trees, pumps on skids, a vertical vessel with its ladder and platform, the low pipe
runs (feed, middle, return pieces), cargo containers and a cargo basket, gas bottle racks, drums on spill pallets,
crates, IBC totes, hose reels, fire monitors, cable drums and the helifuel skid (see or_base.py). Every prop is
built of real sub-parts (flanges, handwheels, rims, frames, slings) in two or three variants."""
import math

import nk_lib as N
from nk_lib import pipe, flange, valve_wheel, gauge, drum, crate, gas_bottle, cable_drum, railing, ladder, obox, i_beam, frame_board
from or_base import kit, RAIL

TAU = N.TAU


# ================================================================ wellhead tree [2, 2]
def wellhead(k, seed):
    rnd = N.seeded(seed)
    k.cylz(0, 0, 0.0, 0.45, 0.36, 'steelD', seg=16)
    flange(k, (0, 0, 0.45), (0, 0, 1), 0.3, 'steel', bolt_c='galvD', nb=8, seg=16)
    body = 'pipeY'
    # tubing head spool, master valves (lower and upper) with their handwheels, the cross with wing valves
    k.cylz(0, 0, 0.47, 0.75, 0.24, body, seg=16)
    k.cylz(0, 0, 0.75, 1.0, 0.2, body, seg=12)
    z = 1.0
    for i in range(1):
        flange(k, (0, 0, z + 0.02), (0, 0, 1), 0.17, 'steel', bolt_c='galvD', nb=6)
        k.bb(-0.2, 0.2, -0.18, 0.18, z + 0.04, z + 0.36, body)
        k.tube((0.2, 0, z + 0.2), (0.42, 0, z + 0.2), 0.035, 'steel', seg=8)
        valve_wheel(k, (0.44, 0, z + 0.2), (1, 0, 0), 0.16 - i * 0.02, 'redP')
        z += 0.4
    flange(k, (0, 0, z + 0.02), (0, 0, 1), 0.17, 'steel', bolt_c='galvD', nb=6)
    k.bb(-0.22, 0.22, -0.22, 0.22, z + 0.04, z + 0.4, body)
    for s in (-1, 1):
        k.tube((0, s * 0.22, z + 0.22), (0, s * 0.42, z + 0.22), 0.1, body, seg=12)
        flange(k, (0, s * 0.44, z + 0.22), (0, 1, 0), 0.1, 'steel', bolt_c='galvD')
        k.bb(-0.16, 0.16, s * 0.46 - 0.14, s * 0.46 + 0.14, z + 0.06, z + 0.38, body) if s < 0 else k.bb(-0.16, 0.16, 0.32, 0.6, z + 0.06, z + 0.38, body)
        if s > 0:
            valve_wheel(k, (0, s * 0.46, z + 0.47), (0, 0, 1), 0.13, 'redP')
    # the flowline: out of the east wing, down to the deck and away along it
    pipe(k, [(0, 0.6, z + 0.22), (0, 0.85, z + 0.22), (0, 0.85, 0.22), (0, 0.97, 0.22)], 0.07, 'steel', fc='steelD', bolt_c='galvD', seg=10)
    k.bb(-0.08, 0.08, 0.78, 0.92, 0.0, 0.14, 'steelD')
    # swab valve, the tree cap with its pressure gauge, a tag plate
    z += 0.42
    flange(k, (0, 0, z), (0, 0, 1), 0.14, 'steel', bolt_c='galvD', nb=6)
    k.bb(-0.16, 0.16, -0.16, 0.16, z + 0.02, z + 0.3, body)
    k.cylz(0, 0, z + 0.3, z + 0.5, 0.12, 'steel', seg=12)
    k.tube((0, 0, z + 0.5), (0, 0, z + 0.62), 0.02, 'steel', seg=6, ink=False)
    gauge(k, 0.0, z + 0.7, 0.04, 0.07, 'steelD', 'paperW', 'redP')
    k.bx(-0.13, 0.13, -0.226, -0.222, 0.9, 1.02, 'paperW', ink=False)
    k.text('W-%02d' % (seed % 17 + 3), 0.07, 0.0, -0.229, 0.92, 'ink', font='display', shadow=None)
    k.col(-0.45, 0.45, -0.45, 0.6, 0.0, z + 0.6)


def well_slot(k, seed):
    """the well slot under a tree (placed with it): the grating round the conductor, its kerbs"""
    N.grating(k, -0.95, 0.95, -0.95, 0.95, 0.03, 'steelD', 'grate', pitch=0.14, along='x')
    k.bb(-0.98, 0.98, -0.98, -0.9, 0.0, 0.12, 'hazY')
    k.bb(-0.98, 0.98, 0.9, 0.98, 0.0, 0.12, 'hazY')
    for s in (-1, 1):
        for i in range(4):
            k.bx(-0.9 + i * 0.5, -0.7 + i * 0.5, s * 0.94 - 0.042, s * 0.94 + 0.042, 0.122, 0.126, 'hazK', ink=False)
    k.col(-0.98, 0.98, -0.98, -0.9, 0.0, 0.12)
    k.col(-0.98, 0.98, 0.9, 0.98, 0.0, 0.12)


# ================================================================ pump skid [3, 2]
def pump(k, seed):
    # skid: two channel rails and cross members, a drip tray
    for s in (-1, 1):
        i_beam(k, (-1.4, s * 0.7, 0.1), (1.4, s * 0.7, 0.1), 0.2, 0.12, 'orangeD', up=(0, 0, 1))
    k.bb(-1.36, 1.36, -0.62, 0.62, 0.02, 0.06, 'steelD')
    k.bb(-1.3, 1.3, -0.56, 0.56, 0.06, 0.2, 'steelD')
    # motor: frame, finned body, end bell, terminal box, lifting eyes
    k.bb(-1.2, -0.1, -0.36, 0.36, 0.2, 0.36, 'greenD')
    k.tube((-1.15, 0, 0.72), (-0.25, 0, 0.72), 0.36, 'greenP', seg=16)
    for i in range(4):
        x = -1.0 + i * 0.22
        k.tube((x - 0.015, 0, 0.72), (x + 0.015, 0, 0.72), 0.385, 'greenD', seg=16, ink=False)
    N.dome(k, (-1.15, 0, 0.72), (-1, 0, 0), 0.3, 0.12, 'greenD', seg=14)
    k.bb(-0.86, -0.5, -0.24, 0.24, 1.07, 1.3, 'greenP')
    k.bx(-0.8, -0.56, -0.245, -0.241, 1.12, 1.24, 'paperW', ink=False)
    for x in (-0.95, -0.4):
        k.tube((x, 0, 1.08), (x, 0, 1.18), 0.035, 'steel', seg=6, ink=False)
    # coupling guard: a yellow half drum
    k.prism([(r * math.cos(a), 0.72 + r * math.sin(a)) for (r, a) in [(0.3, math.pi * i / 6 - math.pi / 12) for i in range(-1, 8)]] + [(0.3, 0.42)],
            -0.25, 0.15, 'hazY', axis='x')
    # pump: bearing frame, the volute casing, suction (end) and discharge (top) nozzles with flanged pipes
    k.bb(0.15, 0.55, -0.24, 0.24, 0.2, 0.62, 'blueD')
    k.tube((0.55, 0, 0.72), (0.95, 0, 0.72), 0.42, 'blueP', seg=14)
    k.tube((0.62, 0, 0.72), (0.66, 0, 0.72), 0.45, 'blueD', seg=14, ink=False)
    k.tube((0.84, 0, 0.72), (0.88, 0, 0.72), 0.45, 'blueD', seg=14, ink=False)
    pipe(k, [(0.95, 0, 0.72), (1.45, 0, 0.72)], 0.14, 'steel', fc='steelD', bolt_c='galvD')
    pipe(k, [(0.75, -0.2, 1.1), (0.75, -0.2, 1.55), (0.75, 0.95, 1.55)], 0.12, 'steel', fc='steelD', bolt_c='galvD')
    k.tube((0.75, -0.2, 1.0), (0.75, -0.2, 1.12), 0.15, 'blueP', seg=12)
    valve_wheel(k, (0.75, 0.35, 1.85), (0, 0, 1), 0.14, 'redP')
    k.tube((0.75, 0.35, 1.67), (0.75, 0.35, 1.84), 0.03, 'steel', seg=6)
    k.bb(0.62, 0.88, 0.22, 0.48, 1.42, 1.7, 'redP')
    gauge(k, 0.55, 1.35, -0.2, 0.06, 'steelD', 'paperW', 'redP')
    k.tube((0.55, -0.16, 1.35), (0.55, -0.16, 1.12), 0.012, 'steel', seg=5, ink=False)
    k.text('P-%d0%d' % (1 + seed % 3, 1 + seed % 7), 0.08, 0.75, -0.425, 0.6, 'paperW', font='display')
    k.col(-1.45, 1.5, -0.75, 0.75, 0.0, 1.2)
    k.col(0.55, 0.95, -0.35, 0.95, 1.2, 1.7)


# ================================================================ vertical vessel [3, 3]
def vtank(k, seed):
    R = 1.1
    tag = 'V-%d' % (201 + seed % 9)
    k.bb(-1.3, 1.3, -1.3, 1.3, 0.0, 0.08, 'steelD')
    for a in range(4):
        ang = a * math.pi / 2 + math.pi / 4
        x, y = math.cos(ang) * 0.95, math.sin(ang) * 0.95
        k.cylz(x, y, 0.08, 0.9, 0.09, 'orangeD', seg=10)
        k.bb(x - 0.16, x + 0.16, y - 0.16, y + 0.16, 0.08, 0.12, 'steelD')
    k.cylz(0, 0, 0.8, 4.0, R, 'clad', seg=14)
    N.dome(k, (0, 0, 0.82), (0, 0, -1), R * 0.995, R * 0.3, 'clad', seg=16)
    N.dome(k, (0, 0, 4.0), (0, 0, 1), R * 0.995, R * 0.38, 'clad', seg=16)
    for z in (1.6, 3.2):
        k.cylz(0, 0, z - 0.03, z + 0.03, R + 0.012, 'cladS', seg=14, bevel=False, ink=False)
    k.cylz(0, 0, 2.1, 2.7, R + 0.006, 'blueP', seg=14, bevel=False, ink=False)
    N.ib_text.draw(k, tag, 0.0, -R - 0.012, 2.25, 0.3, 'paperW', face='y-', font='display', shadow='ink')
    k.col(-1.3, 1.3, -1.3, 1.3, 0.0, 4.4)


def vtank_top(k, seed):
    """the vessel's fittings (placed with it): nozzles with flanges, the manway, the level gauge, the ladder, the top
    platform with its rail and the outlet pipe"""
    R = 1.1
    for (z, ang, r) in ((1.2, 0.3, 0.12), (3.6, 2.2, 0.1), (2.0, 3.8, 0.09)):
        d = (math.cos(ang), math.sin(ang), 0)
        p0 = (d[0] * R * 0.95, d[1] * R * 0.95, z)
        p1 = (d[0] * (R + 0.32), d[1] * (R + 0.32), z)
        k.tube(p0, p1, r, 'clad', seg=12)
        flange(k, p1, d, r, 'steel', bolt_c='galvD')
    md = (math.cos(5.2), math.sin(5.2), 0)
    k.tube((md[0] * R * 0.95, md[1] * R * 0.95, 1.6), (md[0] * (R + 0.2), md[1] * (R + 0.2), 1.6), 0.28, 'clad', seg=16)
    flange(k, (md[0] * (R + 0.22), md[1] * (R + 0.22), 1.6), md, 0.24, 'steel', bolt_c='galvD', nb=10, seg=16)
    lx, ly = math.cos(4.5) * (R + 0.18), math.sin(4.5) * (R + 0.18)
    for z0 in (1.0, 3.4):
        k.tube((lx, ly, z0), (lx * 0.9, ly * 0.9, z0), 0.025, 'steel', seg=6, ink=False)
    k.tube((lx, ly, 1.0), (lx, ly, 3.4), 0.035, 'steel', seg=8)
    k.tube((lx, ly - 0.0, 1.3), (lx, ly - 0.0, 3.1), 0.022, 'glassL', seg=8, ink=False)
    with k.at(0, -R - 0.02, 0, 0):
        ladder(k, 0.62, 0.0, 0.1, 4.5, 'hazY', cage=False)
    k.cylz(0, 0, 4.35, 4.42, 1.25, 'grate', seg=16)
    for i in range(8):
        a0, a1 = i / 8 * TAU, (i + 1) / 8 * TAU
        p0 = (math.cos(a0) * 1.22, math.sin(a0) * 1.22, 4.42)
        p1 = (math.cos(a1) * 1.22, math.sin(a1) * 1.22, 4.42)
        k.tube(p0, (p0[0], p0[1], 4.42 + RAIL), 0.022, 'hazY', seg=6)
        k.tube((p0[0], p0[1], 4.42 + RAIL), (p1[0], p1[1], 4.42 + RAIL), 0.024, 'hazY', seg=6)
        k.tube((p0[0], p0[1], 4.42 + RAIL * 0.5), (p1[0], p1[1], 4.42 + RAIL * 0.5), 0.018, 'hazY', seg=6)
    pipe(k, [(0, 0, 4.35), (0, 0, 4.9), (0.6, 0, 4.9)], 0.1, 'steel', fc='steelD', bolt_c='galvD')


# ================================================================ pipe runs [2, 1] (feed / middle / return)
PIPES = [(-0.3, 0.42, 0.13, 'pipeY'), (0.04, 0.4, 0.11, 'pipeG'), (0.3, 0.38, 0.09, 'steel'), (0.06, 0.78, 0.07, 'pipeB')]


def pipes(k, portal=True):
    """2 m of a pipe-rack run along X (flanged spools, a flange pair at every joint): the low tier on its sleepers
    (four lines, a valve on the yellow line), and over it the rack's portal (two posts on the sleepers, a cross beam
    at 2.5 m) carrying a cable tray and two more lines, so a run of them reads as the platform's pipe rack"""
    for x in (-0.55, 0.55):
        i_beam(k, (x, -0.48, 0.2), (x, 0.48, 0.2), 0.16, 0.12, 'orangeD', up=(0, 0, 1))
        for s_ in (-1, 1):
            k.bx(x - 0.06, x + 0.06, s_ * 0.42 - 0.06, s_ * 0.42 + 0.06, 0.0, 0.12, 'steelD', ink=False)
    for (y, z, r, c) in PIPES[:3]:
        k.tube((-0.97, y, z), (0.97, y, z), r, c, seg=8, caps=True)
        for xf in (-0.985, 0.985):
            k.tube((xf - 0.015, y, z), (xf + 0.015, y, z), r * 1.5, 'steelD', seg=6, ink=False)
    # the rack portal on the east sleeper: two posts, the cross beam, the upper tier and the cable tray
    x = 0.55
    if portal:     # a bent every few metres (Pipes_R); the modules between carry the tier on to it
        for yy in (-0.42, 0.42):
            k.bb(x - 0.06, x + 0.06, yy - 0.06, yy + 0.06, 0.28, 2.6, 'orangeD')
        i_beam(k, (x, -0.5, 2.62), (x, 0.5, 2.62), 0.16, 0.12, 'orangeD', up=(0, 0, 1))
    for (y, r, c) in ((-0.25, 0.1, 'pipeB'), (0.05, 0.08, 'steel')):
        k.tube((-0.985, y, 2.8 + r), (0.985, y, 2.8 + r), r, c, seg=6, caps=True)
    k.bb(-0.985, 0.985, 0.18, 0.46, 2.71, 2.74, 'galvD')
    for yy in (0.18, 0.46):
        k.bx(-0.985, 0.985, yy - 0.006, yy + 0.006, 2.74, 2.82, 'galv', ink=False)
    for i in range(2):
        k.tube((-0.95, 0.27 + i * 0.12, 2.77), (0.95, 0.27 + i * 0.12, 2.77), 0.03, ('ink', 'orangeD')[i], seg=4, ink=False)
    k.bb(-0.2, -0.08, -0.38, -0.22, 0.47, 0.6, 'redP')
    N.valve_wheel(k, (-0.14, -0.3, 0.66), (0, 0, 1), 0.08, 'redP')
    k.col(-1.0, 1.0, -0.48, 0.48, 0.0, 0.9)


# ================================================================ cargo container [3, 6] and basket
def container(k, open_top=False, seed=0):
    L, W, Ht = 5.9, 2.4, (1.1 if open_top else 2.55)
    c, cd = 'redP', 'redD'
    # base frame, corner posts and castings, top rails
    k.bb(-L / 2, L / 2, -W / 2, W / 2, 0.0, 0.16, cd)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.bb(sx * L / 2 - (0.16 if sx > 0 else 0), sx * L / 2 + (0.0 if sx > 0 else 0.16), sy * W / 2 - (0.16 if sy > 0 else 0),
                 sy * W / 2 + (0.0 if sy > 0 else 0.16), 0.0, Ht, cd)
    for sy in (-1, 1):
        k.bb(-L / 2 + 0.16, L / 2 - 0.16, sy * W / 2 - 0.08, sy * W / 2 + 0.08, Ht - 0.14, Ht, cd)
    # corrugated side walls (both long sides)
    n = 8
    for sy in (-1, 1):
        y = sy * (W / 2 - 0.06)
        for i in range(n):
            x0 = -L / 2 + 0.16 + i * (L - 0.32) / n
            x1 = x0 + (L - 0.32) / n
            d = 0.035 if i % 2 else 0.0
            k.bx(x0, x1 - 0.002, y - 0.02 + sy * d - (0.02 if sy < 0 else 0), y + sy * d + (0.0 if sy < 0 else 0.02), 0.16, Ht - 0.14, c if i % 2 else cd, ink=(i % 2 == 1))
    if not open_top:
        k.bb(-L / 2 + 0.16, L / 2 - 0.16, -W / 2 + 0.06, W / 2 - 0.06, Ht - 0.08, Ht - 0.02, cd)
        # door end (+X): two leaves, four locking bars with cams and handles, the seal line
        x = L / 2 - 0.02
        k.bb(x - 0.06, x, -W / 2 + 0.16, W / 2 - 0.16, 0.16, Ht - 0.14, c)
        k.bx(x - 0.002, x + 0.003, -0.006, 0.006, 0.2, Ht - 0.18, 'ink', ink=False)
        for yy in (-0.8, -0.35, 0.35, 0.8):
            k.tube((x + 0.04, yy, 0.22), (x + 0.04, yy, Ht - 0.2), 0.024, 'galv', seg=8)
            for zz in (0.24, Ht - 0.22):
                k.bx(x + 0.001, x + 0.07, yy - 0.04, yy + 0.04, zz - 0.04, zz + 0.04, 'galvD', ink=False)
            k.bx(x + 0.04, x + 0.075, yy - 0.012, yy + 0.16, 1.1, 1.16, 'galv', ink=False)
        # front end (-X): ribbed end wall
        for i in range(5):
            y0 = -W / 2 + 0.16 + i * (W - 0.32) / 5
            k.bx(-L / 2 + 0.02, -L / 2 + 0.06 + (0.03 if i % 2 else 0), y0, y0 + (W - 0.32) / 5 - 0.002, 0.16, Ht - 0.14, c if i % 2 else cd)
        # the sling set lying on the roof: four legs to the padeyes, the master link on top
        mx, my, mz = 0.0, 0.0, Ht + 0.05
        for sx in (-1, 1):
            for sy in (-1, 1):
                pe = (sx * (L / 2 - 0.25), sy * (W / 2 - 0.25), Ht + 0.04)
                k.bx(pe[0] - 0.06, pe[0] + 0.06, pe[1] - 0.02, pe[1] + 0.02, Ht - 0.02, Ht + 0.12, 'galvD', ink=False)
                k.tube((pe[0], pe[1], Ht + 0.06), (mx + sx * 0.12, my + sy * 0.05, mz), 0.016, 'galv', seg=5)
        k.tube((-0.14, 0, mz + 0.02), (0.14, 0, mz + 0.02), 0.04, 'hazY', seg=8)
        # markings: the stencil and the operator's mark on both sides
        for sy in (-1, 1):
            y = sy * (W / 2 + 0.002)
            face = 'y+' if sy > 0 else 'y-'
            N.ib_text.draw(k, 'KB-A %03d' % (214 + seed), -1.4, y + sy * 0.02, 1.55, 0.36, 'paperW', face=face, font='display', shadow='ink')
            k.bb(1.05, 2.15, sy * (W / 2 + 0.03) - 0.02, sy * (W / 2 + 0.03) + 0.02, 1.0, 1.9, 'paperW')
            k.bx(1.12, 2.08, sy * (W / 2 + 0.056) - 0.004, sy * (W / 2 + 0.056) + 0.004, 1.06, 1.18, 'hazY', ink=False)
    else:
        # an open-top basket: drill pipe joints lashed with straps, sacks at one end
        k.bb(-L / 2 + 0.16, L / 2 - 0.16, -W / 2 + 0.1, W / 2 - 0.1, 0.16, 0.2, 'steelD')
        for i in range(2):
            for j in range(4 - i):
                y = -0.6 + j * 0.34 + i * 0.17
                k.tube((-2.6, y, 0.35 + i * 0.28), (2.2, y, 0.35 + i * 0.28), 0.14, ['pipeG', 'steel', 'pipeY'][(i + j) % 3], seg=8)
        for x in (-1.6, 0.6):
            k.bx(x - 0.03, x + 0.03, -0.9, 0.9, 1.06, 1.1, 'orange', ink=False)
        rnd = N.seeded(seed + 5)
        for (x, y) in ((2.55, -0.4), (2.55, 0.4)):
            N.sack(k, rnd, x, y, 0.2, 0.22, 0.26, 0.24, 'paperW', tie='rope')
        for sy in (-1, 1):
            N.ib_text.draw(k, 'KB-A B%02d' % (7 + seed), 0.0, sy * (W / 2 + 0.03), 0.42, 0.3, 'paperW', face='y+' if sy > 0 else 'y-', font='display', shadow='ink')
    k.col(-L / 2, L / 2, -W / 2, W / 2, 0.0, Ht)


# ================================================================ gas bottle rack [2, 1]
def gas_rack(k, seed):
    k.bb(-0.95, 0.95, -0.45, 0.45, 0.0, 0.08, 'galvD')
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.bb(sx * 0.92 - 0.04, sx * 0.92 + 0.04, sy * 0.42 - 0.04, sy * 0.42 + 0.04, 0.0, 1.9, 'galv')
    k.bb(-0.98, 0.98, -0.5, 0.5, 1.9, 1.96, 'galvD')
    for z in (0.5, 1.2):
        k.tube((-0.92, -0.44, z), (0.92, -0.44, z), 0.02, 'galv', seg=6)
        k.tube((-0.92, 0.44, z), (0.92, 0.44, z), 0.02, 'galv', seg=6)
    cols = [('steelL', 'blueP'), ('greenP', 'greenD'), ('steelL', 'redP'), ('hazK', 'hazY'), ('steelL', 'blueP'), ('greenP', 'greenD')]
    for i in range(4):
        x = -0.6 + i * 0.4
        body, band = cols[(i + seed) % len(cols)]
        N.gas_bottle(k, x, 0.0 + (0.08 if i % 2 else -0.06), 0.08, 0.12, 1.35, body, 'steelD', band=band)
    for z in (0.9, 1.4):
        k.tube((-0.88, -0.3, z), (0.88, -0.3, z), 0.01, 'galvD', seg=4, ink=False)
    yb = frame_board(k, -0.3, 0.3, 1.5, 1.8, -0.46, 'paperW', 'redP', d=0.012, bw=0.025)
    N.shape(k, [(-0.24, 1.56), (-0.06, 1.56), (-0.15, 1.74)], 'hazY', yb, lit='flameW', dark='orange')
    N.shape(k, [(-0.17, 1.6), (-0.13, 1.6), (-0.15, 1.69)], 'ink', yb - 0.009, ink=None)
    k.text('FLAMMABLE GAS', 0.05, 0.08, yb - 0.006, 1.63, 'redD', font='display', maxw=0.3)
    k.col(-0.98, 0.98, -0.5, 0.5, 0.0, 1.96)


# ================================================================ drums, crates, totes, reels, monitors
def drums(k, v):
    rnd = N.seeded(31 + v)
    # yellow spill pallet: a sump tub with a grid deck
    k.bb(-0.48, 0.48, -0.48, 0.48, 0.0, 0.16, 'hazY')
    for i in range(6):
        y = -0.42 + i * 0.168
        k.bx(-0.44, 0.44, y - 0.012, y + 0.012, 0.16, 0.18, 'orangeD', ink=False)
    paints = [('blueP', 'blueD'), ('redP', 'redD'), ('greenP', 'greenD'), ('steel', 'steelD'), ('hazY', 'orangeD')]
    spots = [[(-0.22, -0.2), (0.22, -0.18), (0.0, 0.22)], [(-0.22, -0.2), (0.2, 0.2)], [(-0.21, 0.0), (0.22, -0.2), (0.22, 0.22)]][v]
    for i, (x, y) in enumerate(spots):
        c, cd = paints[(i + v * 2) % len(paints)]
        drum(k, x, y, 0.18, 0.2, 0.86 - rnd.uniform(0, 0.04), c, rim=cd, label='label' if i % 2 == 0 else None, seg=10)
    if v == 1:
        k.tube((0.0, 0.46, 0.95), (0.0, 0.46, 0.18), 0.012, 'galvD', seg=4, ink=False)
        N.bucket(k, 0.22, -0.2, 1.05, 0.12, 0.2, 'hazY', 'orangeD', handle='steel')
    k.col(-0.48, 0.48, -0.48, 0.48, 0.0, 1.06)


def crates(k, v):
    if v == 0:
        crate(k, -0.46, 0.46, -0.4, 0.4, 0.0, 0.78, 'wood', 'woodD', strap='galvD', word='FRAGILE')
        crate(k, -0.3, 0.32, -0.28, 0.3, 0.78, 1.16, 'wood', 'woodD', word=None)
    else:
        crate(k, -0.47, 0.47, -0.3, 0.3, 0.0, 0.5, 'wood', 'woodD', strap='galvD', word='SPARES')
        # a steel toolbox with a handle on top
        k.bb(-0.32, 0.28, -0.18, 0.12, 0.5, 0.76, 'redP')
        k.bb(-0.33, 0.29, -0.19, 0.13, 0.74, 0.79, 'redD')
        k.tube((-0.14, -0.03, 0.82), (0.1, -0.03, 0.82), 0.015, 'steelD', seg=6)
        for x in (-0.14, 0.1):
            k.tube((x, -0.03, 0.79), (x, -0.03, 0.82), 0.012, 'steelD', seg=6, ink=False)
        k.bx(-0.06, 0.02, -0.194, -0.19, 0.62, 0.68, 'chrome', ink=False)
        N.hose_coil(k, 0.3, 0.2, 0.5, 0.14, 'rope', turns=2, tube=0.018)
    k.col(-0.47, 0.47, -0.4, 0.4, 0.0, 1.16 if v == 0 else 0.8)


def tote(k, seed):
    """an IBC tote: a pallet base, the white tank with a cap and a bottom valve, the galvanised cage bars"""
    k.bb(-0.48, 0.48, -0.42, 0.42, 0.0, 0.14, 'steelD')
    for x in (-0.4, 0.0, 0.4):
        k.bx(x - 0.04, x + 0.04, -0.424, 0.424, 0.02, 0.12, 'galvD', ink=False)
    k.bb(-0.44, 0.44, -0.38, 0.38, 0.14, 1.04, 'paperW')
    k.bx(-0.43, 0.43, -0.384, -0.38, 0.2, 0.62, 'label', ink=False)
    k.cylz(0.0, 0.0, 1.04, 1.1, 0.12, 'blueP', seg=12)
    k.tube((0.0, -0.38, 0.22), (0.0, -0.48, 0.22), 0.04, 'steelD', seg=8)
    k.bb(-0.06, 0.06, -0.5, -0.46, 0.17, 0.27, 'hazK')
    for i in range(5):
        x = -0.45 + i * 0.225
        k.tube((x, -0.39, 0.14), (x, -0.39, 1.06), 0.012, 'galv', seg=5)
        k.tube((x, 0.39, 0.14), (x, 0.39, 1.06), 0.012, 'galv', seg=5)
    for z in (0.5, 1.06):
        for s in (-1, 1):
            k.tube((-0.45, s * 0.39, z), (0.45, s * 0.39, z), 0.012, 'galv', seg=5)
            k.tube((s * 0.45, -0.39, z), (s * 0.45, 0.39, z), 0.012, 'galv', seg=5)
    k.text('MEG', 0.14, 0.0, -0.386, 0.42, 'blueD', font='display', shadow=None)
    k.col(-0.48, 0.48, -0.48, 0.42, 0.0, 1.1)


def hose_reel(k, seed):
    k.bb(-0.4, 0.4, -0.3, 0.3, 0.0, 0.06, 'steelD')
    for s in (-1, 1):
        obox(k, (s * 0.32, 0, 0.06), (s * 0.32, 0, 1.1), 0.08, 0.08, 'redD')
    for s in (-1, 1):
        k.tube((s * 0.3 - 0.015, 0, 0.75), (s * 0.3 + 0.015, 0, 0.75), 0.42, 'redP', seg=16)
    k.tube((-0.29, 0, 0.75), (0.29, 0, 0.75), 0.33, 'redD', seg=16)
    k.tube((-0.27, 0, 0.75), (0.27, 0, 0.75), 0.355, 'rubber', seg=16, ink=False)
    k.tube((-0.4, 0, 0.75), (0.4, 0, 0.75), 0.05, 'steel', seg=8)
    valve_wheel(k, (0.44, 0, 0.75), (1, 0, 0), 0.1, 'steelD', spokes=3)
    k.tube((0.0, -0.36, 0.5), (0.0, -0.42, 0.1), 0.035, 'rubber', seg=8)
    k.tube((0.0, -0.42, 0.1), (0.3, -0.44, 0.06), 0.035, 'rubber', seg=8)
    k.tube((0.3, -0.44, 0.06), (0.42, -0.44, 0.06), 0.05, 'brass', seg=8, r2=0.03)
    k.col(-0.44, 0.44, -0.44, 0.44, 0.0, 1.17)


def fire_monitor(k, seed):
    k.cylz(0, 0, 0.0, 0.08, 0.3, 'steelD', seg=14)
    k.cylz(0, 0, 0.08, 1.0, 0.1, 'redP', seg=12)
    flange(k, (0, 0, 0.6), (0, 0, 1), 0.1, 'redD', bolt_c='galvD')
    valve_wheel(k, (0.0, -0.25, 0.4), (0, -1, 0), 0.14, 'redD')
    k.tube((0, -0.1, 0.4), (0, -0.23, 0.4), 0.03, 'steel', seg=6)
    k.sph(0, 0, 1.05, 0.12, 'redP', seg=(12, 6))
    pipe(k, [(0, 0, 1.1), (0, 0, 1.25), (0, -0.25, 1.4), (0, -0.7, 1.46)], 0.07, 'redP', fc='redD', seg=10, flanges=False)
    k.tube((0, -0.7, 1.46), (0, -0.92, 1.48), 0.07, 'chrome', seg=10, r2=0.045)
    k.tube((0.0, -0.3, 1.42), (0.18, -0.3, 1.62), 0.02, 'steel', seg=6)
    k.sph(0.18, -0.3, 1.62, 0.035, 'hazK', seg=(8, 4))
    k.col(-0.3, 0.3, -0.3, 0.3, 0.0, 1.2)


def cable_reel(k, seed):
    cable_drum(k, 0.0, 0.0, 0.0, 0.48, 0.6, 'wood', 'woodD', 'rubber' if seed % 2 else 'hazK')
    k.bb(-0.45, 0.45, -0.5, -0.38, 0.0, 0.1, 'woodD')
    k.bb(-0.45, 0.45, 0.38, 0.5, 0.0, 0.1, 'woodD')
    k.col(-0.42, 0.42, -0.48, 0.48, 0.0, 0.96)


# ================================================================ helifuel skid [3, 2]
def fuel_skid(k, seed):
    k.bb(-1.45, 1.45, -0.95, 0.95, 0.0, 0.14, 'steelD')
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.bb(sx * 1.4 - 0.06, sx * 1.4 + 0.06, sy * 0.9 - 0.06, sy * 0.9 + 0.06, 0.14, 2.1, 'orangeD')
    for sy in (-1, 1):
        k.bb(-1.45, 1.45, sy * 0.9 - 0.07, sy * 0.9 + 0.07, 2.1, 2.22, 'orangeD')
    k.tube((-1.3, 0.1, 1.0), (0.6, 0.1, 1.0), 0.72, 'paperW', seg=16)
    for x in (-1.3, 0.6):
        N.dome(k, (x, 0.1, 1.0), (1 if x > 0 else -1, 0, 0), 0.715, 0.2, 'paperW', seg=20, rings=3)
    for x in (-0.9, 0.2):
        k.bx(x - 0.06, x + 0.06, -0.6, 0.8, 0.14, 0.4, 'steelD')
    k.tube((-0.55, 0.1, 1.0), (-0.45, 0.1, 1.0), 0.735, 'redP', seg=16, ink=False)
    N.ib_text.draw(k, 'JET A-1', -0.4, -0.63, 0.9, 0.24, 'ink', face='y-', font='display', shadow=None)
    # pump cabinet with its hose reel and nozzle, the earthing reel, gauges
    k.bb(0.75, 1.35, -0.6, 0.6, 0.14, 1.75, 'redP')
    k.bx(0.8, 1.3, -0.604, -0.6, 0.4, 1.6, 'redD', ink=False)
    gauge(k, 1.05, 1.35, -0.606, 0.07, 'steelD', 'paperW', 'ink')
    k.bx(0.9, 1.2, -0.61, -0.606, 0.9, 1.1, 'screen', ink=False)
    k.tube((1.05, -0.6, 0.6), (1.05, -0.75, 0.6), 0.25, 'steelD', seg=14)
    k.tube((0.85, -0.85, 0.35), (1.25, -0.85, 0.35), 0.03, 'rubber', seg=8)
    k.tube((1.25, -0.85, 0.35), (1.3, -0.9, 0.2), 0.03, 'chrome', seg=8)
    yb = frame_board(k, -1.1, -0.2, 1.85, 2.08, -0.97, 'paperW', 'redP', d=0.015, bw=0.025)
    k.text('HELIFUEL', 0.11, -0.65, yb - 0.006, 1.92, 'redD', font='display', maxw=0.8)
    k.col(-1.45, 1.45, -0.95, 0.95, 0.0, 2.22)


# ================================================================ equipment module [6, 4]
def module(k, seed):
    """an equipment room (switch room / MCC): a cladded steel box on a skid with a roof edge and drip trim, sheet
    joints, a door in its frame with a lever and a canopy, louvred vents, an AC unit, the sign, a cable tray running
    in under the roof, a vent cowl on the roof (the cladding colour is repainted per copy by the theme)"""
    L, D, Ht = 5.8, 3.8, 3.2
    k.bb(-L / 2 - 0.05, L / 2 + 0.05, -D / 2 - 0.05, D / 2 + 0.05, 0.0, 0.18, 'steelD')
    k.bb(-L / 2, L / 2, -D / 2, D / 2, 0.18, Ht, 'blueP')
    k.bb(-L / 2 - 0.06, L / 2 + 0.06, -D / 2 - 0.06, D / 2 + 0.06, Ht, Ht + 0.16, 'blueD')
    yf = -D / 2
    for i in range(1, 6):
        x = -L / 2 + i * L / 6
        k.seam_v(x, 0.2, Ht - 0.02, yf, 'blueD', t=0.02)
        k.bx(x - 0.01, x + 0.01, D / 2 - EMB, D / 2 + 0.004, 0.2, Ht - 0.02, 'blueD', ink=False)
    for sx in (-1, 1):
        for i in range(1, 4):
            y = -D / 2 + i * D / 4
            xa = sx * (L / 2 + 0.004)
            k.bx(min(xa, sx * (L / 2 - EMB)), max(xa, sx * (L / 2 - EMB)), y - 0.01, y + 0.01, 0.2, Ht - 0.02, 'blueD', ink=False)
    # the door with its frame, lever, kick plate and canopy
    x0 = -1.6
    k.bx(x0 - 0.5, x0 + 0.5, yf - 0.03, yf + 0.004, 0.18, 2.36, 'steelD', ink=False)
    k.bb(x0 - 0.44, x0 + 0.44, yf - 0.05, yf - 0.01, 0.2, 2.3, 'steelL')
    k.bx(x0 - 0.4, x0 + 0.4, yf - 0.055, yf - 0.045, 0.24, 0.5, 'galvD', ink=False)
    k.bb(x0 + 0.24, x0 + 0.36, yf - 0.1, yf - 0.05, 1.05, 1.12, 'chrome')
    k.bb(x0 - 0.7, x0 + 0.7, yf - 0.7, yf + 0.004, 2.55, 2.65, 'steelD')
    for sx in (-1, 1):
        obox(k, (x0 + sx * 0.66, yf - 0.66, 2.56), (x0 + sx * 0.66, yf, 2.2), 0.05, 0.05, 'steelD')
    # sign, vents, the AC unit with its fan grille, the cable tray
    yb = frame_board(k, 0.1, 1.5, 2.35, 2.75, yf, 'paperW', 'redP', d=0.015, bw=0.03)
    k.text('SWITCH ROOM' if seed % 2 == 0 else 'MCC  SR-2', 0.15, 0.8, yb - 0.006, 2.48, 'redD', font='display', maxw=1.2)
    N.vent(k, 1.0, 1.2, yf, 0.8, 0.9, 'blueD', 'steelD')
    N.vent(k, 2.3, 0.7, yf, 0.6, 0.6, 'blueD', 'steelD')
    with k.at(L / 2, 0.6, 0, -90):
        k.bb(-0.55, 0.55, -0.6, 0.0, 1.4, 2.3, 'paperW')
        k.tube((0, -0.6, 1.85), (0, -0.63, 1.85), 0.34, 'steelD', seg=12, ink=False)
        for i in range(4):
            z = 1.6 + i * 0.16
            k.bx(-0.32, 0.32, -0.645, -0.635, z - 0.008, z + 0.008, 'galv', ink=False)
        for sx in (-1, 1):
            obox(k, (sx * 0.45, -0.3, 1.4), (sx * 0.45, -0.05, 1.0), 0.05, 0.05, 'steelD')
    k.bx(-L / 2 + 0.2, L / 2 - 0.2, D / 2 - 0.004, D / 2 + 0.3, Ht - 0.42, Ht - 0.38, 'galvD', ink=False)
    for i in range(3):
        k.tube((-L / 2 + 0.2, D / 2 + 0.08 + i * 0.07, Ht - 0.35), (L / 2 - 0.2, D / 2 + 0.08 + i * 0.07, Ht - 0.35), 0.025, 'rubber', seg=6, ink=False)
    k.cylz(1.5, 0.5, Ht + 0.16, Ht + 0.7, 0.3, 'galv', seg=10)
    N.dome(k, (1.5, 0.5, Ht + 0.7), (0, 0, 1), 0.42, 0.22, 'galv', seg=10, rings=2)
    k.col(-L / 2 - 0.05, L / 2 + 0.05, -D / 2 - 0.05, D / 2 + 0.05, 0.0, Ht + 0.16)


EMB = 0.003


# ================================================================ build
def build_props(pal, ao):
    k = kit(pal).begin(); wellhead(k, 3); k.finish('Wellhead', ao=ao)
    k = kit(pal).begin(); well_slot(k, 3); k.finish('Wellhead_Slot', ao=ao)
    import or_pass
    k = kit(pal).begin(); or_pass.mud_pump(k, 1); k.finish('Pump', ao=ao)
    k = kit(pal).begin(); vtank(k, 2); k.finish('VTank', ao=ao)
    k = kit(pal).begin(); vtank_top(k, 2); k.finish('VTank_Top', ao=ao)
    k = kit(pal).begin(); pipes(k, False); k.finish('Pipes', ao=ao)
    k = kit(pal).begin(); pipes(k, True); k.finish('Pipes_R', ao=ao)
    k = kit(pal).begin(); container(k, False, 0); k.finish('Cont_A', ao=ao)
    k = kit(pal).begin(); container(k, True, 1); k.finish('Cont_Basket', ao=ao)
    k = kit(pal).begin(); gas_rack(k, 0); k.finish('GasRack', ao=ao)
    for v in range(3):
        k = kit(pal).begin(); drums(k, v); k.finish('Drums_' + 'ABC'[v], ao=ao)
    for v in range(2):
        k = kit(pal).begin(); crates(k, v); k.finish('Crate_' + 'AB'[v], ao=ao)
    k = kit(pal).begin(); tote(k, 0); k.finish('Tote', ao=ao)
    k = kit(pal).begin(); hose_reel(k, 0); k.finish('HoseReel', ao=ao)
    k = kit(pal).begin(); fire_monitor(k, 0); k.finish('Monitor', ao=ao)
    k = kit(pal).begin(); cable_reel(k, 0); k.finish('CableReel', ao=ao)
    k = kit(pal).begin(); fuel_skid(k, 0); k.finish('FuelSkid', ao=ao)
    k = kit(pal).begin(); module(k, 0); k.finish('Module', ao=ao)
