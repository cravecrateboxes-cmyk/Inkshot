"""kit-drydock set pieces and props: the half-built ship (landmark, zone 2: the painted bow with its forecastle, the
open midbody showing its frames, deck beams and tank top, the stern block not yet joined with its rudder and shaft
boss, keel blocks under all of it) and the scaffolding along both sides (decks at 2.6 m and 5.2 m, stairs at the
ends); the portal crane on its rails (landmark, zone 1); hull blocks on cribbing, plate and pipe stacks, the
propeller on its stand, the anchor and its chain, the site office, gas bottle cages, welding sets, cable reels,
crates, drums, rope coils, barriers, a forklift, the loading platform, mooring bitts, scaffold towers, crane rails."""
import math
import random

import nm_kit as N
import nm58_kit as X
from nm_kit import EMB

KEEL = 1.3        # the keel's underside on the blocks
DECK = 9.8        # the main deck
B = 5.0           # half the beam


def section(b, z0, zt, kind=0):
    """a hull cross-section (local y, z), counter-clockwise: flat keel, bilge, the side (a knuckle at the boot-top
    line), the deck edge"""
    return [(-b * 0.3, z0), (b * 0.3, z0), (b * 0.86, z0 + 0.3), (b, z0 + 1.1), (b, 4.3), (b, zt), (-b, zt), (-b, 4.3), (-b, z0 + 1.1), (-b * 0.86, z0 + 0.3)]


def hull_col(i, j):
    return 'hullR' if j in (0, 1, 2, 3, 7, 8, 9) else ('hullW' if j == 5 else 'hullN')


def keel_blocks(k, y0, y1, step=3.0):
    """timber keel blocks on steel bases under the keel (and a bilge block either side every other station)"""
    y = y0
    i = 0
    while y <= y1:
        for x, h in ((0.0, KEEL),) + (((-3.4, KEEL + 0.55), (3.4, KEEL + 0.55)) if i % 2 == 0 else ()):
            k.rb(x - 0.45, x + 0.45, y - 0.4, y + 0.4, 0.0, 0.5, 'steelD', ch=0.03, seg=1)
            for j in range(2):
                z0 = 0.5 + j * (h - 0.5) / 2
                k.rb(x - 0.38 + 0.03 * j, x + 0.38 - 0.03 * j, y - 0.32, y + 0.32, z0 + 0.004, z0 + (h - 0.5) / 2 - 0.004, 'woodD' if j % 2 else 'wood', ch=0.02,
                     seg=1, ink=False)
        y += step
        i += 1


def bow(k, ao):
    """Landmark_HullBow (the north part of the ship, y 4 .. 18): the hull lofted to the raked stem with its bulb, the
    forecastle with bulwark, windlass, bitts and the foremast, the hawse pipes and an anchor, draught marks"""
    k.begin()
    st = []
    for (y, b, zt, z0) in ((4.0, B, DECK, KEEL), (8.0, B, DECK + 0.1, KEEL), (11.5, 4.6, DECK + 0.3, KEEL + 0.1), (14.0, 3.6, DECK + 0.5, KEEL + 0.6),
                           (16.0, 2.2, DECK + 0.7, KEEL + 1.6), (17.4, 0.7, DECK + 0.85, KEEL + 3.0), (17.9, 0.15, DECK + 0.9, KEEL + 4.2)):
        st.append((y, section(b, z0, zt)))
    k.push(0, 0, 90)
    N.loft_x(k, [(y, [(-yy, zz) for (yy, zz) in prof]) for (y, prof) in st], hull_col)
    k.pop()
    k.lathe([(0.0, 0.0), (0.9, 0.3), (1.0, 1.0), (0.85, 1.9), (0.0, 2.3)], 'hullR', seg=16, x=0.0, y=16.2, z=KEEL + 1.2, rot=(-90, 0, 0), sx=1.0, sy=1.25)
    # the forecastle: deck plate, bulwark, windlass, bitts, the foremast
    k.plate([(-B + 0.1, 8.0), (-2.5, 8.0), (0.0, 8.0), (2.5, 8.0), (B - 0.1, 8.0), (4.7, 9.8), (4.4, 11.5), (3.9, 12.8), (3.4, 14.0), (2.0, 16.0), (0.5, 17.3),
             (-0.5, 17.3), (-2.0, 16.0), (-3.4, 14.0), (-3.9, 12.8), (-4.4, 11.5), (-4.7, 9.8)], DECK + 0.1, DECK + 0.25, 'deck', ink=False)
    for s in (-1, 1):
        k.tube([(s * (B - 0.1), 8.0, DECK + 1.2), (s * 4.4, 11.5, DECK + 1.4), (s * 3.4, 14.0, DECK + 1.6), (s * 2.0, 16.0, DECK + 1.8), (s * 0.4, 17.4, DECK + 2.0)],
               0.05, 'craneW', seg=6)
        k.cylr(s * 1.3, 13.0, DECK + 0.25, 0.42, 0.6, 'hullG', seg=12, rot=(0, 90, 0), ch=0.04)
        k.cylr(s * 1.3 - s * 0.3, 13.0, DECK + 0.55, 0.62, 0.12, 'craneR', seg=14, rot=(0, 90, 0))
        k.lathe([(0.0, 0.0), (0.16, 0.0), (0.14, 0.45), (0.18, 0.5), (0.0, 0.52)], 'iron', seg=10, x=s * 3.2, y=10.0, z=DECK + 0.25)
        # the hawse pipe and the anchor stowed in it
        k.cylr(s * 2.6, 15.0, 7.2, 0.28, 0.4, 'hullG', seg=10, rot=(0, 90 * s, 0))
        k.lathe([(0.0, 0.0), (0.1, 0.0), (0.08, 1.2), (0.0, 1.25)], 'iron', seg=6, x=s * 2.75, y=15.0, z=5.9)
        for i in range(4):
            k.text(str(2 + i * 2), 0.28, s * (B + 0.01), 7.6, KEEL + 1.0 + i * 1.0, 'white', face='x+' if s > 0 else 'x-', font='display')
    k.cylr(0.0, 15.2, DECK + 0.25, 0.16, 7.0, 'craneW', seg=10)
    k.tube([(-1.2, 15.2, DECK + 5.4), (1.2, 15.2, DECK + 5.4)], 0.06, 'craneW', seg=6)
    for s in (-1, 1):
        k.rope((0.0, 15.2, DECK + 7.0), (s * 2.0, 17.0, DECK + 2.0), 0.05, 0.012, 'cable', n=4, seg=4)
    keel_blocks(k, 5.0, 15.0)
    k.col(-B, B, 4.0, 11.5, 0.0, DECK)
    k.col(-3.6, 3.6, 11.5, 15.5, 0.0, DECK)
    k.col(-1.6, 1.6, 15.5, 17.8, 0.0, DECK)
    k.finish('Landmark_HullBow', ao=ao)


