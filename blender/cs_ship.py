"""kit-cruiseship: the ship round the play areas. Ring modules (1 m slices, the zone side faces -Y):

  the rails along both sides of the lido deck (Rail_A / _Ring / _Lamp / _Scope / _Sign / _Davit: a varnished teak
  cap rail on white stanchions with three stainless rails, a teak margin board and the hull's sheer strake beyond;
  the sea shows through them), the superstructure fronts closing the deck fore and aft (Fa_Pier / Fa_WinA / _WinB /
  _WinC / Fa_DoorL / _DoorR / Fa_Sign0-2: the lido's tall glazing with mullions, the balconies of the deck above with
  their glass and teak rails, cabin windows, the top deck's rail, lifebuoys, the lido and spa signs), Corner_Deck
  where the rails meet a front; below decks the atrium's shop fronts (Shop_L / M / R under the galleries, ShopUp_L / M
  / R on the gallery storey), marble piers (At_Pier), panelled walls with art (At_WallA / B / C), the crew door
  (Door_A, Door_E), the engine room's bulkheads (Er_Plain / Pipes / Panel / Tray / Sign / Lamp / Hose), Corner_In.

  GateFrame / GateShutter (a white steel portal 12 m tall, a door with its coaming, signs, a fire shutter), the
  trail (a crew corridor: TrailWall / _B / _C / _End), the hatch (an escape trunk in the deck), the stand.

  The backdrop: Hull_Side (12 m of the hull from the deck edge down to the sea: balcony decks, the navy band, the
  waterline foam), Super_Side (the superstructure's side over the parts of the ship that are not the lido),
  Upper_Fwd (the decks over zone 2: lounges, the bridge, the mast), Aft_Top (the sports deck), Hull_Bow / Hull_Stern,
  Lifeboat (in its davits outboard of the rails), Sea_A, Island_A / Island_B, Far_Liner (the stern carries the sports
  deck over the lido's aft front and the wake)."""
import math
import random

import ib_text
import nm_kit as N
import nm58_kit as X
import nm66_kit as M
from nm_kit import EMB

FR = -0.5
RAIL_H = 1.1
SEA = -30.0
DECK = 3.0          # deck height in the superstructure


# ================================================================ small shared things
def rod_x(k, x0, x1, y, z, r, c, seg=8):
    """an open-ended round bar along X (rails that run on through the next module: no end caps meeting at a seam)"""
    k.lathe([(r, 0.0), (r, x1 - x0)], c, seg=seg, x=x0, y=y, z=z, rot=(0, 90, 0), caps=False, ink=False)


def lifebuoy(k, x, y, z, face=-1, name='AURORA SERENADE', s=1.0):
    """a lifebuoy: the orange ring with four white bands, its grab line in loops, the ship's name in the white"""
    R, r = 0.3 * s, 0.065 * s
    rot = (90, 0, 0)
    X.ring(k, x, y, z, R, r, lambda i: 'orange', seg=12, tseg=5, rot=rot)
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        k.rbr(x + math.cos(a) * R, y, z + math.sin(a) * R, 0.09 * s, r * 2.25, r * 2.25, 'fabW', rot=(0, -math.degrees(a), 0), ch=0.0, ink=False)
    pts = []
    for i in range(13):
        a = i / 12 * 2 * math.pi
        rr = R + r * 1.05 + (0.04 * s if i % 3 == 1 else 0.0)
        pts.append((x + math.cos(a) * rr, y + face * 0.005, z + math.sin(a) * rr))
    k.tube(pts, 0.008 * s, 'fabW', seg=4, ink=False)


def porthole(k, x, z, yf, r, rim, glass, face=-1):
    s = -1 if face < 0 else 1
    k.cylr(x, yf + s * 0.002, z, r + 0.03, 0.02, rim, seg=8, rot=(90 if s < 0 else -90, 0, 0), ink=False)
    k.cylr(x, yf + s * 0.022, z, r * 0.9, 0.006, glass, seg=8, rot=(90 if s < 0 else -90, 0, 0), ink=False)


def wheel(k, x, y, z, R, c, face='y-'):
    """a valve hand wheel: a round rim, a cross of two spokes, the hub (cheaper than nm58_kit.valve_wheel)"""
    rot = {'y-': (90, 0, 0), 'y+': (-90, 0, 0), 'up': (0, 0, 0)}[face]
    X.ring(k, x, y, z, R, R * 0.1, c, seg=10, tseg=3, rot=rot, ink=False)
    if face == 'up':
        k.rb(x - R, x + R, y - R * 0.06, y + R * 0.06, z - R * 0.05, z + R * 0.05, c, ch=0.0, ink=False)
        k.rb(x - R * 0.06, x + R * 0.06, y - R, y + R, z - R * 0.04, z + R * 0.04, c, ch=0.0, ink=False)
    else:
        k.rb(x - R, x + R, y - R * 0.05, y + R * 0.05, z - R * 0.06, z + R * 0.06, c, ch=0.0, ink=False)
        k.rb(x - R * 0.06, x + R * 0.06, y - R * 0.04, y + R * 0.04, z - R, z + R, c, ch=0.0, ink=False)


def deck_lamp(k, x, y, z, face=-1):
    """an unlit bulkhead deck lamp (daylight: the lens is glass, never a glowing face): a cast body and a cage"""
    s = -1 if face < 0 else 1
    k.rbr(x, y + s * 0.03, z, 0.18, 0.06, 0.22, 'steel', ch=0.02, ink=False)
    k.lathe([(0.0, 0.0), (0.07, 0.0), (0.075, 0.05), (0.06, 0.09), (0.0, 0.095)], 'glass', seg=8, x=x, y=y + s * 0.06, z=z, rot=(90 if s < 0 else -90, 0, 0),
            ink=False)
    k.tube([(x - 0.06, y + s * 0.06, z), (x - 0.06, y + s * 0.15, z), (x + 0.06, y + s * 0.15, z), (x + 0.06, y + s * 0.06, z)], 0.006, 'steel', seg=3, ink=False)


def sign_plate(k, x, z, yf, w, h, bg, word, txt, face=-1, sub=None, icon=None):
    """a small enamel sign: a rounded plate with a rim, the lettering, an optional pictogram on its left"""
    N.sign_board(k, x - w / 2, x + w / 2, z - h / 2, z + h / 2, yf, bg, 'steelD', word, txt, face=face, d=0.015, screws='chrome', font='cond', sub=sub,
                 maxw=w * (0.6 if icon else 0.84), shadow=None)


def exit_icon(k, x, z, yf, s, face=-1):
    """the green running-man emergency pictogram on a white square (drawn in layers)"""
    N.drawing(k, [{'pts': [(x - s, z - s), (x + s, z - s), (x + s, z + s), (x - s, z + s)], 'c': 'leafD'},
                  {'pts': N.circle(x - s * 0.1, z + s * 0.55, s * 0.17, n=10), 'c': 'fabW', 'ink': False},
                  {'polys': [[(x - s * 0.35, z - s * 0.7), (x - s * 0.15, z - s * 0.7), (x + s * 0.1, z + s * 0.2), (x - s * 0.1, z + s * 0.3)],
                             [(x + s * 0.05, z - s * 0.1), (x + s * 0.55, z - s * 0.6), (x + s * 0.7, z - s * 0.45), (x + s * 0.1, z + s * 0.12)],
                             [(x - s * 0.55, z + s * 0.05), (x + s * 0.4, z + s * 0.15), (x + s * 0.4, z + s * 0.28), (x - s * 0.5, z + s * 0.2)]],
                   'c': 'fabW', 'ink': False}], yf, face=face)


# ================================================================ the rails
RAILS = ['Rail_A', 'Rail_Ring', 'Rail_Lamp', 'Rail_Sign', 'Rail_Davit']


def rail(k, name, ao, kind):
    """1 m of the ship's rail over the sea: the teak margin board and toe rail, a white stanchion with its foot plate,
    three stainless rails, the varnished teak cap rail (lofted, open-ended so the next module runs it on), the sheer
    strake and the hull's edge beyond"""
    k.begin()
    yr = -0.42                         # the rail line (the cell's collision box ends at the rail)
    # the deck under it: the margin board in a darker teak, the waterway, the toe rail, the sheer strake
    k.rb(-0.5, 0.5, -0.5, 0.42, -0.08, 0.012, 'teakD', ch=0.0, ink=False)
    for x in (-0.25, 0.25):
        k.rb(x - 0.004, x + 0.004, -0.49, 0.41, 0.0, 0.0145, 'caulk', ch=0.0, ink=False)
    k.rb(-0.5, 0.5, 0.42, 0.52, -0.08, 0.11, 'teak', ch=0.0, ink=False)
    k.rb(-0.5, 0.5, 0.52, 0.56, -1.2, 0.13, 'hullW', ch=0.0, ink=False)
    k.rb(-0.5, 0.5, 0.517, 0.565, 0.13, 0.16, 'navy', ch=0.0, ink=False)
    # the stanchion: a tapered white flat bar on a foot plate with two bolts
    k.rb(-0.03, 0.03, yr - 0.07, yr + 0.07, 0.0, 0.018, 'hullWD', ch=0.006, ink=False)
    k.prism([(yr - 0.035, 0.0), (yr + 0.035, 0.0), (yr + 0.022, RAIL_H - 0.04), (yr - 0.022, RAIL_H - 0.04)], -0.016, 0.016, 'hullW', ink=True)
    for yy in (yr - 0.05, yr + 0.05):
        k.cylr(0.0, yy, 0.016, 0.009, 0.01, 'steelD', seg=6, ink=False)
    # three stainless rails through the stanchion and the cap rail on top (lofted profile, open ends)
    for z in (0.3, 0.56, 0.82):
        rod_x(k, -0.5, 0.5, yr, z, 0.014, 'chrome', seg=8)
    cap = [(yr - 0.055, RAIL_H - 0.045), (yr - 0.06, RAIL_H - 0.01), (yr - 0.035, RAIL_H + 0.012), (yr + 0.035, RAIL_H + 0.012),
           (yr + 0.06, RAIL_H - 0.01), (yr + 0.055, RAIL_H - 0.045)]
    N.loft_x(k, [(-0.5, cap), (0.5, cap)], 'teak', ink=False, caps=False)
    k.rb(-0.02, 0.02, yr - 0.04, yr + 0.04, RAIL_H - 0.06, RAIL_H - 0.04, 'brassD', ch=0.004, ink=False)
    if kind == 'ring':        # a lifebuoy in its bracket, its line coiled under
        k.rb(0.18, 0.32, yr - 0.02, yr + 0.02, 0.2, RAIL_H - 0.05, 'hullW', ch=0.008, ink=False)
        lifebuoy(k, 0.25, yr - 0.1, 0.72, s=0.85)
        X.ring(k, 0.25, yr - 0.12, 0.03, 0.12, 0.014, 'fabW', seg=10, tseg=3)
        X.ring(k, 0.25, yr - 0.12, 0.055, 0.11, 0.014, 'fabW', seg=10, tseg=3)
    elif kind == 'lamp':      # a deck light standard
        k.lathe([(0.06, 0.0), (0.06, 0.03), (0.035, 0.05), (0.03, 1.55), (0.04, 1.58)], 'hullW', seg=10, x=0.3, y=yr - 0.02, z=0.0)
        k.lathe([(0.0, 0.0), (0.08, 0.0), (0.11, 0.06), (0.09, 0.2), (0.0, 0.22)], 'glass', seg=10, x=0.3, y=yr - 0.02, z=1.58, ink=False)
        k.lathe([(0.12, 0.0), (0.13, 0.02), (0.05, 0.08), (0.0, 0.09)], 'navy', seg=10, x=0.3, y=yr - 0.02, z=1.78)
    elif kind == 'scope':     # a coin-operated binocular viewer on its pedestal
        k.lathe([(0.16, 0.0), (0.16, 0.03), (0.08, 0.06), (0.06, 0.9), (0.09, 0.98)], 'navy', seg=12, x=0.18, y=yr - 0.28, z=0.0)
        k.rbr(0.18, yr - 0.28, 1.12, 0.36, 0.2, 0.22, 'steel', rot=(-12, 0, 0), ch=0.05)
        for sx in (-1, 1):
            k.cylr(0.18 + sx * 0.08, yr - 0.4, 1.1, 0.055, 0.12, 'steelD', seg=10, rot=(90 - 12, 0, 0), ink=False)
            k.cylr(0.18 + sx * 0.08, yr - 0.155, 1.16, 0.035, 0.05, 'ink', seg=8, rot=(90 - 12, 0, 0), ink=False)
        k.rbr(0.18, yr - 0.38, 1.0, 0.08, 0.06, 0.12, 'gold', rot=(-12, 0, 0), ch=0.01, ink=False)
        k.col(0.0, 0.36, yr - 0.45, yr - 0.1, 0.0, 1.25)
    elif kind == 'sign':      # the muster-station sign on two posts
        for x in (-0.38, 0.38):
            k.cylr(x, yr - 0.08, 0.0, 0.02, 1.9, 'hullWD', seg=8)
        N.sign_board(k, -0.45, 0.45, 1.25, 1.85, yr - 0.1, 'fabW', 'leafD', 'MUSTER B', 'leafD', face=-1, d=0.02, screws='chrome', font='display',
                     shadow=None, maxw=0.55)
        exit_icon(k, -0.3, 1.55, yr - 0.135, 0.09)
    elif kind == 'davit':     # the foot of a gravity davit: its cradle, the arm rising and swung out over the boat
        k.rb(-0.3, 0.3, yr - 0.08, 0.4, 0.0, 0.35, 'hullWD', ch=0.04)
        k.rb(-0.22, 0.22, 0.2, 0.55, 0.35, 1.5, 'hullW', ch=0.03)
        k.tube([(0.0, 0.35, 1.4), (0.0, 0.7, 2.6), (0.0, 1.5, 3.4), (0.0, 2.2, 3.5)], 0.11, 'hullW', seg=8)
        k.cylr(0.0, 2.2, 3.3, 0.16, 0.14, 'steelD', seg=12, rot=(0, 90, 0), ch=0.01)
        for sx in (-0.12, 0.12):
            k.tube([(sx, 0.25, 1.45), (sx, 0.3, 0.38)], 0.025, 'steel', seg=6, ink=False)
        k.tube([(0.0, 2.2, 3.2), (0.0, 2.2, 1.0)], 0.012, 'steelD', seg=4, ink=False)
        wheel(k, 0.0, yr - 0.1, 0.9, 0.16, 'pipeR', face='y-')
        k.tube([(0.0, yr - 0.08, 0.9), (0.0, 0.2, 0.9)], 0.02, 'steel', seg=6, ink=False)
        k.text('BOAT 4', 0.08, 0.0, yr - 0.085, 0.15, 'navy', face='y-', font='display', maxw=0.4)
    k.col(-0.5, 0.5, yr - 0.08, 0.5, 0.0, RAIL_H + 0.02)
    k.finish(name, ao=ao)


