"""kit-undersea world (built with nm_kit.NKit): the domes' glass curtain, the glass tunnels, the airlock gate, the exit
hatch, the stand; and (build_far, kit-underseafar) the city's surroundings on the seabed.

Glass_A / Glass_B / Glass_Rib / Glass_Seat / Glass_Corner: one metre of a dome's glass curtain (9 m): a white shell
kerb with its teal kick band, the aluminium mullion, transoms and base rail, the ring beam at the top; the glazing
itself shows only as glints of light on its plane (the water outside is seen through it); a vent and a depth plaque
(B), a heavy rib with its sconce (Rib), a timber viewing bench (Seat), a round column at a corner (Corner).
Tunnel_A / Tunnel_B / Tunnel_C / TunnelEnd: one metre of a glass tunnel's side (modelled turned with its inside
toward +X, the way the passages place their modules): the kerb, a rib rising and curving over to meet the other
side's at the crown, purlins, glints, a handrail on its posts, a floor light; a bulkhead ring (B), a direction board
(C). GateFrame / GateShutter: the airlock portal in the curtain (with the curtain over it) and its sliding door.
Hatch (the exit airlock in the floor), Stand.
kit-underseafar: Dome_Crown / _B (over a 64 m zone: the four lunettes over the curtain and the ribbed crown, the lift
spine's top; B without it), Rock_Arch_A / B, Rocks_A / B, Kelp_A / B, Coral, Fish_Shoal, Shaft, Far_Dome, Far_Tower, Far_Tube,
Seabed_Light."""
import math
import random

import nm_kit as N
import nm58_kit as X
import nm62_kit as Q
from nm_kit import EMB

H = 9.0          # the curtain's height (the dome crown starts at its ring beam)
YF = -0.22       # the kerb's face (the module's -Y side faces the plaza)
YG = 0.15        # the glazing's plane


def glints(k, rnd, n, x0, x1, z0, z1, y, face=-1):
    """streaks of light on a glass plane (thin bars at a slant): the glazing read without a pane"""
    for i in range(n):
        x, z = rnd.uniform(x0 + 0.15, x1 - 0.15), rnd.uniform(z0 + 0.4, z1 - 0.4)
        L = rnd.uniform(0.35, 0.8)
        k.rbr(x, y + face * 0.004, z, 0.025, 0.003, L, 'glint', rot=(0, rnd.choice((-38, -32, 36)), 0), ch=0.0, ink=False)
        if rnd.random() < 0.6:
            k.rbr(x + 0.07, y + face * 0.009, z - 0.05, 0.012, 0.003, L * 0.6, 'glint', rot=(0, rnd.choice((-38, -32, 36)), 0), ch=0.0, ink=False)


