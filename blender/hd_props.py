"""kit-hydrodam props: the yard's transformers, the switchyard gantry with its insulator strings, circuit breakers,
stacked stoplogs, jersey and portable barriers, flood light poles; the hall's switchgear lineup, governor oil units,
the spherical inlet valves; drums, crates, gas bottles, cable reels, tool chests and work lights for both (see
hd_base.py). Every prop is built from real sub-parts; small details are ink=False, >= 3 mm proud."""
import math

import nk_lib as N
from nk_lib import obox, frame_board, shape, circ, i_beam
from hd_base import kit

TAU = N.TAU


def insulator(k, a, b, r, sheds, c='porc', cl='porcL'):
    """a porcelain insulator from a to b: a core with `sheds` alternating big and small sheds, metal end caps"""
    a, b = N.Vector(a), N.Vector(b)
    d = b - a
    k.tube(a, b, r * 0.45, c, seg=8)
    for i in range(sheds):
        t = (i + 0.5) / sheds
        p = a + d * t
        rr = r * (1.0 if i % 2 == 0 else 0.75)
        k.tube(p - d.normalized() * 0.012, p + d.normalized() * 0.012, rr, cl if i % 2 else c, seg=8, ink=(i % 2 == 0))
    for p in (a, b):
        k.tube(p - d.normalized() * 0.02, p + d.normalized() * 0.05, r * 0.55, 'galvD', seg=8, ink=False)


# ================================================================ yard (zone 1)
def transformer(k):
    """a generator step-up transformer [4, 3]: the tank on its skid, radiator banks with cooling fans on both long
    sides, three HV bushings and their arcing horns, the conservator with its oil gauge, the cable box, the rating
    plate"""
    k.bb(-1.9, 1.9, -1.3, 1.3, 0.0, 0.25, 'steelD')
    for x in (-1.6, 1.6):
        k.bx(x - 0.1, x + 0.1, -1.4, 1.4, 0.0, 0.12, 'hazK', ink=False)
    k.bb(-1.2, 1.2, -0.75, 0.75, 0.25, 2.6, 'steel')
    k.bb(-1.28, 1.28, -0.83, 0.83, 2.6, 2.75, 'steelD')
    for x in (-0.6, 0.0, 0.6):
        k.bx(x - 0.04, x + 0.04, -0.79, -0.75, 0.4, 2.5, 'steelD', ink=False)
        k.bx(x - 0.04, x + 0.04, 0.75, 0.79, 0.4, 2.5, 'steelD', ink=False)
    # radiators: banks of fins on headers, a fan under each bank
    for sy in (-1, 1):
        y0 = sy * 0.78
        y1 = sy * 1.25
        a, b = sorted((y0, y1))
        k.tube((-1.05, (a + b) / 2, 2.3), (1.05, (a + b) / 2, 2.3), 0.07, 'steelD', seg=8)
        k.tube((-1.05, (a + b) / 2, 0.55), (1.05, (a + b) / 2, 0.55), 0.07, 'steelD', seg=8)
        for i in range(9):
            x = -1.0 + i * 0.25
            k.bx(x - 0.035, x + 0.035, a, b, 0.6, 2.25, 'galv' if i % 2 else 'steel')
    k.col(-1.9, 1.9, -1.3, 1.3, 0.0, 2.75)


