"""kit-mesa camp and dwellings: the exit hatch (an old shaft collar), the weapon stand, desert plants (saguaro, prickly
pear, barrel cactus, ocotillo, junipers, sage), the expedition camp (wall tent, shade fly over the finds tables, crates,
barrels, fuel drums, sacks, pots, generator, windpump with its stock tank, mine rails and an ore cart, the sifting
screen, the survey tripod, the signpost, the fire pit, the finds table) and the ancient dwellings (kiva, horno,
granary, and the cliff dwellings landmark in its alcove: two storeys of coursed stone rooms, a round tower, roof
terraces, a timber walkway and a flight of steps; the overhang of the alcove above)."""
import math
import random

from mathutils import Vector  # noqa: F401

import nm_kit as N
from nm_kit import EMB
import upgrade_shapes_d as UD
import upgrade_shapes_e as UE
from ib_lib import mat_trs
from mes_rock import TOP, band, edge_d, scrub_tuft, zstations, band_i

LEAF = ('leaf3', 'leaf', 'leaf2')
CACT = ('leafC3', 'leafC', 'leafC2')


# ================================================================ hatch and stand
def hatch(k, ao):
    """the exit: an iron hatch in a timber shaft collar, four teal chevrons painted on its plate, a coil of rope"""
    k.begin()
    rnd = random.Random(3)
    for i in range(4):
        a = i * 90
        k.push(0, 0, a)
        e = 1.31 if i % 2 == 0 else 1.19
        k.rb(-e, e, -1.25, -0.95, -0.05 - 0.004 * i, 0.16 + 0.01 * i, 'wood' if i % 2 else 'wood2', ch=0.03)
        for x in (-0.7, 0.7):
            N.bolt(k, x, 0.06, -1.25, 'steelD', s=0.03)
        k.pop()
    k.rb(-0.95, 0.95, -0.95, 0.95, -0.02, 0.07, 'steelD', ch=0.02)
    old = k.m.parent
    k.m.parent = old @ mat_trs((0, 0, 0.07), (-90, 0, 0))
    parts = []
    for i in range(4):
        y = -0.62 + i * 0.32
        parts.append({'pts': [(-0.5, y), (0.0, y + 0.22), (0.5, y), (0.5, y + 0.11), (0.0, y + 0.33), (-0.5, y + 0.11)], 'c': 'teal', 'hi': 'white'})
    N.drawing(k, parts, -0.003, ink='ink', out=0.012)
    k.m.parent = old
    for x in (-0.8, 0.8):
        k.rb(x - 0.06, x + 0.06, 0.6, 0.9, 0.07, 0.13, 'steel', ch=0.01)
    k.lathe([(0.06, 0.07), (0.08, 0.09), (0.06, 0.11)], 'steel', seg=10, x=0.0, y=-0.75)
    for j in range(4):
        k.lathe([(0.18 + 0.04 * j, 0.16 + 0.004 * j), (0.2 + 0.04 * j, 0.19 + 0.004 * j), (0.18 + 0.04 * j, 0.22 + 0.004 * j)], 'rope', seg=12, x=1.55, y=0.9,
                ink=False, caps=False)
    N.lamp_fixture(k, -1.5, 0.9, 0.16, 'steelD', 'glass', kind='lantern')
    k.finish('Hatch', ao=ao)


def stand(k, ao):
    k.begin()
    rnd = random.Random(4)
    N.rock(k, rnd, (0.0, 0.0, -0.03), 0.5, 0.48, 0.32, ('rockC', 'rockR2', 'rockS'), n=12, top=6)
    N.crate(k, -0.34, 0.34, -0.3, 0.3, 0.28, 0.56, 'woodL', 'wood2', 'steelD', planks=2, stencil='FIELD KIT 46', sc='wood2')
    k.col(-0.48, 0.48, -0.48, 0.48, 0.0, 0.56)
    k.finish('Stand', ao=ao)


# ================================================================ plants
def SAG(i, j):
    """saguaro skin: pale spine rows on the rib crests, a darker valley between, the woody base"""
    return 'leafC3' if j % 2 == 0 else ('leafC2' if i == 0 else 'leafC')


def _saguaro_arm(k, x, y, z, az, out, up, r):
    ca, sa = math.cos(math.radians(az)), math.sin(math.radians(az))
    k.lathe([(r * 0.9, 0.0), (r, out * 0.5), (r * 0.95, out)], SAG, seg=12, x=x, y=y, z=z, rot=(0, 90, az), rib=(6, 0.12))
    ex, ey = x + ca * out, y + sa * out
    k.lathe([(r * 0.95, -r), (r, up * 0.4), (r * 0.9, up * 0.88), (r * 0.5, up * 0.98), (0.0, up)], SAG, seg=12,
            x=ex, y=ey, z=z, rib=(6, 0.12))
    return ex, ey, z + up


def saguaro(k, name, seed, arms, ao):
    """a saguaro: a ribbed column with a rounded crown, ribbed arms that bend up, blossoms on the crown and arm tips"""
    k.begin()
    rnd = random.Random(seed)
    h = rnd.uniform(4.0, 4.8)
    r = 0.27
    k.lathe([(r * 1.05, -0.04), (r, 0.4), (r * 1.02, h * 0.5), (r * 0.98, h * 0.86), (r * 0.7, h * 0.96), (r * 0.3, h * 0.995), (0.0, h)],
            SAG, seg=16, rib=(8, 0.12))
    tips = [(0.0, 0.0, h)]
    for i, (az, z, out, up) in enumerate(arms):
        tips.append(_saguaro_arm(k, 0.0, 0.0, z, az, out, up, r * 0.62))
    for (x, y, z) in tips:
        for j in range(3):
            a = j / 3 * 2 * math.pi + rnd.uniform(0, 1)
            k.lathe([(0.03, 0.0), (0.05, 0.04), (0.0, 0.06)], 'bloomY' if j else 'clayW', seg=6, x=x + math.cos(a) * 0.07, y=y + math.sin(a) * 0.07, z=z - 0.06,
                    ink=False)
    for i in range(3):
        UE.rock(k, rnd, (rnd.uniform(-0.45, 0.45), rnd.uniform(-0.45, 0.45), -0.02 - 0.004 * i), 0.09, 0.08, 0.08, 'stoneD', n=5, top=1, ink=False)
    scrub_tuft(k, rnd, 0.32, -0.25, 0.0, 0.25)
    k.col(-0.3, 0.3, -0.3, 0.3, 0.0, 2.2)
    k.finish(name, ao=ao)


def prickly(k, ao):
    """a prickly pear: flat oval pads growing from pads, magenta fruit on the rims, a dry pad on the ground"""
    k.begin()
    rnd = random.Random(23)

    def pad(x, y, z, az, tilt, s, depth):
        k.lathe([(0.0, 0.0), (0.12 * s, 0.03 * s), (0.2 * s, 0.14 * s), (0.18 * s, 0.26 * s), (0.1 * s, 0.33 * s), (0.0, 0.35 * s)],
                'leafC' if depth % 2 else 'leafC3', seg=8, x=x, y=y, z=z, rot=(tilt + rnd.uniform(-12, 12), rnd.uniform(-15, 15), az + rnd.uniform(-14, 14)),
                sy=0.2 + 0.02 * depth + rnd.uniform(0, 0.03), ink=depth == 0)
        top = (x + math.sin(math.radians(tilt)) * math.sin(math.radians(az)) * 0.0, y, z + 0.32 * s)
        if depth < 1:
            for j in range(2):
                a = az + rnd.uniform(-50, 50)
                pad(x + math.cos(math.radians(a)) * 0.12 * s, y + math.sin(math.radians(a)) * 0.12 * s, z + 0.27 * s, a, rnd.uniform(-35, 35), s * 0.85, depth + 1)
        else:
            for j in range(2):
                k.lathe([(0.025, 0.0), (0.035, 0.03), (0.0, 0.06)], 'bloom', seg=6, x=top[0] + (j - 0.5) * 0.08, y=top[1] + 0.01 * j, z=top[2] - 0.02 - 0.007 * j, ink=False)
    for i in range(4):
        a = i * 90 + rnd.uniform(-20, 20)
        pad(math.cos(math.radians(a)) * 0.2, math.sin(math.radians(a)) * 0.2, 0.0, a + 90, rnd.uniform(-20, 20), 1.25 - 0.1 * (i % 2), 0)
    k.lathe([(0.0, 0.0), (0.2, 0.01), (0.22, 0.03), (0.0, 0.04)], 'sandD', seg=8, x=0.4, y=-0.35, sy=0.6, ink=False)
    k.col(-0.45, 0.45, -0.45, 0.45, 0.0, 1.0)
    k.finish('Prickly', ao=ao)


def barrel_cactus(k, ao):
    k.begin()
    rnd = random.Random(29)
    for j0, (x, y, r, h) in enumerate(((0.0, 0.0, 0.34, 0.75), (0.32, 0.25, 0.2, 0.42), (-0.3, 0.28, 0.16, 0.3))):
        k.lathe([(r * 0.85, -0.03 - 0.005 * j0), (r, h * 0.3), (r * 0.95, h * 0.75), (r * 0.6, h * 0.95), (0.0, h)],
                lambda i, j: 'leafC3' if j % 2 == 0 else ('bloomY' if i >= 3 and j % 4 == 1 else 'leafC'), seg=20, x=x, y=y, rib=(10, 0.16))
        for j in range(5):
            a = j / 5 * 2 * math.pi
            k.lathe([(0.02, 0.0), (0.04, 0.03), (0.0, 0.05)], 'bloomY', seg=6, x=x + math.cos(a) * r * 0.35, y=y + math.sin(a) * r * 0.35, z=h - 0.04, ink=False)
    scrub_tuft(k, rnd, -0.3, -0.3, 0.0, 0.22)
    k.col(-0.38, 0.38, -0.38, 0.38, 0.0, 0.75)
    k.finish('BarrelCactus', ao=ao)


