"""INKBOLT asset family: kit-secondcity ("Kessel Row", the tram quarter of a made-up old northern city, a rain-washed
morning).

The kit is split over kr_base.py (palette, conventions), kr_struct.py (house fronts, corners, the market hall front,
the gate arch, lane walls, hatch, stand, pavement, kerbs, rails, puddles), kr_street.py (lamps, tram poles and wire,
shelter, kiosk, advertising columns, cafe sets, trees, benches, bollards, bicycles, post box and bin, produce),
kr_big.py (the clock pavilion and bandstand landmarks, the tram, market stalls) and kr_back.py (the house blocks
behind the fronts, the cathedral, far blocks). Shared shapes come from nk_lib.py.
Build: python3 build_assets.py --family kit-secondcity
"""
import ib_lib
import kr_base as B
import kr_struct as S
import kr_street as T
import kr_big as G
import kr_back as K

# per-kit tables (docs/NEW-MAP-BRIEF.md): surface classes by cell, collision re-cut to the drawn shape
SURFACE_OVERRIDES = {'trimA': 1, 'stoneS': 1, 'stoneD': 1, 'chimney': 9, 'shopG': 3, 'shopR': 3, 'shopB': 3, 'tramR': 3, 'tramC': 3,
                     'copper': 3, 'copperD': 3}
COL_FIT = ['Lamp', 'Pole', 'Morris_*', 'Kiosk', 'Cafe_*', 'Tree_*', 'Bits_*', 'Produce_*', 'Bikes', 'Stall_*', 'Bollard', 'Shelter']


def build_kit_secondcity(ao):
    pal = ib_lib.Palette(B.FAM)
    S.build_struct(pal, ao)
    T.build_street(pal, ao)
    G.build_big(pal, ao)
    K.build_back(pal, ao)
    TR = B.TRIS
    print('kit-secondcity: %d pieces, %d triangles' % (len(TR), sum(TR.values())))
    for n in sorted(TR, key=lambda k: -TR[k])[:60]:
        print('  %-44s %6d' % (n, TR[n]))
    ib_lib.export(B.FAM)


FAMILY = 'kit-secondcity'
BUILD = build_kit_secondcity
