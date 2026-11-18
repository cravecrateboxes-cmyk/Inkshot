"""kit-bazaar: the market's set pieces and props.

Landmark_Sabil (zone 1, 10 x 10): the octagonal fountain pavilion on a stepped plinth with canted corners (walkable),
eight marble columns carrying horseshoe arches with tiled spandrels, the carved cedar frieze and corbels, a deep eave,
a green-tiled roof and a brass finial; inside, the octagonal marble basin with its water and the fountain bowl.
Landmark_Minaret + Landmark_MinaretTop (zone 2, 8 x 8): the 31 m square tower on its forecourt, the mosque's portal
at its foot, blind arcades and lozenge nets of tile up the shaft, stair slits, the corbelled gallery with merlons, the
lantern, its dome and the gilt finial. MerchantHouse (12 x 8): a two-storey house whose outside stair climbs to a roof
terrace (3.2 m) and a second stair to the roof of the roof room (5.8 m), both walkable, parapets, a reed pergola.
Stalls (4 x 3, front -Y): Stall_Spice, Stall_Rug, Stall_Lamp, Stall_Pottery, Stall_Textile: a cedar
counter, posts and a striped awning (its coloured shade on the ground), each with its own goods. Props: TeaStall,
Cart, Truck, Jars, Crates, Palm_A / _B (date palms in tiled planters), Well, RugLine, Scooter, Rug_A (a rug laid
out on the ground, repainted per copy), Paving (a terracotta square with a zellige rosette), Flags_A / _B / _C (the streets' old flagstones),
Parasol_A / _B (street sellers under parasols)."""
import math
import random

import nm_kit as N
import nm58_kit as X
import nm66_kit as M
from nm_kit import EMB
import upgrade_shapes_d as UD
import upgrade_shapes_e as UE

PALM = ('palm', 'palmY', 'palmD')


def _oct(r, n=8, a0=math.pi / 8):
    return [(math.cos(a0 + 2 * math.pi * i / n) * r, math.sin(a0 + 2 * math.pi * i / n) * r) for i in range(n)]


def _canted(h, c):
    """a square of half width h with 45-degree cants of c at the corners (counter-clockwise)"""
    return [(h, -h + c), (h, h - c), (h - c, h), (-h + c, h), (-h, h - c), (-h, -h + c), (-h + c, -h), (h - c, -h)]


def zellige_star(k, cx, cz, y, r, c, c2=None, face=-1):
    """an eight-pointed star with a centre rosette on a -Y facing plane"""
    st = []
    for i in range(16):
        a = math.pi * i / 8
        rr = r if i % 2 == 0 else r * 0.52
        st.append((cx + math.cos(a) * rr, y, cz + math.sin(a) * rr))
    k.polys([st], c, (0, face, 0))
    if c2:
        k.polys([[(cx + math.cos(math.pi * i / 4) * r * 0.32, y + face * 0.003, cz + math.sin(math.pi * i / 4) * r * 0.32) for i in range(8)]], c2, (0, face, 0))


# ================================================================ the sabil
def sabil(k, ao):
    k.begin()
    rnd = random.Random(201)
    # the stepped plinth (canted corners) and its walkable boxes
    for (h, c, z0, z1, col) in ((4.85, 1.1, 0.0, 0.2, 'stoneSD'), (4.35, 0.95, 0.2, 0.4, 'stoneS')):
        N.loft_rings(k, [(z0, _canted(h, c)), (z1, _canted(h, c))], lambda z: col, ink=True)
        k.wcol(-h, h, -h + c * 0.5, h - c * 0.5, 0.0, z1)
        k.wcol(-h + c * 0.5, h - c * 0.5, -h, -h + c * 0.5, 0.0, z1)
        k.wcol(-h + c * 0.5, h - c * 0.5, h - c * 0.5, h, 0.0, z1)
    # the joints of the plinth's paving slabs (clear of the canted corners)
    jl = []
    for j in range(-4, 5):
        u = j * 0.95
        e = 4.3 - max(0.0, abs(u) - (4.35 - 0.95))
        jl.append([(u - 0.012, -e, 0.403), (u + 0.012, -e, 0.403), (u + 0.012, e, 0.403), (u - 0.012, e, 0.403)])
        jl.append([(-e, u - 0.012, 0.4032), (e, u - 0.012, 0.4032), (e, u + 0.012, 0.4032), (-e, u + 0.012, 0.4032)])
    k.polys(jl, 'stoneSD', (0, 0, 1))
    # a band of turquoise tile round the upper step's riser, yellow lozenges set in it every 0.6 m
    ring = _canted(4.35, 0.95)
    band, loz = [], []
    for i in range(8):
        (ax, ay), (bx, by) = ring[i], ring[(i + 1) % 8]
        L = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / L, (by - ay) / L
        nx, ny = uy, -ux
        o = 0.004
        band.append([(ax + nx * o + ux * 0.05, ay + ny * o + uy * 0.05, 0.25), (bx + nx * o - ux * 0.05, by + ny * o - uy * 0.05, 0.25),
                     (bx + nx * o - ux * 0.05, by + ny * o - uy * 0.05, 0.35), (ax + nx * o + ux * 0.05, ay + ny * o + uy * 0.05, 0.35)])
        m = int(L / 0.6)
        for j in range(m):
            t = (j + 0.5) * L / m
            cx, cy = ax + ux * t + nx * 0.008, ay + uy * t + ny * 0.008
            loz.append([(cx - ux * 0.07, cy - uy * 0.07, 0.3), (cx, cy, 0.265), (cx + ux * 0.07, cy + uy * 0.07, 0.3), (cx, cy, 0.335)])
    for (pl, c) in ((band, 'tileT'), (loz, 'tileY')):
        for q in pl:
            (x0, y0, _), (x1, y1, _) = q[0], q[1]
            k.polys([q], c, (y1 - y0, -(x1 - x0), 0))
    zp = 0.4
    R = 3.3                     # the pavilion's corner radius (columns)
    ap = R * math.cos(math.pi / 8)
    side = 2 * R * math.sin(math.pi / 8)
    ZF = 4.1                    # frieze bottom
    for i in range(8):
        a = 2 * math.pi * i / 8
        am = a + math.pi / 8
        # the side wall between two columns: a horseshoe arch through a spandrel wall 0.32 m thick
        k.push(math.cos(am) * ap, math.sin(am) * ap, math.degrees(am) + 90)
        half = M.half_horseshoe(side - 0.62, zp, zp + 2.0, flare=0.12)
        M.wall_cut(k, -side / 2 + 0.16, side / 2 - 0.16, zp + 2.0, ZF, -0.16, 0.16, 'plasterW', cx=0.0, openings=[M.clip_half(half, zp + 2.0, ZF)])
        # voussoirs in red and cream on both faces, tile spandrels with a star
        gh = M.grow_half(half, 0.008)
        for yf, fsg in ((-0.16, -1),):
            vs = {'plasterRD': [], 'stoneS': []}
            for s in (-1, 1):
                for j in range(2, len(half) - 1):
                    (ax, az), (bx, bz) = gh[j], gh[j + 1]
                    pts = [(s * ax, az), (s * bx, bz), (s * bx * 1.15, bz + 0.16), (s * ax * 1.15, az + 0.16)]
                    vs['plasterRD' if j % 2 else 'stoneS'].append([(x_, yf + fsg * 0.003, z_) for (x_, z_) in M._dedupe(pts)])
            for c_, pl in vs.items():
                k.polys(pl, c_, (0, fsg, 0))
            for s in (-1, 1):
                zellige_star(k, s * (side / 2 - 0.42), ZF - 0.42, yf + fsg * 0.0068, 0.16, 'tileB', 'tileY', face=fsg)
        k.pop()
    # the columns: marble shafts, bases and carved capitals with impost blocks
    for i in range(8):
        a = 2 * math.pi * i / 8
        x, y = math.cos(a) * R, math.sin(a) * R
        k.lathe([(0.0, 0.0), (0.24, 0.0), (0.24, 0.08), (0.18, 0.14), (0.16, 0.2), (0.14, 2.0), (0.17, 2.06), (0.23, 2.2), (0.0, 2.2)], 'marble', seg=6, ink=False, x=x, y=y,
                z=zp)
        k.lathe([(0.24, 2.18), (0.25, 2.3), (0.0, 2.3)], 'tileG', seg=6, x=x, y=y, z=zp, ink=False)
        k.rb(x - 0.27, x + 0.27, y - 0.27, y + 0.27, zp + 2.3, zp + 2.45, 'stoneS', ch=0.0)
        k.col(x - 0.24, x + 0.24, y - 0.24, y + 0.24, 0.0, zp + 2.45)
    # the frieze (carved cedar band), corbels, the eave and the green-tiled roof
    N.loft_rings(k, [(ZF, _oct(R + 0.2)), (ZF + 0.55, _oct(R + 0.2))], lambda z: 'wood', ink=True)
    for i in range(8):
        a = 2 * math.pi * i / 8 + math.pi / 16
        x, y = math.cos(a) * (R + 0.12), math.sin(a) * (R + 0.12)
        k.push(x, y, math.degrees(a) + 90)
        k.prism([(-0.95, ZF + 0.55), (-0.95, ZF + 0.47), (-0.3, ZF + 0.3), (0.02, ZF + 0.18), (0.02, ZF + 0.55)], -0.035, 0.035, 'woodD', ink=False)
        k.pop()
    for i in range(8):     # a band of carving on each face of the frieze: rosettes
        a = 2 * math.pi * i / 8 + math.pi / 8
        rr = (R + 0.2) * math.cos(math.pi / 8)
        for t in (0.0,):
            px = math.cos(a) * rr - math.sin(a) * t
            py = math.sin(a) * rr + math.cos(a) * t
            k.push(px, py, math.degrees(a) + 90)
            zellige_star(k, 0.0, ZF + 0.27, -0.004, 0.13, 'woodL', 'brassD')
            k.pop()
    prof = [(R + 1.05, ZF + 0.55), (R + 1.1, ZF + 0.66), (R + 0.6, ZF + 1.1), (2.0, ZF + 2.0), (0.9, ZF + 2.9), (0.25, ZF + 3.25), (0.0, ZF + 3.3)]
    k.lathe(prof, lambda i: 'woodD' if i == 0 else 'tileG', seg=8, a0=math.pi / 8)
    for i in range(8):     # the ridges of the roof
        a = 2 * math.pi * i / 8 + math.pi / 8 * 0
        pts = [(math.cos(a) * pr, math.sin(a) * pr, pz + 0.04) for (pr, pz) in prof[1:-1]]
        k.tube([(math.cos(a) * (R + 1.0), math.sin(a) * (R + 1.0), ZF + 0.7)] + pts[1:], 0.045, 'tileW', seg=3, ink=False)
    k.lathe([(0.0, 0.0), (0.12, 0.0), (0.1, 0.2), (0.2, 0.32), (0.0, 0.45), (0.14, 0.55), (0.0, 0.7), (0.09, 0.78), (0.0, 0.88), (0.02, 1.15), (0.0, 1.2)], 'brass',
            seg=8, z=ZF + 3.25, ink=False)
    # the soffit under the eave (cedar boards)
    N.loft_rings(k, [(ZF + 0.52, _oct(R + 0.96)), (ZF + 0.545, _oct(R + 0.96))], lambda z: 'woodL', ink=False)
    # the basin inside: an octagonal marble trough, its water, the fountain bowl on its column, brass spouts
    N.loft_rings(k, [(zp, _oct(1.9)), (zp + 0.62, _oct(1.9))], lambda z: 'marble', ink=True)
    N.loft_rings(k, [(zp + 0.62, _oct(1.98)), (zp + 0.72, _oct(1.98))], lambda z: 'marble', ink=True, cap_top=False)
    k.polys([[(x, y, zp + 0.58) for (x, y) in _oct(1.78)]], 'water', (0, 0, 1))
    for i in range(8):     # the coping's inner lip (a ring of slabs) so the water sits in a tub
        a = 2 * math.pi * i / 8 + math.pi / 8
        k.push(math.cos(a) * 1.86, math.sin(a) * 1.86, math.degrees(a) + 90)
        k.rb(-0.68, 0.68, -0.08, 0.08, zp + 0.58, zp + 0.72, 'marble', ch=0.0, ink=False)
        k.pop()
    k.lathe([(0.0, 0.0), (0.22, 0.0), (0.16, 0.12), (0.12, 0.9), (0.18, 0.96), (0.55, 1.08), (0.62, 1.2), (0.5, 1.2), (0.45, 1.12), (0.0, 1.12)], 'marble',
            seg=8, z=zp + 0.1)
    k.polys([[(x, y, zp + 1.17) for (x, y) in _oct(0.47, n=12)]], 'water', (0, 0, 1))
    k.lathe([(0.0, 0.0), (0.06, 0.0), (0.05, 0.2), (0.12, 0.26), (0.0, 0.3)], 'brass', seg=8, z=zp + 1.2)
    for i in range(4):
        a = math.pi / 2 * i + math.pi / 8
        x, y = math.cos(a) * 1.98, math.sin(a) * 1.98
        k.tube([(x, y, zp + 1.0), (x * 0.94, y * 0.94, zp + 1.0), (x * 0.9, y * 0.9, zp + 0.92)], 0.025, 'brass', seg=6)
        k.push(x * 1.02, y * 1.02, math.degrees(a) + 90)
        k.rb(-0.2, 0.2, -0.02, 0.02, zp + 0.9, zp + 1.25, 'tileB', ch=0.006, ink=False)
        zellige_star(k, 0.0, zp + 1.07, -0.024, 0.12, 'tileY', 'tileW')
        k.pop()
    k.col(-1.98, 1.98, -0.82, 0.82, 0.0, zp + 0.72)
    k.col(-0.82, 0.82, -1.98, 1.98, 0.0, zp + 0.72)
    k.col(-1.42, 1.42, -1.42, 1.42, 0.0, zp + 0.72)
    # drinking troughs at the plinth on four sides, a brass cup on a chain
    for (ang) in (0, 90, 180, 270):
        k.push(0, 0, ang)
        for (a, b, c_, d) in ((-0.8, 0.8, -4.85, -4.75), (-0.8, 0.8, -4.45, -4.35), (-0.8, -0.7, -4.75, -4.45), (0.7, 0.8, -4.75, -4.45)):
            k.rb(a, b, c_, d, 0.2, 0.75, 'marble', ch=0.0)       # a hollow trough: its four walls round the water
        k.rb(-0.7, 0.7, -4.75, -4.45, 0.2, 0.6, 'marble', ch=0.0, ink=False)
        k.polys([[(-0.68, -4.854, 0.3), (0.68, -4.854, 0.3), (0.68, -4.854, 0.64), (-0.68, -4.854, 0.64)]], 'tileB', (0, -1, 0))
        zellige_star(k, 0.0, 0.47, -4.858, 0.13, 'tileY', 'tileW')
        k.polys([[(-0.68, -4.858, z0), (0.68, -4.858, z0), (0.68, -4.858, z0 + 0.035), (-0.68, -4.858, z0 + 0.035)] for z0 in (0.3, 0.605)] +
                [[(x0, -4.858, 0.335), (x0 + 0.035, -4.858, 0.335), (x0 + 0.035, -4.858, 0.605), (x0, -4.858, 0.335 + 0.27)] for x0 in (-0.68, 0.645)], 'tileW', (0, -1, 0))
        for sx in (-1, 1):
            zellige_star(k, sx * 0.45, 0.47, -4.858, 0.07, 'tileT')
        k.rb(-0.7, 0.7, -4.75, -4.45, 0.6, 0.7, 'water', ch=0.0, ink=False)
        k.rb(-0.12, 0.12, -4.38, -4.2, 0.75, 1.5, 'tileB', ch=0.0)
        k.tube([(0.0, -4.38, 1.2), (0.0, -4.6, 1.2), (0.0, -4.62, 1.1)], 0.018, 'brass', seg=6)
        k.pop()
    for (a, b, c_, d) in ((-0.8, 0.8, -4.85, -4.35), (-0.8, 0.8, 4.35, 4.85), (-4.85, -4.35, -0.8, 0.8), (4.35, 4.85, -0.8, 0.8)):
        k.col(a, b, c_, d, 0.0, 0.75)
    del rnd
    k.finish('Landmark_Sabil', ao=ao)