# ================================================================ the superstructure fronts (12 m)
def _front_common(k, rnd, kind):
    """everything a front slice shares above the lido level: deck 1 balcony (cantilevered, teak and glass rail),
    the cabin windows of deck 2 under an eyebrow, deck 3's glazing, the top deck's rail, fascia bands"""
    # plating behind (the wall is 0.5 m thick), fascia bands at each deck edge
    k.rb(-0.5, 0.5, FR + 0.02, 0.5, DECK, 12.0, 'hullW', ch=0.0, ink=False)
    for z in (DECK, 2 * DECK, 3 * DECK):
        M.bandx(k, [(z - 0.25, 0.0), (z - 0.22, 0.03), (z + 0.05, 0.03), (z + 0.07, 0.0)], -0.5, 0.5, 'hullWD', yf=FR + 0.02, caps=(False, False), ink=False)
    # deck 1 balcony: a 1.1 m cantilevered deck, its teak floor, the glass balustrade with a teak handrail
    z1 = DECK
    k.rb(-0.5, 0.5, FR - 1.1, FR + 0.03, z1 - 0.16, z1 + 0.02, 'hullW', ch=0.0, ink=False)
    k.rb(-0.5, 0.5, FR - 1.1, FR - 1.06, z1 - 0.2, z1 - 0.14, 'navy', ch=0.0, ink=False)
    k.rb(-0.5, 0.5, FR - 1.05, FR + 0.02, z1 + 0.02, z1 + 0.032, 'teak', ch=0.0, ink=False)
    k.rb(-0.49, 0.49, FR - 1.07, FR - 1.05, z1 + 0.06, z1 + 1.0, 'glass', ch=0.0, ink=False)
    k.rb(-0.03, 0.03, FR - 1.09, FR - 1.03, z1 + 0.02, z1 + 1.02, 'steel', ch=0.008, ink=False)
    N.loft_x(k, [(-0.5, [(FR - 1.11, z1 + 1.0), (FR - 1.1, z1 + 1.05), (FR - 1.03, z1 + 1.05), (FR - 1.02, z1 + 1.0)]),
                 (0.5, [(FR - 1.11, z1 + 1.0), (FR - 1.1, z1 + 1.05), (FR - 1.03, z1 + 1.05), (FR - 1.02, z1 + 1.0)])], 'teak', ink=False, caps=False)
    # behind the balcony: a cabin's sliding door (dark glass in a white frame)
    k.rb(-0.42, 0.42, FR + 0.005, FR + 0.03, z1 + 0.08, z1 + 2.25, 'glassD', ch=0.0, ink=False)
    N.frame_bars(k, -0.42, 0.42, z1 + 0.08, z1 + 2.25, FR + 0.005, 0.04, 0.03, 'hullW')
    k.rb(-0.01, 0.01, FR - 0.03, FR + 0.005, z1 + 0.1, z1 + 2.22, 'hullW', ch=0.0, ink=False)
    if kind % 3 == 1:     # a deck chair and a little table on the balcony
        k.rb(-0.3, 0.1, FR - 0.8, FR - 0.35, z1 + 0.35, z1 + 0.4, 'teakL', ch=0.01, ink=False)
        k.rbr(-0.1, FR - 0.3, z1 + 0.65, 0.4, 0.04, 0.5, 'teakL', rot=(15, 0, 0), ch=0.008, ink=False)
        for (x, y) in ((-0.27, FR - 0.78), (0.07, FR - 0.78), (-0.27, FR - 0.38), (0.07, FR - 0.38)):
            k.cylr(x, y, z1 + 0.03, 0.012, 0.33, 'teakD', seg=5, ink=False)
        k.lathe([(0.12, 0.0), (0.12, 0.02), (0.02, 0.03), (0.02, 0.5), (0.16, 0.52), (0.16, 0.55), (0.0, 0.55)], 'chrome', seg=10, x=0.3, y=FR - 0.6, z=z1 + 0.03,
                ink=False)
    # deck 2: a cabin window under its eyebrow
    z2 = 2 * DECK
    k.rb(-0.36, 0.36, FR - 0.005, FR + 0.03, z2 + 0.75, z2 + 2.0, 'glassD', ch=0.0, ink=False)
    N.frame_bars(k, -0.36, 0.36, z2 + 0.75, z2 + 2.0, FR + 0.02, 0.035, 0.03, 'hullWD')
    k.prism([(FR + 0.02, z2 + 2.15), (FR - 0.35, z2 + 2.3), (FR - 0.35, z2 + 2.36), (FR + 0.02, z2 + 2.3)], -0.5, 0.5, 'hullW', ink=False)
    if kind % 2:
        porthole(k, 0.0, z2 + 0.4, FR + 0.02, 0.12, 'chrome', 'glassD')
    # deck 3: a band of tall lounge glass, the top deck's rail on the roof edge
    z3 = 3 * DECK
    k.rb(-0.5, 0.5, FR - 0.01, FR + 0.03, z3 + 0.3, z3 + 2.4, 'glass', ch=0.0, ink=False)
    k.rb(-0.03, 0.03, FR - 0.05, FR - 0.005, z3 + 0.3, z3 + 2.4, 'hullWD', ch=0.006, ink=False)
    k.rb(-0.5, 0.5, FR - 0.08, FR + 0.02, 11.9, 12.05, 'hullWD', ch=0.0, ink=False)
    for zz in (12.5, 12.9):
        rod_x(k, -0.5, 0.5, FR - 0.02, zz, 0.014, 'chrome', seg=6)
    k.cylr(0.0, FR - 0.02, 12.0, 0.02, 1.0, 'hullW', seg=6)


