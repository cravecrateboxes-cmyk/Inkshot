"""kit-titanworks hall: the clad steel walls of the assembly halls (a concrete plinth, teal profiled sheeting to 3.4 m,
cream sheeting above, a clerestory window band, the crane runway girder at 19.3 m, a teal eaves band), the portal
columns every 8 m (H sections with base plates and runway haunches; one with the works banner), pipe runs, the
electrics and fire point, corners; the gate (a personnel door in a hangar door with its roller shutter), the service
corridor (trail walls: painted blockwork, notice board, lockers, extinguishers), the exit (a floor hatch), the stand,
and the sawtooth roof bays hung under the ceiling (north-light glazing, trusses, purlins, high-bay lamps)."""
import math

import nm_kit as N
import tw_titan as T
from ib_lib import mat_trs

CEIL = 26.0
WALL_H = 26.4
WIN0, WIN1 = 11.18, 13.38      # the clerestory window band (glass recess)
RUN0, RUN1 = 19.3, 20.62       # the crane runway girder


# ================================================================ wall modules (face y = -0.5, 1 m wide)
# the wall's section (z, how far it stands out of the face): plinth, teal sheeting, flashing, cream sheeting, sill,
# window band, lintel, cream sheeting, eaves band; each step a short slope, so the relief keeps few rows
_PROF = [(0.0, 0.16), (0.55, 0.16), (0.68, 0.04), (3.36, 0.04), (3.44, 0.1), (3.58, 0.1), (3.66, 0.0), (11.0, 0.0), (11.1, 0.14), (11.16, 0.14),
         (WIN0, -0.06), (WIN1, -0.06), (13.4, 0.14), (13.52, 0.14), (13.6, 0.0), (24.6, 0.0), (24.66, 0.07), (WALL_H, 0.07)]
_XS = [-0.5, -0.46, -0.44, -0.04, 0.0, 0.04, 0.44, 0.46, 0.5]
_GIRDER = [(-0.49, RUN0), (-1.02, RUN0), (-1.02, RUN0 + 0.14), (-0.92, RUN0 + 0.14), (-0.92, RUN1 - 0.26), (-1.06, RUN1 - 0.26),
           (-1.06, RUN1 - 0.12), (-0.88, RUN1 - 0.12), (-0.88, RUN1), (-0.8, RUN1), (-0.8, RUN1 - 0.12), (-0.49, RUN1 - 0.12)]


def _dz(z):
    for (za, da), (zb, db) in zip(_PROF, _PROF[1:]):
        if za <= z <= zb:
            return da if zb - za < 1e-6 else da + (db - da) * (z - za) / (zb - za)
    return _PROF[-1][1]


def _band(z):
    if WIN0 - 1e-3 <= z <= WIN1 + 1e-3:
        return 'win'
    if 0.68 - 1e-3 <= z <= 3.36 + 1e-3 or 3.66 - 1e-3 <= z <= 11.0 + 1e-3 or 13.6 - 1e-3 <= z <= 24.6 + 1e-3:
        return 'clad'
    return ''


def _rib(x, z):
    """profiled sheeting: a rib down the middle of each module in the clad bands; the window mullion at the edges"""
    b = _band(z)
    if b == 'win':
        return 0.2 if abs(x) >= 0.46 else 0.0
    if b == 'clad':
        return 0.035 if abs(x) < 0.01 else 0.0
    return 0.0


def _wcol(xm, zm):
    rib = abs(xm) < 0.04
    if zm < 0.55:
        return 'concP'
    if zm < 0.68:
        return 'concD'
    if zm < 3.36:
        return 'cladT2' if rib else 'cladT'
    if zm < 3.66:
        return 'cladD'
    if zm < 11.0:
        return 'cladD' if rib else 'clad'
    if zm < WIN0 or WIN1 < zm < 13.6:
        return 'beamD'
    if zm < WIN1:
        return 'beamD' if abs(xm) > 0.45 else 'glassD'
    if zm < 24.6:
        return 'cladD' if rib else 'clad'
    return 'cladT'


def wall_face(k, lift=0.0):
    """the whole wall as one relief surface: every band is a step in it, so modules join without a seam; `lift`
    raises the runway girder a few mm (the module beside a corner on the east and west walls, whose girder crosses the
    north or south wall's there)"""
    zs = sorted(set([z for z, _ in _PROF] + [RUN0, RUN1]))
    N.relief_slab(k, _XS, zs, lambda x, z: _dz(z) + _rib(x, z), 0.5, _wcol, top=False, sides=False, ink=False)
    # the crane runway: a box girder on the wall with its rail (one profile, continuous from module to module)
    k.prism([(y, z + lift) for y, z in _GIRDER], -0.5, 0.5, 'beam', ink=False)


def wall(k, name, ao, extra=None, lift=0.0):
    k.begin()
    wall_face(k, lift)
    if extra:
        extra(k)
    k.finish(name, ao=ao)


