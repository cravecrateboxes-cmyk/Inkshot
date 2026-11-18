"""INKBOLT asset family: kit-derelictlab ("Abandoned Robot Research Facility", map 57): a robot research facility
abandoned for twenty years, late morning, daylight through the broken roof and the tall factory windows. The kit is
split over dl_base.py (palette, decay helpers, robot parts), dl_struct.py (the wall finish and its variants, the
window run, wall art, corners, the roof bays, gate, trail, hatch, stand), dl_robots.py (the titan in its gantry, the
walker in its arena, the tracked mech, soldier frames) and dl_props.py (test bay, benches, parts racks, crates,
archive shelving, filing cabinets, drafting tables, consoles, server racks, rubble, a fallen roof slab, puddles,
saplings, weeds, papers, the mezzanine stair and rails).
Build: python3 build_assets.py --family kit-derelictlab
"""
import ib_lib
import dl_base as B


def build_kit_derelictlab(ao):
    import dl_struct as S
    import dl_robots as R
    import dl_props as P
    import os
    if os.environ.get('NM_ZWARN'):
        ib_lib.ZFIGHT_STRICT[B.FAM] = False
    pal = ib_lib.Palette(B.FAM)
    S.build_struct(pal, ao)
    R.build_robots(pal, ao)
    P.build_props(pal, ao)
    import dl_composition as DC
    DC.build_composition(pal, ao)   # composition pass: test rigs, bench islands, spills, overgrowth, floor marks, wall detail
    B.F.report()
    ib_lib.export(B.FAM)


FAMILY = 'kit-derelictlab'
BUILD = build_kit_derelictlab
# the window and skylight daylight lights the hall; the dead screens do not glow; prototype paint is painted metal
SURFACE_OVERRIDES = {'lightSky': (15, 0.6), 'scrDead': 11, 'primer': 3, 'primerD': 3, 'olive': 3, 'oliveD': 3, 'servo': 3, 'visor': 11, 'tealP': 0, 'tealD': 0,
                     'cream': 1, 'creamD': 1, 'stain': 1, 'dust': 6, 'dustD': 6, 'black': 3, 'card': 4, 'cardD': 4, 'signR': 3, 'signB': 3,
                     'farTree': 7, 'farTreeD': 7, 'farBld': 0, 'fence': 3, 'sky': 0, 'skyL': 0, 'paperY': 0}
COL_FIT = ['TestRig', 'TestRigB', 'BenchB', 'CratesFallen', 'ShelfSpill', 'Crates', 'Rubble_*', 'Slab', 'Bench', 'Drafting', 'Console', 'Files', 'Shelf_Fallen', 'Proto_Soldier_*', 'Stand',
           'Landmark_Titan', 'Landmark_Walker', 'Proto_Tracked']
COL_ADD = {}
