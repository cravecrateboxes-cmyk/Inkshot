"""kit-bazaarfar: the squares' own ground (walked over, no collision; scattered by the theme in drifts round the
stalls, the carts and the crates, and along the worn ways between the gates): Straw_A / _B (straw and chaff dropped
from the carts and the fodder sacks, wisps lying in a drift, a few tufts), Worn_A / _B (the sand packed hard and
darker where feet and wheels go, two cart ruts through it, grit and a pebble or two)."""
import math
import random

import nm_kit as N


def _wisp(k, rnd, x, y, L, a, c, i):
    ca, sa = math.cos(a), math.sin(a)
    w = rnd.uniform(0.008, 0.014)
    z = 0.006 + 0.0031 * (i % 4)
    k.hullp([(x - ca * L / 2 - sa * w, y - sa * L / 2 + ca * w, z - 0.004), (x - ca * L / 2 + sa * w, y - sa * L / 2 - ca * w, z - 0.004),
             (x + ca * L / 2, y + sa * L / 2, z + rnd.uniform(0.004, 0.02)), (x, y, z + 0.012)], c, ink=False)


def build(k, ao):
    for v, name in enumerate(('Straw_A', 'Straw_B')):
        k.begin()
        rnd = random.Random(8101 + v)
        a0 = rnd.uniform(0, 6.28)
        for i in range(28 if v == 0 else 22):
            r = 1.1 * math.sqrt(rnd.random()) * (1.0 if i % 3 else 0.5)
            t = rnd.uniform(0, 6.28)
            x, y = math.cos(t) * r * 1.2, math.sin(t) * r * 0.7
            _wisp(k, rnd, x, y, rnd.uniform(0.12, 0.32), a0 + rnd.uniform(-0.9, 0.9), ('reed', 'sack', 'palmY', 'reed')[i % 4], i)
        for j in range(2 + v):      # a little heap of chaff
            x, y = rnd.uniform(-0.5, 0.5), rnd.uniform(-0.3, 0.3)
            N.rock(k, rnd, (x, y, -0.01 - 0.0031 * j), rnd.uniform(0.12, 0.2), rnd.uniform(0.09, 0.14), rnd.uniform(0.05, 0.08), ('reed', 'sack', 'sack'), n=7, top=3,
                   ink=False)
        k.finish(name)
    for v, name in enumerate(('Worn_A', 'Worn_B')):
        k.begin()
        rnd = random.Random(8111 + v)
        L, W = (1.9, 1.0) if v == 0 else (1.6, 1.25)
        rim = [(math.cos(a) * L * rnd.uniform(0.82, 1.05), math.sin(a) * W * rnd.uniform(0.8, 1.05)) for a in [i / 14 * 2 * math.pi for i in range(14)]]
        k.polys([[(x, y, 0.008) for (x, y) in rim]], 'adobe' if v else 'stoneSD', (0, 0, 1))
        for s in (-1, 1):      # cart ruts along the way
            y0 = s * 0.42
            k.polys([[(-L * 0.9, y0 - 0.07, 0.013), (L * 0.9, y0 - 0.06, 0.013), (L * 0.9, y0 + 0.06, 0.013), (-L * 0.9, y0 + 0.07, 0.013)]], 'adobeD', (0, 0, 1))
        k.finish(name)
