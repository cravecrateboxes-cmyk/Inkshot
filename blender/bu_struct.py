"""kit-bayou structure: the swamp edge (1 m modules facing -Y: bald cypress trunks with buttressed feet and knees,
palmetto and fern undergrowth, lobed canopy clumps and hanging Spanish moss in three variants, a reed-bank variant
and a plank-fence variant by the gates), corner clumps, the camp gate, the trail edge, the trapdoor hatch, the stand,
boardwalk rails and posts, steps up to the boardwalks, plank decking, the water surface tiles with lily pads, and the
mud bank lip round the water (see bu_base.py)."""
import math

import nk_lib as N
from nk_lib import obox, frame_board, shape, circ
from bu_base import kit, H, DECK, SINK, WATER

TAU = N.TAU
YF = -0.5
FC = N.leafcol('leafL', 'leaf', 'leafD')
MOSS = N.leafcol('moss', 'moss', 'mossD')


def moss_strand(k, rnd, x, y, z, length):
    """a hank of Spanish moss hanging from a limb: two or three thin tapering hulls, grey-green"""
    for i in range(2):
        dx, dy = rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12)
        L = length * rnd.uniform(0.6, 1.0)
        k.hull([(x + dx + 0.05, y + dy, z), (x + dx - 0.05, y + dy, z), (x + dx, y + dy + 0.05, z), (x + dx, y + dy - 0.05, z),
                (x + dx * 1.3, y + dy * 1.3, z - L)], MOSS, ink=False)


def cypress_trunk(k, rnd, x, y, h, r, knees=2, lean=(0.0, 0.0), ink=True):
    """a bald cypress: the flared, fluted foot (a buttress hull with deep ribs), a trunk in two tapering lengths that
    leans and kinks (lean: the top's offset), knees poking up round it out of the water or mud; returns the top"""
    pts = []
    nf = 9
    for i in range(nf):
        a = i / nf * TAU + rnd.uniform(-0.2, 0.2)
        rr = r * (2.5 if i % 2 else 1.5) * rnd.uniform(0.85, 1.15)
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr, -0.05))
        pts.append((x + math.cos(a) * r * (1.45 if i % 2 else 1.15), y + math.sin(a) * r * (1.45 if i % 2 else 1.15), 0.7))
    pts += [(x + math.cos(a) * r * 1.05, y + math.sin(a) * r * 1.05, 1.4) for a in [i / 7 * TAU for i in range(7)]]
    k.hull(pts, lambda f: 'barkL' if f.normal.x - f.normal.y > 0.3 else ('barkD' if f.normal.z < -0.2 else 'bark'), ink=ink)
    mid = (x + lean[0] * 0.35 + rnd.uniform(-0.12, 0.12), y + lean[1] * 0.35 + rnd.uniform(-0.12, 0.12), h * 0.5)
    top = (x + lean[0], y + lean[1], h)
    N.U.limb(k, (x, y, 1.2), mid, r * 1.0, r * 0.75, lambda f: 'bark' if f.normal.x - f.normal.y > -0.2 else 'barkD', seg=7, ink=ink)
    N.U.limb(k, mid, top, r * 0.75, r * 0.4, lambda f: 'bark' if f.normal.x - f.normal.y > -0.2 else 'barkD', seg=6, ink=ink)
    for i in range(knees):
        a = rnd.uniform(0, TAU)
        d = r * 3.2 + rnd.uniform(0.0, 0.6)
        kx, ky = x + math.cos(a) * d, y + math.sin(a) * d
        hk = 0.3 + rnd.uniform(0, 0.35)
        k.hull([(kx + 0.09, ky, -0.05), (kx - 0.08, ky + 0.02, -0.05), (kx, ky + 0.09, -0.05), (kx + 0.01, ky - 0.08, -0.05),
                (kx + 0.03, ky + 0.01, hk * 0.6), (kx + 0.01, ky, hk)], 'barkL', ink=False)
    return top, mid


