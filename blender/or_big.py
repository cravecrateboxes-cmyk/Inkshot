"""kit-oilrig big pieces: the drilling derrick (zone 1 landmark: the substructure people walk under round the BOP
stack, the drill floor, the doghouse and the pipe ramp; the lattice mast with its racking board, travelling block and
crown in Derrick_Top), the HP separator, the pedestal crane (boom in Crane_Boom), the enclosed lifeboat in its davit,
the turbine generator package, the helideck (zone 2 landmark, a 4 m deck on columns with its markings, nets, lights
and windsock) and the helicopter parked on it (see or_base.py)."""
import math

import nk_lib as N
from nk_lib import pipe, flange, valve_wheel, gauge, railing, ladder, obox, i_beam, frame_board, lattice, window
from or_base import kit, RAIL, DECK

TAU = N.TAU


def truss_face(k, a, b, c, d, n, r, col, seg=6, ink=True):
    """a K-free lattice face: girts at n+1 levels between the legs a->b and d->c, alternating diagonals"""
    A, B, C, D = [N.Vector(p) for p in (a, b, c, d)]
    for i in range(n + 1):
        t = i / n
        p, q = A.lerp(B, t), D.lerp(C, t)
        k.tube(p, q, r, col, seg=seg, ink=ink, caps=False)
        if i < n:
            t2 = (i + 1) / n
            p2, q2 = A.lerp(B, t2), D.lerp(C, t2)
            if i % 2:
                k.tube(p, q2, r * 0.8, col, seg=max(4, seg - 2), ink=ink, caps=False)
            else:
                k.tube(q, p2, r * 0.8, col, seg=max(4, seg - 2), ink=ink, caps=False)


# ================================================================ derrick [10, 10] (+ Derrick_Top)
FLOOR = 6.0     # drill floor


def derrick(k):
    S = 4.6     # substructure half width at the legs
    # substructure: eight box legs, the drill floor girders and plate, X bracing above head height
    legs = [(sx * S, sy * S) for sx in (-1, 1) for sy in (-1, 1)] + [(0, -S), (0, S), (-S, 0), (S, 0)]
    for (x, y) in legs:
        k.bb(x - 0.3, x + 0.3, y - 0.3, y + 0.3, 0.0, FLOOR - 0.6, 'orange')
        k.bb(x - 0.45, x + 0.45, y - 0.45, y + 0.45, 0.0, 0.1, 'steelD', ink=False)
        for i in range(3):
            k.bx(x - 0.305, x + 0.305, y - 0.305, y + 0.305, 0.3 + i * 0.25, 0.42 + i * 0.25, 'hazY' if i % 2 == 0 else 'hazK', ink=False)
    for s in (-1, 1):
        i_beam(k, (-S, s * S, FLOOR - 0.6), (S, s * S, FLOOR - 0.6), 0.6, 0.35, 'orangeD')
        i_beam(k, (s * S, -S, FLOOR - 0.61), (s * S, S, FLOOR - 0.61), 0.56, 0.33, 'orangeD')
        for t in (-1, 1):
            # bracing between the legs, high: 2.6 m up to the floor girders
            obox(k, (t * S, s * S, 2.6), (0, s * S, FLOOR - 0.9), 0.14, 0.14, 'orangeD', up=(0, 1, 0))
            obox(k, (s * S, t * S, 2.6), (s * S, 0, FLOOR - 0.9), 0.14, 0.14, 'orangeD', up=(1, 0, 0))
    for y in (-2.3, 0.0, 2.3):
        i_beam(k, (-S, y, FLOOR - 0.5), (S, y, FLOOR - 0.5), 0.4, 0.25, 'orangeD')
    k.bb(-S - 0.4, S + 0.4, -S - 0.4, S + 0.4, FLOOR - 0.3, FLOOR, 'deckD')
    for sg in (-1, 1):
        k.bx(-S - 0.41, S + 0.41, sg * (S + 0.4) - 0.006, sg * (S + 0.4) + 0.006, FLOOR - 0.22, FLOOR - 0.1, 'hazY', ink=False)
        k.bx(sg * (S + 0.4) - 0.006, sg * (S + 0.4) + 0.006, -S - 0.39, S + 0.39, FLOOR - 0.22, FLOOR - 0.1, 'hazY', ink=False)
    # the BOP stack under the rotary: ram preventers with their bonnets, the annular, the riser up to the floor
    z = 0.0
    k.bb(-1.2, 1.2, -1.2, 1.2, 0.0, 0.2, 'steelD')
    k.cylz(0, 0, 0.2, 0.9, 0.55, 'redP', seg=16)
    z = 0.9
    for i in range(2):
        k.bb(-0.75, 0.75, -0.55, 0.55, z, z + 0.7, 'redP')
        for s in (-1, 1):
            k.tube((s * 0.75, 0, z + 0.35), (s * 1.25, 0, z + 0.35), 0.28, 'redD', seg=10)
            k.tube((s * 1.25, 0, z + 0.35), (s * 1.32, 0, z + 0.35), 0.3, 'steelD', seg=10)
            k.tube((s * 1.32, 0, z + 0.35), (s * 1.6, 0, z + 0.35), 0.06, 'chrome', seg=8)
        flange(k, (0, 0, z + 0.72), (0, 0, 1), 0.45, 'steelD', bolt_c='galvD', nb=10, seg=16)
        z += 0.76
    k.cylz(0, 0, z, z + 1.0, 0.8, 'redP', seg=14, r2=0.55)
    k.cylz(0, 0, z + 1.0, FLOOR - 0.3, 0.32, 'steel', seg=14)
    for s in (-1, 1):
        pipe(k, [(s * 0.3, -0.6, 1.3), (s * 0.3, -1.6, 1.3), (s * 0.3, -1.6, 0.25), (s * 0.3, -2.6, 0.25)], 0.08, 'steel', fc='steelD', seg=8, flanges=(s > 0))
    k.bb(-0.95, -0.35, -0.5 - 2.4, -0.5 - 2.0, 0.0, 1.4, 'steelD')
    gauge(k, -0.65, 1.15, -2.905, 0.07, 'steelD', 'paperW', 'redP')
    # the doghouse on the drill floor (driller's cabin), its windows toward the rotary
    k.bb(1.8, 4.9, -4.9, -2.6, FLOOR, FLOOR + 3.0, 'clad')
    k.bb(1.75, 4.95, -4.95, -2.55, FLOOR + 3.0, FLOOR + 3.18, 'cladS')
    with k.at(0, 0, 0, 180):
        for x0 in (2.1, 3.1, 4.1):
            N.glazing(k, -x0 - 0.7, -x0, FLOOR + 1.1, FLOOR + 2.3, 2.6, 'frameO')
    # rotary table, iron roughneck, mousehole
    k.cylz(0, 0, FLOOR, FLOOR + 0.35, 1.0, 'steelD', seg=16)
    k.cylz(0, 0, FLOOR + 0.35, FLOOR + 0.42, 0.6, 'steel', seg=16)
    k.bb(-2.2, -1.4, 1.2, 2.2, FLOOR, FLOOR + 2.0, 'hazY')
    k.col(-S - 0.45, S + 0.45, -S - 0.45, S + 0.45, FLOOR - 0.6, FLOOR)
    for (x, y) in legs:
        k.col(x - 0.45, x + 0.45, y - 0.45, y + 0.45, 0.0, FLOOR - 0.6)
    k.col(-1.6, 1.6, -0.6, 0.6, 0.0, 3.2)
    k.col(-0.8, 0.8, -0.8, 0.8, 0.0, FLOOR - 0.6)
    k.col(-0.95, -0.35, -2.9, -2.0, 0.0, 1.4)
    k.col(-0.42, 0.42, -2.7, -0.55, 0.0, 1.45)


