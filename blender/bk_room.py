"""kit-bigkitchen room: wall modules (striped wallpaper over a panelled dado, skirting, crown moulding; the tiled
splashback behind the counters; the window over the sink in three parts; a clock; corners), the back door with its
pet flap (the gate) and the flap, the hallway (trail walls), the exit (a floor vent) and the stand (a matchbox), the
counter units (doors, drawers, the sink, the corner) with their upper cabinets, the range cooker and its hood
(landmark, zone 1), the island with a walkable top and the stair of giant cookbooks up to it, the retro fridge
(landmark, zone 2), the dining table and its chairs. Scale x6 (fam_kit_bigkitchen.py)."""
import math
import random

from mathutils import Vector  # noqa: F401

import nm_kit as N
from nm_kit import EMB
from ib_lib import mat_trs

CEIL = 18.0
WALL_H = 18.4
GAP = 0.32          # pieces against a wall keep their backs this far off its face
TOPK = 5.4          # worktop
SKIRT, DADO, CROWN = 0.9, 5.4, 17.2
UPPER0, UPPER1 = 8.4, 12.6


# ================================================================ wall modules (face y = -0.5, 1 m wide)
def wall_face(k, kind, seed, rail=True):
    """the wall as one relief surface: the skirting with its moulded top, a beadboard dado (four boards a module, two
    tones), the dado rail, striped wallpaper (or the white tiled splashback behind the counters), the picture rail and
    a stepped crown moulding under the ceiling; every moulding is a step in the relief, so walls join seamlessly"""
    tile = kind == 'tile'
    prof = [(0.0, 0.1), (SKIRT - 0.06, 0.1), (SKIRT, 0.13), (SKIRT + 0.04, 0.0), (DADO - 0.2, 0.0), (DADO - 0.16, 0.07), (DADO, 0.07), (DADO + 0.04, 0.0)]
    if tile:
        prof += [(8.0, 0.0), (8.01, 0.03), (8.55, 0.03), (8.6, 0.0)]
    prof += [(13.9, 0.0), (13.92, 0.04 if rail else 0.0), (14.04, 0.04 if rail else 0.0), (14.06, 0.0), (16.9, 0.0), (17.0, 0.12), (17.3, 0.2), (17.65, 0.28),
             (17.7, 0.16), (WALL_H, 0.16)]
    zs = [z for z, _ in prof]

    def d(x, z):
        for (za, da), (zb, db) in zip(prof, prof[1:]):
            if za <= z <= zb:
                return da if zb - za < 1e-6 else da + (db - da) * (z - za) / (zb - za)
        return prof[-1][1]

    def col(xm, zm):
        if zm < SKIRT + 0.04 or DADO - 0.2 < zm < DADO + 0.04 or 13.9 < zm < 14.06 or zm > 16.9:
            return 'trimW'
        if zm < DADO:
            return 'plaster' if int((xm + 0.5) * 4) % 2 == 0 else 'wallC2'
        if tile and zm < 8.6:
            return 'tileM' if 8.0 < zm < 8.56 else 'tileW'
        return 'wallC' if xm < 0 else 'wallC2'
    N.relief_slab(k, [-0.5, -0.25, 0.0, 0.25, 0.5], zs, d, 0.5, col, top=False, sides=False, ink=False)
    if tile:
        # tiles: grout lines (5 mm, flush detail)
        for i in range(1, 5):
            z = DADO + i * 0.6
            k.bx(-0.49, 0.49, -0.503, -0.4975, z - 0.015, z + 0.015, 'grout', ink=False)
        for x in (-0.4975, -0.0025):
            k.bx(x, x + 0.005, -0.5065, -0.501, DADO + 0.06, 8.0, 'grout', ink=False)


def wall(k, name, kind, ao, extra=None, seed=1):
    k.begin()
    wall_face(k, kind, seed)
    if extra:
        extra(k)
    k.finish(name, ao=ao)


def _socket(k):
    """a double power socket on the skirting line and a light switch"""
    for (x, z, w, h, n) in ((0.0, 2.1, 0.5, 0.3, 2), (0.3, 6.6, 0.26, 0.26, 1)):
        k.rb(x - w / 2, x + w / 2, -0.53, -0.495, z - h / 2, z + h / 2, 'enamel', ch=0.012)
        for i in range(n):
            xx = x + (i - (n - 1) / 2) * 0.22
            if n == 2:
                for dx in (-0.03, 0.03):
                    k.rb(xx + dx - 0.008, xx + dx + 0.008, -0.536, -0.528, z - 0.03, z + 0.03, 'black', ch=0.002, ink=False)
                k.rb(xx - 0.008, xx + 0.008, -0.536, -0.528, z + 0.05, z + 0.09, 'black', ch=0.002, ink=False)
            else:
                k.rb(xx - 0.04, xx + 0.04, -0.55, -0.528, z - 0.07, z + 0.07, 'trimW', ch=0.01)
    N.bolt(k, -0.18, 2.1, -0.53, 'steel', s=0.02)
    N.bolt(k, 0.18, 2.1, -0.53, 'steel', s=0.02)


def _clock(k):
    """a kitchen wall clock at 13 m: a cherry rim, a cream dial, twelve marks, two hands and a red second hand"""
    z = 12.0
    k.cylr(0.0, -0.5, z, 0.62, 0.12, 'cherry', seg=24, rot=(90, 0, 0), ch=0.03)
    k.cylr(0.0, -0.62, z, 0.54, 0.012, 'enamel', seg=24, rot=(90, 0, 0), ink=False)
    marks = [[(math.sin(a) * 0.48 - 0.012, z + math.cos(a) * 0.48), (math.sin(a) * 0.48 + 0.012, z + math.cos(a) * 0.48),
              (math.sin(a) * 0.4 + 0.012, z + math.cos(a) * 0.4), (math.sin(a) * 0.4 - 0.012, z + math.cos(a) * 0.4)] for a in [i / 12 * 2 * math.pi for i in range(12)]]
    N.drawing(k, [
        {'polys': marks, 'c': 'black', 'ink': False},
        {'pts': [(-0.025, z), (0.025, z), (0.012, z + 0.4), (-0.012, z + 0.4)], 'c': 'black', 'ink': False},
        {'pts': [(-0.03, z), (0.03, z - 0.02), (0.27, z + 0.17), (0.25, z + 0.2)], 'c': 'black', 'ink': False},
        {'pts': [(-0.006, z + 0.1), (0.006, z + 0.1), (0.15, z - 0.38), (0.14, z - 0.38)], 'c': 'cherry', 'ink': False},
        {'pts': N.circle(0.0, z, 0.05, n=10), 'c': 'cherryD', 'ink': False},
    ], -0.636, ink=None)
    k.text('TOCK & CO', 0.07, 0.0, -0.64, z - 0.24, 'steelD', font='cond')


def window_part(k, part, ao, kind='tile', suffix=''):
    """the window over the sink, a 4 m sash in three module kinds (L, M, R): a deep reveal, the sill with a plant, the
    frame and glazing bars; the panes are the glow companion WinGlow (daylight)"""
    k.begin()
    wall_face(k, kind, 3, rail=False)
    z0, z1 = 9.0, 15.6
    x0 = -0.5 if part != 'L' else -0.3
    x1 = 0.5 if part != 'R' else 0.3
    # reveal: the dark sides of the opening, the sill, the head
    k.rb(x0, x1, -0.66, -0.49, z0 - 0.35, z0, 'trimW', ch=0.04, seg=1)                    # sill
    k.rb(x0 - (0.05 if part == 'L' else 0.0), x1 + (0.05 if part == 'R' else 0.0), -0.6, -0.49, z1, z1 + 0.3, 'trimW', ch=0.03, seg=1)
    if part == 'L':
        k.rb(-0.5, -0.3, -0.6, -0.49, z0, z1, 'trimW', ch=0.03, seg=1)
    if part == 'R':
        k.rb(0.3, 0.5, -0.6, -0.49, z0, z1, 'trimW', ch=0.03, seg=1)
    # sash frame: meeting rail and glazing bars
    k.rb(x0, x1, -0.56, -0.49, 12.2, 12.4, 'enamel', ch=0.015, seg=1)
    for xb in ((0.0,) if part == 'M' else ()):
        k.rb(xb - 0.04, xb + 0.04, -0.552, -0.494, z0, z1, 'enamel', ch=0.012, seg=1)
    for (za, zb) in ((z0, 12.2), (12.4, z1)):
        if part == 'L':
            k.rb(0.455, 0.494, -0.552, -0.494, za, zb, 'enamel', ch=0.008, seg=1, ink=False)
        if part == 'R':
            k.rb(-0.494, -0.455, -0.552, -0.494, za, zb, 'enamel', ch=0.008, seg=1, ink=False)
    ta, tb = (x0, 0.45) if part == 'L' else ((-0.45, x1) if part == 'R' else (x0, x1))
    k.rb(ta, tb, -0.545, -0.498, 10.55, 10.63, 'enamel', ch=0.01, seg=1, ink=False)
    k.rb(ta, tb, -0.545, -0.498, 13.95, 14.03, 'enamel', ch=0.01, seg=1, ink=False)
    # on the sill: a potted herb (M) or a little jug (L / R)
    rnd = random.Random({'L': 1, 'M': 2, 'R': 3}[part])
    if part == 'M':
        N.pot(k, 0.0, -0.58, z0 + 0.004, 0.13, 0.22, 'cherry', band='enamel', rim='cherryD', kind=1)
        for i in range(5):
            a = i / 5 * 2 * math.pi
            N.leafy(k, rnd, (math.cos(a) * 0.08, -0.58 + math.sin(a) * 0.05, z0 + 0.32 + 0.03 * i), 0.09, ('leaf3', 'leaf', 'leaf2'), lobes=2, n=7, ink=False)
    else:
        k.lathe([(0.0, 0.0), (0.07, 0.0), (0.09, 0.08), (0.06, 0.16), (0.07, 0.2), (0.0, 0.2)], 'tileM', seg=10, x=0.1 if part == 'L' else -0.1, y=-0.58, z=z0)
    k.finish('Wall_Win' + suffix + part, ao=ao)
    if suffix:
        return          # the papered-wall windows share the panes (glow companions) of the splashback ones
    # glow companion: the panes (daylight through the window: a garden and sky painted in two tones)
    k.begin()
    for (za, zb) in ((z0, 10.55), (10.63, 12.2), (12.4, 13.95), (14.03, z1)):
        k.poly([(x0, -0.505, za), (x1, -0.505, za), (x1, -0.505, zb), (x0, -0.505, zb)], 'far1' if za < 12 else 'far2', (0, -1, 0))
    k.glow('WinGlow' + part)