def canopy(k, rnd, x, y, z, spread, n=3, lobes=3, ink=True, tiers=1):
    """the cypress crown: tiers of limbs reaching out and up from the trunk, each ending in a flat lobed pad of
    foliage (no two at one height or size), Spanish moss hanging in strands under the limbs"""
    for t in range(tiers):
        zt = z - t * spread * 0.55
        m = n if t == 0 else max(1, n - 1)
        a0 = rnd.uniform(0, TAU)
        for i in range(m):
            a = a0 + i / m * TAU + rnd.uniform(-0.5, 0.5)
            reach = spread * rnd.uniform(0.7, 1.15) * (1.0 + 0.25 * t)
            ex, ey = x + math.cos(a) * reach, y + math.sin(a) * reach
            ez = zt + rnd.uniform(-0.5, 0.4)
            N.U.limb(k, (x, y, zt - 0.9), (ex, ey, ez), 0.1, 0.045, 'bark', seg=5, ink=ink)
            N.clump(k, rnd, (ex, ey, ez + 0.15), spread * rnd.uniform(0.42, 0.62), FC, lobes=lobes, n=8 if ink else 7, flat=rnd.uniform(0.38, 0.55), ink=ink)
            moss_strand(k, rnd, (x + ex) / 2, (y + ey) / 2, (zt - 0.9 + ez) / 2, rnd.uniform(1.0, 1.8))
    N.clump(k, rnd, (x, y, z + 0.4), spread * 0.5, FC, lobes=lobes, n=8 if ink else 7, flat=0.5, ink=ink)


def palmetto(k, rnd, x, y, s=1.0):
    """a dwarf palmetto: a fan of stiff blades from a low crown"""
    for i in range(7):
        a = i / 7 * TAU + rnd.uniform(-0.2, 0.2)
        L = s * rnd.uniform(0.7, 1.0)
        tip = (x + math.cos(a) * L, y + math.sin(a) * L, 0.35 * s + rnd.uniform(0.0, 0.3))
        n = (-math.sin(a) * 0.14 * s, math.cos(a) * 0.14 * s)
        k.hull([(x, y, 0.05), (tip[0] + n[0], tip[1] + n[1], tip[2]), (tip[0] - n[0], tip[1] - n[1], tip[2]), (tip[0] * 1.0 + 0.0, tip[1], tip[2] + 0.02)],
               'leafL' if i % 2 else 'leaf', ink=False)


def reeds(k, rnd, x0, x1, y0, y1, n=12, cattails=True):
    for i in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        h = rnd.uniform(0.9, 1.6)
        lean = (rnd.uniform(-0.15, 0.15), rnd.uniform(-0.15, 0.15))
        k.hull([(x - 0.012, y, 0.0), (x + 0.012, y, 0.0), (x, y + 0.012, 0.0), (x + lean[0], y + lean[1], h)], 'reed' if i % 3 else 'grassB', ink=False)
        if cattails and i % 4 == 0:
            k.cylz(x + lean[0] * 0.85, y + lean[1] * 0.85, h * 0.8, h * 0.8 + 0.18, 0.022, 'cattail', seg=5, ink=False)


