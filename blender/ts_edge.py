"""kit-towersite: the slab edges and what is beyond them. Ring modules (1 m slices, the floor side faces -Y; the slab
ends at y = +0.5 and the drop begins):

  Edge_A / Edge_B (the edge protection: a yellow-framed welded mesh panel on its toe board, A with the post that
  clamps it to the slab, B the panel's middle), Edge_Sign (a DANGER OPEN EDGE sign wired to the mesh), Edge_Light (a
  site floodlight clamped to the post, off in the daylight), Edge_Cable (a power cable and a hose run over the
  edge in a cable bridge), Edge_Bay (a loading bay: the mesh gate and the cantilevered landing platform out over the
  drop); every one with the slab's edge, the catch fan (a bracket and its green net sloping out and down) and the
  debris netting down the face of the floor below. Edge_Corner (the corner post and the fan's corner).

  GateFrame / GateShutter (the scaffold gantry over the floor's access: two scaffold towers, the boarded lift, the
  site-access sign with its safety pictograms; a mesh gate that rolls up), the trail (a scaffold bridge between the
  wings: TrailWall / _B / _C / _End, its trusses under the boards), Hatch (a plywood hole cover), Stand (a gang box).

  The backdrop (beyond the engine's city below): Tower_Build (a neighbour under construction with its core, netted
  top floors and a luffing crane), Tower_Glass (a finished supertall, setbacks and a gilt crown), Tower_Needle (the
  city's TV tower), Tower_Block (a mid tower)."""
import math
import random

import nm_kit as N
import nm58_kit as X
import nm66_kit as M
from nm_kit import EMB

YM = -0.42           # the mesh line (the cell's collision ends there)
EDGE_H = 1.2


def rod_x(k, x0, x1, y, z, r, c, seg=6):
    """an open-ended round bar along X (scaffold ledgers, rails: the next module carries it on)"""
    k.lathe([(r, 0.0), (r, x1 - x0)], c, seg=seg, x=x0, y=y, z=z, rot=(0, 90, 0), caps=False, ink=False)


def coupler(k, x, y, z, c='galv'):
    k.rbr(x, y, z, 0.07, 0.07, 0.07, c, ch=0.0, ink=False)


def warning(k, x, z, yf, s, face=-1):
    """the open-edge pictogram: a person falling off a ledge in a red-rimmed triangle (drawn in layers)"""
    tri = [(x - s, z - s * 0.8), (x + s, z - s * 0.8), (x, z + s * 0.9)]
    inner = [(x - s * 0.72, z - s * 0.62), (x + s * 0.72, z - s * 0.62), (x, z + s * 0.6)]
    N.drawing(k, [{'pts': tri, 'c': 'safeR'}, {'pts': inner, 'c': 'hazY', 'ink': False},
                  {'pts': [(x - s * 0.55, z - s * 0.6), (x - s * 0.05, z - s * 0.6), (x - s * 0.05, z - s * 0.35), (x - s * 0.55, z - s * 0.35)], 'c': 'ink', 'ink': False},
                  {'pts': N.circle(x + s * 0.18, z + s * 0.18, s * 0.09, n=8), 'c': 'ink', 'ink': False},
                  {'polys': [[(x + s * 0.12, z + s * 0.05), (x + s * 0.2, z + s * 0.08), (x + s * 0.08, z - s * 0.32), (x, z - s * 0.3)],
                             [(x + s * 0.06, z - s * 0.05), (x + s * 0.34, z - s * 0.2), (x + s * 0.32, z - s * 0.26), (x + s * 0.04, z - s * 0.12)]], 'c': 'ink',
                   'ink': False}], yf, face=face)


# ================================================================ the slab edge
def _edge_base(k, rnd, net=True):
    """the slab's edge (its face and soffit), the catch fan below it and the debris netting down the floor below"""
    k.rb(-0.5, 0.5, 0.42, 0.5, -0.33, 0.0, 'concD', ch=0.0, ink=False)
    k.rb(-0.5, 0.5, -0.5, 0.5, -0.38, -0.33, 'concD', ch=0.0, ink=False)
    # the catch fan: a bracket from the slab's face out and down, the net stretched on it
    k.tube([(0.0, 0.5, -0.3), (0.0, 2.2, -1.1)], 0.03, 'hazY', seg=4, ink=False)
    k.tube([(0.0, 0.5, -1.4), (0.0, 1.0, -1.1)], 0.025, 'hazY', seg=4, ink=False)
    q = [(-0.5, 0.5, -0.33), (0.5, 0.5, -0.33), (0.5, 2.2, -1.12), (-0.5, 2.2, -1.12)]
    k.polys([q], 'netG', (0, -0.42, 0.9))
    k.polys([[(x, y + 0.004, z - 0.006) for (x, y, z) in q]], 'netGD', (0, 0.42, -0.9))
    rod_x(k, -0.5, 0.5, 2.2, -1.12, 0.02, 'hazY', seg=4)
    if net:     # the debris netting hung down the face of the floor below (it ties to the fan's foot)
        k.rb(-0.5, 0.5, 0.52, 0.53, -3.6, -0.4, 'netG', ch=0.0, ink=False)
    # wear on the slab's last metre: a dark band of curing stain
    k.rb(-0.5, 0.5, -0.5, 0.42, 0.0, 0.004, 'concW', ch=0.0, ink=False)