def midbody(k, ao):
    """Landmark_HullMid (y -6 .. 4): the open block: shell plating to 5 m (primer, weld seams), above it the bare
    frames to the deck, the deck beams and a deck plate laid half across, the tank top inside, a block hanging from
    the dock crane's hook (the chain falls), keel blocks"""
    k.begin()
    k.push(0, 0, 90)
    low = [(-B * 0.3, KEEL), (B * 0.3, KEEL), (B * 0.86, KEEL + 0.3), (B, KEEL + 1.1), (B, 5.0), (B - 0.1, 5.0), (B - 0.1, KEEL + 1.2),
           (B * 0.84, KEEL + 0.42), (B * 0.3, KEEL + 0.12), (-B * 0.3, KEEL + 0.12), (-B * 0.84, KEEL + 0.42), (-B + 0.1, KEEL + 1.2), (-B + 0.1, 5.0),
           (-B, 5.0), (-B, KEEL + 1.1), (-B * 0.86, KEEL + 0.3)]
    N.loft_x(k, [(-6.0, low), (4.0, low)], lambda i, j: 'hullR' if j in (0, 1, 2, 15) else ('primer' if j in (3, 14) else 'primerD'))
    k.pop()
    for y in (-3.5, -1.0, 1.5):
        for s in (-1, 1):
            k.rb(*sorted((s * (B + EMB), s * (B - 0.01))), y - 0.012, y + 0.012, KEEL + 1.2, 4.97, 'weld', ch=0.003, seg=1, ink=False)
    # the frames: L sections up the sides from the plating to the deck, the deck beams across
    for i in range(11):
        y = -5.5 + i * 0.95
        for s in (-1, 1):
            k.rb(*sorted((s * (B - 0.02), s * (B - 0.3))), y - 0.05, y + 0.05, 5.0 - 0.1, DECK - 0.4, 'primer', ch=0.01, seg=1)
        if i % 2 == 0:
            k.rb(-B + 0.04, B - 0.04, y - 0.06, y + 0.06, DECK - 0.35, DECK - 0.004, 'primer', ch=0.01, seg=1)
    k.rb(-B + 0.3, B - 0.3, -6.0, 4.0, 2.6, 2.75, 'primerD', ch=0.02)
    k.rb(-B, B * 0.1, -6.0, 4.0, DECK, DECK + 0.12, 'deck', ch=0.02)
    for s in (-1, 1):
        k.rb(*sorted((s * (B - 0.02), s * (B - 0.35))), -6.0, 4.0, DECK - 0.4, DECK, 'primerD', ch=0.02)
    for y in (-4.0, 0.0):
        k.rb(-0.1, 0.1, y - 0.6, y + 0.6, 2.75, 3.8, 'primerD', ch=0.02)
    keel_blocks(k, -5.0, 3.0)
    k.col(-B, B, -6.0, 4.0, 0.0, 5.0)
    for s in (-1, 1):
        k.col(*sorted((s * B, s * (B - 0.35))), -6.0, 4.0, 5.0, DECK)
    k.finish('Landmark_HullMid', ao=ao)


def stern(k, ao):
    """Landmark_HullStern (y -18 .. -8): the stern block, waiting to be joined (a 2 m gap to the midbody): its
    shell to the transom, the open forward end showing bulkhead and frames, the skeg, rudder and shaft boss (the
    propeller waits on the quay), the poop deck rail"""
    k.begin()
    st = []
    for (y, b, zt, z0) in ((-8.0, B, DECK, KEEL), (-11.0, B, DECK + 0.1, KEEL), (-14.0, 4.6, DECK + 0.2, KEEL + 0.6), (-16.0, 3.6, DECK + 0.3, KEEL + 2.6),
                           (-17.2, 3.0, DECK + 0.4, KEEL + 4.2)):
        st.append((y, section(b, z0, zt)))
    k.push(0, 0, 90)
    N.loft_x(k, [(y, [(-yy, zz) for (yy, zz) in prof]) for (y, prof) in st], hull_col)
    k.pop()
    # the open forward end: the bulkhead plate, its stiffeners
    k.rb(-B + 0.1, B - 0.1, -8.0, -7.9, KEEL + 0.4, DECK - 0.1, 'primer', ch=0.02)
    for x in (-3.0, -1.5, 0.0, 1.5, 3.0):
        k.rb(x - 0.05, x + 0.05, -7.9, -7.6, KEEL + 0.5, DECK - 0.2, 'primerD', ch=0.01, ink=False)
    for z in (4.0, 6.8):
        k.rb(-B + 0.15, B - 0.15, -7.92, -7.72, z - 0.06, z + 0.06, 'primerD', ch=0.01, ink=False)
    # the skeg, the rudder, the shaft boss
    k.prism([(-14.0, KEEL + 0.6), (-14.4, KEEL + 1.6), (-14.8, KEEL + 2.9), (-15.2, KEEL + 4.2), (-16.0, KEEL + 4.3), (-16.8, KEEL + 4.25), (-17.5, KEEL + 4.2),
             (-17.6, KEEL + 3.0), (-17.6, KEEL + 1.4), (-17.5, KEEL + 0.1), (-16.5, KEEL + 0.2), (-15.2, KEEL + 0.4)], -0.25, 0.25, 'hullR')
    k.lathe([(0.0, 0.0), (0.7, 0.0), (0.62, 1.4), (0.35, 1.8), (0.0, 1.9)], 'hullR', seg=16, x=0.0, y=-15.6, z=KEEL + 2.4, rot=(90, 0, 0))
    k.rb(-0.22, 0.22, -19.6, -18.0, KEEL + 0.4, KEEL + 5.6, 'hullR', ch=0.06)
    k.cylr(0.0, -18.8, KEEL + 5.6, 0.12, 2.6, 'hullG', seg=8)
    k.plate([(-B + 0.1, -8.0), (-2.5, -8.0), (0.0, -8.0), (2.5, -8.0), (B - 0.1, -8.0), (B - 0.12, -10.0), (B - 0.15, -12.0), (B - 0.2, -14.0), (3.4, -16.0),
             (2.8, -17.1), (0.0, -17.15), (-2.8, -17.1), (-3.4, -16.0), (-B + 0.2, -14.0), (-B + 0.15, -12.0), (-B + 0.12, -10.0)], DECK + 0.1, DECK + 0.25, 'deck',
            ink=False)
    X.railing(k, [(-B + 0.15, -8.2), (-B + 0.25, -14.0), (-2.8, -17.0), (2.8, -17.0), (B - 0.25, -14.0), (B - 0.15, -8.2)], 1.0, 'craneW', 'craneW', every=1.6,
              z0=DECK + 0.25, foot=False)
    k.push(0, -17.21, 180)
    k.text('HARBOUR STAR', 0.5, 0.0, 0.0, DECK - 1.7, 'white', face='y-', font='display', maxw=5.0)
    k.pop()
    keel_blocks(k, -15.0, -9.0)
    k.col(-B, B, -14.0, -8.0, 0.0, DECK)
    k.col(-3.6, 3.6, -16.0, -14.0, 0.0, DECK)
    k.col(-0.3, 0.3, -19.6, -16.0, 0.0, KEEL + 5.6)
    k.finish('Landmark_HullStern', ao=ao)


