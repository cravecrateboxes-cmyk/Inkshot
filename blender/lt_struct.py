"""kit-lecturehall structure (see lt_base.py): the wall finish (oak skirting, raised-panel oak wainscot, a dado rail,
cream plaster with fabric acoustic panels between oak battens, a cornice), its art (notice board, a professor's
portrait, the fire exit, a clock, a lecture poster), the cut runs (the tall windows with curtains and the quad
outside, the projection screen with its robotics slide, the sliding chalkboards), corners, the gate (an oak double
doorway), trail walls, the brass floor-plate exit, the textbook stand, the coffered ceiling bays with pendants."""
import math
import random

from lt_base import *  # noqa: F401,F403
import lt_base as B
import mx_lib as X

WF = -0.5
SKIRT, DADO, PAN0, PAN1 = 0.16, 1.2, 2.4, 6.4


def wall_face(m, x0=-0.5, x1=0.5, z0=0.0, z1=H, mh='noside', cut=(0.0, 0.0), acoustic=True, battens=True, mould=True):
    y = WF
    if z0 < SKIRT and mould:
        X.moulding(m, x0, x1, y, 0.0, SKIRT, 0.03, 'oakD', hull=mh, cut=cut)
    if z0 < DADO:
        fq(m, x0, x1, y, max(z0, SKIRT), DADO, 'oak')
        for (a, b) in ((x0 + 0.06, x1 - 0.06),):          # a raised field in each module, framed by darker rails
            if b - a > 0.1:
                fq(m, a, b, y - 0.003, SKIRT + 0.08, DADO - 0.1, 'oakL')
                fq(m, a + 0.03, b - 0.03, y - 0.006, SKIRT + 0.11, DADO - 0.13, 'oak')
        if mould:
            X.moulding(m, x0, x1, y, DADO, DADO + 0.08, 0.04, 'oakD', hull=mh, cut=cut)
    panels = acoustic and z0 < PAN0 and z1 > PAN1
    for (a, b) in (((DADO + 0.08, PAN0 - 0.08), (PAN1 + 0.08, H - 0.45)) if panels else ((DADO + 0.08, H - 0.45),)):
        if min(z1, b) - max(z0, a) > 0.01:
            fq(m, x0, x1, y, max(z0, a), min(z1, b), 'plaster')
    if panels:
        fq(m, x0, x1, y, PAN0 - 0.08, PAN1 + 0.08, 'acouD')
        fq(m, x0 + 0.04, x1 - 0.04, y - 0.004, PAN0 + 0.04, PAN1 - 0.04, 'acou')
        for k in range(4):
            zz = PAN0 + 0.25 + k * 1.0
            fq(m, x0 + 0.04, x1 - 0.04, y - 0.007, zz, zz + 0.04, 'acouD')
        if battens:
            for xe in (x0,):   # one batten per module joint: on each module's left edge
                if abs(abs(xe) - 0.5) < 1e-6 and not (xe < 0 and cut[0] > 0) and not (xe > 0 and cut[1] > 0):
                    a, b = (xe, xe + 0.03) if xe < 0 else (xe - 0.03, xe)
                    m.bx(a, b, y - 0.04, y + 0.003, PAN0 - 0.05, PAN1 + 0.05, 'oakD', hull='none')
        fq(m, x0, x1, y - 0.003, PAN0 - 0.08, PAN0, 'oakD')
        fq(m, x0, x1, y - 0.003, PAN1, PAN1 + 0.08, 'oakD')
    if z1 > H - 0.45 and mould:
        X.moulding(m, x0, x1, y, H - 0.45, H - 0.012, 0.18, 'plasterD', hull=mh, cut=cut)


