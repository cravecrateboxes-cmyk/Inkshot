"""kit-oilrig structure: the deck edge modules (guard railings over the sea with the deck margin, the toe plate and the
edge girder under them; variants with a life ring station, a flood light, life raft canisters, a wind wall and a
signed wind wall), corner posts, the quarters front (zone 2: white cladding, orange-framed windows with depth, the
door with its canopy, vents and the roof edge), the gate portals, the bridge truss of the trail, the exit hatch, the
weapon stand, the walkway deck rails, the stair and the floor marks (see or_base.py)."""
import math

import nk_lib as N
from nk_lib import railing, window, frame_board, shape, ring_shape, circ, lamp_fixture, i_beam, obox, grating, ladder
from or_base import kit, H, RAIL, DECK

YF = -0.5   # the module's open face


# ================================================================ deck edge
def deck_margin(k, x0=-0.5, x1=0.5, rust=0.0):
    """the 1 m deck margin outside the rail: chequer plate strips, the edge toe plate, the edge girder hanging under
    the deck (seen from the sea side: its web, flange and stiffeners)"""
    for i in range(2):
        y = YF + 0.06 + i * 0.48
        k.qz(x0 + 0.01, x1 - 0.01, y, y + 0.42, 0.012, 1, 'deckD' if i % 2 else 'grate')
    k.bb(x0, x1, 0.42, 0.5, 0.0, 0.16, 'hazY')
    for i in range(2):
        k.bx(x0 + 0.02 + i * 0.5, x0 + 0.24 + i * 0.5, 0.416, 0.4205, 0.02, 0.14, 'hazK', ink=False)
    # edge girder: a 1.4 m web, its bottom flange and two stiffeners, painted steel weathered at the foot
    N.sheet(k, x0, x1, -1.4, -0.002, 0.5, [], lambda x, z: 'rustD' if z < -1.1 else 'steel', s=1, zcuts=(-1.1,))
    k.bx(x0, x1, 0.47, 0.497, -1.38, -0.004, 'steelD', ink=False)
    k.bx(x0, x1, 0.3, 0.5, -1.46, -1.4, 'steelD', ink=False)


