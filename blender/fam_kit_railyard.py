"""INKBOLT asset family: kit-railyard ("Freight Rail Yard", map 56): a freight yard and its engine shed in a limestone
cutting below a hill town, late morning in early autumn. The kit is split over ry_base.py (palette, track and
running-gear parts, containers), ry_track.py (track, the crossover, buffer stops, the yard gate in the track gap),
ry_stock.py (the diesel, vans, container flats, the tank wagon, the hopper), ry_yard.py (container stacks, catenary
portals, the floodlight mast, lineside props, the goods dock, the yard office), ry_build.py (the signal tower, the
roundhouse and turntable, the water tower, the fuel point, the subway portal, trail walls, hatch, stand) and
ry_world.py (the cutting's edge banks, the near band, the town, woods, pylons and ridges beyond, the main line
running off to the horizon).
Build: python3 build_assets.py --family kit-railyard
"""
import ib_lib
import ry_base as B


def build_kit_railyard(ao):
    import ry_track as T
    import ry_stock as S
    import ry_yard as Y
    import ry_build as D
    import ry_world as W
    from nm_kit import NKit
    import os
    if os.environ.get('NM_ZWARN'):
        ib_lib.ZFIGHT_STRICT[B.FAM] = False
    pal = ib_lib.Palette(B.FAM)
    T.build_track(pal, ao)
    S.build_stock(pal, ao)
    Y.build_yard(pal, ao)
    D.build_buildings(pal, ao)
    k = NKit(pal, B.PFX, 0.02)
    W.build_world(k, ao)
    B.TRIS.update(k.tris)
    B.F.report()
    ib_lib.export(B.FAM)


FAMILY = 'kit-railyard'
BUILD = build_kit_railyard
# oil and grime read as tarmac, the paint of wagons, containers and signs as painted metal
SURFACE_OVERRIDES = {'grime': 12, 'wagR': 3, 'wagRD': 3, 'wagG': 3, 'locoY': 3, 'locoB': 3, 'locoBD': 3, 'contB': 3, 'contO': 3, 'contG': 3,
                     'contM': 3, 'contW': 3, 'signR': 3, 'signG': 3, 'black': 3, 'woodP': 4, 'slate': 10}
COL_FIT = ['Bush_*', 'Birch_*', 'Rocks_N', 'Drums', 'CableDrums', 'Pallets', 'Wheelsets', 'Stand', 'Signal', 'YardSign', 'Cabinet_*', 'Clutter_*']
COL_ADD = {}
