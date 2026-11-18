"""INKBOLT asset family: kit-skiresort ("Ski Resort", map 62): Hochfirn, an alpine ski resort on a bright blue
winter morning, taken by the robots. Not the mountain pass (rock, a high road) or the arctic base (a dark ice
station): groomed pistes in fresh corduroy, a big timber-and-stone lodge with its sun deck, a chairlift climbing out
of the village up the mountain, the piste service garage and its groomer, snow guns, ski racks, snow-laden spruces in
clumps, granite banks and snow-capped peaks all round.

Zone 1, the base village: the lodge (landmark) on the north side, the chairlift's drive terminal, the ticket kiosk
and the trail map, ski racks, picnic tables, the fire pit, snowmobiles, the lift towers climbing north. Zone 2, the
piste service yard at the foot of the runs: the snow-cat garage (landmark: walk into its open bay), the groomer, the
patrol hut, snow guns and their hydrants, the fuel tank, the lift line climbing on up the mountain.

Modules: ski_world.py (the snow banks, gate, path, exit, pines, rocks, the lift line and the horizon), ski_build.py
(the lodge, the lift terminal, the garage, the patrol hut, kiosk and trail map), ski_props.py (vehicles, snowmaking,
props, drifts, the piste floor), on nm_kit.py / nm58_kit.py / nm62_kit.py.
Build: python3 build_assets.py --family kit-skiresort
"""
import ib_lib
from ib_lib import BASE

FAM = 'kit-skiresort'
PFX = 'KIT_SKIRESORT_'
ib_lib.GLB[FAM] = 'fps-kit-skiresort.glb'
ib_lib.CFG[FAM] = (0.02, 0.02)
ib_lib.PALETTES[FAM] = BASE + [
    # rock (8 - 12)
    ('rockG', '#8C9097'), ('rockD', '#62676E'), ('rockL', '#B2B5B8'), ('rockS', '#474C54'), ('rockW', '#727C86'),
    # snow and ice (13 - 19)
    ('snow', '#F6F9FC'), ('snowB', '#D9E5F0'), ('snowD', '#BCCDDF'), ('snowG', '#EEF3F8'), ('snowT', '#D5D8D8'), ('ice', '#C6E4F2'), ('driftS', '#E7EFF7'),
    # trees (20 - 24)
    ('pine', '#2F5E41'), ('pineD', '#1E4130'), ('pineL', '#4A7C52'), ('bark', '#5E4532'), ('barkD', '#3F3024'),
    # timber and stone (25 - 31)
    ('wood', '#B47C48'), ('woodD', '#7E5332'), ('woodL', '#D5A36A'), ('logE', '#E7C28E'), ('woodS', '#6A4A33'), ('stone', '#A49C90'), ('stoneD', '#7B746C'),
    # metal and paint (32 - 42)
    ('steel', '#A9B0B7'), ('steelD', '#5A6067'), ('galv', '#C5CACE'), ('cladR', '#B8312B'), ('cladRD', '#86221E'), ('cladK', '#454A52'), ('hazY', '#F2B71D'),
    ('hazK', '#2A2B2F'), ('cabB', '#2D5FA0'), ('cabG', '#2E8D58'), ('rubber', '#2B2B2E'),
    # glass (43 - 45)
    ('glass', '#93BCD0'), ('glassD', '#3C5C70'), ('glassW', '#D2E5EE'),
    # cloth and signs (46 - 51)
    ('netO', '#F07B1F'), ('fabB', '#2B4D7B'), ('rope', '#C9B48B'), ('signG', '#2F9E50'), ('signB', '#2A6DC2'), ('signK', '#1F2024'),
    # far away (52 - 59)
    ('far1', '#9EB2C7'), ('far2', '#B8C8D7'), ('far3', '#D3DDE7'), ('farsnow', '#EEF3F8'), ('farD', '#6D8297'), ('farG', '#4D675D'), ('farR', '#7F8C9A'),
    ('sky1', '#DCE8F2'),
]
assert len(ib_lib.PALETTES[FAM]) <= 64, len(ib_lib.PALETTES[FAM])

# surface classes the name rules would get wrong: the stonework is rock, the shingles and logs wood, the signs and
# far forest painted (the far forest never emissive)
SURFACE_OVERRIDES = {'stone': 8, 'stoneD': 8, 'woodS': 4, 'logE': 4, 'signG': 0, 'signB': 0, 'signK': 0, 'farG': 0, 'farR': 0, 'sky1': 0, 'ice': 11}
COL_FIT = ['Pine_A', 'Pine_B', 'Pine_C', 'Pine_D', 'Pine_S', 'Rocks_A', 'Rocks_B', 'SnowGun', 'FirePit', 'Snowcat', 'Snowmobile_A',
           'Snowmobile_B', 'Drift_A', 'Drift_B', 'SnowPile', 'Table_A', 'Table_B']


def build_kit_skiresort(ao):
    import os
    import ski_build as B
    import ski_props as P
    import ski_world as W
    from nm_kit import NKit
    if os.environ.get('NM_ZWARN'):
        ib_lib.ZFIGHT_STRICT[FAM] = False
    pal = ib_lib.Palette(FAM)
    k = NKit(pal, PFX, 0.02)
    W.build(k, ao)
    B.build(k, ao)
    P.build(k, ao)
    T = k.tris
    print('kit-skiresort: %d pieces, %d triangles' % (len(T), sum(T.values())))
    for n in sorted(T, key=lambda q: -T[q])[:60]:
        print('  %-40s %6d' % (n, T[n]))
    ib_lib.export(FAM)


FAMILY = FAM
BUILD = build_kit_skiresort