def transformer_top(k):
    """the transformer's lid gear (placed with the tank): three HV bushings with their arcing horns, the neutral, the
    conservator on its brackets with the oil gauge and breather, the cable box, the rating plate, the warning sign"""
    # bushings on the lid: three HV, the neutral, with conductors and arcing horns
    for i, x in enumerate((-0.7, 0.0, 0.7)):
        insulator(k, (x, -0.3, 2.75), (x, -0.3, 3.95), 0.13, 7)
        k.tube((x, -0.3, 3.98), (x, -0.3, 4.15), 0.05, 'copper', seg=6)
        k.tube((x - 0.15, -0.3, 2.95), (x - 0.15, -0.3, 3.4), 0.012, 'galvD', seg=3, ink=False)
    insulator(k, (0.95, 0.35, 2.75), (0.95, 0.35, 3.35), 0.08, 4)
    # conservator tank on brackets, its oil level gauge and the breather
    k.tube((-1.0, 0.45, 3.45), (0.7, 0.45, 3.45), 0.3, 'steel', seg=12)
    N.dome(k, (-1.0, 0.45, 3.45), (-1, 0, 0), 0.3, 0.08, 'steel', seg=12, rings=1)
    N.dome(k, (0.7, 0.45, 3.45), (1, 0, 0), 0.3, 0.08, 'steel', seg=12, rings=1)
    for x in (-0.7, 0.4):
        obox(k, (x, 0.45, 2.75), (x, 0.45, 3.2), 0.06, 0.06, 'steelD')
    k.tube((0.75, 0.45, 3.45), (0.95, 0.45, 3.45), 0.04, 'steelD', seg=6, ink=False)
    k.cylz(0.95, 0.45, 3.0, 3.42, 0.06, 'glassL', seg=8, ink=False)
    k.tube((-0.4, 0.45, 3.2), (-0.4, 0.2, 2.75), 0.03, 'steelD', seg=6, ink=False)
    # the cable box on the end, the rating plate and the warning sign on the front
    k.bb(1.2, 1.6, -0.5, 0.5, 0.6, 1.7, 'steelD')
    k.tube((1.4, 0.0, 0.25), (1.4, 0.0, 0.6), 0.11, 'cableB', seg=8)
    k.bx(-0.3, 0.3, -0.77, -0.755, 1.4, 1.8, 'paperW', ink=False)
    for j in range(4):
        k.bx(-0.26, 0.2 - j * 0.04, -0.774, -0.77, 1.48 + j * 0.07, 1.5 + j * 0.07, 'hazK', ink=False)
    shape(k, [(-0.75, 1.3), (-0.45, 1.3), (-0.6, 1.56)], 'hazY', -0.758, lit='paperW', dark='craneYD')


def yard_gantry(k):
    """a switchyard gantry [2, 2]: a lattice tower of angle iron to 9 m, the crossarm, insulator strings hanging the
    conductors, a busbar support post with its post insulator, the earth wire peak"""
    W = 0.7
    for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        k.tube((sx * W, sy * W, 0.0), (sx * 0.35, sy * 0.35, 9.0), 0.05, 'galv', seg=6)
    for z0, z1 in ((0.0, 2.2), (2.2, 4.4), (4.4, 6.6), (6.6, 9.0)):
        w0 = W - (W - 0.35) * z0 / 9.0
        w1 = W - (W - 0.35) * z1 / 9.0
        for s in range(4):
            a, b = [(-1, -1), (1, -1), (1, 1), (-1, 1)][s], [(-1, -1), (1, -1), (1, 1), (-1, 1)][(s + 1) % 4]
            k.tube((a[0] * w0, a[1] * w0, z0), (b[0] * w1, b[1] * w1, z1), 0.022, 'galvD', seg=4, ink=False)
            k.tube((a[0] * w1, a[1] * w1, z1), (b[0] * w1, b[1] * w1, z1), 0.025, 'galv', seg=4, ink=False)
    k.bb(-0.9, 0.9, -0.9, 0.9, 0.0, 0.25, 'conc')
    i_beam(k, (-1.0, 0.0, 9.0), (1.0, 0.0, 9.0), 0.3, 0.18, 'galv')
    for x in (-0.85, 0.0, 0.85):
        insulator(k, (x, 0.0, 8.85), (x, 0.0, 7.9), 0.11, 6)
        k.tube((x, -1.0, 7.85), (x, 1.0, 7.85), 0.035, 'copper', seg=6)
    k.tube((0.0, 0.0, 9.15), (0.0, 0.0, 10.0), 0.03, 'galv', seg=6)
    k.col(-0.8, 0.8, -0.8, 0.8, 0.0, 9.0)


def breaker(k):
    """a dead-tank circuit breaker [2, 1] on its stand: three tanks with bushings, the operating cabinet, the
    gas monitor, a ladder rung"""
    for x in (-0.8, 0.8):
        k.bx(x - 0.06, x + 0.06, -0.3, 0.3, 0.0, 1.2, 'galv')
    k.bb(-0.95, 0.95, -0.35, 0.35, 1.2, 1.32, 'galvD')
    for x in (-0.6, 0.0, 0.6):
        k.cylz(x, 0.0, 1.32, 1.95, 0.22, 'steel', seg=10)
        N.dome(k, (x, 0.0, 1.95), (0, 0, 1), 0.22, 0.08, 'steel', seg=10, rings=1)
        insulator(k, (x, 0.0, 2.02), (x, 0.0, 2.75), 0.09, 5)
    k.bb(-0.35, 0.35, -0.45, -0.2, 0.5, 1.15, 'steelL')
    k.bx(-0.3, 0.3, -0.455, -0.45, 0.56, 1.1, 'steel', ink=False)
    k.cylz(0.22, -0.46, 0.9, 0.93, 0.05, 'paperW', seg=8, ink=False)
    k.bx(-0.2, -0.05, -0.47, -0.452, 0.9, 1.0, 'lensR', ink=False)
    k.col(-0.95, 0.95, -0.4, 0.4, 0.0, 1.95)


