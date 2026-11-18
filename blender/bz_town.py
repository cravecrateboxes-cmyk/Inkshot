"""kit-bazaar: the town round the market squares. Every ring cell on a house side is one 1 m slice of a house: the
facade (a plaster wall a metre thick with real openings cut through it: horseshoe doors with studded cedar leaves in
tiled surrounds, barred windows with lintels and sills, louvred shutters, lattice oriels, twin-arched windows, blind
niches with a public tap, arched shop fronts with their goods) and the house behind it (its body and flat roof to 5 m
deep, with water tanks, dishes, laundry and roof boxes), the parapet with stepped merlons, spouts or beam ends.
Houses are 1 (a buttress pier), 3, 4 or 5 m wide (House_<T><i>: slice i of type T); their mouldings stop short of a
house's ends, so the houses read apart and meet any corner cleanly.

The town wall: Rampart_A / _B / _C (1 m of the walkway's parapet with merlons and loopholes, the outer face falling
nine metres to the palm grove), Rampart_TowerL / M / R (a square wall tower three cells wide), Corner_Tower (a corner
bastion where the wall meets the houses), Corner_House (where two house rows meet), the alley mouths (Wall_Gap_A / B /
C: crates, jars and sacks piled across an alley that runs on), the town gate (GateFrame, GateShutter), the covered souk
between the squares (TrailWall, _Shop, _Lamp, TrailEnd), the hatch, the stand, and the backdrop (the alleys running on,
blocks of houses, domes and a second minaret, the kasbah on its hill, the town wall running on, palm groves, dunes,
the far jebel)."""
import math
import random

import nm_kit as N
import nm58_kit as X
import nm66_kit as M
from nm_kit import EMB

FR = -0.5          # the facade plane (the zone side faces -Y)
THICK = 1.0        # the facade wall's thickness
DEEP = 5.0         # the house body runs back to y = DEEP
INS = 0.06         # mouldings stop this far short of a house's ends
DADO = 1.05

# house types: n slices, parapet top H, floor levels, colours, the ground and upper floor elements per slice
HOUSES = {
    'A': dict(n=4, H=7.0, floors=(0.0, 3.5), wall='plasterO', dado='plasterOD', trim='stoneS', shut='glazeG', door='wood', par='step', roof='stoneSD',
              frame='tileT', g=['door', 'grille', 'grille', 'niche'], u=[['win', 'mash', 'win', 'blank']], spout=(1, 3)),
    'C': dict(n=5, H=7.6, floors=(0.0, 3.8), wall='plasterR', dado='plasterRD', trim='stoneS', shut='woodL', door='wood', par='round', roof='stoneSD',
              frame='tileY', g=['shopL', 'shopR', 'door', 'shopL', 'shopR'], u=[['win', 'mash', 'blank', 'win', 'win']], spout=(2, 4)),
    'D': dict(n=3, H=11.2, floors=(0.0, 3.6, 7.2), wall='adobe', dado='adobeD', trim='adobeD', shut='wood', door='woodD', par='step', roof='adobeD',
              frame='stoneS', g=['niche', 'gdoor', 'grille'], u=[['slit', 'mash', 'slit'], ['win', 'twin', 'blank']], vigas=True, spout=(1,)),
    'P': dict(n=1, H=6.4, floors=(0.0, 3.4), wall='plasterOD', dado='adobeD', trim='stoneSD', shut='wood', door='wood', par='plain', roof='stoneSD',
              frame='stoneS', g=['pier'], u=[['pier']], spout=()),
}
WIDTH = {t: h['n'] for t, h in HOUSES.items()}


def _pfx(T):
    return 'House_%s' % T


def piece_names():
    out = []
    for t, h in HOUSES.items():
        for i in range(h['n']):
            out.append('%s%d' % (_pfx(t), i))
    return out


# ================================================================ facade elements
# each returns (half profiles cut through the wall, decorate(k)) for one slice centred at x = 0
def _door(T, z0, rnd, big=False):
    w = 0.72
    zs = z0 + (2.15 if big else 1.9)
    half = M.half_horseshoe(w, z0, zs, flare=0.1)

    def deco(k):
        M.opening_frame(k, 0.0, half, FR, T['frame'], w=0.05, d=0.022)
        top = half[-1][1] + 0.12
        if not big:   # the alfiz: a square moulded frame round the arch, tiles in its spandrels
            X_ = 0.485
            for (a, b, za, zb) in ((-X_, -X_ + 0.035, z0, top), (X_ - 0.035, X_, z0, top), (-X_ + 0.035, X_ - 0.035, top - 0.04, top)):
                k.rb(a, b, FR - 0.035, FR + EMB, za, zb, T['trim'], ch=0.0, ink=False)
            for s in (-1, 1):
                pts = [(s * 0.2, top - 0.045), (s * (X_ - 0.04), top - 0.045), (s * (X_ - 0.04), zs + 0.35)]
                N.slab_poly(k, pts, FR, T['frame'] if T['frame'] != 'stoneS' else 'tileT', t=0.008)
        else:         # a carved cedar lintel over the tall door
            k.rb(-0.47, 0.47, FR - 0.06, FR + EMB, top, top + 0.16, 'woodD', ch=0.012, ink=False)
            for i in range(9):
                x = -0.42 + i * 0.105
                k.rb(x - 0.025, x + 0.025, FR - 0.075, FR - 0.055, top + 0.03, top + 0.13, 'wood', ch=0.004, ink=False)
        M.studded_door(k, 0.0, half, FR + 0.2, T['door'], 'iron', band='iron', leaves=2)
        k.rb(-w / 2 - 0.06, w / 2 + 0.06, FR - 0.12, FR + 0.2, 0.0, 0.09, T['trim'], ch=0.0, ink=False)   # the threshold step
        if rnd.random() < 0.5:   # the house number on a tile over the arch
            zt = top + (0.2 if big else -0.03)
            k.rb(-0.09, 0.09, FR - 0.03 - (0.05 if big else 0), FR - 0.018 - (0.05 if big else 0), zt, zt + 0.13, 'tileW', ch=0.003, ink=False)
            k.text(str(rnd.choice((7, 12, 19, 24, 31, 40))), 0.08, 0.0, FR - 0.034 - (0.05 if big else 0), zt + 0.03, 'tileB', face='y-', font='display')
    return [half], deco


def _grille(T, z0, rnd):
    w, zb, zt = 0.56, z0 + 1.0, z0 + 1.95
    half = M.half_rect(w, zb, zt)

    def deco(k):
        k.rb(-w / 2 - 0.1, w / 2 + 0.1, FR - 0.05, FR + 0.12, zt - 0.06, zt + 0.08, 'wood', ch=0.012, ink=False)     # cedar lintel
        k.rb(-w / 2 - 0.07, w / 2 + 0.07, FR - 0.06, FR + 0.12, zb - 0.07, zb + 0.004, T['trim'], ch=0.0, ink=False)  # sill
        k.rb(-w / 2, w / 2, FR + 0.36, FR + 0.38, zb, zt, 'woodD', ch=0.0, ink=False)                      # closed inner shutter
        for i in range(1, 3):
            k.rb(-w / 2 + 0.02, w / 2 - 0.02, FR + 0.33, FR + 0.36, zb + (zt - zb) * i / 3 - 0.01, zb + (zt - zb) * i / 3 + 0.01, 'wood', ch=0.0, ink=False)
        n = 6
        for i in range(n):
            x = -w / 2 + w * (i + 0.5) / n
            k.tube([(x, FR + 0.08, zb + 0.004), (x, FR + 0.08, zt - 0.004)], 0.011, 'iron', seg=5, ink=False)
        for z in (zb + 0.18, zt - 0.2):
            k.rb(-w / 2 + 0.005, w / 2 - 0.005, FR + 0.065, FR + 0.095, z - 0.012, z + 0.012, 'iron', ch=0.0, ink=False)
        for i in (2,):   # scrolls between the bars at the top
            x = -w / 2 + w * (i + 1) / n
            X.ring(k, x, FR + 0.075, zt - 0.1, 0.035, 0.006, 'iron', seg=8, tseg=3, rot=(90, 0, 0))
    return [half], deco


def _win(T, z0, rnd):
    w, zb, zt = 0.5, z0 + 0.95, z0 + 2.15
    half = M.half_rect(w, zb, zt)
    mode = rnd.choice(('open', 'half', 'closed'))

    def deco(k):
        k.rb(-w / 2 - 0.06, w / 2 + 0.06, FR - 0.07, FR + 0.12, zb - 0.06, zb + 0.004, T['trim'], ch=0.0, ink=False)
        k.rb(-w / 2 - 0.05, w / 2 + 0.05, FR - 0.025, FR + EMB, zt + 0.004, zt + 0.1, T['trim'], ch=0.0, ink=False)
        k.rb(-w / 2 + 0.006, w / 2 - 0.006, FR + 0.2, FR + 0.215, zb + 0.006, zt - 0.006, 'glassD', ch=0.0, ink=False)
        M.frame4(k, -w / 2 + 0.04, w / 2 - 0.04, zb + 0.04, zt - 0.04, FR + 0.2, 0.04, 0.03, 'woodL')
        k.rb(-0.012, 0.012, FR + 0.17, FR + 0.2, zb + 0.04, zt - 0.04, 'woodL', ch=0.0, ink=False)
        lw = w / 2 - 0.01
        if mode == 'open':
            M.shutter(k, -w / 2 - lw - 0.005, -w / 2 - 0.005, zb + 0.01, zt - 0.01, FR - 0.004, T['shut'], hinge='r', open_=0)
            M.shutter(k, w / 2 + 0.005, w / 2 + lw + 0.005, zb + 0.01, zt - 0.01, FR - 0.004, T['shut'], hinge='l', open_=0)
        elif mode == 'half':
            M.shutter(k, -w / 2 - lw - 0.005, -w / 2 - 0.005, zb + 0.01, zt - 0.01, FR - 0.004, T['shut'], hinge='r', open_=0)
            M.shutter(k, 0.005, w / 2 - 0.005, zb + 0.01, zt - 0.01, FR + 0.09, T['shut'], hinge='l', open_=0)
        else:
            M.shutter(k, -w / 2 + 0.005, -0.005, zb + 0.01, zt - 0.01, FR + 0.09, T['shut'], hinge='r', open_=0)
            M.shutter(k, 0.005, w / 2 - 0.005, zb + 0.01, zt - 0.01, FR + 0.09, T['shut'], hinge='l', open_=0)
        if rnd.random() < 0.22:   # a pot of geraniums or basil on the sill
            px = rnd.uniform(-0.12, 0.12)
            M.jar(k, px, FR - 0.035, zb + 0.004, 0.07, 0.12, 'pot', kind=2, seg=6)
            N.leafy(k, rnd, (px, FR - 0.035, zb + 0.2), 0.1, ('palm', 'palmD', 'palmD'), lobes=2, n=6, ink=False)
    return [half], deco