def derrick_top(k):
    """the mast: four tapering legs from the drill floor corners to the crown, girts and diagonals on each face, the
    racking board, the crown block, the travelling block and top drive on their lines, the stand pipe, a warning beacon"""
    z0, z1 = FLOOR, FLOOR + 36.0
    b0, b1 = 4.2, 1.3
    legs = []
    for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        legs.append(((sx * b0, sy * b0, z0), (sx * b1, sy * b1, z1)))
    for (a, b) in legs:
        k.tube(a, b, 0.18, 'hazY', seg=8)
        k.bb(a[0] - 0.4, a[0] + 0.4, a[1] - 0.4, a[1] + 0.4, z0, z0 + 0.3, 'steelD')
    for i in range(4):
        a, b = legs[i]
        c, d = legs[(i + 1) % 4][1], legs[(i + 1) % 4][0]
        if i == 0:
            # the V-door face: open below 9 m
            truss_face(k, N.Vector(a).lerp(N.Vector(b), 0.25), b, c, N.Vector(d).lerp(N.Vector(c), 0.25), 5, 0.07, 'hazY')
            k.tube(N.Vector(a).lerp(N.Vector(b), 0.25), N.Vector(d).lerp(N.Vector(c), 0.25), 0.1, 'hazY', seg=8, caps=False)
        else:
            truss_face(k, a, b, c, d, 7, 0.07, 'hazY')
    # racking board (monkey board) at 27 m, the crown block and its sheaves
    zr = z0 + 21.0
    t = 21.0 / 36.0
    w = b0 + (b1 - b0) * t
    k.bb(-w - 0.6, w + 0.6, w - 0.2, w + 1.6, zr, zr + 0.2, 'grate')
    railing(k, -w - 0.6, w + 0.6, w + 1.6, zr + 0.2, 'hazY', h=1.0, posts=2.4, toe='hazY')
    k.bb(-1.8, 1.8, -1.8, 1.8, z1, z1 + 0.5, 'orangeD')
    for x in (-0.6, 0.0, 0.6):
        k.tube((x - 0.08, 0, z1 + 1.2), (x + 0.08, 0, z1 + 1.2), 0.7, 'steel', seg=16)
    k.bb(-1.0, 1.0, -0.4, 0.4, z1 + 0.5, z1 + 0.9, 'steelD')
    railing(k, -1.8, 1.8, -1.8, z1 + 0.5, 'hazY', h=1.0, posts=1.8, toe=None)
    k.tube((0, 0, z1 + 2.0), (0, 0, z1 + 3.6), 0.05, 'steelD', seg=8)
    k.sph(0, 0, z1 + 3.7, 0.18, 'lensR', seg=(10, 5))
    # drilling lines, the travelling block and top drive hanging at 16 m over the rotary
    zb = z0 + 12.0
    for x in (-0.25, -0.08, 0.08, 0.25):
        k.tube((x, 0, z1), (x * 0.6, 0, zb + 2.2), 0.018, 'ink', seg=4, ink=False, caps=False)
    k.bb(-0.55, 0.55, -0.35, 0.35, zb + 1.2, zb + 2.3, 'hazY')
    for x in (-0.3, 0.3):
        k.tube((x - 0.05, 0, zb + 1.75), (x + 0.05, 0, zb + 1.75), 0.45, 'steel', seg=14)
    k.bb(-0.5, 0.5, -0.6, 0.5, zb - 0.6, zb + 1.2, 'redP')
    k.bx(-0.45, 0.45, -0.604, -0.6, zb - 0.2, zb + 0.8, 'redD', ink=False)
    k.tube((0, 0, zb - 0.6), (0, 0, zb - 1.6), 0.12, 'steelD', seg=10)
    # top drive guide rails and the stand pipe up the mast
    for x in (-0.7, 0.7):
        k.tube((x, 0.9, z0 + 0.4), (x, 0.9, z1 - 2.0), 0.06, 'steel', seg=8)
    k.tube((b0 - 0.4, 0.0, z0 + 0.2), (b1 + 0.2, 0.0, z1 - 6.0), 0.08, 'steelL', seg=8)
    # the platform's name on a board across the V-door face
    yb = frame_board(k, -2.2, 2.2, z0 + 9.6, z0 + 11.0, -(b0 + (b1 - b0) * (9.6 / 36.0)) - 0.1, 'blueD', 'paperW', d=0.06, bw=0.08)
    k.text('KESTREL', 0.9, 0.0, yb - 0.008, z0 + 9.95, 'paperW', font='display', maxw=4.0)