def rail_wall(k, kind):
    deck_margin(k, rust=1.0 if kind in ('Ring', 'Raft') else 0.0)
    railing(k, -0.5, 0.5, YF + 0.04, 0.0, 'galv', h=RAIL, posts=1.0, toe='hazY', end_posts=(True, False), seg=5)
    if kind == 'Ring':
        # a life ring station: a red cabinet on two posts, the ring in it, a rope line, the pictogram plate
        k.tube((-0.25, YF + 0.32, 0.0), (-0.25, YF + 0.32, 1.45), 0.03, 'galvD')
        k.tube((0.25, YF + 0.32, 0.0), (0.25, YF + 0.32, 1.45), 0.03, 'galvD')
        k.bb(-0.34, 0.34, YF + 0.28, YF + 0.42, 0.62, 1.42, 'redP')
        ring_shape(k, 0.0, 1.02, 0.17, 0.3, 'paperW', YF + 0.276, n=16, seg_c='redP')
        k.bx(-0.33, 0.33, YF + 0.272, YF + 0.279, 0.64, 0.7, 'redD', ink=False)
        yf = frame_board(k, -0.22, 0.22, 1.46, 1.74, YF + 0.36, 'paperW', 'greenP', d=0.02, bw=0.03)
        ring_shape(k, -0.1, 1.6, 0.04, 0.075, 'redP', yf, n=12, seg_c='paperW', ink='ink')
        k.text('LIFEBUOY', 0.05, 0.06, yf - 0.006, 1.56, 'greenD', font='display', maxw=0.2)
        k.bx(-0.02, 0.02, YF + 0.3, YF + 0.34, 1.42, 1.48, 'galvD', ink=False)
    elif kind == 'Lamp':
        # a flood light on a mast: mast, a bracket, the cast housing tipped down over the deck, a junction box
        k.tube((0.3, YF + 0.3, 0.0), (0.3, YF + 0.3, 2.6), 0.04, 'galvD')
        k.bb(0.24, 0.36, YF + 0.24, YF + 0.36, 0.0, 0.08, 'galvD')
        k.bx(0.26, 0.34, YF + 0.22, YF + 0.24, 0.9, 1.1, 'steelD', ink=False)
        with k.at(0.3, YF + 0.22, 2.55, 0):
            k.bb(-0.2, 0.2, -0.16, 0.0, -0.13, 0.13, 'steelD')
            k.bx(-0.17, 0.17, -0.163, -0.159, -0.1, 0.1, 'lens', ink=False)
            for i in range(4):
                xx = -0.15 + i * 0.1
                k.bx(xx - 0.006, xx + 0.006, -0.19, -0.16, -0.11, 0.11, 'galv', ink=False)
            k.bx(-0.03, 0.03, 0.0, 0.1, -0.03, 0.03, 'galvD', ink=False)
    elif kind == 'Raft':
        # two life raft canisters in their cradle behind the rail, a hydrostatic release, the painter line
        k.bb(-0.42, 0.42, YF + 0.18, YF + 0.86, 0.0, 0.06, 'steelD')
        zc = 0.5
        for xs in (-0.21, 0.21):
            k.bx(xs - 0.02, xs + 0.02, YF + 0.22, YF + 0.82, 0.06, 0.34, 'galvD')
        k.tube((-0.4, YF + 0.52, zc), (0.4, YF + 0.52, zc), 0.27, 'paperW', seg=16)
        for xx in (-0.4, 0.4):
            k.tube((xx - 0.01, YF + 0.52, zc), (xx + 0.01, YF + 0.52, zc), 0.25, 'cladD', seg=16, ink=False)
        for xx in (-0.22, 0.22):
            k.tube((xx - 0.015, YF + 0.52, zc), (xx + 0.015, YF + 0.52, zc), 0.278, 'orange', seg=16, ink=False)
        k.tube((-0.05, YF + 0.52, zc + 0.27), (0.05, YF + 0.52, zc + 0.27), 0.03, 'redP', seg=8, ink=False)
        k.bx(0.32, 0.4, YF + 0.16, YF + 0.2, 0.3, 0.46, 'redP', ink=False)
        k.tube((0.36, YF + 0.16, 0.38), (0.48, YF + 0.06, 0.1), 0.008, 'rope', seg=4, ink=False)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, H)


def wind_wall(k, sign=None):
    """a wind wall: a box-section frame with corrugated cladding sheets to 3 m, a capping angle, bracing behind"""
    deck_margin(k)
    yf = YF + 0.06
    k.bb(-0.5, -0.43, yf, yf + 0.12, 0.0, 3.0, 'orange')
    k.bb(-0.43, 0.5, yf + 0.02, yf + 0.1, 2.88, 3.0, 'orange')
    k.bb(-0.43, 0.5, yf + 0.02, yf + 0.1, 0.0, 0.12, 'orange')
    # corrugated sheeting: light ridges and shaded troughs, one welded sheet on the frame
    xs = [-0.43 + i * 0.93 / 10 for i in range(11)]
    N.sheet(k, -0.43, 0.5, 0.12, 2.88, yf + 0.05, [], lambda x, z: 'cladS' if int((x + 0.43) / 0.093) % 2 else 'cladD', cuts=xs)
    k.bolts(-0.4, 0.46, 0.2, yf + 0.03, 6, 'galvD')
    k.bolts(-0.4, 0.46, 2.8, yf + 0.03, 6, 'galvD')
    obox(k, (-0.45, yf + 0.3, 0.1), (-0.45, yf + 0.75, 2.4), 0.06, 0.06, 'steelD')
    k.bx(-0.48, -0.42, yf + 0.12, yf + 0.8, 0.0, 0.05, 'steelD')
    if sign:
        word, sub, col, pic = sign
        z0 = 1.25
        yb = frame_board(k, -0.38, 0.4, z0, z0 + 0.86, yf + 0.032, 'paperW', col, d=0.025, bw=0.035)
        pic(k, 0.01, z0 + 0.52, yb)
        k.text(word, 0.12, 0.01, yb - 0.006, z0 + 0.12, col if col != 'paperW' else 'ink', font='display', maxw=0.66)
        if sub:
            k.text(sub, 0.05, 0.01, yb - 0.006, z0 + 0.05, 'hazK', font='sans', maxw=0.66, shadow=None)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, H)