def _twin(T, z0, rnd):
    """twin arched window (ajimez): two small horseshoe arches on a central marble colonette"""
    w, zb, zs = 0.62, z0 + 0.95, z0 + 1.75
    r = w / 4
    half = [(w / 2, zb), (w / 2, zs)]
    for i in range(1, 7):
        a = math.pi * i / 6
        half.append((w / 4 + math.cos(a) * r, zs + math.sin(a) * r * 1.15))
    half[-1] = (0.0, zs)

    def deco(k):
        k.rb(-w / 2 - 0.07, w / 2 + 0.07, FR - 0.07, FR + 0.12, zb - 0.06, zb + 0.004, T['trim'], ch=0.0, ink=False)
        k.rb(-w / 2, w / 2, FR + 0.26, FR + 0.275, zb, zs + r * 1.2, 'glassD', ch=0.0, ink=False)
        k.lathe([(0.0, 0.0), (0.035, 0.0), (0.03, 0.04), (0.022, 0.06), (0.022, zs - zb - 0.1), (0.04, zs - zb - 0.04), (0.04, zs - zb + 0.003), (0.0, zs - zb + 0.003)],
                'marble', seg=8, x=0.0, y=FR + 0.12, z=zb, ink=False)
        for s in (-1, 1):
            xc = s * w / 4
            for i in range(3):
                x = xc + (i - 1) * 0.06
                k.tube([(x, FR + 0.16, zb + 0.004), (x, FR + 0.16, zs + 0.06 - abs(i - 2) * 0.02)], 0.008, 'iron', seg=4, ink=False)
        # the tiled panel and a carved cedar hood over the pair
        top = zs + r * 1.25
        k.rb(-w / 2 - 0.12, w / 2 + 0.12, FR - 0.06, FR + EMB, top + 0.06, top + 0.12, 'wood', ch=0.0, ink=True)
        for i in range(7):
            x = -w / 2 - 0.08 + (w + 0.16) * i / 6
            k.rb(x - 0.018, x + 0.018, FR - 0.05, FR + EMB, top + 0.0, top + 0.06, 'woodD', ch=0.0, ink=False)
    return [half], deco


def _mash(T, z0, rnd):
    """a cedar lattice oriel (mashrabiya) standing out on corbels over a tall opening"""
    w, zb, zt = 0.66, z0 + 0.7, z0 + 2.1
    half = M.half_rect(w, zb, zt)
    bx = 0.4
    yo = FR - 0.32

    def deco(k):
        k.rb(-w / 2, w / 2, FR + 0.3, FR + 0.31, zb, zt, 'woodD', ch=0.0, ink=False)
        z_b, z_t = z0 + 0.55, z0 + 2.3
        # the floor of the box on three stepped corbels
        k.rb(-bx, bx, yo, FR + EMB, z_b, z_b + 0.08, 'wood', ch=0.015)
        for x in (-bx + 0.06, 0.0, bx - 0.06):
            k.prism([(yo + 0.04, z_b + 0.01), (FR + EMB, z_b + 0.01), (FR + EMB, z_b - 0.32), (FR - 0.06, z_b - 0.32), (FR - 0.06, z_b - 0.2),
                     (yo + 0.12, z_b - 0.12), (yo + 0.04, z_b - 0.06)], x - 0.025, x + 0.025, 'woodD')
        # the posts and rails of the box, lattice panels on its front and sides
        for (x, y) in ((-bx, yo), (bx, yo)):
            k.rb(x - 0.03 + (0.03 if x < 0 else -0.03), x + 0.03 + (0.03 if x < 0 else -0.03), y, y + 0.06, z_b + 0.08, z_t, 'wood', ch=0.0)
        k.rb(-bx + 0.06, bx - 0.06, yo, yo + 0.05, z_b + 0.08, z_b + 0.3, 'wood', ch=0.0)
        k.rb(-bx + 0.06, bx - 0.06, yo, yo + 0.05, z_t - 0.12, z_t, 'wood', ch=0.0)
        M.lattice(k, -bx + 0.06, bx - 0.06, z_b + 0.3, z_t - 0.12, yo + 0.025, 'woodL', step=0.12, r=0.011)
        for s in (-1, 1):
            k.rb(s * bx - 0.025, s * bx + 0.025, yo + 0.06, FR, z_b + 0.08, z_b + 0.3, 'wood', ch=0.0, ink=False)
            k.rb(s * bx - 0.025, s * bx + 0.025, yo + 0.06, FR, z_t - 0.12, z_t, 'wood', ch=0.0, ink=False)
            k.push(s * bx, 0, 90)
            M.lattice(k, yo + 0.07, FR - 0.01, z_b + 0.3, z_t - 0.12, 0.0, 'woodL', step=0.16, r=0.011)
            k.pop()
        # a little roof of glazed tiles over it
        k.prism([(yo - 0.06, z_t), (FR + EMB, z_t + 0.2), (FR + EMB, z_t + 0.24), (yo - 0.06, z_t + 0.04)], -bx - 0.06, bx + 0.06, T['shut'] if T['shut'].startswith('glaze') else 'glazeG')
        for i in range(4):
            x = -bx - 0.03 + (2 * bx + 0.06) * (i + 0.5) / 4
            k.tube([(x, yo - 0.05, z_t + 0.05), (x, FR - 0.01, z_t + 0.24)], 0.012, 'glazeG', seg=4, ink=False)
    return [half], deco


def _slit(T, z0, rnd):
    w, zb, zt = 0.16, z0 + 1.1, z0 + 2.0
    half = M.half_round(w, zb, zt - w / 2, n=4)

    def deco(k):
        M.opening_fill(k, 0.0, half, FR + 0.5, 'glassD', t=0.01)
        k.rb(-0.16, 0.16, FR - 0.05, FR + 0.1, zb - 0.05, zb + 0.004, T['trim'], ch=0.01, ink=False)
    return [half], deco


def _niche(T, z0, rnd):
    """a blind horseshoe niche: a zellige panel, a brass tap over a stone basin (or a framed tile picture)"""
    w, zb, zs = 0.62, z0 + 0.32, z0 + 1.55
    half = M.half_horseshoe(w, zb, zs, flare=0.14)
    tap = rnd.random() < 0.6

    def deco(k):
        yb = FR + 0.14
        M.opening_fill(k, 0.0, half, yb, 'tileW', t=0.02)
        # the zellige: a star of eight points over a field of small squares, in the house's tile colour
        col = T['frame'] if T['frame'].startswith('tile') else 'tileT'
        sq = []
        for i in range(-3, 4):
            for j in range(0, 9):
                x, z = i * 0.075, zb + 0.08 + j * 0.11
                if abs(x) > w / 2 - 0.06 or z > zs - 0.02 or (i + j) % 2:
                    continue
                sq.append([(x - 0.03, yb - 0.003, z - 0.03), (x + 0.03, yb - 0.003, z - 0.03), (x + 0.03, yb - 0.003, z + 0.03), (x - 0.03, yb - 0.003, z + 0.03)])
        k.polys(sq, col, (0, -1, 0))
        st = []
        for i in range(16):
            a = math.pi * i / 8
            rr = 0.14 if i % 2 == 0 else 0.07
            st.append((math.cos(a) * rr, yb - 0.006, zs + 0.12 + math.sin(a) * rr))
        k.polys([st], 'tileY', (0, -1, 0))
        M.opening_frame(k, 0.0, half, FR, T['trim'], w=0.05, d=0.02)
        if tap:
            k.rb(-0.24, 0.24, FR - 0.18, yb, zb - 0.02, zb + 0.06, 'marble', ch=0.0, ink=False)
            k.rb(-0.2, 0.2, FR - 0.14, yb, zb + 0.06, zb + 0.18, 'marble', ch=0.0, ink=False)
            k.rb(-0.17, 0.17, FR - 0.11, yb - 0.02, zb + 0.17, zb + 0.184, 'water', ch=0.0, ink=False)
            k.tube([(0.0, yb, zb + 0.62), (0.0, yb - 0.12, zb + 0.62), (0.0, yb - 0.14, zb + 0.54)], 0.016, 'brass', seg=6, ink=False)
            k.cylr(0.0, yb - 0.06, zb + 0.6, 0.012, 0.06, 'brass', seg=6, ink=False)
            k.lathe([(0.0, 0.0), (0.03, 0.0), (0.03, 0.01), (0.0, 0.012)], 'brass', seg=8, x=0.0, y=yb - 0.06, z=zb + 0.66, ink=False)
    return [half], deco


def _shop(T, z0, rnd, side):
    """half of an arched shop front 1.7 m wide centred on the seam (side 'L': this slice is its left half): the
    interior with shelves of goods, a folded cedar leaf, the sign board, a lantern"""
    cx = 0.5 if side == 'L' else -0.5
    w, zs = 1.64, z0 + 2.1
    half = M.half_round(w, z0, zs, n=10)
    goods = rnd.choice(('pots', 'cloth', 'brass', 'spice'))

    def deco(k):
        s = -1 if side == 'L' else 1       # toward the shop's own jamb from the seam
        xj = cx + s * w / 2                # the jamb of this half
        xa, xb = sorted((xj, cx))
        # the floor step, a shelf unit on the back wall, goods on it
        k.rb(xa + 0.002, xb - 0.002, FR - 0.04, 0.5, 0.0, 0.16, T['trim'], ch=0.012, ink=False)
        yb = 0.42
        for zz in (0.85, 1.6):
            k.rb(xa + 0.08, xb - 0.045, yb - 0.28, yb - 0.005, z0 + zz - 0.03, z0 + zz, 'woodL', ch=0.0, ink=False)
            items = int((xb - xa - 0.16) / 0.3)
            for i in range(items):
                x = xa + 0.2 + i * 0.3
                if goods == 'pots':
                    M.jar(k, x, yb - 0.14, z0 + zz, 0.07, 0.18 + 0.05 * (i % 2), ('pot', 'glazeG', 'glazeB')[i % 3], kind=i % 3, seg=6)
                elif goods == 'cloth':
                    k.rb(x - 0.09, x + 0.09, yb - 0.24, yb - 0.02, z0 + zz, z0 + zz + 0.12 + 0.05 * (i % 2), ('fabR', 'fabI', 'fabS', 'fabG', 'fabC')[(i + int(zz * 3)) % 5],
                         ch=0.0, ink=False)
                elif goods == 'brass':
                    k.lathe([(0.0, 0.0), (0.06, 0.0), (0.08, 0.09), (0.045, 0.16), (0.02, 0.23), (0.0, 0.24)], ('brass', 'copper')[i % 2], seg=6, x=x, y=yb - 0.14,
                            z=z0 + zz, ink=False)
                else:
                    M.basket(k, x, yb - 0.14, z0 + zz, 0.08, 0.08, 'reed', fill=('spiceR', 'spiceY', 'spiceO', 'spiceG')[(i + int(zz * 2)) % 4], fill_h=0.03,
                             cone=0.11, seg=6)
        for x in (xa + 0.06, xb - 0.02):
            k.rb(x - 0.02, x + 0.02, yb - 0.3, yb, z0 + 0.2, z0 + 1.95, 'wood', ch=0.006, ink=False)
        # the folded leaf against the jamb's reveal
        k.rb(xj - s * 0.05 if s > 0 else xj + 0.0, xj + 0.0 if s > 0 else xj - s * 0.05, FR + 0.05, FR + 0.6, z0 + 0.18, zs - 0.05, T['door'], ch=0.01, ink=False)
        # the sign board over the seam (drawn by the left half)
        if side == 'L':
            zsg = zs + w / 2 + 0.12
            N.sign_board(k, cx - 0.7, cx + 0.7, zsg, zsg + 0.36, FR, 'fabC', 'woodD', rnd.choice(('ATTARINE', 'SOUK NAHHASIN', 'DAR ZELLIGE', 'KHAYYATIN')),
                         'woodD', font='display', screws=None, d=0.03)
        # hanging lantern under the arch (unlit glass in a pierced brass cage)
        if side == 'R':
            M.pierced_lantern(k, cx, FR + 0.4, zs - 0.12, 0.09, 0.3, 'brass', 'glassR', kind=rnd.randint(0, 2), hang=zs + w / 2 - 0.02)
    return [half], deco, cx