def wall_glow(k):
    """the clerestory panes (a glow companion: the sky outside, drawn unlit; it lights nothing)"""
    k.begin()
    k.poly([(-0.45, -0.47, WIN0 + 0.45), (0.45, -0.47, WIN0 + 0.45), (0.45, -0.47, WIN1 - 0.02), (-0.45, -0.47, WIN1 - 0.02)], 'farS', (0, -1, 0))
    k.poly([(-0.45, -0.47, WIN0 + 0.02), (0.45, -0.47, WIN0 + 0.02), (0.45, -0.47, WIN0 + 0.45), (-0.45, -0.47, WIN0 + 0.45)], 'far1', (0, -1, 0))
    k.glow('WallGlow')


def _column(k, sign=False):
    """a portal column: an H section from its base plate to the roof, the runway haunch, a concrete plinth"""
    k.lathe([(0.0, 0.0), (0.62, 0.0), (0.62, 0.62), (0.56, 0.68), (0.0, 0.68)], 'concP', seg=12, y=-0.95, sx=1.0, sy=0.75)
    k.rb(-0.5, 0.5, -1.42, -0.5, 0.68, 0.74, 'steelD', ch=0.02, seg=1, ink=False)
    for x in (-0.42, 0.42):
        for y in (-1.34, -0.6):
            k.cylr(x, y, 0.71, 0.035, 0.08, 'steel', seg=6, ink=False)
    H = [(-0.36, -0.46), (-0.36, -0.58), (-0.05, -0.58), (-0.05, -1.22), (-0.36, -1.22), (-0.36, -1.32), (0.36, -1.32), (0.36, -1.22),
         (0.05, -1.22), (0.05, -0.58), (0.36, -0.58), (0.36, -0.46)]
    k.plate(H, 0.72, CEIL, 'beam')
    # the haunch under the runway, web stiffeners
    N.side_poly(k, [(-1.0, RUN0), (-1.0, RUN0 - 0.08), (-0.58, RUN0 - 1.2), (-0.58, RUN0)], -0.04, 0.04, 'beamD')
    for x in (-0.2, 0.2):
        for z in (6.0, 14.0):
            k.rb(x - 0.015, x + 0.015, -1.2, -0.6, z, z + 0.8, 'beamD', ch=0.005, seg=1, ink=False)
    # the hazard sleeve at the foot (forklifts)
    k.rb(-0.39, 0.39, -1.345, -0.47, 0.74, 2.2, 'hazY', ch=0.02, seg=1, ink=False)
    for i in range(5):
        z = 0.95 + i * 0.25
        k.prism([(-1.351, z), (-1.34, z + 0.12), (-1.34, z + 0.2), (-1.351, z + 0.08)], -0.39, 0.39, 'hazK', ink=False)
    if sign:
        # the works banner hung on the column: a long pennant with the emblem and the name
        k.rb(-0.9, 0.9, -1.48, -1.4, 15.6, 15.72, 'steel', ch=0.01, seg=1, ink=False)
        k.rb(-0.85, 0.85, -1.44, -1.38, 6.8, 15.6, 'mechO', ch=0.01, seg=1)
        N.side_poly(k, [(-0.85, 6.81), (-0.02, 6.81), (-0.02, 6.2)], -1.43, -1.39, 'mechO', ink=False)
        N.side_poly(k, [(0.02, 6.81), (0.85, 6.81), (0.02, 6.2)], -1.43, -1.39, 'mechO', ink=False)
        T.emblem(k, 0.0, 13.6, -1.44, 0.62)
        k.text('TITAN', 0.46, 0.0, -1.449, 11.4, 'white', face='y-', font='display', maxw=1.5, shadow='mechOD')
        k.text('WORKS', 0.46, 0.0, -1.449, 10.7, 'white', face='y-', font='display', maxw=1.5, shadow='mechOD')
        k.text('BUILT TO STAND', 0.16, 0.0, -1.445, 9.9, 'mechOD', face='y-', font='cond', maxw=1.5)
        for x in (-0.6, 0.6):
            k.rope((x, -1.44, 15.66), (x * 0.3, -1.46, 16.4), 0.02, 0.012, 'steel', n=3, seg=4)
    else:
        k.rb(-0.3, 0.3, -1.36, -1.322, 3.0, 3.8, 'white', ch=0.01, seg=1, ink=False)
        k.text('C', 0.5, 0.0, -1.364, 3.15, 'ink', face='y-', font='display')
    k.col(-0.62, 0.62, -1.42, -0.5, 0.0, CEIL)


