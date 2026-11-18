"""kit-garage structure (see gw_base.py): the wall finish (a 0.6 m concrete curb, painted block in running bond to
7.2 m under a moulded cap, cream drywall with a taped joint to the 16 m ceiling) and its wall art -- outlets, the
breaker panel, the light switch and its conduit, a hose and an extension cord on hooks, garden tools on pegs, the
pin-up calendar, a wall shelf of paint cans -- the multi-module pieces cut per module (the sectional garage door with
its window row, the side door, a window), corners, the gate (a sheet-metal access collar with a louvred shutter and a
taped cardboard sign), the trail walls, the floor-drain exit pad, the duct-tape weapon stand, the ceiling bays
(joists, twin-tube shop lights on chains, the garage door opener) and the floor marks (oil stains, the joint saw-cut).

Wall modules: 1 m wide (x -0.5 .. 0.5), the room face at y = -0.5, 16 m tall. Codes in the zone's "@layer 0.02" data
layer pick the art (src/data/themes/garage.js)."""
import math
import random

from gw_base import *  # noqa: F401,F403
import gw_base as B
import mx_lib as X

CURB, BLOCK, CAP = 0.6, 7.2, 7.4
WF = -0.5                    # the wall face plane


# ================================================================ the finish
def moulding(m, x0, x1, y_face, z0, z1, proud, c, hull='noside', cut=(0.0, 0.0)):
    """a moulded strip along X with a 12-point ogee profile standing `proud` off the face plane y_face (toward -Y)"""
    h = z1 - z0
    prof = []
    for i in range(7):
        t = i / 6
        prof.append((y_face - proud * (0.55 + 0.45 * math.sin(t * math.pi * 0.5 + 0.2) - 0.25 * t * t), z0 + h * t))
    prof = [(y_face + 0.004, z0)] + prof + [(y_face - proud * 0.4, z1 - h * 0.08), (y_face - proud * 0.2, z1), (y_face + 0.004, z1)]
    m.prism(prof, x0 + cut[0], x1 - cut[1], [c], hull=hull)


def wall_face(m, x0=-0.5, x1=0.5, z0=0.0, z1=H, clip=None, cap=True, curb=True, plain=False, mh='noside', top=True, cut=(0.0, 0.0)):
    """the garage wall finish on the plane y = -0.5 between x0 and x1 (z0 .. z1)"""
    y = WF
    if z0 < CURB and curb:
        moulding(m, x0, x1, y, 0.0, CURB, 0.07, 'concP', hull=mh, cut=cut)
    if z0 < BLOCK:
        fq(m, x0, x1, y, max(z0, CURB if curb else 0.0), BLOCK, 'blockW')
        k = 0
        z = CURB if curb else 0.0
        while z < BLOCK - 0.05:
            zz = z + 0.6
            if zz < BLOCK - 0.05 and zz > z0:
                fq(m, x0, x1, y - 0.003, zz - 0.025, zz + 0.025, 'blockD')
            if z >= z0 - 0.01:
                xs = (-0.5, 0.5) if k % 2 == 0 else (0.0,)
                for xj in xs:
                    a, b = max(x0, xj - 0.025), min(x1, xj + 0.025)
                    if b - a > 0.004:
                        fq(m, a, b, y - 0.003, z + 0.025, min(zz, BLOCK) - 0.025, 'blockD')
            z = zz
            k += 1
        if cap:
            moulding(m, x0, x1, y, BLOCK, CAP, 0.1, 'blockW', hull=mh, cut=cut)
    # drywall in four bands (sheets laid horizontally), taped joints between them
    zz = [CAP, 9.5, 11.6, 13.7, z1]
    for i in range(4):
        a, b = max(z0, zz[i] + (0.06 if i else 0.0)), min(z1, zz[i + 1] - (0.06 if i < 3 else 0.0))
        if b - a > 0.01:
            fq(m, x0, x1, y, a, b, 'wallU')
        if i < 3 and z0 < zz[i + 1] < z1:
            fq(m, x0, x1, y - 0.003, zz[i + 1] - 0.07, zz[i + 1] + 0.07, 'wallUD')
    if z1 > 15.7 and top:
        moulding(m, x0, x1, y, 15.62, z1 - 0.004, 0.06, 'trimW', hull=mh, cut=cut)


def corner(pal, ao):
    """a corner post: the finish on all four faces (no mouldings), a rounded steel corner bead up each edge, a
    bevelled concrete curb block round the foot"""
    m = new(pal)
    for deg in (0, 90, 180, 270):
        with at(m, 0, 0, 0, deg):
            wall_face(m, x0=-0.47, x1=0.47, curb=False, cap=False, top=False)
    for (x, y) in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)):
        B.rod(m, (x, y, 0.6), (x, y, H), 0.05, 'steel', seg=6, ink=False)
    bb(m, -0.57, 0.57, -0.57, 0.57, 0.0, CURB, 'concP')
    bb(m, -0.53, 0.53, -0.53, 0.53, BLOCK - 0.1, CAP, 'blockW')
    make('CornerG', m, ao, bevel=0.03)


# ================================================================ wall art (each draws on one module; big things span its neighbours)
def outlet(m, x, z, double=True):
    """a duplex outlet: the bevelled cover plate with its screw, two receptacles each with two slots and the earth hole"""
    y = WF
    with at(m, x, y, z, s=SC):
        bb(m, -0.035, 0.035, -0.006, 0.001, -0.057, 0.057, 'trimW', ink=False)
        for zz in ((-0.026, 0.026) if double else (0.0,)):
            hullp(m, [(sx * 0.018, yy, zz + sz * 0.016) for sx in (-1, 1) for sz in (-1, 1) for yy in (-0.006, -0.009)] +
                  [(sx * 0.02, -0.0075, zz) for sx in (-1, 1)], 'cream', ink=False)
            for sx in (-1, 1):
                B.flat_y(m, sx * 0.0065 - 0.0015, sx * 0.0065 + 0.0015, -0.0095, zz - 0.002, zz + 0.0085, 'black')
            hullp(m, [(math.cos(a) * 0.003, -0.0095, zz - 0.009 + math.sin(a) * 0.0035) for a in [k * math.pi / 4 for k in range(8)]], 'black', ink=False)
        X.pipe(m, (0.0, -0.006, 0.0), (0.0, -0.009, 0.0), 0.0045, 'chrome', seg=10, hull='none')


def breaker_panel(m):
    """the breaker panel: a grey steel box with a hinged door, the label card, a latch, conduits up to the ceiling"""
    with at(m, 0.0, WF, 7.8, s=SC):
        bb(m, -0.18, 0.18, -0.09, 0.0, 0.0, 0.5, 'grey')
        bb(m, -0.17, 0.17, -0.1, -0.088, 0.01, 0.49, 'steel', ink=False)
        B.flat_y(m, -0.13, 0.05, -0.1015, 0.3, 0.44, 'label')
        for j in range(6):
            B.flat_y(m, -0.12, 0.02 - 0.03 * (j % 3), -0.1025, 0.31 + j * 0.02, 0.316 + j * 0.02, 'grey')
        X.hullp(m, [(0.12 + dx, -0.1 - dy, 0.24 + dz) for dx in (-0.012, 0.012) for dy in (0.0, 0.012) for dz in (-0.03, 0.03)], 'chrome', ink=False)
        for x in (-0.1, 0.0, 0.1):
            B.rod(m, (x, -0.045, 0.5), (x, -0.045, 1.38), 0.012, 'steel', seg=10, ink=False)
            for z in (0.7, 1.1):
                X.hullp(m, [(x + dx, -0.045 + dy, z + dz) for dx in (-0.02, 0.02) for dy in (-0.016, 0.012) for dz in (-0.008, 0.008)], 'steelD', ink=False)
        txt(m, 'MAIN', 0.022, 0.0, -0.1025, 0.2, 'toolR', font='cond')