def _blank(T, z0, rnd, floor):
    """a plain stretch of wall with what the residents fixed to it"""
    kind = rnd.choice(('meter', 'ac', 'lamp', 'rug', 'dish')) if floor > 0 else rnd.choice(('meter', 'lamp', 'tiles'))

    def deco(k):
        if kind == 'meter':
            k.rb(-0.16, 0.16, FR - 0.12, FR + EMB, z0 + 1.4, z0 + 1.82, 'steel', ch=0.01, ink=False)
            k.rb(-0.12, 0.12, FR - 0.125, FR - 0.115, z0 + 1.55, z0 + 1.75, 'glass', ch=0.0, ink=False)
            k.tube([(0.1, FR - 0.04, z0 + 1.82), (0.1, FR - 0.04, z0 + 3.0)], 0.018, 'steel', seg=6, ink=False)
            k.tube([(-0.1, FR - 0.04, z0 + 1.4), (-0.1, FR - 0.04, z0 + 0.2), (-0.1, FR + 0.1, z0 + 0.2)], 0.014, 'iron', seg=5, ink=False)
        elif kind == 'ac':
            k.rb(-0.36, 0.36, FR - 0.36, FR - 0.02, z0 + 1.3, z0 + 1.82, 'plasterW', ch=0.025, ink=False)
            for i in range(9):
                x = -0.3 + i * 0.075
                k.rb(x - 0.01, x + 0.01, FR - 0.365, FR - 0.355, z0 + 1.38, z0 + 1.74, 'steel', ch=0.0, ink=False)
            X.ring(k, 0.14, FR - 0.37, z0 + 1.56, 0.18, 0.012, 'steel', seg=14, tseg=3, rot=(90, 0, 0))
            for s in (-1, 1):
                k.tube([(s * 0.3, FR, z0 + 1.55), (s * 0.3, FR - 0.3, z0 + 1.3)], 0.012, 'iron', seg=4, ink=False)
            k.tube([(-0.36, FR - 0.2, z0 + 1.34), (-0.45, FR - 0.05, z0 + 1.2), (-0.45, FR - 0.05, z0 + 0.1)], 0.008, 'iron', seg=4, ink=False)
        elif kind == 'lamp':
            k.rb(-0.08, 0.08, FR - 0.03, FR + EMB, z0 + 2.4, z0 + 2.62, 'iron', ch=0.008, ink=False)
            k.tube([(0.0, FR - 0.03, z0 + 2.52), (0.0, FR - 0.3, z0 + 2.56), (0.0, FR - 0.38, z0 + 2.5)], 0.014, 'iron', seg=6, ink=False)
            M.pierced_lantern(k, 0.0, FR - 0.38, z0 + 2.5 - 0.28 * 1.06, 0.08, 0.28, 'brass', rnd.choice(('glassR', 'glass')), kind=rnd.randint(0, 2))
        elif kind == 'rug':
            k.tube([(-0.45, FR - 0.08, z0 + 2.4), (0.45, FR - 0.08, z0 + 2.4)], 0.015, 'wood', seg=6, ink=False)
            for s in (-0.38, 0.38):
                k.tube([(s, FR, z0 + 2.4), (s, FR - 0.08, z0 + 2.4)], 0.01, 'iron', seg=4, ink=False)
            _rug(k, -0.42, 0.42, z0 + 0.9, z0 + 2.38, FR - 0.1, rnd)
        elif kind == 'dish':
            k.tube([(0.0, FR, z0 + 1.6), (0.0, FR - 0.25, z0 + 1.6)], 0.02, 'steel', seg=6, ink=False)
            k.lathe([(0.0, 0.0), (0.12, 0.012), (0.24, 0.05), (0.3, 0.09), (0.28, 0.09), (0.0, 0.03)], 'plasterW', seg=12, x=0.0, y=FR - 0.3, z=z0 + 1.6,
                    rot=(70, 0, 20), ink=False)
            k.tube([(0.0, FR - 0.3, z0 + 1.6), (0.05, FR - 0.55, z0 + 1.75)], 0.008, 'steel', seg=4, ink=False)
        else:
            for i in range(3):
                for j in range(3):
                    k.rb(-0.2 + i * 0.14 - 0.06, -0.2 + i * 0.14 + 0.06, FR - 0.01, FR + EMB, z0 + 1.3 + j * 0.14 - 0.06, z0 + 1.3 + j * 0.14 + 0.06,
                         ('tileB', 'tileW', 'tileT')[(i + j) % 3], ch=0.002, ink=False)
    return [], deco


def _pier(T, z0, rnd, floor):
    """the buttress pier between houses: a drainpipe, an electricity pole's bracket, wires (ground floor only)"""
    def deco(k):
        if floor == 0:
            k.tube([(0.22, FR - 0.08, 0.05), (0.22, FR - 0.08, 6.2)], 0.035, 'steel', seg=8, ink=False)
            for z in (0.8, 2.6, 4.4):
                k.rb(0.17, 0.27, FR - 0.13, FR + EMB, z - 0.02, z + 0.02, 'iron', ch=0.0, ink=False)
            k.lathe([(0.04, 0.0), (0.07, -0.05), (0.08, -0.1)], 'steel', seg=8, x=0.22, y=FR - 0.08, z=0.12, ink=False, caps=False)
            k.rb(-0.32, -0.08, FR - 0.08, FR + EMB, 1.6, 1.86, 'tileW', ch=0.004, ink=False)
            k.text(rnd.choice(('DERB', 'ZANKAT')), 0.06, -0.2, FR - 0.084, 1.76, 'tileB', face='y-', font='cond', maxw=0.2)
            k.text(str(rnd.randint(2, 19)), 0.06, -0.2, FR - 0.084, 1.65, 'tileB', face='y-', font='display', maxw=0.2)
    return [], deco


# ================================================================ a house slice
def _rug(k, x0, x1, z0, z1, y, rnd):
    """a hanging rug drawn in layers: the field, a border, a row of lozenges, fringes"""
    base = rnd.choice(('rugR', 'rugB', 'fabR'))
    bor = 'fabC' if base != 'fabC' else 'rugR'
    k.rb(x0, x1, y - 0.012, y, z0, z1, base, ch=0.004, ink=True)
    yy = y - 0.015
    k.polys([[(x0 + 0.04, yy, z0 + 0.04), (x1 - 0.04, yy, z0 + 0.04), (x1 - 0.04, yy, z0 + 0.08), (x0 + 0.04, yy, z0 + 0.08)],
             [(x0 + 0.04, yy, z1 - 0.08), (x1 - 0.04, yy, z1 - 0.08), (x1 - 0.04, yy, z1 - 0.04), (x0 + 0.04, yy, z1 - 0.04)],
             [(x0 + 0.04, yy, z0 + 0.08), (x0 + 0.08, yy, z0 + 0.08), (x0 + 0.08, yy, z1 - 0.08), (x0 + 0.04, yy, z1 - 0.08)],
             [(x1 - 0.08, yy, z0 + 0.08), (x1 - 0.04, yy, z0 + 0.08), (x1 - 0.04, yy, z1 - 0.08), (x1 - 0.08, yy, z1 - 0.08)]], bor, (0, -1, 0))
    n = max(2, int((z1 - z0 - 0.2) / 0.28))
    xm = (x0 + x1) / 2
    lz = []
    lz2 = []
    for i in range(n):
        zc = z0 + 0.14 + (z1 - z0 - 0.28) * (i + 0.5) / n
        hw, hh = (x1 - x0) * 0.32, (z1 - z0 - 0.28) / n * 0.46
        lz.append([(xm, yy - 0.003, zc - hh), (xm + hw, yy - 0.003, zc), (xm, yy - 0.003, zc + hh), (xm - hw, yy - 0.003, zc)])
        lz2.append([(xm, yy - 0.006, zc - hh * 0.45), (xm + hw * 0.45, yy - 0.006, zc), (xm, yy - 0.006, zc + hh * 0.45), (xm - hw * 0.45, yy - 0.006, zc)])
    k.polys(lz, bor, (0, -1, 0))
    k.polys(lz2, 'fabS', (0, -1, 0))
    fr = []
    for i in range(int((x1 - x0) / 0.04)):
        x = x0 + 0.02 + i * 0.04
        fr.append([(x - 0.006, y - 0.006, z0 - 0.06), (x + 0.006, y - 0.006, z0 - 0.06), (x + 0.006, y - 0.006, z0 + 0.004), (x - 0.006, y - 0.006, z0 + 0.004)])
    k.polys(fr, 'fabC', (0, -1, 0))


ELEMENTS = {'door': lambda T, z, r, f: _door(T, z, r), 'gdoor': lambda T, z, r, f: _door(T, z, r, big=True), 'grille': lambda T, z, r, f: _grille(T, z, r),
            'win': lambda T, z, r, f: _win(T, z, r), 'twin': lambda T, z, r, f: _twin(T, z, r), 'mash': lambda T, z, r, f: _mash(T, z, r),
            'slit': lambda T, z, r, f: _slit(T, z, r), 'niche': lambda T, z, r, f: _niche(T, z, r), 'blank': lambda T, z, r, f: _blank(T, z, r, f),
            'pier': lambda T, z, r, f: _pier(T, z, r, f)}


