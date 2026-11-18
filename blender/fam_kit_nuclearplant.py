"""INKBOLT asset family: kit-nuclearplant ("Nuclear Plant", map 65): Kestrel Point, a made-up gas-cooled nuclear power
station on a low estuary shore on a bright clear morning, taken by the robots. Not the foundry, the factory or the
titan works: clean white and pale-blue cladding, safety yellow, green lawns and bunds, bright daylight, and over it all
the cooling towers with their plumes.

Zone 1, the cooling tower yard (open air): the turbine hall's south front along the north (white cladding, a blue
dado, the ribbon windows, doors, louvres, the big doorway into the station), the grassed security bund with its
palisade on the other sides; the flask transporter with a spent fuel flask on its low-loader (landmark), the main
transformers between their fire walls, the pipe bridge across the yard, the demineralised water tanks in their bund,
ISO containers, barriers, drums, gas cages, floodlight masts, lawned verges; the cooling towers steaming beyond.
Zone 2, the reactor hall (roofed at 15 m): the pile cap with its standpipe caps and the refuelling machine on its
gantry (landmark), the cooling pond with its fuel racks and handling bridge, the lit control room behind its glass on
the west side, the flask on its trolley, shielding blocks, cabinets, contamination monitors, the radiation barrier
chains, the bridge crane overhead.

Modules: np_world.py (the bund, the turbine hall front, the hall walls, gate, passages, exit, the outdoor dressing;
the surroundings go to kit-nuclearfar, fam_kit_nuclearfar.py), np_build.py (the set pieces and props), on nm_kit.py /
nm58_kit.py / nm62_kit.py. Build: python3 build_assets.py --family kit-nuclearplant
"""
import ib_lib
from ib_lib import BASE

FAM = 'kit-nuclearplant'
PFX = 'KIT_NUCLEARPLANT_'
ib_lib.GLB[FAM] = 'fps-kit-nuclearplant.glb'
ib_lib.CFG[FAM] = (0.02, 0.02)
ib_lib.PALETTES[FAM] = BASE + [
    # concrete (8 - 12)
    ('conc', '#B9B5AC'), ('concD', '#8E8A82'), ('concL', '#D6D2C8'), ('concS', '#A29D92'), ('concW', '#E4E1D9'),
    # cladding and paint (13 - 21)
    ('cladW', '#EDEFEF'), ('cladG', '#C8CED2'), ('cladB', '#5E8DBF'), ('cladBD', '#41698F'), ('cladK', '#5B636B'),
    ('hallC', '#E8E3D6'), ('hallG', '#7FA7A0'), ('hallGD', '#5B817B'), ('roofG', '#8D969C'),
    # steel (22 - 26)
    ('steel', '#A7AEB4'), ('steelD', '#5A6168'), ('steelL', '#C9CED2'), ('galv', '#BFC5C9'), ('galvD', '#8C9399'),
    # safety and machine paint (27 - 34)
    ('hazY', '#F2B829'), ('hazK', '#2A2B2E'), ('machY', '#F0B92D'), ('machYD', '#B98C1F'), ('redP', '#D9473A'), ('redD', '#9E3229'),
    ('magP', '#B8418F'), ('caskG', '#7C858B'),
    # pipes and plant (35 - 40)
    ('pipeG', '#3F8F62'), ('pipeB', '#3E77B6'), ('pipeW', '#E4E4DE'), ('tankG', '#7D8C84'), ('tankD', '#56635C'), ('porcel', '#8E5642'),
    # glass, screens, lamps (41 - 46)
    ('glass', '#8DB3C6'), ('glassD', '#3B5865'), ('lens', '#E9EEF0'), ('scrB', '#63C9E8'), ('scrG', '#86E09A'), ('lampW', '#FFF4DC'),
    # ground and growing things (47 - 54)
    ('asph', '#5B5E62'), ('grass', '#7EA74F'), ('grassD', '#5E8A3B'), ('grassL', '#A3C46A'), ('leaf', '#4E8040'), ('leafD', '#36603A'),
    ('leafL', '#78A355'), ('bark', '#6B5642'),
    # rubber, cable, signs (55 - 57)
    ('rubber', '#2B2C2F'), ('cableO', '#E07B2C'), ('signB', '#2E5FA8'),
    # water: the cooling pond, the estuary (58 - 60)
    ('pool', '#4CA9CF'), ('poolD', '#2E86AE'), ('water', '#6F9DB2'),
    # far away (61 - 63)
    ('farG', '#8FA77F'), ('farD', '#6B806E'), ('ctow', '#D8D5CD'),
]
assert len(ib_lib.PALETTES[FAM]) <= 64, len(ib_lib.PALETTES[FAM])

# surface classes the name rules would get wrong: cladding and hall paint are painted metal, the flask steel, the
# porcelain glazed, the lamp lens outdoors plain glass (never lit), the far land and the towers painted backdrop
SURFACE_OVERRIDES = {'cladW': 3, 'cladG': 3, 'cladB': 3, 'cladBD': 3, 'cladK': 3, 'hallC': 1, 'hallG': 3, 'hallGD': 3, 'roofG': 3,
                     'machY': 3, 'machYD': 3, 'redP': 3, 'redD': 3, 'magP': 3, 'caskG': 2, 'pipeG': 3, 'pipeB': 3, 'pipeW': 3,
                     'tankG': 3, 'tankD': 3, 'porcel': 10, 'lens': 11, 'signB': 0, 'farG': 0, 'farD': 0, 'ctow': 1, 'cableO': 12,
                     'concW': 1, 'concS': 1}
COL_FIT = ['Shrubs_A', 'Shrubs_B', 'Drums', 'GasCage', 'Tanks', 'Bins']


def build_kit_nuclearplant(ao):
    import os
    import np_build as B
    import np_world as W
    from nm_kit import NKit
    if os.environ.get('NM_ZWARN'):
        ib_lib.ZFIGHT_STRICT[FAM] = False
    pal = ib_lib.Palette(FAM)
    k = NKit(pal, PFX, 0.02)
    W.build(k, ao)
    B.build(k, ao)
    T = k.tris
    print('kit-nuclearplant: %d pieces, %d triangles' % (len(T), sum(T.values())))
    for n in sorted(T, key=lambda q: -T[q])[:60]:
        print('  %-40s %6d' % (n, T[n]))
    ib_lib.export(FAM)


FAMILY = FAM
BUILD = build_kit_nuclearplant