def scaffold(k, ao, name, s):
    """the scaffolding along one side of the ship (s: -1 west, +1 east): standards every 2 m, ledgers, diagonal
    braces, plank decks at 2.6 m and 5.2 m (walkable), toe boards and guard rails, a stair at each end (ground to
    2.6 m at the bow end, 2.6 to 5.2 m at the stern end)"""
    k.begin()
    rnd = random.Random(7 + s)
    xi, xo = s * (B + 0.25), s * (B + 1.85)
    x0, x1 = sorted((xi, xo))
    Y0, Y1 = -15.0, 15.0
    for y in range(int(Y0), int(Y1) + 1, 2):
        for x in (xi + s * 0.05, xo - s * 0.05):
            k.cylr(x, y, 0.0, 0.03, 6.4, 'galv', seg=6, ink=x == xo - s * 0.05)
            k.cylr(x, y, 0.0, 0.08, 0.04, 'steelD', seg=6, ink=False)
        if (y // 2) % 2 == 0 and y < Y1:
            k.tube([(xo - s * 0.05, y, 0.3), (xo - s * 0.05, y + 2, 2.5)], 0.022, 'galv', seg=4, ink=False)
            k.tube([(xo - s * 0.05, y, 2.9), (xo - s * 0.05, y + 2, 5.1)], 0.022, 'galv', seg=4, ink=False)
    # plank decks on both lifts the whole length (the upper over the lower is decking only), the walkable runs: the
    # lower deck from the first flight to the second, the upper deck from the second flight to the bow end
    for (z, ya, yb, wa, wb) in ((2.6, Y0 + 4.0, Y1, Y0 + 4.0, 3.0), (5.2, Y0 + 4.0, Y1, 7.0, Y1)):
        for i in range(4):
            xa = x0 + i * (x1 - x0) / 4 + 0.01
            xb = x0 + (i + 1) * (x1 - x0) / 4 - 0.01
            spans = ((ya, 3.0),) if z < 3 else ((ya, 1.5), (7.0, yb))
            for (pa, pb) in spans:
                k.rb(xa, xb, pa, pb, z - 0.05 - 0.003 * (i % 2), z, 'plank' if i % 2 else 'wood', ch=0.006, seg=1)
        k.wcol(x0, x1, wa, wb, 0.0, z)
        k.rb(*sorted((xo - s * 0.02, xo - s * 0.05)), ya, yb, z, z + 0.15, 'craneY', ch=0.004, seg=1, ink=False)
        for zz in (z + 0.55, z + 1.05):
            k.tube([(xo - s * 0.05, ya, zz), (xo - s * 0.05, yb, zz)], 0.022, 'galv', seg=6, ink=zz > z + 1.0)
    # the stairs: ground to 2.6 at the stern end (rising north), 2.6 to 5.2 amidships (rising north)
    _flight(k, x0, x1, Y0, Y0 + 4.0, 0.0, 2.6, s)
    _flight(k, x0, x1, 3.0, 7.0, 2.6, 5.2, s)
    k.finish(name, ao=ao)


def _flight(k, x0, x1, ys, ye, z0, zt, s):
    """a scaffold stair flight from ys (at z0) to ye (at zt), walkable steps, stringers, a hand rail"""
    n = 8
    run = (ye - ys) / n
    rise = (zt - z0) / n
    for i in range(n):
        ya, yb = sorted((ys + i * run, ys + (i + 1) * run))
        z = z0 + (i + 1) * rise
        k.rb(x0 + 0.08, x1 - 0.08, ya, yb, z - 0.05, z, 'galv', ch=0.008)
        k.wcol(x0, x1, ya, yb, 0.0, z)
    for x in (x0 + 0.04, x1 - 0.04):
        k.tube([(x, ys, z0), (x, ye, zt)], 0.035, 'steelD', seg=6)
        k.tube([(x, ys + run * 0.5, z0 + 1.0), (x, ye, zt + 1.0)], 0.022, 'craneY', seg=6)


def ship(k, ao):
    bow(k, ao)
    midbody(k, ao)
    stern(k, ao)
    scaffold(k, ao, 'Landmark_ScaffoldE', 1)
    scaffold(k, ao, 'Landmark_ScaffoldW', -1)


# ================================================================ the portal crane (landmark, zone 1)
def crane(k, ao):
    """Landmark_Crane [10, 10]: the portal on its rail bogies (four box legs braced, the portal ring), the slewing
    deck with the machinery house, the A-frame, the cab; Landmark_CraneJib: the luffing jib, its tie, the
    counterweight boom and the hook block over the water"""
    k.begin()
    for x in (-4.5, 4.5):
        k.rb(x - 0.12, x + 0.12, -5.0, 5.0, -0.02, 0.012, 'concD', ch=0.006, seg=1, ink=False)
        k.push(x, 0, 90)
        k.prism([(-0.06, 0.012), (0.06, 0.012), (0.035, 0.08), (-0.035, 0.08)], -5.0, 5.0, 'steel')
        k.pop()
    for (x, y) in ((-4.5, -4.0), (4.5, -4.0), (-4.5, 4.0), (4.5, 4.0)):
        k.rb(x - 0.5, x + 0.5, y - 0.9, y + 0.9, 0.08, 0.9, 'craneK', ch=0.05)
        for dy in (-0.5, 0.5):
            k.cylr(x - 0.45, y + dy, 0.3, 0.22, 0.9, 'iron', seg=10, rot=(0, 90, 0))
        k.push(x, y, 0)
        k.prism([(-0.6, 0.9), (0.6, 0.9), (0.32, 7.0), (-0.32, 7.0)], -0.4, 0.4, 'craneY')
        k.pop()
    for y in (-4.0, 4.0):
        X.truss(k, (-4.5, y, 2.0), (4.5, y, 2.0), 1.6, 'craneY', 'craneY', n=6, r=0.06, rw=0.04)
    for x in (-4.5, 4.5):
        k.tube([(x, -4.0, 1.2), (x, 4.0, 5.6)], 0.07, 'craneY', seg=6)
    k.rb(-4.6, 4.6, -4.6, 4.6, 7.0, 7.8, 'craneY', ch=0.08)
    k.lathe([(0.0, 0.0), (3.0, 0.0), (3.0, 0.5), (2.8, 0.6), (0.0, 0.6)], 'craneK', seg=24, z=7.8)
    k.rb(-3.4, 2.2, -2.4, 2.4, 8.4, 12.2, 'craneW', ch=0.08)
    k.prism([(-2.6, 12.2), (2.6, 12.2), (0.0, 13.2)], -3.5, 2.3, 'craneR')
    for face in (-1, 1):
        for x in (-2.6, -0.8):
            X.window_proud(k, x, x + 1.2, 10.2, 11.4, face * 2.4, 'craneK', 'glassD', 'galv', face=face)
        k.text('HARBOUR YARD', 0.55, -0.6, face * 2.42, 8.8, 'craneR', face='y-' if face < 0 else 'y+', font='display', maxw=5.0)
    for x in (-3.0, -1.0, 1.0):
        k.rb(x - 0.3, x + 0.3, -2.42, -2.38, 9.55, 9.95, 'galv', ch=0.004, seg=1, ink=False)
    # the A-frame and the cab
    for y in (-1.6, 1.6):
        k.tube([(-2.8, y, 12.2), (0.4, y * 0.4, 20.0), (2.0, y, 12.2)], 0.22, 'craneY', seg=8)
    k.rb(2.2, 4.4, -1.0, 1.0, 9.0, 11.6, 'craneW', ch=0.06)
    X.window_proud(k, 2.4, 4.2, 10.0, 11.3, -1.0, 'craneK', 'glassD', mull=1)
    k.rb(4.4 - EMB, 4.45, -0.85, 0.85, 9.8, 11.4, 'glassD', ch=0.006, seg=1, ink=False)
    X.railing(k, [(-4.5, -4.5), (4.5, -4.5), (4.5, 4.5), (-4.5, 4.5), (-4.5, -4.5)], 1.0, 'craneY', 'craneY', every=1.8, z0=7.8, foot=False)
    for (x, y) in ((-4.5, -4.0), (4.5, -4.0), (-4.5, 4.0), (4.5, 4.0)):
        k.col(x - 0.5, x + 0.5, y - 0.9, y + 0.9, 0.0, 7.0)
    k.finish('Landmark_Crane', ao=ao)
    k.begin()
    jx, jz = 3.0, 12.6
    a = math.radians(48)
    L = 26.0
    tip = (jx + math.cos(a) * L, 0.0, jz + math.sin(a) * L)
    for y in (-0.7, 0.7):
        k.tube([(jx, y, jz), (tip[0], y * 0.3, tip[2])], 0.16, 'craneY', seg=6)
    n = 12
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        p0 = (jx + math.cos(a) * L * t0, 0.7 * (1 - 0.7 * t0) * (1 if i % 2 else -1), jz + math.sin(a) * L * t0)
        p1 = (jx + math.cos(a) * L * t1, 0.7 * (1 - 0.7 * t1) * (-1 if i % 2 else 1), jz + math.sin(a) * L * t1)
        k.tube([p0, p1], 0.05, 'craneY', seg=4, ink=False)
    k.tube([(0.4, 0.0, 20.0), tip], 0.05, 'cable', seg=4, ink=False)
    k.rb(tip[0] - 0.5, tip[0] + 0.6, -0.5, 0.5, tip[2] - 0.6, tip[2] + 0.3, 'craneY', ch=0.05)
    k.tube([(tip[0] + 0.2, 0.0, tip[2] - 0.6), (tip[0] + 0.2, 0.0, 9.5)], 0.03, 'cable', seg=4, ink=False)
    k.rb(tip[0] - 0.3, tip[0] + 0.7, -0.35, 0.35, 8.6, 9.5, 'craneR', ch=0.06)
    k.lathe([(0.0, 0.0), (0.1, 0.05), (0.14, 0.3), (0.1, 0.6), (0.04, 0.62)], 'iron', seg=8, x=tip[0] + 0.2, y=0.0, z=7.95, rot=(180, 0, 0))
    # the counterweight boom behind
    k.tube([(-3.4, 0.0, 12.0), (-7.0, 0.0, 13.5)], 0.18, 'craneY', seg=8)
    k.rb(-8.4, -6.2, -1.1, 1.1, 11.8, 14.2, 'concD', ch=0.08)
    X.hazard(k, -8.3, -6.3, 12.2, 12.6, -1.1, 'paintY', 'paintK')
    k.finish('Landmark_CraneJib', ao=ao)


# ================================================================ props
def block(k, ao, name, kind):
    """Blocks_A / _B [6, 4]: a prefabricated hull block on timber cribbing: A a double-bottom block (inner and outer
    plating, floors and girders showing at its open ends, lifting lugs), B a curved side shell block (plating rolled
    to the bilge, frames inside); red-oxide primer, chalked weld marks"""
    k.begin()
    rnd = random.Random(31 + kind)
    for x in (-2.0, 0.0, 2.0):
        for j in range(2):
            k.rb(x - 0.2 + 0.0 * j, x + 0.2, -1.5 + j * 0.0, 1.5, 0.004 + j * 0.25, 0.25 + j * 0.25 - 0.004, 'woodD' if j else 'wood', ch=0.02)
    z0 = 0.5
    if kind == 0:
        k.rb(-2.8, 2.8, -1.7, 1.7, z0, z0 + 0.06, 'primerD', ch=0.01)
        k.rb(-2.8, 2.8, -1.7, 1.7, z0 + 1.4, z0 + 1.46, 'primer', ch=0.01)
        for y in (-1.7, 0.0, 1.7):
            k.rb(-2.8, 2.8, y - 0.03, y + 0.03, z0 + 0.065, z0 + 1.395, 'primer', ch=0.006)
        for x in (-2.8, -1.4, 0.0, 1.4, 2.8):
            k.rb(x - 0.03, x + 0.03, -1.7, 1.7, z0 + 0.06, z0 + 1.4, 'primerD', ch=0.006)
            for y in (-0.9, 0.9):
                k.cylr(x, y, z0 + 0.7, 0.16, 0.08, 'primerD', seg=10, rot=(0, 90, 0), ink=False) if abs(x) == 2.8 else None
        for (x, y) in ((-2.2, -1.2), (2.2, 1.2), (-2.2, 1.2), (2.2, -1.2)):
            k.prism([(y - 0.1, z0 + 1.44), (y + 0.1, z0 + 1.44), (y + 0.06, z0 + 1.7), (y - 0.06, z0 + 1.7)], x - 0.015, x + 0.015, 'primerD')
        hgt = z0 + 1.7
    else:
        st = []
        prof = [(-1.7, z0), (1.7, z0), (1.7, z0 + 0.2), (1.2, z0 + 1.4), (0.2, z0 + 2.3), (-1.7, z0 + 2.6), (-1.7, z0 + 2.4), (0.1, z0 + 2.1), (1.0, z0 + 1.3),
                (1.5, z0 + 0.2)]
        k.push(0, 0, 0)
        N.loft_x(k, [(-2.8, prof), (2.8, prof)], lambda i, j: 'primer' if j in (2, 3, 4) else 'primerD')
        k.pop()
        for x in (-2.0, -0.7, 0.7, 2.0):
            k.tube([(x, 1.45, z0 + 0.25), (x, 1.0, z0 + 1.3), (x, 0.1, z0 + 2.05), (x, -1.6, z0 + 2.35)], 0.05, 'primerD', seg=5, ink=False)
        hgt = z0 + 2.6
    for i in range(3):
        x = rnd.uniform(-2.4, 2.0)
        k.text(rnd.choice(('FR 42', 'B-17', 'OK')), 0.14, x, -1.745, z0 + 0.5 + i * 0.3, 'white', face='y-', font='cond') if kind == 0 else None
    k.col(-2.9, 2.9, -1.8, 1.8, 0.0, hgt)
    k.finish(name, ao=ao)


def plates(k, ao):
    """Plates_A / _B [3, 2]: stacked steel plates on timber bearers (each plate its own size and offset, a chalked
    number on the edge), banded; B carries profile bars (bulb flats) on top"""
    for name, n, bars in (('Plates_A', 9, False), ('Plates_B', 6, True)):
        k.begin()
        rnd = random.Random(len(name) + n)
        for x in (-1.0, 0.0, 1.0):
            k.rb(x - 0.08, x + 0.08, -0.85, 0.85, 0.0, 0.14, 'wood', ch=0.015)
        z = 0.14
        for i in range(n):
            dx, dy = rnd.uniform(-0.05, 0.05), rnd.uniform(-0.04, 0.04)
            t = rnd.choice((0.025, 0.035, 0.05))
            k.rb(-1.35 + dx, 1.35 + dx + rnd.uniform(-0.1, 0.0), -0.75 + dy, 0.75 + dy, z, z + t, 'hullG' if i % 3 else 'rust', ch=0.004, seg=1, ink=i in (0, n - 1))
            z += t + 0.002
        if bars:
            for j in range(5):
                y = -0.6 + j * 0.3
                k.prism([(y - 0.05, z), (y + 0.05, z), (y + 0.05, z + 0.02), (y + 0.01, z + 0.02), (y + 0.01, z + 0.16), (y + 0.03, z + 0.18), (y - 0.03, z + 0.18),
                         (y - 0.05, z + 0.16)], -1.4, 1.4, 'steel')
            z += 0.18
        for y in (-0.5, 0.5):
            k.rb(-1.45, 1.45, y - 0.02, y + 0.02, z - EMB, z + 0.006, 'steelD', ch=0.002, seg=1, ink=False)
        k.text('S355', 0.07, 0.6, -0.82, 0.17, 'white', face='y-', font='cond', maxw=0.4)
        k.col(-1.4, 1.4, -0.85, 0.85, 0.0, z)
        k.finish(name, ao=ao)


def pipes(k, ao):
    """Pipes [4, 2]: a bundle of pipe lengths on timber dunnage, chocked with wedges, one with a flange, banded"""
    k.begin()
    for x in (-1.4, 0.0, 1.4):
        k.rb(x - 0.1, x + 0.1, -0.9, 0.9, 0.0, 0.14, 'wood', ch=0.015)
    rows = ((0.14, (-0.6, -0.2, 0.2, 0.6)), (0.48, (-0.4, 0.0, 0.4)), (0.82, (-0.2, 0.2)))
    for z, ys in rows:
        for i, y in enumerate(ys):
            k.lathe([(0.17, 0.0), (0.2, 0.01), (0.2, 3.6), (0.17, 3.62), (0.15, 3.62), (0.15, 0.0)], 'galv' if i % 2 else 'steel', seg=10, x=-1.8, y=y,
                    z=z + 0.2, rot=(0, 90, 0), caps=False)
    k.lathe([(0.2, 0.0), (0.3, 0.0), (0.3, 0.06), (0.2, 0.06)], 'steelD', seg=10, x=1.8, y=0.2, z=0.68 + 0.0, rot=(0, 90, 0), caps=False, ink=False)
    for x in (-0.8, 0.8):
        k.tube([(x, -0.85, 0.14), (x, -0.85, 1.25), (x, 0.85, 1.25), (x, 0.85, 0.14)], 0.012, 'steelD', seg=4, ink=False)
    k.col(-1.8, 1.8, -0.85, 0.85, 0.0, 1.25)
    k.finish('Pipes', ao=ao)


def propeller(k, ao):
    """Prop [3, 3]: the ship's bronze propeller waiting on its steel stand (boss, four skewed blades with their
    pitch, the fairing cone), a lifting sling round a blade, a tag"""
    k.begin()
    k.rb(-1.2, 1.2, -0.6, 0.6, 0.0, 0.2, 'paintB', ch=0.03)
    for x in (-0.6, 0.6):
        k.prism([(-0.5, 0.2), (0.5, 0.2), (0.15, 1.1), (-0.15, 1.1)], x - 0.08, x + 0.08, 'paintB')
    C = (0.0, 0.0, 1.45)
    k.lathe([(0.0, 0.0), (0.32, 0.0), (0.36, 0.2), (0.34, 0.75), (0.22, 0.95), (0.0, 1.1)], 'brass', seg=14, x=C[0], y=-0.35, z=C[2], rot=(-90, 0, 0))
    for i in range(4):
        a = i / 4 * 2 * math.pi + 0.3
        pts = []
        for j, (rf, w, sk) in enumerate(((0.3, 0.22, 0.0), (0.6, 0.3, 0.06), (0.9, 0.32, 0.14), (1.15, 0.26, 0.24), (1.3, 0.12, 0.34))):
            for side in (-1, 1):
                ang = a + side * w / max(0.3, rf) * 0.5 + sk
                pts.append((C[0] + math.cos(ang) * rf, -0.1 + side * 0.08 + 0.05 * j, C[2] + math.sin(ang) * rf))
        k.hull(pts, lambda f: 'brass' if f.normal.y < 0 else 'copper' if 'copper' in k.pal.names else 'brass')
    k.tube([(0.0, -0.25, 2.6), (0.2, -0.15, 2.0), (0.6, -0.1, 1.7)], 0.025, 'paintY', seg=6)
    k.rb(-0.08, 0.08, -0.6, -0.56, 1.0, 1.15, 'white', ch=0.003, seg=1, ink=False)
    k.col(-1.2, 1.2, -0.6, 0.6, 0.0, 2.8)
    k.finish('Prop', ao=ao)


def anchor(k, ao):
    """Anchor [3, 3]: a stockless anchor lying on timbers (shank, crown, the two flukes with their tripping palms,
    the shackle) and its chain in a heap, studded links"""
    k.begin()
    rnd = random.Random(41)
    for y in (-0.6, 0.6):
        k.rb(-1.3, 1.3, y - 0.12, y + 0.12, 0.0, 0.12, 'wood', ch=0.015)
    k.rbr(-0.1, 0.0, 0.35, 2.0, 0.24, 0.2, 'iron', rot=(0, 0, 0), ch=0.04)
    k.rb(0.8, 1.2, -0.7, 0.7, 0.14, 0.62, 'iron', ch=0.08)
    for s in (-1, 1):
        k.hull([(1.0, s * 0.6, 0.15), (1.2, s * 0.65, 0.5), (0.4, s * 1.1, 0.2), (0.3, s * 1.2, 0.35), (-0.1, s * 1.15, 0.22), (0.9, s * 0.9, 0.5),
                (0.6, s * 1.05, 0.45), (0.05, s * 1.2, 0.3)], lambda f: 'iron')
    X.ring(k, -1.25, 0.0, 0.35, 0.16, 0.04, 'iron', seg=10, tseg=5, rot=(0, 90, 0), ink=True)
    for i in range(14):
        a = i * 0.9
        r = 0.25 + i * 0.03
        X.ring(k, -1.5 + math.cos(a) * r * 0.5, 0.6 + math.sin(a) * r, 0.06 + 0.035 * (i // 5), 0.08, 0.025, 'iron', seg=8, tseg=4,
               rot=(90 if i % 2 else 0, 0, math.degrees(a)))
    k.col(-1.3, 1.3, -1.25, 1.25, 0.0, 0.7)
    k.finish('Anchor', ao=ao)


def cabin(k, ao):
    """Cabin [6, 3]: the site office: a steel portable cabin on blocks (corrugated sides, two windows with grilles,
    the door with steps and a hand rail, a sign, a light over the door, a cable in)"""
    k.begin()
    for x in (-2.4, 0.0, 2.4):
        k.rb(x - 0.25, x + 0.25, -1.1, 1.1, 0.0, 0.3, 'concD', ch=0.02)
    k.rb(-2.9, 2.9, -1.2, 1.2, 0.3, 2.9, 'craneW', ch=0.04)
    for i in range(12):
        x = -2.75 + i * 0.5
        for y in (-1.2, 1.2):
            k.rb(x - 0.035, x + 0.035, *sorted((y, y + (0.025 if y > 0 else -0.025))), 0.4, 2.8, 'shed', ch=0.006, seg=1, ink=False)
    k.rb(-3.0, 3.0, -1.3, 1.3, 2.9, 3.05, 'shedD', ch=0.02)
    for x in (-2.0, 1.2):
        X.window_proud(k, x - 0.5, x + 0.5, 1.4, 2.3, -1.225, 'steelD', 'glassD', 'galv')
        for j in range(4):
            k.rb(x - 0.38 + j * 0.25, x - 0.36 + j * 0.25, -1.28, -1.26, 1.41, 2.29, 'steelD', ch=0.003, seg=1, ink=False)
    N.frame_bars(k, -0.45, 0.35, 0.35, 2.4, -1.25, 0.05, 0.03, 'steelD')
    k.rb(-0.45, 0.35, -1.27, -1.23, 0.35, 2.4, 'paintB', ch=0.01)
    k.tube([(0.22, -1.27, 1.4), (0.22, -1.33, 1.4), (0.1, -1.33, 1.4)], 0.014, 'galv', seg=5, ink=False)
    k.rb(-0.6, 0.5, -1.8, -1.25, 0.0, 0.15, 'galv', ch=0.01)
    k.rb(-0.6, 0.5, -1.55, -1.25, 0.15, 0.3, 'galv', ch=0.01)
    k.tube([(0.55, -1.8, 0.0), (0.55, -1.8, 1.0), (0.55, -1.3, 1.25)], 0.02, 'craneY', seg=6)
    k.rb(-0.4, 0.3, -1.29, -1.25, 2.5, 2.75, 'craneY', ch=0.004, seg=1, ink=False)
    k.text('SITE OFFICE', 0.12, -0.05, -1.3, 2.56, 'paintK', face='y-', font='display', maxw=0.64)
    N.lamp_fixture(k, -0.05, -1.4, 2.78, 'iron', 'glass', kind='cage', s=0.8)
    k.tube([(2.9, 0.8, 2.4), (3.2, 0.8, 2.2), (3.3, 0.9, 0.03), (3.9, 1.0, 0.03)], 0.025, 'cable', seg=5, ink=False)
    k.col(-2.95, 2.95, -1.25, 1.25, 0.0, 3.05)
    k.finish('Cabin', ao=ao)


def bottles(k, ao):
    """Bottles [2, 1]: a gas bottle cage: a galvanised frame with its mesh door, oxygen and acetylene bottles in
    their colours with caps and valves, a chain across, the warning diamond"""
    k.begin()
    for (x, y) in ((-0.9, -0.4), (0.9, -0.4), (-0.9, 0.4), (0.9, 0.4)):
        k.rb(x - 0.03, x + 0.03, y - 0.03, y + 0.03, 0.0, 1.7, 'galv', ch=0.006)
    k.rb(-0.95, 0.95, -0.45, 0.45, 1.7, 1.76, 'galv', ch=0.01)
    k.rb(-0.92, 0.92, -0.42, 0.42, 0.02, 0.06, 'galv', ch=0.006)
    for i in range(5):
        x = -0.7 + i * 0.35
        c = 'drumB' if i % 2 else 'craneR'
        k.lathe([(0.0, 0.06), (0.12, 0.06), (0.13, 0.1), (0.13, 1.25), (0.1, 1.36), (0.04, 1.4), (0.0, 1.41)], c, seg=10, x=x, y=0.05)
        k.lathe([(0.05, 1.4), (0.07, 1.42), (0.07, 1.55), (0.0, 1.58)], 'galv', seg=8, x=x, y=0.05, ink=False)
    k.tube([(-0.9, -0.42, 1.0), (0.9, -0.42, 1.0)], 0.01, 'iron', seg=4, ink=False)
    k.rb(-0.9, 0.9, -0.44, -0.42, 1.25, 1.65, 'galv', ch=0.002, seg=1, ink=False)
    k.rbr(0.0, -0.455, 0.6, 0.22, 0.008, 0.22, 'paintY', rot=(0, 45, 0), ch=0.002, ink=False)
    k.col(-0.95, 0.95, -0.45, 0.45, 0.0, 1.76)
    k.finish('Bottles', ao=ao)


def welder(k, ao):
    """Welder [2, 1]: a welding set on its trolley (the case with its dials and vents, the handle, the wheels), the
    leads coiled, the wire feeder on top, a face shield hung on the handle"""
    k.begin()
    k.rb(-0.6, 0.4, -0.3, 0.3, 0.2, 0.95, 'paintG', ch=0.03)
    for y in (-0.3, 0.3):
        k.cylr(-0.4, y + (0.05 if y > 0 else -0.05), 0.18, 0.18, 0.06, 'rubber', seg=12, rot=(90 if y < 0 else -90, 0, 0))
    k.cylr(0.3, 0.0, 0.0, 0.08, 0.2, 'iron', seg=8)
    X.gauge(k, -0.35, 0.7, -0.3, 0.07, 'galv', 'paper', 'red')
    X.gauge(k, -0.1, 0.7, -0.3, 0.07, 'galv', 'paper', 'red')
    for i in range(4):
        k.rb(-0.5 + i * 0.12, -0.44 + i * 0.12, -0.31, -0.29, 0.3, 0.5, 'iron', ch=0.003, seg=1, ink=False)
    k.tube([(0.4, -0.25, 0.9), (0.6, -0.25, 1.2), (0.6, 0.25, 1.2), (0.4, 0.25, 0.9)], 0.02, 'galv', seg=6)
    k.rb(-0.5, 0.2, -0.22, 0.22, 0.95, 1.25, 'craneW', ch=0.02)
    X.coil(k, 0.75, 0.2, 0.0, 0.2, 0.025, 'cable', turns=3)
    k.rbr(0.62, 0.0, 1.0, 0.04, 0.24, 0.3, 'craneK', rot=(0, -15, 0), ch=0.02)
    k.col(-0.65, 0.95, -0.35, 0.35, 0.0, 1.25)
    k.finish('Welder', ao=ao)


def reel(k, ao):
    """Reel [2, 2]: a cable reel on its side on a stand: timber flanges with steel rims, the wound cable, the axle"""
    k.begin()
    for x in (-0.55, 0.45):
        k.lathe([(0.0, 0.0), (0.85, 0.0), (0.85, 0.1), (0.0, 0.1)], lambda i: 'crate' if i == 1 else 'crateD', seg=14, x=x, y=0.0, z=0.88, rot=(0, 90, 0))
        X.ring(k, x + 0.05, 0.0, 0.88, 0.85, 0.02, 'steelD', seg=14, tseg=4, rot=(0, 90, 0))
    k.lathe([(0.6, 0.0), (0.64, 0.05), (0.64, 0.95), (0.6, 1.0)], 'cable', seg=14, x=-0.45, y=0.0, z=0.88, rot=(0, 90, 0), rib=(14, 0.03), caps=False)
    k.cylr(-0.78, 0.0, 0.88, 0.06, 1.58, 'steel', seg=8, rot=(0, 90, 0))
    for x in (-0.8, 0.7):
        k.prism([(-0.4, 0.0), (0.4, 0.0), (0.06, 0.9), (-0.06, 0.9)], x - 0.05, x + 0.05, 'paintB')
    k.tube([(0.1, -0.6, 0.6), (0.3, -0.95, 0.04), (0.9, -0.95, 0.03)], 0.03, 'cable', seg=6)
    k.col(-0.85, 0.75, -0.88, 0.88, 0.0, 1.75)
    k.finish('Reel', ao=ao)


def crates(k, ao):
    """Crates_A / _B [2, 2]: banded timber crates of ship's fittings, stencilled, a tarp over one, a pallet"""
    k.begin()
    N.crate(k, -0.9, 0.3, -0.6, 0.6, 0.0, 1.1, 'crate', 'crateD', 'steelD', stencil='VALVES 4"', sc='paintK')
    N.crate(k, -0.7, 0.2, -0.45, 0.45, 1.1, 1.75, 'crateD', 'crate', 'steelD', planks=3, stencil='HULL 214', sc='craneR')
    k.rb(0.35, 0.95, -0.6, 0.6, 0.0, 0.14, 'wood', ch=0.015)
    N.sack(k, 0.65, -0.1, 0.14, 0.26, 0.24, 0.55, 'tarp', 'rope', random.Random(3))
    k.col(-0.9, 0.3, -0.6, 0.6, 0.0, 1.75)
    k.col(0.38, 0.92, -0.38, 0.2, 0.0, 0.7)
    k.finish('Crates_A', ao=ao)
    k.begin()
    N.crate(k, -0.85, 0.85, -0.55, 0.55, 0.0, 0.9, 'crate', 'crateD', 'steelD', planks=3, stencil='PAINT - KEEP DRY', sc='paintK')
    N.crate(k, -0.55, 0.45, -0.42, 0.4, 0.9, 1.5, 'crateD', 'crate', 'steelD', planks=2, slats=False, stencil='FRAGILE', sc='craneR')
    k.col(-0.85, 0.85, -0.55, 0.55, 0.0, 0.9)
    k.col(-0.55, 0.45, -0.42, 0.4, 0.9, 1.5)
    k.finish('Crates_B', ao=ao)


def drums(k, ao):
    """Drums [2, 2]: paint and thinner drums on a spill pallet, a stirrer across one"""
    k.begin()
    k.rb(-0.95, 0.95, -0.95, 0.95, 0.0, 0.26, 'paintY', ch=0.03)
    for i in range(5):
        y = -0.76 + i * 0.38
        k.rb(-0.88, 0.88, y - 0.05, y + 0.05, 0.26, 0.28, 'steelD', ch=0.006, seg=1, ink=False)
    for (x, y, c, t) in ((-0.45, -0.42, 'hullR', 'ANTIFOUL'), (0.45, -0.38, 'drumB', 'THINNERS')):
        N.drum(k, x, y, 0.34, 1.0, c, 'steel', z=0.28, label='white', bung='steelD')
        k.text(t, 0.07, x, y - 0.354, 0.75, 'paintK', face='y-', font='cond', maxw=0.4)
    k.tube([(-0.6, -0.42, 1.3), (-0.2, -0.3, 1.32)], 0.012, 'wood', seg=5, ink=False)
    k.col(-0.95, 0.95, -0.95, 0.95, 0.0, 1.3)
    k.finish('Drums', ao=ao)


def coil(k, ao):
    """Coil: a coil of mooring rope flaked down on a pallet, its eye splice on top"""
    k.begin()
    k.rb(-0.5, 0.5, -0.5, 0.5, 0.0, 0.12, 'wood', ch=0.012)
    X.coil(k, 0.0, 0.0, 0.12, 0.34, 0.05, 'rope', turns=5)
    k.rope((0.2, 0.2, 0.62), (0.35, -0.3, 0.68), -0.06, 0.04, 'rope', n=4, seg=6)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, 0.66)
    k.finish('Coil', ao=ao)


def barrier(k, ao):
    """Barrier [3, 1]: interlocking yellow pedestrian barriers on their feet, a KEEP CLEAR plate"""
    k.begin()
    for i, x0 in enumerate((-1.45, 0.05)):
        x1 = x0 + 1.46
        k.tube([(x0 + 0.05, 0.0, 0.1), (x0 + 0.05, 0.0, 1.05), (x1 - 0.05, 0.0, 1.05), (x1 - 0.05, 0.0, 0.1)], 0.022, 'craneY', seg=6)
        for j in range(8):
            x = x0 + 0.2 + j * 0.15
            k.cylr(x, 0.0, 0.15, 0.009, 0.85, 'craneY', seg=4, ink=False)
        k.tube([(x0 + 0.05, 0.0, 0.15), (x1 - 0.05, 0.0, 0.15)], 0.015, 'craneY', seg=4, ink=False)
        for x in (x0 + 0.05, x1 - 0.05):
            k.rb(x - 0.05, x + 0.05, -0.3, 0.3, 0.0, 0.06, 'craneY', ch=0.01)
    k.rb(-0.35, 0.35, -0.03, -0.015, 0.5, 0.8, 'white', ch=0.003, seg=1, ink=False)
    k.text('KEEP CLEAR', 0.08, 0.0, -0.033, 0.6, 'craneR', face='y-', font='display', maxw=0.6)
    k.col(-1.45, 1.45, -0.1, 0.1, 0.0, 1.05)
    k.finish('Barrier', ao=ao)


def forklift(k, ao):
    """Forklift [2, 3]: a yard forklift: the body and counterweight, the overhead guard, the mast and forks carrying
    a pallet of bags, wheels, the seat and wheel, the beacon (unlit)"""
    k.begin()
    rnd = random.Random(51)
    k.rb(-0.62, 0.62, -0.6, 0.9, 0.3, 1.1, 'craneY', ch=0.06)
    k.rb(-0.6, 0.6, 0.9, 1.4, 0.3, 1.2, 'craneK', ch=0.1)
    for (x, y, r) in ((-0.62, -0.4, 0.32), (0.62, -0.4, 0.32), (-0.62, 1.05, 0.26), (0.62, 1.05, 0.26)):
        k.cylr(x + (0.08 if x > 0 else -0.08), y, r, r, 0.22, 'rubber', seg=12, rot=(0, 90 if x > 0 else -90, 0))
        k.cylr(x + (0.21 if x > 0 else -0.21), y, r, r * 0.55, 0.02, 'galv', seg=10, rot=(0, 90 if x > 0 else -90, 0), ink=False)
    for (x, y) in ((-0.55, -0.45), (0.55, -0.45), (-0.55, 0.8), (0.55, 0.8)):
        k.tube([(x, y, 1.1), (x * 0.95, y, 2.2)], 0.035, 'craneK', seg=6)
    k.rb(-0.6, 0.6, -0.5, 0.85, 2.2, 2.27, 'craneK', ch=0.02)
    k.rb(-0.25, 0.25, 0.2, 0.6, 1.1, 1.5, 'craneK', ch=0.06)
    k.cylr(0.0, -0.2, 1.1, 0.02, 0.35, 'craneK', seg=6, rot=(-30, 0, 0))
    X.ring(k, 0.0, -0.3, 1.45, 0.14, 0.015, 'craneK', seg=12, tseg=4, rot=(-30, 0, 0))
    for x in (-0.4, 0.4):
        k.rb(x - 0.05, x + 0.05, -0.8, -0.7, 0.1, 2.6, 'steelD', ch=0.01)
    k.rb(-0.44, 0.44, -0.85, -0.75, 0.45, 0.6, 'steelD', ch=0.01)
    for x in (-0.3, 0.3):
        k.rb(x - 0.06, x + 0.06, -1.95, -0.8, 0.12, 0.17, 'steelD', ch=0.01)
    k.rb(-0.6, 0.6, -1.95, -0.85, 0.17, 0.3, 'wood', ch=0.015)
    for i in range(3):
        N.sack(k, -0.3 + i * 0.3, -1.4, 0.3, 0.16, 0.24, 0.4, 'tarp' if i % 2 else 'rope', 'cable', rnd)
    k.cylr(0.0, 0.2, 2.27, 0.06, 0.1, 'contO', seg=8, ch=0.01)
    k.col(-0.75, 0.75, -0.8, 1.4, 0.0, 2.27)
    k.col(-0.6, 0.6, -1.95, -0.8, 0.0, 0.75)
    k.finish('Forklift', ao=ao)


def platform(k, ao):
    """Platform [10, 3]: the loading platform along the shed fronts: a concrete dock 1.2 m high with a steel edge
    and rubber buffers, steps at the west end, a ramp at the east end (both walkable), bollards, a hand rail"""
    k.begin()
    DZ = 1.2
    k.rb(-3.0, 3.0, -1.5, 1.5, 0.0, DZ, 'conc', ch=0.03)
    k.wcol(-3.0, 3.0, -1.5, 1.5, 0.0, DZ)
    k.rb(-2.98, 2.98, -1.56, -1.44, DZ - 0.12, DZ + 0.02, 'paintY', ch=0.01)
    for x in (-2.2, -0.7, 0.8, 2.3):
        k.rb(x - 0.18, x + 0.18, -1.66, -1.5, 0.35, 0.85, 'rubber', ch=0.03)
    n = 4
    for i in range(n):
        x0 = -5.0 + i * 0.5
        z = (i + 1) * DZ / n
        k.rb(x0, x0 + 0.5, -1.5, 1.5, 0.0, z, 'concD', ch=0.02)
        k.rb(x0 - 0.01, x0 + 0.03, -1.45, 1.45, z - 0.02, z + 0.004, 'paintY', ch=0.003, seg=1, ink=False)
        k.wcol(x0, x0 + 0.5, -1.5, 1.5, 0.0, z)
    for i in range(6):
        x0 = 3.0 + i * 0.33
        z = DZ - (i + 1) * DZ / 7
        k.rb(x0, x0 + 0.33, -1.5, 1.5, 0.0, z + 0.004 * (i % 2), 'concL', ch=0.01, seg=1)
        k.wcol(x0, x0 + 0.33, -1.5, 1.5, 0.0, z)
    X.railing(k, [(-2.9, 1.4), (2.9, 1.4)], 1.0, 'craneY', 'craneY', every=1.45, z0=DZ)
    k.finish('Platform', ao=ao)


def bitts(k, ao):
    """Bitts: mooring bitts welded to the dock deck: twin posts on a base plate, a heaving line coiled on them"""
    k.begin()
    k.rb(-0.45, 0.45, -0.25, 0.25, 0.0, 0.06, 'iron', ch=0.012)
    for x in (-0.25, 0.25):
        k.lathe([(0.0, 0.0), (0.13, 0.0), (0.11, 0.06), (0.1, 0.5), (0.14, 0.55), (0.14, 0.6), (0.0, 0.62)], 'iron', seg=12, x=x, y=0.0, z=0.06)
    X.coil(k, 0.25, 0.0, 0.62, 0.12, 0.018, 'rope', turns=2)
    k.col(-0.45, 0.45, -0.25, 0.25, 0.0, 0.7)
    k.finish('Bitts', ao=ao)


def tower(k, ao):
    """Scaffold [2, 2]: a free-standing scaffold tower on castors with a plank deck, a ladder frame and guard rails"""
    k.begin()
    for (x, y) in ((-0.8, -0.8), (0.8, -0.8), (-0.8, 0.8), (0.8, 0.8)):
        k.cylr(x, y, 0.14, 0.03, 3.4, 'galv', seg=6)
        k.cylr(x, y - 0.03, 0.07, 0.07, 0.06, 'rubber', seg=8, rot=(-90, 0, 0))
    for z in (0.5, 1.4, 2.3):
        for (a, b) in (((-0.8, -0.8), (0.8, -0.8)), ((0.8, 0.8), (-0.8, 0.8))):
            k.tube([(a[0], a[1], z), (b[0], b[1], z)], 0.02, 'galv', seg=5, ink=False)
    for i in range(7):
        k.tube([(-0.8, -0.8 + 0.1, 0.3 + i * 0.3), (-0.8, 0.7, 0.3 + i * 0.3)], 0.014, 'galv', seg=4, ink=False)
    k.rb(-0.8, 0.8, -0.8, 0.8, 2.36, 2.42, 'plank', ch=0.006)
    for z in (2.9, 3.4):
        k.tube([(-0.8, -0.8, z), (0.8, -0.8, z), (0.8, 0.8, z), (-0.8, 0.8, z), (-0.8, -0.8, z)], 0.02, 'craneY', seg=5, ink=z > 3)
    k.col(-0.85, 0.85, -0.85, 0.85, 0.0, 3.4)
    k.finish('Scaffold', ao=ao)


def rails(k, ao):
    """Rails (runs along X): a 1 m length of crane rail set flush in the concrete, its clips and a drain slot"""
    k.begin()
    for y in (-0.3, 0.3):
        k.rb(-0.5, 0.5, y - 0.12, y + 0.12, -0.02, 0.012, 'concD', ch=0.006, seg=1, ink=False)
        k.push(0, y, 0)
        k.prism([(-0.06, 0.012), (0.06, 0.012), (0.02, 0.03), (0.02, 0.05), (0.035, 0.06), (0.035, 0.08), (-0.035, 0.08), (-0.035, 0.06), (-0.02, 0.05),
                 (-0.02, 0.03)], -0.5, 0.5, 'steel', rot=None)
        k.pop()
        k.rb(-0.08, 0.08, y - 0.1, y - 0.06, 0.012, 0.04, 'iron', ch=0.004, ink=False)
    k.finish('Rails', ao=ao)


def build(k, ao):
    ship(k, ao)
    crane(k, ao)
    block(k, ao, 'Blocks_A', 0)
    block(k, ao, 'Blocks_B', 1)
    plates(k, ao)
    pipes(k, ao)
    propeller(k, ao)
    anchor(k, ao)
    cabin(k, ao)
    bottles(k, ao)
    welder(k, ao)
    reel(k, ao)
    crates(k, ao)
    drums(k, ao)
    coil(k, ao)
    barrier(k, ao)
    forklift(k, ao)
    platform(k, ao)
    bitts(k, ao)
    tower(k, ao)
    rails(k, ao)
