"""INKBOLT asset family: kit-windfarm ("Wind Farm Ridge", map 64): Ardlow Ridge, a wind farm on a high moorland ridge
on a breezy spring day, taken by the robots. Not the lighthouse headland (granite, heather and the sea) or the
mountain pass: a broad grassy ridge of moor grass, rushes and gritstone tors, the land falling away on every side to
patchwork valleys, a reservoir and far hills, white turbines turning slowly along the ridges.

Zone 1, the turbine pad: turbine T1 (landmark: its tower on the foundation with the door stair and landing, the
nacelle, the rotor turning), the crane hardstanding, a delivered blade on its transport cradles, tower sections on
their saddles, the site cabins, cable drums, bulk bags, the transformer kiosk, field fences and gates, tors and
wind-bent thorns. Zone 2, the control station: the substation control building (landmark: stone-clad, louvres,
steel doors, the slate roof), the transformer bay with its gantry, turbine T2, the met mast and its guys.

Modules: wf_world.py (the grass banks, gate, path, exit, plants, rocks, fences, the far land), wf_build.py (the
turbines and rotors, the control building, the substation, the met mast, the site plant), on nm_kit.py /
nm58_kit.py / nm62_kit.py. Build: python3 build_assets.py --family kit-windfarm
"""
import ib_lib
from ib_lib import BASE

FAM = 'kit-windfarm'
PFX = 'KIT_WINDFARM_'
ib_lib.GLB[FAM] = 'fps-kit-windfarm.glb'
ib_lib.CFG[FAM] = (0.02, 0.02)
ib_lib.PALETTES[FAM] = BASE + [
    # gritstone (8 - 12)
    ('rockG', '#8C8576'), ('rockD', '#615B50'), ('rockL', '#B3AB95'), ('rockS', '#47433B'), ('lichen', '#BBA654'),
    # the moor (13 - 19)
    ('grass', '#7FA14A'), ('grassD', '#5B7E35'), ('grassL', '#A6C063'), ('grassY', '#C4B45D'), ('grassT', '#A08C57'), ('rush', '#5C6D39'),
    ('bracken', '#A46B36'),
    # ground (20 - 23)
    ('earth', '#7A6248'), ('track', '#A0927B'), ('gravelD', '#7F7565'), ('mud', '#5E4C3A'),
    # concrete (24 - 26)
    ('conc', '#B6B2A9'), ('concD', '#8F8B83'), ('concL', '#D0CCC3'),
    # the turbines (27 - 30)
    ('turbW', '#EEF0EF'), ('turbG', '#CBD0D2'), ('turbD', '#9AA1A6'), ('tipR', '#C8433A'),
    # metal and paint (31 - 40)
    ('steel', '#A4ABB1'), ('steelD', '#5A6168'), ('galv', '#C3C8CC'), ('rust', '#8E5A36'), ('hazY', '#F0B323'), ('hazK', '#2A2B2E'),
    ('cabG', '#3F7A55'), ('cabB', '#2F5D8C'), ('cladG', '#5D7D69'), ('cladK', '#3E434A'),
    # timber, stone (41 - 46)
    ('wood', '#9C7A55'), ('woodD', '#6E5339'), ('woodL', '#C29C6C'), ('stone', '#A0988A'), ('stoneD', '#766F63'), ('slate', '#4D555E'),
    # glass, cable, signs (47 - 51)
    ('glass', '#93B8C8'), ('glassD', '#3E5A68'), ('wire', '#4A4E52'), ('rubber', '#2B2B2E'), ('signK', '#1F2024'),
    # the reservoir (52 - 53)
    ('water', '#5E8FA6'), ('waterD', '#47718A'),
    # far away (54 - 62)
    ('far1', '#9DB0B8'), ('far2', '#B7C5CB'), ('far3', '#CFD9DC'), ('farG', '#7F9B6A'), ('farG2', '#97AB79'), ('farD', '#5F7766'), ('farW', '#E3E1D8'),
    ('farR', '#8C8F8A'), ('sky1', '#DCE6EC'),
    # wild flowers (63)
    ('flowerY', '#E6CC3C'),
]
assert len(ib_lib.PALETTES[FAM]) <= 64, len(ib_lib.PALETTES[FAM])

# surface classes the name rules would get wrong: the moor's plants are vegetation, the lichen rock, the turbines and
# the cabins painted, the stone cladding rock, the far land painted backdrop (never emissive)
SURFACE_OVERRIDES = {'lichen': 8, 'rush': 7, 'bracken': 7, 'grassT': 7, 'turbW': 3, 'turbG': 3, 'turbD': 3, 'tipR': 3, 'cabG': 3, 'cabB': 3,
                     'cladG': 3, 'cladK': 3, 'stone': 8, 'stoneD': 8, 'signK': 0, 'farG': 0, 'farG2': 0, 'farD': 0, 'farW': 0, 'farR': 0,
                     'sky1': 0, 'concL': 1, 'gravelD': 6, 'mud': 6, 'flowerY': 7}
COL_FIT = ['Thorn_A', 'Thorn_B', 'Tor_A', 'Tor_B', 'Boulders', 'Blade', 'TowerSec', 'Drums', 'Bags', 'Tussock_A', 'Tussock_B']


def build_kit_windfarm(ao):
    import os
    import wf_build as B
    import wf_world as W
    from nm_kit import NKit
    if os.environ.get('NM_ZWARN'):
        ib_lib.ZFIGHT_STRICT[FAM] = False
    pal = ib_lib.Palette(FAM)
    k = NKit(pal, PFX, 0.02)
    W.build(k, ao)
    B.build(k, ao)
    T = k.tris
    print('kit-windfarm: %d pieces, %d triangles' % (len(T), sum(T.values())))
    for n in sorted(T, key=lambda q: -T[q])[:60]:
        print('  %-40s %6d' % (n, T[n]))
    ib_lib.export(FAM)


FAMILY = FAM
BUILD = build_kit_windfarm
