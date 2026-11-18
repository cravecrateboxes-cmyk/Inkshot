"""INKBOLT kit-railyard ("Freight Rail Yard", map 56): palette and shared parts for ry_track.py (track, the crossover,
buffer stops, the yard gate across the track gap), ry_stock.py (the locomotive and the wagons), ry_yard.py (container
stacks, catenary portals, floodlight masts, lineside props), ry_build.py (the signal tower, the roundhouse and its
turntable, the water tower, the fuel point, the gate portal, trail walls, hatch, stand) and ry_world.py (the cutting
banks round the yard and the land beyond it). Family module: fam_kit_railyard.py.

Look: a freight yard in a shallow limestone cutting below a hill town, late morning in early autumn -- grey-brown
ballast and rust-brown rails, oxide-red vans, faded container colours, a yellow and blue diesel, green palisade,
blue engineering brick, buff limestone strata and gold-green grass on the banks. Normal scale (1 cell = 1 m).
Rail top 0.31 m above the yard floor (the ballast stands 0.1 m), standard gauge (1.435 m).
"""
import math
import random

from mx_lib import *  # noqa: F401,F403
import mx_lib as X

FAM = 'kit-railyard'
PFX = 'KIT_RAILYARD_'
GAUGE = 1.435
RAILTOP = 0.31
WHEEL_R = 0.46
F = X.Fam(FAM, PFX, [
    # ground, ballast, rock (8 - 18)
    ('ballast', '#8E857A'), ('ballastD', '#6C645B'), ('ballastL', '#A9A091'), ('gravel', '#A39783'), ('soil', '#7B6551'),
    ('rockG', '#ADA798'), ('rockG2', '#938C7E'), ('rockB', '#C7BCA3'), ('rockD', '#6E685E'), ('rockS', '#59534B'), ('grime', '#4B423A'),
    # grass, foliage, bark (19 - 26)
    ('grass', '#8C9F52'), ('grass2', '#A9B566'), ('grassD', '#61793C'), ('leaf', '#6B9142'), ('leafD', '#486B35'),
    ('leafL', '#9DBB5E'), ('leafA', '#C9923A'), ('bark', '#5E4B3B'),
    # timber (27 - 30)
    ('timber', '#5F4B3A'), ('timberL', '#86704F'), ('timberD', '#3F3229'), ('woodP', '#BFA06F'),
    # metal (31 - 36)
    ('steel', '#8E959B'), ('steelD', '#4D545B'), ('railH', '#CDD1D3'), ('rust', '#8A4D30'), ('rustD', '#5C3524'), ('galv', '#B4BBBE'),
    # wagon and loco paint (37 - 45)
    ('wagR', '#8F3B2B'), ('wagRD', '#6A2A20'), ('wagG', '#6E7A7E'), ('locoY', '#F0BE2E'), ('locoB', '#24476A'), ('locoBD', '#18304A'),
    ('tankK', '#2F3337'), ('hazY', '#EDBE2E'), ('black', '#26262A'),
    # containers (46 - 50)
    ('contB', '#2F608F'), ('contO', '#D46A2C'), ('contG', '#3E7B57'), ('contM', '#7E3140'), ('contW', '#D9D6CC'),
    # masonry (51 - 56)
    ('brick', '#9C4D37'), ('brickD', '#6E3526'), ('brickB', '#4E5868'), ('conc', '#BDB8AC'), ('concD', '#8E897F'), ('slate', '#4C5560'),
    # glass, signs, far (57 - 63)
    ('glass', '#8DB4C5'), ('glassD', '#4B6775'), ('signR', '#C7372C'), ('signG', '#2F6B48'), ('far1', '#8FA0AD'), ('far2', '#A9B2B6'),
    ('far3', '#7E8F7F'),
])
TRIS = F.TRIS
new, make, make_glow = F.new, F.make, F.make_glow