def stoplogs(k):
    """stacked steel stoplogs [6, 1]: four girder logs with their seals and lifting eyes, on timber bearers"""
    for x in (-2.2, 0.0, 2.2):
        k.bx(x - 0.12, x + 0.12, -0.5, 0.5, 0.0, 0.14, 'woodD')
    for i in range(4):
        z = 0.14 + i * 0.36
        k.bb(-2.85, 2.85, -0.42, 0.42, z, z + 0.32, 'blueP' if i % 2 else 'blueD')
        if i == 3:
            for x in (-2.0, 2.0):
                k.tube((x, -0.15, z + 0.36), (x, 0.15, z + 0.36), 0.04, 'steelD', seg=6, ink=False)
        k.bx(-2.86, 2.86, -0.44, -0.42, z + 0.04, z + 0.1, 'rubber', ink=False)
        for x in (-1.5, 0.0, 1.5):
            k.bx(x - 0.03, x + 0.03, -0.425, -0.42, z + 0.02, z + 0.3, 'blueD' if i % 2 else 'blueP', ink=False)
    k.text('STOPLOG 3', 0.12, 0.0, -0.426, 0.64, 'paperW', font='display', maxw=1.5, shadow=None)
    k.col(-2.85, 2.85, -0.45, 0.45, 0.0, 1.58)


def jersey(k):
    """a concrete jersey barrier [2, 1]: the safety-shape profile, lifting slots, a reflector, a stencil number"""
    prof = [(-0.3, 0.0), (0.3, 0.0), (0.3, 0.08), (0.2, 0.33), (0.08, 0.81), (-0.08, 0.81), (-0.2, 0.33), (-0.3, 0.08)]
    k.prism([(y, z) for (y, z) in prof], -0.97, 0.97, 'conc', axis='x')
    for x in (-0.55, 0.55):
        k.poly([(x - 0.1, -0.3005, 0.01), (x + 0.1, -0.3005, 0.01), (x + 0.1, -0.3005, 0.07), (x - 0.1, -0.3005, 0.07)], 'hazK', (0, -1, 0))
    k.poly([(-0.1, -0.215, 0.48), (0.1, -0.215, 0.48), (0.1, -0.188, 0.56), (-0.1, -0.188, 0.56)], 'lensR', (0, -1, 0.35))
    k.poly([(0.35, -0.226, 0.3), (0.75, -0.226, 0.3), (0.75, -0.2, 0.39), (0.35, -0.2, 0.39)], 'hazY', (0, -1, 0.35))
    k.col(-0.97, 0.97, -0.3, 0.3, 0.0, 0.81)


def portable_barrier(k):
    """a portable yellow-and-black barrier: two A-frame feet, the striped rails, a warning lamp"""
    for x in (-0.42, 0.42):
        k.tube((x, -0.25, 0.0), (x, 0.0, 1.0), 0.02, 'hazK', seg=5)
        k.tube((x, 0.25, 0.0), (x, 0.0, 1.0), 0.02, 'hazK', seg=5)
        k.bx(x - 0.05, x + 0.05, -0.3, 0.3, 0.0, 0.04, 'rubber', ink=False)
    for z in (0.55, 0.9):
        for i in range(6):
            x = -0.45 + i * 0.15
            k.bx(x, x + 0.15, -0.025, 0.025, z, z + 0.12, 'hazY' if i % 2 else 'hazK')
    k.cylz(0.42, 0.0, 1.02, 1.12, 0.05, 'lensR', seg=8, ink=False)
    k.cylz(0.42, 0.0, 1.0, 1.02, 0.055, 'hazK', seg=8, ink=False)
    k.col(-0.5, 0.5, -0.28, 0.28, 0.0, 1.0)