# ================================================================ the glass curtain
def curtain(k, kind, ao):
    k.begin()
    rnd = random.Random({'A': 31, 'B': 37, 'Rib': 41, 'Seat': 43}[kind])
    E = 0.497      # runs stop 3 mm short of the module's ends (the next module's never share their faces)
    k.rb(-0.5, 0.5, YF, 0.5, 0.0, 0.55, 'shellW', ch=0.0, ink=False)
    k.rb(-E, E, YF - 0.006, YF + 0.02, 0.06, 0.2, 'shellT', ch=0.0, ink=False)
    k.rb(-E, E, YF - 0.03, YG + 0.08, 0.55, 0.62, 'alu', ch=0.0, ink=False)
    for z in (3.0, 6.0):
        k.rb(-E, E, YG - 0.04, YG + 0.04, z - 0.035, z + 0.035, 'alu', ch=0.0, ink=False)
    Q.bar(k, -0.04, 0.04, YG - 0.07, YG + 0.07, 0.62, H - 0.25, 'alu', ch=0.01)
    k.rb(-0.5, 0.5, YG - 0.3, YG + 0.2, H - 0.25, H + 0.2, 'shellW', ch=0.0, ink=False)
    k.rb(-E, E, YG - 0.306, YG - 0.296, H - 0.18, H - 0.02, 'shellT', ch=0.0, ink=False)
    glints(k, rnd, 2 if kind != 'B' else 3, -0.5, 0.5, 0.7, H - 0.3, YG)
    if kind == 'B':
        k.rb(-0.3, 0.3, YF - 0.008, YF + 0.004, 0.24, 0.46, 'steelD', ch=0.0, ink=False)
        for i in range(4):
            k.rb(-0.28, 0.28, YF - 0.014, YF - 0.008, 0.27 + i * 0.05, 0.29 + i * 0.05, 'steel', ch=0.0, ink=False)
        k.rb(-0.22, 0.22, YG - 0.075, YG - 0.07 + EMB, 1.55, 1.85, 'brass', ch=0.0, ink=False)
        k.text('DEPTH 38 M', 0.06, 0.0, YG - 0.08, 1.62, 'signK', face='y-', font='display', maxw=0.4)
    elif kind == 'Rib':
        k.rb(-0.12, 0.12, YG - 0.38, YG - 0.07, 0.9, H - 0.25, 'shellW', ch=0.03)
        k.rb(-0.16, 0.16, YG - 0.42, YG - 0.075, 0.62, 0.9, 'shellG', ch=0.02)
        for z in (2.2, 4.6, 7.0):
            k.rb(-0.125, 0.125, YG - 0.386, YG - 0.38 + EMB, z - 0.04, z + 0.04, 'shellT', ch=0.0, ink=False)
        k.rb(-0.09, 0.09, YG - 0.46, YG - 0.38, 3.0, 3.36, 'steelD', ch=0.02)
        k.rb(-0.07, 0.07, YG - 0.466, YG - 0.46 + EMB, 3.04, 3.32, 'lampC', ch=0.0, ink=False)
    elif kind == 'Seat':
        for x in (-0.38, 0.38):
            k.rb(x - 0.04, x + 0.04, YF - 0.26, YF - 0.02, 0.0, 0.42, 'steelD', ch=0.006)
        for i in range(4):
            y = YF - 0.27 + i * 0.065
            k.rb(-0.497, 0.497, y, y + 0.055, 0.42, 0.46, 'wood' if i % 2 else 'woodD', ch=0.006, ink=False)
        k.col(-0.5, 0.5, YF - 0.3, YF, 0.0, 0.46)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, H)
    k.finish('Glass_' + kind, ao=ao)


def curtain_corner(k, ao):
    k.begin()
    k.rb(-0.5, 0.5, -0.5, 0.5, 0.0, 0.55, 'shellW', ch=0.03)
    k.cylr(0.0, 0.0, 0.55, 0.42, H - 0.8, 'shellW', seg=16)
    for z in (0.6, 3.0, 6.0):
        k.cylr(0.0, 0.0, z, 0.45, 0.08, 'alu', seg=16, ink=False)
    k.rb(-0.5, 0.5, -0.5, 0.5, H - 0.25, H + 0.2, 'shellW', ch=0.03)
    k.cylr(0.3, -0.3, 3.1, 0.1, 0.24, 'steelD', seg=8, ink=False)
    k.cylr(0.3, -0.3, 3.06, 0.08, 0.04, 'lampC', seg=8, ink=False)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, H)
    k.finish('Glass_Corner', ao=ao)