def ocotillo(k, ao):
    """an ocotillo: a fan of tall whip stems, small leaves along them and red flower spikes at the tips"""
    k.begin()
    rnd = random.Random(31)
    for i in range(9):
        a = i / 9 * 2 * math.pi + rnd.uniform(-0.2, 0.2)
        lean = rnd.uniform(0.25, 0.6)
        h = rnd.uniform(2.2, 3.2)
        pts = [(math.cos(a) * 0.05, math.sin(a) * 0.05, 0.0), (math.cos(a) * lean * 0.4, math.sin(a) * lean * 0.4, h * 0.45),
               (math.cos(a) * lean, math.sin(a) * lean, h)]
        k.tube(pts, 0.03, 'bark', seg=5, r1=0.014)
        for j in range(5):
            t = 0.3 + j * 0.13
            p = (math.cos(a) * lean * t * 0.9, math.sin(a) * lean * t * 0.9, h * t)
            k.poly([(p[0], p[1], p[2]), (p[0] + 0.07, p[1], p[2] + 0.03), (p[0] + 0.02, p[1] + 0.04, p[2] + 0.07)], 'leaf' if j % 2 else 'leafC3', (0, -1, 0.3))
        k.lathe([(0.025, 0.0), (0.03, 0.1), (0.0, 0.2)], 'red', seg=5, x=pts[-1][0], y=pts[-1][1], z=h - 0.02, ink=False)
    k.col(-0.25, 0.25, -0.25, 0.25, 0.0, 1.8)
    k.finish('Ocotillo', ao=ao)


def juniper(k, name, seed, ao):
    """a gnarled juniper [2, 2]: a twisted silver trunk with a dead snag, forking limbs and lobed blue-green clumps"""
    k.begin()
    rnd = random.Random(seed)
    N.branchy_tree(k, rnd, 0.0, 0.0, 3.4, 1.35, ('leaf3', 'leaf', 'leaf2'), 'woodG', bark2='bark', limbs=3, lean=(rnd.uniform(-0.4, 0.4), rnd.uniform(-0.3, 0.3)), tr=0.16, gnarl=0.4)
    k.tube([(0.1, 0.05, 0.9), (0.6, -0.2, 1.6), (0.9, -0.15, 2.1)], 0.06, 'woodG', seg=5, r1=0.02)
    for i in range(4):
        a = i / 4 * 2 * math.pi + rnd.uniform(-0.4, 0.4)
        k.tube([(math.cos(a) * 0.15, math.sin(a) * 0.15, 0.1 + 0.03 * i), (math.cos(a) * 0.55, math.sin(a) * 0.55, -0.04 - 0.01 * i)], 0.06 - 0.007 * i, 'woodG',
               seg=5, r1=0.03)
    for i in range(5):
        a = rnd.uniform(0, 2 * math.pi)
        k.lathe([(0.02, 0.0), (0.025, 0.02), (0.0, 0.04)], 'tarpB', seg=5, x=math.cos(a) * 0.9, y=math.sin(a) * 0.9, z=1.6 + rnd.uniform(0, 0.6), ink=False)
    scrub_tuft(k, rnd, 0.6, -0.6, 0.0, 0.3)
    k.col(-0.3, 0.3, -0.3, 0.3, 0.0, 1.8)
    k.finish(name, ao=ao)


def scrub(k, name, seed):
    """sage brush: several low lobed silver-green masses over twiggy stems, dry grass tufts round it (no collision)"""
    k.begin()
    rnd = random.Random(seed)
    for i in range(5):
        a = rnd.uniform(0, 2 * math.pi)
        k.tube([(0.0, 0.0, 0.0), (math.cos(a) * 0.25, math.sin(a) * 0.25, 0.3)], 0.018, 'bark', seg=4, ink=False)
    UD.lobed_bush(k, rnd, (0.0, 0.0, 0.0), 0.42, 0.38, 0.55, ('leaf3', 'leaf', 'leaf2'), lobes=4, n=9)
    for i in range(3):
        a = i / 3 * 2 * math.pi + 0.5
        scrub_tuft(k, rnd, math.cos(a) * 0.4, math.sin(a) * 0.4, 0.0, 0.22)
    k.finish(name)


# ================================================================ camp
def tent(k, ao):
    """Tent [4, 3]: a canvas wall tent lofted between its rafters (the canvas sags between them, the eaves dip), the
    fly sheet over it, the front flaps tied back (a cot and a lantern inside a dark doorway), guy ropes to stakes, a
    stovepipe with its cap, a mud band and a patch"""
    k.begin()
    rnd = random.Random(41)
    L, Wd, Hw, Hr = 3.4, 2.4, 1.35, 2.35
    st = []
    n = 6
    for i in range(n + 1):
        x = -L / 2 + L * i / n
        sag = 0.0 if i % 2 == 0 else 1.0
        w = Wd / 2 - 0.035 * sag
        prof = [(-w, 0.0), (w, 0.0), (w, Hw - 0.02 * sag), (w * 0.5, (Hw + Hr) / 2 - 0.05 * sag), (0.0, Hr), (-w * 0.5, (Hw + Hr) / 2 - 0.05 * sag), (-w, Hw - 0.02 * sag)]
        st.append((x, prof))
    k.push(0, 0, 90)
    N.loft_x(k, st, 'canvas')
    # the fly: a thin sheet lofted over the roof, sagging between the rafters, the darker hem
    fly = []
    for i in range(n + 1):
        x = -L / 2 - 0.25 + (L + 0.5) * i / n
        sag = 0.0 if i % 2 == 0 else 0.04
        e = Wd / 2 + 0.32
        top = [(-e, Hw - 0.2 - sag), (-Wd / 4 - 0.1, (Hw + Hr) / 2 + 0.02 - sag), (0.0, Hr + 0.08), (Wd / 4 + 0.1, (Hw + Hr) / 2 + 0.02 - sag), (e, Hw - 0.2 - sag)]
        bot = [(y, z - 0.025) for y, z in reversed(top)]
        fly.append((x, top + bot))
    N.loft_x(k, fly, lambda i, j: 'canvasG' if j in (0, 4, 5, 9) else 'canvas2')
    k.pop()
    # ridge pole ends and uprights
    k.tube([(0.0, -L / 2 - 0.35, Hr + 0.12), (0.0, L / 2 + 0.35, Hr + 0.12)], 0.035, 'wood2', seg=12)
    for y in (-L / 2 - 0.3, L / 2 + 0.3):
        k.tube([(0.0, y, 0.0), (0.0, y, Hr + 0.16)], 0.03, 'wood2', seg=12)
    # door: a dark opening between the tied-back flaps, a cot and a lantern inside
    yd = -L / 2
    zb, hz = Hw + 0.1, Hr - 0.25 - Hw - 0.1
    arch_ = [(-0.55, 0.0), (0.55, 0.0)] + [(0.55 * math.cos(t), zb + hz * math.sin(t)) for t in [i * math.pi / 10 for i in range(11)]]
    N.slab_poly(k, arch_, yd, 'rockS', t=0.005)
    for s in (-1, 1):
        k.lathe([(0.1, 0.0), (0.13, 0.5), (0.12, 1.2), (0.07, 1.6)], 'canvas2', seg=8, x=s * 0.7, y=yd - 0.08, rot=(0, s * -6, 0))
        k.lathe([(0.135, 0.95), (0.145, 0.98), (0.135, 1.01)], 'rope', seg=8, x=s * 0.7, y=yd - 0.08, ink=False, caps=False)
    k.rb(-0.45, 0.45, -L / 2 + 0.25, -L / 2 + 1.0, 0.32, 0.42, 'canvasG', ch=0.02, ink=False)
    for x in (-0.42, 0.42):
        k.tube([(x, -L / 2 + 0.3, 0.0), (x, -L / 2 + 0.3, 0.35)], 0.015, 'steelD', seg=4, ink=False)
    N.lamp_fixture(k, 0.3, -L / 2 + 1.2, 0.0, 'steelD', 'glass', kind='lantern', s=0.9)
    # mud band (thin plates), a patch, guy ropes and stakes, the stovepipe
    for s in (-1, 1):
        k.push(0, 0, 90 if s > 0 else -90)
        N.panel(k, -L / 2 + 0.05, L / 2 - 0.05, 0.0, 0.22, -Wd / 2 + 0.03, 'canvas2', t=0.005)
        k.pop()
        for y in (-1.2, 0.0, 1.2):
            k.rope((s * (Wd / 2 + 0.3), y, Hw - 0.2), (s * (Wd / 2 + 1.15), y, 0.05), -0.02, 0.008, 'ropeD', n=3, seg=4)
            k.rbr(s * (Wd / 2 + 1.17), y, 0.06, 0.04, 0.04, 0.2, 'wood', rot=(0, s * 25, 0), ch=0.006, ink=False)
    k.push(0, 0, 90)
    N.panel(k, 0.4, 0.85, 0.5, 0.9, -Wd / 2 + 0.024, 'canvasG', t=0.005)
    k.pop()
    k.tube([(0.6, 0.9, Hr - 0.25), (0.6, 0.9, Hr + 0.75)], 0.06, 'steelD', seg=12)
    k.lathe([(0.0, 0.0), (0.16, 0.0), (0.0, 0.1)], 'steelD', seg=8, x=0.6, y=0.9, z=Hr + 0.78)
    k.col(-Wd / 2, Wd / 2, -L / 2, L / 2, 0.0, Hr)
    k.finish('Tent', ao=ao)