def light_pole(k):
    """a yard flood light pole: a tapered galvanised pole on its base plate and anchor bolts, two flood heads on a
    crossarm (unlit by day), the cable box"""
    k.bb(-0.22, 0.22, -0.22, 0.22, 0.0, 0.04, 'galvD')
    for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        k.cylz(sx * 0.16, sy * 0.16, 0.04, 0.1, 0.02, 'steelD', seg=6, ink=False)
    k.cylz(0, 0, 0.04, 8.0, 0.1, 'galv', seg=10, r2=0.06)
    k.bb(-0.08, 0.08, -0.16, -0.08, 1.0, 1.35, 'galvD')
    k.tube((-0.6, 0.0, 7.9), (0.6, 0.0, 7.9), 0.035, 'galv', seg=6)
    for x in (-0.5, 0.5):
        with k.at(x, -0.1, 7.75, 0):
            k.bb(-0.2, 0.2, -0.16, 0.0, -0.15, 0.15, 'steelD')
            k.bx(-0.17, 0.17, -0.165, -0.16, -0.12, 0.12, 'lens', ink=False)
    k.col(-0.15, 0.15, -0.15, 0.15, 0.0, 8.0)


# ================================================================ hall (zone 2)
def cabinet(k):
    """a switchgear lineup [3, 1]: three cubicles with louvred doors, meters, mimic lines and lamps, the plinth, a
    rubber mat in front"""
    k.bx(-1.48, 1.48, -0.4, 0.4, 0.0, 0.1, 'steelD')
    for i in range(3):
        x0 = -1.48 + i * 0.99
        x1 = x0 + 0.97
        k.bb(x0, x1, -0.38, 0.38, 0.1, 2.25, 'cream')
        k.bx(x0 + 0.05, x1 - 0.05, -0.385, -0.38, 0.2, 2.15, 'creamD', ink=False)
        N.vent(k, (x0 + x1) / 2, 0.55, -0.385, 0.6, 0.4, 'creamD', 'steelD')
        N.gauge(k, x0 + 0.3, 1.75, -0.39, 0.08, 'steelD', 'paperW', 'hazK')
        N.gauge(k, x0 + 0.62, 1.75, -0.39, 0.08, 'steelD', 'paperW', 'redP')
        for j, c in enumerate(('lensG', 'lensR', 'hazY')):
            k.bx(x0 + 0.22 + j * 0.15, x0 + 0.28 + j * 0.15, -0.396, -0.386, 1.36, 1.42, c, ink=False)
        k.bx(x0 + 0.12, x1 - 0.12, -0.392, -0.386, 1.12, 1.14, 'genG', ink=False)
        k.bx((x0 + x1) / 2 - 0.01, (x0 + x1) / 2 + 0.01, -0.392, -0.386, 1.0, 1.14, 'genG', ink=False)
        k.bx(x1 - 0.12, x1 - 0.08, -0.42, -0.386, 1.0, 1.3, 'steelL', ink=False)
        k.text('G%d' % (i + 1), 0.07, (x0 + x1) / 2, -0.392, 1.95, 'hazK', font='display', shadow=None)
    k.bx(-1.45, 1.45, -1.0, -0.42, 0.0, 0.012, 'rubber', ink=False)
    k.col(-1.48, 1.48, -0.4, 0.4, 0.0, 2.25)


def governor(k):
    """a governor oil pressure unit [2, 2]: the sump tank, two pump motors, the pressure accumulator bottles, the
    control panel with gauges, pipework with valves"""
    k.bb(-0.95, 0.95, -0.95, 0.95, 0.0, 0.9, 'genG')
    k.bb(-0.98, 0.98, -0.98, 0.98, 0.9, 0.96, 'genGD')
    for x in (-0.5, 0.2):
        k.cylz(x, 0.3, 0.96, 1.4, 0.2, 'blueP', seg=10)
        for i in range(4):
            k.cylz(x, 0.3, 1.0 + i * 0.1, 1.04 + i * 0.1, 0.215, 'blueD', seg=10, ink=False)
        k.bb(x - 0.14, x + 0.14, 0.05, 0.55, 0.96, 1.08, 'blueD')
    for y in (-0.5, -0.05):
        N.gas_bottle(k, 0.62, y, 0.96, 0.2, 1.4, 'genG', 'genGD')
    k.bb(-0.9, -0.3, -0.98, -0.88, 1.0, 1.9, 'cream')
    N.gauge(k, -0.75, 1.65, -0.985, 0.08, 'steelD', 'paperW', 'hazK')
    N.gauge(k, -0.45, 1.65, -0.985, 0.08, 'steelD', 'paperW', 'redP')
    k.bx(-0.85, -0.35, -0.99, -0.985, 1.12, 1.4, 'screen', ink=False)
    N.pipe(k, [(0.62, -0.3, 2.4), (0.62, -0.3, 2.6), (-0.2, -0.3, 2.6), (-0.2, 0.3, 2.6), (-0.2, 0.3, 1.4)], 0.04, 'steelD', seg=8, flanges=False)
    N.valve_wheel(k, (-0.2, -0.05, 2.6), (0, 1, 0), 0.1, 'redP', spokes=3)
    k.col(-0.98, 0.98, -0.98, 0.98, 0.0, 1.5)