# ================================================================ the minaret
def _tower_face(k, rnd, z0, z1, w, yf, kind, arches=3):
    """one face of the minaret's shaft between z0 and z1 (centred at x = 0, the face at yf facing -Y)"""
    if kind == 'arcade':      # a blind arcade of horseshoe arches with a tile panel above
        for j in range(arches):
            xc = (j - (arches - 1) / 2) * w * (0.28 if arches == 3 else 0.36)
            hh = M.half_horseshoe(w * (0.2 if arches == 3 else 0.24), z0 + 0.3, z0 + (z1 - z0) * 0.55, flare=0.12)
            M.opening_frame(k, xc, hh, yf, 'stoneS', w=0.06, d=0.04, ink=False)
            N.slab_poly(k, M.full_outline(xc, hh), yf, 'tileT', t=0.012, embed=0.0)
        zp = z0 + (z1 - z0) * 0.82
        k.rb(-w / 2 + 0.2, w / 2 - 0.2, yf - 0.03, yf, zp, z1 - 0.15, 'tileW', ch=0.0, ink=False)
        for j in range(4):
            zellige_star(k, -w / 2 + 0.6 + j * (w - 1.2) / 3, (zp + z1 - 0.15) / 2, yf - 0.034, min(0.14, (z1 - 0.15 - zp) * 0.4), 'tileB', 'tileY')
    elif kind == 'net':       # the lozenge net (darj w ktaf) in raised stone, over a tiled field
        k.rb(-w / 2 + 0.25, w / 2 - 0.25, yf - 0.012, yf + EMB, z0 + 0.2, z1 - 0.2, 'tileG', ch=0.0, ink=False)
        n = 4
        cw = (w - 0.5) / n
        lz = (z1 - z0 - 0.4) / 3
        net = []
        for i in range(n):
            for j in range(3):
                cx, cz = -w / 2 + 0.25 + cw * (i + 0.5), z0 + 0.2 + lz * (j + 0.5)
                tips = [(cx, cz - lz * 0.48), (cx + cw * 0.48, cz), (cx, cz + lz * 0.48), (cx - cw * 0.48, cz)]
                cell = []
                for t_ in range(4):     # each side of the lozenge bowed in to a cusp (the sebka net's lobed arches)
                    (ax, az), (bx, bz) = tips[t_], tips[(t_ + 1) % 4]
                    mx, mz = (ax + bx) / 2, (az + bz) / 2
                    cell += [(ax, yf - 0.03, az), (mx + (cx - mx) * 0.22, yf - 0.03, mz + (cz - mz) * 0.22)]
                net.append(cell)
        k.polys(net, 'stoneS', (0, -1, 0))
        inner = [[(x * 0.62 + sum(p[0] for p in q) / 8 * 0.38, yf - 0.034, z * 0.62 + sum(p[2] for p in q) / 8 * 0.38) for (x, _, z) in q] for q in net]
        k.polys(inner, 'tileG', (0, -1, 0))
        for (a, b) in ((z0 + 0.12, z0 + 0.19), (z1 - 0.19, z1 - 0.12)):
            k.rb(-w / 2 + 0.2, w / 2 - 0.2, yf - 0.05, yf + EMB, a, b, 'stoneS', ch=0.0, ink=False)
    else:                      # a stair slit window in a framed panel
        k.rb(-0.12, 0.12, yf - 0.01, yf, z0 + 0.6, z0 + 1.6, 'glassD', ch=0.0, ink=False)
        hh = M.half_round(0.24, z0 + 0.6, z0 + 1.5, n=4)
        M.opening_frame(k, 0.0, hh, yf, 'stoneS', w=0.06, d=0.04, ink=False)
        k.rb(-0.24, 0.24, yf - 0.06, yf + EMB, z0 + 0.52, z0 + 0.6, 'stoneS', ch=0.0, ink=False)


def minaret(k, ao):
    W = 4.6
    yf = -W / 2
    # ---- the base: forecourt, the tower's lower shaft and the portal
    k.begin()
    rnd = random.Random(211)
    k.rb(-4.0, 4.0, -4.0, 4.0, 0.0, 0.16, 'stoneSD', ch=0.03)
    k.wcol(-4.0, 4.0, -4.0, 4.0, 0.0, 0.16)
    for i in range(9):      # paving joints on the forecourt
        x = -3.6 + i * 0.9
        k.rb(x - 0.01, x + 0.01, -3.95, 3.95, 0.155, 0.164, 'stoneS', ch=0.0, ink=False)
    H0 = 14.0
    ZD = 0.46                # the portal's sill: the plinth's top
    k.rb(-W / 2, W / 2, -W / 2, W / 2, 0.15, H0, 'stoneS', ch=0.0, ink=False)
    # the plinth round the tower, broken by the portal
    for (x0, x1, y0, y1) in ((-W / 2 - 0.1, W / 2 + 0.1, -W / 2 + 0.2, W / 2 + 0.1), (-W / 2 - 0.1, -0.75, -W / 2 - 0.1, -W / 2 + 0.2),
                             (0.75, W / 2 + 0.1, -W / 2 - 0.1, -W / 2 + 0.2)):
        k.rb(x0, x1, y0, y1, 0.14, ZD, 'stoneSD', ch=0.0, ink=True)
    # the portal's two steps up to its sill (walkable)
    for (i, (ya, za)) in enumerate(((-W / 2 - 0.56, 0.31), (-W / 2 - 0.28, ZD))):
        k.rb(-0.75, 0.75, ya, ya + 0.28 if i == 0 else -W / 2 + 0.2, 0.15 - 0.004 * i, za, 'stoneS', ch=0.0, ink=True)
        k.wcol(-0.75, 0.75, ya, ya + 0.3 if i == 0 else -W / 2 + 0.2, 0.0, za)
    for rot in (0, 90, 180, 270):
        k.push(0, 0, rot)
        if rot == 0:   # the portal: a horseshoe door in a tiled alfiz under a cedar hood
            hh = M.half_horseshoe(1.3, ZD, 2.6, flare=0.12)
            M.opening_frame(k, 0.0, hh, yf, 'tileT', w=0.1, d=0.04)
            for (a, b, za, zb) in ((-1.35, -1.2, ZD, 3.95), (1.2, 1.35, ZD, 3.95), (-1.2, 1.2, 3.8, 3.95)):
                k.rb(a, b, yf - 0.06, yf + EMB, za, zb, 'stoneS', ch=0.0)
            for s in (-1, 1):
                N.slab_poly(k, [(s * 1.18, 3.78), (s * 1.18, 2.9), (s * 0.62, 3.78)], yf, 'tileB', t=0.012)
                zellige_star(k, s * 1.02, 3.55, yf - 0.016, 0.1, 'tileY', 'tileW')
            k.rb(-1.6, 1.6, yf - 0.75, yf + EMB, 4.1, 4.22, 'wood', ch=0.0)
            k.prism([(yf - 0.8, 4.22), (yf + EMB, 4.55), (yf + EMB, 4.6), (yf - 0.8, 4.27)], -1.6, 1.6, 'glazeG')
            for x in [-1.5 + 3.0 * q / 6 for q in range(7)]:
                k.prism([(yf + EMB, 4.1), (yf - 0.6, 4.1), (yf - 0.6, 4.04), (yf + EMB, 3.97)], x - 0.03, x + 0.03, 'woodD', ink=False)
            # the door leaves set back in the reveal
            M.studded_door(k, 0.0, hh, yf - 0.02, 'wood', 'brass', band='brassD', leaves=2)
            _tower_face(k, rnd, 5.0, 9.4, W, yf, 'slit')
        else:
            _tower_face(k, rnd, 2.0, 6.4, W, yf, 'arcade' if rot == 180 else 'slit', arches=2)
            _tower_face(k, rnd, 6.8, 9.4, W, yf, 'slit')
        _tower_face(k, rnd, 9.6, H0 - 0.05, W, yf, 'net')
        # the coursing of the ashlar: a dark joint every 0.55 m up to the net (round the portal's hood on the front)
        lines = []
        for j in range(17):
            z = 0.75 + j * 0.55
            if z > 9.35:
                break
            spans = [(-W / 2 + 0.01, W / 2 - 0.01)] if rot != 0 or z > 4.65 else [(-W / 2 + 0.01, -1.65), (1.65, W / 2 - 0.01)]
            lines += [[(a, yf - 0.004, z), (b, yf - 0.004, z), (b, yf - 0.004, z + 0.025), (a, yf - 0.004, z + 0.025)] for (a, b) in spans]
        k.polys(lines, 'stoneSD', (0, -1, 0))
        # corner quoins, alternately long and short, on this face's right-hand corner only (the next face takes its left)
        for j in range(10):
            z = 0.9 + j * 1.3
            if z > H0 - 0.6:
                break
            L = 0.42 if j % 2 else 0.26
            k.rb(W / 2 - L, W / 2 - 0.02, yf - 0.023, yf - 0.003, z, z + 0.55, 'stoneSD', ch=0.0, ink=False)
        k.pop()
    k.col(-W / 2, W / 2, -W / 2, W / 2, 0.0, H0)
    k.finish('Landmark_Minaret', ao=ao)
    # ---- the top: the upper shaft, the gallery, the lantern, the dome and the finial
    k.begin()
    H1 = 26.0
    k.rb(-W / 2, W / 2, -W / 2, W / 2, H0, H1, 'stoneS', ch=0.0, ink=False)
    # the gallery's balcony slab, one piece all round
    k.rb(-W / 2 - 0.45, W / 2 + 0.45, -W / 2 - 0.45, W / 2 + 0.45, H1, H1 + 0.18, 'stoneS', ch=0.0)
    for rot in (0, 90, 180, 270):
        k.push(0, 0, rot)
        _tower_face(k, rnd, H0, H0 + 4.6, W, yf, 'arcade' if rot in (0, 180) else 'slit', arches=2)
        _tower_face(k, rnd, H0 + 4.8, H1 - 1.6, W, yf, 'net')
        k.rb(-W / 2 + 0.1, W / 2 - 0.1, yf - 0.05, yf + EMB, H1 - 1.5, H1 - 0.6, 'tileW', ch=0.0, ink=False)
        for j in range(7):
            x = -W / 2 + 0.45 + j * (W - 0.9) / 6
            k.rb(x - 0.1, x + 0.1, yf - 0.055, yf - 0.048, H1 - 1.4, H1 - 0.7, ('tileB', 'tileT', 'tileY')[j % 3], ch=0.0, ink=False)
        # the corbels under the balcony (clear of the corners) and the merlons (this face's span between the corners)
        for j in range(7):
            x = -W / 2 + 0.3 + j * (W - 0.6) / 6
            k.prism([(yf + EMB, H1 - 0.6), (yf - 0.42, H1 + 0.003), (yf + EMB, H1 + 0.003)], x - 0.06, x + 0.06, 'stoneSD', ink=False)
        M.merlons(k, -W / 2 - 0.4, W / 2 - 0.05, H1 + 0.17, yf - 0.43, yf - 0.2, 'stoneS', w=0.36, gap=0.3, h=0.55, kind='block', ink=False)
        k.pop()
    # the lantern
    L = 2.2
    yl = -L / 2
    H2 = H1 + 4.4
    k.rb(-L / 2, L / 2, -L / 2, L / 2, H1 + 0.18, H2, 'stoneS', ch=0.0, ink=False)
    for rot in (0, 90, 180, 270):
        k.push(0, 0, rot)
        hh = M.half_horseshoe(0.7, H1 + 1.0, H1 + 2.6, flare=0.12)
        N.slab_poly(k, M.full_outline(0.0, hh), yl, 'glassD', t=0.008, embed=0.0)
        M.opening_frame(k, 0.0, hh, yl, 'tileT', w=0.08, d=0.03, ink=False)
        k.rb(-L / 2 + 0.08, L / 2 - 0.08, yl - 0.04, yl + EMB, H2 - 0.7, H2 - 0.2, 'tileG', ch=0.0, ink=False)
        M.merlons(k, -L / 2 + 0.05, L / 2 - 0.3, H2 - 0.02, yl + 0.02, yl + 0.27, 'stoneS', w=0.3, gap=0.18, h=0.42, kind='block', ink=False)
        k.pop()
    prof = [(0.75, 0.0), (0.82, 0.25)] + [(0.82 * math.cos(math.pi / 2 * i / 5), 0.25 + 0.95 * math.sin(math.pi / 2 * i / 5)) for i in range(1, 6)]
    prof[-1] = (0.0, prof[-1][1])
    k.lathe(prof, 'glazeG', seg=12, z=H2, rib=(12, 0.04))
    k.tube([(0.0, 0.0, H2 + 1.15), (0.0, 0.0, H2 + 2.9)], 0.03, 'brassD', seg=6)
    for (z, r) in ((H2 + 1.55, 0.22), (H2 + 2.05, 0.17), (H2 + 2.45, 0.12)):
        k.lathe([(0.0, -r), (r * 0.7, -r * 0.7), (r, 0.0), (r * 0.7, r * 0.7), (0.0, r)], 'brass', seg=8, z=z)
    k.lathe([(0.0, 0.0), (0.08, 0.06), (0.0, 0.3)], 'brass', seg=6, z=H2 + 2.85)
    # the pole for the flag on the gallery, a loudspeaker horn on a bracket (the town's)
    k.finish('Landmark_MinaretTop', ao=ao)


