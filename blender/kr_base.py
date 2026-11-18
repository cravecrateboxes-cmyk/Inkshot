"""INKBOLT kit-secondcity ("Kessel Row", the tram quarter of a made-up old northern city on a rain-washed
morning): palette and conventions shared by kr_struct.py (the house fronts in their three finishes, the market
hall front, corners, the gate arch, the lane walls, hatch, stand, floor pieces), kr_street.py (street furniture:
lamps, tram poles and wires, the tram, shelters, kiosk, advertising columns, cafe sets, trees, benches, bicycles)
kr_big.py (the clock pavilion and the bandstand landmarks, market stalls) and kr_back.py (the roofscape behind the
house fronts, the cathedral, the far blocks). The family module is fam_kit_secondcity.py; shared shapes nk_lib.py.

Look: unlike Small City's sunny brick main street, Downtown at Dusk's neon brownstones and Downtown Standoff's
midday towers, this is a cool, wet Art Nouveau tram district under a low grey sky: cream limestone, sage glazed
tile and oxblood brick fronts with tall windows, cast-iron balconettes and verdigris copper mansards; dark-green
and oxblood shopfronts with gilt lettering; wet cobbles with tram rails, puddles, catenary wires overhead.

Conventions (src/game/zones.js): 1 cell = 1 m; origin = centre of the cell / footprint at street level; Blender -Y =
game +Z = the piece's front. House-front modules are 1 m wide facing -Y (collision: the wall cell to H = 6 m);
each building's colours come from the theme's wall paint (one model, many houses). Fine detail is ink=False.
"""
import os

import ib_lib
from ib_lib import BASE
from nk_lib import NK  # noqa: F401

FAM = 'kit-secondcity'
PFX = 'KIT_SECONDCITY_'
ib_lib.GLB[FAM] = 'fps-kit-secondcity.glb'
ib_lib.CFG[FAM] = (0.02, 0.02)
ib_lib.PALETTES[FAM] = BASE + [
    # house fronts: the wall, its trim and its shadow tone are repainted per building (8 - 16)
    ('wallA', '#E4D9C2'), ('trimA', '#C4B597'), ('wallAD', '#A99A7E'), ('brick', '#8C3A2D'), ('brickD', '#66291F'),
    ('tileG', '#7E9F8A'), ('tileGD', '#5C7B69'), ('stoneS', '#D9D0BC'), ('stoneD', '#9F947D'),
    # roofs (17 - 21)
    ('copper', '#5F9C8A'), ('copperD', '#407467'), ('slate', '#4D5864'), ('slateD', '#39424C'), ('chimney', '#7A4A3C'),
    # iron, shopfronts, gilt (22 - 28)
    ('iron', '#2E3937'), ('ironL', '#506260'), ('shopG', '#2D4A3F'), ('shopR', '#76283A'), ('shopB', '#2B4567'),
    ('gold', '#CDA449'), ('goldD', '#9C7A2E'),
    # glass (29 - 31)
    ('glass', '#4A6474'), ('glassL', '#97B3C2'), ('lens', '#D7E1E5'),
    # street (32 - 37)
    ('cobble', '#5F6268'), ('cobbleD', '#4A4D53'), ('pave', '#A1A6A8'), ('paveD', '#868B8E'), ('kerb', '#B6B8B5'),
    ('puddle', '#3C4B56'),
    # wood, canvas (38 - 43)
    ('wood', '#9B6C45'), ('woodD', '#6D4A2F'), ('awnR', '#B8453B'), ('awnW', '#ECE4D3'), ('awnG', '#3F7A5A'),
    ('awnB', '#305D8C'),
    # produce, flowers (44 - 48)
    ('apple', '#C7362D'), ('orangeF', '#E68A2B'), ('lemon', '#E7C63C'), ('leafG', '#5E9A3E'), ('grape', '#5D3F7B'),
    # trees (49 - 53)
    ('leaf', '#4E7E46'), ('leafD', '#355D33'), ('leafL', '#6F9D57'), ('bark', '#5C4A3D'), ('barkD', '#3E3229'),
    # tram, posters, clock (54 - 61)
    ('tramR', '#8C2B30'), ('tramC', '#E8DEC5'), ('posterY', '#E6C04A'), ('posterB', '#3F6FA7'), ('posterP', '#B65A89'),
    ('paperW', '#F0EADC'), ('clockW', '#F3EFE1'), ('rubber', '#2B2B30'),
    # metal (62 - 63)
    ('steel', '#8F989D'), ('steelD', '#596066'),
]
assert len(ib_lib.PALETTES[FAM]) <= 64, len(ib_lib.PALETTES[FAM])
if os.environ.get('NK_LAX'):
    ib_lib.ZFIGHT_STRICT[FAM] = False

TRIS = {}
H = 6.0          # house-front collision height
G1, F1, F2, CORN, ROOF = 4.2, 7.6, 11.0, 11.6, 14.2   # ground floor top, floor tops, cornice top, mansard ridge


def kit(pal):
    k = NK(pal, PFX)
    k.tris = TRIS
    return k