def corner(pal, ao):
    m = new(pal)
    for deg in (0, 90, 180, 270):
        with at(m, 0, 0, 0, deg):
            wall_face(m, x0=-0.47, x1=0.47, mh='none', mould=False, acoustic=False)
    for (x, y) in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)):
        B.rod(m, (x, y, 0.0), (x, y, H), 0.045, 'oakD', seg=8, ink=False)
    make('CornerL', m, ao)


# ---------------------------------------------------------------- wall art (one module each; big ones reach over neighbours)
def notice_board(m):
    with at(m, 0.0, WF, 1.5):
        bb(m, -0.75, 0.75, -0.03, 0.0, 0.0, 1.0, 'card', ink=False)
        X.frame(m, -0.75, 0.75, 0.0, 1.0, -0.03, -1, 'oakD', w=0.04, d=0.02)
        rnd = random.Random(3)
        for (x, z, w, h, c) in ((-0.55, 0.55, 0.36, 0.34, 'paper'), (-0.12, 0.6, 0.3, 0.32, 'slideY'), (0.3, 0.5, 0.34, 0.42, 'paper'), (-0.4, 0.1, 0.4, 0.3, 'skyL'), (0.18, 0.08, 0.36, 0.3, 'paper')):
            flat_y(m, x - w / 2 + 0.2, x + w / 2 + 0.2, -0.034, z, z + h, c)
            for j in range(4):
                flat_y(m, x - w / 2 + 0.24, x + w / 2 + 0.2 - 0.04 * (j % 2) - 0.04, -0.037, z + h - 0.08 - j * 0.06, z + h - 0.065 - j * 0.06, 'steelD')
        txt(m, 'SEMINARS', 0.07, 0.05, -0.038, 0.86, 'navy', font='display', maxw=0.6)


def portrait(m):
    """an oil portrait of a founding professor in a gilt frame: the sitter (head, collar, gown) against a dark
    ground, a brass name plate, a picture light over it"""
    with at(m, 0.0, WF, 2.6):
        A = X.art('black', 0.03)
        A.flat(UK.rect(-1.0, -1.0, 1.0, 1.0), 'navy')
        A.form([(-0.85, -1.0), (0.85, -1.0), (0.7, -0.3), (0.35, -0.05), (-0.35, -0.05), (-0.7, -0.3)], 'black', lo='navy', hi='steelD')
        A.form([(-0.18, -0.08), (0.18, -0.08), (0.0, -0.55)], 'paper', lo='cream')
        A.form(UK.circ(0.0, 0.32, 0.3, 0.38, n=14), 'cream', lo='card', hi='skyL')
        A.form([(-0.32, 0.52), (0.32, 0.52), (0.28, 0.72), (0.0, 0.8), (-0.28, 0.72)], 'steel', lo='steelD')
        A.flat(UK.rect(-0.12, 0.2, -0.05, 0.24), 'black'); A.flat(UK.rect(0.05, 0.2, 0.12, 0.24), 'black')
        A.flat(UK.rect(-0.08, 0.06, 0.08, 0.09), 'crimson')
        X.poster(m, A, -0.42, 0.42, 0.12, 1.38, -0.015, frame_c='gold', card='navy', w=0.07, d=0.04)
        bb(m, -0.2, 0.2, -0.02, 0.003, -0.12, -0.04, 'brass', ink=False)
        txt(m, 'PROF. A. HALVERSEN', 0.024, 0.0, -0.023, -0.095, 'black', font='serif', maxw=0.36)
        rod(m, (0.0, 0.0, 1.62), (0.0, -0.18, 1.7), 0.012, 'brass', ink=False)
        rod(m, (-0.25, -0.2, 1.7), (0.25, -0.2, 1.7), 0.035, 'brass', ink=False)


def exit_sign(m):
    with at(m, 0.0, WF, 3.0):
        bb(m, -0.3, 0.3, -0.06, 0.0, 0.0, 0.22, 'steel', ink=False)
        flat_y(m, -0.27, 0.27, -0.063, 0.02, 0.2, 'slideG')
        txt(m, 'EXIT', 0.11, 0.06, -0.066, 0.055, 'paper', font='display')
        A = X.art('paper', 0.0)
        UK.m_person(A, 0, 0, 0.8, 'paper', run=True)
        X.draw_art(m, A, -0.17, 0.11, -0.066, 0.075)


