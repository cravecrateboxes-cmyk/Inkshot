"""kit-oilrig deck and work sites (the art pass): steel deck instead of a yard.

  F_Line (remodelled: 1 m of a painted walkway lane, green anti-slip between yellow edge lines, worn through at the
  joints), F_Tread (a 1.5 x 3 m chequer-plate panel welded into the deck: the raised lozenge tread, its seam and the
  corner bolts), F_Drain (a deck drain: the sump box under its grating, the gully channel running into it, the
  DRAIN stencil), F_Kick (1 m of kick plate: a yellow toe plate on its brackets round an open well bay),
  F_Laydown (the 6 x 4 m laydown area under the crane: the hatched border, SWL stencil, dunnage timbers),
  Header (6 m of the production header slung over a row of wellhead trees at 2.6 m: the line on its hangers, a
  riser down to each tree's wing valve, the flange pairs), MudPump (remodel of the pump skid as a triplex mud pump:
  the crankcase, the fluid end with three valve caps, the pulsation dampener, the discharge line, the electric
  motor and the belt guard), LQ_Stair (the quarters' external escape stair on the front, flights between the
  storeys from a landing at 3.2 m, a caged ladder down to the deck), LQ_Davit (a lifeboat hung in its davits on
  the quarters' front over the deck, its falls and winch).
Built on nk_lib.py with the or_base palette; the theme places the floor pieces in its deck pass (no collision)."""
import math

import nk_lib as N
from nk_lib import i_beam, pipe, flange, valve_wheel, railing, obox, gauge
from or_base import kit
import or_struct as S


def lane(k):
    """F_Line: 1 m of walkway lane along X: green anti-slip paint 0.84 m wide, the yellow edge lines, grit flecks"""
    rnd = N.seeded(5)
    z = 0.004
    k.quad([(-0.497, -0.36, z), (0.497, -0.36, z), (0.497, 0.36, z), (-0.497, 0.36, z)], 'greenD', (0, 0, 1))
    for s in (-1, 1):
        y0, y1 = sorted((s * 0.36, s * 0.43))
        k.quad([(-0.497, y0, z), (0.497, y0, z), (0.497, y1, z), (-0.497, y1, z)], 'hazY', (0, 0, 1))
    fl = []
    for i in range(7):     # paint worn through to the deck where boots turn, grit flecks in the green
        x, y = rnd.uniform(-0.42, 0.42), rnd.uniform(-0.3, 0.3)
        w = rnd.uniform(0.02, 0.06)
        fl.append([(x - w, y - w * 0.6, z + 0.003), (x + w, y - w * 0.4, z + 0.003), (x + w * 0.7, y + w * 0.6, z + 0.003), (x - w * 0.8, y + w * 0.5, z + 0.003)])
    k.polys(fl, 'greenP', (0, 0, 1)) if hasattr(k, 'polys') else [k.quad(q, 'greenP', (0, 0, 1)) for q in fl]


def tread(k):
    """F_Tread: a chequer-plate panel 1.5 x 3 m (along Y) welded into the deck: raised lozenges in rows, the seam
    weld, a bolt at each corner"""
    z = 0.004
    k.quad([(-0.75, -1.5, z), (0.75, -1.5, z), (0.75, 1.5, z), (-0.75, 1.5, z)], 'grate', (0, 0, 1))
    lz = []
    for i in range(6):
        for j in range(12):
            x = -0.62 + i * 0.25 + (0.125 if j % 2 else 0.0)
            y = -1.38 + j * 0.25
            if x > 0.66:
                continue
            a = 0.7 if (i + j) % 2 else -0.7
            ca, sa = math.cos(a), math.sin(a)
            L, W = 0.06, 0.012
            lz.append([(x - ca * L - sa * W, y - sa * L + ca * W, z + 0.004), (x + ca * L - sa * W, y + sa * L + ca * W, z + 0.004),
                       (x + ca * L + sa * W, y + sa * L - ca * W, z + 0.004), (x - ca * L + sa * W, y - sa * L - ca * W, z + 0.004)])
    for q in lz:
        k.quad(q, 'galvD', (0, 0, 1))
    for (x, y) in ((-0.68, -1.43), (0.68, -1.43), (0.68, 1.43), (-0.68, 1.43)):
        k.cylz(x, y, 0.0, 0.016, 0.022, 'steelD', seg=6, ink=False)
    k.quad([(-0.75, -0.012, z + 0.002), (0.75, -0.012, z + 0.002), (0.75, 0.012, z + 0.002), (-0.75, 0.012, z + 0.002)], 'deckD', (0, 0, 1))


