"""kit-volcanoforge rock and lava: the caldera's columnar basalt cliffs (hexagonal columns in broken segments, lit
tops, scree at the foot, sulfur crusts, a glowing fissure, the robots' steel rigs bolted to the rock), the blast-door
gate set in the basalt, the lava-tube path between the zones, the ore-lift hatch, the anvil stand, the backdrop
(the crater rim and the eruption plume), and the lava works: channels with basalt kerbs and steel guard rails,
footbridges, the sluice, the spring, crusted pools, and the cinder cone (landmark, zone 1) with its tapping deck.

The molten surfaces are glow companions (k.glow: drawn unlit, they light nothing, so no floor is overexposed); the
crust plates floating on them are ordinary lit pieces."""
import math
import random

import nm_kit as N
import nm58_kit as X
from nm_kit import EMB

H = 11.0          # the caldera's basalt cliffs (and the gate's piers)
HT = 7.0          # the lava-tube walls along the path
BAS = ('basaltA', 'basaltB', 'basaltC')
RAIL = 1.05       # guard rail height along the lava
KERB = 0.45


# ================================================================ basalt columns
def column(k, x, y, z0, z1, r, rnd, cols=None, a0=None, top=True, ink=True, bevel=False):
    """one hexagonal basalt column from z0 to z1 in broken segments (each a little offset and a touch narrower than
    the last, so the joints read; a segment's top facet closes it, the one above sits on it), the top facet lit"""
    cols = cols or BAS
    a0 = rnd.uniform(0, math.pi / 3) if a0 is None else a0
    z = z0
    i = 0
    while z < z1 - 0.05:
        h = min(z1 - z, rnd.uniform(4.6, 6.8))
        if z1 - (z + h) < 1.6:
            h = z1 - z
        rr = r * (1.0 - 0.03 * (i % 2))
        dx, dy = rnd.uniform(-0.02, 0.02), rnd.uniform(-0.02, 0.02)
        sides = (cols[0], cols[1], cols[2], cols[1], cols[0], cols[2])
        last = z + h >= z1 - 0.05
        fn = (lambda sd, lt: (lambda b, j: ('basaltT' if lt else 'basaltC') if b >= 1 else sd[j % 6]))(sides, last and top)
        if bevel:      # a stump seen close: a waist and a chipped bevel round the top facet
            prof = [(rr, 0.0), (rr * 0.985, h * 0.5), (rr, h - 0.06), (rr * 0.9, h), (0.0, h + (0.03 if last else 0.01))]
            fn2 = (lambda sd, lt: (lambda b, j: ('basaltT' if lt else 'basaltC') if b >= 2 else sd[j % 6]))(sides, last and top)
            k.lathe(prof, fn2, seg=6, x=x + dx, y=y + dy, z=z, a0=a0, ink=ink, caps=False)
        else:
            k.lathe([(rr, 0.0), (rr, h), (0.0, h + (0.03 if last else 0.0))], fn, seg=6, x=x + dx, y=y + dy, z=z, a0=a0, ink=ink, caps=False)
        z += h + 0.004
        i += 1


def scree(k, rnd, x0, x1, y, n=3, s=0.22):
    """loose blocks and chips at the cliff foot"""
    for i in range(n):
        x = x0 + (x1 - x0) * (i + rnd.uniform(0.1, 0.9)) / n
        N.rock(k, rnd, (x, y + rnd.uniform(-0.12, 0.08), -0.03 - 0.004 * i), s * rnd.uniform(0.6, 1.1), s * rnd.uniform(0.5, 0.9),
               s * rnd.uniform(0.5, 1.0), ('ash', 'basaltB', 'basaltC'), n=6, top=2, ink=i == 0)


def cliff(k, seed, extra=None, slim=False, h=H):
    """one 1 m cliff module (face at y = -0.5): one broad column (or two slim ones side by side, each its own girth
    and reach) in front of a dark back slab (the joints between the columns), under the entablature: a band of
    jumbled, faceted blocks to the ragged top of the cliff"""
    rnd = random.Random(seed)
    k.rb(-0.497, 0.497, -0.24, 0.5, 0.0, h - 2.4, 'basaltC', ch=0.02, seg=1, ink=False)   # 3 mm short of the ends: the next module's never meets it in a plane
    if slim:
        for i, x in enumerate((-0.25, 0.25)):
            top = h - 2.2 - rnd.uniform(0.0, 1.4)
            column(k, x + rnd.uniform(-0.02, 0.02), -0.44 + rnd.uniform(-0.07, 0.05), 0.0, top, rnd.uniform(0.25, 0.29), rnd,
                   a0=math.pi / 6 + rnd.uniform(-0.12, 0.12), ink=False)
    else:
        rr = rnd.uniform(0.44, 0.5)
        column(k, rnd.uniform(-0.03, 0.03), -0.5 + rr * 0.85 + rnd.uniform(-0.05, 0.03), 0.0, h - 2.2 - rnd.uniform(0.0, 1.2), rr, rnd,
               a0=math.pi / 6 + rnd.uniform(-0.1, 0.1), ink=False)
    entablature(k, rnd, h=h)
    if extra:
        extra(k, rnd)


def entablature(k, rnd, x0=-0.5, x1=0.5, y0=-0.66, y1=0.1, h=H):
    """the jumbled top of the cliff: two faceted blocks across the module, lit on top, a ragged skyline"""
    for i, (a, b) in enumerate(((x0 + 0.007, x1 - 0.007),)):   # 7 mm short of the module's ends: never in a plane with the next one's (or the slab's)
        y1 = y1 + 0.02 * i
        zb = h - 3.6 + rnd.uniform(-0.3, 0.3)
        zt = h - 0.2 + rnd.uniform(-0.5, 0.7)
        pts = []
        for (x, y) in ((a, y0 + rnd.uniform(0, 0.08)), (b, y0 + rnd.uniform(0, 0.08)), (a, y1), (b, y1)):
            pts.append((x, y, zb + rnd.uniform(-0.15, 0.15)))
            pts.append((x, y + (0.06 if y < 0 else 0.0), zt - rnd.uniform(0.0, 0.5)))
        for j in range(3):
            pts.append((a + (b - a) * rnd.uniform(0.2, 0.8), y0 - rnd.uniform(0.0, 0.1), zb + (zt - zb) * rnd.uniform(0.25, 0.75)))
        pts.append(((a + b) / 2 + rnd.uniform(-0.1, 0.1), (y0 + y1) / 2, zt + rnd.uniform(0.1, 0.4)))
        k.hull(pts, lambda f: 'basaltT' if f.normal.z > 0.55 else ('basaltC' if f.normal.z < -0.3 else ('basaltB' if f.normal.x > 0.2 else 'basaltA')))


# ================================================================ the open boundary: the lava river
RIV0, RIV1 = 0.45, 3.45          # the river's near and far edges (outward of the boundary cell, module +Y)
BANK = [(-0.5, 0.0), (-0.46, 0.18), (-0.4, 0.32), (-0.34, 0.44), (-0.16, 0.66), (-0.06, 0.72), (0.02, 0.74), (0.18, 0.66), (0.32, 0.42), (0.4, 0.3),
        (0.46, 0.2), (0.52, 0.1), (0.52, 0.0)]
FAR = [(RIV1 - 0.06, 0.0), (RIV1 - 0.06, 0.12), (RIV1 + 0.05, 0.26), (RIV1 + 0.2, 0.42), (RIV1 + 0.38, 0.52), (RIV1 + 0.55, 0.58), (RIV1 + 0.75, 0.52),
       (RIV1 + 0.95, 0.4), (RIV1 + 1.22, 0.24), (RIV1 + 1.5, 0.1), (RIV1 + 1.7, 0.04), (RIV1 + 1.9, 0.0)]


def bank(k, rnd, x0=-0.5, x1=0.5, boulders=1, far=True):
    """the river's near bank on the boundary cell (a rubble mound the whole width, the same profile at both ends so
    the modules run on unbroken), boulders and crust lumps on it, the scorched bed, the far bank"""
    k.prism(BANK, x0, x1, 'ash')
    for i in range(boulders):
        x = x0 + (x1 - x0) * (i + rnd.uniform(0.2, 0.8)) / boulders
        N.rock(k, rnd, (x, rnd.uniform(-0.25, 0.15), 0.3 + 0.02 * i), rnd.uniform(0.16, 0.26), rnd.uniform(0.13, 0.2), rnd.uniform(0.2, 0.34),
               ('basaltT', 'basaltB', 'basaltC') if i % 2 else ('crustR', 'crust', 'basaltC'), n=7, top=3, ink=False)
    k.rb(x0, x1, RIV0 + 0.08, RIV1 - 0.1, -0.02, 0.1, 'crust', ch=0.01, seg=1, ink=False)
    k.rb(x0 + 0.003, x1 - 0.003, RIV0 - 0.02, RIV0 + 0.06, 0.06, 0.17, 'lavaD', ch=0.004, seg=1, ink=False)
    if far:
        k.prism(FAR, x0, x1, 'scoriaD', ink=False)