def switch(m):
    """a light switch on the drywall with its conduit and a junction box running up"""
    with at(m, 0.0, WF, 7.6, s=SC):
        bb(m, -0.035, 0.035, -0.006, 0.001, 0.0, 0.115, 'trimW', ink=False)
        X.hullp(m, [(sx * 0.008, -0.006 - dy, 0.057 + sz * 0.018 + dy * 0.6) for sx in (-1, 1) for sz in (-1, 1) for dy in (0.0, 0.012)], 'cream', ink=False)
        B.rod(m, (0.0, -0.014, 0.115), (0.0, -0.014, 1.38), 0.01, 'steel', seg=10, ink=False)
        bb(m, -0.05, 0.05, -0.04, 0.0, 0.6, 0.7, 'grey', ink=False)


def hose(m):
    """a garden hose coiled on its wall hanger, the brass nozzle hanging down"""
    with at(m, 0.0, WF, 6.6, s=SC):
        X.hullp(m, [(sx * 0.07, dy, z) for sx in (-1, 1) for dy in (0.0, -0.01) for z in (-0.02, 0.12)], 'green', ink=False)
        X.hullp(m, [(sx * 0.06, -0.01 - dy, z) for sx in (-1, 1) for dy in (0.0, 0.14) for z in (0.06, 0.09)], 'greenD')
        for k in range(4):
            r = 0.19 + k * 0.02
            pts = [(math.cos(a) * r * 1.05, -0.06 - k * 0.024, 0.07 - r + math.sin(a) * r) for a in [math.pi * 0.5 + i / 11 * 2 * math.pi for i in range(12)]]
            X.tube(m, pts, 0.012, 'green', seg=6, ink=k in (0, 3), caps=False)
        X.tube(m, [(0.2, -0.17, -0.25), (0.23, -0.18, -0.45), (0.22, -0.18, -0.6)], 0.012, 'green', seg=8)
        B.rod(m, (0.22, -0.18, -0.6), (0.22, -0.18, -0.72), 0.018, 'brass', seg=12)
        B.rod(m, (0.22, -0.18, -0.72), (0.22, -0.18, -0.76), 0.012, 'brass', seg=12)


def cord(m):
    """an orange extension cord in a loose coil on a J hook, the plug hanging out"""
    with at(m, 0.0, WF, 8.4, s=SC):
        X.tube(m, [(0.0, 0.0, 0.0), (0.0, -0.06, 0.0), (0.0, -0.08, 0.03)], 0.008, 'steelD', seg=6)
        for k in range(4):
            r = 0.15 + 0.012 * (k % 3)
            ph = k * 0.4
            pts = [(math.sin(a) * r * 0.8 + 0.01 * math.sin(a * 3 + ph), -0.06 - k * 0.011, -r + math.cos(a) * r) for a in [i / 11 * 2 * math.pi for i in range(12)]]
            X.tube(m, pts, 0.008, 'orange', seg=5, ink=k in (0, 3), caps=False)
        X.tube(m, [(0.1, -0.08, -0.28), (0.12, -0.09, -0.42), (0.1, -0.09, -0.5)], 0.007, 'orange', seg=6)
        bb(m, 0.08, 0.12, -0.11, -0.07, -0.56, -0.5, 'orange', ink=False)
        for sx in (-1, 1):
            X.hullp(m, [(0.1 + sx * 0.008 + dx, -0.09 + dy, -0.56 - dz) for dx in (-0.002, 0.002) for dy in (-0.006, 0.006) for dz in (0.0, 0.02)], 'brass', ink=False)


def garden_tools(m):
    """a rake and a spade hung on two pegs each (they reach over the next modules)"""
    with at(m, 0.0, WF, 2.4, s=SC):
        for xp in (-0.32, -0.12, 0.12, 0.32):
            B.rod(m, (xp, 0.0, 1.28), (xp, -0.07, 1.3), 0.008, 'steelD', seg=8, ink=False)
        # rake: the handle and the bow head with tines
        B.rod(m, (-0.22, -0.03, 0.05), (-0.22, -0.03, 1.32), 0.016, 'woodL', seg=12)
        X.hullp(m, [(-0.22 + sx * 0.18, -0.03 + dy, 1.36 + dz) for sx in (-1, 1) for dy in (-0.012, 0.012) for dz in (0.0, 0.02)], 'steelD')
        for i in range(12):
            x = -0.39 + i * 0.031
            X.hullp(m, [(x + dx, -0.03 + dy, 1.37) for dx in (-0.003, 0.003) for dy in (-0.004, 0.004)] +
                    [(x + dx, -0.056, 1.3) for dx in (-0.0025, 0.0025)] + [(x, -0.05, 1.29)], 'steelD', ink=False)
        # spade: the D handle, the shaft, the blade with its step
        B.rod(m, (0.22, -0.03, 0.4), (0.22, -0.03, 1.3), 0.017, 'wood', seg=12)
        X.tube(m, [(0.18, -0.03, 1.3), (0.17, -0.03, 1.4), (0.22, -0.03, 1.44), (0.27, -0.03, 1.4), (0.26, -0.03, 1.3)], 0.012, 'black', seg=8)
        X.hullp(m, [(0.22 + sx * w, -0.03 + dy, z) for (w, z) in ((0.1, 0.12), (0.095, 0.38), (0.03, 0.42)) for sx in (-1, 1) for dy in (-0.006, 0.006)] +
                [(0.22, -0.03, 0.06)], 'steel')
        B.flat_y(m, 0.14, 0.3, -0.037, 0.36, 0.38, 'steelD')


def calendar(m):
    """the pin-up calendar: a car picture (outline, shade and highlight forms) over the month grid, on a nail"""
    with at(m, 0.0, WF, 8.6, s=SC):
        X.pipe(m, (0.0, 0.0, 0.43), (0.0, -0.012, 0.43), 0.003, 'steelD', seg=8, hull='none')
        bb(m, -0.17, 0.17, -0.004, 0.0, 0.0, 0.42, 'paper', ink=False)
        A = X.art('ink', 0.05)
        A.flat(UK.rect(-1.4, -0.75, 1.4, 1.0), 'blueL')
        A.form([(-1.25, -0.3), (1.25, -0.3), (1.3, 0.05), (0.75, 0.15), (0.45, 0.55), (-0.45, 0.55), (-0.8, 0.12), (-1.28, 0.02)], 'carB', lo='carBD', hi='carBL')
        A.form([(-0.35, 0.18), (0.38, 0.18), (0.3, 0.46), (-0.25, 0.46)], 'glassC', lo='glassD')
        for u in (-0.75, 0.78):
            A.form(UK.circ(u, -0.3, 0.27, n=14), 'tyre', lo='black', hi='grey')
            A.flat(UK.circ(u, -0.3, 0.12, n=12), 'hub')
        A.flat(UK.rect(-1.28, -0.12, 1.3, -0.06), 'chrome')
        A.form(UK.circ(1.12, 0.62, 0.22, n=14), 'yellow', lo='orange')
        A.word('CLASSIC  CARS', 0.0, 0.82, 0.2, 'navy', font='display', maxw=2.4)
        X.draw_art(m, A, 0.0, 0.3, -0.0045, 0.11)
        B.flat_y(m, -0.15, 0.15, -0.0045, 0.02, 0.17, 'label')
        txt(m, 'JUNE', 0.022, 0.0, -0.006, 0.145, 'toolR', font='display')
        for r in range(4):
            for c in range(7):
                x = -0.13 + c * 0.043
                z = 0.03 + r * 0.027
                B.flat_y(m, x - 0.016, x + 0.016, -0.006, z, z + 0.02, 'cream' if (r * 7 + c) % 9 else 'toolR')