def front(k, name, ao, kind, seed):
    """1 m of a superstructure front 12 m high: the lido level (window, door, sign, pier) and the decks above"""
    k.begin()
    rnd = random.Random(seed)
    _front_common(k, rnd, seed)
    # the lido level: a plinth, kick strip, then the slice's own element
    k.rb(-0.5, 0.5, FR, FR + 0.03, 0.0, 0.18, 'hullWD', ch=0.0, ink=False)
    if kind in ('winA', 'winB', 'winC'):
        k.rb(-0.5, 0.5, FR + 0.02, 0.5, 0.18, DECK, 'hullW', ch=0.0, ink=False)
        k.rb(-0.44, 0.44, FR + 0.06, FR + 0.09, 0.3, 2.75, 'glass', ch=0.0, ink=False)
        N.frame_bars(k, -0.44, 0.44, 0.3, 2.75, FR + 0.02, 0.06, 0.05, 'hullW')
        k.rb(-0.44, 0.44, FR - 0.03, FR + 0.06, 2.0, 2.06, 'hullW', ch=0.006, ink=False)
        # inside (seen through the glass): the buffet's furniture
        if kind == 'winA':
            k.lathe([(0.25, 0.0), (0.25, 0.03), (0.04, 0.05), (0.04, 0.7), (0.3, 0.72), (0.3, 0.76), (0.0, 0.76)], 'teakD', seg=10, x=0.0, y=FR + 0.55,
                    z=0.18, ink=False)
            for sx in (-0.3, 0.3):
                k.rb(sx - 0.15, sx + 0.15, FR + 0.3, FR + 0.6, 0.6, 0.65, 'fabB', ch=0.01, ink=False)
                k.rb(sx - 0.15, sx + 0.15, FR + 0.55, FR + 0.62, 0.65, 1.1, 'fabB', ch=0.01, ink=False)
        elif kind == 'winB':
            for i in range(4):          # a gathered curtain on its rail
                x = -0.4 + i * 0.1
                k.cylr(x, FR + 0.16, 0.4, 0.05, 2.25, 'fabW' if i % 2 else 'fabY', seg=6, ink=False)
            k.cylr(-0.42, FR + 0.16, 2.66, 0.012, 0.0001 + 0.84, 'brass', seg=6, rot=(0, 90, 0), ink=False)
            k.lathe([(0.06, 0.0), (0.03, 0.4), (0.12, 0.42), (0.16, 0.6), (0.0, 0.62)], 'brass', seg=10, x=0.25, y=FR + 0.4, z=0.18, ink=False)
        else:                         # a menu board on an easel outside the window
            for (x, y2) in ((-0.25, FR - 0.35), (0.25, FR - 0.35)):
                k.tube([(x, y2, 0.0), (x * 0.6, FR - 0.18, 1.5)], 0.016, 'teakD', seg=6)
            k.tube([(0.0, FR - 0.05, 0.0), (0.0, FR - 0.16, 1.48)], 0.014, 'teakD', seg=6, ink=False)
            k.rbr(0.0, FR - 0.3, 1.05, 0.62, 0.03, 0.8, 'ink', rot=(-8, 0, 0), ch=0.008)
            k.push(0.0, FR - 0.32, 0, z=1.05)
            k.text('TODAY', 0.11, 0.0, -0.002, 0.18, 'fabW', face='y-', font='display', maxw=0.5)
            for i, w in enumerate(('FISH', 'PASTA')):
                k.text(w, 0.045, -0.22, -0.002, 0.08 - i * 0.075, 'fabY' if i % 2 else 'fabW', face='y-', font='cond', align='l', maxw=0.44)
            k.pop()
            k.col(-0.32, 0.32, FR - 0.45, FR - 0.08, 0.0, 1.5)
    elif kind in ('doorL', 'doorR'):
        s = -1 if kind == 'doorL' else 1
        k.rb(-0.5, 0.5, FR + 0.02, 0.5, 2.5, DECK, 'hullW', ch=0.0, ink=False)
        k.rb(-0.5, 0.5, FR + 0.6, 0.5, 0.0, 2.5, 'tileW', ch=0.0, ink=False)
        # the sliding leaf (half open) and the fixed jamb, a push bar, a canopy over the pair
        xo = s * 0.18
        k.rb(xo - 0.4, xo + 0.4, FR + 0.12, FR + 0.16, 0.05, 2.4, 'glass', ch=0.0, ink=False)
        N.frame_bars(k, xo - 0.4, xo + 0.4, 0.05, 2.4, FR + 0.12, 0.035, 0.03, 'chrome')
        jx0, jx1 = sorted((s * 0.44, s * 0.5))
        k.rb(jx0, jx1, FR - 0.02, FR + 0.6, 0.0, 2.5, 'hullWD', ch=0.006)
        k.rb(-0.5, 0.5, FR - 0.02, FR + 0.6, 2.4, 2.5, 'hullWD', ch=0.006)
        k.prism([(FR + 0.02, 2.7), (FR - 0.9, 2.75), (FR - 0.9, 2.83), (FR + 0.02, 2.9)], -0.5, 0.5, 'navy')
        k.rb(-0.5, 0.5, FR - 0.92, FR - 0.86, 2.68, 2.82, 'gold', ch=0.0, ink=False)
        k.rb(-0.3, 0.3, FR + 0.05, FR + 0.1, 0.0, 0.01 + 0.004, 'rubber', ch=0.0, ink=False)
        k.rb(-0.5, 0.5, FR - 0.6, FR + 0.6, 0.0, 0.016, 'rubber', ch=0.004, ink=False)
        if kind == 'doorL':
            k.text('LIDO', 0.12, 0.5, FR - 0.925, 2.7, 'navy', face='y-', font='display', maxw=0.8)
        k.col(-0.5, 0.5, FR + 0.12, 0.5, 0.0, DECK)
    elif kind == 'pier':
        k.rb(-0.5, 0.5, FR + 0.02, 0.5, 0.18, DECK, 'hullW', ch=0.0, ink=False)
        k.rb(-0.42, 0.42, FR - 0.06, FR + 0.03, 0.18, 2.9, 'hullWD', ch=0.02)
        lifebuoy(k, 0.0, FR - 0.08, 1.75)
        k.rb(-0.12, 0.12, FR - 0.075, FR - 0.06, 1.25, 1.3, 'steel', ch=0.002, ink=False)
        # a fire-hose cabinet with its glass door and the red reel inside
        k.rb(-0.3, 0.3, FR - 0.2, FR - 0.06, 0.35, 1.05, 'pipeR', ch=0.015)
        k.rb(-0.26, 0.26, FR - 0.215, FR - 0.19, 0.4, 1.0, 'glass', ch=0.0, ink=False)
        X.ring(k, 0.0, FR - 0.13, 0.7, 0.18, 0.04, 'pipeR', seg=14, tseg=4, rot=(90, 0, 0))
        k.text('FIRE HOSE', 0.05, 0.0, FR - 0.22, 0.92, 'fabW', face='y-', font='cond', maxw=0.4)
        deck_lamp(k, 0.0, FR - 0.06, 2.55)
    elif kind.startswith('sign'):
        i = int(kind[-1])
        k.rb(-0.5, 0.5, FR + 0.02, 0.5, 0.18, DECK, 'hullW', ch=0.0, ink=False)
        k.rb(-0.44, 0.44, FR + 0.06, FR + 0.09, 0.3, 1.9, 'glass', ch=0.0, ink=False)
        N.frame_bars(k, -0.44, 0.44, 0.3, 1.9, FR + 0.02, 0.06, 0.05, 'hullW')
        # the sign board across three slices: navy with a gold rule, the name, a palm and a sun drawn on it
        y = FR - 0.12
        k.rb(-0.5, 0.5, y, FR + 0.02, 2.0, 2.85, 'navy', ch=0.0, ink=False)
        for zz in (2.04, 2.8):
            k.rb(-0.5, 0.5, y - 0.006, y + 0.002, zz - 0.012, zz + 0.012, 'gold', ch=0.0, ink=False)
        xc = (1 - i) * 1.0
        ib_text.draw(k, 'LIDO MARKET', xc + 0.25, y - 0.008, 2.17, 0.5, 'fabW', face='y-', font='display', maxw=2.1, clip=(-0.5 - (xc + 0.25), 0.5 - (xc + 0.25)))
        if i == 0:
            N.drawing(k, [{'pts': N.circle(-0.22, 2.55, 0.17, n=14), 'c': 'fabY', 'hi': 'fabW'},
                          {'polys': [[(-0.26 + 0.07 * q, 2.38 - 0.02 * q), (-0.22 + 0.07 * q, 2.38 - 0.02 * q), (-0.3 + 0.06 * q, 2.62), (-0.33 + 0.06 * q, 2.62)]
                                     for q in range(1)], 'c': 'trunk'}], y - 0.008)
            k.text('SERVING ALL DAY', 0.06, 0.15, y - 0.009, 2.08, 'gold', face='y-', font='cond', maxw=0.6)
    k.col(-0.5, 0.5, FR, 0.5, 0.0, 12.0)
    k.finish(name, ao=ao)


FRONTS = [('Fa_WinA', 'winA'), ('Fa_WinC', 'winC'), ('Fa_DoorL', 'doorL'), ('Fa_DoorR', 'doorR'), ('Fa_Pier', 'pier'),
          ('Fa_Sign0', 'sign0'), ('Fa_Sign1', 'sign1'), ('Fa_Sign2', 'sign2')]


def corner_deck(k, ao):
    """where a rail meets a superstructure front: the front's plated end filling the cell to 12 m, flush with the
    front's plane, its seams and fascia lines laid flush (the corner serves all four corners turned, so nothing on it
    stands out toward its neighbours); the margin board under it"""
    k.begin()
    k.rb(-0.5, 0.5, -0.5, 0.5, -0.08, 0.012, 'teakD', ch=0.0, ink=False)
    k.rb(-0.5, 0.5, -0.5, 0.5, 0.0, 12.0, 'hullW', ch=0.0)
    for z in (DECK, 2 * DECK, 3 * DECK):
        for (a, b, c_, d) in ((-0.45, 0.45, -0.504, -0.49), (0.49, 0.504, -0.45, 0.45), (-0.45, 0.45, 0.49, 0.504), (-0.504, -0.49, -0.45, 0.45)):
            k.rb(a, b, c_, d, z - 0.2, z - 0.05, 'hullWD', ch=0.0, ink=False)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, 12.0)
    k.finish('Corner_Deck', ao=ao)


# ================================================================ below decks: atrium walls
ATH = 12.0
GAL = 4.5


def _marble_wall(k, z0, z1):
    k.rb(-0.5, 0.5, FR + 0.02, 0.5, z0, z1, 'marble', ch=0.0, ink=False)


def _cove(k, z):
    """the cove cornice with its hidden warm light strip (a glowing lamp face in a fixture channel)"""
    M.bandx(k, [(z - 0.3, 0.0), (z - 0.28, 0.05), (z - 0.12, 0.08), (z - 0.1, 0.22), (z, 0.24)], -0.5, 0.5, 'marble', yf=FR + 0.02, caps=(False, False), ink=False)
    k.rb(-0.5, 0.5, FR - 0.2, FR - 0.17, z - 0.09, z - 0.04, 'lampW', ch=0.0, ink=False)


def at_plain(k, ao):
    """At_Plain: the atrium wall beside a corner: marble the full height with flush mahogany panels and brass lines
    inlaid (nothing standing out to cross the corner's other wall)"""
    k.begin()
    _marble_wall(k, 0.0, ATH)
    k.rb(-0.5, 0.5, FR, FR + 0.02, 0.0, 4.2, 'wood', ch=0.0, ink=False)
    for z in (0.2, 4.2, 8.95, 11.4):
        k.rb(-0.45, 0.45, FR - 0.004, FR + 0.01, z - 0.04, z + 0.04, 'brass', ch=0.0, ink=False)
    k.rb(-0.35, 0.35, FR - 0.004, FR + 0.01, 5.0, 8.5, 'marbleD', ch=0.0, ink=False)
    k.col(-0.5, 0.5, FR, 0.5, 0.0, ATH)
    k.finish('At_Plain', ao=ao)


def shop(k, name, ao, part, up=False):
    """1 m of a shop front (three slices: L, M with the door, R): a marble surround, the shop window with its goods,
    the fascia with the shop's name; up=True: the gallery storey's shop (4.5 - 9 m) and the wall to the deckhead"""
    k.begin()
    z0 = GAL + 0.05 if up else 0.0
    zt = z0 + 4.2 if up else GAL - 0.45
    shopname = 'COSTA BELLA' if up else 'MAR & SOL'
    if up:
        _marble_wall(k, z0, ATH)
        _cove(k, 11.6)
        k.rb(-0.5, 0.5, FR - 0.03, FR + 0.03, 9.2, 9.3, 'brass', ch=0.0, ink=False)
        for i in range(2):
            x = -0.25 + 0.5 * i
            k.rb(x - 0.2, x + 0.2, FR - 0.02, FR + 0.03, 9.6, 11.2, 'marbleD', ch=0.006, ink=False)
    else:
        _marble_wall(k, 0.0, GAL)
    k.rb(-0.5, 0.5, FR - 0.04, FR + 0.03, z0, z0 + 0.15, 'marbleD', ch=0.0, ink=False)
    # the window bay
    wx0, wx1 = (-0.5, 0.5)
    ftop = zt - 0.7
    if part == 'M':      # the door: glass, brass push bars, a mat
        k.rb(-0.42, 0.42, FR + 0.25, FR + 0.28, z0 + 0.02, ftop - 0.05, 'glass', ch=0.0, ink=False)
        N.frame_bars(k, -0.42, 0.42, z0 + 0.02, ftop - 0.05, FR + 0.25, 0.035, 0.03, 'brass')
        k.tube([(-0.08, FR + 0.2, z0 + 0.6), (-0.08, FR + 0.2, z0 + 1.6)], 0.014, 'brass', seg=6, ink=False)
        k.tube([(0.08, FR + 0.2, z0 + 0.6), (0.08, FR + 0.2, z0 + 1.6)], 0.014, 'brass', seg=6, ink=False)
        k.rb(-0.45, 0.45, FR - 0.2, FR + 0.25, z0 + 0.005, z0 + 0.02, 'carpetR', ch=0.004, ink=False)
        k.rb(-0.5, -0.42, FR + 0.03, FR + 0.3, z0, ftop, 'marble', ch=0.0, ink=False)
        k.rb(0.42, 0.5, FR + 0.03, FR + 0.3, z0, ftop, 'marble', ch=0.0, ink=False)
    else:
        k.rb(wx0, wx1, FR + 0.4, FR + 0.43, z0 + 0.15, ftop - 0.05, 'glass', ch=0.0, ink=False)
        k.rb(wx0, wx1, FR + 0.03, FR + 0.45, z0 + 0.15, z0 + 0.6, 'wood', ch=0.01)
        k.rb(wx0, wx1, FR + 0.03, FR + 0.4, z0 + 0.6, z0 + 0.63, 'marble', ch=0.004, ink=False)
        rnd = random.Random(hash(name) & 0xffff)
        if up:     # resort wear on a rail: shirts and dresses, a straw hat
            k.tube([(-0.45, FR + 0.25, z0 + 1.9), (0.45, FR + 0.25, z0 + 1.9)], 0.01, 'chrome', seg=5, ink=False)
            for i in range(5):
                x = -0.36 + i * 0.18
                c = rnd.choice(('fabS', 'fabB', 'fabY', 'fabW', 'coral'))
                k.lathe([(0.0, 0.0), (0.09, 0.02), (0.11, 0.35), (0.08, 0.7), (0.06, 0.72), (0.0, 0.74)], c, seg=6, x=x, y=FR + 0.25, z=z0 + 1.12,
                        sy=0.35, ink=False)
                k.tube([(x, FR + 0.25, z0 + 1.86), (x, FR + 0.25, z0 + 1.9)], 0.006, 'chrome', seg=3, ink=False)
            k.lathe([(0.0, 0.0), (0.2, 0.0), (0.2, 0.012), (0.1, 0.03), (0.09, 0.11), (0.0, 0.12)], 'sand', seg=12, x=0.1, y=FR + 0.2, z=z0 + 0.63, ink=False)
        else:      # jewellery and perfume on tiered stands, a mirror
            for i, x in enumerate((-0.3, 0.0, 0.3)):
                k.lathe([(0.1, 0.0), (0.1, 0.02), (0.03, 0.04), (0.03, 0.2 + 0.1 * i), (0.09, 0.22 + 0.1 * i), (0.0, 0.23 + 0.1 * i)], 'brass', seg=8, x=x,
                        y=FR + 0.22, z=z0 + 0.63, ink=False)
                zt2 = z0 + 0.86 + 0.1 * i
                if part == 'L':
                    X.ring(k, x, FR + 0.22, zt2 + 0.05, 0.05, 0.008, 'gold', seg=10, tseg=3, rot=(90, 0, 0))
                    k.sph(x, FR + 0.215, zt2 + 0.0, 0.016, 'coral', seg=(6, 4), ink=False)
                else:
                    k.lathe([(0.0, 0.0), (0.04, 0.0), (0.045, 0.07), (0.02, 0.09), (0.012, 0.12), (0.0, 0.125)],
                            ('pool', 'coral', 'gold')[i], seg=8, x=x, y=FR + 0.22, z=zt2 - 0.0, ink=False)
        N.frame_bars(k, -0.5 + 0.02, 0.5 - 0.02, z0 + 0.63, ftop - 0.05, FR + 0.4, 0.02, 0.025, 'brass')
    # the fascia: a wooden board with the shop's name in gold, lit from under its brass cornice
    k.rb(-0.5, 0.5, FR - 0.08, FR + 0.03, ftop, zt, 'woodD', ch=0.0, ink=False)
    k.rb(-0.5, 0.5, FR - 0.12, FR - 0.06, zt - 0.06, zt, 'brass', ch=0.0, ink=False)
    xc = {'L': 1.0, 'M': 0.0, 'R': -1.0}[part]
    ib_text.draw(k, shopname, xc, FR - 0.085, ftop + 0.16, 0.36, 'gold', face='y-', font='serif', maxw=2.5, clip=(-0.5 - xc, 0.5 - xc))
    if not up:      # under the gallery: the soffit's downlight
        k.cylr(0.0, FR - 0.6, GAL - 0.42, 0.07, 0.03, 'brass', seg=10, ink=False)
        k.cylr(0.0, FR - 0.6, GAL - 0.425, 0.05, 0.006, 'lampW', seg=10, ink=False)
        k.rb(-0.5, 0.5, FR - 0.002, FR + 0.03, GAL - 0.45, GAL, 'marble', ch=0.0, ink=False)
    k.col(-0.5, 0.5, FR + (0.25 if part == 'M' else 0.03), 0.5, z0, ATH if up else GAL)
    k.finish(name, ao=ao)