def clock(m):
    with at(m, 0.0, WF, 4.2, rx=90):
        X.ccyl(m, 0.0, 0.0, 0.0, 0.32, 0.07, 'oakD', ch=0.02, seg=20)
        X.ccyl(m, 0.0, 0.0, 0.07, 0.27, 0.012, 'paper', ch=0.003, seg=20)
        for i in range(12):
            a = i / 12 * 2 * math.pi
            X.hullp(m, [(math.cos(a) * r + dx, math.sin(a) * r + dy, 0.084) for r in (0.21, 0.25) for (dx, dy) in ((-0.006, -0.006), (0.006, 0.006))] + [(math.cos(a) * 0.23, math.sin(a) * 0.23, 0.09)], 'black', ink=False)
        rod(m, (0.0, 0.0, 0.084), (0.1, 0.12, 0.086), 0.008, 'black', ink=False)
        rod(m, (0.0, 0.0, 0.088), (-0.17, 0.05, 0.09), 0.006, 'black', ink=False)


def lecture_poster(m):
    """a framed poster for a guest lecture: a robot arm drawn over a gear, the title and the date"""
    with at(m, 0.0, WF, 2.0):
        A = X.art('black', 0.04)
        A.flat(UK.rect(-1, -1.4, 1, 1.4), 'skyL')
        UK.m_cog(A, 0.25, 0.25, 0.55, 'slideO', 'crimson', 'slideY', 'skyL')
        A.form([(-0.7, -0.6), (-0.4, -0.6), (-0.1, 0.1), (-0.25, 0.25)], 'steel', lo='steelD', hi='chrome')
        A.form([(-0.25, 0.15), (0.0, 0.05), (0.35, 0.55), (0.2, 0.65)], 'steel', lo='steelD', hi='chrome')
        A.form(UK.circ(-0.18, 0.12, 0.12, n=10), 'navy')
        A.form([(0.25, 0.55), (0.45, 0.75), (0.32, 0.85), (0.15, 0.68)], 'slideR', lo='crimson')
        A.word('THE THINKING MACHINE', 0.0, -0.95, 0.16, 'navy', font='display', maxw=1.8)
        A.word('GUEST LECTURE  THU 6PM', 0.0, -1.2, 0.1, 'crimson', font='cond', maxw=1.6)
        X.poster(m, A, -0.44, 0.44, 0.0, 1.32, -0.015, frame_c='oakD')


ART_FNS = {'n': notice_board, 'p': portrait, 'x': exit_sign, 'c': clock, 'l': lecture_poster}


# ---------------------------------------------------------------- cut runs
def _cut(a, b, clip):
    a2, b2 = max(a, clip[0]), min(b, clip[1])
    return (a2, b2) if b2 - a2 > 0.002 else None


WIN_W, WIN_Z0, WIN_Z1 = 2.6, 1.6, 7.2


