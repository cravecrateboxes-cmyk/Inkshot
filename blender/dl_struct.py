"""kit-derelictlab structure (see dl_base.py): the decayed wall finish (a faded teal dado over a concrete skirting,
cream-painted concrete above with damp streaks under the roof, a cable tray, a pipe run and a conduit at fixed
heights so they run on from module to module), its variants (WL_P a concrete pilaster with a dead bulkhead lamp and
a fire point, WL_V a vent grille with a damp stain, moss at its foot and a loose cable, WL_EL / WL_ER beside an
inside corner: the runs stop short where the other wall's pass), the window run (WL_Win0-3: a
4 m steel factory window, 6.5 m tall, panes missing and cracked, the overgrown grounds outside; WL_Win*_LED its
daylight), the wall art (WL_Pos a faded safety poster, WL_Board a peeling notice board, WL_Sign the department
sign, WL_Exit an unlit exit sign), CornerL, the roof bays [8, 8] at 10 m (Roof_A intact with a dusty skylight and
Roof_A_LED its daylight, Roof_B half fallen in, Roof_C stripped to the trusses, open to the sky), the gate (a blast
door frame), trail walls (the overgrown service alley between the buildings), hatch, stand."""
import math
import random

from dl_base import *  # noqa: F401,F403
import dl_base as B
import mx_lib as X

WF = -0.5
SK, DADO, BAND = 0.15, 1.4, 1.48
TRAY, PIPE, COND = 3.2, 4.1, 2.35


def wall_face(m, rnd, x0=-0.5, x1=0.5, z0=0.0, z1=H, fixtures=True, cut=None, ends=(0.0, 0.0)):
    """the finish on the plane y = -0.5 between x0 and x1 (cut: (a, b) an opening left out between z a and b; ends:
    the tray, pipe and conduit runs stop that far short of x0 / x1, beside an inside corner where the other wall's
    runs pass)"""
    y = WF

    def q(a, b, za, zb, c, d=0.0):
        if cut and za < cut[1] and zb > cut[0]:
            if za < cut[0]:
                flat_y(m, a, b, y - d, za, cut[0], c)
            if zb > cut[1]:
                flat_y(m, a, b, y - d, cut[1], zb, c)
            return
        flat_y(m, a, b, y - d, za, zb, c)
    q(x0, x1, 0.0, SK, 'concD')
    q(x0, x1, SK, DADO, 'tealP')
    q(x0, x1, DADO, BAND, 'tealD')
    q(x0, x1, BAND, H - 0.5, 'cream')
    q(x0, x1, H - 0.5, H, 'concD')
    # peeling paint on the dado (concrete showing through), damp streaks under the roof line
    for k in range(2):
        cx, cz = rnd.uniform(x0 + 0.15, x1 - 0.15), rnd.uniform(SK + 0.2, DADO - 0.25)
        if not cut or cz > cut[1] or cz < cut[0]:
            B.patch_y(m, rnd, cx, cz, y - 0.004 - 0.004 * k, rnd.uniform(0.08, 0.18), rnd.uniform(0.06, 0.15), 'conc')
    if rnd.random() < 0.6:
        cx = rnd.uniform(x0 + 0.2, x1 - 0.2)
        L = rnd.uniform(1.5, 4.0)
        if not cut:
            poly(m, [(cx - 0.06, y - 0.004, H - 0.5), (cx + 0.08, y - 0.004, H - 0.5), (cx + 0.02, y - 0.004, H - 0.5 - L), (cx - 0.03, y - 0.004, H - 0.5 - L * 0.8)], 'stain', (0, -1, 0))
    if not fixtures:
        return
    # the cable tray (a galvanised ladder tray on brackets with cables in it), the pipe run, a conduit
    x0, x1 = x0 + ends[0], x1 - ends[1]
    if not cut or TRAY > cut[1] or TRAY < cut[0]:
        m.bx(x0, x1, y - 0.32, y - 0.3, TRAY - 0.06, TRAY + 0.04, 'galv', hull='none', cull='')
        m.bx(x0, x1, y - 0.06, y - 0.04, TRAY - 0.06, TRAY + 0.04, 'galv', hull='none')
        m.bx(x0, x1, y - 0.3, y - 0.06, TRAY - 0.065, TRAY - 0.05, 'galv', hull='none')
        for k, (cy, c) in enumerate(((-0.12, 'cable'), (-0.18, 'black'), (-0.25, 'cable'))):
            m.cy((x0, y + cy, TRAY - 0.02 + 0.006 * k), 0.025, 0.025, x1 - x0, c, seg=6, rot=(0, 90, 0), hull='none', caps=False)
        bb(m, -0.02, 0.02, y - 0.33, y + 0.004, TRAY - 0.12, TRAY - 0.065, 'steelD', ink=False)
    if not cut or PIPE + 0.4 < cut[0] or PIPE - 0.2 > cut[1]:
        m.cy((x0, y - 0.18, PIPE), 0.09, 0.09, x1 - x0, 'rust', seg=10, rot=(0, 90, 0), hull='none', caps=False)
        m.cy((x0, y - 0.16, PIPE + 0.3), 0.06, 0.06, x1 - x0, 'steelD', seg=10, rot=(0, 90, 0), hull='none', caps=False)
        bb(m, 0.2, 0.26, y - 0.29, y + 0.004, PIPE - 0.12, PIPE + 0.42, 'steelD', ink=False)
    if not cut or COND > cut[1] or COND < cut[0]:
        m.cy((x0 + 0.003, y - 0.03, COND), 0.022, 0.022, x1 - x0 - 0.006, 'galv', seg=6, rot=(0, 90, 0), hull='none', caps=False)