def river_glow(k, rnd, name, x0=-0.5, x1=0.5):
    k.begin()
    lava_surface(k, rnd, x0, x1, RIV0, RIV1, z=0.2, blobn=12)
    k.glow(name)


def river(k, name, ao, seed, extra=None):
    k.begin()
    rnd = random.Random(seed)
    bank(k, rnd)
    crust(k, rnd, -0.45, 0.45, RIV0 + 0.4, RIV1 - 0.4, 1, z=0.23)
    if extra:
        extra(k, rnd)
    k.finish(name, ao=ao)
    river_glow(k, random.Random(seed + 1), name + '_Glow')


def _railed(k, rnd):
    """the robots' yellow guard rail along the bank crest (a post at the module's middle, rails end to end)"""
    k.cylr(0.0, 0.15, 0.5, 0.028, 0.6, 'steelD', seg=6)
    k.rb(-0.07, 0.07, 0.08, 0.22, 0.48, 0.52, 'steelD', ch=0.01, ink=False)
    k.tube([(-0.5, 0.15, 1.1), (0.5, 0.15, 1.1)], 0.026, 'paintY', seg=8)
    k.tube([(-0.5, 0.15, 0.82), (0.5, 0.15, 0.82)], 0.018, 'paintY', seg=6, ink=False)


def _spill(k, rnd):
    """a rock fall: a split basalt block on the bank with fragments spilt into the lava"""
    X.crag(k, rnd, (0.05, 0.05, 0.1), 0.42, 0.36, 1.25, ('basaltT', 'basaltB', 'basaltC'), rings=4, n=10)
    for i in range(2):
        N.rock(k, rnd, (rnd.uniform(-0.3, 0.3), RIV0 + 0.5 + i * 0.7, 0.16 + 0.01 * i), 0.18, 0.15, 0.18, ('crust', 'crustR', 'basaltC'), n=7, top=3)


def _crag(k, rnd, c, rx, ry, h, cols, rings=4, n=11):
    """X.crag with its foot tilted (5 cm across, all of it under the ground): the outcrops are wider than their cell,
    and a flat foot would lie in the same plane as the next outcrop's"""
    pts = []
    a0 = rnd.uniform(0, 2 * math.pi)
    for j in range(rings):
        t = j / (rings - 1)
        rr = 1.0 - 0.45 * t ** 1.6
        for i in range(n):
            a = a0 + (i + 0.5 * (j % 2)) / n * 2 * math.pi + rnd.uniform(-0.12, 0.12)
            q = rr * rnd.uniform(0.84, 1.06)
            x, y = c[0] + math.cos(a) * rx * q, c[1] + math.sin(a) * ry * q
            z = c[2] + h * t * rnd.uniform(0.92, 1.0) if j else c[2] - 0.035 * (x - c[0]) / rx + 0.02 * (y - c[1]) / ry
            pts.append((x, y, z))
    for i in range(5):
        a = rnd.uniform(0, 2 * math.pi)
        pts.append((c[0] + math.cos(a) * rx * 0.35, c[1] + math.sin(a) * ry * 0.35, c[2] + h * rnd.uniform(1.0, 1.08)))

    def fc(f):
        nz = f.normal.z
        return cols[0] if nz > 0.55 else (cols[2] if nz < -0.3 else cols[1])
    return k.hull(pts, fc)


def crag_wall(k, name, ao, seed, h):
    """an outcrop of the boundary pushing into the zone: heaped, split crags with basalt column stubs among them"""
    k.begin()
    rnd = random.Random(seed)
    _crag(k, rnd, (rnd.uniform(-0.1, 0.1), 0.1, -0.1), 0.72, 0.68, h, ('basaltT', 'basaltB', 'basaltC'), rings=4, n=11)
    for i in range(1):
        column(k, rnd.uniform(-0.35, 0.35), rnd.uniform(-0.1, 0.35), 0.0, h * rnd.uniform(0.5, 0.95), 0.2, rnd, bevel=True)
    N.rock(k, rnd, (rnd.uniform(-0.3, 0.3), -0.62, -0.03), 0.2, 0.15, 0.18, ('ash', 'basaltB', 'basaltC'), n=7, top=3)
    k.finish(name, ao=ao)


def spur(k, name, ao, seed, h, mass=True):
    """the rock spur the gate is set in: a broad basalt column face h high, its mass running back over the river
    (so the river runs in under it), stepping down away from the gate"""
    k.begin()
    rnd = random.Random(seed)
    cliff(k, seed, h=h)
    if mass:
        X.crag(k, rnd, (0.0, 1.8, -0.1), 0.62, 2.4, h * rnd.uniform(0.65, 0.85), ('basaltT', 'basaltB', 'basaltC'), rings=4, n=10)
    k.finish(name, ao=ao)


def cliff_wall(k, name, ao, seed, slim=False):
    k.begin()
    cliff(k, seed, slim=slim)
    k.finish(name, ao=ao)


def corner(k, ao):
    """a cliff corner: a cluster of broad columns, chipped bevels, the entablature over them"""
    k.begin()
    rnd = random.Random(5)
    k.rb(-0.6, 0.6, -0.6, 0.6, 0.0, H - 2.4, 'basaltC', ch=0.03, seg=1, ink=False)
    for (x, y, rr) in ((-0.3, -0.3, 0.34), (0.32, -0.28, 0.32), (-0.28, 0.33, 0.32), (0.3, 0.3, 0.34)):
        column(k, x, y, 0.0, H - 2.2 - rnd.uniform(0.0, 1.2), rr, rnd, bevel=True)
    entablature(k, rnd, x0=-0.62, x1=0.62, y0=-0.66, y1=0.62)
    N.rock(k, rnd, (0.2, -0.85, -0.03), 0.22, 0.17, 0.2, ('ash', 'basaltB', 'basaltC'), n=7, top=3)
    k.col(-0.62, 0.62, -0.62, 0.62, 0.0, 4.5)
    k.finish('Wall_Corner', ao=ao)


def walls(k, ao):
    river(k, 'Wall_Lava', ao, 3)
    river(k, 'Wall_Lava_Rail', ao, 7, _railed)
    river(k, 'Wall_Lava_Spill', ao, 11, _spill)
    crag_wall(k, 'Wall_Crag', ao, 17, 4.6)
    crag_wall(k, 'Wall_Crag_B', ao, 19, 5.6)
    cliff_wall(k, 'Wall_Cliff', ao, 31)
    cliff_wall(k, 'Wall_Cliff_B', ao, 37, slim=True)
    spur(k, 'Wall_Spur', ao, 23, H)
    corner(k, ao)


