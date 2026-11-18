"""kit-railyard: the permanent way (see ry_base.py).

Track_A / Track_B / Track_C [2, 3] (no collision; a 2 m length of standard-gauge track along X on its ballast bed:
  A concrete sleepers and spring clips, B an old siding on creosoted timber sleepers with weeds, C a bolted rail joint
  with fishplates and an oil stain), Track_EA / Track_EB the same under the overhead line (the contact wire and its
  messenger, droppers). Xover [24, 8]: a trailing crossover between two tracks 5 m apart (switch blades, point
  machines with their rodding, two frogs with check rails, long timbers, a ground signal). BufferStop_A / _B [2, 3]:
  the end of a siding (a steel stop with sprung buffers and a target board, an older sleeper-built stop with a sand
  drag). Gap_*: the ring cells where the through lines leave the yard: ballast and rails running out through a
  cantilever palisade gate between two brick piers (Gap_P0 / Gap_P1), Gap_S carries the warning board."""
import math
import random

from ry_base import *  # noqa: F401,F403
import ry_base as B
import mx_lib as X

Y_RAIL = GAUGE / 2
Z0 = 0.1    # ballast top / sleeper seat
RZ = RAILTOP - 0.17


def wires(m, x0, x1, y=0.0, stagger=0.0):
    """the overhead line along X: contact wire at 5.5 m, messenger at 6.6 m, droppers"""
    rod(m, (x0, y + stagger, 5.5), (x1, y + stagger, 5.5), 0.012, 'steelD', seg=4, ink=False)
    rod(m, (x0, y, 6.6), (x1, y, 6.6), 0.012, 'steelD', seg=4, ink=False)
    for xx in (x0 + 0.5, x0 + 1.5):
        if xx < x1:
            rod(m, (xx, y + stagger * 0.5, 5.5), (xx, y, 6.6), 0.004, 'steel', seg=3, ink=False)


def track(pal, ao, name, kind, seed, electric=False):
    m = new(pal)
    rnd = random.Random(seed)
    B.ballast_bed(m, -1.0, 1.0, rnd=rnd, stones=3, mid='ballastD' if kind != 'B' else 'soil')
    for i, x in enumerate((-0.667, 0.0, 0.667)):
        if kind == 'B':
            B.sleeper_wood(m, x, z0=Z0, rnd=rnd)
        else:
            B.sleeper_conc(m, x, z0=Z0)
    for sy in (-1, 1):
        B.rail(m, -1.0, 1.0, sy * Y_RAIL, RZ)
    if kind == 'B':
        for _ in range(4):
            B.tuft(m, rnd, rnd.uniform(-0.9, 0.9), rnd.choice((-1, 1)) * rnd.uniform(1.0, 1.35), 0.05, rnd.uniform(0.18, 0.35))
        B.tuft(m, rnd, rnd.uniform(-0.6, 0.6), rnd.uniform(-0.3, 0.3), Z0, 0.16, cols=('grass2', 'grassD'))
    elif kind == 'C':
        for sy in (-1, 1):
            for side in (-1, 1):
                y = sy * Y_RAIL + side * 0.023
                bb(m, -0.32, 0.32, min(y, y + side * 0.03), max(y, y + side * 0.03), RZ + 0.035, RZ + 0.12, 'steelD', ink=False, ch=0.006)
                for k in range(4):
                    xx = -0.24 + k * 0.16
                    with at(m, xx, y + side * 0.03, RZ + 0.08, rx=-90 * side):
                        m.cy((0, 0, -0.003), 0.018, 0.018, 0.028, 'steel', seg=6, hull='none')
        poly(m, [(0.4 + math.cos(a) * 0.45 * (1 + 0.2 * math.sin(a * 3)), math.sin(a) * 0.3, Z0 + 0.004) for a in [i / 10 * 2 * math.pi for i in range(10)]], 'grime', (0, 0, 1))
    else:
        if rnd.random() < 0.5:
            B.tuft(m, rnd, rnd.uniform(-0.9, 0.9), rnd.choice((-1, 1)) * 1.3, 0.03, 0.2)
    if electric:
        wires(m, -1.0, 1.0, stagger=0.15 if seed % 2 else -0.15)
    make(name, m, ao)


# ---------------------------------------------------------------- the crossover
XL, XOFF = 12.0, 2.5


