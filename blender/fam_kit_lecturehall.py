"""INKBOLT asset family: kit-lecturehall ("College Lecture Theatre", map 55): an old university's great lecture
theatre and its foyer. The kit is split over lt_base.py (palette, the theatre seat, the window view), lt_struct.py
(the wall finish and its art, the window / screen / chalkboard runs, corners, gate, trail, hatch, stand, coffered
ceiling), lt_hall.py (the seat rake: rows, aisles, the cross aisle and its stair; the stage, its steps, the lectern
and the demonstration bench; glazed partitions) and lt_foyer.py (the orrery landmark, the gallery stair and rails,
the cafe kiosk, benches, display cases, plants, stone columns).
Build: python3 build_assets.py --family kit-lecturehall
"""
import ib_lib
import lt_base as B
import lt_struct as S
import lt_hall as L


def build_kit_lecturehall(ao):
    pal = ib_lib.Palette(B.FAM)
    S.build_struct(pal, ao)
    L.build_hall(pal, ao)
    try:
        import lt_foyer as Fy
        Fy.build_foyer(pal, ao)
    except ImportError:
        pass
    B.F.report()
    ib_lib.export(B.FAM)


FAMILY = 'kit-lecturehall'
BUILD = build_kit_lecturehall
# the seats and curtains are fabric, the screen and the slide only glow a little, the window view does not light
SURFACE_OVERRIDES = {'seat': 5, 'seatD': 5, 'curtain': 5, 'curtainD': 5, 'acou': 5, 'acouD': 5, 'scrW': (15, 0.2),
                     'lampW': (15, 0.5), 'oak': 4, 'oakL': 4, 'oakD': 4, 'chalk': 0, 'chalkL': 0, 'sky': 0, 'skyL': 0}
COL_FIT = ['Landmark_Demo', 'Landmark_Lectern', 'Landmark_Orrery', 'Plant', 'Kiosk']
COL_ADD = {}