def wall(pal, ao, name, kind):
    m = new(pal)
    rnd = random.Random({'': 1, 'P': 2, 'V': 3}[kind])
    wall_face(m, rnd)
    if kind == 'P':
        # a concrete pilaster with spalled corners, a dead bulkhead lamp, a fire point
        bb(m, -0.3, 0.3, -0.78, -0.48, 0.0, H - 0.72, 'conc', ch=0.03)   # up to the roof beam's soffit
        for z in (2.1, 6.4):
            B.chunk(m, rnd, 0.28, -0.76, z, 0.08, 'concD', flat=0.8)
        B.rebar(m, rnd, (0.27, -0.77, 6.45), n=2, L=0.25)
        flat_y(m, -0.27, 0.27, -0.783, 0.15, DADO, 'tealP')
        flat_y(m, -0.27, 0.27, -0.786, DADO, BAND, 'tealD')
        with at(m, 0.0, -0.78, 5.6):
            bb(m, -0.18, 0.18, -0.08, 0.0, -0.12, 0.12, 'galv', ink=False)
            X.hullp(m, [(sx * 0.15, y, z) for sx in (-1, 1) for y in (-0.08, -0.13) for z in (-0.09, 0.09)], 'glassD', ink=False)
            for k in range(3):
                bb(m, -0.155 + k * 0.15, -0.145 + k * 0.15, -0.15, -0.136, -0.1, 0.1, 'galv', ink=False)
        with at(m, 0.0, -0.78, 1.55):
            bb(m, -0.2, 0.2, -0.02, 0.0, 0.0, 0.45, 'signR', ink=False)
            txt(m, 'FIRE POINT', 0.045, 0.0, -0.023, 0.37, 'paper', font='display', maxw=0.36)
            with at(m, 0.0, -0.13, 0.12):
                X.ccyl(m, 0.0, 0.0, -0.12, 0.08, 0.32, 'signR', ch=0.02, seg=10)
                m.cy((0, 0, 0.2), 0.03, 0.02, 0.06, 'black', seg=6, hull='none')
            bb(m, -0.1, 0.1, -0.06, -0.02, 0.0, 0.04, 'steelD', ink=False)
        cols = [cb(-0.3, -0.78, 0.0, 0.3, -0.48, H)]
    elif kind == 'V':
        with at(m, 0.0, WF, 6.8):
            bb(m, -0.35, 0.35, -0.05, 0.0, -0.3, 0.3, 'galv', ink=False)
            for k in range(7):
                flat_y(m, -0.31, 0.31, -0.053, -0.26 + k * 0.08, -0.22 + k * 0.08, 'steelD')
            B.patch_y(m, rnd, 0.1, -0.7, 0.004 * -1, 0.25, 0.5, 'stain')
        for _ in range(3):
            B.patch_z(m, rnd, rnd.uniform(-0.4, 0.4), rnd.uniform(-0.75, -0.55), 0.004 + 0.004 * _, 0.18, 0.1, 'moss')
        B.tuft(m, rnd, -0.25, -0.6, 0.0, 0.3)
        B.tuft(m, rnd, 0.2, -0.62, 0.0, 0.22)
        # a loose cable sagging out of the tray
        X.tube(m, [(-0.4, WF - 0.15, TRAY - 0.03), (-0.1, WF - 0.35, TRAY - 1.2), (0.3, WF - 0.3, TRAY - 1.6), (0.45, WF - 0.15, TRAY - 0.4)], 0.02, 'cable', seg=5, ink=False)
        cols = None
    else:
        cols = None
    make(name, m, ao, cols=cols)


def wall_end(pal, ao, name, ends):
    """a plain module beside an inside corner: its runs stop short where the other wall's pass in front of them, a
    galvanised end plate closes the tray"""
    m = new(pal)
    rnd = random.Random(4 if ends[0] else 5)
    wall_face(m, rnd, ends=ends)
    xe = -0.5 + ends[0] if ends[0] else 0.5 - ends[1]
    m.bx(xe - 0.01, xe + 0.01, WF - 0.33, WF + 0.004, TRAY - 0.07, TRAY + 0.05, 'steelD', hull='none')
    make(name, m, ao)