def _mesh(k, x0, x1, z0=0.15, z1=EDGE_H, y=YM, frame='hazY'):
    """a welded mesh panel: its frame rails, the wires (thin bars both ways)"""
    if (x0, x1) == (-0.5, 0.5):
        rod_x(k, x0, x1, y, z1, 0.022, frame, seg=5)
        rod_x(k, x0, x1, y, z0 + 0.02, 0.018, frame, seg=5)
    else:
        k.rb(x0, x1, y - 0.02, y + 0.02, z1 - 0.02, z1 + 0.02, frame, ch=0.0, ink=False)
    n = int(round((x1 - x0) / 0.1))
    for i in range(n):
        x = x0 + (i + 0.5) * (x1 - x0) / n
        k.rb(x - 0.004, x + 0.004, y - 0.004, y + 0.004, z0 + 0.03, z1 - 0.02, 'steelD', ch=0.0, ink=False)
    for z in [z0 + (z1 - z0) * j / 5 for j in range(1, 5)]:
        k.rb(x0, x1, y + 0.004, y + 0.012, z - 0.004, z + 0.004, 'steelD', ch=0.0, ink=False)


def edge(k, name, ao, kind, seed):
    k.begin()
    rnd = random.Random(seed)
    _edge_base(k, rnd, net=kind != 'bay')
    if kind != 'bay':
        k.rb(-0.5, 0.5, YM - 0.015, YM + 0.015, 0.0, 0.15, 'hazY', ch=0.0, ink=False)     # the toe board
        _mesh(k, -0.5, 0.5)
    if kind in ('A', 'light', 'cable'):     # the post: a square tube in its slab clamp, the panel's clips
        k.rb(-0.035, 0.035, YM + 0.025, YM + 0.095, 0.0, EDGE_H + 0.08, 'hazY', ch=0.0)
        k.rb(-0.08, 0.08, YM + 0.0, 0.5, -0.06, 0.08, 'steelD', ch=0.01)
        k.rb(-0.06, 0.06, 0.48, 0.56, -0.34, 0.0, 'steelD', ch=0.0, ink=False)
        k.cylr(0.0, 0.56, -0.17, 0.04, 0.05, 'steel', seg=6, rot=(-90, 0, 0), ink=False)
        for z in (0.3, 1.0):
            k.rb(-0.06, 0.06, YM - 0.02, YM + 0.03, z - 0.03, z + 0.03, 'steelD', ch=0.0, ink=False)
    if kind == 'sign':
        N.sign_board(k, -0.42, 0.42, 0.45, 1.05, YM - 0.025, 'signW', 'safeR', 'DANGER', 'safeR', face=-1, d=0.012, screws='steel', font='display',
                     sub='OPEN EDGE', sub_c='ink', shadow=None, maxw=0.45)
        warning(k, -0.28, 0.82, YM - 0.039, 0.1)
        for x in (-0.36, 0.36):
            k.tube([(x, YM - 0.03, 1.02), (x, YM, 1.1)], 0.004, 'steelD', seg=3, ink=False)
    if kind == 'light':    # a floodlight on a pole clamped to the post (off: the lens is glass)
        k.tube([(0.06, YM + 0.06, 0.6), (0.06, YM + 0.06, 2.6)], 0.03, 'steelD', seg=6)
        k.rbr(0.06, YM - 0.12, 2.62, 0.42, 0.14, 0.3, 'steelD', rot=(-25, 0, 0), ch=0.02)
        k.rbr(0.06, YM - 0.19, 2.6, 0.36, 0.01, 0.24, 'glass', rot=(-25, 0, 0), ch=0.0, ink=False)
        for x in (-0.12, 0.24):
            k.rbr(x, YM - 0.12, 2.62, 0.02, 0.16, 0.34, 'steel', rot=(-25, 0, 0), ch=0.0, ink=False)
        k.rope((0.06, YM + 0.08, 2.4), (0.3, YM - 0.1, 0.0), 0.3, 0.01, 'cable', n=6, seg=3)
    if kind == 'cable':    # a cable bridge over the edge: the cable and a hose looping over and down
        k.rb(-0.25, 0.25, YM - 0.12, YM + 0.1, EDGE_H + 0.02, EDGE_H + 0.08, 'plyY', ch=0.01)
        k.tube([(-0.1, -0.5, 0.02), (-0.1, YM - 0.15, 0.4), (-0.1, YM - 0.05, EDGE_H + 0.1), (-0.1, YM + 0.3, EDGE_H), (-0.1, 0.6, -0.2), (-0.1, 0.62, -2.0)],
               0.025, 'cable', seg=5, ink=False)
        k.tube([(0.12, -0.5, 0.02), (0.12, YM - 0.15, 0.5), (0.12, YM - 0.05, EDGE_H + 0.12), (0.12, YM + 0.3, EDGE_H + 0.02), (0.12, 0.62, -0.3),
                (0.12, 0.64, -2.2)], 0.03, 'hiviz', seg=5, ink=False)
    if kind == 'bay':      # the loading bay: a mesh gate, the landing platform out over the drop with its own rails
        k.rb(-0.5, 0.5, YM - 0.015, YM + 0.015, 0.0, 0.05, 'hazY', ch=0.0, ink=False)
        _mesh(k, -0.46, 0.46, z0=0.08)
        for x in (-0.48, 0.48):
            k.rb(x - 0.02, x + 0.02, YM - 0.02, YM + 0.02, 0.0, EDGE_H + 0.02, 'hazY', ch=0.0, ink=False)
        k.rb(-0.5, 0.5, 0.5, 3.0, -0.16, 0.0, 'steelD', ch=0.0, ink=False)
        k.rb(-0.47, 0.47, 0.52, 2.98, 0.0, 0.012, 'grate' if 'grate' in k.pal.names else 'galv', ch=0.0, ink=False)
        rod_x(k, -0.5, 0.5, 3.0, 1.1, 0.024, 'hazY', seg=5)
        rod_x(k, -0.5, 0.5, 3.0, 0.55, 0.018, 'hazY', seg=5)
        k.rb(-0.5, 0.5, 2.97, 3.0, 0.0, 0.15, 'hazY', ch=0.0, ink=False)
        k.tube([(0.0, 0.5, -0.16), (0.0, 2.9, -0.16), (0.0, 0.6, -1.4)], 0.04, 'steelD', seg=4, ink=False)
        k.text('SWL 2000 KG', 0.07, 0.0, YM - 0.025, 0.95, 'ink', face='y-', font='display', maxw=0.6)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, EDGE_H + 0.05)
    k.finish(name, ao=ao)


