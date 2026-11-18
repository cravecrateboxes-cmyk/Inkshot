"""kit-arctic zone 1 props: the trench (snowcat, fuel tank, drums, crates, a cargo sledge, antenna masts and a weather
mast poking out of drifts, a buried hut's roof, the buried module with its walkable roof, a generator skid, snow banks,
route flags, the collapsed radar dome) and the station's upper modules (mess tables, chairs, the galley, pantry, bunks,
lockers, desks, the dead terminal, the radio rack, the map table, boot-room benches and parka racks, ice breaking in,
the shaft winch, supply boxes, filing cabinets). See arc_base.py for conventions."""
import math

from arc_base import *  # noqa: F401,F403
import arc_base as B
import arc_detail as AD
import upgrade_shapes_c as UC
import upgrade_shapes_h as U

RIM = {'orange': 'orangeD', 'blueP': 'panelK', 'redE': 'fabricR', 'yel': 'orangeD', 'steelL': 'steel', 'green': 'steelK'}


def drum(m, x, y, z=0.0, c='blueP', lying=False, deg=0.0, r=0.23, h=0.82, snow=True):
    """a steel drum: rolled chimes, rolling hoops, a recessed lid with bungs, a cushion of snow on the lid"""
    k = U.kk(m)
    if lying:
        U.drum_lying(k, x, y, z, r, h, deg, c, RIM.get(c, 'steelD'))
        return
    U.drum(k, x, y, z, r, h, c, RIM.get(c, 'steelD'), lid=c, hoop_dz=((int(round(x * 10)) + int(round(y * 10))) % 3) * 0.008, seg=8, bungs=False)
    if snow:
        rnd = RND(int(x * 100) * 7 + int(y * 100))
        k.hullp([(x + math.cos(a) * r * rnd.uniform(0.62, 0.8), y + math.sin(a) * r * rnd.uniform(0.62, 0.8), z + h - 0.006) for a in (0.2, 1.4, 2.5, 3.6, 4.7, 5.6)] +
                [(x + rnd.uniform(-0.05, 0.05), y + rnd.uniform(-0.05, 0.05), z + h + 0.05), (x + r * 0.3, y - r * 0.2, z + h + 0.035)], 'snowW', ink=False)


def wheel_disc(m, x, y, z, r, c='steelD', s=1):
    m.cy((x, y, z), r, r, 0.004, c, seg=8, rot=(0, s * 90, 0), hull='none')


