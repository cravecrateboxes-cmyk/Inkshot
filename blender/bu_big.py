"""kit-bayou big pieces: the stilt shack [6, 5] (on the boardwalk deck: board-and-batten walls repainted per copy, a
rusty corrugated tin roof, a shuttered window, a screen door, the porch posts, a stovepipe, a trap stack and a
rocker), the bait store (zone 1 landmark [10, 8]: the long porch under its own roof, the painted BOUDREAUX BAIT &
TACKLE board with a leaping bass, a drink cooler, a gas pump, barrels, shop windows) and the wrecked sternwheeler
Belle Marie (zone 2 landmark [8, 18]: the hull aground in the shallows, its walkable main deck level with the
boardwalks, the cabin deck and pilot house, twin stacks, the paddle wheel) -- see bu_base.py."""
import math

import nk_lib as N
from nk_lib import obox, frame_board, shape, circ
from bu_base import kit, SINK, DECK

TAU = N.TAU


def board_wall(k, x0, x1, y, z0, z1, c, cd, s=-1):
    """a board-and-batten wall face on the plane y (s: facing -Y / +Y): the boards, a batten every 30 cm"""
    N.sheet(k, x0, x1, z0, z1, y, [], lambda x, z: c, s=s)
    n = int((x1 - x0) / 0.3)
    for i in range(1, n):
        x = x0 + i * (x1 - x0) / n
        if s < 0:
            k.bx(x - 0.025, x + 0.025, y - 0.022, y + 0.003, z0 + 0.02, z1 - 0.02, cd, ink=False)
        else:
            k.bx(x - 0.025, x + 0.025, y - 0.003, y + 0.022, z0 + 0.02, z1 - 0.02, cd, ink=False)


def tin_roof(k, x0, x1, y0, y1, z0, zr, ridge='x'):
    """a gabled roof of rusty corrugated tin: two slopes as rib strips in two tones, a ridge cap, barge boards"""
    ym = (y0 + y1) / 2
    n = int((x1 - x0) / 0.2)
    for i in range(n):
        a, b = x0 + i * (x1 - x0) / n, x0 + (i + 1) * (x1 - x0) / n
        c = 'tin' if i % 2 else 'tinD'
        k.quad([(a, y0, z0), (b, y0, z0), (b, ym, zr), (a, ym, zr)], c, (0, -1, 1.5))
        k.quad([(a, ym, zr), (b, ym, zr), (b, y1, z0), (a, y1, z0)], c, (0, 1, 1.5))
    k.quad([(x0, y0, z0 - 0.03), (x1, y0, z0 - 0.03), (x1, ym, zr - 0.03), (x0, ym, zr - 0.03)], 'woodS', (0, 1, -1.5))
    k.quad([(x0, ym, zr - 0.03), (x1, ym, zr - 0.03), (x1, y1, z0 - 0.03), (x0, y1, z0 - 0.03)], 'woodS', (0, -1, -1.5))
    k.prism([(ym - 0.12, zr - 0.03), (ym + 0.12, zr - 0.03), (ym, zr + 0.06)], x0, x1, 'tinG', axis='x')
    for x in (x0, x1):
        k.hull([(x, y0 - 0.05, z0 - 0.12), (x, ym, zr - 0.08), (x, y1 + 0.05, z0 - 0.12), (x, y0 - 0.05, z0), (x, ym, zr + 0.02), (x, y1 + 0.05, z0)], 'woodS')