def corner(k, ao):
    k.begin()
    rings = []
    for z in (0.0, SKIRT, DADO, CROWN, WALL_H):
        rings.append((z, N.circle(0.0, 0.0, 0.62 if z <= SKIRT else 0.56, n=12)))
    pts = [(math.cos(a) * 0.56, math.sin(a) * 0.56) for a in [i / 12 * 2 * math.pi for i in range(12)]]
    N.loft_rings(k, [(z, [(x, y) for x, y in pts]) for z in (0.0, WALL_H)], lambda zm: 'wallC', cap_top=False)
    k.lathe([(0.62, 0.0), (0.62, SKIRT - 0.1), (0.6, SKIRT), (0.56, SKIRT + 0.02)], 'trimW', seg=12, ink=False)
    k.lathe([(0.56, CROWN - 0.2), (0.7, CROWN + 0.2), (0.7, CROWN + 0.45), (0.6, CEIL + 0.3)], 'trimW', seg=12)
    k.finish('Wall_Corner', ao=ao)


# ================================================================ gate: the back door with the pet flap
def gate(k, ao):
    """GateFrame: a giant panelled back door (its lower glass lights over a cherry kick plate) set in the wall, the 3
    m gate is its pet flap; the wall above to the ceiling, both faces alike (half width 2.5)"""
    k.begin()
    OW, OH = 1.55, 3.4
    for face in (-1, 1):
        k.push(0, 0, 0 if face < 0 else 180)
        # the wall above the door and the jambs (subdivided faces)
        N.relief_slab(k, [-2.5, -1.25, 0.0, 1.25, 2.5], [16.0, 16.5, 16.55, 17.0, WALL_H], lambda x, z: 0.025 if 16.5 <= z <= 16.55 else 0.0, 0.0, lambda xm, zm: 'wallC' if xm < 0 else 'wallC2', top=False, sides=False)
        k.rb(-2.5, 2.5, -0.75, -0.0, CROWN, CROWN + 0.45, 'trimW', ch=0.06, seg=1)
        # the door slab: a 4.6 m leaf from the floor to 16 m with raised panels; the flap opening at the bottom
        for (xa, xb) in ((-2.3, -OW), (OW, 2.3)):
            k.rb(xa, xb, -0.3, 0.0, 0.0, OH, 'mint', ch=0.02, seg=1)
        k.rb(-2.3, 2.3, -0.3, 0.0, OH, 16.0, 'mint', ch=0.04, seg=1)
        for (za, zb) in ((OH + 0.6, 8.4), (9.0, 15.2)):
            N.frame_bars(k, -1.7, 1.7, za, zb, -0.3, 0.12, 0.06, 'mintD', ch=0.02)
            k.rb(-1.6, 1.6, -0.36, -0.29, za + 0.1, zb - 0.1, 'mintL' if za > 9 else 'mint', ch=0.03, seg=1)
        # the upper lights: glass panes with glazing bars
        for xg in (-0.85, 0.85):
            k.rb(xg - 0.62, xg + 0.62, -0.4, -0.355, 10.4, 14.4, 'glassD', ch=0.01, seg=1, ink=False)
            k.rb(xg - 0.04, xg + 0.04, -0.45, -0.39, 10.4, 14.4, 'enamel', ch=0.01, seg=1, ink=False)
            k.rb(xg - 0.62, xg + 0.62, -0.456, -0.396, 12.36, 12.44, 'enamel', ch=0.01, seg=1, ink=False)
        # door furniture: a big knob and its rose, a letterbox, the kick plate, the frame
        k.lathe([(0.3, 0.0), (0.3, 0.05), (0.16, 0.12), (0.18, 0.45), (0.3, 0.6), (0.26, 0.75), (0.0, 0.8)], 'chrome', seg=14, x=1.7, y=-0.3, z=7.6, rot=(90, 0, 0))
        k.rb(-0.8, 0.8, -0.35, -0.29, 8.58, 8.82, 'chrome', ch=0.02, seg=1)
        k.rb(-0.7, 0.7, -0.37, -0.34, 8.64, 8.76, 'black', ch=0.005, seg=1, ink=False)
        # the pet flap surround: a moulded frame round the opening, a paw sign over it
        N.frame_bars(k, -OW, OW, 0.0, OH, -0.3, 0.2, 0.1, 'enamel', ch=0.03)
        k.rb(-0.6, 0.6, -0.42, -0.3, OH + 0.35, OH + 1.0, 'cherry', ch=0.04)
        N.drawing(k, [
            {'pts': N.circle(0.0, OH + 0.6, 0.12, n=12, sz=0.85), 'c': 'enamel'},
            {'polys': [N.circle(x, OH + 0.79 + 0.02 * (1 - abs(x) * 6), 0.045, n=8, sz=1.2) for x in (-0.15, -0.05, 0.05, 0.15)], 'c': 'enamel'},
            {'pts': N.circle(-0.38, OH + 0.68, 0.07, n=8), 'c': 'cherryD', 'ink': False},
            {'pts': N.circle(0.38, OH + 0.68, 0.07, n=8), 'c': 'cherryD', 'ink': False},
        ], -0.424, ink='cherryD')
        # architrave
        for s in (-1, 1):
            k.rb(*sorted((s * 2.3, s * 2.5)), -0.5, 0.0, 0.0, 16.0, 'trimW', ch=0.04, seg=1)
        k.rb(-2.5, 2.5, -0.52, 0.0, 16.0, 16.4, 'trimW', ch=0.04, seg=1)
        k.pop()
    k.col(-2.5, -OW, -0.6, 0.6, 0.0, WALL_H)
    k.col(OW, 2.5, -0.6, 0.6, 0.0, WALL_H)
    k.col(-OW, OW, -0.6, 0.6, OH, WALL_H)
    k.finish('GateFrame', ao=ao)
    # the pet flap: clear plastic with a grey frame, a magnet strip at the foot
    k.begin()
    k.rb(-1.44, 1.44, -0.07, 0.07, 0.1, 2.95, 'glass', ch=0.03, seg=1, ink=False)
    for (x0, x1, z0, z1, d) in ((-1.5, 1.5, 2.85, 3.05, 0.1), (-1.5, -1.3, 0.25, 2.85, 0.094), (1.3, 1.5, 0.25, 2.85, 0.094), (-1.5, 1.5, 0.0, 0.25, 0.1)):
        k.rb(x0, x1, -d, d, z0, z1, 'steelD', ch=0.02, seg=1, ink=False)
    k.rb(-1.2, 1.2, -0.105, 0.105, 0.04, 0.16, 'cherry', ch=0.01, seg=1, ink=False)
    for s in (-1, 1):
        k.text('MOG ONLY', 0.24, 0.0, s * 0.076, 1.5, 'steelD', face='y-' if s < 0 else 'y+', font='display', maxw=1.8, shadow='trimW')
    obj = k.finish('GateShutter', ao=False)
    from kit_base import shutter_hull
    shutter_hull(k.pal, obj)
    k.tris[k.prefix + 'GateShutter'] = sum(len(p.vertices) - 2 for p in obj.data.polygons)