# ================================================================ the tunnels
def tunnel(k, name, ao, extra=None, span=1.0):
    """one metre of a tunnel's side, its inside toward +X (the passage's walls are 2.25 m out from its middle): the
    kerb, a rib up and over to the crown, purlins, glints, a handrail, a floor light"""
    k.begin()
    rnd = random.Random(hash(name) % 997)
    k.push(0, 0, 90)
    E = 0.5 * span - 0.003
    k.rb(-0.5 * span, 0.5 * span, -0.2, 0.35, 0.0, 0.45, 'shellW', ch=0.0, ink=False)
    k.rb(-E, E, -0.206, -0.19, 0.06, 0.18, 'shellT', ch=0.0, ink=False)
    k.rb(-E, E, -0.214, -0.206, 0.28, 0.32, 'lampC', ch=0.0, ink=False)
    # the rib: up the side, over toward the crown (the far side's rib meets it there)
    cy, cz, R = -2.25, 1.7, 2.25
    pts = [(0.0, 0.0, 0.45), (0.0, 0.0, cz)]
    for i in range(1, 8):
        a = math.radians(90 * i / 7)
        pts.append((0.0, cy + math.cos(a) * R, cz + math.sin(a) * R))
    k.tube(pts, 0.055, 'alu', seg=6, ink=True)
    for (y, z) in ((0.0, 1.0), (0.0, cz), (cy + math.cos(math.radians(45)) * R, cz + math.sin(math.radians(45)) * R), (cy + 0.25, cz + R - 0.02)):
        k.tube([(-E, y, z), (E, y, z)], 0.025, 'aluD', seg=4, ink=False)
    for i in range(2):
        a = math.radians(rnd.uniform(20, 70))
        y, z = cy + math.cos(a) * (R + 0.02), cz + math.sin(a) * (R + 0.02)
        k.rbr(rnd.uniform(-0.3, 0.3), y, z, 0.25, 0.003, 0.02, 'glint', rot=(math.degrees(a) - 90, 0, 0), ch=0.0, ink=False)
    for (y, z) in ((0.08, 1.2),):
        k.rbr(rnd.uniform(-0.3, 0.3), y, z, 0.02, 0.003, 0.5, 'glint', rot=(0, 34, 0), ch=0.0, ink=False)
    # the handrail on a post at the module's middle
    k.tube([(0.0, -0.22, 0.45), (0.0, -0.32, 0.95)], 0.02, 'steel', seg=5, ink=False)
    k.tube([(-E, -0.33, 0.97), (E, -0.33, 0.97)], 0.024, 'steel', seg=6, ink=False)
    if extra:
        extra(k, rnd, E)
    k.pop()
    k.finish(name, ao=ao)


def _bulkhead(k, rnd, E):
    # the bulkhead frame: a flanged ring following the rib (its bolts, an orange band at hand height)
    cy, cz, R = -2.25, 1.7, 2.25
    pts = [(0.0, -0.08, 0.0), (0.0, -0.08, cz + 0.04)]
    for i in range(1, 10):
        a = math.radians(90 * i / 9)
        pts.append((0.0, cy + math.cos(a) * (R - 0.12), cz + 0.04 + math.sin(a) * (R - 0.12)))
    k.tube(pts, 0.11, 'shellW', seg=7, ink=True)
    for i in range(6):
        a = math.radians(90 * (i + 0.5) / 6)
        k.cylr(0.12, cy + math.cos(a) * (R - 0.2), cz + math.sin(a) * (R - 0.2), 0.025, 0.03, 'steelD', seg=6, rot=(0, 90, 0), ink=False)
    k.rb(-0.12, 0.12, -0.25, -0.05, 1.2, 1.32, 'shellO', ch=0.0, ink=False)


def _board(k, rnd, E):
    k.rb(-0.32, 0.32, -0.22, -0.2 + EMB, 1.3, 1.8, 'shellBD', ch=0.006)
    X.drawing(k, [{'pts': Q.arrow_pts(0.0, 1.62, 0.36, 0.06, 1), 'c': 'paper', 'ink': False}], -0.224)
    k.text('RESEARCH', 0.06, 0.0, -0.228, 1.38, 'paper', face='y-', font='display', maxw=0.56)


def tunnels(k, ao):
    tunnel(k, 'Tunnel_A', ao)
    tunnel(k, 'Tunnel_B', ao, _bulkhead)
    tunnel(k, 'Tunnel_C', ao, _board)
    tunnel(k, 'TunnelEnd', ao, span=0.97)