def shelf(m, cans):
    """a wall shelf: a bevelled board on two steel brackets with paint cans and a coffee can of brushes"""
    with at(m, 0.0, WF, 7.6, s=SC):
        bb(m, -0.4, 0.4, -0.22, 0.0, 0.0, 0.022, 'ply')
        for x in (-0.3, 0.3):
            X.hullp(m, [(x + dx, 0.0, z) for dx in (-0.006, 0.006) for z in (-0.18, 0.0)] + [(x + dx, -0.2, -0.003) for dx in (-0.006, 0.006)], 'steelD', ink=False)
        for i, (xx, c, art) in enumerate(cans):
            B.paint_can(m, xx, -0.11, 0.022, body='steel', label='label', art=art, drip=art if i % 2 else None)
        rc(m, 0.3, -0.12, 0.022, 0.06, 0.12, 'brass', seg=14, ch=0.004)
        for k in range(3):
            a = k * 0.4 - 0.4
            B.rod(m, (0.3 + 0.02 * k - 0.02, -0.12, 0.05), (0.3 + 0.06 * math.sin(a), -0.12 + 0.04 * math.cos(a), 0.24), 0.006, 'woodL', seg=8, ink=False)


def extinguisher(m):
    """a small fire extinguisher on its wall bracket: a red cylinder, the valve, the gauge, the hose, the label"""
    with at(m, 0.0, WF, 4.0, s=SC):
        X.hullp(m, [(sx * 0.04, dy, z) for sx in (-1, 1) for dy in (0.0, -0.012) for z in (0.0, 0.32)], 'steelD', ink=False)
        rc(m, 0.0, -0.06, 0.04, 0.045, 0.27, 'toolR', seg=14, ch=0.014)
        B.rod(m, (0.0, -0.06, 0.305), (0.0, -0.06, 0.34), 0.016, 'chrome', seg=12)
        X.hullp(m, [(dx, -0.06 + dy, 0.34 + dz) for dx in (-0.01, 0.06) for dy in (-0.008, 0.008) for dz in (0.0, 0.012)], 'black')
        rc(m, -0.022, -0.075, 0.32, 0.012, 0.006, 'paper', seg=12, axis='z', ch=0.001)
        X.tube(m, [(0.0, -0.075, 0.33), (-0.03, -0.1, 0.3), (-0.04, -0.105, 0.15)], 0.006, 'black', seg=6)
        B.flat_y(m, -0.025, 0.025, -0.1055, 0.12, 0.22, 'label')
        txt(m, 'FIRE', 0.014, 0.0, -0.106, 0.19, 'toolR', font='display', face='y-')


ART_FNS = {
    'o': lambda m: outlet(m, 0.0, 2.4),
    'b': breaker_panel,
    'h': hose,
    'r': garden_tools,
    'c': calendar,
    'f': extinguisher,
}
ART_COLS = {'f': [cb(-0.33, -1.15, 3.9, 0.33, -0.5, 6.2)]}



# ---------------------------------------------------------------- the view outside (painted into the glow panes)
def _scene_door():
    """the street seen through the garage door's window row (run x, z; entries: polygon, colour, layer): sky, the
    houses over the road with roofs and windows, a street tree, the far kerb, the hedge along the drive"""
    out = [(UK.rect(-1, 6.0, 16, 10.0), 'sky', 0)]
    for (a, b, wall, roof) in ((0.6, 5.6, 'cream', 'rust'), (6.4, 9.8, 'blueL', 'woodD'), (10.6, 15.2, 'wallU', 'rust')):
        out.append((UK.rect(a, 7.55, b, 8.45), wall, 1))
        out.append(([(a - 0.2, 8.45), (b + 0.2, 8.45), ((a + b) / 2, 9.0)], roof, 2))
        for k in range(int((b - a) / 1.3)):
            wx = a + 0.5 + k * 1.3
            out.append((UK.rect(wx, 7.8, wx + 0.5, 8.2), 'glassD', 2))
    out.append((UK.circ(7.9, 8.55, 0.75, n=10), 'greenD', 3))
    out.append((UK.circ(8.5, 8.35, 0.55, n=10), 'green', 4))
    out.append((UK.rect(-1, 6.0, 16, 7.62), 'concP', 5))
    for k in range(17):
        out.append((UK.circ(-0.5 + k, 7.25, 0.62, 0.42, n=8), 'greenD' if k % 2 else 'green', 6 + k % 2))
    return out


def _scene_side():
    """through the side window: the neighbour's fence, a tree, the sky (run x, z; polygon, colour, layer)"""
    out = [(UK.rect(-1, 8.0, 8, 15.0), 'sky', 0)]
    out.append((UK.circ(2.2, 12.6, 1.4, n=12), 'greenD', 1))
    out.append((UK.circ(3.4, 12.0, 1.1, n=12), 'green', 2))
    out.append((UK.rect(2.6, 8.0, 2.9, 11.4), 'woodD', 3))
    out.append((UK.rect(-1, 8.0, 8, 10.6), 'wood', 4))
    for k in range(10):
        out.append((UK.rect(-0.8 + k * 0.75, 8.0, -0.8 + k * 0.75 + 0.06, 10.6), 'woodD', 5))
    return out


def view(g, x0, x1, z0, z1, y, sh, scene):
    """paint the scene (run coordinates) clipped to the pane [x0, x1] x [z0, z1] (run x) on the -Y plane y of the glow
    mesh, each layer 3 mm in front of the one under it"""
    win = UK.rect(x0, z0, x1, z1)
    for (pts, c, lv) in scene:
        q = UK.clip_convex(UK.ccw(pts), win)
        if q and abs(UK.area(q)) > 1e-5:
            poly(g, [(sh(px), y - 0.003 * lv, pz) for (px, pz) in q], c, (0, -1, 0))


# ================================================================ cut runs: garage door, side door, window
DOOR_W, DOOR_H = 14.4, 12.6          # sectional door (2.4 x 2.1 m real)
SIDE_W, SIDE_H = 5.4, 12.0           # side door (0.9 x 2.0 m real)
WIN = (4.2, 9.0, 4.8)                # window: width, sill z, height


def _cut(a, b, clip):
    a2, b2 = max(a, clip[0]), min(b, clip[1])
    return (a2, b2) if b2 - a2 > 0.002 else None