# ---------------------------------------------------------------- basic shapes
def bb(m, x0, x1, y0, y1, z0, z1, c, ink=None, ch=None):
    """a chamfered box; outline only on parts over 25 cm. Small detail (under 25 cm, no outline) is a plain box: a
    chamfer there is sub-pixel and costs 30 triangles."""
    big = max(x1 - x0, y1 - y0, z1 - z0) > 0.25
    if ink is None:
        ink = big
    if not ink and (not big or min(x1 - x0, y1 - y0, z1 - z0) < 0.08):
        return m.bx(x0, x1, y0, y1, z0, z1, c, hull='none')
    d = min(x1 - x0, y1 - y0, z1 - z0)
    return X.cbox(m, x0, x1, y0, y1, z0, z1, c, ch=ch if ch is not None else max(min(d * 0.15, 0.025), 0.002), ink=ink)


def rod(m, a, b, r, c, seg=8, ink=None, ch=None):
    """a round bar from a to b: chamfered and outlined when thick, a plain low-sided tube when thin"""
    a, b = Vector(a), Vector(b)
    d = b - a
    if d.length < 1e-5:
        return
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    old = m.parent
    m.parent = old @ Matrix.Translation(a) @ q.to_matrix().to_4x4()
    thick = r >= 0.04
    if ink is None:
        ink = thick
    if thick or ink:
        X.ccyl(m, 0.0, 0.0, 0.0, r, d.length, c, ch=ch if ch is not None else min(r, d.length) * 0.2, seg=seg, ink=ink)
    else:
        m.cy((0, 0, 0), r, r, d.length, c, seg=min(seg, 6 if r > 0.015 else 4), hull='none', caps=r > 0.03)
    m.parent = old


def flat_y(m, x0, x1, y, z0, z1, c, face=-1):
    return poly(m, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], c, (0, face, 0))


def flat_x(m, x, y0, y1, z0, z1, c, face=1):
    return poly(m, [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], c, (face, 0, 0))


def flat_z(m, x0, x1, y0, y1, z, c, face=1):
    return poly(m, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], c, (0, 0, face))


def pframe(m, x0, x1, z0, z1, y, c, w=0.03, face=-1):
    """a painted frame on the plane y: four flat strips round a panel (a door or window surround seen from afar)"""
    for (a, b, za, zb) in ((x0, x1, z0, z0 + w), (x0, x1, z1 - w, z1), (x0, x0 + w, z0 + w, z1 - w), (x1 - w, x1, z0 + w, z1 - w)):
        flat_y(m, a, b, y, za, zb, c, face=face)


def pgrille(m, x0, x1, z0, z1, y, c, pitch=0.1, face=-1, vertical=False):
    """louvres painted as dark bars on the plane y"""
    if vertical:
        n = int((x1 - x0) / pitch)
        for k in range(n):
            xx = x0 + (k + 0.25) * (x1 - x0) / n
            flat_y(m, xx, xx + 0.45 * (x1 - x0) / n, y, z0, z1, c, face=face)
    else:
        n = int((z1 - z0) / pitch)
        for k in range(n):
            zz = z0 + (k + 0.25) * (z1 - z0) / n
            flat_y(m, x0, x1, y, zz, zz + 0.45 * (z1 - z0) / n, c, face=face)


def blob(m, rnd, cx, cy, cz, rx, ry, h, c, n=7, ink=False):
    """a small faceted lump (a ballast stone, a clod, a chunk of coal)"""
    pts = []
    for i in range(n):
        a = i / n * 2 * math.pi + rnd.uniform(-0.3, 0.3)
        s = rnd.uniform(0.75, 1.0)
        pts.append((cx + math.cos(a) * rx * s, cy + math.sin(a) * ry * s, cz))
        pts.append((cx + math.cos(a + 0.4) * rx * 0.6 * s, cy + math.sin(a + 0.4) * ry * 0.6 * s, cz + h * rnd.uniform(0.6, 1.0)))
    return X.hullp(m, pts, c, ink=ink)