def house(k, t, i, ao, seed):
    T = HOUSES[t]
    n, H = T['n'], T['H']
    rnd = random.Random(seed)
    k.begin()
    first, last = i == 0, i == n - 1
    pa = -0.5 + (INS if first else 0.0)
    pb = 0.5 - (INS if last else 0.0)
    caps = (first, last)
    floors = T['floors']
    halves, decos = [], []
    shop_cx, shop_side = None, None
    g = T['g'][i]
    if g in ('shopL', 'shopR'):
        hh, dd, shop_cx = _shop(T, 0.0, rnd, g[-1])
        shop_side = 'l' if g == 'shopL' else 'r'
        shop_half = hh[0]
        decos.append(dd)
    else:
        hh, dd = ELEMENTS[g](T, 0.0, rnd, 0)
        halves += hh
        decos.append(dd)
    for j, row in enumerate(T['u']):
        hh, dd = ELEMENTS[row[i]](T, floors[j + 1], rnd, j + 1)
        halves += hh
        decos.append(dd)
    # the wall: the dado band and the wall above it, every opening cut through both
    for (za, zb, c) in ((0.0, DADO, T['dado']), (DADO, H, T['wall'])):
        if shop_cx is not None:
            sq = M.clip_half(shop_half, za, zb)
            # the slice holds only its half of the shop: the wall from its outer edge to the shop's jamb, the seam side open
            # (the left slab of an opening centred on x = cx spans x0 .. cx: for the right half, x0 mirrors x1 about cx)
            M.wall_cut(k, -0.5 if shop_side == 'l' else 2 * shop_cx - 0.5, 0.5, za, zb, FR, FR + THICK, c, cx=shop_cx, openings=[sq] if sq else [],
                       only=shop_side)
        else:
            ops = [q for q in (M.clip_half(h, za, zb) for h in halves) if q]
            M.wall_cut(k, -0.5, 0.5, za, zb, FR, FR + THICK, c, cx=0.0, openings=ops)
    # the house behind the facade: its body, the flat roof a parapet's height under the wall top
    roof_z = H - 0.85
    k.rb(-0.5, 0.5, FR + THICK, DEEP, 0.0, roof_z, lambda f: T['roof'] if f.normal.z > 0.5 else T['wall'], ch=0.0, ink=False)
    k.rb(-0.5, 0.5, DEEP - 0.25, DEEP, roof_z, H - 0.25, T['wall'], ch=0.0, ink=False)       # the back parapet
    # the plinth (broken at a door), string courses, the coping, merlons
    if shop_cx is not None:
        segs = [(pa, shop_cx - 0.82)] if shop_side == 'l' else [(shop_cx + 0.82, pb)]
    elif g in ('door', 'gdoor'):
        segs = []
    else:
        segs = [(pa, pb)]
    for (a, b) in segs:
        if b - a > 0.02:
            M.bandx(k, [(0.0, 0.035), (0.3, 0.035), (0.33, 0.012)], a, b, T['trim'] if not T['trim'].startswith('plaster') else 'stoneSD', yf=FR,
                    caps=(a > pa + 1e-6 or first, b < pb - 1e-6 or last))
    for zf in floors[1:]:
        M.bandx(k, [(zf - 0.12, 0.0), (zf - 0.1, 0.025), (zf - 0.03, 0.025), (zf - 0.01, 0.0)], pa, pb, T['trim'], yf=FR, caps=caps, ink=False)
    M.bandx(k, [(H - 0.16, 0.0), (H - 0.14, 0.045), (H - 0.02, 0.045)], pa, pb, T['trim'], yf=FR, caps=caps)
    if T['par'] == 'step':
        M.merlons(k, pa + 0.02, pb - 0.02, H - 0.02, FR + 0.02, FR + 0.36, T['wall'], w=0.3, gap=0.2, h=0.44, kind='step', ink=False)
    elif T['par'] == 'round':
        M.merlons(k, pa + 0.02, pb - 0.02, H - 0.02, FR + 0.02, FR + 0.3, T['wall'], w=0.22, gap=0.22, h=0.3, kind='round', ink=False)
    else:
        k.rb(pa + 0.01, pb - 0.01, FR + 0.03, FR + 0.4, H - 0.02, H + 0.08, T['trim'], ch=0.015, ink=False)
    if i in T.get('spout', ()):
        a = rnd.choice((-0.22, 0.2))
        N.side_poly(k, [(a - 0.06, roof_z + 0.02), (a + 0.06, roof_z + 0.02), (a + 0.05, roof_z + 0.12), (a - 0.05, roof_z + 0.12)], FR - 0.42, FR + 0.1, 'woodD', ink=False)
        k.rb(a - 0.035, a + 0.035, FR - 0.4, FR + 0.08, roof_z + 0.08, roof_z + 0.13, 'wood', ch=0.0, ink=False)
        # a dark streak of old run-off under the spout
        k.polys([[(a - 0.05, FR - 0.004, roof_z - 1.3), (a + 0.06, FR - 0.004, roof_z - 1.6), (a + 0.08, FR - 0.004, roof_z - 0.02), (a - 0.07, FR - 0.004, roof_z - 0.02)]],
                T['dado'] if not T['dado'].startswith('tile') else T['trim'], (0, -1, 0))
    if T.get('vigas'):
        for x in (-0.25, 0.25):
            beam_end(k, x, roof_z - 0.35, 0.05, 0.24)
    # wires slung along the house at the first floor level (shops and doors under them)
    if T['n'] > 1 and rnd.random() < 0.7:
        zz = floors[1] - 0.35
        k.tube([(-0.498, FR - 0.06, zz), (0.498, FR - 0.06, zz)], 0.008, 'iron', seg=4, ink=False)
        k.rb(-0.02, 0.02, FR - 0.08, FR + EMB, zz - 0.03, zz + 0.02, 'iron', ch=0.0, ink=False)
    for d in decos:
        d(k)
    # the roof behind the parapet: what stands on it
    _roof_things(k, rnd, roof_z, T, i)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, H)
    k.finish('%s%d' % (_pfx(t), i), ao=ao)


def _roof_things(k, rnd, z, T, i):
    r = rnd.random()
    y0 = FR + THICK + 0.3
    if r < 0.14:      # a galvanised water tank on its stand
        k.rb(-0.42, 0.42, y0 + 0.8, y0 + 1.6, z, z + 0.3, 'steel', ch=0.02, ink=False)
        k.lathe([(0.0, 0.0), (0.34, 0.0), (0.36, 0.05), (0.36, 0.75), (0.32, 0.8), (0.0, 0.82)], 'steel', seg=10, x=0.0, y=y0 + 1.2, z=z + 0.3, ink=False)
        k.cylr(0.0, y0 + 1.2, z + 1.12, 0.08, 0.06, 'steel', seg=8, ink=False)
    elif r < 0.27:    # laundry on a line between two poles
        for x in (-0.4, 0.4):
            k.tube([(x, y0 + 1.0, z), (x, y0 + 1.0, z + 1.7)], 0.02, 'steel', seg=5, ink=False)
        k.rope((-0.4, y0 + 1.0, z + 1.65), (0.4, y0 + 1.0, z + 1.65), 0.06, 0.006, 'steel', n=6, seg=4)
        for j, x in enumerate((-0.26, 0.0, 0.24)):
            c = rnd.choice(('fabR', 'fabI', 'fabC', 'fabS', 'fabG', 'fabP'))
            k.rb(x - 0.1, x + 0.1, y0 + 0.99, y0 + 1.01, z + 1.05 + 0.08 * (j % 2), z + 1.62 - 0.02 * j, c, ch=0.0, ink=False)
    elif r < 0.36:    # a satellite dish
        k.tube([(0.0, y0 + 0.6, z), (0.0, y0 + 0.6, z + 0.9)], 0.025, 'steel', seg=6, ink=False)
        k.lathe([(0.0, 0.0), (0.14, 0.015), (0.28, 0.06), (0.36, 0.11), (0.34, 0.11), (0.0, 0.035)], 'plasterW', seg=12, x=0.0, y=y0 + 0.62, z=z + 0.9,
                rot=(65, 0, 15), ink=False)
    elif r < 0.52:    # a roof box over the stair, its door
        k.rb(-0.5, 0.5, y0 + 1.6, y0 + 3.6, z, z + 2.3, lambda f: T['roof'] if f.normal.z > 0.5 else T['wall'], ch=0.0, ink=False)
        k.rb(-0.32, 0.32, y0 + 1.58, y0 + 1.61, z + 0.004, z + 1.9, 'wood', ch=0.0, ink=False)
    elif r < 0.58:    # potted plants and a reed shade
        for x in (-0.25, 0.2):
            M.jar(k, x, y0 + 0.5, z, 0.12, 0.25, 'pot', kind=2, seg=8)
            N.leafy(k, rnd, (x, y0 + 0.5, z + 0.4), 0.2, ('palm', 'palmD', 'palmY'), lobes=3, n=7, ink=False)
    del i


def houses(k, ao):
    for t, T in HOUSES.items():
        for i in range(T['n']):
            house(k, t, i, ao, (ord(t) * 31 + i * 7) % 997 + 11)


# ================================================================ the corners
def beam_end(k, x, z, r, out):
    """a palm-trunk beam end standing out of a -Y facing wall: the round end (six-sided) and its paler cut face"""
    k.cylr(x, FR + 0.1, z, r, out + 0.1, 'wood', seg=6, rot=(90, 0, 0), ink=False)
    k.polys([[(x + math.cos(math.pi * q / 3) * r * 0.75, FR - out - 0.003, z + math.sin(math.pi * q / 3) * r * 0.75) for q in range(6)]], 'woodL', (0, -1, 0))


def corner_house(k, ao):
    """Corner_House (turn 0: the square lies to the +X / -Y side): the corner block filling the quarter behind both
    rows, a storey taller than its neighbours, windows and a lattice oriel on its two faces over the rooftops"""
    k.begin()
    rnd = random.Random(41)
    H = 12.2
    k.rb(-DEEP, 0.5, -0.5, DEEP, 0.0, H - 0.9, lambda f: 'stoneSD' if f.normal.z > 0.5 else 'plasterO', ch=0.0, ink=False)
    # the two faces seen over the neighbours: windows high up (proud panes in deep frames), the parapet and merlons
    # face S (y = -0.5) spans x -DEEP .. 0.5; face E (x = 0.5) spans y -0.5 .. DEEP: the turned frame's u runs along it
    for (rot, u0, u1) in ((0, -DEEP, 0.5), (90, -0.5, DEEP)):
        k.push(0, 0, rot)
        span = u1 - u0
        for t in (0.3, 0.68):
            xc = u0 + span * t
            zc = 8.2
            k.rb(xc - 0.3, xc + 0.3, FR - 0.015, FR - 0.005, zc, zc + 1.1, 'glassD', ch=0.0, ink=False)
            M.frame4(k, xc - 0.3, xc + 0.3, zc, zc + 1.1, FR, 0.05, 0.04, 'woodL', ink=True)
            k.rb(xc - 0.4, xc + 0.4, FR - 0.08, FR - 0.005, zc - 0.11, zc - 0.05, 'stoneS', ch=0.01)
            M.shutter(k, xc - 0.62, xc - 0.33, zc + 0.02, zc + 1.08, FR - 0.004, 'glazeG', hinge='r')
        M.bandx(k, [(H - 1.06, 0.0), (H - 1.04, 0.05), (H - 0.92, 0.05)], u0 + 0.1, u1 - 0.1, 'stoneS', yf=FR, caps=(True, True), back=0.01)
        M.merlons(k, u0 + (0.5 if rot else 0.15), u1 - (0.15 if rot else 0.5), H - 0.92, FR + 0.006, FR + 0.3, 'plasterO', w=0.3, gap=0.2, h=0.44, kind='step', ink=False)
        k.pop()
    # a water tank and a dish on its roof
    k.lathe([(0.0, 0.0), (0.4, 0.0), (0.42, 0.06), (0.42, 0.9), (0.36, 0.95), (0.0, 0.97)], 'steel', seg=12, x=-2.5, y=2.5, z=H - 0.9, rib=(12, 0.03))
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, H - 0.9)
    del rnd
    k.finish('Corner_House', ao=ao)


