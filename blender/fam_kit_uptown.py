"""INKBOLT asset family: kit-uptown ("Luxury Uptown Plaza", map 60): the grand square of a luxury city quarter in the
late afternoon, taken by the robots. Not Small City, City 2, Downtown or the high-rise: cream limestone and white
marble, gilt and bronze, emerald, navy and burgundy shopfronts, glass towers rising behind.

The square is framed by Beaux-Arts blocks (a rusticated ground floor of boutiques: display windows with depth, glass
doors, striped awnings, illustrated brand signs; three floors of tall windows with balconies and pediments; the
cornice and the mansard), opening on side streets that run on past the play area (bollards and planters across them,
the street continuing between more blocks, towers beyond). Zone 1, the plaza: the grand fountain (landmark: three
tiered basins, sea horses spouting, a gilded armillary sphere on the column), café terraces, a raised terrace with
steps, flower and news kiosks, topiary planters, lamp posts, benches, parked luxury cars. Zone 2, the galleria
court: the Galleria's entrance (landmark: a triumphal arch with its clock, a glass and iron barrel vault behind, a
grand stair up to the terrace in front of it, walkable), a fashion pavilion, sculpture on plinths, more terraces.

Modules: upt_city.py (facades, street gaps, corners, the gate arch, the street path, hatch, stand, the backdrop
towers and street corridors), upt_plaza.py (the fountain, the galleria, the props), on nm_kit.py / nm58_kit.py.
Build: python3 build_assets.py --family kit-uptown
"""
import ib_lib
from ib_lib import BASE

FAM = 'kit-uptown'
PFX = 'KIT_UPTOWN_'
ib_lib.GLB[FAM] = 'fps-kit-uptown.glb'
ib_lib.CFG[FAM] = (0.02, 0.02)
ib_lib.PALETTES[FAM] = BASE + [
    # stone and paving (8 - 17)
    ('stoneL', '#E9DFCB'), ('stoneM', '#D6C8AE'), ('stoneD', '#B9A88A'), ('marble', '#F1EEE7'), ('marbleV', '#CFC9BE'), ('granite', '#6E6A68'),
    ('paveA', '#D9CFBF'), ('paveB', '#B8AC99'), ('slate', '#55606A'), ('slateD', '#3E4750'),
    # metal and glass (18 - 27)
    ('gilt', '#D6AE4C'), ('giltD', '#A9822C'), ('bronze', '#8C6A3E'), ('bronzeV', '#5E8F7A'), ('iron', '#2E3134'), ('ironL', '#575C61'),
    ('chrome', '#D4D8DB'), ('glass', '#9FC3D1'), ('glassD', '#3F6274'), ('glassW', '#C9DDE5'),
    # the shops (28 - 37)
    ('emerald', '#1F6B52'), ('emeraldD', '#164D3B'), ('navy', '#22345A'), ('navyD', '#18243F'), ('burg', '#7A2638'), ('burgD', '#561A27'),
    ('cream', '#F4ECD8'), ('blush', '#E8B9B0'), ('ivory', '#FBF7EE'), ('wood', '#7A5233'),
    # greenery and water (38 - 45)
    ('leaf', '#4F8A3A'), ('leaf2', '#3A6E2C'), ('leaf3', '#78AE52'), ('trunk', '#6E5640'), ('soil', '#5C4532'), ('bloom', '#E2485F'), ('bloomY', '#F3C24F'),
    ('water', '#5E9EB8'),
    # cars, fabric, stores (46 - 55)
    ('carR', '#B22A2E'), ('carK', '#1F2126'), ('carS', '#B9BEC3'), ('tyre', '#262628'), ('linen', '#EFE8DA'), ('umbr', '#2F6B5A'), ('umbrS', '#E9E2D2'),
    ('menu', '#2B2A28'), ('crate', '#B88A55'), ('steel', '#9AA2AA'),
    # the far city (56 - 63)
    ('far1', '#9CB3C6'), ('far2', '#B8C9D6'), ('far3', '#CFDAE2'), ('farW', '#E6ECF0'), ('farG', '#7F98AE'), ('sky1', '#D9E6EE'), ('farS', '#C2B39A'),
    ('farSD', '#A99A82'),
]
assert len(ib_lib.PALETTES[FAM]) <= 64, len(ib_lib.PALETTES[FAM])

# surface classes the name rules would get wrong: limestone and paving are stone, the gilt is metal, the shop paints
# painted, the awning cloth fabric, the far city painted backdrop (never emissive)
SURFACE_OVERRIDES = {'stoneL': 8, 'stoneM': 8, 'stoneD': 8, 'marbleV': 10, 'paveA': 1, 'paveB': 1, 'gilt': 2, 'giltD': 2, 'bronzeV': 2, 'chrome': 2,
                     'emerald': 3, 'emeraldD': 3, 'navy': 3, 'navyD': 3, 'burg': 3, 'burgD': 3, 'cream': 0, 'blush': 0, 'ivory': 0, 'umbr': 5,
                     'umbrS': 5, 'linen': 5, 'menu': 0, 'carR': 3, 'carK': 3, 'carS': 3, 'farW': 0, 'farG': 0, 'sky1': 0, 'farS': 0, 'farSD': 0,
                     'glassW': 11}
COL_FIT = ['Landmark_Fountain', 'Cafe_A', 'Cafe_B', 'Planter_A', 'Planter_B', 'Planter_C', 'Lamp', 'Kiosk_Flower', 'Kiosk_News', 'Car_A', 'Car_B',
           'Bench', 'Sculpture', 'Pavilion', 'Bollards']


def build_kit_uptown(ao):
    import os
    import upt_city as C
    import upt_plaza as P
    from nm_kit import NKit
    if os.environ.get('NM_ZWARN'):
        ib_lib.ZFIGHT_STRICT[FAM] = False
    pal = ib_lib.Palette(FAM)
    k = NKit(pal, PFX, 0.02)
    C.build(k, ao)
    P.build(k, ao)
    T = k.tris
    print('kit-uptown: %d pieces, %d triangles' % (len(T), sum(T.values())))
    for n in sorted(T, key=lambda q: -T[q])[:50]:
        print('  %-40s %6d' % (n, T[n]))
    ib_lib.export(FAM)


FAMILY = FAM
BUILD = build_kit_uptown
