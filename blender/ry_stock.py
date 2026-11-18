"""kit-railyard: rolling stock (see ry_base.py). Every vehicle stands on two bogies with the rail heads at RAILTOP,
its length along X, origin at the floor centre; collision covers the body and the bogie ends and leaves the gap
under the middle open (shots pass under a wagon as they would).

Run14: the running gear every 14 m wagon shares (placed with it by the theme's `with`): solebars, headstocks with
hazard chevrons, side buffers and screw couplings, two bogies (cast side frames, spring nests, disc wheels, axle
boxes), the brake cylinder, reservoir and distributor under the middle.
Loco [18, 3] + Loco_Run: the yard's diesel (an end-cab hood unit in yellow and blue: the long hood with its doors and
radiator grilles, roof fans and the exhaust stack, the cab with its windows, horns and number board, the short
nose with its lamps and chevrons, walkways with handrails, steps; its own frame, fuel tank and bogies).
Van_A / Van_B [14, 3]: covered vans (ribbed steel sides, plug doors on their rails, an arched roof, ladders, the
hand-brake wheel; B in grey with one door open on a load of sacks and a faded mural). Flat_A / Flat_B [14, 3]:
container flats (a fish-belly frame, twist-locks; A two 20 ft boxes, B one 40 ft). Tank_A [14, 3]: a tank wagon
(the barrel on its cradles, the dome and walkway, ladders, hazard placards). Hopper_A [14, 3]: an open hopper heaped
with ballast (ribbed sides, discharge chutes)."""
import math
import random

from ry_base import *  # noqa: F401,F403
import ry_base as B
import mx_lib as X

DECK = 1.3     # top of the underframe
L14, BX14 = 14.0, 4.6


def running_gear(m, L, bx, paint='black', deck=DECK):
    """solebars along both sides, the headstocks with buffers and couplings, the two bogies at +/-bx, brake gear"""
    hx = L / 2 - 0.3    # the headstocks: the buffers reach out to 0.01 short of L / 2
    for sy in (-1, 1):
        y = sy * 1.35
        m.prism([(y - 0.02 * sy, deck - 0.36), (y + 0.08 * sy, deck - 0.36), (y + 0.08 * sy, deck - 0.32), (y, deck - 0.32),
                 (y, deck - 0.04), (y + 0.08 * sy, deck - 0.04), (y + 0.08 * sy, deck), (y - 0.02 * sy, deck)], -hx + 0.25, hx - 0.25, [paint], hull='full')
    for sx in (-1, 1):
        x0, x1 = (hx - 0.25, hx) if sx > 0 else (-hx, -hx + 0.25)
        bb(m, x0, x1, -1.42, 1.42, deck - 0.5, deck, paint, ch=0.02)
        for k in range(6):
            yy = -1.3 + k * 0.45
            poly(m, [(sx * hx + sx * 0.003, yy, deck - 0.46), (sx * hx + sx * 0.003, yy + 0.18, deck - 0.46), (sx * hx + sx * 0.003, yy + 0.38, deck - 0.04),
                     (sx * hx + sx * 0.003, yy + 0.2, deck - 0.04)], 'hazY', (sx, 0, 0))
        for sy in (-1, 1):
            B.buffer(m, sx * hx, sy * 0.88, deck - 0.27, side=sx, L=0.29)
        B.coupling(m, sx * hx, deck - 0.27, side=sx)
        B.bogie(m, sx * bx, paint='steelD')
    with at(m, -0.6, 0.35, deck - 0.55, deg=90, ry=90):
        m.cy((0, 0, -0.9), 0.22, 0.22, 1.8, 'black', seg=10, hull='full')
    m.bx(0.6, 1.2, -0.5, -0.1, deck - 0.75, deck - 0.36, 'steelD', hull='none')
    with at(m, 1.6, -0.3, deck - 0.5, ry=90):
        m.cy((0, 0, -0.25), 0.14, 0.14, 0.5, 'steelD', seg=8, hull='none')