def tuft(m, rnd, x, y, z, h, cols=('grass', 'grass2', 'grassD'), n=5, w=0.05):
    """a grass / weed tuft: n crossing blades leaning out from a point"""
    for i in range(n):
        a = i / n * math.pi + rnd.uniform(-0.3, 0.3)
        lean = rnd.uniform(0.05, 0.22) * h
        dx, dy = math.cos(a), math.sin(a)
        hh = h * rnd.uniform(0.6, 1.0)
        b0 = (x - dy * w, y + dx * w, z)
        b1 = (x + dy * w, y - dx * w, z)
        tip = (x + dx * lean, y + dy * lean, z + hh)
        c = cols[i % len(cols)]
        poly(m, [b0, b1, tip], c, (dx, dy, 0.3))
        poly(m, [b1, b0, tip], c, (-dx, -dy, 0.3))


def plate_bolts(m, pts, y, c='steelD', s=0.024, face=-1):
    X.bolts(m, pts, y, c, s=s, d=0.01, face=face)


# ---------------------------------------------------------------- track parts
RAIL_PROF = [(-0.075, 0.0), (0.075, 0.0), (0.075, 0.012), (0.014, 0.032), (0.009, 0.115), (0.034, 0.13), (0.036, 0.17),
             (-0.036, 0.17), (-0.034, 0.13), (-0.009, 0.115), (-0.014, 0.032), (-0.075, 0.012)]


RAIL_LO = [(-0.07, 0.0), (0.07, 0.0), (0.012, 0.03), (0.01, 0.12), (0.035, 0.17), (-0.035, 0.17), (-0.01, 0.12), (-0.012, 0.03)]


def rail(m, x0, x1, y, z0, c='rust', head='railH', hull='none', lo=True):
    """a flat-bottom rail along X (foot, web, head), rusty sides and a polished running band on its head"""
    m.prism([(y + py, z0 + pz) for (py, pz) in (RAIL_LO if lo else RAIL_PROF)], x0, x1, [c], hull=hull, skip=(0,))
    uq(m, x0, x1, y - 0.026, y + 0.026, z0 + 0.173, head)


def rail_seg(m, a, b, z0, c='rust', head='railH'):
    """a rail from plan point a to b (x, y), any direction"""
    ax, ay = a
    bx_, by = b
    L = math.hypot(bx_ - ax, by - ay)
    deg = math.degrees(math.atan2(by - ay, bx_ - ax))
    with at(m, ax, ay, 0.0, deg):
        rail(m, 0.0, L, 0.0, z0, c, head, lo=True)


def sleeper_conc(m, x, y=0.0, z0=0.08, L=2.6, clips=True, c='conc', deg=0.0):
    """a pre-stressed concrete mono-block sleeper across the track (along Y): a tapered section, rounded ends, the
    rail pads and the spring clips at each rail seat"""
    with at(m, x, y, 0.0, deg):
        X.hullp(m, [(sx * w, sy * yy, z) for sx in (-1, 1) for sy in (-1, 1) for (w, yy, z) in ((0.13, L / 2 - 0.05, z0 - 0.06), (0.1, L / 2 - 0.05, z0 + 0.09),
                                                                                                (0.12, L / 2, z0 - 0.04), (0.09, L / 2, z0 + 0.06))], c, ink=False)
        if clips:
            for sy in (-1, 1):
                yr = sy * GAUGE / 2
                m.bx(-0.085, 0.085, yr - 0.1, yr + 0.1, z0 + 0.087, z0 + 0.1, 'black', hull='none', cull='b')
                for side in (sy,):
                    yc = yr + side * 0.075
                    X.hullp(m, [(dx, yc + dy, z) for dx in (-0.06, 0.06) for (dy, z) in ((-side * 0.0, z0 + 0.09), (side * 0.025, z0 + 0.13), (-side * 0.02, z0 + 0.12))], 'steelD', ink=False)