# ================================================================ the hallway (trail) and the exit
def trail_wall(k, name, ao, extra=None):
    """hallway wall (1 m along Blender Y, the hall to +X): wallpaper over wainscot panels, skirting, a dado rail"""
    k.begin()
    k.push(0, 0, 90)
    N.relief_slab(k, [-0.5, -0.25, 0.0, 0.25, 0.5], [0.0, SKIRT, 2.5, 4.2, 6.5, 9.0, 11.0, 13.0, 15.7, WALL_H],
                  lambda x, z: 0.0 if z > 4.3 else (0.02 if 0.1 < z < 4.3 else 0.0), 0.5,
                  lambda xm, zm: 'trimW' if zm < SKIRT else ('mintL' if zm < 4.2 else ('wallC' if xm < 0 else 'wallC2')), yf=-0.25, top=False, sides=False)
    k.rb(-0.5, 0.5, -0.33, -0.245, 0.0, SKIRT, 'trimW', ch=0.025, seg=1)
    k.rb(-0.5, 0.5, -0.31, -0.245, 4.0, 4.2, 'trimW', ch=0.02, seg=1)
    N.frame_bars(k, -0.35, 0.35, 1.3, 3.6, -0.25, 0.05, 0.03, 'trimW', ch=0.008)
    if extra:
        extra(k)
    k.pop()
    k.finish(name, ao=ao)


def _coats(k):
    """a coat hook rail with a raincoat and a scarf hanging"""
    k.rb(-0.45, 0.45, -0.32, -0.245, 9.4, 9.6, 'woodD', ch=0.02, seg=1)
    for x in (-0.25, 0.25):
        k.tube([(x, -0.32, 9.5), (x, -0.5, 9.5), (x, -0.55, 9.65)], 0.03, 'chrome', seg=6, ink=False)
    k.lathe([(0.0, 0.0), (0.28, 0.05), (0.34, 1.6), (0.24, 2.6), (0.1, 2.9), (0.0, 2.95)], 'plasticY', seg=10, x=-0.25, y=-0.6, z=6.6, sy=0.45)
    k.lathe([(0.06, 0.0), (0.1, 0.5), (0.08, 1.4), (0.04, 1.6)], 'towelR', seg=8, x=0.25, y=-0.55, z=7.9, sy=0.5)


def _radiator(k):
    """a panel radiator under the dado: columns, a valve, its pipes"""
    for i in range(6):
        x = -0.4 + i * 0.16
        k.rb(x - 0.06, x + 0.06, -0.42, -0.28, 1.2, 3.4, 'enamel', ch=0.025, seg=1)
    k.tube([(-0.45, -0.35, 1.0), (0.45, -0.35, 1.0)], 0.035, 'steel', seg=8, ink=False)
    k.cylr(0.45, -0.35, 1.0, 0.05, 0.12, 'chrome', seg=8, ink=False)


def hatch(k, ao):
    """the exit: a round brass floor vent with teal chevrons painted on its grille"""
    k.begin()
    k.lathe([(1.25, 0.0), (1.25, 0.06), (1.18, 0.1), (1.0, 0.1), (1.0, 0.06), (0.0, 0.06)], 'steelD', seg=24)
    for i in range(7):
        x = -0.75 + i * 0.25
        k.rb(x - 0.05, x + 0.05, -0.9 * math.sqrt(max(0.05, 1 - (x / 0.95) ** 2)), 0.9 * math.sqrt(max(0.05, 1 - (x / 0.95) ** 2)), 0.06, 0.1, 'steel', ch=0.01, seg=1,
             ink=False)
    old = k.m.parent
    k.m.parent = old @ mat_trs((0, 0, 0.1), (-90, 0, 0))
    N.drawing(k, [{'pts': [(-0.5, y), (0.0, y + 0.22), (0.5, y), (0.5, y + 0.1), (0.0, y + 0.32), (-0.5, y + 0.1)], 'c': 'teal', 'hi': 'white'} for y in (-0.6, -0.3, 0.0, 0.3)],
              -0.003, ink='ink')
    k.m.parent = old
    for i in range(8):
        a = i / 8 * 2 * math.pi
        k.cylr(math.cos(a) * 1.12, math.sin(a) * 1.12, 0.06, 0.035, 0.05, 'chrome', seg=6, ink=False)
    k.finish('Hatch', ao=ao)


def stand(k, ao):
    """the stand: a giant matchbox, half open, matches in it"""
    k.begin()
    k.rb(-0.45, 0.45, -0.3, 0.3, 0.0, 0.32, 'cardR', ch=0.015)
    k.rb(-0.3, 0.62, -0.27, 0.27, 0.04, 0.3, 'kraft', ch=0.01)
    for i in range(6):
        y = -0.2 + i * 0.08
        k.rb(0.1, 0.58, y - 0.025, y + 0.025, 0.22, 0.27, 'wood', ch=0.006, seg=1, ink=False)
        k.lathe([(0.03, 0.0), (0.038, 0.03), (0.0, 0.07)], 'cherry', seg=6, x=0.6, y=y, z=0.245, rot=(0, 90, 0), ink=False)
    N.drawing(k, [{'pts': N.circle(-0.05, 0.16, 0.09, n=12), 'c': 'cardY', 'hi': 'paper'},
                  {'pts': [(-0.3, 0.05), (0.2, 0.05), (0.15, 0.1), (-0.25, 0.1)], 'c': 'paper'},
                  {'pts': [(0.06, 0.25), (0.12, 0.31), (0.0, 0.29)], 'c': 'cardY'}], -0.304, ink='black')
    k.col(-0.45, 0.45, -0.3, 0.3, 0.0, 0.32)
    k.finish('Stand', ao=ao)


# ================================================================ counter units (4 x 4, front -Y, back to the wall)
Y0, Y1 = -1.75, 2.0 - GAP


def _door(k, x0, x1, z0, z1, yf, c, cd, handle_x, glass=False):
    """a shaker cabinet door: frame rails and stiles, a recessed centre panel (or glass with plates behind), hinges,
    a cherry bar handle"""
    k.rb(x0, x1, yf - 0.08, yf + EMB, z0, z1, c, ch=0.03, seg=1)
    w = x1 - x0
    t = min(0.32, w * 0.16)
    if glass:
        k.rb(x0 + t, x1 - t, yf - 0.084, yf - 0.06, z0 + t, z1 - t, 'glassD', ch=0.01, seg=1, ink=False)
        for i in range(2):
            zc = z0 + t + 0.35 + i * 1.0
            k.lathe([(0.0, 0.0), (0.5, 0.0), (0.52, 0.06), (0.0, 0.06)], 'enamel', seg=12, x=(x0 + x1) / 2, y=yf - 0.035 + 0.007 * i, z=zc, rot=(90, 0, 0), ink=False)
    else:
        k.rb(x0 + t, x1 - t, yf - 0.064, yf - 0.03, z0 + t, z1 - t, cd, ch=0.02, seg=1, ink=False)
        k.rb(x0 + t + 0.08, x1 - t - 0.08, yf - 0.1, yf - 0.06, z0 + t + 0.08, z1 - t - 0.08, c, ch=0.03, seg=1, ink=False)
    N.handle(k, handle_x, (z0 + z1) / 2 + (z1 - z0) * 0.25, yf - 0.08, min(0.8, (z1 - z0) * 0.3), 'cherry', vertical=True, r=0.035, off=0.12)


def _drawer(k, x0, x1, z0, z1, yf, c):
    k.rb(x0, x1, yf - 0.08, yf + EMB, z0, z1, c, ch=0.03, seg=1)
    k.rb(x0 + 0.18, x1 - 0.18, yf - 0.1, yf - 0.06, z0 + 0.15, z1 - 0.15, 'mintL', ch=0.02, seg=1, ink=False)
    xm = (x0 + x1) / 2
    k.lathe([(0.0, 0.0), (0.13, 0.02), (0.15, 0.12), (0.0, 0.14)], 'cherry', seg=10, x=xm, y=yf - 0.1, z=z1 - 0.32, rot=(90, 0, 0), sy=0.5)


def _worktop(k, x0, x1, rnd, sink=False):
    k.rb(x0, x1, Y0 - 0.22, Y1, TOPK - 0.36, TOPK, 'butcher', ch=0.06, seg=1)
    for i in range(1, 6):
        y = Y0 - 0.22 + (Y1 - Y0 + 0.22) * i / 6
        k.bx(x0 + 0.06, x1 - 0.06, y - 0.012, y + 0.012, TOPK - 0.003, TOPK + 0.0025, 'butcherD', ink=False)
    k.rb(x0 + 0.02, x1 - 0.02, Y0 - 0.25, Y0 - 0.18, TOPK - 0.4, TOPK - 0.33, 'butcherD', ch=0.01, seg=1, ink=False)