def window_slice(m, g, k, n):
    """module k of a tall sash window run (n cells): the wall round it, a 0.35 m reveal, oak sash frames with glazing
    bars, a stone sill, velvet curtains tied back either side; the quad outside in the glow companion"""
    xo = -0.5 + (n - WIN_W) / 2
    clip = (k - 0.5, k + 0.5)
    sh = lambda x: x - k
    y = WF
    for (a, b, z0, z1) in ((-0.5, xo, 0.0, H), (xo + WIN_W, n - 0.5, 0.0, H), (xo, xo + WIN_W, 0.0, WIN_Z0), (xo, xo + WIN_W, WIN_Z1, H)):
        c = _cut(a, b, clip)
        if c:
            wall_face(m, x0=sh(c[0]), x1=sh(c[1]), z0=z0, z1=z1, acoustic=False)
    c = _cut(xo, xo + WIN_W, clip)
    if c:
        a, b = sh(c[0]), sh(c[1])
        yr = y + 0.35
        B.view(g, a, b, WIN_Z0, WIN_Z1, yr, [([(px - k, pz) for (px, pz) in pts], col, lv) for (pts, col, lv) in B.campus_scene(xo - 1, xo + WIN_W + 1, seed=n)])
        poly(m, [(a, y + 0.003, WIN_Z0), (b, y + 0.003, WIN_Z0), (b, yr, WIN_Z0), (a, yr, WIN_Z0)], 'stone', (0, 0, 1))
        poly(m, [(a, y + 0.003, WIN_Z1), (a, yr, WIN_Z1), (b, yr, WIN_Z1), (b, y + 0.003, WIN_Z1)], 'plasterD', (0, 0, -1))
        for (fx0, fx1) in ((xo, xo + 0.1), (xo + WIN_W - 0.1, xo + WIN_W), (xo + WIN_W / 3 - 0.04, xo + WIN_W / 3 + 0.04), (xo + 2 * WIN_W / 3 - 0.04, xo + 2 * WIN_W / 3 + 0.04)):
            cc = _cut(fx0, fx1, clip)
            if cc:
                inner = fx0 > xo + 0.05 and fx1 < xo + WIN_W - 0.05
                m.bx(sh(cc[0]), sh(cc[1]), yr - 0.12, yr - 0.02, WIN_Z0 + (0.1 if inner else 0.0), WIN_Z1 - (0.1 if inner else 0.0), 'oakD', hull='none')
        for zz in (WIN_Z0 + 0.0, 3.4, 4.4, 5.2, 6.2, WIN_Z1 - 0.1):
            z0, z1 = (zz, zz + 0.1) if zz in (WIN_Z0, WIN_Z1 - 0.1) else (zz - 0.025, zz + 0.025)
            cr = _cut(xo + 0.1, xo + WIN_W - 0.1, clip)
            if cr:
                m.bx(sh(cr[0]), sh(cr[1]), yr - 0.115 if zz not in (WIN_Z0, WIN_Z1 - 0.1) else yr - 0.11, yr - 0.025, z0, z1, 'oakD' if zz in (WIN_Z0, WIN_Z1 - 0.1, 4.4) else 'oak', hull='none')
        for sx in (xo, xo + WIN_W):
            if a <= sh(sx) <= b:
                poly(m, [(sh(sx), y + 0.003, WIN_Z0), (sh(sx), yr, WIN_Z0), (sh(sx), yr, WIN_Z1), (sh(sx), y + 0.003, WIN_Z1)], 'plasterD', (1 if sx == xo else -1, 0, 0))
    c = _cut(xo - 0.15, xo + WIN_W + 0.15, clip)
    if c:
        m.bx(sh(c[0]), sh(c[1]), y - 0.12, y + 0.003, WIN_Z0 - 0.12, WIN_Z0, 'stone', hull='noside')
    # curtains: a gathered velvet drape tied back each side, the rail over the window
    for (cx, s) in ((xo - 0.25, -1), (xo + WIN_W + 0.25, 1)):
        if k - 0.5 <= cx <= k + 0.5:
            with at(m, sh(cx), y - 0.18, 0.0):
                X.soft_hull(m, [(dx, dy, z) for (dx, dy, z) in ((-0.25, -0.05, WIN_Z1 + 0.5), (0.25, -0.05, WIN_Z1 + 0.5), (-0.12, -0.08, 3.6), (0.12, -0.08, 3.6),
                                                                 (-0.22, -0.06, 1.0), (0.22, -0.06, 1.0), (0.0, -0.15, 2.2), (0.0, 0.08, 2.2), (-0.2, 0.05, WIN_Z1 + 0.5), (0.2, 0.05, WIN_Z1 + 0.5))], 'curtain', bulge=0.06)
                for i in range(3):
                    flat_y(m, -0.2 + i * 0.13, -0.17 + i * 0.13, -0.13, 1.4, WIN_Z1 + 0.3, 'curtainD')
                rod(m, (-0.14, -0.1, 3.5), (0.14, -0.1, 3.5), 0.03, 'gold', ink=False)
    c = _cut(xo - 0.6, xo + WIN_W + 0.6, clip)
    if c:
        rod(m, (sh(c[0]), y - 0.2, WIN_Z1 + 0.55), (sh(c[1]), y - 0.2, WIN_Z1 + 0.55), 0.035, 'brass', ink=False)