def corner_tower(k, ao):
    """Corner_Tower (turn 0: the square to the +X / -Y side): the town wall's corner bastion, a square mud-brick tower
    on a battered base, loopholes and a gallery of stepped merlons, rising over the houses and the walkway"""
    k.begin()
    rnd = random.Random(43)
    H = 9.0
    x0, x1, y0, y1 = -5.5, 0.5, -0.5, 5.5
    # the battered base outward and below the walkway, the body
    N.loft_rings(k, [(-9.5, [(x0 - 0.6, y0 - 0.0), (x1, y0 - 0.0), (x1, y1 + 0.6), (x0 - 0.6, y1 + 0.6)]),
                     (-0.5, [(x0 - 0.2, y0), (x1, y0), (x1, y1 + 0.2), (x0 - 0.2, y1 + 0.2)]),
                     (H, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])], lambda z: 'adobe' if z < 100 else 'adobeD', ink=False, cap_top=True)
    for (face, u0) in ((0, -5.5), (90, -0.5)):
        k.push(0, 0, face)
        x0, x1 = u0, u0 + 6.0
        # loopholes and a slot window, patches of fallen plaster showing the brick
        for xc, zc in ((u0 + 1.7, 3.0), (u0 + 4.1, 3.0), (u0 + 2.9, 6.2)):
            k.rb(xc - 0.07, xc + 0.07, FR - 0.015, FR - 0.005, zc, zc + 0.7, 'woodD', ch=0.0, ink=False)
            k.rb(xc - 0.16, xc + 0.16, FR - 0.04, FR - 0.005, zc - 0.06, zc, 'adobeD', ch=0.008, ink=False)
        for j in range(3):
            xc, zc = rnd.uniform(u0 + 0.7, u0 + 4.7), rnd.uniform(1.5, 7.5)
            pts = M.full_outline(xc, [(0.3 + rnd.uniform(0, 0.2), zc), (0.25, zc + 0.35), (0.0, zc + 0.5)])
            N.slab_poly(k, pts, FR, 'adobeD', t=0.006, embed=0.005)
            for b in range(3):
                k.rb(xc - 0.18 + b * 0.13, xc - 0.07 + b * 0.13, FR - 0.02, FR - 0.01, zc + 0.1, zc + 0.16, 'potD', ch=0.0, ink=False)
        # the zone-side corner (x1 on face 0, x0 on face 90): the other face's band and merlons stand there
        a = x0 + 0.1 + (0.12 if face == 90 else 0.0)
        b = x1 - 0.1 - (0.12 if face == 0 else 0.0)
        M.bandx(k, [(H - 0.25, 0.0), (H - 0.2, 0.08), (H - 0.06, 0.08), (H - 0.004, 0.03)], a, b, 'adobeD', yf=FR, caps=(True, True), back=0.01)
        M.merlons(k, a + 0.05 + (0.42 if face == 90 else 0.0), b - 0.05 - (0.42 if face == 0 else 0.0), H, FR + 0.01, FR + 0.42, 'adobe', w=0.34, gap=0.22,
                  h=0.5, kind='step', ink=False)
        for xc in (u0 + 1.3, u0 + 2.9, u0 + 4.5):     # beam-end corbels under the gallery
            beam_end(k, xc, H - 0.55, 0.06, 0.25)
        k.pop()
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, H)
    k.finish('Corner_Tower', ao=ao)


# ================================================================ the town wall
WH = 1.3        # the parapet's height over the walkway


def rampart(k, name, ao, seed, kind='A'):
    """1 m of the town wall's walkway parapet (the zone side faces -Y; the desert lies +Y): a mud-brick parapet with
    stepped merlons, a loophole or a spout, patches of brick through the plaster; the outer face falls 9.5 m to the
    palm grove with a batter and a buttress"""
    k.begin()
    rnd = random.Random(seed)
    t = 0.55
    yb = FR + t
    # the parapet (its walkway side) and the outer face in one: a battered wall falling below the grove's ground
    k.prism([(FR, WH), (FR, -0.06), (FR + 0.02, -9.8), (yb + 0.7, -9.8), (yb + 0.2, -3.6), (yb, -0.2), (yb, WH)], -0.5, 0.5,
            lambda f: 'adobeD' if f.normal.z > 0.5 else 'adobe', ink=False)
    M.merlons(k, -0.48, 0.48, WH - 0.01, FR + 0.03, yb - 0.03, 'adobe', w=0.34, gap=0.16, h=0.5, kind='step', ink=False)
    # the walkway's own floor strip along the foot of the parapet: worn tamped earth over the wall's core
    k.rb(-0.497, 0.497, FR - 0.25, FR, 0.0, 0.03, 'sand', ch=0.0, ink=False)
    if kind == 'B':     # a loophole and a timber spout through the parapet
        k.rb(-0.07, 0.07, FR - 0.01, FR + EMB, 0.35, 0.95, 'woodD', ch=0.0, ink=False)
        k.rb(-0.16, 0.16, FR - 0.035, FR + EMB, 0.29, 0.35, 'adobeD', ch=0.006, ink=False)
        N.log(k, (0.28, FR + 0.1, 0.06), (0.28, yb + 0.5, 0.0), 0.05, 'wood', 'woodL', seg=8, ink=False)
    elif kind == 'C':   # fallen plaster showing the brick courses, a tuft of grass at the foot
        pts = M.full_outline(rnd.uniform(-0.15, 0.15), [(0.32, 0.15), (0.28, 0.6), (0.0, 0.9)])
        N.slab_poly(k, pts, FR, 'adobeD', t=0.006)
        for j in range(4):
            z = 0.25 + j * 0.15
            k.rb(-0.2 + 0.06 * (j % 2), 0.2 - 0.04 * (j % 2), FR - 0.012, FR - 0.004, z, z + 0.07, 'potD', ch=0.0, ink=False)
        import upgrade_shapes_d as UD
        UD.grass_tuft(k, rnd, 0.3, FR - 0.12, 0.12, z0=0.0, col='palmY', dark='palm', n=6)
    else:               # a mason's mark and the scars of the plaster
        k.polys([[(rnd.uniform(-0.3, 0.1), FR - 0.004, 0.5), (0.25, FR - 0.004, 0.62), (0.22, FR - 0.004, 0.7), (-0.2, FR - 0.004, 0.58)]], 'adobeD', (0, -1, 0))
    # a buttress on the outer face every other module
    if seed % 2 == 0:
        k.prism([(yb + 0.1, -0.5), (yb + 0.55, -2.0), (yb + 1.4, -9.7), (yb + 0.3, -9.7)], -0.28, 0.28, 'adobe', ink=False)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, WH)
    k.finish(name, ao=ao)


def rampart_tower(k, name, ao, part):
    """three cells of a square wall tower on the wall's line (part L / M / R): the tower's inner face with an arched
    door to its stair, loopholes, a gallery of merlons, its bulk standing out over the outer face"""
    k.begin()
    rnd = random.Random({'L': 51, 'M': 53, 'R': 57}[part])
    H = 5.6
    x0, x1 = -0.5, 0.5
    xc = {'L': 1.0, 'M': 0.0, 'R': -1.0}[part]     # the tower's centre in this slice's frame
    ops = []
    if part == 'M':
        ops = [M.half_horseshoe(0.78, 0.0, 1.85, flare=0.15)]
    M.wall_cut(k, x0, x1, 0.0, H, FR, FR + 0.6, 'adobe', cx=0.0, openings=ops)
    # the tower's body out over the outer face, its battered foot
    k.prism([(FR + 0.6, H), (FR + 0.6, -9.7), (FR + 3.7, -9.7), (FR + 3.2, 0.0), (FR + 3.2, H)], x0, x1, lambda f: 'adobeD' if f.normal.z > 0.5 else 'adobe',
            ink=False)
    if part == 'M':
        M.studded_door(k, 0.0, ops[0], FR + 0.25, 'woodD', 'iron', band='iron', leaves=1)
        M.opening_frame(k, 0.0, ops[0], FR, 'adobeD', w=0.08, d=0.03)
        k.rb(-0.45, 0.45, FR - 0.1, FR + 0.25, 0.0, 0.1, 'stoneSD', ch=0.02, ink=False)
    else:
        k.rb(-0.07, 0.07, FR - 0.01, FR + EMB, 2.6, 3.3, 'woodD', ch=0.0, ink=False)
        k.rb(-0.16, 0.16, FR - 0.035, FR + EMB, 2.54, 2.6, 'adobeD', ch=0.006, ink=False)
    caps = (part == 'L', part == 'R')
    M.bandx(k, [(H - 0.3, 0.0), (H - 0.25, 0.08), (H - 0.08, 0.08), (H - 0.02, 0.03)], x0 + (0.05 if caps[0] else 0), x1 - (0.05 if caps[1] else 0), 'adobeD',
            yf=FR, caps=caps)
    M.merlons(k, x0 + 0.03, x1 - 0.03, H - 0.02, FR + 0.02, FR + 0.4, 'adobe', w=0.34, gap=0.16, h=0.5, kind='step', ink=False)
    for x in (-0.25, 0.25):
        beam_end(k, x, H - 0.6, 0.055, 0.22)
    del xc, rnd
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, H)
    k.finish(name, ao=ao)


def ramparts(k, ao):
    rampart(k, 'Rampart_A', ao, 60, 'A')
    rampart(k, 'Rampart_B', ao, 61, 'B')
    rampart(k, 'Rampart_C', ao, 62, 'C')
    for p in 'LMR':
        rampart_tower(k, 'Rampart_Tower' + p, ao, p)


# ================================================================ the alley mouths
def gap(k, name, ao, seed, kind):
    """one cell of an alley mouth: the alley's paving running on, and what blocks it -- (A) crates and a sack stack,
    (B) big water jars on a stand and a rolled carpet, (C) sacks, a basket and a bundle of cane"""
    k.begin()
    rnd = random.Random(seed)
    for j in range(3):
        k.rb(-0.5, 0.5, -0.5 + j * 1.6, 1.1 + j * 1.6, 0.0, 0.025 + 0.004 * (j % 2), ('stoneS', 'stoneSD', 'stoneS')[j], ch=0.006, ink=False)
    if kind == 'A':
        M.crate(k, -0.45, 0.4, -0.45, 0.3, 0.025, 0.72, 'woodL', 'wood', stencil='TAMR', sc='woodD')
        M.crate(k, -0.38, 0.32, -0.38, 0.22, 0.72, 1.3, 'wood', 'woodD')
        M.sack(k, rnd, 0.32, 0.25, 0.03, 0.2, 0.55, 'sack', 'woodD')
        M.sack(k, rnd, 0.1, 0.3, 1.3, 0.16, 0.4, 'sack', 'woodD')
    elif kind == 'B':
        k.rb(-0.45, 0.45, -0.3, 0.4, 0.025, 0.3, 'wood', ch=0.02, ink=False)
        for (x, kind_) in ((-0.22, 0), (0.22, 1)):
            M.jar(k, x, 0.05, 0.3, 0.2, 0.9 + 0.2 * kind_, 'pot', band='potD', kind=kind_, seg=12, handles=kind_ == 1)
        N.log(k, (-0.48, -0.32, 0.18), (0.48, -0.36, 0.2), 0.15, 'rugR', 'fabS', seg=10, ink=False)
    else:
        for (x, y, z, r) in ((-0.25, 0.0, 0.025, 0.24), (0.22, 0.1, 0.025, 0.22), (0.0, 0.05, 0.5, 0.2)):
            M.sack(k, rnd, x, y, z, r, 0.55, 'sack' if r > 0.21 else 'fabC', 'woodD')
        for j in range(7):
            a = rnd.uniform(-0.1, 0.1)
            k.tube([(0.3 + a, -0.35 + j * 0.02, 0.025), (0.35 + a * 3, -0.32 + j * 0.03, 1.7)], 0.014, 'reed', seg=5, ink=False)
        M.basket(k, -0.3, -0.3, 0.025, 0.16, 0.25, 'reed', fill='spiceO', fill_h=0.06, seg=10)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, 1.6)
    k.finish(name, ao=ao)


