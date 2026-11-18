"""INKBOLT asset family: kit-drydock ("Shipyard Drydock", map 59): a shipyard on a harbour where the robots have taken
over a half-built ship in a floating drydock. Not the cargo ship (that is a working ship at sea) and not the seabase.

Zone 1, the fitting-out quay: concrete apron on the harbour (the north and east edges are the quay: coping, rubber
fenders, chain posts, bollards, ladders down to the water; the harbour, the moored tug and barge, the city across the
bay beyond), the yard's sheds on the west and south (corrugated cladding, window bands, doors, louvres), the portal
crane on its rails (landmark: portal legs, the machinery house and cab, the luffing jib out over the water), hull
blocks on cribbing with their welding gear, steel plate and pipe stacks, the propeller waiting on its stand, the
anchor and chain, the site office, the loading platform along the shed fronts. A gangway (the path between the zones)
leads out over the water to zone 2, the floating drydock: its steel pontoon deck between the wing walls (11 m:
stiffened plating, catwalks, ladders, the dock cranes' rails on top), its ends open to the sea behind a bulwark, the
half-built ship on keel blocks (landmark: the painted bow, the open midbody with its frames and decks showing, the
stern block not yet joined; scaffolding with decks at 2.6 m and 5.2 m along both sides), blocks, plates, bottles.

Modules: ddk_yard.py (quay, sheds, wing walls, gate tower, gangway, hatch, stand, backdrop), ddk_ship.py (the ship and
its scaffolding, the crane, the props), on nm_kit.py / nm58_kit.py. Build: python3 build_assets.py --family kit-drydock
"""
import ib_lib
from ib_lib import BASE

FAM = 'kit-drydock'
PFX = 'KIT_DRYDOCK_'
ib_lib.GLB[FAM] = 'fps-kit-drydock.glb'
ib_lib.CFG[FAM] = (0.02, 0.02)
ib_lib.PALETTES[FAM] = BASE + [
    # concrete and the quay (8 - 15)
    ('conc', '#B9B4AA'), ('concD', '#918C84'), ('concL', '#D3CEC4'), ('stain', '#7F7B73'), ('coping', '#DAD4C6'), ('rubber', '#2A2A2E'),
    ('iron', '#3E4247'), ('plank', '#B48C5C'),
    # the ship (16 - 23)
    ('hullN', '#2F4C70'), ('hullND', '#22385A'), ('hullR', '#A23D2F'), ('primer', '#B65A3B'), ('primerD', '#8C4430'), ('hullG', '#808C94'),
    ('hullW', '#E9E7DF'), ('weld', '#5E636A'),
    # steel, the cranes, paint (24 - 37)
    ('steel', '#9BA3AB'), ('steelD', '#5D656D'), ('rust', '#97572F'), ('rustD', '#663C26'), ('galv', '#BAC0C4'), ('craneY', '#EBB22B'),
    ('craneW', '#E9E5DB'), ('craneR', '#C9412F'), ('craneK', '#2F3034'), ('paintY', '#F2B630'), ('paintK', '#2B2A30'), ('paintB', '#2F6FA8'),
    ('paintG', '#4F8A4B'), ('deck', '#7E868C'),
    # sheds and containers (38 - 45)
    ('shed', '#CBCFD2'), ('shedD', '#90979D'), ('shedB', '#3E6B8C'), ('roofS', '#6F777D'), ('contR', '#B9442F'), ('copper', '#C27C46'),
    ('brass', '#C9A23B'), ('contO', '#DA832C'),
    # timber, rope, stores (46 - 53)
    ('wood', '#9B7549'), ('woodD', '#6F5133'), ('rope', '#CBB68B'), ('crate', '#BA8C57'), ('crateD', '#8C663B'), ('drumB', '#3C70A7'),
    ('tarp', '#3E80A7'), ('cable', '#2D2D32'),
    # glass, the harbour, the far shore (54 - 63)
    ('glass', '#A3C9D6'), ('glassD', '#4F7181'), ('sea', '#3F8096'), ('seaD', '#2D6279'), ('foam', '#E7F1EF'), ('far1', '#9BB2C1'),
    ('far2', '#B8C8D3'), ('far3', '#CCD7DE'), ('farW', '#E7ECEE'), ('hill', '#8EA389'),
]
assert len(ib_lib.PALETTES[FAM]) <= 64, len(ib_lib.PALETTES[FAM])

# surface classes the name rules would get wrong: the hull plating and paints are painted steel, the deck is steel
# plate, the coping stone concrete, the far shore painted backdrop
SURFACE_OVERRIDES = {'hullN': 3, 'hullND': 3, 'hullR': 3, 'primer': 3, 'primerD': 3, 'hullG': 2, 'hullW': 3, 'weld': 2, 'craneY': 3, 'craneW': 3,
                     'craneR': 3, 'craneK': 3, 'paintY': 3, 'paintK': 3, 'paintB': 3, 'paintG': 3, 'deck': 2, 'shed': 3, 'shedD': 3, 'shedB': 3,
                     'roofS': 3, 'contR': 3, 'contO': 3, 'coping': 1, 'stain': 1, 'foam': 14, 'farW': 0,
                     'hill': 0}
COL_FIT = ['Spools', 'Pallets', 'Landmark_Crane', 'Prop', 'Anchor', 'Blocks_A', 'Blocks_B', 'Pipes', 'Reel', 'Bottles', 'Welder', 'Forklift', 'Coil', 'Bitts',
           'Scaffold', 'Drums', 'Crates_A', 'Landmark_HullBow', 'Landmark_HullStern']


def build_kit_drydock(ao):
    import os
    import ddk_yard as Y
    import ddk_ship as S
    import ddk_works as W
    from nm_kit import NKit
    if os.environ.get('NM_ZWARN'):
        ib_lib.ZFIGHT_STRICT[FAM] = False
    pal = ib_lib.Palette(FAM)
    k = NKit(pal, PFX, 0.02)
    Y.build(k, ao)
    S.build(k, ao)
    W.build(k, ao)
    T = k.tris
    print('kit-drydock: %d pieces, %d triangles' % (len(T), sum(T.values())))
    for n in sorted(T, key=lambda q: -T[q])[:50]:
        print('  %-40s %6d' % (n, T[n]))
    ib_lib.export(FAM)


FAMILY = FAM
BUILD = build_kit_drydock
