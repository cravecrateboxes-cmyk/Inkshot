"""kit-bayou backdrop (placed by the theme's backdrop.build): the open swamp water round the camp (welded olive water
tiles), stands of bald cypress fading into the fog (buttressed trunks, flat crowns and hanging moss, lean), a
far-off stilt shack and a sunken skiff (see bu_base.py)."""
import math

import nk_lib as N
from bu_base import kit, SINK
from bu_struct import cypress_trunk, canopy, reeds

TAU = N.TAU


def water(k, seed, S=60.0, n=6):
    rnd = N.seeded(seed)
    N.grid_paint(k, -S / 2, S / 2, -S / 2, S / 2, 0.0, n, n, lambda i, j, u, w: ['murk', 'murkD', 'murk', 'murkL'][int(rnd.random() * 4)])


def stand(k, seed, n=4, lite=False):
    """a stand of cypresses in open water (their feet in it) with reeds round them (lite: the stands further out in
    the mist -- fewer limbs, no outline on the crowns)"""
    rnd = N.seeded(seed)
    for i in range(n):
        a = i / n * TAU + rnd.uniform(-0.4, 0.4)
        d = rnd.uniform(1.5, 4.5)
        x, y = math.cos(a) * d, math.sin(a) * d
        h = rnd.uniform(9.0, 14.0)
        lean = (rnd.uniform(-1.2, 1.2), rnd.uniform(-1.2, 1.2))
        top, mid = cypress_trunk(k, rnd, x, y, h, rnd.uniform(0.25, 0.4), knees=0 if lite else 2, lean=lean, ink=not lite)
        canopy(k, rnd, top[0], top[1], top[2], rnd.uniform(1.6, 2.4), n=2 if lite else 3, lobes=2, ink=not lite, tiers=1 if lite else 2)
    reeds(k, rnd, -4.0, 4.0, -4.0, 4.0, n=4 if lite else 8)


def far_shack(k):
    """a far stilt shack: piles, a box with a tin roof, a porch, its reflection-dark underside"""
    for x in (-2.0, 0.0, 2.0):
        for y in (-1.5, 1.5):
            k.cylz(x, y, -0.5, 1.4, 0.12, 'pile', seg=5)
    k.bb(-2.4, 2.4, -1.8, 1.8, 1.4, 1.55, 'woodS')
    k.bb(-2.2, 1.0, -1.4, 1.6, 1.55, 3.7, 'paintAD')
    k.hull([(x, y, 3.6) for x in (-2.5, 1.3) for y in (-1.8, 2.0)] + [(x, 0.1, 4.8) for x in (-2.5, 1.3)], lambda f: 'tin' if f.normal.y < 0 else 'tinD')
    k.bb(-1.6, -0.8, -1.43, -1.39, 2.2, 2.9, 'glass', ink=False)
    k.cylz(0.6, 0.8, 3.8, 5.2, 0.08, 'iron', seg=6)


def build_back(pal, ao):
    for v in range(2):
        k = kit(pal).begin(); k.edge_x = (-99, 99); k.edge_y = (-99, 99); water(k, 900 + v); k.finish('Back_Water_' + 'AB'[v], ao=False)
    for v in range(3):
        k = kit(pal).begin(); stand(k, 910 + v * 7, n=3 + (v % 2)); k.finish('Backdrop_Stand_' + 'ABC'[v], ao=False)
    k = kit(pal).begin(); stand(k, 950, n=3, lite=True); k.finish('Backdrop_Stand_L', ao=False)
    k = kit(pal).begin(); far_shack(k); k.finish('Back_Shack', ao=False)