def sleeper_wood(m, x, y=0.0, z0=0.08, L=2.6, rnd=None, deg=0.0, c='timber'):
    """an old creosoted timber sleeper: a chamfered baulk with checks along it, base plates and spikes at the rails"""
    rnd = rnd or random.Random(int(x * 100))
    with at(m, x, y, 0.0, deg + rnd.uniform(-1.5, 1.5)):
        bb(m, -0.13, 0.13, -L / 2, L / 2, z0 - 0.06, z0 + 0.075, c, ink=False, ch=0.018)
        for k in range(2):
            yy = rnd.uniform(-L / 2 + 0.2, L / 2 - 0.6)
            flat_z(m, -0.02 + k * 0.03, -0.012 + k * 0.03, yy, yy + rnd.uniform(0.3, 0.6), z0 + 0.079, 'timberD')
        for sy in (-1, 1):
            yr = sy * GAUGE / 2
            m.bx(-0.1, 0.1, yr - 0.17, yr + 0.17, z0 + 0.071, z0 + 0.095, 'rustD', hull='none', cull='b')


def ballast_bed(m, x0, x1, half=1.48, top=0.1, c='ballast', rnd=None, stones=6, mid='ballastD'):
    """the track's ballast shoulder along X: a low trapezoid bed, a darker (oil-stained) band between the rails and a
    few loose stones"""
    m.prism([(-half, 0.0), (half, 0.0), (half - 0.22, top), (-half + 0.22, top)], x0, x1, [c], hull='none', skip=(0,))
    uq(m, x0, x1, -0.55, 0.55, top + 0.003, mid)
    if rnd:
        for _ in range(stones):
            x = rnd.uniform(x0 + 0.1, x1 - 0.1)
            y = rnd.choice((-1, 1)) * rnd.uniform(0.95, 1.35)
            blob(m, rnd, x, y, top - 0.02 if abs(y) < half - 0.22 else (half - abs(y)) / 0.22 * top - 0.02, rnd.uniform(0.04, 0.08), rnd.uniform(0.04, 0.07), rnd.uniform(0.03, 0.06),
                 rnd.choice(('ballastL', 'ballastD', 'gravel')))


# ---------------------------------------------------------------- running gear
def wheel(m, x, y, side, r=WHEEL_R, c='steelD', tread='railH'):
    """a disc wheel seen from outside: the tread, the dished web painted in two rings, the axle box cap"""
    s = side
    with at(m, x, y, RAILTOP + r, rx=90 if s < 0 else -90):
        m.cy((0, 0, -0.065), r, r, 0.13, c, seg=10, hull='none', caps=False)
        disc(m, 0.0, 0.0, 0.065, r, c, seg=10)
        disc(m, 0.0, 0.0, 0.068, r - 0.03, 'rustD', seg=12)
        disc(m, 0.0, 0.0, 0.072, r * 0.55, c, seg=10)
        disc(m, 0.0, 0.0, 0.076, 0.1, 'steel', seg=8)


def coil(m, x, y, z0, h, r, c='steelD', turns=4, rr=0.012):
    pts = []
    n = turns * 6
    for i in range(n + 1):
        a = i / 6 * 2 * math.pi
        pts.append((x + math.cos(a) * r, y + math.sin(a) * r, z0 + h * i / n))
    X.tube(m, pts, rr, c, seg=4, ink=False)