def pic_muster(k, x, z, yf):
    """muster point pictogram: four figures gathered round an arrow, in a green square"""
    shape(k, [(x - 0.18, z - 0.17), (x + 0.18, z - 0.17), (x + 0.18, z + 0.17), (x - 0.18, z + 0.17)], 'greenP', yf, lit='greenP', dark='greenD')
    for i, (dx, dz) in enumerate(((-0.1, 0.08), (0.1, 0.08), (-0.1, -0.08), (0.1, -0.08))):
        yy = yf - 0.012
        shape(k, N.circ(x + dx, z + dz + 0.03, 0.022, 8), 'paperW', yy, ink=None)
        shape(k, [(x + dx - 0.03, z + dz - 0.05), (x + dx + 0.03, z + dz - 0.05), (x + dx + 0.02, z + dz + 0.005), (x + dx - 0.02, z + dz + 0.005)], 'paperW', yy, ink=None)
    shape(k, [(x - 0.04, z - 0.01), (x + 0.04, z - 0.01), (x, z + 0.04)], 'hazY', yf - 0.012, ink=None)


def pic_nosmoke(k, x, z, yf):
    """no smoking: a red ring with a bar over a cigarette with its smoke"""
    ring_shape(k, x, z, 0.13, 0.17, 'redP', yf, n=16)
    shape(k, [(x - 0.1, z - 0.012), (x + 0.07, z - 0.012), (x + 0.07, z + 0.012), (x - 0.1, z + 0.012)], 'paperW', yf - 0.009, ink='ink')
    shape(k, [(x + 0.07, z - 0.012), (x + 0.1, z - 0.012), (x + 0.1, z + 0.012), (x + 0.07, z + 0.012)], 'orange', yf - 0.009, ink=None)
    for i in range(3):
        shape(k, N.circ(x + 0.1 + i * 0.01, z + 0.04 + i * 0.03, 0.012 + i * 0.004, 6), 'cladS', yf - 0.009, ink=None)
    shape(k, [(x - 0.13, z + 0.1), (x - 0.1, z + 0.13), (x + 0.13, z - 0.1), (x + 0.1, z - 0.13)], 'redP', yf - 0.015, ink=None)


def pic_hardhat(k, x, z, yf):
    """hard hat area: a blue disc with a white helmet"""
    shape(k, N.circ(x, z, 0.17, 16), 'blueP', yf, lit='pipeB', dark='blueD')
    shape(k, N.circ(x, z - 0.01, 0.1, 12, a0=0, a1=math.pi), 'paperW', yf - 0.012, lit='paperW', dark='cladD', ink='ink')
    shape(k, [(x - 0.13, z - 0.03), (x + 0.13, z - 0.03), (x + 0.13, z - 0.01), (x - 0.13, z - 0.01)], 'paperW', yf - 0.012, ink='ink')
    shape(k, [(x - 0.015, z - 0.01), (x + 0.015, z - 0.01), (x + 0.012, z + 0.09), (x - 0.012, z + 0.09)], 'cladD', yf - 0.021, ink=None)


SIGNS = {
    'Wind_Muster': ('MUSTER A', 'LIFEBOAT 1 + 2', 'greenP', pic_muster),
    'Wind_NoSmoke': ('NO SMOKING', 'NO NAKED FLAMES', 'redP', pic_nosmoke),
}


def corner(k, quarters=False):
    """a corner cell: the deck margin under it, the corner post at its inner corner (+X, -Y) with a gusset"""
    for i in range(4):
        y = YF + 0.06 + i * 0.24
        k.qz(-0.49, 0.49, y, y + 0.2, 0.012, 1, 'deckD' if i % 2 else 'grate')
    k.tube((0.46, -0.46, 0.0), (0.46, -0.46, RAIL - 0.02), 0.03, 'galv')
    k.sph(0.46, -0.46, RAIL - 0.02, 0.034, 'galv')
    k.bx(0.4, 0.49, -0.49, -0.4, 0.0, 0.012, 'galvD', ink=False)
    if quarters:
        k.bb(-0.5, 0.5, -0.1, 0.5, 0.0, 13.2, 'clad')
        for z in (3.2, 6.4, 9.6):
            k.bx(-0.5, 0.5, -0.115, -0.098, z - 0.05, z + 0.05, 'cladS', ink=False)
        k.bb(-0.52, 0.52, -0.14, 0.52, 13.2, 13.5, 'cladS')
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, H)


