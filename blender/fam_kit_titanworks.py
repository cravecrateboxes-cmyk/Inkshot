"""INKBOLT asset family: kit-titanworks ("Titan Works", map 48): the bright assembly works where the heaviest
bipedal titans are built (no four-legged walkers anywhere, not even as props).

Daylight halls under a sawtooth north-light roof: concrete plinths, teal profiled sheeting to 3.4 m, cream sheeting
above, a clerestory window band, a crane runway girder on every wall, blue-grey portal columns every 8 m. Zone 1,
the assembly hall: the VANGUARD titan (TW-01, ~15 m, ivory and signal orange, rotary cannon and power fist) half
built in its gantry (walkable decks at 5 m), small mechs on their assembly jigs, a cannon arm on its cradles, a leg in
its fixture, a head on its stand, armour plates, reactor cells, the stores. Zone 2, the test bays: the finished
BASTION titan (TW-02, ivory and cobalt, tower shield, rail gun, missile pods) on its turntable test pad, firing lanes
between precast blast walls, sandbag berms with targets, control consoles.

Modules: tw_hall.py (walls, columns, gate, corridor, hatch, stand, roof bays), tw_titan.py (the titans, gantry,
test pad, jigs, giant parts), tw_props.py (floor props). Build: python3 build_assets.py --family kit-titanworks
"""
import ib_lib
from ib_lib import BASE

FAM = 'kit-titanworks'
PFX = 'KIT_TITANWORKS_'
ib_lib.GLB[FAM] = 'fps-kit-titanworks.glb'
ib_lib.CFG[FAM] = (0.02, 0.02)
ib_lib.PALETTES[FAM] = BASE + [
    # the hall (8 - 23)
    ('concW', '#D6D0C3'), ('concP', '#BDB6A8'), ('concD', '#948E83'), ('block', '#C9C2B2'), ('clad', '#ECE5D3'), ('cladD', '#D3CAB4'),
    ('cladT', '#2F8088'), ('cladT2', '#22646B'), ('beam', '#3D6680'), ('beamD', '#2A4A5E'), ('truss', '#C3CACE'), ('corrR', '#A9B3B8'),
    ('farS', '#D2E8F6'), ('far1', '#A7CBE8'), ('hazY', '#F2C230'), ('hazK', '#27272C'),
    # the titans (24 - 37)
    ('mechW', '#EEEBE2'), ('mechW2', '#D5D1C6'), ('mechO', '#E8692A'), ('mechOD', '#B44A1B'), ('mechG', '#4C525C'), ('mechGD', '#31353D'),
    ('mechB', '#2F6DB5'), ('mechBD', '#1F4C82'), ('servo', '#8C949D'), ('servoD', '#5C646D'), ('chrome', '#D7DCE0'), ('hose', '#2C2D32'),
    ('lens', '#3FA7C6'), ('core', '#7FD8EA'),
    # metal, props (38 - 59)
    ('steel', '#9BA4AC'), ('steelD', '#5F676F'), ('galv', '#B9BFC3'), ('grate', '#717A82'), ('crate', '#BE9058'), ('crateD', '#8C663A'),
    ('drumB', '#2F6FA8'), ('drumR', '#C23B32'), ('drumG', '#4F8A4B'), ('tarp', '#3D7FA6'), ('cardb', '#C9A16E'), ('tankG', '#3C8A4E'),
    ('rubber', '#2A2A2E'), ('scrdead', '#1E3946'), ('sack', '#BFA77C'), ('cable', '#303136'), ('glass', '#AFD3E2'), ('glassD', '#557C8F'),
    ('brass', '#C9A23B'), ('kraftD', '#9E7745'),
]
assert len(ib_lib.PALETTES[FAM]) <= 64, len(ib_lib.PALETTES[FAM])

# surface classes the name rules would get wrong (sheeting and beams are painted steel, the sky panes plain paint)
SURFACE_OVERRIDES = {'clad': 3, 'cladD': 3, 'cladT': 3, 'cladT2': 3, 'hazY': 3, 'hazK': 3, 'servo': 2, 'servoD': 2, 'lens': 11, 'core': 0,
                     'block': 1, 'grate': 2, 'sack': 5, 'kraftD': 5}
COL_FIT = ['Forklift', 'PartsRack', 'Drums', 'Spool', 'WeldCart', 'Barrier', 'PowerCells', 'HeadStand', 'Stand', 'ArmCradle', 'Landmark_TitanA_Top', 'Landmark_TitanB_Top']


def build_kit_titanworks(ao):
    import os
    import tw_hall as H
    import tw_titan as T
    import tw_props as P
    from nm_kit import NKit
    if os.environ.get('NM_ZWARN'):
        ib_lib.ZFIGHT_STRICT[FAM] = False
    pal = ib_lib.Palette(FAM)
    k = NKit(pal, PFX, 0.02)
    import tw_floor as F
    H.build(k, ao)
    T.build(k, ao)
    P.build(k, ao)
    F.build(k, ao)
    Tr = k.tris
    print('kit-titanworks: %d pieces, %d triangles' % (len(Tr), sum(Tr.values())))
    for n in sorted(Tr, key=lambda q: -Tr[q])[:40]:
        print('  %-40s %6d' % (n, Tr[n]))
    ib_lib.export(FAM)


FAMILY = FAM
BUILD = build_kit_titanworks