def inlet_valve(k):
    """a spherical inlet valve [3, 3] where the penstock enters the hall: the ball body in two flanged halves, the
    penstock stub to the wall, the downstream pipe toward the unit, the trunnion and the servomotor arm, the bypass
    pipe with its small valve, the access walkway grating"""
    k.bb(-1.4, 1.4, -1.4, 1.4, 0.0, 0.2, 'concD')
    k.hull([(math.cos(a) * 1.1 * math.cos(b), math.sin(a) * 1.1 * math.cos(b) * 0.95, 1.45 + 1.1 * math.sin(b)) for a in [i / 12 * TAU for i in range(12)] for b in (-1.1, -0.5, 0.0, 0.5, 1.1)], 'genG')
    k.tube((0.0, 0.85, 1.45), (0.0, 1.5, 1.45), 0.7, 'genG', seg=14)
    N.flange(k, (0.0, 0.9, 1.45), (0, 1, 0), 0.82, 'genGD', bolt_c='steelD', nb=8, seg=14)
    k.tube((0.0, -0.85, 1.45), (0.0, -1.5, 1.45), 0.6, 'genG', seg=14)
    N.flange(k, (0.0, -0.9, 1.45), (0, -1, 0), 0.72, 'genGD', bolt_c='steelD', nb=8, seg=14)
    for sx in (-1, 1):
        k.tube((sx * 1.0, 0.0, 1.45), (sx * 1.25, 0.0, 1.45), 0.18, 'genGD', seg=10)
    obox(k, (1.3, 0.0, 1.45), (1.3, -0.9, 2.3), 0.12, 0.1, 'craneY')
    k.tube((1.3, -0.9, 2.3), (1.3, -0.9, 0.2), 0.16, 'craneY', seg=10)
    k.cylz(1.3, -0.9, 0.2, 0.32, 0.22, 'steelD', seg=10)
    N.pipe(k, [(-0.9, 1.2, 1.2), (-1.2, 1.2, 1.2), (-1.2, -1.2, 1.2), (-0.7, -1.2, 1.2)], 0.07, 'genGD', seg=8, bolt_c='steelD')
    N.valve_wheel(k, (-1.2, 0.0, 1.45), (1, 0, 0), 0.18, 'redP', spokes=3)
    k.col(-1.2, 1.2, -1.4, 1.4, 0.0, 2.55)


# ================================================================ both
def drums(k, v):
    for i, (x, y) in enumerate(((-0.21, -0.2), (0.22, 0.2)) if v == 0 else ((0.0, 0.0),)):
        N.drum(k, x, y, 0.0, 0.27 if v == 0 else 0.29, 0.88, ['blueP', 'redP', 'genG'][(i + v) % 3], rim='steelD', label='paperW' if i == 0 else None, seg=12)
    if v == 1:
        N.drum(k, -0.1, 0.0, 0.88, 0.29, 0.88, 'craneY', rim='steelD', seg=12)
    k.col(-0.48, 0.48, -0.48, 0.48, 0.0, 0.88 if v == 0 else 1.76)


def crates(k, v):
    if v == 0:
        N.crate(k, -0.45, 0.45, -0.4, 0.4, 0.0, 0.8, 'wood', 'woodD', strap='steelD', word='SPARES')
    else:
        N.crate(k, -0.46, 0.46, -0.36, 0.36, 0.0, 0.6, 'wood', 'woodD', word='BEARING')
        N.crate(k, -0.3, 0.32, -0.28, 0.28, 0.6, 1.0, 'wood', 'woodD', strap='steelD')
    k.col(-0.46, 0.46, -0.4, 0.4, 0.0, 0.8 if v == 0 else 1.0)