SCR_W, SCR_Z0, SCR_Z1 = 10.0, 3.1, 7.9


def slide_art():
    """the slide on the screen (unit space, 16:9 at about -1.6..1.6 x -0.9..0.9): AUTONOMY 101 -- a robot's sensor
    loop drawn as a diagram (eye, brain, arm boxes and arrows), a bar chart, bullet lines"""
    A = X.art('navy', 0.025)
    A.flat(UK.rect(-1.55, -0.85, 1.55, 0.85), 'scrW')
    A.flat(UK.rect(-1.55, 0.6, 1.55, 0.85), 'slideB')
    A.word('AUTONOMY 101: THE SENSE-THINK-ACT LOOP', -0.05, 0.72, 0.13, 'scrW', font='display', maxw=2.9)
    for (cx, cy, c, lo, word) in ((-1.05, 0.15, 'slideL', 'slideB', 'SENSE'), (-0.3, 0.15, 'slideO', 'crimson', 'THINK'), (0.45, 0.15, 'slideG', 'teal2', 'ACT')):
        A.form(UK.rrect(cx - 0.28, cy - 0.2, cx + 0.28, cy + 0.2, 0.06), c, lo=lo)
        A.word(word, cx, cy - 0.04, 0.1, 'scrW', font='display', maxw=0.5)
    for (a, b) in ((-0.74, -0.59), (0.01, 0.16)):
        A.form([(a, 0.12), (b - 0.05, 0.12), (b - 0.05, 0.08), (b, 0.15), (b - 0.05, 0.22), (b - 0.05, 0.18), (a, 0.18)], 'navy')
    A.path([(0.6, -0.08), (0.6, -0.3), (-1.05, -0.3), (-1.05, -0.08)], 0.04, 'navy')
    for i, hh in enumerate((0.18, 0.3, 0.42, 0.56)):
        x = 0.95 + i * 0.14
        A.form(UK.rect(x, -0.75, x + 0.1, -0.75 + hh), ('slideL', 'slideB', 'slideO', 'slideG')[i], lo='navy')
    A.flat(UK.rect(0.9, -0.77, 1.52, -0.75), 'navy')
    for j in range(4):
        A.flat(UK.circ(-1.4, -0.45 - j * 0.11, 0.025, n=6), 'slideO')
        A.flat(UK.rect(-1.33, -0.47 - j * 0.11, -0.2 - 0.18 * (j % 2), -0.43 - j * 0.11), 'steelD')
    return A


