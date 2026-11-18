"""INKBOLT asset family: kit-oilrig ("Kestrel Bank Alpha", an offshore production platform in the North Sea).

The kit is split over or_base.py (palette, conventions), or_struct.py (deck edge railings and wind walls, the quarters
front, corners, gate, bridge truss, hatch, stand, walkway rails, stair, deck columns, floor marks), or_props.py
(wellheads, pumps, the vertical vessel, pipe runs, containers, gas racks, drums, crates, totes, hose reels, monitors,
cable reels, the helifuel skid), or_big.py (the derrick landmark, separators, the crane, the lifeboat, the turbine
package, the helideck landmark, the helicopter) and or_back.py (sea, jackets, bridge girders, the flare boom, the far
rig, the supply ship). Shared shapes come from nk_lib.py.
Build: python3 build_assets.py --family kit-oilrig
"""
import ib_lib
import or_base as B
import or_struct as S
import or_props as P
import or_big as G
import or_back as K

# per-kit tables (docs/NEW-MAP-BRIEF.md): surface classes by cell, collision re-cut to the drawn shape
SURFACE_OVERRIDES = {'deckG': 3, 'deckD': 3, 'steel': 3, 'steelD': 3, 'steelL': 3, 'orange': 3, 'orangeD': 3, 'redP': 3,
                     'redD': 3, 'greenP': 3, 'greenD': 3, 'blueP': 3, 'blueD': 3, 'tealP': 3, 'tealD': 3, 'heliG': 3,
                     'heliD': 3, 'heliW': 0, 'farC': 0, 'farD': 0, 'foam': 0}
COL_FIT = ['Wellhead', 'Wellhead_Slot', 'Pump', 'FuelSkid', 'Monitor', 'HoseReel', 'Crane', 'Turbine', 'Lifeboat', 'GasRack', 'VTank',
           'Separator', 'Helicopter', 'Drums_*', 'Crate_*', 'Tote', 'CableReel', 'Module']


def build_kit_oilrig(ao):
    pal = ib_lib.Palette(B.FAM)
    S.build_struct(pal, ao)
    P.build_props(pal, ao)
    G.build_big(pal, ao)
    T = B.TRIS
    print('kit-oilrig: %d pieces, %d triangles' % (len(T), sum(T.values())))
    for n in sorted(T, key=lambda k: -T[k])[:60]:
        print('  %-44s %6d' % (n, T[n]))
    ib_lib.export(B.FAM)


FAMILY = 'kit-oilrig'
BUILD = build_kit_oilrig