def opening(m, k, n, xo, w, ztop, recess, casing=0.4, cas_d=0.12, sill=None, z_bot=0.0):
    """the wall round an opening [xo, xo + w] x [z_bot, ztop] in a run of n modules (module k, run x from -0.5): wall
    finish on the rest, a casing round it, soffits into the recess; returns the module clip (local x range of the
    opening) or None"""
    clip = (k - 0.5, k + 0.5)
    sh = lambda x: x - k
    y = WF
    cx0, cx1 = xo - casing, xo + w + casing
    for (a, b, z0, z1) in ((-0.5, cx0, 0.0, H), (cx1, n - 0.5, 0.0, H), (cx0, cx1, ztop + casing, H)) + (((cx0, cx1, 0.0, z_bot - (sill or 0.0)),) if z_bot > 0 else ()):
        c = _cut(a, b, clip)
        if c and z1 - z0 > 0.01:
            wall_face(m, x0=sh(c[0]), x1=sh(c[1]), z0=z0, z1=z1, cap=z0 < CAP and z1 > BLOCK, curb=z0 < CURB)
    lc = (-0.5, 0.5)
    # casings: the side pieces stop under the head piece, which runs across
    for (a, b) in ((cx0, xo), (xo + w, cx1)):
        c = _cut(a, b, clip)
        if c:
            m.bx(sh(c[0]), sh(c[1]), y - cas_d, y + 0.003, z_bot, ztop, 'trimW', hull='noside', bevel=True)
    c = _cut(cx0, cx1, clip)
    if c:
        m.bx(sh(c[0]), sh(c[1]), y - cas_d, y + 0.003, ztop, ztop + casing, 'trimW', hull='noside', bevel=True)
    # soffits (the recess sides and head, facing into the opening)
    yr = y + recess
    if clip[0] <= xo <= clip[1]:
        poly(m, [(sh(xo), y + 0.003, z_bot), (sh(xo), yr, z_bot), (sh(xo), yr, ztop), (sh(xo), y + 0.003, ztop)], 'wallUD', (1, 0, 0))
    if clip[0] <= xo + w <= clip[1]:
        poly(m, [(sh(xo + w), y + 0.003, z_bot), (sh(xo + w), yr, z_bot), (sh(xo + w), yr, ztop), (sh(xo + w), y + 0.003, ztop)], 'wallUD', (-1, 0, 0))
    c = _cut(xo, xo + w, clip)
    if c:
        poly(m, [(sh(c[0]), y + 0.003, ztop), (sh(c[1]), y + 0.003, ztop), (sh(c[1]), yr, ztop), (sh(c[0]), yr, ztop)], 'wallUD', (0, 0, -1))
        if z_bot > 0:
            poly(m, [(sh(c[0]), y + 0.003, z_bot), (sh(c[1]), y + 0.003, z_bot), (sh(c[1]), yr, z_bot), (sh(c[0]), yr, z_bot)], 'wallUD', (0, 0, 1))
        return (sh(c[0]), sh(c[1]))
    return None


def door_slice(m, g, k, n):
    """module k of the n-module sectional door: the wall and casing round the opening, the leaf 0.3 m back -- four
    sections, each with four raised fields (the third with the window row: panes in the glow companion), U-channel
    struts, the lift handle, the bottom seal -- the tracks and rollers either side"""
    xo = -0.5 + (n - DOOR_W) / 2
    sh = lambda x: x - k
    y = WF
    yd = y + 0.12
    lc = opening(m, k, n, xo, DOOR_W, DOOR_H, 0.12, casing=0.5)
    if lc:
        fq(m, lc[0], lc[1], yd, 0.0, DOOR_H, 'doorW')
        sec = DOOR_H / 4
        cell = (DOOR_W - 0.8) / 4
        for j in range(4):
            z0 = j * sec
            if j < 3:
                fq(m, lc[0], lc[1], yd - 0.004, z0 + sec - 0.05, z0 + sec + 0.05, 'doorS')
            for i in range(4):
                fx0 = xo + 0.4 + i * cell + 0.18
                fx1 = fx0 + cell - 0.36
                if j == 2:
                    X.bxc(m, sh(fx0), sh(fx1), yd - 0.1, yd + 0.003, z0 + 0.55, z0 + sec - 0.55, 'doorW', clip=lc)
                    for (gx0, gx1) in ((fx0 + 0.12, (fx0 + fx1) / 2 - 0.06), ((fx0 + fx1) / 2 + 0.06, fx1 - 0.12)):
                        c = _cut(sh(gx0), sh(gx1), lc)
                        if c:
                            view(g, c[0] + k, c[1] + k, z0 + 0.67, z0 + sec - 0.67, yd - 0.109, sh, _scene_door())
                            fq(m, c[0], c[1], yd - 0.105, z0 + 0.67, z0 + sec - 0.67, 'glassD')
                else:
                    X.bxc(m, sh(fx0), sh(fx1), yd - 0.07, yd + 0.003, z0 + 0.5, z0 + sec - 0.55, 'doorW', clip=lc)
                    c = _cut(sh(fx0), sh(fx1), lc)
                    if c:
                        fq(m, c[0], c[1], yd - 0.004, z0 + 0.4, z0 + 0.49, 'doorS')
        for j in range(4):
            X.bxc(m, sh(xo + 0.25), sh(xo + DOOR_W - 0.25), yd - 0.2, yd + 0.003, j * sec + sec - 0.42, j * sec + sec - 0.16, 'steel', clip=lc)
        X.bxc(m, sh(xo), sh(xo + DOOR_W), yd - 0.12, yd + 0.003, 0.0, 0.14, 'rubber', clip=lc)
        hx = xo + DOOR_W / 2
        if lc[0] + 0.1 <= sh(hx) <= lc[1] - 0.1:
            for dz in (1.8, 2.5):
                bb(m, sh(hx) - 0.1, sh(hx) + 0.1, yd - 0.22, yd + 0.006, dz - 0.1, dz + 0.1, 'steelD', ink=False)
            X.tube(m, [(sh(hx), yd - 0.2, 1.8), (sh(hx), yd - 0.45, 1.9), (sh(hx), yd - 0.45, 2.4), (sh(hx), yd - 0.2, 2.5)], 0.06, 'steelD', seg=8)
    # the vertical tracks just inside the jambs (on the recess side), the rollers in them
    for tx in (xo + 0.12, xo + DOOR_W - 0.12):
        c = _cut(tx - 0.12, tx + 0.12, (k - 0.5, k + 0.5))
        if c:
            m.bx(sh(c[0]), sh(c[1]), yd - 0.28, yd - 0.004, 0.3, DOOR_H - 0.05, 'steel', hull='none')
            if k - 0.5 <= tx <= k + 0.5:
                for j in range(5):
                    rc(m, sh(tx), yd - 0.33, 0.7 + j * 2.8, 0.13, 0.05, 'black', seg=12, ink=False)


def door_run(pal, ao, n=15):
    for k in range(n):
        m = new(pal)
        g = new(pal)
        door_slice(m, g, k, n)
        make('WG_Door%d' % k, m, ao, bevel=0.03)
        if len(g.bm.faces):
            make_glow('WG_Door%d_LED' % k, g)