def build_trench(pal, ao):
    # ---- snowcat [4, 6]: tracked carrier, orange cab, plough blade (front -Y), cargo deck behind
    m = new(pal)
    k = U.kk(m)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 1.15, sx * 1.9))
        m.prism([(-2.4, 0.3), (-2.05, 0.0), (2.05, 0.0), (2.4, 0.3), (2.2, 0.9), (-2.2, 0.9)], x0, x1, ['black'])
        xo = sx * 1.9
        for i in range(5):   # road wheels: a rubber tyre proud of the track side, a dished steel hub, a nut circle
            y = -1.8 + i * 0.9
            k.cyl(xo - sx * 0.003, y, 0.45, 0.29, 0.29, 0.045, 'steelK', seg=10, rot=(0, sx * 90, 0), ink=False)
            k.cyl(xo + sx * 0.042, y, 0.45, 0.2, 0.15, 0.03, 'steelD', seg=8, rot=(0, sx * 90, 0), ink=False)
            k.cyl(xo + sx * 0.072, y, 0.45, 0.06, 0.05, 0.03, 'steelL', seg=6, rot=(0, sx * 90, 0), ink=False)
        for i in range(10):  # grousers across the top run of the track
            y = -2.0 + i * 0.44
            k.bx(min(x0, x1) + 0.02, max(x0, x1) - 0.02, y - 0.04, y + 0.04, 0.9, 0.935, 'steelK', ink=False)
        k.bx(min(x0, x1) - 0.02, max(x0, x1) + 0.02, -1.95, 1.95, 1.0, 1.05, 'orangeD')   # mudguard over the track
        lump(m, RND(300 + sx), sx * 1.6, 0.4, 0.5, 1.6, 0.55, 0.0, 'snowL', n=6, top=2)
    U.cbox(k, -1.15, 1.15, -2.3, 2.1, 0.55, 1.45, 'orangeD', ch=0.05)
    U.cbox(k, -1.05, 1.05, -1.7, 0.5, 1.45, 2.75, 'orange', ch=0.06)
    fq(m, -0.95, 0.95, -1.703, 1.75, 2.6, 'glassD')
    for (a, b) in ((-0.97, -0.92), (-0.03, 0.03), (0.92, 0.97)):   # window frame: mullions and rails, proud of the glass
        k.bx(a, b, -1.712, -1.69, 1.735, 2.615, 'steelK', ink=False)
    for (a, b) in ((1.73, 1.77), (2.58, 2.62)):
        k.bx(-0.975, 0.975, -1.716, -1.694, a, b, 'steelK', ink=False)
    for sx in (-1, 1):
        x = sx * 1.053
        poly(m, [(x, -1.6, 1.75), (x, -0.1, 1.75), (x, -0.1, 2.6), (x, -1.6, 2.6)], 'glassD', (sx, 0, 0))
        xa, xb = sorted((sx * 1.045, sx * 1.062))
        for (ya, yb) in ((-1.62, -1.58), (-0.88, -0.84), (-0.12, -0.08)):
            k.bx(xa, xb, ya, yb, 1.735, 2.615, 'steelK', ink=False)
        for (za, zb) in ((1.73, 1.77), (2.58, 2.62)):
            k.bx(min(sx * 1.049, sx * 1.066), max(sx * 1.049, sx * 1.066), -1.625, -0.075, za, zb, 'steelK', ink=False)
        k.bx(xa, xb, 0.12, 0.18, 1.6, 2.1, 'steelK', ink=False)                                 # door handle
        k.cyl(sx * 1.0, -1.64, 2.25, 0.025, 0.025, 0.255, 'steelK', seg=6, rot=(0, sx * 90, 0), ink=False)   # mirror arm
        k.bx(min(sx * 1.24, sx * 1.27), max(sx * 1.24, sx * 1.27), -1.72, -1.56, 2.1, 2.42, 'black')
    frost_spots(m, RND(301), -0.9, 0.9, 1.8, 2.55, -1.7065, 5)
    U.cbox(k, -0.9, 0.9, -0.6, 0.3, 2.75, 2.88, 'steelK', ch=0.03)
    for sx in (-1, 1):   # the roof rack's side rails and the beacons
        k.beam((sx * 0.95, -1.5, 2.8), (sx * 0.95, 0.35, 2.8), 0.04, 'steelK', ink=False)
        for y in (-1.45, 0.3):
            k.bx(sx * 0.95 - 0.013, sx * 0.95 + 0.013, y - 0.013, y + 0.013, 2.745, 2.8, 'steelK', ink=False)
        m.cy((sx * 0.6, -0.62, 2.81), 0.08, 0.08, 0.05, 'yel', seg=6, rot=(90, 0, 0))
    lump(m, RND(302), 0.1, -0.5, 0.9, 0.9, 0.3, 2.88, 'snowW', n=7, top=3)
    for sx in (-1, 1):   # headlamps in their buckets, with a guard bar
        k.cyl(sx * 0.75, -2.3, 1.2, 0.14, 0.13, 0.1, 'steelK', seg=10, rot=(90, 0, 0))
        m.cy((sx * 0.75, -2.4, 1.2), 0.11, 0.11, 0.006, 'lampC', seg=10, rot=(90, 0, 0), hull='none')
        k.bx(sx * 0.75 - 0.13, sx * 0.75 + 0.13, -2.43, -2.41, 1.19, 1.21, 'steelK', ink=False)
    m.prism([(-2.95, 0.05), (-2.6, 0.05), (-2.55, 1.1), (-2.8, 1.15)], -2.0, 2.0, ['steelL'])
    for x in (-1.6, -0.8, 0.0, 0.8, 1.6):   # plough blade ribs and its cutting edge
        k.bx(x - 0.03, x + 0.03, -2.596, -2.5, 0.12, 1.05, 'steel', ink=False)
    k.bx(-1.98, 1.98, -2.97, -2.6, 0.04, 0.1, 'steelK', ink=False)
    for sx in (-1, 1):   # the blade's push arms
        k.beam((sx * 0.7, -2.6, 0.55), (sx * 0.7, -2.3, 0.9), 0.08, 'steelK', ink=False)
    m.bx(-0.9, 0.9, -2.6, -2.3, 0.5, 0.65, 'steelK')
    for sx in (-1, 1):   # the cargo bed's side rails: posts and two rails, not solid boards
        for y in (0.6, 1.35, 2.05):
            k.bx(sx * 1.1 - 0.035, sx * 1.1 + 0.035, y - 0.035, y + 0.035, 1.45, 1.88, 'steelD')
        for z in (1.6, 1.82):
            k.bx(sx * 1.1 - 0.025, sx * 1.1 + 0.025, 0.56, 2.09, z - 0.025, z + 0.025, 'steelD', ink=False)
    for x in (-0.7, 0.0, 0.7):
        k.bx(x - 0.035, x + 0.035, 2.015, 2.085, 1.45, 1.88, 'steelD')
    for z in (1.6, 1.82):
        k.bx(-1.075, 1.075, 2.025, 2.075, z - 0.025, z + 0.025, 'steelD', ink=False)
    U.carton(k, -0.75, 0.3, 0.8, 1.8, 1.45, 2.3, 'cardb', 'paperY', label='paper')
    drum(m, 0.7, 1.55, 1.45, 'blueP')
    text_side(m, 'KOLVANE 3', 0.16, 1.153, 0.0, 1.0, 'paper', 'x+', maxw=1.6)
    text_side(m, 'KOLVANE 3', 0.16, -1.153, 0.0, 1.0, 'paper', 'x-', maxw=1.6)
    make('Snowcat', m, ao, cols=[cb(-1.9, -2.4, 0, -1.15, 2.4, 0.9), cb(1.15, -2.4, 0, 1.9, 2.4, 0.9), cb(-1.15, -2.3, 0, 1.15, 2.4, 1.85),
                                 cb(-1.05, -1.7, 1.85, 1.05, 0.5, 2.75), cb(-2.0, -2.95, 0, 2.0, -2.55, 1.1)])
    # ---- fuel tank on a sledge [3, 6]
    m = new(pal)
    for sx in (-1, 1):
        m.bx(sx * 0.95 - 0.1, sx * 0.95 + 0.1, -2.8, 2.8, 0.0, 0.18, 'steelK')
        m.prism([(-2.95, 0.05), (-2.8, 0.0), (-2.75, 0.18), (-2.95, 0.3)], sx * 0.95 - 0.09, sx * 0.95 + 0.09, ['steelK'])
    for y in (-1.8, 0.0, 1.8):
        m.bx(-1.1, 1.1, y - 0.12, y + 0.12, 0.18, 0.55, 'steelD')
    m.cy((0, -2.5, 1.25), 1.0, 1.0, 5.0, 'steelL', seg=12, rot=(-90, 0, 0))
    for y in (-1.5, 1.5):
        m.cy((0, y - 0.05, 1.25), 1.005, 1.005, 0.1, 'orange', seg=12, rot=(-90, 0, 0), hull='none', caps=False)
    text_side(m, 'POLAR DIESEL', 0.28, 1.0, 0.0, 1.05, 'black', 'x+', maxw=2.6)
    text_side(m, 'POLAR DIESEL', 0.28, -1.0, 0.0, 1.05, 'black', 'x-', maxw=2.6)
    m.cy((0, -0.6, 2.25), 0.18, 0.18, 0.2, 'steelD', seg=8)
    lump(m, RND(310), 0.0, 0.6, 0.7, 1.6, 0.25, 2.18, 'snowW', n=7, top=2)
    m.cy((0, -2.55, 1.25), 0.25, 0.25, 0.06, 'black', seg=8, rot=(90, 0, 0), hull='none')
    AD.fuel_tank(m)
    make('FuelTank', m, ao, cols=[cb(-1.0, -2.6, 0, 1.0, 2.6, 2.25)])
    # ---- drums, crates
    m = new(pal); drum(m, -0.24, -0.2, c='blueP'); drum(m, 0.24, -0.2, c='orange'); drum(m, 0.0, 0.23, c='redE')
    make('Drums_A', m, ao, cols=[cb(-0.47, -0.43, 0, 0.47, 0.46, 0.87)])
    m = new(pal); drum(m, -0.24, 0.25, c='orange'); drum(m, 0.24, 0.25, c='blueP'); drum(m, 0.0, -0.25, c='blueP', lying=True)
    make('Drums_B', m, ao, cols=[cb(-0.47, -0.48, 0, 0.47, 0.48, 0.87)])
    for v, c in (('Crate_A', 'wood'), ('Crate_B', 'steelL')):
        m = new(pal)
        k = U.kk(m)
        if v == 'Crate_A':   # a nailed plank crate: battens round the top and the foot, a brace, plank seams
            U.lean_crate(k, 0.44, 0.44, 0.9, 'wood', 'woodD')
            text_front(m, 'K-7', 0.18, -0.447, 0.0, 0.36, 'black')
            ztop = 0.897
        else:                # a ribbed steel transport case with latches and end handles, a hazard band on the lid
            U.steel_case(k, -0.42, 0.42, -0.42, 0.42, 0.0, 0.9, 'steelL', 'steel', 'steelD')
            k.bx(-0.18, 0.18, -0.429, -0.41, 0.74, 0.8, 'orange', ink=False)
            ztop = 0.897
        rnd = RND(305 + len(v))
        k.hullp([(-0.36 + rnd.uniform(-0.02, 0.02), -0.32, ztop), (0.3, -0.34, ztop), (0.34, 0.36, ztop), (-0.38, 0.38, ztop),
                 (-0.1, 0.05, ztop + 0.07), (0.15, -0.1, ztop + 0.05), (-0.25, 0.25, ztop + 0.045)], 'snowW', ink=False)
        make(v, m, ao, cols=[cb(-0.44, -0.44, 0, 0.44, 0.44, 0.9)])
    m = new(pal)
    U.carton(U.kk(m), -0.36, 0.36, -0.3, 0.3, 0.0, 0.5, 'cardb', 'paperY', label='paper')
    U.kk(m).hullp([(-0.3, -0.25, 0.506), (0.2, -0.24, 0.506), (0.18, 0.2, 0.506), (-0.28, 0.22, 0.506), (-0.05, 0.0, 0.55)], 'snowW', ink=False)
    make('Crate_Lid', m, ao, cols=[cb(-0.36, -0.3, 0, 0.36, 0.3, 0.5)])
    # ---- cargo sledge [2, 4]
    m = new(pal)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 0.7, sx * 0.82))
        m.prism([(-1.9, 0.3), (-1.75, 0.02), (1.9, 0.02), (1.9, 0.1), (-1.6, 0.12)], x0, x1, ['woodD'])
        for y in (-1.2, 0.0, 1.2):
            m.bx(x0 + 0.01, x1 - 0.01, y - 0.04, y + 0.04, 0.1, 0.4, 'woodD', hull='none')
    k = U.kk(m)
    for sx in (-1, 1):   # two bearers on the stanchions, the deck boards across them with gaps
        m.bx(sx * 0.76 - 0.056, sx * 0.76 + 0.056, -1.6, 1.8, 0.38, 0.43, 'woodD')
    for i in range(7):
        y = -1.55 + i * 0.5
        k.bx(-0.85, 0.85, y, y + 0.44, 0.43, 0.47, 'wood' if i % 3 else 'woodD', ink=False)
    # the load: a steel case and a timber crate, a tarp tied over the rest; each lashed with a yellow strap
    U.steel_case(k, -0.55, 0.55, -1.42, -0.58, 0.47, 1.1, 'steelL', 'steel', 'steelD')
    k.push(0.0, -0.05, 0.0, 0.47)
    UC.timber_crate(k, 0.5, 0.4, 0.53, 'wood', 'woodD', 'steelD', brace=False)
    k.pop()
    k.hullp([(-0.62, 0.4, 0.47), (0.62, 0.4, 0.47), (0.62, 1.5, 0.47), (-0.62, 1.5, 0.47),          # the tarp: draped over
             (-0.6, 0.42, 0.88), (0.6, 0.42, 0.88), (-0.6, 1.48, 0.82), (0.6, 1.48, 0.82),               # the load, sagging
             (-0.45, 0.5, 0.98), (0.45, 0.5, 0.98), (-0.45, 1.4, 0.92), (0.45, 1.4, 0.92), (0.0, 0.95, 0.99)], 'orangeD')
    for (x, y) in ((-0.63, 0.45), (0.63, 0.45), (-0.63, 1.45), (0.63, 1.45)):   # its tied corners
        k.bx(x - 0.02, x + 0.02, y - 0.02, y + 0.02, 0.44, 0.6, 'yel', ink=False)
    for (y, zt) in ((-1.0, 1.1), (-0.05, 1.0), (0.95, 0.94)):   # straps over the top, down the sides, a buckle
        k.bx(-0.64, 0.64, y - 0.025, y + 0.025, zt - 0.004, zt + 0.02, 'yel', ink=False)
        for sx in (-1, 1):
            k.bx(min(sx * 0.625, sx * 0.645), max(sx * 0.625, sx * 0.645), y - 0.02, y + 0.02, 0.4, zt + 0.014, 'yel', ink=False)
        k.bx(0.645, 0.667, y - 0.04, y + 0.04, 0.7, 0.78, 'steelK', ink=False)
    lump(m, RND(320), 0.0, 0.95, 0.5, 0.45, 0.12, 0.9, 'snowW', n=7, top=2)
    m.bm_((0.0, -1.9, 0.25), (0.0, -2.2, 0.35), 0.05, 'steelD')
    make('Sled', m, ao, cols=[cb(-0.82, -1.9, 0, 0.82, 1.9, 1.2)])
    # ---- antenna masts in their drifts [2, 2]: a square lattice tower in red / white sections, a dish; B: snapped
    for v, top, lean in (('Mast_A', 7.6, 0.0), ('Mast_B', 4.4, 14.0)):
        m = new(pal)
        rnd = RND(330 + int(top))
        U.drift(U.kk(m), rnd, 0.0, 0.0, 0.95, 0.9, 0.9, ('snowW', 'snowL', 'snowS'), wind=0.7, lobes=2)
        old = m.parent
        m.parent = old @ Matrix.Rotation(math.radians(lean), 4, 'X')
        w = 0.28
        n = int(top / 1.2)
        for k in range(n):
            z0, z1 = 0.3 + k * (top - 0.3) / n, 0.3 + (k + 1) * (top - 0.3) / n
            c = 'orange' if k % 2 else 'panelW'
            for sx in (-1, 1):
                for sy in (-1, 1):
                    m.bx(sx * w - 0.045, sx * w + 0.045, sy * w - 0.045, sy * w + 0.045, z0, z1 - 0.004, c, cull='bt' if k else 't')
            m.bx(-w, w, -w - 0.02, -w + 0.02, z1 - 0.06, z1 - 0.02, 'steelK', hull='none')
            for (a0, a1) in (((-w, -w - 0.06), (w, -w - 0.06)),):
                m.bm_((a0[0], a0[1], z0 + 0.05), (a1[0], a1[1], z1 - 0.08), 0.02, 'steelK', hull='none')
            m.bm_((-w - 0.06, -w, z0 + 0.05), (-w - 0.06, w, z1 - 0.08), 0.02, 'steelK', hull='none')
        if lean:   # the snapped top: torn leg ends, a dish lying in the snow
            for sx in (-1, 1):
                m.bxr(sx * w, w, top + 0.15, 0.09, 0.09, 0.35, 'orange', rot=(25, sx * 15, 0))
        else:
            m.cy((0.0, -0.32, top - 1.4), 0.6, 0.18, 0.28, 'panelW', seg=10, rot=(70, 0, 0))
            m.cy((0, 0, top), 0.04, 0.04, 1.6, 'steelK', seg=5)
            m.cy((0, 0, top + 1.6), 0.08, 0.08, 0.08, 'redE', seg=6)
            hullp(m, [(-w, -w - 0.05, top * 0.62), (w, -w - 0.05, top * 0.62), (0.0, -w - 0.12, top * 0.66)], 'frost', hull='none')
        pass   # AD.mast_a (guy wires) left out: col_fit fits Mast_* collision to the mesh, and the wires changed it
        m.parent = old
        if lean:
            m.cy((0.55, -0.6, 0.25), 0.45, 0.12, 0.2, 'panelW', seg=10, rot=(20, -60, 0))
        make(v, m, ao, cols=[cb(-0.85, -0.8, 0, 0.85, 0.8, 0.8), cb(-0.4, -0.4, 0.8, 0.4, 0.4, 2.5)])
    # ---- weather mast (1 cell): anemometer, vane, a small solar panel, its drift
    m = new(pal)
    lump(m, RND(340), 0.0, 0.0, 0.42, 0.42, 0.45, 0.0, 'snowS', n=6, top=2)
    m.cy((0, 0, 0), 0.05, 0.04, 4.0, 'steelL', seg=6)
    m.bx(-0.6, 0.6, -0.03, 0.03, 3.6, 3.66, 'steelD')
    for k in range(3):
        a = k * 2.094
        m.bm_((0.55, 0, 3.75), (0.55 + math.cos(a) * 0.2, math.sin(a) * 0.2, 3.75), 0.012, 'steelK', hull='none')
        m.cy((0.55 + math.cos(a) * 0.22, math.sin(a) * 0.22, 3.7), 0.05, 0.05, 0.08, 'steelK', seg=6)
    m.bxr(-0.55, 0.0, 3.78, 0.4, 0.02, 0.12, 'orange', rot=(0, 0, 20))
    m.bxr(0.0, -0.18, 2.4, 0.5, 0.03, 0.36, 'scr', rot=(-35, 0, 0))
    m.bx(-0.12, 0.12, -0.1, 0.05, 1.3, 1.65, 'panelW')
    make('WeatherMast', m, ao, cols=[cb(-0.35, -0.35, 0, 0.35, 0.35, 0.45), cb(-0.1, -0.1, 0.45, 0.1, 0.1, 2.0)])
    # ---- route flag (1 cell)
    m = new(pal)
    k = U.kk(m)
    m.cy((0, 0, 0), 0.025, 0.02, 2.0, 'black', seg=6)
    k.cyl(0, 0, 2.0, 0.03, 0.012, 0.06, 'steelD', seg=6, ink=False)                       # finial
    for z in (1.58, 1.93):                                                                 # the clips holding the cloth
        U.band(k, 0, 0, z - 0.012, 0.018, 0.034, 0.024, 'steelK', seg=6)
    U.cloth_flag(k, 0.028, 0.0, 1.56, 1.95, 0.5, 'orange', 'orangeD', deg=12.0, waves=2)
    k.cyl(0, 0, 0.35, 0.034, 0.034, 0.05, 'orange', seg=6, ink=False)                    # a reflector band
    for i in range(3):                                                                     # snow kicked up round the foot
        a = i * 2.1 + 0.4
        k.hullp([(math.cos(a) * 0.05, math.sin(a) * 0.05, -0.01 - 0.003 * i), (math.cos(a) * 0.24, math.sin(a) * 0.2, -0.01 - 0.003 * i),
                 (math.cos(a + 0.9) * 0.2, math.sin(a + 0.9) * 0.17, -0.01 - 0.003 * i), (math.cos(a + 0.45) * 0.08, math.sin(a + 0.45) * 0.07, 0.13 - 0.03 * i)],
                'snowW' if i else 'snowL', ink=False)
    make('Flag', m, ao, cols=[cb(-0.06, -0.06, 0, 0.06, 0.06, 2.0)])
    # ---- snow banks [2, 2]
    for v in ('Snowbank_A', 'Snowbank_B'):   # wind-blown drifts: a sloped windward side, a cornice over the lee, lobes, clods
        m = new(pal)
        k = U.kk(m)
        rnd = RND(350 + len(v) + (v[-1] == 'B') * 7)
        U.drift(k, rnd, -0.08, 0.0, 0.9, 0.82, 1.3 if v[-1] == 'A' else 1.0, ('snowW', 'snowL', 'snowS'), wind=0.5 if v[-1] == 'A' else 2.4)
        U.drift(k, rnd, 0.32, 0.28, 0.5, 0.48, 1.5 if v[-1] == 'A' else 1.2, ('snowW', 'snowL', 'snowS'), wind=0.9, lobes=2, sink=0.003)
        make(v, m, ao, cols=[cb(-0.85, -0.75, 0, 0.85, 0.8, 1.1)])
    # ---- buried hut [6, 4]: a gable roof out of the drift, its chimney, a window under the eave
    m = new(pal)
    rnd = RND(360)
    for s in (-1, 1):
        y0, y1 = sorted((0.0, s * 1.9))
        poly(m, [(-2.7, 0.0, 2.6), (2.7, 0.0, 2.6), (2.7, s * 1.9, 1.3), (-2.7, s * 1.9, 1.3)], 'steelD', (0, s, 1))
        poly(m, [(-2.7, s * 1.9, 1.3), (2.7, s * 1.9, 1.3), (2.7, s * 1.9, 1.16), (-2.7, s * 1.9, 1.16)], 'steelK', (0, s, 0))
        for k in range(10):
            x = -2.55 + k * 0.567
            poly(m, [(x, s * 0.05, 2.58 + 0.008), (x + 0.06, s * 0.05, 2.58 + 0.008), (x + 0.06, s * 1.85, 1.33 + 0.008), (x, s * 1.85, 1.33 + 0.008)], 'steel', (0, s, 1))
        poly(m, [(-2.6, s * 0.1, 2.56 + 0.02), (1.8, s * 0.1, 2.56 + 0.02), (2.2, s * 1.4, 1.75 + 0.02), (-2.3, s * 1.6, 1.62 + 0.02)], 'snowW', (0, s, 1))
    for sx in (-1, 1):
        x = sx * 2.7
        poly(m, [(x, -1.9, 1.3), (x, 1.9, 1.3), (x, 0.0, 2.6)], 'wood', (sx, 0, 0))
        poly(m, [(x + sx * 0.003, -1.9, 1.16), (x + sx * 0.003, 1.9, 1.16), (x + sx * 0.003, 1.9, 1.3), (x + sx * 0.003, -1.9, 1.3)], 'woodD', (sx, 0, 0))
    poly(m, [(2.703, -0.4, 1.4), (2.703, 0.4, 1.4), (2.703, 0.4, 1.9), (2.703, -0.4, 1.9)], 'glassD', (1, 0, 0))
    m.bx(-2.7, 2.7, -1.9, 1.9, 0.0, 1.16, 'woodD', cull='tb')
    for (x, y, rx, ry, h) in ((-1.5, -2.0, 1.6, 0.9, 1.5), (1.4, -2.0, 1.5, 0.8, 1.4), (-1.4, 2.0, 1.7, 0.9, 1.6), (1.5, 2.0, 1.4, 0.85, 1.35),
                              (-2.85, 0.0, 0.7, 1.9, 1.1), (2.85, -1.2, 0.6, 0.9, 1.0)):
        lump(m, rnd, x, y, rx, ry, h, 0.0, 'snowS', n=7, top=3)
    m.cy((1.2, 0.6, 1.9), 0.12, 0.12, 1.3, 'black', seg=8)
    m.cy((1.2, 0.6, 3.2), 0.2, 0.2, 0.08, 'steelK', seg=8)
    icicles(m, rnd, -2.6, 2.6, -1.92, 1.16, 7, 0.45)
    AD.hut(m)
    make('BuriedHut', m, ao, cols=[cb(-2.8, -1.95, 0, 2.8, 1.95, 1.4), cb(-2.7, -1.0, 1.4, 2.7, 1.0, 2.3)])
    # ---- buried module [8, 3]: an old container lab buried to its roof; the roof (2.2 m) is walkable
    m = new(pal)
    rnd = RND(370)
    m.bx(-3.7, 3.7, -1.25, 1.25, 0.0, ROOF - 0.15, 'panelW', cull='b')
    for k in range(13):
        x = -3.5 + k * 0.58
        fq(m, x, x + 0.06, -1.253, 0.0, ROOF - 0.18, 'panelG'); bq(m, x, x + 0.06, 1.253, 0.0, ROOF - 0.18, 'panelG')
    fq(m, -3.7, 3.7, -1.256, 1.3, 1.4, 'orange')
    for x in (-2.0, 0.8):
        fq(m, x - 0.4, x + 0.4, -1.256, 0.6, 1.2, 'glassD')
    text_front(m, 'LAB 2 - 1987', 0.18, -1.259, 2.2, 1.6, 'panelK', maxw=2.0)
    m.bx(-3.75, 3.75, -1.3, 1.3, ROOF - 0.15, ROOF, 'panelG')
    for (x, y, r) in ((-2.4, 0.2, 0.9), (1.2, -0.3, 1.1), (3.0, 0.5, 0.6)):
        disc(m, x, y, ROOF + 0.004, r, 'snowW', seg=8, sy=0.8)
    m.bx(-1.0, -0.4, 0.3, 0.9, ROOF, ROOF + 0.55, 'steelL')
    fq(m, -0.95, -0.45, 0.297, ROOF + 0.1, ROOF + 0.45, 'steelD')
    m.cy((2.4, 0.8, ROOF), 0.04, 0.04, 2.0, 'steelK', seg=5)
    for (x, y, rx, ry, h) in ((-2.5, -1.35, 1.3, 0.25, 1.3), (0.4, -1.35, 1.6, 0.22, 1.0), (2.6, 1.35, 1.2, 0.25, 1.5), (-1.2, 1.35, 1.6, 0.25, 1.2)):
        lump(m, rnd, x, y, rx, ry, h, 0.0, 'snowL', n=7, top=2)
    AD.buried_module(m, ROOF)
    make('BuriedModule', m, ao, cols=[cb(-3.75, -1.3, 0, 3.75, 1.3, ROOF, True)])
    # ---- generator skid [3, 2]
    m = new(pal)
    m.bx(-1.4, 1.4, -0.8, 0.8, 0.0, 0.2, 'steelK')
    m.bx(-1.3, 1.3, -0.7, 0.7, 0.2, 1.6, 'steelL')
    for k in range(6):
        fq(m, -1.1 + k * 0.38, -0.85 + k * 0.38, -0.703, 0.6, 1.3, 'steelD')
    fq(m, -1.3, 1.3, -0.703, 0.3, 0.42, 'orange'); bq(m, -1.3, 1.3, 0.703, 0.3, 0.42, 'orange')
    m.cy((0.9, 0.3, 1.6), 0.09, 0.09, 0.8, 'steelK', seg=8)
    m.cy((0.9, 0.3, 2.4), 0.12, 0.12, 0.05, 'black', seg=8, hull='none')
    text_front(m, 'GEN 1', 0.16, -0.706, -0.4, 1.38, 'black')
    lump(m, RND(380), -0.2, 0.0, 1.1, 0.6, 0.22, 1.6, 'snowW', n=7, top=2)
    AD.genset_s(m)
    make('Genset_S', m, ao, cols=[cb(-1.4, -0.8, 0, 1.4, 0.8, 1.6)])


