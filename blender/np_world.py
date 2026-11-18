"""kit-nuclearplant world (built with nm_kit.NKit): the yard's grassed security bund, the turbine hall front, the reactor
hall walls, the gateway portal, the passages' end, the exit, the outdoor planting; and (build_far, kit-nuclearfar) the
station's surroundings.

Bund_<a><b> / Bund_Corner<L> (+ Bund_<a><a>B look-alikes): one 1 m cell of the landscaped security bund round the
yard: a precast concrete kerb wall (its face 0.75 - 1.35 m), mown grass climbing behind it, a galvanised palisade
fence (pointed pales on angle rails and H-posts) along the crest, turning the corners on a quarter circle, the bank
falling away behind under the site's own ground. The B modules carry a CCTV column, a KEEP OUT board or a shrub clump.
TH_A / TH_Win / TH_Door / TH_Col / TH_Louvre / TH_Pipe / TH_Corner: one metre of the turbine hall's south front
(16 m): a concrete plinth, the blue profiled dado, white profiled cladding, the ribbon window band at 9 - 11 m, the
blue fascia and the coping; a ground-floor window, a personnel door with its canopy and step, a pilaster with its
downpipe and bulkhead lamp, a louvre bank, pipes leaving the hall.
Hall_A / Hall_Win / Hall_Col / Hall_Door / Hall_Sign / Hall_Duct / Hall_End / Hall_Corner: one metre of the reactor
hall wall (15 m to the roof): the green dado, cream panels with their joints, pipe runs and a cable tray, the
clerestory windows, the steel stanchions, the airlock door, the controlled-area boards and the fire point, a vent
duct; modelled turned for the passages, which use them too (TrailEnd closes a run). HallLamp: the roof's girder line
with a high-bay lamp. GateFrame / GateShutter: a concrete portal with a steel liner, chevrons and its roller shutter.
Hatch, Stand. Outdoors: Shrubs_A / B, Tree_A, LampMast.
kit-nuclearfar: TH_Over (the front over the big doorway with the station's name board), Hall_Over (the hall wall over
a portal), Crane_Runway / Crane_Bridge (the hall's crane), Cooling_Tower, Plume, Reactor_Block, Stack, Backdrop_TH
(_E / _W: 24 m more of the front beyond the yard, returning at its far end), Admin_Block, Pylon, Line_Span,
Perim_Fence, Far_Trees, Far_Shore, Backdrop_Sea; Catwalk / Pipe_Bank (the hall's gallery and its service pipes along the
long walls, placed by the theme like the crane runway)."""
import math
import random

import nm_kit as N
import nm58_kit as X
import nm62_kit as Q
from nm_kit import EMB

WALL = 16.0      # the turbine hall front
YF = -0.3        # its face (the module's -Y side faces the yard)
HALL = 15.0      # the reactor hall's roof (theme env.ceiling)
HY = -0.42       # the hall wall's face
LEVELS = [(0.75, 1.0, 2.7, 8.0), (1.0, 1.3, 3.4, 9.0), (1.35, 1.7, 4.3, 10.0)]
GRASS = ('grassL', 'grass', 'grassD')


# ================================================================ the security bund
def bund_col(seed):
    rr = random.Random(seed)
    ph = rr.uniform(0, 6.28)

    def fn(x, y, z, nz):
        if y < -0.25 and nz < 0.55:
            if nz < -0.3:
                return 'concD'
            return 'concS' if z < 0.12 else 'conc'
        if nz < -0.3:
            return 'concD'
        if -0.44 < y < -0.1 and z > 0.5:
            return 'concL'                                  # the kerb's coping
        v = math.sin(y * 0.6 + ph) + 0.6 * math.sin(x * 2.1 + y * 0.9)
        if nz < 0.6:
            return 'grassD'
        return 'grassL' if v > 0.9 else ('grassD' if v < -0.9 else 'grass')
    return fn


def palisade(k, za, zb, y=1.15):
    """the crest fence across the module: H-post at the module's middle, two angle rails rising from za to zb (the
    ground's level at each end), seven pales with split triple tips"""
    def zat(x):
        return za + (zb - za) * (x + 0.5)
    k.tube([(-0.5, y + 0.03, zat(-0.5) + 0.35), (0.5, y + 0.03, zat(0.5) + 0.35)], 0.022, 'galvD', seg=4, ink=False)
    k.tube([(-0.5, y + 0.03, zat(-0.5) + 2.05), (0.5, y + 0.03, zat(0.5) + 2.05)], 0.022, 'galvD', seg=4, ink=False)
    z0 = zat(0.0)
    k.rb(-0.04, 0.04, y + 0.06, y + 0.14, z0 - 0.3, z0 + 2.45, 'galvD', ch=0.0, ink=False)
    for i in range(7):
        x = -0.5 + (i + 0.5) / 7
        b = zat(x) - 0.12
        t = zat(x) + 2.3
        prof = [(x - 0.032, b), (x + 0.032, b), (x + 0.032, t), (x, t + 0.11), (x - 0.032, t)]
        Q._bar_y(k, prof, y - 0.012, y + 0.008, 'galv', False)


def _cctv(k, rnd, za, zb):
    z = (za + zb) / 2 - 0.2
    k.cylr(0.0, 1.9, z, 0.07, 5.2, 'galv', seg=8)
    k.rb(-0.08, 0.08, 1.55, 1.95, z + 5.0, z + 5.08, 'galvD', ch=0.01, ink=False)
    k.rb(-0.09, 0.09, 1.2, 1.62, z + 4.82, z + 5.0, 'cladW', ch=0.02)
    k.cylr(0.0, 1.19, z + 4.91, 0.05, 0.02, 'glassD', seg=8, rot=(90, 0, 0), ink=False)
    k.rb(-0.12, 0.12, 1.98, 2.1, z + 1.2, z + 1.6, 'cladW', ch=0.01)


def _keepout(k, rnd, za, zb):
    z = (za + zb) / 2
    k.rb(-0.3, 0.3, 1.08, 1.105, z + 0.85, z + 1.45, 'paper', ch=0.006)
    k.rb(-0.28, 0.28, 1.077, 1.08 + EMB, z + 1.27, z + 1.43, 'redP', ch=0.0, ink=False)
    k.text('DANGER', 0.09, 0.0, 1.074, z + 1.31, 'paper', face='y-', font='display', maxw=0.5)
    k.text('KEEP OUT', 0.075, 0.0, 1.077, z + 1.14, 'ink', face='y-', font='display', maxw=0.5)
    k.text('PATROLLED SITE', 0.04, 0.0, 1.077, z + 0.98, 'ink', face='y-', font='cond', maxw=0.5)


def _shrub(k, rnd, za, zb):
    for (x, y, r) in ((-0.15, 0.6, 0.42), (0.3, 1.6, 0.36)):
        z = za + (zb - za) * (x + 0.5)
        N.leafy(k, rnd, (x, y, z + r * 0.5), r, ('leafL', 'leaf', 'leafD'), lobes=3, n=8, ink=False)


def _tufts(k, rnd, za, zb):
    for i in range(2):
        x = rnd.uniform(-0.35, 0.35)
        Q.tussock(k, rnd, x, rnd.uniform(0.7, 2.4), za + (zb - za) * (x + 0.5) - 0.06, 0.18, 0.2, GRASS, n=6)


def bund(k, ao):
    def prof(L):
        f, l, t, d = LEVELS[L]
        p = N.edge_profile(f, l, t, depth=d, lip=0.08, back=-0.67)
        p[0] = (-0.5, p[0][1])      # the foot flush with the face: never under the next side's modules at an inner corner
        return p
    col = bund_col(65)
    for a in range(3):
        for b in range(3):
            if abs(a - b) > 1:
                continue
            for var, extra in ((None, _tufts), ('B', None)):
                if var and a != b:
                    continue
                k.begin()
                rnd = random.Random(6500 + a * 10 + b + (5 if var else 0))
                N.edge_bank(k, -0.5, 0.5, prof(a), prof(b), col, rnd, n=2, jit=(0.0, 0.0), ink=False)
                za, zb = LEVELS[a][1], LEVELS[b][1]
                palisade(k, za, zb)
                if extra:
                    extra(k, rnd, za, zb)
                else:
                    (_cctv, _keepout, _shrub)[a](k, rnd, za, zb)
                k.col(-0.5, 0.5, -0.5, 0.5, 0.0, min(LEVELS[a][0], LEVELS[b][0]))
                k.finish('Bund_%d%d%s' % (a, b, var or ''), ao=ao)
    for L in range(3):
        k.begin()
        rnd = random.Random(6600 + L)
        N.edge_corner(k, prof(L), col, rnd, n=3, ink=False)
        # the palisade turns the corner on a quarter circle about the pivot (+X, -Y), from the end of the run on one
        # side (0.5, 1.15) to the end of the other's (-1.15, -0.5)
        z = LEVELS[L][1]
        for (rad, zz, r) in ((1.68, 0.35, 0.022), (1.68, 2.05, 0.022)):
            pts = [(0.5 + math.cos(math.radians(90 + 15 * i)) * rad, -0.5 + math.sin(math.radians(90 + 15 * i)) * rad, z + zz) for i in range(7)]
            k.tube(pts, r, 'galvD', seg=4, ink=False)
        for i in range(18):
            a = math.radians(90 + 90 * (i + 0.5) / 18)
            k.rbr(0.5 + math.cos(a) * 1.65, -0.5 + math.sin(a) * 1.65, z + 1.09, 0.064, 0.02, 2.42, 'galv', rot=(0, 0, math.degrees(a)), ch=0.0, ink=False)
        k.col(-0.5, 0.5, -0.5, 0.5, 0.0, LEVELS[L][0])
        k.finish('Bund_Corner%d' % L, ao=ao)