# ================================================================ the quarters front (zone 2, north)
LQ_TOP = 13.2


def quarters(k, kind):
    """one metre of the accommodation block front (4 storeys of 3.2 m): white sandwich panels with vertical joints,
    storey bands, an orange-framed window with depth per storey (or a vent / sign / door), the roof edge"""
    yf = YF
    if kind == 'Win':
        # the front skin round the window openings (jambs, the panel under and over each window), the wall set
        # back behind the glass
        k.bx(-0.36, 0.36, yf + 0.16, 0.5, 0.0, LQ_TOP, 'cladD')
        for sx in (-1, 1):
            k.bb(min(sx * 0.36, sx * 0.5), max(sx * 0.36, sx * 0.5), yf + 0.02, 0.5, 0.0, LQ_TOP, 'clad')
        for st in range(4):
            z0 = st * 3.2
            k.bb(-0.36, 0.36, yf + 0.02, yf + 0.16, z0, z0 + 0.95, 'clad', ink=False)
            k.bb(-0.36, 0.36, yf + 0.02, yf + 0.16, z0 + 2.25, min(LQ_TOP, z0 + 3.2), 'clad', ink=False)
    else:
        k.bb(-0.5, 0.5, yf + 0.02, 0.5, 0.0, LQ_TOP, 'clad')
    for z in (3.2, 6.4, 9.6):
        k.bx(-0.5, 0.5, yf + 0.004, yf + 0.024, z - 0.06, z + 0.06, 'cladS', ink=False)
    if kind != 'Win':
        k.seam_v(0.0, 0.1, LQ_TOP - 0.1, yf + 0.02, 'cladD', t=0.012)
    k.bb(-0.5, 0.5, yf - 0.04, 0.5, LQ_TOP, LQ_TOP + 0.3, 'cladS')
    k.bx(-0.5, 0.5, yf - 0.02, yf - 0.012, LQ_TOP + 0.3, LQ_TOP + 1.3, 'galv', ink=False)
    k.tube((-0.5, yf - 0.02, LQ_TOP + 1.3), (0.5, yf - 0.02, LQ_TOP + 1.3), 0.025, 'galv', seg=8)
    k.tube((0.0, yf - 0.02, LQ_TOP + 0.3), (0.0, yf - 0.02, LQ_TOP + 1.3), 0.022, 'galv', seg=8)
    k.bb(-0.5, 0.5, yf - 0.06, yf + 0.03, 0.0, 0.18, 'cladS')
    # the external galleries of the stacked modules: a grating walkway on brackets at every floor, its railing
    E = 0.496
    for z in (3.2, 6.4, 9.6):
        k.bx(-E, E, yf - 0.95, yf - 0.06, z - 0.05, z, 'grate')
        k.bx(-E, E, yf - 0.95, yf - 0.93, z, z + 0.12, 'hazY', ink=False)
        k.tube((-E, yf - 0.92, z + 1.08), (E, yf - 0.92, z + 1.08), 0.025, 'galv', seg=6)
        k.tube((0.0, yf - 0.92, z), (0.0, yf - 0.92, z + 1.08), 0.022, 'galv', seg=5, ink=False)
    storeys = range(4)
    for s in storeys:
        z0 = s * 3.2
        if kind == 'Door' and s == 0:
            # the weathertight door: a steel leaf in a frame, a lever, the canopy over it, the sign and a lamp
            k.bx(-0.42, 0.42, yf - 0.002, yf + 0.1, 0.18, 2.3, 'ink', ink=False)
            k.bb(-0.4, 0.4, yf + 0.04, yf + 0.08, 0.2, 2.26, 'orange')
            k.bx(-0.36, 0.36, yf + 0.036, yf + 0.04, 0.3, 1.0, 'orangeD', ink=False)
            k.bx(-0.36, 0.36, yf + 0.036, yf + 0.04, 1.2, 2.16, 'orangeD', ink=False)
            k.bb(0.22, 0.3, yf + 0.0, yf + 0.04, 1.0, 1.14, 'chrome')
            for z in (0.5, 1.9):
                k.bb(-0.44, -0.38, yf - 0.01, yf + 0.04, z, z + 0.16, 'steelD')
            k.bb(-0.55, 0.55, yf - 0.6, yf + 0.03, 2.5, 2.6, 'cladS')
            for xs in (-0.5, 0.5):
                obox(k, (xs, yf - 0.55, 2.5), (xs, yf, 2.15), 0.04, 0.04, 'galvD')
            yb = frame_board(k, -0.3, 0.3, 2.66, 2.94, yf - 0.002, 'greenP', 'paperW', d=0.02, bw=0.025)
            k.text('QUARTERS', 0.12, 0.0, yb - 0.006, 2.73, 'paperW', font='display', maxw=0.5)
            continue
        if kind == 'Blank':
            continue
        if kind == 'Panel':
            if s == 0:
                N.vent(k, 0.0, 1.6, yf + 0.02, 0.6, 0.5, 'cladS', 'cladD')
                k.bx(-0.12, 0.12, yf - 0.06, yf + 0.02, 0.5, 0.82, 'greenP')
                k.bx(-0.1, 0.1, yf - 0.064, yf - 0.06, 0.55, 0.78, 'paperW', ink=False)
            elif s == 3:
                N.vent(k, 0.0, z0 + 1.8, yf + 0.02, 0.6, 0.7, 'cladS', 'cladD')
            continue
        N.reveal(k, -0.36, 0.36, z0 + 0.95, z0 + 2.25, yf + 0.02, 0.14, 'cladS', back='glass')
        yb = yf + 0.155
        for (x0, x1, za, zb) in ((-0.36, 0.36, z0 + 0.95, z0 + 1.0), (-0.36, 0.36, z0 + 2.2, z0 + 2.25), (-0.025, 0.025, z0 + 1.0, z0 + 2.2)):
            k.bx(x0, x1, yb - 0.02, yb, za, zb, 'frameO', ink=False)
        k.bx(-0.42, 0.42, yf - 0.05, yf + 0.03, z0 + 0.88, z0 + 0.95, 'cladS', ink=False)