def _upper(k, x0, x1, glass=False):
    """upper cabinets on the wall over the worktop: two doors (glass fronts show the plates), a cornice"""
    yb = Y1
    yf = Y1 - 1.7
    k.rb(x0, x1, yf, yb, UPPER0, UPPER1, 'mint', ch=0.04, seg=1)
    xm = (x0 + x1) / 2
    _door(k, x0 + 0.06, xm - 0.03, UPPER0 + 0.1, UPPER1 - 0.1, yf, 'mint', 'mintD', xm - 0.3, glass=glass)
    _door(k, xm + 0.03, x1 - 0.06, UPPER0 + 0.1, UPPER1 - 0.1, yf, 'mint', 'mintD', xm + 0.3, glass=glass)
    k.rb(x0 - 0.04, x1 + 0.04, yf - 0.2, yb, UPPER1, UPPER1 + 0.35, 'trimW', ch=0.06, seg=1)
    k.rb(x0 + 0.02, x1 - 0.02, yf - 0.06, yb, UPPER0 - 0.12, UPPER0, 'mintD', ch=0.02, seg=1, ink=False)


def counter(k, name, kind, ao):
    """a 4 m counter unit: plinth, carcass, doors or drawers, the butcher-block top, the upper cabinets"""
    k.begin()
    rnd = random.Random(len(name))
    x0, x1 = -2.0, 2.0
    k.rb(x0 + 0.02, x1 - 0.02, Y0 + 0.3, Y1, 0.0, 0.62, 'mintD', ch=0.02, seg=1)                 # plinth
    k.rb(x0, x1, Y0, Y1, 0.6, TOPK - 0.36, 'mint', ch=0.05, seg=3)                                # carcass (rounded edges)
    yf = Y0
    if kind == 'A':
        _door(k, x0 + 0.06, -0.03, 0.75, 4.9, yf, 'mint', 'mintD', -0.35)
        _door(k, 0.03, x1 - 0.06, 0.75, 4.9, yf, 'mint', 'mintD', 0.35)
    elif kind == 'D':
        for i, (za, zb) in enumerate(((0.75, 2.2), (2.3, 3.6), (3.7, 4.9))):
            _drawer(k, x0 + 0.06, x1 - 0.06, za, zb, yf, 'mint')
    elif kind == 'S':
        _door(k, x0 + 0.06, -0.03, 0.75, 4.9, yf, 'mint', 'mintD', -0.35)
        _door(k, 0.03, x1 - 0.06, 0.75, 4.9, yf, 'mint', 'mintD', 0.35)
        # a tea towel hanging over the left door
        k.rb(-1.5, -0.6, yf - 0.16, yf - 0.1, 3.0, 4.6, 'towel', ch=0.02, seg=1)
        for z in (3.3, 3.5, 4.1, 4.3):
            k.bx(-1.48, -0.62, yf - 0.165, yf - 0.161, z, z + 0.06, 'towelR', ink=False)
    else:   # corner: a blind panel and a narrow door
        k.rb(x0 + 0.06, -0.4, yf - 0.05, yf + EMB, 0.75, 4.9, 'mintD', ch=0.03, seg=1)
        _door(k, -0.34, x1 - 0.06, 0.75, 4.9, yf, 'mint', 'mintD', -0.0)
    if kind == 'S':
        # the sink: a white enamel basin set in the top, a chrome swan-neck tap, a drainer with plates in a rack
        k.rb(x0, -0.9, Y0 - 0.22, Y1, TOPK - 0.36, TOPK, 'butcher', ch=0.06, seg=1)
        k.rb(0.9, x1, Y0 - 0.22, Y1, TOPK - 0.36, TOPK, 'butcher', ch=0.06, seg=1)
        k.rb(-0.9, 0.9, Y0 - 0.22, -1.1, TOPK - 0.36, TOPK, 'butcher', ch=0.04, seg=1)
        k.rb(-0.9, 0.9, 1.0, Y1, TOPK - 0.36, TOPK, 'butcher', ch=0.04, seg=1)
        k.lathe([(0.0, TOPK - 1.0), (0.85, TOPK - 1.0), (0.95, TOPK - 0.15), (1.02, TOPK + 0.05), (0.98, TOPK + 0.08), (0.9, TOPK - 0.12), (0.0, TOPK - 0.9)],
                'enamel', seg=16, x=0.0, y=-0.05, sx=0.92, sy=1.06)
        k.cylr(0.0, -0.05, TOPK - 0.92, 0.12, 0.03, 'steelD', seg=10, ink=False)
        k.lathe([(0.2, 0.0), (0.16, 0.25), (0.08, 0.35), (0.08, 1.3)], 'chrome', seg=10, x=0.0, y=1.4, z=TOPK)
        k.tube([(0.0, 1.4, TOPK + 1.3), (0.0, 1.3, TOPK + 1.9), (0.0, 0.8, TOPK + 2.0), (0.0, 0.45, TOPK + 1.6)], 0.075, 'chrome', seg=10)
        for s in (-1, 1):
            k.lathe([(0.1, 0.0), (0.1, 0.2), (0.18, 0.25), (0.0, 0.32)], 'chrome', seg=8, x=s * 0.45, y=1.4, z=TOPK)
            k.lathe([(0.06, 0.0), (0.06, 0.03), (0.0, 0.06)], 'cherry' if s < 0 else 'cardB', seg=8, x=s * 0.45, y=1.4, z=TOPK + 0.32, ink=False)
        # drip rack with plates on the right
        for i in range(4):
            x = 1.15 + i * 0.2
            k.lathe([(0.0, 0.0), (0.52, 0.0), (0.55, 0.06), (0.0, 0.06)], 'enamel' if i % 2 else 'tileM', seg=14, x=x, y=0.0, z=TOPK + 0.6, rot=(0, 90, 0))
        k.tube([(1.0, -0.7, TOPK + 0.02), (1.0, 0.7, TOPK + 0.02), (1.9, 0.7, TOPK + 0.02), (1.9, -0.7, TOPK + 0.02), (1.0, -0.7, TOPK + 0.02)], 0.03, 'chrome', seg=6,
               ink=False)
        for x in (1.05, 1.45, 1.85):
            k.tube([(x, -0.6, TOPK), (x, -0.6, TOPK + 0.9)], 0.025, 'chrome', seg=6, ink=False)
    else:
        _worktop(k, x0, x1, rnd)
    if kind in ('A', 'D', 'C'):
        _upper(k, x0, x1, glass=(kind == 'D'))
    # worktop things: a canister set (A), a toaster (D), a jar of utensils (C)
    if kind == 'A':
        for i, (x, h, c) in enumerate(((-1.4, 1.2, 'cardR'), (-0.8, 0.95, 'cardY'), (-0.3, 0.75, 'cardB'))):
            k.lathe([(0.26, 0.0), (0.28, 0.05), (0.28, h - 0.1), (0.26, h)], c, seg=14, x=x, y=1.0, z=TOPK + 0.004 + 0.004 * i)
            k.lathe([(0.27, 0.0), (0.27, 0.12), (0.12, 0.16), (0.08, 0.26), (0.0, 0.28)], 'chrome', seg=14, x=x, y=1.0, z=TOPK + h + 0.008 + 0.004 * i)
    elif kind == 'D':
        k.rb(0.4, 1.6, 0.2, 1.2, TOPK, TOPK + 1.15, 'chrome', ch=0.25, seg=2)
        for x in (0.75, 1.25):
            k.rb(x - 0.12, x + 0.12, 0.35, 1.05, TOPK + 1.12, TOPK + 1.16, 'black', ch=0.01, seg=1, ink=False)
        k.rb(1.6, 1.68, 0.6, 0.8, TOPK + 0.3, TOPK + 0.7, 'black', ch=0.02, seg=1)
    elif kind == 'C':
        k.lathe([(0.3, 0.0), (0.34, 0.6), (0.3, 0.9)], 'tileM', seg=14, x=-1.2, y=0.8, z=TOPK)
        for i in range(4):
            a = i / 4 * 2 * math.pi
            k.tube([(-1.2 + math.cos(a) * 0.12, 0.8 + math.sin(a) * 0.12, TOPK + 0.3), (-1.2 + math.cos(a) * 0.3, 0.8 + math.sin(a) * 0.3, TOPK + 1.9)], 0.04,
                   'wood' if i % 2 else 'steel', seg=6, ink=False)
    k.col(x0, x1, Y0 - 0.22, Y1, 0.0, TOPK)
    k.finish(name, ao=ao)


