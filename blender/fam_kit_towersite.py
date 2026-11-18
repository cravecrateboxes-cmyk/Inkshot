"""INKBOLT asset family: kit-towersite ("Skyscraper Construction Site", map 69): the top of the Meridian Tower under
construction, 170 m over the city on a clear warm afternoon, taken by the robots. Not the office tower's finished
floors or the spire's white diagrid: raw concrete, plywood formwork, yellow formwork panels and edge protection,
rusty rebar, red-primed steel, the tower crane's yellow lattice, hi-vis orange and safety green, the city far below.

Zone 1, level 41: the poured slab with the next floor's columns in their forms, in their rebar cages or freshly
struck, the tower crane (landmark: the lattice mast through its climbing collar in the slab, the cab, the jib over
the floor with a bundle of rebar in the hook, the counter-jib and its weights), the next slab's deck being formed
over the north-east corner on its props (reached by the scaffold stair and the hoist), the site office, the welding
bay, rebar, plywood and pallets in their work areas, a skip, the generator; the edges are the edge-protection
mesh, the catch fans and the debris netting over the drop. Zone 2, level 42: the steel frame going up round the
concrete core (landmark: the core walls and the self-climbing formwork on them, its platforms and screens), steel
columns, the beams of the next floor overhead, a decked bay at 4.2 m with the hoist, girder stacks, decking
bundles, a scissor lift, the stud-welding station.

Modules: ts_edge.py (the edges, gate, the scaffold bridge, hatch, stand, the backdrop: towers of the skyline and the
cranes on them), ts_site.py (the props of both floors, the crane, the hoist, the core), on nm_kit.py / nm58_kit.py /
nm66_kit.py / nm6869_kit.py.
Build: python3 build_assets.py --family kit-towersite
"""
import ib_lib
from ib_lib import BASE

FAM = 'kit-towersite'
PFX = 'KIT_TOWERSITE_'
ib_lib.GLB[FAM] = 'fps-kit-towersite.glb'
ib_lib.CFG[FAM] = (0.02, 0.02)
ib_lib.PALETTES[FAM] = BASE + [
    # concrete (8 - 11)
    ('conc', '#BDB9B0'), ('concD', '#9B978E'), ('concL', '#D6D3CB'), ('concW', '#8E8A82'),
    # formwork (12 - 16)
    ('ply', '#D49A55'), ('plyD', '#A36F38'), ('plyY', '#EBC23F'), ('plyYD', '#C49A22'), ('plyR', '#C7552E'),
    # timber (17 - 18)
    ('wood', '#B88A55'), ('woodD', '#7D5A35'),
    # steel (19 - 23)
    ('steel', '#A3AAAE'), ('steelD', '#5F676D'), ('galv', '#C6CCCF'), ('primer', '#B5452F'), ('primerD', '#87321F'),
    # the crane (24 - 25)
    ('crane', '#F2B91E'), ('craneD', '#BF8C0F'),
    # rebar (26 - 27)
    ('rebar', '#80502F'), ('rebarD', '#5B3820'),
    # safety (28 - 33)
    ('hazY', '#F4C21A'), ('hiviz', '#F27322'), ('netG', '#3F7D4E'), ('netGD', '#2B5A37'), ('safeR', '#D8352A'), ('safeG', '#2E8B57'),
    # tarp, cabin, glass (34 - 39)
    ('tarpB', '#2F6DB0'), ('cabin', '#E9E5D9'), ('cabinB', '#3D5E8C'), ('glass', '#90B6CC'), ('glassD', '#33495A'), ('rubber', '#2E3033'),
    # signs, paint (40 - 43)
    ('signW', '#F6F3EA'), ('paintB', '#2F7FC1'), ('paintR', '#C9372C'), ('sack', '#C9B48E'),
    # the skyline (44 - 51)
    ('far1', '#C9B9A5'), ('far2', '#A9B6C4'), ('far3', '#D9CDB8'), ('farG', '#6F8DAA'), ('farD', '#4A5D72'), ('farW', '#E9EDF1'), ('farC', '#E2A93A'),
    ('farR', '#B05A3C'),
    # cloth, cable, the gas bottles (52 - 56)
    ('curtain', '#C8402E'), ('cable', '#202226'), ('bottleB', '#2E5E9E'), ('bottleM', '#7A2E45'), ('brass', '#C9A04A'),
    # rain standing on the slab (57)
    ('slabWet', '#7F929D'),
]
assert len(ib_lib.PALETTES[FAM]) <= 64, len(ib_lib.PALETTES[FAM])

# surface classes the name rules would get wrong: plywood and formwork faces are wood or painted ply, the safety and
# hi-vis colours painted metal or cloth, the netting and curtains cloth, the far skyline painted (never emissive)
SURFACE_OVERRIDES = {'conc': 1, 'concD': 1, 'concL': 1, 'concW': 1, 'ply': 4, 'plyD': 4, 'plyY': 3, 'plyYD': 3, 'plyR': 3, 'crane': 3, 'craneD': 3,
                     'rebar': 2, 'rebarD': 2, 'primer': 3, 'primerD': 3, 'hazY': 3, 'hiviz': 3, 'netG': 5, 'netGD': 5, 'safeR': 3, 'safeG': 3,
                     'tarpB': 5, 'cabin': 3, 'cabinB': 3, 'signW': 0, 'paintB': 0, 'paintR': 0, 'sack': 5, 'far1': 0, 'far2': 0, 'far3': 0,
                     'farG': 0, 'farD': 0, 'farW': 0, 'farC': 0, 'farR': 0, 'curtain': 5, 'cable': 12, 'bottleB': 3, 'bottleM': 3, 'slabWet': 11}
COL_FIT = ['WeldBay', 'SiteOffice', 'Generator', 'FormTable', 'ScissorLift', 'Props_A', 'Props_B']


def build_kit_towersite(ao):
    import os
    import ts_edge as E
    import ts_site as S
    from nm6869_kit import LeanKit
    if os.environ.get('NM_ZWARN'):
        ib_lib.ZFIGHT_STRICT[FAM] = False
    pal = ib_lib.Palette(FAM)
    k = LeanKit(pal, PFX, 0.02)
    E.build(k, ao)
    S.build(k, ao)
    import ts_pass
    ts_pass.build(k, ao)
    Tr = k.tris
    print('kit-towersite: %d pieces, %d triangles' % (len(Tr), sum(Tr.values())))
    for n in sorted(Tr, key=lambda q: -Tr[q])[:60]:
        print('  %-40s %6d' % (n, Tr[n]))
    ib_lib.export(FAM)


FAMILY = FAM
BUILD = build_kit_towersite
