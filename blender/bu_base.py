"""INKBOLT kit-bayou ("Fontenot Bayou", a fishing camp deep in a misty cypress swamp at dawn): palette and
conventions shared by bu_struct.py (the swamp edge, gate, trail, hatch, stand, boardwalk rails, steps, planks, the
water surface and the mud banks), bu_props.py (cypress trees, reeds, logs, crab traps, drums, nets, the airboat,
pirogues, coolers, lanterns), bu_big.py (the stilt shacks, the bait store landmark, the wrecked sternwheeler
landmark) and bu_back.py (the swamp beyond in the mist). The family module is fam_kit_bayou.py; shapes nk_lib.py.

Look: still olive water under a pale fog, grey-brown weathered cypress boards, rust-red tin roofs, Spanish moss
hanging from bald cypresses, reeds and lily pads; faded paint (teal, barn red, swamp yellow) on the shacks.

Conventions (src/game/zones.js): 1 cell = 1 m; origin = centre of the cell / footprint at its base; Blender -Y =
game +Z = the piece's front. The swamp-edge modules are 1 m wide facing -Y; their collision is the wall cell to
H = 4 m. Shallow water is a sunk floor 0.26 m down (theme.sunk) with the water surface 8 cm under the bank.
"""
import os

import ib_lib
from ib_lib import BASE
from nk_lib import NK  # noqa: F401

FAM = 'kit-bayou'
PFX = 'KIT_BAYOU_'
ib_lib.GLB[FAM] = 'fps-kit-bayou.glb'
ib_lib.CFG[FAM] = (0.02, 0.02)
ib_lib.PALETTES[FAM] = BASE + [
    # wood (8 - 13): weathered boards, their shadow, fresh-cut ends, dark piles, a darker board
    ('wood', '#8E8473'), ('woodD', '#6A6153'), ('woodL', '#B3A68C'), ('pile', '#4F473C'), ('woodR', '#7A5E45'),
    ('woodS', '#5A5145'),
    # paint (14 - 19): the shacks' faded paint, repainted per copy
    ('paintA', '#6E9A93'), ('paintAD', '#527670'), ('paintB', '#9C4A3C'), ('paintBD', '#74362C'), ('paintC', '#C9A84E'),
    ('trimW', '#D8D2C0'),
    # tin, iron, rope (20 - 26)
    ('tin', '#9B5A3E'), ('tinD', '#6E3E2C'), ('tinG', '#8A9091'), ('iron', '#3F3D3B'), ('steel', '#8C9396'),
    ('rope', '#BFA875'), ('net', '#5C6A5E'),
    # swamp (27 - 35)
    ('murk', '#3B3421'), ('murkD', '#2A2517'), ('murkL', '#4F5631'), ('mud', '#4E4232'), ('mudD', '#3B3226'),
    ('mudL', '#6B5B44'), ('silt', '#5E5844'), ('grassB', '#7F8B4E'), ('grassD', '#5B653A'),
    # plants (36 - 45)
    ('leaf', '#4F6B3A'), ('leafD', '#3A5130'), ('leafL', '#6F8A4A'), ('moss', '#9AA488'), ('mossD', '#77826A'),
    ('bark', '#6B5A4A'), ('barkD', '#4A3E33'), ('barkL', '#8A7865'), ('reed', '#9C9A5E'), ('cattail', '#5E3F2A'),
    # lily, flowers (46 - 48)
    ('lily', '#5F8A44'), ('lilyD', '#466A33'), ('bloom', '#E9D8DE'),
    # boats, signs, glass (49 - 57)
    ('hullG', '#4F6E5B'), ('hullW', '#CFC9B6'), ('prop', '#B9B19B'), ('signW', '#E8E0C8'), ('signR', '#B53A30'),
    ('signB', '#2F5A78'), ('glass', '#4C5F5E'), ('glassL', '#8FA6A2'), ('lens', '#D6DCD0'),
    # the steamboat (58 - 63)
    ('boatW', '#D9D3C2'), ('boatWD', '#A8A292'), ('boatR', '#8E3A31'), ('stack', '#2E2C2B'), ('brass', '#B8954A'),
    ('rust', '#8A4F33'),
]
assert len(ib_lib.PALETTES[FAM]) <= 64, len(ib_lib.PALETTES[FAM])
if os.environ.get('NK_LAX'):
    ib_lib.ZFIGHT_STRICT[FAM] = False

TRIS = {}
H = 4.0          # swamp-edge collision height
DECK = 1.0       # boardwalk deck top
SINK = 0.26      # shallow water: the sunk floor's depth (robots step out over its 0.24 m bank strip; ai.js lo 0.3)
WATER = -0.08    # the water surface


def kit(pal):
    k = NK(pal, PFX)
    k.tris = TRIS
    return k