def body_cols(L, bx, top):
    """collision: the body from 0.95 m to its top, the bogies to the floor"""
    hx = L / 2
    out = [cb(-hx, -1.45, 0.95, hx, 1.45, top)]
    for sx in (-1, 1):
        out.append(cb(sx * bx - 1.4, -1.35, 0.0, sx * bx + 1.4, 1.35, 0.96))
    return out


def run14(pal, ao):
    m = new(pal)
    running_gear(m, L14, BX14)
    make('Run14', m, ao)


# ---------------------------------------------------------------- the locomotive
def loco(pal, ao):
    """Loco [14, 3] (placed with Run14): a 14 m end-cab hood unit"""
    m = new(pal)
    hx = 6.85
    d0 = 1.55
    bb(m, -hx, hx, -1.42, 1.42, DECK, d0, 'locoB', ch=0.03)
    for sy in (-1, 1):
        poly(m, [(-hx, sy * 1.423, d0 - 0.2), (hx, sy * 1.423, d0 - 0.2), (hx, sy * 1.423, d0 - 0.12), (-hx, sy * 1.423, d0 - 0.12)], 'hazY', (0, sy, 0))
        uq(m, -hx + 0.15, hx - 0.15, min(sy * 1.02, sy * 1.38), max(sy * 1.02, sy * 1.38), d0 + 0.003, 'steelD')
    # the fuel tank between the bogies
    X.soft_hull(m, [(x, sy * 1.15, z) for x in (-2.2, 2.2) for sy in (-1, 1) for z in (0.62, DECK - 0.05)] + [(x, sy * 0.95, 0.5) for x in (-2.0, 2.0) for sy in (-1, 1)], 'tankK', bulge=0.02)
    # long hood (x -6.3 .. 1.6): softened top edges, doors, radiator grilles
    H1 = 4.05
    X.soft_hull(m, [(x, sy * w, z) for x in (-6.3, 1.6) for sy in (-1, 1) for (w, z) in ((0.98, d0), (0.98, H1 - 0.35), (0.8, H1))], 'locoY', bulge=0.015)
    for sy in (-1, 1):
        with at(m, 0.0, 0.0, 0.0, deg=0 if sy < 0 else 180):
            for k in range(5):
                x0 = -5.85 + k * 1.48
                x1 = x0 + 1.3
                if k < 2:
                    flat_y(m, x0, x1, -0.984, d0 + 0.5, H1 - 0.6, 'locoB')
                    B.pgrille(m, x0 + 0.04, x1 - 0.04, d0 + 0.54, H1 - 0.64, -0.987, 'locoBD', pitch=0.11)
                else:
                    B.pframe(m, x0, x1, d0 + 0.25, H1 - 0.5, -0.985, 'black', w=0.014)
                    m.bx(x0 + 0.03, x0 + 0.07, -1.0, -0.984, d0 + 0.5, d0 + 0.7, 'steelD', hull='none')
                    m.bx(x0 + 0.03, x0 + 0.07, -1.0, -0.984, H1 - 1.0, H1 - 0.8, 'steelD', hull='none')
                    X.tube(m, [(x1 - 0.12, -0.986, d0 + 1.0), (x1 - 0.12, -1.03, d0 + 1.05), (x1 - 0.12, -1.03, d0 + 1.3), (x1 - 0.12, -0.986, d0 + 1.35)], 0.012, 'steelD', seg=4, ink=False)
            flat_y(m, -6.3, 1.6, -0.987, d0, d0 + 0.22, 'locoB')
            txt(m, 'YARDLINE', 0.32, -1.6, -0.99, d0 + 1.2, 'locoB', font='display', maxw=2.6)
            txt(m, '6604', 0.22, 0.75, -0.99, H1 - 0.45, 'black', font='display')
            txt(m, 'DIESEL', 0.1, 1.2, -1.17, 0.9, 'hazY', font='display')
    # roof: radiator fans with their guards, a dynamic brake blister, the exhaust stack
    for xf in (-5.6, -4.25):
        X.ccyl(m, xf, 0.0, H1 - 0.03, 0.55, 0.12, 'locoBD', ch=0.03, seg=14)
        for i in range(4):
            a = i / 4 * math.pi
            rod(m, (xf - math.cos(a) * 0.52, -math.sin(a) * 0.52, H1 + 0.1 + i * 0.006), (xf + math.cos(a) * 0.52, math.sin(a) * 0.52, H1 + 0.1 + i * 0.006), 0.012, 'black', seg=4, ink=False)
        m.cy((xf, 0.0, H1 + 0.06), 0.11, 0.11, 0.06, 'steelD', seg=8, hull='none')
    X.soft_hull(m, [(x, sy * 0.6, z) for x in (-2.7, -0.6) for sy in (-1, 1) for z in (H1 - 0.05, H1 + 0.28)], 'locoY', bulge=0.03)
    for k in range(5):
        xx = -2.5 + k * 0.38
        uq(m, xx, xx + 0.2, -0.45, 0.45, H1 + 0.29, 'locoBD')
    X.ccyl(m, 0.8, 0.0, H1 - 0.05, 0.2, 0.55, 'black', ch=0.03, seg=10)
    m.cy((0.8, 0.0, H1 + 0.48), 0.15, 0.15, 0.12, 'rustD', seg=10, hull='none')
    # cab (x 1.6 .. 4.6): full width, windows all round, horns, the number board
    H2 = 4.45
    X.soft_hull(m, [(x, sy * w, z) for x in (1.6, 4.6) for sy in (-1, 1) for (w, z) in ((1.4, d0), (1.4, H2 - 0.35), (1.15, H2))], 'locoY', bulge=0.012)
    for sy in (-1, 1):
        with at(m, 0.0, 0.0, 0.0, deg=0 if sy < 0 else 180):
            flat_y(m, 1.6, 4.6, -1.405, d0, d0 + 0.6, 'locoB')
            xa, xb = (2.75, 3.5) if sy < 0 else (-3.5, -2.75)
            B.pframe(m, xa, xb, d0 + 0.05, d0 + 2.05, -1.409, 'black', w=0.016)
            flat_y(m, xa + 0.12, xb - 0.12, -1.41, d0 + 1.25, d0 + 1.85, 'glassD')
            for (wa, wb) in (((3.65, 4.4) if sy < 0 else (-4.4, -3.65)), ((1.75, 2.6) if sy < 0 else (-2.6, -1.75))):
                flat_y(m, wa, wb, -1.41, d0 + 1.2, d0 + 2.1, 'glassD')
                B.pframe(m, wa - 0.03, wb + 0.03, d0 + 1.17, d0 + 2.13, -1.413, 'black', w=0.035)
            for xg in (xa - 0.06, xb + 0.06):
                B.grab(m, xg, -1.41, d0 + 1.1, w=0.8, c='steel', vertical=True)
    for sx in (-1, 1):
        x = 1.6 if sx < 0 else 4.6
        for sy in (-1, 1):
            ya, yb = (0.12, 1.12) if sy > 0 else (-1.12, -0.12)
            poly(m, [(x + sx * 0.003, ya, d0 + 1.25), (x + sx * 0.003, yb, d0 + 1.25), (x + sx * 0.003, yb, d0 + 2.2), (x + sx * 0.003, ya, d0 + 2.2)], 'glassD', (sx, 0, 0))
            rod(m, (x + sx * 0.012, (ya + yb) / 2, d0 + 1.3), (x + sx * 0.012, (ya + yb) / 2 + 0.25, d0 + 1.95), 0.008, 'black', seg=4, ink=False)
    with at(m, 4.6, 0.0, H2 - 0.3, deg=90):
        m.bx(-0.4, 0.4, -0.05, 0.0, -0.12, 0.12, 'black', hull='none')
        txt(m, '6604', 0.15, 0.0, -0.055, -0.08, 'paper', font='display')
    for (yy, d) in ((-0.3, 1), (0.3, -1)):
        with at(m, 3.1, yy, H2 + 0.1, ry=90 * d):
            m.cy((0, 0, -0.1), 0.05, 0.11, 0.42, 'steel', seg=8, hull='none')
    rod(m, (4.0, 0.6, H2 - 0.02), (4.0, 0.6, H2 + 0.5), 0.012, 'black', ink=False)
    # the short nose (x 4.6 .. 6.3) with its lamps and chevrons
    H3 = 3.0
    X.soft_hull(m, [(x, sy * 0.95, z) for x in (4.6, 6.3) for sy in (-1, 1) for z in (d0, H3 - 0.2)] + [(x, sy * 0.75, H3) for x in (4.6, 6.15) for sy in (-1, 1)], 'locoY', bulge=0.02)
    for k in range(5):
        yy = -0.9 + k * 0.4
        poly(m, [(6.302, yy, d0 + 0.05), (6.302, yy + 0.16, d0 + 0.05), (6.302, yy + 0.36, d0 + 0.75), (6.302, yy + 0.2, d0 + 0.75)], 'black', (1, 0, 0))
    for sy in (-1, 1):
        with at(m, 6.3, sy * 0.55, d0 + 1.0, ry=90):
            m.cy((0, 0, -0.02), 0.12, 0.12, 0.08, 'black', seg=10, hull='none')
            disc(m, 0.0, 0.0, 0.063, 0.085, 'paper', seg=10)
    # handrails, end rails, steps
    for sy in (-1, 1):
        yr = sy * 1.33
        for k in range(8):
            xx = -6.6 + k * 1.15
            rod(m, (xx, yr, d0), (xx, yr, d0 + 1.05), 0.022, 'paper', seg=4, ink=False)
        rod(m, (-6.6, yr, d0 + 1.05), (1.5, yr, d0 + 1.05), 0.025, 'paper', ink=False)
        rod(m, (-6.6, yr, d0 + 0.55), (1.5, yr, d0 + 0.55), 0.018, 'paper', ink=False)
        for x0 in (-6.65, 6.15):
            for k in range(2):
                z = 0.62 + k * 0.4
                m.bx(x0, x0 + 0.5, sy * 1.36 - 0.18, sy * 1.36 + 0.18, z - 0.03, z, 'steelD', hull='none')
            for xx in (x0, x0 + 0.5):
                rod(m, (xx, sy * 1.42, 0.58), (xx, sy * 1.42, DECK), 0.018, 'hazY', ink=False)
    for sx in (-1, 1):
        xr = sx * 6.7
        rod(m, (xr, -1.33, d0 + 1.05), (xr, 1.33, d0 + 1.05), 0.027, 'paper', ink=False)
        for sy in (-1, 1):
            rod(m, (xr, sy * 1.33, d0), (xr, sy * 1.33, d0 + 1.05), 0.022, 'paper', ink=False)
    make('Loco', m, ao, cols=body_cols(L14, BX14, H2))


