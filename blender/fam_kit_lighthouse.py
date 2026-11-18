"""INKBOLT asset family: kit-lighthouse ("Cliffside Lighthouse", map 61): a remote light station on a granite
headland in the north, on a bright windy morning, taken by the robots. Not the island's banded lighthouse on its
beach: a tall unpainted granite tower with a black lantern and a verdigris dome, whitewashed keepers' cottages under
slate, dry-stone walls, heather and gorse, the old coastal battery with its vaulted magazines dug into the headland,
the sea all round twenty metres down.

Zone 1, the station: the keepers' cottages, the stores, the walled garden, the battery's casemates in the bank (the
underground rooms: vaulted brick chambers behind their arched doors), field walls, the coastal path; cliffs to the sea
east and west, the moor and the road inland. Zone 2, the point: the lighthouse (landmark: the granite tower, its
gallery and lantern, the lens, the watch room and stair house at its foot), the fog signal house and its horns, the
gun pits, the mast, the rocks; cliffs on three sides. The headland's coast, the sea stacks, the far headlands and a
fishing village in its cove round them.

Modules: lth_coast.py (the cliff edges and faces, the dry-stone walls, the corners, the gate, the coastal path,
hatch, stand, the backdrop), lth_station.py (the lighthouse and the station's buildings and props), on nm_kit.py /
nm58_kit.py. Build: python3 build_assets.py --family kit-lighthouse
"""
import ib_lib
from ib_lib import BASE

FAM = 'kit-lighthouse'
PFX = 'KIT_LIGHTHOUSE_'
ib_lib.GLB[FAM] = 'fps-kit-lighthouse.glb'
ib_lib.CFG[FAM] = (0.02, 0.02)
ib_lib.PALETTES[FAM] = BASE + [
    # rock (8 - 13)
    ('granite', '#7E8082'), ('graniteD', '#5D6063'), ('graniteL', '#A3A4A1'), ('rockW', '#45494C'), ('lichen', '#C69E45'), ('lichenG', '#9AA36A'),
    # the headland's cover (14 - 22)
    ('turf', '#6F8E4B'), ('turf2', '#5A783D'), ('turfL', '#8FA85C'), ('heather', '#7C5A7E'), ('heatherL', '#A27AA2'), ('gorse', '#DDB93B'),
    ('bracken', '#9A6C36'), ('earth', '#77614A'), ('path', '#A08D70'),
    # the sea (23 - 25)
    ('sea', '#2E6C84'), ('seaD', '#22536A'), ('foam', '#E6F0F1'),
    # the station (26 - 45)
    ('lime', '#ECE8DC'), ('limeD', '#CFC9BA'), ('slate', '#4E5762'), ('slateD', '#3B424A'), ('tar', '#28292B'), ('ochre', '#C89A3B'),
    ('redOx', '#963A2D'), ('doorG', '#2E5C46'), ('brass', '#B9923B'), ('copper', '#4E8E7C'), ('iron', '#2D3033'), ('ironL', '#5B6065'),
    ('glass', '#9BC1CF'), ('glassD', '#40606D'), ('lens', '#D6ECF0'), ('brick', '#9B5A43'), ('brickD', '#784333'), ('wood', '#8B6A47'),
    ('woodD', '#5D4631'), ('rope', '#C8B289'),
    # stores and gear (46 - 52)
    ('canvas', '#D7CCAF'), ('conc', '#A9A59D'), ('flagR', '#B5392F'), ('flagB', '#24406A'), ('coal', '#2F2F31'), ('rust', '#8E5332'),
    ('creel', '#5F7A6E'),
    # far away (53 - 63)
    ('far1', '#8EA5B3'), ('far2', '#A8BCC7'), ('far3', '#C3D2DA'), ('farG', '#7D9886'), ('farR', '#8B9197'), ('farW', '#E2E7EA'), ('farS', '#6F8A9A'),
    ('sky1', '#D3DFE7'), ('farT', '#9C7F6A'), ('farD', '#5F7381'), ('farL', '#B7C4B6'),
]
assert len(ib_lib.PALETTES[FAM]) <= 64, len(ib_lib.PALETTES[FAM])

# surface classes the name rules would get wrong: the rock and walls are stone, the turf and heather foliage, the
# whitewash and paints painted, the brass and copper metal, the far coast painted backdrop (never emissive)
SURFACE_OVERRIDES = {'granite': 8, 'graniteD': 8, 'graniteL': 8, 'rockW': 8, 'lichen': 8, 'lichenG': 8, 'turf': 6, 'turf2': 6, 'turfL': 6,
                     'heather': 6, 'heatherL': 6, 'gorse': 6, 'bracken': 6, 'earth': 6, 'path': 6, 'lime': 0, 'limeD': 0, 'ochre': 3, 'redOx': 3,
                     'doorG': 3, 'brass': 2, 'copper': 2, 'lens': 11, 'canvas': 5, 'rope': 5, 'creel': 3, 'flagR': 5, 'flagB': 5, 'far1': 0, 'far2': 0,
                     'far3': 0, 'farG': 0, 'farR': 0, 'farW': 0, 'farS': 0, 'sky1': 0, 'farT': 0, 'farD': 0, 'farL': 0}
COL_FIT = ['Cottages', 'Store', 'Foghorn', 'Mast', 'Outcrop_A', 'Outcrop_B', 'Gorse_A', 'Gorse_B', 'Boat', 'Creels', 'Cistern', 'Tor_A', 'Tor_B', 'Boulders']


def build_kit_lighthouse(ao):
    import os
    import lth_coast as C
    import lth_station as S
    import lth_world as W
    from nm_kit import NKit
    if os.environ.get('NM_ZWARN'):
        ib_lib.ZFIGHT_STRICT[FAM] = False
    pal = ib_lib.Palette(FAM)
    k = NKit(pal, PFX, 0.02)
    C.build(k, ao)
    S.build(k, ao)
    W.build(k, ao)
    T = k.tris
    print('kit-lighthouse: %d pieces, %d triangles' % (len(T), sum(T.values())))
    for n in sorted(T, key=lambda q: -T[q])[:50]:
        print('  %-40s %6d' % (n, T[n]))
    ib_lib.export(FAM)


FAMILY = FAM
BUILD = build_kit_lighthouse
