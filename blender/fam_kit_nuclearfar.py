"""INKBOLT asset family: kit-nuclearfar (the surroundings of "Nuclear Plant", map 65): the pieces the theme's backdrop
places, kept in a kit of their own so the playable kit (kit-nuclearplant) keeps its full detail under the size limit:
TH_Over (the turbine hall front over the big doorway, the KESTREL POINT board), Hall_Over (the hall wall over a portal),
Crane_Runway / Crane_Bridge (the reactor hall's bridge crane), Cooling_Tower (a 115 m natural-draught tower), Plume
(its steam), Reactor_Block (the reactor building's upper storeys over the hall), Stack (the ventilation stack),
Backdrop_TH / _E / _W (24 m more of the turbine hall front), Admin_Block (the offices), Pylon / Line_Span (the grid
leaving the station), Perim_Fence (the outer double fence), Far_Trees, Far_Shore (the far side of the estuary),
Backdrop_Sea (the estuary's water). Same palette as kit-nuclearplant. Built by np_world.build_far.
Build: python3 build_assets.py --family kit-nuclearfar
"""
import ib_lib
import fam_kit_nuclearplant as P

FAM = 'kit-nuclearfar'
PFX = 'KIT_NUCLEARFAR_'
ib_lib.GLB[FAM] = 'fps-kit-nuclearfar.glb'
ib_lib.CFG[FAM] = (0.02, 0.02)
ib_lib.PALETTES[FAM] = list(ib_lib.PALETTES[P.FAM])
SURFACE_OVERRIDES = dict(P.SURFACE_OVERRIDES)


def build_kit_nuclearfar(ao):
    import os
    import np_world as W
    from nm_kit import NKit
    if os.environ.get('NM_ZWARN'):
        ib_lib.ZFIGHT_STRICT[FAM] = False
    pal = ib_lib.Palette(FAM)
    k = NKit(pal, PFX, 0.02)
    W.build_far(k, ao)
    T = k.tris
    print('kit-nuclearfar: %d pieces, %d triangles' % (len(T), sum(T.values())))
    for n in sorted(T, key=lambda q: -T[q]):
        print('  %-40s %6d' % (n, T[n]))
    ib_lib.export(FAM)


FAMILY = FAM
BUILD = build_kit_nuclearfar