def side_door_slice(m, g, k, n):
    """module k of the side door run: casing, the steel door 0.12 back with four raised panels, a half-moon window
    high up, the kick plate, the knob and the deadbolt"""
    xo = -0.5 + (n - SIDE_W) / 2
    sh = lambda x: x - k
    y = WF
    yd = y + 0.12
    lc = opening(m, k, n, xo, SIDE_W, SIDE_H, 0.12, casing=0.4, cas_d=0.14)
    if not lc:
        return
    fq(m, lc[0], lc[1], yd, 0.0, SIDE_H, 'steel')
    for (px0, px1, pz0, pz1) in ((0.5, 2.5, 0.7, 3.6), (2.9, 4.9, 0.7, 3.6), (0.5, 2.5, 4.2, 7.6), (2.9, 4.9, 4.2, 7.6)):
        X.bxc(m, sh(xo + px0), sh(xo + px1), yd - 0.07, yd + 0.003, pz0, pz1, 'steel', clip=lc)
        c = _cut(sh(xo + px0), sh(xo + px1), lc)
        if c:
            fq(m, c[0], c[1], yd - 0.004, pz0 - 0.1, pz0 - 0.01, 'steelD')
    X.bxc(m, sh(xo + 0.4), sh(xo + SIDE_W - 0.4), yd - 0.05, yd + 0.003, 0.15, 0.55, 'chrome', clip=lc)
    cxw = xo + SIDE_W / 2
    pts = [(cxw + math.cos(a) * 1.9, 8.4 + math.sin(a) * 1.9) for a in [i / 12 * math.pi for i in range(13)]]
    X.polyc(m, [(sh(px), yd - 0.004, pz) for (px, pz) in pts], 'trimW', (0, -1, 0), clip=lc)
    pts2 = [(cxw + math.cos(a) * 1.65, 8.55 + math.sin(a) * 1.65) for a in [i / 12 * math.pi for i in range(13)]]
    X.polyc(g, [(sh(px), yd - 0.012, pz) for (px, pz) in pts2], 'sky', (0, -1, 0), clip=lc)
    X.polyc(m, [(sh(px), yd - 0.008, pz) for (px, pz) in pts2], 'glassD', (0, -1, 0), clip=lc)
    for bi, a in enumerate((math.pi / 3, 2 * math.pi / 3)):
        x0, z0, x1, z1 = cxw, 8.55, cxw + math.cos(a) * 1.65, 8.55 + math.sin(a) * 1.65
        nx, nz = -(z1 - z0), (x1 - x0)
        L = math.hypot(nx, nz)
        nx, nz = nx / L * 0.05, nz / L * 0.05
        yb_ = yd - 0.016 - 0.004 * bi
        X.polyc(m, [(sh(x0 - nx), yb_, z0 - nz), (sh(x1 - nx), yb_, z1 - nz), (sh(x1 + nx), yb_, z1 + nz), (sh(x0 + nx), yb_, z0 + nz)],
                'trimW', (0, -1, 0), clip=lc)
    kx = xo + SIDE_W - 0.55
    if lc[0] + 0.3 <= sh(kx) <= lc[1] - 0.3:
        with at(m, sh(kx), yd, 5.4, rx=90):
            X.ccyl(m, 0.0, 0.0, -0.007, 0.36, 0.064, 'brass', ch=0.02, seg=16)
            X.ccyl(m, 0.0, 0.0, 0.05, 0.12, 0.25, 'brass', ch=0.04, seg=14)
            X.ccyl(m, 0.0, 0.0, 0.3, 0.3, 0.3, 'brass', ch=0.12, seg=16)
        with at(m, sh(kx), yd, 6.6, rx=90):
            X.ccyl(m, 0.0, 0.0, -0.007, 0.26, 0.124, 'brass', ch=0.04, seg=16)
            X.hullp(m, [(dx, dy, 0.12 + dz) for dx in (-0.05, 0.05) for dy in (-0.18, 0.18) for dz in (0.0, 0.05)], 'brass', ink=False)


def side_door_run(pal, ao, n=7):
    for k in range(n):
        m = new(pal)
        g = new(pal)
        side_door_slice(m, g, k, n)
        make('WG_Side%d' % k, m, ao, bevel=0.03)
        if len(g.bm.faces):
            make_glow('WG_Side%d_LED' % k, g)


def window_slice(m, g, k, n):
    """module k of the window run: the wall round it, a 0.45 m reveal, the painted timber sash (stiles, rails, a
    mullion), the projecting sill with a coffee can of nails on it; panes in the glow companion"""
    w, zs, hh = WIN
    xo = -0.5 + (n - w) / 2
    sh = lambda x: x - k
    y = WF
    yr = y + 0.45
    lc = opening(m, k, n, xo, w, zs + hh, 0.45, casing=0.35, z_bot=zs, sill=0.25)
    c = _cut(xo - 0.5, xo + w + 0.5, (k - 0.5, k + 0.5))
    if c:   # the sill under the casing: a moulded projecting board
        m.bx(sh(c[0]), sh(c[1]), y - 0.35, y + 0.003, zs - 0.25, zs, 'trimW', hull='noside', bevel=True)
    if lc:
        view(g, lc[0] + k, lc[1] + k, zs, zs + hh, yr, sh, _scene_side())
        for (fx0, fx1) in ((xo, xo + 0.22), (xo + w - 0.22, xo + w)):
            X.bxc(m, sh(fx0), sh(fx1), yr - 0.14, yr - 0.02, zs, zs + hh, 'trimW', clip=lc)
        for (mz0, mz1) in ((zs + 0.22, zs + hh / 2 - 0.08), (zs + hh / 2 + 0.08, zs + hh - 0.22)):
            X.bxc(m, sh(xo + w / 2 - 0.09), sh(xo + w / 2 + 0.09), yr - 0.15, yr - 0.03, mz0, mz1, 'trimW', clip=lc)
        for (fz0, fz1) in ((zs, zs + 0.22), (zs + hh - 0.22, zs + hh), (zs + hh / 2 - 0.08, zs + hh / 2 + 0.08)):
            X.bxc(m, sh(xo + 0.22), sh(xo + w - 0.22), yr - 0.13, yr - 0.03, fz0, fz1, 'trimW', clip=lc)
    if k == 1:
        with at(m, 0.0, y - 0.17, zs, s=SC):
            rc(m, 0.0, 0.0, 0.0, 0.05, 0.12, 'navy', seg=14, ch=0.004)
            band(m, 0.0, 0.0, 0.108, 0.047, 0.052, 0.008, 'chrome', seg=14)
            for i in range(6):
                a = i * 1.1
                B.rod(m, (math.cos(a) * 0.02, math.sin(a) * 0.02, 0.06), (math.cos(a) * 0.03, math.sin(a) * 0.03, 0.15), 0.003, 'steel', seg=6, ink=False)


def window_run(pal, ao, n=6):
    for k in range(n):
        m = new(pal)
        g = new(pal)
        window_slice(m, g, k, n)
        make('WG_Win%d' % k, m, ao, bevel=0.03)
        if len(g.bm.faces):
            make_glow('WG_Win%d_LED' % k, g)


# ================================================================ walls
def build_walls(pal, ao):
    m = new(pal); wall_face(m); make('WG', m, ao)
    # beside an inside corner the mouldings stop short of the corner (the other wall's mouldings run into it)
    m = new(pal); wall_face(m, cut=(0.12, 0.0)); make('WG_EndL', m, ao)
    m = new(pal); wall_face(m, cut=(0.0, 0.12)); make('WG_EndR', m, ao)
    corner(pal, ao)
    for code, fn in ART_FNS.items():
        m = new(pal); wall_face(m); fn(m)
        make('WG_' + code.upper() if code.upper() != code else 'WG_' + code, m, ao, bevel=0.02, cols=ART_COLS.get(code))
    door_run(pal, ao)
    side_door_run(pal, ao)
    window_run(pal, ao)


