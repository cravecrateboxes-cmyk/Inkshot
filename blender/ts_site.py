"""kit-towersite: the floors' things. Landmark_Crane (6 x 6: the climbing collar in the slab, the lattice mast to 30 m)
and Landmark_CraneTop (the slewing deck, the cab, the A-frame, the jib over the floor with its trolley and a bundle of
rebar in the hook, the counter-jib and its weights); Landmark_Core (12 x 10: the concrete core with its tie holes and
pour joints, the boarded lift openings) and Landmark_CoreTop (the self-climbing formwork: its platforms, brackets,
jacks and branded screens, the concrete placing boom); the hoist (Hoist_Shaft 3 x 3 with Hoist_Cab, Hoist_CabDoor,
Hoist_LandDoor); ScaffStair (3 x 6 to the 4.2 m deck); the next floor's columns (Col_Form, Col_Bare, Col_Rebar) and
the steel ones (SteelCol_A / _B); Props_A / Props_B (2 x 2 shoring under the deck); Beams (8 x 8, the steel grid of
the floor above); SiteOffice (6 x 3), WeldBay (5 x 4), StudStation (3 x 2), RebarStack (4 x 2), PlyStack / PlyStack_B
(2 x 2), Pallets / Pallets_B (2 x 2), Skip (4 x 2), FormTable (3 x 3), Generator (3 x 2), CableDrum (2 x 2),
GirderStack (6 x 2), DeckBundle (3 x 2), ScissorLift (3 x 2); on the floor layer RebarMat (4 x 4) and Cover (2 x 2)."""
import math
import random

import nm_kit as N
import nm58_kit as X
import nm66_kit as M
from nm_kit import EMB


# ================================================================ lattice helpers
def lattice_mast(k, z0, z1, a, chord, web, bay=2.0, r=0.07, rw=0.035):
    """a square lattice mast a wide from z0 to z1: four chords, a zigzag web on each face"""
    h = a / 2
    for (x, y) in ((-h, -h), (h, -h), (h, h), (-h, h)):
        k.tube([(x, y, z0), (x, y, z1)], r, chord, seg=6)
    n = max(1, int((z1 - z0) / bay))
    faces = [((-h, -h), (h, -h)), ((h, -h), (h, h)), ((h, h), (-h, h)), ((-h, h), (-h, -h))]
    for i in range(n):
        za, zb = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
        for j, (p, q) in enumerate(faces):
            if (i + j) % 2:
                p, q = q, p
            k.tube([(p[0], p[1], za), (q[0], q[1], zb)], rw, web, seg=3, ink=False)
        if i % 2 == 0:
            k.rb(-h, h, -h - rw, -h + rw, za - 0.03, za + 0.03, web, ch=0.0, ink=False)


def lattice_jib(k, y0, y1, w, h, chord, web, bay=2.5):
    """a triangular lattice jib along Y from y0 to y1: two bottom chords w apart, a top chord h up, zigzag webs"""
    L = abs(y1 - y0)
    s = 1 if y1 > y0 else -1
    n = max(1, int(L / bay))
    for x in (-w / 2, w / 2):
        k.tube([(x, y0, 0.0), (x, y1, 0.0)], 0.07, chord, seg=5)
    k.tube([(0.0, y0, h), (0.0, y1, h * 0.5)], 0.06, chord, seg=5)
    for i in range(n):
        ya, yb = y0 + s * L * i / n, y0 + s * L * (i + 1) / n
        ht = h - 0.5 * h * (i + 0.5) / n
        for x in (-w / 2, w / 2):
            k.tube([(x, ya, 0.0), (0.0, (ya + yb) / 2, ht)], 0.03, web, seg=3, ink=False)
            k.tube([(0.0, (ya + yb) / 2, ht), (x, yb, 0.0)], 0.03, web, seg=3, ink=False)
        k.tube([(-w / 2, ya, 0.0), (w / 2, ya, 0.0)], 0.03, web, seg=3, ink=False)


# ================================================================ the tower crane (landmark, zone 1)
CRANE_TOP = 30.0


