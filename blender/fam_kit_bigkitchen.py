"""INKBOLT asset family: kit-bigkitchen ("Giant Kitchen", map 47): a sunny retro kitchen at toy scale.

A "tiny" map like the Big Bedroom and the Living Room: the player and the robots are toy sized and the kitchen is
giant round them (x6, the same scale conventions: an 18 m ceiling, walls 18.4 m so the ceiling always meets them,
pieces against a wall keep their backs 0.32 m off its face). Mint cabinets with cherry handles, butcher-block
worktops at 5.4 m, a white tiled splashback, cream walls with a dado rail and crown moulding, a teal-and-cream
checkered floor. The cooking side: the counter runs (door, drawer and corner units, the sink under the window, upper
cabinets), the range cooker (landmark: oven with its window and knobs, the hob with a pot and a kettle, the hood),
the kitchen island with a walkable top reached by a stair of giant cookbooks. The dining end: the retro fridge
(landmark: rounded, chrome handles, freezer door, magnets, a child's drawings and notes), the table and chairs, the
pet corner, the bin and the mop bucket. Everyday things are dropped all over the floor as cover: cereal boxes, milk
cartons, tins, a flour sack, apples and oranges, a spilled shopping bag, a crate of vegetables, a spoon.

Modules: bk_room.py (walls, window, gate door and pet flap, hallway trail walls, hatch, stand, counters, range,
island, book stair, fridge, table, chairs), bk_props.py (the floor things).
Build: python3 build_assets.py --family kit-bigkitchen
"""
import ib_lib
from ib_lib import BASE

FAM = 'kit-bigkitchen'
PFX = 'KIT_BIGKITCHEN_'
ib_lib.GLB[FAM] = 'fps-kit-bigkitchen.glb'
ib_lib.CFG[FAM] = (0.02, 0.02)
ib_lib.PALETTES[FAM] = BASE + [
    # walls, trims, tiles (8 - 15)
    ('wallC', '#F6EAD0'), ('wallC2', '#EADBBC'), ('trimW', '#FBF8F1'), ('tileW', '#F5F3EE'), ('grout', '#CFC9BE'), ('tileM', '#A9DCCB'),
    ('lampW', '#FFF3D6'), ('plaster', '#E4D6B8'),
    # cabinets, worktop, floor (16 - 24)
    ('mint', '#9FD9C4'), ('mintD', '#73B9A4'), ('mintL', '#C6EADB'), ('cherry', '#D7383E'), ('cherryD', '#A42A30'), ('butcher', '#C99159'),
    ('butcherD', '#9E6B3C'), ('flrA', '#F1E6CC'), ('flrB', '#5DA698'),
    # metal, glass (25 - 31)
    ('steel', '#BCC4CB'), ('steelD', '#6E7882'), ('chrome', '#E4E9ED'), ('black', '#25262A'), ('glass', '#BDE5F0'), ('glassD', '#5E8C9C'),
    ('enamel', '#F7F5EF'),
    # food (32 - 45)
    ('apple', '#D93A35'), ('appleG', '#8CC152'), ('orange', '#F39A2C'), ('banana', '#F4D04A'), ('crust', '#C2843F'), ('crumb', '#F1DDB0'),
    ('carrot', '#EE7A28'), ('leaf', '#5FA548'), ('leaf2', '#3F7D36'), ('leaf3', '#93C76A'), ('milk', '#FBFBF7'), ('flour', '#EFE6D2'),
    ('kibble', '#9A5E36'), ('water', '#9FD3E6'),
    # packaging, paper, wood (46 - 55)
    ('cardR', '#E0473D'), ('cardB', '#3C7DD9'), ('cardY', '#F5C842'), ('cardG', '#4FAF6B'), ('paper', '#FFFDF6'), ('kraft', '#C9A06B'),
    ('kraftD', '#9E7745'), ('wood', '#B98352'), ('woodD', '#7F5634'), ('rubber', '#3A3B40'),
    # fabric, plastic, a far view (56 - 63)
    ('towel', '#F2C7C9'), ('towelR', '#D9474E'), ('plasticB', '#4C9BE0'), ('plasticY', '#F6D34E'), ('pink', '#F28AB2'), ('purple', '#8A62CF'),
    ('far1', '#9FCB7A'), ('far2', '#7FB2D9'),
]
assert len(ib_lib.PALETTES[FAM]) <= 64, len(ib_lib.PALETTES[FAM])

# surface classes the name rules would get wrong (the cabinets are painted wood, the floor vinyl, the far view paint)
SURFACE_OVERRIDES = {'lampW': (15, 0.5), 'mint': 3, 'mintD': 3, 'mintL': 3, 'cherry': 0, 'cherryD': 0, 'butcher': 4, 'butcherD': 4, 'flrA': 10, 'flrB': 10,
                     'enamel': 10, 'apple': 0, 'appleG': 0, 'orange': 0, 'banana': 0, 'crust': 0, 'crumb': 0, 'carrot': 0, 'milk': 0,
                     'flour': 5, 'kibble': 0, 'water': 14, 'cardR': 0, 'cardB': 0, 'cardY': 0, 'cardG': 0, 'kraft': 5, 'kraftD': 5,
                     'towel': 5, 'towelR': 5, 'plasticB': 0, 'plasticY': 0, 'pink': 0, 'purple': 0, 'tileM': 10, 'trimW': 0}
COL_FIT = ['Colander', 'FlourDrift', 'Towel', 'Pan', 'Stool', 'Apple', 'Orange', 'Tins_*', 'Milk', 'Bowls', 'Bin', 'Bucket', 'Shopping', 'Spoon', 'Crate', 'CatBed', 'Chair', 'Flour', 'Kettle']


def build_kit_bigkitchen(ao):
    import os
    import bk_room as R
    import bk_props as P
    from nm_kit import NKit
    if os.environ.get('NM_ZWARN'):
        ib_lib.ZFIGHT_STRICT[FAM] = False
    pal = ib_lib.Palette(FAM)
    k = NKit(pal, PFX, 0.02)
    import bk_world as Wd
    R.build(k, ao)
    P.build(k, ao)
    Wd.build(k, ao)
    Wd.second_pass(k, ao)
    T = k.tris
    print('kit-bigkitchen: %d pieces, %d triangles' % (len(T), sum(T.values())))
    for n in sorted(T, key=lambda q: -T[q])[:30]:
        print('  %-40s %6d' % (n, T[n]))
    ib_lib.export(FAM)


FAMILY = FAM
BUILD = build_kit_bigkitchen