def corner(pal, ao):
    m = new(pal)
    rnd = random.Random(9)
    for deg in (0, 90, 180, 270):
        with at(m, 0, 0, 0, deg):
            wall_face(m, rnd, x0=-0.47, x1=0.47, fixtures=False)
    for (x, y) in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)):
        bb(m, x - 0.12, x + 0.12, y - 0.12, y + 0.12, 0.0, H, 'conc', ink=False, ch=0.02)
    make('CornerL', m, ao)


# ---------------------------------------------------------------- the window run (4 modules)
WIN_W, WIN_Z0, WIN_Z1 = 4.0, 2.0, 8.5


def grounds_scene(x0, x1, seed=0):
    """the overgrown grounds outside (x in the run's frame, z in metres): sky, the far wood, a derelict block across
    the yard, the chain-link fence, rank grass"""
    rnd = random.Random(seed)
    out = [(UK.rect(x0 - 1, 0.0, x1 + 1, 12.0), 'sky', 0), (UK.rect(x0 - 1, 7.0, x1 + 1, 12.0), 'skyL', 1)]
    xx = x0 - 1.0
    i = 0
    while xx < x1 + 1:
        out.append((UK.circ(xx, 4.6 + rnd.uniform(-0.3, 0.6), 1.3, 1.1, n=10), 'farTreeD', 2 + i % 2))
        xx += rnd.uniform(1.2, 1.8)
        i += 1
    out.append((UK.rect(x0 + 0.6, 2.0, x0 + 2.6, 6.2), 'farBld', 4))
    for zz in (2.6, 3.8, 5.0):
        out.append((UK.rect(x0 + 0.9, zz, x0 + 1.4, zz + 0.6), 'glassD', 5))
        out.append((UK.rect(x0 + 1.8, zz, x0 + 2.3, zz + 0.6), 'glassD', 5))
    xx = x0 - 0.5
    i = 0
    while xx < x1 + 1:
        out.append((UK.circ(xx, 3.2 + rnd.uniform(-0.2, 0.3), 0.9, 0.8, n=10), 'farTree', 6 + i % 2))
        xx += rnd.uniform(1.4, 2.2)
        i += 1
    out.append((UK.rect(x0 - 1, 0.0, x1 + 1, 2.4), 'lawn', 8))
    for k in range(int(x1 - x0) + 3):
        px = x0 - 1 + k * 1.0
        out.append((UK.rect(px - 0.03, 1.2, px + 0.03, 3.0), 'fence', 9))
    out.append((UK.rect(x0 - 1, 2.9, x1 + 1, 2.95), 'fence', 10))
    return out


