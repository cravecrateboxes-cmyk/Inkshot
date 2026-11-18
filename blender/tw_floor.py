"""kit-titanworks: what fills the hall between the titans. PartsRack [6, 2] pallet racking 5.2 m tall (orange beams on
blue frames, mesh decks) stocked with crated parts, armour plates, cable reels and drums; Forklift [2, 4] a
counterbalance truck, its mast up and a crate of servos on the forks; CraneLoad [3, 3] the overhead crane's hook
block on four falls from the roof, a titan forearm plate slung under it at 7 - 9 m (nothing on the floor: people walk
under it); Lane [1, 1] painted walkway lines (yellow with a black edge, flat, no collision, laid as runs); CableRun
[1, 1] a floor cable protector carrying the power from the consoles to the jigs (low ramps, walked over)."""
import math
import random

import nm_kit as N


def parts_rack(k, ao):
    k.begin()
    rnd = random.Random(21)
    X, Y = 2.9, 0.75
    levels = (0.32, 1.9, 3.6, 5.2)
    for x in (-X, 0.0, X):
        for y in (-Y, Y):
            k.rb(x - 0.06, x + 0.06, y - 0.05, y + 0.05, 0.0, levels[-1] + 0.15, 'drumB', ch=0.012, seg=1)
        for i in range(2):          # the frame's bracing
            za, zb = 0.6 + i * 2.2, 0.6 + (i + 1) * 2.2
            k.tube([(x, -Y + 0.05, za), (x, Y - 0.05, zb)], 0.024, 'drumB', seg=4, ink=False)
    for z in levels:
        for y in (-Y, Y):
            k.rb(-X, X, y - 0.06 if y < 0 else y - 0.02, y + 0.02 if y < 0 else y + 0.06, z - 0.14, z, 'mechO', ch=0.012, seg=1)
        k.rb(-X + 0.06, X - 0.06, -Y + 0.03, Y - 0.03, z - 0.035, z - 0.01, 'grate', ch=0.004, seg=1, ink=False)
    # stock: crated parts (banded crates), a stack of armour plates, cable reels, drums -- kept cheap: the racks repeat
    def crate(x0, x1, z, h, c='crate'):
        k.rb(x0, x1, -0.55, 0.55, z, z + h, c, ch=0.03, seg=1, ink=False)
        for xb in (x0 + 0.12, x1 - 0.18):
            k.rb(xb, xb + 0.06, -0.56, 0.56, z + 0.004, z + h + 0.004, 'crateD', ch=0.01, seg=1, ink=False)
    for li, z in enumerate(levels[:3]):
        for bay, x0 in enumerate((-X + 0.15, 0.15)):
            kind = (li * 2 + bay + 1) % 4
            if kind == 0:
                crate(x0 + 0.1, x0 + 1.4, z, 1.0)
                crate(x0 + 1.5, x0 + 2.55, z, 0.8, 'cardb')
            elif kind == 1:
                for j in range(3):
                    k.rb(x0 + 0.2 + j * 0.03, x0 + 2.4 - j * 0.04, -0.55, 0.55, z + j * 0.15, z + j * 0.15 + 0.14, 'mechW' if j % 2 else 'mechW2', ch=0.02, seg=1, ink=False)
            elif kind == 2:
                for j in range(2):
                    xc = x0 + 0.7 + j * 1.2
                    k.cylr(xc, 0.25, z + 0.55, 0.52, 0.5, 'crateD', seg=10, rot=(90, 0, 0), ink=False)
                    k.cylr(xc, 0.256, z + 0.55, 0.36, 0.52, 'cable', seg=8, rot=(90, 0, 0), ink=False)
            else:
                for j in range(3):
                    k.cylr(x0 + 0.45 + j * 0.8, 0.0, z, 0.33, 0.95, 'drumR' if j % 2 else 'drumG', seg=10, ch=0.02, ink=False)
    k.col(-X - 0.1, X + 0.1, -Y - 0.1, Y + 0.1, 0.0, levels[-1] + 0.15)
    k.finish('PartsRack', ao=ao)