def gas_rack(k):
    for x in (-0.85, 0.85):
        k.bx(x - 0.03, x + 0.03, -0.25, 0.25, 0.0, 1.35, 'craneY')
    for z in (0.3, 1.1):
        k.bx(-0.85, 0.85, 0.22, 0.25, z, z + 0.05, 'craneY')
    k.bx(-0.88, 0.88, -0.28, 0.28, 0.0, 0.05, 'craneYD')
    for i, x in enumerate((-0.55, -0.18, 0.18, 0.55)):
        N.gas_bottle(k, x, 0.0, 0.05, 0.12, 1.25, ['blueP', 'paperW', 'genG', 'redP'][i], 'steelD')
    k.tube((-0.85, -0.22, 1.0), (0.85, -0.22, 1.0), 0.008, 'steelD', seg=3, ink=False)
    k.col(-0.9, 0.9, -0.28, 0.28, 0.0, 1.35)


def cable_reel(k):
    with k.at(0, 0, 0, 0):
        N.cable_drum(k, 0.0, 0.0, 0.0, 0.5, 0.55, 'wood', 'woodD', 'cableB')
    k.col(-0.3, 0.3, -0.5, 0.5, 0.0, 1.0)


def toolbox(k):
    """a rolling tool chest: drawers with handles, the top box with its lid, castors, a vice bolted to the top"""
    k.bb(-0.38, 0.38, -0.26, 0.26, 0.1, 0.95, 'redP')
    for i in range(5):
        z = 0.18 + i * 0.15
        k.bx(-0.34, 0.34, -0.265, -0.26, z, z + 0.13, 'redD', ink=False)
        k.bx(-0.12, 0.12, -0.275, -0.265, z + 0.08, z + 0.1, 'steelL', ink=False)
    k.bb(-0.36, 0.36, -0.24, 0.24, 0.95, 1.2, 'redP')
    k.bx(-0.37, 0.37, -0.25, 0.25, 1.2, 1.23, 'rubber', ink=False)
    for (x, y) in ((-0.3, -0.2), (0.3, -0.2), (-0.3, 0.2), (0.3, 0.2)):
        k.tube((x, y - 0.03, 0.05), (x, y + 0.03, 0.05), 0.05, 'rubber', seg=8, ink=False)
        k.bx(x - 0.03, x + 0.03, y - 0.03, y + 0.03, 0.05, 0.1, 'steelD', ink=False)
    k.bb(0.05, 0.3, -0.1, 0.1, 1.23, 1.36, 'blueP')
    k.tube((0.05, 0.0, 1.32), (-0.1, 0.0, 1.32), 0.012, 'steelL', seg=4, ink=False)
    k.col(-0.38, 0.38, -0.26, 0.26, 0.0, 1.23)


def work_light(k):
    """a work light on a tripod: the telescopic mast, two lamp heads with guards (unlit by day), the cable"""
    for i in range(3):
        a = i / 3 * TAU
        k.tube((math.cos(a) * 0.45, math.sin(a) * 0.45, 0.0), (0, 0, 0.7), 0.015, 'hazK', seg=4)
    k.tube((0, 0, 0.6), (0, 0, 1.9), 0.022, 'craneY', seg=6)
    k.tube((-0.25, 0, 1.9), (0.25, 0, 1.9), 0.018, 'craneY', seg=5)
    for x in (-0.22, 0.22):
        k.bb(x - 0.13, x + 0.13, -0.12, 0.0, 1.8, 2.06, 'craneY')
        k.bx(x - 0.1, x + 0.1, -0.124, -0.12, 1.84, 2.02, 'lens', ink=False)
        for j in range(3):
            k.bx(x - 0.11, x + 0.11, -0.135, -0.127, 1.86 + j * 0.07, 1.87 + j * 0.07, 'hazK', ink=False)
    k.tube((0.0, 0.0, 0.7), (0.3, -0.2, 0.0), 0.01, 'cableO', seg=3, ink=False)
    k.col(-0.3, 0.3, -0.3, 0.3, 0.0, 1.9)


def build_props(pal, ao):
    for name, fn in (('Transformer', transformer), ('Transformer_Top', transformer_top), ('YardGantry', yard_gantry), ('Breaker', breaker), ('Stoplogs', stoplogs),
                     ('Jersey', jersey), ('Barrier', portable_barrier), ('LightPole', light_pole), ('Cabinet', cabinet),
                     ('Governor', governor), ('InletValve', inlet_valve), ('GasRack', gas_rack), ('CableReel', cable_reel),
                     ('Toolbox', toolbox), ('WorkLight', work_light)):
        k = kit(pal).begin(); fn(k); k.finish(name, ao=ao)
    for v in range(2):
        k = kit(pal).begin(); drums(k, v); k.finish('Drums_' + 'AB'[v], ao=ao)
        k = kit(pal).begin(); crates(k, v); k.finish('Crate_' + 'AB'[v], ao=ao)