def screen_slice(m, g, k, n):
    """module k of the projection screen run on the wall over the stage: the wall, the screen's black border and
    housing, the slide (glow companion: the projected image), the pull-down bar"""
    xo = -0.5 + (n - SCR_W) / 2
    clip = (k - 0.5, k + 0.5)
    sh = lambda x: x - k
    wall_face(m, acoustic=False)
    y = WF
    c = _cut(xo - 0.15, xo + SCR_W + 0.15, clip)
    if c:
        m.bx(sh(c[0]), sh(c[1]), y - 0.06, y + 0.003, SCR_Z0 - 0.15, SCR_Z1 + 0.15, 'black', hull='noside')
        m.bx(sh(c[0]), sh(c[1]), y - 0.3, y + 0.003, SCR_Z1 + 0.15, SCR_Z1 + 0.45, 'steelD', hull='noside')
    c = _cut(xo, xo + SCR_W, clip)
    if c:
        fq(m, sh(c[0]), sh(c[1]), y - 0.063, SCR_Z0, SCR_Z1, 'scrW')
        A = slide_art()
        X.draw_art(g, A, xo + SCR_W / 2 - k, (SCR_Z0 + SCR_Z1) / 2, y - 0.066, (SCR_Z1 - SCR_Z0) / 1.8, clip=(c[0] - k, c[1] - k))
        m.bx(sh(c[0]), sh(c[1]), y - 0.12, y - 0.063, SCR_Z0 - 0.08, SCR_Z0 - 0.02, 'steelD', hull='none')


BOARD_W, BOARD_Z0, BOARD_Z1 = 7.0, 1.42, 3.0


def board_slice(m, k, n):
    """module k of the sliding chalkboard run under the screen: oak frame, two green panels with chalk working
    (a free-body diagram, equations), the chalk ledge with chalk and a duster"""
    xo = -0.5 + (n - BOARD_W) / 2
    clip = (k - 0.5, k + 0.5)
    sh = lambda x: x - k
    wall_face(m, acoustic=False)
    y = WF
    c = _cut(xo - 0.1, xo + BOARD_W + 0.1, clip)
    if c:
        m.bx(sh(c[0]), sh(c[1]), y - 0.08, y + 0.003, BOARD_Z0 - 0.1, BOARD_Z1 + 0.1, 'oakD', hull='noside')
        m.bx(sh(c[0]), sh(c[1]), y - 0.16, y - 0.08, BOARD_Z0 - 0.11, BOARD_Z0 - 0.05, 'oak', hull='noside')
    c = _cut(xo, xo + BOARD_W, clip)
    if c:
        fq(m, sh(c[0]), sh(c[1]), y - 0.083, BOARD_Z0, BOARD_Z1, 'chalk')
        A = X.art('chalkL', 0.0)
        for (a, b) in (((-2.9, 0.4), (-1.6, 0.4)), ((-2.25, 0.4), (-2.25, -0.5)), ((-2.25, 0.4), (-1.5, 1.0))):
            A.line(a, b, 0.05, 'chalkL')
        A.flat([(-1.6, 0.48), (-1.45, 0.4), (-1.6, 0.32)], 'chalkL')
        A.flat([(-2.3, -0.5), (-2.2, -0.5), (-2.25, -0.65)], 'chalkL')
        A.word('F = MA', -0.4, 0.55, 0.32, 'chalkL', font='script')
        A.word('V(T) = V0 + AT', -0.2, 0.0, 0.25, 'chalkL', font='script', maxw=2.4)
        A.word('ODOMETRY: X += V COS(Q) DT', 1.8, -0.6, 0.2, 'chalkL', font='script', maxw=2.8)
        A.path([(0.9, 0.9), (1.3, 0.5), (1.8, 0.7), (2.3, 0.2), (2.8, 0.5)], 0.04, 'slideY')
        X.draw_art(m, A, xo + BOARD_W / 2 - k, (BOARD_Z0 + BOARD_Z1) / 2, y - 0.086, 0.6, clip=(c[0] - k, c[1] - k))
        cx = xo + 1.0
        if c[0] <= cx <= c[1]:
            bb(m, sh(cx) - 0.12, sh(cx) + 0.12, y - 0.15, y - 0.09, BOARD_Z0 - 0.06, BOARD_Z0 + 0.0, 'oakL')
            for i in range(3):
                rod(m, (sh(cx) + 0.2 + i * 0.07, y - 0.12, BOARD_Z0 - 0.045), (sh(cx) + 0.26 + i * 0.07, y - 0.12, BOARD_Z0 - 0.045), 0.008, 'chalkL', ink=False)