def bogie(m, x, wb=1.8, paint='steelD', axles=2, frame_c=None):
    """a freight bogie at x (centre): the cast side frames with pedestals and a spring nest each side, the bolster,
    two wheelsets with axle boxes, brake beams"""
    fc = frame_c or paint
    zc = RAILTOP + WHEEL_R
    xs = [x - wb / 2 + wb * i / (axles - 1) for i in range(axles)]
    for side in (-1, 1):
        y = side * (GAUGE / 2 + 0.07)
        for xa in xs:
            wheel(m, xa, y - side * 0.07, side)
        yf = side * (GAUGE / 2 + 0.2)
        L = wb / 2 + 0.5
        # side frame: a cast truss with a sloping top and bottom chord
        prof = [(-L, zc - 0.12), (-L + 0.25, zc - 0.22), (-0.45, zc - 0.32), (0.45, zc - 0.32), (L - 0.25, zc - 0.22), (L, zc - 0.12),
                (L, zc + 0.16), (L - 0.3, zc + 0.2), (0.5, zc + 0.08), (-0.5, zc + 0.08), (-L + 0.3, zc + 0.2), (-L, zc + 0.16)]
        with at(m, x, 0.0, 0.0, deg=90):
            m.prism([(px, pz) for (px, pz) in prof], -yf - 0.07, -yf + 0.07, [fc], hull='full')
        for xa in xs:
            m.bx(xa - 0.16, xa + 0.16, yf - 0.1, yf + 0.1, zc - 0.14, zc + 0.14, fc, hull='none')
        for k in (-1, 1):
            m.cy((x + k * 0.12, yf, zc - 0.3), 0.07, 0.07, 0.32, 'hazY' if k < 0 else 'steel', seg=6, hull='none')
        bb(m, x - 0.32, x + 0.32, yf - 0.11, yf + 0.11, zc - 0.36, zc - 0.29, fc, ink=False)
    # bolster across, brake beams
    bb(m, x - 0.22, x + 0.22, -1.0, 1.0, zc - 0.05, zc + 0.12, fc)
    for xa in xs:
        bx = xa + (0.42 if xa > x else -0.42)
        rod(m, (bx, -0.75, zc - 0.12), (bx, 0.75, zc - 0.12), 0.03, 'steelD', ink=False)


def buffer(m, x, y, z, side=1, c='black', head='steel', L=0.62):
    """a side buffer at the wagon end: the square base flange, the round stock and sleeve, the greased round head
    (side +1: pointing +X)"""
    with at(m, x, y, z, deg=0 if side > 0 else 180):
        m.bx(0.0, 0.03, -0.17, 0.17, -0.17, 0.17, c, hull='none')
        with at(m, 0.0, 0.0, 0.0, ry=90):
            m.cy((0, 0, 0.02), 0.11, 0.09, L - 0.08, c, seg=8, hull='none')
            m.cy((0, 0, L - 0.06), 0.2, 0.19, 0.05, head, seg=12, hull='full')
            disc(m, 0.0, 0.0, L - 0.006, 0.13, 'railH', seg=10)


def coupling(m, x, z, side=1):
    """the drawhook in its plate between the buffers, the screw coupling hanging from it"""
    with at(m, x, 0.0, z, deg=0 if side > 0 else 180):
        bb(m, 0.0, 0.04, -0.25, 0.25, -0.2, 0.2, 'black', ink=False)
        X.hullp(m, [(0.04, -0.05, -0.07), (0.04, 0.05, -0.07), (0.04, -0.05, 0.07), (0.04, 0.05, 0.07), (0.2, -0.04, -0.05), (0.2, 0.04, -0.05),
                    (0.2, -0.04, 0.12), (0.2, 0.04, 0.12), (0.25, 0.0, 0.1)], 'steelD', ink=False)
        X.tube(m, [(0.2, 0.0, 0.0), (0.22, 0.0, -0.15), (0.2, 0.0, -0.32)], 0.022, 'steel', seg=6, ink=False)
        rod(m, (0.16, -0.12, -0.33), (0.24, 0.12, -0.33), 0.03, 'steel', ink=False)


def ladder_rungs(m, x, y, z0, z1, w=0.42, c='hazY', face=-1, every=0.3):
    """a side ladder: two stiles standing off the body, round rungs"""
    for sx in (-1, 1):
        bb(m, x + sx * w / 2 - 0.015, x + sx * w / 2 + 0.015, y + face * 0.07, y + face * 0.035, z0, z1, c, ink=False, ch=0.004)
        rod(m, (x + sx * w / 2, y, z0 + 0.05), (x + sx * w / 2, y + face * 0.07, z0 + 0.05), 0.012, c, ink=False)
        rod(m, (x + sx * w / 2, y, z1 - 0.05), (x + sx * w / 2, y + face * 0.07, z1 - 0.05), 0.012, c, ink=False)
    n = int((z1 - z0) / every)
    for k in range(n):
        z = z0 + 0.12 + k * every
        rod(m, (x - w / 2, y + face * 0.055, z), (x + w / 2, y + face * 0.055, z), 0.013, c, ink=False)