def gaps(k, ao):
    gap(k, 'Wall_Gap_A', ao, 70, 'A')
    gap(k, 'Wall_Gap_B', ao, 71, 'B')
    gap(k, 'Wall_Gap_C', ao, 72, 'C')


# ================================================================ the town gate
def zellige_band(k, x0, x1, z0, z1, y):
    """a band of zellige on a -Y facing plane: alternating lozenges and small stars over the band's white ground"""
    n = max(2, int((x1 - x0) / (z1 - z0)))
    w = (x1 - x0) / n
    zc, hz = (z0 + z1) / 2, (z1 - z0) * 0.42
    lz, st = [], []
    for i in range(n):
        xc = x0 + w * (i + 0.5)
        lz.append([(xc, y, zc - hz), (xc + w * 0.42, y, zc), (xc, y, zc + hz), (xc - w * 0.42, y, zc)])
        st.append([(xc + math.cos(math.pi * q / 4) * hz * 0.4, y - 0.003, zc + math.sin(math.pi * q / 4) * hz * 0.4) for q in range(8)])
    k.polys(lz, 'tileT', (0, -1, 0))
    k.polys(st, 'tileY', (0, -1, 0))


def gate(k, ao):
    """GateFrame (half width 2.5): Bab el Attarine, the town gate between the squares: two mud-brick towers with
    stepped merlons, the great horseshoe arch with alternating voussoirs in a tiled alfiz, the inscription band, a
    cedar hood on corbels, lanterns either side; GateShutter: the iron-studded cedar gate (rolls up)"""
    k.begin()
    Y0, Y1 = -1.3, 0.6
    OW = 1.55
    TOPZ = 8.6
    half = M.half_horseshoe(2 * OW - 0.1, 0.0, 3.0, flare=0.12)
    # the gate block: both faces cut by the arch
    M.wall_cut(k, -2.5, 2.5, 0.0, TOPZ, Y0 + 0.2, Y1, 'adobe', cx=0.0, openings=[half])
    for face in (-1, 1):
        yf = Y0 + 0.2 if face < 0 else Y1
        k.push(0, 0, 0 if face < 0 else 180)
        yy = yf if face < 0 else -yf
        # the voussoirs: wedges round the arch, red and cream alternately
        R = half[-2][0]
        ring_o = []
        for j in range(len(half)):
            dx, z = half[j]
            ring_o.append((dx, z))
        gh = M.grow_half(half, 0.008)      # the voussoirs' inner edge clear of the reveal
        for s in (-1, 1):
            for j in range(2, len(half) - 1):
                (ax, az), (bx_, bz) = gh[j], gh[j + 1]
                pts = [(s * ax, az), (s * bx_, bz), (s * bx_ * 1.18, bz + 0.2), (s * ax * 1.18, az + 0.2)]
                N.slab_poly(k, M._dedupe(pts), yy, 'plasterRD' if j % 2 else 'stoneS', t=0.03)
        # the alfiz frame and its tiled spandrels
        top = half[-1][1] + 0.55
        for (a, b, za, zb) in ((-2.2, -2.05, 0.4, top + 0.15), (2.05, 2.2, 0.4, top + 0.15), (-2.05, 2.05, top, top + 0.15)):
            k.rb(a, b, yy - 0.05, yy + EMB, za, zb, 'stoneS', ch=0.01)
        outer = [(dx * 1.18, z + 0.2) for (dx, z) in gh[1:]]
        for s in (-1, 1):
            sp = [(s * 2.04, 3.0), (s * 2.04, top - 0.02), (s * 0.02, top - 0.02)] + [(s * max(dx, 0.02), z) for (dx, z) in reversed(outer)]
            N.slab_poly(k, M._dedupe(sp), yy, 'tileT', t=0.01, embed=-0.001)
            for j in range(4):
                xc, zc = s * (1.75 - j * 0.28), top - 0.22 - j * 0.05
                st = []
                for q in range(16):
                    a = math.pi * q / 8
                    rr = 0.1 if q % 2 == 0 else 0.05
                    st.append((xc + math.cos(a) * rr, yy - 0.013, zc + math.sin(a) * rr))
                if abs(xc) > 1.25 or zc > half[-1][1] + 0.35:
                    k.polys([st], 'tileY', (0, -1, 0))
        # the inscription band and the hood over it
        zi = top + 0.4
        k.rb(-2.2, 2.2, yy - 0.04, yy + EMB, zi, zi + 0.55, 'tileW', ch=0.008)
        if face < 0:
            k.text('BAB EL ATTARINE', 0.36, 0.0, yy - 0.044, zi + 0.1, 'tileB', face='y-', font='display', maxw=4.0)
        else:
            zellige_band(k, -2.1, 2.1, zi + 0.08, zi + 0.47, yy - 0.044)
        k.rb(-2.45, 2.45, yy - 0.5, yy + EMB, zi + 0.85, zi + 0.95, 'wood', ch=0.015)
        k.prism([(yy - 0.55, zi + 0.95), (yy + EMB, zi + 1.25), (yy + EMB, zi + 1.3), (yy - 0.55, zi + 1.0)], -2.45, 2.45, 'glazeG')
        for x in [-2.3 + 4.6 * q / 6 for q in range(7)]:
            k.prism([(yy + EMB, zi + 0.85), (yy - 0.4, zi + 0.85), (yy - 0.4, zi + 0.78), (yy + EMB, zi + 0.6)], x - 0.03, x + 0.03, 'woodD', ink=False)
        # the towers' merlons and loopholes, lanterns on brackets either side of the arch
        M.merlons(k, -2.45, 2.45, TOPZ, yy + 0.01, yy + 0.45, 'adobe', w=0.42, gap=0.32, h=0.55, kind='step', ink=False)
        for x in (-2.0, 2.0):
            k.rb(x - 0.06, x + 0.06, yy - 0.012, yy + EMB, 7.78, 8.4, 'woodD', ch=0.0, ink=False)
        for x in ((-2.3, 2.3) if face < 0 else ()):
            k.tube([(x, yy, 2.9), (x, yy - 0.35, 2.95), (x, yy - 0.42, 2.5 + 0.34 * 1.06)], 0.015, 'iron', seg=6)
            M.pierced_lantern(k, x, yy - 0.42, 2.5, 0.1, 0.34, 'brass', 'glassR', kind=0)
        k.pop()
    # the cedar tympanum in the arch over the gate leaves, its lintel beam and a lattice
    ty = M.clip_half(half, 3.12, 99.0)
    yt = Y0 + 0.75
    N.side_poly(k, M.full_outline(0.0, ty), yt, yt + 0.08, 'woodD', ink=False)
    k.rb(-1.62, 1.62, yt - 0.12, yt + 0.1, 3.02, 3.16, 'wood', ch=0.012)
    M.lattice(k, -1.45, 1.45, 3.2, 4.9, yt - 0.03, 'woodL', step=0.46, r=0.018, diag=True)
    k.col(-2.5, -OW, Y0, Y1, 0.0, TOPZ)
    k.col(OW, 2.5, Y0, Y1, 0.0, TOPZ)
    # over the arch: the haunches from the springing, the block from the crown up (no invisible wall in the opening)
    crown = max(z for (_, z) in half)
    for (xa, xb, za) in ((-OW, -OW * 0.55, 3.35), (OW * 0.55, OW, 3.35), (-OW, OW, crown + 0.02)):
        k.col(xa, xb, Y0 + 0.2, Y1, za if za > crown else max(za, M._zat(half, OW * 0.55)), TOPZ)
    k.finish('GateFrame', ao=ao)
    # the gate leaves: cedar planks, iron bands and studs (one piece, rolls up as the shutter)
    k.begin()
    for s in (-1, 1):
        a, b = sorted((s * 1.49, s * 0.01))
        k.rb(a, b, -0.06, 0.06, 0.0, 3.04, 'wood', ch=0.01)
        npl = 6
        for i in range(1, npl):
            x = a + (b - a) * i / npl
            for face in (-1, 1):
                k.polys([[(x - 0.007, face * 0.0625, 0.02), (x + 0.007, face * 0.0625, 0.02), (x + 0.007, face * 0.0625, 3.0), (x - 0.007, face * 0.0625, 3.0)]], 'woodD', (0, face, 0))
        for z in (0.35, 1.45, 2.6):
            for face in (-1, 1):
                k.rb(a + 0.04, b - 0.04, *sorted((face * 0.048, face * 0.072)), z - 0.04, z + 0.04, 'iron', ch=0.003, ink=False)
                for i in range(4):
                    x = a + 0.1 + (b - a - 0.2) * i / 3
                    k.cylr(x, face * 0.072, z, 0.018, 0.012, 'iron', seg=4, r2=0.008, rot=(90 if face < 0 else -90, 0, 0), ink=False)
        for face in (-1, 1):
            X.ring(k, (a + b) / 2, face * 0.09, 1.2, 0.07, 0.01, 'iron', seg=10, tseg=4, rot=(90, 0, 0))
    obj = k.finish('GateShutter', ao=False)
    from kit_base import shutter_hull
    shutter_hull(k.pal, obj)
    k.tris[k.prefix + 'GateShutter'] = sum(len(p.vertices) - 2 for p in obj.data.polygons)