def drain(k):
    """F_Drain: a deck drain [1, 2]: the sump box with its grating, the gully channel feeding it from the south, the
    DRAIN stencil, a rust stain round it"""
    z = 0.004
    k.quad([(-0.42, -0.42, z), (0.42, -0.42, z), (0.42, 0.42, z), (-0.42, 0.42, z)], 'rustD', (0, 0, 1))
    k.bb(-0.3, 0.3, -0.3, 0.3, 0.0, 0.03, 'galvD')
    N.grid_paint(k, -0.27, 0.27, -0.27, 0.27, 0.034, 1, 7, lambda i, j, u, v: 'hazK' if j % 2 else 'galv')
    # the gully: a shallow channel with a grating along it
    k.bb(-0.11, 0.11, -0.95, -0.3, 0.0, 0.022, 'galvD')
    N.grid_paint(k, -0.09, 0.09, -0.93, -0.32, 0.026, 6, 1, lambda i, j, u, v: 'hazK' if i % 2 else 'galv')


def kick(k):
    """F_Kick: 1 m of kick plate along X: a yellow toe plate on two brackets, black hazard bars on it"""
    k.bb(-0.5, 0.5, -0.03, 0.03, 0.0, 0.15, 'hazY', ink=False)
    for x in (-0.3, 0.2):
        k.bx(x, x + 0.16, -0.032, -0.03, 0.02, 0.13, 'hazK', ink=False)
    for x in (-0.45, 0.45):
        k.bx(x - 0.03, x + 0.03, 0.03, 0.09, 0.0, 0.12, 'steelD', ink=False)


def laydown(k):
    """F_Laydown [6, 4]: the laydown area painted on the deck: a yellow and black hatched border, the SWL stencil,
    dunnage timbers laid ready for the load"""
    z = 0.004
    W, D, b = 3.0, 2.0, 0.18
    for (x0, x1, y0, y1) in ((-W, W, -D, -D + b), (-W, W, D - b, D), (-W, -W + b, -D + b, D - b), (W - b, W, -D + b, D - b)):
        nu = max(1, int(round((x1 - x0) / 0.3)))
        nv = max(1, int(round((y1 - y0) / 0.3)))
        N.grid_paint(k, x0, x1, y0, y1, z, nu, nv, lambda i, j, u, v: 'hazY' if (i + j) % 2 else 'hazK')
    k.text('LAYDOWN  SWL 10 T', 0.22, 0.0, -D + 0.4, z + 0.003, 'hazY', face='up', font='display', shadow=None)
    for (x, ln) in ((-1.6, 3.2), (-0.2, 3.0), (1.3, 3.2)):
        k.bb(x - 0.11, x + 0.11, -ln / 2, ln / 2, 0.0, 0.14, 'wood')
        k.bx(x - 0.112, x + 0.112, -ln / 2 + 0.3, -ln / 2 + 0.36, 0.0, 0.142, 'woodD', ink=False)


