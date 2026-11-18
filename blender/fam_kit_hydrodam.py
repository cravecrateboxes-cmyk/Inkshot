"""INKBOLT asset family: kit-hydrodam ("Arden Falls", a concrete arch dam and its powerhouse in a pine canyon).

The kit is split over hd_base.py (palette, conventions), hd_struct.py (the powerhouse front, river parapets, rock
cut, turbine hall walls, corners, gate, passage walls, hatch, stand, gallery rails, stair, columns, floor marks, hall
lamps), hd_props.py (transformers, the switchyard gantry, breakers, stoplogs, barriers, light poles, switchgear,
governor units, inlet valves, drums, crates, gas racks, cable reels, tool chests, work lights), hd_big.py (the gantry
crane and runner landmarks, the generator units, the hall's bridge crane, the control room) and hd_back.py (the dam
and its spillway, the river, the canyon, the powerhouse roof, far pylons). Shared shapes come from nk_lib.py.
Build: python3 build_assets.py --family kit-hydrodam
"""
import ib_lib
import hd_base as B
import hd_struct as S
import hd_props as P
import hd_big as G
import hd_back as K

# per-kit tables (docs/NEW-MAP-BRIEF.md): surface classes by cell, collision re-cut to the drawn shape
SURFACE_OVERRIDES = {'genG': 3, 'genGD': 3, 'craneY': 3, 'craneYD': 3, 'redP': 3, 'redD': 3, 'blueP': 3, 'blueD': 3,
                     'foam': 0}
COL_FIT = ['Transformer', 'YardGantry', 'Breaker', 'Stoplogs', 'Jersey', 'Barrier', 'Cabinet', 'Governor', 'InletValve',
           'GasRack', 'CableReel', 'Toolbox', 'WorkLight', 'Drums_*', 'Crate_*', 'Landmark_Unit', 'Landmark_Runner', 'Landmark_Gantry']


def build_kit_hydrodam(ao):
    pal = ib_lib.Palette(B.FAM)
    S.build_struct(pal, ao)
    P.build_props(pal, ao)
    G.build_big(pal, ao)
    K.build_back(pal, ao)
    T = B.TRIS
    print('kit-hydrodam: %d pieces, %d triangles' % (len(T), sum(T.values())))
    for n in sorted(T, key=lambda k: -T[k])[:70]:
        print('  %-44s %6d' % (n, T[n]))
    ib_lib.export(B.FAM)


FAMILY = 'kit-hydrodam'
BUILD = build_kit_hydrodam