def fallen_panel(m, cx, cy, cz, sx, sy, rot):
    """a fallen radome panel: the skin on its strut frame (four edge struts, a cross strut), bolt plates at the corners"""
    from mathutils import Euler
    k = U.kk(m)
    k.pushm(Matrix.Translation((cx, cy, cz)) @ Euler(tuple(math.radians(v) for v in rot), 'XYZ').to_matrix().to_4x4())
    U.cbox(k, -sx / 2, sx / 2, -sy / 2, sy / 2, -0.02, 0.02, 'panelW', ch=0.008)
    for s_ in (-1, 1):
        k.bx(-sx / 2 - 0.01, sx / 2 + 0.01, s_ * sy / 2 - 0.035, s_ * sy / 2 + 0.025, -0.045, 0.012, 'steelL', ink=False)
        k.bx(s_ * sx / 2 - 0.03, s_ * sx / 2 + 0.03, -sy / 2 + 0.03, sy / 2 - 0.03, -0.052, 0.004, 'steelL', ink=False)
    k.beam((-sx / 2 + 0.05, -sy / 2 + 0.05, -0.035), (sx / 2 - 0.05, sy / 2 - 0.05, -0.035), 0.035, 'steelL', ink=False)
    for a_ in (-1, 1):
        for b_ in (-1, 1):
            k.bx(a_ * sx / 2 - 0.06, a_ * sx / 2 + 0.06, b_ * sy / 2 - 0.06, b_ * sy / 2 + 0.06, 0.012, 0.026, 'steelD', ink=False)
    k.pop()