# ---------------------------------------------------------------- covered vans
def van(pal, ao, name, paint, paint_lo, seed, open_door=False, mural=False):
    m = new(pal)
    rnd = random.Random(seed)
    hx, H = 6.9, 4.05
    bb(m, -hx + 0.25, hx - 0.25, -1.4, 1.4, DECK, DECK + 0.12, paint_lo, ink=False)
    X.cbox(m, -hx + 0.3, hx - 0.3, -1.38, 1.38, DECK + 0.1, H - 0.3, paint, ch=0.02)
    roof = [(-1.45, H - 0.32), (1.45, H - 0.32)] + [(1.45 * math.cos(math.pi * i / 8), H - 0.32 + 0.42 * math.sin(math.pi * i / 8)) for i in range(1, 8)]
    m.prism(roof, -hx + 0.2, hx - 0.2, ['wagG' if paint != 'wagG' else 'steel'], hull='full')
    for k in range(9):
        xx = -hx + 1.4 + k * 1.4
        if xx < hx - 0.6:
            m.prism([(-1.47, H - 0.35)] + [(1.47 * math.cos(math.pi * (6 - i) / 6), H - 0.32 + 0.445 * math.sin(math.pi * (6 - i) / 6)) for i in range(1, 6)] + [(1.47, H - 0.35)],
                    xx - 0.04, xx + 0.04, [paint_lo], hull='none')
    for sy in (-1, 1):
        with at(m, 0.0, 0.0, 0.0, deg=0 if sy < 0 else 180):
            yf = -1.38
            for k in range(11):
                xx = -hx + 0.35 + k * (2 * hx - 0.7) / 10
                if -3.7 < xx < -0.5 or 0.5 < xx < 3.7:
                    continue
                m.prism([(yf + 0.003, DECK + 0.1), (yf - 0.06, DECK + 0.1), (yf - 0.07, DECK + 0.14), (yf - 0.07, H - 0.36), (yf - 0.06, H - 0.32), (yf + 0.003, H - 0.32)],
                        xx - 0.05, xx + 0.05, [paint_lo], hull='none')
            for (d0, d1) in ((-3.6, -0.6), (0.6, 3.6)):
                if open_door and d0 > 0 and sy < 0:
                    flat_y(m, d0 + 0.05, d1 - 0.05, yf - 0.004, DECK + 0.13, H - 0.45, 'grime')
                    for (cx, cz, w) in ((d0 + 0.6, DECK + 0.13, 0.9), (d0 + 1.6, DECK + 0.13, 1.0), (d0 + 1.1, DECK + 0.73, 0.9)):
                        X.soft_hull(m, [(cx + sx * w / 2, yf + dy, cz + dz) for sx in (-1, 1) for dy in (0.05, 0.9) for dz in (0.0, 0.58)], 'woodP', bulge=0.06, ink=False)
                    d0, d1 = d0 - 2.6, d1 - 2.6
                    yf = yf - 0.07
                bb(m, d0, d1, yf - 0.12, yf - 0.07, DECK + 0.2, H - 0.42, paint, ch=0.015)
                for zz in (DECK + 0.9, DECK + 1.7):
                    flat_y(m, d0 + 0.08, d1 - 0.08, yf - 0.123, zz, zz + 0.05, paint_lo)
                for xb in (d0 + 0.2, d1 - 0.2):
                    rod(m, (xb, yf - 0.16, DECK + 0.3), (xb, yf - 0.16, H - 0.5), 0.02, 'steelD', ink=False)
                    m.bx(xb - 0.05, xb + 0.05, yf - 0.2, yf - 0.12, DECK + 1.1, DECK + 1.3, 'hazY', hull='none')
            yf = -1.38
            m.bx(-4.0, 4.0, yf - 0.1, yf - 0.06, DECK + 0.12, DECK + 0.2, 'steelD', hull='none')
            m.bx(-4.0, 4.0, yf - 0.1, yf - 0.06, H - 0.42, H - 0.36, 'steelD', hull='none')
            # the data panel (a painted block of lines), the owner's mark, rust streaks
            m.bx(-hx + 0.45, -hx + 1.45, yf - 0.075, yf - 0.07, DECK + 0.6, DECK + 1.05, 'black', hull='none')
            for j in range(4):
                flat_y(m, -hx + 0.52, -hx + 1.38 - 0.2 * (j % 2), yf - 0.078, DECK + 0.68 + j * 0.09, DECK + 0.71 + j * 0.09, 'paper')
            txt(m, 'TRANSRAIL', 0.24, 5.2, yf - 0.075, DECK + 2.1, 'paper', font='display', maxw=1.3)
            for _ in range(3):
                xx = rnd.uniform(-hx + 0.6, hx - 0.6)
                if not (-3.7 < xx < -0.5 or 0.5 < xx < 3.7):
                    flat_y(m, xx, xx + 0.05, yf - 0.082, DECK + 0.5, H - 0.6 - rnd.uniform(0, 1), 'rust')
            if mural and sy < 0:
                A = X.art('ink', 0.06)
                A.form(UK.star(0.0, 0.0, 1.0, 0.45, n=5), 'contO', lo='signR', hi='hazY')
                A.form(UK.rrect(0.9, -0.55, 3.6, 0.55, 0.25), 'contB', lo='locoB', hi='glass')
                A.word('ZAP', 2.25, 0.0, 0.62, 'paper', font='display')
                X.draw_art(m, A, -5.8, DECK + 1.5, yf - 0.125, 0.42)
            B.ladder_rungs(m, hx - 0.65, yf - 0.06, DECK - 0.4, H - 0.4, w=0.4, c='hazY', every=0.4)
    for sx in (-1, 1):
        with at(m, sx * (hx - 0.3), 0.0, 0.0, deg=90 * sx):
            for k in range(6):
                yy = -1.2 + k * 0.48
                flat_y(m, yy, yy + 0.2, -0.004, DECK + 0.2, H - 0.4, paint_lo)
            if sx > 0:
                B.brake_wheel(m, 0.6, -0.01, DECK + 1.6)
                rod(m, (0.6, -0.08, DECK + 0.2), (0.6, -0.08, DECK + 1.55), 0.015, 'black', ink=False)
    make(name, m, ao, cols=body_cols(L14, BX14, H + 0.1))


