"""INKBOLT asset family: kit-undersea ("Underwater City", map 63): Nerida, a made-up city on the floor of a sunlit
shallow sea, taken by the robots. Not the deep station (dark steel, black water) or the sea platform: great glass
domes over plazas and labs, white and teal shells, warm timber, green hydroponics, the bright turquoise water all
round with the seabed, kelp, rock arches, shoals of fish, the other domes of the city and the sunlight coming down
in shafts.

Zone 1, the habitat dome: the glass curtain round the plaza (mullions, transoms, ribs, viewing benches, the airlocks),
the lift spine at its middle rising to the dome's crown (landmark), the habitat pods with their portholes and decks,
the cafe with its tables, hydroponic beds under grow lights, the aquarium columns, benches, lamps, deliveries.
Zone 2, the research lab under the second dome: the moon pool with its crane (landmark), the survey submersible on
its cradle, lab benches with their instruments, specimen tanks, freezers, server racks, dive lockers.
Between them and on to the exit, the glass tunnels over the seabed.

Modules: us_world.py (the glass curtain, the tunnel, the airlock gate, the exit hatch, the stand; build_far: the
dome crowns, the seabed's rocks, arches, kelp and coral, the fish, the light shafts, the other domes), us_build.py
(the set pieces and props), on nm_kit.py / nm58_kit.py / nm62_kit.py. Build: python3 build_assets.py --family kit-undersea
"""
import ib_lib
from ib_lib import BASE

FAM = 'kit-undersea'
PFX = 'KIT_UNDERSEA_'
ib_lib.GLB[FAM] = 'fps-kit-undersea.glb'
ib_lib.CFG[FAM] = (0.02, 0.02)
ib_lib.PALETTES[FAM] = BASE + [
    # shells and paint (8 - 15)
    ('shellW', '#E9EFF0'), ('shellG', '#C5D1D5'), ('shellB', '#2F7FA6'), ('shellBD', '#22607E'), ('shellT', '#2BA79E'), ('shellTD', '#1E7D77'),
    ('shellO', '#F28C30'), ('shellY', '#F2C236'),
    # metal (16 - 21)
    ('steel', '#A9B4BA'), ('steelD', '#56636B'), ('steelL', '#CED7DB'), ('alu', '#BFC9CE'), ('aluD', '#8B979E'), ('brass', '#C99A4A'),
    # decks and tiles (22 - 27)
    ('deck', '#8FA2AA'), ('deckD', '#6C7F87'), ('tileW', '#DCE5E6'), ('tileG', '#9CC0BA'), ('tileB', '#5E9FB8'), ('conc', '#B9BDBA'),
    # glass and water (28 - 32)
    ('glass', '#B8E8F0'), ('glassD', '#2C6878'), ('pool', '#2FA9C6'), ('poolD', '#1C7C98'), ('glint', '#F2FCFF'),
    # light (33 - 37)
    ('lampW', '#FFF1D6'), ('lampC', '#A8F2FF'), ('scrB', '#5CCDEB'), ('scrG', '#8AE6A0'), ('holoC', '#45BCC8'),
    # timber, fabric, growing things (38 - 46)
    ('wood', '#B78C5E'), ('woodD', '#8A6542'), ('fabB', '#4A84AA'), ('fabO', '#E2874A'), ('grass', '#7DB34F'), ('leaf', '#4F914A'),
    ('leafD', '#356E3A'), ('leafL', '#8EC45E'), ('soil', '#6B5341'),
    # the sea floor (47 - 56)
    ('sand', '#DCCB9E'), ('sandD', '#BBA97C'), ('rock', '#6E8087'), ('rockD', '#4B5B63'), ('rockL', '#94A6AB'), ('coralP', '#E46F8E'),
    ('coralO', '#F0A04C'), ('leafK', '#5F8F3C'), ('leafKD', '#41702F'), ('fishS', '#CCDCE3'),
    # safety, cable, signs (57 - 61)
    ('hazY', '#F2BC2A'), ('hazK', '#2A2C30'), ('redP', '#D9473A'), ('rubber', '#2C2E31'), ('signK', '#1F2226'),
    # far away (62 - 63)
    ('farB', '#3C93AC'), ('shaft', '#0B252C'),
]
assert len(ib_lib.PALETTES[FAM]) <= 64, len(ib_lib.PALETTES[FAM])

# surface classes the name rules would get wrong: shells are painted metal, the glints and the light shafts (drawn
# additive) never lit, the fish painted, the far silhouettes painted backdrop, the floor tiles satin (not mirror glaze)
SURFACE_OVERRIDES = {'shellW': 3, 'shellG': 3, 'shellB': 3, 'shellBD': 3, 'shellT': 3, 'shellTD': 3, 'shellO': 3, 'shellY': 3, 'glint': 11,
                     'deck': 2, 'deckD': 2, 'fishS': 3, 'farB': 0, 'shaft': 0, 'coralP': 7, 'coralO': 7, 'leafK': 7, 'leafKD': 7,
                     'fabB': 5, 'fabO': 5, 'tileG': 0, 'tileW': 0}
COL_FIT = ['Planter', 'Bench', 'Table_A', 'Crates', 'Landmark_Spine', 'Sub']


def build_kit_undersea(ao):
    import os
    import us_build as B
    import us_world as W
    from nm_kit import NKit
    if os.environ.get('NM_ZWARN'):
        ib_lib.ZFIGHT_STRICT[FAM] = False
    pal = ib_lib.Palette(FAM)
    k = NKit(pal, PFX, 0.02)
    W.build(k, ao)
    B.build(k, ao)
    T = k.tris
    print('kit-undersea: %d pieces, %d triangles' % (len(T), sum(T.values())))
    for n in sorted(T, key=lambda q: -T[q])[:80]:
        print('  %-40s %6d' % (n, T[n]))
    ib_lib.export(FAM)


FAMILY = FAM
BUILD = build_kit_undersea