def build_quarters(pal, ao):
    for kind in ('Win', 'Blank', 'Panel', 'Door'):
        k = kit(pal).begin()
        quarters(k, kind)
        k.col(-0.5, 0.5, -0.5, 0.5, 0.0, H)
        k.finish('LQ_' + kind, ao=ao)
    k = kit(pal).begin()
    corner(k, quarters=True)
    k.finish('LQ_Corner', ao=ao)


# ================================================================ gate, trail, hatch, stand
def build_gate(pal, ao):
    """the bridge portal: two boxed steel legs over the 3 m opening, a lintel girder, the platform board on the
    front (KESTREL BANK ALPHA), a lamp, the exit sign on the back; the shutter: a ribbed steel roller door"""
    k = kit(pal).begin()
    for sx in (-1, 1):
        a, b = sorted((sx * 1.5, sx * 2.5))
        k.bb(a, b, -0.45, 0.45, 0.0, 3.6, 'orange')
        k.bb(a - 0.04, b + 0.04, -0.5, 0.5, 0.0, 0.25, 'steelD')
        for z in (0.6, 1.5, 2.4):
            k.bx(a + 0.08, b - 0.08, -0.455, -0.451, z, z + 0.5, 'orangeD', ink=False)
            k.bx(a + 0.08, b - 0.08, 0.451, 0.455, z, z + 0.5, 'orangeD', ink=False)
        for zz in (0.25,):
            for i in range(5):
                k.bx(a + 0.05 + i * 0.19, a + 0.14 + i * 0.19, -0.506, -0.5, zz + 0.02, zz + 0.2, 'hazY' if i % 2 else 'hazK', ink=False)
    k.bb(-2.5, 2.5, -0.45, 0.45, 3.6, 4.3, 'orange')
    i_beam(k, (-2.5, -0.47, 4.45), (2.5, -0.47, 4.45), 0.3, 0.2, 'steelD')
    yb = frame_board(k, -1.6, 1.6, 4.62, 5.42, -0.47, 'blueD', 'paperW', d=0.04, bw=0.05)
    k.text('KESTREL BANK', 0.26, 0.0, yb - 0.006, 5.03, 'paperW', font='display', maxw=2.8)
    k.text('ALPHA  KB-A', 0.15, 0.0, yb - 0.006, 4.75, 'hazY', font='display', maxw=2.2)
    for sx in (-1, 1):
        obox(k, (sx * 1.2, -0.47, 4.6), (sx * 1.2, -0.47, 4.2), 0.06, 0.06, 'steelD')
    k.bb(-0.55, 0.55, 0.45, 0.5, 3.72, 4.18, 'paperW')
    k.qy(-0.5, 0.5, 3.76, 4.14, 0.504, 1, 'greenP')
    N.ib_text.draw(k, 'EXIT', 0.0, 0.508, 3.82, 0.22, 'paperW', face='y+', font='display', shadow='ink')
    lamp_fixture(k, 0.0, 3.92, -0.45, 'steelD', 'galv')
    k.col(-2.5, -1.5, -0.5, 0.5, 0.0, 3.6)
    k.col(1.5, 2.5, -0.5, 0.5, 0.0, 3.6)
    k.finish('GateFrame', ao=ao)
    # roller shutter: ribbed slats, a bottom rail with hazard stripes, a stencil
    k = kit(pal).begin()
    Hs, n = 3.05, 14
    for i in range(n):
        z = 0.3 + (i + 0.5) * (Hs - 0.3) / n
        k.bx(-1.5, 1.5, -0.05, 0.05, z - (Hs - 0.3) / n / 2 + 0.006, z + (Hs - 0.3) / n / 2 - 0.006, 'steel' if i % 2 else 'steelL')
    for i in range(10):
        k.bx(-1.5 + i * 0.3, -1.2 + i * 0.3, -0.06, 0.06, 0.02, 0.3, 'hazK' if i % 2 else 'hazY')
    k.text('KEEP CLEAR', 0.22, 0.0, -0.056, 1.6, 'hazK', font='display', maxw=2.0, shadow=None)
    obj = k.finish('GateShutter', ao=False, bevel=0.0)
    N.ib_lib.strip_hull(obj)
    from kit_base import shutter_hull
    shutter_hull(pal, obj, h=Hs, w=3.0, d=0.12)
    # the bridge truss walls (1 m along Blender Y, inner face +X)
    for name in ('TrailWall', 'TrailWall_B', 'TrailWall_C'):
        k = kit(pal).begin()
        x = 0.1
        k.bb(x - 0.1, x + 0.12, -0.5, 0.5, 0.0, 0.3, 'orange')
        k.bb(x - 0.1, x + 0.12, -0.5, 0.5, 2.7, 3.0, 'orange')
        k.bb(x - 0.08, x + 0.1, -0.5, -0.36, 0.3, 2.7, 'orange')
        obox(k, (x, -0.36, 0.3), (x, 0.5, 2.7), 0.1, 0.12, 'orangeD', up=(1, 0, 0))
        k.bx(x + 0.12, x + 0.15, -0.5, 0.5, 0.02, 0.18, 'hazY', ink=False)
        k.tube((x + 0.22, -0.5, 1.05), (x + 0.22, 0.5, 1.05), 0.025, 'galv', seg=8)
        k.bx(x + 0.12, x + 0.2, -0.04, 0.04, 1.0, 1.1, 'galvD', ink=False)
        if name == 'TrailWall_B':
            with k.at(x + 0.12, 0.0, 2.45, 90):
                lamp_fixture(k, 0.0, 0.0, 0.0, 'steelD', 'galv', w=0.24, h=0.12, d=0.1)
        elif name == 'TrailWall_C':
            k.bb(x + 0.12, x + 0.15, -0.3, 0.3, 1.35, 1.85, 'paperW')
            k.qx(-0.27, 0.27, 1.38, 1.82, x + 0.153, 1, 'blueP')
            N.ib_text.draw(k, 'BRIDGE', x + 0.157, 0.0, 1.62, 0.11, 'paperW', face='x+', font='display', shadow='ink')
            N.ib_text.draw(k, 'MAX 20 PERS', x + 0.157, 0.0, 1.46, 0.06, 'hazY', face='x+', font='sans', shadow=None)
        k.finish(name, ao=ao)
    # the exit hatch: a round escape hatch in a deck plate, hazard ring, hinge, handwheel
    k = kit(pal).begin()
    k.cylz(0, 0, 0.0, 0.08, 1.25, 'deckD', seg=24)
    for i in range(24):
        a0, a1 = i / 24 * N.TAU, (i + 1) / 24 * N.TAU
        c = 'hazY' if i % 2 else 'hazK'
        k.poly([(math.cos(a0) * 0.98, math.sin(a0) * 0.98, 0.083), (math.cos(a1) * 0.98, math.sin(a1) * 0.98, 0.083),
                (math.cos(a1) * 1.16, math.sin(a1) * 1.16, 0.083), (math.cos(a0) * 1.16, math.sin(a0) * 1.16, 0.083)], c, (0, 0, 1))
    k.cylz(0, 0, 0.08, 0.16, 0.86, 'steel', seg=24)
    N.valve_wheel(k, (0, 0, 0.2), (0, 0, 1), 0.32, 'redP', spokes=3)
    k.bb(-0.2, 0.2, 0.8, 0.95, 0.08, 0.2, 'steelD')
    k.finish('Hatch', ao=ao)
    # the weapon stand: a steel tool chest on a pallet base
    k = kit(pal).begin()
    k.bb(-0.48, 0.48, -0.48, 0.48, 0.0, 0.1, 'steelD')
    k.bb(-0.44, 0.44, -0.4, 0.4, 0.1, 0.5, 'redP')
    k.bb(-0.46, 0.46, -0.42, 0.42, 0.48, 0.54, 'redD')
    for z in (0.18, 0.28, 0.38):
        k.bx(-0.4, 0.4, -0.404, -0.4, z, z + 0.07, 'redD', ink=False)
        k.bx(-0.08, 0.08, -0.414, -0.403, z + 0.025, z + 0.045, 'chrome', ink=False)
    k.col(-0.48, 0.48, -0.48, 0.48, 0.0, 0.54)
    k.finish('Stand', ao=ao)