def runs(pal, ao):
    for (nm, n, fn, glow) in (('WL_Win', 4, window_slice, True), ('WL_Scr', 12, screen_slice, True), ('WL_Board', 8, None, False)):
        for k in range(n):
            m = new(pal)
            g = new(pal)
            if fn:
                fn(m, g, k, n)
            else:
                board_slice(m, k, n)
            make('%s%d' % (nm, k), m, ao)
            if glow and len(g.bm.faces):
                make_glow('%s%d_LED' % (nm, k), g)


def build_walls(pal, ao):
    m = new(pal); wall_face(m); make('WL', m, ao)
    m = new(pal); wall_face(m, cut=(0.2, 0.0)); make('WL_EndL', m, ao)
    m = new(pal); wall_face(m, cut=(0.0, 0.2)); make('WL_EndR', m, ao)
    corner(pal, ao)
    for code, fn in ART_FNS.items():
        m = new(pal); wall_face(m); fn(m); make('WL_' + code.upper(), m, ao)
    runs(pal, ao)


def build_gate(pal, ao):
    """the gate: an oak double doorway (the leaves folded back) with a moulded architrave, a fanlight panel and a
    brass ROOM sign; the wall over it on both faces"""
    m = new(pal)
    wall_face(m, x0=-1.5, x1=1.5, z0=3.66, z1=H)
    with at(m, 0, 0, 0, deg=180):
        wall_face(m, x0=-1.5, x1=1.5, z0=3.66, z1=H)
    for (a, b) in ((-1.86, -1.495), (1.495, 1.86)):
        bb(m, a, b, -0.62, 0.62, 0.0, 3.3, 'oakD')
    bb(m, -1.86, 1.86, -0.62, 0.62, 3.3, 3.66, 'oakD')
    X.moulding(m, -1.9, 1.9, -0.62, 3.66, 3.86, 0.08, 'oak')
    with at(m, 0.0, -0.505, 3.9):
        bb(m, -0.5, 0.5, -0.04, 0.0, 0.0, 0.3, 'brass', ink=False)
        txt(m, 'LECTURE THEATRE A', 0.09, 0.0, -0.043, 0.1, 'black', font='serif', maxw=0.92)
    for sx in (-1, 1):   # the leaves folded back against the reveals
        with at(m, sx * 1.42, 0.0, 0.0):
            bb(m, -0.05, 0.05, -0.55, 0.55, 0.05, 3.25, 'oak')
            rod(m, (-sx * 0.06, -0.3, 1.05), (-sx * 0.14, -0.3, 1.05), 0.03, 'brass')
    make('GateFrame', m, ao, bevel=0.02, cols=[cb(-1.86, -0.62, 0, -1.37, 0.62, 3.3), cb(1.37, -0.62, 0, 1.86, 0.62, 3.3)])
    g = new(pal)
    fq(g, -0.35, 0.35, -0.64, 3.4, 3.6, 'slideG')
    make_glow('GateFrame_LED', g)
    X.shutter(F, pal, 'GateShutter', 'oak', 'oakL', 'brass', 'oakD', label='LECTURE IN PROGRESS', label_c='paper', label_bg='crimson')


def build_trail(pal, ao):
    for name, art in (('TrailWall', None), ('TrailWall_B', 'l'), ('TrailWall_C', 'x')):
        m = new(pal)
        with at(m, -0.25, 0.0, 0.0, deg=90):
            wall_face(m, mh='noend')
            if art:
                ART_FNS[art](m)
        make(name, m, ao)