EDGES = [('Edge_A', 'A'), ('Edge_B', 'B'), ('Edge_Sign', 'sign'), ('Edge_Light', 'light'), ('Edge_Cable', 'cable'), ('Edge_Bay', 'bay')]


def edge_corner(k, ao):
    """the corner (modelled for the NW corner, the floor to the south-east): the corner post, the mesh's two return
    panels meeting on it, the slab's corner and the catch fan's corner"""
    k.begin()
    rnd = random.Random(5)
    k.rb(-0.5, 0.5, -0.5, 0.5, -0.38, -0.33, 'concD', ch=0.0, ink=False)
    k.rb(-0.5, -0.42, -0.5, 0.5, -0.33, 0.0, 'concD', ch=0.0, ink=False)
    k.rb(-0.42, 0.5, 0.42, 0.5, -0.33, 0.0, 'concD', ch=0.0, ink=False)
    k.rb(-0.385, -0.315, 0.345, 0.415, 0.0, EDGE_H + 0.08, 'hazY', ch=0.0)
    k.polys([[(-0.5, 0.5, -0.33), (-2.2, 2.2, -1.12), (-0.5, 2.2, -1.12)], [(-0.5, 0.5, -0.33), (-2.2, 0.5, -1.12), (-2.2, 2.2, -1.12)]], 'netG',
            (-0.3, 0.3, 0.9))
    k.tube([(-0.5, 0.5, -0.3), (-2.0, 2.0, -1.1)], 0.03, 'hazY', seg=4, ink=False)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, EDGE_H + 0.05)
    del rnd
    k.finish('Edge_Corner', ao=ao)


# ================================================================ the gate gantry
def scaffold_tower(k, x0, x1, y0, y1, h, lifts=(0.0, 2.0, 3.3)):
    for x in (x0, x1):
        for y in (y0, y1):
            k.cylr(x, y, 0.0, 0.1, 0.012, 'steelD', seg=6, ink=False)
            k.tube([(x, y, 0.0), (x, y, h)], 0.024, 'galv', seg=6)
    for z in lifts[1:]:
        for (a, b) in (((x0, y0), (x1, y0)), ((x0, y1), (x1, y1)), ((x0, y0), (x0, y1)), ((x1, y0), (x1, y1))):
            k.tube([(a[0], a[1], z), (b[0], b[1], z)], 0.022, 'galv', seg=5, ink=False)
            coupler(k, a[0], a[1], z)
    k.tube([(x0, y0, 0.2), (x1, y0, lifts[1])], 0.02, 'galv', seg=4, ink=False)
    k.tube([(x0, y1, lifts[1]), (x1, y1, lifts[2])], 0.02, 'galv', seg=4, ink=False)


