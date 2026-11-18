"""INKBOLT kit-oilrig ("Kestrel Bank Alpha", an offshore production platform): palette and conventions shared by
or_struct.py (deck edge railings and wind walls, the quarters front, corners, gate, trail truss, hatch, stand, deck
rails, stairs, floor marks), or_props.py (the process deck's props), or_big.py (derrick, helideck, helicopter, crane,
lifeboat, separators, turbine package) and or_back.py (the sea, the jackets under the decks, the flare boom, the
far rig, the supply ship). The family module is fam_kit_oilrig.py; shared shapes come from nk_lib.py.

Look: a North Sea platform in the low gold sun of a clearing storm -- grey-green deck plate with yellow walkway
lines, galvanised railings and orange-painted module steel, white quarters with orange window frames, red / blue
containers and teal-grey sea 26 m below the deck. The flare burns at the end of its boom.

Conventions (src/game/zones.js): 1 cell = 1 m; origin = centre of the cell / footprint at deck level; Blender -Y =
game +Z = the piece's front. Wall modules are 1 m wide facing -Y; their collision is the wall cell to H = 3 m (the
railings stand 1.1 m, as on the cargoship's bulwark rails). Fine detail is ink=False, >= 3 mm proud.
"""
import os

import ib_lib
from ib_lib import BASE
from nk_lib import NK  # noqa: F401

FAM = 'kit-oilrig'
PFX = 'KIT_OILRIG_'
ib_lib.GLB[FAM] = 'fps-kit-oilrig.glb'
ib_lib.CFG[FAM] = (0.02, 0.02)
ib_lib.PALETTES[FAM] = BASE + [
    # deck, steel (8 - 17)
    ('deckG', '#7E8A84'), ('deckD', '#5E6964'), ('steel', '#9AA4AA'), ('steelD', '#5A6269'), ('steelL', '#C8CFD3'),
    ('galv', '#B3BBB8'), ('galvD', '#838C8A'), ('rust', '#9C5B3B'), ('rustD', '#6B3D29'), ('grate', '#6F7774'),
    # safety and module paint (18 - 29)
    ('hazY', '#F2C230'), ('hazK', '#26262B'), ('orange', '#E8742A'), ('orangeD', '#B65221'), ('redP', '#C8392E'),
    ('redD', '#8C2620'), ('greenP', '#3E9A5B'), ('greenD', '#2B6C41'), ('blueP', '#2F6FB6'), ('blueD', '#214F88'),
    ('tealP', '#2E8A88'), ('tealD', '#1F615F'),
    # quarters, glass (30 - 35)
    ('clad', '#ECEEEA'), ('cladD', '#C4CACB'), ('cladS', '#A5AEB1'), ('glass', '#4F7489'), ('glassL', '#9CC3D4'),
    ('frameO', '#E0682A'),
    # pipes, fittings (36 - 41)
    ('pipeY', '#D9B23C'), ('pipeG', '#7FA35B'), ('pipeB', '#5C87B0'), ('brass', '#D2A048'), ('chrome', '#DDE2E6'),
    ('rubber', '#2D2D32'),
    # sea and sky things (42 - 47)
    ('sea', '#2C5E72'), ('oceanD', '#1D4352'), ('foam', '#E9F2F1'), ('oceanL', '#5E97A8'), ('farC', '#8FA3AE'),
    ('farD', '#6C818D'),
    # wood, rope, canvas, paper (48 - 53)
    ('wood', '#B98A54'), ('woodD', '#83603A'), ('rope', '#CDB27A'), ('tarp', '#3C6D8C'), ('paperW', '#F4F1E6'),
    ('label', '#E8D9A8'),
    # lights and flame (54 - 59): lamp lenses are unlit glass (daylight); only the flare burns
    ('lens', '#E8EEF0'), ('lensR', '#D8584A'), ('fire', '#FFB43C'), ('fire2', '#FF7A1E'), ('flameW', '#FFF2B8'),
    ('screen', '#18303E'),
    # helideck (60 - 63)
    ('heliG', '#4E6B5A'), ('heliD', '#3B5446'), ('netG', '#8DAE6C'), ('heliW', '#F2F2EC'),
]
assert len(ib_lib.PALETTES[FAM]) <= 64, len(ib_lib.PALETTES[FAM])
if os.environ.get('NK_LAX'):   # iteration only: list z-fights instead of stopping at the first piece
    ib_lib.ZFIGHT_STRICT[FAM] = False

TRIS = {}
H = 3.0          # wall collision height
RAIL = 1.1       # guard rail height
DECK = 4.0       # the east walkway deck over the separators (zone 1)
HELI = 3.5       # the helideck top (zone 2)


def kit(pal):
    k = NK(pal, PFX)
    k.tris = TRIS
    return k