# ================================================================ walkway deck rails, stair, deck columns
def build_access(pal, ao):
    def rail(k, y0, y1):
        k.tube((0, y0, RAIL - 0.025), (0, y1, RAIL - 0.025), 0.025, 'hazY', seg=8)
        k.tube((0, y0, RAIL * 0.52), (0, y1, RAIL * 0.52), 0.02, 'hazY', seg=8)
        k.bx(-0.006, 0.006, y0, y1, 0.004, 0.15, 'hazY', ink=False)
        for yc in ((y0 + y1) / 2,) if y1 - y0 < 0.6 else (y0 + 0.25, y1 - 0.25):   # rail clamps where the sections join
            k.tube((0, yc - 0.035, RAIL - 0.025), (0, yc + 0.035, RAIL - 0.025), 0.034, 'hazY', seg=8, ink=False)
            k.tube((0, yc - 0.03, RAIL * 0.52), (0, yc + 0.03, RAIL * 0.52), 0.028, 'hazY', seg=8, ink=False)
    k = kit(pal).begin(); rail(k, -0.5, 0.5); k.col(-0.05, 0.05, -0.5, 0.5, 0.0, RAIL); k.finish('RailFull', ao=ao)
    k = kit(pal).begin(); rail(k, -0.5, -0.075); k.col(-0.05, 0.05, -0.5, 0.0, 0.0, RAIL); k.finish('RailHalf', ao=ao)
    k = kit(pal).begin()
    k.tube((0, 0, 0), (0, 0, RAIL), 0.03, 'hazY', seg=8)
    k.sph(0, 0, RAIL, 0.035, 'hazY')
    k.bb(-0.07, 0.07, -0.07, 0.07, 0.0, 0.02, 'hazY', ink=False)
    for a_ in range(4):
        with k.at(0, 0, 0, a_ * 90):
            k.prism([(0.03, 0.02), (0.065, 0.02), (0.03, 0.09)], -0.004, 0.004, 'hazY', ink=False, axis='x')
    k.finish('RailPost', ao=ao)
    # the stair [2, 7] up to the 4 m walkway decks (12 steps of 0.33 m, 0.54 m deep, a top landing)
    k = kit(pal).begin()
    N.stair(k, 1.6, 7.0, DECK, 12, 'grate', 'orange', 'hazY', nose='hazY')
    k.finish('Stair', ao=ao)
    # a deck column under the walkway deck / helideck: a tube on a base plate with gussets, a head plate
    k = kit(pal).begin()
    k.cylz(0, 0, 0.0, DECK - 0.42, 0.17, 'orange', seg=14)
    k.bb(-0.3, 0.3, -0.3, 0.3, 0.0, 0.04, 'steelD')
    for a in range(4):
        with k.at(0, 0, 0, a * 90):
            k.prism([(0.17, 0.04), (0.29, 0.04), (0.17, 0.3)], -0.008, 0.008, 'orangeD', ink=False, axis='x')
    k.bb(-0.3, 0.3, -0.3, 0.3, DECK - 0.44, DECK - 0.4, 'steelD')
    k.cylz(0, 0, 0.3, 0.9, 0.186, 'hazY', seg=14, bevel=False, ink=False)
    for i in range(3):
        k.cylz(0, 0, 0.36 + i * 0.2, 0.44 + i * 0.2, 0.198, 'hazK', seg=14, bevel=False, ink=False)
    k.col(-0.3, 0.3, -0.3, 0.3, 0.0, DECK - 0.4)
    k.finish('DeckColumn', ao=ao)