def header(k):
    """Header: 6 m of production header along X at 2.6 m over a row of trees (from one tree's centre to the next):
    the line on its hanger frames, a riser down to each tree's wing outlet, flange pairs, a valve"""
    zh = 2.6
    k.tube((-3.0, 0.0, zh), (3.0, 0.0, zh), 0.1, 'pipeY', seg=10)
    for x in (-2.99, 2.99):
        flange(k, (x, 0.0, zh), (1, 0, 0), 0.15, 'steel', bolt_c='galvD', nb=6)
    flange(k, (0.0, 0.0, zh), (1, 0, 0), 0.15, 'steel', bolt_c='galvD', nb=6)
    # the riser off the tree at each end (the tree's wing outlet is 0.85 m east of its centre at 1.75 m)
    for x in (-3.0,):
        pipe(k, [(x, 0.85, 1.75), (x, 0.85, zh - 0.25), (x, 0.3, zh - 0.25), (x, 0.0, zh - 0.1)], 0.06, 'steel', fc='steelD', bolt_c='galvD', seg=8)
    # hanger frames: a portal of two posts on the trees' skids
    for x in (-2.6, 2.6):
        for s in (-1, 1):
            k.tube((x, s * 0.42, 0.0), (x, s * 0.42, zh + 0.25), 0.045, 'orangeD', seg=6)
        i_beam(k, (x, -0.5, zh + 0.25), (x, 0.5, zh + 0.25), 0.14, 0.1, 'orangeD', up=(0, 0, 1))
        k.tube((x, 0.0, zh + 0.18), (x, 0.0, zh + 0.1), 0.012, 'steelD', seg=4, ink=False)
    k.bb(-0.95, -0.55, -0.16, 0.16, zh - 0.17, zh + 0.17, 'redP')
    valve_wheel(k, (-0.75, 0.0, zh + 0.36), (0, 0, 1), 0.12, 'redP')
    k.tube((-0.75, 0.0, zh + 0.17), (-0.75, 0.0, zh + 0.34), 0.025, 'steel', seg=6)


def mud_pump(k, seed):
    """MudPump [3, 2] (the pump skid's place and collision): a triplex mud pump on its skid: the motor and the belt
    guard at the west end, the crankcase (power end) with its lube box, the fluid end with three valve-cap covers on
    top and three on the face, the pulsation dampener (a globe on the discharge), the discharge and suction lines"""
    for s in (-1, 1):
        i_beam(k, (-1.4, s * 0.7, 0.1), (1.4, s * 0.7, 0.1), 0.2, 0.12, 'orangeD', up=(0, 0, 1))
    k.bb(-1.36, 1.36, -0.62, 0.62, 0.02, 0.06, 'steelD')
    k.bb(-1.3, 1.3, -0.56, 0.56, 0.06, 0.2, 'steelD')
    # electric motor (DC traction motor style) on its stool, the belt guard to the pump
    k.bb(-1.3, -0.62, -0.42, 0.42, 0.2, 0.34, 'steelD')
    k.tube((-1.28, 0.0, 0.72), (-0.66, 0.0, 0.72), 0.36, 'greenP', seg=10)
    k.tube((-1.0, 0, 0.72), (-0.96, 0, 0.72), 0.385, 'greenD', seg=10, ink=False)
    N.dome(k, (-1.28, 0.0, 0.72), (-1, 0, 0), 0.3, 0.1, 'greenD', seg=10)
    k.bb(-1.1, -0.82, -0.2, 0.2, 1.06, 1.26, 'greenD')
    k.bb(-0.66, -0.42, -0.62, 0.62, 0.3, 1.5, 'hazY')
    k.bx(-0.67, -0.41, -0.6, 0.6, 0.86, 0.94, 'hazK', ink=False)
    # power end: the crankcase with a rounded top, inspection covers, the lube oil box
    k.bb(-0.42, 0.42, -0.5, 0.5, 0.2, 1.0, 'blueP')
    k.tube((-0.42, 0.0, 1.0), (0.42, 0.0, 1.0), 0.5, 'blueP', seg=10)
    for y in (-0.501, 0.501):
        for x in (-0.22, 0.18):
            k.bx(x - 0.12, x + 0.12, min(y, y + 0.01 * (1 if y > 0 else -1)), max(y, y + 0.01 * (1 if y > 0 else -1)), 0.42, 0.72, 'blueD', ink=False)
    k.bb(-0.38, -0.12, 0.5, 0.7, 0.25, 0.5, 'steelD')
    # fluid end: the block, three cylinder liners, valve covers on top and on the face
    k.bb(0.42, 0.62, -0.46, 0.46, 0.25, 1.05, 'steel')
    k.bb(0.62, 1.12, -0.5, 0.5, 0.25, 0.95, 'steelD')
    for y in (-0.3, 0.0, 0.3):
        k.cylz(0.87, y, 0.95, 1.07, 0.11, 'steel', seg=6)
        k.cylz(0.87, y, 1.07, 1.11, 0.13, 'redP', seg=8, ink=False)
        k.tube((1.12, y, 0.6), (1.2, y, 0.6), 0.11, 'steel', seg=6)
        k.tube((1.2, y, 0.6), (1.23, y, 0.6), 0.13, 'redP', seg=8, ink=False)
    # the pulsation dampener on the discharge, the discharge line up and away, the suction manifold under
    pipe(k, [(0.87, 0.5, 0.82), (0.87, 0.72, 0.82), (0.87, 0.72, 1.3)], 0.08, 'steel', fc='steelD', bolt_c='galvD', seg=10)
    k.cylz(0.87, 0.72, 1.3, 1.36, 0.14, 'steelD', seg=10, ink=False)
    N.dome(k, (0.87, 0.72, 1.36), (0, 0, 1), 0.28, 0.28, 'redP', seg=10)
    N.dome(k, (0.87, 0.72, 1.36), (0, 0, -1), 0.28, 0.1, 'redD', seg=10)
    gauge(k, 0.6, 1.5, 0.45, 0.06, 'steelD', 'paperW', 'redP')
    pipe(k, [(1.12, -0.42, 0.33), (1.45, -0.42, 0.33)], 0.11, 'pipeB', fc='steelD', bolt_c='galvD', seg=10)
    k.col(-1.45, 1.5, -0.75, 0.75, 0.0, 1.2)
    k.col(0.55, 0.95, -0.35, 0.95, 1.2, 1.7)


