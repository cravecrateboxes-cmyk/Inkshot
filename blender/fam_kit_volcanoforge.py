"""INKBOLT asset family: kit-volcanoforge ("Volcano Forge", map 58): a robot smelter built inside the caldera of a
live volcano (not a factory hall: raw volcanic ground, lava in channels, the furnace open to the smoky sky).

The boundary is banks of broken lava rock (layered flows, jagged blocks and crags, cooled lava tongues over the lip,
scoria, fumaroles, glowing cracks; the look-alikes in kit-volcanofar), the gate a steel portal between heaps of it. Zone 1, the lava fields: the cinder cone (landmark: a glowing
crater, the lava breaking out of its east flank into a kerbed channel; the robots' tapping deck on its south flank,
walkable at 2.8 m), the channel crossing the zone with steel footbridges and ending at the sluice, crusted lava
pools, basalt column stands, volcanic bombs, fumaroles, ore heaps, ore tubs on rails, a core drill, heat shields.
Zone 2, the casting floor: the smelter (landmark: blast-furnace shaft on a firebrick hearth, bustle pipe and
tuyeres, gas uptakes, the skip incline, the runner pouring into the ladle; the cast-house deck at 2.8 m with the
pulpit and a tapping arm; the lava channel from the spring feeding its heat jacket), casting molds, ingot stacks,
ladle cars, slag pots, robot arms on pedestals, a conveyor, consoles, parts racks.

Molten surfaces are glow companions (drawn unlit, they light nothing: the floors are never overexposed); the lava
cells carry a small emit weight only. No cell is named for water.

Modules: vfg_rock.py (cliffs, gate, path, hatch, stand, backdrop, lava works, cone, rock props), vfg_works.py
(smelter, works props), on nm_kit.py / nm58_kit.py. Build: python3 build_assets.py --family kit-volcanoforge
"""
import ib_lib
from ib_lib import BASE

FAM = 'kit-volcanoforge'
PFX = 'KIT_VOLCANOFORGE_'
ib_lib.GLB[FAM] = 'fps-kit-volcanoforge.glb'
ib_lib.CFG[FAM] = (0.02, 0.02)
ib_lib.PALETTES[FAM] = BASE + [
    # basalt, ash, crust, lava (8 - 21)
    ('basaltA', '#4B4A54'), ('basaltB', '#5A5761'), ('basaltC', '#37363E'), ('basaltT', '#7C7882'), ('ash', '#8C827B'), ('scoria', '#7E4A3A'),
    ('scoriaD', '#5C372D'), ('sulfur', '#E4CD52'), ('sulfurD', '#B39C36'), ('crust', '#302A2A'), ('crustR', '#62362A'), ('lava', '#FF9A2E'),
    ('lavaHot', '#FFE27A'), ('lavaD', '#E2541E'),
    # steel and paint (22 - 34)
    ('steel', '#9CA2A8'), ('steelD', '#5D646C'), ('iron', '#404349'), ('rust', '#97552F'), ('rustD', '#663A24'), ('copper', '#C27C46'),
    ('brass', '#CBA43D'), ('heatB', '#52617F'), ('paintY', '#F2B630'), ('paintK', '#2B2A30'), ('paintO', '#E4672C'), ('servo', '#8E969E'),
    ('servoD', '#50575F'),
    # glass, rubber, masonry (35 - 46)
    ('glass', '#A8CDD9'), ('glassD', '#507282'), ('scrdead', '#1F3440'), ('cable', '#2D2D32'), ('hose', '#3A3634'), ('rubber', '#2B2B2F'),
    ('brickF', '#B85A3C'), ('brickFD', '#8C402B'), ('mortar', '#CFC1AC'), ('refr', '#DAC9A6'), ('conc', '#ABA59C'), ('quilt', '#C9BFA8'),
    # ore, metal, stores (47 - 57)
    ('ore', '#715D4D'), ('oreD', '#504239'), ('oreR', '#915C3F'), ('oreY', '#CDA345'), ('slag', '#5C544E'), ('ingotS', '#C1C6CC'),
    ('ingotC', '#CA7B4C'), ('crate', '#BA8C57'), ('crateD', '#8C663B'), ('wood', '#7C5C3C'), ('drumB', '#3C70A7'),
    # the crater rim and the plume (58 - 63)
    ('far1', '#4E4047'), ('far2', '#70514E'), ('far3', '#926757'), ('smoke', '#62565C'), ('smokeL', '#908286'), ('smokeO', '#BA6C4C'),
]
assert len(ib_lib.PALETTES[FAM]) <= 64, len(ib_lib.PALETTES[FAM])

# surface classes the name rules would get wrong: basalt, scoria, sulfur, crust, ore and slag are rock; the paints are
# painted steel; refractory is ceramic; the quilt a heat blanket; the lava glows a little, never as a lamp
SURFACE_OVERRIDES = {'basaltA': 8, 'basaltB': 8, 'basaltC': 8, 'basaltT': 8, 'scoria': 8, 'scoriaD': 8, 'sulfur': 8, 'sulfurD': 8, 'crust': 8,
                     'crustR': 8, 'ore': 8, 'oreD': 8, 'oreR': 8, 'oreY': 8, 'slag': 8, 'paintY': 3, 'paintK': 3, 'paintO': 3, 'heatB': 2,
                     'ingotS': 2, 'ingotC': 2, 'refr': 10, 'quilt': 5, 'lava': (15, 0.18), 'lavaHot': (15, 0.2), 'lavaD': (15, 0.16),
                     'smoke': 0, 'smokeL': 0, 'smokeO': 0}
COL_FIT = ['Landmark_Cone', 'Landmark_Smelter', 'Columns_A', 'Columns_B', 'Bomb_A', 'Bomb_B', 'Fumarole', 'OreHeap', 'Drill', 'Cart', 'Ladle',
           'SlagPot', 'Arm_A', 'Arm_B', 'Mast', 'Crates_A', 'Spring', 'Pool', 'Stand', 'Drums']


def build_kit_volcanoforge(ao):
    import os
    import vfg_rock as R
    import vfg_works as W
    import vfg_world as V
    from nm_kit import NKit
    if os.environ.get('NM_ZWARN'):
        ib_lib.ZFIGHT_STRICT[FAM] = False
    pal = ib_lib.Palette(FAM)
    k = NKit(pal, PFX, 0.02)
    R.build(k, ao)
    W.build(k, ao)
    V.build(k, ao)
    T = k.tris
    print('kit-volcanoforge: %d pieces, %d triangles' % (len(T), sum(T.values())))
    for n in sorted(T, key=lambda q: -T[q])[:50]:
        print('  %-40s %6d' % (n, T[n]))
    ib_lib.export(FAM)


FAMILY = FAM
BUILD = build_kit_volcanoforge
