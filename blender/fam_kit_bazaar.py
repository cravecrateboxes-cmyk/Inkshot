"""INKBOLT asset family: kit-bazaar ("Desert Bazaar Town", map 66): the spice market and the minaret square of an old
walled oasis town at the edge of the desert, late morning, taken by the robots. Not the red canyon of the mesa and
not the frontier's timber: ochre, rose and whitewashed plaster, cobalt and teal zellige tiles, cedar and brass,
saffron, madder and indigo textiles over the stalls, palms and the dunes beyond the town wall.

The market squares are framed by the town's houses (plaster facades with real openings: horseshoe-arched doors with
studded leaves, windows with depth behind louvred shutters or iron grilles, cedar lattice oriels, the parapets'
stepped merlons, drain spouts, wires, the odd satellite dish), opening on alleys that run on between more houses; on
one side of each square the old town wall's walkway looks out over the palm grove and the desert. Zone 1, the spice
souk: the sabil (landmark: an octagonal fountain pavilion under a green-tiled roof, horseshoe arcades on marble
columns, carved cedar eaves, a basin of water with brass taps), rows of stalls under coloured awnings (spice cones,
rugs, pierced lanterns, pottery, textiles), sellers under parasols, flagged streets, a merchant's house whose stair climbs to two roof terraces, the
tea stall, carts, jars, date palms in tiled planters. Zone 2, the minaret square: the
minaret (landmark: a 30 m tiled tower with its gallery and lantern) and the mosque's portal, roof terraces to climb,
the well, the café, a market truck, more stalls.

Modules: bz_town.py (the houses round the squares, the town wall, the alley mouths, the gate, the covered souk
between the squares, hatch, stand, the town and desert beyond), bz_souk.py (the sabil, the minaret, the stalls and
the props), on nm_kit.py / nm58_kit.py / nm66_kit.py.
Build: python3 build_assets.py --family kit-bazaar
"""
import ib_lib
from ib_lib import BASE

FAM = 'kit-bazaar'
PFX = 'KIT_BAZAAR_'
ib_lib.GLB[FAM] = 'fps-kit-bazaar.glb'
ib_lib.CFG[FAM] = (0.02, 0.02)
ib_lib.PALETTES[FAM] = BASE + [
    # plaster, mud brick and stone (8 - 19)
    ('plasterO', '#DDAA6E'), ('plasterOD', '#BC8A55'), ('plasterW', '#F0E7D6'), ('plasterWD', '#D3C5AC'), ('plasterR', '#D8957B'), ('plasterRD', '#B57661'),
    ('adobe', '#C3925F'), ('adobeD', '#9A6D46'), ('stoneS', '#DCC8A1'), ('stoneSD', '#B7A27C'), ('marble', '#EFEAE0'), ('sand', '#E0C394'),
    # wood and metal (20 - 27)
    ('wood', '#7E5232'), ('woodD', '#55361F'), ('woodL', '#AE8051'), ('brass', '#CDA040'), ('brassD', '#8F6A28'), ('copper', '#B9693B'), ('iron', '#2F2B29'),
    ('steel', '#9EA4A8'),
    # tiles (28 - 32)
    ('tileB', '#2456A8'), ('tileT', '#1C8A86'), ('tileW', '#EEE8DA'), ('tileY', '#E3B13A'), ('tileG', '#2F7A52'),
    # textiles (33 - 40)
    ('fabR', '#B9302A'), ('fabI', '#2C3D7C'), ('fabS', '#E6A31B'), ('fabG', '#3E7D4A'), ('fabC', '#F1E4C6'), ('fabP', '#8A3A78'), ('rugR', '#8F2A25'),
    ('rugB', '#24366A'),
    # spices, produce and pottery (41 - 48)
    ('spiceR', '#C6411F'), ('spiceY', '#E8B21E'), ('spiceO', '#DB761E'), ('spiceG', '#7F913B'), ('pot', '#BC683B'), ('potD', '#8F4B2B'), ('glazeG', '#3C7E6C'),
    ('glazeB', '#2D5E9C'),
    # greenery, water, glass (49 - 56)
    ('palm', '#5F8C3B'), ('palmD', '#3F6A2E'), ('palmY', '#A5A44E'), ('trunk', '#7C6044'), ('water', '#3E95A6'), ('glass', '#8EB4BE'), ('glassD', '#36505A'),
    ('glassR', '#C23D35'),
    # sacks, reed, the truck, the far land (57 - 63)
    ('sack', '#B89C6F'), ('reed', '#CBA45F'), ('truck', '#3F70A0'), ('tyre', '#262628'), ('far1', '#E6CDA3'), ('far2', '#D1B48C'), ('far3', '#C3AE9C'),
]
assert len(ib_lib.PALETTES[FAM]) <= 64, len(ib_lib.PALETTES[FAM])

# surface classes the name rules would get wrong: mud brick and sand-lime plaster are plaster, the spices and sacks
# powder and cloth, the pots fired clay, the glazes ceramic, the far land painted (never emissive)
SURFACE_OVERRIDES = {'adobe': 1, 'adobeD': 1, 'marble': 10, 'spiceR': 6, 'spiceY': 6, 'spiceO': 6, 'spiceG': 6, 'pot': 9, 'potD': 9, 'glazeG': 10,
                     'glazeB': 10, 'sack': 5, 'reed': 4, 'far1': 0, 'far2': 0, 'far3': 0, 'glassR': 11}
COL_FIT = ['Stall_Spice', 'Stall_Rug', 'Stall_Lamp', 'Stall_Pottery', 'Stall_Textile', 'TeaStall', 'Cart', 'Truck', 'Jars', 'Palm_A',
           'Palm_B', 'Crates', 'Well', 'RugLine', 'Scooter']


def build_kit_bazaar(ao):
    import os
    import bz_town as T
    import bz_souk as S
    from nm_kit import NKit
    if os.environ.get('NM_ZWARN'):
        ib_lib.ZFIGHT_STRICT[FAM] = False
    pal = ib_lib.Palette(FAM)
    k = NKit(pal, PFX, 0.02)
    T.build(k, ao)
    S.build(k, ao)
    Tr = k.tris
    print('kit-bazaar: %d pieces, %d triangles' % (len(Tr), sum(Tr.values())))
    for n in sorted(Tr, key=lambda q: -Tr[q])[:60]:
        print('  %-40s %6d' % (n, Tr[n]))
    ib_lib.export(FAM)


FAMILY = FAM
BUILD = build_kit_bazaar
