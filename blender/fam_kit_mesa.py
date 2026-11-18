"""INKBOLT asset family: kit-mesa ("Dust Canyon Mesa", map 46): a red-rock desert canyon in the late afternoon.

An archaeological dig at ancient cliff dwellings deep in a sandstone canyon, overrun by robots. 14 m cliffs of
banded sandstone (the strata run on unbroken from module to module, ledges overhang, desert varnish streaks, cap rock
on a ragged rim), a dry wash of rippled sand, flat-topped mesas 3.6 m high with steps cut into their flanks and rope
bridges between them, the natural stone arch (zone 1 landmark), the cliff dwellings in their alcove (zone 2
landmark: two storeys of coursed stone rooms with T-doorways, a tower, roof terraces, ladders, vigas), kivas, a horno,
the expedition camp (wall tents, a shade fly over the finds tables, a windpump and water tank, a generator, crates,
barrels, sacks, pots), saguaro, prickly pear, barrel cactus, ocotillo, junipers and sage.

Modules: mes_rock.py (cliff modules, corner, gate, trail walls, wash tiles, mesas, butte, boulders, the arch,
rope bridges, backdrops), mes_camp.py (hatch, stand, plants, camp props, dwellings, kiva, horno).
Build: python3 build_assets.py --family kit-mesa
"""
import ib_lib
from ib_lib import BASE

FAM = 'kit-mesa'
PFX = 'KIT_MESA_'
ib_lib.GLB[FAM] = 'fps-kit-mesa.glb'
ib_lib.CFG[FAM] = (0.02, 0.02)
ib_lib.PALETTES[FAM] = BASE + [
    # sandstone strata (8 - 17)
    ('rockR', '#B4532F'), ('rockR2', '#98432A'), ('rockO', '#D07A45'), ('rockC', '#E8BC8C'), ('rockP', '#C8836A'),
    ('rockD', '#6A3323'), ('rockV', '#4A2C25'), ('rockW', '#F1D5AC'), ('rockL', '#A34A2B'), ('rockS', '#5A2A1E'),
    # sand and stones (18 - 23)
    ('sand', '#D8A56A'), ('sand2', '#C58F55'), ('sandL', '#EAC48D'), ('sandD', '#A8743E'), ('stoneG', '#9C8F80'), ('stoneD', '#6E645A'),
    # masonry of the dwellings (24 - 28)
    ('stoneM', '#C48858'), ('stoneM2', '#A86F47'), ('mortar', '#8C5A3A'), ('plaster', '#DDB083'), ('plasterD', '#B98A60'),
    # timber, rope (29 - 34)
    ('wood', '#8E6A49'), ('wood2', '#6C4F37'), ('woodL', '#B38C63'), ('woodG', '#A39A8C'), ('rope', '#CDA86C'), ('ropeD', '#8E7046'),
    # canvas and tarps (35 - 39)
    ('canvas', '#EADFC4'), ('canvas2', '#CDBC95'), ('canvasG', '#7E8A5C'), ('tarpB', '#3E6F9E'), ('tarpO', '#D9772F'),
    # plants (40 - 48)
    ('leaf', '#8FA56A'), ('leaf2', '#6E8452'), ('leaf3', '#B2C48A'), ('leafC', '#5C8B4E'), ('leafC2', '#466F3E'),
    ('leafC3', '#7EAB64'), ('bloom', '#E8607E'), ('bloomY', '#F3C24E'), ('bark', '#6A5340'),
    # pottery (49 - 52)
    ('clayW', '#ECE2CC'), ('clayR', '#B5653D'), ('clayK', '#2E2521'), ('clayO', '#D88B4F'),
    # metal, paint (53 - 58)
    ('steel', '#8B949C'), ('steelD', '#4F565E'), ('rust', '#8F4B2B'), ('tin', '#BCC1C5'), ('paintY', '#E9B93A'), ('paintG', '#3F7B53'),
    # distant backdrop, glass (59 - 63)
    ('far1', '#C9876A'), ('far2', '#B47462'), ('far3', '#DBA884'), ('far4', '#A27670'), ('glass', '#A6CAD6'),
]
assert len(ib_lib.PALETTES[FAM]) <= 64, len(ib_lib.PALETTES[FAM])

# surface classes (blender/surface_classes.py, tools/gen_surfaces.py): what the name rules would get wrong
SURFACE_OVERRIDES = {'mortar': 1, 'plaster': 1, 'plasterD': 1, 'clayW': 0, 'clayR': 0, 'clayK': 0, 'clayO': 0, 'paintY': 3, 'paintG': 3,
                     'leafC': 7, 'leafC2': 7, 'leafC3': 7, 'bloom': 7, 'bloomY': 7, 'glass': 11}
# pieces whose single authored box is wider than what they show at player height (blender/col_fit.py)
COL_FIT = ['Landmark_Arch', 'Butte', 'Boulder_*', 'Rocks_*', 'Juniper_*', 'Saguaro_*', 'Prickly', 'BarrelCactus', 'Ocotillo', 'Pots_*', 'Barrels', 'Sacks',
           'Windmill', 'WaterTank', 'Tripod', 'Signpost', 'FirePit', 'Sieve', 'Horno', 'Cart', 'Generator', 'Table', 'Kiva']


def build_kit_mesa(ao):
    import mes_rock as R
    import mes_camp as C
    from nm_kit import NKit
    import os
    if os.environ.get('NM_ZWARN'):
        ib_lib.ZFIGHT_STRICT[FAM] = False
    pal = ib_lib.Palette(FAM)
    k = NKit(pal, PFX, 0.02)
    R.build(k, ao)
    C.build(k, ao)
    T = k.tris
    print('kit-mesa: %d pieces, %d triangles' % (len(T), sum(T.values())))
    for n in sorted(T, key=lambda q: -T[q])[:30]:
        print('  %-40s %6d' % (n, T[n]))
    ib_lib.export(FAM)


FAMILY = FAM
BUILD = build_kit_mesa