def shack(k, v):
    """the stilt shack on the boardwalk deck (local z 0 = the deck): walls, roof, window, door, porch, stovepipe"""
    rnd = N.seeded(20 + v)
    x0, x1, y0, y1, zw = -2.8, 2.2, -1.0, 2.3, 2.5
    k.bx(x0, x1, y0, y1, 0.0, zw, 'paintAD')
    board_wall(k, x0, x1, y0, 0.0, zw, 'paintA', 'paintAD')
    board_wall(k, x0, x1, y1, 0.0, zw, 'paintA', 'paintAD', s=1)
    with k.at(x0, (y0 + y1) / 2, 0, -90):
        board_wall(k, -(y1 - y0) / 2, (y1 - y0) / 2, 0.0, 0.0, zw, 'paintA', 'paintAD')
    with k.at(x1, (y0 + y1) / 2, 0, 90):
        board_wall(k, -(y1 - y0) / 2, (y1 - y0) / 2, 0.0, 0.0, zw, 'paintA', 'paintAD')
    k.hull([(x, y, zw) for x in (x0, x1) for y in (y0, y1)] + [(x, (y0 + y1) / 2, zw + 1.2) for x in (x0, x1)], 'paintA')
    tin_roof(k, x0 - 0.3, x1 + 0.3, y0 - 1.25, y1 + 0.35, zw - 0.25, zw + 1.25)
    # the porch: posts under the roof's front eave, a rail, the step down to the deck edge
    for x in (x0 - 0.2, -0.3, x1 + 0.2):
        k.bb(x - 0.06, x + 0.06, y0 - 1.15, y0 - 1.03, 0.0, zw - 0.2, 'woodS')
    # the screen door, the shuttered window, a hanging sign / number
    k.bx(-0.3, 0.5, y0 - 0.03, y0 + 0.004, 0.02, 2.05, 'woodS', ink=False)
    k.pane(-0.22, 0.42, 0.95, 1.95, y0 - 0.035, -1, 'net', 'net')
    k.bx(-0.22, 0.42, y0 - 0.045, y0 - 0.034, 1.0, 1.06, 'woodL', ink=False)
    k.bb(0.3, 0.38, y0 - 0.08, y0 - 0.04, 1.0, 1.06, 'iron', ink=False)
    N.reveal(k, -2.2, -1.2, 1.0, 1.9, y0, 0.06, 'paintAD', back='glass')
    for sx in (-1, 1):
        xs = -1.7 + sx * 0.78
        k.bb(xs - 0.26, xs + 0.26, y0 - 0.05, y0 - 0.02, 0.98, 1.92, 'paintB' if v % 2 else 'trimW')
        for z in (1.2, 1.45, 1.7):
            k.bx(xs - 0.24, xs + 0.24, y0 - 0.058, y0 - 0.048, z, z + 0.03, 'paintBD' if v % 2 else 'woodL', ink=False)
    k.bb(-2.3, -1.1, y0 - 0.12, y0 + 0.003, 0.9, 0.98, 'woodS')
    # the stovepipe with its cap, a rain barrel, crab traps and a rocker on the porch
    k.cylz(1.6, 1.4, zw + 0.3, zw + 2.0, 0.09, 'iron', seg=8)
    k.cylz(1.6, 1.4, zw + 2.0, zw + 2.12, 0.16, 'iron', seg=8, r2=0.04)
    N.drum(k, x1 + 0.45, y0 + 0.4, 0.0, 0.28, 0.9, 'woodR', rim='iron', seg=10, bung=False)
    for i in range(2):
        with k.at(1.4 + i * 0.45, y0 - 0.6, 0.0 + 0.0, 0):
            for (a, b) in (((-0.18, -0.18), (0.18, -0.18)), ((0.18, -0.18), (0.18, 0.18)), ((0.18, 0.18), (-0.18, 0.18)), ((-0.18, 0.18), (-0.18, -0.18))):
                for z in (0.02, 0.36):
                    k.tube((a[0], a[1], z), (b[0], b[1], z), 0.01, 'iron', seg=4, ink=False, caps=False)
            k.quad([(-0.18, -0.18, 0.02), (0.18, -0.18, 0.02), (0.18, -0.18, 0.36), (-0.18, -0.18, 0.36)], 'net', (0, -1, 0))
            k.quad([(-0.18, -0.18, 0.36), (0.18, -0.18, 0.36), (0.18, 0.18, 0.36), (-0.18, 0.18, 0.36)], 'net', (0, 0, 1))
    with k.at(-1.0, y0 - 0.65, 0, 20):
        for x in (-0.22, 0.22):
            k.prism([(-0.35, 0.02), (0.35, 0.0), (0.25, 0.08), (-0.3, 0.1)], x - 0.02, x + 0.02, 'woodS', ink=False, axis='x')
            k.tube((x, -0.15, 0.08), (x, -0.12, 0.45), 0.02, 'wood', seg=4, ink=False)
            k.tube((x, 0.2, 0.08), (x, 0.28, 1.0), 0.02, 'wood', seg=4, ink=False)
        k.bb(-0.24, 0.24, -0.2, 0.22, 0.43, 0.48, 'wood', ink=False)
        k.bb(-0.24, 0.24, 0.22, 0.27, 0.48, 1.0, 'wood', ink=False)
    k.col(x0, x1, y0, y1, 0.0, zw)
    k.col(x1 + 0.15, x1 + 0.75, y0 + 0.1, y0 + 0.7, 0.0, 0.9)