# ================================================================ the swamp edge
def edge(k, v):
    """one metre of the swamp edge: the mud and grass lip at the front, undergrowth, a cypress (or reeds, or a plank
    fence by the gates) and the canopy closing over it 6-9 m up"""
    rnd = N.seeded(100 + (v * 17 if isinstance(v, int) else len(v) * 31))
    k.bb(-0.5, 0.5, YF, 0.5, -0.05, 0.12, 'mud')
    N.grid_paint(k, -0.5, 0.5, YF + 0.004, 0.5, 0.125, 2, 3, lambda i, j, u, w: 'grassB' if (i + j) % 2 else 'grassD')
    if v == 'Fence':
        for x in (-0.45, 0.05):
            k.bb(x - 0.06, x + 0.06, YF + 0.05, YF + 0.17, 0.0, 1.6, 'pile')
        for z in (0.45, 1.25):
            k.bb(-0.5, 0.5, YF + 0.17, YF + 0.22, z - 0.07, z + 0.07, 'wood')
        for i in range(5):
            x = -0.42 + i * 0.2
            k.bb(x - 0.08, x + 0.08, YF + 0.22, YF + 0.26, 0.05 + 0.04 * (i % 2), 1.45 - 0.06 * (i % 3), 'woodD' if i % 2 else 'wood')
        reeds(k, rnd, -0.45, 0.45, 0.0, 0.45, n=8)
        k.cylz(0.1, 0.2, 0.0, 3.5, 0.12, 'pile', seg=7)
    elif v == 'Reeds':
        reeds(k, rnd, -0.48, 0.48, YF + 0.1, 0.45, n=14)
        palmetto(k, rnd, 0.1, 0.25, 0.8)
    elif v == 2:
        # undergrowth: two palmettos, a wax myrtle shrub, reeds at the water
        palmetto(k, rnd, -0.2, 0.1, 0.8)
        palmetto(k, rnd, 0.25, 0.3, 0.65)
        N.clump(k, rnd, (0.0, 0.35, 1.0), 0.55, FC, lobes=2, n=7, flat=0.7)
        reeds(k, rnd, -0.48, 0.48, YF + 0.05, YF + 0.35, n=8, cattails=False)
    elif v == 1:
        # a thicket: buttonbush and young willow clumps at two heights, fern at the foot
        N.clump(k, rnd, (-0.15, 0.3, 1.3), 0.6, FC, lobes=3, n=7, flat=0.75)
        N.clump(k, rnd, (0.25, 0.4, 2.3), 0.5, FC, lobes=2, n=7, flat=0.7)
        palmetto(k, rnd, 0.2, 0.0, 0.6)
        reeds(k, rnd, -0.48, 0.48, YF + 0.05, YF + 0.3, n=5, cattails=False)
    else:
        # a bald cypress set back in the thicket, leaning out over the water
        top, mid = cypress_trunk(k, rnd, 0.1, 0.25, 8.5, 0.2, knees=2, lean=(rnd.uniform(-0.5, 0.5), -0.7))
        canopy(k, rnd, top[0], top[1], top[2], 1.5, n=3, lobes=2, tiers=2)
        palmetto(k, rnd, -0.25, -0.05, 0.7)
        reeds(k, rnd, -0.48, 0.48, YF + 0.05, YF + 0.35, n=5, cattails=False)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, H)


def corner(k):
    rnd = N.seeded(77)
    k.bb(-0.5, 0.5, -0.5, 0.5, -0.05, 0.12, 'mud')
    cypress_trunk(k, rnd, 0.0, 0.0, 8.0, 0.24, knees=3)
    canopy(k, rnd, 0.0, 0.0, 8.2, 1.6, n=4)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, H)