# ================================================================ the gate: a blast door in the basalt
def gate(k, ao):
    """GateFrame (half width 2.5): heaps of broken lava rock either side of the 3 m opening (jagged crags, scoria at
    their feet), a riveted steel portal (I-beam jambs, a hazard-striped box lintel, caged warning lamps), lava rock
    piled over it to the bank tops with a cooled flow spilling down, the works sign (a volcano and a cog drawn in
    layers, lettering under it) on both faces"""
    k.begin()
    rnd = random.Random(31)
    OW, OH = 1.5, 3.3
    for face in (-1, 1):
        k.push(0, 0, 0 if face < 0 else 180)
        for s in (-1, 1):
            # the portal's flanks (both faces share them): broken lava rock heaped up either side, a jagged crag on top
            if face < 0:
                X.crag(k, rnd, (s * 2.05, 0.0, -0.1), 0.62, 0.78, H * rnd.uniform(0.62, 0.7), ('ash', 'basaltB', 'basaltC'), rings=5, n=10, ink=False)
                X.crag(k, rnd, (s * 2.15, 0.05, H * 0.5), 0.45, 0.6, H * rnd.uniform(0.42, 0.52), ('basaltT', 'basaltA', 'basaltC'), rings=4, n=9, ink=False)
            # a block fallen at its foot, scoria and clinker
            X.crag(k, rnd, (s * 2.3, -0.42, -0.14 - 0.01 * (face + 1)), 0.42, 0.3, rnd.uniform(1.2, 1.8), ('scoriaD', 'crust', 'basaltC'), rings=3, n=8, ink=False)
            import vfg_world as V
            V.scoria_drift(k, rnd, s * 1.75, s * 2.6, -0.95, -0.62, 4)
            X.ibeam(k, 0.0, OH + 0.05, s * (OW + 0.1), -0.56, 0.2, 0.24, 'steelD', axis='z')
            k.rb(s * (OW + 0.1) - 0.15, s * (OW + 0.1) + 0.15, -0.72, -0.4, 0.0, 0.06, 'steel', ch=0.01, ink=False)
        # the lintel: a box girder with stripes and rivets
        k.rb(-2.0, 2.0, -0.72, -0.25, OH + 0.05, OH + 0.75, 'steel', ch=0.02)
        X.hazard(k, -1.9, 1.9, OH + 0.12, OH + 0.36, -0.72, 'paintY', 'paintK')
        for i in range(13):
            N.bolt(k, -1.8 + i * 0.3, OH + 0.62, -0.72, 'iron', s=0.022)
        # broken lava rock piled over the portal to the crag tops (jagged blocks, each its own lean), a cooled flow
        # spilling down over the lintel's ends
        for j, (x, z, w, h) in enumerate(((-0.9, OH + 0.7, 0.75, 3.4), (0.75, OH + 0.75, 0.8, 3.0), (0.0, OH + 2.6, 0.9, H - OH - 3.2),
                                          (-1.2, OH + 3.4, 0.5, 2.6), (1.15, OH + 3.0, 0.55, 3.2))):
            if face < 0:
                X.crag(k, rnd, (x, 0.0 + 0.04 * j, z + 0.013 * j), w, 0.55, h, ('basaltT', BAS[j % 3], 'basaltC'), rings=4, n=8, ink=False)
        for x in (-1.55, 1.45):
            k.tube([(x, -0.3, OH + 2.2), (x + 0.05, -0.52, OH + 1.2), (x - 0.04, -0.58, OH + 0.85)], 0.09, 'crust', seg=5, ink=False)
        # warning lamps in their cages either side of the lintel
        for s in (-1, 1):
            k.rb(s * 1.85 - 0.08, s * 1.85 + 0.08, -0.82, -0.7, OH + 0.85, OH + 1.0, 'steelD', ch=0.01, ink=False)
            N.lamp_fixture(k, s * 1.85, -0.9, OH + 0.98, 'iron', 'glassD', kind='cage', s=1.1)
        # the works sign over the door: a framed board, the drawing, the name
        k.rb(-1.1, 1.1, -0.8, -0.72, OH + 0.95, OH + 2.3, 'steelD', ch=0.012)
        k.rb(-1.03, 1.03, -0.806, -0.795, OH + 1.01, OH + 2.24, 'paintK', ch=0.003, seg=1, ink=False)
        yf = -0.809
        Z = OH + 1.0
        X.drawing(k, [
            # smoke billowing out of the crater, the volcano with its strata, the crater lip, lava runs, a fountain
            {'pts': X.circ(-0.3, Z + 1.0, 0.17, n=16, sx=1.5, bump=0.14, nb=6), 'c': 'smokeL', 'hi': 'white', 'sh': 'smoke'},
            {'pts': [(-0.86, Z + 0.4), (-0.42, Z + 0.86), (-0.18, Z + 0.86), (0.22, Z + 0.4)], 'c': 'basaltB', 'hi': 'basaltT', 'sh': 'basaltC'},
            {'pts': [(-0.74, Z + 0.52), (-0.04, Z + 0.52), (0.06, Z + 0.62), (-0.66, Z + 0.62)], 'c': 'basaltC', 'ink': False},
            {'pts': X.circ(-0.3, Z + 0.86, 0.13, n=12, sz=0.3), 'c': 'crustR'},
            {'pts': [(-0.36, Z + 0.85), (-0.28, Z + 0.85), (-0.42, Z + 0.55), (-0.48, Z + 0.43), (-0.54, Z + 0.47), (-0.45, Z + 0.62)], 'c': 'lava'},
            {'pts': [(-0.24, Z + 0.85), (-0.17, Z + 0.84), (-0.02, Z + 0.6), (0.06, Z + 0.45), (0.0, Z + 0.42), (-0.1, Z + 0.58)], 'c': 'lavaD',
             'hi': 'lava'},
            {'pts': X.circ(-0.33, Z + 0.95, 0.04, n=8), 'c': 'lavaHot'},
            {'pts': X.circ(-0.24, Z + 1.0, 0.03, n=8), 'c': 'lava'},
            # the cog, its rim and hub, a smith's hammer across it
            {'pts': X.circ(0.55, Z + 0.62, 0.3, n=24, bump=0.1, nb=12), 'c': 'steel', 'hi': 'white', 'sh': 'steelD'},
            {'pts': X.circ(0.55, Z + 0.62, 0.17, n=16), 'c': 'paintK', 'ink': False},
            {'pts': X.circ(0.55, Z + 0.62, 0.08, n=12), 'c': 'steelD', 'hi': 'steel'},
            {'pts': [(0.2, Z + 0.3), (0.26, Z + 0.26), (0.84, Z + 0.86), (0.78, Z + 0.9)], 'c': 'wood', 'hi': 'crate'},
            {'pts': [(0.7, Z + 0.95), (0.86, Z + 0.79), (0.98, Z + 0.9), (0.82, Z + 1.06)], 'c': 'iron', 'hi': 'steel'},
        ], yf)
        k.text('CALDERA WORKS', 0.17, 0.0, yf - 0.045, OH + 1.06, 'paintY', face='y-', font='display', maxw=1.8, shadow='ink')
        k.pop()
    k.col(-2.5, -OW, -0.7, 0.7, 0.0, H)
    k.col(OW, 2.5, -0.7, 0.7, 0.0, H)
    k.col(-OW, OW, -0.6, 0.6, OH + 0.05, H)
    k.finish('GateFrame', ao=ao)
    # the blast door: a riveted plate with deep ribs, a hazard band at the foot, scorched in the middle, lifting lugs
    k.begin()
    k.rb(-1.5, 1.5, -0.05, 0.05, 0.0, 3.05, 'steel', ch=0.015)
    for s in (-1, 1):
        for z in (0.55, 1.15, 1.75, 2.35):
            k.rb(-1.42, 1.42, *sorted((s * 0.045, s * 0.11)), z, z + 0.14, 'steelD', ch=0.012, ink=False)
        X.hazard(k, -1.45, 1.45, 0.06, 0.36, s * 0.05, 'paintY', 'paintK', face=s)
        for x in (-1.3, 1.3):
            for z in (0.5, 1.4, 2.3, 2.9):
                N.bolt(k, x, z, s * 0.05, 'iron', face=s)
        k.rb(-0.5, 0.5, *sorted((s * 0.048, s * 0.054)), 1.0, 2.0, 'heatB', ch=0.003, seg=1, ink=False)
    for x in (-0.8, 0.8):
        k.lathe([(0.0, 0.0), (0.06, 0.0), (0.06, 0.08), (0.0, 0.14)], 'steelD', seg=8, x=x, y=0.0, z=3.04, ink=False)
    obj = k.finish('GateShutter', ao=False)
    from kit_base import shutter_hull
    shutter_hull(k.pal, obj)
    k.tris[k.prefix + 'GateShutter'] = sum(len(p.vertices) - 2 for p in obj.data.polygons)


# ================================================================ the lava-tube path and the exit
def trail_wall(k, name, ao, seed, extra=None):
    """path wall (1 m along Blender Y, the path toward +X): shorter columns, a ledge of frozen lava ropes on top"""
    k.begin()
    rnd = random.Random(seed)
    k.push(0, 0, 90)
    k.rb(-0.497, 0.497, -0.1, 0.5, 0.0, HT - 0.6, 'basaltC', ch=0.02, seg=1, ink=False)
    for x in (-0.25, 0.25):
        column(k, x, -0.22, 0.0, HT - rnd.uniform(0.0, 0.9), 0.26, rnd)
    k.tube([(-0.52, -0.05, HT - 0.35), (0.0, -0.12, HT - 0.28), (0.52, -0.05, HT - 0.36)], 0.12, 'crust', seg=6)
    scree(k, rnd, -0.4, 0.4, -0.5, n=1)
    # the path's outer side is the flank of a lava ridge (seen from the zones over the river)
    _crag(k, rnd, (rnd.uniform(-0.15, 0.15), 1.1, -0.1), 0.62, 0.75, HT * rnd.uniform(0.6, 0.85), ('basaltT', 'basaltB', 'basaltC'), rings=3, n=9)
    _cables(k)
    if extra:
        extra(k, rnd)
    k.pop()
    k.finish(name, ao=ao)


def _cables(k):
    """the cable run along the whole path (every module, end to end) on a bracket"""
    k.rb(-0.03, 0.03, -0.6, -0.36, 3.0, 3.2, 'steelD', ch=0.006, ink=False)
    for i, c in enumerate(('cable', 'hose')):
        k.tube([(-0.5, -0.5 - i * 0.05, 3.18), (0.5, -0.5 - i * 0.05, 3.18)], 0.02, c, seg=6, ink=False)


def _tcable(k, rnd):
    """a caged lamp hung off the cable bracket"""
    k.tube([(0.0, -0.58, 3.2), (0.0, -0.7, 3.4), (0.0, -0.8, 3.3)], 0.014, 'steelD', seg=5, ink=False)
    N.lamp_fixture(k, 0.0, -0.8, 3.0, 'iron', 'glass', kind='cage', s=1.2)