# ================================================================ gate, trail, hatch, stand
def build_gate(pal, ao):
    """the gate: a galvanised access collar round the 3 m x 3.3 m opening (riveted, hazard tape on the lips), the wall
    over it on both faces (the cells either side keep their own modules), a cardboard sign taped up with a marker
    arrow and a wrench doodle, a clamp work light hung on the collar"""
    m = new(pal)
    wall_face(m, x0=-1.5, x1=1.5, z0=3.66, z1=H, curb=False)
    with at(m, 0, 0, 0, deg=180):
        wall_face(m, x0=-1.5, x1=1.5, z0=3.66, z1=H, curb=False)
    for (a, b) in ((-1.86, -1.495), (1.495, 1.86)):
        bb(m, a, b, -0.62, 0.62, 0.0, 3.3, 'steel')
    bb(m, -1.86, 1.86, -0.62, 0.62, 3.3, 3.66, 'steel')
    for sx in (-1, 1):
        X.bolts(m, [(sx * 1.68, 0.25 + k * 0.42) for k in range(8)], -0.62, 'steelD', s=0.07, d=0.02)
        for k in range(5):
            z0 = 0.2 + k * 0.6
            poly(m, [(sx * 1.53, -0.626, z0), (sx * 1.83, -0.626, z0 + 0.15), (sx * 1.83, -0.626, z0 + 0.35), (sx * 1.53, -0.626, z0 + 0.2)], 'hazY', (0, -1, 0))
    X.bolts(m, [(-1.5 + k * 0.5, 3.48) for k in range(7)], -0.62, 'steelD', s=0.07, d=0.02)
    # the cardboard sign, taped at its corners, marker lettering and an arrow, a wrench doodle
    with at(m, 0.0, -0.503, 4.6):
        bb(m, -1.6, 1.6, -0.04, 0.0, 0.0, 2.0, 'cardb', ink=False)
        for (tx, tz) in ((-1.55, 1.95), (1.55, 1.95), (-1.55, 0.05), (1.55, 0.05)):
            poly(m, [(tx - 0.25, -0.044, tz - 0.08), (tx + 0.25, -0.044, tz + 0.08), (tx + 0.22, -0.044, tz + 0.2), (tx - 0.28, -0.044, tz + 0.04)], 'cardbL', (0, -1, 0))
        txt(m, 'WORKSHOP', 0.42, 0.25, -0.046, 1.25, 'black', font='cond', maxw=2.2)
        A = X.art('black', 0.04)
        A.form([(-1.1, -0.12), (0.45, -0.12), (0.45, -0.35), (1.1, 0.0), (0.45, 0.35), (0.45, 0.12), (-1.1, 0.12)], 'toolR', lo='toolRD')
        X.draw_art(m, A, 0.3, 0.62, -0.046, 0.6)
        A = X.art('black', 0.05)
        A.form([(-0.9, -0.12), (0.5, -0.12), (0.5, 0.12), (-0.9, 0.12)], 'steel', lo='steelD')
        A.form(UK.circ(0.75, 0.0, 0.32, n=12), 'steel', lo='steelD', hi='chrome')
        A.flat(UK.circ(0.75, 0.0, 0.14, n=8), 'cardb')
        A.form([(-1.25, -0.3), (-0.85, -0.2), (-0.85, 0.2), (-1.25, 0.3), (-1.05, 0.0)], 'steel', lo='steelD')
        X.draw_art(m, A, -1.05, 1.3, -0.046, 0.3)
    # a clamp work light hung on the collar: the reflector bowl on a spring clamp, its cord looping down
    with at(m, 1.68, -0.62, 3.66, s=SC):
        X.hullp(m, [(dx, dy, dz) for dx in (-0.02, 0.02) for dy in (-0.012, -0.001) for dz in (-0.03, 0.03)], 'black', ink=False)
        with at(m, 0.0, -0.06, -0.02, rx=-30):
            rc(m, 0.0, 0.0, -0.1, 0.03, 0.1, 'chrome', seg=16, ch=0.008, r_top=0.1)
        X.tube(m, [(0.0, -0.01, -0.03), (0.03, -0.02, -0.15), (0.02, -0.03, -0.4), (-0.02, -0.03, -0.55)], 0.005, 'black', seg=6, ink=False)
    make('GateFrame', m, ao, bevel=0.03, cols=[cb(-1.86, -0.62, 0, -1.5, 0.62, 3.6), cb(1.5, -0.62, 0, 1.86, 0.62, 3.6)])
    g = new(pal)
    with at(g, 1.68, -0.62, 3.66, s=SC):
        with at(g, 0.0, -0.06, -0.02, rx=-30):
            disc(g, 0.0, 0.0, -0.095, 0.085, 'lampW', seg=14)
    make_glow('GateFrame_LED', g)
    X.shutter(F, pal, 'GateShutter', 'steel', 'chrome', 'hazY', 'black', label='KEEP CLEAR', label_c='black', label_bg='hazY')


def build_trail(pal, ao):
    """1 m trail modules along Blender Y (the inner face looks +X): the room's finish turned to face the corridor, with
    an outlet, a conduit or an extension-cord hook"""
    for name, art in (('TrailWall', None), ('TrailWall_B', 'o')):
        m = new(pal)
        with at(m, -0.25, 0.0, 0.0, deg=90):
            wall_face(m, mh='noend')
            if art:
                ART_FNS[art](m)
        make(name, m, ao, bevel=0.02)


def build_hatch(pal, ao):
    """the exit pad: a floor drain -- a cast round grate with radial slots in a concrete collar, a rust stain"""
    m = new(pal)
    rc(m, 0.0, 0.0, 0.0, 1.3, 0.08, 'concP', seg=16, ch=0.03)
    rc(m, 0.0, 0.0, 0.0, 1.0, 0.11, 'steelD', seg=16, ch=0.025)
    band(m, 0.0, 0.0, 0.1, 0.86, 0.98, 0.014, 'steel', seg=16, ink=False)
    for i in range(12):
        a = i / 12 * 2 * math.pi
        ca, sa = math.cos(a), math.sin(a)
        poly(m, [(ca * 0.2 - sa * 0.04, sa * 0.2 + ca * 0.04, 0.113), (ca * 0.78 - sa * 0.06, sa * 0.78 + ca * 0.06, 0.113),
                 (ca * 0.78 + sa * 0.06, sa * 0.78 - ca * 0.06, 0.113), (ca * 0.2 + sa * 0.04, sa * 0.2 - ca * 0.04, 0.113)], 'black', (0, 0, 1))
    rc(m, 0.0, 0.0, 0.1, 0.16, 0.03, 'steel', seg=14, ch=0.01)
    poly(m, [(1.05 + 0.2 * math.cos(a), 0.3 + 0.5 * math.sin(a), 0.084) for a in [i / 10 * 2 * math.pi for i in range(10)]], 'rust', (0, 0, 1))
    make('Hatch', m, ao, bevel=0.015)


def build_stand(pal, ao):
    """the weapon stand: a roll of duct tape lying flat (x6), its loose end hanging down one side"""
    m = new(pal)
    with at(m, 0.0, 0.0, 0.0, s=SC):
        band(m, 0.0, 0.0, 0.0, 0.038, 0.078, 0.085, 'chrome', seg=18, ink=True)
        band(m, 0.0, 0.0, 0.0, 0.035, 0.0385, 0.0855, 'cardb', seg=18)
        for k in range(1, 3):
            r = 0.042 + k * 0.011
            band(m, 0.0, 0.0, 0.0852, r, r + 0.0015, 0.0006, 'steel', seg=18)
        X.hullp(m, [(0.078 + dx, dy, z) for dx in (0.0, 0.002) for dy in (-0.024, 0.024) for z in (0.02, 0.085)] +
                [(0.082, dy, 0.0) for dy in (-0.022, 0.026)], 'chrome', ink=False)
    make('Stand', m, ao, cols=[cb(-0.48, -0.48, 0.0, 0.48, 0.48, 0.52)])