# ================================================================ the covered souk between the squares
def trail_wall(k, name, ao, seed, kind):
    """1 m of the covered souk's side (along Blender Y after the turn, the walkway toward -X... its face toward the
    passage's middle): a shop cell under a pointed arch, the reed-mat roof on palm-trunk joists over the walkway with
    slits of sun, a hanging lantern, textiles"""
    k.begin()
    rnd = random.Random(seed)
    k.push(0, 0, 90)
    yf = -0.3
    H = 3.6
    ops = []
    if kind == 'shop':
        ops = [M.half_pointed(0.8, 0.0, 1.7, lift=0.12)]
    elif kind == 'door':
        ops = [M.half_horseshoe(0.7, 0.0, 1.75, flare=0.14)]
    M.wall_cut(k, -0.5, 0.5, 0.0, H, yf, 0.3, 'plasterO' if seed % 3 else 'plasterR', cx=0.0, openings=ops)
    M.bandx(k, [(0.0, 0.03), (0.28, 0.03), (0.3, 0.01)], -0.5, 0.5, 'stoneSD', yf=yf, caps=(False, False))
    M.bandx(k, [(H - 0.12, 0.0), (H - 0.1, 0.04), (H, 0.04)], -0.5, 0.5, 'stoneS', yf=yf, caps=(False, False))
    if kind == 'shop':
        h = ops[0]
        k.rb(-0.42, 0.42, yf - 0.05, 0.28, 0.0, 0.32, 'stoneS', ch=0.01, ink=False)
        k.rb(-0.36, 0.36, 0.22, 0.25, 0.32, 2.0, 'woodD', ch=0.0, ink=False)
        for zz in (0.85, 1.35):
            k.rb(-0.36, 0.36, 0.0, 0.22, zz - 0.025, zz, 'woodL', ch=0.005, ink=False)
            for i in range(3):
                x = -0.24 + i * 0.24
                g = rnd.choice(('jar', 'bolt', 'cone', 'jar'))
                if g == 'jar':
                    M.jar(k, x, 0.12, zz, 0.06, 0.17, rnd.choice(('pot', 'glazeG', 'glazeB')), kind=rnd.randint(0, 2), seg=8)
                elif g == 'lamp':
                    M.pierced_lantern(k, x, 0.12, zz + 0.02, 0.055, 0.2, 'brass', rnd.choice(('glassR', 'glass')), kind=rnd.randint(0, 2))
                elif g == 'bolt':
                    N.log(k, (x - 0.07, 0.12, zz + 0.05), (x + 0.07, 0.12, zz + 0.05), 0.05, rnd.choice(('fabR', 'fabI', 'fabS', 'fabG')), 'fabC', seg=8, ink=False)
                else:
                    M.basket(k, x, 0.12, zz, 0.06, 0.07, 'reed', fill=rnd.choice(('spiceR', 'spiceY', 'spiceO')), fill_h=0.03, cone=0.08, seg=8)
        M.opening_frame(k, 0.0, h, yf, 'tileT', w=0.05, d=0.018)
        if rnd.random() < 0.6:   # scarves hanging from the arch
            for i, x in enumerate((-0.3, -0.12, 0.08, 0.26)):
                c = rnd.choice(('fabR', 'fabI', 'fabS', 'fabG', 'fabP', 'fabC'))
                k.rb(x - 0.07, x + 0.07, yf - 0.06, yf - 0.05, 1.0 + 0.1 * (i % 2), 1.72, c, ch=0.0, ink=False)
            k.tube([(-0.4, yf - 0.06, 1.74), (0.4, yf - 0.06, 1.74)], 0.01, 'wood', seg=4, ink=False)
    elif kind == 'door':
        M.studded_door(k, 0.0, ops[0], yf + 0.18, 'woodD', 'iron', band='iron', leaves=2)
        M.opening_frame(k, 0.0, ops[0], yf, 'tileB', w=0.06, d=0.02)
    else:     # a lantern bracket and a hung rug
        _rug(k, -0.36, 0.36, 0.55, 2.3, yf - 0.02, rnd)
        k.tube([(-0.42, yf - 0.03, 2.32), (0.42, yf - 0.03, 2.32)], 0.013, 'wood', seg=6, ink=False)
    # the roof: palm-trunk joists across to the passage's middle, the reed mats on them with gaps of sun
    for x in (-0.25, 0.25):
        N.log(k, (x, yf + 0.25, H - 0.05), (x, yf - 1.95, H + 0.35), 0.06, 'trunk', 'woodL', seg=7, ink=False)
    for j in range(5):
        if j == 2 and seed % 2:
            continue
        y0 = yf - 0.05 - j * 0.38
        z0 = H + 0.06 + (0.4 * j * 0.38 / 2.2)
        k.rbr(0.0, y0 - 0.16, z0 + 0.04, 0.996, 0.3, 0.025, 'reed', rot=(-10.3, 0, 0), ch=0.0, ink=False)
    if rnd.random() < 0.6:
        M.pierced_lantern(k, 0.0, yf - 1.2, H - 0.6, 0.08, 0.32, 'brass', rnd.choice(('glassR', 'glass')), kind=rnd.randint(0, 2), hang=H + 0.24)
    k.pop()
    k.finish(name, ao=ao)


def trail(k, ao):
    trail_wall(k, 'TrailWall', ao, 3, 'shop')
    trail_wall(k, 'TrailWall_Door', ao, 7, 'door')
    trail_wall(k, 'TrailWall_Rug', ao, 11, 'rug')


def hatch(k, ao):
    """the exit: the old cistern's iron hatch in a stone kerb, its cover cast with an eight-pointed star"""
    k.begin()
    k.rb(-1.3, 1.3, -1.0, 1.0, 0.0, 0.14, 'stoneSD', ch=0.04, ink=False)
    k.rb(-1.1, 1.1, -0.82, 0.82, 0.14, 0.17, 'iron', ch=0.012, ink=False)
    st = []
    for i in range(16):
        a = math.pi * i / 8
        rr = 0.55 if i % 2 == 0 else 0.3
        st.append((math.cos(a) * rr, math.sin(a) * rr * 0.75, 0.175))
    k.polys([st], 'brassD', (0, 0, 1))
    st2 = [(x * 0.5, y * 0.5, 0.178) for (x, y, z) in st]
    k.polys([st2], 'brass', (0, 0, 1))
    X.ring(k, 0.8, 0.5, 0.18, 0.08, 0.014, 'iron', seg=12, tseg=4)
    for x in (-0.7, 0.7):
        k.rb(x - 0.12, x + 0.12, -0.86, -0.74, 0.16, 0.19, 'iron', ch=0.008, ink=False)
    k.text('MAA', 0.12, 0.0, -0.68, 0.178, 'brass', face='up', font='display')
    k.finish('Hatch', ao=ao)


def stand(k, ao):
    """the stand: a carved cedar stool on a stone block, a brass tray on top"""
    k.begin()
    k.rb(-0.45, 0.45, -0.4, 0.4, 0.0, 0.3, 'stoneS', ch=0.04, ink=False)
    for (x, y) in ((-0.3, -0.25), (0.3, -0.25), (-0.3, 0.25), (0.3, 0.25)):
        k.lathe([(0.04, 0.0), (0.05, 0.15), (0.035, 0.3), (0.05, 0.45), (0.04, 0.6)], 'wood', seg=8, x=x, y=y, z=0.3, ink=False)
    k.rb(-0.38, 0.38, -0.32, 0.32, 0.9, 0.96, 'wood', ch=0.012, ink=False)
    k.cylr(0.0, 0.0, 0.96, 0.34, 0.03, 'brass', seg=16, ch=0.008, ink=False)
    k.col(-0.45, 0.45, -0.4, 0.4, 0.0, 1.0)
    k.finish('Stand', ao=ao)


# ================================================================ the backdrop
def _cheap_house(k, rnd, x0, x1, y, h, wall, shade, face=-1, door=True, depth=3.0):
    """a backdrop house front on a -Y facing line: the wall slab, dark window holes in frames, a door, the parapet's
    merlons as a sawtooth"""
    k.rb(x0, x1, y, y + depth, 0.0, h, lambda f: shade if abs(f.normal.x) > 0.5 else ('stoneSD' if f.normal.z > 0.5 else wall), ch=0.0, ink=False)
    w = x1 - x0
    n = max(1, int(w / 1.6))
    for fl in range(max(1, int(h / 3.3))):
        for i in range(n):
            if rnd.random() < 0.35:
                continue
            xc = x0 + w * (i + 0.5) / n
            zc = 1.1 + fl * 3.3
            if zc + 1.3 > h:
                continue
            k.polys([[(xc - 0.25, y - 0.004, zc), (xc + 0.25, y - 0.004, zc), (xc + 0.25, y - 0.004, zc + 1.0), (xc - 0.25, y - 0.004, zc + 1.0)]], 'glassD', (0, -1, 0))
            if False:
                k.rb(xc - 0.5, xc - 0.26, y - 0.03, y + 0.004, zc, zc + 1.0, rnd.choice(('glazeG', 'tileB', 'woodL')), ch=0.0, ink=False)
    if door and w > 2.5:
        xc = x0 + w * rnd.uniform(0.3, 0.7)
        k.rb(xc - 0.4, xc + 0.4, y - 0.012, y + 0.003, 0.0, 2.04, 'woodD', ch=0.0, ink=False)
    m = max(2, int(w / 1.0))
    pts = [(x0, h), (x1, h)]
    for i in range(m, -1, -1):
        xx = x0 + w * i / m
        pts.append((xx, h + (0.4 if i % 2 else 0.12)))
    N.side_poly(k, M._dedupe([(px, pz) for px, pz in pts]), y, y + 0.35, wall, ink=False)


def alley(k, ao):
    """Backdrop_Alley: an alley running on 40 m from a street mouth (the zone side faces -Y, the alley runs +Y): house
    fronts both sides stepping in and out, arches and a lattice bridge across, wires, laundry and a lantern, rugs, a
    turning at its end into the light"""
    k.begin()
    rnd = random.Random(81)
    W = 3.5
    # paving and a gutter down the middle
    for j in range(10):
        y0 = j * 4.0
        k.rb(-W, W, y0, y0 + (4.0 if j < 9 else 3.98), -0.02, 0.02 + 0.004 * (j % 2), ('stoneS', 'stoneSD')[j % 2], ch=0.0, ink=False)
    k.rb(-0.12, 0.12, 0.05, 39.9, 0.02, 0.03, 'stoneSD', ch=0.0, ink=False)
    for side in (-1, 1):
        y = 0.0
        while y < 40:
            L = rnd.uniform(6.5, 9.5)
            h = rnd.uniform(6.5, 11.0)
            off = rnd.uniform(0.0, 0.6)
            wall, shade = rnd.choice((('plasterO', 'plasterOD'), ('plasterW', 'plasterWD'), ('plasterR', 'plasterRD'), ('adobe', 'adobeD')))
            k.push(side * (W + off), y + L / 2, -90 * side)
            _cheap_house(k, rnd, -L / 2, L / 2, 0.0, h, wall, shade)
            k.pop()
            y += L
    for y in (9.0, 22.0):     # arches across the alley
        k.push(0, y, 0)
        M.wall_cut(k, -W - 0.3, W + 0.3, 0.0, 6.2, -0.4, 0.4, 'adobe', cx=0.0, openings=[M.half_horseshoe(2 * W - 1.6, 0.0, 3.4, flare=0.1)])
        M.merlons(k, -W - 0.3, W + 0.3, 6.2, -0.35, 0.35, 'adobe', w=0.4, gap=0.35, h=0.4, kind='step', ink=False)
        k.pop()
    k.push(0, 31.0, 0)      # a lattice bridge between the upper floors
    k.rb(-W, W, -0.8, 0.8, 4.0, 4.3, 'wood', ch=0.0, ink=False)
    k.rb(-W, W, -0.8, 0.8, 6.0, 6.2, 'glazeG', ch=0.0, ink=False)
    k.rb(-W, W, -0.7, 0.7, 4.3, 6.0, 'woodL', ch=0.0, ink=False)
    for x in (-1.8, 0.0, 1.8):
        k.rb(x - 0.45, x + 0.45, -0.81, -0.7, 4.6, 5.7, 'woodD', ch=0.0, ink=False)
    k.pop()
    for (y, z, sag) in ((4.0, 4.6, 0.3), (15.0, 5.2, 0.4), (27.0, 4.4, 0.25), (36.0, 5.0, 0.35)):
        k.rope((-W, y, z), (W, y + 0.5, z), sag, 0.008, 'iron', n=6, seg=4)
    for i in range(6):
        y = rnd.uniform(2, 36)
        x = rnd.uniform(-W + 0.5, W - 1.5)
        c = rnd.choice(('fabR', 'fabI', 'fabS', 'fabG', 'fabC', 'fabP'))
        k.rb(x, x + rnd.uniform(0.4, 0.9), y - 0.01, y + 0.01, 3.6, 4.4, c, ch=0.0, ink=False)
    # the turning: a bright wall closing the vista, a palm leaning over it
    k.rb(-W - 1.0, W + 1.0, 40.0, 41.0, 0.0, 8.0, 'plasterW', ch=0.0, ink=False)
    k.rb(-0.5, 0.5, 39.99, 40.0, 0.0, 2.2, 'tileB', ch=0.0, ink=False)
    import upgrade_shapes_d as UD
    M.noink(k)
    k.finish('Backdrop_Alley')