def store(k):
    """the bait store [10, 8] on the deck: a long board building with a porch the full width under its own shed roof,
    two shop windows, the double screen doors, the big painted board, a drink cooler, a gas pump, barrels"""
    x0, x1, y0, y1, zw = -4.6, 4.6, -0.8, 3.7, 3.0
    k.bx(x0, x1, y0, y1, 0.0, zw, 'paintBD')
    board_wall(k, x0, x1, y0, 0.0, zw, 'paintB', 'paintBD')
    board_wall(k, x0, x1, y1, 0.0, zw, 'paintB', 'paintBD', s=1)
    for (x, deg) in ((x0, -90), (x1, 90)):
        with k.at(x, (y0 + y1) / 2, 0, deg):
            board_wall(k, -(y1 - y0) / 2, (y1 - y0) / 2, 0.0, 0.0, zw, 'paintB', 'paintBD')
    k.hull([(x, y, zw) for x in (x0, x1) for y in (y0, y1)] + [(x, (y0 + y1) / 2, zw + 1.5) for x in (x0, x1)], 'paintB')
    tin_roof(k, x0 - 0.3, x1 + 0.3, y0 - 0.3, y1 + 0.3, zw - 0.15, zw + 1.6)
    # the porch roof (a lean-to on posts), the porch rail
    k.quad([(x0 - 0.2, y0 - 3.0, zw - 0.6), (x1 + 0.2, y0 - 3.0, zw - 0.6), (x1 + 0.2, y0 + 0.01, zw - 0.05), (x0 - 0.2, y0 + 0.01, zw - 0.05)], 'tinG', (0, -1, 3))
    for i in range(24):
        x = x0 - 0.2 + i * (x1 - x0 + 0.4) / 24
        if i % 2:
            k.quad([(x, y0 - 3.0, zw - 0.6 + 0.012), (x + 0.12, y0 - 3.0, zw - 0.6 + 0.012), (x + 0.12, y0 + 0.01, zw - 0.038), (x, y0 + 0.01, zw - 0.038)], 'tinD', (0, -1, 3))
    k.quad([(x0 - 0.2, y0 - 3.0, zw - 0.64), (x1 + 0.2, y0 - 3.0, zw - 0.64), (x1 + 0.2, y0 + 0.01, zw - 0.09), (x0 - 0.2, y0 + 0.01, zw - 0.09)], 'woodS', (0, 1, -3))
    k.bb(x0 - 0.2, x1 + 0.2, y0 - 3.05, y0 - 2.9, zw - 0.75, zw - 0.6, 'woodS')
    for x in (x0, -2.3, 0.0, 2.3, x1):
        k.bb(x - 0.08, x + 0.08, y0 - 3.05, y0 - 2.9, 0.0, zw - 0.75, 'woodS')
    # the board over the porch: BOUDREAUX / BAIT & TACKLE and a leaping bass
    yb = frame_board(k, -3.6, 3.6, zw + 0.05, zw + 1.25, y0 - 0.06, 'signW', 'woodS', d=0.05, bw=0.08)
    k.text('BOUDREAUX', 0.42, 0.7, yb - 0.006, zw + 0.68, 'signR', font='display', maxw=4.6)
    k.text('BAIT & TACKLE', 0.26, 0.7, yb - 0.006, zw + 0.22, 'signB', font='display', maxw=4.6)
    fx, fz = -2.6, zw + 0.65
    shape(k, [(fx - 0.6, fz - 0.05), (fx - 0.2, fz - 0.28), (fx + 0.35, fz - 0.15), (fx + 0.55, fz + 0.1), (fx + 0.25, fz + 0.25), (fx - 0.3, fz + 0.18)], 'hullG', yb, lit='leafL', dark='leafD')
    shape(k, [(fx + 0.5, fz + 0.05), (fx + 0.8, fz + 0.3), (fx + 0.8, fz - 0.2)], 'hullG', yb, lit='leafL', dark='leafD')
    shape(k, [(fx - 0.6, fz - 0.05), (fx - 0.45, fz + 0.05), (fx - 0.42, fz - 0.12)], 'signR', yb - 0.012, ink=None)
    shape(k, circ(fx - 0.38, fz + 0.06, 0.035, 6), 'signW', yb - 0.012, ink='iron')
    shape(k, [(fx - 0.1, fz + 0.22), (fx + 0.15, fz + 0.24), (fx + 0.05, fz + 0.38)], 'leafD', yb - 0.012, ink=None)
    # shop windows, the doors, the cooler, the gas pump, barrels
    for x in (-2.8, 2.6):
        N.reveal(k, x - 0.8, x + 0.8, 0.9, 2.2, y0, 0.08, 'paintBD', back='glass')
        k.bx(x - 0.86, x + 0.86, y0 - 0.12, y0 + 0.003, 0.82, 0.9, 'woodS', ink=False)
        k.text('LIVE BAIT' if x < 0 else 'COLD DRINKS', 0.14, x, y0 - 0.005, 1.85, 'signW', font='display', maxw=1.4, shadow=None)
    for sx in (-1, 1):
        k.bx(sx * 0.42 - 0.38, sx * 0.42 + 0.38, y0 - 0.03, y0 + 0.004, 0.02, 2.3, 'woodS', ink=False)
        k.pane(sx * 0.42 - 0.3, sx * 0.42 + 0.3, 1.0, 2.2, y0 - 0.035, -1, 'net', 'net')
    k.bb(3.4, 4.3, y0 - 1.0, y0 - 0.2, 0.0, 1.05, 'signR')
    k.bb(3.42, 4.28, y0 - 1.02, y0 - 0.98, 0.15, 0.9, 'signW', ink=False)
    k.text('ICE', 0.22, 3.85, y0 - 1.025, 0.4, 'signB', font='display', shadow=None)
    k.bb(-4.3, -3.7, y0 - 1.3, y0 - 0.8, 0.0, 1.55, 'signR')
    k.bb(-4.25, -3.75, y0 - 1.32, y0 - 1.28, 1.1, 1.45, 'signW', ink=False)
    k.tube((-3.75, y0 - 1.05, 1.0), (-3.4, y0 - 1.2, 0.6), 0.02, 'iron', seg=4, ink=False)
    for (x, y) in ((-1.4, y0 - 2.3), (-0.9, y0 - 2.5)):
        N.drum(k, x, y, 0.0, 0.26, 0.85, 'woodR', rim='iron', seg=10, bung=False)
    k.col(x0, x1, y0, y1, 0.0, zw)
    k.col(3.4, 4.3, y0 - 1.0, y0 - 0.2, 0.0, 1.05)
    k.col(-4.3, -3.7, y0 - 1.3, y0 - 0.8, 0.0, 1.55)
    k.col(-1.7, -0.6, y0 - 2.8, y0 - 2.0, 0.0, 0.85)
    for x in (x0, -2.3, 0.0, 2.3, x1):
        k.col(x - 0.1, x + 0.1, y0 - 3.07, y0 - 2.88, 0.0, zw - 0.6)


