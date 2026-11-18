"""INKBOLT asset family: kit-jungleruins ("Jungle Home Ruins", map 49): an old colonial estate house and its garden
taken back by the rainforest (a home, not a temple).

The boundary is the estate's coursed rubble garden wall (moss, ferns, ivy, hanging vines, piers with urns) with the
rainforest canopy rising behind it (backdrop rings). Zone 1, the front garden: the manor (landmark: a raised veranda
on an arcaded basement with twin stairs, the plastered facade with tall windows and broken shutters, the upper storey
fallen in at one end with a tree growing out of it), garden terraces with walkable tops, collapsed rooms, the tiered
fountain. Zone 2, the walled courtyard: the glasshouse (landmark: an iron-ribbed vault with a strangler fig grown up
through it, potting benches), more fallen rooms and terraces, a grand piano and a toppled wardrobe left out in the
ruins, rainforest trees, palms, bananas, ferns, monstera.

Modules: jr_walls.py (walls, gateway, path, cellar doors, sundial, backdrop), jr_ruins.py (manor, glasshouse, ruined
rooms, terrace, fountain, fallen column, rubble), jr_plants.py (trees, palms, plants, household remains).
Build: python3 build_assets.py --family kit-jungleruins
"""
import ib_lib
from ib_lib import BASE

FAM = 'kit-jungleruins'
PFX = 'KIT_JUNGLERUINS_'
ib_lib.GLB[FAM] = 'fps-kit-jungleruins.glb'
ib_lib.CFG[FAM] = (0.02, 0.02)
ib_lib.PALETTES[FAM] = BASE + [
    # masonry and the house (8 - 20)
    ('stoneA', '#BBAE93'), ('stoneB', '#A19479'), ('stoneC', '#7F7562'), ('mortar', '#D2C8B0'), ('moss', '#6E9038'), ('mossD', '#4E6E28'),
    ('plaster', '#E4D5B6'), ('plasterD', '#C7B28C'), ('brickR', '#A65C3F'), ('tileT', '#C66C44'), ('tileTD', '#8E4A2E'), ('tileF', '#D9C9A2'),
    ('tileFB', '#5D8C86'),
    # wood, metal, paint, glass, water (21 - 31)
    ('wood', '#8B6542'), ('woodD', '#5D402A'), ('woodG', '#7E7B5E'), ('iron', '#3E4544'), ('ironR', '#7B4C33'), ('paintT', '#5E9C8D'),
    ('paintTD', '#3E7367'), ('glass', '#A8CBC2'), ('pool', '#5F6E3C'), ('lacquer', '#2B2523'), ('brass', '#C3A24B'),
    # the rainforest (32 - 47)
    ('leaf', '#4E8A32'), ('leaf2', '#2F6326'), ('leaf3', '#7DB64A'), ('leafD', '#22481C'), ('frond', '#5D9B3B'), ('frond2', '#3D7329'),
    ('trunk', '#6F5B45'), ('trunk2', '#554434'), ('bark', '#7B6751'), ('root', '#8D7757'), ('liana', '#5C6C34'), ('bloom', '#E3485F'),
    ('bloomY', '#F3C24F'), ('soil', '#6C5135'), ('soilD', '#4D3927'), ('gravel', '#A99D85'),
    # the far forest and ridges (48 - 51)
    ('far1', '#5F906B'), ('far2', '#80A98D'), ('far3', '#A4C3B1'), ('clay', '#B66A40'), ('poolD', '#465630'),
]
assert len(ib_lib.PALETTES[FAM]) <= 64, len(ib_lib.PALETTES[FAM])

# surface classes the name rules would get wrong (plaster and tiles are fine; the urn clay is fired ceramic, the
# piano's lacquer paint, the liana a plant)
SURFACE_OVERRIDES = {'clay': 10, 'lacquer': 0, 'liana': 7, 'root': 4, 'tileF': 10, 'tileFB': 10, 'paintT': 4, 'paintTD': 4}
COL_FIT = ['Heliconia', 'ElephantEar', 'LogMossy', 'Tree_A', 'Tree_B', 'Palm_A', 'Palm_B', 'Banana', 'Monstera', 'Bush', 'Piano', 'Planter', 'Rubble', 'Landmark_Glasshouse', 'Fountain']


def build_kit_jungleruins(ao):
    import os
    import jr_walls as Wl
    import jr_ruins as R
    import jr_plants as P
    from nm_kit import NKit
    if os.environ.get('NM_ZWARN'):
        ib_lib.ZFIGHT_STRICT[FAM] = False
    pal = ib_lib.Palette(FAM)
    k = NKit(pal, PFX, 0.02)
    Wl.build(k, ao)
    R.build(k, ao)
    P.build(k, ao)
    T = k.tris
    print('kit-jungleruins: %d pieces, %d triangles' % (len(T), sum(T.values())))
    for n in sorted(T, key=lambda q: -T[q])[:45]:
        print('  %-40s %6d' % (n, T[n]))
    ib_lib.export(FAM)


FAMILY = FAM
BUILD = build_kit_jungleruins