# ================================================================ HP separator [8, 3]
def separator(k, seed):
    R, L = 1.0, 6.2
    tag = ('V-101', 'HP SEPARATOR') if seed == 0 else ('V-102', 'TEST SEPARATOR')
    for x in (-2.0, 2.0):
        k.bb(x - 0.35, x + 0.35, -1.25, 1.25, 0.0, 0.12, 'steelD')
        k.prism([(-1.0, 0.12), (1.0, 0.12), (0.8, 0.8), (-0.8, 0.8)], x - 0.25, x + 0.25, 'orangeD', axis='x')
        k.bx(x - 0.2, x + 0.2, -0.75, 0.75, 0.8, 0.85, 'steelD', ink=False)
    zc = 0.8 + R * 0.92
    k.tube((-L / 2, 0, zc), (L / 2, 0, zc), R, 'paperW', seg=14)
    for s in (-1, 1):
        N.dome(k, (s * L / 2, 0, zc), (s, 0, 0), R * 0.995, R * 0.45, 'paperW', seg=16)
    for x in (-1.4, 1.4):
        k.tube((x - 0.03, 0, zc), (x + 0.03, 0, zc), R + 0.012, 'cladS', seg=14, ink=False)
    k.tube((-0.7, 0, zc), (0.7, 0, zc), R + 0.006, 'blueP', seg=14, ink=False)
    for sy in (-1, 1):
        N.ib_text.draw(k, tag[0], 0.0, sy * (R + 0.012), zc + 0.08, 0.34, 'paperW', face='y+' if sy > 0 else 'y-', font='display', shadow='ink')
        N.ib_text.draw(k, tag[1], 0.0, sy * (R + 0.012), zc - 0.26, 0.16, 'paperW', face='y+' if sy > 0 else 'y-', font='display', shadow=None)
    k.col(-L / 2 - 0.6, L / 2 + 0.75, -1.1, 1.1, 0.0, zc + R)


def separator_pipes(k, seed):
    """the separator's pipework (placed with it): top nozzles, the gas and inlet lines down to the deck, the relief
    valve, the liquid outlet, the manway, the level gauge and transmitters"""
    R, L = 1.0, 6.2
    zc = 0.8 + R * 0.92
    # top nozzles: inlet, gas outlet, relief valve; the outlet lines over the top and down
    for (x, r) in ((-2.4, 0.16), (2.4, 0.13), (0.0, 0.1)):
        k.tube((x, 0, zc + R * 0.9), (x, 0, zc + R + 0.35), r, 'paperW', seg=12)
        flange(k, (x, 0, zc + R + 0.37), (0, 0, 1), r, 'steel', bolt_c='galvD')
    pipe(k, [(-2.4, 0, zc + R + 0.4), (-2.4, 0, zc + R + 0.55), (-3.9, 0, zc + R + 0.55), (-3.9, 0, 0.0)], 0.15, 'pipeY', fc='steelD', bolt_c='galvD', ends=False)
    pipe(k, [(2.4, 0, zc + R + 0.4), (2.4, 0, zc + R + 0.48), (3.9, 0, zc + R + 0.48), (3.9, 0, 0.0)], 0.12, 'pipeG', fc='steelD', bolt_c='galvD', ends=False)
    k.bb(-0.16, 0.16, -0.16, 0.16, zc + R + 0.4, zc + R + 0.62, 'redP')
    k.cylz(0, 0, zc + R + 0.62, zc + R + 0.78, 0.08, 'steel', seg=8)
    # bottom outlets and the liquid line, a manway on the east head, level gauges, transmitters
    pipe(k, [(1.0, 0, zc - R * 0.9), (1.0, 0, 0.45), (1.0, -1.45, 0.45)], 0.09, 'steel', fc='steelD', ends=False)
    k.tube((L / 2 + R * 0.38, 0, zc - 0.2), (L / 2 + R * 0.38 + 0.25, 0, zc - 0.2), 0.32, 'paperW', seg=16)
    flange(k, (L / 2 + R * 0.38 + 0.27, 0, zc - 0.2), (1, 0, 0), 0.28, 'steel', bolt_c='galvD', nb=8, seg=12)
    for x in (-0.5,):
        k.tube((x, -R * 0.95, zc + 0.5), (x, -R - 0.2, zc + 0.5), 0.03, 'steel', seg=6)
        k.tube((x, -R * 0.95, zc - 0.6), (x, -R - 0.2, zc - 0.6), 0.03, 'steel', seg=6)
        k.tube((x, -R - 0.2, zc - 0.6), (x, -R - 0.2, zc + 0.5), 0.04, 'steel', seg=8)
        k.tube((x, -R - 0.2, zc - 0.45), (x, -R - 0.2, zc + 0.35), 0.026, 'glassL', seg=8, ink=False)
    for x in (-1.8, 1.9):
        k.bb(x - 0.12, x + 0.12, -R - 0.34, -R - 0.14, zc - 0.2, zc + 0.1, 'blueD')
        gauge(k, x, zc + 0.24, -R - 0.2, 0.06, 'steelD', 'paperW', 'redP')
    k.col(-4.05, -3.75, -0.2, 0.2, 0.0, zc + R)
    k.col(3.75, 4.05, -0.2, 0.2, 0.0, zc + R)


# ================================================================ pedestal crane [4, 4] (+ Crane_Boom)
CR_Z = 5.6


def crane(k):
    with k.at(0, 0, 0, 90):
        _crane(k)
    k.col(-1.1, 1.1, -1.1, 1.1, 0.0, CR_Z)
    k.col(-1.6, 1.6, -1.6, 1.6, 0.0, 0.15)