def build_hatch(pal, ao):
    """the exit pad: a round brass floor plate in a stone surround with the college crest and its motto ring"""
    m = new(pal)
    X.ccyl(m, 0.0, 0.0, 0.0, 1.3, 0.06, 'stone', ch=0.02, seg=20)
    X.ccyl(m, 0.0, 0.0, 0.0, 1.05, 0.09, 'brass', ch=0.02, seg=20)
    disc(m, 0.0, 0.0, 0.093, 0.9, 'brassD', seg=20)
    disc(m, 0.0, 0.0, 0.096, 0.84, 'brass', seg=20)
    for i in range(10):
        a = i / 10 * 2 * math.pi
        disc(m, math.cos(a) * 0.6, math.sin(a) * 0.6, 0.099, 0.06, 'brassD', seg=6)
    poly(m, [(x * 0.9, y * 0.9, 0.099) for (x, y) in [(-0.4, 0.45), (0.4, 0.45), (0.4, -0.05), (0.0, -0.5), (-0.4, -0.05)]][::-1], 'navy', (0, 0, 1))
    poly(m, [(x, y, 0.102) for (x, y) in UK.star(0.0, 0.05, 0.22, 0.1)], 'gold', (0, 0, 1))
    make('Hatch', m, ao, bevel=0.015)


def build_stand(pal, ao):
    """the weapon stand: a stack of fat textbooks on a library kick stool"""
    m = new(pal)
    X.ccyl(m, 0.0, 0.0, 0.0, 0.42, 0.3, 'steelD', ch=0.04, seg=16, r_top=0.36)
    rnd = random.Random(5)
    z = 0.3
    for i, (c, t) in enumerate((('crimson', 0.08), ('navy', 0.07), ('green', 0.09))):
        with at(m, 0.0, 0.0, z, deg=rnd.uniform(-15, 15)):
            bb(m, -0.22, 0.22, -0.16, 0.16, 0.0, t, c)
            bb(m, -0.205, 0.21, -0.15, 0.15, 0.006, t - 0.006, 'paper', ink=False)
            txt(m, ['ROBOTICS', 'CALCULUS', 'OPTICS'][i], 0.03, 0.0, -0.165, 0.025, 'gold', font='display', maxw=0.3)
        z += t
    make('Stand', m, ao, cols=[cb(-0.48, -0.48, 0.0, 0.48, 0.48, 0.52)])


def build_ceiling(pal, ao):
    """[4, 4] coffered bays (hang from z 0 = the ceiling): deep oak beams round a plaster coffer; a variant with a
    brass pendant (an opal globe, the glow companion)"""
    for v in ('C', 'P'):
        m = new(pal)
        g = new(pal) if v == 'P' else None
        # one beam along the bay's +Y edge and one along its +X edge: the neighbours' beams close the grid
        bb(m, -1.996, 1.996, 1.85, 2.15, -0.5, -0.006, 'oakD', ink=False)   # ends off the module joints
        bb(m, 1.85, 2.15, -1.85, 1.85, -0.5, -0.008, 'oakD', ink=False)
        dq(m, -1.84, 1.84, -1.84, 1.84, -0.004, 'ceil')
        if v == 'P':
            rod(m, (0.0, 0.0, -0.03), (0.0, 0.0, -1.6), 0.015, 'brass', ink=False)
            X.ccyl(m, 0.0, 0.0, -1.75, 0.12, 0.15, 'brass', ch=0.03, seg=12)
            X.ccyl(m, 0.0, 0.0, -0.1, 0.16, 0.09, 'brass', ch=0.02, seg=12)
            m.sp((0.0, 0.0, -2.0), 0.26, 'cream', seg=(12, 8), hull='full')
            g.sp((0.0, 0.0, -2.0), 0.262, 'lampW', seg=(12, 8), hull='none')
        make('Roof_' + v, m, ao)
        if g:
            make_glow('Roof_' + v + '_LED', g)


def build_struct(pal, ao):
    build_walls(pal, ao)
    build_gate(pal, ao)
    build_trail(pal, ao)
    build_hatch(pal, ao)
    build_stand(pal, ao)
    build_ceiling(pal, ao)