def radome(pal, ao):
    """the collapsed radar dome [8, 8]: its equipment shelter, half the geodesic shell still up, the rest fallen in on
    the shelter roof and the snow, the antenna dish tilted out of the hole"""
    m = new(pal)
    rnd = RND(400)
    S, HZ = 2.8, 2.6
    m.bx(-S, S, -S, S, 0.0, HZ, 'panelW', cull='b')
    for (pl, at, sgn) in (('y', -S, -1), ('y', S, 1), ('x', -S, -1), ('x', S, 1)):
        for z0, z1, c in ((0.0, 0.35, 'panelK'), (1.95, 2.1, 'orange')):
            pts = [(-S, z0), (S, z0), (S, z1), (-S, z1)]
            poly(m, [(u, at + sgn * 0.003, v) if pl == 'y' else (at + sgn * 0.003, u, v) for (u, v) in pts], c, (0, sgn, 0) if pl == 'y' else (sgn, 0, 0))
    fq(m, -0.5, 0.5, -S - 0.006, 0.36, 1.94, 'steelD')
    text_front(m, 'RADAR 1', 0.3, -S - 0.006, 1.5, 2.2, 'panelK')
    R, CZ = 3.3, HZ
    lat = [0.0, 0.42, 0.85, 1.2]
    N = 10
    def pt(i, j, k=1.0):
        a = j / N * 2 * math.pi
        e = lat[i]
        r = R * math.cos(e) * k
        return (math.cos(a) * r, math.sin(a) * r, CZ + R * math.sin(e) * k)
    for i in range(3):
        for j in range(N):
            a = (j + 0.5) / N * 2 * math.pi
            broken = math.cos(a - 4.4) > 0.1 and i < 3   # the south-east half fell in
            q = [pt(i, j), pt(i, j + 1), pt(i + 1, j + 1), pt(i + 1, j)]
            if not broken:
                poly(m, q, 'panelW' if (i + j) % 2 else 'snowW', tuple(sum(p[k] for p in q) / 4 - (0, 0, CZ)[k] for k in range(3)))
                q2 = [(p[0] * 0.985, p[1] * 0.985, CZ + (p[2] - CZ) * 0.985) for p in q[::-1]]
                poly(m, q2, 'panelG', tuple(-(sum(p[k] for p in q) / 4 - (0, 0, CZ)[k]) for k in range(3)))
            elif rnd.random() < 0.55:   # fallen panels: tilted on the roof or the snow
                cx, cy = math.cos(a) * rnd.uniform(1.0, 2.2), math.sin(a) * rnd.uniform(1.0, 2.2)
                fallen_panel(m, cx, cy, HZ + 0.15 + i * 0.08, 1.2, 1.0, (rnd.uniform(-25, 25), rnd.uniform(-25, 25), math.degrees(a)))
    def strut(a, b):   # shortened at both ends so struts never overlap at the nodes
        d = [b[k] - a[k] for k in range(3)]
        L = math.sqrt(sum(v * v for v in d)) or 1.0
        e = 0.035 / L
        m.bm_(tuple(a[k] + d[k] * e for k in range(3)), tuple(b[k] - d[k] * e for k in range(3)), 0.05, 'steelL')
    for i in range(4):   # the frame: struts round the standing half
        for j in range(N):
            a = (j + 0.5) / N * 2 * math.pi
            if math.cos(a - 4.4) > 0.1:
                continue
            if i < 3:
                strut(pt(i, j, 1.006), pt(i + 1, j, 1.006))
            strut(pt(i, j, 1.006), pt(i, j + 1, 1.006))
    for (x, y, deg) in ((3.4, -1.0, 30), (2.6, 3.2, -60), (-0.6, -3.4, 75)):
        fallen_panel(m, x, y, 0.08, 1.1, 0.9, (8, 6, deg))
    m.cy((0.3, 0.3, HZ - 0.05), 0.25, 0.25, 1.05, 'steelD', seg=8)
    m.cy((0.6, -0.2, HZ + 1.0), 1.6, 0.3, 0.45, 'panelW', seg=12, rot=(-35, 25, 0))
    m.bm_((0.6, -0.2, HZ + 1.2), (1.1, -1.1, HZ + 2.3), 0.05, 'steelK')
    for (x, y, rx, ry, h) in ((-3.1, 1.5, 0.9, 1.8, 1.4), (3.2, 0.8, 0.8, 1.3, 1.0), (0.5, 3.2, 1.6, 0.7, 1.2)):
        lump(m, rnd, x, y, rx, ry, h, 0.0, 'snowL', n=7, top=3)
    lump(m, rnd, -0.8, 0.8, 1.6, 1.4, 0.7, HZ - 0.03, 'snowW', n=7, top=3)
    make('Landmark_Radome', m, ao, cols=[cb(-S, -S, 0, S, S, HZ)])


# ---------------------------------------------------------------- station interior
def chair(m, x, y, deg=0.0, down=False):
    old = m.parent
    m.parent = old @ Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(deg), 4, 'Z')
    k = U.kk(m)
    if down:   # on its back: the seat pad stands up, the back lies flat, the tube legs stick out
        U.pad(k, -0.22, 0.22, -0.2, 0.22, 0.0, 0.055, 'chair', ch=0.02)
        U.pad(k, -0.22, 0.22, 0.22, 0.28, 0.0, 0.45, 'chair', ch=0.02)
        for sx in (-1, 1):
            U.tube_path(k, [(sx * 0.2, -0.18, 0.02), (sx * 0.2, -0.18, 0.43), (sx * 0.2, -0.2, 0.45)], 0.014, 'steelK', seg=4, ink=False, caps=False)
            U.tube_path(k, [(sx * 0.2, 0.2, 0.06), (sx * 0.2, 0.2, 0.45)], 0.014, 'steelK', seg=4, ink=False, caps=False)
    else:      # a tube-frame stacking chair: moulded seat and back pads on a bent tube frame with glides
        U.pad(k, -0.22, 0.22, -0.22, 0.2, 0.43, 0.485, 'chair', ch=0.02)
        k.bxr(0.0, 0.23, 0.72, 0.42, 0.04, 0.28, 'chair', rot=(-6, 0, 0))
        for sx in (-1, 1):
            U.tube_path(k, [(sx * 0.19, -0.19, 0.012), (sx * 0.2, -0.17, 0.42), (sx * 0.2, 0.17, 0.42), (sx * 0.19, 0.2, 0.012)], 0.013, 'steelK', seg=4, ink=False, caps=False)
            U.tube_path(k, [(sx * 0.19, 0.2, 0.42), (sx * 0.19, 0.24, 0.62), (sx * 0.19, 0.25, 0.86)], 0.012, 'steelK', seg=4, ink=False, caps=False)
    m.parent = old