# ================================================================ the range cooker (landmark, zone 1) and its hood
def range_cooker(k, ao):
    """Landmark_Range [6, 4]: a freestanding enamel range: the oven door with its window (racks and a baking tray
    inside), the chrome bar handle, a warming drawer, a control panel with six knobs and a dial clock, the cast-iron
    hob with a stock pot and a kettle, a backguard shelf with spice jars"""
    k.begin()
    rnd = random.Random(9)
    x0, x1 = -3.0, 3.0
    k.rb(x0 + 0.1, x1 - 0.1, Y0 + 0.2, Y1, 0.0, 0.5, 'black', ch=0.02, seg=1)
    for x in (x0 + 0.35, x1 - 0.35):
        k.lathe([(0.2, 0.0), (0.24, 0.3), (0.18, 0.48)], 'chrome', seg=10, x=x, y=Y0 + 0.4)
    k.rb(x0, x1, Y0, Y1, 0.5, TOPK - 0.2, 'enamel', ch=0.08, seg=1)
    k.rb(x0 - 0.05, x1 + 0.05, Y0 - 0.05, Y1, TOPK - 0.25, TOPK, 'cherry', ch=0.05, seg=1)
    yf = Y0
    # oven door
    k.rb(x0 + 0.2, x1 - 0.2, yf - 0.12, yf + EMB, 1.4, 4.0, 'enamel', ch=0.06, seg=1)
    k.rb(-1.9, 1.9, yf - 0.125, yf - 0.1, 1.85, 3.45, 'glassD', ch=0.02, seg=1, ink=False)
    for z in (2.2, 2.9):
        k.rb(-1.7, 1.7, yf - 0.098, yf - 0.05, z - 0.02, z + 0.02, 'steelD', ch=0.005, seg=1, ink=False)
    k.rb(-1.2, 1.2, yf - 0.097, yf - 0.06, 2.24, 2.32, 'steel', ch=0.01, seg=1, ink=False)
    N.frame_bars(k, -1.9, 1.9, 1.85, 3.45, yf - 0.12, 0.08, 0.04, 'chrome', ch=0.01)
    k.tube([(-2.2, yf - 0.4, 3.75), (2.2, yf - 0.4, 3.75)], 0.07, 'chrome', seg=12)
    for s in (-1, 1):
        k.tube([(s * 2.0, yf - 0.12, 3.75), (s * 2.0, yf - 0.4, 3.75)], 0.05, 'chrome', seg=8, ink=False)
    # warming drawer
    _drawer(k, x0 + 0.25, x1 - 0.25, 0.6, 1.25, yf + 0.0, 'enamel')
    # control panel: six knobs and a dial clock
    k.rb(x0 + 0.1, x1 - 0.1, yf - 0.06, yf + EMB, 4.15, 4.95, 'chrome', ch=0.04, seg=1)
    for i in range(6):
        x = -2.5 + i * 0.9 + (0.5 if i >= 3 else 0.0)
        k.lathe([(0.2, 0.0), (0.22, 0.05), (0.17, 0.2), (0.14, 0.24), (0.0, 0.25)], 'black', seg=12, x=x, y=yf - 0.06, z=4.55, rot=(90, 0, 0))
        k.rb(x - 0.02, x + 0.02, yf - 0.32, yf - 0.29, 4.6, 4.72, 'paper', ch=0.005, seg=1, ink=False)
    k.cylr(0.0, yf - 0.06, 4.55, 0.3, 0.06, 'cherry', seg=16, rot=(90, 0, 0), ch=0.02)
    k.cylr(0.0, yf - 0.12, 4.55, 0.24, 0.01, 'enamel', seg=16, rot=(90, 0, 0), ink=False)
    N.drawing(k, [{'pts': [(-0.01, 4.55), (0.01, 4.55), (0.02, 4.74), (-0.02, 4.74)], 'c': 'black', 'ink': False},
                  {'pts': [(-0.01, 4.54), (0.0, 4.56), (0.13, 4.5), (0.12, 4.48)], 'c': 'black', 'ink': False}], yf - 0.135, ink=None)
    # hob: four burners under cast-iron grates, a stock pot, a kettle
    for (bx, by) in ((-1.6, -0.6), (1.6, -0.6), (-1.6, 0.9), (1.6, 0.9)):
        k.lathe([(0.55, 0.0), (0.55, 0.05), (0.4, 0.1), (0.0, 0.1)], 'black', seg=14, x=bx, y=by, z=TOPK)
        for a in (0, 90):
            k.push(bx, by, a, z=TOPK + 0.1)
            k.rb(-0.75, 0.75, -0.04, 0.04, 0.005 if a else 0.0, 0.1 - (0.005 if a else 0.0), 'black', ch=0.01, seg=1)
            k.pop()
    k.lathe([(0.0, 0.0), (0.95, 0.0), (1.0, 0.05), (1.0, 1.5), (1.05, 1.6), (0.98, 1.62), (0.0, 1.62)], lambda i: 'steelD' if i == 4 else 'steel', seg=18, x=-1.6, y=-0.6,
            z=TOPK + 0.2)
    k.lathe([(0.98, 0.0), (0.7, 0.18), (0.15, 0.24), (0.15, 0.36), (0.22, 0.4), (0.0, 0.44)], 'steel', seg=18, x=-1.6, y=-0.6, z=TOPK + 1.82)
    for s in (-1, 1):
        k.tube([(-1.6 + s * 0.98, -0.6, TOPK + 1.4), (-1.6 + s * 1.25, -0.6, TOPK + 1.42), (-1.6 + s * 1.25, -0.6, TOPK + 1.2), (-1.6 + s * 1.0, -0.6, TOPK + 1.18)],
               0.05, 'black', seg=8, ink=False)
    k.lathe([(0.0, 0.0), (0.6, 0.0), (0.72, 0.4), (0.62, 0.95), (0.3, 1.15), (0.2, 1.2), (0.0, 1.22)], 'cherry', seg=16, x=1.6, y=0.9, z=TOPK + 0.2)
    k.tube([(1.6 + 0.62, 0.9, TOPK + 0.6), (1.6 + 1.0, 0.9, TOPK + 0.95), (1.6 + 1.15, 0.9, TOPK + 1.1)], 0.07, 'cherry', seg=8)
    k.tube([(1.3, 0.9, TOPK + 1.0), (1.4, 0.9, TOPK + 1.6), (1.8, 0.9, TOPK + 1.6), (1.9, 0.9, TOPK + 1.0)], 0.05, 'black', seg=8)
    # backguard with a shelf of spice jars
    k.rb(x0, x1, Y1 - 0.3, Y1, TOPK, TOPK + 2.4, 'enamel', ch=0.06, seg=1)
    k.rb(x0, x1, Y1 - 0.75, Y1 - 0.28, TOPK + 2.4, TOPK + 2.55, 'cherry', ch=0.04, seg=1)
    for i in range(5):
        x = -2.4 + i * 1.2 + rnd.uniform(-0.05, 0.05)
        c = ('cardR', 'cardY', 'leaf', 'kraft', 'cardG')[i]
        k.lathe([(0.2, 0.0), (0.2, 0.55), (0.18, 0.6)], 'glass', seg=10, x=x, y=Y1 - 0.5, z=TOPK + 2.55, ink=False)
        k.lathe([(0.17, 0.02), (0.17, 0.45), (0.0, 0.45)], c, seg=10, x=x, y=Y1 - 0.5, z=TOPK + 2.56)
        k.lathe([(0.21, 0.0), (0.21, 0.15), (0.0, 0.15)], 'black', seg=10, x=x, y=Y1 - 0.5, z=TOPK + 3.15)
    k.text('ROYAL QUEEN', 0.3, 0.0, Y1 - 0.304, TOPK + 1.5, 'cherry', font='serif', maxw=3.5, shadow='cherryD')
    k.col(x0, x1, Y0 - 0.1, Y1, 0.0, TOPK)
    k.finish('Landmark_Range', ao=ao)
    # the hood over it, up to the ceiling
    k.begin()
    st = []
    for z, w, d in ((12.0, 3.4, 2.2), (12.6, 3.3, 2.1), (14.2, 1.4, 1.2), (CEIL + 0.2, 1.4, 1.2)):
        st.append((z, [(-w, Y1 - 0.02 - 2 * d), (w, Y1 - 0.02 - 2 * d), (w, Y1 - 0.02), (-w, Y1 - 0.02)]))
    N.loft_rings(k, [(z, N.rounded(p[0][0], p[1][0], p[0][1], p[2][1], 0.15, n=2)) for z, p in st], lambda zm: 'chrome' if zm < 13 else 'steel', cap_bottom=True)
    k.rb(-3.3, 3.3, Y1 - 4.4, Y1 - 0.02, 11.85, 12.05, 'cherry', ch=0.05, seg=1)
    for i in range(6):
        x = -2.5 + i * 1.0
        k.rb(x - 0.3, x + 0.3, Y1 - 4.0, Y1 - 0.4, 11.82, 11.86, 'steelD', ch=0.01, seg=1, ink=False)
    k.finish('Landmark_RangeHood', ao=ao)