# ================================================================ the turbine hall front
def th_base(k, kind, x0=-0.5, x1=0.5, z_from=0.0, pitch=0.3333, dado=True):
    """the front's layers over x0..x1 (kinds that put their own work in the dado or the cladding skip those)"""
    k.rb(x0, x1, YF + 0.02, 0.5, z_from, WALL, 'cladG', ch=0.0, ink=False)
    if z_from < 0.6:
        k.rb(x0, x1, YF - 0.05, YF + 0.02, 0.0, 0.6, 'concD', ch=0.01, ink=False)
        Q.bar(k, x0, x1, YF - 0.065, YF - 0.04, 0.56, 0.62, 'concL', ch=0.006)
    if dado and z_from < 0.6:
        Q.corrugated(k, x0, x1, YF - 0.002, 0.62, 3.0, 'cladB', pitch=0.25, depth=0.03, face=-1, c2='cladBD')
    zc = max(3.08, z_from)
    if z_from < 3.08:
        k.rb(x0, x1, YF - 0.06, YF + 0.02, 3.0, 3.08, 'cladBD', ch=0.0, ink=False)
    if kind != 'louvre':
        Q.corrugated(k, x0, x1, YF - 0.002, zc, 9.12, 'cladW', pitch=pitch, depth=0.035, face=-1, c2='cladG')
    # the ribbon window band: a recessed pane behind its mullions and transom, flashings above and below
    k.rb(x0, x1, YF + 0.006, YF + 0.016, 9.12, 10.88, 'glassD', ch=0.0, ink=False)
    k.rb(x0, x1, YF - 0.07, YF + 0.02, 9.04, 9.12, 'cladG', ch=0.0, ink=False)
    k.rb(x0, x1, YF - 0.07, YF + 0.02, 10.88, 10.96, 'cladG', ch=0.0, ink=False)
    k.rb(x0, x1, YF - 0.02, YF + 0.003, 9.97, 10.03, 'steelL', ch=0.0, ink=False)
    n = max(1, int(round((x1 - x0) / 0.5)))
    for i in range(n):
        x = x0 + (i + 0.5) * (x1 - x0) / n
        k.rb(x - 0.025, x + 0.025, YF - 0.03, YF + 0.006, 9.12, 9.97, 'steelL', ch=0.0, ink=False)
        k.rb(x - 0.025, x + 0.025, YF - 0.03, YF + 0.006, 10.03, 10.88, 'steelL', ch=0.0, ink=False)
    Q.corrugated(k, x0, x1, YF - 0.002, 10.96, 14.6, 'cladW', pitch=pitch, depth=0.035, face=-1, c2='cladG')
    k.rb(x0, x1, YF - 0.05, YF + 0.02, 14.6, WALL, 'cladB', ch=0.01, ink=False)
    Q.bar(k, x0, x1, YF - 0.09, 0.5, WALL, WALL + 0.12, 'steelL', ch=0.01)


def th_module(k, kind, ao):
    k.begin()
    rnd = random.Random(hash(kind) % 1000)
    th_base(k, kind, dado=kind not in ('win', 'door'))
    if kind in ('win', 'door'):
        k.rb(-0.5, 0.5, YF - 0.012, YF + 0.02, 0.62, 3.0, 'cladB', ch=0.0, ink=False)
    if kind == 'win':
        Q.win(k, -0.36, 0.36, 1.0, 2.4, YF - 0.012, 0.12, 'steelL', 'glassD', sill='concL', reveal='cladG', mull=1, tran=0)
    elif kind == 'door':
        k.rb(-0.44, 0.44, YF - 0.04, YF - 0.012 + EMB, 0.16, 2.36, 'cladK', ch=0.0, ink=False)
        k.rb(-0.38, 0.38, YF - 0.075, YF - 0.045, 0.18, 2.2, 'cladBD', ch=0.012)
        k.rb(-0.2, 0.2, YF - 0.079, YF - 0.075 + EMB, 1.45, 1.95, 'glassD', ch=0.0, ink=False)
        Q.handle(k, 0.0, 1.05, YF - 0.075, 0.56, 'steelL', vertical=False)
        Q.bar(k, -0.38, 0.38, YF - 0.081, YF - 0.075 + EMB, 0.2, 0.32, 'steelL', ch=0.004)
        # the canopy on two hangers, the step, the door number and the exit sign
        k.prism([(YF - 0.9, 2.6), (YF - 0.012, 2.75), (YF - 0.012, 2.85), (YF - 0.9, 2.68)], -0.48, 0.48, 'cladG')
        for x in (-0.44, 0.44):
            k.tube([(x, YF - 0.85, 2.66), (x, YF + 0.01, 3.4)], 0.012, 'steelD', seg=4, ink=False)
        k.rb(-0.5, 0.5, YF - 0.75, YF - 0.05, 0.0, 0.15, 'concL', ch=0.02)
        k.wcol(-0.5, 0.5, YF - 0.75, YF - 0.05, 0.0, 0.15)
        k.rb(-0.2, 0.2, YF - 0.06, YF - 0.03, 2.4, 2.56, 'pipeG', ch=0.005, ink=False)
        X.drawing(k, [{'pts': [(-0.12, 2.42), (-0.09, 2.42), (-0.06, 2.48), (-0.03, 2.42), (0.0, 2.42), (-0.04, 2.5), (-0.03, 2.53), (-0.07, 2.53), (-0.1, 2.47)],
                       'c': 'paper', 'ink': False},
                      {'pts': N.circle(-0.05, 2.545, 0.013, n=6), 'c': 'paper', 'ink': False},
                      {'pts': Q.arrow_pts(0.09, 2.48, 0.11, 0.022, 1), 'c': 'paper', 'ink': False}], YF - 0.061)
        k.text('TH 04', 0.07, 0.3, YF - 0.016, 2.0, 'paper', face='y-', font='display')
    elif kind == 'col':
        k.rb(-0.2, 0.2, YF - 0.2, YF + 0.025, 0.6, WALL - 0.02, 'cladG', ch=0.02)
        for z in (3.04, 9.08, 10.92):
            Q.bar(k, -0.22, 0.22, YF - 0.215, YF - 0.19, z - 0.04, z + 0.04, 'cladBD', ch=0.006)
        k.tube([(0.33, YF - 0.12, WALL - 0.1), (0.33, YF - 0.12, 0.3), (0.33, YF - 0.3, 0.12)], 0.05, 'galv', seg=8, ink=False)
        for z in (2.0, 6.0, 12.0):
            k.rb(0.3, 0.36, YF - 0.12, YF + 0.004, z - 0.04, z + 0.04, 'galvD', ch=0.0, ink=False)
        # the bulkhead lamp (unlit by day) and the wall plate under it
        k.rb(-0.13, 0.13, YF - 0.22, YF - 0.2 + EMB, 3.9, 4.3, 'steelD', ch=0.01, ink=False)
        k.rb(-0.11, 0.11, YF - 0.32, YF - 0.22, 3.95, 4.25, 'steelD', ch=0.02)
        k.rb(-0.09, 0.09, YF - 0.33, YF - 0.32 + EMB, 3.98, 4.22, 'lens', ch=0.0, ink=False)
        for z in (4.04, 4.1, 4.16):
            k.rb(-0.085, 0.085, YF - 0.336, YF - 0.33 + EMB, z - 0.006, z + 0.006, 'steelD', ch=0.0, ink=False)
        k.rb(-0.12, 0.12, YF - 0.215, YF - 0.2 + EMB, 1.55, 1.85, 'paper', ch=0.004, ink=False)
        k.text('COL 7', 0.08, 0.0, YF - 0.218, 1.64, 'cladBD', face='y-', font='display', maxw=0.2)
    elif kind == 'louvre':
        k.rb(-0.5, 0.5, YF + 0.004, YF + 0.02, 3.08, 9.04, 'steelD', ch=0.0, ink=False)
        Q.corrugated(k, -0.5, 0.5, YF - 0.002, 6.1, 9.12, 'cladW', pitch=0.3333, depth=0.035, face=-1, c2='cladG')
        Q.corrugated(k, -0.5, 0.5, YF - 0.002, 3.08, 3.6, 'cladW', pitch=0.3333, depth=0.035, face=-1, c2='cladG')
        N.frame_bars(k, -0.46, 0.46, 3.66, 6.04, YF, 0.04, 0.06, 'cladG')
        for i in range(11):
            Q.slat(k, -0.42, 0.42, YF - 0.04, 3.8 + i * 0.2, 0.17, 0.012, 38, 'cladG')
    elif kind == 'pipe':
        for (x, z, r, c) in ((-0.22, 2.2, 0.11, 'pipeG'), (0.2, 1.7, 0.08, 'pipeB')):
            Q.pipe(k, [(x, YF + 0.02, z), (x, YF - 0.5, z), (x, YF - 0.5, -0.05)], r, c, flange_c=c, every=9.0, seg=8)
            Q.flange(k, (x, YF - 0.02, z), (0, 1, 0), r, 'steelD', t=0.04)
            k.rb(x - 0.18, x + 0.18, YF - 0.68, YF - 0.32, -0.08, 0.12, 'concL', ch=0.02)
        X.valve_wheel(k, -0.22, YF - 0.64, 1.0, 0.18, 'redP', hub='steelD', face='y-')
        k.tube([(-0.22, YF - 0.5, 1.0), (-0.22, YF - 0.62, 1.0)], 0.02, 'steelD', seg=6, ink=False)
        k.rb(-0.3, 0.3, YF - 0.05, YF - 0.025, 2.55, 2.75, 'paper', ch=0.004, ink=False)
        k.text('COOLING WATER', 0.06, 0.0, YF - 0.054, 2.62, 'pipeG', face='y-', font='cond', maxw=0.56)
        k.col(-0.4, 0.4, YF - 0.7, YF, 0.0, 2.4)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, WALL)
    k.finish({'plain': 'TH_A', 'win': 'TH_Win', 'door': 'TH_Door', 'col': 'TH_Col', 'louvre': 'TH_Louvre', 'pipe': 'TH_Pipe'}[kind], ao=ao)