def grab(m, x, y, z, w=0.4, c='hazY', face=-1, vertical=False):
    """a grab iron: a bent bar standing off the body"""
    if vertical:
        X.tube(m, [(x, y, z - w / 2), (x, y + face * 0.07, z - w / 2 + 0.04), (x, y + face * 0.07, z + w / 2 - 0.04), (x, y, z + w / 2)], 0.013, c, seg=5, ink=False)
    else:
        X.tube(m, [(x - w / 2, y, z), (x - w / 2 + 0.04, y + face * 0.07, z), (x + w / 2 - 0.04, y + face * 0.07, z), (x + w / 2, y, z)], 0.013, c, seg=5, ink=False)


def brake_wheel(m, x, y, z, face=-1, c='black'):
    """the hand-brake wheel on its spindle at the van end"""
    with at(m, x, y, z, rx=90 * (1 if face < 0 else -1)):
        UH.band(K(m), 0.0, 0.0, 0.07, 0.17, 0.2, 0.025, c, seg=14)
        for i in range(5):
            a = i / 5 * 2 * math.pi
            rod(m, (0.0, 0.0, 0.08), (math.cos(a) * 0.18, math.sin(a) * 0.18, 0.08), 0.012, c, ink=False)
        X.ccyl(m, 0.0, 0.0, 0.0, 0.035, 0.1, c, ch=0.008, seg=8, ink=False)


# ---------------------------------------------------------------- corrugated sheet and containers
def corrugated(m, x0, x1, y, z0, z1, c, pitch=0.28, depth=0.04, face=-1, c2=None, ink=False):
    """trapezoid corrugated cladding on the plane y (ribs running up Z), depth standing toward face: one connected
    strip (the shallow rib faces share their vertices: smooth shading, half the vertex count of loose quads)"""
    n = max(1, int(round((x1 - x0) / pitch)))
    p = (x1 - x0) / n
    prof = []
    for i in range(n):
        xa = x0 + i * p
        prof += [(xa, 0.0), (xa + p * 0.2, depth), (xa + p * 0.5, depth), (xa + p * 0.7, 0.0)]
    prof.append((x1, 0.0))
    bm = m.bm
    P = m.parent
    lo = [bm.verts.new(P @ Vector((px, y + face * d, z0))) for (px, d) in prof]
    hi = [bm.verts.new(P @ Vector((px, y + face * d, z1))) for (px, d) in prof]
    fs = []
    for i in range(len(prof) - 1):
        f = bm.faces.new((lo[i], lo[i + 1], hi[i + 1], hi[i]) if face < 0 else (lo[i + 1], lo[i], hi[i], hi[i + 1]))
        fs.append(f)
    m.nshape += 1
    ci = m.pal.index(c)
    for f in fs:
        f[m.shape] = m.nshape
        f.material_index = ci
    m.hmode[m.nshape] = 'none'


CONT_H = 2.59