def _crane(k):
    k.bb(-1.6, 1.6, -1.6, 1.6, 0.0, 0.15, 'steelD')
    k.cylz(0, 0, 0.15, CR_Z - 0.4, 1.0, 'hazY', seg=16)
    for z in (1.4, 3.0):
        k.cylz(0, 0, z - 0.05, z + 0.05, 1.02, 'orangeD', seg=16, bevel=False, ink=False)
    with k.at(0, -1.0, 0, 0):
        ladder(k, 0.0, 0.0, 0.3, CR_Z - 0.4, 'steelD', cage=True)
    k.cylz(0, 0, CR_Z - 0.4, CR_Z, 1.25, 'steelD', seg=16)
    # the machinery house (slews with the boom) and the cab
    k.bb(-1.2, 2.2, -1.3, 1.3, CR_Z, CR_Z + 2.4, 'hazY')
    for i in range(5):
        x = -0.9 + i * 0.6
        N.vent(k, x, CR_Z + 1.3, -1.3, 0.4, 0.8, 'orangeD', 'hazK') if i % 2 == 0 else k.bx(x - 0.25, x + 0.25, -1.304, -1.3, CR_Z + 0.2, CR_Z + 2.2, 'orangeD', ink=False)
    k.bb(-2.4, -1.2, -1.3, -0.1, CR_Z + 0.3, CR_Z + 2.6, 'hazY')
    with k.at(-1.8, -1.3, 0, 0):
        N.glazing(k, -0.45, 0.45, CR_Z + 1.2, CR_Z + 2.3, 0.0, 'hazK')
    with k.at(-2.4, -0.7, 0, -90):
        N.glazing(k, -0.45, 0.45, CR_Z + 1.2, CR_Z + 2.3, 0.0, 'hazK')
    k.bb(-2.5, -1.1, -1.4, 0.0, CR_Z + 2.6, CR_Z + 2.75, 'orangeD')
    # the A-frame (gantry) and the luffing wire sheave
    for s in (-1, 1):
        obox(k, (-0.8, s * 1.0, CR_Z + 2.4), (0.4, s * 0.6, CR_Z + 5.4), 0.16, 0.16, 'hazY', up=(0, 1, 0))
        obox(k, (1.8, s * 1.0, CR_Z + 2.4), (0.4, s * 0.6, CR_Z + 5.4), 0.16, 0.16, 'hazY', up=(0, 1, 0))
    k.tube((0.4, -0.7, CR_Z + 5.4), (0.4, 0.7, CR_Z + 5.4), 0.1, 'steelD', seg=8)
    N.ib_text.draw(k, 'SWL 15 T', 0.5, -1.312, CR_Z + 0.5, 0.26, 'ink', face='y-', font='display', shadow=None)


def crane_boom(k):
    """the lattice boom pivoted at the house front, luffed up 38 degrees, its pendant wires, the hook block"""
    with k.at(0, 0, 0, 90):
        _crane_boom(k)


def _crane_boom(k):
    a = math.radians(38)
    p0 = N.Vector((-2.4, 0.0, CR_Z + 0.8))
    d = N.Vector((-math.cos(a), 0.0, math.sin(a)))
    L = 24.0
    tip = p0 + d * L
    w0, w1 = 0.9, 0.4
    side = N.Vector((0, 1, 0))
    up = d.cross(side).normalized() * -1
    chords = []
    for (s, u) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        a0 = p0 + side * s * w0 + up * u * w0 * 0.7
        a1 = tip + side * s * w1 + up * u * w1 * 0.7
        chords.append((a0, a1))
        k.tube(a0, a1, 0.07, 'hazY', seg=8)
    for i in range(4):
        a_, b_ = chords[i]
        c_, d_ = chords[(i + 1) % 4][1], chords[(i + 1) % 4][0]
        truss_face(k, a_, b_, c_, d_, 9, 0.035, 'hazY', seg=4)
    k.bb(tip.x - 0.5, tip.x + 0.3, -0.45, 0.45, tip.z - 0.4, tip.z + 0.4, 'orangeD')
    k.tube((tip.x - 0.2, -0.2, tip.z), (tip.x - 0.2, 0.2, tip.z), 0.35, 'steel', seg=14)
    for s in (-0.5, 0.5):
        k.tube((0.4, s, CR_Z + 5.4), (tip.x, s * 0.4, tip.z + 0.4), 0.02, 'ink', seg=4, ink=False, caps=False)
    hz = 4.0
    k.tube((tip.x - 0.2, 0.0, tip.z - 0.3), (tip.x - 0.2, 0.0, hz + 0.6), 0.02, 'ink', seg=4, ink=False, caps=False)
    k.bb(tip.x - 0.45, tip.x + 0.05, -0.2, 0.2, hz, hz + 0.7, 'hazY')
    k.hull([(tip.x - 0.2 + 0.18 * math.cos(t), 0.04 * s, hz - 0.1 + 0.2 * math.sin(t)) for t in [i / 8 * math.pi + math.pi for i in range(9)] for s in (-1, 1)], 'steelD')
    k.tube((tip.x - 0.2, 0, hz), (tip.x - 0.2, 0, hz - 0.08), 0.05, 'steelD', seg=8)
    # the slung load: a four-leg sling from the hook to a cargo basket of drums and a tote, a tag line hanging
    bx_, bz = tip.x - 0.2, hz - 1.5
    for (dx, dy) in ((-0.8, -0.5), (0.8, -0.5), (0.8, 0.5), (-0.8, 0.5)):
        k.tube((bx_, 0.0, hz - 0.28), (bx_ + dx, dy, bz + 0.62), 0.012, 'ink', seg=3, ink=False, caps=False)
    k.bb(bx_ - 0.85, bx_ + 0.85, -0.55, 0.55, bz, bz + 0.08, 'orangeD')
    for (x0, x1, y0, y1) in ((-0.85, 0.85, -0.55, -0.5), (-0.85, 0.85, 0.5, 0.55), (-0.85, -0.8, -0.5, 0.5), (0.8, 0.85, -0.5, 0.5)):
        k.bx(bx_ + x0, bx_ + x1, y0, y1, bz + 0.08, bz + 0.62, 'orange')
    k.bx(bx_ - 0.75, bx_ + 0.1, -0.45, 0.45, bz + 0.08, bz + 0.7, 'wood')
    for x in (-0.6, -0.3):
        k.bx(bx_ + x - 0.02, bx_ + x + 0.02, -0.455, 0.455, bz + 0.1, bz + 0.68, 'woodD', ink=False)
    k.bb(bx_ + 0.25, bx_ + 0.75, -0.4, 0.4, bz + 0.08, bz + 0.85, 'paperW')
    k.tube((bx_ + 0.85, 0.5, bz), (bx_ + 1.1, 0.7, bz - 1.2), 0.01, 'rope', seg=3, ink=False)