def th_corner(k, ao):
    k.begin()
    k.rb(-0.5, 0.5, -0.5, 0.5, 0.0, WALL + 0.25, 'cladG', ch=0.03)
    k.rb(-0.52, 0.52, -0.52, 0.52, 0.0, 0.62, 'concD', ch=0.02)
    for z in (3.04, 9.08, 10.92, 14.6):
        Q.bar(k, -0.52, 0.52, -0.53, -0.5 + EMB, z - 0.04, z + 0.04, 'cladBD', ch=0.006)
    k.rb(-0.53, 0.53, -0.53, 0.53, WALL + 0.25, WALL + 0.37, 'steelL', ch=0.02)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, WALL)
    k.finish('TH_Corner', ao=ao)


def th_over(k, ao):
    """TH_Over [5, 1]: the front over the big doorway (over the portal's lintel at 5.2 m): the cladding and the
    window band, the station's name board with its logo"""
    k.begin()
    th_base(k, 'plain', -2.5, 2.5, z_from=5.2)
    yb = YF - 0.08
    k.rb(-2.3, 2.3, yb, YF - 0.04, 5.7, 8.7, 'paper', ch=0.02)
    N.frame_bars(k, -2.3, 2.3, 5.7, 8.7, yb, 0.06, 0.03, 'cladB')
    for x in (-1.9, 1.9):
        k.rb(x - 0.05, x + 0.05, YF - 0.04, YF + 0.004, 6.0, 8.4, 'steelD', ch=0.0, ink=False)
    X.drawing(k, [{'pts': N.circle(-1.55, 7.2, 0.5, n=24), 'c': 'cladB'},
                  {'pts': [(-1.95, 7.0), (-1.75, 7.12), (-1.55, 7.0), (-1.35, 7.12), (-1.15, 7.0), (-1.15, 6.9), (-1.35, 7.02), (-1.55, 6.9), (-1.75, 7.02), (-1.95, 6.9)],
                   'c': 'paper', 'ink': False},
                  {'pts': [(-1.95, 7.3), (-1.75, 7.42), (-1.55, 7.3), (-1.35, 7.42), (-1.15, 7.3), (-1.15, 7.2), (-1.35, 7.32), (-1.55, 7.2), (-1.75, 7.32), (-1.95, 7.2)],
                   'c': 'paper', 'ink': False},
                  {'pts': [(-1.62, 7.48), (-1.48, 7.48), (-1.4, 7.6), (-1.55, 7.66), (-1.7, 7.6)], 'c': 'hazY'}], yb - 0.004)
    k.text('KESTREL POINT', 0.42, 0.45, yb - 0.006, 7.42, 'cladBD', face='y-', font='display', maxw=2.7)
    k.text('POWER STATION', 0.24, 0.45, yb - 0.006, 6.86, 'cladB', face='y-', font='display', maxw=2.4)
    k.rb(-0.75, 1.65, yb - 0.004, yb + EMB, 6.48, 6.52, 'cladB', ch=0.0, ink=False)
    k.text('ELECTRICITY GENERATION', 0.11, 0.45, yb - 0.006, 6.1, 'cladK', face='y-', font='cond', maxw=2.4)
    # the back (the station's inside face over the doorway): plain cream panels with joints
    k.rb(-2.5, 2.5, 0.5, 0.52, 5.2, HALL - 0.02, 'hallC', ch=0.0, ink=False)
    for z in (7.4, 10.0, 12.6):
        Q.bar(k, -2.5, 2.5, 0.52, 0.532, z - 0.012, z + 0.012, 'concL', ch=0.003)
    k.finish('TH_Over', ao=ao)


def backdrop_th(k, ao, end=None):
    """Backdrop_TH: 24 m of the turbine hall front beyond the yard (pilasters every 6 m, louvres), its end returning
    back 30 m, the coping: the front's layers in long runs"""
    k.begin()
    x0, x1 = -12.0, 12.0
    k.rb(x0, x1, YF + 0.02, 0.5, 0.0, WALL, 'cladG', ch=0.0, ink=False)
    k.rb(x0, x1, YF - 0.05, YF + 0.02, 0.0, 0.6, 'concD', ch=0.01, ink=False)
    Q.bar(k, x0, x1, YF - 0.065, YF - 0.04, 0.56, 0.62, 'concL', ch=0.006)
    Q.corrugated(k, x0, x1, YF - 0.002, 0.62, 3.0, 'cladB', pitch=0.5, depth=0.03, face=-1, c2='cladBD')
    Q.bar(k, x0, x1, YF - 0.06, YF + 0.02, 3.0, 3.08, 'cladBD', ch=0.008)
    louv = [(-4.0, -2.0), (8.0, 9.0)]
    xs = [x0] + [v for d in louv for v in d] + [x1]
    for a, b in zip(xs[0::2], xs[1::2]):
        Q.corrugated(k, a, b, YF - 0.002, 3.08, 9.12, 'cladW', pitch=0.5, depth=0.035, face=-1, c2='cladG')
    for (a, b) in louv:
        k.rb(a, b, YF + 0.004, YF + 0.02, 3.08, 9.04, 'steelD', ch=0.0, ink=False)
        for j in range(16):
            Q.slat(k, a + 0.04, b - 0.04, YF - 0.04, 3.3 + j * 0.36, 0.28, 0.015, 38, 'cladG')
    k.rb(x0, x1, YF + 0.006, YF + 0.016, 9.12, 10.88, 'glassD', ch=0.0, ink=False)
    Q.bar(k, x0, x1, YF - 0.07, YF + 0.02, 9.04, 9.12, 'cladG', ch=0.008)
    Q.bar(k, x0, x1, YF - 0.07, YF + 0.02, 10.88, 10.96, 'cladG', ch=0.008)
    Q.bar(k, x0, x1, YF - 0.02, YF + 0.003, 9.97, 10.03, 'steelL', ch=0.004)
    for i in range(48):
        x = x0 + 0.25 + i * 0.5
        k.rb(x - 0.025, x + 0.025, YF - 0.03, YF + 0.006, 9.12, 10.88, 'steelL', ch=0.0, ink=False)
    Q.corrugated(k, x0, x1, YF - 0.002, 10.96, 14.6, 'cladW', pitch=0.5, depth=0.035, face=-1, c2='cladG')
    k.rb(x0, x1, YF - 0.05, YF + 0.02, 14.6, WALL, 'cladB', ch=0.01, ink=False)
    Q.bar(k, x0, x1, YF - 0.09, 0.5, WALL, WALL + 0.12, 'steelL', ch=0.01)
    for x in (-6.0, 0.0, 6.0):
        k.rb(x - 0.2, x + 0.2, YF - 0.2, YF + 0.03, 0.6, WALL - 0.02, 'cladG', ch=0.02)
        k.tube([(x + 0.33, YF - 0.12, WALL - 0.1), (x + 0.33, YF - 0.12, 0.3)], 0.05, 'galv', seg=6, ink=False)
    if end:
        xe = 12.0 if end == 'E' else -12.0
        k.rb(xe - 0.4, xe + 0.4, -0.5, 30.0, 0.0, WALL + 0.25, 'cladG', ch=0.03)
    k.finish('Backdrop_TH' + ('_' + end if end else ''), ao=ao)


# ================================================================ the reactor hall walls
def hall_base(k, x0=-0.5, x1=0.5, joints=(4.8, 7.4, 10.0, 12.6), z_top=HALL, pipes=True, tray=True, brackets=True):
    k.rb(x0, x1, HY + 0.02, 0.5, 0.0, z_top, 'hallC', ch=0.0, ink=False)
    k.rb(x0, x1, HY - 0.012, HY + 0.02, 0.0, 0.15, 'rubber', ch=0.0, ink=False)
    k.rb(x0, x1, HY - 0.006, HY + 0.02, 0.15, 2.2, 'hallG', ch=0.0, ink=False)
    k.rb(x0, x1, HY - 0.009, HY + 0.02, 2.2, 2.28, 'hallGD', ch=0.0, ink=False)
    for z in joints:
        if z < z_top - 0.1:
            k.rb(x0, x1, HY + 0.012, HY + 0.02, z - 0.012, z + 0.012, 'concL', ch=0.0, ink=False)
    # the runs along the wall (tray, cables, pipes) stop 3 mm short of the module's ends: the next module's run never
    # shares their faces (the kit's quantised positions would let the two overlap by a hair)
    r0, r1 = x0 + 0.003, x1 - 0.003
    if tray:
        # the cable tray on its brackets: a perforated pan, two rails, three cables
        k.rb(r0, r1, HY - 0.36, HY - 0.04, 5.6, 5.63, 'galv', ch=0.0, ink=False)
        for y in (HY - 0.36, HY - 0.07):
            k.rb(r0, r1, y, y + 0.03, 5.63, 5.74, 'galvD', ch=0.0, ink=False)
        for i, c in enumerate(('cableO', 'rubber', 'cableO')):
            k.tube([(r0, HY - 0.28 + i * 0.07, 5.66), (r1, HY - 0.28 + i * 0.07, 5.66)], 0.025, c, seg=4, ink=False)
        if brackets:
            k.rb((x0 + x1) / 2 - 0.03, (x0 + x1) / 2 + 0.03, HY - 0.38, HY + 0.03, 5.52, 5.6, 'steelD', ch=0.0, ink=False)
    if pipes:
        k.tube([(r0, HY - 0.2, 3.1), (r1, HY - 0.2, 3.1)], 0.1, 'pipeB', seg=8)
        k.tube([(r0, HY - 0.16, 3.5), (r1, HY - 0.16, 3.5)], 0.06, 'pipeG', seg=6, ink=False)
        xm = (x0 + x1) / 2
        k.tube([(xm - 0.025, HY - 0.2, 3.1), (xm + 0.025, HY - 0.2, 3.1)], 0.14, 'steelD', seg=8, ink=False)
        if brackets:
            k.rb(xm - 0.04, xm + 0.04, HY - 0.32, HY + 0.03, 2.94, 2.99, 'steelD', ch=0.0, ink=False)
            k.rb(xm - 0.04, xm + 0.04, HY - 0.24, HY + 0.03, 3.37, 3.42, 'steelD', ch=0.0, ink=False)


