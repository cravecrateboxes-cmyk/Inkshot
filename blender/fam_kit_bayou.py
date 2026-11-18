"""INKBOLT asset family: kit-bayou ("Fontenot Bayou", a fishing camp deep in a misty cypress swamp at dawn).

The kit is split over bu_base.py (palette, conventions), bu_struct.py (the swamp edge, gate, trail edge, hatch, stand,
boardwalk rails and steps, planks, water tiles, mud banks), bu_props.py (cypresses, reeds, a log, crab traps, drums,
the net rack, the airboat, pirogues, a cooler, lantern posts), bu_big.py (stilt shacks, the bait store and the
sternwheeler landmarks) and bu_back.py (open water, cypress stands, a far shack). Shared shapes come from nk_lib.py.
Build: python3 build_assets.py --family kit-bayou
"""
import ib_lib
import bu_base as B
import bu_struct as S
import bu_props as P
import bu_big as G
import bu_back as K

# per-kit tables (docs/NEW-MAP-BRIEF.md): surface classes by cell, collision re-cut to the drawn shape
SURFACE_OVERRIDES = {'pile': 4, 'tinD': 2, 'tinG': 2, 'silt': 6, 'hullG': 3, 'hullW': 3, 'boatW': 4, 'boatWD': 4, 'boatR': 4}
COL_FIT = ['Cypress_*', 'Reeds_*', 'Traps_*', 'Drums_*', 'Log', 'NetRack', 'Airboat', 'Pirogue_*', 'Cooler', 'Lantern', 'Shack_*']


def build_kit_bayou(ao):
    pal = ib_lib.Palette(B.FAM)
    S.build_struct(pal, ao)
    P.build_props(pal, ao)
    G.build_big(pal, ao)
    K.build_back(pal, ao)
    TR = B.TRIS
    print('kit-bayou: %d pieces, %d triangles' % (len(TR), sum(TR.values())))
    for n in sorted(TR, key=lambda k: -TR[k])[:60]:
        print('  %-44s %6d' % (n, TR[n]))
    ib_lib.export(B.FAM)


FAMILY = 'kit-bayou'
BUILD = build_kit_bayou
