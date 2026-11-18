"""kit-secondcity backdrop (placed by the theme's backdrop.build): the house blocks behind the zones' house fronts
(their mansard roofs with dormers and chimney stacks, gable and side walls with windows, so the fronts never read
as stage flats and the lanes between the zones are walled), the cathedral with its green spire, and taller blocks
further out in the haze (see kr_base.py)."""
import math

import nk_lib as N
from kr_base import kit, F2, CORN, ROOF

TAU = N.TAU


def block(k, L=10.0, D=12.0, seed=0, lite=False):
    """a house block L long (along X) and D deep (local -Y is the street side): the walls to the cornice, windows
    in rows on the gable ends, the mansard on all four sides with dormers, chimney stacks on the party walls
    (lite: the second row out, seen over the first: no dormers, fewer windows)"""
    rnd = N.seeded(seed)
    k.bx(-L / 2, L / 2, -D / 2, D / 2, 0.0, F2, 'wallA')
    nw = 2 if lite else 3
    for s in (-1, 1):
        x = s * (L / 2 + 0.003)
        for z0 in (5.0, 8.4):
            for i in range(nw):
                y = -D / 2 + 1.6 + i * (D - 3.2) / (nw - 1)
                with k.at(x, y, 0, -90 * s):
                    k.pane(-0.3, 0.3, z0, z0 + 1.8, -0.002, -1)
    k.bb(-L / 2, L / 2, -D / 2 - 0.15, D / 2 + 0.15, F2, CORN, 'trimA')
    k.hull([(x, y, CORN) for x in (-L / 2, L / 2) for y in (-D / 2, D / 2)] + [(x * 0.82, y, ROOF) for x in (-L / 2, L / 2) for y in (-D / 2 + 1.4, D / 2 - 1.4)], 'slate')
    k.bb(-L / 2 * 0.82, L / 2 * 0.82, -D / 2 + 1.35, D / 2 - 1.35, ROOF, ROOF + 0.18, 'copper')
    for s in (-1, 1):
        for i in range(0 if lite else 2):
            x = -L / 2 + 3.0 + i * (L - 6.0)
            y = s * (D / 2 - 0.7)
            with k.at(x, y, 0, 0 if s < 0 else 180):
                k.bb(-0.35, 0.35, -0.15, 0.6, CORN + 0.5, CORN + 1.5, 'wallA')
                k.prism([(-0.22, CORN + 1.45), (0.65, CORN + 1.45), (0.65, CORN + 1.75), (0.2, CORN + 1.95), (-0.22, CORN + 1.75)], -0.42, 0.42, 'copper')
                k.pane(-0.22, 0.22, CORN + 0.62, CORN + 1.38, -0.153, -1)
    for x in (-L / 2 + 0.4, L / 2 - 0.4):
        y = rnd.uniform(-2.0, 2.0)
        k.bb(x - 0.35, x + 0.35, y - 0.8, y + 0.8, ROOF - 0.8, ROOF + 1.4, 'chimney')
        for j in range(2):
            k.cylz(x, y - 0.25 + j * 0.5, ROOF + 1.4, ROOF + 1.75, 0.09, 'chimney', seg=6)


def cathedral(k):
    """the cathedral rising over the roofs: the nave roof, the west tower with its belfry openings and clock, the
    green copper spire with its lucarnes, the gilt cross"""
    k.bb(-5.0, 5.0, -14.0, 14.0, 0.0, 18.0, 'stoneS')
    k.hull([(x, y, 18.0) for x in (-5.2, 5.2) for y in (-14.0, 14.0)] + [(0.0, y, 25.0) for y in (-14.0, 14.0)], 'copperD')
    k.bb(-4.5, 4.5, -19.0, -10.0, 0.0, 38.0, 'stoneS')
    for z in (12.0, 24.0, 36.0):
        k.bb(-4.7, 4.7, -19.2, -9.8, z, z + 0.6, 'stoneD')
    for s in range(4):
        with k.at(0, -14.5, 0, s * 90):
            for x in (-2.0, 0.0, 2.0):
                N.reveal(k, x - 0.6, x + 0.6, 30.0, 34.5, -4.5, 0.5, 'iron')
            N.ring_shape(k, 0.0, 26.5, 1.3, 1.6, 'gold', -4.51, n=16, ink='iron')
            k.quad([(-1.3, -4.512, 25.2), (1.3, -4.512, 25.2), (1.3, -4.512, 27.8), (-1.3, -4.512, 27.8)], 'clockW', (0, -1, 0))
    k.hull([(x, y, 38.0) for x in (-4.6, 4.6) for y in (-19.1, -9.9)] + [(0.0, -14.5, 62.0)], 'copper')
    for s in range(4):
        a = s * math.pi / 2
        x, y = math.sin(a) * 3.0, -14.5 - math.cos(a) * 3.0
        k.hull([(x + math.cos(a) * dx - math.sin(a) * 0.0, y, 40.0) for dx in (-0.8, 0.8)] + [(x, y, 43.0), (x * 0.85, -14.5 + (y + 14.5) * 0.85, 40.0)], 'copperD')
    k.tube((0, -14.5, 62.0), (0, -14.5, 65.0), 0.15, 'gold', seg=6)
    k.tube((-0.9, -14.5, 64.0), (0.9, -14.5, 64.0), 0.12, 'gold', seg=6)


def far_block(k, seed):
    """a taller block out in the haze: a plain shaft with rows of window bands and a stepped top"""
    rnd = N.seeded(seed)
    h = rnd.uniform(26, 36)
    k.bb(-9, 9, -7, 7, 0.0, h, 'stoneD')
    for i in range(int(h / 3.4) - 1):
        z = 4.0 + i * 3.4
        k.bx(-8.6, 8.6, -7.02, -6.99, z, z + 1.4, 'glass', ink=False)
        k.bx(-9.02, -8.99, -6.6, 6.6, z, z + 1.4, 'glass', ink=False)
        k.bx(8.99, 9.02, -6.6, 6.6, z, z + 1.4, 'glass', ink=False)
    k.bb(-6, 6, -5, 5, h, h + 3.0, 'stoneS')
    k.bb(-2, 2, -2, 2, h + 3.0, h + 6.0, 'copperD')


def build_back(pal, ao):
    for v in range(2):
        k = kit(pal).begin()
        k.edge_x = (-5.0, 5.0)
        k.edge_y = (-6.0, 6.0)
        block(k, seed=5 + v)
        k.finish('Back_Block_' + 'AB'[v], ao=ao)
    k = kit(pal).begin()
    k.edge_x = (-5.0, 5.0)
    k.edge_y = (-6.0, 6.0)
    block(k, seed=9, lite=True)
    k.finish('Back_Block_C', ao=ao)
    k = kit(pal).begin(); cathedral(k); k.finish('Back_Cathedral', ao=False)
    k = kit(pal).begin(); far_block(k, 3); k.finish('Back_Far', ao=False)