def gate(k, ao):
    """GateFrame (half width 2.5): the access gantry: two scaffold towers either side of the 3 m opening (standards,
    ledgers, braces, couplers, a boarded lift at 3.3 m), the beam over the opening and the sign board with the site
    rules and its pictograms on both faces; GateShutter: the mesh gate (rolls up)"""
    k.begin()
    OW = 1.55
    for s in (-1, 1):
        a, b = sorted((s * 1.65, s * 2.4))
        scaffold_tower(k, a, b, -0.6, 0.6, 4.2)
        k.rb(a - 0.05, b + 0.05, -0.65, 0.65, 3.3, 3.36, 'wood', ch=0.01)
        k.rb(a, b, -0.62, 0.62, 0.0, 0.15, 'plyY', ch=0.01, ink=False)
        # mesh panels clipped inside the tower's four faces up to the first lift
        for (x0, x1, y0, y1) in ((a + 0.03, b - 0.03, -0.59, -0.575), (a + 0.03, b - 0.03, 0.575, 0.59), (a + 0.015, a + 0.03, -0.575, 0.575), (b - 0.03, b - 0.015, -0.575, 0.575)):
            k.rb(x0, x1, y0, y1, 0.16, 1.96, 'netGD', ch=0.0, ink=False)
    k.rb(-2.45, 2.45, -0.2, 0.2, 3.36, 3.6, 'primer', ch=0.02)
    for face in (-1, 1):
        k.push(0, 0, 0 if face < 0 else 180)
        y = -0.21
        N.sign_board(k, -2.3, 2.3, 3.62, 4.55, y, 'signW', 'safeG', 'MERIDIAN TOWER', 'farD', face=-1, d=0.02, screws='steel', font='display',
                     sub='LEVEL 41 - SITE ACCESS - PPE ON', sub_c='safeG', shadow=None, maxw=3.0)
        for i, x in enumerate((-1.95, 1.95)):     # pictograms: a hard hat, a hi-vis vest
            N.drawing(k, [{'pts': N.circle(x, 4.1, 0.24, n=14), 'c': 'paintB'},
                          {'pts': [(x - 0.14, 4.0), (x + 0.14, 4.0), (x + 0.12, 4.12), (x + 0.03, 4.2), (x - 0.03, 4.2), (x - 0.12, 4.12)] if i == 0 else
                           [(x - 0.12, 3.94), (x + 0.12, 3.94), (x + 0.12, 4.18), (x + 0.04, 4.24), (x - 0.04, 4.24), (x - 0.12, 4.18)], 'c': 'signW', 'ink': False},
                          {'pts': [(x - 0.16, 3.99), (x + 0.16, 3.99), (x + 0.16, 4.01), (x - 0.16, 4.01)] if i == 0 else
                           [(x - 0.12, 4.06), (x + 0.12, 4.06), (x + 0.12, 4.09), (x - 0.12, 4.09)], 'c': 'paintB', 'ink': False}], y - 0.035)
        k.pop()
    k.col(-2.42, -1.63, -0.62, 0.62, 0.0, 4.6)
    k.col(1.63, 2.42, -0.62, 0.62, 0.0, 4.6)
    k.col(-OW, OW, -0.25, 0.25, 3.3, 4.6)
    k.finish('GateFrame', ao=ao)
    k.begin()
    k.rb(-1.52, 1.52, -0.03, 0.03, 0.0, 0.06, 'hazY', ch=0.0)
    k.rb(-1.52, 1.52, -0.03, 0.03, 2.99, 3.05, 'hazY', ch=0.0)
    for x in (-1.52, 0.0, 1.49):
        k.rb(x, x + 0.03, -0.03, 0.03, 0.0, 3.05, 'hazY', ch=0.0)
    for i in range(1, 30):
        x = -1.5 + i * 0.1
        k.rb(x - 0.004, x + 0.004, -0.004, 0.004, 0.06, 2.99, 'steelD', ch=0.0, ink=False)
    for i in range(1, 12):
        z = i * 0.25
        k.rb(-1.5, 1.5, 0.004, 0.012, z - 0.004, z + 0.004, 'steelD', ch=0.0, ink=False)
    k.rb(-0.5, 0.5, -0.04, -0.03, 1.6, 2.0, 'signW', ch=0.0, ink=False)
    k.text('KEEP CLEAR', 0.12, 0.0, -0.045, 1.72, 'safeR', face='y-', font='display', maxw=0.9)
    obj = k.finish('GateShutter', ao=False)
    from kit_base import shutter_hull
    shutter_hull(k.pal, obj)
    k.tris[k.prefix + 'GateShutter'] = sum(len(p.vertices) - 2 for p in obj.data.polygons)