# ================================================================ island and the book stair
def island(k, ao):
    """Island [12, 6]: mint cabinets both sides (doors and drawers), a butcher-block top at 5.4 m (walkable) with
    things on it: a fruit bowl, a cutting board with carrots and a knife, an open cookbook, salt and pepper"""
    k.begin()
    rnd = random.Random(11)
    x0, x1, y0, y1 = -5.6, 5.6, -2.4, 2.4
    k.rb(x0 + 0.1, x1 - 0.1, y0 + 0.3, y1 - 0.3, 0.0, 0.62, 'mintD', ch=0.02, seg=1)
    k.rb(x0, x1, y0, y1, 0.6, TOPK - 0.36, 'mint', ch=0.04, seg=1)
    for face in (-1, 1):
        k.push(0, 0, 0 if face < 0 else 180)
        for i in range(3):
            xa = x0 + 0.08 + i * (x1 - x0 - 0.16) / 3
            xb = xa + (x1 - x0 - 0.16) / 3 - 0.06
            if i == 1:
                for (za, zb) in ((0.75, 2.6), (2.7, 4.9)):
                    _drawer(k, xa, xb, za, zb, y0, 'mint')
            else:
                _door(k, xa, xb, 0.75, 4.9, y0, 'mint', 'mintD', xb - 0.4 if i == 0 else xa + 0.4)
        k.pop()
    k.rb(x0 - 0.3, x1 + 0.3, y0 - 0.3, y1 + 0.3, TOPK - 0.36, TOPK, 'butcher', ch=0.08, seg=1)
    for i in range(1, 8):
        y = y0 - 0.3 + (y1 - y0 + 0.6) * i / 8
        k.bx(x0 - 0.24, x1 + 0.24, y - 0.012, y + 0.012, TOPK - 0.003, TOPK + 0.0025, 'butcherD', ink=False)
    # fruit bowl
    k.lathe([(0.0, 0.0), (0.5, 0.0), (0.95, 0.35), (1.15, 0.7), (1.1, 0.72), (0.9, 0.42), (0.0, 0.1)], lambda i: 'cherry' if i < 3 else 'enamel', seg=16, x=-3.4,
            y=0.4, z=TOPK)
    for i, (dx, dy, c) in enumerate(((-0.35, 0.2, 'apple'), (0.35, 0.1, 'orange'), (0.0, -0.35, 'appleG'))):
        _fruit(k, -3.4 + dx, 0.4 + dy, TOPK + 0.3 + 0.03 * i, 0.42, c)
    _banana(k, -3.2, 0.7, TOPK + 0.85)
    # cutting board, carrots, knife
    k.rb(0.4, 3.2, -1.4, 0.4, TOPK, TOPK + 0.18, 'wood', ch=0.04, seg=1)
    for i in range(3):
        y = -1.0 + i * 0.45
        k.lathe([(0.0, 0.0), (0.16, 0.1), (0.13, 0.9), (0.0, 1.3)], 'carrot', seg=10, x=0.9, y=y, z=TOPK + 0.34, rot=(0, 90, 6 * i))
        for j in range(3):
            k.tube([(0.85, y, TOPK + 0.34), (0.5 - 0.1 * j, y + (j - 1) * 0.12, TOPK + 0.5 + 0.08 * j)], 0.035, 'leaf' if j % 2 else 'leaf3', seg=5, ink=False)
    for i in range(4):
        x = 2.2 + i * 0.22
        k.cylr(x, -0.9, TOPK + 0.18 + 0.004 * i, 0.15, 0.08, 'carrot', seg=12, ink=False)
    k.rb(1.9, 3.0, -0.2, 0.0, TOPK + 0.18, TOPK + 0.22, 'steel', ch=0.006, seg=1)
    k.rb(1.3, 1.9, -0.22, 0.02, TOPK + 0.18, TOPK + 0.3, 'black', ch=0.03, seg=1)
    # an open cookbook (illustrated pages)
    k.push(3.9, 1.2, -12, z=TOPK)
    k.rb(-0.95, 0.95, -0.7, 0.7, 0.0, 0.08, 'cherry', ch=0.02, seg=1)
    k.rb(-0.9, -0.03, -0.66, 0.66, 0.08, 0.16, 'paper', ch=0.02, seg=1)
    k.rb(0.03, 0.9, -0.66, 0.66, 0.08, 0.16, 'paper', ch=0.02, seg=1)
    old = k.m.parent
    k.m.parent = old @ mat_trs((0, 0, 0.165), (-90, 0, 0))
    N.drawing(k, [
        {'pts': N.circle(-0.45, 0.15, 0.3, n=16, sz=0.6), 'c': 'enamel', 'hi': 'paper'},
        {'pts': N.circle(-0.45, 0.2, 0.22, n=14, sz=0.45, bump=0.12, nb=6), 'c': 'crust', 'hi': 'crumb'},
        {'pts': N.circle(-0.55, 0.24, 0.05, n=8), 'c': 'apple'},
        {'pts': N.circle(-0.35, 0.22, 0.05, n=8), 'c': 'apple'},
        {'polys': [[(-0.8, -0.2 - 0.08 * i), (-0.1, -0.2 - 0.08 * i), (-0.1, -0.23 - 0.08 * i), (-0.8, -0.23 - 0.08 * i)] for i in range(4)], 'c': 'steelD', 'ink': False},
        {'polys': [[(0.15, 0.4 - 0.08 * i), (0.8, 0.4 - 0.08 * i), (0.8, 0.37 - 0.08 * i), (0.15, 0.37 - 0.08 * i)] for i in range(10)], 'c': 'steelD', 'ink': False},
    ], 0.0, ink='black')
    k.m.parent = old
    k.pop()
    # salt and pepper
    for i, c in enumerate(('enamel', 'black')):
        k.lathe([(0.0, 0.0), (0.22, 0.0), (0.24, 0.5), (0.2, 0.7), (0.0, 0.78)], c, seg=12, x=4.6 + i * 0.55, y=-1.6, z=TOPK)
    # walkable top, solid body
    k.wcol(x0 - 0.3, x1 + 0.3, y0 - 0.3, y1 + 0.3, 0.0, TOPK)
    k.col(-4.5, -2.3, -0.7, 1.5, TOPK, TOPK + 0.75)
    k.finish('Island', ao=ao)


def _fruit(k, x, y, z, r, c):
    """an apple / orange: a lathed fruit with a dimple, a stem and a leaf"""
    if c == 'orange':
        k.lathe([(0.0, -r), (r * 0.7, -r * 0.7), (r, 0.0), (r * 0.7, r * 0.7), (r * 0.2, r * 0.95), (0.0, r * 0.92)], 'orange', seg=14, x=x, y=y, z=z)
        k.lathe([(0.0, 0.0), (r * 0.12, 0.0), (0.0, r * 0.06)], 'leaf2', seg=6, x=x, y=y, z=z + r * 0.92, ink=False)
        return
    k.lathe([(0.0, -r * 0.85), (r * 0.45, -r * 0.92), (r * 0.9, -r * 0.5), (r, 0.1), (r * 0.8, r * 0.7), (r * 0.35, r * 0.85), (0.0, r * 0.7)], c, seg=14, x=x, y=y, z=z)
    k.tube([(x, y, z + r * 0.68), (x + r * 0.05, y, z + r * 1.05)], r * 0.05, 'woodD', seg=5, ink=False)
    k.push(x + r * 0.05, y, 0, z=z + r * 1.0)
    N.UD.blade(k, (0, 0, 0), 0.4, r * 0.7, r * 0.3, rise=0.3, droop=0.2, teeth=1, notch=0.9, sweep=0.2, fold=0.2, th=0.012, color='leaf', ink=False, base_w=0.25)
    k.pop()


def _banana(k, x, y, z):
    pts = [(x - 0.5, y, z + 0.25), (x - 0.25, y, z + 0.05), (x + 0.15, y, z), (x + 0.5, y, z + 0.15), (x + 0.65, y, z + 0.35)]
    k.tube(pts, 0.11, 'banana', seg=7, r1=0.07)
    k.tube([pts[-1], (x + 0.72, y, z + 0.45)], 0.04, 'woodD', seg=5, ink=False)