# ================================================================ lifeboat in its davit [3, 7]
def lifeboat(k):
    """modelled along Y, turned so the boat lies along X with the davit behind it (the wall side)"""
    with k.at(0, 0, 0, 90):
        _lifeboat(k)


def _lifeboat(k):
    L, B = 6.8, 2.5
    z0 = 1.0
    # davit: two arms on posts with the winch, the falls down to the boat's hooks
    for y in (-2.3, 2.3):
        k.bb(0.65, 1.25, y - 0.3, y + 0.3, 0.0, 0.2, 'steelD')
        obox(k, (0.95, y, 0.2), (0.95, y, 4.6), 0.3, 0.3, 'galvD')
        obox(k, (0.95, y, 4.4), (-0.2, y, 4.9), 0.24, 0.24, 'galvD', up=(0, 1, 0))
        k.tube((-0.2, y, 4.8), (-0.2, y, z0 + 2.9), 0.02, 'ink', seg=4, ink=False, caps=False)
        k.bb(-0.34, -0.06, y - 0.1, y + 0.1, z0 + 2.75, z0 + 2.95, 'hazY')
    k.bb(0.6, 1.3, -0.6, 0.6, 0.3, 1.2, 'greenD')
    k.tube((0.95, -0.6, 0.85), (0.95, 0.6, 0.85), 0.32, 'steelD', seg=14)
    # hull: a lofted orange hull on keel chocks (stations along Y), the white canopy with portholes and hatches
    st = []
    for i in range(9):
        t = i / 8
        y = -L / 2 + t * L
        w = B / 2 * math.sin(math.pi * (0.08 + 0.84 * t)) ** 0.5
        st.append((y, w))
    pts = []
    for (y, w) in st:
        for (u, zz) in ((0.0, z0 - 0.05), (0.75, z0 + 0.25), (1.0, z0 + 0.9)):
            pts.append((w * u, y, zz))
            pts.append((-w * u, y, zz))
    k.hull(pts, 'orange')
    k.bx(-B / 2 + 0.05, B / 2 - 0.05, -L / 2 + 0.4, L / 2 - 0.4, z0 + 0.86, z0 + 0.94, 'orangeD')
    cp = []
    for (y, w) in st[1:-1]:
        for (u, zz) in ((0.92, z0 + 0.9), (0.7, z0 + 1.7), (0.3, z0 + 2.05)):
            cp.append((w * u, y, zz))
            cp.append((-w * u, y, zz))
    k.hull(cp, 'paperW')
    for i in range(4):
        y = -1.5 + i * 1.0
        for s in (-1, 1):
            w = [w_ for (y_, w_) in st if abs(y_ - y) < 0.5][0] if any(abs(y_ - y) < 0.5 for (y_, w_) in st) else B / 2 * 0.9
            k.tube((s * (w * 0.86), y, z0 + 1.35), (s * (w * 0.86 + 0.05), y, z0 + 1.35), 0.12, 'glass', seg=10, ink=False)
            k.tube((s * (w * 0.86 - 0.01), y, z0 + 1.35), (s * (w * 0.86 + 0.03), y, z0 + 1.35), 0.15, 'orange', seg=10, ink=False)
    k.bb(-0.5, 0.5, 1.2, 2.0, z0 + 1.95, z0 + 2.3, 'orange')
    k.bb(-0.42, 0.42, -2.2, -1.5, z0 + 1.85, z0 + 2.2, 'orange')
    for y in (-2.3, 2.3):
        k.bb(-0.12, 0.12, y - 0.12, y + 0.12, z0 + 2.05, z0 + 2.8, 'steelD')
    for s in (-1, 1):
        N.ib_text.draw(k, 'KB-A  1', s * (B / 2 * 0.98), 0.4, z0 + 0.35, 0.28, 'paperW', face='x+' if s > 0 else 'x-', font='display', shadow='ink')
    for y in (-2.0, 2.0):
        # keel chocks: a shaped cradle with a rubber pad where the hull rests
        k.hull([(sx * 0.8, y + sy * 0.12, 0.0) for sx in (-1, 1) for sy in (-1, 1)] + [(sx * 0.55, y + sy * 0.12, z0 - 0.12) for sx in (-1, 1) for sy in (-1, 1)]
               + [(sx * 0.3, y + sy * 0.12, z0 - 0.06) for sx in (-1, 1) for sy in (-1, 1)], 'steelD')
        k.bb(-0.45, 0.45, y - 0.13, y + 0.13, z0 - 0.1, z0 - 0.02, 'rubber', ink=False)
    k.col(-B / 2, B / 2, -L / 2, L / 2, 0.0, z0 + 2.1)
    for y in (-2.3, 2.3):
        k.col(0.65, 1.25, y - 0.3, y + 0.3, 0.0, 4.6)