def plates(m, rnd, x0, x1, y0, y1, z, n):
    """dished plates (a foot, a flared rim, some left-over food frozen on), a mug with a handle beside every other one"""
    k = U.kk(m)
    done = []
    for i in range(n * 4):
        if len(done) >= n:
            break
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        if any(abs(x - px) < 0.42 and abs(y - py) < 0.26 for px, py in done):
            continue
        done.append((x, y))
        U.plate(k, x, y, z, 0.11, 'paper', rim='panelG', food=rnd.choice(['cardb', 'orangeD', None]))
        if len(done) % 2:
            U.mug(k, x + 0.17, y + 0.02, z, rnd.choice(['orange', 'blueP', 'paper']), deg=rnd.choice([0.0, 90.0]))


def build_station(pal, ao):
    # ---- mess table [4, 2] (benches fixed to it)
    for v in ('A', 'B'):
        m = new(pal)
        rnd = RND(500 + ord(v))
        U.cbox(U.kk(m), -1.8, 1.8, -0.42, 0.42, 0.72, 0.77, 'tileW', ch=0.015)
        m.bx(-1.79, 1.79, -0.415, 0.415, 0.705, 0.725, 'steelD', hull='none')   # the top's steel edge band
        for sx in (-1, 1):
            m.bx(sx * 1.6 - 0.05, sx * 1.6 + 0.05, -0.3, 0.3, 0.0, 0.72, 'steelK')
            m.bx(sx * 1.6 - 0.035, sx * 1.6 + 0.035, -0.85, 0.85, 0.05, 0.12, 'steelK', hull='none')
        for sy in (-1, 1):
            if v == 'B' and sy > 0:   # torn off its mounts, lying on its side
                m.bxr(0.3, 0.8, 0.18, 3.0, 0.06, 0.32, 'wood', rot=(70, 0, 4))
                continue
            U.cbox(U.kk(m), -1.7, 1.7, sy * 0.8 - 0.16, sy * 0.8 + 0.16, 0.42, 0.47, 'wood', ch=0.012)
            for sx in (-1, 1):
                m.bx(sx * 1.5 - 0.04, sx * 1.5 + 0.04, sy * 0.8 - 0.04, sy * 0.8 + 0.04, 0.0, 0.42, 'steelK', hull='none')
        plates(m, rnd, -1.5, 1.5, -0.3, 0.3, 0.77, 5)
        if v == 'B':
            m.bxr(0.9, -0.1, 0.8, 0.45, 0.32, 0.02, 'steelL', rot=(0, 12, 30))
            for k in range(3):
                disc(m, -0.6 + k * 0.5, -0.9, 0.02 + k * 0.003, 0.1, 'paper', seg=7)
        make('MessTable_' + v, m, ao, cols=[cb(-1.8, -0.42, 0, 1.8, 0.42, 0.77), cb(-1.7, -0.96, 0, 1.7, -0.64, 0.47)] + ([] if v == 'B' else [cb(-1.7, 0.64, 0, 1.7, 0.96, 0.47)]))
    for v, down in (('Chair_Up', False), ('Chair_Down', True)):
        m = new(pal); chair(m, 0.0, 0.0, 15.0, down); make(v, m, ao, cols=[cb(-0.28, -0.28, 0, 0.28, 0.28, 0.48)])
    # ---- galley [4, 1] (back to the wall, +Y)
    m = new(pal)
    rnd = RND(510)
    m.bx(-2.0, 2.0, -0.3, 0.5, 0.0, 0.88, 'steelL')
    m.bx(-2.02, 2.02, -0.34, 0.5, 0.88, 0.93, 'steel')
    for k in range(6):
        fq(m, -1.95 + k * 0.66, -1.35 + k * 0.66, -0.303, 0.1, 0.8, 'steel')
    m.bx(-1.6, -0.4, -0.25, 0.4, 0.93, 0.97, 'black')
    for (x, y) in ((-1.3, -0.05), (-0.7, -0.05), (-1.3, 0.25), (-0.7, 0.25)):
        disc(m, x, y, 0.974, 0.11, 'steelK', seg=8)
    k = U.kk(m)
    U.ccyl(k, -1.3, -0.05, 0.97, 0.16, 0.2, 'steelD', ch=0.01, seg=12)                          # stock pot: rim, lid, handles
    U.band(k, -1.3, -0.05, 1.16, 0.15, 0.172, 0.018, 'steel', seg=12)
    k.cyl(-1.3, -0.05, 1.17, 0.15, 0.06, 0.035, 'steel', seg=12, ink=False)
    k.cyl(-1.3, -0.05, 1.205, 0.025, 0.02, 0.03, 'black', seg=6, ink=False)
    for sx in (-1, 1):
        k.bx(-1.3 + sx * 0.155 - 0.025, -1.3 + sx * 0.155 + 0.025, -0.08, -0.02, 1.1, 1.13, 'steel', ink=False)
    U.ccyl(k, -0.7, 0.25, 0.97, 0.14, 0.12, 'orangeD', ch=0.01, seg=12, r_top=0.12)            # kettle: spout and handle
    k.cyl(-0.7, 0.25, 1.09, 0.12, 0.05, 0.05, 'orangeD', seg=12, ink=False)
    k.beam((-0.58, 0.25, 1.02), (-0.5, 0.25, 1.1), 0.03, 'orangeD', ink=False)
    U.tube_path(k, [(-0.79, 0.25, 1.12), (-0.75, 0.25, 1.19), (-0.65, 0.25, 1.19), (-0.61, 0.25, 1.12)], 0.012, 'black', seg=5, ink=False)
    for i in range(4):                                                                          # control knobs on the front
        k.cyl(-1.5 + i * 0.25, -0.34, 0.9, 0.025, 0.022, 0.03, 'black', seg=6, rot=(90, 0, 0), ink=False)
    k.bx(-1.9, -0.1, -0.345, -0.31, 0.78, 0.8, 'steel', ink=False)                             # the oven door's bar handle
    uq(m, 0.4, 1.2, -0.2, 0.35, 0.934, 'steelD')
    m.cy((0.8, 0.42, 0.93), 0.02, 0.02, 0.3, 'steelL', seg=6)
    m.bx(-2.0, 2.0, 0.15, 0.5, 1.5, 2.25, 'panelW', cull='k')
    for k in range(4):
        fq(m, -1.95 + k * 1.0, -1.1 + k * 1.0, 0.147, 1.55, 2.2, 'panelG')
    m.prism([(0.5, 1.6), (-0.3, 1.75), (-0.3, 1.9), (0.5, 2.2)], -1.7, -0.3, ['steelL'], skip=(3,))
    icicles(m, rnd, -1.65, -0.35, -0.3, 1.75, 5, 0.35)
    plates(m, rnd, 1.3, 1.9, -0.2, 0.3, 0.93, 3)
    make('Galley', m, ao, cols=[cb(-2.02, -0.34, 0, 2.02, 0.5, 0.93)])
    # ---- pantry shelving [2, 1]
    m = new(pal)
    rnd = RND(520)
    for sx in (-1, 1):
        m.bx(sx * 0.9 - 0.03, sx * 0.9 + 0.03, 0.05, 0.5, 0.0, 2.0, 'steelD', cull='k')
    for z in (0.15, 0.7, 1.25, 1.8):
        m.bx(-0.87, 0.87, 0.05, 0.5, z, z + 0.03, 'steelL', cull='k')
        k = U.kk(m)
        k.bx(-0.87, 0.87, 0.045, 0.06, z - 0.03, z, 'steelL', ink=False)                        # the shelf's front lip
        x = -0.8
        while x < 0.62:   # cartons, rows of tins with labels, jars, sacks: each its own shape
            kind = rnd.choice(['box', 'cans', 'cans', 'jars', 'sack'])
            col = rnd.choice(['redE', 'blueP', 'paper', 'orange', 'green'])
            if kind == 'box':
                w = rnd.uniform(0.18, 0.3); h = rnd.uniform(0.18, 0.32)
                U.carton(k, x, x + w, 0.12, 0.42, z + 0.03, z + 0.03 + h, 'cardb', 'paperY', label=None, ink=False)
            elif kind == 'cans':
                w = 0.24; r = 0.05; h = rnd.uniform(0.11, 0.15)
                for i in range(2):
                    U.can(k, x + 0.06 + i * 0.12, 0.22, z + 0.03, r, h, 'galv', 'steel', label=col)
                if rnd.random() < 0.5:
                    U.can(k, x + 0.12, 0.26, z + 0.03 + h, r, h, 'galv', 'steel', label=col)
            elif kind == 'jars':
                w = 0.22
                for i in range(2):
                    U.jar(k, x + 0.06 + i * 0.11, 0.25, z + 0.03, 0.045, rnd.uniform(0.16, 0.22), 'glass', col, seg=6)
            else:
                w = 0.26; h = rnd.uniform(0.2, 0.28)
                zb = z + 0.03   # a flour sack: a flat-bottomed, bellied bag, its top folded over
                k.hullp([(x + 0.03, 0.13, zb), (x + w - 0.03, 0.13, zb), (x + w - 0.03, 0.41, zb), (x + 0.03, 0.41, zb),
                         (x, 0.15, zb + h * 0.35), (x + w, 0.15, zb + h * 0.35), (x, 0.39, zb + h * 0.35), (x + w, 0.39, zb + h * 0.35),
                         (x + 0.02, 0.17, zb + h * 0.8), (x + w - 0.02, 0.17, zb + h * 0.8), (x + 0.02, 0.37, zb + h * 0.8), (x + w - 0.02, 0.37, zb + h * 0.8),
                         (x + w * 0.2, 0.22, zb + h), (x + w * 0.8, 0.22, zb + h), (x + w * 0.2, 0.32, zb + h * 0.97), (x + w * 0.8, 0.32, zb + h * 0.97)], 'paperY', ink=False)
                k.bx(x + w * 0.25, x + w * 0.75, 0.13, 0.14, zb + h * 0.3, zb + h * 0.55, col, ink=False)
            x += w + 0.05
    make('Pantry', m, ao, cols=[cb(-0.93, 0.05, 0, 0.93, 0.5, 2.0)])
    # ---- bunks [2, 1]: a double bunk along the wall, ladder, rumpled blankets
    for v in ('A', 'B'):
        m = new(pal)
        rnd = RND(530 + ord(v))
        for sx in (-1, 1):
            for sy in (-1, 1):
                m.bx(sx * 0.95 - 0.03, sx * 0.95 + 0.03, sy * 0.42 - 0.03, sy * 0.42 + 0.03, 0.0, 1.95, 'steelD')
        k = U.kk(m)
        for z in (0.3, 1.35):   # an angle-iron frame with a sprung base, a buttoned mattress, a pillow, the blanket
            for sy in (-1, 1):
                k.bx(-0.95, 0.95, sy * 0.42 - 0.036, sy * 0.42 + 0.036, z, z + 0.06, 'steelK')
            for sx in (-1, 1):
                k.bx(sx * 0.912 - 0.03, sx * 0.912 + 0.03, -0.39, 0.39, z + 0.004, z + 0.056, 'steelK', ink=False)
            U.pad(k, -0.9, 0.9, -0.38, 0.38, z + 0.06, z + 0.2, 'mattress', ch=0.04)
            lump(m, rnd, rnd.uniform(-0.2, 0.3), 0.0, 0.62, 0.36, 0.15, z + 0.185, 'fabric' if (v == 'A') == (z < 1) else 'fabricR', n=6, top=2)
            U.pillow(k, -0.72, 0.0, z + 0.19, 0.16, 0.3, 0.11, 'paper', ink=False)
        m.bx(-0.95, 0.95, -0.44, -0.4, 1.55, 1.75, 'steelD', hull='none')
        for sx in (-1, 1):   # the ladder: two rails hooked over the upper frame, round rungs
            U.tube_path(k, [(0.6 + (sx + 1) * 0.125, -0.47, 0.0), (0.6 + (sx + 1) * 0.125, -0.47, 1.45), (0.6 + (sx + 1) * 0.125, -0.42, 1.5)], 0.016, 'steelL', seg=4, ink=False, caps=False)
        for z in (0.5, 0.8, 1.1):
            k.cyl(0.6, -0.47, z, 0.012, 0.012, 0.25, 'steelL', seg=4, rot=(0, 90, 0), ink=False, caps=False)
        if v == 'B':   # the top blanket slid off onto the floor
            lump(m, rnd, 0.2, -0.65, 0.5, 0.25, 0.12, 0.0, 'fabricR', n=6, top=2, hull='none')
        make('Bunk_' + v, m, ao, cols=[cb(-0.98, -0.45, 0, 0.98, 0.45, 1.95)])
    # ---- locker (1 cell, back on +Y)
    for v in ('A', 'B'):
        m = new(pal)
        kk_ = U.kk(m)
        U.cbox(kk_, -0.3, 0.3, 0.0, 0.48, 0.06, 1.9, 'panelB', ch=0.012)
        kk_.bx(-0.28, 0.28, 0.03, 0.46, 0.0, 0.064, 'panelK')                                   # recessed plinth
        if v == 'A':
            for i in range(4):   # pressed louvres: a lip over each slot
                fq(m, -0.2, 0.2, -0.003, 1.6 + i * 0.06, 1.625 + i * 0.06, 'panelK')
                kk_.bx(-0.2, 0.2, -0.012, 0.004, 1.625 + i * 0.06, 1.635 + i * 0.06, 'panelB', ink=False)
            kk_.bx(0.17, 0.23, -0.03, 0.004, 0.88, 1.12, 'steelD', ink=False)                  # the handle and its lock
            kk_.cyl(0.2, 0.004, 1.17, 0.018, 0.018, 0.012, 'steel', seg=6, rot=(90, 0, 0), ink=False)
            kk_.bx(-0.09, 0.09, -0.008, 0.004, 1.42, 1.5, 'paper', ink=False)                   # the name card holder
            for z in (0.25, 1.65):                                                               # hinges
                kk_.bx(-0.31, -0.285, -0.012, 0.004, z, z + 0.12, 'steelD', ink=False)
        else:   # door hanging open, a parka inside
            fq(m, -0.27, 0.27, -0.003, 0.05, 1.85, 'panelK')
            m.bxr(-0.336, -0.285, 0.95, 0.54, 0.03, 1.8, 'panelB', rot=(0, 0, -100))   # hinged at the left edge, swung wide (stays in its cell)
            k2 = kk_      # the parka hangs out of the open locker on its hook: body, fur hood, sleeves, a reflective band
            k2.cyl(0.0, -0.05, 1.62, 0.012, 0.012, 0.12, 'steelL', seg=5, rot=(90, 0, 0), ink=False)
            k2.hullp([(-0.2, -0.2, 0.8), (0.2, -0.2, 0.8), (0.2, 0.02, 0.8), (-0.2, 0.02, 0.8),
                      (-0.21, -0.22, 1.35), (0.21, -0.22, 1.35), (0.21, 0.04, 1.35), (-0.21, 0.04, 1.35), (0.0, -0.1, 1.62)], 'orange')
            k2.hullp([(-0.1, -0.18, 1.58), (0.1, -0.18, 1.58), (0.0, 0.0, 1.58), (-0.08, -0.14, 1.74), (0.08, -0.14, 1.74), (0.0, -0.02, 1.72)], 'paper')
            for sx in (-1, 1):
                k2.hullp([(sx * 0.2, -0.16, 1.4), (sx * 0.2, -0.02, 1.4), (sx * 0.26, -0.1, 1.38), (sx * 0.19, -0.16, 0.95), (sx * 0.19, -0.03, 0.95), (sx * 0.24, -0.1, 0.95)], 'orangeD')
            k2.bx(-0.215, 0.215, -0.226, 0.03, 1.05, 1.09, 'steelL', ink=False)
        make('Locker_' + v, m, ao, cols=[cb(-0.3, 0.0, 0, 0.3, 0.48, 1.9)])
    # ---- desk [2, 1] and the dead terminal [2, 1] (back on +Y)
    def desk(m, rnd):
        U.cbox(U.kk(m), -0.95, 0.95, -0.3, 0.45, 0.72, 0.76, 'wood', ch=0.012)
        m.bx(0.45, 0.92, -0.25, 0.42, 0.0, 0.72, 'panelG')
        for i in range(3):   # drawer fronts proud of the pedestal, each with a pull and a label slot
            m.bx(0.5, 0.87, -0.262, -0.247, 0.08 + i * 0.22, 0.26 + i * 0.22, 'panelB', hull='none', cull='k')
            m.bx(0.62, 0.75, -0.275, -0.26, 0.2 + i * 0.22, 0.215 + i * 0.22, 'steelD', hull='none', cull='k')
            fq(m, 0.64, 0.73, -0.266, 0.12 + i * 0.22, 0.16 + i * 0.22, 'paper')
        m.bx(-0.92, -0.86, -0.25, 0.42, 0.0, 0.72, 'panelG')
        for k in range(4):
            x, y = rnd.uniform(-0.6, 0.3), rnd.uniform(-0.2, 0.3)
            poly(m, [(x - 0.1, y - 0.14, 0.764 + k * 0.003), (x + 0.1, y - 0.14, 0.764 + k * 0.003), (x + 0.1, y + 0.14, 0.764 + k * 0.003), (x - 0.1, y + 0.14, 0.764 + k * 0.003)], 'paper', (0, 0, 1))
        chair(m, -0.2, -0.75 + 0.36, 200.0)
    m = new(pal); rnd = RND(550); desk(m, rnd)
    k = U.kk(m)   # an anglepoise lamp (weighted base, two arms with a knuckle and spring, a shade), a mug, a book stack
    U.ccyl(k, 0.7, 0.25, 0.76, 0.08, 0.03, 'steelK', ch=0.01, seg=10)
    U.tube_path(k, [(0.7, 0.25, 0.79), (0.66, 0.21, 1.02), (0.55, 0.12, 1.14)], 0.012, 'steelK', seg=5, ink=False)
    k.cyl(0.66, 0.21, 1.0, 0.022, 0.022, 0.05, 'steel', seg=6, rot=(0, 90, 45), ink=False)
    k.cyl(0.55, 0.1, 1.06, 0.12, 0.05, 0.1, 'orange', seg=10, rot=(30, 0, 0))
    k.cyl(0.55, 0.1, 1.06, 0.105, 0.105, 0.004, 'steelK', seg=10, rot=(210, 0, 0), ink=False)
    U.mug(k, 0.3, -0.1, 0.76, 'blueP', deg=200.0)
    for i, (c, w) in enumerate((('redE', 0.3), ('blueP', 0.26))):   # books: cover and page block
        z = 0.76 + i * 0.045
        k.bxr(-0.7, 0.25, z + 0.0225, w, 0.21, 0.045, c, rot=(0, 0, 8 * (i - 1)))
        k.bxr(-0.7 + 0.008 * math.cos(math.radians(8 * (i - 1))), 0.25 + 0.008 * math.sin(math.radians(8 * (i - 1))), z + 0.0225, w - 0.01, 0.2, 0.034, 'paper', rot=(0, 0, 8 * (i - 1)), ink=False)
    make('Desk', m, ao, cols=[cb(-0.95, -0.3, 0, 0.95, 0.45, 0.76)])
    m = new(pal); rnd = RND(551); desk(m, rnd)
    k = U.kk(m)   # a CRT terminal: bezel round a recessed screen, the tube's tapered back, vents; a keyboard with key rows
    U.cbox(k, -0.4, 0.3, -0.05, 0.2, 0.8, 1.32, 'paperY', ch=0.03)
    k.hullp([(-0.36, 0.2, 0.84), (0.26, 0.2, 0.84), (0.26, 0.2, 1.28), (-0.36, 0.2, 1.28), (-0.25, 0.42, 0.9), (0.15, 0.42, 0.9), (0.15, 0.42, 1.2), (-0.25, 0.42, 1.2)], 'paperY')
    U.cbox(k, -0.3, 0.2, -0.02, 0.32, 0.76, 0.8, 'paperY', ch=0.01)
    fq(m, -0.32, 0.22, -0.053, 0.84, 1.24, 'scrDead')
    U.cbox(k, -0.45, 0.25, -0.28, -0.08, 0.76, 0.795, 'paperY', ch=0.01)
    for r in range(3):   # key rows
        k.bx(-0.42, 0.22, -0.255 + r * 0.055, -0.215 + r * 0.055, 0.79, 0.81, 'panelG', ink=False)
    k.bx(-0.2, 0.0, -0.262, -0.22, 0.795, 0.815, 'orange', ink=False)
    m.bx(0.45, 0.9, 0.0, 0.42, 0.76, 0.98, 'panelG')
    poly(m, [(0.5, -0.2, 0.765), (0.85, -0.2, 0.765), (0.85, 0.0, 0.98), (0.5, 0.0, 0.98)], 'paper', (0, -1, 1))
    make('Terminal', m, ao, cols=[cb(-0.95, -0.3, 0, 0.95, 0.45, 0.76)])
    g = new(pal)
    text_front(g, 'LINK LOST', 0.05, -0.056, -0.05, 1.12, 'scrG', font='display', maxw=0.45)
    fq(g, -0.28, -0.22, -0.056, 0.92, 0.96, 'scrG')
    make_glow('Terminal_LED', g)
    # ---- radio rack [2, 1]
    m = new(pal)
    m.bx(-0.95, 0.95, -0.3, 0.45, 0.72, 0.76, 'steelL')
    for x in (-0.55, 0.45):
        m.bx(x - 0.38, x + 0.38, 0.0, 0.45, 0.76, 1.9, 'steelK', cull='kb')
        for k in range(3):
            z = 0.9 + k * 0.33
            fq(m, x - 0.33, x + 0.33, -0.003, z, z + 0.26, 'steelD')
            for i in range(3):
                fq(m, x - 0.24 + i * 0.2, x - 0.16 + i * 0.2, -0.006, z + 0.09, z + 0.17, 'paper' if i != 1 else 'orange')
    m.bx(-0.95, 0.95, -0.3, 0.42, 0.0, 0.72, 'steelD', cull='t')
    k = U.kk(m)
    for x in (-0.55, 0.45):   # every set: tuning knobs, a meter, rack handles and screws at the ears
        for i in range(3):
            z = 0.9 + i * 0.33
            for j in range(2):
                k.cyl(x - 0.24 + j * 0.42, -0.003, z + 0.06, 0.035, 0.03, 0.035, 'black', seg=8, rot=(90, 0, 0), ink=False)
            k.cyl(x + 0.02, -0.003, z + 0.06, 0.02, 0.02, 0.025, 'steel', seg=6, rot=(90, 0, 0), ink=False)
            for sx in (-1, 1):
                U.tube_path(k, [(x + sx * 0.36, -0.003, z + 0.04), (x + sx * 0.36, -0.05, z + 0.06), (x + sx * 0.36, -0.05, z + 0.2), (x + sx * 0.36, -0.003, z + 0.22)], 0.009, 'steel', seg=4, ink=False)
    U.ccyl(k, 0.0, -0.1, 0.76, 0.07, 0.04, 'black', ch=0.008, seg=10)        # desk mic on its base, and the handset
    k.cyl(0.0, -0.1, 0.8, 0.012, 0.012, 0.12, 'steelK', seg=5, ink=False)
    k.cyl(0.0, -0.1, 0.92, 0.035, 0.04, 0.07, 'black', seg=8, rot=(60, 0, 0), ink=False)
    k.hullp([(0.35, -0.2, 0.765), (0.55, -0.15, 0.765), (0.55, -0.1, 0.765), (0.35, -0.15, 0.765),
             (0.37, -0.18, 0.81), (0.53, -0.14, 0.81), (0.45, -0.15, 0.79)], 'black', ink=False)
    U.tube_path(k, [(0.55, -0.12, 0.77), (0.65, -0.05, 0.77), (0.6, 0.05, 0.765), (0.45, 0.02, 0.765)], 0.008, 'black', seg=4, ink=False)
    text_front(m, 'HF RADIO', 0.08, -0.303, -0.5, 0.5, 'paper')
    frost_spots(m, RND(560), -0.9, 0.85, 1.3, 1.85, -0.009, 4)
    make('RadioRack', m, ao, cols=[cb(-0.95, -0.3, 0, 0.95, 0.45, 1.9)])
    # ---- map table [3, 2]
    m = new(pal)
    rnd = RND(570)
    k = U.kk(m)
    U.cbox(k, -1.4, 1.4, -0.8, 0.8, 0.85, 0.9, 'woodD', ch=0.012)
    for sx in (-1, 1):
        for sy in (-1, 1):
            U.cbox(k, sx * 1.3 - 0.045, sx * 1.3 + 0.045, sy * 0.7 - 0.045, sy * 0.7 + 0.045, 0.0, 0.852, 'woodD', ch=0.01)
    for sy in (-1, 1):   # a stretcher between the legs, a raised lip round the map board
        k.bx(-1.27, 1.27, sy * 0.7 - 0.02, sy * 0.7 + 0.02, 0.18, 0.24, 'wood', ink=False)
        k.bx(-1.36, 1.36, sy * 0.77 - 0.025, sy * 0.77 + 0.025, 0.896, 0.935, 'wood')
    for sx in (-1, 1):
        k.bx(sx * 1.37 - 0.025, sx * 1.37 + 0.025, -0.745, 0.745, 0.896, 0.935, 'wood')
    uq(m, -1.25, 1.25, -0.65, 0.65, 0.903, 'iceL')
    rnd2 = RND(571)
    for i in range(1, 6):   # the survey grid
        x = -1.25 + i * 2.5 / 6
        m.bx(x - 0.004, x + 0.004, -0.645, 0.645, 0.9035, 0.906, 'snowD', hull='none', cull='bfklr')
    for i in range(1, 4):   # parallels, broken where they meet the meridians (no two lines share the plane)
        y = -0.65 + i * 1.3 / 4
        xs = [-1.245] + [-1.25 + j * 2.5 / 6 for j in range(1, 6)] + [1.245]
        for xa, xb in zip(xs, xs[1:]):
            m.bx(xa + (0.006 if xa > -1.24 else 0.0), xb - (0.006 if xb < 1.24 else 0.0), y - 0.004, y + 0.004, 0.9035, 0.906, 'snowD', hull='none', cull='bfklr')

    def blobpoly(cx, cy, rx, ry, n, jag, z, c, seed):
        r_ = RND(seed)
        pts = [(cx + math.cos(a / n * 6.283) * rx * r_.uniform(1 - jag, 1 + jag * 0.4), cy + math.sin(a / n * 6.283) * ry * r_.uniform(1 - jag, 1 + jag * 0.4), z) for a in range(n)]
        poly(m, pts, c, (0, 0, 1))
        return pts
    # the ice sheet: a dark coast outline, the land, contour rings nested inward (an outline under the first), the
    # dome, the traverse route in red dashes from the coast to K-7, a north arrow (each layer 3 mm over the last)
    blobpoly(0.15, -0.05, 0.98, 0.56, 16, 0.12, 0.909, 'iceK', 575)
    blobpoly(0.15, -0.05, 0.94, 0.52, 16, 0.12, 0.912, 'ice', 575)
    blobpoly(0.2, -0.05, 0.74, 0.415, 12, 0.14, 0.915, 'iceD', 576)
    blobpoly(0.2, -0.05, 0.71, 0.39, 12, 0.14, 0.918, 'iceM', 576)
    blobpoly(0.21, -0.05, 0.48, 0.27, 12, 0.14, 0.921, 'ice', 577)
    blobpoly(0.22, -0.05, 0.3, 0.17, 10, 0.14, 0.924, 'iceM', 578)
    blobpoly(0.22, -0.05, 0.14, 0.085, 9, 0.12, 0.927, 'iceD', 579)
    p0, p1 = (-0.75, 0.42), (0.2, -0.05)
    for i in range(7):
        u0, u1 = i / 7 + 0.02, (i + 0.55) / 7
        a0 = (p0[0] + (p1[0] - p0[0]) * u0, p0[1] + (p1[1] - p0[1]) * u0 + 0.08 * math.sin(u0 * 3.1))
        a1 = (p0[0] + (p1[0] - p0[0]) * u1, p0[1] + (p1[1] - p0[1]) * u1 + 0.08 * math.sin(u1 * 3.1))
        dx, dy = a1[0] - a0[0], a1[1] - a0[1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L * 0.008, dx / L * 0.008
        poly(m, [(a0[0] - nx, a0[1] - ny, 0.93), (a1[0] - nx, a1[1] - ny, 0.93), (a1[0] + nx, a1[1] + ny, 0.93), (a0[0] + nx, a0[1] + ny, 0.93)], 'redE', (0, 0, 1))
    poly(m, [(-1.12, -0.5, 0.906), (-1.06, -0.36, 0.906), (-1.0, -0.5, 0.906), (-1.06, -0.46, 0.906)], 'black', (0, 0, 1))
    m.cy((0.2, -0.05, 0.9), 0.03, 0.03, 0.08, 'redE', seg=5)
    text_up(m, 'K-7', 0.06, 0.94, 0.2, 0.06, 'redE')
    for k in range(3):
        x, y = rnd.uniform(-1.1, -0.5), rnd.uniform(-0.5, 0.5)
        poly(m, [(x - 0.1, y - 0.14, 0.934 + k * 0.003), (x + 0.1, y - 0.14, 0.934 + k * 0.003), (x + 0.1, y + 0.14, 0.934 + k * 0.003), (x - 0.1, y + 0.14, 0.934 + k * 0.003)], 'paper', (0, 0, 1))
    chair(m, 1.0, 1.15 - 0.3, 160.0, down=True)
    make('MapTable', m, ao, cols=[cb(-1.4, -0.8, 0, 1.4, 0.8, 0.9)])
    # ---- boot room: bench [2, 1], parka rack [2, 1]
    m = new(pal)
    m.bx(-0.95, 0.95, -0.2, 0.2, 0.42, 0.47, 'wood')
    for sx in (-1, 1):
        m.bx(sx * 0.85 - 0.04, sx * 0.85 + 0.04, -0.18, 0.18, 0.0, 0.42, 'woodD')
    k = U.kk(m)
    for (x, y, c, d) in ((-0.5, -0.35, 'black', 95), (-0.32, -0.36, 'black', 85), (0.4, 0.3, 'redE', -80), (0.58, 0.34, 'redE', -100)):
        U.boot(k, x, y, d, c, 'chair', s=1.15)
    make('Bench', m, ao, cols=[cb(-0.95, -0.2, 0, 0.95, 0.2, 0.47)])
    m = new(pal)
    m.bx(-0.95, 0.95, 0.42, 0.48, 1.4, 1.75, 'wood', cull='k')
    for i, x in enumerate((-0.6, 0.0, 0.6)):
        m.bm_((x, 0.42, 1.6), (x, 0.3, 1.66), 0.03, 'steelD', hull='none')
        lump(m, RND(580 + i), x, 0.25, 0.25, 0.15, 1.05, 0.5, ['orange', 'redE', 'orange'][i], n=6, top=2)
        U.boot(U.kk(m), x - 0.02, 0.2, 90 + (i - 1) * 4, 'black', 'chair', s=1.2)
        U.boot(U.kk(m), x + 0.17, 0.22, 88 - (i - 1) * 3, 'black', 'chair', s=1.2)
    make('ParkaRack', m, ao, cols=[cb(-0.85, 0.05, 0, 0.85, 0.48, 1.6)])
    # ---- the ice breaking in [2, 2] (against a wall, +Y): glacier ice burst through the panels
    m = new(pal)
    rnd = RND(590)
    lump(m, rnd, 0.0, 0.5, 0.95, 0.5, 3.0, 0.0, 'iceM', n=8, top=3)
    lump(m, rnd, -0.35, -0.1, 0.6, 0.45, 1.7, 0.0, 'ice', n=7, top=2)
    lump(m, rnd, 0.45, -0.2, 0.45, 0.4, 1.1, 0.0, 'iceL', n=6, top=2)
    for (x, y, z, rx, rz) in ((-0.8, 0.3, 1.2, 25, 60), (0.85, 0.4, 2.0, -20, -50), (0.3, -0.7, 0.05, 80, 20)):
        m.bxr(x, y, z, 0.5, 0.03, 0.7, 'panelW', rot=(rx, 0, rz))
    for k in range(3):
        x, y = rnd.uniform(-0.6, 0.6), rnd.uniform(-0.8, -0.4)
        lump(m, rnd, x, y, 0.15, 0.12, 0.15, 0.0, 'iceL', n=5, top=1, hull='none')
    make('IceIntrusion', m, ao, cols=[cb(-0.95, -0.55, 0, 0.95, 1.0, 2.2)])
    # ---- the shaft winch [4, 3] (its cable runs north to the shaft door)
    m = new(pal)
    k = U.kk(m)
    U.cbox(k, -1.9, 1.9, -1.2, 1.2, 0.0, 0.25, 'steelK', ch=0.03)
    for sx in (-1, 1):   # the drum frames: plated A-frames with the bearing housings and anchor bolts
        k.hullp([(sx * 1.4 - 0.12, -0.6, 0.25), (sx * 1.4 + 0.12, -0.6, 0.25), (sx * 1.4 + 0.12, 0.6, 0.25), (sx * 1.4 - 0.12, 0.6, 0.25),
                 (sx * 1.4 - 0.12, -0.3, 1.4), (sx * 1.4 + 0.12, -0.3, 1.4), (sx * 1.4 + 0.12, 0.3, 1.4), (sx * 1.4 - 0.12, 0.3, 1.4)], 'orangeD')
        k.cyl(sx * 1.4 + sx * 0.12, 0.0, 1.0, 0.22, 0.2, 0.08, 'steelD', seg=10, rot=(0, sx * 90, 0), ink=False)
        for y in (-0.72, 0.72):
            k.cyl(sx * 1.4, y, 0.246, 0.035, 0.035, 0.04, 'steel', seg=6, ink=False)
    m.cy((-1.28, 0.0, 1.0), 0.75, 0.75, 2.56, 'steelD', seg=12, rot=(0, 90, 0))
    for k in range(7):
        m.cy((-1.0 + k * 0.33, 0.0, 1.0), 0.76, 0.76, 0.06, 'black', seg=12, rot=(0, 90, 0), hull='none', caps=False)
    m.bx(1.55, 1.9, -1.0, 0.2, 0.25, 1.3, 'blueP')
    m.cy((1.72, -0.4, 1.3), 0.25, 0.25, 0.15, 'steelK', seg=8)
    m.bm_((0.0, 0.7, 1.6), (0.0, 1.5, 3.4), 0.05, 'black')
    m.bx(-1.8, -1.2, -1.15, -0.85, 0.25, 1.3, 'yel')
    fq(m, -1.75, -1.25, -1.153, 0.9, 1.2, 'black')
    lump(m, RND(600), 0.0, 0.0, 1.2, 0.5, 0.15, 1.72, 'frost', n=6, top=2, hull='none')
    make('Winch', m, ao, cols=[cb(-1.9, -1.2, 0, 1.9, 1.2, 0.25), cb(-1.55, -0.78, 0.25, 1.55, 0.78, 1.75), cb(1.55, -1.0, 0.25, 1.9, 0.2, 1.3), cb(-1.8, -1.15, 0.25, -1.2, -0.85, 1.3)])
    # ---- supply boxes, filing cabinet (1 cell)
    for v in ('Boxes_A', 'Boxes_B'):
        m = new(pal)
        rnd = RND(610 + len(v) * (2 if v[-1] == 'B' else 1))
        z = zc = 0.0
        for k in range(3 if v[-1] == 'A' else 2):
            w, d, h = rnd.uniform(0.35, 0.44), rnd.uniform(0.3, 0.42), rnd.uniform(0.3, 0.4)
            ox, oy = rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05)
            U.carton(U.kk(m), ox - w, ox + w, oy - d, oy + d, z, z + h, 'cardb', 'paperY', label='paper')
            z += h + 0.009
            zc += h
        make(v, m, ao, cols=[cb(-0.45, -0.45, 0, 0.45, 0.45, zc)])
    m = new(pal)
    k = U.kk(m)
    U.cbox(k, -0.25, 0.25, -0.1, 0.48, 0.0, 1.35, 'panelG', ch=0.015)
    for i in range(4):   # drawer fronts with a recessed pull and a label holder; the third is pulled out
        if i == 2:
            continue
        z0, z1 = 0.05 + i * 0.33, 0.33 + i * 0.33
        m.bx(-0.225, 0.225, -0.112, -0.097, z0, z1, 'panelB', hull='none', cull='k')
        m.bx(-0.08, 0.08, -0.125, -0.111, z1 - 0.1, z1 - 0.07, 'steelD', hull='none', cull='k')
        fq(m, -0.05, 0.05, -0.115, z1 - 0.16, z1 - 0.12, 'paper')
    U.cbox(k, -0.22, 0.22, -0.45, -0.1, 0.72, 0.98, 'panelB', ch=0.01)
    k.bx(-0.08, 0.08, -0.463, -0.448, 0.88, 0.91, 'steelD', ink=False)
    for i in range(5):   # hanging files standing up in the open drawer
        k.bx(-0.19, 0.19, -0.42 + i * 0.06, -0.415 + i * 0.06, 0.98, 1.0 + (i % 3) * 0.015, ['paperY', 'orange', 'paper', 'green', 'paperY'][i], ink=False)
    for k in range(3):
        poly(m, [(-0.18 + k * 0.05, -0.42, 0.985 + k * 0.004), (0.12 + k * 0.05, -0.42, 0.985 + k * 0.004), (0.12, -0.15, 0.985 + k * 0.004), (-0.18, -0.15, 0.985 + k * 0.004)], 'paper', (0, 0, 1))
    make('FileCab', m, ao, cols=[cb(-0.25, -0.45, 0, 0.25, 0.48, 1.35)])


def build(pal, ao):
    build_trench(pal, ao)
    radome(pal, ao)
    build_station(pal, ao)