def book_stair(k, ao):
    """BookStair [2, 11]: a stair of 16 giant cookbooks (each a step 0.34 m high and 0.68 m deep) rising north to the
    island's top: cloth covers in six colours, cream page blocks, spines with title bands; walkable"""
    k.begin()
    rnd = random.Random(21)
    n, rise, run = 16, TOPK / 16, 11.0 / 16
    cols = ['cherry', 'cardB', 'cardY', 'leaf', 'purple', 'mintD', 'crust', 'cardR']
    for i in range(n):
        y0 = -5.5 + i * run
        y1 = 5.5 if i == n - 1 else y0 + run + 0.03
        top = (i + 1) * rise
        c = cols[i % len(cols)]
        w = 0.9 + 0.08 * ((i * 7) % 3)
        k.push(0, (y0 + y1) / 2, 180 if i % 2 else 0)
        h0 = top - rise - 0.002 * (i % 2)
        N.book(k, -w, w, -(y1 - y0) / 2, (y1 - y0) / 2, h0, top, c, 'paper', band=('cardY' if c != 'cardY' else 'cherry') if i % 2 else None, ink=i % 2 == 0)
        k.pop()
        k.wcol(-1.0, 1.0, y0, 5.85 if i == n - 1 else min(y1, 5.5), 0.0, top)   # the top step reaches into the island (one nav surface)
    for s in (-1, 1):
        k.col(*sorted((s * 1.0, s * 1.02)), -5.5, 5.5, 0.0, 0.01)
    k.finish('BookStair', ao=ao)


# ================================================================ the fridge (landmark, zone 2)
def fridge(k, ao):
    """Landmark_Fridge [5, 4]: a rounded retro fridge-freezer 10.8 m tall: the body with soft shoulders, the freezer
    door and the main door (a recessed seam, rubber seals), long chrome handles on stand-offs, the FROSTY KING badge,
    a toe grille on feet; magnets holding a child's drawings (a house with the sun, a cat, a rainbow), a shopping
    list and a postcard"""
    k.begin()
    rnd = random.Random(31)
    x0, x1, y0, y1 = -2.25, 2.25, -1.9, 2.0 - GAP
    H = 10.8
    st = []
    for z, kk in ((0.5, 0.0), (H - 0.6, 0.0), (H - 0.25, 0.08), (H - 0.05, 0.2), (H, 0.32)):
        st.append((z, N.rounded(x0 + kk, x1 - kk, y0 + kk, y1, 0.55 - kk * 0.5, n=3)))
    N.loft_rings(k, [(z, [(a, b) for a, b in pts]) for z, pts in st], lambda zm: 'enamel')
    k.rb(x0 + 0.3, x1 - 0.3, y0 + 0.3, y1 - 0.2, 0.0, 0.55, 'steelD', ch=0.04, seg=1)
    for x in (x0 + 0.5, x1 - 0.5):
        k.lathe([(0.2, 0.0), (0.22, 0.25), (0.16, 0.5)], 'chrome', seg=10, x=x, y=y0 + 0.5)
    for i in range(7):
        x = -1.5 + i * 0.5
        k.rb(x - 0.08, x + 0.08, y0 + 0.24, y0 + 0.32, 0.12, 0.45, 'black', ch=0.02, seg=1, ink=False)
    # doors: the freezer (7.4 - 10.4) and the main door (0.7 - 7.2), proud of the body with rubber seals
    for (za, zb) in ((0.7, 7.2), (7.4, H - 0.45)):
        k.rb(x0 + 0.08, x1 - 0.08, y0 - 0.14, y0 + 0.02, za, zb, 'enamel', ch=0.12, seg=2)
        k.rb(x0 + 0.06, x1 - 0.06, y0 - 0.02, y0 + 0.04, za - 0.03, zb + 0.03, 'rubber', ch=0.01, seg=1, ink=False)
    for (za, zb) in ((3.2, 6.6), (7.9, 9.9)):
        k.tube([(1.75, y0 - 0.14, za), (1.75, y0 - 0.5, za + 0.1), (1.75, y0 - 0.5, zb - 0.1), (1.75, y0 - 0.14, zb)], 0.08, 'chrome', seg=12)
    k.rb(-1.0, 1.0, y0 - 0.18, y0 - 0.13, 8.95, 9.55, 'chrome', ch=0.03, seg=1)
    k.text('FROSTY KING', 0.32, 0.0, y0 - 0.184, 9.12, 'cherry', font='script', maxw=1.8, shadow='cherryD')
    # magnets and the papers they hold (each drawn like a child's crayon drawing, inked)
    yd = y0 - 0.145

    def paper(x, z, w, h, ang, art):
        k.push(x, yd, 0)
        old = k.m.parent
        k.m.parent = old @ mat_trs((0, 0, z), (0, ang, 0))
        k.rb(-w / 2, w / 2, -0.012, 0.0, -h / 2, h / 2, 'paper', ch=0.004, seg=1, ink=False)
        art(-w / 2, w / 2, -h / 2, h / 2)
        k.m.parent = old
        k.pop()

    def house(a, b, c, d):
        N.drawing(k, [
            {'pts': [(a + 0.1, c + 0.1), (b - 0.1, c + 0.1), (b - 0.1, c + 0.55), (a + 0.1, c + 0.55)], 'c': 'cardY', 'hi': 'paper'},
            {'pts': [(a + 0.02, c + 0.55), (b - 0.02, c + 0.55), ((a + b) / 2, c + 0.9)], 'c': 'cardR', 'sh': 'cherryD'},
            {'pts': [((a + b) / 2 - 0.08, c + 0.1), ((a + b) / 2 + 0.08, c + 0.1), ((a + b) / 2 + 0.08, c + 0.35), ((a + b) / 2 - 0.08, c + 0.35)], 'c': 'woodD'},
            {'pts': N.circle(a + 0.25, c + 0.42, 0.06, n=8), 'c': 'cardB'},
            {'pts': N.circle(b - 0.18, d - 0.18, 0.11, n=12, bump=0.15, nb=8), 'c': 'banana', 'hi': 'paper'},
            {'polys': [[(a + 0.05 + i * 0.12, c + 0.06), (a + 0.1 + i * 0.12, c + 0.06), (a + 0.08 + i * 0.12, c + 0.2)] for i in range(6)], 'c': 'leaf', 'ink': False},
        ], -0.016, ink='black', out=0.01)

    def cat(a, b, c, d):
        xm, zm = (a + b) / 2, (c + d) / 2
        N.drawing(k, [
            {'pts': N.circle(xm, zm - 0.12, 0.2, n=14, sz=0.8), 'c': 'orange', 'hi': 'banana'},
            {'pts': N.circle(xm, zm + 0.15, 0.13, n=12), 'c': 'orange', 'hi': 'banana'},
            {'pts': [(xm - 0.12, zm + 0.2), (xm - 0.04, zm + 0.26), (xm - 0.1, zm + 0.34)], 'c': 'orange'},
            {'pts': [(xm + 0.12, zm + 0.2), (xm + 0.04, zm + 0.26), (xm + 0.1, zm + 0.34)], 'c': 'orange'},
            {'pts': [(xm + 0.15, zm - 0.2), (xm + 0.32, zm - 0.05), (xm + 0.3, zm + 0.02), (xm + 0.13, zm - 0.14)], 'c': 'orange'},
            {'pts': N.circle(xm - 0.05, zm + 0.16, 0.02, n=6), 'c': 'black', 'ink': False},
            {'pts': N.circle(xm + 0.05, zm + 0.16, 0.02, n=6), 'c': 'black', 'ink': False},
        ], -0.016, ink='black', out=0.01)

    def rainbow(a, b, c, d):
        xm = (a + b) / 2
        parts = []
        for i, col in enumerate(('cardR', 'orange', 'banana', 'leaf', 'cardB', 'purple')):
            r0, r1 = 0.42 - i * 0.05, 0.37 - i * 0.05
            arc = [(xm + math.cos(t) * r0, c + 0.12 + math.sin(t) * r0) for t in [j * math.pi / 10 for j in range(11)]]
            arc += [(xm + math.cos(t) * r1, c + 0.12 + math.sin(t) * r1) for t in [j * math.pi / 10 for j in range(10, -1, -1)]]
            parts.append({'polys': [arc[j:j + 2] + arc[len(arc) - 2 - j:len(arc) - j] for j in range(0, 10)], 'c': col, 'ink': i == 0})
        parts.append({'pts': N.circle(xm - 0.3, c + 0.13, 0.1, n=10, sx=1.5, bump=0.15, nb=5), 'c': 'paper', 'hi': 'enamel'})
        parts.append({'pts': N.circle(xm + 0.3, c + 0.13, 0.1, n=10, sx=1.5, bump=0.15, nb=5), 'c': 'paper', 'hi': 'enamel'})
        N.drawing(k, parts, -0.016, ink='black', out=0.01)

    def notes(a, b, c, d):
        k.text('SHOPPING', 0.07, (a + b) / 2, -0.016, d - 0.13, 'cardB', font='script', maxw=b - a - 0.1)
        for i, w in enumerate(('milk', 'eggs', 'bread', 'apples', 'cat food')):
            k.text(w, 0.055, a + 0.08, -0.016, d - 0.26 - i * 0.1, 'black', font='script', align='l')

    paper(-1.0, 5.4, 1.0, 1.2, 4, house)
    paper(0.55, 4.3, 0.9, 0.9, -6, cat)
    paper(-0.9, 2.7, 1.1, 0.8, -3, rainbow)
    paper(0.6, 2.4, 0.7, 0.85, 5, notes)
    for (x, z, c) in ((-1.0, 5.95, 'cardR'), (0.55, 4.72, 'cardY'), (-0.9, 3.08, 'leaf'), (0.6, 2.8, 'purple'), (1.1, 6.5, 'cardB'), (-1.6, 1.4, 'orange')):
        k.lathe([(0.0, 0.0), (0.11, 0.0), (0.12, 0.05), (0.08, 0.1), (0.0, 0.11)], c, seg=10, x=x, y=yd - 0.004, z=z, rot=(90, 0, 0))
    k.col(x0, x1, y0 - 0.2, y1, 0.0, H)
    k.finish('Landmark_Fridge', ao=ao)


