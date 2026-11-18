"""kit-lighthouse, the headland's ground cover (walked through / over, no collision; the theme lays it in drifts along
the walls, the rocks and the slopes and merges it per zone): heather in cushions and in long drifts at the foot of the
walls, tussock grass, grass bent flat by the wind off the sea, the granite showing through the turf, gravel where the
path is worn to the stone.

  Heather_A / _B (a cushion of heather in flower, _B going over to brown), Heather_C (a 3 m drift of it along a wall's
  foot, the piece's X along the wall), Tussock_A / _B (a tussock of rough grass, its blades arching out, seed heads),
  Bent_A / _B (a patch of grass combed flat toward +X by the wind), Slab_A / _B (bare granite breaking the turf, lichen
  on it, grass at its edges), Gravel_A / _B (the path worn through to gravel and grit, the turf broken at its edges).

Built on nm_kit.py by fam_kit_lighthouse.py."""
import math
import random

import nm_kit as N
import upgrade_shapes_e as UE

GRASS = ('turfL', 'turf', 'lichenG', 'path', 'turfL', 'turf2')
DRY = ('path', 'lichenG', 'turfL', 'bracken')


def blade(k, rnd, x, y, h, lean, ang, c, w=0.022, z0=-0.03):
    """one grass blade: a thin bent wedge from its root to the tip, leaning `lean` m toward angle `ang`"""
    ca, sa = math.cos(ang), math.sin(ang)
    px, py = -sa * w, ca * w
    tip = (x + ca * lean, y + sa * lean, h)
    mid = (x + ca * lean * 0.4, y + sa * lean * 0.4, h * 0.66)
    k.hullp([(x + px, y + py, z0), (x - px, y - py, z0), (mid[0] + px * 0.45, mid[1] + py * 0.45, mid[2]), tip], c, ink=False)


def tussock(k, rnd, cx, cy, r, h, n, cols, wind=None):
    """a tussock: blades rooted in a tight crown arching out all round it (or all toward the wind's lee)"""
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        rr = r * math.sqrt(rnd.random())
        x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        ang = a + rnd.uniform(-0.5, 0.5) if wind is None else wind + rnd.uniform(-0.35, 0.35)
        hh = h * rnd.uniform(0.55, 1.05)
        lean = hh * (rnd.uniform(0.35, 0.7) if wind is None else rnd.uniform(0.9, 1.4))
        blade(k, rnd, x, y, hh * (1.0 if wind is None else 0.55), lean, ang, cols[i % len(cols)], z0=-0.03 - 0.0031 * i)


def cushion(k, rnd, cx, cy, rx, ry, h, bloom, brown=False, seed_i=0):
    """a heather cushion: a low rounded mound of wiry foliage in several soft lumps, the bloom mottling its top (mauve
    and purple flecks on dark olive, going over to rust-brown on the old plants), a few flower spikes standing out"""
    n = 4 if rx < 0.5 else 6
    for i in range(n):
        a = i / n * 2 * math.pi + rnd.uniform(-0.4, 0.4)
        d = 0.0 if i == 0 else rnd.uniform(0.45, 0.7)
        x, y = cx + math.cos(a) * rx * d, cy + math.sin(a) * ry * d
        r = (rx + ry) / 2 * (0.6 if i == 0 else rnd.uniform(0.38, 0.5))
        hh = h * (1.0 if i == 0 else rnd.uniform(0.6, 0.85))
        top = ('bracken' if i % 2 else 'earth') if brown else ('heather' if i % 4 else 'turf2')

        def col(f, top=top):
            nz = f.normal.z
            return top if nz > 0.35 else ('earth' if nz < -0.2 else ('earth' if brown else 'turf2'))
        UE.blob(k, rnd, (x, y, hh * 0.18 - 0.0031 * (i + 7 * seed_i)), r, col, n=16, squash=(1.15, 1.0, hh / r * 0.85), jag=0.07, ink=False)
    for i in range(bloom):
        a = rnd.uniform(0, 2 * math.pi)
        q = math.sqrt(rnd.random()) * 0.7
        x, y = cx + math.cos(a) * rx * q, cy + math.sin(a) * ry * q
        z0 = h * (0.95 - 0.5 * q * q)
        hh = rnd.uniform(0.05, 0.09)
        k.tube([(x, y, z0 - 0.05), (x + rnd.uniform(-0.02, 0.02), y + rnd.uniform(-0.02, 0.02), z0 + hh)], 0.014, 'bracken' if brown else 'heatherL', seg=3,
               ink=False, r1=0.003)


def slab(k, rnd, x, y, w, d, h, rot, i):
    pts = []
    for j in range(7):
        a = j / 7 * 2 * math.pi + rot
        r = rnd.uniform(0.8, 1.0)
        for (zz, sc) in ((-0.2 - 0.0031 * i, 1.04), (h * 0.65, 1.0), (h, 0.82)):
            pts.append((x + math.cos(a) * w / 2 * r * sc, y + math.sin(a) * d / 2 * r * sc, zz + rnd.uniform(-0.012, 0.012) * (zz > 0)))
    k.hullp(pts, lambda f: ('lichen' if f.normal.x > 0.3 else 'graniteL') if f.normal.z > 0.75 else ('lichenG' if f.normal.y > 0.6 else 'granite'), ink=False)