def at_pier(k, ao):
    """a marble pilaster the full 12 m: a fluted shaft with a brass base and capital, sconces on both storeys"""
    k.begin()
    _marble_wall(k, 0.0, ATH)
    _cove(k, 11.6)
    k.rb(-0.32, 0.32, FR - 0.12, FR + 0.03, 0.0, 0.3, 'marbleD', ch=0.02)
    k.rb(-0.28, 0.28, FR - 0.1, FR + 0.03, 0.3, 11.0, 'marble', ch=0.02)
    for x in (-0.18, -0.06, 0.06, 0.18):
        k.rb(x - 0.018, x + 0.018, FR - 0.104, FR - 0.095, 0.5, 10.8, 'marbleD', ch=0.0, ink=False)
    for z in (4.0, 11.0):
        k.rb(-0.34, 0.34, FR - 0.15, FR + 0.03, z, z + 0.2, 'brass', ch=0.02)
    for z in (2.4, 7.0):     # a sconce: a brass backplate, an arm and a frosted glass shade with its lamp
        k.rb(-0.06, 0.06, FR - 0.115, FR - 0.1, z - 0.15, z + 0.15, 'brass', ch=0.004, ink=False)
        k.tube([(0.0, FR - 0.11, z), (0.0, FR - 0.3, z + 0.05), (0.0, FR - 0.3, z + 0.12)], 0.012, 'brass', seg=6, ink=False)
        k.lathe([(0.03, 0.0), (0.09, 0.02), (0.11, 0.16), (0.08, 0.2), (0.05, 0.2)], 'lampW', seg=10, x=0.0, y=FR - 0.3, z=z + 0.1, ink=False, caps=False)
        k.lathe([(0.03, 0.0), (0.06, 0.02), (0.0, 0.03)], 'brass', seg=10, x=0.0, y=FR - 0.3, z=z + 0.08, ink=False)
    k.col(-0.5, 0.5, FR - 0.12, 0.5, 0.0, ATH)
    k.finish('At_Pier', ao=ao)


def _painting(kind):
    """the illustration of a framed painting (parts in 0..1 picture units for nm58_kit.poster)"""
    if kind == 0:     # a liner at sea at sunset
        return [{'pts': [(0, 0), (1, 0), (1, 0.45), (0, 0.45)], 'c': 'seaD', 'ink': False},
                {'pts': [(0, 0.45), (1, 0.45), (1, 1), (0, 1)], 'c': 'fabY', 'ink': False},
                {'pts': N.circle(0.7, 0.55, 0.13, n=14), 'c': 'coral', 'hi': 'fabY'},
                {'pts': [(0.12, 0.3), (0.8, 0.3), (0.72, 0.18), (0.18, 0.18)], 'c': 'navy'},
                {'pts': [(0.2, 0.3), (0.65, 0.3), (0.62, 0.42), (0.26, 0.42)], 'c': 'fabW', 'sh': 'hullWD'},
                {'pts': [(0.42, 0.42), (0.52, 0.42), (0.5, 0.56), (0.44, 0.56)], 'c': 'coral'},
                {'polys': [[(0.0, 0.12), (1.0, 0.12), (1.0, 0.14), (0.0, 0.14)], [(0.1, 0.05), (0.9, 0.05), (0.9, 0.065), (0.1, 0.065)]], 'c': 'foam', 'ink': False}]
    if kind == 1:     # a tropical bay: palms, an island, a sailboat
        return [{'pts': [(0, 0), (1, 0), (1, 0.4), (0, 0.4)], 'c': 'pool', 'ink': False},
                {'pts': [(0, 0.4), (1, 0.4), (1, 1), (0, 1)], 'c': 'glass', 'ink': False},
                {'pts': [(0.45, 0.4), (0.62, 0.62), (0.75, 0.55), (0.95, 0.4)], 'c': 'far2', 'sh': 'leafD'},
                {'pts': [(0.0, 0.0), (0.4, 0.0), (0.3, 0.15), (0.0, 0.2)], 'c': 'sand'},
                {'pts': [(0.12, 0.15), (0.16, 0.15), (0.22, 0.75), (0.19, 0.76)], 'c': 'trunk'},
                {'polys': [[(0.2, 0.75), (0.42, 0.7), (0.38, 0.66)], [(0.2, 0.75), (0.02, 0.68), (0.06, 0.64)], [(0.2, 0.76), (0.32, 0.9), (0.27, 0.9)],
                           [(0.2, 0.76), (0.06, 0.88), (0.04, 0.84)]], 'c': 'leaf'},
                {'pts': [(0.62, 0.22), (0.62, 0.42), (0.74, 0.24)], 'c': 'fabW'},
                {'pts': [(0.56, 0.2), (0.78, 0.2), (0.74, 0.15), (0.6, 0.15)], 'c': 'coral'}]
    return [{'pts': [(0, 0), (1, 0), (1, 1), (0, 1)], 'c': 'navy', 'ink': False},          # the line's star in a compass
            {'pts': N.circle(0.5, 0.5, 0.38, n=20), 'c': 'gold', 'hi': 'fabY'},
            {'pts': N.circle(0.5, 0.5, 0.32, n=20), 'c': 'navyD'},
            {'pts': [(0.5 + math.cos(math.pi / 2 + i * math.pi / 5) * (0.28 if i % 2 == 0 else 0.11),
                      0.5 + math.sin(math.pi / 2 + i * math.pi / 5) * (0.28 if i % 2 == 0 else 0.11)) for i in range(10)], 'c': 'coral', 'hi': 'fabS'}]


def at_wall(k, name, ao, kind):
    """1 m of the atrium's panelled walls: mahogany panels with brass beads up to 4.5 m, a framed painting or the
    ship's bell or a mirror, marble above with the cove light"""
    k.begin()
    _marble_wall(k, 0.0, ATH)
    _cove(k, 11.6)
    k.rb(-0.5, 0.5, FR - 0.03, FR + 0.03, 0.0, 0.2, 'woodD', ch=0.0, ink=False)
    k.rb(-0.5, 0.5, FR - 0.02, FR + 0.03, 0.2, 4.2, 'wood', ch=0.0, ink=False)
    for (z0, z1) in ((0.3, 1.0), (1.15, 4.05)):
        N.frame_bars(k, -0.4, 0.4, z0, z1, FR - 0.02, 0.025, 0.015, 'woodD')
    k.rb(-0.5, 0.5, FR - 0.06, FR + 0.03, 4.2, 4.32, 'brass', ch=0.0, ink=False)
    M.bandx(k, [(1.05, 0.0), (1.07, 0.03), (1.11, 0.03)], -0.5, 0.5, 'brass', yf=FR - 0.02, caps=(False, False), ink=False)
    if kind in (0, 1, 2):
        X.poster(k, -0.38, 0.38, 1.6, 2.6, FR - 0.03, 'gold', 'fabW', _painting(kind), face=-1, t=0.05)
        k.cylr(0.0, FR - 0.15, 2.75, 0.03, 0.04, 'brass', seg=8, rot=(90, 0, 0), ink=False)
        k.lathe([(0.02, 0.0), (0.05, 0.03), (0.06, 0.1), (0.0, 0.12)], 'lampW', seg=8, x=0.0, y=FR - 0.22, z=2.72, rot=(-60, 0, 0), ink=False)
    elif kind == 3:            # the ship's bell on its bracket, with the ship's name
        k.tube([(0.0, FR - 0.02, 2.35), (0.0, FR - 0.3, 2.35)], 0.025, 'brassD', seg=8)
        k.lathe([(0.0, 0.0), (0.16, 0.0), (0.17, 0.02), (0.13, 0.08), (0.1, 0.25), (0.06, 0.32), (0.0, 0.33)], 'brass', seg=16, x=0.0, y=FR - 0.3, z=1.98)
        k.sph(0.0, FR - 0.3, 1.94, 0.03, 'brassD', seg=(6, 4), ink=False)
        k.rope((0.0, FR - 0.3, 1.94), (0.12, FR - 0.33, 1.5), 0.02, 0.01, 'fabW', n=5, seg=4)
    else:                      # a bevelled mirror with a brass frame and a console table under it
        k.rb(-0.32, 0.32, FR - 0.045, FR - 0.02, 1.5, 3.0, 'chrome', ch=0.0, ink=False)
        N.frame_bars(k, -0.32, 0.32, 1.5, 3.0, FR - 0.02, 0.04, 0.03, 'gold')
        k.rb(-0.4, 0.4, FR - 0.4, FR - 0.02, 0.82, 0.88, 'marble', ch=0.012)
        for x in (-0.33, 0.33):
            k.lathe([(0.025, 0.0), (0.035, 0.1), (0.02, 0.5), (0.03, 0.8)], 'brass', seg=8, x=x, y=FR - 0.3, z=0.02, ink=False)
        k.lathe([(0.05, 0.0), (0.08, 0.1), (0.06, 0.2), (0.03, 0.25), (0.04, 0.28)], 'tileB', seg=10, x=0.15, y=FR - 0.22, z=0.88, ink=False)
        for i in range(5):
            a = i / 5 * 2 * math.pi
            k.sph(0.15 + math.cos(a) * 0.06, FR - 0.22 + math.sin(a) * 0.06, 1.2 + 0.04 * (i % 2), 0.05, 'coral' if i % 2 else 'fabW', seg=(6, 4), ink=False)
        k.col(-0.42, 0.42, FR - 0.42, 0.5, 0.0, 1.0)
    # upper storey: marble pilasters and a brass rail at the gallery's height
    for x in (-0.3, 0.3):
        k.rb(x - 0.08, x + 0.08, FR - 0.04, FR + 0.03, 4.5, 11.0, 'marbleD', ch=0.01)
    k.rb(-0.5, 0.5, FR - 0.06, FR + 0.03, 8.9, 9.0, 'brass', ch=0.0, ink=False)
    k.col(-0.5, 0.5, FR - 0.03, 0.5, 0.0, ATH)
    k.finish(name, ao=ao)