# ================================================================ turbine generator package [6, 3]
def turbine(k):
    k.bb(-2.95, 2.95, -1.45, 1.45, 0.0, 0.25, 'steelD')
    k.bb(-2.8, 2.8, -1.3, 1.3, 0.25, 3.2, 'blueP')
    for i in range(12):
        x = -2.8 + (i + 0.5) * 5.6 / 12
        k.seam_v(x, 0.3, 3.15, -1.3, 'blueD', t=0.02)
        k.bx(x - 0.01, x + 0.01, 1.3 - 0.003, 1.304, 0.3, 3.15, 'blueD', ink=False)
    k.bb(-2.85, 2.85, -1.35, 1.35, 3.2, 3.35, 'blueD')
    # doors, louvres, the nameplate, the exhaust duct and stack, the air intake filter house on top
    for x in (-1.6, 1.2):
        k.bx(x - 0.45, x + 0.45, -1.304, -1.3, 0.3, 2.4, 'blueD', ink=False)
        k.bx(x + 0.25, x + 0.35, -1.33, -1.304, 1.1, 1.3, 'chrome', ink=False)
    N.vent(k, -0.2, 1.8, -1.3, 1.0, 0.9, 'blueD', 'steelD')
    N.vent(k, 2.3, 1.0, -1.3, 0.6, 1.2, 'blueD', 'steelD')
    yb = frame_board(k, -0.65, 0.25, 0.55, 0.95, -1.3, 'paperW', 'blueD', d=0.012, bw=0.02)
    k.text('TG-1  24 MW', 0.1, -0.2, yb - 0.006, 0.7, 'blueD', font='display', maxw=0.8)
    k.bb(-2.6, -0.6, -1.4, 1.4, 3.35, 5.3, 'steelL')
    for i in range(6):
        z = 3.6 + i * 0.28
        k.bx(-2.55, -0.65, -1.43, -1.4, z, z + 0.12, 'steel', ink=False)
    k.bb(-2.7, -0.5, -1.5, 1.5, 5.3, 5.45, 'steel')
    k.tube((1.6, 0.0, 3.3), (1.6, 0.0, 9.5), 0.75, 'steel', seg=14)
    k.tube((1.6, 0.0, 9.5), (1.6, 0.0, 9.9), 0.82, 'steelD', seg=14)
    for z in (5.0, 7.0, 8.8):
        k.tube((1.6, 0, z - 0.04), (1.6, 0, z + 0.04), 0.79, 'steelD', seg=14, ink=False)
    for s in (-1, 1):
        obox(k, (1.6 + s * 0.75, 0, 7.5), (1.6 + s * 1.2, 0, 3.35), 0.08, 0.08, 'steelD', up=(0, 1, 0))
    k.col(-2.95, 2.95, -1.45, 1.45, 0.0, 3.35)


# ================================================================ helideck [14, 14] (zone 2 landmark)
HT = 4.0