# ================================================================ the scaffold bridge between the wings
def trail_wall(k, name, ao, seed, kind):
    """1 m of the scaffold bridge's side (turned to face the walkway): a standard every metre, the guard rail and the
    mid rail, the toe board, a mesh panel or a hung debris net, the truss under the boards (top and bottom chords, a
    diagonal, the cross beam to the bridge's middle); kind 'end': the hoarding at the end of the hatch room"""
    k.begin()
    rnd = random.Random(seed)
    k.push(0, 0, 90)
    yf = -0.3
    if kind == 'end':
        k.rb(-0.5, 0.5, yf, yf + 0.04, 0.0, 2.6, 'ply', ch=0.0, ink=False)
        for x in (-0.25, 0.25):
            k.rb(x - 0.035, x + 0.035, yf + 0.04, yf + 0.11, 0.0, 2.6, 'wood', ch=0.0, ink=False)
        N.sign_board(k, -0.4, 0.4, 1.2, 1.9, yf, 'signW', 'safeG', 'NOTICES', 'safeG', face=-1, d=0.012, screws='steel', font='display', shadow=None)
        k.pop()
        k.finish(name, ao=ao)
        return
    k.cylr(0.0, yf + 0.05, -1.45, 0.024, 2.6, 'galv', seg=6, ink=False)
    for z in (0.5, 1.0):
        rod_x(k, -0.5, 0.5, yf + 0.03, z, 0.024, 'galv', seg=6)
    coupler(k, 0.0, yf + 0.03, 1.0)
    k.rb(-0.5, 0.5, yf + 0.005, yf + 0.03, 0.0, 0.15, 'plyY', ch=0.0, ink=False)
    if kind == 'mesh':
        _mesh(k, -0.5, 0.5, z0=0.15, z1=1.0, y=yf + 0.06)
    elif kind == 'net':
        k.rb(-0.5, 0.5, yf + 0.07, yf + 0.08, 0.15, 1.05, 'netG', ch=0.0, ink=False)
    else:
        N.sign_board(k, -0.36, 0.36, 0.25, 0.85, yf, 'signW', 'safeG', 'KEEP', 'safeG', face=-1, d=0.012, screws='steel', font='display',
                     sub='TO THE BOARDS', sub_c='ink', shadow=None)
    # the truss under the walkway, the cross beam to its middle
    rod_x(k, -0.5, 0.5, yf + 0.05, -0.08, 0.05, 'primer', seg=6)
    rod_x(k, -0.5, 0.5, yf + 0.05, -1.45, 0.05, 'primer', seg=6)
    k.tube([(-0.5, yf + 0.05, -1.45), (0.5, yf + 0.05, -0.08)], 0.035, 'primer', seg=5, ink=False)
    k.rb(-0.06, 0.06, yf - 1.55, yf + 0.05, -0.3, -0.12, 'primerD', ch=0.0, ink=False)
    k.rb(-0.5, 0.5, yf - 1.55, yf + 0.04, -0.12, -0.02, 'wood', ch=0.0, ink=False)
    k.pop()
    del rnd
    k.finish(name, ao=ao)


def hatch(k, ao):
    """the exit: a floor opening under a plywood hole cover: the sheet with its painted warning, the hazard-taped edge,
    the battens screwed under it showing at the sides"""
    k.begin()
    k.rb(-1.0, 1.0, -0.8, 0.8, 0.0, 0.03, 'ply', ch=0.006)
    for (a, b, c_, d) in ((-1.0, 1.0, -0.8, -0.72), (-1.0, 1.0, 0.72, 0.8), (-1.0, -0.92, -0.72, 0.72), (0.92, 1.0, -0.72, 0.72)):
        k.rb(a, b, c_, d, 0.03, 0.034, 'hazY', ch=0.0, ink=False)
    for i in range(8):
        x = -0.96 + i * 0.26
        k.polys([[(x, -0.8, 0.036), (x + 0.08, -0.8, 0.036), (x + 0.16, -0.72, 0.036), (x + 0.08, -0.72, 0.036)]], 'ink', (0, 0, 1))
    k.text('HOLE COVER', 0.16, 0.0, 0.05, 0.035, 'safeR', face='up', font='display')
    k.text('DO NOT REMOVE', 0.1, 0.0, -0.3, 0.035, 'ink', face='up', font='display')
    for y in (-0.6, 0.0, 0.6):
        k.rb(-1.06, 1.06, y - 0.04, y + 0.04, 0.0, 0.03, 'wood', ch=0.0, ink=False)
    k.finish('Hatch', ao=ao)


def stand(k, ao):
    """the stand: a site gang box: a yellow steel chest with its lid, lifting eyes, a padlocked hasp, stencils"""
    k.begin()
    k.rb(-0.5, 0.5, -0.35, 0.35, 0.05, 0.8, 'hazY', ch=0.03)
    k.rb(-0.52, 0.52, -0.37, 0.37, 0.8, 0.9, 'plyYD', ch=0.02)
    for x in (-0.42, 0.42):
        k.rb(x - 0.05, x + 0.05, -0.3, 0.3, 0.0, 0.05, 'steelD', ch=0.0, ink=False)
        X.ring(k, x, 0.0, 0.95, 0.05, 0.012, 'steelD', seg=8, tseg=3, rot=(90, 0, 0))
    k.rb(-0.05, 0.05, -0.385, -0.37, 0.6, 0.85, 'steelD', ch=0.0, ink=False)
    X.ring(k, 0.0, -0.4, 0.62, 0.03, 0.008, 'brass', seg=8, tseg=3)
    k.text('SITE TOOLS', 0.09, 0.0, -0.355, 0.4, 'ink', face='y-', font='display', maxw=0.8)
    k.col(-0.52, 0.52, -0.37, 0.37, 0.0, 0.95)
    k.finish('Stand', ao=ao)