def _table(k, x0, x1, y0, y1, h, rnd, finds=True):
    """a folding trestle table: a planked top with a frame, X legs, and the day's finds on it in trays"""
    k.rb(x0, x1, y0, y1, h - 0.04, h, 'woodL', ch=0.012)
    k.rb(x0 + 0.04, x1 - 0.04, y0 + 0.04, y1 - 0.04, h - 0.1, h - 0.04, 'wood2', ch=0.01, ink=False)
    for x in (x0 + 0.12, x1 - 0.12):
        for s in (-1, 1):
            k.tube([(x, y0 + 0.08, 0.0), (x, y1 - 0.08, h - 0.1)] if s > 0 else [(x, y1 - 0.08, 0.0), (x, y0 + 0.08, h - 0.1)], 0.018, 'steelD', seg=5)
    if finds:
        w = (x1 - x0 - 0.3) / 3
        for i in range(3):
            tx = x0 + 0.15 + i * w
            k.rb(tx + 0.02, tx + w - 0.02, y0 + 0.16, y1 - 0.06, h, h + 0.05, 'woodG', ch=0.008)
            k.rb(tx + 0.04, tx + w - 0.04, y0 + 0.18, y1 - 0.08, h + 0.01, h + 0.035, 'sandL', ch=0.004, ink=False)
            for j in range(3):
                sx, sy = tx + 0.1 + (w - 0.2) * (j % 2) * 0.9 + rnd.uniform(0, 0.05), y0 + 0.26 + (y1 - y0 - 0.4) * (j // 2) * 0.8
                c = rnd.choice(('clayW', 'clayR', 'clayK', 'clayO'))
                k.lathe([(0.0, 0.0), (0.05, 0.004), (0.055, 0.012), (0.0, 0.016)], c, seg=6, x=sx, y=sy, z=h + 0.036 + 0.004 * j, sx=1.0, sy=0.6, ink=False)
        k.rb(x1 - 0.5, x1 - 0.18, y0 + 0.02, y0 + 0.14, h, h + 0.012, 'paper', ch=0.003, ink=False)
        k.tube([(x1 - 0.62, y0 + 0.04, h + 0.012), (x1 - 0.52, y0 + 0.12, h + 0.012)], 0.008, 'paintY', seg=5, ink=False)


def shade_fly(k, ao):
    """ShadeFly [4, 4]: a blue tarp on four poles (the front pair taller) with guy ropes, sagging, over the finds
    table and two camp chairs"""
    k.begin()
    rnd = random.Random(43)
    P = [(-1.8, -1.8, 2.6), (1.8, -1.8, 2.62), (1.8, 1.8, 2.34), (-1.8, 1.8, 2.36)]
    for (x, y, h) in P:
        k.tube([(x, y, 0.0), (x, y, h)], 0.035, 'steel', seg=12)
        k.lathe([(0.06, 0.0), (0.07, 0.03), (0.04, 0.05)], 'steelD', seg=8, x=x, y=y, ink=False)
        k.rope((x, y, h - 0.05), (x * 1.55, y * 1.55, 0.04), -0.03, 0.008, 'ropeD', n=3, seg=4)
        k.rbr(x * 1.57, y * 1.57, 0.06, 0.04, 0.04, 0.2, 'wood', rot=(0, 20, 0), ch=0.006, ink=False)
    n = 4
    st = []
    for i in range(n + 1):
        x = -1.9 + 3.8 * i / n
        top, bot = [], []
        for j in range(n + 1):
            y = -1.9 + 3.8 * j / n
            sag = 0.18 * math.sin(math.pi * i / n) * math.sin(math.pi * j / n)
            z = 2.66 - 0.28 * (j / n) - sag
            top.append((y, z))
            bot.append((y, z - 0.02))
        st.append((x, list(reversed(bot)) + top))
    N.loft_x(k, st, lambda i, j: 'tarpB' if (i + (j % (n + 1))) % 2 else 'tarpB', ink=False)
    _table(k, -1.3, 1.3, -0.2, 0.55, 0.78, rnd)
    for (x, y, az) in ((-0.8, -0.9, 10),):
        k.push(x, y, az)
        for s in (-1, 1):
            k.tube([(s * 0.22, -0.2, 0.0), (s * 0.22, 0.2, 0.45)], 0.012, 'steelD', seg=4)
            k.tube([(s * 0.22, 0.2, 0.0), (s * 0.22, -0.2, 0.45)], 0.012, 'steelD', seg=4)
            k.tube([(s * 0.22, 0.18, 0.45), (s * 0.22, 0.26, 0.85)], 0.012, 'steelD', seg=4)
        k.rb(-0.22, 0.22, -0.2, 0.2, 0.42, 0.46, 'canvasG', ch=0.01)
        k.rb(-0.22, 0.22, 0.2, 0.24, 0.5, 0.85, 'canvasG', ch=0.01)
        k.pop()
    k.col(-1.3, 1.3, -0.2, 0.55, 0.0, 0.78)
    for (x, y, h) in P:
        k.col(x - 0.05, x + 0.05, y - 0.05, y + 0.05, 0.0, h)
    k.finish('ShadeFly', ao=ao)


def crates(k, ao):
    """Crates_A: a big crate with a smaller one turned on top; Crates_B: a long tool crate and a squat one beside it"""
    k.begin()
    N.crate(k, -0.46, 0.4, -0.42, 0.42, 0.0, 0.62, 'woodL', 'wood2', 'steelD', planks=3, stencil='HANDLE WITH CARE', sc='red')
    k.push(0.02, 0.0, 12, z=0.62)
    N.crate(k, -0.34, 0.3, -0.3, 0.3, 0.0, 0.42, 'wood', 'wood2', 'steelD', planks=2, stencil='FINDS - TRENCH 2', sc='wood2')
    k.pop()
    k.col(-0.46, 0.46, -0.44, 0.44, 0.0, 1.04)
    k.finish('Crates_A', ao=ao)
    k.begin()
    k.push(0.0, -0.12, 8)
    N.crate(k, -0.47, 0.47, -0.22, 0.22, 0.0, 0.44, 'wood', 'wood2', 'steelD', planks=2, stencil='SURVEY TOOLS', sc='rockS')
    k.pop()
    N.crate(k, -0.3, 0.12, 0.12, 0.46, 0.0, 0.36, 'woodL', 'wood2', 'steelD', planks=2, slats=False)
    k.col(-0.48, 0.48, -0.42, 0.46, 0.0, 0.46)
    k.finish('Crates_B', ao=ao)


def barrels(k, ao):
    k.begin()
    rnd = random.Random(53)
    N.barrel(k, -0.18, 0.12, 0.3, 0.9, 'wood', 'steelD')
    N.barrel(k, 0.3, -0.2, 0.26, 0.78, 'woodL', 'steelD')
    k.cylr(0.3, -0.2 - 0.2, 0.15, 0.02, 0.08, 'steel', seg=6, rot=(90, 0, 0), ink=False)
    k.lathe([(0.12, 0.0), (0.14, 0.05), (0.12, 0.1)], 'tin', seg=10, x=-0.25, y=-0.35)
    k.col(-0.48, 0.48, -0.46, 0.42, 0.0, 0.9)
    k.finish('Barrels', ao=ao)


def drums(k, ao):
    k.begin()
    N.drum(k, -0.22, 0.16, 0.29, 0.88, 'rust', 'steelD', label='paintY')
    N.drum(k, 0.26, -0.14, 0.29, 0.88, 'paintG', 'steelD', label='paper')
    k.col(-0.5, 0.5, -0.45, 0.45, 0.0, 0.9)
    k.finish('Drums', ao=ao)


def sacks(k, ao):
    k.begin()
    rnd = random.Random(59)
    for (x, y, z, s, c) in ((-0.22, -0.1, 0.0, 1.0, 'canvas'), (0.25, 0.05, 0.0, 0.9, 'canvas2'), (0.02, -0.02, 0.36, 0.8, 'canvas2')):
        N.sack(k, x, y, z, 0.26 * s, 0.2 * s, 0.42 * s, c, 'rope', rnd)
    k.col(-0.48, 0.48, -0.36, 0.46, 0.0, 0.72)
    k.finish('Sacks', ao=ao)


def pots(k, name, seed, ao):
    """a group of clay pots on a woven mat: a black-on-white olla, a corrugated jar, a red bowl, a sherd pile"""
    k.begin()
    rnd = random.Random(seed)
    k.cylr(0.0, 0.0, 0.0, 0.48, 0.02, 'rope', seg=14, ink=False)
    k.lathe([(0.3, 0.02), (0.44, 0.022), (0.44, 0.026), (0.3, 0.026)], 'ropeD', seg=14, ink=False, caps=False)
    N.pot(k, -0.15, 0.08, 0.016, 0.24, 0.52, 'clayW', band='clayK', rim='clayK', kind=0)
    N.pot(k, 0.22, 0.12, 0.012, 0.15, 0.5 if seed % 2 else 0.38, 'clayR' if seed % 2 else 'clayO', band='clayW', rim='clayK', kind=1)
    N.pot(k, 0.12, -0.26, 0.008, 0.15, 0.12, 'clayR', band='clayW', kind=2)
    k.lathe([(0.0, 0.0), (0.18, 0.0), (0.2, 0.02), (0.0, 0.04)], 'clayW', seg=8, x=-0.25, y=-0.3, z=0.022, sy=0.7, ink=False) if seed % 2 else None
    for j in range(5):
        x, y = rnd.uniform(-0.4, -0.1), rnd.uniform(-0.38, -0.18)
        k.lathe([(0.0, 0.0), (0.04, 0.003), (0.045, 0.009), (0.0, 0.012)], rnd.choice(('clayW', 'clayR', 'clayK')), seg=5, x=x, y=y, z=0.023 + 0.004 * j,
                sy=0.6, ink=False)
    k.col(-0.42, 0.42, -0.36, 0.38, 0.0, 0.54)
    k.finish(name, ao=ao)


def generator(k, ao):
    """Generator [2, 1]: a tube frame, the engine with its fins and pull start, the fuel tank, muffler, control panel
    with gauges and sockets, a cable coiled on the ground"""
    k.begin()
    for x in (-0.75, 0.75):
        k.tube([(x, -0.35, 0.05), (x, -0.35, 0.85), (x, 0.35, 0.85), (x, 0.35, 0.05)], 0.025, 'paintY', seg=6)
        k.rb(x - 0.06, x + 0.06, -0.42, 0.42, 0.0, 0.05, 'steelD', ch=0.01)
    for y in (-0.35, 0.35):
        k.tube([(-0.75, y, 0.12), (0.75, y, 0.12)], 0.025, 'paintY', seg=6)
    k.rb(-0.6, 0.1, -0.28, 0.28, 0.14, 0.6, 'steelD', ch=0.03)
    for i in range(6):
        z = 0.22 + i * 0.06
        k.rb(-0.62, -0.58, -0.25, 0.25, z, z + 0.02, 'steel', ch=0.004, ink=False)
    k.rb(0.15, 0.68, -0.28, 0.28, 0.14, 0.5, 'paintY', ch=0.04)
    k.rb(-0.55, 0.4, -0.25, 0.25, 0.6, 0.82, 'red', ch=0.06)
    k.cylr(-0.1, 0.0, 0.82, 0.05, 0.04, 'steelD', seg=10, ch=0.006)
    k.tube([(0.5, 0.3, 0.3), (0.5, 0.42, 0.3), (0.5, 0.42, 0.95)], 0.03, 'rust', seg=8)
    yf = -0.28
    k.rb(0.2, 0.62, yf - 0.01, yf + EMB, 0.2, 0.46, 'steelD', ch=0.004, ink=False)
    for i, x in enumerate((0.28, 0.4)):
        k.cylr(x, yf - 0.01, 0.38, 0.035, 0.012, 'paper', seg=10, rot=(90, 0, 0), ink=False)
        k.poly([(x, yf - 0.028, 0.38), (x + 0.025, yf - 0.028, 0.395), (x + 0.004, yf - 0.028, 0.375)], 'red', (0, -1, 0))
    for x in (0.3, 0.42, 0.54):
        k.cylr(x, yf - 0.01, 0.26, 0.02, 0.012, 'clayK', seg=6, rot=(90, 0, 0), ink=False)
    for j in range(3):
        k.lathe([(0.2 + 0.03 * j, 0.0 + 0.003 * j), (0.22 + 0.03 * j, 0.025), (0.2 + 0.03 * j, 0.05 - 0.003 * j)], 'clayK', seg=12, x=0.6, y=-0.8, ink=False)
    k.col(-0.8, 0.8, -0.42, 0.42, 0.0, 0.85)
    k.finish('Generator', ao=ao)


def windmill(k, ao):
    """Windmill [3, 3]: a windpump on a four-leg steel lattice tower, a 12-blade wheel with its tail vane, the pump
    rod, and the round stock tank at its foot with a float and a drip stain"""
    k.begin()
    Ht = 7.0
    legs = [(-1.1, -1.1), (1.1, -1.1), (1.1, 1.1), (-1.1, 1.1)]
    top = 0.25
    for (x, y) in legs:
        k.tube([(x, y, 0.0), (x * top / 1.1, y * top / 1.1, Ht)], 0.04, 'steelD', seg=12)
        k.rb(x - 0.14, x + 0.14, y - 0.14, y + 0.14, -0.02, 0.2, 'stoneG', ch=0.03)
    for i in range(4):
        (ax, ay), (bx, by) = legs[i], legs[(i + 1) % 4]
        for j in range(3):
            t0, t1 = j / 3, (j + 1) / 3
            s0, s1 = 1 - (1 - top / 1.1) * t0, 1 - (1 - top / 1.1) * t1
            k.tube([(ax * s0, ay * s0, Ht * t0), (bx * s1, by * s1, Ht * t1)], 0.016, 'steel', seg=12, ink=False)
            if j < 2:
                k.tube([(ax * s1, ay * s1, Ht * t1 + 0.005 * i), (bx * s1, by * s1, Ht * t1 + 0.005 * i)], 0.018, 'steel', seg=12, ink=False)
    k.tube([(0, 0, 0.3), (0, 0, Ht + 0.4)], 0.02, 'steel', seg=12)
    k.rb(-0.2, 0.2, -0.2, 0.2, Ht - 0.05, Ht + 0.15, 'steelD', ch=0.02)
    k.rb(-0.12, 0.12, -0.35, 0.3, Ht + 0.15, Ht + 0.45, 'steelD', ch=0.03)
    hub = (0.0, -0.45, Ht + 0.3)
    k.cylr(hub[0], hub[1] + 0.05, hub[2], 0.12, 0.12, 'steelD', seg=12, rot=(90, 0, 0), ch=0.01)
    for i in range(12):
        a = i / 12 * 2 * math.pi
        ca, sa = math.cos(a), math.sin(a)
        k.rbr(ca * 0.78, -0.47 - 0.009 * (i % 2), Ht + 0.3 + sa * 0.78, 0.95, 0.012, 0.2, 'tin' if i % 2 else 'steel', rot=(0, -math.degrees(a), 0),
              ch=0.003, ink=False)
        if i % 2 == 0:
            k.tube([(ca * 0.12, -0.46, Ht + 0.3 + sa * 0.12), (ca * 0.9, -0.43, Ht + 0.3 + sa * 0.9)], 0.008, 'steelD', seg=4, ink=False)
    for rr in (0.62, 1.22):
        pts = [(math.cos(i / 12 * 2 * math.pi) * rr, -0.44, Ht + 0.3 + math.sin(i / 12 * 2 * math.pi) * rr) for i in range(13)]
        k.tube(pts, 0.012, 'steelD', seg=4, ink=False)
    k.tube([(0.0, -0.1, Ht + 0.32), (0.0, 1.6, Ht + 0.36)], 0.025, 'steelD', seg=6)
    k.push(0, 0, 90)
    N.panel(k, 1.3, 2.3, Ht + 0.1, Ht + 0.8, 0.003, 'tin', t=0.008, ink=True)
    N.panel(k, 1.35, 2.25, Ht + 0.36, Ht + 0.5, -0.006, 'red', t=0.004)
    k.pop()
    # stock tank: steel rim, corrugated wall bands, water inside, a float valve, a drip stain
    tx, ty, R = 0.0, -0.2, 1.0
    k.lathe([(R, 0.0), (R, 0.55), (R + 0.03, 0.58), (R - 0.03, 0.6), (R - 0.05, 0.05), (0.0, 0.05)], 'tin', seg=24, x=tx, y=ty, rib=(12, 0.02))
    k.cylr(tx, ty, 0.42, R - 0.06, 0.01, 'glass', seg=20, ink=False)
    k.lathe([(0.06, 0.0), (0.06, 0.03), (0.0, 0.05)], 'paintY', seg=8, x=tx + 0.5, y=ty, z=0.44, ink=False)
    k.tube([(tx + 0.9, ty, 0.62), (tx + 0.55, ty, 0.5)], 0.012, 'steelD', seg=5, ink=False)
    k.poly([(tx + R * 0.7, ty - R * 0.72, 0.004), (tx + R * 1.3, ty - R * 0.6, 0.004), (tx + R * 1.2, ty - R * 1.1, 0.004)], 'sandD', (0, 0, 1))
    k.col(-1.0, 1.0, -1.2, 0.8, 0.0, 0.6)
    for (x, y) in legs:
        k.col(x - 0.14, x + 0.14, y - 0.14, y + 0.14, 0.0, 2.0)
    k.finish('Windmill', ao=ao)


def water_tank(k, ao):
    """WaterTank [3, 3]: a coopered water tank on a timber stand, sawn cross braces, an outlet pipe with a tap and a
    bucket"""
    k.begin()
    for (x, y) in ((-0.95, -0.95), (0.95, -0.95), (0.95, 0.95), (-0.95, 0.95)):
        k.rb(x - 0.1, x + 0.1, y - 0.1, y + 0.1, 0.0, 2.2, 'wood2', ch=0.025)
        k.rb(x - 0.16, x + 0.16, y - 0.16, y + 0.16, -0.02, 0.12, 'stoneG', ch=0.03)
    L = math.hypot(1.9, 1.7)
    ang = math.degrees(math.atan2(1.7, 1.9))
    for i, deg in enumerate((0, 90, 180, 270)):
        k.push(0, 0, deg)
        k.rbr(0.0, -1.06, 1.15, L, 0.04, 0.14, 'wood' if i % 2 else 'woodL', rot=(0, ang if i % 2 else -ang, 0), ch=0.012)
        k.pop()
    N.plank_deck(k, -1.15, 1.15, -1.15, 1.15, 2.32, 0.12, ('wood', 'woodL'), along='x', w=0.32)
    N.barrel(k, 0.0, 0.0, 1.0, 1.7, 'woodL', 'steelD', z=2.32, staves=18, wood2='wood')
    k.tube([(0.0, -0.3, 2.4), (0.0, -0.3, 0.9), (0.0, -0.5, 0.9)], 0.035, 'steelD', seg=8)
    k.cylr(0.0, -0.52, 0.85, 0.04, 0.1, 'steel', seg=8, ch=0.005)
    k.lathe([(0.12, 0.0), (0.15, 0.25), (0.14, 0.26), (0.11, 0.02), (0.0, 0.02)], 'tin', seg=12, x=0.0, y=-0.55)
    k.col(-1.1, 1.1, -1.1, 1.1, 0.0, 2.3)
    k.finish('WaterTank', ao=ao)


def rails(k):
    """Rails (run): two steel rails on spikes over sleepers in ballast, along Blender X (1 m)"""
    k.begin()
    for i in range(2):
        x = -0.25 + i * 0.5
        k.rb(x - 0.2, x + 0.2, -0.45, 0.45, 0.0, 0.07, 'wood2', ch=0.012)
        for s in (-1, 1):
            k.rb(x - 0.05, x + 0.05, s * 0.3 - 0.06, s * 0.3 + 0.06, 0.07, 0.085, 'steelD', ch=0.004, ink=False)
    for s in (-1, 1):
        k.prism([(s * 0.3 - 0.04, 0.085), (s * 0.3 + 0.04, 0.085), (s * 0.3 + 0.015, 0.1), (s * 0.3 + 0.015, 0.14), (s * 0.3 + 0.03, 0.15),
                 (s * 0.3 - 0.03, 0.15), (s * 0.3 - 0.015, 0.14), (s * 0.3 - 0.015, 0.1)], -0.5, 0.5, 'rust', ink=False)
    for i in range(5):
        x = -0.44 + i * 0.18
        k.poly([(x, -0.44, 0.004), (x + 0.12, -0.42, 0.004), (x + 0.1, 0.43, 0.004), (x - 0.0, 0.44, 0.004)], 'stoneD' if i % 2 else 'stoneG', (0, 0, 1))
    k.finish('Rails')


def cart(k, ao):
    """Cart [1, 2]: a riveted ore cart (a rounded, flared bin) on its wheel sets, couplers at both ends, rock in it"""
    k.begin()
    rnd = random.Random(71)
    k.push(0, 0, 90)
    st = []
    for i in range(4):
        x = -0.75 + 1.5 * i / 3
        k0 = 1.0 if i in (1, 2) else 0.97
        prof = [(y * k0, z) for y, z in N.rounded(-0.44, 0.44, 0.32, 0.95, 0.08, n=2)]
        prof = [(y * (1.0 + 0.27 * (z - 0.32) / 0.63), z) for y, z in prof]
        st.append((x, prof))
    N.loft_x(k, st, 'rust')
    for x in (-0.6, 0.0, 0.6):
        k.rb(x - 0.03, x + 0.03, -0.6, 0.6, 0.3, 0.92, 'steelD', ch=0.006, ink=False)
    k.rb(-0.78, 0.78, -0.6, 0.6, 0.93, 0.99, 'steelD', ch=0.01)
    for x in (-0.5, 0.5):
        for s in (-1, 1):
            k.cylr(x, s * 0.3, 0.17, 0.17, 0.06, 'steelD', seg=12, rot=(90, 0, 0), ch=0.01)
            k.cylr(x, s * 0.3 + s * 0.035, 0.17, 0.06, 0.03, 'steel', seg=8, rot=(90, 0, 0), ink=False)
        k.tube([(x, -0.38, 0.17), (x, 0.38, 0.17)], 0.03, 'steel', seg=6)
    k.rb(0.75, 0.95, -0.06, 0.06, 0.25, 0.33, 'steelD', ch=0.01)
    k.rb(-0.95, -0.75, -0.06, 0.06, 0.25, 0.33, 'steelD', ch=0.01)
    for i in range(6):
        N.rock(k, rnd, (rnd.uniform(-0.55, 0.55), rnd.uniform(-0.3, 0.3), 0.86 - 0.006 * i), 0.16, 0.14, 0.18,
               ('rockC', rnd.choice(('rockR', 'rockO', 'stoneD')), 'rockS'), n=6, top=3)
    k.pop()
    k.col(-0.42, 0.42, -0.95, 0.95, 0.0, 1.0)
    k.finish('Cart', ao=ao)


def sieve(k, ao):
    """Sieve [2, 1]: a sifting screen on a sawhorse frame (mesh bars), the sifted heap under it, a bucket, a trowel"""
    k.begin()
    rnd = random.Random(73)
    for x in (-0.8, 0.8):
        for s in (-1, 1):
            k.tube([(x, s * 0.35, 0.0), (x, 0.0, 0.85)], 0.025, 'wood', seg=5)
    k.tube([(-0.85, 0.0, 0.84), (0.85, 0.0, 0.84)], 0.035, 'wood2', seg=6)
    k.push(0.0, 0.0, 0, z=0.9)
    for (x0, x1, y0, y1) in ((-0.7, 0.7, -0.42, -0.36), (-0.7, 0.7, 0.36, 0.42), (-0.7, -0.64, -0.36, 0.36), (0.64, 0.7, -0.36, 0.36)):
        k.rb(x0, x1, y0, y1, 0.0, 0.1, 'woodL', ch=0.01)
    for i in range(9):
        x = -0.6 + i * 0.15
        k.bx(x - 0.004, x + 0.004, -0.36, 0.36, 0.02, 0.028, 'steel', ink=False)
    for j in range(5):
        y = -0.28 + j * 0.14
        k.bx(-0.64, 0.64, y - 0.004, y + 0.004, 0.03, 0.038, 'steel', ink=False)
    k.pop()
    N.rock(k, rnd, (0.0, 0.0, -0.02), 0.55, 0.33, 0.3, ('sandL', 'sand', 'sand2'), n=12, top=7, waist=(0.3, 0.5))
    k.lathe([(0.14, 0.0), (0.17, 0.3), (0.16, 0.31), (0.13, 0.02), (0.0, 0.02)], 'tarpO', seg=10, x=0.95, y=0.35)
    k.rope((0.8, 0.35, 0.3), (1.1, 0.35, 0.3), -0.1, 0.006, 'steelD', n=5, seg=4)
    k.col(-0.9, 0.9, -0.42, 0.42, 0.0, 1.0)
    k.finish('Sieve', ao=ao)


def tripod(k, ao):
    """Tripod: a surveyor's level on a timber tripod (brass head, eyepiece, sunshade), a staff leaning on it"""
    k.begin()
    for i in range(3):
        a = i / 3 * 2 * math.pi + 0.3
        k.tube([(math.cos(a) * 0.45, math.sin(a) * 0.45, 0.0), (math.cos(a) * 0.06, math.sin(a) * 0.06, 1.35)], 0.022, 'woodL', seg=5)
        k.lathe([(0.02, 0.0), (0.028, 0.06), (0.0, 0.1)], 'steelD', seg=5, x=math.cos(a) * 0.45, y=math.sin(a) * 0.45, z=-0.06, ink=False)
    k.cylr(0.0, 0.0, 1.33, 0.1, 0.05, 'paintY', seg=10, ch=0.008)
    k.lathe([(0.06, 0.0), (0.075, 0.03), (0.07, 0.25), (0.05, 0.27)], 'paintG', seg=10, x=0.0, y=0.12, z=1.48, rot=(90, 0, 0))
    k.cylr(0.0, 0.0, 1.38, 0.04, 0.12, 'steelD', seg=8)
    k.cylr(0.0, 0.16, 1.48, 0.03, 0.06, 'clayK', seg=8, rot=(-90, 0, 0), ink=False)
    k.lathe([(0.075, 0.0), (0.09, 0.08), (0.088, 0.09)], 'paintG', seg=10, x=0.0, y=-0.13, z=1.48, rot=(90, 0, 0), ink=False)
    k.rbr(0.5, 0.25, 1.0, 0.07, 0.03, 2.0, 'paper', rot=(0, 8, 0), ch=0.008)
    for i in range(9):
        z = 0.15 + i * 0.2
        k.rbr(0.5 - math.sin(math.radians(8)) * (z - 1.0), 0.234, z, 0.04, 0.004, 0.08, 'red' if i % 2 else 'clayK', rot=(0, 8, 0), ch=0.001, ink=False)
    k.col(-0.2, 0.2, -0.2, 0.2, 0.0, 1.5)
    k.finish('Tripod', ao=ao)


def _arrow_board(k, x0, x1, z, yf, word, bg, fg, right=True):
    """an arrow-shaped plank sign: the cut board (a slab), its lettering with a drop shadow and two nails"""
    h = 0.2
    tip = x1 + 0.14 if right else x0 - 0.14
    r = 0.04
    tip = x1 + 0.14
    tail = [(x0 + r - r * math.sin(t), z + h / 2 - r + r * math.cos(t)) for t in [i * math.pi / 8 for i in range(5)]] + \
           [(x0 + r - r * math.cos(t), z - h / 2 + r - r * math.sin(t)) for t in [i * math.pi / 8 for i in range(5)]]
    pts = [(x1, z - h / 2), (tip - 0.02, z - 0.015), (tip, z), (tip - 0.02, z + 0.015), (x1, z + h / 2)] + tail
    if not right:
        pts = [(x0 + x1 - x, zz) for x, zz in pts]
    N.slab_poly(k, pts, yf, bg, t=0.035, ink=True)
    k.text(word, 0.11, (x0 + x1) / 2, yf - 0.039, z - 0.055, fg, font='display', maxw=x1 - x0 - 0.16, shadow='ink')
    for x in (x0 + 0.035, x1 - 0.035):
        N.bolt(k, x, z, yf - 0.035, 'steelD', s=0.016)


def signpost(k, ao):
    """Signpost: a weathered post on a rock cairn, three arrow boards (BASE CAMP, DIG SITE, WATER TANK), a cow skull"""
    k.begin()
    rnd = random.Random(79)
    k.rb(-0.07, 0.07, -0.07, 0.07, 0.0, 2.4, 'woodG', ch=0.02)
    for j, rr in enumerate((0.34, 0.28, 0.2)):
        for i in range(4):
            a = i / 4 * 2 * math.pi + j
            c = ('stoneG', 'rockR2', 'stoneD')[(i + j) % 3]
            N.rock(k, rnd, (math.cos(a) * rr, math.sin(a) * rr, j * 0.12 - 0.02 - 0.003 * i), 0.14, 0.12, 0.16, ('rockC', c, 'rockS'), n=6, top=3)
    _arrow_board(k, 0.08, 0.86, 2.0, -0.07, 'EXPEDITION', 'woodL', 'rockS', right=True)
    _arrow_board(k, -0.86, -0.08, 1.7, -0.07, 'EXCAVATION', 'paintY', 'rockS', right=False)
    _arrow_board(k, 0.08, 0.86, 1.4, -0.07, 'WATERHOLE', 'tarpB', 'paper', right=True)
    k.lathe([(0.0, 0.0), (0.08, 0.02), (0.09, 0.1), (0.05, 0.18), (0.0, 0.2)], 'clayW', seg=8, x=0.0, y=-0.1, z=2.2, rot=(80, 0, 0), sx=1.0, sy=0.8)
    for s in (-1, 1):
        k.tube([(s * 0.06, -0.1, 2.32), (s * 0.18, -0.12, 2.42), (s * 0.24, -0.2, 2.5)], 0.012, 'clayW', seg=4, ink=False)
    k.col(-0.3, 0.3, -0.3, 0.3, 0.0, 2.4)
    k.finish('Signpost', ao=ao)


def fire_pit(k, ao):
    """FirePit [2, 2]: a ring of stones round cold charcoal and half-burnt logs, a cooking grate, a coffee pot, two
    log seats"""
    k.begin()
    rnd = random.Random(83)
    for i in range(10):
        a = i / 10 * 2 * math.pi
        UE.rock(k, rnd, (math.cos(a) * 0.48, math.sin(a) * 0.48, -0.02 - 0.003 * i), 0.13, 0.11, 0.16, ('stoneG', 'stoneD', 'rockR2')[i % 3], n=6, top=2)
    k.cylr(0.0, 0.0, 0.0, 0.38, 0.03, 'rockS', seg=12, ink=False)
    for i in range(3):
        a = i / 3 * 2 * math.pi + 0.4
        N.log(k, (math.cos(a) * 0.3, math.sin(a) * 0.3, 0.06 + 0.01 * i), (-math.cos(a) * 0.05, -math.sin(a) * 0.05, 0.12), 0.05, 'wood2', 'rockS', ink=False)
    for x in (-0.3, 0.3):
        for s in (-1, 1):
            k.tube([(x, s * 0.25, 0.0), (x, s * 0.25, 0.32)], 0.01, 'steelD', seg=4, ink=False)
    for i in range(6):
        y = -0.22 + i * 0.088
        k.tube([(-0.32, y, 0.32), (0.32, y, 0.32)], 0.007, 'steelD', seg=4, ink=False)
    k.lathe([(0.0, 0.0), (0.07, 0.0), (0.08, 0.1), (0.05, 0.18), (0.03, 0.2), (0.035, 0.22), (0.0, 0.23)], 'tarpB', seg=10, x=0.1, y=0.05, z=0.33)
    k.tube([(0.17, 0.05, 0.43), (0.25, 0.05, 0.5)], 0.01, 'tarpB', seg=4, ink=False)
    for (x, y, az) in ((-0.95, -0.2, 80), (0.6, 0.85, 10)):
        k.push(x, y, az)
        N.log(k, (-0.55, 0.0, 0.19), (0.55, 0.0, 0.19), 0.19, 'wood', 'woodL')
        k.pop()
    k.col(-0.6, 0.6, -0.6, 0.6, 0.0, 0.3)
    k.finish('FirePit', ao=ao)


def table(k, ao):
    k.begin()
    rnd = random.Random(89)
    _table(k, -0.9, 0.9, -0.38, 0.38, 0.8, rnd)
    N.lamp_fixture(k, -0.7, -0.31, 0.8, 'steelD', 'glass', kind='lantern', s=0.8)
    k.col(-0.9, 0.9, -0.38, 0.38, 0.0, 0.8)
    k.finish('Table', ao=ao)


# ================================================================ the ancient dwellings
def masonry_face(k, rnd, x0, x1, z0, z1, yf, course='mortar', stones=('stoneM', 'stoneM2'), every=0.24, n=24, face=-1):
    """coursed stone on a -Y facing plane (the plastered body behind it): mortar course lines and individual stones
    standing proud in their courses where the plaster has fallen"""
    s = -1 if face < 0 else 1
    z = z0 + every
    while z < z1 - 0.05:
        k.bx(x0 + 0.01, x1 - 0.01, *sorted((yf - s * 0.0025, yf + s * 0.003)), z - 0.008, z + 0.008, course, ink=False)
        z += every
    for i in range(n):
        x = rnd.uniform(x0 + 0.2, x1 - 0.2)
        row = rnd.randrange(max(1, int((z1 - z0) / every)))
        zc = z0 + (row + 0.5) * every
        w = rnd.uniform(0.18, 0.36)
        e = 0.005 + 0.003 * (i % 3)
        hh = every * (0.35 + 0.012 * (i % 4))
        k.rb(x - w / 2, x + w / 2, *sorted((yf - s * e, yf + s * rnd.uniform(0.02, 0.045))), zc - hh, zc + hh * 0.97, stones[i % len(stones)], ch=0.015,
             ink=False)


def tdoor(k, x, yf, z0, yb, w=0.75, h=1.6, frame='wood2'):
    """a T-shaped doorway: the dark opening (a narrow lower part and the wide upper part, set into the wall), a
    lintel of sticks over it, a sill stone"""
    k.rb(x - w * 0.32, x + w * 0.32, yf - 0.006, yf + 0.03, z0, z0 + h * 0.6, 'rockS', ch=0.01, ink=False)
    k.rb(x - w / 2, x + w / 2, yf - 0.009, yf + 0.026, z0 + h * 0.57, z0 + h, 'rockS', ch=0.007, ink=False)
    for i in range(3):
        e = 0.1 + 0.035 * i
        k.tube([(x - w / 2 - e, yf - 0.05, z0 + h + 0.05 + i * 0.055), (x + w / 2 + e * 0.8, yf - 0.05, z0 + h + 0.05 + i * 0.055)], 0.03, 'wood2' if i % 2 else 'wood',
               seg=5, ink=False)
    k.rb(x - w * 0.36, x + w * 0.36, yf - 0.08, yf + EMB, z0 - 0.02, z0 + 0.06, 'stoneM2', ch=0.012, ink=False)


def win(k, x, z, yf, s=0.28):
    k.poly([(x - s / 2, yf - 0.006, z - s / 2), (x + s / 2, yf - 0.006, z - s / 2), (x + s / 2, yf - 0.006, z + s / 2), (x - s / 2, yf - 0.006, z + s / 2)], 'rockS', (0, -1, 0))
    k.rb(x - s / 2 - 0.05, x + s / 2 + 0.05, yf - 0.05, yf + 0.008, z + s / 2, z + s / 2 + 0.06, 'stoneM2', ch=0.01, ink=False)
    k.rb(x - s / 2 - 0.04, x + s / 2 + 0.04, yf - 0.06, yf + 0.008, z - s / 2 - 0.05, z - s / 2, 'stoneM2', ch=0.01, ink=False)


def room_block(k, rnd, x0, x1, y0, y1, z0, z1, doors=(), wins=(), vigas=True, parapet=True, walk=True, plaster='plaster'):
    """a coursed stone room block: the plastered body, coursed stone showing through on the visible faces, T-doors
    and windows on the front, viga ends under the roof line, a parapet coping, a walkable roof"""
    k.rb(x0, x1, y0, y1, z0, z1, plaster, ch=0.05)
    masonry_face(k, rnd, x0 + 0.06, x1 - 0.06, z0 + 0.03, z1 - 0.06, y0, n=int((x1 - x0) * 0.9))
    k.push(0, 0, 90)
    masonry_face(k, rnd, y0 + 0.08, y1 - 0.08, z0 + 0.03, z1 - 0.06, -x1, n=int((y1 - y0) * 0.5))
    k.pop()
    k.push(0, 0, -90)
    masonry_face(k, rnd, -y1 + 0.08, -y0 - 0.08, z0 + 0.03, z1 - 0.06, x0, n=int((y1 - y0) * 0.5))
    k.pop()
    for x in doors:
        tdoor(k, x, y0, z0 + 0.08, y1)
    for (x, z) in wins:
        win(k, x, z, y0 - 0.002)
    if vigas:
        n = int((x1 - x0) / 0.95)
        for i in range(n):
            x = x0 + (i + 0.5) * (x1 - x0) / n
            k.lathe([(0.075, 0.0), (0.08, 0.22), (0.0, 0.29)], 'woodG', seg=6, x=x, y=y0 + 0.05, z=z1 - 0.25, rot=(90, 0, 0), ink=False)
    if parapet:
        k.rb(x0 + 0.02, x1 - 0.02, y0 + 0.02, y0 + 0.22, z1, z1 + 0.14, 'stoneM2', ch=0.03)
    if walk:
        k.wcol(x0, x1, y0, y1, 0.0, z1)
    else:
        k.col(x0, x1, y0, y1, z0, z1)


def dwellings(k, ao):
    """Landmark_Dwellings [20, 8] (against the north wall): the ground storey: the west and east room blocks with
    walkable roofs at 3.6 m, the plaza between them, a flight of 13 stone steps up the west block's flank (rising
    north), the timber walkway over the plaza at the back joining the two roofs; ladders, metates, pots"""
    k.begin()
    rnd = random.Random(201)
    room_block(k, rnd, -10.0, -3.0, -1.2, 4.0, 0.0, TOP, doors=(-8.6, -5.6), wins=((-7.1, 2.4), (-4.2, 2.5)))
    room_block(k, rnd, 2.0, 10.0, -0.6, 4.0, 0.0, TOP, doors=(3.6, 6.8), wins=((5.2, 2.4), (8.6, 2.45)), plaster='plasterD')
    # steps up the west block's east flank, rising north (y -4 .. 3), 13 steps
    n, rise, run = 13, TOP / 13, 7.0 / 13
    for i in range(n):
        y0 = -4.0 + i * run
        top = (i + 1) * rise
        k.rb(-2.98, -1.6, y0 - (0.01 if i else 0.0), y0 + run + 0.01, top - 0.15, top, 'stoneM2' if i % 2 else 'stoneM', ch=0.025, ink=False)
        k.wcol(-3.0, -1.6, y0, y0 + run, 0.0, top)
    from ib_lib import mat_trs
    old = k.m.parent
    k.m.parent = old
    k.push(0, 0, 90)
    pts = [(-4.0, 0.0), (-4.0, 0.12)] + [(-4.0 + 7.0 * t, 0.12 + (TOP - 0.28) * t - 0.06 * (1 + math.sin(t * 17))) for t in [i / 8 for i in range(1, 8)]] + \
        [(3.0, TOP - 0.16), (3.0, 0.0)] + [(3.0 - 7.0 * t, 0.0) for t in [i / 4 for i in range(1, 4)]]
    N.side_poly(k, pts, 1.6, 1.66, 'stoneM')
    k.pop()
    k.rb(-1.62, -1.5, -4.0, 3.0, 0.0, 0.5, 'stoneM2', ch=0.02)
    # the walkway: vigas across the plaza with a plank deck at 3.6 m and a rail of poles on its front
    for i in range(4):
        y = 3.1 + i * 0.27
        r = 0.07 + 0.006 * (i % 3)
        k.lathe([(r, 0.0), (r * 1.06, 2.5), (r * 0.9, 5.1 + 0.03 * i)], 'woodG', seg=12, x=-3.05 - 0.01 * i, y=y, z=TOP - 0.2, rot=(0, 90, 0))
    N.plank_deck(k, -3.0, 2.0, 3.0, 4.0, TOP, 0.07, ('woodL', 'wood'), along='x', w=0.33, rnd=rnd)
    for x in (-2.6, -1.3, 0.0, 1.3):
        k.tube([(x, 3.08, TOP), (x, 3.08, TOP + 0.95)], 0.035, 'woodG', seg=5)
    k.tube([(-3.0, 3.08, TOP + 0.92), (2.0, 3.08, TOP + 0.92)], 0.03, 'woodG', seg=12)
    k.wcol(-3.0, 2.0, 3.0, 4.0, TOP - 0.3, TOP)
    k.col(-3.0, 2.0, 3.04, 3.12, TOP, TOP + 0.95)
    # plaza life: a ladder to the east roof, metates, pots, a drying rack
    N.ladder(k, 3.0, -1.0, 0.0, 4.4, 0.45, 'woodG', rung='wood', lean=0.5)
    for (x, y) in ((-0.6, -1.0), (0.6, -2.2)):
        k.rb(x - 0.3, x + 0.3, y - 0.18, y + 0.18, 0.0, 0.16, 'stoneG', ch=0.04)
        k.rb(x - 0.08, x + 0.08, y - 0.15, y + 0.15, 0.16, 0.22, 'stoneD', ch=0.02)
    N.pot(k, 0.9, 1.8, 0.0, 0.26, 0.55, 'clayW', band='clayK', rim='clayK', kind=0)
    N.pot(k, 1.4, 2.4, 0.0, 0.18, 0.5, 'clayR', band='clayW', kind=1)

    k.finish('Landmark_Dwellings', ao=ao)


def dwellings_up(k, ao):
    """Landmark_DwellingsUp: the upper storey: the round tower on the west roof, the upper room on the east roof
    (T-door, windows, vigas), ladders between the roofs, a roof hatch and a smoke-blackened chimney"""
    k.begin()
    rnd = random.Random(202)
    # round tower
    tx, ty, R = -7.6, 1.8, 1.25
    k.lathe([(R + 0.06, TOP), (R, TOP + 0.4), (R * 0.96, TOP + 3.6), (R * 0.97, TOP + 3.75), (0.0, TOP + 3.75)], lambda i: 'plaster' if i < 2 else 'stoneM', seg=14,
            x=tx, y=ty)
    for i in range(5):
        z = TOP + 0.5 + i * 0.62
        k.lathe([(R * 0.965 + 0.004, z), (R * 0.97 + 0.008, z + 0.01), (R * 0.965 + 0.004, z + 0.02)], 'mortar', seg=14, x=tx, y=ty, ink=False, caps=False)
    for (a, z) in ((-100, TOP + 1.4), (-60, TOP + 2.6), (-130, TOP + 2.7)):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        k.push(tx + ca * (R - 0.05), ty + sa * (R - 0.05), a + 90)
        win(k, 0.0, z, -0.0, s=0.22)
        k.pop()
    k.col(tx - R, tx + R, ty - R, ty + R, TOP, TOP + 3.75)
    # upper room on the east block
    x0, x1, y0, y1 = 5.0, 9.6, 1.0, 3.9
    k.rb(x0, x1, y0, y1, TOP, TOP + 2.8, 'stoneM', ch=0.05)
    masonry_face(k, rnd, x0 + 0.06, x1 - 0.06, TOP + 0.03, TOP + 2.72, y0, n=8)
    tdoor(k, 6.4, y0 - 0.008, TOP + 0.06, y1)
    win(k, 8.4, TOP + 1.7, y0 - 0.008)
    for i in range(5):
        x = x0 + (i + 0.5) * (x1 - x0) / 5
        k.lathe([(0.07, 0.0), (0.075, 0.2), (0.0, 0.27)], 'woodG', seg=6, x=x, y=y0 + 0.05, z=TOP + 2.55, rot=(90, 0, 0))
    k.rb(x0 + 0.02, x1 - 0.02, y0 + 0.02, y0 + 0.2, TOP + 2.8, TOP + 2.94, 'stoneM2', ch=0.03)
    k.col(x0, x1, y0, y1, TOP, TOP + 2.8)
    N.ladder(k, 8.9, 0.7, TOP, TOP + 3.3, 0.42, 'woodG', rung='wood', lean=0.35)
    # chimney and roof hatch on the west block
    k.lathe([(0.22, TOP), (0.2, TOP + 0.7), (0.24, TOP + 0.75), (0.16, TOP + 0.8)], lambda i: 'rockS' if i >= 1 else 'plaster', seg=10, x=-4.0, y=3.2)
    k.rb(-6.2, -5.4, 0.2, 1.0, TOP, TOP + 0.08, 'wood2', ch=0.012)
    k.rb(-6.1, -5.5, 0.3, 0.9, TOP + 0.03, TOP + 0.084, 'rockS', ch=0.003, ink=False)
    N.ladder(k, -5.8, 0.6, TOP - 0.5, TOP + 1.5, 0.4, 'woodG', rung='wood', lean=0.0)
    for (x, y) in ((-9.0, 0.0), (3.2, 0.2)):
        N.pot(k, x, y, TOP, 0.2, 0.42, 'clayW', band='clayK', rim='clayK', kind=1)
    k.finish('Landmark_DwellingsUp', ao=ao)


def dwellings_rock(k, ao):
    """Landmark_DwellingsRock: the alcove: its smoke-darkened back wall and the cliff overhang over the dwellings
    (9 - 14 m), banded, with seeps, scrub and hanging grass along its lip"""
    k.begin()
    rnd = random.Random(203)
    # the back wall of the alcove (y 3.9 .. 4.4), soot over the roofs
    xs = [-10.5 + i * 1.5 for i in range(15)]
    zs = [z for z in zstations(0.0, 9.6, 0.9)]
    N.relief_slab(k, xs, zs, lambda x, z: 0.06 * math.sin(x * 1.3 + z * 0.8) + 0.08, 4.5, lambda xm, zm: 'rockS' if 5.0 < zm < 8.5 and abs(xm) < 8 and (int(xm * 3) % 4) else band(zm),
                  yf=3.95)
    # the overhang: a lofted shelf from 9.2 to 14 m, its underside stepping up toward the back, its front lip ragged
    rings = []
    for z in (9.0, 9.8, 10.6, 11.4, 12.6, 13.3, 13.96):
        t = (z - 9.0) / 5.0
        front = -1.5 - 2.0 * min(1.0, t * 2.0)
        pts = []
        for i in range(12):
            x = -10.6 + 21.2 * i / 11
            pts.append((x, front + 0.25 * math.sin(i * 1.7 + z)))
        for i in range(12):
            x = 10.6 - 21.2 * i / 11
            pts.append((x, 4.6))
        rings.append((z, pts))
    N.loft_rings(k, rings, lambda zm: 'rockD' if zm < 10.0 else band(zm), cap_bottom=True)
    for i in range(9):
        x = -9.6 + i * 2.4 + rnd.uniform(-0.4, 0.4)
        N.rock(k, rnd, (x, -3.0 + rnd.uniform(-0.4, 0.4), 13.9 - 0.005 * i), 1.0, 0.8, rnd.uniform(0.35, 0.8), ('rockW', 'rockW' if i % 2 else 'rockC', 'rockR2'), n=10, top=5)
        for j in range(5):
            gx = x + rnd.uniform(-0.6, 0.6)
            k.poly([(gx - 0.05, -3.4, 9.95), (gx + 0.05, -3.4, 9.95), (gx + 0.02, -3.45, 9.95 - rnd.uniform(0.3, 0.8))], 'leaf' if j % 2 else 'leaf3', (0, -1, 0))
    for x in (-6.0, 1.0, 7.5):
        N.slab_poly(k, [(x - 0.12 + 0.03 * math.sin(i * 1.3), 9.0 - 5.0 * i / 6) for i in range(7)] + [(x + 0.1 + 0.03 * math.sin(i * 1.7), 4.0 + 5.0 * i / 6) for i in range(7)],
                    3.87, 'rockV', t=0.005)
    k.finish('Landmark_DwellingsRock', ao=ao)


def kiva(k, ao):
    """Kiva [5, 5]: a round masonry ring rising 0.9 m, its cribbed timber roof under packed earth, the roof hatch
    with the ladder poles standing out of it, a ventilator shaft"""
    k.begin()
    rnd = random.Random(211)
    R = 2.3
    k.lathe([(R + 0.05, -0.02), (R, 0.75), (R + 0.06, 0.85), (R - 0.15, 0.9), (R - 0.3, 0.95), (0.0, 0.95)], lambda i: 'stoneM' if i < 1 else ('stoneM2' if i < 3 else 'sand2'),
            seg=24)
    for i in range(3):
        z = 0.18 + i * 0.22
        k.lathe([(R - 0.03 + 0.008 * (1 - z / 0.75) + 0.002, z), (R + 0.006, z + 0.012), (R - 0.03 + 0.008 * (1 - z / 0.75) + 0.002, z + 0.024)], 'mortar', seg=24, ink=False)
    for i in range(24):
        a = i / 24 * 2 * math.pi
        if i % 2 == 0 and i != 18:
            k.lathe([(0.06, 0.0), (0.07, 0.22), (0.0, 0.24)], 'woodG', seg=6, x=math.cos(a) * (R - 0.1), y=math.sin(a) * (R - 0.1), z=0.72,
                    rot=(0, 90, math.degrees(a)))
    k.rb(-0.55, 0.55, -0.55, 0.55, 0.95, 1.05, 'wood2', ch=0.02)
    k.rb(-0.42, 0.42, -0.42, 0.42, 1.0, 1.054, 'rockS', ch=0.003, ink=False)
    for s in (-1, 1):
        k.tube([(s * 0.25, 0.0, 0.0), (s * 0.22, 0.25, 3.4)], 0.045, 'woodG', seg=12)
    for i in range(4):
        z = 1.3 + i * 0.45
        k.tube([(-0.3, 0.03 + (z / 3.4) * 0.25, z), (0.3, 0.03 + (z / 3.4) * 0.25, z)], 0.03, 'wood', seg=5, ink=False)
    k.rb(-0.35, 0.35, -R - 0.55, -R + 0.1, 0.0, 1.25, 'stoneM', ch=0.04)
    k.poly([(-0.2, -R - 0.556, 0.75), (0.2, -R - 0.556, 0.75), (0.2, -R - 0.556, 1.1), (-0.2, -R - 0.556, 1.1)], 'rockS', (0, -1, 0))
    for i in range(4):
        scrub_tuft(k, rnd, math.cos(i * 1.6) * 1.4, math.sin(i * 1.6) * 1.4, 0.95, 0.22)
    k.col(-1.6, 1.6, -1.6, 1.6, 0.0, 0.95)
    k.col(-2.25, 2.25, -0.9, 0.9, 0.0, 0.95)
    k.col(-0.9, 0.9, -2.25, 2.25, 0.0, 0.95)
    k.finish('Kiva', ao=ao)


def horno(k, ao):
    """Horno [2, 2]: a plastered beehive oven on a stone base, its arched mouth with a stone door leaning by it,
    a smoke hole, a wooden peel"""
    k.begin()
    k.rb(-0.75, 0.75, -0.75, 0.75, -0.02, 0.3, 'stoneM2', ch=0.05)
    k.lathe([(0.66, 0.3), (0.68, 0.55), (0.55, 0.95), (0.3, 1.18), (0.08, 1.26), (0.0, 1.27)], lambda i: 'plaster' if i < 3 else 'plasterD', seg=16)
    pts = [(-0.2, 0.32), (0.2, 0.32), (0.2, 0.6), (0.12, 0.7), (0.0, 0.73), (-0.12, 0.7), (-0.2, 0.6)]
    k.poly([(x, -0.68, z) for x, z in pts], 'rockS', (0, -1, 0))
    k.rbr(0.42, -0.72, 0.52, 0.34, 0.06, 0.44, 'stoneG', rot=(-12, 0, 10), ch=0.02)
    k.cylr(0.15, 0.1, 1.2, 0.06, 0.04, 'rockS', seg=8, ink=False)
    k.tube([(-0.7, -0.6, 0.0), (-0.75, -0.75, 1.3)], 0.02, 'woodL', seg=5)
    k.rbr(-0.76, -0.78, 1.38, 0.2, 0.02, 0.26, 'woodL', rot=(5, 0, 0), ch=0.006)
    k.col(-0.75, 0.75, -0.75, 0.75, 0.0, 1.2)
    k.finish('Horno', ao=ao)


def granary(k, ao):
    """Granary [2, 2]: a small coursed stone store with a slab door held by a pole, vigas, a pot on its roof"""
    k.begin()
    rnd = random.Random(223)
    room_block(k, rnd, -0.9, 0.9, -0.8, 0.85, 0.0, 1.7, doors=(), wins=(), parapet=False, walk=False)
    k.rb(-0.28, 0.28, -0.84, -0.79, 0.2, 0.75, 'stoneG', ch=0.015)
    k.tube([(-0.4, -0.86, 0.45), (0.4, -0.86, 0.45)], 0.025, 'wood', seg=5)
    N.pot(k, 0.3, 0.2, 1.7, 0.2, 0.4, 'clayW', band='clayK', rim='clayK', kind=1)
    k.finish('Granary', ao=ao)


# ================================================================ build
def build(k, ao):
    hatch(k, ao)
    stand(k, ao)
    saguaro(k, 'Saguaro_A', 101, [(0, 1.9, 0.45, 1.1), (180, 2.5, 0.4, 0.9)], ao)
    saguaro(k, 'Saguaro_B', 102, [(70, 2.2, 0.5, 1.3)], ao)
    prickly(k, ao)
    barrel_cactus(k, ao)
    ocotillo(k, ao)
    juniper(k, 'Juniper_A', 111, ao)
    juniper(k, 'Juniper_B', 112, ao)
    scrub(k, 'Scrub_A', 121)
    scrub(k, 'Scrub_B', 122)
    tent(k, ao)
    shade_fly(k, ao)
    crates(k, ao)
    barrels(k, ao)
    sacks(k, ao)
    pots(k, 'Pots_A', 131, ao)
    pots(k, 'Pots_B', 132, ao)
    generator(k, ao)
    windmill(k, ao)
    water_tank(k, ao)
    rails(k)
    cart(k, ao)
    sieve(k, ao)
    tripod(k, ao)
    signpost(k, ao)
    fire_pit(k, ao)
    dwellings(k, ao)
    dwellings_up(k, ao)
    dwellings_rock(k, ao)
    kiva(k, ao)
    horno(k, ao)