# ================================================================ the airlock, the hatch, the stand
def gate(k, ao):
    """GateFrame (half width 2.5): the airlock portal in the curtain: shell jambs with their rounded heads, the lintel,
    the chevron bands, the status lamp, the AIRLOCK board both ways, and the curtain on over it to the ring beam;
    GateShutter: the sliding door (a porthole, the chevron foot, handles)"""
    k.begin()
    for s in (-1, 1):
        a, b = sorted((s * 1.5, s * 2.5))
        k.rb(a, b, -0.5, 0.5, 0.0, 3.4, 'shellW', ch=0.05)
        k.lathe([(0.5, 0.0), (0.5, 0.2), (0.25, 0.45), (0.0, 0.5)], 'shellW', seg=10, x=(a + b) / 2, y=0.0, z=3.4, sx=1.0, sy=1.0)
        for yf, face in ((-0.5, -1), (0.5, 1)):
            xa, xb = sorted((s * 1.55, s * 2.2))
            X.hazard(k, xa, xb, 0.2, 1.0, yf, 'hazY', 'hazK', n=3, face=face)
    k.rb(-1.5, 1.5, -0.45, 0.45, 3.4, 4.0, 'shellW', ch=0.04)
    k.rb(-1.42, 1.42, -0.4, 0.4, 3.3, 3.4, 'steelD', ch=0.0, ink=False)
    for yf, face, fs in ((-0.45, -1, 'y-'), (0.45, 1, 'y+')):
        s = face
        k.rb(-0.9, 0.9, *sorted((yf, yf + s * 0.02)), 3.5, 3.9, 'shellBD', ch=0.006)
        k.text('AIRLOCK A2', 0.18, 0.0, yf + s * 0.024, 3.6, 'paper', face=fs, font='display', maxw=1.6)
        k.cylr(1.15, yf + s * 0.06, 3.7, 0.09, 0.06, 'lampC', seg=10, rot=(90 * -s, 0, 0), ink=False)
    # the curtain over the portal: mullions, transoms, the ring beam
    for x in (-2.0, -1.0, 0.0, 1.0, 2.0):
        Q.bar(k, x - 0.04, x + 0.04, YG - 0.07, YG + 0.07, 4.0 if abs(x) < 1.6 else 4.4, H - 0.25, 'alu', ch=0.01)
    for z in (6.0,):
        k.rb(-2.497, 2.497, YG - 0.04, YG + 0.04, z - 0.035, z + 0.035, 'alu', ch=0.0, ink=False)
    k.rb(-2.5, 2.5, YG - 0.3, YG + 0.2, H - 0.25, H + 0.2, 'shellW', ch=0.0, ink=False)
    rnd = random.Random(71)
    glints(k, rnd, 6, -2.5, 2.5, 4.4, H - 0.3, YG)
    k.col(-2.5, -1.5, -0.5, 0.5, 0.0, H)
    k.col(1.5, 2.5, -0.5, 0.5, 0.0, H)
    k.col(-1.5, 1.5, -0.5, 0.5, 3.4, H)
    k.finish('GateFrame', ao=ao)
    k.begin()
    k.rb(-1.5, 1.5, -0.06, 0.06, 0.0, 3.36, 'shellG', ch=0.03, ink=False)
    for s in (-1, 1):
        k.rb(-1.45, 1.45, *sorted((s * 0.06, s * 0.07)), 0.05, 3.3, 'shellW', ch=0.0, ink=False)
        k.cylr(0.0, s * 0.07, 2.1, 0.32, 0.02, 'steel', seg=16, rot=(90 * -s, 0, 0), ink=False)
        k.cylr(0.0, s * 0.09, 2.1, 0.24, 0.006, 'glassD', seg=16, rot=(90 * -s, 0, 0), ink=False)
        X.hazard(k, -1.45, 1.45, 0.06, 0.4, s * 0.07, 'hazY', 'hazK', n=8, face=s)
    obj = k.finish('GateShutter', ao=False)
    from kit_base import shutter_hull
    shutter_hull(k.pal, obj, h=3.36)
    k.tris[k.prefix + 'GateShutter'] = sum(len(p.vertices) - 2 for p in obj.data.polygons)


def hatch(k, ao):
    """the exit: the airlock hatch in the floor (a round lid with its hand wheel, the coaming with its chevrons, the
    stencil)"""
    k.begin()
    k.lathe([(1.15, 0.0), (1.15, 0.12), (0.95, 0.14), (0.0, 0.14)], 'steelD', seg=20)
    k.lathe([(0.95, 0.14), (0.95, 0.2), (0.0, 0.22)], 'steel', seg=20)
    for i in range(10):
        a = i / 10 * 2 * math.pi
        k.rbr(math.cos(a) * 1.05, math.sin(a) * 1.05, 0.136, 0.18, 0.06, 0.012, 'hazY' if i % 2 else 'hazK', rot=(0, 0, math.degrees(a) + 90), ch=0.0, ink=False)
    X.valve_wheel(k, 0.0, 0.0, 0.3, 0.32, 'shellO', hub='steelD', face='up')
    k.text('AIRLOCK OUT', 0.12, 0.0, -1.35, 0.01, 'hazY', face='up', font='display')
    k.finish('Hatch', ao=ao)