# ================================================================ the skyline beyond the city's own blocks
def _windows(k, x0, x1, y, z0, z1, step, glass, frame=None, face=-1):
    """bands of windows on a face toward -Y (or +Y) at y: a glass band per floor and its spandrel"""
    n = int((z1 - z0) / step)
    s = -1 if face < 0 else 1
    for i in range(n):
        z = z0 + i * step
        k.rb(x0 + 0.2, x1 - 0.2, *sorted((y + s * 0.004, y - s * 0.006)), z + step * 0.3, z + step * 0.92, glass, ch=0.0, ink=False)


def tower_build(k):
    """Tower_Build: a neighbour going up (origin at its base 175 m below our floor, ~185 m tall): glazed lower floors,
    the bare top floors with their slabs and columns behind the netting, the core rising above them, a luffing crane"""
    k.begin()
    W, D, H = 34.0, 30.0, 168.0
    k.rb(-W / 2, W / 2, -D / 2, D / 2, 0.0, H, 'farG', ch=0.0, ink=False)
    _bands(k, W, D, 2.0, H - 2.0, 4.0, 'farD')
    for i in range(4):          # the top floors: slab edges on columns, netted
        z = H + i * 4.0
        k.rb(-W / 2, W / 2, -D / 2, D / 2, z, z + 0.4, 'far3', ch=0.0, ink=False)
        for x in (-W / 2 + 1, -W / 6, W / 6, W / 2 - 1):
            for y in (-D / 2 + 1, D / 2 - 1):
                k.rb(x - 0.5, x + 0.5, y - 0.5, y + 0.5, z + 0.4, z + 4.0, 'far1', ch=0.0, ink=False)
        if i < 2:
            k.rb(-W / 2 - 0.5, W / 2 + 0.5, -D / 2 - 0.5, -D / 2 - 0.3, z - 2.0, z + 1.5, 'netG', ch=0.0, ink=False)
    k.rb(-6.0, 6.0, -5.0, 5.0, H, H + 24.0, 'far1', ch=0.0, ink=False)
    # the luffing crane on the core: mast, the slewing deck, the jib raised at 50 degrees
    k.rb(-1.2, 1.2, -1.2, 1.2, H + 24.0, H + 40.0, 'crane', ch=0.0, ink=False)
    k.rb(-3.0, 3.0, -2.0, 2.0, H + 40.0, H + 42.5, 'crane', ch=0.0, ink=False)
    k.rb(1.5, 3.0, -1.4, 1.4, H + 42.5, H + 44.5, 'signW', ch=0.0, ink=False)
    k.tube([(0.0, 0.0, H + 42.0), (32.0, 0.0, H + 80.0)], 0.6, 'crane', seg=4, ink=False)
    k.tube([(-1.0, 0.0, H + 42.5), (-1.0, 0.0, H + 52.0), (30.0, 0.0, H + 78.5)], 0.08, 'steelD', seg=3, ink=False)
    k.rb(-7.0, -3.0, -1.5, 1.5, H + 40.5, H + 43.5, 'concD', ch=0.0, ink=False)
    k.tube([(32.0, 0.0, H + 80.0), (32.0, 0.0, H + 50.0)], 0.05, 'steelD', seg=3, ink=False)
    M.noink(k)
    k.finish('Tower_Build')


def tower_glass(k):
    """Tower_Glass: a finished supertall (origin at its base): three setbacks of blue glass with white mullion bands
    and a gilt crown with its spire"""
    k.begin()
    z = 0.0
    for (w, d, h) in ((40.0, 34.0, 120.0), (32.0, 28.0, 70.0), (24.0, 20.0, 40.0)):
        k.rb(-w / 2, w / 2, -d / 2, d / 2, z, z + h, 'farG', ch=0.0, ink=False)
        _bands(k, w, d, z + 1.0, z + h - 1.0, 4.2, 'farW')
        k.rb(-w / 2 - 0.3, w / 2 + 0.3, -d / 2 - 0.3, d / 2 + 0.3, z + h - 1.2, z + h, 'farW', ch=0.0, ink=False)
        z += h
    k.lathe([(10.0, 0.0), (9.0, 6.0), (5.0, 14.0), (2.0, 20.0), (0.0, 22.0)], 'farC', seg=8, x=0.0, y=0.0, z=z, ink=False)
    k.tube([(0.0, 0.0, z + 20.0), (0.0, 0.0, z + 48.0)], 0.4, 'farC', seg=4, r1=0.1, ink=False)
    M.noink(k)
    k.finish('Tower_Glass')