def window_slice(pal, ao, k):
    """WL_Win<k>: the k-th metre of the run (module x -0.5 .. 0.5 is run x k - 2 .. k - 1)"""
    m = new(pal)
    g = new(pal)
    rnd = random.Random(40 + k)
    xs = k - 2.0
    clip = (xs - 0.5 + 0.5, xs + 0.5 + 0.5)
    wall_face(m, rnd, cut=(WIN_Z0, WIN_Z1))
    # reveal: concrete sill, head and (at the run's ends) jambs
    bb(m, -0.5, 0.5, WF - 0.12, WF + 0.25, WIN_Z0 - 0.12, WIN_Z0, 'concL', ink=False)
    bb(m, -0.5, 0.5, WF - 0.02, WF + 0.25, WIN_Z1, WIN_Z1 + 0.25, 'conc', ink=False)
    if k == 0:
        bb(m, -0.5, -0.38, WF - 0.02, WF + 0.25, WIN_Z0, WIN_Z1, 'conc', ink=False)
    if k == 3:
        bb(m, 0.38, 0.5, WF - 0.02, WF + 0.25, WIN_Z0, WIN_Z1, 'conc', ink=False)
    # the outside, painted on a backdrop plane behind the glazing
    yb = WF + 0.24
    for (pts, c, lv) in grounds_scene(-2.0, 2.0, seed=7):
        q = UK.clip_convex(UK.ccw([(px - xs, pz) for (px, pz) in pts]), UK.rect(-0.5, WIN_Z0, 0.5, WIN_Z1))
        if q and abs(UK.area(q)) > 1e-5:
            poly(m, [(px, yb - 0.004 * lv, pz) for (px, pz) in q], c, (0, -1, 0))
    # the steel glazing: bars every 0.5 m, transoms every 0.6 m; each pane intact (dusty), cracked or gone
    yg = WF + 0.1
    x0, x1 = (-0.38 if k == 0 else -0.5), (0.38 if k == 3 else 0.5)
    z = WIN_Z0
    j = 0
    while z < WIN_Z1 - 0.05:
        z2 = min(WIN_Z1, z + 0.6)
        for (pa, pb) in ((x0, 0.0), (0.0, x1)):
            s = rnd.random()
            if s < 0.28:
                pass   # gone: the outside shows
            elif s < 0.45:
                poly(m, [(pa + 0.02, yg, z + 0.02), (pb - 0.02, yg, z + 0.02), (pb - 0.02, yg, z2 - 0.02), ((pa + pb) / 2, yg, z2 - 0.1)], 'glassD', (0, -1, 0))
            else:
                poly(g, [(pa + 0.02, yg, z + 0.02), (pb - 0.02, yg, z + 0.02), (pb - 0.02, yg, z2 - 0.02), (pa + 0.02, yg, z2 - 0.02)], 'lightSky', (0, -1, 0))
                if s > 0.85:
                    poly(m, [(pa + 0.05, yg - 0.004, z + 0.1), (pa + 0.08, yg - 0.004, z + 0.1), ((pa + pb) / 2 + 0.02, yg - 0.004, z2 - 0.05), ((pa + pb) / 2, yg - 0.004, z2 - 0.05)], 'black', (0, -1, 0))
        m.bx(max(x0, -0.497), min(x1, 0.497), yg - 0.03, yg + 0.02, z - 0.025, z + 0.025, 'steelD', hull='none')
        z = z2
        j += 1
    for xb in (x0, 0.0, x1):
        if -0.499 < xb < 0.499 or xb == x0 and k == 0 or xb == x1 and k == 3:
            m.bx(xb - 0.025, xb + 0.025, yg - 0.038, yg + 0.026, WIN_Z0 + 0.003, WIN_Z1 - 0.003, 'steelD', hull='none')
    if k in (1, 2):
        # a top-hung vent hanging open from its broken stay
        with at(m, 0.25 if k == 1 else -0.25, yg, WIN_Z1 - 0.6, rx=-28):
            m.bx(-0.24, 0.24, -0.03, 0.0, -0.58, 0.0, 'steelD', hull='full')
    make('WL_Win%d' % k, m, ao)
    F.make_glow('WL_Win%d_LED' % k, g)


# ---------------------------------------------------------------- wall art
def art_poster(m, rnd):
    """a faded safety poster: a robot arm and a warning hand, ROBOT TEST AREA, AUTHORISED STAFF ONLY"""
    with at(m, 0.0, WF, 1.8):
        A = X.art('black', 0.04)
        A.flat(UK.rect(-1, -1.4, 1, 1.4), 'paperY')
        A.form(UK.rrect(-0.9, 0.1, 0.9, 1.3, 0.12), 'hazY', lo='hazK')
        A.form([(-0.55, 0.2), (-0.25, 0.2), (-0.1, 0.75), (0.25, 0.95), (0.18, 1.08), (-0.25, 0.9)], 'primer', lo='primerD', hi='paper')
        A.form(UK.circ(-0.18, 0.84, 0.1, n=10), 'servo')
        A.form([(0.25, 0.95), (0.5, 0.75), (0.58, 0.82), (0.36, 1.06)], 'signR', lo='rustD')
        A.form([(0.3, 0.35), (0.62, 0.35), (0.66, 0.62), (0.58, 0.66), (0.54, 0.5), (0.5, 0.7), (0.43, 0.7), (0.4, 0.5), (0.33, 0.6), (0.27, 0.55)], 'paper', lo='creamD')
        A.word('ROBOT TEST AREA', 0.0, -0.25, 0.22, 'signR', font='display', maxw=1.8)
        A.word('AUTHORISED STAFF ONLY', 0.0, -0.62, 0.13, 'hazK', font='cond', maxw=1.7)
        A.word('PERMIT No. 4471', 0.0, -0.95, 0.09, 'hazK', font='cond', maxw=1.4)
        X.poster(m, A, -0.45, 0.45, 0.0, 1.26, -0.012, frame_c='steelD')
        poly(m, [(0.2, -0.046, 1.26), (0.45, -0.046, 1.26), (0.45, -0.046, 0.95)], 'cream', (0, -1, 0))


def art_board(m, rnd):
    with at(m, 0.0, WF, 1.5):
        bb(m, -0.42, 0.42, -0.03, 0.0, 0.0, 0.7, 'card', ink=False)
        X.frame(m, -0.42, 0.42, 0.0, 0.7, -0.03, -1, 'woodD', w=0.03, d=0.012)
        for (x, z, w, h, c, deg) in ((-0.22, 0.38, 0.24, 0.24, 'paper', 4), (0.08, 0.4, 0.22, 0.26, 'paperY', -6), (0.26, 0.12, 0.2, 0.22, 'paper', 0), (-0.2, 0.06, 0.26, 0.2, 'paper', 12)):
            with at(m, x, -0.034, z, ry=0, deg=0):
                poly(m, [(-w / 2, 0.0, 0.0), (w / 2, 0.0, 0.0), (w / 2 + math.sin(math.radians(deg)) * 0.05, 0.0, h), (-w / 2, 0.0, h - 0.03)], c, (0, -1, 0))
                for j in range(3):
                    flat_y(m, -w / 2 + 0.03, w / 2 - 0.05, -0.003, h - 0.07 - j * 0.045, h - 0.06 - j * 0.045, 'steelD')
        txt(m, 'SHIFT ROTA', 0.04, -0.05, -0.04, 0.6, 'hazK', font='display')