# ================================================================ gate, trail edge, hatch, stand
def build_gate(pal, ao):
    """the camp gate: two cypress posts with a crossbeam, the FONTENOT LANDING board with a painted fish, a
    hanging lantern, crab floats strung on the posts; the shutter is a plank gate"""
    k = kit(pal).begin()
    for sx in (-1, 1):
        x = sx * 2.0
        k.cylz(x, 0, 0.0, 4.6, 0.22, 'pile', seg=8)
        k.bb(x - 0.5, x + 0.5, -0.5, 0.5, -0.05, 0.1, 'mud')
        for i in range(3):
            z = 1.2 + i * 0.7
            k.sph(x + sx * 0.0, -0.24, z, 0.11, ['signR', 'signW', 'paintC'][i], seg=(8, 5), ink=False)
        reeds(k, N.seeded(9 + sx), x - 0.45, x + 0.45, -0.45, 0.45, n=6)
    k.bb(-2.4, 2.4, -0.18, 0.18, 4.15, 4.5, 'wood')
    for sx in (-1, 1):
        obox(k, (sx * 2.0, 0, 3.5), (sx * 1.3, 0, 4.2), 0.12, 0.12, 'woodD')
    yb = frame_board(k, -1.7, 1.7, 4.6, 5.5, -0.06, 'signW', 'woodD', d=0.04, bw=0.06)
    k.text('FONTENOT LANDING', 0.3, 0.25, yb - 0.006, 4.75, 'signR', font='display', maxw=2.3)
    shape(k, [(-1.5, 5.2), (-1.0, 5.05), (-0.75, 5.2), (-1.0, 5.35)], 'signB', yb, lit='glassL', dark='hullG')
    shape(k, [(-1.62, 5.08), (-1.5, 5.2), (-1.62, 5.32)], 'signB', yb, lit='glassL', dark='hullG')
    shape(k, circ(-0.86, 5.23, 0.025, 6), 'iron', yb - 0.012, ink=None)
    for i in range(3):
        k.poly([(-1.3 + i * 0.1, yb - 0.012, 5.12), (-1.27 + i * 0.1, yb - 0.012, 5.12), (-1.25 + i * 0.1, yb - 0.012, 5.28), (-1.28 + i * 0.1, yb - 0.012, 5.28)], 'hullG', (0, -1, 0))
    k.tube((0.0, -0.18, 4.15), (0.0, -0.18, 3.75), 0.008, 'iron', seg=3, ink=False)
    k.cylz(0.0, -0.18, 3.45, 3.72, 0.08, 'lens', seg=6, ink=False)
    k.cylz(0.0, -0.18, 3.72, 3.8, 0.11, 'iron', seg=6, r2=0.03)
    k.cylz(0.0, -0.18, 3.38, 3.45, 0.09, 'iron', seg=6)
    k.col(-2.3, -1.7, -0.3, 0.3, 0.0, 4.6)
    k.col(1.7, 2.3, -0.3, 0.3, 0.0, 4.6)
    for sx in (-1, 1):
        k.col(min(sx * 1.5, sx * 2.5), max(sx * 1.5, sx * 2.5), -0.5, 0.5, 0.0, 1.0)
    k.finish('GateFrame', ao=ao)
    k = kit(pal).begin()
    for i in range(10):
        x = -1.35 + i * 0.3
        k.bb(x - 0.13, x + 0.13, -0.04, 0.04, 0.05 + 0.03 * (i % 2), 2.85 - 0.08 * (i % 3), 'wood' if i % 2 else 'woodD')
    for z in (0.5, 2.3):
        k.bb(-1.48, 1.48, -0.08, -0.04, z - 0.08, z + 0.08, 'woodS')
    obox(k, (-1.4, -0.06, 0.6), (1.4, -0.06, 2.2), 0.04, 0.14, 'woodS', up=(0, 1, 0))
    k.text('KEEP OUT', 0.24, 0.0, -0.105, 1.3, 'signR', font='display', maxw=1.6, shadow=None)
    obj = k.finish('GateShutter', ao=False, bevel=0.0)
    N.ib_lib.strip_hull(obj)
    from kit_base import shutter_hull
    shutter_hull(pal, obj, h=3.05, w=3.0, d=0.1)
    # the trail edge (1 m along Blender Y, inner face +X): a reed bank, undergrowth, a cypress now and then
    for name, v in (('TrailWall', 0), ('TrailWall_B', 1), ('TrailWall_C', 2)):
        k = kit(pal).begin()
        rnd = N.seeded(300 + v)
        k.bb(-0.25, 0.3, -0.5, 0.5, -0.05, 0.1, 'mud')
        reeds(k, rnd, -0.2, 0.25, -0.48, 0.48, n=10)
        palmetto(k, rnd, 0.0, 0.0, 0.7)
        if v == 1:
            cypress_trunk(k, rnd, -0.05, 0.0, 6.5, 0.17, knees=0)
            canopy(k, rnd, -0.05, 0.0, 6.6, 1.0, n=2)
        if v == 2:
            k.cylz(0.1, 0.1, 0.0, 1.3, 0.07, 'pile', seg=6)
            with k.at(0.17, 0.1, 0, 90):
                yb = frame_board(k, -0.32, 0.32, 0.85, 1.25, 0.0, 'signW', 'woodD', d=0.02, bw=0.03)
                k.text('NO WAKE', 0.13, 0.0, yb - 0.006, 0.97, 'signR', font='display', maxw=0.55)
        k.finish(name, ao=ao)
    # the exit hatch: an old storm-cellar trapdoor in a plank frame
    k = kit(pal).begin()
    k.cylz(0, 0, -0.02, 0.06, 1.25, 'mud', seg=16)
    k.bb(-0.95, 0.95, -0.95, 0.95, 0.04, 0.12, 'woodS')
    for i in range(6):
        x = -0.75 + i * 0.3
        k.bb(x - 0.14, x + 0.14, -0.8, 0.8, 0.12, 0.17, 'wood' if i % 2 else 'woodD')
    for y in (-0.5, 0.5):
        k.bb(-0.85, 0.85, y - 0.06, y + 0.06, 0.17, 0.2, 'iron', ink=False)
    k.tube((0.5, -0.7, 0.21), (0.5, -0.7, 0.3), 0.03, 'iron', seg=6)
    k.tube((0.35, -0.7, 0.3), (0.65, -0.7, 0.3), 0.02, 'iron', seg=6)
    k.finish('Hatch', ao=ao)
    k = kit(pal).begin()
    N.crate(k, -0.46, 0.46, -0.4, 0.4, 0.0, 0.5, 'wood', 'woodD', strap='iron', word='BAIT')
    k.col(-0.46, 0.46, -0.4, 0.4, 0.0, 0.5)
    k.finish('Stand', ao=ao)