# ---------------------------------------------------------------- container flats
def flat_frame(m, hx):
    m.prism([(-0.3, DECK - 0.7), (0.3, DECK - 0.7), (0.3, DECK - 0.05), (-0.3, DECK - 0.05)], -3.0, 3.0, ['black'], hull='full')
    m.prism([(-0.3, DECK - 0.45), (0.3, DECK - 0.45), (0.3, DECK - 0.05), (-0.3, DECK - 0.05)], -hx + 0.3, -3.0, ['black'], hull='full')
    m.prism([(-0.3, DECK - 0.45), (0.3, DECK - 0.45), (0.3, DECK - 0.05), (-0.3, DECK - 0.05)], 3.0, hx - 0.3, ['black'], hull='full')
    for k in range(7):
        xx = -hx + 0.9 + k * (2 * hx - 1.8) / 6
        m.bx(xx - 0.08, xx + 0.08, -1.32, 1.32, DECK - 0.22, DECK - 0.02, 'black', hull='none')
    for x in (-6.1, -0.05, 0.05, 6.1):
        for sy in (-1, 1):
            m.cy((x, sy * 1.12, DECK - 0.02), 0.05, 0.05, 0.1, 'hazY', seg=6, hull='none')


def flat(pal, ao, name, kind):
    m = new(pal)
    hx = 6.9
    flat_frame(m, hx)
    if kind == 'A':
        for (x, c, lo, w, n, s) in ((-3.1, 'contB', 'locoB', 'NORDLINE', 'NDLU 482193', 11), (3.1, 'contO', 'signR', 'OKAPI', 'OKPU 207715', 12)):
            with at(m, x, 0.0, DECK + 0.05, deg=180 if s == 11 else 0):
                B.container(m, 6.06, c, lo, w, n, seed=s, ends=s == 12)
    else:
        with at(m, 0.0, 0.0, DECK + 0.05, deg=180):
            B.container(m, 12.19, 'contG', 'grassD', 'TERRAMAR', 'TMRU 556019', seed=13)
    make(name, m, ao, cols=body_cols(L14, BX14, DECK + 0.05 + B.CONT_H))