# ================================================================ floor marks (layer 0.01)
def build_marks(pal, ao):
    # a walkway line: a hand-painted yellow stripe, its edges a little ragged, worn through to the deck in places
    import or_pass
    k = kit(pal).begin()
    or_pass.lane(k)
    k.finish('F_Line')
    # hatching: yellow and black bands at 45 degrees inside a yellow border
    k = kit(pal).begin()
    N.grid_paint(k, -0.48, 0.48, -0.48, 0.48, 0.003, 8, 8,
                 lambda i, j, u, v: 'hazY' if (i in (0, 7) or j in (0, 7) or int((u + v) * 3) % 2 == 0) else 'hazK')
    k.finish('F_Hatch')
    # a grating panel over a drain sump: the galvanised frame, bearing bars over the dark sump
    k = kit(pal).begin()
    N.grid_paint(k, -0.48, 0.48, -0.48, 0.48, 0.003, 6, 12,
                 lambda i, j, u, v: 'galvD' if (i in (0, 5) or j in (0, 11)) else ('grate' if j % 2 else 'hazK'))
    k.finish('F_Grate')
    # the muster point: a green circle with an M and an arrow ring [3, 3]
    k = kit(pal).begin()
    for i in range(24):
        a0, a1 = i / 24 * N.TAU, (i + 1) / 24 * N.TAU
        k.poly([(math.cos(a0) * 1.2, math.sin(a0) * 1.2, 0.004), (math.cos(a1) * 1.2, math.sin(a1) * 1.2, 0.004),
                (math.cos(a1) * 1.4, math.sin(a1) * 1.4, 0.004), (math.cos(a0) * 1.4, math.sin(a0) * 1.4, 0.004)], 'greenP', (0, 0, 1))
        k.poly([(math.cos(a0) * 1.14, math.sin(a0) * 1.14, 0.004), (math.cos(a1) * 1.14, math.sin(a1) * 1.14, 0.004),
                (math.cos(a1) * 1.2, math.sin(a1) * 1.2, 0.004), (math.cos(a0) * 1.2, math.sin(a0) * 1.2, 0.004)], 'paperW', (0, 0, 1))
    N.ib_text.draw(k, 'MUSTER', 0.0, 0.25, 0.007, 0.32, 'greenP', face='up', font='display', valign='m', shadow=None)
    N.ib_text.draw(k, 'POINT A', 0.0, -0.25, 0.007, 0.26, 'greenP', face='up', font='display', valign='m', shadow=None)
    k.finish('F_Muster')


def build_walls(pal, ao):
    for kind in ('A', 'Ring', 'Lamp', 'Raft'):
        k = kit(pal).begin()
        rail_wall(k, kind)
        k.finish('Rail_' + kind, ao=ao)
    k = kit(pal).begin()
    wind_wall(k)
    k.finish('Wind_A', ao=ao)
    for name, sg in SIGNS.items():
        k = kit(pal).begin()
        wind_wall(k, sg)
        k.finish(name, ao=ao)
    k = kit(pal).begin()
    corner(k)
    k.finish('Corner', ao=ao)


def build_struct(pal, ao):
    build_walls(pal, ao)
    build_quarters(pal, ao)
    build_gate(pal, ao)
    build_access(pal, ao)
    build_marks(pal, ao)
    import or_pass
    or_pass.build(pal, ao)