def merchant_house(k, ao):
    """12 x 8, front -Y: the main block x -6..6, y -1..4 (roof terrace at 3.2, walkable), the outside stair along its
    front from x -5.5 up to the landing at x 0.5..2.0, the roof room at the east end (x 2.4..6, y 1.2..4) with its roof
    at 5.8 reached by a second stair on the terrace (x 1.2..2.4, y -0.5..4.0), parapets, a reed pergola"""
    k.begin()
    rnd = random.Random(221)
    ZT, ZR = 3.2, 5.8
    # the main block, its four faces with openings
    k.rb(-6.0, 6.0, -1.0, 4.0, 0.0, ZT, lambda f: 'stoneSD' if f.normal.z > 0.5 else 'plasterO', ch=0.0, ink=False)
    k.col(-6.0, 6.0, -1.0, 4.0, 0.0, ZT - 0.2)
    k.wcol(-6.0, 6.0, -1.0, 4.0, ZT - 0.2, ZT)
    # front face (y = -1): two arched shop fronts east of the stair and windows above the stair's foot
    for (xc, kind) in ((3.2, 'shop'), (4.9, 'shop'), (2.5, 'none')):
        if kind != 'shop':
            continue
        hh = M.half_round(1.2, 0.0, 1.8, n=6)
        N.slab_poly(k, M.full_outline(xc, hh), -1.0, 'woodD', t=0.01, embed=0.0)
        M.opening_frame(k, xc, hh, -1.0, 'tileT', w=0.07, d=0.03, ink=False)
        k.polys([[(xc - 0.45 + j * 0.225 - 0.08, -1.013, 0.05), (xc - 0.45 + j * 0.225 + 0.08, -1.013, 0.05), (xc - 0.45 + j * 0.225 + 0.08, -1.013, 1.6 + 0.1 * math.sin(j)),
                  (xc - 0.45 + j * 0.225 - 0.08, -1.013, 1.6 + 0.1 * math.sin(j))] for j in range(5)], 'woodL', (0, -1, 0))
        k.rb(xc - 0.75, xc + 0.75, -1.2, -1.0, 2.6, 2.95, 'fabC', ch=0.01, ink=False)
        k.text(('TAMR', 'ZITUN')[int(xc > 4)], 0.22, xc, -1.205, 2.66, 'rugR', face='y-', font='display', maxw=1.3)
    # the west, east and back faces: windows with grilles and a door
    for (rot, cx, cy, span, items) in ((90, 6.0, 1.5, 5.0, ('win', 'door')), (-90, -6.0, 1.5, 5.0, ('win', 'win')), (180, 0.0, 4.0, 12.0, ('win', 'door', 'win', 'win'))):
        k.push(cx, cy, rot)
        for j, it in enumerate(items):
            xc = -span / 2 + span * (j + 0.5) / len(items)
            if it == 'win':
                k.rb(xc - 0.28, xc + 0.28, -0.012, -0.002, 1.2, 2.2, 'glassD', ch=0.0, ink=False)
                M.frame4(k, xc - 0.28, xc + 0.28, 1.2, 2.2, 0.0, 0.04, 0.035, "woodL")
                for i in range(3):
                    x = xc - 0.16 + i * 0.16
                    k.tube([(x, -0.06, 1.22), (x, -0.06, 2.18)], 0.012, 'iron', seg=4, ink=False)
                k.rb(xc - 0.36, xc + 0.36, -0.07, -0.001, 1.1, 1.155, 'stoneS', ch=0.0, ink=False)
            else:
                hh = M.half_horseshoe(0.8, 0.0, 1.9, flare=0.1)
                N.slab_poly(k, M.full_outline(xc, hh), 0.0, 'woodD', t=0.01, embed=0.0)
                M.opening_frame(k, xc, hh, 0.0, 'tileB', w=0.06, d=0.03, ink=False)
        k.pop()
    # the plinth all round, the string course at the terrace
    for (rot, cx, cy, span) in ((0, 0.0, -1.0, 12.0), (90, 6.0, 1.5, 5.0), (-90, -6.0, 1.5, 5.0), (180, 0.0, 4.0, 12.0)):
        k.push(cx, cy, rot)
        M.bandx(k, [(ZT - 0.14, 0.0), (ZT - 0.12, 0.04), (ZT - 0.02, 0.04)], -span / 2 + 0.05, span / 2 - 0.05, 'stoneS', yf=0.0, caps=(True, True))
        k.pop()
    # stair 1: along the front, a solid mud-brick flight, its balustrade wall stepping up, the landing
    M.stairs_x(k, -2.2, -1.004, -5.5, 0.5, ZT, 10, 'stoneS', riser='plasterOD', nose='stoneSD')
    k.rb(0.5, 2.0, -2.2, -1.004, 0.0, ZT - 0.045, 'plasterOD', ch=0.0, ink=False)
    k.rb(0.5, 2.0, -2.19, -1.01, ZT - 0.045, ZT, 'stoneS', ch=0.01, ink=False)
    k.wcol(0.5, 2.0, -2.2, -1.0, 0.0, ZT)
    run = 0.6
    pts = [(-5.5, 0.9)]
    for i in range(10):
        pts.append((-5.5 + i * run + run, 0.9 + (i + 1) * 0.32))
    wall = [(-5.6, 0.0), (2.0, 0.0), (2.0, ZT + 0.85), (0.5, ZT + 0.85), (-5.3, 0.32 + 0.85), (-5.6, 0.32 + 0.85)]
    N.side_poly(k, wall, -2.36, -2.2, lambda f: 'stoneS' if f.normal.z > 0.3 else 'plasterO', ink=True)
    for i in range(10):
        xa = -5.5 + i * run
        k.col(xa, xa + run, -2.36, -2.2, 0.0, 0.32 * (i + 1) + 0.85)
    k.col(0.5, 2.0, -2.36, -2.2, 0.0, ZT + 0.85)
    k.col(1.84, 2.0, -2.2, -1.0, ZT, ZT + 0.85)
    k.rb(1.84, 2.0, -2.2, -1.0, ZT, ZT + 0.85, 'plasterO', ch=0.01, ink=False)
    # the terrace parapets (gaps where the stairs arrive) and the terrace floor's tiles
    for (x0, x1, y0, y1) in ((-6.0, 0.4, -1.0, -0.85), (2.0, 6.0, -1.0, -0.85), (-6.0, -5.85, -0.85, 4.0), (-5.85, 1.04, 3.85, 4.0), (5.85, 6.0, -0.85, 1.2)):
        k.rb(x0, x1, y0, y1, ZT, ZT + 0.85, lambda f: 'stoneS' if f.normal.z > 0.5 else 'plasterO', ch=0.0, ink=False)
        k.col(x0, x1, y0, y1, ZT, ZT + 0.85)
    M.merlons(k, -5.95, 0.35, ZT + 0.84, -0.997, -0.853, 'plasterO', w=0.3, gap=0.25, h=0.3, kind='block', ink=False)
    M.merlons(k, 2.05, 5.95, ZT + 0.84, -0.997, -0.853, 'plasterO', w=0.3, gap=0.25, h=0.3, kind='block', ink=False)
    for i in range(6):
        for j in range(3):
            if (i + j) % 2:
                continue
            x, y = -5.4 + i * 1.0, -0.4 + j * 1.3
            k.rb(x, x + 0.9, y, y + 1.2, ZT - 0.003, ZT + 0.006, ('tileW', 'stoneS')[(i // 2) % 2], ch=0.0, ink=False)
    # the roof room, its door and window, its roof (walkable) with a parapet; stair 2 up its west side
    k.rb(2.4, 5.996, 1.2, 3.996, ZT - 0.004, ZR, lambda f: 'stoneSD' if f.normal.z > 0.5 else 'plasterW', ch=0.0, ink=False)
    k.col(2.4, 6.0, 1.2, 4.0, ZT, ZR - 0.2)
    k.wcol(2.4, 6.0, 1.2, 4.0, ZR - 0.2, ZR)
    hh = M.half_horseshoe(0.75, ZT, ZT + 1.75, flare=0.1)
    N.slab_poly(k, M.full_outline(4.6, hh), 1.2, 'wood', t=0.01, embed=0.0)
    M.opening_frame(k, 4.6, hh, 1.2, 'tileB', w=0.06, d=0.03)
    k.rb(3.0, 3.6, 1.188, 1.198, ZT + 1.0, ZT + 1.9, 'glassD', ch=0.0, ink=False)
    M.frame4(k, 3.0, 3.6, ZT + 1.0, ZT + 1.9, 1.2, 0.04, 0.035, "woodL", ink=True)
    M.shutter(k, 2.72, 2.98, ZT + 1.02, ZT + 1.88, 1.196, 'tileB', hinge='r')
    for (x0, x1, y0, y1) in ((2.4, 6.0, 1.2, 1.35), (5.85, 6.0, 1.35, 4.0), (2.4, 5.85, 3.85, 4.0)):
        k.rb(x0, x1, y0, y1, ZR, ZR + 0.8, lambda f: 'stoneS' if f.normal.z > 0.5 else 'plasterW', ch=0.0, ink=False)
        k.col(x0, x1, y0, y1, ZR, ZR + 0.8)
    k.rb(2.4, 2.55, 1.35, 2.8, ZR, ZR + 0.8, 'plasterW', ch=0.0, ink=False)
    k.col(2.4, 2.55, 1.35, 2.8, ZR, ZR + 0.8)
    M.stairs_y(k, 1.2, 2.4, -0.5, 4.0, ZR, 9, 'stoneS', riser='plasterWD', z0=ZT, nose='stoneSD')
    k.push(0, 0, 90)
    N.side_poly(k, [(0.0, ZT), (4.0, ZT), (4.0, ZR + 0.85), (3.5, ZR + 0.85), (0.0, ZT + 1.72)], -1.2, -1.04, lambda f: 'stoneS' if f.normal.z > 0.3 else 'plasterW', ink=False)
    k.pop()
    for i in range(1, 9):
        ya = -0.5 + i * 0.5
        k.col(1.08, 1.2, ya, ya + 0.5, ZT, ZT + 0.29 * (i + 1) + 0.85)   # a hair inside the wall: the nav cell beside its foot stays open
    # a reed pergola over the west end of the terrace, cushions and a low table under it
    for (x, y) in ((-5.6, -0.6), (-5.6, 3.6), (-2.4, -0.6), (-2.4, 3.6)):
        k.tube([(x, y, ZT), (x, y, ZT + 2.3)], 0.06, 'trunk', seg=5)
    for y in (-0.6, 3.6):
        k.tube([(-5.8, y, ZT + 2.3), (-2.2, y, ZT + 2.3)], 0.06, 'trunk', seg=6, ink=False)
    for j in range(5):
        x = -5.6 + j * 0.8
        k.tube([(x, -0.8, ZT + 2.42), (x, 3.8, ZT + 2.42)], 0.035, 'woodL', seg=4, ink=False)
    for j in range(6):
        if j == 3:
            continue
        y0 = -0.7 + j * 0.75
        k.rb(-5.75, -2.3, y0, y0 + 0.62, ZT + 2.462, ZT + 2.49, ('reed', 'fabS')[j % 2], ch=0.0, ink=False)
    k.cylr(-4.0, 1.5, ZT + 0.008, 0.45, 0.32, 'wood', seg=8, ch=0.0, ink=False)
    k.cylr(-4.0, 1.5, ZT + 0.32, 0.5, 0.025, 'brass', seg=10, ch=0.0, ink=False)
    for (x, y) in ((-5.0, 1.5), (-3.0, 1.5), (-4.0, 0.5), (-4.0, 2.5)):
        k.rb(x - 0.3, x + 0.3, y - 0.3, y + 0.3, ZT + 0.008, ZT + 0.16, rnd.choice(('fabR', 'fabI', 'fabS', 'fabG')), ch=0.0, seg=1, ink=False)
    k.lathe([(0.0, 0.0), (0.05, 0.0), (0.07, 0.05), (0.05, 0.1), (0.025, 0.15), (0.03, 0.17), (0.0, 0.17)], 'brass', seg=6, x=-4.0, y=1.5, z=ZT + 0.345, ink=False)
    # a water tank and pots on the room roof, laundry on the terrace, a rug airing over the front parapet
    k.lathe([(0.0, 0.0), (0.4, 0.0), (0.42, 0.06), (0.42, 0.85), (0.36, 0.9), (0.0, 0.92)], 'steel', seg=10, x=5.1, y=3.1, z=ZR, ink=False)
    k.finish('MerchantHouse', ao=ao)


# ================================================================ stalls
AWN = (('fabR', 'fabC'), ('fabS', 'fabC'), ('fabI', 'fabC'), ('fabG', 'fabC'), ('fabP', 'fabS'), ('rugR', 'fabS'))
SHADE = {'fabR': 'plasterRD', 'fabS': 'plasterOD', 'fabI': 'stoneSD', 'fabG': 'stoneSD', 'fabP': 'plasterRD', 'rugR': 'plasterRD'}


def _stall_frame(k, rnd, awn, counter=0.75, depth=1.3, posts='trunk'):
    """the stall: a cedar counter across the back (x -1.9..1.9, y 0..depth) with a lipped top and panelled front, a
    kick board, four posts on stone pads, a striped awning sloping out over the front from 2.7 m to 2.3 m with its
    scalloped valance, side cloths, the awning's coloured shade on the ground"""
    k.rb(-1.9, 1.9, 0.0, depth, 0.08, counter, 'wood', ch=0.0)
    k.rb(-1.95, 1.95, -0.05, depth + 0.02, counter, counter + 0.05, 'woodL', ch=0.012)
    for x in (-1.28, 0.0, 1.28):     # panels on the counter's front
        k.rb(x - 0.58, x + 0.58, -0.012, EMB, 0.18, counter - 0.08, 'woodD', ch=0.0, ink=False)
    k.rb(-1.92, 1.92, -0.03, depth + 0.01, 0.0, 0.08, 'woodD', ch=0.0, ink=False)
    for (x, y, h) in ((-1.88, -1.35, 2.3), (1.88, -1.35, 2.3), (-1.88, depth + 0.05, 2.7), (1.88, depth + 0.05, 2.7)):
        k.tube([(x, y, 0.0), (x + rnd.uniform(-0.02, 0.02), y, h)], 0.045, posts, seg=6)
    k.tube([(-1.95, -1.35, 2.3), (1.95, -1.35, 2.3)], 0.035, posts, seg=5, ink=False)
    k.tube([(-1.95, depth + 0.05, 2.7), (1.95, depth + 0.05, 2.7)], 0.035, posts, seg=5, ink=False)
    ca, cb = awn
    n = 6
    for i in range(n):
        xa, xb = -1.98 + 3.96 * i / n, -1.98 + 3.96 * (i + 1) / n
        k.prism([(depth + 0.1, 2.75), (-1.42, 2.35), (-1.42, 2.32), (depth + 0.1, 2.72)], xa, xb, ca if i % 2 == 0 else cb, ink=(i == 0))
        pts = [(xa, 2.33), (xb, 2.33), (xb, 2.13), ((xa + xb) / 2, 2.08), (xa, 2.13)]
        N.slab_poly(k, pts, -1.43, ca if i % 2 == 0 else cb, t=0.006)
    for s in (-1, 1):     # side cloth tied back to the front post, woven with bands of the awning's colour
        k.prism([(depth + 0.05, 2.7), (-1.3, 2.3), (-1.3, 1.65), (depth + 0.05, 1.25)], s * 1.93 - 0.006, s * 1.93 + 0.006, cb)
        yb, yf = depth + 0.05, -1.3

        def zt(y, a, b):
            return a + (b - a) * (y - yb) / (yf - yb)
        for side in (-1, 1):
            xf = s * 1.93 + side * 0.0095
            bands = []
            for (u0, u1) in ((0.06, 0.13), (0.2, 0.24), (0.84, 0.9)):     # fractions down from the top edge
                bands.append([(xf, y, zt(y, 2.7, 2.3) - (zt(y, 2.7, 2.3) - zt(y, 1.25, 1.65)) * u) for (y, u) in ((yb + 0.02, u0), (yf - 0.02, u0), (yf - 0.02, u1), (yb + 0.02, u1))])
            k.polys(bands, ca, (side, 0, 0))
    # the back cloth: a kilim hung from the back rail, its bands and lozenges facing the lane behind the stall
    yk = depth + 0.092
    k.rb(-1.82, 1.82, yk, yk + 0.012, 0.95, 2.66, cb, ch=0.0, ink=True)
    yo = yk + 0.016
    k.polys([[(-1.78, yo, z0), (1.78, yo, z0), (1.78, yo, z0 + 0.1), (-1.78, yo, z0 + 0.1)] for z0 in (1.02, 2.46)], ca, (0, 1, 0))
    k.polys([[(x, yo, 1.81), (x + 0.42, yo, 1.42), (x, yo, 1.15), (x - 0.42, yo, 1.42)] for x in (-1.2, 0.0, 1.2)] +
            [[(x, yo, 2.36), (x + 0.42, yo, 1.97), (x, yo, 1.7), (x - 0.42, yo, 1.97)] for x in (-0.6, 0.6)], ca, (0, 1, 0))
    k.polys([[(x, yo + 0.003, 1.62), (x + 0.16, yo + 0.003, 1.48), (x, yo + 0.003, 1.34), (x - 0.16, yo + 0.003, 1.48)] for x in (-1.2, 0.0, 1.2)], 'fabS' if ca != 'fabS' else 'fabR', (0, 1, 0))
    k.polys([[(x - 0.012, yo, 0.95), (x + 0.012, yo, 0.95), (x + 0.008, yo, 0.86), (x - 0.008, yo, 0.86)] for x in [-1.75 + 0.175 * i for i in range(21)]], cb, (0, 1, 0))
    shade = SHADE.get(ca, 'plasterOD')
    pts = [(-1.9, -1.42), (1.9, -1.42), (1.97, -0.6), (1.9, 0.0), (-1.9, 0.0), (-1.97, -0.6)]
    k.polys([[(x, y, 0.012) for (x, y) in pts]], shade, (0, 0, 1))
    k.col(-1.9, 1.9, 0.0, depth, 0.0, counter + 0.05)
    for x in (-1.88, 1.88):
        k.col(x - 0.08, x + 0.08, -1.43, -1.27, 0.0, 2.2)


def _chillies(k, x, y, z0, n, c):
    """a string of dried chillies (or garlic heads): a cord and small tapering pods hung along it"""
    k.tube([(x, y, z0 + 0.06), (x, y, z0 - 0.1 * n)], 0.004, 'woodD', seg=3, ink=False)
    for q in range(n):
        z = z0 - q * 0.1
        if c == 'fabC':
            k.lathe([(0.0, 0.0), (0.03, 0.035), (0.032, 0.06), (0.0, 0.09)], c, seg=5, x=x, y=y, z=z - 0.09, ink=False)
        else:
            k.cylr(x + 0.018 * ((q % 2) * 2 - 1), y, z - 0.11, 0.004, 0.11, c, seg=4, r2=0.02, ink=False)


def stall_spice(k, ao):
    k.begin()
    rnd = random.Random(301)
    _stall_frame(k, rnd, AWN[0])
    # stepped tiers of spice cones in baskets on the counter
    k.rb(-1.85, 1.85, 0.55, 1.28, 0.8, 1.05, 'woodL', ch=0.0, ink=False)
    k.rb(-1.85, 1.85, 0.95, 1.28, 1.05, 1.3, 'woodL', ch=0.0, ink=False)
    cols = ('spiceR', 'spiceY', 'spiceO', 'spiceG', 'potD', 'spiceR', 'fabC', 'spiceY')
    for (y, z, n) in ((0.32, 0.8, 4), (0.77, 1.05, 3), (1.12, 1.3, 3)):
        for i in range(n):
            x = -1.55 + 3.1 * (i + 0.5) / n
            M.basket(k, x, y, z, 0.2, 0.12, 'reed', fill=cols[(i * 3 + int(z * 10)) % len(cols)], fill_h=0.03, cone=0.24 + 0.07 * ((i + int(z * 7)) % 3), seg=7)
    # open sacks of grains, beans and dried roses in front, a brass scale and the price board
    for (x, c) in ((-1.35, 'sack'), (-0.55, 'fabC'), (1.3, 'sack')):
        M.sack(k, rnd, x, -0.35, 0.0, 0.26, 0.62, c, 'woodD', fill=rnd.choice(('spiceY', 'potD', 'fabC', 'spiceG', 'rugR')), open_=True)
    k.tube([(0.0, 0.2, 0.8), (0.0, 0.2, 1.5)], 0.015, 'brass', seg=6, ink=False)
    k.tube([(-0.35, 0.2, 1.48), (0.35, 0.2, 1.48)], 0.012, 'brass', seg=5, ink=False)
    for s in (-1, 1):
        for a in range(3):
            ang = 2 * math.pi * a / 3
            k.tube([(s * 0.35, 0.2, 1.48), (s * 0.35 + math.cos(ang) * 0.1, 0.2 + math.sin(ang) * 0.1, 1.2)], 0.003, 'brassD', seg=3, ink=False)
        k.lathe([(0.0, 0.0), (0.13, 0.02), (0.15, 0.05), (0.13, 0.05), (0.0, 0.025)], 'brass', seg=8, x=s * 0.35, y=0.2, z=1.15, ink=False)
    k.rb(1.0, 1.7, 1.29, 1.33, 0.8, 1.75, 'wood', ch=0.0, ink=False)
    k.rb(1.04, 1.66, 1.27, 1.29, 1.34, 1.71, 'iron', ch=0.0, ink=False)
    k.text('RAS EL', 0.1, 1.35, 1.267, 1.56, 'fabC', face='y-', font='display', maxw=0.56)
    k.text('HANOUT', 0.1, 1.35, 1.267, 1.43, 'spiceY', face='y-', font='display', maxw=0.56)
    # strings of dried chillies and garlic hanging from the awning's front rail
    for j, x in enumerate((-1.5, 0.9, 1.5)):
        _chillies(k, x, -1.35, 2.22, 5, 'spiceR' if j % 2 == 0 else 'fabC')
    k.finish('Stall_Spice', ao=ao)


def stall_rug(k, ao):
    k.begin()
    rnd = random.Random(311)
    _stall_frame(k, rnd, AWN[3], counter=0.45)
    import bz_town as T
    # rugs hung on a rail at the back, folded rugs stacked on the counter, rolled rugs standing in a basket
    k.tube([(-1.9, 1.32, 2.45), (1.9, 1.32, 2.45)], 0.03, 'woodL', seg=5, ink=False)
    for (x0, x1, z0) in ((-1.85, -0.65, 0.55), (-0.55, 0.65, 0.75), (0.75, 1.85, 0.6)):
        T._rug(k, x0, x1, z0, 2.4, 1.3, rnd)
    for (x, n) in ((-1.2, 5), (0.0, 4), (1.15, 6)):
        for j in range(n):
            c = rnd.choice(('rugR', 'rugB', 'fabR', 'fabC', 'fabS', 'fabI'))
            k.rb(x - 0.48 + 0.02 * (j % 2), x + 0.48 - 0.03 * (j % 3), 0.15 + 0.02 * (j % 2), 0.95, 0.5 + j * 0.07, 0.565 + j * 0.07, c, ch=0.0, ink=False)
            k.rb(x - 0.44, x + 0.44, 0.13, 0.17, 0.51 + j * 0.07, 0.555 + j * 0.07, 'fabC' if c != 'fabC' else 'rugR', ch=0.0, ink=False)
    k.cylr(1.6, -0.6, 0.0, 0.32, 0.45, 'reed', seg=10, ch=0.0, ink=False)
    for j in range(5):
        a = 2 * math.pi * j / 5
        x, y = 1.6 + math.cos(a) * 0.16, -0.6 + math.sin(a) * 0.16
        N.log(k, (x, y, 0.05), (x + math.cos(a) * 0.12, y + math.sin(a) * 0.12, 1.45 + 0.15 * (j % 2)), 0.07, rnd.choice(('rugR', 'rugB', 'fabS')), 'fabC', seg=6, ink=False)
    k.lathe([(0.0, 0.0), (0.18, 0.0), (0.2, 0.3), (0.15, 0.36), (0.0, 0.36)], 'woodL', seg=8, x=-1.5, y=-0.7, z=0.0, ink=False)
    k.finish('Stall_Rug', ao=ao)


def stall_lamp(k, ao):
    k.begin()
    rnd = random.Random(321)
    _stall_frame(k, rnd, AWN[2])
    # lanterns hanging from the awning's rails and a bar across the middle, lamps on the counter, trays and a teapot
    k.tube([(-1.9, -0.2, 2.5), (1.9, -0.2, 2.5)], 0.022, 'woodL', seg=5, ink=False)
    glasses = ('glassR', 'glass', 'glazeG', 'glazeB', 'tileY')
    for (y, zr, xs) in ((-1.35, 2.27, (-1.1, 1.3)), (-0.2, 2.47, (0.2,))):
        for i, x in enumerate(xs):
            L = 0.15 + 0.14 * ((i + int(y * 3)) % 3)
            M.pierced_lantern(k, x, y, zr - L - 0.38, 0.11, 0.36, rnd.choice(('brass', 'copper', 'brassD')), glasses[(i + int(y * 5)) % 5], kind=(i + int(y * 2)) % 3,
                              hang=zr)
    for i in range(2):
        x = -1.3 + i * 2.6
        M.pierced_lantern(k, x, 0.75, 0.82, 0.13, 0.44, 'brass', glasses[(i + 2) % 5], kind=(i + 1) % 3)
    for j in range(3):
        k.cylr(-0.65, 0.3, 0.8 + j * 0.03, 0.3 - 0.04 * j, 0.025, ('brass', 'copper')[j % 2], seg=12, ch=0.0, ink=False)
    k.lathe([(0.0, 0.0), (0.07, 0.0), (0.1, 0.06), (0.08, 0.13), (0.04, 0.16), (0.05, 0.19), (0.0, 0.2)], 'brass', seg=8, x=0.65, y=0.3, z=0.8, ink=False)
    k.tube([(0.74, 0.3, 0.88), (0.82, 0.3, 0.98), (0.85, 0.3, 1.0)], 0.01, 'brass', seg=4, ink=False)
    k.finish('Stall_Lamp', ao=ao)


def _plate(k, x, y, z, r, c, c2, rot=(90, 0, 0)):
    """a painted plate standing on a rack: the rim, the well, a ring of petals and a centre"""
    k.lathe([(0.0, 0.0), (r * 0.7, 0.0), (r, 0.03), (r * 0.98, 0.04), (r * 0.66, 0.012), (0.0, 0.012)], c, seg=10, x=x, y=y, z=z, rot=rot, ink=False)
    old = k.m.parent
    from ib_lib import mat_trs
    k.m.parent = old @ mat_trs((x, y, z), rot)
    pet = []
    for i in range(6):
        a = 2 * math.pi * i / 6
        cx, cy = math.cos(a) * r * 0.52, math.sin(a) * r * 0.52
        pet.append([(cx + math.cos(a + d) * r * 0.17, cy + math.sin(a + d) * r * 0.17, 0.016) for d in (0, 1.6, 3.14, 4.7)])
    k.polys(pet, c2, (0, 0, 1))
    k.polys([[(math.cos(2 * math.pi * i / 8) * r * 0.18, math.sin(2 * math.pi * i / 8) * r * 0.18, 0.017) for i in range(8)]], 'tileY', (0, 0, 1))
    k.m.parent = old


def stall_pottery(k, ao):
    k.begin()
    rnd = random.Random(331)
    _stall_frame(k, rnd, AWN[1])
    # tiered shelves, plates on a rack at the back, tagines and jars on the counter and stacked on the ground
    k.rb(-1.85, 1.85, 0.75, 1.28, 0.8, 1.15, 'woodL', ch=0.0, ink=False)
    k.rb(-1.9, 1.9, 1.29, 1.34, 0.8, 2.3, 'wood', ch=0.0, ink=False)
    for (z, n) in ((1.55, 3), (2.0, 2)):
        k.rb(-1.85, 1.85, 1.08, 1.25, z - 0.2, z - 0.17, 'woodL', ch=0.0, ink=False)
        for i in range(n):
            x = -1.45 + 2.9 * (i + 0.5) / n - (0.15 if z > 1.8 else 0.0)
            _plate(k, x, 1.22, z, 0.19, rnd.choice(('tileW', 'glazeB', 'glazeG', 'tileY')), rnd.choice(('tileB', 'tileT', 'rugR', 'glazeG')), rot=(70, 0, 0))
    for i in range(4):
        x = -1.45 + i * 0.95
        z = 0.8 if i % 2 else 1.15
        y = 0.35 if i % 2 else 1.0
        c = rnd.choice(('pot', 'glazeG', 'glazeB', 'tileW'))
        k.lathe([(0.0, 0.0), (0.2, 0.0), (0.22, 0.03), (0.18, 0.04), (0.0, 0.04)], c, seg=8, x=x, y=y, z=z, ink=False)
        k.lathe([(0.17, 0.04), (0.12, 0.14), (0.05, 0.26), (0.03, 0.3), (0.05, 0.33), (0.0, 0.36)], c, seg=8, x=x, y=y, z=z, ink=False)
    for (x, y, r, h, kd) in ((-1.5, -0.6, 0.18, 0.55, 0), (-1.05, -0.5, 0.14, 0.42, 1), (1.4, -0.55, 0.2, 0.62, 0), (1.0, -0.45, 0.12, 0.35, 2)):
        M.jar(k, x, y, 0.0, r, h, rnd.choice(('pot', 'potD', 'glazeG')), band=rnd.choice(('tileB', 'potD', None)), kind=kd, seg=8, handles=kd == 1)
    for j in range(3):
        k.lathe([(0.0, 0.0), (0.14, 0.0), (0.2, 0.1), (0.19, 0.11), (0.13, 0.015), (0.0, 0.015)], 'tileW' if j % 2 else 'glazeB', seg=8, x=0.3, y=0.25, z=0.8 + j * 0.03, ink=False)
    k.finish('Stall_Pottery', ao=ao)


def stall_textile(k, ao):
    k.begin()
    rnd = random.Random(341)
    _stall_frame(k, rnd, AWN[4])
    # bolts of cloth on shelves at the back, scarves on a rail at the front, slippers in rows, leather bags hung up
    k.rb(-1.9, 1.9, 0.95, 1.3, 0.8, 2.3, 'wood', ch=0.0, ink=False)
    cols = ('fabR', 'fabI', 'fabS', 'fabG', 'fabC', 'fabP', 'rugB', 'rugR')
    for (z, n) in ((1.25, 4), (1.75, 4), (2.2, 4)):
        k.rb(-1.85, 1.85, 0.75, 0.95, z - 0.45, z - 0.42, 'woodL', ch=0.0, ink=False)
        for i in range(n):
            x = -1.6 + 3.2 * (i + 0.5) / n
            N.log(k, (x, 0.78, z - 0.3), (x, 0.94, z - 0.3), 0.11, cols[(i + int(z * 4)) % len(cols)], 'fabC', seg=7, ink=False)
    k.tube([(-1.9, -1.2, 2.05), (1.9, -1.2, 2.05)], 0.016, 'woodL', seg=5, ink=False)
    for i in range(10):
        x = -1.75 + i * 0.39
        c = cols[(i * 3) % len(cols)]
        L = rnd.uniform(0.7, 1.1)
        k.prism([(-1.2 + 0.02, 2.06), (-1.2 - 0.06, 2.06 - L * 0.5), (-1.2 + 0.03, 2.06 - L), (-1.2 + 0.05, 2.06 - L), (-1.2 - 0.03, 2.06 - L * 0.5), (-1.2 + 0.04, 2.06)],
                x - 0.14, x + 0.14, c, ink=(i % 3 == 0))
    for j in range(2):      # slippers (babouches) in rows on the counter's top
        for i in range(8):
            x = -1.7 + i * 0.22
            y = 0.15 + j * 0.3
            c = ('spiceY', 'fabR', 'fabC', 'potD')[(i + j) % 4]
            UE.hull(k, [(x - 0.04, y - 0.12, 0.8), (x + 0.04, y - 0.12, 0.8), (x - 0.045, y + 0.1, 0.8), (x + 0.045, y + 0.1, 0.8), (x, y - 0.13, 0.84),
                        (x - 0.03, y - 0.06, 0.86), (x + 0.03, y - 0.06, 0.86), (x, y + 0.12, 0.81)], c, ink=False)
    for x in (1.2, 1.6):
        k.rb(x - 0.14, x + 0.14, -1.24, -1.16, 1.4, 1.75, 'potD', ch=0.02, seg=1, ink=False)
        k.tube([(x - 0.1, -1.2, 1.75), (x, -1.2, 2.0), (x + 0.1, -1.2, 1.75)], 0.008, 'woodD', seg=4, ink=False)
    k.finish('Stall_Textile', ao=ao)


def _heap(k, rnd, x, y, z, rx, ry, h, c, n=4):
    """a heap of round fruit in a crate: a bumpy mound (ribbed lathe) with a few whole fruit sitting on top"""
    k.lathe([(rx, 0.0), (rx * 0.92, h * 0.5), (rx * 0.55, h * 0.9), (0.0, h)], c, seg=10, x=x, y=y, z=z, sy=ry / rx, rib=(10, 0.12), ink=False)
    for i in range(n):
        a = 2 * math.pi * i / n + rnd.uniform(0, 0.5)
        k.sph(x + math.cos(a) * rx * 0.45, y + math.sin(a) * ry * 0.45, z + h * 0.82, 0.075, c, seg=(6, 4), ink=False)


def stalls(k, ao):
    stall_spice(k, ao)
    stall_rug(k, ao)
    stall_lamp(k, ao)
    stall_pottery(k, ao)
    stall_textile(k, ao)


# ================================================================ props
def tea_stall(k, ao):
    """TeaStall (4 x 4): a reed pergola on palm posts over a rug, two low brass tables with teapots and glasses,
    cushions, the brass samovar on its cart, a crate of mint"""
    k.begin()
    rnd = random.Random(401)
    for (x, y) in ((-1.8, -1.8), (1.8, -1.8), (-1.8, 1.8), (1.8, 1.8)):
        k.tube([(x, y, 0.0), (x, y, 2.5)], 0.06, 'trunk', seg=6, ink=False)
        k.cylr(x, y, 0.0, 0.1, 0.06, 'stoneSD', seg=6, ink=False)
        k.col(x - 0.08, x + 0.08, y - 0.08, y + 0.08, 0.0, 2.4)
    for y in (-1.8, 1.8):
        N.log(k, (-1.95, y, 2.5), (1.95, y, 2.5), 0.06, 'trunk', 'woodL', seg=5, ink=False)
    for j in range(5):
        x = -1.6 + j * 0.8
        k.tube([(x, -1.95, 2.62), (x, 1.95, 2.62)], 0.035, 'woodL', seg=4, ink=False)
    for j in range(5):
        y0 = -1.9 + j * 0.78
        k.rb(-1.95, 1.95, y0, y0 + 0.62, 2.66, 2.69, ('reed', 'fabG', 'reed', 'fabS', 'reed')[j], ch=0.0, ink=False)
    import bz_town as T
    k.rb(-1.6, 1.6, -1.6, 1.6, 0.0, 0.015, 'rugR', ch=0.0, ink=False)
    k.polys([[(-1.45, -1.45, 0.019), (1.45, -1.45, 0.019), (1.45, 1.45, 0.019), (-1.45, 1.45, 0.019)]], 'rugB', (0, 0, 1))
    k.polys([[(0.0, -1.1, 0.024), (1.1, 0.0, 0.024), (0.0, 1.1, 0.024), (-1.1, 0.0, 0.024)]], 'fabS', (0, 0, 1))
    k.polys([[(0.0, -0.5, 0.028), (0.5, 0.0, 0.028), (0.0, 0.5, 0.028), (-0.5, 0.0, 0.028)]], 'rugR', (0, 0, 1))
    for (tx, ty) in ((-0.8, -0.6), (0.7, 0.7)):
        k.lathe([(0.0, 0.0), (0.18, 0.0), (0.12, 0.08), (0.1, 0.32), (0.0, 0.33)], 'woodD', seg=8, x=tx, y=ty, z=0.02, ink=False)
        k.lathe([(0.0, 0.0), (0.42, 0.0), (0.45, 0.03), (0.42, 0.04), (0.0, 0.04)], 'brass', seg=10, x=tx, y=ty, z=0.35, ink=False)
        k.lathe([(0.0, 0.0), (0.07, 0.0), (0.1, 0.06), (0.08, 0.13), (0.04, 0.16), (0.05, 0.19), (0.0, 0.2)], 'steel', seg=10, x=tx, y=ty, z=0.39, ink=False)
        k.tube([(tx + 0.09, ty, 0.47), (tx + 0.17, ty, 0.56), (tx + 0.2, ty, 0.57)], 0.01, 'steel', seg=5, ink=False)
        for i in range(2):
            a = math.pi * i + 0.3
            gx, gy = tx + math.cos(a) * 0.26, ty + math.sin(a) * 0.26
            k.lathe([(0.0, 0.0), (0.025, 0.0), (0.028, 0.03), (0.022, 0.09), (0.0, 0.09)], ('glassR', 'glass', 'glazeG')[i % 3], seg=6, x=gx, y=gy, z=0.39, ink=False)
        k.col(tx - 0.42, tx + 0.42, ty - 0.42, ty + 0.42, 0.0, 0.39)
        for i in range(2):
            a = math.pi * i + rnd.uniform(0, 1)
            cx, cy = tx + math.cos(a) * 0.75, ty + math.sin(a) * 0.75
            k.rbr(cx, cy, 0.1, 0.5, 0.45, 0.16, rnd.choice(('fabR', 'fabI', 'fabS', 'fabG', 'fabP')), rot=(0, 0, math.degrees(a)), ch=0.04, seg=1, ink=False)
    # the samovar cart
    k.rb(1.0, 1.75, -1.6, -0.9, 0.35, 0.42, 'wood', ch=0.015, ink=False)
    for (x, y) in ((1.05, -1.55), (1.7, -1.55), (1.05, -0.95), (1.7, -0.95)):
        k.tube([(x, y, 0.0), (x, y, 0.36)], 0.02, 'wood', seg=5, ink=False)
    k.lathe([(0.0, 0.0), (0.14, 0.0), (0.1, 0.08), (0.16, 0.18), (0.18, 0.45), (0.14, 0.55), (0.08, 0.6), (0.1, 0.66), (0.04, 0.72), (0.0, 0.73)], 'brass',
            seg=8, x=1.38, y=-1.25, z=0.42, ink=False)
    k.tube([(1.55, -1.25, 0.6), (1.66, -1.25, 0.58), (1.68, -1.25, 0.54)], 0.014, 'brass', seg=5, ink=False)
    k.col(1.0, 1.75, -1.6, -0.9, 0.0, 1.1)
    M.crate(k, -1.7, -1.1, 1.0, 1.55, 0.02, 0.38, 'woodL', 'wood')
    for i in range(2):
        N.leafy(k, rnd, (-1.4 + rnd.uniform(-0.15, 0.15), 1.27 + rnd.uniform(-0.1, 0.1), 0.44), 0.14, ('palm', 'palmY', 'palmD'), lobes=2, n=6, ink=False)
    del T
    k.finish('TeaStall', ao=ao)


def _wheel(k, x, y, z, r, c, hub, spokes=10, w=0.06, axis='x'):
    rot = (0, 90, 0) if axis == 'x' else (90, 0, 0)
    X.ring(k, x, y, z, r, w * 0.5, c, seg=10, tseg=3, rot=rot, ink=True)
    k.push(x, y, 0, z=z)
    from ib_lib import mat_trs
    old = k.m.parent
    k.m.parent = old @ mat_trs((0, 0, 0), rot)
    for i in range(spokes):
        a = 2 * math.pi * i / spokes
        k.tube([(0, 0, 0), (math.cos(a) * r * 0.95, math.sin(a) * r * 0.95, 0)], 0.012, c, seg=4, ink=False)
    k.cylr(0, 0, -0.06, 0.06, 0.12, hub, seg=8, ch=0.01, ink=False)
    k.m.parent = old
    k.pop()


def cart(k, ao):
    """Cart (3 x 2): a timber hand cart on two spoked wheels, its shafts resting on a block, loaded with sacks, a crate
    and a basket of oranges"""
    k.begin()
    rnd = random.Random(421)
    k.rb(-1.0, 1.0, -0.7, 0.7, 0.62, 0.7, 'woodL', ch=0.012, ink=False)
    for x in (-0.6, -0.2, 0.2, 0.6):
        k.rb(x - 0.18, x + 0.18, -0.65, 0.65, 0.7, 0.705, 'wood', ch=0.0, ink=False)
    for (y0, y1) in ((-0.72, -0.66), (0.66, 0.72)):
        k.rb(-1.0, 1.0, y0, y1, 0.7, 1.05, 'wood', ch=0.01, ink=False)
        for x in (-0.9, -0.3, 0.3, 0.9):
            k.rb(x - 0.025, x + 0.025, y0 - 0.004, y1 + 0.004, 0.6, 1.08, 'woodD', ch=0.004, ink=False)
    for s in (-1, 1):
        _wheel(k, 0.0, s * 0.82, 0.48, 0.48, 'wood', 'iron', spokes=6, axis='y')
        k.rb(-0.08, 0.08, s * 0.72 - 0.03, s * 0.72 + 0.03, 0.4, 0.62, 'woodD', ch=0.01, ink=False)
        k.tube([(1.0, s * 0.55, 0.66), (1.45, s * 0.45, 0.25)], 0.04, 'wood', seg=6, ink=False)
    k.rb(1.3, 1.6, -0.5, 0.5, 0.0, 0.22, 'stoneSD', ch=0.03, ink=False)
    k.tube([(-0.05, -0.82, 0.48), (-0.05, 0.82, 0.48)], 0.03, 'iron', seg=6, ink=False)
    for (x, y, z, r) in ((-0.55, -0.2, 0.71, 0.26), (-0.5, 0.32, 0.71, 0.24)):
        M.sack(k, rnd, x, y, z, r, 0.6, 'sack', 'woodD')
    M.crate(k, 0.05, 0.7, -0.6, 0.0, 0.71, 1.12, 'woodL', 'wood', stencil='DAKHLA', sc='woodD')
    M.basket(k, 0.4, 0.35, 0.71, 0.26, 0.24, 'reed', fill='spiceO', fill_h=0.1, seg=8)
    _heap(k, rnd, 0.4, 0.35, 0.93, 0.22, 0.22, 0.14, 'spiceO', n=3)
    k.col(-1.0, 1.0, -0.86, 0.86, 0.0, 1.1)
    k.finish('Cart', ao=ao)


def truck(k, ao):
    """Truck (2 x 5, along Y, cab at -Y): an old blue market pickup: a rounded cab lofted through sections, the bonnet
    and grille, wheel arches and tyres, a load bed with stake sides, sacks under a roped tarp"""
    k.begin()
    rnd = random.Random(431)
    W = 0.86
    # cab and bonnet: sections along Y, lofted (loft_x along X: build in a turned frame, collision afterwards)
    k.push(0, 0, 90)
    st = []
    for (x, hb, ht, w) in ((-2.45, 0.42, 0.85, 0.78), (-2.3, 0.4, 1.02, 0.84), (-1.5, 0.4, 1.08, 0.86), (-1.2, 0.4, 1.12, 0.86), (-0.95, 0.4, 1.75, 0.84),
                           (-0.2, 0.4, 1.8, 0.84), (0.0, 0.4, 1.6, 0.86)):
        st.append((x, [(-w, hb), (w, hb), (w, ht - 0.12), (w - 0.1, ht), (-w + 0.1, ht), (-w, ht - 0.12)]))
    N.loft_x(k, st, lambda i, j: 'truck' if j != 3 and j != -1 else ('truck' if i < 3 else 'plasterW'), ink=True)
    k.pop()
    # windscreen and side windows (proud dark glass in chrome frames), the grille, lamps, the bumper
    for s in (-1, 1):
        k.rb(s * 0.845 - 0.006, s * 0.845 + 0.006, -0.9, -0.3, 1.2, 1.62, 'glassD', ch=0.0, ink=False)
        _wheel(k, s * 0.84, -1.75, 0.38, 0.32, 'tyre', 'steel', spokes=0, w=0.22)
        _wheel(k, s * 0.84, 1.45, 0.38, 0.32, 'tyre', 'steel', spokes=0, w=0.22)
        k.cylr(s * 0.92, -1.75, 0.38, 0.17, 0.02, 'chrome' if 'chrome' in k.pal.names else 'steel', seg=12, rot=(0, 90, 0), ink=False)
        k.cylr(s * 0.92, 1.45, 0.38, 0.17, 0.02, 'steel', seg=12, rot=(0, 90, 0), ink=False)
        k.lathe([(0.0, 0.0), (0.08, 0.0), (0.09, 0.04), (0.0, 0.05)], 'glass', seg=10, x=s * 0.55, y=-2.46, z=0.78, rot=(90, 0, 0), ink=False)
    k.rbr(0.0, -1.41, 1.42, 1.5, 0.04, 0.5, 'glassD', rot=(-40, 0, 0), ch=0.0, ink=False)
    k.rb(-0.48, 0.48, -2.46, -2.44, 0.48, 0.8, 'iron', ch=0.0, ink=False)
    k.polys([[(-0.42 + i * 0.17 - 0.05, -2.463, 0.5), (-0.42 + i * 0.17 + 0.05, -2.463, 0.5), (-0.42 + i * 0.17 + 0.05, -2.463, 0.78), (-0.42 + i * 0.17 - 0.05, -2.463, 0.78)] for i in range(6)], 'steel', (0, -1, 0))
    k.rb(-0.9, 0.9, -2.6, -2.45, 0.32, 0.45, 'steel', ch=0.0, ink=False)
    k.rb(-0.9, 0.9, 2.42, 2.55, 0.32, 0.45, 'steel', ch=0.0, ink=False)
    # the load bed: floor, stake sides, the tail board, sacks under a tarp, ropes
    k.rb(-0.88, 0.88, 0.02, 2.45, 0.42, 0.55, 'woodD', ch=0.02, ink=False)
    for (x0, x1) in ((-0.9, -0.84), (0.84, 0.9)):
        k.rb(x0, x1, 0.02, 2.45, 0.55, 1.05, 'wood', ch=0.01, ink=False)
        for y in (0.2, 0.85, 1.5, 2.2):
            k.rb(x0 - 0.01, x1 + 0.01, y - 0.03, y + 0.03, 0.5, 1.1, 'woodD', ch=0.004, ink=False)
    k.rb(-0.84, 0.84, 2.39, 2.45, 0.55, 1.05, 'wood', ch=0.0, ink=False)
    for (x, y, r) in ((-0.42, 0.5, 0.3), (0.42, 1.35, 0.3)):
        M.sack(k, rnd, x, y, 0.55, r, 0.6, 'sack', 'woodD')
    k.prism([(0.2, 0.95), (0.25, 1.55), (1.1, 1.75), (1.9, 1.6), (2.3, 1.1), (2.3, 1.0)], -0.86, 0.86, 'fabG', ink=False)
    for y in (0.7, 1.4, 2.0):
        k.tube([(-0.9, y, 1.05), (-0.6, y, 1.6), (0.6, y, 1.68), (0.9, y, 1.05)], 0.01, 'sack', seg=4, ink=False)
    k.rb(-0.12, 0.12, -2.48, -2.46, 0.86, 0.94, 'steel', ch=0.002, ink=False)
    k.col(-0.92, 0.92, -2.6, 2.55, 0.0, 1.2)
    k.finish('Truck', ao=ao)


def jars(k, ao):
    """Jars (2 x 2): three big water jars in a timber stand, smaller ones and a stack of bowls at their feet"""
    k.begin()
    rnd = random.Random(441)
    k.rb(-0.9, 0.9, -0.35, 0.35, 0.3, 0.38, 'wood', ch=0.012, ink=False)
    for x in (-0.85, 0.85):
        for y in (-0.3, 0.3):
            k.rb(x - 0.04, x + 0.04, y - 0.04, y + 0.04, 0.0, 0.3, 'woodD', ch=0.008, ink=False)
    for (x, kind, h) in ((-0.55, 0, 1.0), (0.0, 1, 1.25), (0.55, 0, 0.95)):
        M.jar(k, x, 0.0, 0.38, 0.27 if kind == 0 else 0.25, h, 'pot', band='potD', kind=kind, seg=8, handles=kind == 1, ink=True)
        k.cylr(x, 0.0, 0.38 + h - 0.012, 0.12, 0.03, 'wood', seg=8, ink=False)
    for (x, y, r, h, kd) in ((-0.7, -0.65, 0.14, 0.42, 1), (0.6, -0.6, 0.16, 0.36, 2)):
        M.jar(k, x, y, 0.0, r, h, rnd.choice(('glazeG', 'pot', 'glazeB')), kind=kd, seg=8)
    for j in range(2):
        k.lathe([(0.0, 0.0), (0.12, 0.0), (0.17, 0.08), (0.16, 0.09), (0.11, 0.012), (0.0, 0.012)], 'pot', seg=8, x=-0.2, y=0.7, z=j * 0.025, ink=False)
    k.col(-0.9, 0.9, -0.38, 0.38, 0.0, 1.5)
    k.finish('Jars', ao=ao)


def crates(k, ao, name='Crates', seed=451):
    """Crates (2 x 2): a merchant's stock against a wall: crates of two sizes stacked, sacks, a basket"""
    k.begin()
    rnd = random.Random(seed)
    M.crate(k, -0.9, 0.1, -0.8, 0.2, 0.0, 0.7, 'woodL', 'wood', stencil='ZAGORA', sc='woodD')
    M.crate(k, -0.8, 0.0, -0.75, 0.15, 0.7, 1.25, 'wood', 'woodD')
    M.crate(k, 0.2, 0.9, -0.2, 0.8, 0.0, 0.6, 'woodL', 'woodD', stencil='TAMR', sc='woodD')
    M.sack(k, rnd, 0.55, -0.55, 0.0, 0.28, 0.65, 'sack', 'woodD')
    M.sack(k, rnd, 0.5, 0.5, 0.6, 0.22, 0.5, 'fabC', 'woodD')
    M.basket(k, -0.4, 0.6, 0.0, 0.26, 0.3, 'reed', fill='spiceY', fill_h=0.08, cone=0.2, seg=8)
    k.col(-0.9, 0.9, -0.8, 0.8, 0.0, 1.25)
    k.finish(name, ao=ao)


def date_palm(k, rnd, x, y, h, lean=0.1, r=2.2, z0=0.0, n=10, teeth=5, bunches=3):
    """a date palm: a ringed trunk of stacked leaf-base segments, a husk boss, n pinnate fronds in three whorls (the
    upper ones rising, the lower ones arching and drooping), each cut deep into narrow leaflets with no ink edge, a
    skirt of dry fronds, hanging bunches of dates; returns the crown top"""
    ang = rnd.uniform(0, 2 * math.pi)
    dx, dy = math.cos(ang), math.sin(ang)
    segs = 6
    pts, radii = [], []
    for i in range(segs + 1):
        t = i / segs
        off = lean * h * t ** 1.6
        pts.append((x + dx * off, y + dy * off, z0 + h * t))
        radii.append(0.22 - 0.06 * t)
    UD.tube(k, pts, radii, lambda i: 'trunk' if i < segs - 1 else 'woodL', seg=6, flare=1.14)
    tx, ty, tz = pts[-1]
    hb = []
    for i in range(6):
        a = i / 6 * 2 * math.pi
        hb.append((tx + math.cos(a) * 0.17, ty + math.sin(a) * 0.17, tz - 0.4))
        hb.append((tx + math.cos(a + 0.5) * 0.3, ty + math.sin(a + 0.5) * 0.3, tz - 0.05))
    hb.append((tx, ty, tz + 0.2))
    k.hull(hb, 'palmD', ink=False)
    T = (tx, ty, tz + 0.06)
    a0 = rnd.uniform(0, 2 * math.pi)
    fc = lambda f: 'palmY' if f.normal.z > 0.5 else ('palm' if f.normal.z > -0.2 else 'palmD')
    for i in range(n):
        tier = i % 3
        a = a0 + (i + rnd.uniform(-0.2, 0.2)) / n * 2 * math.pi
        L = r * rnd.uniform(1.0, 1.2) * (0.8, 1.0, 1.08)[tier]
        Ti = (T[0] + math.cos(a) * 0.06, T[1] + math.sin(a) * 0.06, T[2] - 0.05 * tier + 0.004 * i)
        UD.blade(k, Ti, a, L, L * 0.2, rise=(0.75, 0.35, 0.12)[tier], droop=(0.15, 0.45, 0.8)[tier] + rnd.uniform(0.0, 0.12),
                 teeth=teeth, notch=0.1, sweep=0.75, fold=0.5, th=0.025, color=fc, ink=False)
    for i in range(3):
        a = a0 + (i + 0.5) / 3 * 2 * math.pi + 0.4
        UD.blade(k, (tx, ty, tz - 0.25), a, r * 0.7, r * 0.12, rise=0.0, droop=1.3, teeth=3, notch=0.3, sweep=0.5, fold=0.3, th=0.02, color='reed', ink=False)
    for i in range(bunches):
        a = a0 + 0.9 + i * 2.1
        bx, by = tx + math.cos(a) * 0.32, ty + math.sin(a) * 0.32
        k.tube([(tx + math.cos(a) * 0.15, ty + math.sin(a) * 0.15, tz - 0.1), (bx, by, tz - 0.3)], 0.025, 'palmY', seg=4, ink=False)
        k.lathe([(0.0, 0.0), (0.1, 0.08), (0.15, 0.3), (0.1, 0.48), (0.0, 0.52)], ('spiceO', 'potD', 'spiceY')[i % 3], seg=6, x=bx, y=by, z=tz - 0.82, rib=(6, 0.2), ink=False)
    return pts[-1]


def palm_planter(k, ao, name, seed, h):
    """Palm_A / _B (2 x 2): a date palm in an octagonal planter faced with zellige, a bench rim round it"""
    k.begin()
    rnd = random.Random(seed)
    N.loft_rings(k, [(0.0, _oct(1.0)), (0.1, _oct(1.0)), (0.1, _oct(0.95)), (0.47, _oct(0.95)), (0.5, _oct(0.98)), (0.55, _oct(0.98))],
                 lambda z: 'stoneSD' if z < 0.12 else ('plasterW' if z < 0.48 else 'stoneS'), ink=True)
    N.loft_rings(k, [(0.55, _oct(1.0)), (0.62, _oct(1.0))], lambda z: 'stoneS', ink=True)
    for i in range(8):
        a = 2 * math.pi * i / 8 + math.pi / 8 + math.pi / 8
        ap = 0.95 * math.cos(math.pi / 8)
        k.push(math.cos(a - math.pi / 8 + math.pi / 8) * 0, 0, 0)
        k.pop()
    for i in range(8):
        am = 2 * math.pi * i / 8 + math.pi / 4
        ap = 0.95 * math.cos(math.pi / 8)
        k.push(math.cos(am) * ap, math.sin(am) * ap, math.degrees(am) + 90)
        k.rb(-0.3, 0.3, -0.006, EMB, 0.1, 0.46, ('tileB', 'tileT')[i % 2], ch=0.002, ink=False)
        zellige_star(k, 0.0, 0.28, -0.009, 0.12, 'tileY', 'tileW')
        k.pop()
    k.polys([[(x, y, 0.6) for (x, y) in _oct(0.9)]], 'adobeD', (0, 0, 1))
    date_palm(k, rnd, 0.0, 0.0, h, lean=0.1, r=2.2, z0=0.58)
    k.col(-0.92, 0.92, -0.92, 0.92, 0.0, 0.62)
    k.finish(name, ao=ao)


def well(k, ao):
    """Well (3 x 3): a round stone well with a tiled kerb, two timber posts carrying the pulley beam, the rope and a
    bucket, a stone trough beside it"""
    k.begin()
    k.lathe([(0.0, 0.0), (0.95, 0.0), (0.95, 0.72), (0.88, 0.8), (0.7, 0.8), (0.7, 0.1), (0.0, 0.1)], lambda i: 'stoneS' if i < 2 else 'stoneSD', seg=12, ink=False)
    for i in range(12):
        a = 2 * math.pi * i / 12
        k.push(math.cos(a) * 0.95, math.sin(a) * 0.95, math.degrees(a) + 90)
        k.rb(-0.2, 0.2, -0.012, EMB, 0.22, 0.6, ('tileT', 'tileW', 'tileB')[i % 3], ch=0.0, ink=False)
        k.pop()
    k.polys([[(math.cos(2 * math.pi * i / 12) * 0.7, math.sin(2 * math.pi * i / 12) * 0.7, 0.62) for i in range(12)]], 'glassD', (0, 0, 1))
    for s in (-1, 1):
        k.tube([(s * 1.05, 0.0, 0.0), (s * 1.05, 0.0, 2.3)], 0.08, 'trunk', seg=6, ink=False)
    k.tube([(-1.2, 0.0, 2.3), (1.2, 0.0, 2.3)], 0.07, 'trunk', seg=6, ink=False)
    X.ring(k, 0.0, 0.0, 2.1, 0.16, 0.04, 'wood', seg=10, tseg=3, rot=(90, 0, 0))
    k.tube([(0.0, -0.05, 2.25), (0.0, -0.05, 2.0)], 0.02, 'iron', seg=5, ink=False)
    k.tube([(0.16, 0.0, 2.1), (0.16, 0.0, 1.0)], 0.01, 'sack', seg=4, ink=False)
    k.tube([(-0.16, 0.0, 2.1), (-0.55, 0.0, 0.8), (-0.85, 0.2, 0.82)], 0.01, 'sack', seg=4, ink=False)
    k.lathe([(0.0, 0.0), (0.12, 0.0), (0.15, 0.22), (0.13, 0.22), (0.0, 0.02)], 'copper', seg=10, x=0.16, y=0.0, z=0.78, ink=False)
    k.tube([(0.03, 0.0, 1.0), (0.16, 0.0, 1.06), (0.29, 0.0, 1.0)], 0.006, 'iron', seg=4, ink=False)
    k.rb(-1.4, -0.6, 1.0, 1.4, 0.0, 0.45, 'stoneS', ch=0.03, ink=False)
    k.rb(-1.32, -0.68, 1.06, 1.34, 0.36, 0.42, 'water', ch=0.0, ink=False)
    k.col(-0.95, 0.95, -0.95, 0.95, 0.0, 0.8)
    for s in (-1, 1):
        k.col(s * 1.05 - 0.08, s * 1.05 + 0.08, -0.08, 0.08, 0.0, 2.3)
    k.col(-1.4, -0.6, 1.0, 1.4, 0.0, 0.45)
    k.finish('Well', ao=ao)


def rug_line(k, ao):
    """RugLine (4 x 1): two posts and a line across with rugs hung up to air, a rolled one leaning on a post"""
    k.begin()
    rnd = random.Random(461)
    import bz_town as T
    for x in (-1.9, 1.9):
        k.tube([(x, 0.0, 0.0), (x, 0.0, 2.3)], 0.05, 'trunk', seg=7, ink=False)
        k.cylr(x, 0.0, 0.0, 0.12, 0.08, 'stoneSD', seg=8, ch=0.01, ink=False)
    k.tube([(-1.9, 0.0, 2.2), (1.9, 0.0, 2.2)], 0.02, 'woodL', seg=6, ink=False)
    for (x0, x1, z0) in ((-1.8, -0.5, 0.5), (-0.4, 0.6, 0.7), (0.7, 1.8, 0.35)):
        T._rug(k, x0, x1, z0, 2.18, 0.0, rnd)
        k.push(0, 0, 180)
        k.pop()
    k.rb(-1.8, 1.8, 0.005, 0.016, 0.4, 2.15, 'rugB', ch=0.0, ink=False)
    N.log(k, (1.75, 0.3, 0.05), (1.88, 0.1, 1.4), 0.08, 'rugR', 'fabC', seg=8, ink=False)
    k.col(-1.9, 1.9, -0.15, 0.15, 0.0, 2.2)
    k.finish('RugLine', ao=ao)


def scooter(k, ao):
    """Scooter (1 x 2, along Y): a moped on its stand: two wheels with drum hubs, the step-through frame, the seat, the
    handlebar with its lamp and mirrors, a crate of bread tied on the back"""
    k.begin()
    for y in (-0.65, 0.62):
        _wheel(k, 0.0, y, 0.24, 0.22, 'tyre', 'steel', spokes=0, w=0.1)
    k.tube([(0.0, -0.65, 0.24), (0.0, -0.58, 0.55), (0.0, -0.5, 0.95)], 0.03, 'steel', seg=6, ink=False)
    k.tube([(0.0, -0.5, 0.92), (0.0, -0.2, 0.4), (0.0, 0.3, 0.38), (0.0, 0.5, 0.6)], 0.045, 'truck', seg=8, ink=False)
    k.rb(-0.16, 0.16, -0.25, 0.15, 0.36, 0.42, 'tyre', ch=0.02, ink=False)
    k.rb(-0.13, 0.13, 0.0, 0.55, 0.62, 0.72, 'tyre', ch=0.04, ink=False)
    k.prism([(0.1, 0.4), (0.55, 0.55), (0.8, 0.5), (0.7, 0.3), (0.35, 0.3)], -0.15, 0.15, 'truck', ink=False)
    k.tube([(-0.32, -0.52, 0.98), (0.32, -0.52, 0.98)], 0.014, 'steel', seg=6, ink=False)
    k.lathe([(0.0, 0.0), (0.06, 0.0), (0.07, 0.04), (0.0, 0.06)], 'glass', seg=10, x=0.0, y=-0.6, z=0.9, rot=(90, 0, 0), ink=False)
    for s in (-1, 1):
        k.tube([(s * 0.25, -0.52, 0.98), (s * 0.28, -0.52, 1.15)], 0.006, 'steel', seg=4, ink=False)
        k.cylr(s * 0.28, -0.52, 1.15, 0.04, 0.012, 'chrome' if 'chrome' in k.pal.names else 'steel', seg=8, rot=(90, 0, 0), ink=False)
    k.tube([(0.0, 0.1, 0.3), (0.15, 0.1, 0.0)], 0.012, 'steel', seg=4, ink=False)
    M.crate(k, -0.2, 0.2, 0.55, 0.9, 0.72, 0.98, 'woodL', 'wood')
    for i in range(3):
        N.log(k, (-0.12 + i * 0.12, 0.6, 1.0), (-0.12 + i * 0.12, 0.85, 1.0), 0.04, 'sand', 'woodL', seg=6, ink=False)
    k.col(-0.3, 0.3, -0.9, 0.9, 0.0, 1.0)
    k.finish('Scooter', ao=ao)


def ground_rug(k, name, seed, ao=False):
    """Rug_A / _B (3 x 2, laid on the ground for sale, walked over): the field, borders, a medallion, fringes"""
    k.begin()
    rnd = random.Random(seed)
    base, b2 = (('rugR', 'rugB') if seed % 2 else ('rugB', 'rugR'))
    k.rb(-1.4, 1.4, -0.9, 0.9, 0.0, 0.012, base, ch=0.0, ink=False)
    z = 0.015
    bands = [(-1.32, 1.32, -0.82, -0.74), (-1.32, 1.32, 0.74, 0.82), (-1.32, -1.24, -0.74, 0.74), (1.24, 1.32, -0.74, 0.74)]
    k.polys([[(a, c, z), (b, c, z), (b, d, z), (a, d, z)] for (a, b, c, d) in bands], 'fabC', (0, 0, 1))
    k.polys([[(0.0, -0.6, z), (0.75, 0.0, z), (0.0, 0.6, z), (-0.75, 0.0, z)]], b2, (0, 0, 1))
    k.polys([[(0.0, -0.35, z + 0.003), (0.42, 0.0, z + 0.003), (0.0, 0.35, z + 0.003), (-0.42, 0.0, z + 0.003)]], 'fabS', (0, 0, 1))
    k.polys([[(math.cos(2 * math.pi * i / 8) * 0.12, math.sin(2 * math.pi * i / 8) * 0.12, z + 0.006) for i in range(8)]], 'fabC', (0, 0, 1))
    for s in (-1, 1):
        k.polys([[(s * 1.05, -0.3, z), (s * 0.9, 0.0, z), (s * 1.05, 0.3, z), (s * 1.2, 0.0, z)]], 'fabS', (0, 0, 1))
        fr = []
        for i in range(30):
            y = -0.88 + i * 0.06
            fr.append([(s * 1.4, y - 0.008, 0.004), (s * 1.5, y - 0.006, 0.004), (s * 1.5, y + 0.006, 0.004), (s * 1.4, y + 0.008, 0.004)])
        k.polys(fr, 'fabC', (0, 0, 1))
    del rnd
    k.finish(name, ao=ao)


def paving(k, ao=False):
    """Paving (6 x 6, walked over): a square of old terracotta set into the market's ground: a worn stone border, a
    field of fired clay tiles in their natural shades (no two alike, a few cracked or gone to sand), and at its
    centre a zellige rosette, an eight-point star in cobalt and white with a ring of ochre tesserae; small stars at
    the corners"""
    import random as _r
    k.begin()
    rnd = _r.Random(66)
    k.rb(-3.0, 3.0, -3.0, 3.0, -0.02, 0.012, 'stoneSD', ch=0.0, ink=False)
    z = 0.016
    cols = {'pot': [], 'adobe': [], 'potD': [], 'plasterRD': []}
    for i in range(10):
        for j in range(10):
            x, y = -2.5 + i * 0.5, -2.5 + j * 0.5
            if 1.6 < math.hypot(x + 0.25, y + 0.25) < 1.95 and (i + j) % 3 == 0:
                continue      # a tile gone, sand in the hole
            if math.hypot(x + 0.25, y + 0.25) < 1.45:
                continue      # under the rosette
            q = rnd.random()
            c = 'pot' if q < 0.45 else ('adobe' if q < 0.75 else ('potD' if q < 0.9 else 'plasterRD'))
            g = rnd.uniform(0.02, 0.035)
            cols[c].append([(x + g, y + g, z), (x + 0.5 - g, y + g, z), (x + 0.5 - g, y + 0.5 - g, z), (x + g, y + 0.5 - g, z)])
    for c, L in cols.items():
        if L:
            k.polys(L, c, (0, 0, 1))
    # the rosette: a stone ring, the ochre ring of tesserae, the cobalt star, the white star inside, a cobalt heart
    def ring(r0, r1, n, zz, c):
        q = []
        for i in range(n):
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            q.append([(math.cos(a0) * r0, math.sin(a0) * r0, zz), (math.cos(a0) * r1, math.sin(a0) * r1, zz), (math.cos(a1) * r1, math.sin(a1) * r1, zz),
                      (math.cos(a1) * r0, math.sin(a1) * r0, zz)])
        k.polys(q, c, (0, 0, 1))
    k.polys([[(math.cos(2 * math.pi * i / 24) * 1.45, math.sin(2 * math.pi * i / 24) * 1.45, z + 0.003) for i in range(24)]], 'stoneS', (0, 0, 1))
    ring(1.18, 1.36, 24, z + 0.006, 'stoneSD')

    def star(r_out, r_in, zz, c, rot=0.0):
        k.polys([[(math.cos(math.pi * i / 8 + rot) * (r_out if i % 2 == 0 else r_in), math.sin(math.pi * i / 8 + rot) * (r_out if i % 2 == 0 else r_in), zz)
                  for i in range(16)]], c, (0, 0, 1))
    star(1.1, 0.72, z + 0.009, 'tileB')
    star(0.78, 0.5, z + 0.012, 'tileW', rot=math.pi / 8)
    star(0.42, 0.27, z + 0.015, 'tileT')
    k.polys([[(math.cos(2 * math.pi * i / 8) * 0.14, math.sin(2 * math.pi * i / 8) * 0.14, z + 0.018) for i in range(8)]], 'tileW', (0, 0, 1))
    for (cx, cy) in ((-2.55, -2.55), (2.55, -2.55), (2.55, 2.55), (-2.55, 2.55)):
        k.polys([[(cx + math.cos(math.pi * i / 4) * (0.3 if i % 2 == 0 else 0.17), cy + math.sin(math.pi * i / 4) * (0.3 if i % 2 == 0 else 0.17), z + 0.003)
                  for i in range(8)]], 'tileB', (0, 0, 1))
    k.finish('Paving', ao=ao)


def flags(k, name, seed, holes=0, ragged=False, ao=False):
    """Flags_A / _B / _C (2 x 2, walked over): old flagstones of the market streets, laid in a jittered grid, each
    slab its own size, tilt and shade with sand in the joints; _B has slabs gone, one cracked, _C runs out ragged into
    the sand on one side (the streets' edges)"""
    k.begin()
    rnd = random.Random(seed)
    P = {}
    for i in range(5):
        for j in range(5):
            jx = 0.0 if i in (0, 4) else rnd.uniform(-0.1, 0.1)
            jy = 0.0 if j in (0, 4) else rnd.uniform(-0.1, 0.1)
            P[i, j] = (-1.0 + 0.5 * i + jx, -1.0 + 0.5 * j + jy)
    gone = set()
    while len(gone) < holes:
        gone.add((rnd.randrange(4), rnd.randrange(4)))
    cracked = (rnd.randrange(4), rnd.randrange(4)) if holes else None
    cols = ('stoneS', 'stoneS', 'stoneSD', 'marble', 'stoneS', 'stoneSD')
    for i in range(4):
        for j in range(4):
            if (i, j) in gone or (ragged and (i == 3 or (i == 2 and rnd.random() < 0.6))):
                continue
            q = [P[i, j], P[i + 1, j], P[i + 1, j + 1], P[i, j + 1]]
            cx, cy = sum(a for a, b in q) / 4, sum(b for a, b in q) / 4
            ins = [rnd.uniform(0.018, 0.045) for _ in q]
            q = [(a + (cx - a) * d / 0.25, b + (cy - b) * d / 0.25) for (a, b), d in zip(q, ins)]
            q = [(max(-0.97, min(0.97, a)), max(-0.97, min(0.97, b))) for (a, b) in q]     # 3 cm clear of the piece's edges
            zt = rnd.uniform(0.012, 0.03)
            rnd.random()     # (keeps the slabs' random sequence)
            c = cols[rnd.randrange(len(cols))]
            if (i, j) == cracked:      # split along a diagonal, the halves sunk a little apart
                for tri in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                    tx_, ty_ = sum(a for a, b in tri) / 3, sum(b for a, b in tri) / 3
                    tri = [(a + (tx_ - a) * 0.08, b + (ty_ - b) * 0.08) for (a, b) in tri]
                    zz = zt - rnd.uniform(0.004, 0.01)
                    k.polys([[(a, b, zz) for (a, b) in tri]], c, (0, 0, 1))
                continue
            k.polys([[(a, b, zt) for (a, b) in q]], c, (0, 0, 1))     # flat tops only (each slab its own height)
    k.finish(name, ao=ao)


def parasol(k, ao, name, seed, kind):
    """Parasol_A / _B (3 x 3): a street seller under a big striped parasol on a reed mat: (A) baskets of oranges,
    dates, tomatoes and mint, a crate of melons, a scale; (B) brass trays, tagines and lanterns; a stool and a sack"""
    k.begin()
    rnd = random.Random(seed)
    # the mat: reed with a woven border
    k.rb(-1.3, 1.3, -1.05, 1.05, 0.0, 0.012, 'reed', ch=0.0, ink=False)
    z = 0.0155
    k.polys([[(-1.22, -0.97, z), (1.22, -0.97, z), (1.22, -0.9, z), (-1.22, -0.9, z)], [(-1.22, 0.9, z), (1.22, 0.9, z), (1.22, 0.97, z), (-1.22, 0.97, z)]], 'woodL', (0, 0, 1))
    # the parasol: a leaning pole in a stone weight, ribs, eight striped panels, a scalloped hem, the finial
    px, py, H = 0.95, 0.75, 2.75
    k.cylr(px, py, 0.0, 0.2, 0.22, 'stoneSD', seg=8, r2=0.16, ch=0.0, ink=True)
    top = (0.05, 0.0, H)
    k.tube([(px, py, 0.2), top], 0.03, 'woodL', seg=6)
    R, rim = 1.55, H - 0.55
    ca, cb = (('fabR', 'fabC'), ('fabI', 'fabS'))[kind]
    rimp = [(top[0] + math.cos(2 * math.pi * i / 8) * R, top[1] + math.sin(2 * math.pi * i / 8) * R, rim) for i in range(8)]
    for i in range(8):
        a, b = rimp[i], rimp[(i + 1) % 8]
        k.polys([[top, a, b]], ca if i % 2 else cb, (0, 0, 1))
        dn = lambda p_: (p_[0], p_[1], p_[2] - 0.006)
        k.polys([[dn(top), dn(a), dn(b)]], SHADE.get(ca, 'plasterOD') if i % 2 else 'stoneSD', (0, 0, -1))
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        k.polys([[(a[0], a[1], rim), (b[0], b[1], rim), (m[0] * 0.98 + top[0] * 0.02, m[1] * 0.98 + top[1] * 0.02, rim - 0.16)]], ca if i % 2 == 0 else cb, (m[0] - top[0], m[1] - top[1], 0))
        k.tube([(top[0], top[1], H - 0.03), (a[0] * 0.97 + top[0] * 0.03, a[1] * 0.97 + top[1] * 0.03, rim - 0.01)], 0.008, 'woodD', seg=3, ink=False)
    k.lathe([(0.0, 0.0), (0.05, 0.0), (0.03, 0.1), (0.0, 0.16)], 'brass', seg=6, x=top[0], y=top[1], z=H - 0.01, ink=False)
    # a stool and a sack by the pole
    k.cylr(-1.0, 0.75, 0.0, 0.17, 0.32, 'wood', seg=8, r2=0.14, ch=0.0, ink=True)
    k.cylr(-1.0, 0.75, 0.32, 0.2, 0.03, 'fabR', seg=8, ch=0.0, ink=False)
    M.sack(k, rnd, -1.0, 1.25, 0.0, 0.25, 0.55, 'sack', 'woodD', fill='potD', open_=True)
    if kind == 0:
        for (x, y, c, heap) in ((-0.65, -0.55, 'spiceO', True), (0.0, -0.6, 'potD', False), (0.6, -0.5, 'spiceR', True), (-0.2, 0.15, 'spiceG', False)):
            M.basket(k, x, y, 0.012, 0.27, 0.22, 'reed', fill=c, fill_h=0.06, seg=8)
            if heap:
                _heap(k, rnd, x, y, 0.2, 0.22, 0.22, 0.12, c, n=2)
            else:
                k.lathe([(0.24, 0.0), (0.2, 0.06), (0.1, 0.12), (0.0, 0.14)], c, seg=8, x=x, y=y, z=0.2, rib=(8, 0.25), ink=False)
        M.crate(k, 0.25, 0.95, -0.05, 0.55, 0.012, 0.4, 'woodL', 'wood', stencil='BATTIKH', sc='woodD')
        for (x, y) in ((0.45, 0.15), (0.75, 0.2), (0.6, 0.42), (0.38, 0.4)):
            k.sph(x, y, 0.5, 0.15, 'palm' if (x * 10) % 2 < 1 else 'palmY', seg=(6, 4), ink=False)
        k.tube([(0.0, 0.6, 0.012), (0.0, 0.6, 0.6)], 0.012, 'brass', seg=4, ink=False)
        k.tube([(-0.25, 0.6, 0.6), (0.25, 0.6, 0.6)], 0.01, 'brass', seg=4, ink=False)
        for sx in (-1, 1):
            k.lathe([(0.0, 0.0), (0.11, 0.015), (0.12, 0.04), (0.0, 0.02)], 'brass', seg=8, x=sx * 0.25, y=0.6, z=0.4, ink=False)
            k.tube([(sx * 0.25, 0.6, 0.42), (sx * 0.25, 0.6, 0.6)], 0.003, 'brassD', seg=3, ink=False)
        k.col(-0.95, 0.95, -0.9, 0.62, 0.0, 0.45)
    else:
        for (x, y, r) in ((-0.6, -0.5, 0.3), (0.2, -0.55, 0.26)):
            k.rbr(x, y + 0.25, 0.32, 0.6, 0.04, 0.6, 'brass', rot=(-12, 0, 0), ch=0.0, seg=1, ink=False)
            k.cylr(x, y + 0.222, 0.32, r, 0.012, 'brassD', seg=10, rot=(78, 0, 0), ink=False)
        for (x, y, c) in ((-0.5, 0.2, 'tileB'), (0.0, 0.25, 'glazeG'), (0.55, 0.1, 'pot')):
            k.lathe([(0.0, 0.0), (0.2, 0.0), (0.22, 0.03), (0.18, 0.04), (0.0, 0.04)], c, seg=8, x=x, y=y, z=0.012, ink=False)
            k.lathe([(0.17, 0.04), (0.12, 0.14), (0.05, 0.26), (0.03, 0.3), (0.05, 0.33), (0.0, 0.36)], c, seg=8, x=x, y=y, z=0.012, ink=False)
        for (x, y, kd) in ((0.75, -0.45, 0),):
            M.pierced_lantern(k, x, y, 0.012, 0.11, 0.36, 'brass', ('glassR', 'glazeB')[kd // 2], kind=kd)
        k.col(-0.92, 0.48, -0.42, -0.12, 0.0, 0.6)
        k.col(-0.74, 0.79, -0.04, 0.48, 0.0, 0.38)
        k.col(0.63, 0.87, -0.57, -0.33, 0.0, 0.48)
    k.col(px - 0.2, px + 0.2, py - 0.2, py + 0.2, 0.0, 2.2)
    k.col(-1.2, -0.8, 0.55, 0.95, 0.0, 0.35)
    k.finish(name, ao=ao)


def props(k, ao):
    tea_stall(k, ao)
    cart(k, ao)
    truck(k, ao)
    jars(k, ao)
    crates(k, ao, 'Crates', 451)
    palm_planter(k, ao, 'Palm_A', 471, 7.5)
    palm_planter(k, ao, 'Palm_B', 477, 9.0)
    well(k, ao)
    rug_line(k, ao)
    scooter(k, ao)
    ground_rug(k, 'Rug_A', 481, ao)
    paving(k, ao)
    flags(k, 'Flags_A', 501, ao=ao)
    flags(k, 'Flags_B', 503, holes=3, ao=ao)
    flags(k, 'Flags_C', 507, ragged=True, ao=ao)
    parasol(k, ao, 'Parasol_A', 511, 0)
    parasol(k, ao, 'Parasol_B', 513, 1)


def build(k, ao):
    sabil(k, ao)
    minaret(k, ao)
    merchant_house(k, ao)
    stalls(k, ao)
    props(k, ao)