def forklift(k, ao):
    k.begin()
    # the counterbalance body: chassis, the rear weight, the overhead guard, the seat and wheel
    k.rb(-0.62, 0.62, -0.9, 1.25, 0.25, 1.05, 'hazY', ch=0.08, seg=2)
    k.rb(-0.6, 0.6, 1.0, 1.55, 0.3, 1.25, 'hazK', ch=0.12, seg=2)
    for x in (-0.55, 0.55):
        for y in (-0.6, 0.95):
            k.tube([(x, y, 1.05), (x, y + (0.15 if y < 0 else -0.05), 2.15)], 0.04, 'hazK', seg=6)
    k.rb(-0.6, 0.6, -0.5, 1.0, 2.12, 2.2, 'hazK', ch=0.02, seg=1)
    for i in range(3):
        k.rb(-0.58, 0.58, -0.3 + i * 0.4, -0.26 + i * 0.4, 2.2, 2.23, 'steelD', ch=0.006, seg=1, ink=False)
    k.rb(-0.32, 0.32, 0.2, 0.75, 1.05, 1.2, 'rubber', ch=0.05, seg=2)
    k.rb(-0.3, 0.3, 0.62, 0.75, 1.2, 1.75, 'rubber', ch=0.05, seg=2)
    k.tube([(0.0, -0.3, 1.05), (0.0, -0.15, 1.5)], 0.03, 'steelD', seg=6, ink=False)
    k.lathe([(0.0, 0.0), (0.18, 0.0), (0.2, 0.03), (0.0, 0.035)], 'rubber', seg=12, x=0.0, y=-0.12, z=1.5, rot=(-35, 0, 0), ink=False)
    for x in (-0.55, 0.55):
        for y, r in ((-0.55, 0.3), (1.05, 0.26)):
            k.cylr(x - 0.12 if x < 0 else x - 0.09, y, r, r, 0.21, 'rubber', seg=10, rot=(0, 90, 0))
            k.cylr(x - 0.127 if x < 0 else x + 0.115, y, r, r * 0.55, 0.02, 'galv', seg=10, rot=(0, 90, 0), ink=False)
    # the mast, the carriage raised 1.3 m, the forks and a crate of servo parts on them
    for x in (-0.42, 0.42):
        k.rb(x - 0.07, x + 0.07, -1.05, -0.92, 0.1, 2.6, 'steelD', ch=0.012, seg=1)
    k.rb(-0.5, 0.5, -1.15, -1.05, 1.27, 1.85, 'hazK', ch=0.012, seg=1)
    for x in (-0.3, 0.3):
        k.rb(x - 0.06, x + 0.06, -2.3, -1.12, 1.3, 1.36, 'steelD', ch=0.008, seg=1)
    k.rb(-0.55, 0.55, -2.25, -1.2, 1.37, 2.15, 'crate', ch=0.03, seg=1)
    for xb in (-0.42, 0.36):
        k.rb(xb, xb + 0.06, -2.26, -1.19, 1.374, 2.154, 'crateD', ch=0.01, seg=1, ink=False)
    k.col(-0.65, 0.65, -0.95, 1.6, 0.0, 2.25)
    k.col(-0.55, 0.55, -2.3, -0.9, 0.0, 2.6)
    k.finish('Forklift', ao=ao)


def crane_load(k, ao):
    """the hook block hangs on four falls from the crane bridge under the 26 m roof; a forearm armour plate is slung
    under it in two chains, 7 - 9 m up"""
    k.begin()
    top = 20.6
    for x in (-0.25, 0.25):
        for y in (-0.12, 0.12):
            k.tube([(x, y, top), (x * 0.6, y * 0.6, 11.4)], 0.025, 'steelD', seg=4, ink=False)
    k.rb(-0.75, 0.75, -0.6, 0.6, top - 0.4, top + 0.2, 'hazY', ch=0.06, seg=1)
    k.rb(-0.35, 0.35, -0.28, 0.28, 10.6, 11.5, 'hazY', ch=0.06, seg=2)
    k.cylr(0.0, 0.0, 10.45, 0.12, 0.2, 'steel', seg=8)
    k.tube([(0.0, 0.0, 10.45), (0.0, 0.25, 10.1), (0.0, 0.1, 9.85), (0.0, -0.18, 9.95)], 0.07, 'steelD', seg=8)
    for s in (-1, 1):
        k.tube([(0.0, 0.0, 9.9), (s * 1.0, 0.0, 8.95)], 0.035, 'steel', seg=5, ink=False)
    # the plate: a curved forearm shell (armour from tw_titan) slung on its lifting lugs
    k.push(0.0, 0.0, 0, z=7.0)
    stations = []
    for i in range(6):
        x = -1.25 + 2.5 * i / 5
        w = 0.95 - 0.15 * abs(x) / 1.25
        stations.append((x, [(-w, 0.0), (-w * 0.9, 0.9), (-w * 0.45, 1.65), (0.0, 1.85), (w * 0.45, 1.65), (w * 0.9, 0.9), (w, 0.0)]))
    N.loft_x(k, stations, lambda i, j: 'mechO' if j in (2, 3) and i in (2, 3) else 'mechW', caps=True)
    for s in (-1, 1):
        k.rb(s * 1.0 - 0.1, s * 1.0 + 0.1, -0.08, 0.08, 1.83, 2.02, 'steelD', ch=0.02, seg=1)
    k.pop()
    k.col(-1.3, 1.3, -1.0, 1.0, 7.0, 9.0)
    k.finish('CraneLoad', ao=ao)


def lane(k):
    """a walkway line: 1 m of yellow paint with a black hazard edge (flat, laid as runs along the aisles)"""
    k.begin()
    k.rb(-0.5, 0.5, -0.09, 0.09, 0.0, 0.006, 'hazY', ch=0.002, seg=1, ink=False)
    for i in range(3):
        x = -0.45 + i * 0.33
        k.poly([(x, -0.13, 0.009), (x + 0.16, -0.13, 0.009), (x + 0.24, -0.095, 0.009), (x + 0.08, -0.095, 0.009)], 'hazK', (0, 0, 1))
    k.finish('Lane')


def cable_run(k):
    """a cable protector: a low yellow-lidded ramp carrying the power across the floor (walked over, no collision)"""
    k.begin()
    N.loft_x(k, [(x, [(-0.3, 0.0), (-0.12, 0.07), (0.12, 0.07), (0.3, 0.0)]) for x in (-0.5, 0.5)], lambda i, j: 'hazY' if j == 1 else 'rubber', caps=False)
    k.rb(-0.5, 0.5, -0.025, 0.025, 0.0705, 0.074, 'hazK', ch=0.001, seg=1, ink=False)
    k.finish('CableRun')


def build(k, ao):
    parts_rack(k, ao)
    forklift(k, ao)
    crane_load(k, ao)
    lane(k)
    cable_run(k)