def _pipes(k):
    """two service pipes up the wall on stand-off brackets, flanged every few metres, a valve with its hand wheel"""
    for (x, r, c) in ((-0.22, 0.13, 'cladT'), (0.2, 0.08, 'hazY')):
        k.cylr(x, -0.78, 0.05, r, 18.9, c, seg=12, ink=True)
        for z in ((2.4, 10.4, 18.4) if r > 0.1 else (6.4, 14.4)):
            k.lathe([(r + 0.005, z - 0.04), (r + 0.05, z - 0.03), (r + 0.05, z + 0.03), (r + 0.005, z + 0.04)], 'steel', seg=12, x=x, y=-0.78, ink=False,
                    caps=False)
        for z in (4.4, 12.4):
            k.rb(x - 0.04, x + 0.04, -0.78 + r * 0.5, -0.495, z - 0.05, z + 0.05, 'steelD', ch=0.01, seg=1, ink=False)
    # the valve: a body, the spindle and a spoked hand wheel facing the hall
    k.lathe([(0.0, 0.0), (0.19, 0.0), (0.21, 0.08), (0.21, 0.42), (0.19, 0.5), (0.0, 0.5)], 'mechG', seg=12, x=-0.22, y=-0.78, z=2.9)
    k.cylr(-0.22, -0.98, 3.15, 0.03, 0.3, 'steel', seg=8, rot=(90, 0, 0), ink=False)
    ring = [(-0.22 + math.cos(i / 14 * 2 * math.pi) * 0.2, -1.04, 3.15 + math.sin(i / 14 * 2 * math.pi) * 0.2) for i in range(15)]
    k.tube(ring, 0.022, 'red', seg=6)
    sp = []
    for i in range(3):
        a = i / 3 * 2 * math.pi + 0.3
        sp += [(-0.22 + math.cos(a) * 0.19, -1.04, 3.15 + math.sin(a) * 0.19), (-0.22, -1.04, 3.15)]
    k.tube(sp, 0.014, 'red', seg=5, ink=False)
    k.rb(-0.42, -0.02, -0.93, -0.91, 3.75, 3.95, 'white', ch=0.004, seg=1, ink=False)
    k.text('COOLANT', 0.1, -0.22, -0.934, 3.8, 'cladT2', face='y-', font='cond', maxw=0.36)
    for z in (5.0, 9.0, 13.0):
        k.prism([(-0.88, z), (-0.6, z), (-0.6, z + 0.06), (-0.88, z + 0.06)], 0.11, 0.29, 'red', ink=False)


def _electrics(k):
    """an electrical distribution board (door, hinges, handle, the warning sign) with conduits up the wall, and the
    fire point beside it: a red board, an extinguisher on its bracket, a hose reel"""
    k.rb(-0.48, 0.12, -0.86, -0.5, 1.1, 3.0, 'servo', ch=0.03)
    k.rb(-0.44, 0.08, -0.875, -0.85, 1.16, 2.94, 'servoD', ch=0.01, seg=1, ink=False)
    N.hinge(k, -0.43, 1.4, 1.8, -0.875, 'steel')
    N.hinge(k, -0.43, 2.3, 2.7, -0.875, 'steel')
    N.handle(k, -0.18, 1.8, -0.875, 0.22, 'steel', off=0.035)
    N.drawing(k, [{'pts': [(-0.36, 2.25), (-0.04, 2.25), (-0.2, 2.56)], 'c': 'hazY', 'out': 0.03},
                  {'pts': [(-0.22, 2.48), (-0.15, 2.48), (-0.19, 2.38), (-0.13, 2.38), (-0.22, 2.27), (-0.2, 2.35), (-0.26, 2.35)], 'c': 'ink', 'ink': False}],
              -0.878, ink='ink')
    k.text('400 VOLTS', 0.07, -0.2, -0.886, 1.95, 'ink', face='y-', font='cond', maxw=0.34)
    for x in (-0.36, -0.2, -0.04):
        k.cylr(x, -0.68, 3.0, 0.03, 15.6, 'galv', seg=12, ink=False)
    # the fire point
    k.rb(0.16, 0.48, -0.56, -0.5, 1.0, 3.4, 'red', ch=0.01, seg=1)
    k.text('FIRE POINT', 0.1, 0.32, -0.564, 3.18, 'white', face='y-', font='cond', maxw=0.28)
    k.lathe([(0.0, 0.0), (0.075, 0.0), (0.085, 0.03), (0.085, 0.5), (0.06, 0.58), (0.03, 0.6), (0.0, 0.6)], 'red', seg=12, x=0.32, y=-0.68, z=1.25)
    k.rb(0.29, 0.35, -0.7, -0.555, 1.92, 1.98, 'ink', ch=0.006, seg=1, ink=False)
    k.tube([(0.36, -0.68, 1.85), (0.42, -0.75, 1.6), (0.4, -0.78, 1.3)], 0.012, 'rubber', seg=5, ink=False)
    k.rb(0.26, 0.38, -0.762, -0.75, 1.5, 1.6, 'white', ch=0.004, seg=1, ink=False)
    k.lathe([(0.02, 0.0), (0.16, 0.0), (0.16, 0.012), (0.06, 0.02), (0.06, 0.1), (0.16, 0.108), (0.16, 0.12), (0.02, 0.12)], lambda i: 'rubber' if i in (3, 4) else 'red', seg=12, x=0.32, y=-0.565,
            z=2.55, rot=(90, 0, 0))


def corner(k, ao):
    k.begin()
    k.lathe([(0.0, 0.0), (0.72, 0.0), (0.72, 0.6), (0.66, 0.66), (0.0, 0.66)], 'concP', seg=12, a0=math.pi / 4)
    k.rb(-0.42, 0.42, -0.42, 0.42, 0.66, WALL_H - 0.1, 'beam', ch=0.04, seg=1)
    k.rb(-0.45, 0.45, -0.45, 0.45, 0.664, 2.2, 'hazY', ch=0.02, seg=1, ink=False)
    for i in range(4):
        k.push(0, 0, 90 * i)
        k.rb(-0.36, 0.36, -0.46, -0.415, 2.4, CEIL - 0.2, 'beamD', ch=0.01, seg=1, ink=False)
        k.pop()
    k.col(-0.72, 0.72, -0.72, 0.72, 0.0, WALL_H)
    k.finish('Wall_Corner', ao=ao)