def build(k, ao):
    for v, name in enumerate(('Heather_A', 'Heather_B')):
        k.begin()
        rnd = random.Random(6101 + v)
        cushion(k, rnd, 0.0, 0.0, 0.62, 0.5, 0.3, 16 if v == 0 else 5, brown=v == 1)
        cushion(k, rnd, 0.55 if v == 0 else -0.5, 0.42, 0.34, 0.3, 0.22, 6, brown=False, seed_i=1)
        tussock(k, rnd, -0.6, -0.45, 0.12, 0.34, 5, GRASS)
        k.finish(name)
    k.begin()
    rnd = random.Random(6111)
    for i, x in enumerate((-1.15, -0.45, 0.3, 1.05)):
        cushion(k, rnd, x + rnd.uniform(-0.08, 0.08), rnd.uniform(-0.08, 0.08), rnd.uniform(0.38, 0.5), rnd.uniform(0.28, 0.36), rnd.uniform(0.24, 0.34),
                rnd.randint(5, 8), brown=i == 2, seed_i=i)
    for x in (-0.8, 0.7):
        tussock(k, rnd, x, -0.32, 0.1, 0.3, 4, GRASS)
    k.finish('Heather_C')
    for v, name in enumerate(('Tussock_A', 'Tussock_B')):
        k.begin()
        rnd = random.Random(6121 + v)
        tussock(k, rnd, 0.0, 0.0, 0.16, 0.55 if v == 0 else 0.42, 18, GRASS if v == 0 else DRY)
        if v == 0:
            tussock(k, rnd, 0.42, 0.3, 0.1, 0.36, 7, DRY)
        for i in range(3):     # seed heads standing out of it
            x, y = rnd.uniform(-0.15, 0.15), rnd.uniform(-0.15, 0.15)
            hh = rnd.uniform(0.6, 0.78) * (1.0 if v == 0 else 0.8)
            tx, ty = x + rnd.uniform(-0.12, 0.12), y + rnd.uniform(-0.12, 0.12)
            k.tube([(x, y, -0.02), (tx, ty, hh)], 0.006, 'path', seg=3, ink=False)
            k.hullp([(tx - 0.012, ty, hh - 0.1), (tx + 0.012, ty, hh - 0.1), (tx, ty - 0.012, hh - 0.1), (tx + 0.01, ty, hh + 0.03)], 'lichen', ink=False)
        k.finish(name)
    for v, name in enumerate(('Bent_A', 'Bent_B')):
        k.begin()
        rnd = random.Random(6131 + v)
        spots = [(-0.6, -0.2), (0.0, 0.25), (0.55, -0.15), (-0.2, -0.5)] if v == 0 else [(-0.4, 0.1), (0.35, 0.3), (0.2, -0.35)]
        for j, (x, y) in enumerate(spots):
            tussock(k, rnd, x, y, 0.22, 0.42, 9, GRASS if (j + v) % 2 else DRY, wind=0.0)
        k.finish(name)
    for v, name in enumerate(('Slab_A', 'Slab_B')):
        k.begin()
        rnd = random.Random(6141 + v)
        slabs = [(-0.3, 0.0, 1.5, 0.9, 0.14), (0.75, 0.4, 0.7, 0.55, 0.1), (0.4, -0.55, 0.5, 0.4, 0.07)] if v == 0 else \
                [(0.0, 0.0, 1.1, 1.0, 0.2), (-0.85, 0.4, 0.6, 0.45, 0.09), (0.7, -0.45, 0.45, 0.4, 0.06)]
        for i, (x, y, w, d, h) in enumerate(slabs):
            slab(k, rnd, x, y, w, d, h, rnd.uniform(0, 1.2), i)
        tussock(k, rnd, -0.9, -0.5, 0.12, 0.32, 7, GRASS)
        tussock(k, rnd, 0.9, 0.75, 0.1, 0.28, 6, DRY)
        k.finish(name)
    for v, name in enumerate(('Gravel_A', 'Gravel_B')):
        k.begin()
        rnd = random.Random(6151 + v)
        rim = []
        for j in range(14):
            a = j / 14 * 2 * math.pi
            rim.append((math.cos(a) * 1.0 * rnd.uniform(0.75, 1.05), math.sin(a) * (0.55 if v == 0 else 0.7) * rnd.uniform(0.7, 1.05)))
        k.polys([[(x, y, 0.014) for (x, y) in rim]], 'path', (0, 0, 1))
        placed = []
        for i in range(60):
            if len(placed) >= 10:
                break
            a, r = rnd.uniform(0, 2 * math.pi), 0.9 * math.sqrt(rnd.random())
            s_ = rnd.uniform(0.022, 0.05)
            x, y = math.cos(a) * r, math.sin(a) * r * (0.5 if v == 0 else 0.62)
            if any(math.hypot(x - px, y - py) < (s_ + ps) * 1.2 for (px, py, ps) in placed):
                continue
            placed.append((x, y, s_))
            N.rock(k, rnd, (x, y, -0.006 - 0.0011 * len(placed)), s_, s_ * 0.8, s_ * 0.8, ('graniteL', 'granite', 'graniteD') if len(placed) % 3 else ('path', 'graniteL', 'granite'),
                   n=5, top=2, ink=False)
        for j in range(2):
            a = rnd.uniform(0, 2 * math.pi)
            tussock(k, rnd, math.cos(a) * 1.0, math.sin(a) * 0.6, 0.06, 0.18, 4, GRASS)
        k.finish(name)
