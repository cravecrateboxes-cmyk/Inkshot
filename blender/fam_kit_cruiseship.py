"""INKBOLT asset family: kit-cruiseship ("Coral Star Cruise Ship", map 68): the Coral Star Line's MS Aurora Serenade
at sea on a bright Caribbean noon, taken by the robots. Not the cargo ship's rust and containers: gloss white
superstructure, navy hull, coral and gold livery, teak decks, turquoise pool water, polished brass, cream marble and
burgundy carpet in the atrium, engine-room green and pipework colours below.

Zone 1, the lido deck under the sky: the ship's rails on both sides with the sea to the horizon past them (lifeboats in
their davits hanging outboard), the white superstructure fronts closing it fore and aft; the funnel (landmark: the
flared coral-banded stack on its deckhouse, whose sun terrace climbs by a stair), the lido pool, hot tubs, the pool bar,
loungers under parasols, palms in planters, towel stations, lifejacket lockers, ventilator cowls, a table-tennis
table, shuffleboard courts. Zone 2, below decks: the grand atrium (landmark: the crystal chandelier under the skylight,
the galleries with their shops, the grand stair, the glass lift, the guest-services desk, the piano) and, through the
crew door in the bulkhead, the engine room (two diesel generator sets, the control console, pumps, purifiers, the
workbench, pipe manifolds, a grating catwalk under bright work lamps).

Modules: cs_ship.py (the rails, the superstructure fronts, the bulkheads and interior walls, the gate, the trail,
hatch, stand, and the backdrop: the hull sides, the upper decks, the stern, lifeboats, the sea, islands and ships on the
horizon), cs_deck.py (the lido deck's pieces), cs_inside.py (the atrium and the engine room), on nm_kit.py /
nm58_kit.py / nm66_kit.py.
Build: python3 build_assets.py --family kit-cruiseship
"""
import ib_lib
from ib_lib import BASE

FAM = 'kit-cruiseship'
PFX = 'KIT_CRUISESHIP_'
ib_lib.GLB[FAM] = 'fps-kit-cruiseship.glb'
ib_lib.CFG[FAM] = (0.02, 0.02)
ib_lib.PALETTES[FAM] = BASE + [
    # paint (8 - 14)
    ('hullW', '#F4F2EC'), ('hullWD', '#D5D6D2'), ('navy', '#1F3A63'), ('navyD', '#14294A'), ('coral', '#F06A4E'), ('coralD', '#C24E38'),
    ('gold', '#D9A441'),
    # teak (15 - 18)
    ('teak', '#B57A45'), ('teakD', '#8E5A30'), ('teakL', '#CF9A62'), ('caulk', '#3B2A1E'),
    # metal (19 - 23)
    ('steel', '#A7AFB4'), ('steelD', '#6E777D'), ('chrome', '#D8DEE2'), ('brass', '#CFA54A'), ('brassD', '#9A7330'),
    # pool and sea (24 - 30)
    ('pool', '#3FB7C9'), ('tileP', '#BFE3EA'), ('tileB', '#2E8FB0'), ('tileW', '#EEF4F2'), ('sea', '#2F86A6'), ('seaD', '#246F8E'), ('foam', '#F2F7F6'),
    # fabric (31 - 34)
    ('fabB', '#2F6FB5'), ('fabY', '#F2C744'), ('fabW', '#F7F3EA'), ('fabS', '#E8735A'),
    # glass, rubber, lifeboat orange (35 - 38)
    ('glass', '#8FC3D8'), ('glassD', '#2F4F63'), ('rubber', '#3A3D42'), ('orange', '#F07F22'),
    # atrium (39 - 44)
    ('marble', '#EDE6D8'), ('marbleD', '#CDBFA8'), ('carpetR', '#8C2433'), ('carpetRD', '#6B1A26'), ('wood', '#6B3F25'), ('woodD', '#4A2A18'),
    # lamps (45 - 46)
    ('lampW', '#FFE7B0'), ('lampE', '#F4F8FF'),
    # engine room (47 - 53)
    ('engG', '#4F7F6A'), ('engGD', '#3B6152'), ('pipeR', '#B7372E'), ('pipeY', '#E2B53A'), ('pipeB', '#3E79B8'), ('hazY', '#F2C230'), ('grate', '#7D868A'),
    # plants (54 - 56)
    ('leaf', '#4E9A47'), ('leafD', '#2F6E37'), ('trunk', '#8A6A47'),
    # the far islands (57 - 60)
    ('far1', '#8FA9A8'), ('far2', '#6F8E7E'), ('far3', '#B9C9C6'), ('sand', '#E8D7AE'),
    # chandelier light, velvet, the console screens (61 - 63)
    ('lampC', '#FFF4D6'), ('fabV', '#2C4A86'), ('scrE', '#3E9C86'),
]
assert len(ib_lib.PALETTES[FAM]) <= 64, len(ib_lib.PALETTES[FAM])

# surface classes the name rules would get wrong: teak and mahogany are wood, the marble and pool tiles ceramic, the
# carpets and cushions cloth, the darker sea bands still water, the lifeboat's GRP and the hull paint plain paint
SURFACE_OVERRIDES = {'teak': 4, 'teakD': 4, 'teakL': 4, 'caulk': 4, 'wood': 4, 'woodD': 4, 'marble': 10, 'marbleD': 10, 'tileP': 10, 'tileB': 10,
                     'tileW': 10, 'carpetR': 5, 'carpetRD': 5, 'fabB': 5, 'fabY': 5, 'fabW': 5, 'fabS': 5, 'fabV': 5, 'seaD': 14, 'foam': 0,
                     'orange': 0, 'hullW': 3, 'hullWD': 3, 'navy': 3, 'navyD': 3, 'coral': 3, 'coralD': 3, 'far1': 0, 'far2': 0, 'far3': 0,
                     'sand': 6, 'trunk': 4}
COL_FIT = ['PoolBar', 'Loungers_A', 'Loungers_B', 'Loungers_C', 'Planter', 'TowelStation', 'PingPong', 'Sofas_A', 'Piano', 'CafeBar',
           'Pump_A', 'Pump_B', 'Purifier', 'Bench']


def build_kit_cruiseship(ao):
    import os
    import cs_ship as S
    import cs_deck as D
    import cs_inside as I
    from nm6869_kit import LeanKit as CKit
    if os.environ.get('NM_ZWARN'):
        ib_lib.ZFIGHT_STRICT[FAM] = False
    pal = ib_lib.Palette(FAM)
    k = CKit(pal, PFX, 0.02)
    S.build(k, ao)
    D.build(k, ao)
    I.build(k, ao)
    Tr = k.tris
    print('kit-cruiseship: %d pieces, %d triangles' % (len(Tr), sum(Tr.values())))
    for n in sorted(Tr, key=lambda q: -Tr[q])[:70]:
        print('  %-40s %6d' % (n, Tr[n]))
    ib_lib.export(FAM)


FAMILY = FAM
BUILD = build_kit_cruiseship