def door(k, name, ao, part, side):
    """the crew door between the atrium and the engine room, three slices (L, M, R along the module's own X) 12 m high:
    side 'A' the atrium's face (a mahogany architrave with a brass bead, the CREW ONLY sign over it), side 'E' the
    engine room's (a heavy green coaming, the two leaves of the watertight door swung open into the room with their
    dogs, the signs). The opening is 2.4 m wide and 3 m high, centred on the M slice."""
    k.begin()
    OW, zt = 1.2, 3.0
    cx = {'L': 1.0, 'M': 0.0, 'R': -1.0}[part]     # the opening's centre in this slice's coordinates

    def clipx(a, b):
        return max(a, -0.5), min(b, 0.5)
    wall = 'marble' if side == 'A' else 'hullWD'
    k.rb(-0.5, 0.5, FR + 0.02, 0.5, zt, ATH, wall, ch=0.0, ink=False)
    for (a, b) in ((-0.5, cx - OW), (cx + OW, 0.5)):
        if b - a > 0.01:
            k.rb(a, b, FR + 0.02, 0.5, 0.0, zt, 'wood' if side == 'A' else 'hullWD', ch=0.0, ink=False)
            k.col(a, b, FR, 0.5, 0.0, zt)
    # the reveal: the opening's sides and head lined in the frame colour
    for (a, b, za, zb) in ((cx - OW, cx - OW + 0.04, 0.0, zt), (cx + OW - 0.04, cx + OW, 0.0, zt), (cx - OW, cx + OW, zt - 0.04, zt)):
        a2, b2 = clipx(a, b)
        if b2 - a2 > 0.005:
            k.rb(a2, b2, FR + 0.02, 0.5, za, zb, 'woodD' if side == 'A' else 'engGD', ch=0.0, ink=False)
    fr = 'woodD' if side == 'A' else 'engG'
    for (a, b, za, zb) in ((cx - OW - 0.18, cx - OW, 0.0, zt + 0.18), (cx + OW, cx + OW + 0.18, 0.0, zt + 0.18), (cx - OW, cx + OW, zt, zt + 0.18)):
        a2, b2 = clipx(a, b)
        if b2 - a2 > 0.005:
            k.rb(a2, b2, FR - (0.06 if side == 'A' else 0.12), FR + 0.03, za, zb, fr, ch=0.0 if side == 'A' else 0.02, ink=False)
    if side == 'A':
        _cove(k, 11.6)
        a2, b2 = clipx(cx - OW - 0.2, cx + OW + 0.2)
        k.rb(a2, b2, FR - 0.075, FR - 0.055, zt + 0.19, zt + 0.22, 'brass', ch=0.0, ink=False)
        if part == 'M':
            N.sign_board(k, -0.6, 0.6, zt + 0.4, zt + 0.8, FR - 0.02, 'fabW', 'brass', 'CREW ONLY', 'carpetR', face=-1, d=0.02, screws='brass',
                         font='display', shadow=None)
        for xx in (-0.3, 0.3):
            k.rb(xx - 0.08, xx + 0.08, FR - 0.04, FR + 0.03, 4.5, 11.0, 'marbleD', ch=0.01)
        k.rb(-0.5, 0.5, FR - 0.06, FR + 0.03, 8.9, 9.0, 'brass', ch=0.0, ink=False)
    else:
        if part in ('L', 'R'):     # a leaf swung open into the room, standing square to the bulkhead, its dogs and hinges
            x = cx + (OW + 0.08) * (-1 if part == 'L' else 1)
            if -0.5 < x < 0.5:
                k.rb(x - 0.05, x + 0.05, FR - 1.25, FR - 0.13, 0.05, zt - 0.05, 'engG', ch=0.02)
                for z in (0.5, 1.5, 2.5):
                    k.rbr(x + (0.08 if part == 'R' else -0.08), FR - 0.9, z, 0.05, 0.1, 0.05, 'steel', ch=0.008, ink=False)
                    k.cylr(x, FR - 0.15, z - 0.12, 0.035, 0.24, 'steelD', seg=8, ink=False)
                k.col(x - 0.06, x + 0.06, FR - 1.25, FR - 0.12, 0.0, zt)
        if part == 'M':
            N.sign_board(k, -0.7, 0.7, zt + 0.32, zt + 0.77, FR - 0.02, 'hazY', 'ink', 'KEEP SHUT', 'ink', face=-1, d=0.02, screws='steel',
                         font='cond', shadow=None)
        for z in (5.0, 8.0, 11.0):       # stringers on the bulkhead
            k.rb(-0.5, 0.5, FR - 0.15, FR + 0.03, z, z + 0.12, 'hullWD', ch=0.01)
    k.col(-0.5, 0.5, FR, 0.5, zt, ATH)
    k.finish(name, ao=ao)


# ================================================================ below decks: the engine room's bulkheads
def er_wall(k, name, ao, kind):
    """1 m of the engine room's side: a painted steel bulkhead with its frames and stiffeners, a pipe run along it at
    3.8 m and the deckhead beams above; kind: plain, pipes (a riser bundle with valves), panel (starter boxes), tray
    (cable trays and an extinguisher), sign (safety signs), lamp (a caged bulkhead lamp), hose (a fire station)"""
    k.begin()
    rnd = random.Random(hash(name) & 0xffff)
    k.rb(-0.5, 0.5, FR + 0.02, 0.5, 0.0, ATH, 'steel', ch=0.0, ink=False)     # (art pass: grey plating, not the white of the decks)
    k.rb(-0.5, 0.5, FR, FR + 0.03, 0.0, 1.2, 'engG', ch=0.0, ink=False)      # flush with the cell's face: modules
    k.rb(-0.5, 0.5, FR, FR + 0.025, 1.2, 1.26, 'engGD', ch=0.0, ink=False)   # meeting at a corner never overlap
    k.rb(-0.05, 0.05, FR - 0.18, FR + 0.03, 0.0, ATH, 'steelD', ch=0.01)          # the frame
    k.rb(-0.08, 0.08, FR - 0.2, FR - 0.17, 0.0, ATH, 'steelD', ch=0.006, ink=False)
    for z in ((4.6, 8.4) if kind != 'plain' else ()):
        k.rb(-0.5, 0.5, FR - 0.14, FR + 0.03, z, z + 0.1, 'steelD', ch=0.01)   # stringers (not on the plain slices by the corners)
    # a pipe run along the bulkhead at 3.8 m on brackets, an upper one at 7 m
    for (z, r, c) in ((3.8, 0.09, 'pipeB'), (3.45, 0.06, 'pipeY'), (7.0, 0.12, 'pipeR')):
        if kind != 'plain':
            rod_x(k, -0.499, 0.499, FR - 0.35, z, r, c, seg=10)
    if kind != 'plain':
        k.rb(-0.03, 0.03, FR - 0.45, FR + 0.03, 3.25, 3.32, 'steelD', ch=0.005, ink=False)
        k.rb(-0.03, 0.03, FR - 0.5, FR + 0.03, 6.82, 6.88, 'steelD', ch=0.005, ink=False)
    if kind == 'pipes':
        for i, (x, r, c) in enumerate(((-0.28, 0.07, 'pipeB'), (0.0, 0.09, 'pipeR'), (0.26, 0.06, 'pipeY'))):
            k.lathe([(r, 0.0), (r, 3.2)], c, seg=10, x=x, y=FR - 0.25 - 0.05 * i, z=0.25, caps=False, ink=False)
            for z in (0.25, 1.4, 3.3):
                k.cylr(x, FR - 0.25 - 0.05 * i, z - 0.03, r + 0.035, 0.06, 'steel', seg=10, ink=False)
            wheel(k, x, FR - 0.25 - 0.05 * i - r - 0.12, 1.05 + 0.15 * i, 0.12, 'pipeR' if c != 'pipeR' else 'pipeY', face='y-')
            k.cylr(x, FR - 0.25 - 0.05 * i - r, 1.05 + 0.15 * i, 0.03, 0.12, 'steel', seg=8, rot=(90, 0, 0), ink=False)
        X.gauge(k, 0.15, 1.75, FR - 0.02, 0.08, 'chrome', 'fabW', 'ink')
    elif kind == 'panel':
        k.rb(-0.42, 0.42, FR - 0.3, FR - 0.02, 0.4, 2.1, 'steel', ch=0.02)
        k.rb(-0.4, 0.0, FR - 0.315, FR - 0.29, 0.45, 2.05, 'steelD', ch=0.004, ink=False)
        k.rb(0.02, 0.4, FR - 0.315, FR - 0.29, 0.45, 2.05, 'steelD', ch=0.004, ink=False)
        for x in (-0.2, 0.21):
            N.handle(k, x + 0.12, 1.25, FR - 0.315, 0.16, 'chrome', vertical=True)
            X.gauge(k, x, 1.75, FR - 0.315, 0.05, 'chrome', 'fabW', 'ink')
            for j, c in enumerate(('leaf', 'pipeR', 'fabY')):
                k.cylr(x - 0.08 + j * 0.06, FR - 0.33, 1.52, 0.014, 0.02, c, seg=8, rot=(90, 0, 0), ink=False)
            k.rb(x - 0.12, x + 0.04, FR - 0.32, FR - 0.315, 1.3, 1.4, 'fabW', ch=0.0, ink=False)
        k.text('STARTER PANEL 3', 0.05, 0.0, FR - 0.32, 1.92, 'fabW', face='y-', font='cond', maxw=0.7)
        k.lathe([(0.03, 0.0), (0.03, 2.2)], 'steelD', seg=6, x=0.3, y=FR - 0.12, z=2.1, caps=False, ink=False)
        k.col(-0.42, 0.42, FR - 0.3, 0.5, 0.0, 2.1)
    elif kind == 'tray':
        for z in (2.6, 3.0):         # two cable trays on brackets, their cables
            k.rb(-0.498, 0.498, FR - 0.32, FR - 0.3, z, z + 0.08, 'steel', ch=0.0, ink=False)
            k.rb(-0.498, 0.498, FR - 0.32, FR - 0.02, z, z + 0.012, 'steel', ch=0.0, ink=False)
            for j, yy in enumerate((FR - 0.25, FR - 0.18, FR - 0.1)):
                rod_x(k, -0.499, 0.499, yy, z + 0.035 + 0.006 * j, 0.022, 'rubber' if j != 1 else 'pipeY', seg=6)
            k.rb(-0.02, 0.02, FR - 0.34, FR + 0.02, z - 0.05, z, 'steelD', ch=0.004, ink=False)
        k.lathe([(0.0, 0.0), (0.08, 0.0), (0.09, 0.05), (0.09, 0.42), (0.06, 0.5), (0.02, 0.52), (0.0, 0.53)], lambda i: 'fabW' if i == 3 else 'pipeR', seg=10,
                x=0.15, y=FR - 0.13, z=0.95)
        k.tube([(0.15, FR - 0.13, 1.48), (0.2, FR - 0.13, 1.56), (0.28, FR - 0.13, 1.5)], 0.012, 'ink', seg=5, ink=False)
        k.rb(0.03, 0.27, FR - 0.04, FR - 0.02, 0.9, 1.0, 'steelD', ch=0.004, ink=False)
    elif kind == 'sign':
        N.sign_board(k, -0.42, 0.42, 1.5, 2.2, FR - 0.02, 'fabB', 'steelD', 'EAR', 'fabW', face=-1, d=0.015, screws='chrome', font='display',
                     shadow=None, maxw=0.45)
        N.drawing(k, [{'pts': N.circle(-0.28, 1.95, 0.09, n=12), 'c': 'fabW'},
                      {'pts': [(-0.36, 1.92), (-0.33, 1.92), (-0.33, 2.03), (-0.36, 2.03)], 'c': 'fabB', 'ink': False}], FR - 0.05)
        N.sign_board(k, -0.42, 0.42, 0.6, 1.1, FR - 0.02, 'hazY', 'ink', 'HOT', 'ink', face=-1, d=0.015, screws='chrome', font='display',
                     shadow=None)
    elif kind == 'lamp':
        k.rb(-0.12, 0.12, FR - 0.12, FR - 0.02, 2.5, 2.9, 'steel', ch=0.02)
        k.lathe([(0.0, 0.0), (0.09, 0.0), (0.1, 0.04), (0.09, 0.2), (0.0, 0.22)], 'lampE', seg=10, x=0.0, y=FR - 0.12, z=2.7, rot=(90, 0, 0), ink=False)
        for a in range(4):
            ang = a * math.pi / 2
            k.tube([(math.cos(ang) * 0.105, FR - 0.12, 2.7 + math.sin(ang) * 0.105), (math.cos(ang) * 0.105, FR - 0.33, 2.7 + math.sin(ang) * 0.105)],
                   0.008, 'steelD', seg=4, ink=False)
        X.ring(k, 0.0, FR - 0.33, 2.7, 0.105, 0.012, 'steelD', seg=10, tseg=3, rot=(90, 0, 0))
        k.rb(-0.05, 0.05, FR - 0.08, FR - 0.02, 0.4, 2.5, 'steelD', ch=0.006, ink=False)
    elif kind == 'hose':
        k.rb(-0.36, 0.36, FR - 0.32, FR - 0.02, 0.6, 1.8, 'pipeR', ch=0.02)
        k.rb(-0.32, 0.32, FR - 0.335, FR - 0.31, 0.65, 1.75, 'glass', ch=0.003, ink=False)
        X.coil(k, 0.0, FR - 0.18, 0.9, 0.2, 0.03, 'fabY', turns=4, dz=0.06)
        k.text('FIRE STATION 12', 0.06, 0.0, FR - 0.34, 1.6, 'fabW', face='y-', font='cond', maxw=0.6)
        k.lathe([(0.04, 0.0), (0.04, 0.6)], 'pipeR', seg=8, x=-0.25, y=FR - 0.15, z=0.0, ink=False, caps=False)
        wheel(k, -0.25, FR - 0.33, 0.45, 0.08, 'pipeR', face='y-')
        k.col(-0.36, 0.36, FR - 0.32, 0.5, 0.0, 1.8)
    k.col(-0.5, 0.5, FR, 0.5, 0.0, ATH)
    k.finish(name, ao=ao)