def bulkhead(k, x, z, w=0.3, h=0.1):
    """a bulkhead wall light on the hall wall: its steel body, the lit lens behind two guard bars"""
    k.rb(x - w, x + w, HY - 0.12, HY + 0.01, z - h, z + h, 'steelD', ch=0.01)
    k.rb(x - w + 0.04, x + w - 0.04, HY - 0.126, HY - 0.12 + 0.003, z - h + 0.03, z + h - 0.03, 'lampW', ch=0.0, ink=False)
    for zz in (z - h * 0.3, z + h * 0.3):
        k.rb(x - w + 0.02, x + w - 0.02, HY - 0.14, HY - 0.126, zz - 0.006, zz + 0.006, 'steelD', ch=0.0, ink=False)


def frame_board(k, x0, x1, z0, z1, yf, bg, rim):
    k.rb(x0, x1, yf - 0.02, yf + EMB, z0, z1, rim, ch=0.006)
    k.rb(x0 + 0.02, x1 - 0.02, yf - 0.024, yf - 0.02 + EMB, z0 + 0.02, z1 - 0.02, bg, ch=0.0, ink=False)
    return yf - 0.024


def hall_module(k, kind, ao, rot=0, name=None, span=1.0):
    """one metre of hall wall; rot=90 builds it turned with its face toward +X, the way the passages (theme.trail)
    place their modules, so the hall and the passages share one set (the hall's wall chooser turns them back)"""
    k.begin()
    if rot:
        k.push(0, 0, rot)
    x0, x1 = -0.5 * span, 0.5 * span
    if kind == 'end':
        hall_base(k, x0, x1, pipes=False, tray=False)
    elif kind == 'win':
        hall_base(k, x0, x1, joints=(4.8, 7.4, 10.0))
    elif kind == 'col':
        hall_base(k, x0, x1, brackets=False)
    else:
        hall_base(k, x0, x1)
    if kind == 'lit':
        bulkhead(k, 0.0, 2.75, w=0.34, h=0.16)
    if kind == 'win':
        k.rb(x0, x1, HY + 0.004, HY + 0.02, 11.7, 14.3, 'hallC', ch=0.0, ink=False)
        Q.win(k, -0.38, 0.38, 11.9, 14.1, HY + 0.004, 0.16, 'steelL', 'glassD', sill='concL', reveal='hallC', mull=0, tran=1)
    elif kind == 'col':
        F = HY - 0.1          # the stanchion stands behind the pipe runs (its face 0.1 m out)
        k.rb(-0.18, 0.18, F - 0.04, F, 0.05, HALL - 0.02, 'cladK')
        k.rb(-0.18, 0.18, HY - 0.04, HY + 0.04, 0.05, HALL - 0.02, 'cladK')
        k.rb(-0.014, 0.014, F - 0.01, HY - 0.035, 0.05, HALL - 0.02, 'cladK', ch=0.0)
        k.rb(-0.25, 0.25, F - 0.1, HY + 0.01, 0.0, 0.05, 'steelD', ch=0.01)
        for x in (-0.17, 0.17):
            k.cylr(x, F - 0.07, 0.05, 0.025, 0.04, 'steelL', seg=6, ink=False)
        for z in (0.5, 0.7, 0.9, 1.1):
            k.rb(-0.181, 0.181, F - 0.046, F - 0.04, z, z + 0.1, 'hazY' if z in (0.5, 0.9) else 'hazK', ch=0.0, ink=False)
        k.rb(-0.12, 0.12, F - 0.054, F - 0.046, 1.7, 1.9, 'paper', ch=0.0, ink=False)
        k.text('C7', 0.12, 0.0, F - 0.058, 1.74, 'cladK', face='y-', font='display')
        # a riser beside the stanchion: from its floor flange up into the roof void, collars, a valve and its wheel
        xr, yr = 0.34, F - 0.12
        k.cylr(xr, yr, 0.0, 0.14, 0.06, 'steelD', seg=6, ink=False)
        k.cylr(xr, yr, 0.06, 0.09, HALL - 0.12, 'pipeG', seg=6, ink=False)
        for z in (6.0, 11.0):
            k.cylr(xr, yr, z, 0.115, 0.06, 'steelL', seg=6, ink=False)
        k.cylr(xr, yr, 1.2, 0.13, 0.3, 'pipeB', seg=6, ink=False)
        k.cylr(xr, yr - 0.1, 1.35, 0.025, 0.2, 'steelD', seg=4, rot=(90, 0, 0), ink=False)
        X.ring(k, xr, yr - 0.32, 1.35, 0.12, 0.014, 'redP', seg=8, tseg=3, rot=(90, 0, 0))
    elif kind == 'door':
        k.rb(-0.48, 0.48, HY - 0.05, HY - 0.006, 0.15, 2.62, 'cladK', ch=0.01)
        k.rb(-0.4, 0.4, HY - 0.08, HY - 0.05, 0.16, 2.42, 'cladB', ch=0.012)
        k.rb(-0.16, 0.16, HY - 0.084, HY - 0.08 + EMB, 1.55, 2.05, 'glassD', ch=0.0, ink=False)
        Q.handle(k, 0.0, 1.05, HY - 0.08, 0.5, 'steelL', vertical=False)
        Q.bar(k, -0.4, 0.4, HY - 0.086, HY - 0.08 + EMB, 0.18, 0.3, 'steelL', ch=0.004)
        yb = frame_board(k, -0.38, 0.38, 2.78, 3.38, HY - 0.006, 'paper', 'magP')
        Q.trefoil(k, -0.24, 3.08, yb - 0.001, 0.11)
        k.text('CONTROLLED', 0.07, 0.08, yb - 0.004, 3.14, 'magP', face='y-', font='display', maxw=0.4)
        k.text('AREA', 0.07, 0.08, yb - 0.004, 3.0, 'magP', face='y-', font='display', maxw=0.4)
        k.text('AIRLOCK 2', 0.04, 0.08, yb - 0.004, 2.88, 'ink', face='y-', font='cond', maxw=0.4)
        k.rb(-0.08, 0.08, HY - 0.1, HY - 0.006, 2.7, 2.76, 'steelD', ch=0.0, ink=False)
        bulkhead(k, 0.0, 3.75)
    elif kind == 'sign':
        # the fire point: extinguishers on their board, the call point, the emergency phone
        yb = frame_board(k, -0.42, 0.42, 0.8, 1.8, HY - 0.006, 'redP', 'redD')
        for x in (-0.2, 0.2):
            k.cylr(x, HY - 0.16, 0.95, 0.08, 0.58, 'redP', seg=8)
            k.cylr(x, HY - 0.16, 1.53, 0.035, 0.05, 'hazK', seg=6, ink=False)
            k.tube([(x + 0.04, HY - 0.16, 1.57), (x + 0.1, HY - 0.2, 1.45), (x + 0.09, HY - 0.22, 1.2)], 0.012, 'rubber', seg=4, ink=False)
        yb2 = frame_board(k, -0.3, 0.3, 1.95, 2.25, HY - 0.006, 'paper', 'redP')
        k.text('FIRE POINT', 0.1, 0.0, yb2 - 0.004, 2.05, 'redP', face='y-', font='display', maxw=0.52)
        yb3 = frame_board(k, -0.42, 0.42, 3.9, 4.75, HY - 0.006, 'hazY', 'hazK')
        Q.trefoil(k, -0.22, 4.32, yb3 - 0.001, 0.16, bg='hazY')
        k.text('RADIATION', 0.08, 0.14, yb3 - 0.004, 4.4, 'ink', face='y-', font='display', maxw=0.44)
        k.text('HAZARD', 0.08, 0.14, yb3 - 0.004, 4.26, 'ink', face='y-', font='display', maxw=0.44)
        k.text('DOSE RATE 10 uSv/h', 0.035, 0.14, yb3 - 0.004, 4.12, 'ink', face='y-', font='cond', maxw=0.44)
        bulkhead(k, 0.0, 2.62)
    elif kind == 'duct':
        k.rb(-0.36, 0.36, HY - 0.5, HY + 0.03, 6.2, HALL - 0.01, 'galv', ch=0.02)
        for z in (7.5, 9.5, 11.5, 13.5):
            Q.bar(k, -0.38, 0.38, HY - 0.52, HY + 0.025, z - 0.03, z + 0.03, 'galvD', ch=0.006)
        k.rb(-0.3, 0.3, HY - 0.505, HY - 0.5 + EMB, 6.4, 7.2, 'steelD', ch=0.0, ink=False)
        for i in range(7):
            Q.slat(k, -0.28, 0.28, HY - 0.515, 6.47 + i * 0.105, 0.08, 0.008, 40, 'galv')
        k.rb(-0.33, 0.33, HY - 0.46, HY + 0.03, 6.1, 6.2, 'steelD', ch=0.01)
    k.col(-0.5 * span, 0.5 * span, -0.5, 0.5, 0.0, HALL)
    if rot:
        k.pop()
    k.finish(name or {'plain': 'Hall_A', 'win': 'Hall_Win', 'col': 'Hall_Col', 'door': 'Hall_Door', 'sign': 'Hall_Sign', 'duct': 'Hall_Duct',
                      'end': 'Hall_End', 'lit': 'Hall_Lit'}[kind], ao=ao)