def _sc(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def xover(pal, ao):
    """Xover [24, 8]: track 1 along y = +2.5, track 2 along y = -2.5, the crossover leaving track 1 at x = -10 and
    joining track 2 at x = +10 (an S of two turnouts), long timbers through both turnouts"""
    m = new(pal)
    rnd = random.Random(77)
    for yc in (XOFF, -XOFF):
        with at(m, 0.0, yc, 0.0):
            B.ballast_bed(m, -XL, XL, rnd=rnd, stones=8)
    # ballast between the tracks where the crossover runs
    m.prism([(-XOFF + 1.2, 0.0), (XOFF - 1.2, 0.0), (XOFF - 1.2, Z0 - 0.006), (-XOFF + 1.2, Z0 - 0.006)], -8.0, 8.0, ['ballast'], hull='none', skip=(0,))

    def cy(x):
        return XOFF - 2 * XOFF * _sc((x + 10.0) / 20.0)

    # sleepers: ordinary ones on the plain track, long timbers across both tracks where the crossover runs
    x = -XL + 0.33
    while x < XL:
        if abs(x) < 9.5:
            L = 2.6 + 2 * XOFF + 0.6
            m.bx(x - 0.13, x + 0.13, -L / 2, L / 2, Z0 - 0.06, Z0 + 0.075, 'timber', hull='none', cull='b')
            seats = [yc + sy * Y_RAIL for yc in (XOFF, -XOFF) for sy in (-1, 1)]
            for sy in (-1, 1):
                yd = cy(x) + sy * Y_RAIL
                if min(abs(yd - s) for s in seats) > 0.34:
                    seats.append(yd)
            for yy in seats:
                uq(m, x - 0.1, x + 0.1, yy - 0.16, yy + 0.16, Z0 + 0.079, 'rustD')
        else:
            for yc in (XOFF, -XOFF):
                B.sleeper_conc(m, x, yc, z0=Z0, clips=False)
        x += 0.8
    # straight rails
    for yc in (XOFF, -XOFF):
        for sy in (-1, 1):
            B.rail(m, -XL, XL, yc + sy * Y_RAIL, RZ)
    # the crossover's rails (cut out where they cross a straight rail: the flangeways of the frogs)
    straight = [yc + sy * Y_RAIL for yc in (XOFF, -XOFF) for sy in (-1, 1)]
    for sy in (-1, 1):
        prev = None
        xs = [-10.0 + i * 20.0 / 14 for i in range(15)]
        for xx in xs:
            p = (xx, cy(xx) + sy * Y_RAIL)
            if prev:
                mid = (prev[1] + p[1]) / 2
                if min(min(abs(prev[1] - s), abs(p[1] - s)) for s in straight) > 0.12:
                    B.rail_seg(m, prev, p, RZ + (0.007 if int(round((xx + 10.0) * 14 / 20.0)) % 2 else 0.0))
            prev = p
    # frogs (cast crossing noses) and check rails opposite them
    for (fx, fy) in ((-4.6, XOFF - Y_RAIL), (4.6, -XOFF + Y_RAIL)):
        bb(m, fx - 0.7, fx + 0.7, fy - 0.12, fy + 0.12, RZ + 0.03, RZ + 0.12, 'steelD', ink=False, ch=0.01)
        for s in (-1, 1):
            yc = XOFF if fx < 0 else -XOFF
            bb(m, fx - 1.15, fx + 1.15, yc - s * Y_RAIL + s * 0.06, yc - s * Y_RAIL + s * 0.1, RZ + 0.02, RZ + 0.16, 'steelD', ink=False, ch=0.006)
    # switch heels: the blades' stretcher bars, the point machine beside each switch with its rodding
    for (sx, yc, side) in ((-10.0, XOFF, 1), (10.0, -XOFF, -1)):
        for k in range(3):
            xx = sx + side * (0.35 + k * 0.7) * (1 if sx < 0 else -1)
            bb(m, xx - 0.03, xx + 0.03, yc - Y_RAIL - 0.08, yc + Y_RAIL + 0.08, RZ + 0.02, RZ + 0.056, 'steelD', ink=False, ch=0.004)
        ym = yc + side * 2.1
        with at(m, sx + (0.6 if sx < 0 else -0.6), ym, 0.0):
            bb(m, -0.45, 0.45, -0.22, 0.22, 0.0, 0.42, 'hazY', ch=0.03)
            bb(m, -0.42, 0.42, -0.2, 0.2, 0.42, 0.47, 'steelD', ink=False)
            txt(m, 'M63', 0.06, 0.0, -0.223, 0.25, 'black', font='display')
            bb(m, -0.5, 0.5, -0.3, 0.3, -0.05, 0.03, 'conc', ink=False)
        rod(m, (sx + (0.6 if sx < 0 else -0.6), ym - side * 0.22, 0.25), (sx + (0.6 if sx < 0 else -0.6), yc + side * (Y_RAIL + 0.05), RZ + 0.04), 0.018, 'steel', ink=False)
    # a ground (disc) signal by the first switch
    with at(m, -11.0, XOFF - 2.1, 0.0):
        bb(m, -0.2, 0.2, -0.15, 0.15, 0.0, 0.12, 'conc', ink=False)
        rod(m, (0.0, 0.0, 0.1), (0.0, 0.0, 0.62), 0.04, 'black')
        with at(m, 0.0, 0.0, 0.72, deg=90, rx=90):
            X.ccyl(m, 0.0, 0.0, -0.02, 0.2, 0.05, 'paper', ch=0.01, seg=16)
            bb(m, -0.17, 0.17, -0.04, 0.04, 0.03, 0.04, 'signR', ink=False, ch=0.003)
            X.ccyl(m, 0.12, -0.1, 0.03, 0.045, 0.02, 'glassD', ch=0.004, seg=10, ink=False)
    for _ in range(8):
        B.tuft(m, rnd, rnd.uniform(-11, 11), rnd.choice((-1, 1)) * rnd.uniform(3.9, 4.0), 0.02, rnd.uniform(0.18, 0.3))
    make('Xover', m, ao)


# ---------------------------------------------------------------- buffer stops (buffers face +X)
def buffer_stop(pal, ao, kind):
    m = new(pal)
    rnd = random.Random(31 if kind == 'A' else 32)
    B.ballast_bed(m, -1.0, 1.0, rnd=rnd, stones=4)
    for x in (-0.667, 0.0, 0.667):
        B.sleeper_conc(m, x, z0=Z0, clips=kind == 'A') if kind == 'A' else B.sleeper_wood(m, x, z0=Z0, rnd=rnd)
    for sy in (-1, 1):
        B.rail(m, -0.95, 1.0, sy * Y_RAIL, RZ)
    if kind == 'A':
        # rail-built frame: two raking struts each side up to the buffer beam
        for sy in (-1, 1):
            y = sy * Y_RAIL
            m.prism([(-0.04, 0.0), (0.04, 0.0), (0.04, 0.02), (0.01, 0.04), (0.01, 0.13), (0.03, 0.15), (-0.03, 0.15), (-0.01, 0.13), (-0.01, 0.04), (-0.04, 0.02)],
                    0.0, 1.0, ['rust'], mat=Matrix.Translation((-0.8, y, RAILTOP)) @ Matrix.Rotation(math.radians(-42), 4, 'Y') @ Matrix.Translation((0, 0, 0)))
            bb(m, 0.1, 0.36, y - 0.09, y + 0.09, RAILTOP - 0.02, 1.15, 'rust', ch=0.02)
            bb(m, -0.9, -0.7, y - 0.12, y + 0.12, RAILTOP - 0.03, RAILTOP + 0.12, 'steelD', ink=False)
        # buffer beam and target board
        bb(m, 0.32, 0.5, -1.2, 1.2, 0.72, 1.18, 'signR', ch=0.025)
        for k in range(6):
            y0 = -1.18 + k * 0.4
            poly(m, [(0.504, y0, 0.74), (0.504, y0 + 0.16, 0.74), (0.504, y0 + 0.36, 1.16), (0.504, y0 + 0.2, 1.16)], 'paper', (1, 0, 0))
        for sy in (-1, 1):
            B.buffer(m, 0.5, sy * 0.88, 0.95, side=1, c='black', L=0.5)
        # the lamp on the beam (a red lens, unlit by day), a sand drag in front
        with at(m, 0.42, 0.0, 1.18):
            X.ccyl(m, 0.0, 0.0, 0.0, 0.11, 0.2, 'black', ch=0.02, seg=10)
            with at(m, 0.1, 0.0, 0.1, ry=90):
                X.ccyl(m, 0.0, 0.0, 0.0, 0.07, 0.03, 'signR', ch=0.006, seg=10, ink=False)
            X.ccyl(m, 0.0, 0.0, 0.2, 0.06, 0.06, 'black', ch=0.01, seg=8, ink=False)
        m.prism([(-0.6, Z0), (0.6, Z0), (0.45, Z0 + 0.12), (-0.45, Z0 + 0.12)], -0.9, -0.2, ['gravel'], hull='none', skip=(0,))
    else:
        # an older stop: sleepers stacked crib-fashion behind a timber beam, earth piled behind
        for k in range(4):
            z = RAILTOP + k * 0.18
            for sy in (-1, 1):
                bb(m, 0.0 - (k % 2) * 0.05, 0.62, sy * 0.95 - 0.13, sy * 0.95 + 0.13, z, z + 0.17, 'timber', ink=False, ch=0.015) if k % 2 else \
                    bb(m, 0.05, 0.31, -1.25, 1.25, z, z + 0.17, 'timberD', ink=False, ch=0.015)
        bb(m, -0.12, 0.06, -1.3, 1.3, 0.62, 1.05, 'timberL', ch=0.03)
        for sy in (-1, 1):
            bb(m, -0.16, -0.12, sy * 0.88 - 0.2, sy * 0.88 + 0.2, 0.7, 1.0, 'rustD', ink=False)
            m.cy((-0.17, sy * 0.88, 0.85), 0.04, 0.04, 0.03, 'steel', seg=8, rot=(0, 90, 0), hull='none')
        X.soft_hull(m, [(0.4, -1.4, 0.0), (0.4, 1.4, 0.0), (1.0, -1.45, 0.0), (1.0, 1.45, 0.0), (0.65, -1.1, 1.1), (0.65, 1.1, 1.1), (0.9, 0.0, 0.9)], 'soil', bulge=0.08)
        for _ in range(6):
            B.tuft(m, rnd, rnd.uniform(0.5, 0.9), rnd.uniform(-1.2, 1.2), rnd.uniform(0.6, 1.0), 0.3)
        # a red board on a post: the stop's lamp is a painted disc on old stops
        rod(m, (0.2, 1.3, 0.0), (0.2, 1.3, 1.5), 0.035, 'timberD')
        with at(m, 0.24, 1.3, 1.45, deg=90):
            bb(m, -0.22, 0.22, -0.02, 0.0, -0.1, 0.25, 'signR', ink=False)
            flat_y(m, -0.18, 0.18, -0.022, 0.04, 0.1, 'paper')
    make('BufferStop_' + kind, m, ao, cols=[cb(-0.2 if kind == 'A' else -0.2, -1.3, 0.0, 0.62 if kind == 'A' else 1.0, 1.3, 1.2)])


# ---------------------------------------------------------------- the track gap through the bank: a yard gate
GATE_Y = -0.42    # the gate line in the cell (local y; the yard side is -Y): on the ring cell's yard face


def palisade(m, x0, x1, y, z0=0.45, z1=2.45, c='signG', pitch=0.13, rails=(0.62, 1.55, 2.2)):
    """steel palisade: W-section pales with triple-point tops on horizontal angle rails"""
    for zr in rails:
        bb(m, x0, x1, y + 0.03, y + 0.075, zr - 0.03, zr + 0.03, c, ink=False, ch=0.004)
    n = max(1, int(round((x1 - x0) / pitch)))
    for i in range(n):
        xc = x0 + (i + 0.5) * (x1 - x0) / n
        X.hullp(m, [(xc + dx, y + dy, z) for (dx, dy) in ((-0.032, 0.0), (0.032, 0.0), (0.0, -0.016), (0.0, 0.02)) for z in (z0, z1 - 0.12)], c, ink=False)
        X.hullp(m, [(xc + dx, y + dy, z1 - 0.12) for (dx, dy) in ((-0.032, 0.0), (0.032, 0.0), (0.0, -0.016), (0.0, 0.02))] +
                [(xc - 0.024, y, z1), (xc + 0.024, y, z1), (xc, y, z1 - 0.04)], c, ink=False)


def gap_module(pal, ao, name, kind):
    """kind: 'P0' / 'P1' pier at the gap's start / end (local -X / +X), 'C' cess, 'S' cess with the warning board, 'L' /
    'M' / 'R' the left rail / middle / right rail cell of a track whose centre is the 'M' cell"""
    m = new(pal)
    rnd = random.Random(hash(name) % 1000)
    # the ballast across the cell, a little proud of the yard floor
    m.prism([(-0.5, 0.0), (0.5, 0.0), (0.5, Z0), (-0.5, Z0)], -0.5, 0.5, ['ballast' if kind in 'LMR' else 'gravel'], hull='none', skip=(0,))
    if kind in 'LMR':
        xc = {'L': 1.0, 'M': 0.0, 'R': -1.0}[kind]   # the track centre relative to this cell
        uq(m, max(-0.5, xc - 0.55), min(0.5, xc + 0.55), -0.5, 0.5, Z0 + 0.003, 'ballastD')
        for y in (-0.333, 0.333):
            x0, x1 = max(-0.497, xc - 1.3), min(0.497, xc + 1.3)
            bb(m, x0, x1, y - 0.13, y + 0.13, Z0 - 0.06, Z0 + 0.07, 'conc', ink=False, ch=0.015) if x1 - x0 > 0.05 else None
            for sx in (-1, 1):
                xr = xc + sx * Y_RAIL
                if -0.5 < xr < 0.5:
                    bb(m, xr - 0.085, xr + 0.085, y - 0.1, y + 0.1, Z0 + 0.07, Z0 + 0.09, 'black', ink=False, ch=0.004)
        for sx in (-1, 1):
            xr = xc + sx * Y_RAIL
            if -0.5 < xr < 0.5:
                with at(m, xr, 0.0, 0.0, deg=90):
                    B.rail(m, -0.5, 0.5, 0.0, RZ)
    else:
        for _ in range(3):
            B.tuft(m, rnd, rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), Z0, rnd.uniform(0.2, 0.35))
    # the gate: a cantilever sliding palisade leaf on its bottom box beam (clear of the rail heads)
    x0, x1 = (-0.5, 0.5)
    if kind == 'P0':
        x0 = -0.05
    if kind == 'P1':
        x1 = 0.05
    bb(m, x0, x1, GATE_Y - 0.06, GATE_Y + 0.1, 0.36, 0.5, 'signG', ink=False, ch=0.01)
    palisade(m, x0, x1, GATE_Y)
    if kind in ('P0', 'P1'):
        s = -1 if kind == 'P0' else 1
        # a blue-brick pier with a stone cap, the gate's roller post
        xa, xb = (-0.5, -0.05) if s < 0 else (0.05, 0.5)
        bb(m, max(xa, -0.497), min(xb, 0.497), -0.497, 0.3, 0.0, 2.9, 'brickB', ch=0.02)
        for zz in (0.5, 1.0, 1.5, 2.0, 2.5):
            flat_y(m, xa + 0.01, xb - 0.01, -0.504, zz, zz + 0.012, 'concD')
        bb(m, max(xa - 0.04, -0.5), min(xb + 0.04, 0.5), -0.54, 0.34, 2.9, 3.02, 'conc', ch=0.02)
        X.hullp(m, [(max(xa - 0.02, -0.5), -0.52, 3.02), (min(xb + 0.02, 0.5), -0.52, 3.02), (max(xa - 0.02, -0.5), 0.32, 3.02), (min(xb + 0.02, 0.5), 0.32, 3.02), ((xa + xb) / 2, -0.1, 3.18)], 'conc')
        cols = [cb(xa, -0.5, 0.0, xb, 0.3, 2.9), cb(x0, GATE_Y - 0.06, 0.0, x1, GATE_Y + 0.1, 2.45)]
    else:
        cols = [cb(-0.5, GATE_Y - 0.06, 0.0, 0.5, GATE_Y + 0.1, 2.45)]
    if kind == 'S':
        # the warning board hung on the gate: a framed illustration of a train and the words
        with at(m, 0.0, GATE_Y - 0.035, 1.25):
            bb(m, -0.42, 0.42, -0.02, 0.0, 0.0, 0.62, 'paper', ink=False, ch=0.004)
            X.frame(m, -0.42, 0.42, 0.0, 0.62, -0.02, -1, 'signR', w=0.03, d=0.012)
            A = X.art('ink', 0.03)
            UK.m_train(A, 0.0, 0.0, 1.0, 'hazY', 'locoY', 'paper', 'glassD', light='hazY', stripe='signR')
            X.draw_art(m, A, 0.0, 0.44, -0.021, 0.12)
            txt(m, 'DANGER', 0.1, 0.0, -0.03, 0.15, 'signR', font='display', maxw=0.7)
            txt(m, 'NO UNAUTHORISED ACCESS', 0.035, 0.0, -0.03, 0.06, 'ink', font='cond', maxw=0.75)
    make(name, m, ao, cols=cols)


def build_track(pal, ao):
    track(pal, ao, 'Track_A', 'A', 1)
    track(pal, ao, 'Track_B', 'B', 2)
    track(pal, ao, 'Track_EA', 'A', 4, electric=True)
    xover(pal, ao)
    buffer_stop(pal, ao, 'A')
    for k in ('P0', 'P1', 'C', 'S', 'L', 'M', 'R'):
        gap_module(pal, ao, 'Gap_' + k, k)