ERW = ['Er_Plain', 'Er_Pipes', 'Er_Panel', 'Er_Tray', 'Er_Sign', 'Er_Lamp']


def corner_in(k, ao):
    """an inside corner below decks (modelled for the NW corner): a rounded marble / steel post the full height"""
    k.begin()
    k.rb(-0.5, 0.5, -0.5, 0.5, 0.0, ATH, 'hullWD', ch=0.0, ink=False)
    k.cylr(0.3, -0.3, 0.0, 0.16, ATH, 'hullW', seg=12, ch=0.01)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, ATH)
    k.finish('Corner_In', ao=ao)


# ================================================================ gate, trail, hatch, stand
def gate(k, ao):
    """GateFrame (half width 2.5, 12 m high): a white steel portal in the ship's structure: the door opening with its
    radiused coaming, the deck name over it, signs and lamps either side, plated above with seams and a vent;
    GateShutter: the fire shutter (a steel roller with its slats, rolls up)"""
    k.begin()
    Y0, Y1 = -0.75, 0.5
    OW = 1.55
    H = 3.3
    half = M.half_round(2 * OW, 0.0, H - 0.35, n=4)
    M.wall_cut(k, -2.5, 2.5, 0.0, ATH, Y0 + 0.15, Y1, 'hullW', cx=0.0, openings=[M.half_rect(2 * OW, 0.0, H)])
    for face in (-1, 1):
        yy = Y0 + 0.15 if face < 0 else -Y1
        k.push(0, 0, 0 if face < 0 else 180)
        # the coaming round the opening
        M.opening_frame(k, 0.0, M.half_rect(2 * OW, 0.0, H), yy, 'navy', w=0.14, d=0.05)
        k.rb(-2.45, 2.45, yy - 0.04, yy + EMB, H + 0.3, H + 0.95, 'navy', ch=0.012)
        k.text('DECK 9' if face < 0 else 'MIDSHIP', 0.4, 0.0, yy - 0.045, H + 0.42, 'gold', face='y-', font='display', maxw=3.0)
        for x in (-2.0, 2.0):
            exit_icon(k, x, 1.75, yy - 0.003, 0.11)
        # plating seams and a louvred vent above
        for z in (5.0, 10.0):
            k.rb(-2.46, 2.46, yy - 0.008, yy + EMB, z - 0.012, z + 0.012, 'hullWD', ch=0.0, ink=False)
        M.bandx(k, [(ATH - 0.5, 0.0), (ATH - 0.48, 0.06), (ATH, 0.06)], -2.46, 2.46, 'hullWD', yf=yy, caps=(True, True), ink=False)
        k.rb(-1.2, 1.2, yy - 0.012, yy + EMB, 6.0, 8.6, 'glassD', ch=0.0, ink=False)
        N.frame_bars(k, -1.2, 1.2, 6.0, 8.6, yy - 0.012, 0.06, 0.04, 'hullWD')
        for x in (-0.4, 0.4):
            k.rb(x - 0.03, x + 0.03, yy - 0.05, yy - 0.01, 6.0, 8.6, 'hullWD', ch=0.0, ink=False)
        k.pop()
    k.col(-2.5, -OW, Y0, Y1, 0.0, ATH)
    k.col(OW, 2.5, Y0, Y1, 0.0, ATH)
    k.col(-OW, OW, Y0, Y1, H, ATH)
    k.finish('GateFrame', ao=ao)
    k.begin()
    n = 10
    for i in range(n):
        z0 = 3.05 * i / n
        k.rb(-1.52, 1.52, -0.05, 0.05, z0 + 0.005, z0 + 3.05 / n - 0.005, 'steel' if i % 2 else 'steelD', ch=0.0)
    k.rb(-1.55, 1.55, -0.07, 0.07, 0.0, 0.08, 'hazY', ch=0.01)
    for s in (-1, 1):
        N.handle(k, 0.0, 0.5, s * 0.05, 0.4, 'chrome', face=s)
    k.text('FIRE SCREEN', 0.16, 0.0, -0.075, 1.4, 'pipeR', face='y-', font='display', maxw=2.0)
    obj = k.finish('GateShutter', ao=False)
    from kit_base import shutter_hull
    shutter_hull(k.pal, obj)
    k.tris[k.prefix + 'GateShutter'] = sum(len(p.vertices) - 2 for p in obj.data.polygons)


def trail_wall(k, name, ao, seed, kind):
    """1 m of the crew corridor between the decks (the module turned to face the passage): a laminate wall over a
    kick plate, a handrail, a cabin door with its number, a framed print, the ceiling panel over the passage with a
    light strip; kind 'end' the hatch room's end wall"""
    k.begin()
    rnd = random.Random(seed)
    k.push(0, 0, 90)
    yf = -0.3
    H = 2.75
    k.rb(-0.5, 0.5, yf, 0.4, 0.0, H + 0.4, 'hullW', ch=0.0, ink=False)
    k.rb(-0.5, 0.5, yf - 0.01, yf + 0.02, 0.0, 0.18, 'steelD', ch=0.0, ink=False)
    if kind == 'door':
        k.rb(-0.42, 0.42, yf - 0.03, yf + 0.02, 0.0, 2.15, 'teakD', ch=0.01)
        k.rb(-0.36, 0.36, yf - 0.035, yf - 0.025, 0.1, 2.05, 'teak', ch=0.003, ink=False)
        N.handle(k, 0.28, 1.0, yf - 0.035, 0.12, 'chrome')
        k.rb(-0.12, 0.12, yf - 0.04, yf - 0.03, 1.55, 1.65, 'brass', ch=0.003, ink=False)
        k.text('9%03d' % (100 + seed * 7 % 700), 0.07, 0.0, yf - 0.042, 1.565, 'ink', face='y-', font='cond', maxw=0.2)
    else:
        k.rb(-0.5, 0.5, yf - 0.06, yf + 0.02, 0.85, 0.9, 'teak', ch=0.012)         # the handrail
        for x in (-0.3, 0.3):
            k.rb(x - 0.02, x + 0.02, yf - 0.06, yf + 0.01, 0.82, 0.85, 'chrome', ch=0.004, ink=False)
        if kind == 'print':
            X.poster(k, -0.3, 0.3, 1.25, 1.95, yf - 0.005, 'gold', 'fabW', _painting(seed % 3), face=-1, t=0.03)
        elif kind == 'map':
            N.sign_board(k, -0.35, 0.35, 1.2, 1.9, yf - 0.005, 'fabW', 'navy', 'DECK 9', 'navy', face=-1, d=0.012, screws='chrome', font='display',
                         shadow=None, cap=0.15)
            k.rb(-0.25, 0.25, yf - 0.025, yf - 0.017, 1.4, 1.62, 'tileP', ch=0.0, ink=False)
            k.sph(0.05, yf - 0.03, 1.5, 0.02, 'coral', seg=(6, 4), ink=False)
        else:
            k.rb(-0.2, 0.2, yf - 0.12, yf - 0.01, 0.95, 1.5, 'pipeR', ch=0.012)
            k.rb(-0.17, 0.17, yf - 0.125, yf - 0.115, 1.0, 1.45, 'glass', ch=0.0, ink=False)
            k.lathe([(0.0, 0.0), (0.06, 0.0), (0.06, 0.3), (0.03, 0.36), (0.0, 0.37)], 'pipeR', seg=8, x=0.0, y=yf - 0.065, z=1.03, ink=False)
    # the ceiling over the passage with its light strip, the cornice
    k.rb(-0.5, 0.5, yf - 1.2, yf + 0.02, H, H + 0.05, 'hullWD', ch=0.0, ink=False)
    k.rb(-0.5, 0.5, yf - 0.7, yf - 0.6, H - 0.015, H, 'lampW', ch=0.0, ink=False)
    k.rb(-0.5, 0.5, yf - 0.73, yf - 0.7, H - 0.04, H, 'steel', ch=0.0, ink=False)
    k.rb(-0.5, 0.5, yf - 0.6, yf - 0.57, H - 0.04, H, 'steel', ch=0.0, ink=False)
    k.rb(-0.5, 0.5, yf - 0.06, yf + 0.02, H - 0.1, H, 'hullW', ch=0.0, ink=False)
    k.pop()
    k.finish(name, ao=ao)


def hatch(k, ao):
    """the exit: the emergency escape trunk's hatch in the deck: a raised coaming, the hinged lid with its hand wheel
    and dogs, the sign beside it"""
    k.begin()
    k.rb(-1.0, 1.0, -0.9, 0.9, 0.0, 0.04, 'hazY', ch=0.01, ink=False)
    k.rb(-0.8, 0.8, -0.7, 0.7, 0.0, 0.25, 'engG', ch=0.04)
    k.rb(-0.7, 0.7, -0.6, 0.6, 0.25, 0.32, 'steel', ch=0.03)
    wheel(k, 0.0, 0.0, 0.42, 0.22, 'pipeR', face='up')
    k.cylr(0.0, 0.0, 0.3, 0.04, 0.12, 'steelD', seg=8, ink=False)
    for (x, y) in ((-0.6, 0.0), (0.6, 0.0), (0.0, -0.5), (0.0, 0.5)):
        k.rbr(x, y, 0.3, 0.1, 0.1, 0.06, 'steelD', ch=0.012, ink=False)
    for x in (-0.4, 0.4):
        k.cylr(x, 0.68, 0.18, 0.05, 0.16, 'steelD', seg=10, rot=(0, 90, 0), ink=False)
    k.text('ESCAPE TRUNK', 0.1, 0.0, -0.85, 0.042, 'ink', face='up', font='display')
    k.finish('Hatch', ao=ao)