# ---------------------------------------------------------------- tank wagon
def tank(pal, ao):
    m = new(pal)
    R = 1.32
    zc = DECK + 0.25 + R
    with at(m, 0.0, 0.0, zc, ry=90):
        X.ccyl(m, 0.0, 0.0, -5.6, R, 11.2, 'tankK', ch=0.06, seg=18)
        for zz in (-3.0, 3.0):
            UH.band(K(m), 0.0, 0.0, zz, R - 0.01, R + 0.025, 0.08, 'black', seg=18)
    for sx in (-1, 1):
        pts = []
        for i in range(9):
            a = i / 9 * 2 * math.pi
            pts += [(sx * 5.6, math.cos(a) * R * 0.98, zc + math.sin(a) * R * 0.98), (sx * 6.0, math.cos(a) * R * 0.55, zc + math.sin(a) * R * 0.55)]
        X.hullp(m, pts + [(sx * 6.15, 0.0, zc)], 'tankK')
        X.hullp(m, [(sx * 4.0 + dx, sy * dy, z) for sy in (-1, 1) for dx in (-0.2, 0.2) for (dy, z) in ((0.2, DECK), (1.1, DECK), (0.9, zc - R * 0.6), (0.3, zc - R * 0.98))], 'black')
    for sy in (-1, 1):
        with at(m, 0.0, 0.0, 0.0, deg=0 if sy < 0 else 180):
            yf = -R - 0.01
            with at(m, -2.8, yf, zc - 0.2):
                m.bx(-0.2, 0.2, -0.015, 0.0, -0.15, 0.15, 'contO', hull='none')
                flat_y(m, -0.19, 0.19, -0.019, -0.004, 0.004, 'ink')
                txt(m, '33', 0.09, 0.0, -0.023, 0.03, 'ink', font='display')
                txt(m, '1203', 0.09, 0.0, -0.023, -0.13, 'ink', font='display')
            with at(m, -0.9, yf, zc - 0.05):
                A = X.art('ink', 0.06)
                A.form([(0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)], 'signR', lo='wagRD')
                A.form([(0.0, -0.35), (0.25, 0.1), (0.1, 0.05), (0.15, 0.55), (-0.2, 0.0), (-0.05, 0.05), (-0.15, -0.4)], 'paper', hi='hazY')
                A.word('3', 0.0, -0.72, 0.28, 'paper', font='display')
                X.draw_art(m, A, 0.0, 0.0, 0.0, 0.22)
            txt(m, 'SOLVENTA', 0.26, 1.2, yf - 0.006, zc + 0.5, 'hazY', font='display')
    # the dome, its valves, the walkway and handrails, ladders down both sides
    X.ccyl(m, 0.0, 0.0, zc + R - 0.1, 0.42, 0.42, 'tankK', ch=0.05, seg=14)
    X.ccyl(m, 0.0, 0.0, zc + R + 0.32, 0.3, 0.06, 'steelD', ch=0.02, seg=12)
    for (vx, vy) in ((0.6, 0.25), (-0.6, -0.25)):
        m.cy((vx, vy, zc + R - 0.1), 0.08, 0.08, 0.3, 'steel', seg=8, hull='none')
        m.cy((vx, vy, zc + R + 0.2), 0.11, 0.11, 0.025, 'signR', seg=8, hull='none')
    m.bx(-1.2, 1.2, -0.45, 0.45, zc + R - 0.02, zc + R + 0.03, 'steelD', hull='full')
    for k in range(6):
        xx = -1.1 + k * 0.4
        uq(m, xx, xx + 0.15, -0.43, 0.43, zc + R + 0.033, 'black')
    for sy in (-1, 1):
        for xx in (-1.15, 0.0, 1.15):
            rod(m, (xx, sy * 0.43, zc + R + 0.03), (xx, sy * 0.43, zc + R + 1.0), 0.02, 'hazY', ink=False)
        rod(m, (-1.15, sy * 0.43, zc + R + 1.0), (1.15, sy * 0.43, zc + R + 1.0), 0.022, 'hazY', ink=False)
        rod(m, (-1.15, sy * 0.43, zc + R + 0.55), (1.15, sy * 0.43, zc + R + 0.55), 0.016, 'hazY', ink=False)
        with at(m, 1.6, 0.0, 0.0, deg=0 if sy < 0 else 180):
            for sx in (-1, 1):
                X.tube(m, [(sx * 0.22, -0.55, DECK), (sx * 0.22, -1.42, zc - 0.2), (sx * 0.22, -0.75, zc + R)], 0.018, 'hazY', seg=4, ink=False)
            for k in range(6):
                t = (k + 0.5) / 6
                p = (-0.55 + (-1.42 + 0.55) * min(1, t * 1.6), DECK + t * (zc + R - DECK)) if t < 0.62 else (-1.42 + (t - 0.62) / 0.38 * 0.67, DECK + t * (zc + R - DECK))
                rod(m, (-0.22, p[0], p[1]), (0.22, p[0], p[1]), 0.013, 'hazY', ink=False)
    make('Tank_A', m, ao, cols=body_cols(L14, BX14, zc + R + 0.4))