def tower_needle(k):
    """Tower_Needle: the TV tower (origin at its base): the tapering concrete shaft, the observation pod's rings and
    glazing, the red-and-white antenna"""
    k.begin()
    k.lathe([(9.0, 0.0), (7.0, 10.0), (4.2, 60.0), (3.2, 180.0), (3.0, 210.0)], 'far3', seg=10, ink=False)
    k.lathe([(3.2, 0.0), (14.0, 4.0), (16.0, 8.0), (16.0, 14.0), (13.0, 18.0), (6.0, 20.0), (3.0, 21.0)], lambda i: 'farD' if i in (2, 3) else 'farW', seg=16,
            x=0.0, y=0.0, z=196.0, ink=False)
    k.lathe([(2.5, 0.0), (1.2, 40.0), (0.4, 70.0)], lambda i: 'farR' if i == 1 else 'farW', seg=6, x=0.0, y=0.0, z=217.0, ink=False)
    M.noink(k)
    k.finish('Tower_Needle')


def _bands(k, w, d, z0, z1, step, glass, spandrel=None):
    """window bands round all four faces of a w x d block from z0 to z1 (one glass band per floor, set 4 mm proud)"""
    for face in (-1, 1):
        _windows(k, -w / 2, w / 2, face * d / 2, z0, z1, step, glass, face=face)
        k.push(0, 0, 90)
        _windows(k, -d / 2, d / 2, face * w / 2, z0, z1, step, glass, face=face)
        k.pop()


def _plant(k, x0, x1, y0, y1, z, h, c='far3'):
    """a rooftop plant room with its louvre band, two cooling units and a flue"""
    k.rb(x0, x1, y0, y1, z, z + h, c, ch=0.0, ink=False)
    k.rb(x0 - 0.01, x1 + 0.01, y0 - 0.01, y1 + 0.01, z + h * 0.45, z + h * 0.8, 'farD', ch=0.0, ink=False)
    for i in range(2):
        cx = x0 + (x1 - x0) * (0.25 + 0.5 * i)
        k.cylr(cx, y1 + 2.0, z, 1.6, 2.0, 'farW', seg=8, ink=False)
    k.cylr(x1 - 1.0, y0 + 1.0, z + h, 0.4, 4.0, 'farD', seg=6, ink=False)


def tower_block(k):
    """Tower_Block: a mid tower (origin at its base, 150 m): a stone podium, the shaft set back over it with window
    bands round all four faces, a second setback near the top, a parapet, plant rooms and a mast on the roof"""
    k.begin()
    W, D, H = 30.0, 26.0, 150.0
    k.rb(-W / 2, W / 2, -D / 2, D / 2, 0.0, 30.0, 'far3', ch=0.0, ink=False)
    _bands(k, W, D, 4.0, 28.0, 4.4, 'farD')
    k.rb(-W / 2 + 2, W / 2 - 2, -D / 2 + 2, D / 2 - 2, 30.0, 118.0, 'far1', ch=0.0, ink=False)
    _bands(k, W - 4, D - 4, 31.0, 117.0, 3.8, 'farD')
    k.rb(-W / 2 + 5, W / 2 - 5, -D / 2 + 4, D / 2 - 4, 118.0, H, 'far1', ch=0.0, ink=False)
    _bands(k, W - 10, D - 8, 119.0, H - 2.0, 3.8, 'farG')
    k.rb(-W / 2 + 4.7, W / 2 - 4.7, -D / 2 + 3.7, D / 2 - 3.7, H - 1.2, H + 0.8, 'far3', ch=0.0, ink=False)
    _plant(k, -6.0, 4.0, -5.0, 1.0, H + 0.8, 5.0)
    k.cylr(7.0, 4.0, H + 0.8, 0.3, 22.0, 'farR', seg=4, ink=False)
    M.noink(k)
    k.finish('Tower_Block')


def tower_office(k):
    """Tower_Office: a glass office slab (origin at its base, 132 m): dark glass with pale vertical fins, a stone
    base, a stepped crown with a lit lantern frame and a plant room behind it"""
    k.begin()
    W, D, H = 42.0, 20.0, 132.0
    k.rb(-W / 2 - 1, W / 2 + 1, -D / 2 - 1, D / 2 + 1, 0.0, 12.0, 'far3', ch=0.0, ink=False)
    k.rb(-W / 2, W / 2, -D / 2, D / 2, 12.0, H, 'farG', ch=0.0, ink=False)
    for face in (-1, 1):
        for i in range(15):
            x = -W / 2 + 1.4 + i * (W - 2.8) / 14
            k.rb(x - 0.3, x + 0.3, *sorted((face * D / 2, face * (D / 2 + 0.6))), 12.0, H, 'farW', ch=0.0, ink=False)
        for i in range(7):
            y = -D / 2 + 1.4 + i * (D - 2.8) / 6
            k.rb(*sorted((face * W / 2, face * (W / 2 + 0.6))), y - 0.3, y + 0.3, 12.0, H, 'farW', ch=0.0, ink=False)
    k.rb(-W / 2 + 3, W / 2 - 3, -D / 2 + 2, D / 2 - 2, H, H + 6.0, 'farG', ch=0.0, ink=False)
    k.rb(-W / 2 + 7, W / 2 - 7, -D / 2 + 4, D / 2 - 4, H + 6.0, H + 11.0, 'farW', ch=0.0, ink=False)
    _plant(k, -6.0, 6.0, -3.0, 2.0, H + 11.0, 4.0, c='farW')
    M.noink(k)
    k.finish('Tower_Office')