LQ_ST = 3.2


def lq_stair(k):
    """LQ_Stair [8 along X]: the quarters' external escape stair on the front (the module's face at y = -0.5, the
    stair out over the wall cell): a landing at each storey from 3.2 m, flights between them, galvanised rails, the
    support brackets, a caged ladder from the first landing down to the deck"""
    yf = -0.5
    y0, y1 = yf - 1.05, yf - 0.02
    for st in range(1, 4):
        z = st * LQ_ST
        k.bb(-4.0, -2.6, y0, y1, z - 0.12, z, 'grate')
        k.bb(2.6, 4.0, y0, y1, z - 0.12, z, 'grate') if st < 3 else None
        for x in (-3.9, -2.7):
            obox(k, (x, yf - 0.02, z - 0.13), (x, y0 + 0.05, z - 0.13), 0.08, 0.12, 'orangeD')
            k.tube((x, y0 + 0.05, z - 0.1), (x, yf - 0.02, z - 0.75), 0.03, 'orangeD', seg=5, ink=False)
        railing(k, -4.0, -2.6, y0 + 0.03, z, 'galv', h=1.05, posts=0.7, toe='hazY', end_posts=(True, True), seg=5)
    # flights: up from the west landing to the east landing of the storey above, then back
    for st in range(1, 3):
        za, zb = st * LQ_ST, (st + 1) * LQ_ST
        if st % 2:
            a, b = (-2.6, za), (2.6, zb)
        else:
            a, b = (2.6, za), (-2.6, zb)
        obox(k, (a[0], y0 + 0.5, a[1] - 0.06), (b[0], y0 + 0.5, b[1] - 0.06), 0.95, 0.14, 'orangeD')
        n = 14
        for i in range(n):
            t = (i + 0.5) / n
            x = a[0] + (b[0] - a[0]) * t
            z = a[1] + (b[1] - a[1]) * t
            k.bx(x - 0.13, x + 0.13, y0 + 0.08, y1 - 0.06, z, z + 0.03, 'grate', ink=False)
        k.tube((a[0], y0 + 0.04, a[1] + 1.0), (b[0], y0 + 0.04, b[1] + 1.0), 0.025, 'galv', seg=5)
    k.bb(2.6, 4.0, y0, y1, 3 * LQ_ST - 0.12, 3 * LQ_ST, 'grate')
    railing(k, 2.6, 4.0, y0 + 0.03, 3 * LQ_ST, 'galv', h=1.05, posts=0.7, toe='hazY', seg=5)
    # the caged ladder from the first landing down to the deck (in the wall cell)
    N.ladder(k, -3.3, yf - 0.004, 0.0, LQ_ST - 0.12, 'galv', cage=False)