def helideck(k):
    S = 7.0
    th = 0.32
    # columns (3 x 3) with knee braces high up, girders, the deck slab
    for x in (-5.5, 0.0, 5.5):
        for y in (-5.5, 0.0, 5.5):
            if x == 0 and y == 0:
                continue
            k.cylz(x, y, 0.0, HT - th - 0.5, 0.25, 'orange', seg=10)
            k.bb(x - 0.45, x + 0.45, y - 0.45, y + 0.45, 0.0, 0.05, 'steelD', ink=False)
            k.cylz(x, y, 0.3, 0.75, 0.268, 'hazY', seg=10, bevel=False, ink=False)
            for (dx, dy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if abs(x + dx * 2.4) > S or abs(y + dy * 2.4) > S:
                    continue
                obox(k, (x, y, HT - th - 1.6), (x + dx * 1.3, y + dy * 1.3, HT - th - 0.5), 0.12, 0.12, 'orangeD', up=(dy, -dx, 0) if (dx or dy) else (0, 0, 1))
    for y in (-5.5, 0.0, 5.5):
        i_beam(k, (-S + 0.3, y, HT - th - 0.3), (S - 0.3, y, HT - th - 0.3), 0.5, 0.3, 'orangeD')
    for x in (-5.5, 0.0, 5.5):
        i_beam(k, (x, -S + 0.3, HT - th - 0.32), (x, S - 0.3, HT - th - 0.32), 0.44, 0.26, 'orangeD')
    k.bb(-S, S, -S, S, HT - th, HT, 'heliG')
    # markings: the perimeter line, the yellow touchdown circle, the white H, the name and weight boxes
    zt = HT + 0.004
    for (x0, x1, y0, y1) in ((-S + 0.2, S - 0.2, -S + 0.2, -S + 0.5), (-S + 0.2, S - 0.2, S - 0.5, S - 0.2), (-S + 0.2, -S + 0.5, -S + 0.5, S - 0.5), (S - 0.5, S - 0.2, -S + 0.5, S - 0.5)):
        k.qz(x0, x1, y0, y1, zt, 1, 'heliW')
    for i in range(24):
        a0, a1 = i / 24 * TAU, (i + 1) / 24 * TAU
        k.poly([(math.cos(a0) * 3.5, math.sin(a0) * 3.5, zt), (math.cos(a1) * 3.5, math.sin(a1) * 3.5, zt),
                (math.cos(a1) * 4.25, math.sin(a1) * 4.25, zt), (math.cos(a0) * 4.25, math.sin(a0) * 4.25, zt)], 'hazY', (0, 0, 1))
    for (x0, x1, y0, y1) in ((-1.6, -0.9, -2.0, 2.0), (0.9, 1.6, -2.0, 2.0), (-0.9, 0.9, -0.35, 0.35)):
        k.qz(x0, x1, y0, y1, zt, 1, 'heliW')
    k.qz(-S + 1.2, -S + 3.4, -S + 0.8, -S + 1.8, zt, 1, 'redP')
    N.ib_text.draw(k, '12.8', -S + 2.3, -S + 1.3, zt + 0.003, 0.6, 'heliW', face='up', font='display', valign='m', shadow=None)
    N.ib_text.draw(k, 'KB-A', 0.0, -S + 1.6, zt + 0.003, 1.2, 'heliW', face='up', font='display', valign='m', shadow=None)
    N.ib_text.draw(k, '9.2t', S - 2.2, S - 1.3, zt + 0.003, 0.6, 'heliW', face='upr', font='display', valign='m', shadow=None)
    # the deck edge: a gutter and the perimeter lights (green domes in guards), the safety nets on outriggers
    for s in (-1, 1):
        for along in ('x', 'y'):
            for i in range(7):
                t = -S + 1.0 + i * (2 * S - 2.0) / 6
                x, y = (t, s * (S - 0.12)) if along == 'x' else (s * (S - 0.12), t)
                if i % 3 == 0:
                    k.cylz(x, y, HT, HT + 0.05, 0.1, 'steelD', seg=8, ink=False)
                    N.dome(k, (x, y, HT + 0.05), (0, 0, 1), 0.07, 0.06, 'greenP', seg=8, rings=2, ink=False)
    for s in (-1, 1):
        for along in ('x', 'y'):
            if along == 'x' and s < 0:
                segs = [(-S, -4.4), (-1.6, 1.6), (4.4, S)]
            else:
                segs = [(-S, S)]
            for (u0, u1) in segs:
                n = max(1, int((u1 - u0) / 3.2))
                for i in range(n + 1):
                    u = u0 + (u1 - u0) * i / n
                    a = (u, s * S, HT - 0.1) if along == 'x' else (s * S, u, HT - 0.1)
                    b = (u, s * (S + 1.4), HT + 0.2) if along == 'x' else (s * (S + 1.4), u, HT + 0.2)
                    k.tube(a, b, 0.03, 'galvD', seg=6, ink=False)
                if along == 'x':
                    k.quad([(u0, s * S, HT - 0.12), (u1, s * S, HT - 0.12), (u1, s * (S + 1.4), HT + 0.18), (u0, s * (S + 1.4), HT + 0.18)], 'netG', (0, 0, 1))
                    k.tube((u0, s * (S + 1.4), HT + 0.2), (u1, s * (S + 1.4), HT + 0.2), 0.025, 'galvD', seg=6, ink=False)
                else:
                    k.quad([(s * S, u0, HT - 0.12), (s * S, u1, HT - 0.12), (s * (S + 1.4), u1, HT + 0.18), (s * (S + 1.4), u0, HT + 0.18)], 'netG', (0, 0, 1))
                    k.tube((s * (S + 1.4), u0, HT + 0.2), (s * (S + 1.4), u1, HT + 0.2), 0.025, 'galvD', seg=6, ink=False)
    # the windsock on its mast at the north-east corner
    wx, wy = S - 0.4, S - 0.4
    k.tube((wx, wy, HT), (wx, wy, HT + 4.5), 0.05, 'paperW', seg=8)
    k.tube((wx, wy, HT + 4.4), (wx - 0.4, wy, HT + 4.4), 0.03, 'steelD', seg=6)
    for i in range(5):
        x0 = wx - 0.4 - i * 0.42
        r0, r1 = 0.32 - i * 0.04, 0.28 - i * 0.04
        k.tube((x0, wy, HT + 4.4 - i * 0.08), (x0 - 0.42, wy, HT + 4.4 - (i + 1) * 0.08), r0, 'orange' if i % 2 == 0 else 'paperW', seg=10, r2=r1, caps=(i == 4))
    k.col(-S, S, -S, S, HT - th, HT, True)
    for x in (-5.5, 0.0, 5.5):
        for y in (-5.5, 0.0, 5.5):
            if not (x == 0 and y == 0):
                k.col(x - 0.3, x + 0.3, y - 0.3, y + 0.3, 0.0, HT - th)


# ================================================================ helicopter [5, 12] (on the helideck layer)
def helicopter(k):
    """a twin-engine offshore helicopter: lofted fuselage, cockpit glazing, cabin windows and sliding door, sponsons
    with the main wheels, the nose wheel, engine cowling with exhausts, the tail boom, fin, tail rotor and the
    four-blade main rotor, drooping at rest; white with an orange cheatline and the registration"""
    st = [(-5.7, 0.2, 0.62, 0.95), (-5.3, 0.55, 0.42, 1.5), (-4.7, 0.85, 0.32, 1.95), (-4.0, 1.0, 0.28, 2.2), (-3.0, 1.06, 0.27, 2.35),
          (-1.0, 1.08, 0.27, 2.36), (0.6, 1.06, 0.3, 2.3), (1.6, 0.92, 0.45, 2.2), (2.3, 0.6, 0.85, 2.05)]
    pts = []
    for (y, w, z0, z1) in st:
        zc, hz = (z0 + z1) / 2, (z1 - z0) / 2
        for i in range(10):
            a = i / 10 * TAU
            ca, sa = math.cos(a), math.sin(a)
            pts.append((w * math.copysign(abs(ca) ** 0.7, ca), -y, zc + hz * math.copysign(abs(sa) ** 0.8, sa)))
    # white upper body, the grey belly below the cheatline
    k.hull(pts, lambda f: 'cladD' if f.calc_center_median().z < 0.75 else 'paperW')
    # tail boom, fin and tail rotor
    tb = []
    for (y, w, z0, z1) in ((2.2, 0.45, 1.2, 2.1), (7.4, 0.16, 1.85, 2.15)):
        for (u, zz) in ((1.0, z0), (1.0, z1)):
            tb.append((w * u, -y, zz))
            tb.append((-w * u, -y, zz))
    k.hull(tb, 'paperW')
    k.hull([(0.06, -7.0, 2.0), (-0.06, -7.0, 2.0), (0.04, -7.7, 3.4), (-0.04, -7.7, 3.4), (0.06, -7.6, 2.0), (-0.06, -7.6, 2.0), (0.04, -8.0, 3.3), (-0.04, -8.0, 3.3)], 'orange')
    k.tube((0.12, -7.75, 3.0), (0.22, -7.75, 3.0), 0.12, 'steelD', seg=10)
    for i in range(4):
        a = i * math.pi / 2 + 0.4
        k.hull([(0.23, -7.75, 3.0), (0.25, -7.75, 3.0), (0.23, -7.75 + math.cos(a) * 1.0, 3.0 + math.sin(a) * 1.0), (0.25, -7.75 + math.cos(a + 0.12) * 1.0, 3.0 + math.sin(a + 0.12) * 1.0)], 'hazK', ink=False)
    k.hull([(1.6, -6.4, 2.0), (-1.6, -6.4, 2.0), (1.6, -6.9, 2.05), (-1.6, -6.9, 2.05), (1.6, -6.5, 2.1), (-1.6, -6.5, 2.1)], 'paperW')
    # cockpit glazing, cabin windows, the cheatline, laid on the hull surface (x of the side at height z)
    def side_x(z, w=1.06, zc=1.31, hz=1.04):
        sa = min(1.0, abs(z - zc) / hz) ** 1.25
        return w * max(0.0, 1.0 - sa * sa) ** 0.35 + 0.01
    for s in (-1, 1):
        k.quad([(s * side_x(1.25, 0.8), 4.5, 1.25), (s * side_x(1.25, 0.98), 3.7, 1.25), (s * side_x(2.0, 0.98), 3.7, 2.0), (s * side_x(1.8, 0.8), 4.5, 1.8)], 'glass', (s, 0, 0))
        for i in range(5):
            y = -(2.6 - i * 0.75)
            za, zb = 1.32, 1.78
            k.quad([(s * side_x(za), y - 0.24, za), (s * side_x(za), y + 0.24, za), (s * side_x(zb), y + 0.24, zb), (s * side_x(zb), y - 0.24, zb)], 'glass', (s, 0, 0.2))
        for (za, zb, y0, y1) in ((0.62, 0.7, -3.0, 2.0), (0.42, 0.62, -0.1, 1.2)):
            k.quad([(s * side_x(za), y0, za), (s * side_x(za), y1, za), (s * side_x(zb), y1, zb), (s * side_x(zb), y0, zb)], 'orange', (s, 0, -0.2))
        N.ib_text.draw(k, 'G-KBAX', s * 0.068, -7.45, 2.4, 0.13, 'blueD', face='x+' if s > 0 else 'x-', font='display', shadow=None)
    k.quad([(-0.6, 4.62, 1.82), (0.6, 4.62, 1.82), (0.4, 3.75, 2.32), (-0.4, 3.75, 2.32)], 'glass', (0, 1, 0.6))
    # sponsons with main wheels, the nose wheel
    for s in (-1, 1):
        k.hull([(s * (1.0 + 0.5 * math.sin(a) * w), y, 0.62 + 0.3 * math.cos(a)) for (y, w) in ((0.85, 0.5), (0.5, 1.0), (-0.6, 1.0), (-0.95, 0.5)) for a in (0.0, 0.8, 1.6, 2.4, 3.14)], 'paperW')
        k.tube((s * 1.25, -0.1, 0.32), (s * 1.45, -0.1, 0.32), 0.32, 'rubber', seg=14)
        k.tube((s * 1.24, -0.1, 0.32), (s * 1.46, -0.1, 0.32), 0.16, 'steel', seg=10, ink=False)
    k.tube((-0.1, 4.2, 0.22), (0.1, 4.2, 0.22), 0.22, 'rubber', seg=12)
    k.tube((0, 4.2, 0.22), (0, 4.1, 0.6), 0.05, 'steel', seg=6)
    # engine cowling, exhausts, the rotor head and blades
    k.hull([(0.7, 2.0, 2.3), (-0.7, 2.0, 2.3), (0.7, -2.4, 2.3), (-0.7, -2.4, 2.3), (0.5, 1.6, 2.9), (-0.5, 1.6, 2.9), (0.45, -1.9, 2.85), (-0.45, -1.9, 2.85)], 'paperW')
    for s in (-1, 1):
        k.tube((s * 0.45, -1.8, 2.6), (s * 0.72, -2.4, 2.65), 0.16, 'steelD', seg=10)
    k.cylz(0, 0, 2.85, 3.3, 0.18, 'steelD', seg=12)
    k.cylz(0, 0, 3.3, 3.5, 0.45, 'steel', seg=14)
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        d = (math.cos(a), math.sin(a))
        r0, r1 = 0.4, 8.2
        w = 0.28
        n = (-d[1], d[0])
        k.hull([(d[0] * r0 + n[0] * w, d[1] * r0 + n[1] * w, 3.42), (d[0] * r0 - n[0] * w, d[1] * r0 - n[1] * w, 3.42),
                (d[0] * r1 + n[0] * w, d[1] * r1 + n[1] * w, 3.0), (d[0] * r1 - n[0] * w, d[1] * r1 - n[1] * w, 3.0),
                (d[0] * r0, d[1] * r0, 3.48), (d[0] * r1, d[1] * r1, 3.05)], 'hazK')
        k.hull([(d[0] * (r1 - 0.5) + n[0] * w * 1.01, d[1] * (r1 - 0.5) + n[1] * w * 1.01, 3.035), (d[0] * (r1 - 0.5) - n[0] * w * 1.01, d[1] * (r1 - 0.5) - n[1] * w * 1.01, 3.035),
                (d[0] * r1 * 1.002 + n[0] * w * 1.01, d[1] * r1 * 1.002 + n[1] * w * 1.01, 3.0), (d[0] * r1 * 1.002 - n[0] * w * 1.01, d[1] * r1 * 1.002 - n[1] * w * 1.01, 3.0),
                (d[0] * (r1 - 0.25), d[1] * (r1 - 0.25), 3.08)], 'hazY', ink=False)
    k.col(-1.1, 1.1, -5.5, 4.9, 0.0, 2.4)
    k.col(-0.5, 0.5, -7.8, -5.5, 1.2, 2.2)


def build_big(pal, ao):
    k = kit(pal).begin(); derrick(k); k.finish('Landmark_Derrick', ao=ao)
    k = kit(pal).begin(); derrick_top(k); k.finish('Landmark_DerrickTop', ao=ao)
    k = kit(pal).begin(); separator(k, 0); k.finish('Separator', ao=ao)
    k = kit(pal).begin(); separator_pipes(k, 0); k.finish('Separator_Pipes', ao=ao)
    k = kit(pal).begin(); crane(k); k.finish('Crane', ao=ao)
    k = kit(pal).begin(); crane_boom(k); k.finish('Crane_Boom', ao=ao)
    k = kit(pal).begin(); lifeboat(k); k.finish('Lifeboat', ao=ao)
    k = kit(pal).begin(); turbine(k); k.finish('Turbine', ao=ao)
    k = kit(pal).begin(); helideck(k); k.finish('Landmark_Helideck', ao=ao)
    k = kit(pal).begin(); helicopter(k); k.finish('Helicopter', ao=ao)