# ================================================================ ceiling bays (hang from z = 0 = the ceiling), [4, 4]
def joists(m, y0=-2.0, y1=2.0):
    """two exposed joists across the bay (along X, 2 m apart, 1.1 m deep), a grain line down each face"""
    for yy in (-1.0, 1.0):
        bb(m, -2.0, 2.0, yy - 0.15, yy + 0.15, -1.1, -0.009, 'joist', ch=0.03)
        fq(m, -1.96, 1.96, yy - 0.153, -0.8, -0.76, 'grain')


def shop_light(m, g, x=0.0, y=0.0, drop=2.6):
    """a twin-tube fluorescent shop light (x6: 7.2 m) on two chains: the white reflector, the ballast cover, end caps,
    the two tubes (glow companion), a pull-chain"""
    zt = -1.1
    L = 7.2
    for sx in (-1, 1):
        X.chain(m, (x + sx * 2.4, y, zt), (x + sx * 2.4, y, zt - drop + 0.3), 'steel', link=0.3, t=0.04)
        X.hullp(m, [(x + sx * 2.4 + dx, y + dy, zt - drop + 0.3 + dz) for dx in (-0.06, 0.06) for dy in (-0.06, 0.06) for dz in (0.07, -0.13)], 'steel', ink=False)
    z = zt - drop
    X.soft_hull(m, [(x + sx * L / 2, y + sy * w, z + dz) for sx in (-1, 0, 1) for (w, dz) in ((0.75, -0.3), (0.55, 0.12), (0.25, 0.32)) for sy in (-1, 1)], 'trimW', bulge=0.02)
    bb(m, x - L / 2 + 0.4, x + L / 2 - 0.4, y - 0.24, y + 0.24, z + 0.31, z + 0.49, 'trimW')
    for sx in (-1, 1):
        bb(m, x + sx * (L / 2 - 0.1) - 0.14, x + sx * (L / 2 - 0.1) + 0.14, y - 0.6, y + 0.6, z - 0.42, z + 0.05, 'steel', ink=False)
    for sy in (-1, 1):
        B.rod(g, (x - L / 2 + 0.25, y + sy * 0.3, z - 0.26), (x + L / 2 - 0.25, y + sy * 0.3, z - 0.26), 0.14, 'tubeW', seg=10, ink=False)
    X.chain(m, (x + 1.2, y, z - 0.3), (x + 1.2, y, z - 2.0), 'brass', link=0.12, t=0.02)
    rc(m, x + 1.2, y, z - 2.2, 0.06, 0.2, 'brass', seg=10, ch=0.02)


def opener(m, g):
    """the garage door opener: the motor head with its cover and light lens, the long T-rail toward the door with its
    carriage and the hanger straps"""
    z = -1.1
    bb(m, -1.4, 1.4, -2.0, 0.4, z - 1.6, z - 0.2, 'trimW')
    bb(m, -1.2, 1.2, -2.06, -1.9, z - 1.4, z - 0.4, 'steel', ink=False)
    txt(m, 'HOISTPRO', 0.22, 0.0, -2.065, z - 1.05, 'navy', font='cond', maxw=2.0)
    for sx in (-1, 1):
        X.hullp(m, [(sx * 1.1 + dx, -0.8 + dy, z - 0.2 + dz) for dx in (-0.06, 0.06) for dy in (-0.5, 0.5) for dz in (0.0, 1.1)], 'steelD', ink=False)
    bb(m, -0.2, 0.2, -2.0 - 16.0, -2.0, z - 1.2, z - 0.9, 'steel')
    bb(m, -0.35, 0.35, -9.0, -7.4, z - 1.5, z - 1.15, 'steelD')
    for yy in (-6.0, -13.0):
        X.hullp(m, [(dx, yy + dy, z + dz) for dx in (-0.05, 0.05) for dy in (-0.08, 0.08) for dz in (0.0, -1.0)], 'steelD', ink=False)
    X.hullp(g, [(sx * 1.0, sy * 0.6 - 0.8, z - 1.62) for sx in (-1, 1) for sy in (-1, 1)] + [(0, -0.8, z - 1.7)], 'lampW', ink=False)


def build_ceiling(pal, ao):
    m = new(pal); joists(m); make('Roof_J', m, ao, bevel=0.03)
    m = new(pal); g = new(pal); joists(m); shop_light(m, g); make('Roof_L', m, ao, bevel=0.03); make_glow('Roof_L_LED', g)
    m = new(pal); g = new(pal); joists(m); opener(m, g); make('Roof_D', m, ao, bevel=0.03); make_glow('Roof_D_LED', g)