def _tcrust(k, rnd):
    """frozen lava ropes (pahoehoe) poured down over the columns"""
    for i in range(4):
        x = -0.3 + i * 0.2
        k.tube([(x, -0.42, HT - 0.4), (x + 0.04, -0.5, 4.0), (x - 0.03, -0.52, 1.5), (x + 0.05, -0.62, 0.05)], 0.06 - 0.008 * i, 'crust' if i % 2 else 'crustR',
               seg=5, ink=i == 0)


def trail(k, ao):
    trail_wall(k, 'TrailWall', ao, 3)
    trail_wall(k, 'TrailWall_Cable', ao, 7, _tcable)
    trail_wall(k, 'TrailWall_Crust', ao, 13, _tcrust)


def hatch(k, ao):
    """the exit: the ore-lift hatch: a riveted frame flush on a steel plinth, two grated doors on strap hinges, a hazard
    border, lifting lugs, LIFT painted on the frame"""
    k.begin()
    k.rb(-1.35, 1.35, -1.05, 1.05, 0.0, 0.16, 'steelD', ch=0.03)
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.03, s * 1.05))
        k.rb(x0, x1, -0.8, 0.8, 0.12, 0.2, 'iron', ch=0.012)
        for i in range(9):
            y = -0.72 + i * 0.18
            k.rb(x0 + 0.05, x1 - 0.05, y - 0.02, y + 0.02, 0.2, 0.225, 'steel', ch=0.004, seg=1, ink=False)
        for y in (-0.55, 0.55):
            k.rb(s * 0.9 - 0.12, s * 0.9 + 0.12, y - 0.04, y + 0.04, 0.203, 0.235, 'steelD', ch=0.006, ink=False)
        k.tube([(s * 0.25, -0.12, 0.22), (s * 0.25, -0.12, 0.3), (s * 0.25, 0.12, 0.3), (s * 0.25, 0.12, 0.22)], 0.016, 'iron', seg=6)
    for (x0, x1, y0, y1) in ((-1.33, 1.33, -1.03, -0.86), (-1.33, 1.33, 0.86, 1.03), (-1.33, -1.12, -0.86, 0.86), (1.12, 1.33, -0.86, 0.86)):
        k.rb(x0, x1, y0, y1, 0.155, 0.17, 'paintY', ch=0.003, seg=1, ink=False)
    k.text('LIFT', 0.18, 0.0, -0.98, 0.174, 'paintK', face='up', font='display')
    k.finish('Hatch', ao=ao)