def art_sign(m, rnd):
    with at(m, 0.0, WF, 6.0):
        bb(m, -0.48, 0.48, -0.03, 0.0, 0.0, 0.5, 'signB', ink=False)
        pframe(m, -0.46, 0.46, 0.02, 0.48, -0.033, 'paper', w=0.015)
        txt(m, 'PROTOTYPE', 0.11, 0.0, -0.036, 0.27, 'paper', font='display', maxw=0.8)
        txt(m, 'BAY 2', 0.09, 0.0, -0.036, 0.08, 'hazY', font='display', maxw=0.8)
        B.patch_y(m, rnd, 0.3, 0.1, -0.039, 0.08, 0.06, 'rust')


def art_exit(m, rnd):
    with at(m, 0.0, WF, 2.9):
        bb(m, -0.3, 0.3, -0.06, 0.0, 0.0, 0.22, 'steel', ink=False)
        flat_y(m, -0.27, 0.27, -0.063, 0.02, 0.2, 'signB')
        txt(m, 'EXIT', 0.11, 0.06, -0.066, 0.055, 'paper', font='display')
        A = X.art('paper', 0.0)
        UK.m_person(A, 0, 0, 0.8, 'paper', run=True)
        X.draw_art(m, A, -0.17, 0.11, -0.066, 0.075)


ART = {'Pos': art_poster, 'Board': art_board, 'Sign': art_sign, 'Exit': art_exit}


def wall_art(pal, ao, key):
    m = new(pal)
    rnd = random.Random(hash(key) % 1000)
    wall_face(m, rnd)
    ART[key](m, rnd)
    make('WL_' + key, m, ao)


# ---------------------------------------------------------------- roof bays [8, 8], hanging below the 10 m line
RB = 4.0


def beams(m, rnd, broken=()):
    """downstand beams along the bay's four edges (half beams: the neighbour bay draws the other half)"""
    for (deg, s) in ((0, 1), (90, 1), (180, 1), (270, 1)):
        if deg in broken:
            continue
        with at(m, 0.0, 0.0, 0.0, deg=deg):
            e = 0.0 if deg in (0, 180) else 0.2
            m.bx(-RB + e, RB - e, -RB, -RB + 0.2, -0.7, 0.0, 'conc', hull='none', cull='t')
            flat_y(m, -RB, RB, -RB + 0.203, -0.7, -0.45, 'stain', face=1)


def roof_a(pal, ao):
    m = new(pal)
    g = new(pal)
    rnd = random.Random(1)
    beams(m, rnd)
    # the slab round a 2 x 6 m skylight, the skylight's upstand and its dusty glazing
    for (x0, x1, y0, y1) in ((-RB, -1.0, -RB, RB), (1.0, RB, -RB, RB), (-1.0, 1.0, -RB, -3.0), (-1.0, 1.0, 3.0, RB)):
        m.bx(x0, x1, y0, y1, 0.0, 0.25, 'concL', hull='none', cull='')
    for sx in (-1, 1):
        m.bx(sx * 1.0 - 0.1, sx * 1.0 + 0.1, -3.0, 3.0, -0.3, 0.6, 'conc', hull='none')
    for sy in (-1, 1):
        m.bx(-0.9, 0.9, sy * 3.0 - 0.1, sy * 3.0 + 0.1, -0.3, 0.6, 'conc', hull='none')
    for k in range(7):
        y = -3.0 + k * 1.0
        m.bx(-0.95, 0.95, y - 0.02, y + 0.02, 0.5, 0.56, 'steelD', hull='none')
    m.bx(-0.02, 0.02, -2.95, 2.95, 0.505, 0.565, 'steelD', hull='none')
    for k in range(6):
        for sx in (-1, 1):
            y0 = -3.0 + k * 1.0
            pts = [(sx * 0.02, y0 + 0.03, 0.53), (sx * 0.9, y0 + 0.03, 0.53), (sx * 0.9, y0 + 0.97, 0.53), (sx * 0.02, y0 + 0.97, 0.53)]
            poly(g, pts, 'lightSky', (0, 0, -1))
            if (k + sx) % 3 == 0:
                poly(m, [(p[0], p[1], 0.525) for p in pts], 'dustD', (0, 0, -1))
    # a dead high-bay lamp on its chain, hanging from the slab
    for (x, y) in ((-2.5, -2.0), (2.5, 2.0)):
        X.chain(m, (x, y, -0.02), (x, y, -1.2), 'steelD', link=0.08, t=0.008)
        X.ccyl(m, x, y, -1.55, 0.32, 0.12, 'steelD', ch=0.02, seg=12, r_top=0.12)
        X.ccyl(m, x, y, -1.43, 0.12, 0.25, 'galv', ch=0.02, seg=10)
    make('Roof_A', m, ao)
    F.make_glow('Roof_A_LED', g)


