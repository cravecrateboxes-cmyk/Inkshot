"""INKBOLT kit-hydrodam ("Arden Falls", a concrete arch dam and its powerhouse in a pine canyon): palette and
conventions shared by hd_struct.py (the powerhouse front, the river parapets, the rock cut, the turbine hall walls,
corners, gate, the passage walls, hatch, stand, gallery rails, stair, columns, floor marks, the hall lamps), hd_props.py
(transformers, the switchyard gantry, breakers, stoplogs, barriers, drums, crates, gas bottles, cable reels, tool
chests, work lights, flood light poles, switchgear, governor units, the inlet valve), hd_big.py (the tailrace gantry
crane and the turbine runner landmarks, the generator units, the hall's bridge crane, the control room) and
hd_back.py (the dam, its spillway, the river, the canyon walls, the powerhouse roof, far pylons). The family module
is fam_kit_hydrodam.py; shared shapes come from nk_lib.py.

Look: grey board-marked concrete and dark red brick under a clear cold morning, the dam's curved face filling the
sky to the north with white water thundering down the spillway; yellow crane steel, turbine-green generator
housings, cream hall walls with a green dado, brown porcelain insulators on grey transformers.

Conventions (src/game/zones.js): 1 cell = 1 m; origin = centre of the cell / footprint at floor level; Blender -Y =
game +Z = the piece's front. Wall modules are 1 m wide facing -Y; their collision is the wall cell to H = 4 m.
The powerhouse front and the hall walls rise to the hall roof at 12 m; the passage between the zones is roofed at
12 m too (theme env.ceiling). Fine detail is ink=False, >= 3 mm proud.
"""
import os

import ib_lib
from ib_lib import BASE
from nk_lib import NK  # noqa: F401

FAM = 'kit-hydrodam'
PFX = 'KIT_HYDRODAM_'
ib_lib.GLB[FAM] = 'fps-kit-hydrodam.glb'
ib_lib.CFG[FAM] = (0.02, 0.02)
ib_lib.PALETTES[FAM] = BASE + [
    # concrete (8 - 12): board-marked grey, its shadow, a pale lift line, a rain stain, wet at the waterline
    ('conc', '#B7B2A6'), ('concD', '#8E8A81'), ('concL', '#D2CEC3'), ('concS', '#9D988D'), ('concW', '#77746D'),
    # steel (13 - 17)
    ('steel', '#98A0A4'), ('steelD', '#5A6266'), ('steelL', '#C6CCCF'), ('galv', '#AFB6B3'), ('galvD', '#7E8783'),
    # safety (18 - 19)
    ('hazY', '#EFBE2A'), ('hazK', '#26262B'),
    # machine paint (20 - 29): turbine green, crane yellow, red, blue, cream
    ('genG', '#4E7E76'), ('genGD', '#355954'), ('craneY', '#E5A92A'), ('craneYD', '#A97A1C'), ('redP', '#C23A2E'),
    ('redD', '#86281F'), ('blueP', '#3D6A9A'), ('blueD', '#2B4E73'), ('cream', '#E4DDC6'), ('creamD', '#BAB29A'),
    # copper, brass, brick (30 - 34)
    ('copper', '#B86B3E'), ('copperD', '#7E4529'), ('brass', '#C9A04A'), ('brick', '#97573F'), ('brickD', '#6E3E2C'),
    # glass, lamps, screens (35 - 41): yard lenses are unlit (daylight); the hall's high-bay lamps burn (lampW, 61)
    ('glass', '#557886'), ('glassL', '#A3C3CF'), ('frame', '#3D484E'), ('screen', '#1D3842'), ('lens', '#E6ECEE'),
    ('lensR', '#D8584A'), ('lensG', '#6FBF7A'),
    # water (42 - 45)
    ('water', '#3D6C77'), ('waterD', '#294D57'), ('waterL', '#7CA5AD'), ('foam', '#EDF3F1'),
    # rock, grass, pines (46 - 54)
    ('rock', '#7C766B'), ('rockD', '#5C574E'), ('rockL', '#9D9689'), ('grass', '#6C8848'), ('grassD', '#4F6835'),
    ('pine', '#3D5A39'), ('pineD', '#2B4128'), ('pineL', '#577A4C'), ('bark', '#5D4939'),
    # cable, rubber (55 - 57)
    ('rubber', '#2D2D32'), ('cableO', '#D8782A'), ('cableB', '#2E3943'),
    # wood, paper (58 - 61)
    ('wood', '#B98A54'), ('woodD', '#83603A'), ('paperW', '#F3F0E6'), ('lampW', '#FFE3A6'),
    # porcelain (62 - 63)
    ('porc', '#8A4939'), ('porcL', '#B4705A'),
]
assert len(ib_lib.PALETTES[FAM]) <= 64, len(ib_lib.PALETTES[FAM])
if os.environ.get('NK_LAX'):   # iteration only: list z-fights instead of stopping at the first piece
    ib_lib.ZFIGHT_STRICT[FAM] = False

TRIS = {}
H = 4.0          # wall collision height
WALL = 12.0      # the powerhouse front, the hall walls and the passage walls rise to the roof
RAIL = 1.1       # guard rail height
DECK = 4.0       # the hall's west gallery and the yard's east walkway
CRANE = 8.0      # the hall's bridge crane runs on its runway at this height (rail top 8.62; the crane layer is "@layer 8")


def kit(pal):
    k = NK(pal, PFX)
    k.tris = TRIS
    return k