# ================================================================ floor marks (layer 0.01)
def build_floor(pal, ao):
    m = new(pal)    # an oil stain (a lobed dark pool with a lighter edge), 2 x 2
    rnd = random.Random(3)
    pts = []
    for i in range(18):
        a = i / 18 * 2 * math.pi
        r = 0.85 * (1 + 0.18 * math.sin(a * 3 + 0.5) + rnd.uniform(-0.06, 0.06))
        pts.append((math.cos(a) * r, math.sin(a) * r * 0.8, 0.004))
    poly(m, pts, 'concD', (0, 0, 1))
    poly(m, [(x * 0.82, y * 0.82, 0.0075) for (x, y, z) in pts], 'oil', (0, 0, 1))
    for (cx, cy, r) in ((1.0, 0.3, 0.12), (-0.9, -0.4, 0.08), (0.4, -0.85, 0.1)):
        disc(m, cx, cy, 0.011, r, 'oil', seg=10)
    make('F_Oil', m, ao)
    # a floor drain [2, 2]: the damp dished ring round it, the rust run into it, the cast grate (rim, slots, boss)
    m = new(pal)
    rnd = random.Random(21)
    ring = []
    for i in range(16):
        a = i / 16 * 2 * math.pi
        r = 0.92 * (1 + 0.07 * math.sin(a * 3 + 1.0) + rnd.uniform(-0.03, 0.03))
        ring.append((math.cos(a) * r, math.sin(a) * r * 0.94, 0.004))
    poly(m, ring, 'concD', (0, 0, 1))
    poly(m, [(0.42, -0.16, 0.008), (0.78, -0.3, 0.008), (0.96, -0.36, 0.008), (0.99, -0.22, 0.008), (0.8, -0.08, 0.008), (0.45, 0.06, 0.008)], 'rust', (0, 0, 1))
    disc(m, 0.0, 0.0, 0.012, 0.52, 'steelD', seg=16)
    disc(m, 0.0, 0.0, 0.016, 0.45, 'black', seg=16)
    for k in range(12):
        a = k / 12 * 2 * math.pi
        ca, sa = math.cos(a), math.sin(a)
        poly(m, [(ca * r - sa * w, sa * r + ca * w, 0.02) for (r, w) in ((0.13, -0.022), (0.45, -0.04), (0.45, 0.04), (0.13, 0.022))], 'steelD', (0, 0, 1))
    disc(m, 0.0, 0.0, 0.024, 0.15, 'steelD', seg=12)
    disc(m, 0.0, 0.0, 0.028, 0.05, 'black', seg=6)
    make('F_Drain', m, ao)
    # a trench drain across the door apron (1 m along X, for runs): the cut margin, the galvanised frame, the dark
    # channel, the cross bars of the grating, the frame bolts
    m = new(pal)
    uq(m, -0.497, 0.497, -0.36, 0.36, 0.004, 'concD')
    uq(m, -0.497, 0.497, -0.3, 0.3, 0.008, 'steel')
    uq(m, -0.497, 0.497, -0.24, 0.24, 0.012, 'black')
    for k in range(8):
        x = -0.5 + 0.0625 + k * 0.125
        uq(m, x - 0.022, x + 0.022, -0.24, 0.24, 0.016, 'steelD')
    uq(m, -0.497, 0.497, -0.015, 0.015, 0.02, 'steelD')
    for sy in (-1, 1):
        disc(m, 0.0, sy * 0.27, 0.012, 0.022, 'chrome', seg=6)
    make('F_Trench', m, ao)
    # a painted bay line (1 m along X, for runs): the worn yellow stripe in three chipped lengths, tyre scuffs over it
    m = new(pal)
    rnd = random.Random(31)
    cuts = [-0.497, rnd.uniform(-0.25, -0.1), rnd.uniform(0.15, 0.3), 0.497]
    for i in range(3):
        x0, x1 = cuts[i] + (0.025 if i else 0.0), cuts[i + 1]
        xs = [x0 + (x1 - x0) * t for t in (0.0, 0.33, 0.67, 1.0)]
        top = [(x, 0.18 + rnd.uniform(-0.02, 0.0), 0.004) for x in xs]
        bot = [(x, -0.18 + rnd.uniform(0.0, 0.02), 0.004) for x in xs]
        for j in range(3):
            poly(m, [bot[j], bot[j + 1], top[j + 1], top[j]], 'hazY', (0, 0, 1))
    for (cx, w) in ((rnd.uniform(-0.4, -0.1), 0.12), (rnd.uniform(0.1, 0.4), 0.08)):
        poly(m, [(cx - w, -0.12, 0.008), (cx + w, -0.09, 0.008), (cx + w * 0.8, 0.1, 0.008), (cx - w * 1.1, 0.06, 0.008)], 'concD', (0, 0, 1))
    make('F_Line', m, ao)
    # a flattened appliance carton laid under the work as a drip sheet [4, 4]: the sheet, a half-folded flap, the fold
    # creases, parcel tape over a split, the printed THIS WAY UP arrows and the maker's band, oil drips soaked in
    m = new(pal)
    rnd = random.Random(8)
    out = [(-1.85, -1.7), (1.8, -1.82), (1.88, 1.6), (-1.7, 1.78)]
    X.hullp(m, [(x, y, z) for (x, y) in out for z in (0.0, 0.025)], 'cardb')
    X.hullp(m, [(x, y, z) for (x, y, z) in ((-1.8, 1.72, 0.025), (1.84, 1.62, 0.025), (1.8, 1.6, 0.06), (-1.78, 1.7, 0.06),
                                             (-1.6, 2.45, 0.32), (1.62, 2.38, 0.3), (1.6, 2.36, 0.33), (-1.62, 2.43, 0.35))], 'cardbD')
    for (y0, y1) in ((-0.62, -0.58), (0.58, 0.62)):
        uq(m, -1.8, 1.82, y0, y1, 0.029, 'cardbD')
    uq(m, -0.4, 0.5, -1.5, 1.4, 0.033, 'cardbL')   # the parcel tape over the split
    uq(m, -1.6, 1.6, -1.45, -1.05, 0.029, 'navy')    # the maker's band
    for k in range(5):
        uq(m, -1.45 + k * 0.62, -1.15 + k * 0.62, -1.38, -1.12, 0.037, 'label')
    for cx in (-1.0, 1.15):   # THIS WAY UP: two arrows over a bar
        poly(m, [(cx - 0.25, 0.9, 0.029), (cx + 0.25, 0.9, 0.029), (cx + 0.25, 0.98, 0.029), (cx - 0.25, 0.98, 0.029)], 'black', (0, 0, 1))
        for dx in (-0.12, 0.12):
            poly(m, [(cx + dx - 0.07, 1.05, 0.029), (cx + dx + 0.07, 1.05, 0.029), (cx + dx + 0.07, 1.25, 0.029), (cx + dx + 0.14, 1.25, 0.029),
                     (cx + dx, 1.42, 0.029), (cx + dx - 0.14, 1.25, 0.029), (cx + dx - 0.07, 1.25, 0.029)], 'black', (0, 0, 1))
    for i in range(5):   # oil drips soaked in, a darker ring round each
        cx, cy, r = rnd.uniform(-1.3, 1.3), rnd.uniform(-0.4, 0.4) + (0.0 if i < 4 else 0.0), rnd.uniform(0.08, 0.2)
        disc(m, cx, cy, 0.041 + i * 0.007, r * 1.3, 'cardbD', seg=8)
        disc(m, cx, cy, 0.0445 + i * 0.007, r, 'oil', seg=8)
    make('F_Card', m, ao)
    # a painter's drop cloth [6, 6]: the blue tarp lying in loose folds, one edge rolled, grommets along the hems,
    # splashes of the paints used on the shelves
    m = new(pal)
    rnd = random.Random(12)
    rim = []
    for i in range(14):
        a = i / 14 * 2 * math.pi + 0.2
        r = 2.75 / max(abs(math.cos(a)), abs(math.sin(a))) * rnd.uniform(0.93, 1.0)
        rim.append((math.cos(a) * min(r, 2.9), math.sin(a) * min(r, 2.9)))
    X.hullp(m, [(x, y, z) for (x, y) in rim for z in (0.0, 0.018)], 'blue')
    for (x0, y0, x1, y1) in ((-2.4, -1.0, 2.3, -0.7), (-2.2, 0.9, 2.5, 1.4), (-0.6, -2.4, -0.2, 2.3)):   # loose folds
        X.soft_hull(m, [(x0, y0, 0.018), (x1, y1, 0.018), (x1 + 0.25, y1 + 0.05, 0.018), (x0 + 0.25, y0 + 0.05, 0.018),
                        ((x0 + x1) / 2 + 0.12, (y0 + y1) / 2 + 0.02, 0.09)], 'blue', ink=False, bulge=0.04, near=0.3)
    X.tube(m, [(-2.6, 2.55, 0.1), (0.0, 2.65, 0.11), (2.6, 2.5, 0.1)], 0.1, 'blue', seg=6)
    for k in range(7):
        t = -2.4 + k * 0.78
        disc(m, t, -2.62, 0.021, 0.05, 'steel', seg=6)
    zs = 0.021
    for (c, n) in (('cream', 4), ('green', 3), ('orange', 2), ('yellow', 2)):
        for i in range(n):
            cx, cy = rnd.uniform(-2.3, 2.3), rnd.uniform(-2.3, 2.1)
            if abs(cx + 0.4) < 0.4 or abs(cy + 0.85) < 0.35 or abs(cy - 1.15) < 0.45:
                continue   # keep the splashes off the folds
            r = rnd.uniform(0.08, 0.22)
            zs += 0.0035
            pts = [(cx + math.cos(a) * r * (1 + 0.3 * math.sin(a * 5 + i)), cy + math.sin(a) * r * (1 + 0.3 * math.sin(a * 5 + i)), zs) for a in [j / 9 * 2 * math.pi for j in range(9)]]
            poly(m, pts, c, (0, 0, 1))
    make('F_Tarp', m, ao)


def build_struct(pal, ao):
    build_walls(pal, ao)
    build_gate(pal, ao)
    build_trail(pal, ao)
    build_hatch(pal, ao)
    build_stand(pal, ao)
    build_ceiling(pal, ao)
    build_floor(pal, ao)