def walls(k, ao):
    wall(k, 'Wall_Clad', ao)
    wall(k, 'Wall_CladX', ao, lift=0.006)
    wall(k, 'Wall_Column', ao, lambda q: _column(q))
    wall(k, 'Wall_ColumnSign', ao, lambda q: _column(q, sign=True))
    wall(k, 'Wall_Pipe', ao, _pipes)
    wall(k, 'Wall_Panel', ao, _electrics)
    corner(k, ao)
    wall_glow(k)


# ================================================================ gate: a personnel door in the hangar door
def gate(k, ao):
    """GateFrame: a steel portal round the 3 m opening set in a section of the hangar door (ribbed leaves, a window
    strip), the clad wall above to the roof, a beacon housing, the works sign; both faces alike (half width 2.5)"""
    k.begin()
    OW, OH = 1.6, 3.4
    zs = sorted(set([z for z, _ in _PROF if z >= 9.6] + [9.6, RUN0, RUN1]))
    gx = [-2.5, -2.46, -2.44, 2.44, 2.46, 2.5]

    def gd(x, z):
        mull = abs(x) >= 2.46
        return _dz(z) + (0.2 if _band(z) == 'win' and mull else 0.0)

    def gcol(xm, zm):
        if WIN0 < zm < WIN1:
            return 'beamD' if abs(xm) > 2.45 else 'glassD'
        return _wcol(0.3, zm)
    for face in (-1, 1):
        k.push(0, 0, 0 if face < 0 else 180)
        N.relief_slab(k, gx, zs, gd, 0.0, gcol, top=False, sides=False, ink=False)
        k.prism(_GIRDER, -2.5, 2.5, 'beam', ink=False)
        k.rb(-2.5, 2.5, -0.62, 0.0, 9.4, 9.8, 'beamD', ch=0.03, seg=1)
        for sx in (-1, 1):
            k.rb(*sorted((sx * 2.36, sx * 2.5)), -0.66, 0.0, 0.0, 9.4, 'beamD', ch=0.02, seg=1)
        # the hangar door leaf: ribbed panels to 9.4 m, a window strip, the bottom rail
        for (xa, xb) in ((-2.36, -OW - 0.2), (OW + 0.2, 2.36)):
            k.rb(xa, xb, -0.36, -0.004, 0.0, 9.4, 'mechW2', ch=0.03, seg=1)
        k.rb(-OW - 0.2, OW + 0.2, -0.36, -0.004, OH + 0.5, 9.4, 'mechW2', ch=0.03, seg=1)
        for x in (-2.12, -1.94, 1.94, 2.12):
            k.rb(x - 0.035, x + 0.035, -0.42, -0.35, 0.4, 6.9, 'clad', ch=0.008, seg=1, ink=False)
        for x in (-1.2, -0.6, 0.0, 0.6, 1.2):
            k.rb(x - 0.035, x + 0.035, -0.42, -0.35, OH + 0.7, 6.9, 'clad', ch=0.008, seg=1, ink=False)
        k.rb(-2.34, 2.34, -0.44, -0.3, 7.0, 7.9, 'beamD', ch=0.02, seg=1)
        for x in (-1.75, -0.6, 0.6, 1.75):
            k.rb(x - 0.5, x + 0.5, -0.46, -0.43, 7.12, 7.78, 'glassD', ch=0.008, seg=1, ink=False)
        k.rb(-2.34, 2.34, -0.46, -0.3, 0.0, 0.35, 'steelD', ch=0.02, seg=1)
        # the portal: jambs, the hazard-striped header, the beacon
        for s in (-1, 1):
            k.rb(*sorted((s * OW, s * (OW + 0.24))), -0.6, -0.008, 0.0, OH, 'steel', ch=0.03, seg=1)
            k.rb(*sorted((s * (OW + 0.03), s * (OW + 0.21))), -0.615, -0.59, 0.25, 1.4, 'hazY', ch=0.005, seg=1, ink=False)
        k.rb(-OW - 0.24, OW + 0.24, -0.62, 0.0, OH, OH + 0.5, 'hazY', ch=0.03, seg=1)
        k.polys([[(x, -0.624, OH + 0.04), (x + 0.16, -0.624, OH + 0.04), (x + 0.34, -0.624, OH + 0.46), (x + 0.18, -0.624, OH + 0.46)]
                 for x in [-OW + 0.02 + i * 0.42 for i in range(8)]], 'hazK', (0, -1, 0))
        k.cylr(OW + 0.55, -0.42, OH + 0.4, 0.12, 0.1, 'steelD', seg=12, ch=0.01)
        k.lathe([(0.1, 0.0), (0.1, 0.12), (0.07, 0.2), (0.0, 0.22)], 'amber', seg=12, x=OW + 0.55, y=-0.42, z=OH + 0.5)
        k.rb(OW + 0.45, OW + 0.65, -0.37, -0.33, OH + 0.3, OH + 0.4, 'steelD', ch=0.005, seg=1, ink=False)
        # the sign over the door
        N.sign_board(k, -1.5, 1.5, 5.0, 6.4, -0.36, 'cladT', 'white', 'TITAN WORKS', 'white', font='display', d=0.04, shadow='cladT2', maxw=2.5)
        k.pop()
    k.col(-2.5, -OW, -0.65, 0.65, 0.0, WALL_H)
    k.col(OW, 2.5, -0.65, 0.65, 0.0, WALL_H)
    k.col(-OW, OW, -0.65, 0.65, OH, WALL_H)
    k.finish('GateFrame', ao=ao)
    k.begin()
    for face in (-1, 1):
        k.push(0, 0, 0 if face < 0 else 180)
        for (xa, xb) in ((-2.44, 2.44),):
            k.poly([(xa, -0.47, WIN0 + 0.45), (xb, -0.47, WIN0 + 0.45), (xb, -0.47, WIN1 - 0.02), (xa, -0.47, WIN1 - 0.02)], 'farS', (0, -1, 0))
            k.poly([(xa, -0.47, WIN0 + 0.02), (xb, -0.47, WIN0 + 0.02), (xb, -0.47, WIN0 + 0.45), (xa, -0.47, WIN0 + 0.45)], 'far1', (0, -1, 0))
        k.pop()
    k.glow('GateGlow')
    # the shutter: a roller shutter of ribbed slats, the bottom bar, the stencil
    k.begin()
    zs = [i * 0.08 for i in range(38)] + [3.0]
    for sd in (-1, 1):
        k.push(0, 0, 0 if sd < 0 else 180)
        N.relief_slab(k, [-1.5, 0.0, 1.5], zs, lambda x, z: 0.03 if int(round(z / 0.08)) % 2 else 0.0, 0.0,
                      lambda xm, zm: 'steel' if zm > 0.32 else 'hazY', yf=-0.04, top=True, sides=False, ink=False)
        k.text('KEEP CLEAR', 0.3, 0.0, -0.085, 1.5, 'hazK', face='y-', font='display', maxw=2.4, shadow='hazY')
        k.pop()
    for x in (-1.5, 1.5):
        k.rb(x - 0.08, x + 0.08, -0.1, 0.1, 0.0, 3.05, 'steelD', ch=0.02, seg=1, ink=False)
    obj = k.finish('GateShutter', ao=False)
    from kit_base import shutter_hull
    shutter_hull(k.pal, obj)
    k.tris[k.prefix + 'GateShutter'] = sum(len(p.vertices) - 2 for p in obj.data.polygons)