def stand(k, ao):
    """the stand: a smith's anvil (waisted body, horn, heel with its hardy hole) on a basalt block, a hammer and tongs"""
    k.begin()
    rnd = random.Random(4)
    k.rb(-0.5, 0.5, -0.42, 0.42, 0.0, 0.05, 'steelD', ch=0.012)
    k.lathe([(0.0, 0.05), (0.4, 0.05), (0.4, 0.09), (0.3, 0.14), (0.2, 0.42), (0.26, 0.47), (0.3, 0.5), (0.0, 0.5)], 'iron', seg=12, rib=(6, 0.08))
    k.rb(-0.36, 0.36, -0.3, 0.3, 0.5, 0.58, 'steelD', ch=0.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cylr(sx * 0.42, sy * 0.34, 0.048, 0.03, 0.02, 'steel', seg=6, ink=False)
    N.rock(k, rnd, (0.52, 0.38, -0.02), 0.14, 0.11, 0.12, ('ash', 'basaltB', 'basaltC'), n=8, top=4, ink=False)
    st = [(-0.34, [(-0.1, 0.58), (0.1, 0.58), (0.1, 0.66), (-0.1, 0.66)]),
          (-0.2, [(-0.08, 0.6), (0.08, 0.6), (0.08, 0.78), (-0.08, 0.78)]),
          (0.18, [(-0.07, 0.6), (0.07, 0.6), (0.07, 0.78), (-0.07, 0.78)]),
          (0.3, [(-0.12, 0.58), (0.12, 0.58), (0.12, 0.66), (-0.12, 0.66)])]
    N.loft_x(k, st, 'iron')
    face = [(-0.4, [(-0.1, 0.78), (0.1, 0.78), (0.1, 0.9), (-0.1, 0.9)]), (0.3, [(-0.1, 0.78), (0.1, 0.78), (0.1, 0.9), (-0.1, 0.9)]),
            (0.5, [(-0.05, 0.82), (0.05, 0.82), (0.04, 0.9), (-0.04, 0.9)]), (0.66, [(-0.01, 0.88), (0.01, 0.88), (0.005, 0.9), (-0.005, 0.9)])]
    N.loft_x(k, face, lambda i, j: 'steel' if j == 2 else 'iron')
    k.rb(-0.36, -0.3, -0.03, 0.03, 0.85, 0.905, 'ink', ch=0.004, seg=1, ink=False)
    # the hammer laid across the face, the tongs leaning on the block
    k.tube([(-0.3, -0.05, 0.92), (0.15, 0.08, 0.92)], 0.016, 'wood', seg=8)
    k.rb(0.13, 0.25, 0.02, 0.13, 0.885, 0.96, 'steelD', ch=0.012)
    k.tube([(0.46, -0.2, 0.0), (0.42, -0.24, 0.55), (0.3, -0.22, 0.72)], 0.012, 'iron', seg=5)
    k.tube([(0.5, -0.16, 0.0), (0.44, -0.2, 0.55), (0.32, -0.18, 0.73)], 0.012, 'iron', seg=5)
    k.col(-0.5, 0.5, -0.42, 0.42, 0.0, 0.92)
    k.finish('Stand', ao=ao)


# ================================================================ backdrop
def backdrop_rim(k, plume=False):
    """a 220 m slice of the crater rim beyond the cliffs: a jagged dark ridge of shattered rock with paler ash slopes,
    lava streaks glowing down its gullies; the plume slice adds the eruption column"""
    k.begin()
    rnd = random.Random(11 if not plume else 17)
    st = []
    for i in range(23):
        x = -110 + 220 * i / 22
        b = 1.0 + 0.32 * math.sin(i * 1.3) + rnd.uniform(-0.18, 0.22)
        prof = [(9.0, -0.5), (9.0, 10.0 * b), (3.0, 22.0 * b + rnd.uniform(-2, 3)), (0.0, 26.0 * b), (-4.0, 18.0 * b), (-9.0, 8.0 * b), (-9.0, -0.5)]
        st.append((x, prof))
    N.loft_x(k, st, lambda i, j: ('lavaD' if (i % 4 == 2 and j == 1) else 'far2') if j in (1, 4) else ('far3' if j == 0 else 'far1'), ink=False, caps=False,
             skip=(6,))
    streaks = []
    for i in range(6):
        x = -90 + i * 34 + rnd.uniform(-6, 6)
    if plume:
        # the eruption column: one lofted trunk of smoke drifting east as it rises, cauliflower heads bulging out of it
        rings = []
        for j in range(9):
            z = 18 + j * 13
            r = 6 + j * 3.2
            cx = j * j * 0.45
            rings.append((z, [(cx + math.cos(i / 12 * 2 * math.pi) * r * rnd.uniform(0.86, 1.1), -12 + math.sin(i / 12 * 2 * math.pi) * r * 0.85)
                              for i in range(12)]))
        N.loft_rings(k, rings, lambda zm: 'smoke' if zm < 200 else 'smokeL', ink=False)
        for j in range(8):
            t = j / 7
            z = 26 + t * 100
            r = 6 + t * 26
            cx = ((z - 18) / 13) ** 2 * 0.45
            a = rnd.uniform(0, 2 * math.pi)
            c = (cx + math.cos(a) * r * 0.7, -12 + math.sin(a) * r * 0.6, z + rnd.uniform(-4, 4))
            import upgrade_shapes_e as UE
            UE.blob(k, rnd, c, r * rnd.uniform(0.45, 0.6), lambda f: 'smokeL' if f.normal.z > 0.35 else ('smokeO' if f.normal.z < -0.35 else 'smoke'),
                    n=48, squash=(1.0, 0.85, 0.8), jag=0.12, ink=False)
    return k


def backdrop_field(k, seed):
    """a 150 m slice of the lava field past the river (the near ring): the cooled flow's ropy, heaved surface rising
    gently away from the zone (its front edge on the ground), pressure ridges, spatter cones, cracks still glowing"""
    k.begin()
    rnd = random.Random(seed)
    st = []
    for i in range(16):
        x = -75 + 150 * i / 15
        b = rnd.uniform(0.6, 1.4)
        prof = [(14.0, -0.3), (14.0, 0.0), (8.0, 0.6 * b), (2.0, 1.4 * b), (-4.0, 1.0 * b + 0.8), (-10.0, 2.2 * b), (-16.0, 1.6), (-16.0, -0.3)]
        st.append((x, prof))
    N.loft_x(k, st, lambda i, j: ('crustR' if (i + j) % 5 == 0 else 'crust') if j in (2, 4) else ('scoriaD' if j == 3 else 'ash'), ink=False, caps=False,
             skip=(7,))
    for i in range(7):
        x = -66 + i * 21 + rnd.uniform(-5, 5)
        y = rnd.uniform(-9, 6)
        if i % 3 == 0:     # a spatter cone with its glowing vent
            hgt = rnd.uniform(4, 7)
            k.lathe([(0.0, 0.0), (hgt * 0.9, 0.0), (hgt * 0.55, hgt * 0.55), (hgt * 0.3, hgt), (hgt * 0.18, hgt * 0.92), (0.0, hgt * 0.7)],
                    lambda q: 'scoria' if q < 1 else ('scoriaD' if q < 3 else 'lavaD'), seg=10, x=x, y=y, z=-0.2, ink=False)
        else:              # a pressure ridge of tilted crust slabs
            for j in range(4):
                k.rbr(x + j * 1.6 - 2.4, y + rnd.uniform(-0.6, 0.6), rnd.uniform(0.5, 1.0), rnd.uniform(1.6, 2.6), 0.5, rnd.uniform(1.2, 2.2),
                      'crust' if j % 2 else 'crustR', rot=(rnd.uniform(-35, 35), rnd.uniform(-20, 20), rnd.uniform(-30, 30)), ch=0.1, seg=2, ink=False)
    cracks = []
    for i in range(10):
        x = rnd.uniform(-70, 70)
        y = rnd.uniform(-8, 10)
        zc = 2.1 + 0.04 * (seed % 3)   # each slice's cracks at their own height (the ring overlaps the slices)
        cracks.append([(x, y, zc), (x + 3.5, y + 0.6, zc), (x + 3.2, y + 1.0, zc), (x - 0.3, y + 0.35, zc)])
    k.polys(cracks, 'lava', (0, 0, 1))
    return k


def backdrop_cones(k, seed):
    """the middle distance: a pair of cinder cones and a ragged lava ridge between them, flows down their flanks"""
    k.begin()
    rnd = random.Random(seed)
    for (x, hgt, r0) in ((-40, rnd.uniform(18, 26), 34), (35, rnd.uniform(12, 18), 26)):
        rings = []
        for j, (t, rf) in enumerate(((0.0, 1.0), (0.35, 0.72), (0.7, 0.45), (1.0, 0.3), (0.85, 0.2))):
            rings.append((hgt * t, [(x + math.cos(i / 14 * 2 * math.pi) * r0 * rf * rnd.uniform(0.9, 1.08),
                                     math.sin(i / 14 * 2 * math.pi) * r0 * 0.7 * rf * rnd.uniform(0.9, 1.08)) for i in range(14)]))
        N.loft_rings(k, rings, lambda zm, i: 'far3' if (i in (4, 5) and zm < hgt * 0.8) else ('far2' if i % 3 else 'far1'), ink=False, cap_top=True, by_col=True)
    st = []
    for i in range(12):
        x = -60 + 120 * i / 11
        hh = 6 + 4 * math.sin(i * 1.1) + rnd.uniform(-1, 2)
        st.append((x, [(10.0, -0.5), (10.0, hh * 0.3), (0.0, hh), (-10.0, hh * 0.5), (-10.0, -0.5)]))
    N.loft_x(k, st, lambda i, j: 'far1' if j == 1 else 'far2', ink=False, caps=False, skip=(4,))
    return k


def build_backdrop(k):
    backdrop_cones(k, 107).finish('Backdrop_Cones')
    backdrop_rim(k).finish('Backdrop_Rim')
    backdrop_rim(k, plume=True).finish('Backdrop_Plume')


# ================================================================ the lava works
def kerbs(k, rnd, x0, x1, rails=True, ends=False):
    """the channel's two basalt kerbs (blocks of cut basalt, each a different few mm high) along x0..x1 at y = +-1.5,
    the lava bed between, and the guard rails on the kerbs"""
    for s in (-1, 1):
        n = max(1, int(round((x1 - x0) / 1.0)))
        w = (x1 - x0) / n
        for i in range(n):
            xa = x0 + i * w + 0.01
            xb = x0 + (i + 1) * w - 0.01
            k.rb(xa, xb, *sorted((s * 1.5, s * 1.04)), 0.0, KERB + 0.006 * (i % 3), BAS[(i + (s > 0)) % 3], ch=0.035)
        if rails:
            X.railing(k, [(x0 + 0.15, s * 1.28), (x1 - 0.15, s * 1.28)], RAIL - KERB, 'steelD', 'paintY', every=1.4, z0=KERB + 0.018, r=0.022,
                      foot=False)
    # the bed under the lava (seen at the edges): scorched rock, a step down from the kerb
    k.rb(x0, x1, -1.06, 1.06, 0.0, 0.2, 'crust', ch=0.02, seg=1, ink=False)


def crust(k, rnd, x0, x1, y0, y1, n, z=0.33):
    """floating crust plates on the lava: faceted dark slabs, each its own height"""
    for i in range(n):
        x = rnd.uniform(x0, x1)
        y = rnd.uniform(y0, y1)
        r = rnd.uniform(0.12, 0.3)
        pts = []
        for j in range(7):
            a = j / 7 * 2 * math.pi + rnd.uniform(-0.2, 0.2)
            q = r * rnd.uniform(0.7, 1.1)
            pts.append((x + math.cos(a) * q, y + math.sin(a) * q * 0.8, z + 0.006 * (i % 5)))
            pts.append((x + math.cos(a) * q * 0.8, y + math.sin(a) * q * 0.64, z + 0.05 + 0.006 * (i % 5)))
        k.hull(pts, lambda f: 'crustR' if f.normal.z > 0.6 else 'crust', ink=False)


def lava_surface(k, rnd, x0, x1, y0, y1, z=0.3, hot=True, blobn=26):
    """the molten surface for a glow piece: a dark-orange bed, the hot braided core, bright cracks"""
    k.rb(x0, x1, y0, y1, z - 0.04, z, 'lavaD', ch=0.005, seg=1, ink=False)
    core = []
    n = max(2, int((x1 - x0) / 0.5))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        core.append((x, (y0 + y1) / 2 + 0.25 * math.sin(i * 1.3) * (y1 - y0) / 2.2 + (y1 - y0) * 0.16))
    for i in range(n, -1, -1):
        x = x0 + (x1 - x0) * i / n
        core.append((x, (y0 + y1) / 2 + 0.25 * math.sin(i * 1.3 + 0.8) * (y1 - y0) / 2.2 - (y1 - y0) * 0.16))
    k.plate(core, z, z + 0.01, 'lava', ink=False)
    import upgrade_shapes_e as UE
    n = max(2, int((x1 - x0) / 0.8))
    for i in range(n):
        x = x0 + (x1 - x0) * (i + rnd.uniform(0.3, 0.7)) / n
        y = (y0 + y1) / 2 + rnd.uniform(-0.25, 0.25) * (y1 - y0) / 2
        UE.blob(k, rnd, (x, y, z - 0.02), (y1 - y0) * 0.22, 'lava' if i % 2 else 'lavaD', n=blobn, squash=(1.6, 0.9, 0.18), jag=0.1, ink=False)
    if hot:
        marks = []
        for i in range(int((x1 - x0) * 1.5)):
            x = rnd.uniform(x0 + 0.1, x1 - 0.3)
            y = rnd.uniform(y0 + 0.2, y1 - 0.2)
            marks.append([(x, y, z + 0.014), (x + 0.22, y + 0.04, z + 0.014), (x + 0.2, y + 0.07, z + 0.014), (x - 0.02, y + 0.03, z + 0.014)])
        k.polys(marks, 'lavaHot', (0, 0, 1))


def channel(k, ao):
    """Lava [4, 3]: a straight run of the channel (east-west): basalt kerbs with yellow guard rails, crust plates
    drifting on the lava (the lava itself is the glow companion Lava_Glow)"""
    k.begin()
    rnd = random.Random(41)
    kerbs(k, rnd, -2.0, 2.0)
    crust(k, rnd, -1.8, 1.8, -0.75, 0.75, 6)
    k.col(-2.0, 2.0, -1.5, 1.5, 0.0, RAIL + 0.03)
    k.finish('Lava', ao=ao)
    k.begin()
    lava_surface(k, rnd, -2.0, 2.0, -1.04, 1.04)
    k.glow('Lava_Glow')


def bridge(k, ao):
    """Bridge [4, 7]: a steel footbridge over the channel (north-south): four steps up each side (walkable), a
    chequer-plate deck at 1.4 m on two box girders, hand rails both sides, the channel running on underneath"""
    k.begin()
    rnd = random.Random(43)
    kerbs(k, rnd, -2.0, -0.95, rails=False)
    kerbs(k, rnd, 0.95, 2.0, rails=False)
    k.rb(-0.95, 0.95, -1.06, 1.06, 0.0, 0.2, 'crust', ch=0.02, seg=1, ink=False)
    for s in (-1, 1):
        k.rb(-0.95, 0.95, *sorted((s * 1.5, s * 1.04)), 0.0, KERB, 'basaltB', ch=0.035)
    crust(k, rnd, -1.8, 1.8, -0.7, 0.7, 5)
    DZ = 1.4
    for s in (-1, 1):
        X.stairs(k, -0.85, 0.85, s * 3.5, s * 1.5, DZ, 4, 'steel', 'steelD', nose='paintY')
    k.wcol(-0.85, 0.85, -1.5, 1.5, 0.0, DZ)
    k.rb(-0.85, 0.85, -1.52, 1.52, DZ - 0.06, DZ, 'steel', ch=0.01)
    for i in range(9):
        y = -1.4 + i * 0.35
        k.rb(-0.8, 0.8, y - 0.012, y + 0.012, DZ - 0.002, DZ + 0.006, 'steelD', ch=0.002, seg=1, ink=False)
    for x in (-0.82, 0.82):
        k.rb(x - 0.06, x + 0.06, -1.6, 1.6, DZ - 0.42, DZ - 0.06, 'paintK', ch=0.01)
        k.rb(x - 0.12, x + 0.12, -1.52, -1.4, 0.0, DZ - 0.42, 'steelD', ch=0.01)
        k.rb(x - 0.12, x + 0.12, 1.4, 1.52, 0.0, DZ - 0.42, 'steelD', ch=0.01)
        rail = [(x, -3.3, 0.35 + 1.0), (x, -1.5, DZ + 1.0), (x, 1.5, DZ + 1.0), (x, 3.3, 0.35 + 1.0)]
        k.tube(rail, 0.026, 'paintY', seg=8)
        k.tube([(p[0], p[1], p[2] - 0.5) for p in rail], 0.018, 'paintY', seg=6, ink=False)
        for (y, zb) in ((-3.3, 0.35), (-1.5, DZ), (1.5, DZ), (3.3, 0.35)):
            k.cylr(x, y, zb - 0.01, 0.022, 1.02, 'steelD', seg=8)
    k.col(-2.0, -0.9, -1.5, 1.5, 0.0, RAIL + 0.03)
    k.col(0.9, 2.0, -1.5, 1.5, 0.0, RAIL + 0.03)
    k.finish('Bridge', ao=ao)
    k.begin()
    lava_surface(k, rnd, -2.0, 2.0, -1.04, 1.04)
    k.glow('Bridge_Glow')


def sluice(k, ao):
    """Sluice [4, 3]: the channel's east end: the lava runs under a riveted steel sluice house (a gate on screw jacks
    with a hand wheel, gauges) into a grated drain and down a pipe into the rock"""
    k.begin()
    rnd = random.Random(47)
    kerbs(k, rnd, -2.0, 0.2)
    crust(k, rnd, -1.8, 0.0, -0.7, 0.7, 3)
    # the house: a steel box over the east end with a door, the gate frame on the west face
    k.rb(0.2, 1.95, -1.5, 1.5, 0.0, 2.4, 'steel', ch=0.03)
    k.rb(0.12, 2.03, -1.58, 1.58, 2.4, 2.56, 'steelD', ch=0.02)
    for z in (0.6, 1.2, 1.8):
        k.rb(1.95 - EMB, 1.99, -1.4, 1.4, z, z + 0.06, 'steelD', ch=0.005, seg=1, ink=False)
    k.push(0.2, 0, -90)
    X.hazard(k, -1.45, 1.45, 1.98, 2.3, 0.0, 'paintY', 'paintK')
    k.pop()
    X.gauge(k, 0.75, 1.5, -1.5, 0.11, 'brass', 'paper', 'red')
    X.gauge(k, 1.4, 1.5, -1.5, 0.11, 'brass', 'paper', 'red')
    # the gate: a heavy plate lifted on two screw spindles, the hand wheel on top
    k.rb(-0.12, 0.17, -1.02, 1.02, 0.55, 1.8, 'heatB', ch=0.02)
    for y in (-0.7, 0.7):
        k.cylr(0.04, y, 1.8, 0.035, 1.3, 'steel', seg=8)
    k.rb(-0.12, 0.17, -0.9, 0.9, 3.0, 3.16, 'steelD', ch=0.015)
    X.valve_wheel(k, 0.04, 0.0, 3.32, 0.32, 'red', hub='steelD', face='up', spokes=5)
    k.cylr(0.04, 0.0, 3.1, 0.04, 0.22, 'steel', seg=8)
    # the drain pipe going down into the rock on the east side
    k.col(-2.0, 0.2, -1.5, 1.5, 0.0, RAIL + 0.03)
    k.col(0.2, 2.0, -1.55, 1.55, 0.0, 2.56)
    k.finish('Sluice', ao=ao)
    k.begin()
    lava_surface(k, rnd, -2.0, 0.25, -1.04, 1.04)
    k.glow('Sluice_Glow')


def spring(k, ao):
    """Spring [4, 5]: where the lava wells up: a heaped mound of spatter and basalt blocks split by a fissure, the
    channel's kerbs starting out of it to the east"""
    k.begin()
    rnd = random.Random(53)
    kerbs(k, rnd, 0.6, 2.0)
    import upgrade_shapes_e as UE
    for i, (x, y, rx, ry, h) in enumerate(((-1.0, 1.4, 1.0, 0.85, 1.5), (-1.2, -1.4, 0.9, 0.85, 1.3), (0.4, 1.75, 0.6, 0.45, 0.8),
                                          (0.4, -1.8, 0.6, 0.42, 0.7))):
        X.crag(k, rnd, (x, y, -0.03 - 0.007 * i), rx, ry, h, ('crustR', 'crust', 'basaltC'), rings=5, n=12)
    for i in range(5):
        a = i / 5 * math.pi * 1.4 - 0.7
        column(k, -1.75 + math.cos(a) * 0.2, math.sin(a) * 1.9, 0.0, 1.0 + rnd.uniform(0, 1.6), 0.24, rnd, bevel=True)
    crust(k, rnd, -0.8, 1.8, -0.6, 0.6, 4)
    k.col(-2.0, 0.6, -2.3, 2.3, 0.0, 1.6)
    k.col(0.6, 2.0, -1.5, 1.5, 0.0, RAIL + 0.03)
    k.finish('Spring', ao=ao)
    k.begin()
    lava_surface(k, rnd, -1.2, 2.0, -1.04, 1.04)
    k.plate(X.circ(-0.95, 0.0, 0.62, n=24, sx=0.9, bump=0.12, nb=5), 0.34, 0.36, 'lavaHot', ink=False)
    for i in range(6):
        N.rock(k, rnd, (-1.1 + rnd.uniform(-0.3, 0.3), rnd.uniform(-0.4, 0.4), 0.5 + i * 0.12), 0.06, 0.05, 0.08, 'lava', n=5, top=1, ink=False)
    k.glow('Spring_Glow')


def pool(k, ao):
    """Pool [4, 4]: a crusted lava pool in a ring of cut basalt blocks, a steel rail round it, a sampling stand with a
    long-handled ladle hanging on it"""
    k.begin()
    rnd = random.Random(59)
    n = 12
    for i in range(n):
        a = (i + 0.47) / n * 2 * math.pi
        L = 2 * math.pi * 1.58 / n - 0.03
        k.rbr(math.cos(a) * 1.59, math.sin(a) * 1.59, (KERB + 0.008 * (i % 3)) / 2, L, 0.46, KERB + 0.008 * (i % 3), BAS[i % 3],
              rot=(0, 0, math.degrees(a) + 90), ch=0.035, seg=1)
    k.cylr(0.0, 0.0, 0.0, 1.38, 0.2, 'crust', seg=16, ink=False)
    crust(k, rnd, -0.9, 0.9, -0.9, 0.9, 3)
    ring = [(math.cos(i / 10 * 2 * math.pi) * 1.62, math.sin(i / 10 * 2 * math.pi) * 1.62) for i in range(11)]
    X.railing(k, ring, RAIL - KERB, 'steelD', 'paintY', every=1.7, z0=KERB + 0.02, r=0.02, foot=True)
    k.tube([(1.7, 1.0, KERB), (1.7, 1.0, 2.0), (0.9, 0.5, 2.1)], 0.03, 'steelD', seg=6)
    k.tube([(0.95, 0.5, 2.06), (0.6, 0.3, 0.9)], 0.014, 'steel', seg=5)
    k.lathe([(0.0, 0.0), (0.09, 0.02), (0.12, 0.1), (0.11, 0.12), (0.0, 0.03)], 'heatB', seg=10, x=0.58, y=0.29, z=0.78)
    k.col(-1.85, 1.85, -1.85, 1.85, 0.0, RAIL + 0.03)
    k.finish('Pool', ao=ao)
    k.begin()
    disc = X.circ(0.0, 0.0, 1.36, n=24)
    k.plate(disc, 0.27, 0.3, 'lavaD', ink=False)
    k.plate(X.circ(0.1, -0.1, 0.85, n=24, bump=0.12, nb=5), 0.3, 0.31, 'lava', ink=False)
    k.plate(X.circ(0.15, -0.15, 0.4, n=24, bump=0.2, nb=4), 0.31, 0.32, 'lavaHot', ink=False)
    k.glow('Pool_Glow')


# ================================================================ the cinder cone (landmark, zone 1)
def cone(k, ao):
    """Landmark_Cone [12, 9]: a cinder cone 7 m high with a glowing crater, breached on the east where the lava pours
    out into the channel; the robots' tapping deck on its south flank (stairs from the west, walkable at 2.8 m), a
    tapping lance on a boom, a pump skid, pipe runs"""
    k.begin()
    rnd = random.Random(61)
    RINGS = ((0.0, 5.7, 4.0), (0.7, 5.2, 3.7), (1.6, 4.5, 3.25), (2.6, 3.8, 2.85), (3.6, 3.15, 2.45), (4.6, 2.6, 2.05), (5.6, 2.15, 1.75),
             (6.5, 1.9, 1.6), (6.75, 1.72, 1.46), (6.3, 1.42, 1.2), (5.4, 1.12, 0.96))
    rings = []
    for j, (z, rx, ry) in enumerate(RINGS):
        pts = []
        for i in range(20):
            a = i / 20 * 2 * math.pi
            q = 1.0 + (rnd.uniform(-0.08, 0.08) if j < 7 else rnd.uniform(-0.03, 0.03))
            x, y = math.cos(a) * rx * q - 0.6, math.sin(a) * ry * q + 0.4
            if j < 8 and (abs(a) < 0.45 or abs(a - 2 * math.pi) < 0.45):   # the breach: pull the east flank in, a gully
                y *= 0.72
            pts.append((x, y))
        rings.append((z, pts))
    tone = {}

    def cone_col(zm, i):
        if zm > 6.2 and i >= 0:
            return 'crustR' if zm < 6.6 else 'sulfurD'
        key = (int(zm / 0.9), i)
        if key not in tone:
            r = rnd.random()
            tone[key] = 'scoria' if zm < 1.2 and r < 0.6 else ('scoriaD' if r < 0.3 else ('ash' if r < 0.75 else 'crustR'))
        return tone[key]
    N.loft_rings(k, rings, cone_col, cap_top=False, by_col=True)
    # spatter blocks, sulfur at the rim, frozen lobes of old lava round the foot
    for j in range(16):
        a = rnd.uniform(0.6, 3.5) if j % 2 else rnd.uniform(5.3, 2 * math.pi - 0.6)
        t = rnd.uniform(0.05, 0.85)
        z = 6.5 * t
        rx = 5.7 + (1.9 - 5.7) * t
        ry = 4.0 + (1.6 - 4.0) * t
        N.rock(k, rnd, (math.cos(a) * rx * 0.97 - 0.6, math.sin(a) * ry * 0.97 + 0.4, z - 0.12), rnd.uniform(0.18, 0.34), rnd.uniform(0.15, 0.28),
               rnd.uniform(0.18, 0.32), ('ash', 'scoriaD', 'basaltC') if j % 3 else ('crustR', 'crust', 'basaltC'), n=10, top=5, ink=j % 2 == 0)
    for j in range(7):
        a = j / 7 * 2 * math.pi + 0.9
        N.rock(k, rnd, (math.cos(a) * 1.82 - 0.6, math.sin(a) * 1.52 + 0.4, 6.58 + 0.01 * j), 0.12, 0.09, 0.14, ('sulfur', 'sulfurD', 'sulfurD'), n=6, top=2,
               ink=j % 2 == 0)
    for j, a in enumerate((1.2, 2.0, 2.8, 3.4)):
        N.rock(k, rnd, (math.cos(a) * 5.0 - 0.6, math.sin(a) * 3.6 + 0.4, -0.05 - 0.01 * j), 1.5, 0.9, 0.38, ('crust', 'crustR', 'crust'), n=10, top=4)
    # the breach gully: a trough down the east flank to the channel, its kerbs matching the channel's
    for s in (-1, 1):
        k.rb(3.6, 6.0, *sorted((s * 1.5, s * 1.04)), 0.0, KERB, 'basaltB', ch=0.035)
        X.railing(k, [(3.8, s * 1.28), (5.88, s * 1.28)], RAIL - KERB, 'steelD', 'paintY', every=1.0, z0=KERB + 0.018, r=0.022)
        X.crag(k, random.Random(70 + s), (2.4, s * 1.45, -0.04 - 0.01 * (s > 0)), 1.0, 0.32, 1.4, ('ash', 'scoriaD', 'basaltC'), rings=4, n=10)
    k.rb(1.0, 6.0, -1.06, 1.06, 0.0, 0.2, 'crust', ch=0.02, seg=1, ink=False)
    crust(k, rnd, 3.8, 5.8, -0.7, 0.7, 3)
    # volcanic bombs and spatter round the foot
    for (x, y) in ((-5.8, 2.6), (-4.2, -3.6), (1.6, 4.0), (4.8, 3.2), (5.6, -3.4)):
        N.rock(k, rnd, (x, y, -0.04), rnd.uniform(0.3, 0.55), rnd.uniform(0.25, 0.4), rnd.uniform(0.3, 0.5), ('ash', 'scoriaD', 'basaltC'), n=8, top=3)
    k.col(-5.4, 3.6, -2.3, 3.8, 0.0, 6.5)
    k.col(3.6, 6.0, -1.5, 1.5, 0.0, RAIL + 0.03)
    k.finish('Landmark_Cone', ao=ao)

    # the tapping deck (a separate piece placed with the cone)
    k.begin()
    DZ = 2.8
    _xstairs(k, -6.0, -2.0, -4.4, -2.9, DZ, 8)
    k.wcol(-2.0, 2.6, -4.4, -2.5, 0.0, DZ)
    k.rb(-2.0, 2.6, -4.42, -2.48, DZ - 0.08, DZ, 'steel', ch=0.012)
    for x in (-1.9, 0.3, 2.5):
        for y in (-4.32, -2.6):
            X.ibeam(k, 0.0, DZ - 0.1, x, y, 0.14, 0.16, 'paintK', axis='z')
    k.rb(-1.98, 2.58, -4.46, -4.3, DZ - 0.42, DZ - 0.08, 'paintK', ch=0.01)
    X.railing(k, [(-1.94, -4.38), (2.56, -4.38), (2.56, -2.55)], 1.05, 'steelD', 'paintY', every=1.1, z0=DZ, kick='paintK')
    # the tapping lance: a slewing post on the deck, a boom reaching over the rim, the lance and its hose
    k.cylr(1.4, -3.2, DZ - 0.02, 0.22, 0.52, 'steelD', seg=12, ch=0.03)
    k.cylr(1.4, -3.2, DZ + 0.5, 0.14, 1.4, 'paintO', seg=12, ch=0.02)
    k.rbr(0.7, -1.9, DZ + 2.4, 3.6, 0.22, 0.26, 'paintO', rot=(0, -14, 118), ch=0.03)
    k.tube([(0.0, -0.6, DZ + 2.9), (-0.2, -0.2, DZ + 1.4), (-0.3, 0.1, DZ + 0.9)], 0.05, 'heatB', seg=8)
    k.tube([(1.4, -3.2, DZ + 1.7), (0.6, -2.2, DZ + 2.0), (-0.1, -0.5, DZ + 2.8)], 0.03, 'hose', seg=6, ink=False)
    k.rb(1.1, 1.7, -3.5, -2.9, DZ + 1.6, DZ + 2.0, 'steel', ch=0.03)
    # the pump skid on the deck: a motor, a pump body, a gauge board
    k.rb(-1.6, -0.2, -4.2, -3.3, DZ + 0.006, DZ + 0.12, 'steelD', ch=0.012)
    k.lathe([(0.0, 0.0), (0.26, 0.0), (0.28, 0.05), (0.28, 0.6), (0.24, 0.66), (0.0, 0.66)], 'paintO', seg=14, x=-1.2, y=-3.75, z=DZ + 0.36,
            rot=(0, 90, 0), rib=(10, 0.05))
    k.lathe([(0.0, 0.0), (0.3, 0.0), (0.32, 0.04), (0.32, 0.3), (0.0, 0.3)], 'steel', seg=14, x=-0.5, y=-3.75, z=DZ + 0.12)
    k.tube([(-0.5, -3.75, DZ + 0.42), (-0.5, -3.75, DZ + 0.8), (-0.2, -3.4, DZ + 1.0), (0.4, -2.8, DZ + 1.0)], 0.07, 'steelD', seg=8)
    k.rb(-1.9, -1.4, -4.3, -4.18, DZ + 0.3, DZ + 1.1, 'steel', ch=0.01)
    X.gauge(k, -1.78, DZ + 0.85, -4.3, 0.08, 'brass', 'paper', 'red')
    X.gauge(k, -1.52, DZ + 0.85, -4.3, 0.08, 'brass', 'paper', 'red')
    k.text('TAP 2', 0.1, -1.65, -4.31, DZ + 0.42, 'paintY', face='y-', font='display', maxw=0.4)
    k.finish('Landmark_ConeDeck', ao=ao)

    k.begin()
    k.plate([(math.cos(i / 20 * 2 * math.pi) * 1.15 - 0.6, math.sin(i / 20 * 2 * math.pi) * 1.0 + 0.4) for i in range(20)], 5.38, 5.42, 'lava', ink=False)
    k.plate([(math.cos(i / 12 * 2 * math.pi) * 0.6 - 0.5, math.sin(i / 12 * 2 * math.pi) * 0.5 + 0.35) for i in range(12)], 5.42, 5.425, 'lavaHot',
            ink=False)
    for i in range(7):
        a = rnd.uniform(0, 2 * math.pi)
        N.rock(k, rnd, (-0.6 + math.cos(a) * 0.5, 0.4 + math.sin(a) * 0.4, 5.9 + i * 0.25), 0.08, 0.07, 0.1, 'lavaHot' if i % 2 else 'lava', n=5, top=1,
               ink=False)
    # the pour down the breach: a sloping tongue from the crater lip to the channel
    for (wid, dz, col) in ((1.0, 0.0, 'lava'), (0.4, 0.03, 'lavaHot')):
        rows = []
        for i in range(13):
            t = i / 12
            x = 1.0 + 2.6 * t
            z = 4.6 - 4.2 * (t ** 0.8) + dz
            hw = (0.55 + 0.4 * t) * wid + 0.04 * math.sin(i * 2.1)
            rows.append(((x, -hw, z), (x, hw, z)))
        for (a, b), (c, d) in zip(rows, rows[1:]):
            k.poly([a, b, d, c], col, (0.6, 0, 0.8))
    lava_surface(k, rnd, 3.6, 6.0, -1.04, 1.04)
    k.glow('Cone_Glow')


def _xstairs(k, x0, x1, y0, y1, zt, n):
    """a flight rising along +X from x0 (floor) to x1 at zt, y0..y1 wide, with stringers and rails"""
    run = (x1 - x0) / n
    rise = zt / n
    for i in range(n):
        xa, xb = x0 + i * run, x0 + (i + 1) * run
        z = (i + 1) * rise
        k.rb(xa, xb, y0 + 0.04, y1 - 0.04, max(0.0, z - 0.06), z, 'steel', ch=0.01)
        k.rb(xa - 0.012, xa + 0.012, y0 + 0.06, y1 - 0.06, z - 0.03, z + 0.004, 'paintY', ch=0.003, seg=1, ink=False)
        k.wcol(xa, xb, y0, y1, 0.0, z)
    for y in (y0 - 0.02, y1 - 0.02):
        N.side_poly(k, [(x0, 0.0), (x0 + run, 0.0), (x1, zt - rise), (x1, zt + 0.06), (x1 - run * 0.3, zt + 0.06), (x0, rise + 0.06)], y, y + 0.04,
                    'steelD')
    for y in (y0 + 0.02, y1 - 0.02):
        rail = [(x0 + 0.1, y, 1.0 + rise), (x1, y, zt + 1.0)]
        k.tube(rail, 0.026, 'paintY', seg=8)
        for x in (x0 + 0.1, (x0 + x1) / 2, x1 - 0.05):
            zb = rise * max(1, math.ceil((x - x0) / run))
            k.cylr(x, y, zb - 0.01, 0.022, 1.0 + (x - x0) / (x1 - x0) * (zt - rise) + rise - zb + 0.01, 'steelD', seg=8)


# ================================================================ rock props
def columns(k, ao):
    """Columns_A / _B [2, 2]: an outcrop of broken lava rock (cover): a broad heap of layered flow rock, its sheets
    stepping back as it rises, a jagged block standing on it, scoria and clinker at its foot (never an upright slab)"""
    import vfg_world as V
    for name, seed in (('Columns_A', 71), ('Columns_B', 73)):
        k.begin()
        rnd = random.Random(seed)
        top = rnd.uniform(1.9, 2.15)
        # the heap: three flow sheets, each smaller and turned a little, their edges broken
        for j, (r, z0, h, c) in enumerate(((0.86, -0.06, 0.62, ('ash', 'basaltB', 'basaltC')), (0.7, 0.5, 0.55, ('scoriaD', 'basaltA', 'basaltC')),
                                          (0.5, 0.98, 0.5, ('crust', 'crustR', 'basaltC')))):
            X.crag(k, rnd, (rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1), z0), r, r * rnd.uniform(0.8, 0.95), h, c, rings=3, n=9, ink=j == 0)
        # the jagged block on top (a different lean on each)
        X.crag(k, rnd, (rnd.uniform(-0.25, 0.1), rnd.uniform(-0.15, 0.2), 1.3), 0.34, 0.28, top - 1.3, ('basaltT', 'basaltB', 'basaltC'), rings=4, n=8)
        X.crag(k, rnd, (0.55, -0.45, -0.08), 0.32, 0.28, 0.55, ('scoria', 'scoriaD', 'basaltC'), rings=3, n=7, ink=False)
        V.scoria_drift(k, rnd, -0.95, 0.95, -0.98, -0.7, 6)
        k.col(-0.82, 0.82, -0.82, 0.82, 0.0, 2.2)
        k.finish(name, ao=ao)