def roof_b(pal, ao):
    """half fallen in: a jagged hole through the slab with rebar hanging out of its edges, a slab panel hanging by its
    bars, cables hanging down, a broken skylight frame"""
    m = new(pal)
    rnd = random.Random(2)
    beams(m, rnd)
    hole = (-2.6, 1.8, -1.6, 2.8)
    hx0, hx1, hy0, hy1 = hole
    for (x0, x1, y0, y1) in ((-RB, hx0, -RB, RB), (hx1, RB, -RB, RB), (hx0, hx1, -RB, hy0), (hx0, hx1, hy1, RB)):
        m.bx(x0, x1, y0, y1, 0.0, 0.25, 'concL', hull='none', cull='')
    # broken edges: chunks along the hole's rim, rebar curling down
    for i in range(14):
        t = i / 14
        side = i % 4
        if side == 0:
            p = (hx0 + (hx1 - hx0) * t, hy0, 0.12)
        elif side == 1:
            p = (hx1, hy0 + (hy1 - hy0) * t, 0.12)
        elif side == 2:
            p = (hx1 - (hx1 - hx0) * t, hy1, 0.12)
        else:
            p = (hx0, hy1 - (hy1 - hy0) * t, 0.12)
        B.chunk(m, rnd, p[0], p[1], p[2] - 0.12, rnd.uniform(0.18, 0.35), 'concL', flat=0.9)
        if i % 2:
            X.tube(m, [(p[0], p[1], 0.1), (p[0] + rnd.uniform(-0.2, 0.2), p[1] + rnd.uniform(-0.2, 0.2), -0.5), (p[0] + rnd.uniform(-0.3, 0.3), p[1] + rnd.uniform(-0.3, 0.3), -rnd.uniform(0.7, 1.3))],
                   0.014, 'rust', seg=4, ink=False)
    # the hanging panel: a slab piece swinging down from two bars at the hole's north edge
    with at(m, -0.6, hy1 - 0.1, 0.05, rx=-62):
        m.bx(-0.9, 0.7, -1.3, 0.0, -0.2, 0.0, 'concL', hull='full')
        flat_z(m, -0.85, 0.65, -1.25, -0.05, -0.204, 'stain', face=-1)
        for xx in (-0.5, 0.3):
            rod(m, (xx, 0.0, -0.1), (xx, 0.25, 0.02), 0.014, 'rust', ink=False)
    # cables and a strip-light batten dangling
    for (x, y, L) in ((1.8, -2.4, 2.6), (-3.0, 0.5, 3.4), (2.6, 2.6, 1.8)):
        X.tube(m, [(x, y, -0.02), (x + 0.1, y - 0.1, -L * 0.5), (x + 0.25, y + 0.05, -L)], 0.02, 'cable', seg=4, ink=False)
    with at(m, 2.0, -0.8, -1.4, ry=55):
        bb(m, -0.06, 0.06, -0.6, 0.6, -0.05, 0.05, 'galv', ink=False)
    X.tube(m, [(2.0, -1.4, -0.02), (2.0, -1.3, -0.9)], 0.008, 'steelD', seg=4, ink=False)
    # moss on the slab round the hole's rim (seen from below where it creeps over the edge)
    for _ in range(5):
        B.patch_z(m, rnd, rnd.uniform(hx0 - 0.4, hx1 + 0.4), rnd.uniform(hy0 - 0.4, hy1 + 0.4), -0.004 - 0.004 * _, 0.3, 0.2, 'moss')
    make('Roof_B', m, ao)