# ================================================================ the service corridor (trail) and the exit
def trail_wall(k, name, ao, extra=None, tray=True):
    """corridor wall (1 m along Blender Y, the corridor to +X): painted blockwork in staggered courses over a teal
    dado, a cable tray, sheeting above"""
    k.begin()
    k.push(0, 0, 90)
    prof = [(0.0, 0.08), (0.2, 0.08), (0.22, 0.0)]
    for z in (1.2, 2.4, 3.6, 4.8):
        prof += [(z - 0.02, 0.0), (z, -0.014), (z + 0.02, 0.0)]
    prof += [(6.0, 0.0), (6.04, 0.06), (6.2, 0.06), (6.24, 0.0), (WALL_H - 0.1, 0.0)]
    zs = sorted(set([z for z, _ in prof] + [16.0]))

    def d(x, z):
        for (za, da), (zb, db) in zip(prof, prof[1:]):
            if za <= z <= zb:
                return da if zb - za < 1e-6 else da + (db - da) * (z - za) / (zb - za)
        return 0.0

    def col(xm, zm):
        if zm < 0.22:
            return 'cladT2'
        if zm < 1.2:
            return 'cladT'
        if zm < 6.0:
            return 'block' if (int(zm / 1.2) + (xm > 0)) % 2 else 'concW'
        if zm < 6.24:
            return 'cladT2'
        return 'clad' if zm < 16.0 else 'cladD'
    N.relief_slab(k, [-0.5, -0.45, 0.0, 0.45, 0.5], zs, lambda x, z: d(x, z) + (0.01 if abs(abs(x) - 0.45) < 1e-6 else 0.0), 0.5, col, yf=-0.25, sides=False,
                  ink=False)
    # the cable tray on brackets at 4.6 m (not on the end wall: the side walls' trays stop short of it)
    if tray:
        trail_tray(k)
    if extra:
        extra(k)
    k.pop()
    k.finish(name, ao=ao)


def trail_tray(k):
    k.rb(-0.495, 0.495, -0.62, -0.6, 4.6, 4.64, 'galv', ch=0.005, seg=1, ink=False)
    k.rb(-0.495, 0.495, -0.62, -0.25, 4.56, 4.6, 'galv', ch=0.005, seg=1, ink=False)
    k.tube([(-0.495, -0.4, 4.66), (0.495, -0.4, 4.66)], 0.03, 'cable', seg=6, ink=False)
    k.tube([(-0.495, -0.5, 4.65), (0.495, -0.5, 4.65)], 0.022, 'mechO', seg=6, ink=False)