def stand(k, ao):
    """the stand: a white equipment trolley (two shelves, castors, a push bar)"""
    k.begin()
    for (x, y) in ((-0.55, -0.25), (0.55, -0.25), (-0.55, 0.25), (0.55, 0.25)):
        k.rb(x - 0.02, x + 0.02, y - 0.02, y + 0.02, 0.12, 0.95, 'alu', ch=0.004)
        k.cylr(x, y - 0.03, 0.06, 0.06, 0.04, 'rubber', seg=8, rot=(90, 0, 0), ink=False)
    for z in (0.3, 0.92):
        k.rb(-0.6, 0.6, -0.3, 0.3, z, z + 0.04, 'shellW', ch=0.008)
    k.tube([(0.6, -0.2, 0.96), (0.74, -0.2, 1.05), (0.74, 0.2, 1.05), (0.6, 0.2, 0.96)], 0.016, 'shellT', seg=6, ink=False)
    k.col(-0.65, 0.65, -0.32, 0.32, 0.0, 1.0)
    k.finish('Stand', ao=ao)


def build(k, ao):
    for kind in ('A', 'B', 'Rib', 'Seat'):
        curtain(k, kind, ao)
    curtain_corner(k, ao)
    tunnels(k, ao)
    gate(k, ao)
    hatch(k, ao)
    stand(k, ao)


# ================================================================ the surroundings (kit-underseafar)
CROWN_Z = H + 0.2


def dome_crown(k, ao, spine=True):
    """Dome_Crown: the glass dome over a 64 x 64 m zone, from the curtain's ring beam up: a sphere through the square's
    corners (its crown 33 m up), the four lunettes over the curtain (mullions every 2 m, transoms), the meridian ribs
    and the rings of the crown, glints, the lift spine's shaft rising to the crown's oculus"""
    k.begin()
    rnd = random.Random(901)
    S = 32.0
    R = math.hypot(S, S)
    z0 = CROWN_Z - 0.5

    def sph(x, y):
        return z0 + math.sqrt(max(0.0, R * R - x * x - y * y))
    # the lunettes: on each side, mullions from the ring beam up to the sphere, transoms where they fit
    for side in range(4):
        for i in range(1, 32):
            u = -S + i * 2.0
            x, y = [(u, -S), (S, u), (-u, S), (-S, -u)][side]
            top = sph(x, y)
            if top - CROWN_Z < 0.4:
                continue
            k.tube([(x, y, CROWN_Z), (x, y, top)], 0.06, 'alu', seg=4, ink=False)
        for zz in (14.0, 20.0, 26.0, 31.0):
            span = math.sqrt(max(0.0, R * R - (zz - z0) ** 2 - S * S))
            if span < 1.0:
                continue
            pts = [(-span, -S), (span, -S)] if side == 0 else [(S, -span), (S, span)] if side == 1 else [(span, S), (-span, S)] if side == 2 else [(-S, span), (-S, -span)]
            k.tube([(pts[0][0], pts[0][1], zz), (pts[1][0], pts[1][1], zz)], 0.05, 'alu', seg=4, ink=False)
        # the arched head of each lunette (the sphere's line over the side)
        arc = []
        for i in range(17):
            u = -S + i * 4.0
            x, y = [(u, -S), (S, u), (-u, S), (-S, -u)][side]
            arc.append((x, y, sph(x, y)))
        k.tube(arc, 0.18, 'shellW', seg=6, ink=True)
    # the crown: meridian ribs from the lunette heads to the oculus, rings
    for i in range(16):
        a = i / 16 * 2 * math.pi + math.pi / 16
        pts = []
        for j in range(11):
            r = 8.0 + (R * 0.72 - 8.0) * j / 10
            pts.append((math.cos(a) * r, math.sin(a) * r, sph(math.cos(a) * r, math.sin(a) * r)))
        k.tube(pts, 0.12, 'shellW', seg=5, ink=False)
    for r in (8.0, 15.0, 22.0):
        pts = [(math.cos(i / 32 * 2 * math.pi) * r, math.sin(i / 32 * 2 * math.pi) * r, sph(math.cos(i / 32 * 2 * math.pi) * r, 0)) for i in range(33)]
        k.tube(pts, 0.09, 'alu', seg=4, ink=False)
    k.lathe([(8.4, sph(8.0, 0) - 0.3), (8.4, sph(8.0, 0) + 0.4), (7.2, sph(8.0, 0) + 0.6), (7.2, sph(8.0, 0) - 0.2)], 'shellW', seg=24)
    # glints on the crown and the lunettes
    for i in range(40):
        a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(9, 30)
        x, y = math.cos(a) * r, math.sin(a) * r
        k.rbr(x, y, sph(x, y) - 0.05, 0.05, 1.6, 0.005, 'glint', rot=(0, 0, math.degrees(a) + 30), ch=0.0, ink=False)
    if not spine:
        k.lathe([(2.4, sph(0, 0) - 0.4), (2.4, sph(0, 0) + 0.3), (0.0, sph(0, 0) + 1.2)], 'shellW', seg=16)
        k.finish('Dome_Crown_B', ao=False)
        return
    # the lift spine's shaft from the spine's top (12 m) to the oculus
    k.lathe([(1.6, 12.0), (1.6, sph(0, 0) - 1.0), (2.4, sph(0, 0) - 0.4), (2.4, sph(0, 0) + 0.3), (0.0, sph(0, 0) + 1.2)], 'shellW', seg=16)
    for zz in range(14, int(sph(0, 0)) - 2, 3):
        k.lathe([(1.62, zz), (1.62, zz + 0.8)], 'glassD', seg=16, ink=False, caps=False)
    k.finish('Dome_Crown', ao=False)