def container(m, L, c, c_lo, word, number, seed=0, open_door=False, ends=True):
    """an ISO box (L = 6.06 or 12.19 m long along X, 2.44 m wide, 2.59 m high, origin at the floor centre): corner
    posts and castings, top and bottom rails, corrugated side walls, roof sheets, the door end with four locking bars,
    cam keepers and handles, the CSC plate, the owner's name and the box number; doors at the +X end"""
    rnd = random.Random(seed)
    W, H = 2.44, CONT_H
    hx, hy = L / 2, W / 2
    X.cbox(m, -hx + 0.08, hx - 0.08, -hy + 0.03, hy - 0.03, 0.12, H - 0.1, c, ch=0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            xa, xb = sorted((sx * hx, sx * (hx - 0.16)))
            ya, yb = sorted((sy * hy, sy * (hy - 0.12)))
            m.bx(xa, xb, ya, yb, 0.0, H, c_lo, hull='none')
            for (za, zb) in ((-0.004, 0.12), (H - 0.12, H + 0.004)):
                xa, xb = sorted((sx * (hx + 0.004), sx * (hx - 0.18)))
                ya, yb = sorted((sy * (hy + 0.004), sy * (hy - 0.165)))
                m.bx(xa, xb, ya, yb, za, zb, 'steelD', hull='none')
    for sy in (-1, 1):
        for (z0, z1) in ((0.0, 0.16), (H - 0.13, H)):
            ya, yb = sorted((sy * hy, sy * (hy - 0.06)))
            m.bx(-hx + 0.16, hx - 0.16, ya, yb, z0, z1, c_lo, hull='none')
        with at(m, 0.0, 0.0, 0.0, deg=0 if sy < 0 else 180):
            corrugated(m, -hx + 0.16, hx - 0.16, -hy + 0.035, 0.16, H - 0.13, c, pitch=0.56, depth=0.035, face=-1)
            for k in range(2):
                xx = -hx + 0.6 + (k + rnd.uniform(0.1, 0.8)) * (2 * hx - 1.4) / 2
                flat_y(m, xx, xx + 0.05, -hy - 0.004, 0.2, rnd.uniform(0.8, 2.0), 'rust')
            txt(m, word, 0.5 if L > 7 else 0.36, -hx * 0.2, -hy - 0.008, H * 0.52, 'contW' if c != 'contW' else 'contB', font='display', maxw=L * 0.6)
    for k in range(int(L / 1.2)):
        xx = -hx + 0.3 + k * 1.2
        if xx < hx - 0.6:
            uq(m, xx, xx + 0.5, -hy + 0.06, hy - 0.06, H - 0.095, c_lo)
    if not ends:
        return
    with at(m, -hx, 0.0, 0.0, deg=-90):
        corrugated(m, -hy + 0.13, hy - 0.13, 0.03, 0.16, H - 0.13, c, pitch=0.33, depth=0.03, face=-1)
    with at(m, hx, 0.0, 0.0, deg=90):
        yd = -0.008
        if open_door:
            m.bx(-hy + 0.12, hy - 0.12, 0.0, 0.05, 0.16, H - 0.13, 'grime', hull='none')
        for sx in (-1, 1):
            if open_door and sx > 0:
                with at(m, hy - 0.12, 0.0, 0.0, deg=-100):
                    m.bx(-1.1, 0.0, -0.05, 0.0, 0.18, H - 0.15, c, hull='full')
                    for xb in (-0.8, -0.35):
                        m.cy((xb, -0.07, 0.2), 0.022, 0.022, H - 0.38, 'steel', seg=6, hull='none')
                continue
            x0, x1 = (-hy + 0.12, -0.005) if sx < 0 else (0.005, hy - 0.12)
            m.bx(x0, x1, yd - 0.03, yd, 0.18, H - 0.15, c, hull='none')
            for k in range(3):
                zz = 0.4 + k * 0.7
                flat_y(m, x0 + 0.03, x1 - 0.03, yd - 0.033, zz, zz + 0.04, c_lo)
            for xb in (x0 + 0.25, x1 - 0.25):
                m.cy((xb, yd - 0.07, 0.2), 0.022, 0.022, H - 0.38, 'steel', seg=5, hull='none')
                m.bx(xb - 0.02, xb + 0.02, yd - 0.11, yd - 0.06, 1.05, 1.45, 'steelD', hull='none')
        if not open_door:
            m.bx(-0.62, -0.3, yd - 0.036, yd - 0.031, 1.6, 1.75, 'contW', hull='none')
            txt(m, number, 0.1, 0.55, yd - 0.04, H - 0.5, 'contW' if c != 'contW' else 'ink', font='display', maxw=1.0)