def stand(k, ao):
    """the stand: a teak deck chest with brass corners and a rope handle, a folded flag on it"""
    k.begin()
    k.rb(-0.45, 0.45, -0.35, 0.35, 0.0, 0.85, 'teak', ch=0.03)
    for z in (0.28, 0.56):
        k.rb(-0.457, 0.457, -0.357, 0.357, z - 0.006, z + 0.006, 'teakD', ch=0.0, ink=False)
    for sx in (-1, 1):
        for sy in (-1, 1):     # brass corner angles standing proud of the chest's corners
            k.rb(*sorted((sx * 0.43, sx * 0.456)), *sorted((sy * 0.33, sy * 0.356)), 0.02, 0.84, 'brass', ch=0.0, ink=False)
    k.rb(-0.47, 0.47, -0.37, 0.37, 0.85, 0.92, 'teakD', ch=0.02)
    k.rope((-0.47, -0.1, 0.62), (-0.47, 0.1, 0.62), 0.08, 0.015, 'fabW', n=6, seg=4)
    k.col(-0.47, 0.47, -0.37, 0.37, 0.0, 0.95)
    k.finish('Stand', ao=ao)


# ================================================================ the backdrop
def balcony_row(k, x0, x1, z, yf, rnd, bay=4.0):
    """a deck of balcony cabins seen from outside (the hull face toward -Y at yf): the deck edge fascia, a glass
    balustrade with a rail, partitions every bay, the cabins' dark sliding doors set back"""
    k.rb(x0, x1, yf - 0.02, yf + 1.4, z - 0.3, z, 'hullW', ch=0.0, ink=False)
    k.rb(x0, x1, yf - 0.03, yf + 0.02, z - 0.32, z - 0.25, 'hullWD', ch=0.0, ink=False)
    k.rb(x0, x1, yf - 0.01, yf + 0.01, z + 0.05, z + 1.0, 'glass', ch=0.0, ink=False)
    k.rb(x0, x1, yf - 0.03, yf + 0.03, z + 1.0, z + 1.06, 'hullWD', ch=0.0, ink=False)
    k.rb(x0, x1, yf + 1.4, yf + 1.45, z, z + 2.6, 'glassD', ch=0.0, ink=False)
    n = int(round((x1 - x0) / bay))
    for i in range(n):          # the partitions (the next section of hull carries the one at its own start)
        x = x0 + (x1 - x0) * i / n
        k.rb(x - 0.06 if i else x + 0.004, x + 0.06 if i else x + 0.12, yf - 0.02, yf + 1.38, z, z + 2.6, 'hullW', ch=0.0, ink=False)
    for i in range(n):
        if rnd.random() < 0.5:
            x = x0 + (x1 - x0) * (i + 0.5) / n
            k.rb(x - 0.5, x + 0.3, yf + 0.5, yf + 1.1, z + 0.3, z + 0.36, rnd.choice(('teakL', 'fabB', 'fabW')), ch=0.0, ink=False)


def hull_side(k):
    """Hull_Side: 12 m of the hull from the deck edge to the sea (face toward -Y, origin at the deck edge): six decks of
    balcony cabins, the promenade deck's overhang, the navy hull with its rubbing band and the line's star, the
    waterline foam"""
    k.begin()
    rnd = random.Random(7)
    x0, x1 = -6.0, 6.0
    k.rb(x0, x1, -0.02, 2.0, -0.25, 0.0, 'hullW', ch=0.0, ink=False)
    for i in range(6):
        balcony_row(k, x0, x1, -2.9 - i * 2.9, 0.0, rnd)
    zb = -2.9 * 6 - 0.3
    k.rb(x0, x1, -0.02, 2.0, zb - 2.2, zb, 'hullW', ch=0.0, ink=False)
    for i in range(8):        # promenade-deck windows
        x = x0 + 0.75 + i * 1.5
        k.rb(x - 0.5, x + 0.5, -0.05, -0.01, zb - 1.7, zb - 0.6, 'glassD', ch=0.0, ink=False)
    k.rb(x0, x1, -0.12, 2.0, zb - 2.5, zb - 2.2, 'hullWD', ch=0.0, ink=False)
    k.rb(x0, x1, -0.02, 2.0, SEA - 0.5, zb - 2.5, 'navy', ch=0.0, ink=False)
    k.rb(x0, x1, -0.06, -0.01, zb - 3.2, zb - 3.0, 'gold', ch=0.0, ink=False)
    for i in range(6):
        x = x0 + 1.0 + i * 2.0
        k.cylr(x, -0.02, zb - 4.2, 0.2, 0.03, 'glassD', seg=8, rot=(90, 0, 0), ink=False)
    k.rb(x0, x1, -0.05, -0.01, SEA + 0.02, SEA + 0.6, 'foam', ch=0.0, ink=False)
    q = []
    for i in range(10):
        x = rnd.uniform(x0, x1 - 1.5)
        L = rnd.uniform(0.8, 2.4)
        q.append([(x, -0.2, SEA + 0.08), (x + L, -0.2, SEA + 0.08), (x + L + 0.6, -1.4, SEA + 0.08), (x + 0.3, -1.6, SEA + 0.08)])
    k.polys(q, 'foam', (0, 0, 1))
    M.noink(k)
    k.finish('Hull_Side')


def super_side(k):
    """Super_Side: 12 m of the superstructure's side 12 m high where the lido is not (face toward -Y, origin at the
    deck edge): a promenade at the foot with its rail, four decks of windows and balconies, the top rail"""
    k.begin()
    rnd = random.Random(11)
    x0, x1 = -6.0, 6.0
    k.rb(x0, x1, 0.5, 1.5, 0.0, 12.0, 'hullW', ch=0.0, ink=False)
    for i in range(int(x1 - x0)):     # the promenade: stanchions, rails and the cap rail
        x = x0 + 0.5 + i
        k.rb(x - 0.02, x + 0.02, -0.05, 0.0, 0.0, 1.1, 'hullW', ch=0.0, ink=False)
    for z in (0.4, 0.75):
        k.rb(x0, x1, -0.04, -0.01, z - 0.01, z + 0.01, 'chrome', ch=0.0, ink=False)
    k.rb(x0, x1, -0.08, 0.04, 1.08, 1.14, 'teak', ch=0.0, ink=False)
    for i in range(6):
        x = x0 + 1.0 + i * 2.0
        k.rb(x - 0.75, x + 0.75, 0.46, 0.5, 0.4, 2.4, 'glass', ch=0.0, ink=False)
    for d in range(1, 4):
        balcony_row(k, x0, x1, d * DECK, 0.0 - 0.05, rnd)
    k.rb(x0, x1, -0.1, 1.5, 11.9, 12.05, 'hullWD', ch=0.0, ink=False)
    for zz in (12.5, 12.9):
        k.rb(x0, x1, -0.04, -0.0, zz - 0.012, zz + 0.012, 'chrome', ch=0.0, ink=False)
    M.noink(k)
    k.finish('Super_Side')


def upper_fwd(k):
    """Upper_Fwd: the decks over the forward part of the ship, seen over the lido's forward front (origin at the
    front's line, centred, the ship running toward +Y): the observation lounge's sloping glass, two decks stepping
    back, the bridge with its wings, the radar mast with its yards and radomes"""
    k.begin()
    W = 21.5
    k.rb(-W, W, 0.0, 40.0, 0.0, 3.0, 'hullW', ch=0.0, ink=False)
    for i in range(14):
        x = -W + 1.5 + i * (2 * W - 3) / 13
        k.rb(x - 1.2, x + 1.2, -0.05, 0.0, 0.5, 2.6, 'glassD', ch=0.0, ink=False)
    k.rb(-W, W, -0.4, 0.0, 2.9, 3.05, 'hullWD', ch=0.0, ink=False)
    k.rb(-W + 3, W - 3, 4.0, 36.0, 3.0, 6.0, 'hullW', ch=0.0, ink=False)
    for i in range(10):
        x = -W + 5 + i * (2 * W - 10) / 9
        k.rb(x - 1.0, x + 1.0, 3.95, 4.0, 3.5, 5.6, 'glass', ch=0.0, ink=False)
    k.rb(-W + 3, W - 3, 3.6, 4.0, 5.9, 6.05, 'hullWD', ch=0.0, ink=False)
    # the bridge: a band of raked windows with the wings out to the ship's sides
    k.rb(-W - 1.5, W + 1.5, 26.0, 32.0, 6.0, 9.0, 'hullW', ch=0.0, ink=False)
    k.prism([(26.0, 7.0), (25.6, 9.0), (26.0, 9.0)], -W - 1.5, W + 1.5, 'hullW', ink=False)
    k.rb(-W - 1.4, W + 1.4, 25.7, 25.75, 7.2, 8.6, 'glassD', ch=0.0, ink=False)
    k.rb(-W - 1.5, W + 1.5, 25.5, 32.0, 9.0, 9.25, 'navy', ch=0.0, ink=False)
    # the mast: a raked tripod, yards, radomes and a white radar scanner
    k.tube([(0.0, 30.0, 9.2), (0.0, 32.0, 19.0)], 0.35, 'hullW', seg=8, ink=False)
    for sx in (-1, 1):
        k.tube([(sx * 3.0, 33.0, 9.2), (0.0, 32.0, 17.0)], 0.2, 'hullW', seg=6, ink=False)
    k.rb(-3.0, 3.0, 31.6, 32.3, 15.0, 15.3, 'hullW', ch=0.0, ink=False)
    for sx in (-2.4, 2.4):
        k.lathe([(0.0, 0.0), (0.5, 0.05), (0.55, 0.45), (0.3, 0.85), (0.0, 0.9)], 'fabW', seg=10, x=sx, y=31.9, z=15.3, ink=False)
    k.rb(-2.2, 2.2, 31.7, 32.0, 17.5, 17.8, 'fabW', ch=0.0, ink=False)
    k.tube([(0.0, 32.0, 19.0), (0.0, 32.1, 21.5)], 0.06, 'steel', seg=6, ink=False)
    # funnel-side lettering on the lounge's front: the line's name
    M.noink(k)
    k.finish('Upper_Fwd')


def aft_top(k):
    """(drawn into Hull_Stern) over the lido's aft front: the sports deck's court cage and a mast with radomes"""
    k.rb(-21.5, 21.5, -20.0, 0.0, 0.0, 0.6, 'hullW', ch=0.0, ink=False)
    for i in range(9):
        x = -8.0 + i * 2.0
        k.tube([(x, -14.0, 0.6), (x, -14.0, 4.6)], 0.05, 'hullW', seg=5, ink=False)
        k.tube([(x, -4.0, 0.6), (x, -4.0, 4.6)], 0.05, 'hullW', seg=5, ink=False)
    for y in (-14.0, -4.0):
        k.rb(-8.0, 8.0, y - 0.01, y + 0.01, 0.8, 4.4, 'grate', ch=0.0, ink=False)
    for x in (-8.0, 8.0):
        k.rb(x - 0.01, x + 0.01, -14.0, -4.0, 0.8, 4.4, 'grate', ch=0.0, ink=False)
    k.tube([(14.0, -10.0, 0.6), (14.0, -10.0, 9.0)], 0.3, 'hullW', seg=8, ink=False)
    k.lathe([(0.0, 0.0), (0.8, 0.05), (0.85, 0.7), (0.45, 1.3), (0.0, 1.35)], 'fabW', seg=12, x=14.0, y=-10.0, z=9.0, ink=False)