def rocks(k, ao):
    """Rock_Arch_A / B (a natural arch of weathered rock over the sand, sponges on it), Rocks_A / B (boulder groups
    with coral heads), Coral (a clump of coral and sponges)"""
    def colf(f):
        z = f.normal.z
        return 'rockL' if z > 0.55 else ('rock' if z > -0.2 else 'rockD')
    for v, name in enumerate(('Rock_Arch_A', 'Rock_Arch_B')):
        k.begin()
        rnd = random.Random(911 + v)
        W, Hh = (14.0, 9.0) if v == 0 else (10.0, 7.0)
        path = []
        for i in range(9):
            t = i / 8
            path.append((-W / 2 + W * t, rnd.uniform(-0.4, 0.4), -1.0 + Hh * math.sin(math.pi * t) + 1.0))
        N.sweep_rings(k, path, lambda t: 1.6 + 1.2 * abs(t - 0.5) * 2, lambda z: 'rockL' if z > Hh * 0.75 else ('rock' if z > 2.0 else 'rockD'), n=8, rnd=rnd,
                      jit=0.18, ink=True)
        for s in (-1, 1):
            N.rock(k, rnd, (s * W / 2, 0.0, -0.5), 2.4, 2.0, 2.5, ('rockL', 'rock', 'rockD'), n=9, top=4)
        for i in range(6):
            t = rnd.uniform(0.15, 0.85)
            p = path[int(t * 8)]
            N.leafy(k, rnd, (p[0], p[1] + rnd.uniform(-0.8, 0.8), p[2] + 1.4), 0.5, ('coralO', 'coralP', 'coralP'), lobes=3, n=7, ink=False)
        k.finish(name, ao=False)
    for v, name in enumerate(('Rocks_A', 'Rocks_B')):
        k.begin()
        rnd = random.Random(921 + v)
        for i in range(4 + v):
            N.rock(k, rnd, (rnd.uniform(-3, 3), rnd.uniform(-3, 3), -0.4 - i * 0.04), rnd.uniform(0.8, 2.0), rnd.uniform(0.7, 1.6), rnd.uniform(0.8, 2.2), ('rockL', 'rock', 'rockD'), n=8, top=3)
        for i in range(3):
            N.leafy(k, rnd, (rnd.uniform(-2.5, 2.5), rnd.uniform(-2.5, 2.5), 0.6), rnd.uniform(0.4, 0.7), ('coralP', 'coralO', 'coralP'), lobes=3, n=7, ink=False)
        k.finish(name, ao=False)
    k.begin()
    rnd = random.Random(931)
    for i in range(7):
        x, y = rnd.uniform(-1.6, 1.6), rnd.uniform(-1.6, 1.6)
        if i % 3 == 0:
            k.lathe([(0.0, 0.0), (0.25, 0.0), (0.18, 0.6), (0.3, 1.1), (0.22, 1.12), (0.0, 0.7)], 'coralO', seg=8, x=x, y=y, ink=False)
        else:
            N.leafy(k, rnd, (x, y, 0.4), rnd.uniform(0.35, 0.6), ('coralP', 'coralO', 'coralP') if i % 2 else ('leafKD', 'leafK', 'coralO'), lobes=3, n=7, ink=False)
    k.finish('Coral', ao=False)