def roof_c(pal, ao):
    """stripped: the slab gone, two steel roof trusses and their purlins left, open to the sky, vines hanging"""
    m = new(pal)
    rnd = random.Random(3)
    beams(m, rnd)
    for x in (-2.0, 2.0):
        rod(m, (x, -RB + 0.21, 0.0), (x, RB - 0.21, 0.0), 0.07, 'rust', seg=6)
        rod(m, (x, -RB + 0.21, 0.9), (x, RB - 0.21, 0.9), 0.06, 'rust', seg=6)
        for k in range(9):
            y = -RB + k * 1.0
            rod(m, (x, y, 0.0), (x, y, 0.9), 0.03, 'rustD', seg=4, ink=False)
            if k < 8:
                rod(m, (x, y, 0.0 if k % 2 else 0.9), (x, y + 1.0, 0.9 if k % 2 else 0.0), 0.028, 'rustD', seg=4, ink=False)
    for y in (-3.0, -1.0, 1.0, 3.0):
        m.bx(-RB, RB, y - 0.05, y + 0.05, 0.9, 1.05, 'rust', hull='full')
    # a strip of slab still clinging along one edge, broken
    m.bx(-RB, RB, -RB, -RB + 0.9, 0.0, 0.25, 'concL', hull='none')
    for i in range(6):
        B.chunk(m, rnd, -RB + 0.7 + i * 1.3, -RB + 0.9, 0.0, 0.25, 'concL', flat=0.9)
    # vines hanging from the purlins, moss lumps on the trusses
    for _ in range(7):
        x, y = rnd.choice((-2.0, 2.0)), rnd.uniform(-3.5, 3.5)
        L = rnd.uniform(1.2, 3.2)
        X.tube(m, [(x, y, 0.0), (x + rnd.uniform(-0.2, 0.2), y + rnd.uniform(-0.2, 0.2), -L * 0.6), (x + rnd.uniform(-0.3, 0.3), y, -L)], 0.018, 'mossD', seg=4, ink=False)
        X.hullp(m, [(x + rnd.uniform(-0.15, 0.15), y + rnd.uniform(-0.15, 0.15), -L + rnd.uniform(-0.1, 0.25)) for _ in range(6)] + [(x, y, -L - 0.2)], 'leaf', ink=False)
    make('Roof_C', m, ao)