def hull_end(k, name, bow):
    """Hull_Bow / Hull_Stern: the ship's end beyond the play areas, 44 m wide at the origin line (the end runs
    toward +Y): the bow's flared sides closing to the stem (its mooring deck, the anchor pockets), or the stern's
    rounded transom with the ship's name and port, the aft terraces stepping down to it"""
    k.begin()
    W = 22.0
    L = 46.0 if bow else 26.0
    st = []
    for i in range(9):
        t = i / 8
        y = t * L
        w = W * (math.cos(t * math.pi / 2) ** (0.7 if bow else 0.25)) if bow else W * (1 - 0.35 * t ** 2.2)
        w = max(w, 0.6)
        prof = [(-w * 0.82 - 0.0, SEA - 0.5), (-w, SEA + 6.0), (-w, -0.2 - (3.0 if bow and t > 0.5 else 0.0)), (w, -0.2 - (3.0 if bow and t > 0.5 else 0.0)),
                (w, SEA + 6.0), (w * 0.82, SEA - 0.5)]
        st.append((y, prof))
    # the hull as a solid lofted along +Y (swap axes: loft_x lofts along X, so turn the piece)
    k.push(0, 0, 90)
    stations = [(y, [(-p[0], p[1]) for p in prof]) for (y, prof) in st]

    def col(i, j):
        if j in (0, 4):
            return 'navy'
        if j == 2:
            return 'teak' if bow else 'teakD'
        return 'hullW' if j in (1, 3) else 'navy'
    N.loft_x(k, stations, col, ink=False, caps=True)
    k.pop()
    if bow:
        for sx in (-1, 1):
            k.cylr(sx * 2.0, 26.0, -2.8, 0.9, 0.5, 'steelD', seg=10, ink=False)
            k.cylr(sx * 2.2, 8.0, -0.2, 1.0, 0.3, 'grate', seg=10, ink=False)
        k.tube([(0.0, 44.0, -3.0), (0.0, 46.5, -1.5)], 0.12, 'hullW', seg=6, ink=False)
    else:
        for i in range(4):         # the aft terraces stepping down to the stern
            y = 2.0 + i * 5.0
            k.rb(-W * (1 - 0.06 * i) + 0.4, W * (1 - 0.06 * i) - 0.4, 0.3, y + 5.0, -0.2, 9.0 - i * 3.0, 'hullW', ch=0.0, ink=False)
            k.rb(-W * (1 - 0.06 * i) + 0.9, W * (1 - 0.06 * i) - 0.9, y + 4.95, y + 5.0, 9.0 - i * 3.0 - 2.4, 9.0 - i * 3.0 - 0.4, 'glassD', ch=0.0, ink=False)
    if not bow:          # the sports deck over the lido's aft front (24 m back up the ship, 12 m up) and the wake astern
        k.push(0.0, -24.0, 180, z=12.0)
        aft_top(k)
        k.pop()
        k.push(0.0, 20.0, 0, z=SEA + 0.3)
        wake(k)
        k.pop()
    M.noink(k)
    k.finish(name)


def lifeboat(k):
    """Lifeboat: the orange enclosed lifeboat (tender) hanging in its falls outboard of the rail (origin at the deck
    edge at the boat's middle, the boat 1.6 m out toward -Y, its keel 1.8 m below the deck): a lofted GRP hull with
    the rubbing strake, the white canopy with its window band and hatches, the falls up to the davit heads, its
    number and the ship's name"""
    k.begin()
    L, B = 9.0, 3.0
    yc, zk = -2.0, -1.8
    st = []
    n = 10
    for i in range(n + 1):
        t = i / n
        x = -L / 2 + L * t
        e = math.sin(math.pi * t) ** 0.55
        b = B / 2 * max(0.18, e)
        d = 1.3 * max(0.35, e ** 0.6)
        st.append((x, [(yc - b * 0.3, zk + 1.3 - d), (yc - b, zk + 0.8), (yc - b * 1.02, zk + 1.35), (yc + b * 1.02, zk + 1.35), (yc + b, zk + 0.8),
                       (yc + b * 0.3, zk + 1.3 - d)]))
    N.loft_x(k, st, lambda i, j: 'hullW' if j == 0 else 'orange', ink=True, caps=True)
    # the canopy: a lofted rounded roof with a window band
    ct = []
    for i in range(n + 1):
        t = i / n
        x = -L / 2 + L * t
        e = math.sin(math.pi * t) ** 0.55
        b = B / 2 * max(0.15, e) * 0.94
        hh = 1.25 * max(0.3, e ** 0.4)
        ct.append((x, [(yc - b, zk + 1.33), (yc - b * 0.96, zk + 1.33 + hh * 0.55), (yc - b * 0.6, zk + 1.33 + hh), (yc + b * 0.6, zk + 1.33 + hh),
                       (yc + b * 0.96, zk + 1.33 + hh * 0.55), (yc + b, zk + 1.33)]))
    N.loft_x(k, ct, lambda i, j: 'fabW' if j != 0 else 'orange', ink=True, caps=True)
    for i in range(7):
        x = -2.7 + i * 0.9
        k.rb(x - 0.32, x + 0.32, yc - 1.42, yc - 1.38, zk + 1.75, zk + 2.05, 'glassD', ch=0.0, ink=False)
    k.rb(-L / 2 + 0.6, L / 2 - 0.6, yc - 1.56, yc - 1.48, zk + 1.28, zk + 1.38, 'hullWD', ch=0.0, ink=False)
    k.text('4', 0.5, 2.8, yc - 1.53, zk + 0.55, 'ink', face='y-', font='display')
    k.text('AURORA SERENADE', 0.18, -0.8, yc - 1.53, zk + 0.82, 'navy', face='y-', font='cond', maxw=3.2)
    for x in (-3.5, 3.5):
        k.rb(x - 0.2, x + 0.2, yc - 0.3, yc + 0.3, zk + 2.55, zk + 2.75, 'steelD', ch=0.03)
        k.tube([(x, yc, zk + 2.75), (x, -0.2 + 0.0, 1.55)], 0.018, 'steelD', seg=5, ink=False)
    k.finish('Lifeboat')


def sea(k):
    rnd = random.Random(21)
    M.sea_tile(k, rnd, 'Sea_A', 'sea', 'seaD', 'foam', size=200.0, swell=0.18)


def island(k, name, seed, peak):
    """an island on the horizon: a lofted ridge of green hills over a sand margin; peak: a volcanic cone with a
    white town on its shoulder and a lighthouse"""
    k.begin()
    rnd = random.Random(seed)
    L, D = 220.0, 70.0
    H = 46.0 if peak else 16.0
    st = []
    n = 16
    for i in range(n + 1):
        x = -L / 2 + L * i / n
        t = i / n
        e = math.sin(math.pi * t) ** 0.8
        hh = H * e * (0.55 + 0.45 * math.sin(i * 0.9 + seed)) + 0.5
        if peak:
            hh = max(hh, H * math.exp(-((t - 0.38) / 0.12) ** 2) * 1.6)
        st.append((x, [(-D / 2, -1.0), (-D / 2 + 2.0, 1.2 * e), (-D / 4, hh * 0.55), (rnd.uniform(-6, 6), hh), (D / 4, hh * 0.6), (D / 2, -1.0)]))
    N.loft_x(k, st, lambda i, j: 'sand' if j in (0, 1) else ('far2' if j in (2, 4) else 'far1'), ink=False, caps=True)
    if peak:
        for i in range(14):           # a white town on the lower slope
            x = -20.0 + rnd.uniform(-22, 22)
            k.rb(x - 1.6, x + 1.6, -D / 2 + 6 + rnd.uniform(0, 4), -D / 2 + 9 + rnd.uniform(0, 4), 0.0, 6.0 + rnd.uniform(0, 5), 'far3', ch=0.0, ink=False)
        k.cylr(60.0, -D / 2 + 6.0, 0.0, 1.6, 16.0, 'fabW', seg=8, r2=1.1, ink=False)
        k.cylr(60.0, -D / 2 + 6.0, 16.0, 1.4, 2.0, 'coral', seg=8, ink=False)
    M.noink(k)
    k.finish(name)


def far_ship(k, name, liner):
    """a ship on the horizon: a cruise liner (white decks over a navy hull, its funnel) or a sailing yacht"""
    k.begin()
    if liner:
        k.rb(-30.0, 30.0, -4.0, 4.0, -1.0, 6.0, 'navy', ch=0.0, ink=False)
        k.prism([(-4.0, -1.0), (4.0, -1.0), (4.0, 6.0), (-4.0, 6.0)], 30.0, 36.0, 'navy', ink=False)
        for i in range(5):
            k.rb(-26.0 + i * 2.0, 24.0 - i * 3.0, -3.6, 3.6, 6.0 + i * 2.6, 8.6 + i * 2.6, 'fabW', ch=0.0, ink=False)
            k.rb(-26.0 + i * 2.0, 24.0 - i * 3.0, -3.65, -3.6, 6.9 + i * 2.6, 7.6 + i * 2.6, 'glassD', ch=0.0, ink=False)
        k.rb(-18.0, -12.0, -2.0, 2.0, 19.0, 25.0, 'coral', ch=0.0, ink=False)
        k.rb(-18.2, -11.8, -2.1, 2.1, 24.0, 25.3, 'ink', ch=0.0, ink=False)
    else:
        k.prism([(-1.4, 0.0), (1.4, 0.0), (1.0, -1.2), (-1.0, -1.2)], -6.0, 6.0, 'fabW', ink=False)
        k.tube([(0.0, 0.0, 0.0), (0.0, 0.0, 15.0)], 0.12, 'steel', seg=5, ink=False)
        k.polys([[(0.3, 0.0, 1.0), (5.0, 0.0, 1.2), (0.3, 0.0, 14.5)], [(-0.3, 0.0, 2.5), (-4.0, 0.0, 2.0), (-0.3, 0.0, 13.0)]], 'fabW', (0, -1, 0))
        k.polys([[(0.3, 0.01, 1.0), (5.0, 0.01, 1.2), (0.3, 0.01, 14.5)], [(-0.3, 0.01, 2.5), (-4.0, 0.01, 2.0), (-0.3, 0.01, 13.0)]], 'fabW', (0, 1, 0))
    M.noink(k)
    k.finish(name)


def wake(k):
    """(drawn into Hull_Stern) the churned white water astern, spreading in a V (flat foam shapes on the sea; origin at the stern on
    the waterline, the wake running toward +Y)"""
    rnd = random.Random(5)
    q = []
    for i in range(40):
        t = i / 40
        y = t * 160.0
        w = 6.0 + t * 30.0
        for s in (-1, 1):
            x = s * (w * rnd.uniform(0.2, 1.0))
            L = rnd.uniform(2.0, 6.0) * (1 - t * 0.5)
            q.append([(x - L, y, 0.1), (x + L, y + 0.5, 0.1), (x + L * 0.6, y + 2.5, 0.1), (x - L * 0.8, y + 2.0, 0.1)])
    q.append([(-5.0, 0.0, 0.12), (5.0, 0.0, 0.12), (9.0, 40.0, 0.12), (-9.0, 40.0, 0.12)])
    k.polys(q, 'foam', (0, 0, 1))


def backdrop(k):
    hull_side(k)
    super_side(k)
    upper_fwd(k)
    hull_end(k, 'Hull_Bow', True)
    hull_end(k, 'Hull_Stern', False)
    lifeboat(k)
    sea(k)
    island(k, 'Island_A', 3, True)
    island(k, 'Island_B', 8, False)
    far_ship(k, 'Far_Liner', True)


def build(k, ao):
    for name, kind in (('Rail_A', None), ('Rail_Ring', 'ring'), ('Rail_Lamp', 'lamp'), ('Rail_Sign', 'sign'),
                       ('Rail_Davit', 'davit')):
        rail(k, name, ao, kind)
    for i, (name, kind) in enumerate(FRONTS):
        front(k, name, ao, kind, i + 1)
    corner_deck(k, ao)
    for part in 'LMR':
        shop(k, 'Shop_' + part, ao, part)
        shop(k, 'ShopUp_' + part, ao, part, up=True)
    at_pier(k, ao)
    at_plain(k, ao)
    for n, kind in (('At_WallA', 0), ('At_WallB', 1), ('At_WallC', 3)):
        at_wall(k, n, ao, kind)
    for part in 'LMR':
        door(k, 'Door_A' + part, ao, part, 'A')
        door(k, 'Door_E' + part, ao, part, 'E')
    for n in ERW:
        er_wall(k, n, ao, n[3:].lower())
    corner_in(k, ao)
    gate(k, ao)
    for i, (n, kind) in enumerate((('TrailWall', 'door'), ('TrailWall_B', 'print'), ('TrailWall_End', 'print'))):
        trail_wall(k, n, ao, 3 + i * 4, kind)
    hatch(k, ao)
    stand(k, ao)
    backdrop(k)