def bombs(k, ao):
    """Bomb_A / _B: volcanic bombs: spindle-shaped blocks of lava that cooled in flight, a cracked breadcrust skin"""
    for name, seed, s in (('Bomb_A', 81, 1.0), ('Bomb_B', 83, 0.8)):
        k.begin()
        rnd = random.Random(seed)
        pts = []
        for j, (t, r) in enumerate(((-1.0, 0.05), (-0.7, 0.32), (-0.3, 0.46), (0.1, 0.48), (0.5, 0.38), (0.85, 0.18), (1.0, 0.05))):
            for i in range(8):
                a = i / 8 * 2 * math.pi + j * 0.3
                q = r * rnd.uniform(0.85, 1.12)
                pts.append((t * 0.62 * s, math.cos(a) * q * s, 0.42 * s + math.sin(a) * q * s * 0.85))
        k.push(0, 0, rnd.uniform(0, 180))
        k.hull(pts, lambda f: 'crustR' if f.normal.z > 0.5 else ('basaltC' if f.normal.z < -0.3 else 'crust'))
        cracks = []
        for i in range(5):
            x = rnd.uniform(-0.35, 0.35) * s
            cracks.append([(x - 0.06, -0.03, 0.83 * s), (x + 0.06, -0.01, 0.83 * s), (x + 0.04, 0.03, 0.83 * s), (x - 0.05, 0.02, 0.83 * s)])
        k.pop()
        N.rock(k, rnd, (0.55 * s, 0.35 * s, -0.03), 0.16 * s, 0.13 * s, 0.14 * s, ('ash', 'basaltB', 'basaltC'), n=6, top=2)
        k.col(-0.5 * s, 0.5 * s, -0.5 * s, 0.5 * s, 0.0, 0.85 * s)
        k.finish(name, ao=ao)