def kelp(k, ao):
    """Kelp_A / B: a clump of kelp: tall strands swaying up from their holdfasts, leaf blades along them"""
    for v, name in enumerate(('Kelp_A', 'Kelp_B')):
        k.begin()
        rnd = random.Random(941 + v)
        for i in range(7 + v * 2):
            x, y = rnd.uniform(-1.4, 1.4), rnd.uniform(-1.4, 1.4)
            h = rnd.uniform(7.0, 13.0)
            ph = rnd.uniform(0, 6.28)
            pts = [(x + 0.4 * math.sin(ph + j * 0.7) * j / 6, y + 0.3 * math.cos(ph + j * 0.6) * j / 6, h * j / 6) for j in range(7)]
            k.tube(pts, 0.04, 'leafKD', seg=3, ink=False, r1=0.02)
            for j in range(1, 6):
                p = pts[j]
                a = rnd.uniform(0, 6.28)
                L = rnd.uniform(0.6, 1.1)
                tip = (p[0] + math.cos(a) * L * 0.5, p[1] + math.sin(a) * L * 0.5, p[2] + L)
                k.hullp([(p[0] + 0.08, p[1], p[2]), (p[0] - 0.08, p[1], p[2]), (p[0] + math.cos(a) * 0.2, p[1] + math.sin(a) * 0.2, p[2] + L * 0.5), tip],
                        'leafK' if j % 2 else 'leafKD', ink=False)
        k.finish(name, ao=False)


def fish(k, ao):
    """Fish_Shoal: forty fish in a loose drifting shoal, all heading one way round (the theme turns the shoal)"""
    k.begin()
    rnd = random.Random(951)
    for i in range(40):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(0.0, 3.5)
        x, y, z = math.cos(a) * r, math.sin(a) * r * 0.6, rnd.uniform(-1.2, 1.2)
        s = rnd.uniform(0.18, 0.32)
        c = 'fishS' if i % 5 else 'shellY'
        k.hullp([(x - s, y, z), (x + s * 0.8, y, z), (x, y - s * 0.12, z + s * 0.32), (x, y + s * 0.12, z + s * 0.32), (x, y, z - s * 0.28)], c, ink=False)
        k.hullp([(x - s * 0.9, y, z), (x - s * 1.4, y, z + s * 0.3), (x - s * 1.4, y, z - s * 0.3), (x - s * 1.1, y + 0.01, z)], c, ink=False)
    k.finish('Fish_Shoal', ao=False)


def shaft(k, ao):
    """Shaft: sunlight coming down through the water (a few tall tapering ribbons, drawn additive by the theme)"""
    k.begin()
    rnd = random.Random(961)
    for i in range(5):
        x, y = rnd.uniform(-4, 4), rnd.uniform(-4, 4)
        w0, w1 = rnd.uniform(0.6, 1.4), rnd.uniform(2.4, 4.0)
        h = rnd.uniform(40, 60)
        a = rnd.uniform(0, 3.14)
        ca, sa = math.cos(a), math.sin(a)
        lean = (rnd.uniform(-4, 4), rnd.uniform(-4, 4))
        q = [(x - ca * w0, y - sa * w0, 0.0), (x + ca * w0, y + sa * w0, 0.0), (x + lean[0] + ca * w1, y + lean[1] + sa * w1, h), (x + lean[0] - ca * w1, y + lean[1] - sa * w1, h)]
        k.quad(q, 'shaft', (-sa, ca, 0.0))
        k.quad(list(reversed(q)), 'shaft', (sa, -ca, 0.0))
    k.finish('Shaft', ao=False)