def _board(k):
    """a notice board: an aluminium frame, a cork face, a titan blueprint and a safety poster pinned on it"""
    k.rb(-0.45, 0.45, -0.31, -0.24, 1.3, 2.4, 'galv', ch=0.012, seg=1)
    k.rb(-0.41, 0.41, -0.315, -0.3, 1.34, 2.36, 'cardb', ch=0.004, seg=1, ink=False)

    def blueprint(q, x0, x1, z0, z1, y):
        cx = (x0 + x1) / 2
        parts = [
            [(cx - 0.05, z0 + 0.04), (cx - 0.02, z0 + 0.04), (cx - 0.02, z0 + 0.26), (cx - 0.05, z0 + 0.26)],
            [(cx + 0.02, z0 + 0.04), (cx + 0.05, z0 + 0.04), (cx + 0.05, z0 + 0.26), (cx + 0.02, z0 + 0.26)],
            [(cx - 0.09, z0 + 0.26), (cx + 0.09, z0 + 0.26), (cx + 0.11, z0 + 0.42), (cx - 0.11, z0 + 0.42)],
            [(cx - 0.17, z0 + 0.38), (cx - 0.1, z0 + 0.38), (cx - 0.1, z0 + 0.45), (cx - 0.17, z0 + 0.45)],
            [(cx + 0.1, z0 + 0.38), (cx + 0.17, z0 + 0.38), (cx + 0.17, z0 + 0.45), (cx + 0.1, z0 + 0.45)],
            [(cx - 0.16, z0 + 0.2), (cx - 0.12, z0 + 0.2), (cx - 0.12, z0 + 0.38), (cx - 0.16, z0 + 0.38)],
            [(cx + 0.12, z0 + 0.2), (cx + 0.16, z0 + 0.2), (cx + 0.16, z0 + 0.38), (cx + 0.12, z0 + 0.38)],
            [(cx - 0.035, z0 + 0.43), (cx + 0.035, z0 + 0.43), (cx + 0.03, z0 + 0.5), (cx - 0.03, z0 + 0.5)],
        ]
        q.polys([[(x, y - 0.003, z) for x, z in pts] for pts in parts], 'white', (0, -1, 0))
        grid = []
        for i in range(1, 5):
            xx = x0 + (x1 - x0) * i / 5
            grid.append([(xx - 0.002, y, z0 + 0.01), (xx + 0.002, y, z0 + 0.01), (xx + 0.002, y, z1 - 0.01), (xx - 0.002, y, z1 - 0.01)])
        q.polys(grid, 'farS', (0, -1, 0))
        q.text('TW-01 VANGUARD', 0.022, cx, y - 0.006, z1 - 0.05, 'white', face='y-', font='cond', maxw=x1 - x0 - 0.04)
    N.picture(k, -0.36, -0.02, 1.45, 2.0, -0.318, 'white', 'mechB', blueprint, d=0.006, t=0.012)
    k.rb(0.04, 0.38, -0.322, -0.314, 1.62, 2.24, 'hazY', ch=0.003, seg=1, ink=False)
    k.text('HARD HATS', 0.055, 0.21, -0.326, 2.12, 'ink', face='y-', font='cond', maxw=0.3)
    k.text('ON THE FLOOR', 0.04, 0.21, -0.326, 2.05, 'ink', face='y-', font='cond', maxw=0.3)
    N.drawing(k, [{'pts': N.circle(0.21, 1.82, 0.12, n=14, sz=0.62), 'c': 'white'},
                  {'pts': [(0.1, 1.78), (0.32, 1.78), (0.3, 1.82), (0.12, 1.82)], 'c': 'mechO', 'ink': False},
                  {'pts': [(0.17, 1.86), (0.25, 1.86), (0.24, 1.9), (0.18, 1.9)], 'c': 'mechO', 'ink': False}], -0.326, ink='ink')
    for (x, z) in ((-0.19, 2.02), (0.21, 2.22), (-0.3, 1.5)):
        k.cylr(x, -0.335, z, 0.012, 0.02, 'red', seg=6, rot=(90, 0, 0), ink=False)


def _lockers(k):
    """staff lockers: three doors with vents, number plates and handles, on a plinth"""
    k.rb(-0.5, 0.5, -0.65, -0.25, 0.0, 0.15, 'cladT2', ch=0.01, seg=1)
    k.rb(-0.49, 0.49, -0.62, -0.25, 0.15, 2.1, 'servo', ch=0.012, seg=1)
    for i in range(3):
        x = -0.33 + i * 0.33
        k.rb(x - 0.155, x + 0.155, -0.635, -0.615, 0.2, 2.05, 'cladT' if i != 1 else 'mechB', ch=0.006, seg=1, ink=False)
        for j in range(2):
            k.rb(x - 0.08, x + 0.08, -0.645, -0.632, 1.78 + j * 0.07, 1.81 + j * 0.07, 'servoD', ch=0.003, seg=1, ink=False)
        k.rb(x - 0.05, x + 0.05, -0.645, -0.632, 1.6, 1.66, 'white', ch=0.003, seg=1, ink=False)
        k.text(str(i + 11), 0.04, x, -0.649, 1.61, 'ink', face='y-', font='cond')
        N.handle(k, x + 0.1, 1.1, -0.635, 0.12, 'steel', vertical=True, off=0.025, r=0.008)