def crane(k, ao):
    k.begin()
    # the climbing collar wedged in the slab opening, its access ladder and the plated opening round the mast
    k.rb(-2.4, 2.4, -2.4, 2.4, 0.0, 0.06, 'steelD', ch=0.0, ink=False)
    for s in (-1, 1):
        k.rb(-2.2, 2.2, s * 1.6 - 0.18, s * 1.6 + 0.18, 0.06, 0.55, 'crane', ch=0.03)
        k.rb(s * 1.6 - 0.18, s * 1.6 + 0.18, -1.42, 1.42, 0.06, 0.55, 'crane', ch=0.03)
        for t in (-1.2, 1.2):
            k.rbr(t, s * 1.33, 0.4, 0.3, 0.12, 0.3, 'woodD', ch=0.0, ink=False)
    for (x, y) in ((-2.0, -2.0), (2.0, -2.0), (-2.0, 2.0), (2.0, 2.0)):
        k.tube([(x, y, 0.06), (x * 0.55, y * 0.55, 0.5)], 0.06, 'steelD', seg=5, ink=False)
        k.rb(x - 0.15, x + 0.15, y - 0.15, y + 0.15, 0.0, 0.1, 'steelD', ch=0.0, ink=False)
    lattice_mast(k, -0.4, CRANE_TOP, 2.1, 'crane', 'craneD')
    for z in (6.0, 12.0, 18.0, 24.0):     # the mast's section joints (bolted plates)
        k.rb(-1.12, 1.12, -1.12, 1.12, z - 0.06, z + 0.06, 'craneD', ch=0.0, ink=False)
    # the ladder inside the mast and the rest platforms, the mast's plate with its number
    for x in (-0.25, 0.25):
        k.tube([(x, 0.7, 0.5), (x, 0.7, CRANE_TOP)], 0.02, 'galv', seg=4, ink=False)
    k.rb(-1.0, 1.0, -0.1, 1.0, 9.0, 9.06, 'galv', ch=0.0, ink=False)
    k.rb(-1.0, 1.0, -0.1, 1.0, 21.0, 21.06, 'galv', ch=0.0, ink=False)
    k.rb(-0.6, 0.6, -1.12, -1.08, 2.0, 2.6, 'signW', ch=0.0, ink=False)
    k.text('TC2', 0.35, 0.0, -1.125, 2.12, 'ink', face='y-', font='display')
    k.col(-1.2, 1.2, -1.2, 1.2, 0.0, CRANE_TOP)
    k.col(-2.4, 2.4, -1.8, -1.4, 0.0, 0.55)
    k.col(-2.4, 2.4, 1.4, 1.8, 0.0, 0.55)
    k.col(-1.8, -1.4, -1.4, 1.4, 0.0, 0.55)
    k.col(1.4, 1.8, -1.4, 1.4, 0.0, 0.55)
    k.finish('Landmark_Crane', ao=ao)
    # ---- the top: slewing ring, the cab, the A-frame, the jib (toward -Y over the floor), the counter-jib (+Y)
    k.begin()
    z = CRANE_TOP
    lattice_mast(k, z, z + 4.0, 2.1, 'crane', 'craneD')
    k.cylr(0.0, 0.0, z + 4.0, 1.6, 0.5, 'craneD', seg=16, ch=0.02)
    k.rb(-1.8, 1.8, -2.2, 2.2, z + 4.5, z + 5.2, 'crane', ch=0.03)
    # the cab on the jib's side: glazing, the operator's seat, the name board
    k.rb(1.9, 3.6, -3.0, -1.1, z + 3.4, z + 5.6, 'signW', ch=0.06)
    k.rb(1.88, 3.62, -3.05, -1.05, z + 4.3, z + 5.3, 'glassD', ch=0.0, ink=False)
    k.rb(1.9, 3.6, -3.02, -1.08, z + 5.55, z + 5.7, 'crane', ch=0.02)
    k.tube([(1.8, -2.0, z + 4.6), (1.95, -2.0, z + 4.6)], 0.05, 'steelD', seg=4, ink=False)
    # the A-frame (apex) and its pendants to the jib and the counter-jib
    apex = z + 13.0
    for x in (-0.9, 0.9):
        k.tube([(x, -1.4, z + 5.2), (0.0, 0.0, apex)], 0.12, 'crane', seg=5)
        k.tube([(x, 1.4, z + 5.2), (0.0, 0.0, apex)], 0.12, 'crane', seg=5)
    k.push(0.0, 0.0, 0, z=z + 5.2)
    lattice_jib(k, -2.2, -52.0, 1.8, 1.9, 'crane', 'craneD')
    lattice_jib(k, 2.2, 15.0, 2.2, 1.0, 'crane', 'craneD', bay=3.0)
    k.pop()
    k.tube([(0.0, 0.0, apex), (0.0, -24.0, z + 7.1), (0.0, -50.0, z + 6.2)], 0.035, 'steelD', seg=3, ink=False)
    k.tube([(0.0, 0.0, apex), (0.0, 14.0, z + 6.2)], 0.035, 'steelD', seg=3, ink=False)
    # the counterweights on the counter-jib, the winch house, the walkway rail
    for i in range(4):
        y = 11.0 + i * 1.0
        k.rb(-1.3, 1.3, y, y + 0.92, z + 3.2, z + 5.2, 'concL', ch=0.03)
    k.rb(-1.0, 1.0, 5.0, 8.0, z + 5.2, z + 6.6, 'craneD', ch=0.04)
    k.lathe([(0.45, 0.0), (0.45, 1.4)], 'steelD', seg=10, x=-0.7, y=6.5, z=z + 6.0, rot=(0, 90, 0), caps=True, ink=False)
    # the name board on the jib's root
    k.rb(-0.04, 0.04, -14.0, -6.0, z + 5.4, z + 6.8, 'signW', ch=0.0, ink=False)
    k.push(0.05, -10.0, 90, z=z + 5.5)
    k.text('MERIDIAN', 0.9, 0.0, -0.0, 0.0, 'paintB', face='y-', font='display', maxw=7.6)
    k.pop()
    k.push(-0.05, -10.0, -90, z=z + 5.5)
    k.text('MERIDIAN', 0.9, 0.0, -0.0, 0.0, 'paintB', face='y-', font='display', maxw=7.6)
    k.pop()
    # the trolley at 24 m out, the hoist ropes, the hook block and a bundle of rebar in its slings
    yt = -24.0
    k.rb(-1.1, 1.1, yt - 0.8, yt + 0.8, z + 4.7, z + 5.2, 'craneD', ch=0.03)
    hook = z - 16.0
    for x in (-0.25, 0.25):
        k.tube([(x, yt, z + 4.7), (x, yt, hook + 1.1)], 0.015, 'steelD', seg=3, ink=False)
    k.rb(-0.4, 0.4, yt - 0.25, yt + 0.25, hook + 0.5, hook + 1.15, 'hazY', ch=0.05)
    k.tube([(0.0, yt, hook + 0.5), (0.0, yt, hook + 0.2), (0.15, yt, hook + 0.05), (0.0, yt, hook - 0.05), (-0.12, yt, hook + 0.1)], 0.04, 'steelD', seg=5,
           ink=False)
    for (dx, dy) in ((-0.0, -2.2), (0.0, 2.2)):
        k.tube([(0.0, yt, hook), (dx, yt + dy, hook - 2.2)], 0.02, 'hiviz', seg=3, ink=False)
    for i in range(7):
        k.tube([(-0.25 + (i % 4) * 0.15, yt - 3.0, hook - 2.35 - (i // 4) * 0.08), (-0.25 + (i % 4) * 0.15, yt + 3.0, hook - 2.35 - (i // 4) * 0.08)],
               0.03, 'rebar', seg=4, ink=False)
    k.rope((0.0, yt - 2.0, hook - 2.4), (0.0, yt - 5.0, hook - 6.0), 0.4, 0.012, 'hiviz', n=5, seg=3)
    k.finish('Landmark_CraneTop', ao=False)


# ================================================================ the core (landmark, zone 2)
def core(k, ao):
    k.begin()
    W, D, H = 5.9, 4.9, 8.0
    k.rb(-W, W, -D, D, 0.0, H, 'conc', ch=0.04)
    # pour joints, tie holes in rows, the dark lift lobby openings boarded and netted, a door sign
    for z in (2.0, 4.0, 6.0):
        for (a, b, c_, d) in ((-W - 0.004, W + 0.004, -D - 0.006, -D + 0.01), (-W - 0.004, W + 0.004, D - 0.01, D + 0.006)):
            k.rb(a, b, c_, d, z - 0.012, z + 0.012, 'concD', ch=0.0, ink=False)
    holes = []
    for zi in range(4):
        for xi in range(10):
            x, zz = -W + 0.6 + xi * (2 * W - 1.2) / 9, 0.5 + zi * 2.0
            holes.append([(x - 0.03, -D - 0.006, zz - 0.03), (x + 0.03, -D - 0.006, zz - 0.03), (x + 0.03, -D - 0.006, zz + 0.03), (x - 0.03, -D - 0.006, zz + 0.03)])
    k.polys(holes, 'concW', (0, -1, 0))
    for x in (-2.0, 2.0):
        k.rb(x - 0.9, x + 0.9, -D - 0.03, -D + 0.01, 0.0, 2.4, 'glassD', ch=0.0, ink=False)
        k.rb(x - 0.85, x + 0.85, -D - 0.06, -D - 0.03, 0.1, 1.1, 'ply', ch=0.0, ink=False)
        k.rb(x - 0.85, x + 0.85, -D - 0.05, -D - 0.04, 1.1, 2.3, 'netG', ch=0.0, ink=False)
        k.rb(x - 0.95, x + 0.95, -D - 0.08, -D - 0.03, 2.4, 2.5, 'hazY', ch=0.0, ink=False)
    N.sign_board(k, -0.6, 0.6, 1.4, 1.9, -D, 'signW', 'safeR', 'CORE', 'safeR', face=-1, d=0.012, screws='steel', font='display', sub='NO ENTRY',
                 sub_c='ink', shadow=None)
    k.col(-W, W, -D, D, 0.0, H)
    k.finish('Landmark_Core', ao=ao)
    # ---- the jump form on top: the platforms, brackets, the screens with the branding, the placing boom
    k.begin()
    z = H
    k.rb(-W + 0.3, W - 0.3, -D + 0.3, D - 0.3, z, z + 4.0, 'concL', ch=0.03)
    for lev, zz in enumerate((z - 2.4, z + 0.6, z + 3.8)):
        k.rb(-W - 1.4, W + 1.4, -D - 1.4, D + 1.4, zz, zz + 0.12, 'plyD', ch=0.0)
        k.rb(-W - 1.45, W + 1.45, -D - 1.45, D + 1.45, zz - 0.25, zz, 'steelD', ch=0.0, ink=False)
    for s in (-1, 1):
        for x in (-W + 1.0, 0.0, W - 1.0):
            k.tube([(x, s * D, z - 3.2), (x, s * (D + 1.4), z - 2.4)], 0.06, 'steelD', seg=4, ink=False)
            k.cylr(x, s * (D + 0.25), z - 2.2, 0.08, 1.2, 'safeR', seg=6, ink=False)
    # the screens round the platforms: yellow sheets on frames with the builder's name
    for (y0, face, rot) in ((-D - 1.45, 'y-', 0), (D + 1.45, 'y+', 0)):
        k.rb(-W - 1.45, W + 1.45, *sorted((y0, y0 - 0.06 if face == 'y-' else y0 + 0.06)), z - 2.4, z + 6.0, 'plyY', ch=0.0)
        for x in [-W - 1.4 + i * (2 * W + 2.8) / 6 for i in range(7)]:
            k.rb(x - 0.06, x + 0.06, *sorted((y0 - 0.12 if face == 'y-' else y0, y0 if face == 'y-' else y0 + 0.12)), z - 2.4, z + 6.0, 'plyYD', ch=0.0, ink=False)
        yy = y0 - 0.125 if face == 'y-' else y0 + 0.125
        k.text('MERIDIAN', 1.4, 0.0, yy, z + 1.6, 'farD', face=face, font='display', maxw=8.0)
        k.text('BUILDING THE CITY', 0.45, 0.0, yy, z + 0.9, 'safeR', face=face, font='display', maxw=6.0)
    for (x0, face) in ((-W - 1.45, 'x-'), (W + 1.45, 'x+')):
        k.rb(*sorted((x0, x0 - 0.06 if face == 'x-' else x0 + 0.06)), -D - 1.45, D + 1.45, z - 2.4, z + 6.0, 'plyY', ch=0.0)
    # the placing boom on its mast: three folded red sections and the pipe
    k.tube([(2.0, 0.0, z + 4.0), (2.0, 0.0, z + 9.0)], 0.35, 'safeR', seg=8)
    k.cylr(2.0, 0.0, z + 9.0, 0.6, 0.4, 'steelD', seg=10, ch=0.02)
    k.tube([(2.0, 0.0, z + 9.6), (-6.0, -3.0, z + 13.0), (-12.0, -6.0, z + 9.0), (-15.0, -7.5, z + 2.0)], 0.22, 'safeR', seg=6)
    k.tube([(2.0, 0.3, z + 9.9), (-6.0, -2.7, z + 13.3), (-12.0, -5.7, z + 9.3), (-15.0, -7.2, z + 2.3)], 0.07, 'steel', seg=5, ink=False)
    k.tube([(-15.0, -7.5, z + 2.0), (-15.0, -7.5, z - 2.0)], 0.12, 'rubber', seg=6, ink=False)
    k.finish('Landmark_CoreTop', ao=False)


# ================================================================ the hoist
def hoist(k, ao):
    """Hoist_Shaft (3 x 3, its landing gates toward local -Y): the mast (a lattice from the floor to 12 m tied back
    to the slab), the base enclosure of mesh panels round three sides, the landing gate frames at the floor and at
    4.2 m, a gate sign, a buffer; Hoist_Cab (the cage: a chequer floor, mesh sides, the roof with its guard rail, the
    drive unit on the mast side); Hoist_CabDoor / Hoist_LandDoor (mesh leaves)"""
    k.begin()
    H = 12.0
    k.rb(-1.5, 1.5, -1.5, 1.5, 0.0, 0.1, 'concD', ch=0.02)
    k.push(0.0, 1.85, 0)
    lattice_mast(k, 0.1, H, 0.65, 'galv', 'galv', bay=1.5, r=0.05, rw=0.025)
    k.pop()
    for z in (4.0, 8.2):
        k.tube([(0.0, 1.55, z), (-1.4, 1.45, z), (-1.4, 1.5, z - 0.6)], 0.04, 'galv', seg=4, ink=False)
    # the enclosure: mesh panels on the sides and the back up to 2.2 m, frame posts
    for (a, b, c_, d) in ((-1.48, -1.44, -1.44, 1.44), (1.44, 1.48, -1.44, 1.44), (-1.44, 1.44, 1.44, 1.48)):
        k.rb(a, b, c_, d, 0.1, 2.2, 'netGD', ch=0.0, ink=False)
    for (x, y) in ((-1.46, -1.46), (1.46, -1.46), (-1.46, 1.46), (1.46, 1.46)):
        k.rb(x - 0.04, x + 0.04, y - 0.04, y + 0.04, 0.0, 2.3, 'hazY', ch=0.0)
    for z0 in (0.0, 4.2):
        for sx in (-1, 1):
            k.rb(sx * 0.7 - 0.05, sx * 0.7 + 0.05, -1.5, -1.38, z0, z0 + 2.4, 'hazY', ch=0.01)
        k.rb(-0.75, 0.75, -1.5, -1.38, z0 + 2.35, z0 + 2.5, 'hazY', ch=0.01)
        for (a, b) in ((-1.42, -0.75), (0.75, 1.42)):
            k.rb(a, b, -1.48, -1.44, z0 + 0.1, z0 + 2.3, 'netGD', ch=0.0, ink=False)
    N.sign_board(k, -0.6, 0.6, 2.55, 2.95, -1.5, 'hazY', 'ink', 'HOIST', 'ink', face=-1, d=0.012, screws='steel', font='display', shadow=None)
    k.col(-1.5, -1.36, -1.5, 1.5, 0.0, 2.3)
    k.col(1.36, 1.5, -1.5, 1.5, 0.0, 2.3)
    k.col(-1.5, 1.5, 1.36, 1.5, 0.0, 2.3)
    k.col(-0.36, 0.36, 1.5, 2.2, 0.0, H)
    k.finish('Hoist_Shaft', ao=ao)
    k.begin()
    k.rb(-1.25, 1.25, -1.25, 1.25, -0.2, 0.06, 'steelD', ch=0.02)
    k.rb(-1.2, 1.2, -1.2, 1.2, 0.06, 0.068, 'galv', ch=0.0, ink=False)
    for (a, b, c_, d) in ((-1.33, -1.27, -1.25, 1.25), (1.27, 1.33, -1.25, 1.25), (-1.25, 1.25, 1.27, 1.33)):
        k.rb(a, b, c_, d, 0.07, 2.4, 'netGD', ch=0.0, ink=False)
    for (x, y) in ((-1.3, -1.3), (1.3, -1.3), (-1.3, 1.3), (1.3, 1.3)):
        k.rb(x - 0.04, x + 0.04, y - 0.04, y + 0.04, -0.2, 2.5, 'hazY', ch=0.0)
    k.rb(-1.33, 1.33, -1.33, 1.33, 2.4, 2.5, 'hazY', ch=0.02)
    k.rb(-0.6, 0.6, 1.33, 1.8, 0.2, 2.2, 'steelD', ch=0.04)
    k.rb(-0.3, 0.3, 1.0, 1.25, 0.9, 1.5, 'steel', ch=0.02)
    k.finish('Hoist_Cab', ao=False)
    for name in ('Hoist_CabDoor', 'Hoist_LandDoor'):
        k.begin()
        k.rb(-0.32, 0.32, -0.02, 0.02, 0.02, 2.36, 'netGD', ch=0.0, ink=False)
        N.frame_bars(k, -0.29, 0.29, 0.05, 2.33, -0.02, 0.03, 0.02, 'hazY')
        N.frame_bars(k, -0.29, 0.29, 0.05, 2.33, 0.02, 0.03, 0.02, 'hazY', face=1)
        k.finish(name, ao=False)


# ================================================================ stairs, columns, props, beams
def scaff_stair(k, ao):
    """ScaffStair (3 x 8, rising toward +Y to 4.2 m over 7.2 m, gentle enough for the robots): a scaffold stair tower:
    tube standards and ledgers, an aluminium flight with grating treads, the guard rails both sides, the top landing"""
    k.begin()
    n = 20
    X.stairs(k, -0.9, 0.9, -4.0, 3.2, 4.2, n, 'galv', 'steel', open_risers=True)
    k.rb(-0.9, 0.9, 3.2, 4.0, 4.06, 4.2, 'galv', ch=0.01)
    k.wcol(-0.9, 0.9, 3.2, 4.0, 0.0, 4.2)
    for x in (-1.3, 1.3):
        for y in (-4.0, -1.0, 2.0, 4.0):
            k.tube([(x, y, 0.0), (x, y, 5.4)], 0.024, 'galv', seg=5)
        for z in (2.0, 4.2):
            k.tube([(x, -4.0, z), (x, 4.0, z)], 0.022, 'galv', seg=4, ink=False)
        k.tube([(x, -4.0, 0.2), (x, 2.0, 4.0)], 0.02, 'galv', seg=4, ink=False)
    for s in (-1, 1):
        x = s * 1.0
        k.tube([(x, -4.0, 1.0), (x, 3.2, 5.2), (x, 4.0, 5.2)], 0.024, 'hazY', seg=5)
        k.tube([(x, -4.0, 0.5), (x, 3.2, 4.7), (x, 4.0, 4.7)], 0.018, 'hazY', seg=4, ink=False)
        k.col(x - 0.06, x + 0.06, -4.0, -1.6, 0.0, 1.0)
    k.finish('ScaffStair', ao=ao)


def column(k, name, ao, kind):
    """Col_Form / Col_Bare / Col_Rebar (1 x 1): the next floor's column: in its yellow steel forms with walers and two
    raking push-pull props; freshly struck concrete with its starter bars and a pour line; a rebar cage on its kicker"""
    k.begin()
    rnd = random.Random(len(name))
    H = 4.2
    if kind == 'form':
        k.rb(-0.42, 0.42, -0.42, 0.42, 0.0, H - 0.3, 'plyY', ch=0.02)
        for z in (0.4, 1.2, 2.0, 2.8, 3.5):
            k.rb(-0.48, 0.48, -0.48, 0.48, z - 0.06, z + 0.06, 'steelD', ch=0.01)
        k.tube([(0.0, -0.48, 2.6), (0.0, -2.3, 0.05)], 0.035, 'hiviz', seg=5)
        k.tube([(-0.48, 0.0, 2.4), (-2.2, 0.3, 0.05)], 0.035, 'hiviz', seg=5)
        for (x, y) in ((0.0, -2.3), (-2.2, 0.3)):
            k.rb(x - 0.1, x + 0.1, y - 0.1, y + 0.1, 0.0, 0.03, 'steelD', ch=0.0, ink=False)
        for i in range(6):
            a = i / 6 * 2 * math.pi
            k.tube([(math.cos(a) * 0.25, math.sin(a) * 0.25, H - 0.35), (math.cos(a) * 0.25, math.sin(a) * 0.25, H + 0.4)], 0.014, 'rebar', seg=4, ink=False)
        k.col(-0.5, 0.5, -0.5, 0.5, 0.0, H)
    elif kind == 'bare':
        k.rb(-0.35, 0.35, -0.35, 0.35, 0.0, H - 0.6, 'concL', ch=0.03)
        for z in (1.2, 2.4):
            k.rb(-0.355, 0.355, -0.355, 0.355, z - 0.01, z + 0.01, 'concD', ch=0.0, ink=False)
        for i in range(8):
            a = i / 8 * 2 * math.pi + 0.3
            x, y = math.cos(a) * 0.27, math.sin(a) * 0.27
            k.tube([(x, y, H - 0.65), (x, y, H + 0.25 + 0.05 * (i % 2)), (x * 1.08, y * 1.08, H + 0.35)], 0.014, 'rebar', seg=4, ink=False)
            k.cylr(x * 1.08, y * 1.08, H + 0.33, 0.03, 0.05, 'hiviz', seg=5, ink=False)
        k.col(-0.36, 0.36, -0.36, 0.36, 0.0, H - 0.6)
    else:
        k.rb(-0.36, 0.36, -0.36, 0.36, 0.0, 0.12, 'concD', ch=0.02)
        for i in range(12):
            a = i / 12 * 2 * math.pi
            x, y = math.cos(a) * 0.29, math.sin(a) * 0.29
            k.tube([(x, y, 0.1), (x, y, H)], 0.014, 'rebar', seg=4, ink=False)
        for j in range(10):
            z = 0.25 + j * 0.38
            k.tube([(-0.3, -0.3, z), (0.3, -0.3, z), (0.3, 0.3, z), (-0.3, 0.3, z), (-0.3, -0.3, z)], 0.008, 'rebarD', seg=3, ink=False)
        k.col(-0.33, 0.33, -0.33, 0.33, 0.0, H)
    del rnd
    k.finish(name, ao=ao)


def steel_col(k, name, ao, brace):
    """SteelCol_A / _B (1 x 1): a red-primed H column on its base plate (grout pad, four anchor nuts), a cap plate with
    a beam seat at 4.2 m; B with a knee brace and a column splice"""
    k.begin()
    H = 4.2
    k.rb(-0.32, 0.32, -0.32, 0.32, 0.0, 0.04, 'concD', ch=0.01)
    k.rb(-0.26, 0.26, -0.26, 0.26, 0.04, 0.08, 'primerD', ch=0.0)
    for (x, y) in ((-0.18, -0.18), (0.18, -0.18), (-0.18, 0.18), (0.18, 0.18)):
        k.cylr(x, y, 0.08, 0.025, 0.06, 'steelD', seg=6, ink=False)
    X.ibeam(k, 0.08, H - 0.04, 0.0, 0.0, 0.32, 0.32, 'primer', axis='z')
    k.rb(-0.24, 0.24, -0.24, 0.24, H - 0.04, H, 'primerD', ch=0.0)
    if brace:
        k.rb(-0.22, 0.22, -0.2, 0.2, 2.4, 2.46, 'primerD', ch=0.0, ink=False)
        for (x, y) in ((-0.12, -0.17), (0.12, -0.17), (-0.12, 0.17), (0.12, 0.17)):
            k.cylr(x, y, 2.35, 0.018, 0.16, 'steelD', seg=5, ink=False)
        k.tube([(0.0, 0.17, 3.0), (0.0, 1.0, H - 0.1)], 0.05, 'primer', seg=4)
    k.text('C%d' % (12 if brace else 7), 0.12, 0.0, -0.165, 1.6, 'signW', face='y-', font='display')
    k.col(-0.2, 0.2, -0.2, 0.2, 0.0, H)
    k.finish(name, ao=ao)


def props(k, name, ao, kind):
    """Props_A / _B (2 x 2): shoring under the next slab's formwork: adjustable steel props (outer tube, the inner
    tube with its pin holes and collar nut, base and head plates) carrying timber bearers under the deck at 4.2 m;
    tripod feet; B a stack of spare props lying by them"""
    k.begin()
    rnd = random.Random(kind + 3)
    pts = ((-0.5, -0.5), (0.5, -0.5), (-0.5, 0.5), (0.5, 0.5)) if kind == 0 else ((-0.5, -0.5), (0.5, 0.5))
    for (x, y) in pts:
        k.rb(x - 0.08, x + 0.08, y - 0.08, y + 0.08, 0.0, 0.012, 'steelD', ch=0.0, ink=False)
        k.cylr(x, y, 0.012, 0.03, 2.2, 'hiviz', seg=6, ink=False)
        k.cylr(x, y, 2.2, 0.022, 1.7, 'galv', seg=6, ink=False)
        k.cylr(x, y, 2.05, 0.045, 0.1, 'hiviz', seg=6, ink=False)
        k.rb(x - 0.08, x + 0.08, y - 0.08, y + 0.08, 3.9, 3.912, 'steelD', ch=0.0, ink=False)
    for y in ((-0.5, 0.5) if kind == 0 else (-0.5,)):
        k.rb(-0.9, 0.9, y - 0.05, y + 0.05, 3.912, 4.15, 'wood', ch=0.0)
    if kind == 0:
        for (x, y) in ((-0.5, -0.5), (0.5, 0.5)):
            for i in range(3):
                a = i / 3 * 2 * math.pi
                k.tube([(x, y, 0.6), (x + math.cos(a) * 0.4, y + math.sin(a) * 0.4, 0.0)], 0.012, 'steelD', seg=3, ink=False)
    else:
        for i in range(5):
            k.cylr(-0.8, -0.2 + i * 0.09 + (0.04 if i % 2 else 0), 0.05 + (i % 2) * 0.06, 0.03, 1.7, 'hiviz', seg=6, rot=(0, 90, 0), ink=False)
        k.rb(-0.85, 0.95, -0.35, 0.35, 0.0, 0.04, 'wood', ch=0.0, ink=False)
    for (x, y) in pts:
        k.col(x - 0.06, x + 0.06, y - 0.06, y + 0.06, 0.0, 4.1)
    if kind == 1:
        k.col(-0.85, 0.95, -0.35, 0.35, 0.0, 0.2)
    del rnd
    k.finish(name, ao=ao)


def beams(k, ao):
    """Beams (8 x 8, hung from the 4.2 m layer, collide-free): the steel grid of the next floor: two primary beams
    along X on the column lines, three secondaries between them, the connections' bolted cleats"""
    k.begin()
    for y in (-3.9, 3.9):
        X.ibeam(k, -4.0, 4.0, y, -0.25, 0.22, 0.5, 'primer')
    for x in (-2.0, 0.0, 2.0):
        k.push(x, 0.0, 90)
        X.ibeam(k, -3.8, 3.8, 0.0, -0.18, 0.16, 0.36, 'primer')
        k.pop()
        for s in (-1, 1):
            k.rb(x - 0.06, x + 0.06, s * 3.8 - 0.02, s * 3.8 + 0.02, -0.4, -0.05, 'primerD', ch=0.0, ink=False)
    for (x, y) in ((-3.75, -3.9), (3.75, -3.9), (-3.75, 3.9), (3.75, 3.9)):
        k.rb(x - 0.2, x + 0.2, y - 0.2, y + 0.2, -0.52, -0.48, 'primerD', ch=0.0, ink=False)
    k.finish('Beams', ao=ao)


# ================================================================ the site's things
def site_office(k, ao):
    """SiteOffice (6 x 3): a portacabin on timber bearers: ribbed white cladding with blue corner posts, two windows with
    their bars and a drawing table and plans inside, the door with its steps and handrail, an air conditioner, the
    signs (SITE OFFICE, the site rules board), a fire point"""
    k.begin()
    L, D, H = 2.9, 1.35, 2.7
    for x in (-2.4, 0.0, 2.4):
        k.rb(x - 0.12, x + 0.12, -D, D, 0.0, 0.18, 'woodD', ch=0.0)
    k.rb(-L, L, -D, D, 0.18, H, 'cabin', ch=0.04)
    for i in range(16):
        x = -L + 0.2 + i * (2 * L - 0.4) / 15
        k.rb(x - 0.02, x + 0.02, -D - 0.012, -D + 0.01, 0.25, H - 0.1, 'cabin', ch=0.0, ink=False)
    for (x, y) in ((-L, -D), (L, -D), (-L, D), (L, D)):
        k.rb(x - 0.08, x + 0.08, y - 0.08, y + 0.08, 0.15, H + 0.08, 'cabinB', ch=0.01)
    k.rb(-L - 0.08, L + 0.08, -D - 0.08, D + 0.08, H, H + 0.12, 'cabinB', ch=0.02)
    for x in (-1.9, -0.2):
        k.rb(x - 0.55, x + 0.55, -D - 0.02, -D + 0.02, 1.0, 1.9, 'glassD', ch=0.0, ink=False)
        N.frame_bars(k, x - 0.55, x + 0.55, 1.0, 1.9, -D - 0.02, 0.04, 0.03, 'cabinB')
        for i in range(4):
            xx = x - 0.4 + i * 0.27
            k.rb(xx - 0.012, xx + 0.012, -D - 0.07, -D - 0.04, 1.0, 1.9, 'steelD', ch=0.0, ink=False)
    k.rb(-2.4, -1.4, -D + 0.1, -D + 0.7, 0.95, 1.0, 'wood', ch=0.01)
    k.rbr(-1.9, -D + 0.4, 1.02, 0.7, 0.45, 0.01, 'signW', rot=(0, 0, 8), ch=0.0, ink=False)
    # the door, its steps and rail
    k.rb(1.2, 2.1, -D - 0.03, -D + 0.01, 0.2, 2.3, 'cabinB', ch=0.01)
    N.handle(k, 1.35, 1.1, -D - 0.03, 0.15, 'galv', vertical=True)
    N.sign_board(k, 1.25, 2.05, 1.85, 2.15, -D - 0.045, 'signW', 'cabinB', 'OFFICE', 'cabinB', face=-1, d=0.016, screws=None, font='display', shadow=None)
    for i, z in enumerate((0.0, 0.2)):
        k.rb(1.05, 2.25, -D - 0.9 + i * 0.3, -D - 0.02, z, z + 0.2, 'galv', ch=0.01)
    k.tube([(2.3, -D - 0.9, 0.0), (2.3, -D - 0.9, 1.0), (2.3, -D - 0.05, 1.2)], 0.02, 'galv', seg=4)
    # the air conditioner, the rules board, the fire point
    k.rb(-2.7, -2.1, -D - 0.32, -D, 2.0, 2.5, 'signW', ch=0.03)
    k.cylr(-2.4, -D - 0.33, 2.25, 0.18, 0.01, 'steelD', seg=10, rot=(90, 0, 0), ink=False)
    N.sign_board(k, 2.3, 2.75, 0.9, 1.7, -D - 0.06, 'safeG', 'signW', 'RULES', 'signW', face=-1, d=0.016, screws=None, font='display', shadow=None)
    k.lathe([(0.0, 0.0), (0.08, 0.0), (0.09, 0.05), (0.09, 0.42), (0.06, 0.5), (0.0, 0.52)], lambda i: 'signW' if i == 3 else 'safeR', seg=8, x=-0.95,
            y=-D - 0.12, z=0.2)
    k.col(-L - 0.1, L + 0.1, -D - 0.1, D + 0.1, 0.0, H + 0.1)
    k.col(1.05, 2.3, -D - 0.9, -D, 0.0, 0.4)
    k.finish('SiteOffice', ao=ao)


def weld_bay(k, ao):
    """WeldBay (5 x 4): a welding bay: red welding curtains on wheeled frames round three sides, a girder on two
    trestles with a half-made connection, the welding inverter on its trolley with its leads, a gas trolley with an
    oxygen and an acetylene bottle, a grinder and a helmet on the steel"""
    k.begin()
    for (x0, x1, y0, y1) in ((-2.4, 2.4, 1.85, 1.9), (-2.45, -2.4, -1.9, 1.9), (2.4, 2.45, -1.9, 1.9)):
        k.rb(x0, x1, y0, y1, 0.25, 1.9, 'curtain', ch=0.0, ink=False)
    for (x, y) in ((-2.42, 1.87), (2.42, 1.87), (-2.42, -1.9), (2.42, -1.9), (0.0, 1.87)):
        k.tube([(x, y, 0.05), (x, y, 2.0)], 0.022, 'steelD', seg=4)
        k.cylr(x, y, 0.0, 0.05, 0.06, 'rubber', seg=6, ink=False)
    for (a, b) in (((-2.42, 1.87), (2.42, 1.87)), ((-2.42, -1.9), (-2.42, 1.87)), ((2.42, -1.9), (2.42, 1.87))):
        k.tube([(a[0], a[1], 1.95), (b[0], b[1], 1.95)], 0.02, 'steelD', seg=4, ink=False)
    for x in (-1.4, 1.4):
        k.rb(x - 0.08, x + 0.08, -0.5, 0.5, 0.0, 0.75, 'steelD', ch=0.01)
        k.rb(x - 0.12, x + 0.12, -0.6, 0.6, 0.75, 0.8, 'steel', ch=0.0)
    X.ibeam(k, -2.0, 2.0, 0.0, 1.02, 0.25, 0.44, 'primer')
    k.rb(0.6, 0.62, -0.14, 0.14, 0.82, 1.22, 'primerD', ch=0.0, ink=False)
    k.rbr(-0.5, 0.0, 1.28, 0.22, 0.26, 0.12, 'ink', rot=(0, 20, 0), ch=0.04)
    k.rbr(0.8, 0.05, 1.28, 0.28, 0.1, 0.08, 'hiviz', rot=(0, 0, 30), ch=0.02)
    # the inverter on its trolley and the leads
    k.rb(-2.1, -1.5, -1.6, -1.1, 0.25, 0.75, 'paintB', ch=0.03)
    k.rb(-2.15, -1.45, -1.65, -1.05, 0.12, 0.25, 'steelD', ch=0.0)
    for x in (-2.05, -1.55):
        k.cylr(x, -1.35, 0.08, 0.08, 0.04, 'rubber', seg=8, rot=(90, 0, 0), ink=False)
    k.rope((-1.8, -1.1, 0.5), (0.6, 0.0, 0.85), -0.4, 0.015, 'cable', n=8, seg=3)
    k.rope((-1.7, -1.1, 0.4), (1.3, -0.5, 0.0), 0.0, 0.015, 'cable', n=6, seg=3)
    # the gas trolley
    k.rb(1.4, 2.1, -1.7, -1.2, 0.05, 0.12, 'steelD', ch=0.0)
    for (x, c) in ((1.6, 'bottleB'), (1.9, 'bottleM')):
        k.lathe([(0.11, 0.0), (0.12, 0.05), (0.12, 1.1), (0.08, 1.25), (0.04, 1.3)], c, seg=10, x=x, y=-1.45, z=0.12)
        k.cylr(x, -1.45, 1.42, 0.035, 0.08, 'brass', seg=6, ink=False)
    k.tube([(1.45, -1.25, 0.12), (1.4, -1.2, 1.3)], 0.02, 'steelD', seg=4, ink=False)
    k.col(-2.45, 2.45, 1.82, 1.92, 0.0, 1.9)
    k.col(-2.47, -2.38, -1.9, 1.9, 0.0, 1.9)
    k.col(2.38, 2.47, -1.9, 1.9, 0.0, 1.9)
    k.col(-2.0, 2.0, -0.6, 0.6, 0.0, 1.25)
    k.col(-2.15, -1.45, -1.65, -1.05, 0.0, 0.75)
    k.col(1.4, 2.1, -1.7, -1.2, 0.0, 1.4)
    k.finish('WeldBay', ao=ao)


def rebar_stack(k, ao):
    """RebarStack (4 x 2): bundles of rebar on timber bearers, each bundle tied with wire and tagged; bent L-bars and
    links in a stillage at one end"""
    k.begin()
    for x in (-1.4, 0.0, 1.4):
        k.rb(x - 0.08, x + 0.08, -0.85, 0.85, 0.0, 0.12, 'wood', ch=0.0)
    for b, (y, n) in enumerate(((-0.45, 7), (0.05, 6), (0.5, 5))):
        for i in range(n):
            zz = 0.14 + (i // 4) * 0.045
            yy = y + (i % 4) * 0.045
            k.lathe([(0.02, 0.0), (0.02, 3.8 - b * 0.4)], 'rebar' if i % 3 else 'rebarD', seg=4, x=-1.9 + b * 0.2, y=yy, z=zz, rot=(0, 90, 0), ink=False)
        for x in (-1.0, 0.8):
            k.lathe([(0.1, 0.0), (0.1, 0.03)], 'steelD', seg=6, x=x, y=y + 0.07, z=0.2, rot=(0, 90, 0), caps=False, ink=False)
        k.rb(-1.5, -1.4, y - 0.02, y + 0.12, 0.2, 0.3, 'hazY', ch=0.0, ink=False)
    k.col(-1.95, 1.95, -0.85, 0.85, 0.0, 0.32)
    k.finish('RebarStack', ao=ao)


def ply_stack(k, name, ao, kind):
    """PlyStack / PlyStack_B (2 x 2): film-faced plywood sheets stacked on a pallet, strapped (B: yellow formwork
    panels on edge in a rack, a few leaning)"""
    k.begin()
    k.rb(-0.75, 0.75, -0.95, 0.95, 0.0, 0.14, 'wood', ch=0.0)
    for y in (-0.8, 0.0, 0.8):
        k.rb(-0.75, 0.75, y - 0.06, y + 0.06, 0.0, 0.1, 'woodD', ch=0.0, ink=False)
    if kind == 0:
        for i in range(10):
            z = 0.14 + i * 0.05
            k.rb(-0.73 + 0.01 * (i % 2), 0.73, -0.93, 0.93 - 0.01 * (i % 3), z, z + 0.048, 'ply' if i % 3 else 'plyD', ch=0.0)
        for y in (-0.5, 0.5):
            k.rb(-0.76, 0.76, y - 0.02, y + 0.02, 0.13, 0.66, 'paintB', ch=0.0, ink=False)
        k.col(-0.75, 0.75, -0.95, 0.95, 0.0, 0.66)
    else:
        for x in (-0.65, 0.65):
            k.rb(x - 0.04, x + 0.04, -0.9, 0.9, 0.14, 1.4, 'steelD', ch=0.0)
        for i in range(6):
            x = -0.45 + i * 0.18
            k.rb(x - 0.04, x + 0.04, -0.85, 0.85, 0.14, 1.35, 'plyY' if i % 2 else 'plyYD', ch=0.0)
        k.col(-0.75, 0.75, -0.95, 0.95, 0.0, 1.4)
    k.finish(name, ao=ao)


def pallets(k, name, ao, kind):
    """Pallets / Pallets_B (2 x 2): cement bags stacked in courses on a pallet, one torn and spilling (B: concrete
    blocks banded on a pallet, a few off it)"""
    k.begin()
    rnd = random.Random(kind + 11)
    k.rb(-0.6, 0.6, -0.5, 0.5, 0.0, 0.14, 'wood', ch=0.0)
    if kind == 0:
        for c in range(4):
            for j in range(2):
                for i in range(2):
                    x, y = -0.3 + i * 0.6, -0.25 + j * 0.5
                    if c % 2:
                        x, y = -0.25 + j * 0.5, -0.3 + i * 0.6
                    sx, sy = (0.56, 0.44) if c % 2 == 0 else (0.44, 0.56)
                    k.rbr(x, y, 0.2 + c * 0.13, sx, sy, 0.12, 'sack', rot=(0, 0, rnd.uniform(-4, 4)), ch=0.04)
        k.text('CEMENT', 0.06, -0.3, -0.73, 0.62, 'safeR', face='y-', font='display', maxw=0.4)
        k.col(-0.6, 0.6, -0.5, 0.5, 0.0, 0.72)
    else:
        for c in range(4):
            for i in range(3):
                for j in range(2):
                    k.rb(-0.55 + i * 0.37, -0.2 + i * 0.37, -0.45 + j * 0.47, 0.0 + j * 0.47, 0.14 + c * 0.21, 0.34 + c * 0.21, 'concL' if (i + j + c) % 3 else 'conc',
                         ch=0.01)
        k.col(-0.6, 0.6, -0.5, 0.5, 0.0, 0.98)
    k.finish(name, ao=ao)


def skip(k, ao):
    """Skip (4 x 2): a yellow waste skip with its sloped ends, the lifting chain bosses, a load of offcuts, broken
    plywood, a bent bar and a sack sticking up"""
    k.begin()
    k.prism([(-1.9, 1.1), (-1.6, 0.0), (1.6, 0.0), (1.9, 1.1)], -0.9, 0.9, 'hazY', rot=(0, 0, 90))
    k.rb(-1.92, 1.92, -0.95, 0.95, 1.1, 1.16, 'plyYD', ch=0.0)
    for s in (-1, 1):
        k.cylr(s * 1.75, -0.96, 0.7, 0.09, 0.1, 'steelD', seg=6, rot=(90, 0, 0), ink=False)
        k.cylr(s * 1.75, 0.96, 0.7, 0.09, 0.1, 'steelD', seg=6, rot=(-90, 0, 0), ink=False)
    rnd = random.Random(4)
    for i in range(7):
        k.rbr(rnd.uniform(-1.3, 1.3), rnd.uniform(-0.5, 0.5), 1.12, rnd.uniform(0.6, 1.2), rnd.uniform(0.1, 0.4), 0.04, rnd.choice(('ply', 'wood', 'plyY')),
              rot=(rnd.uniform(-20, 20), rnd.uniform(-15, 15), rnd.uniform(0, 180)), ch=0.0)
    k.tube([(-1.0, 0.2, 1.0), (0.5, -0.2, 1.6)], 0.015, 'rebar', seg=4, ink=False)
    k.col(-1.9, 1.9, -0.95, 0.95, 0.0, 1.2)
    k.finish('Skip', ao=ao)


def form_table(k, ao):
    """FormTable (3 x 3): a flying formwork table ready to lift: the plywood deck on aluminium joists and bearers, four
    adjustable legs with screw jacks, the lifting points"""
    k.begin()
    k.rb(-1.4, 1.4, -1.4, 1.4, 2.1, 2.14, 'plyD', ch=0.0)
    k.rb(-1.4, 1.4, -1.4, 1.4, 2.14, 2.16, 'ply', ch=0.0, ink=False)
    for x in (-1.0, -0.33, 0.33, 1.0):
        k.rb(x - 0.04, x + 0.04, -1.4, 1.4, 1.95, 2.1, 'galv', ch=0.0)
    for y in (-0.9, 0.9):
        k.rb(-1.4, 1.4, y - 0.06, y + 0.06, 1.78, 1.95, 'steel', ch=0.0)
    for (x, y) in ((-0.9, -0.9), (0.9, -0.9), (-0.9, 0.9), (0.9, 0.9)):
        k.cylr(x, y, 0.06, 0.05, 1.72, 'galv', seg=6, ink=False)
        k.rb(x - 0.12, x + 0.12, y - 0.12, y + 0.12, 0.0, 0.06, 'steelD', ch=0.0, ink=False)
        k.cylr(x, y, 0.4, 0.07, 0.08, 'hiviz', seg=6, ink=False)
    for (x, y) in ((-1.2, -1.2), (1.2, 1.2)):
        X.ring(k, x, y, 2.25, 0.07, 0.015, 'steelD', seg=8, tseg=3, rot=(90, 0, 0))
    k.col(-1.4, 1.4, -1.4, 1.4, 1.75, 2.17)
    for (x, y) in ((-0.9, -0.9), (0.9, -0.9), (-0.9, 0.9), (0.9, 0.9)):
        k.col(x - 0.06, x + 0.06, y - 0.06, y + 0.06, 0.0, 1.8)
    k.finish('FormTable', ao=ao)


def generator(k, ao):
    """Generator (3 x 2): a site generator: the canopy with its louvres and doors, the exhaust stack, the control
    panel, the fuel cap, the lifting frame, a cable out to a distribution board on a stand"""
    k.begin()
    k.rb(-1.3, 1.3, -0.65, 0.65, 0.0, 0.18, 'steelD', ch=0.02)
    k.rb(-1.25, 1.25, -0.6, 0.6, 0.18, 1.45, 'safeG', ch=0.06)
    for s in (-1, 1):
        for i in range(6):
            z = 0.4 + i * 0.13
            k.rb(-1.0, -0.2, *sorted((s * 0.6, s * 0.615)), z, z + 0.05, 'netGD', ch=0.0, ink=False)
        N.handle(k, 0.6, 0.8, s * 0.6, 0.18, 'galv', face=s)
    k.rb(0.4, 1.1, -0.62, -0.6, 0.9, 1.3, 'ink', ch=0.0, ink=False)
    k.rb(0.5, 0.8, -0.63, -0.62, 1.0, 1.15, 'scrE' if 'scrE' in k.pal.names else 'glass', ch=0.0, ink=False)
    k.tube([(-0.9, 0.2, 1.45), (-0.9, 0.2, 1.9)], 0.06, 'steel', seg=6)
    k.rb(-1.2, 1.2, -0.08, 0.08, 1.45, 1.55, 'steelD', ch=0.0)
    X.ring(k, 0.0, 0.0, 1.62, 0.08, 0.02, 'steelD', seg=8, tseg=3, rot=(90, 0, 0))
    k.text('GEN 3', 0.12, -0.6, -0.61, 1.15, 'signW', face='y-', font='display')
    k.rope((1.25, 0.2, 0.3), (2.0, 0.6, 0.0), 0.0, 0.025, 'cable', n=5, seg=4)
    k.col(-1.3, 1.3, -0.65, 0.65, 0.0, 1.55)
    k.finish('Generator', ao=ao)


def cable_drum(k, ao):
    """CableDrum (2 x 2): a cable drum on its spindle stand with the cable half unwound, and an extension reel"""
    k.begin()
    for s in (-1, 1):
        k.cylr(0.0, s * 0.35, 0.65, 0.62, 0.06, 'woodD', seg=14, rot=(90, 0, 0))
        k.tube([(0.0, s * 0.42, 0.0), (0.0, s * 0.42, 0.65)], 0.035, 'steelD', seg=4, ink=False)
    k.cylr(0.0, -0.32, 0.65, 0.45, 0.64, 'cable', seg=14, rot=(-90, 0, 0), ink=False)
    k.tube([(0.0, -0.45, 0.65), (0.0, 0.45, 0.65)], 0.03, 'steel', seg=5, ink=False)
    k.rope((0.0, 0.0, 1.1), (0.9, -0.6, 0.02), 0.2, 0.02, 'cable', n=6, seg=4)
    k.lathe([(0.0, 0.0), (0.18, 0.0), (0.18, 0.04), (0.12, 0.05), (0.12, 0.25), (0.18, 0.26), (0.18, 0.3), (0.0, 0.3)], lambda i: 'hiviz' if i in (3, 4) else 'ink',
            seg=10, x=0.6, y=0.6, z=0.0)
    k.col(-0.65, 0.65, -0.45, 0.45, 0.0, 1.3)
    k.finish('CableDrum', ao=ao)


def girder_stack(k, ao):
    """GirderStack (6 x 2): three red-primed beams on timber dunnage, marked with their piece numbers, the top one rigged
    with two slings and a spreader shackle ready for the crane"""
    k.begin()
    for x in (-2.2, 0.0, 2.2):
        k.rb(x - 0.12, x + 0.12, -0.8, 0.8, 0.0, 0.15, 'wood', ch=0.0)
    for i, (y, z) in enumerate(((-0.4, 0.15), (0.35, 0.15), (0.0, 0.76))):
        X.ibeam(k, -2.8, 2.8, y, z + 0.25, 0.25, 0.5, 'primer')
        k.text('B%d-%d' % (41, 12 + i), 0.12, -1.9, y - 0.127, z + 0.2, 'signW', face='y-', font='display')
    for x in (-2.2, 2.2):     # dunnage between the tiers
        k.rb(x - 0.1, x + 0.1, -0.55, 0.55, 0.65, 0.76, 'woodD', ch=0.0)
    for x in (-1.5, 1.5):
        k.tube([(x, 0.0, 1.26), (0.0, 0.0, 2.3)], 0.02, 'hiviz', seg=3, ink=False)
    X.ring(k, 0.0, 0.0, 2.38, 0.08, 0.02, 'steelD', seg=8, tseg=3, rot=(90, 0, 0))
    k.col(-2.8, 2.8, -0.8, 0.8, 0.0, 0.15)
    k.col(-2.8, 2.8, -0.53, 0.48, 0.15, 0.76)
    k.col(-2.8, 2.8, -0.13, 0.13, 0.76, 1.26)
    k.finish('GirderStack', ao=ao)


def deck_bundle(k, ao):
    """DeckBundle (3 x 2): a bundle of galvanised trapezoidal decking sheets banded on bearers, the top sheet's ribs"""
    k.begin()
    for x in (-1.0, 1.0):
        k.rb(x - 0.08, x + 0.08, -0.7, 0.7, 0.0, 0.12, 'wood', ch=0.0)
    k.rb(-1.4, 1.4, -0.62, 0.62, 0.12, 0.5, 'galv', ch=0.01)
    pts = []
    for i in range(7):
        y0 = -0.6 + i * 0.18
        pts.append([(-1.4, y0 + 0.02, 0.5), (1.4, y0 + 0.02, 0.5), (1.4, y0 + 0.08, 0.5), (-1.4, y0 + 0.08, 0.5)])
    k.polys(pts, 'steelD', (0, 0, 1))
    for i in range(6):
        k.rb(-1.395, 1.395, -0.6 + i * 0.2 + 0.05, -0.6 + i * 0.2 + 0.12, 0.5, 0.56, 'galv', ch=0.0, ink=False)
    for x in (-0.7, 0.7):
        k.rb(x - 0.02, x + 0.02, -0.64, 0.64, 0.11, 0.58, 'paintB', ch=0.0, ink=False)
    k.col(-1.4, 1.4, -0.7, 0.7, 0.0, 0.58)
    k.finish('DeckBundle', ao=ao)


def scissor_lift(k, ao):
    """ScissorLift (3 x 2): a scissor lift raised to 2.6 m: the yellow chassis on its wheels, the crossed arms, the
    platform with its guard rails and toe boards, the control box, the beacon"""
    k.begin()
    k.rb(-1.2, 1.2, -0.55, 0.55, 0.12, 0.45, 'hazY', ch=0.04)
    for (x, y) in ((-0.95, -0.55), (0.95, -0.55), (-0.95, 0.55), (0.95, 0.55)):
        k.cylr(x, y, 0.15, 0.15, 0.12, 'rubber', seg=10, rot=(90, 0, 0), ink=False)
    zt = 2.6
    for s in (-1, 1):
        y = s * 0.45
        for j in range(3):
            za, zb = 0.45 + j * (zt - 0.45) / 3, 0.45 + (j + 1) * (zt - 0.45) / 3
            k.tube([(-1.0, y, za), (1.0, y, zb)], 0.04, 'craneD', seg=4)
            k.tube([(1.0, y, za), (-1.0, y, zb)], 0.04, 'craneD', seg=4)
    k.rb(-1.25, 1.25, -0.6, 0.6, zt, zt + 0.1, 'galv', ch=0.01)
    X.railing(k, [(-1.2, -0.55), (1.2, -0.55), (1.2, 0.55), (-1.2, 0.55), (-1.2, -0.55)], 1.0, 'hazY', 'hazY', every=1.2, r=0.02, z0=zt + 0.1,
              foot=False)
    k.rb(0.7, 1.0, -0.55, -0.4, zt + 0.7, zt + 1.0, 'ink', ch=0.01)
    k.lathe([(0.0, 0.0), (0.06, 0.0), (0.06, 0.06), (0.04, 0.12), (0.0, 0.13)], lambda i: 'steelD' if i < 1 else 'hiviz', seg=8, x=-1.0, y=0.4, z=0.45, ink=False)
    k.col(-1.25, 1.25, -0.6, 0.6, 0.0, 0.45)
    k.col(-1.25, 1.25, -0.6, 0.6, zt, zt + 0.1)
    k.finish('ScissorLift', ao=ao)


def stud_station(k, ao):
    """StudStation (3 x 2): shear-stud welding: the stud welder on its trolley (a big grey box with dials), its heavy
    leads, boxes of studs and ceramic ferrules on a pallet, the stud gun on its hook"""
    k.begin()
    k.rb(-1.3, -0.3, -0.45, 0.45, 0.2, 1.1, 'steel', ch=0.04)
    for x in (-1.15, -0.45):
        k.cylr(x, 0.0, 0.0, 0.12, 0.08, 'rubber', seg=8, rot=(90, 0, 0), ink=False)
    for i in range(3):
        X.gauge(k, -1.05 + i * 0.3, 0.85, -0.45, 0.07, 'steelD', 'signW', 'ink')
    k.rb(0.1, 1.3, -0.45, 0.45, 0.0, 0.12, 'wood', ch=0.0)
    for i in range(4):
        k.rb(0.15 + (i % 2) * 0.58, 0.68 + (i % 2) * 0.58, -0.4 + (i // 2) * 0.42, -0.02 + (i // 2) * 0.42, 0.12, 0.42, 'sack' if i % 2 else 'cabinB', ch=0.02)
    k.rope((-0.8, -0.45, 0.6), (0.6, -0.9, 0.02), 0.0, 0.03, 'cable', n=6, seg=4)
    k.rbr(0.75, -0.95, 0.12, 0.45, 0.12, 0.1, 'ink', rot=(0, 0, 25), ch=0.02)
    k.col(-1.3, -0.3, -0.45, 0.45, 0.0, 1.1)
    k.col(0.1, 1.3, -0.45, 0.45, 0.0, 0.45)
    k.finish('StudStation', ao=ao)


def rebar_mat(k, ao):
    """RebarMat (4 x 4, floor layer): a bottom mat of rebar laid on the slab ready to be lifted: bars both ways on
    plastic chairs, tied at the crossings"""
    k.begin()
    for i in range(9):
        t = -1.8 + i * 0.45
        k.lathe([(0.012, 0.0), (0.012, 3.8)], 'rebar', seg=4, x=-1.9, y=t, z=0.05, rot=(0, 90, 0), caps=False, ink=False)
        k.lathe([(0.012, 0.0), (0.012, 3.8)], 'rebarD', seg=4, x=t, y=-1.9, z=0.075, rot=(-90, 0, 0), caps=False, ink=False)
    for i in range(4):
        for j in range(4):
            k.cylr(-1.35 + i * 0.9, -1.35 + j * 0.9, 0.0, 0.03, 0.04, 'hiviz', seg=5, ink=False)
    k.finish('RebarMat', ao=ao)


def cover(k, ao):
    """Cover (2 x 2, floor layer): a plywood cover screwed over a floor penetration, its painted warning and taped
    edges"""
    k.begin()
    k.rb(-0.7, 0.7, -0.7, 0.7, 0.0, 0.025, 'ply', ch=0.004)
    for (a, b, c_, d) in ((-0.7, 0.7, -0.7, -0.64), (-0.7, 0.7, 0.64, 0.7), (-0.7, -0.64, -0.64, 0.64), (0.64, 0.7, -0.64, 0.64)):
        k.rb(a, b, c_, d, 0.025, 0.029, 'hazY', ch=0.0, ink=False)
    k.text('HOLE', 0.18, 0.0, -0.1, 0.03, 'safeR', face='up', font='display')
    k.finish('Cover', ao=ao)


def build(k, ao):
    crane(k, ao)
    core(k, ao)
    hoist(k, ao)
    scaff_stair(k, ao)
    for n, kind in (('Col_Form', 'form'), ('Col_Bare', 'bare'), ('Col_Rebar', 'rebar')):
        column(k, n, ao, kind)
    steel_col(k, 'SteelCol_A', ao, False)
    steel_col(k, 'SteelCol_B', ao, True)
    props(k, 'Props_A', ao, 0)
    props(k, 'Props_B', ao, 1)
    beams(k, ao)
    site_office(k, ao)
    weld_bay(k, ao)
    stud_station(k, ao)
    rebar_stack(k, ao)
    ply_stack(k, 'PlyStack', ao, 0)
    ply_stack(k, 'PlyStack_B', ao, 1)
    pallets(k, 'Pallets', ao, 0)
    pallets(k, 'Pallets_B', ao, 1)
    skip(k, ao)
    form_table(k, ao)
    generator(k, ao)
    cable_drum(k, ao)
    girder_stack(k, ao)
    deck_bundle(k, ao)
    scissor_lift(k, ao)
    rebar_mat(k, ao)
    cover(k, ao)