def far_city(k, ao):
    """Far_Dome (another dome of the city: its glass over lit floors, the ribs, its base ring), Far_Tower (a habitation
    tower with its lit bands), Far_Tube (40 m of a glass tube between domes on its piers), Seabed_Light (a beacon post)"""
    k.begin()
    rnd = random.Random(971)
    R = 30.0
    k.lathe([(R + 2.0, -1.0), (R + 2.0, 3.0), (R, 3.6), (R, 2.0), (0.0, 2.0)], 'shellW', seg=24)
    for i in range(18):
        a = i / 18 * 2 * math.pi
        pts = [(math.cos(a) * R * math.cos(t), math.sin(a) * R * math.cos(t), 3.0 + R * math.sin(t)) for t in [j / 8 * math.pi / 2 for j in range(9)]]
        k.tube(pts, 0.3, 'shellW', seg=4, ink=False)
    for (r, z) in ((R * 0.97, 6.0), (R * 0.9, 13.0), (R * 0.75, 21.0)):
        k.lathe([(r, z), (r, z + 0.9)], 'lampC', seg=24, ink=False, caps=False)
    k.lathe([(R * 0.98, 3.0), (R * 0.8, 18.0), (R * 0.5, 27.0), (0.0, 32.6)], 'glassD', seg=18, ink=False)
    for (x, y, h) in ((-8.0, 4.0, 14.0), (6.0, -6.0, 10.0), (10.0, 10.0, 8.0)):
        k.rb(x - 3.0, x + 3.0, y - 3.0, y + 3.0, 3.1, h, 'shellG', ch=0.2, ink=False)
        k.rb(x - 3.02, x + 3.02, y - 3.02, y + 3.02, h - 2.0, h - 1.2, 'lampW', ch=0.0, ink=False)
    k.finish('Far_Dome', ao=False)
    k.begin()
    k.lathe([(6.0, -1.0), (6.0, 2.0), (4.0, 3.0), (4.0, 38.0), (5.0, 39.0), (5.0, 41.0), (0.0, 44.0)], 'shellW', seg=16)
    for z in range(6, 37, 4):
        k.lathe([(4.02, z), (4.02, z + 1.2)], 'lampC' if (z // 4) % 3 else 'lampW', seg=16, ink=False, caps=False)
    k.cylr(0.0, 0.0, 44.0, 0.15, 6.0, 'steel', seg=6, ink=False)
    k.cylr(0.0, 0.0, 50.0, 0.4, 0.4, 'redP', seg=8, ink=False)
    k.finish('Far_Tower', ao=False)
    k.begin()
    for i in range(11):
        x = -20.0 + i * 4.0
        k.tube([(x, 0.0, 2.0)] + [(x, -2.6 * math.cos(t), 4.6 + 2.6 * math.sin(t)) for t in [j / 6 * math.pi for j in range(7)]] + [(x, 2.6, 2.0)], 0.12, 'alu', seg=4, ink=False)
    for (y, z) in ((-2.6, 2.0), (2.6, 2.0), (0.0, 7.2), (-1.84, 6.44), (1.84, 6.44)):
        k.tube([(-20.0, y, z), (20.0, y, z)], 0.1, 'aluD', seg=4, ink=False)
    k.rb(-20.0, 20.0, -2.4, 2.4, 1.6, 2.0, 'shellW', ch=0.0, ink=False)
    for x in (-14.0, 0.0, 14.0):
        k.rb(x - 0.8, x + 0.8, -1.2, 1.2, -1.0, 1.6, 'conc', ch=0.1)
    k.rb(-20.0, 20.0, -0.1, 0.1, 2.0, 2.04, 'lampC', ch=0.0, ink=False)
    k.finish('Far_Tube', ao=False)
    k.begin()
    k.rb(-0.4, 0.4, -0.4, 0.4, -0.5, 0.3, 'conc', ch=0.04)
    k.cylr(0.0, 0.0, 0.3, 0.08, 3.2, 'steel', seg=8)
    k.cylr(0.0, 0.0, 3.5, 0.2, 0.3, 'lampC', seg=10, ink=False)
    k.cylr(0.0, 0.0, 3.8, 0.24, 0.06, 'steelD', seg=10)
    k.finish('Seabed_Light', ao=False)


def build_far(k, ao):
    dome_crown(k, ao)
    dome_crown(k, ao, spine=False)
    rocks(k, ao)
    kelp(k, ao)
    fish(k, ao)
    shaft(k, ao)
    far_city(k, ao)