def hall_corner(k, ao):
    k.begin()
    # the cell behind both walls' faces (they meet at the inner corner 0.42 m out from the cell's middle)
    F = -HY
    k.rb(-0.5, 0.5, -F, 0.5, 0.0, HALL, 'hallC', ch=0.0, ink=False)
    k.rb(-0.5, F, -0.5, -F, 0.0, HALL, 'hallC', ch=0.0, ink=False)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, HALL)
    k.finish('Hall_Corner', ao=ao)


def hall_over(k, ao):
    """Hall_Over [5, 1]: the hall wall over a gateway portal (from its lintel at 5.2 m to the roof), both faces"""
    k.begin()
    hall_base(k, -2.5, 2.5, pipes=False, tray=False)
    k.rb(-2.5, 2.5, 0.5, 0.52, 5.2, HALL - 0.02, 'hallC', ch=0.0, ink=False)
    yb = frame_board(k, -1.2, 1.2, 6.2, 7.0, HY + 0.02, 'paper', 'cladB')
    k.text('REACTOR HALL', 0.3, 0.0, yb - 0.004, 6.44, 'cladB', face='y-', font='display', maxw=2.2)
    yb = frame_board(k, -1.2, 1.2, 6.2, 7.0, 0.52 - 0.02 + 0.044, 'paper', 'cladB')
    k.finish('Hall_Over', ao=ao)


def hall_lamp(k, ao):
    """HallLamp: hangs from the roof (its origin on the ceiling): an 8 m run of the roof girder line across the hall,
    a high-bay lamp under it on its drop rod (a ribbed reflector over a small lens)"""
    k.begin()
    E = 3.9    # the girder stops 0.1 m into the wall cell at each end of the hall (never in a wall module's plane)
    k.rb(-E, E, -0.16, 0.16, -0.04, -0.006, 'cladK', ch=0.0, ink=False)
    k.rb(-E, E, -0.16, 0.16, -0.62, -0.58, 'cladK', ch=0.0, ink=False)
    k.rb(-E, E, -0.012, 0.012, -0.58, -0.04, 'cladK', ch=0.0, ink=False)
    for x in (-2.0, 2.0):
        k.rb(x - 0.006, x + 0.006, -0.15, 0.15, -0.575, -0.045, 'cladK', ch=0.0, ink=False)
    k.tube([(0.0, 0.0, -0.62), (0.0, 0.0, -1.3)], 0.016, 'steelD', seg=6, ink=False)
    k.rb(-0.11, 0.11, -0.11, 0.11, -1.5, -1.3, 'steelD', ch=0.0, ink=False)
    k.lathe([(0.15, -1.5), (0.36, -1.84), (0.33, -1.86), (0.13, -1.53)], 'galv', seg=10)
    k.cylr(0.0, 0.0, -1.85, 0.27, 0.01, 'lampW', seg=10, ink=False)
    for i in range(6):
        a = i / 6 * 2 * math.pi + 0.26
        k.tube([(math.cos(a) * 0.16, math.sin(a) * 0.16, -1.52), (math.cos(a) * 0.36, math.sin(a) * 0.36, -1.82)], 0.007, 'galvD', seg=3, ink=False)
    k.finish('HallLamp', ao=False)


def crane_runway(k, ao):
    """Crane_Runway: 60 m of the bridge crane's runway girder along a hall wall (on brackets off the stanchions every
    6 m), the rail on top, the conductor bar under (placed by the theme on both long walls)"""
    k.begin()
    L = 30.0
    Q.bar(k, -L, L, -0.62, -0.3, 11.0, 11.05, 'machYD', ch=0.006)
    Q.bar(k, -L, L, -0.62, -0.3, 11.65, 11.7, 'machYD', ch=0.006)
    k.rb(-L, L, -0.475, -0.445, 11.05, 11.65, 'machYD', ch=0.0, ink=False)
    k.rb(-L, L, -0.5, -0.42, 11.7, 11.8, 'steelD', ch=0.01, ink=False)
    k.rb(-L, L, -0.21, -0.19, 10.85, 10.95, 'steelD', ch=0.0, ink=False)
    for i in range(11):
        x = -L + 3.0 + i * 6.0
        k.prism([(-0.02, 9.8), (-0.02, 10.99), (-0.6, 10.99), (-0.6, 10.7)], x - 0.012, x + 0.012, 'machYD', ink=False)
        k.rb(x - 0.15, x + 0.15, -0.62, -0.3, 10.97, 10.996, 'steelD', ch=0.0, ink=False)
    k.finish('Crane_Runway', ao=False)


# ================================================================ the gateway, the passages, the exit
def gate(k, ao):
    """GateFrame (half width 2.5): a concrete portal (jambs and a lintel to 5.2 m) with a steel liner, chevrons on
    the jambs, the door track over the opening, the AUTHORISED PERSONNEL board both ways, bulkhead lamps (unlit);
    GateShutter: a steel roller shutter (slats, the bottom rail, a handle)"""
    k.begin()
    for s in (-1, 1):
        a, b = sorted((s * 1.5, s * 2.5))
        k.rb(a, b, -0.5, 0.5, 0.0, 5.2, 'concL', ch=0.04)
        xi = s * 1.5
        k.rb(*sorted((xi, xi - s * 0.08)), -0.42, 0.42, 0.0, 4.62, 'steelD', ch=0.01)
        for yf, face in ((-0.5, -1), (0.5, 1)):
            xa, xb = sorted((s * 1.55, s * 2.15))
            X.hazard(k, xa, xb, 0.1, 1.4, yf, 'hazY', 'hazK', n=4, face=face)
    k.rb(-1.5, 1.5, -0.5, 0.5, 4.62, 5.2, 'concL', ch=0.03)
    k.rb(-1.42, 1.42, -0.42, 0.42, 4.54, 4.62, 'steelD', ch=0.0, ink=False)
    k.rb(-1.6, 1.6, 0.2, 0.36, 4.66, 4.98, 'steelD', ch=0.01)
    for yf, face, fs in ((-0.5, -1, 'y-'), (0.5, 1, 'y+')):
        s = face
        yb = yf + s * 0.02
        k.rb(-1.0, 1.0, *sorted((yf, yf + s * 0.02)), 4.7, 5.08, 'paper', ch=0.006)
        k.text('AUTHORISED PERSONNEL ONLY', 0.12, 0.0, yb + s * 0.003, 4.83, 'cladBD', face=fs, font='display', maxw=1.8)
        for x in (-2.0, 2.0):
            k.rb(x - 0.11, x + 0.11, *sorted((yf, yf + s * 0.1)), 4.0, 4.3, 'steelD', ch=0.02)
            k.rb(x - 0.09, x + 0.09, *sorted((yf + s * 0.1, yf + s * 0.11)), 4.03, 4.27, 'lens', ch=0.0, ink=False)
    k.col(-2.5, -1.5, -0.5, 0.5, 0.0, 5.2)
    k.col(1.5, 2.5, -0.5, 0.5, 0.0, 5.2)
    k.finish('GateFrame', ao=ao)
    k.begin()
    for i in range(18):
        z = 0.06 + i * 0.25
        Q.bar(k, -1.5, 1.5, -0.05, 0.05, z, z + 0.235, 'galv' if i % 2 else 'steelL', ch=0.02, ink=False)
    Q.bar(k, -1.49, 1.49, -0.07, 0.07, 0.0, 0.08, 'hazK', ch=0.01, ink=False)
    for x in (-1.0, 1.0):
        Q.handle(k, x, 0.5, -0.05, 0.22, 'steelD', vertical=False)
    obj = k.finish('GateShutter', ao=False)
    from kit_base import shutter_hull
    shutter_hull(k.pal, obj, h=4.56)
    k.tris[k.prefix + 'GateShutter'] = sum(len(p.vertices) - 2 for p in obj.data.polygons)


def trail(k, ao):
    # the passages use the hall's own modules (built turned for them, see hall_module); only the run's end differs
    hall_module(k, 'end', ao, rot=90, name='TrailEnd', span=0.97)


def hatch(k, ao):
    """the exit: the hatch down to the cable tunnel in the floor: a steel kerb with chevrons, a chequer-plate lid in two
    leaves with lifting handles, the stencil"""
    k.begin()
    k.rb(-1.3, 1.3, -1.0, 1.0, 0.0, 0.1, 'steelD', ch=0.02)
    for (x0, x1, y0, y1) in ((-1.3, 1.3, -1.0, -0.84), (-1.3, 1.3, 0.84, 1.0), (-1.3, -1.14, -0.84, 0.84), (1.14, 1.3, -0.84, 0.84)):
        k.rb(x0 + 0.004, x1 - 0.004, y0 + 0.004, y1 - 0.004, 0.1, 0.104, 'hazY', ch=0.0, ink=False)
    for s in (-1, 1):
        a, b = sorted((s * 0.02, s * 1.1))
        k.rb(a, b, -0.82, 0.82, 0.1, 0.14, 'steel', ch=0.01)
        for i in range(7):
            y = -0.7 + i * 0.23
            k.rb(a + 0.06, b - 0.06, y - 0.02, y + 0.02, 0.14, 0.146, 'steelL', ch=0.0, ink=False)
        X.ring(k, s * 0.55, 0.62, 0.16, 0.05, 0.01, 'galv', seg=8, tseg=3)
    k.text('CABLE TUNNEL', 0.11, 0.0, -0.72, 0.15, 'hazY', face='up', font='display')
    k.finish('Hatch', ao=ao)