def fumarole(k, ao):
    """Fumarole [2, 2]: a vent in a ring of altered rock, crusted with sulfur crystals, a ring of yellow stain"""
    k.begin()
    rnd = random.Random(87)
    k.lathe([(0.0, 0.0), (0.95, 0.0), (0.85, 0.18), (0.55, 0.42), (0.36, 0.48), (0.28, 0.36), (0.0, 0.34)],
            lambda i: 'ash' if i == 0 else ('sulfurD' if i in (2, 3) else 'sulfur'), seg=14, rib=(7, 0.08))
    for i in range(9):
        a = i / 9 * 2 * math.pi + rnd.uniform(-0.2, 0.2)
        r = rnd.uniform(0.38, 0.62)
        N.rock(k, rnd, (math.cos(a) * r, math.sin(a) * r, 0.25 + rnd.uniform(0, 0.12)), 0.08, 0.06, rnd.uniform(0.12, 0.2), ('sulfur', 'sulfurD', 'sulfurD'),
               n=5, top=1, ink=i % 3 == 0)
    for i in range(4):
        a = i / 4 * 2 * math.pi + 0.5
        N.rock(k, rnd, (math.cos(a) * 0.88, math.sin(a) * 0.88, -0.03), 0.22, 0.18, 0.24, ('ash', 'scoriaD', 'basaltC'), n=7, top=2)
    k.col(-0.8, 0.8, -0.8, 0.8, 0.0, 0.5)
    k.finish('Fumarole', ao=ao)


def build(k, ao):
    gate(k, ao)
    hatch(k, ao)
    stand(k, ao)
    channel(k, ao)
    bridge(k, ao)
    sluice(k, ao)
    spring(k, ao)
    pool(k, ao)
    cone(k, ao)
    columns(k, ao)
    bombs(k, ao)
    fumarole(k, ao)