def _extinguisher(k):
    """a pair of extinguishers on a stand and the sign over them"""
    k.rb(-0.32, 0.32, -0.62, -0.26, 0.0, 0.05, 'red', ch=0.01, seg=1)
    for x, c in ((-0.16, 'red'), (0.16, 'ink')):
        k.lathe([(0.0, 0.05), (0.09, 0.05), (0.1, 0.08), (0.1, 0.62), (0.07, 0.7), (0.035, 0.72), (0.0, 0.72)], c, seg=12, x=x, y=-0.44)
        k.rb(x - 0.035, x + 0.035, -0.46, -0.42, 0.715, 0.8, 'steelD', ch=0.005, seg=1, ink=False)
        k.rb(x - 0.06, x + 0.06, -0.556, -0.535, 0.35, 0.47, 'white', ch=0.003, seg=1, ink=False)
    N.sign_board(k, -0.3, 0.3, 1.6, 1.9, -0.25, 'red', 'white', 'FIRE', 'white', font='display', d=0.02, shadow='ink', screws=None)


def trail(k, ao):
    trail_wall(k, 'TrailWall', ao)
    trail_wall(k, 'TrailWall_Board', ao, _board)
    trail_wall(k, 'TrailWall_Lockers', ao, _lockers)
    trail_wall(k, 'TrailWall_Ext', ao, _extinguisher)
    trail_wall(k, 'TrailWall_End', ao, tray=False)


def hatch(k, ao):
    """the exit: a heavy round floor hatch in a hazard-striped ring, its hinge, dogs and lifting eye"""
    k.begin()
    k.lathe([(1.3, 0.0), (1.3, 0.05), (1.22, 0.08), (1.02, 0.08), (1.0, 0.1), (0.0, 0.1)], 'steelD', seg=12)
    k.lathe([(0.98, 0.1), (0.98, 0.16), (0.9, 0.2), (0.3, 0.22), (0.0, 0.22)], 'mechG', seg=12)
    marks = []
    for i in range(12):
        a0, a1 = i / 12 * 2 * math.pi, (i + 0.5) / 12 * 2 * math.pi
        pts = [(math.cos(a0 + t * (a1 - a0) / 3) * 1.04, math.sin(a0 + t * (a1 - a0) / 3) * 1.04, 0.083) for t in range(4)]
        pts += [(math.cos(a0 + t * (a1 - a0) / 3) * 1.2, math.sin(a0 + t * (a1 - a0) / 3) * 1.2, 0.083) for t in range(3, -1, -1)]
        marks.append(pts)
    k.polys(marks, 'hazY', (0, 0, 1))
    for i in range(6):
        a = i / 6 * 2 * math.pi
        k.rbr(math.cos(a) * 0.82, math.sin(a) * 0.82, 0.22, 0.24, 0.1, 0.06, 'steel', rot=(0, 0, math.degrees(a)), ch=0.015)
    k.rb(-0.3, 0.3, 0.9, 1.15, 0.08, 0.26, 'servoD', ch=0.03)
    k.cylr(-0.32, 1.02, 0.18, 0.06, 0.64, 'steel', seg=12, rot=(0, 90, 0))
    k.tube([(-0.15, 0.0, 0.2), (-0.15, 0.0, 0.34), (0.15, 0.0, 0.34), (0.15, 0.0, 0.2)], 0.03, 'hazY', seg=8)
    k.text('EXIT', 0.22, 0.0, -0.5, 0.225, 'white', face='up', font='display', shadow='ink')
    k.finish('Hatch', ao=ao)


def stand(k, ao):
    """the stand: a rolling tool chest (drawers, handles, castors) with a toolbox on top"""
    k.begin()
    k.rb(-0.42, 0.42, -0.28, 0.28, 0.12, 0.86, 'red', ch=0.02)
    for i in range(4):
        z = 0.2 + i * 0.16
        k.rb(-0.38, 0.38, -0.295, -0.27, z, z + 0.13, 'mechOD' if i % 2 else 'red', ch=0.006, seg=1, ink=False)
        k.rb(-0.2, 0.2, -0.31, -0.29, z + 0.09, z + 0.11, 'chrome', ch=0.004, seg=1, ink=False)
    for x in (-0.34, 0.34):
        for y in (-0.2, 0.2):
            k.cylr(x - 0.015, y, 0.05, 0.05, 0.03, 'rubber', seg=10, rot=(0, 90, 0), ink=False)
            k.rb(x - 0.03, x + 0.03, y - 0.03, y + 0.03, 0.04, 0.13, 'steelD', ch=0.005, seg=1, ink=False)
    k.rb(-0.3, 0.26, -0.16, 0.16, 0.86, 1.06, 'mechB', ch=0.02)
    k.tube([(-0.12, 0.0, 1.06), (-0.12, 0.0, 1.14), (0.08, 0.0, 1.14), (0.08, 0.0, 1.06)], 0.014, 'ink', seg=6, ink=False)
    k.col(-0.42, 0.42, -0.28, 0.28, 0.0, 1.06)
    k.finish('Stand', ao=ao)


# ================================================================ roof bays (8 x 8, hung under the ceiling, origin at the ceiling)
Z0 = -5.2      # the valley gutter under the ceiling