def stand(k, ao):
    """the stand: a yellow tool trolley (two shelves, corner posts, castors, a handle)"""
    k.begin()
    for (x, y) in ((-0.55, -0.25), (0.55, -0.25), (-0.55, 0.25), (0.55, 0.25)):
        k.rb(x - 0.02, x + 0.02, y - 0.02, y + 0.02, 0.12, 0.95, 'machY', ch=0.004)
        k.cylr(x, y - 0.03, 0.06, 0.06, 0.04, 'rubber', seg=8, rot=(90, 0, 0), ink=False)
    for z in (0.3, 0.92):
        k.rb(-0.6, 0.6, -0.3, 0.3, z, z + 0.04, 'machY', ch=0.008)
    k.tube([(0.6, -0.2, 0.96), (0.74, -0.2, 1.05), (0.74, 0.2, 1.05), (0.6, 0.2, 0.96)], 0.016, 'steelD', seg=6, ink=False)
    k.col(-0.65, 0.65, -0.32, 0.32, 0.0, 1.0)
    k.finish('Stand', ao=ao)


# ================================================================ outdoor planting, lamps
def tree(k, rnd, x, y, h, r):
    """a broadleaf tree: a crooked trunk with its root flare, three limbs forking off it, and a domed crown of lobed
    leaf masses (a ring of them round the limb ends and a cap on top: never a flat table)"""
    top = (x + rnd.uniform(-0.2, 0.2), y + rnd.uniform(-0.2, 0.2), h * 0.55)
    k.tube([(x, y, -0.05), (x + 0.08, y - 0.05, h * 0.25), top], 0.17, 'bark', seg=7, r1=0.1)
    fl = []
    for i in range(10):
        a = i / 10 * 2 * math.pi
        fl.append((x + math.cos(a) * 0.36, y + math.sin(a) * 0.36, -0.02))
        fl.append((x + math.cos(a + 0.3) * 0.17, y + math.sin(a + 0.3) * 0.17, 0.4))
    k.hullp(fl, 'bark')
    ends = []
    for i in range(3):
        a = i / 3 * 2 * math.pi + rnd.uniform(-0.3, 0.3)
        e = (top[0] + math.cos(a) * r * 0.55, top[1] + math.sin(a) * r * 0.55, h * 0.72)
        k.tube([(top[0], top[1], top[2] - 0.2), e], 0.09, 'bark', seg=5, r1=0.04, ink=False)
        ends.append(e)
    cols = ('leafL', 'leaf', 'leafD')
    for i in range(6):
        a = i / 6 * 2 * math.pi + rnd.uniform(-0.2, 0.2)
        c = (top[0] + math.cos(a) * r * 0.62, top[1] + math.sin(a) * r * 0.62, h * 0.7 + rnd.uniform(-0.2, 0.3))
        N.leafy(k, rnd, c, r * rnd.uniform(0.42, 0.5), cols, lobes=3, n=8)
    for i in range(3):
        a = i / 3 * 2 * math.pi + 0.5
        N.leafy(k, rnd, (top[0] + math.cos(a) * r * 0.25, top[1] + math.sin(a) * r * 0.25, h * 0.86), r * 0.5, cols, lobes=3, n=8)
    N.leafy(k, rnd, (top[0], top[1], h * 0.98), r * 0.42, cols, lobes=3, n=8)



def plants(k, ao):
    for v, name in enumerate(('Shrubs_A', 'Shrubs_B')):  # two clumps (each placed turned four ways)
        k.begin()
        rnd = random.Random(7100 + v)
        spots = [(-0.5, -0.2, 0.55), (0.45, 0.3, 0.5), (-0.1, 0.55, 0.42)] if v == 0 else [(0.0, 0.0, 0.62), (-0.6, -0.5, 0.4), (0.6, -0.45, 0.38)]
        for (x, y, r) in spots:
            N.leafy(k, rnd, (x, y, r * 0.75), r, ('leafL', 'leaf', 'leafD'), lobes=4, n=9, ink=True)
        for i in range(3):
            Q.tussock(k, rnd, rnd.uniform(-0.8, 0.8), rnd.uniform(-0.8, 0.8), 0.0, 0.16, 0.2, GRASS, n=6)
        k.col(-0.8, 0.8, -0.8, 0.8, 0.0, 1.0)
        k.finish(name, ao=ao)
    for v, name in enumerate(('Tree_A',)):
        k.begin()
        rnd = random.Random(7200 + v)
        tree(k, rnd, 0.0, 0.0, 6.8, 2.4)
        k.col(-0.3, 0.3, -0.3, 0.3, 0.0, 3.0)
        k.finish(name, ao=ao)
    # LampMast [1, 1]: a floodlight mast: a tapered pole on its base, a head frame with three floods (unlit by day)
    k.begin()
    k.rb(-0.35, 0.35, -0.35, 0.35, -0.05, 0.3, 'concL', ch=0.03)
    k.cylr(0.0, 0.0, 0.26, 0.12, 11.54, 'galv', seg=10, r2=0.07)
    k.rb(-0.14, 0.14, -0.14, 0.14, 0.3, 0.42, 'galvD', ch=0.01, ink=False)
    k.rb(-0.07, 0.07, -0.17, -0.11, 1.2, 1.6, 'galvD', ch=0.01, ink=False)
    k.rb(-0.75, 0.75, -0.05, 0.05, 11.6, 11.7, 'galvD', ch=0.01)
    for x in (-0.55, 0.0, 0.55):
        k.rbr(x, -0.18, 11.45, 0.42, 0.18, 0.32, 'steelD', rot=(-25, 0, 0), ch=0.02)
        k.rbr(x, -0.27, 11.42, 0.36, 0.01, 0.26, 'lens', rot=(-25, 0, 0), ch=0.0, ink=False)
    k.col(-0.3, 0.3, -0.3, 0.3, 0.0, 6.0)
    k.finish('LampMast', ao=ao)


# ================================================================ the backdrop
def cooling_tower(k, ao):
    """Cooling_Tower: a natural-draught cooling tower 115 m tall: the hyperbolic shell (weather streaks running down
    it, the darker rim), the ring of raking legs, the dark packing seen between them, the pond wall"""
    k.begin()
    H, zt, a, b = 115.0, 89.7, 24.0, 56.9

    def r(z):
        return a * math.sqrt(1 + ((z - zt) / b) ** 2)
    n = 32
    zs = [8.0, 14.0, 22.0, 32.0, 44.0, 56.0, 68.0, 78.0, 86.0, 92.0, 98.0, 104.0, 109.0, 113.0, H]
    rings = [(z, [(math.cos(i / n * 2 * math.pi) * r(z), math.sin(i / n * 2 * math.pi) * r(z)) for i in range(n)]) for z in zs]
    rr = random.Random(651)
    streak = [rr.random() for _ in range(n)]

    def col(zm, i):
        if i < 0:
            return 'concD'
        if zm > 110.0:
            return 'concD'
        if streak[i] < 0.28 and zm > 30:
            return 'concS'
        if zm < 18:
            return 'conc'
        return 'ctow'
    N.loft_rings(k, rings, col, ink=False, cap_top=False, by_col=True)
    inner = [(z, [(math.cos(i / n * 2 * math.pi) * (r(z) - 0.6), math.sin(i / n * 2 * math.pi) * (r(z) - 0.6)) for i in range(n)]) for z in (H - 8.0, H - 0.05)]
    N.loft_rings(k, inner, lambda zm, i=0: 'concD', ink=False, cap_top=False, by_col=True)
    rb0 = r(8.0)
    for i in range(36):
        a0 = i / 36 * 2 * math.pi
        for d in (-1, 1):
            a1 = a0 + d * 2 * math.pi / 72
            k.tube([(math.cos(a0) * (rb0 + 0.6), math.sin(a0) * (rb0 + 0.6), 0.0), (math.cos(a1) * rb0, math.sin(a1) * rb0, 8.3)], 0.45, 'conc', seg=4, ink=False)
    k.lathe([(rb0 - 2.0, 0.0), (rb0 - 2.0, 8.2), (0.0, 8.2)], 'steelD', seg=24, ink=False)
    k.lathe([(rb0 + 1.6, -0.2), (rb0 + 1.6, 1.2), (rb0 + 1.0, 1.2), (rb0 + 1.0, -0.2)], 'concL', seg=32, ink=False)
    k.finish('Cooling_Tower', ao=False)


def plume(k, ao):
    """Plume: the steam rising off a tower (a stack of soft lumpy puffs drifting downwind, lit from above)"""
    k.begin()
    rnd = random.Random(652)

    def colf(f):
        z = f.normal.z
        return 'white' if z > 0.3 else ('paper' if z > -0.35 else 'cladW')
    for i in range(22):
        t = i / 21
        cx, cy, cz = t * t * 46.0 + rnd.uniform(-5, 5), rnd.uniform(-7, 7), 4 + t * 78
        R = 13 + t * 15 + rnd.uniform(-3, 3)
        pts = []
        for j in range(5):
            v = -0.85 + j * 0.425
            for m in range(8):
                u = m / 8 * 2 * math.pi + j * 0.39
                s = math.sqrt(1 - v * v)
                q = rnd.uniform(0.9, 1.04)
                pts.append((cx + math.cos(u) * s * R * q, cy + math.sin(u) * s * R * q, cz + v * R * 0.7 * q))
        pts += [(cx, cy, cz + R * 0.72), (cx, cy, cz - R * 0.7)]
        k.hullp(pts, colf, ink=False)
    k.finish('Plume', ao=False)