def lq_davit(k):
    """LQ_Davit [6 along X]: a lifeboat hung in its davits on the quarters' front over the deck: two davit arms
    bolted to the front at the third storey, the falls down to the boat's hooks, the boat (orange hull, white canopy,
    its windows and hatch), the davit winch and its wire"""
    yf = -0.5
    zt = 3 * LQ_ST + 0.6
    for x in (-2.4, 2.4):
        k.bb(x - 0.18, x + 0.18, yf - 0.06, yf, zt - 1.6, zt + 0.4, 'steelD')
        obox(k, (x, yf - 0.06, zt - 1.4), (x, yf - 2.1, zt + 0.3), 0.22, 0.26, 'orangeD')
        obox(k, (x, yf - 0.06, zt + 0.2), (x, yf - 2.1, zt + 0.32), 0.18, 0.18, 'orangeD')
        k.cylz(x, yf - 2.1, zt + 0.1, zt + 0.45, 0.16, 'steelD', seg=10)
        k.tube((x, yf - 2.1, zt + 0.05), (x, yf - 2.0, zt - 2.0), 0.015, 'ink', seg=4, ink=False)
    # the boat hung at the third storey: hull, gunwale band, canopy, windows, the hatch
    zb = zt - 3.6
    hull = []
    for i in range(9):
        t = -1 + 2 * i / 8
        x = t * 2.9
        w = 0.95 * math.sqrt(max(0.0, 1 - t ** 8)) + 0.02
        for (yy, zz) in ((w, 0.75), (w * 0.82, 0.25), (w * 0.35, 0.0)):
            hull += [(x, yf - 2.0 + yy, zb + zz), (x, yf - 2.0 - yy, zb + zz)]
    k.hull(hull, lambda f: 'orange' if f.normal.z > -0.6 else 'orangeD')
    canopy = []
    for i in range(7):
        t = -1 + 2 * i / 6
        x = t * 2.6
        w = 0.85 * math.sqrt(max(0.0, 1 - t ** 6)) + 0.02
        for (yy, zz) in ((w, 0.72), (w * 0.85, 1.25), (w * 0.4, 1.45)):
            canopy += [(x, yf - 2.0 + yy, zb + zz), (x, yf - 2.0 - yy, zb + zz)]
    k.hull(canopy, lambda f: 'clad' if f.normal.z > 0.3 else 'cladD')
    for x in (-1.6, -0.8, 0.0, 0.8, 1.6):
        k.bx(x - 0.22, x + 0.22, yf - 2.93, yf - 2.89, zb + 0.98, zb + 1.18, 'glass', ink=False)
    k.bx(-2.92, 2.92, yf - 2.97, yf - 2.93, zb + 0.66, zb + 0.74, 'paperW', ink=False)
    k.text('KESTREL  LB-3', 0.12, 0.0, yf - 2.975, zb + 0.4, 'paperW', font='display', shadow=None)
    # the winch on the front between the davits
    k.bb(-0.5, 0.5, yf - 0.45, yf, zt - 0.9, zt - 0.3, 'redP')
    k.tube((-0.4, yf - 0.25, zt - 0.6), (0.4, yf - 0.25, zt - 0.6), 0.18, 'steelD', seg=10)


def build(pal, ao):
    k = kit(pal).begin(); tread(k); k.finish('F_Tread', ao=False)
    k = kit(pal).begin(); drain(k); k.finish('F_Drain', ao=False)
    k = kit(pal).begin(); kick(k); k.finish('F_Kick', ao=False)
    k = kit(pal).begin(); laydown(k); k.finish('F_Laydown', ao=False)
    k = kit(pal).begin(); header(k); k.finish('Header', ao=ao)


def build_far(pal, ao):
    k = kit(pal).begin(); lq_stair(k); k.finish('LQ_Stair', ao=ao)
    k = kit(pal).begin(); lq_davit(k); k.finish('LQ_Davit', ao=ao)
