"""INKBOLT asset family: kit-garage ("Giant Garage Workshop", map 54): a real double garage and workshop seen by toy-sized
robots and player (x6). The kit is split over gw_base.py (palette, scale, the real-size prop helpers: tyres, cans,
cartons, hand tools, mugs, jars, buckets), gw_struct.py (the wall finish and its art, the sectional garage door, the
side door and the window cut per module, corners, the gate, the trail walls, the floor-drain exit pad, the duct-tape
weapon stand, ceiling bays with joists, shop lights and the door opener, floor marks), gw_car.py (the landmark car on
jack stands in three parts, the floor jack, the loose wheel, the drain pan, the creeper) and gw_shop.py (the
workbench run with its pegboard of tools and the plank ramps, tool chests, shelving, the lawnmower, the wheelbarrow,
the mop bucket, the shop vac, the fridge, the water heater, the box fan, the step ladder, sacks, lumber, cans, cartons
and floor clutter).
Build: python3 build_assets.py --family kit-garage
"""
import ib_lib
import gw_base as B
import gw_struct as S
import gw_car as C


def build_kit_garage(ao):
    pal = ib_lib.Palette(B.FAM)
    S.build_struct(pal, ao)
    C.build_car(pal, ao)
    try:
        import gw_shop as W
        W.build_shop(pal, ao)
    except ImportError:
        pass
    B.F.report()
    ib_lib.export(B.FAM)


FAMILY = 'kit-garage'
BUILD = build_kit_garage
# surface classes (blender/surface_classes.py): pegboard and grain are wood, the tool red and the car paint are
# painted metal, the lamp faces only glow a little (they hang high over a bright room)
SURFACE_OVERRIDES = {'pegB': 4, 'pegD': 4, 'grain': 4, 'toolR': 3, 'toolRD': 3, 'carB': 3, 'carBD': 3, 'carBL': 3,
                     'lampW': (15, 0.35), 'tubeW': (15, 0.35), 'doorW': 3, 'doorS': 3, 'hub': 2, 'oil': 14}
COL_FIT = ['Barrow', 'Wheel_Off', 'TyreStack', 'DrainPan', 'Mower', 'Ladder', 'BoxFan', 'ShopVac', 'MopBucket', 'Heater',
           'PaintStack', 'Creeper', 'Fridge', 'FloorJack', 'ToolChest_*', 'Cartons_*', 'Sacks', 'Lumber', 'JerryCan', 'Battery',
           'Shelving_A', 'OilCans', 'Landmark_Bench*', 'Landmark_CarUnder', 'Landmark_CarWheels', 'Hose', 'ToolSpill']
COL_ADD = {}