def tower_slab(k):
    """Tower_Slab: a residential tower (origin at its base, 110 m): warm brick-coloured faces with balcony bands on
    the long faces and window bands on the ends, setbacks to a roof terrace, a pitched crown and water tanks"""
    k.begin()
    W, D, H = 36.0, 18.0, 110.0
    k.rb(-W / 2, W / 2, -D / 2, D / 2, 0.0, 88.0, 'farR', ch=0.0, ink=False)
    for i in range(20):
        z = 4.0 + i * 4.2
        for face in (-1, 1):
            k.rb(-W / 2 + 1, W / 2 - 1, *sorted((face * D / 2, face * (D / 2 + 1.2))), z, z + 0.35, 'far3', ch=0.0, ink=False)
            k.rb(-W / 2 + 1.2, W / 2 - 1.2, *sorted((face * D / 2 + face * 0.004, face * D / 2 - face * 0.006)), z + 1.0, z + 3.4, 'farD', ch=0.0, ink=False)
    k.push(0, 0, 90)
    for face in (-1, 1):
        _windows(k, -D / 2, D / 2, face * W / 2, 4.0, 86.0, 4.2, 'farD', face=face)
    k.pop()
    k.rb(-W / 2 + 4, W / 2 - 4, -D / 2 + 2, D / 2 - 2, 88.0, H, 'farR', ch=0.0, ink=False)
    _bands(k, W - 8, D - 4, 89.0, H - 1.0, 4.2, 'farD')
    k.hull([(-W / 2 + 4, -D / 2 + 2, H), (W / 2 - 4, -D / 2 + 2, H), (-W / 2 + 4, D / 2 - 2, H), (W / 2 - 4, D / 2 - 2, H),
            (-W / 2 + 8, 0.0, H + 7.0), (W / 2 - 8, 0.0, H + 7.0)], lambda f: 'farD' if f.normal.y > 0 else 'far3', ink=False)
    for x in (-10.0, 10.0):
        k.cylr(x, 0.0, 88.0, 1.8, 3.5, 'farW', seg=8, ink=False)
    M.noink(k)
    k.finish('Tower_Slab')


def deck_rail(k, ao):
    """the 4.2 m decks' edge protection, in runs (DRailFull 1 m along Y, DRailHalf from the cell's -Y edge to its middle,
    DRailPost): a yellow-framed mesh panel on a toe board, the post with its slab clamp"""
    def run(y0, y1):
        k.push(0, 0, 90)
        k.rb(y0, y1, -0.015, 0.015, 0.0, 0.15, 'hazY', ch=0.0, ink=False)
        rod_x(k, y0, y1, 0.0, EDGE_H, 0.022, 'hazY', seg=5)
        rod_x(k, y0, y1, 0.0, 0.17, 0.018, 'hazY', seg=5)
        n = int(round((y1 - y0) / 0.1))
        for i in range(n):
            x = y0 + (i + 0.5) * (y1 - y0) / n
            k.rb(x - 0.004, x + 0.004, -0.004, 0.004, 0.18, EDGE_H - 0.02, 'steelD', ch=0.0, ink=False)
        for z in (0.45, 0.75, 1.0):
            k.rb(y0 + 0.003, y1 - 0.003, 0.004, 0.012, z - 0.004, z + 0.004, 'steelD', ch=0.0, ink=False)
        k.pop()
    k.begin()
    run(-0.5, 0.5)
    k.col(-0.06, 0.06, -0.5, 0.5, 0.0, EDGE_H + 0.05)
    k.finish('DRailFull', ao=ao)
    k.begin()
    run(-0.5, -0.1)
    k.col(-0.06, 0.06, -0.5, 0.0, 0.0, EDGE_H + 0.05)
    k.finish('DRailHalf', ao=ao)
    k.begin()
    k.rb(-0.035, 0.035, -0.035, 0.035, 0.0, EDGE_H + 0.08, 'hazY', ch=0.0)
    k.rb(-0.08, 0.08, -0.08, 0.08, 0.0, 0.03, 'steelD', ch=0.0, ink=False)
    k.finish('DRailPost', ao=ao)


def build(k, ao):
    deck_rail(k, ao)
    for i, (n, kind) in enumerate(EDGES):
        edge(k, n, ao, kind, 3 + i)
    edge_corner(k, ao)
    gate(k, ao)
    for i, (n, kind) in enumerate((('TrailWall', 'mesh'), ('TrailWall_B', 'net'), ('TrailWall_C', 'sign'), ('TrailWall_End', 'end'))):
        trail_wall(k, n, ao, 3 + i, kind)
    hatch(k, ao)
    stand(k, ao)
    tower_build(k)
    tower_glass(k)
    tower_needle(k)
    tower_block(k)
    tower_office(k)
    tower_slab(k)