# ================================================================ dining table and chairs
def table(k, ao):
    """Table [10, 6]: a dining table 4.5 m high: turned legs, an apron, a gingham cloth over the top with a hem
    hanging all round, plates, cups and a jug of daisies"""
    k.begin()
    rnd = random.Random(41)
    x0, x1, y0, y1 = -4.6, 4.6, -2.6, 2.6
    T = 4.5
    for (x, y) in ((x0 + 0.4, y0 + 0.4), (x1 - 0.4, y0 + 0.4), (x1 - 0.4, y1 - 0.4), (x0 + 0.4, y1 - 0.4)):
        k.lathe([(0.22, 0.0), (0.26, 0.4), (0.22, 0.8), (0.3, 1.2), (0.22, 1.6), (0.18, 2.6), (0.26, 3.2), (0.3, 3.6), (0.3, T - 0.5)], 'wood', seg=12, x=x, y=y)
    k.rb(x0 + 0.2, x1 - 0.2, y0 + 0.2, y1 - 0.2, T - 0.55, T - 0.12, 'woodD', ch=0.04, seg=1)
    # the cloth: the top and its hem hanging 0.9 m, scalloped by the corners
    k.rb(x0 - 0.2, x1 + 0.2, y0 - 0.2, y1 + 0.2, T - 0.12, T, 'towel', ch=0.05, seg=1)
    st = []
    for i in range(9):
        x = x0 - 0.22 + (x1 - x0 + 0.44) * i / 8
        hang = 0.9 - 0.12 * math.sin(math.pi * i / 8)
        st.append((x, [(y0 - 0.25, T - 0.1), (y0 - 0.25, T - hang), (y0 - 0.21, T - hang), (y0 - 0.21, T - 0.1)]))
    N.loft_x(k, st, lambda i, j: 'towel' if i % 2 else 'towelR')
    k.push(0, 0, 180)
    N.loft_x(k, st, lambda i, j: 'towel' if i % 2 else 'towelR')
    k.pop()
    for i in range(1, 8):
        x = x0 + (x1 - x0) * i / 8
        k.rb(x - 0.12, x + 0.12, y0 - 0.15, y1 + 0.15, T - 0.003, T + 0.004, 'towelR', ch=0.002, seg=1, ink=False)
    # place settings: plates with cups, a jug of daisies
    for (x, y) in ((-2.6, -1.4), (2.6, -1.4), (-2.6, 1.4), (2.6, 1.4)):
        k.lathe([(0.0, 0.0), (0.6, 0.0), (0.72, 0.08), (0.75, 0.1), (0.0, 0.06)], 'enamel', seg=16, x=x, y=y, z=T)
        k.lathe([(0.0, 0.0), (0.22, 0.0), (0.27, 0.42), (0.0, 0.42)], 'tileM', seg=12, x=x + 0.95, y=y, z=T)
    k.lathe([(0.3, 0.0), (0.42, 0.5), (0.3, 1.0), (0.25, 1.2), (0.32, 1.3)], 'cardB', seg=14, x=0.0, y=0.0, z=T)
    for i in range(6):
        a = i / 6 * 2 * math.pi
        tip = (math.cos(a) * 0.55, math.sin(a) * 0.55, T + 2.0 + 0.2 * (i % 2))
        k.tube([(0.0, 0.0, T + 1.1), tip], 0.025, 'leaf2', seg=5, ink=False)
        daisy(k, rnd, tip)
    k.col(x0 - 0.2, x1 + 0.2, y0 - 0.2, y1 + 0.2, T - 0.55, T)
    for (x, y) in ((x0 + 0.4, y0 + 0.4), (x1 - 0.4, y0 + 0.4), (x1 - 0.4, y1 - 0.4), (x0 + 0.4, y1 - 0.4)):
        k.col(x - 0.3, x + 0.3, y - 0.3, y + 0.3, 0.0, T - 0.55)
    k.finish('Table', ao=ao)


def daisy(k, rnd, tip):
    """a daisy head: five white petals round a yellow centre"""
    for j in range(5):
        a = j / 5 * 2 * math.pi
        k.poly([(tip[0], tip[1], tip[2]), (tip[0] + math.cos(a - 0.3) * 0.22, tip[1] + math.sin(a - 0.3) * 0.22, tip[2] + 0.05),
                (tip[0] + math.cos(a + 0.3) * 0.22, tip[1] + math.sin(a + 0.3) * 0.22, tip[2] + 0.05)], 'paper', (0, 0, 1))
    k.cylr(tip[0], tip[1], tip[2], 0.07, 0.06, 'banana', seg=6, ink=False)


def chair(k, ao):
    """Chair [3, 3]: a kitchen chair, seat at 2.7 m: turned legs with stretchers, a red cushion tied on, a spindle
    back with a curved top rail; robots and people pass under the seat's edges"""
    k.begin()
    S = 2.7
    for (x, y) in ((-1.1, -1.1), (1.1, -1.1), (1.1, 1.1), (-1.1, 1.1)):
        k.lathe([(0.12, 0.0), (0.15, 0.3), (0.12, 0.6), (0.17, 1.0), (0.11, 1.4), (0.13, S - 0.15)], 'wood', seg=10, x=x, y=y)
    for (a, b) in (((-1.1, -1.1), (1.1, -1.1)), ((-1.1, 1.1), (1.1, 1.1)), ((-1.1, -1.1), (-1.1, 1.1)), ((1.1, -1.1), (1.1, 1.1))):
        k.tube([(a[0], a[1], 0.9), (b[0], b[1], 0.9)], 0.06, 'woodD', seg=8, ink=False)
    k.rb(-1.3, 1.3, -1.3, 1.3, S - 0.2, S, 'wood', ch=0.06, seg=1)
    k.rb(-1.15, 1.15, -1.2, 1.1, S, S + 0.3, 'towelR', ch=0.12, seg=2)
    for s in (-1, 1):
        k.tube([(s * 1.1, 1.15, S - 0.1), (s * 1.12, 1.25, S + 2.6)], 0.11, 'wood', seg=10)
    for i in range(5):
        x = -0.8 + i * 0.4
        k.tube([(x, 1.18, S), (x, 1.22, S + 2.3)], 0.05, 'wood', seg=8, ink=False)
    k.rb(-1.3, 1.3, 1.08, 1.4, S + 2.3, S + 2.75, 'woodD', ch=0.08, seg=1)
    k.col(-1.3, 1.3, -1.3, 1.3, S - 0.2, S + 0.3)
    k.col(-1.3, 1.3, 1.05, 1.4, S + 0.3, S + 2.75)
    for (x, y) in ((-1.1, -1.1), (1.1, -1.1), (1.1, 1.1), (-1.1, 1.1)):
        k.col(x - 0.16, x + 0.16, y - 0.16, y + 0.16, 0.0, S - 0.2)
    k.finish('Chair', ao=ao)


# ================================================================ build
def build(k, ao):
    wall(k, 'Wall_Paint', 'paint', ao)
    wall(k, 'Wall_Socket', 'paint', ao, _socket)
    wall(k, 'Wall_Clock', 'paint', ao, _clock)
    wall(k, 'Wall_Tile', 'tile', ao)
    for part in ('L', 'M', 'R'):
        window_part(k, part, ao)
        window_part(k, part, ao, kind='paint', suffix='P')     # the daylight windows along the papered walls
    corner(k, ao)
    gate(k, ao)
    trail_wall(k, 'TrailWall', ao)
    trail_wall(k, 'TrailWall_Coats', ao, _coats)
    trail_wall(k, 'TrailWall_Radiator', ao, _radiator)
    hatch(k, ao)
    stand(k, ao)
    counter(k, 'Counter_A', 'A', ao)
    counter(k, 'Counter_D', 'D', ao)
    counter(k, 'Counter_Sink', 'S', ao)
    counter(k, 'Counter_C', 'C', ao)
    range_cooker(k, ao)
    island(k, ao)
    book_stair(k, ao)
    fridge(k, ao)
    table(k, ao)
    chair(k, ao)