def _bay(k, lamps=False):
    """one sawtooth bay: the roof slope rising north from the valley gutter to the ridge, the north-light glazing
    frame (mullions and a transom) dropping back to the next valley, the truss under the slope, purlins"""
    old = k.m.parent
    # the slope: a corrugated deck underside (from the ridge at y 4 down to the valley at y -4) as a relief, tilted
    ang = 90.0 + math.degrees(math.atan2(-Z0, 8.0))
    L = math.hypot(8.0, Z0)
    k.m.parent = old @ mat_trs((0, 4.0, 0.0), (ang, 0, 0))
    xs = [-4.0 + i * 0.5 for i in range(17)]
    N.relief_slab(k, xs, [0.0, L / 3, 2 * L / 3, L], lambda x, z: 0.05 if int(round((x + 4.0) / 0.5)) % 2 else 0.0, 0.3,
                  lambda xm, zm: 'corrR' if int((xm + 4.0) / 0.5) % 2 else 'truss', yf=0.0, top=False, sides=False, ink=False)
    k.m.parent = old
    # the valley gutter beam, the ridge beam
    k.prism([(-4.2, Z0 - 0.5), (-3.8, Z0 - 0.5), (-3.8, Z0 - 0.42), (-3.94, Z0 - 0.42), (-3.94, Z0 - 0.08), (-3.8, Z0 - 0.08), (-3.8, Z0 + 0.05),
             (-3.84, Z0 + 0.09), (-3.9, Z0 + 0.05), (-4.1, Z0 + 0.05), (-4.16, Z0 + 0.09), (-4.2, Z0 + 0.05), (-4.2, Z0 - 0.06), (-4.24, Z0 - 0.1),
             (-4.24, Z0 - 0.44), (-4.2, Z0 - 0.46)], -3.995, 3.995, 'beam', ink=False)
    k.rb(-3.995, 3.995, 3.82, 4.08, -0.35, 0.0, 'beam', ch=0.03, seg=1, ink=False)
    # the glazing frame at y = 4: mullions every 2 m, a transom, the sill
    for x in (-3.0, -1.0, 1.0, 3.0):
        k.rb(x - 0.05, x + 0.05, 3.9, 4.06, Z0, -0.35, 'truss', ch=0.012, seg=1, ink=False)
    k.rb(-3.995, 3.995, 3.92, 4.05, Z0 * 0.5 - 0.05, Z0 * 0.5 + 0.05, 'truss', ch=0.012, seg=1, ink=False)
    k.rb(-3.985, 3.985, 3.88, 4.1, Z0 - 0.06, Z0 + 0.12, 'beamD', ch=0.02, seg=1, ink=False)
    # the truss under the slope on the bay's west line (the next bay carries the east one)
    x = -3.88
    k.rb(x - 0.11, x + 0.11, -4.0, 4.0, Z0 - 0.47, Z0 - 0.31, 'beam', ch=0.03, seg=1, ink=False)
    pts = []
    for i in range(9):
        y = -4.0 + i
        pts.append((x, y, Z0 - 0.35 if i % 2 == 0 else Z0 + (y + 4.0) / 8.0 * (-Z0) - 0.15))
    k.tube(pts, 0.06, 'truss', seg=6, ink=False)
    # purlins across the slope
    for t in (0.33, 0.66):
        y = -4.0 + 8.0 * t
        k.rb(-3.995, 3.995, y - 0.08, y + 0.08, Z0 * (1 - t) - 0.26, Z0 * (1 - t) - 0.04, 'beamD', ch=0.02, seg=1, ink=False)
    if lamps:
        for x in (-2.0, 2.0):
            k.tube([(x, 0.0, Z0 * 0.5 - 0.3), (x, 0.0, Z0 - 1.0)], 0.02, 'steelD', seg=5, ink=False)
            k.lathe([(0.0, 0.0), (0.09, 0.12), (0.32, 0.38), (0.36, 0.44), (0.1, 0.5), (0.0, 0.5)], 'servo', seg=12, x=x, y=0.0,
                    z=Z0 - 1.5, rot=(180, 0, 0), ink=False)
            k.lathe([(0.0, 0.0), (0.3, 0.0), (0.33, 0.02)], 'glass', seg=12, x=x, y=0.0, z=Z0 - 1.96, ink=False, caps=False)
            k.cylr(x, 0.0, Z0 - 1.5, 0.12, 0.24, 'servoD', seg=10, ch=0.02, ink=False)


def roof_bays(k, ao):
    for name, kw in (('CeilBay', {}), ('CeilBay_Lamp', {'lamps': True})):
        k.begin()
        _bay(k, **kw)
        k.finish(name, ao=ao)
    # the north-light panes: the sky (a glow companion, drawn unlit)
    k.begin()
    k.poly([(-4.0, 4.07, Z0 * 0.45), (4.0, 4.07, Z0 * 0.45), (4.0, 4.07, -0.35), (-4.0, 4.07, -0.35)], 'farS', (0, -1, 0))
    k.poly([(-4.0, 4.07, Z0 + 0.12), (4.0, 4.07, Z0 + 0.12), (4.0, 4.07, Z0 * 0.45), (-4.0, 4.07, Z0 * 0.45)], 'far1', (0, -1, 0))
    k.glow('CeilSky')


def build(k, ao):
    walls(k, ao)
    gate(k, ao)
    trail(k, ao)
    hatch(k, ao)
    stand(k, ao)
    roof_bays(k, ao)