def reactor_block(k, ao):
    """Reactor_Block: the reactor building's upper storeys over the hall (seen over the turbine hall from the yard):
    from the station roof at 15 m to 38 m: profiled cladding bands, a blue crown, louvre banks, the charge-hall window
    strip, the lift and stair tower, the roof plant"""
    k.begin()
    W, D, z0, z1 = 28.0, 22.0, 15.0, 38.0
    k.rb(-W, W, -D, D, z0, z1, 'cladW', ch=0.1, ink=True)
    for (yf, face, xa, xb) in ((-D, -1, -W, W), (D, 1, -W, W)):
        s = face
        k.rb(xa, xb, *sorted((yf, yf + s * 0.08)), 31.0, 35.0, 'cladB', ch=0.02, ink=False)
        k.rb(xa, xb, *sorted((yf, yf + s * 0.06)), 22.0, 23.6, 'glassD', ch=0.0, ink=False)
        for i in range(28):
            x = xa + 1.0 + i * 2.0
            k.rb(x - 0.08, x + 0.08, *sorted((yf + s * 0.06, yf + s * 0.12)), 22.0, 23.6, 'steelL', ch=0.0, ink=False)
        for i in range(14):
            x = xa + 2.0 + i * 4.0
            k.rb(x - 0.06, x + 0.06, *sorted((yf + s * 0.02, yf + s * 0.1)), 15.0, 21.8, 'cladG', ch=0.0, ink=False)
            k.rb(x - 0.06, x + 0.06, *sorted((yf + s * 0.02, yf + s * 0.1)), 23.8, 30.8, 'cladG', ch=0.0, ink=False)
        for x in (-18.0, -10.0, 10.0, 18.0):
            k.rb(x - 2.0, x + 2.0, *sorted((yf + s * 0.1, yf + s * 0.14)), 26.0, 28.4, 'steelD', ch=0.02, ink=False)
            for j in range(6):
                k.rb(x - 1.95, x + 1.95, *sorted((yf + s * 0.14, yf + s * 0.24)), 26.1 + j * 0.38, 26.3 + j * 0.38, 'cladG', ch=0.0, ink=False)
    for (xf, face) in ((-W, -1), (W, 1)):
        s = face
        k.rb(*sorted((xf, xf + s * 0.08)), -D, D, 31.0, 35.0, 'cladB', ch=0.02, ink=False)
        k.rb(*sorted((xf, xf + s * 0.06)), -D, D, 22.0, 23.6, 'glassD', ch=0.0, ink=False)
    k.rb(-W - 0.3, W + 0.3, -D - 0.3, D + 0.3, z1, z1 + 0.5, 'steelL', ch=0.08)
    k.rb(W - 10.0, W + 1.5, -D - 1.5, -D + 7.0, z0 - 0.5, z1 + 6.0, 'cladG', ch=0.1)
    k.rb(W - 10.2, W + 1.7, -D - 1.7, -D + 7.2, z1 + 6.0, z1 + 6.4, 'steelL', ch=0.05)
    for i in range(5):
        k.rb(W - 6.0 - 0.6, W - 6.0 + 0.6, -D - 1.56, -D - 1.5, z0 + 3.0 + i * 4.0, z0 + 4.2 + i * 4.0, 'glassD', ch=0.0, ink=False)
    for (x, y) in ((-16.0, -8.0), (-6.0, 6.0), (8.0, -10.0)):
        k.rb(x - 3.0, x + 3.0, y - 2.0, y + 2.0, z1 + 0.5, z1 + 3.5, 'cladG', ch=0.06)
        k.cylr(x, y, z1 + 3.5, 1.2, 1.8, 'galv', seg=12)
    k.text('REACTOR 1', 2.2, -8.0, -D - 0.085, 31.8, 'paper', face='y-', font='display', maxw=24.0)
    k.finish('Reactor_Block', ao=False)


def stack(k, ao):
    """Stack: the ventilation stack: a tapering concrete shaft 85 m tall, two access platforms with their railings,
    red and white bands at the top, the aviation lamps (unlit by day)"""
    k.begin()
    k.lathe([(4.2, 0.0), (3.6, 1.0), (3.4, 70.0), (2.9, 85.0), (2.6, 85.0), (2.6, 80.0)], lambda i: 'concL' if i < 3 else 'conc', seg=18)
    for (z0, c) in ((76.0, 'redP'), (79.0, 'cladW'), (82.0, 'redP')):
        k.lathe([(3.2 - (z0 - 70) * 0.033 + 0.02, z0), (3.2 - (z0 + 3 - 70) * 0.033 + 0.02, z0 + 3.0)], c, seg=18, ink=False, caps=False)
    for z in (40.0, 74.0):
        rz = 3.4 - max(0.0, z - 70) * 0.033
        k.lathe([(rz + 1.4, z), (rz + 1.4, z + 0.3), (rz - 0.1, z + 0.3), (rz - 0.1, z)], 'galvD', seg=18)
        for i in range(18):
            a = i / 18 * 2 * math.pi
            k.tube([(math.cos(a) * (rz + 1.35), math.sin(a) * (rz + 1.35), z + 0.3), (math.cos(a) * (rz + 1.35), math.sin(a) * (rz + 1.35), z + 1.4)], 0.03, 'galv', seg=3, ink=False)
        k.lathe([(rz + 1.37, z + 1.35), (rz + 1.37, z + 1.42), (rz + 1.31, z + 1.42), (rz + 1.31, z + 1.35)], 'galv', seg=18, ink=False)
    for a in (0.3, 2.4, 4.5):
        k.cylr(math.cos(a) * 2.95, math.sin(a) * 2.95, 84.5, 0.25, 0.4, 'redD', seg=8, ink=False)
    k.finish('Stack', ao=False)


def admin_block(k, ao):
    """Admin_Block: the station's three-storey office block (window bands, the entrance canopy, roof plant)"""
    k.begin()
    W, D = 18.0, 7.0
    k.rb(-W, W, -D, D, 0.0, 11.0, 'concW', ch=0.06)
    for i in range(3):
        z = 1.2 + i * 3.4
        for (yf, s) in ((-D, -1), (D, 1)):
            k.rb(-W + 0.6, W - 0.6, *sorted((yf, yf + s * 0.04)), z, z + 1.7, 'glassD', ch=0.0, ink=False)
            for j in range(10):
                x = -W + 0.6 + j * (2 * W - 1.2) / 9
                k.rb(x - 0.05, x + 0.05, *sorted((yf + s * 0.04, yf + s * 0.1)), z, z + 1.7, 'steelL', ch=0.0, ink=False)
            k.rb(-W + 0.5, W - 0.5, *sorted((yf, yf + s * 0.2)), z - 0.1, z, 'concL', ch=0.02, ink=False)
    k.rb(-W - 0.2, W + 0.2, -D - 0.2, D + 0.2, 11.0, 11.6, 'cladB', ch=0.04)
    k.rb(-4.0, 4.0, -D - 4.0, -D, 3.2, 3.5, 'cladG', ch=0.04)
    for x in (-3.6, 3.6):
        k.cylr(x, -D - 3.6, 0.0, 0.12, 3.2, 'steelL', seg=8)
    k.rb(6.0, 12.0, -3.0, 3.0, 11.6, 13.4, 'cladG', ch=0.05)
    k.finish('Admin_Block', ao=False)


def pylon(k, ao):
    """Pylon: a 400 kV lattice tower (tapered legs, bracing, three cross-arms, insulator strings); Line_Span: the six
    conductors and the earth wire sagging 110 m to the next tower (along -Y)"""
    k.begin()
    top = 46.0

    def leg(z):
        return 4.0 - (z / top) * 3.2
    for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        k.tube([(sx * leg(0), sy * leg(0), 0.0), (sx * leg(top), sy * leg(top), top)], 0.12, 'galvD', seg=4, ink=False)
    for i in range(9):
        z0, z1 = i * top / 9, (i + 1) * top / 9
        for (ax, ay, bx, by) in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
            k.tube([(ax * leg(z0), ay * leg(z0), z0), (bx * leg(z1), by * leg(z1), z1)], 0.05, 'galvD', seg=3, ink=False)
    for (z, w) in ((30.0, 8.0), (37.0, 9.0), (44.0, 7.5)):
        k.tube([(-w, 0.0, z), (w, 0.0, z)], 0.18, 'galvD', seg=4, ink=False)
        k.tube([(-w, 0.0, z), (0.0, 0.0, z + 2.5), (w, 0.0, z)], 0.06, 'galvD', seg=3, ink=False)
        for x in (-w + 0.4, w - 0.4):
            k.tube([(x, 0.0, z), (x, 0.0, z - 3.0)], 0.12, 'porcel', seg=6, ink=False)
    k.tube([(0.0, 0.0, top), (0.0, 0.0, top + 3.0)], 0.1, 'galvD', seg=4, ink=False)
    k.finish('Pylon', ao=False)
    k.begin()
    for (z, w) in ((27.0, 7.6), (34.0, 8.6), (41.0, 7.1)):
        for x in (-w, w):
            k.rope((x, 0.0, z), (x, -110.0, z), 5.0, 0.05, 'rubber', n=10, seg=3)
    k.rope((0.0, 0.0, 49.0), (0.0, -110.0, 49.0), 3.5, 0.03, 'rubber', n=10, seg=3)
    k.finish('Line_Span', ao=False)


def perim_fence(k, ao):
    """Perim_Fence: 12 m of the outer double security fence (welded mesh panels on posts with cranked tops and
    razor coils, the inner fence 4 m behind it), a lighting column"""
    k.begin()
    for y in (0.0, 4.0):
        for i in range(5):
            x = -6.0 + i * 3.0
            k.rb(x - 0.05, x + 0.05, y - 0.05, y + 0.05, 0.0, 3.4, 'galvD', ch=0.006, ink=False)
            k.tube([(x, y, 3.4), (x, y - 0.5, 3.8)], 0.03, 'galvD', seg=4, ink=False)
        for i in range(24):
            x = -6.0 + (i + 0.5) * 0.5
            k.rb(x - 0.006, x + 0.006, y - 0.006, y + 0.006, 0.05, 3.3, 'galv', ch=0.0, ink=False)
        for z in (0.1, 1.2, 2.3, 3.3):
            k.rb(-6.0, 6.0, y + 0.006, y + 0.018, z - 0.006, z + 0.006, 'galv', ch=0.0, ink=False)
        k.tube([(-6.0, y - 0.3, 3.75), (6.0, y - 0.3, 3.75)], 0.18, 'galv', seg=5, ink=False)
    k.cylr(5.0, 2.0, 0.0, 0.09, 8.0, 'galv', seg=8)
    k.rb(4.6, 5.4, 1.85, 2.15, 8.0, 8.12, 'galvD', ch=0.01, ink=False)
    k.rb(4.7, 5.3, 1.6, 1.85, 7.86, 8.08, 'steelD', ch=0.02, ink=False)
    k.rb(4.72, 5.28, 1.585, 1.6, 7.88, 8.06, 'lens', ch=0.0, ink=False)
    k.finish('Perim_Fence', ao=False)