# ---------------------------------------------------------------- open hopper
def hopper(pal, ao):
    m = new(pal)
    rnd = random.Random(21)
    hx, H = 6.9, 3.6
    for sy in (-1, 1):
        with at(m, 0.0, 0.0, 0.0, deg=0 if sy < 0 else 180):
            bb(m, -hx + 0.2, hx - 0.2, -1.42, -1.33, DECK + 0.6, H, 'rust', ch=0.015)
            bb(m, -hx + 0.15, hx - 0.15, -1.47, -1.36, H - 0.12, H + 0.02, 'rustD', ch=0.012)
            for k in range(11):
                xx = -hx + 0.35 + k * (2 * hx - 0.7) / 10
                m.prism([(-1.42, DECK + 0.6), (-1.5, DECK + 0.62), (-1.5, H - 0.12), (-1.42, H - 0.12)], xx - 0.06, xx + 0.06, ['rustD'], hull='none')
            m.bx(-hx + 0.5, -hx + 1.5, -1.425, -1.421, DECK + 2.0, DECK + 2.4, 'black', hull='none')
            for j in range(3):
                flat_y(m, -hx + 0.56, -hx + 1.3 + 0.1 * (j % 2), -1.427, DECK + 2.06 + j * 0.11, DECK + 2.1 + j * 0.11, 'paper')
            txt(m, 'AGGREGATES', 0.22, 1.8, -1.43, DECK + 1.3, 'paper', font='display')
            for _ in range(3):
                xx = rnd.uniform(-hx + 0.6, hx - 0.6)
                flat_y(m, xx, xx + 0.06, -1.432, DECK + 0.7, H - 0.3, 'rustD')
    for sx in (-1, 1):
        X.hullp(m, [(sx * (hx - 0.2), sy * 1.4, z) for sy in (-1, 1) for z in (DECK + 0.6, H)] + [(sx * (hx - 1.4), sy * 1.3, DECK + 0.6) for sy in (-1, 1)], 'rust')
    for xc in (-3.2, 0.0, 3.2):
        X.hullp(m, [(xc + dx, sy * w, z) for sy in (-1, 1) for (dx, w, z) in ((-1.3, 1.3, DECK + 0.62), (1.3, 1.3, DECK + 0.62), (-0.35, 0.45, DECK - 0.35), (0.35, 0.45, DECK - 0.35))], 'rust')
        m.bx(xc - 0.4, xc + 0.4, -0.5, 0.5, DECK - 0.45, DECK - 0.33, 'rustD', hull='none')
    X.soft_hull(m, [(x, sy * 1.3, H - 0.25) for x in (-hx + 0.4, hx - 0.4) for sy in (-1, 1)] + [(x, sy * 0.6, H + 0.45) for x in (-4.5, 4.5) for sy in (-1, 1)] +
                [(-1.5, 0.1, H + 0.65), (1.6, -0.2, H + 0.6)], 'ballast', bulge=0.05)
    for _ in range(10):
        x, y = rnd.uniform(-5.0, 5.0), rnd.uniform(-0.9, 0.9)
        B.blob(m, rnd, x, y, H + 0.3 + 0.25 * (1 - abs(y)) * (1 - abs(x) / 6.0), 0.09, 0.07, 0.07, rnd.choice(('ballastL', 'ballastD', 'gravel')))
    make('Hopper_A', m, ao, cols=body_cols(L14, BX14, H + 0.4))


def build_stock(pal, ao):
    run14(pal, ao)
    loco(pal, ao)
    van(pal, ao, 'Van_A', 'wagR', 'wagRD', 41)
    van(pal, ao, 'Van_B', 'wagG', 'steelD', 42, open_door=True, mural=True)
    flat(pal, ao, 'Flat_A', 'A')
    flat(pal, ao, 'Flat_B', 'B')
    tank(pal, ao)