# ---------------------------------------------------------------- gate, trail, hatch, stand
def gate_frame(pal, ao):
    """a blast door frame in a concrete wall: a heavy steel surround with hazard stripes, the door's guide rails, a
    keypad, the bay number stencilled above; the outer face (the alley) in weathered render"""
    m = new(pal)
    rnd = random.Random(11)
    yf = -0.6
    for sx in (-1, 1):
        bb(m, sx * 1.55 if sx > 0 else -2.5, 2.5 if sx > 0 else -1.55, yf, 0.6, 0.0, H, 'conc', ch=0.02)
    X.hullp(m, [(x, y, z) for x in (-1.55, 1.55) for y in (yf, 0.6) for z in (3.4, H)], 'conc')
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 1.55, sx * 1.95))
        bb(m, x0, x1, yf - 0.15, yf + 0.02, 0.0, 3.8, 'steelD', ch=0.02)
        hazard(m, x0 + 0.03, x1 - 0.03, 0.2, 3.5, yf - 0.153, n=5)
        bb(m, x0 + (0.0 if sx > 0 else 0.25), x1 - (0.25 if sx > 0 else 0.0), yf - 0.25, yf - 0.15, 0.0, 3.4, 'steel', ink=False)
    bb(m, -1.55, 1.55, yf - 0.15, yf + 0.02, 3.4, 3.8, 'steelD', ch=0.02)
    hazard(m, -1.5, 1.5, 3.45, 3.75, yf - 0.153, n=8)
    with at(m, 2.25, yf, 1.4):
        bb(m, -0.12, 0.12, -0.06, 0.0, 0.0, 0.3, 'steel', ink=False)
        for i in range(9):
            flat_y(m, -0.08 + (i % 3) * 0.06, -0.04 + (i % 3) * 0.06, -0.063, 0.06 + (i // 3) * 0.06, 0.1 + (i // 3) * 0.06, 'black')
    with at(m, 0.0, yf, 4.4):
        txt(m, 'BAY 2', 0.6, 0.0, -0.004, 0.0, 'hazK', font='display')
    for sx in (-1, 1):
        B.patch_y(m, rnd, sx * 2.0, 7.0, yf - 0.004, 0.4, 1.2, 'stain')
    make('GateFrame', m, ao, cols=[cb(-2.5, yf, 0.0, -1.5, 0.6, H), cb(1.5, yf, 0.0, 2.5, 0.6, H), cb(-1.5, yf, 3.4, 1.5, 0.6, H)])


def gate_shutter(pal, ao):
    X.shutter(F, pal, 'GateShutter', 'steel', 'primer', 'hazY', 'hazK', label='TEST BAY', label_c='black', label_bg='hazY')


def trail_wall(pal, ao, name, kind):
    """the service alley between the lab blocks: rendered concrete walls 10 m high (1 m along Blender Y, the alley to
    +X), boarded windows, a drain pipe, ivy, weeds at the foot"""
    m = new(pal)
    rnd = random.Random({'A': 21, 'B': 22, 'C': 23}[kind])
    with at(m, 0.0, 0.0, 0.0, deg=90):
        yf = -0.25
        m.bx(-0.5, 0.5, yf, 0.5, 0.0, H - 0.05, 'plasterR', hull='none', cull='klr')
        flat_y(m, -0.5, 0.5, yf - 0.004, 0.0, 0.6, 'concD')
        bb(m, -0.5, 0.5, yf - 0.12, 0.49, H - 0.3, H, 'conc', ink=False, ch=0.02)
        B.patch_y(m, rnd, rnd.uniform(-0.3, 0.3), rnd.uniform(2.0, 7.0), yf - 0.004, 0.3, 0.8, 'stain')
        if kind == 'A':
            for z0 in (2.2, 6.0):
                bb(m, -0.4, 0.4, yf - 0.06, yf + 0.01, z0, z0 + 1.6, 'concL', ink=False)
                for k in range(4):
                    bb(m, -0.36, 0.36, yf - 0.09, yf - 0.06, z0 + 0.1 + k * 0.38, z0 + 0.44 + k * 0.38, 'wood' if k % 2 else 'woodD', ink=False)
        elif kind == 'B':
            X.tube(m, [(0.3, yf - 0.08, H - 0.3), (0.3, yf - 0.08, 0.35), (0.3, yf - 0.25, 0.12)], 0.06, 'steelD', seg=8, ink=False)
            for z in (1.0, 4.0, 7.0):
                bb(m, 0.24, 0.36, yf - 0.12, yf + 0.004, z, z + 0.05, 'black', ink=False)
        # ivy creeping up from the alley floor
        for i in range(5 if kind == 'C' else 2):
            x = rnd.uniform(-0.4, 0.4)
            hgt = rnd.uniform(1.5, 6.0 if kind == 'C' else 3.0)
            X.tube(m, [(x, yf - 0.03, 0.0), (x + rnd.uniform(-0.2, 0.2), yf - 0.03, hgt * 0.5), (x + rnd.uniform(-0.3, 0.3), yf - 0.03, hgt)], 0.015, 'bark', seg=4, ink=False)
            for j in range(4):
                B.patch_y(m, rnd, max(-0.25, min(0.25, x + rnd.uniform(-0.2, 0.2))), hgt * (0.3 + 0.2 * j), yf - 0.11 - 0.004 * (j + 4 * i), 0.18, 0.14, 'leaf' if j % 2 else 'leafD')   # kept inside the module
        for _ in range(3):
            B.tuft(m, rnd, rnd.uniform(-0.45, 0.45), yf - 0.12, 0.0, rnd.uniform(0.2, 0.45))
    make(name, m, ao)


def hatch(pal, ao):
    X.hatch(F, pal, ao, 'steelD', 'hazY', 'black', word='EXIT')


def stand(pal, ao):
    """a rusted equipment trolley: a steel deck on castors, a tool tray, a dusty sheet over one end"""
    m = new(pal)
    rnd = random.Random(31)
    for z in (0.18, 0.62):
        bb(m, -0.55, 0.55, -0.3, 0.3, z, z + 0.04, 'primer', ch=0.01)
    for (x, y) in ((-0.5, -0.25), (0.5, -0.25), (-0.5, 0.25), (0.5, 0.25)):
        rod(m, (x, y, 0.1), (x, y, 0.66), 0.018, 'steelD', ink=False)
        m.cy((x, y, 0.0), 0.045, 0.045, 0.03, 'black', seg=8, rot=(90, 0, 0), hull='none')
    X.soft_hull(m, [(x, y, z) for x in (-0.55, 0.05) for y in (-0.33, 0.33) for z in (0.66, 0.72)] + [(-0.6, 0.0, 0.3), (-0.6, -0.3, 0.45)], 'dust', bulge=0.06)
    B.patch_z(m, rnd, 0.3, 0.0, 0.664, 0.18, 0.15, 'rust')
    make('Stand', m, ao, cols=[cb(-0.58, -0.33, 0.0, 0.58, 0.33, 0.75)])


def build_struct(pal, ao):
    wall(pal, ao, 'WL', '')
    wall(pal, ao, 'WL_P', 'P')
    wall_end(pal, ao, 'WL_EL', (0.36, 0.0))
    wall_end(pal, ao, 'WL_ER', (0.0, 0.36))
    wall(pal, ao, 'WL_V', 'V')
    corner(pal, ao)
    for k in range(4):
        window_slice(pal, ao, k)
    for key in ART:
        wall_art(pal, ao, key)
    roof_a(pal, ao)
    roof_b(pal, ao)
    roof_c(pal, ao)
    gate_frame(pal, ao)
    gate_shutter(pal, ao)
    trail_wall(pal, ao, 'TrailWall', 'A')
    trail_wall(pal, ao, 'TrailWall_B', 'B')
    trail_wall(pal, ao, 'TrailWall_C', 'C')
    hatch(pal, ao)
    stand(pal, ao)