# ================================================================ the sternwheeler Belle Marie [8, 18]
BD = SINK + DECK     # the main deck above the boat's base (the base sits on the sunk floor)


def steamboat(k):
    L, B = 17.0, 7.0
    # hull: a shallow barge hull aground, listing a little, its rub rail; the main deck (walkable)
    pts = []
    for (y, w) in ((-L / 2, 2.2), (-L / 2 + 2.5, B / 2), (L / 2 - 0.5, B / 2), (L / 2, B / 2 - 0.2)):
        for sx in (-1, 1):
            pts += [(sx * w * 0.9, y, 0.0), (sx * w, y, BD - 0.1)]
    k.hull(pts, lambda f: 'boatR' if f.normal.z < 0.5 and f.calc_center_median().z < 0.6 else 'boatWD')
    k.bb(-B / 2 + 0.1, B / 2 - 0.1, -L / 2 + 1.0, L / 2 - 0.3, BD - 0.12, BD, 'wood')
    for i in range(14):
        y = -L / 2 + 1.5 + i * 1.1
        k.bx(-B / 2 + 0.15, B / 2 - 0.15, y - 0.012, y + 0.012, BD + 0.002, BD + 0.006, 'woodS', ink=False)
    k.col(-B / 2, B / 2, -L / 2 + 1.0, L / 2 - 0.3, BD - 0.25, BD, True)
    # (no box under the deck: the deck's own box stops anyone wading in under it, the hull is open below the water)
    # the main-deck rail with its posts, open at the gangway on each side
    for sx in (-1, 1):
        x = sx * (B / 2 - 0.12)
        for (a, b) in ((-L / 2 + 1.2, -1.2), (1.2, L / 2 - 0.4)):
            k.tube((x, a, BD + 0.95), (x, b, BD + 0.95), 0.03, 'boatW', seg=5)
            n = int((b - a) / 1.2)
            for i in range(n + 1):
                y = a + (b - a) * i / n
                k.tube((x, y, BD), (x, y, BD + 0.95), 0.025, 'boatW', seg=4)
            k.col(x - 0.06, x + 0.06, a, b, BD, BD + 1.0)
    # the cabin deck: the saloon with its windows, the upper deck with its rail, the pilot house
    cx0, cx1, cy0, cy1 = -2.4, 2.4, -4.0, 4.5
    k.bx(cx0, cx1, cy0, cy1, BD, BD + 2.4, 'boatWD')
    for sx in (-1, 1):
        x = sx * cx1
        with k.at(x, 0.25, 0, -90 * sx):
            for i in range(5):
                yy = -3.4 + i * 1.7
                N.reveal(k, yy - 0.45, yy + 0.45, BD + 0.9, BD + 1.9, 0.0, 0.06, 'boatWD', back='glass')
            N.sheet(k, -4.25, 4.25, BD + 0.02, BD + 2.38, -0.001, [(-3.4 + i * 1.7 - 0.45, -3.4 + i * 1.7 + 0.45, BD + 0.9, BD + 1.9) for i in range(5)], lambda xx, z: 'boatW')
    k.bb(-B / 2 + 0.3, B / 2 - 0.3, cy0 - 1.0, cy1 + 1.0, BD + 2.4, BD + 2.55, 'boatW')
    for sx in (-1, 1):
        k.tube((sx * (B / 2 - 0.4), cy0 - 0.9, BD + 3.3), (sx * (B / 2 - 0.4), cy1 + 0.9, BD + 3.3), 0.025, 'boatW', seg=4)
        for i in range(8):
            y = cy0 - 0.9 + i * (cy1 - cy0 + 1.8) / 7
            k.tube((sx * (B / 2 - 0.4), y, BD + 2.55), (sx * (B / 2 - 0.4), y, BD + 3.3), 0.02, 'boatW', seg=4, ink=False)
    k.bb(-1.2, 1.2, -3.2, -1.2, BD + 2.55, BD + 4.3, 'boatW')
    for (yy, sd) in ((-3.2, -1),):
        N.glazing(k, -0.9, 0.9, BD + 3.3, BD + 4.0, yy, 'boatR')
    k.hull([(x, y, BD + 4.3) for x in (-1.35, 1.35) for y in (-3.35, -1.05)] + [(0, -2.2, BD + 4.75)], 'boatR')
    k.cylz(0, -2.2, BD + 4.7, BD + 5.0, 0.12, 'brass', seg=8)
    # twin stacks with their crowns, the paddle wheel at the stern, the name board on the paddle box
    for sx in (-1, 1):
        k.cylz(sx * 1.0, -0.2, BD + 2.55, BD + 8.5, 0.3, 'stack', seg=10)
        k.cylz(sx * 1.0, -0.2, BD + 8.5, BD + 8.9, 0.42, 'stack', seg=10, r2=0.5)
        for i in range(6):
            a = i / 6 * TAU
            k.hull([(sx * 1.0 + math.cos(a) * 0.48, -0.2 + math.sin(a) * 0.48, BD + 8.88), (sx * 1.0 + math.cos(a + 0.3) * 0.48, -0.2 + math.sin(a + 0.3) * 0.48, BD + 8.88),
                    (sx * 1.0 + math.cos(a + 0.15) * 0.55, -0.2 + math.sin(a + 0.15) * 0.55, BD + 9.2)], 'stack', ink=False)
    wy, wr = L / 2 + 0.2, 2.2
    for sx in (-1, 1):
        k.tube((sx * 2.4, wy - 1.3, BD + 1.0), (sx * 2.4, wy + 0.4, BD + 1.0), 0.15, 'woodS', seg=6)
        for i in range(10):
            a = i / 10 * TAU
            k.tube((sx * 2.3, wy, BD + 0.6), (sx * 2.3, wy + math.cos(a) * wr, BD + 0.6 + math.sin(a) * wr), 0.05, 'boatR', seg=4)
    for i in range(10):
        a = i / 10 * TAU
        k.bb(-2.3, 2.3, wy + math.cos(a) * wr - 0.06, wy + math.cos(a) * wr + 0.06, BD + 0.6 + math.sin(a) * wr - 0.18, BD + 0.6 + math.sin(a) * wr + 0.18, 'woodR' if i % 2 else 'woodS')
    k.tube((-2.4, wy, BD + 0.6), (2.4, wy, BD + 0.6), 0.14, 'iron', seg=8)
    with k.at(-B / 2 - 0.02, 2.0, 0, -90):
        yb = frame_board(k, -2.2, 2.2, BD + 0.25, BD + 0.85, 0.0, 'boatW', 'boatR', d=0.03, bw=0.05)
        k.text('BELLE MARIE', 0.36, 0.0, yb - 0.006, BD + 0.36, 'boatR', font='serif', maxw=3.9)
    k.col(cx0, cx1, cy0, cy1, BD, BD + 2.4)
    # the wheel's collision: each board, the shaft (the wheel is open between its boards)
    for i in range(10):
        a = i / 10 * TAU
        yy, zz = wy + math.cos(a) * wr, BD + 0.6 + math.sin(a) * wr
        if zz > 0.05:
            k.col(-2.3, 2.3, yy - 0.08, yy + 0.08, max(0.0, zz - 0.2), zz + 0.2)
    k.col(-2.4, 2.4, wy - 0.15, wy + 0.15, BD + 0.45, BD + 0.75)


def build_big(pal, ao):
    for v in range(2):
        k = kit(pal).begin(); shack(k, v); k.finish('Shack_' + 'AB'[v], ao=ao)
    k = kit(pal).begin(); store(k); k.finish('Landmark_Store', ao=ao)
    k = kit(pal).begin(); steamboat(k); k.finish('Landmark_Steamboat', ao=ao)
