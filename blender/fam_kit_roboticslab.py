"""INKBOLT asset family: kit-roboticslab ("Robotics Research Lab", map 67): a working robotics institute, mid-morning,
taken over by its own machines. Clean and bright, unlike the derelict lab of map 57 (decay, rubble, sky through the
holes) and unlike the tech HQ's offices and the data centre's dark aisles: white composite wall panels with teal
and safety-orange accents, epoxy floors with painted lanes, glass partitions, a skylit atrium, robot arms in their
fenced cells, prototypes on their stands (humanoid, tracked and walker frames only, sensor slits and visor bands, no
faces, nothing dog-like), server racks, airlocked clean rooms, cable trays and ducts overhead.

Zone 1, the atrium and assembly floor: HX-7 (landmark), a 7 m humanoid prototype in its assembly cradle on a turntable,
two arms working on it, under the skylit roof; arm cells, benches, clean-room pods, partitions, planters. Zone 2, the
test chambers: the walker in the glass-walled proving chamber (landmark), the control desks facing it, prototype
bays, server racks.

Modules: rl_hall.py (wall modules, observation windows into the back labs, airlock doors, signs, the roof bays, gate,
service corridor, hatch, stand), rl_lab.py (the landmarks, the robots, the cells and props), on nm_kit.py /
nm58_kit.py / nm66_kit.py.
Build: python3 build_assets.py --family kit-roboticslab
"""
import ib_lib
from ib_lib import BASE

FAM = 'kit-roboticslab'
PFX = 'KIT_ROBOTICSLAB_'
ib_lib.GLB[FAM] = 'fps-kit-roboticslab.glb'
ib_lib.CFG[FAM] = (0.02, 0.02)
ib_lib.PALETTES[FAM] = BASE + [
    # walls, ceilings and floors (8 - 17)
    ('panelW', '#EEF1F1'), ('panelG', '#D5DBDD'), ('panelD', '#A7B0B5'), ('skirt', '#5D666C'), ('epoxy', '#C3CBCC'), ('epoxyD', '#9FA9AB'),
    ('ceil', '#E4E8E8'), ('diffuser', '#F7F8F2'), ('conc', '#B5B3AC'), ('concD', '#8F8D87'),
    # accents (18 - 25)
    ('teal', '#1E9C99'), ('tealD', '#14706E'), ('orange', '#EE7A2B'), ('orangeD', '#B85B1E'), ('yellow', '#F0C02E'), ('blue', '#2E6DB3'),
    ('red', '#C7382E'), ('green', '#46A766'),
    # metals and plastics (26 - 35)
    ('alu', '#BAC1C5'), ('aluD', '#7E878D'), ('steel', '#5A6369'), ('dark', '#2C3237'), ('black', '#1C1F22'), ('chrome', '#D9DEE1'),
    ('rubber', '#2E3033'), ('cable', '#202326'), ('cableO', '#DD7330'), ('cableB', '#2F62A6'),
    # the robots (36 - 43)
    ('robW', '#E8ECEE'), ('robG', '#8E979D'), ('robO', '#E5702A'), ('robT', '#2BA3A0'), ('robK', '#2A2F34'), ('visor', '#24384A'),
    ('visorL', '#5EC3D4'), ('servo', '#47505A'),
    # glass, screens, paper, wood (44 - 52)
    ('glass', '#C4DEE4'), ('glassT', '#93C2CE'), ('glassD', '#3B5864'), ('frost', '#E8F0F2'), ('screen', '#25546F'), ('screenL', '#79C9DF'),
    ('paper', '#F3F0E6'), ('wood', '#B88A5C'), ('woodD', '#8A6440'),
    # plants and soil, the sky in the skylights (53 - 58)
    ('leaf', '#4F8C3F'), ('leafD', '#356A2E'), ('leafL', '#7FAE52'), ('soil', '#4A3A2C'), ('bark', '#6E5A45'), ('skyL', '#CFE3EE'),
    # the art pass: the graphite epoxy of the floor inlays (59)
    ('inlay', '#4B5559'),
]
assert len(ib_lib.PALETTES[FAM]) <= 64, len(ib_lib.PALETTES[FAM])

# surface classes the name rules would get wrong: composite panels, ceiling tiles and epoxy are smooth paint (not concrete), the diffusers
# matte plastic (never emissive: the daylight does the lighting), the screens dark glass, the visors glass
SURFACE_OVERRIDES = {'panelW': 0, 'panelG': 0, 'panelD': 0, 'epoxy': 0, 'epoxyD': 0, 'ceil': 0, 'diffuser': 0, 'frost': 11, 'screen': 11, 'screenL': 11,
                     'visor': 11, 'visorL': 11, 'skyL': 0, 'paper': 5, 'inlay': 0}
COL_FIT = []


def build_kit_roboticslab(ao):
    import os
    import rl_hall as Hh
    import rl_lab as L
    import rl_art as A
    from nm_kit import NKit
    if os.environ.get('NM_ZWARN'):
        ib_lib.ZFIGHT_STRICT[FAM] = False
    pal = ib_lib.Palette(FAM)
    k = NKit(pal, PFX, 0.02)
    Hh.build(k, ao)
    L.build(k, ao)
    A.build(k, ao)
    Tr = k.tris
    print('kit-roboticslab: %d pieces, %d triangles' % (len(Tr), sum(Tr.values())))
    for n in sorted(Tr, key=lambda q: -Tr[q])[:60]:
        print('  %-40s %6d' % (n, Tr[n]))
    ib_lib.export(FAM)


FAMILY = FAM
BUILD = build_kit_roboticslab