def town_block(k, name, seed, n=6):
    """Backdrop_Town*: a 30 m block of the town's houses (the zone side faces -Y): cubic houses of different heights
    and colours stepping back, their roofs with water tanks and dishes, a dome or two, palms in the courtyards"""
    k.begin()
    rnd = random.Random(seed)
    import upgrade_shapes_d as UD
    x = -15.0
    while x < 15.0:
        w = rnd.uniform(4.0, 7.0)
        d = rnd.uniform(6.0, 10.0)
        y0 = rnd.uniform(0.0, 3.0)
        h = rnd.choice((6.5, 7.5, 9.5, 10.5, 12.5))
        wall, shade = rnd.choice((('plasterO', 'plasterOD'), ('plasterW', 'plasterWD'), ('plasterR', 'plasterRD'), ('adobe', 'adobeD'), ('plasterW', 'plasterWD')))
        k.push(x + w / 2, y0, 0)
        _cheap_house(k, rnd, -w / 2, w / 2, 0.0, h, wall, shade, door=False, depth=d)
        r = rnd.random()
        if r < 0.25:
            k.lathe([(0.0, 0.0), (0.45, 0.0), (0.45, 0.9), (0.0, 0.95)], 'steel', seg=8, x=rnd.uniform(-w / 3, w / 3), y=d * 0.5, z=h, ink=False)
        elif r < 0.4:
            M.far_block(k, rnd, -1.4, 1.4, d * 0.4, d * 0.4 + 2.8, h, 0.6, wall, shade, parapet=False, dome=rnd.choice(('glazeG', 'plasterW')))
        k.pop()
        if False:
            UD.palm(k, rnd, x + w + 0.5, y0 + 4.0, rnd.uniform(9, 12), lean=0.15, r=2.0, cols=('trunk', 'woodL'), frond=('palm', 'palmY', 'palmD'), dry='reed',
                    husk='woodD', n=6, nuts=False)
        x += w + rnd.uniform(0.06, 0.8)
    M.noink(k)
    k.finish(name)


def dome(k):
    """Backdrop_Dome: the great mosque's green-tiled dome and a second minaret over the roofs, far off"""
    k.begin()
    rnd = random.Random(91)
    k.rb(-7, 7, -6, 6, 0.0, 11.0, 'plasterW', ch=0.0, ink=False)
    # every face: a row of tall arched windows in tile surrounds, a tile band, a moulded cornice; an arcaded drum
    for (rot, hw) in ((0, 7.0), (90, 6.0), (180, 7.0), (270, 6.0)):
        k.push(0, 0, rot)
        yf = -(6.0 if rot in (0, 180) else 7.0) - 0.02
        wins, surr = [], []
        m = 5 if hw > 6.5 else 4
        for i in range(m):
            x = -hw + (i + 0.5) * 2 * hw / m
            for (lst, w, z0, z1, d) in ((surr, 0.62, 5.6, 8.9, 0.0), (wins, 0.42, 5.8, 8.7, -0.01)):
                arc = [(x + math.cos(math.pi * j / 4) * w, yf + d, z1 - w + math.sin(math.pi * j / 4) * w) for j in range(5)]
                lst.append([(x + w, yf + d, z0)] + arc + [(x - w, yf + d, z0)])
        k.polys(surr, 'tileT', (0, -1, 0))
        k.polys(wins, 'glassD', (0, -1, 0))
        k.polys([[(-hw + 0.1, yf, 9.7), (hw - 0.1, yf, 9.7), (hw - 0.1, yf, 10.1), (-hw + 0.1, yf, 10.1)]], 'tileB', (0, -1, 0))
        k.pop()
    k.rb(-7.25, 7.25, -6.25, 6.25, 10.72, 10.97, 'stoneS', ch=0.0, ink=False)
    N.loft_rings(k, [(11.0, [(math.cos(math.pi * i / 4 + math.pi / 8) * 5.3, math.sin(math.pi * i / 4 + math.pi / 8) * 5.3) for i in range(8)]),
                     (12.2, [(math.cos(math.pi * i / 4 + math.pi / 8) * 5.3, math.sin(math.pi * i / 4 + math.pi / 8) * 5.3) for i in range(8)])], lambda z: 'plasterW', ink=False)
    prof = [(5.0, 0.0), (5.0, 1.2)] + [(5.0 * math.cos(math.pi / 2 * i / 7), 1.2 + 5.6 * math.sin(math.pi / 2 * i / 7)) for i in range(1, 8)]
    prof[-1] = (0.0, prof[-1][1])
    k.lathe(prof, 'glazeG', seg=12, x=0.0, y=0.0, z=12.2, ink=False, rib=(12, 0.04))
    k.lathe([(0.0, 0.0), (0.2, 0.0), (0.25, 0.4), (0.0, 0.5), (0.18, 0.7), (0.0, 1.0), (0.12, 1.2), (0.0, 1.6)], 'brass', seg=8, x=0.0, y=0.0, z=18.9, ink=False)
    # the minaret
    k.rb(8.0, 11.2, -1.6, 1.6, 0.0, 26.0, 'stoneS', ch=0.0, ink=False)
    for z in (8.0, 14.0, 20.0):
        k.rb(8.6, 10.6, -1.61, -1.6, z, z + 3.5, 'tileT', ch=0.0, ink=False)
    k.rb(7.8, 11.4, -1.8, 1.8, 26.0, 26.6, 'tileW', ch=0.0, ink=False)
    k.rb(8.6, 10.6, -0.8, 0.8, 26.6, 30.0, 'stoneS', ch=0.0, ink=False)
    k.lathe([(0.0, 0.0), (0.7, 0.0), (0.6, 0.6), (0.0, 1.2)], 'glazeG', seg=8, x=9.6, y=0.0, z=30.0, ink=False)
    k.lathe([(0.0, 0.0), (0.12, 0.2), (0.0, 0.4), (0.1, 0.55), (0.0, 0.8)], 'brass', seg=6, x=9.6, y=0.0, z=31.2, ink=False)
    del rnd
    M.noink(k)
    k.finish('Backdrop_Dome')


def kasbah(k):
    """Backdrop_Kasbah: the old fortified village on its hill across the oasis: stacked mud-brick houses with corner
    towers and crenellations, a few palms at its foot"""
    k.begin()
    rnd = random.Random(93)
    N.loft_rings(k, [(-6.0, [(math.cos(2 * math.pi * i / 12) * 42, math.sin(2 * math.pi * i / 12) * 26) for i in range(12)]),
                     (4.0, [(math.cos(2 * math.pi * i / 12) * 30, math.sin(2 * math.pi * i / 12) * 18) for i in range(12)]),
                     (12.0, [(math.cos(2 * math.pi * i / 12) * 16, math.sin(2 * math.pi * i / 12) * 10) for i in range(12)])],
                 lambda z: 'far2' if z < 6 else 'far1', ink=False)
    for i in range(9):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(0.0, 0.75)
        x, y = math.cos(a) * r * 22 + rnd.uniform(0.0, 0.07), math.sin(a) * r * 12 + rnd.uniform(0.0, 0.07)
        z = 12.0 - r * 10.0 + rnd.uniform(0.0, 0.05)
        w, d, h = rnd.uniform(4, 8), rnd.uniform(4, 8), rnd.uniform(5, 11)
        M.far_block(k, rnd, x - w / 2, x + w / 2, y - d / 2, y + d / 2, z - 1.0, h, rnd.choice(('adobe', 'far2', 'plasterOD')), 'adobeD', win='woodD')
    for (x, y) in ((-10, -4), (9, -5), (0, 6)):
        k.rb(x - 2, x + 2, y - 2, y + 2, 6.0, 22.0, 'adobe', ch=0.0, ink=False)
        M.merlons(k, x - 1.9, x + 1.9, 22.0, y - 1.97, y - 1.6, 'adobe', w=0.6, gap=0.4, h=0.8, kind='step', ink=False)
    M.noink(k)
    k.finish('Backdrop_Kasbah')


def rampart_run(k):
    """Backdrop_Rampart: 12 m of the town wall running on past a square (the walkway side faces -Y): the parapet and
    merlons, the battered outer face falling to the grove, a tower at its end"""
    k.begin()
    k.prism([(-0.5, WH), (-0.5, -9.8), (0.75, -9.8), (0.25, -3.6), (0.05, -0.2), (0.05, WH)], -6, 6, lambda f: 'adobeD' if f.normal.z > 0.5 else 'adobe',
            ink=False)
    M.merlons(k, -5.95, 5.95, WH - 0.01, -0.47, 0.02, 'adobe', w=0.34, gap=0.16, h=0.5, kind='step', ink=False)
    k.rb(-6, 6, -6.0, -0.5, -0.1, 0.0, 'sand', ch=0.0, ink=False)
    for x in (-4.0, 0.0, 4.0):
        k.prism([(0.15, -0.5), (0.6, -2.0), (1.45, -9.7), (0.15, -9.7)], x - 0.28, x + 0.28, 'adobe', ink=False)
    M.noink(k)
    k.finish('Backdrop_Rampart')


def palms(k, name, seed, n=5):
    """Backdrop_Palms*: a clump of date palms of different heights and leans in the oasis, a ground of scrub at their
    feet (cheap: no outline)"""
    k.begin()
    rnd = random.Random(seed)
    import upgrade_shapes_d as UD
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(0.5, 4.5)
        UD.palm(k, rnd, math.cos(a) * r, math.sin(a) * r, rnd.uniform(8.0, 14.0), lean=rnd.uniform(0.08, 0.25), r=rnd.uniform(2.0, 2.8),
                cols=('trunk', 'woodL'), frond=('palm', 'palmY', 'palmD'), dry='reed', husk='woodD', n=6, nuts=False, segs=5, dead=1, teeth=2)
    for i in range(5):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(1.0, 5.0)
        N.leafy(k, rnd, (math.cos(a) * r, math.sin(a) * r, 0.3), rnd.uniform(0.6, 1.1), ('palm', 'palmD', 'palmD'), lobes=3, n=7, ink=False)
    M.noink(k)
    k.finish(name)


def backdrop(k):
    alley(k, False)
    town_block(k, 'Backdrop_TownA', 101)
    town_block(k, 'Backdrop_TownB', 107)
    dome(k)
    kasbah(k)
    rampart_run(k)
    palms(k, 'Backdrop_Palms', 111, 3)
    rnd = random.Random(121)
    M.ridge(k, rnd, 'Backdrop_Dune', 120.0, 14.0, 40.0, lambda j: ('far1', 'far1', 'far2', 'far1', 'far2')[j] if j >= 0 else 'far2', n=12, seed_shape=0.7)
    M.ridge(k, rnd, 'Backdrop_Jebel', 220.0, 55.0, 70.0, lambda j: ('far3', 'far3', 'far2', 'far3', 'far3')[j] if j >= 0 else 'far3', n=16, seed_shape=2.1)


def build(k, ao):
    houses(k, ao)
    corner_house(k, ao)
    corner_tower(k, ao)
    ramparts(k, ao)
    gaps(k, ao)
    gate(k, ao)
    trail(k, ao)
    hatch(k, ao)
    stand(k, ao)
    backdrop(k)