# ================================================================ boardwalk rails, steps, planks, water, banks
def build_walk(pal, ao):
    def rail(k, y0, y1):
        k.bb(-0.04, 0.04, y0, y1, 0.92, 1.0, 'wood')
        k.bb(-0.025, 0.025, y0, y1, 0.5, 0.58, 'woodD', ink=False)
        k.tube((0.06, y0, 0.97), (0.06, y1, 0.97), 0.006, 'rope', seg=3, ink=False)
    k = kit(pal).begin(); rail(k, -0.5, 0.5); k.col(-0.05, 0.05, -0.5, 0.5, 0.0, 1.0); k.finish('RailFull', ao=ao)
    k = kit(pal).begin(); rail(k, -0.5, -0.07); k.col(-0.05, 0.05, -0.5, 0.0, 0.0, 1.0); k.finish('RailHalf', ao=ao)
    k = kit(pal).begin()
    k.bb(-0.06, 0.06, -0.06, 0.06, 0.0, 1.08, 'pile')
    k.bb(-0.075, 0.075, -0.075, 0.075, 1.08, 1.12, 'woodL', ink=False)
    for a in range(2):
        k.bx(-0.065, 0.065, -0.065 + a * 0.0, 0.065, 0.2 + a * 0.5, 0.24 + a * 0.5, 'woodS', ink=False)
    k.finish('RailPost', ao=ao)
    # steps up to the boardwalk [2, 3]: three treads on stringers rising north to 1.0 m, walkable
    k = kit(pal).begin()
    for i in range(3):
        y0 = -1.5 + i * 1.0
        zt = (i + 1) * DECK / 3
        for j in range(3):
            x = -0.62 + j * 0.62
            k.bb(x - 0.29, x + 0.29, y0 + 0.05, y0 + 0.95, zt - 0.06, zt, 'wood' if (i + j) % 2 else 'woodL')
        k.col(-1.0, 1.0, y0, y0 + 1.0, -SINK, zt, True)
    for sx in (-0.9, 0.9):
        k.prism([(-1.5, -SINK), (-0.9, -SINK), (1.5, DECK - 0.4), (1.5, DECK - 0.06), (0.55, DECK - 0.06), (-1.5, 0.27)], sx - 0.05, sx + 0.05, 'woodD')
        k.cylz(sx, 1.35, -SINK, DECK + 0.95, 0.07, 'pile', seg=6)
        k.tube((sx, -1.4, 0.95), (sx, 1.35, DECK + 0.95), 0.03, 'wood', seg=5)
    k.finish('Steps', ao=ao)
    # a pile under the boardwalk (floor plan, in the water or on the bank; its top runs up inside the 0.5 m deck
    # slab): a weathered round post, a slimy band and a moss collar at the waterline, an iron strap, a brace stub
    k = kit(pal).begin()
    k.cylz(0, 0, 0.0, 0.86, 0.13, 'pile', seg=8, r2=0.115)
    k.cylz(0, 0, 0.02, 0.24, 0.138, 'mudD', seg=8, ink=False)
    k.cylz(0, 0, 0.24, 0.3, 0.142, 'mossD', seg=8, ink=False)
    k.cylz(0, 0, 0.36, 0.41, 0.133, 'iron', seg=8, ink=False)
    k.bb(-0.03, 0.03, 0.12, 0.16, 0.36, 0.41, 'iron', ink=False)
    N.U.limb(k, (0.05, 0.0, 0.5), (0.45, 0.0, 0.86), 0.05, 0.045, 'woodS', seg=5)
    k.col(-0.15, 0.15, -0.15, 0.15, 0.0, 0.86)
    k.finish('Pile', ao=ao)
    # a gangplank from the boardwalk onto the sternwheeler's deck (layer 1.01, [1, 2]): planks laid across the gap on
    # two stringers, cleats, iron straps at the ends, a rope rail on stanchions along one side; walkable
    k = kit(pal).begin()
    for sy in (-0.82, 0.82):
        k.bb(-0.62, 0.62, sy - 0.06, sy + 0.06, -0.06, 0.0, 'woodS')
    for i in range(5):
        y = -0.76 + i * 0.38
        k.bb(-0.6, 0.6, y - 0.17, y + 0.17, 0.0, 0.035, 'wood' if i % 2 else 'woodL')
    for x in (-0.3, 0.0, 0.3):
        k.bx(x - 0.025, x + 0.025, -0.9, 0.9, 0.035, 0.05, 'woodD', ink=False)
    for x in (-0.55, 0.55):
        k.bx(x - 0.03, x + 0.03, -0.92, 0.92, 0.035, 0.045, 'iron', ink=False)
    for x in (-0.5, 0.5):
        k.cylz(x, 0.88, 0.0, 0.9, 0.03, 'iron', seg=6)
    k.tube((-0.5, 0.88, 0.86), (0.5, 0.88, 0.86), 0.015, 'rope', seg=4, ink=False)
    k.tube((-0.5, 0.88, 0.86), (-0.62, 0.88, 0.62), 0.012, 'rope', seg=4, ink=False)
    k.col(-0.62, 0.62, -0.92, 0.92, -0.06, 0.05, True)
    k.col(-0.55, 0.55, 0.85, 0.92, 0.05, 0.9)
    k.finish('Gangplank', ao=ao)
    # plank decking over the boardwalk deck (1 x 1, layer 1.01): boards with gaps, nail lines, a worn board
    for v in range(2):
        rnd = N.seeded(500 + v)
        k = kit(pal).begin()
        N.grid_paint(k, -0.5, 0.5, -0.5, 0.5, 0.004, 1, 9, lambda i, j, u, w: 'pile' if j % 2 else ('woodL' if rnd.random() < 0.25 else 'wood'),
                     jit=None)
        k.finish('Planks_' + 'AB'[v])
    # the water surface (1 x 1, layer -0.08): olive water with darker and lighter patches; lily pads on some
    for v in range(3):
        rnd = N.seeded(600 + v)
        k = kit(pal).begin()
        N.grid_paint(k, -0.5, 0.5, -0.5, 0.5, 0.0, 2, 2, lambda i, j, u, w: ['murk', 'murkD', 'murk', 'murkL'][int(rnd.random() * 4)])
        if v > 0:
            for p in range(2 if v == 1 else 3):
                x, y = rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3)
                r = rnd.uniform(0.12, 0.2)
                a0 = rnd.uniform(0, TAU)
                pts = [(x, y, 0.004)] + [(x + math.cos(a0 + 0.35 + i / 10 * (TAU - 0.7)) * r, y + math.sin(a0 + 0.35 + i / 10 * (TAU - 0.7)) * r, 0.004) for i in range(11)]
                k.poly(pts, 'lily' if p % 2 else 'lilyD', (0, 0, 1))
                if v == 2 and p == 0:
                    k.hull([(x + math.cos(t) * 0.05, y + math.sin(t) * 0.05, 0.01) for t in [i / 6 * TAU for i in range(6)]] + [(x, y, 0.07)], 'bloom', ink=False)
        k.finish('Water_' + 'ABC'[v])
    # duckweed: a drift of the tiny green fronds over the dark water, a few lily pads through it (drifts along banks)
    rnd = N.seeded(640)
    k = kit(pal).begin()
    N.grid_paint(k, -0.5, 0.5, -0.5, 0.5, 0.0, 4, 4, lambda i, j, u, w: ['lily', 'lilyD', 'grassD', 'lily', 'murkL'][int(rnd.random() * 5)],
                 jit=lambda i, j: (rnd.uniform(-0.06, 0.06), rnd.uniform(-0.06, 0.06)) if 0 < j < 4 else (0.0, 0.0))
    for p in range(2):
        x, y = rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3)
        r = rnd.uniform(0.12, 0.18)
        a0 = rnd.uniform(0, TAU)
        pts = [(x, y, 0.004)] + [(x + math.cos(a0 + 0.35 + i / 10 * (TAU - 0.7)) * r, y + math.sin(a0 + 0.35 + i / 10 * (TAU - 0.7)) * r, 0.004) for i in range(11)]
        k.poly(pts, 'lilyD' if p else 'lily', (0, 0, 1))
    k.finish('Water_D')
    # the mud bank where the ground drops into the water (theme.sunk side piece: at the higher cell's centre, front
    # +Z = Blender -Y toward the water): the cut bank face down to the mud bed, roots, a grass lip
    for v in range(2):
        rnd = N.seeded(700 + v)
        k = kit(pal).begin()
        k.edge_x = (-9, 9)
        N.sheet(k, -0.5, 0.5, -SINK, 0.0, -0.5, [], lambda x, z: 'mudD' if z < -0.12 else 'mud', zcuts=(-0.12,))
        k.hull([(x, -0.5 + d, z) for x in (-0.47, 0.47) for (d, z) in ((-0.04, 0.0), (0.06, 0.06), (0.0, -0.04))], lambda f: 'grassB' if f.normal.z > 0.5 else 'grassD', ink=False)
        for i in range(2 + v):
            x = rnd.uniform(-0.4, 0.4)
            N.U.limb(k, (x, -0.42, 0.0), (x + rnd.uniform(-0.1, 0.1), -0.62, -SINK + 0.05), 0.025, 0.012, 'barkD', seg=4, ink=False)
        k.finish('Bank_' + 'AB'[v])


def build_struct(pal, ao):
    for v in (0, 1, 2, 'Reeds', 'Fence'):
        k = kit(pal).begin()
        edge(k, v)
        k.finish('Edge_' + ('ABC'[v] if isinstance(v, int) else v), ao=ao)
    k = kit(pal).begin()
    corner(k)
    k.finish('Corner', ao=ao)
    build_gate(pal, ao)
    build_walk(pal, ao)