def far_land(k, ao):
    """Far_Trees: a clump of field trees; Far_Shore: the far shore over the estuary (low green hills, a wood, a
    village's white houses); Backdrop_Sea: 80 m of the estuary's water with light catching the ripples"""
    k.begin()
    rnd = random.Random(681)
    for i in range(7):
        x, y = rnd.uniform(-9, 9), rnd.uniform(-6, 6)
        h = rnd.uniform(6.0, 10.0)
        k.cylr(x, y, -0.3 - i * 0.01, 0.25, h * 0.45, 'bark', seg=5, ink=False)
        N.leafy(k, rnd, (x, y, h * 0.62), h * 0.32, ('leafL', 'leaf', 'leafD'), lobes=3, n=9, ink=False)
    k.finish('Far_Trees', ao=False)
    k.begin()
    rnd = random.Random(682)

    def colf(z):
        return 'farG' if z < 14 else 'farD'
    Q.far_mass(k, rnd, 0.0, 0.0, 420.0, 80.0, 38.0, colf, n=16, taper=0.4, rings=5, jag=0.06)
    Q.far_mass(k, rnd, 260.0, 30.0, 300.0, 70.0, 26.0, colf, n=14, taper=0.4, rings=4, jag=0.06)
    for i in range(14):
        x, y = -120 + i * 9 + rnd.uniform(-2, 2), -48 + rnd.uniform(-6, 6)
        k.rb(x - 2.5, x + 2.5, y - 2.0, y + 2.0, -1.0, 4.0, 'concW', ch=0.0, ink=False)
        k.prism([(y - 2.3, 4.0), (y, 6.0), (y + 2.3, 4.0)], x - 2.6, x + 2.6, 'redD', ink=False)
    k.finish('Far_Shore', ao=False)
    k.begin()
    rnd = random.Random(683)
    k.rb(-40.0, 40.0, -40.0, 40.0, -0.3, 0.0, 'water', ch=0.0, ink=False)
    for i in range(16):
        x, y = rnd.uniform(-34, 34), rnd.uniform(-36, 36)
        L = rnd.uniform(4, 10)
        k.rb(x - L, x + L, y - 0.18, y + 0.18, 0.0, 0.012, 'steelL' if i % 3 else 'glass', ch=0.0, ink=False)
    k.finish('Backdrop_Sea', ao=False)


def build(k, ao):
    bund(k, ao)
    for kind in ('plain', 'win', 'door', 'col', 'louvre', 'pipe'):
        th_module(k, kind, ao)
    th_corner(k, ao)
    for kind in ('plain', 'win', 'col', 'door', 'sign', 'duct', 'end', 'lit'):
        hall_module(k, kind, ao, rot=90)
    hall_corner(k, ao)
    hall_lamp(k, ao)
    gate(k, ao)
    trail(k, ao)
    hatch(k, ao)
    stand(k, ao)
    plants(k, ao)


def build_far(k, ao):
    """the station's surroundings (kit-nuclearfar): the towers and their plumes, the reactor block, the stack, the
    turbine hall beyond the yard, the offices, the grid, the outer fence, the far shore, the estuary"""
    import np_build
    th_over(k, ao)
    hall_over(k, ao)
    crane_runway(k, ao)
    gallery(k, ao)
    np_build.crane_bridge(k, ao)
    cooling_tower(k, ao)
    plume(k, ao)
    reactor_block(k, ao)
    stack(k, ao)
    for end in (None, 'E', 'W'):
        backdrop_th(k, ao, end)
    admin_block(k, ao)
    pylon(k, ao)
    perim_fence(k, ao)
    far_land(k, ao)


def gallery(k, ao):
    """Catwalk: 58 m of the hall's gallery along a long wall (placed by the theme on both, like the crane runway; the
    wall's face at local y 0, the hall toward -Y): the grating deck on brackets every 3 m, toe boards, posts every 2 m
    with the top and knee rails, an access ladder with its hoops at the south end, the bay boards hanging off the rail.
    Pipe_Bank: 58 m of the service pipes along the same walls under the gallery (two lagged mains and a small line on
    their supports every 6 m, flanges, valves with their handwheels)"""
    k.begin()
    L, D, Z = 29.0, 1.05, 7.4
    k.rb(-L + 0.01, L - 0.01, -D, -0.04, Z - 0.06, Z, 'galv', ch=0.0, ink=False)
    for i in range(int(2 * L)):
        x = -L + 0.5 + i * 1.0
        k.rb(x - 0.015, x + 0.015, -D + 0.03, -0.07, Z, Z + 0.006, 'galvD', ch=0.0, ink=False)
    k.rb(-L, L, -D - 0.02, -D + 0.01, Z - 0.1, Z + 0.15, 'hazY', ch=0.0, ink=False)
    k.rb(-L + 0.02, L - 0.02, -D + 0.01, -D + 0.04, Z - 0.12, Z - 0.06, 'steelD', ch=0.0, ink=False)
    for i in range(int(2 * L / 3) + 1):
        x = -L + i * 3.0
        x = max(-L + 0.03, min(L - 0.03, x))
        k.prism([(-0.04, Z - 0.07), (-0.04, Z - 1.0), (-0.9, Z - 0.07)], x - 0.02, x + 0.02, 'steelD', ink=False)
    for i in range(int(2 * L / 2) + 1):
        x = max(-L + 0.03, min(L - 0.03, -L + i * 2.0))
        k.tube([(x, -D + 0.02, Z + 0.15), (x, -D + 0.02, Z + 1.1)], 0.025, 'hazY', seg=4, ink=False)
    for z in (Z + 0.6, Z + 1.1):
        k.tube([(-L + 0.03, -D + 0.02, z), (L - 0.03, -D + 0.02, z)], 0.025, 'hazY', seg=5, ink=False)
    # the bay boards on the rail (both faces)
    for j, x in enumerate((-24.0, -12.0, 0.0, 12.0, 24.0)):
        k.rb(x - 0.6, x + 0.6, -D - 0.06, -D - 0.03, Z + 0.62, Z + 1.0, 'paper', ch=0.0, ink=False)
        k.rb(x - 0.62, x + 0.62, -D - 0.075, -D - 0.06 + 0.003, Z + 0.6, Z + 0.64, 'cladB', ch=0.0, ink=False)
        k.text('BAY %d' % (j + 1), 0.2, x, -D - 0.064, Z + 0.7, 'cladB', face='y-', font='display', maxw=1.0)
    # the access ladder at +X down to the floor, its safety hoops
    xl = L - 0.6
    for x in (xl - 0.22, xl + 0.22):
        k.tube([(x, -D - 0.1, 0.0), (x, -D - 0.1, Z + 1.1)], 0.025, 'galv', seg=5, ink=False)
    for i in range(int(Z / 0.3)):
        k.tube([(xl - 0.22, -D - 0.1, 0.3 + i * 0.3), (xl + 0.22, -D - 0.1, 0.3 + i * 0.3)], 0.015, 'galvD', seg=4, ink=False)
    for i in range(7):
        z = 2.4 + i * 0.75
        k.tube([(xl - 0.3, -D - 0.1, z), (xl - 0.32, -D - 0.6, z), (xl, -D - 0.85, z), (xl + 0.32, -D - 0.6, z), (xl + 0.3, -D - 0.1, z)], 0.015, 'galv', seg=4, ink=False)
    k.finish('Catwalk', ao=False)
    k.begin()
    Y1, Y2, Y3 = -0.32, -0.62, -0.84
    for (y, z, r, c) in ((Y1, 4.35, 0.15, 'pipeW'), (Y2, 4.35, 0.13, 'pipeW'), (Y3, 4.42, 0.06, 'pipeG')):
        k.tube([(-L, y, z), (L, y, z)], r, c, seg=8 if r > 0.1 else 6, ink=r > 0.1)
    for i in range(int(2 * L / 6) + 1):
        x = max(-L + 0.2, min(L - 0.2, -L + i * 6.0))
        k.rb(x - 0.05, x + 0.05, -0.95, -0.02, 4.12, 4.2, 'steelD', ch=0.0, ink=False)
        k.prism([(-0.02, 4.12), (-0.02, 3.6), (-0.5, 4.12)], x - 0.03, x + 0.03, 'steelD', ink=False)
        for (y, z, r, dx) in ((Y1, 4.35, 0.15, 1.5), (Y2, 4.35, 0.13, 2.1)):
            if x + dx + 0.1 < L:
                k.cylr(x + dx, y, z, r + 0.04, 0.08, 'steelL', seg=8, rot=(0, 90, 0), ink=False)
    for x in (-17.9, 6.1, 18.1):   # valves with their handwheels on the outer main
        k.cylr(x - 0.25, Y2, 4.35, 0.17, 0.5, 'pipeB', seg=8, rot=(0, 90, 0))
        k.cylr(x, Y2 - 0.12, 4.35, 0.06, 0.4, 'steelD', seg=6, rot=(90, 0, 0), ink=False)
        X.ring(k, x, Y2 - 0.55, 4.35, 0.18, 0.018, 'redP', seg=10, tseg=4, rot=(90, 0, 0))
    k.finish('Pipe_Bank', ao=False)
