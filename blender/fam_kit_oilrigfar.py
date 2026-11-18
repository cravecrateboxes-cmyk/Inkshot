"""INKBOLT asset family: kit-oilrigfar (the surroundings of "Kestrel Bank Alpha", map 50): the pieces the theme's
backdrop places, kept in a kit of their own so the playable kit (kit-oilrig) keeps its deck detail under the size
limit: Sea_A / _B (the swell tiles), Jacket_Leg / _Landing / _Bay (the jackets under the decks), Bridge_Under,
Hatch_Under, Flare_Boom / _Flame, LQ_Block (the rest of the quarters block), Far_Rig, Supply_Ship (or_back.py) and
the quarters front's external escape stair and lifeboat davits (LQ_Stair, LQ_Davit, or_pass.py). Same palette as
kit-oilrig. Build: python3 build_assets.py --family kit-oilrigfar
"""
import ib_lib
import or_base as B
import fam_kit_oilrig as P

FAM = 'kit-oilrigfar'
PFX = 'KIT_OILRIGFAR_'
ib_lib.GLB[FAM] = 'fps-kit-oilrigfar.glb'
ib_lib.CFG[FAM] = (0.02, 0.02)
ib_lib.PALETTES[FAM] = list(ib_lib.PALETTES[B.FAM])
SURFACE_OVERRIDES = dict(P.SURFACE_OVERRIDES)


def build_kit_oilrigfar(ao):
    import or_back as K
    import or_pass as R
    pal = ib_lib.Palette(FAM)
    B.PFX_SAVE = B.PFX
    B.PFX = PFX
    try:
        K.build_back(pal, ao)
        R.build_far(pal, ao)
    finally:
        B.PFX = B.PFX_SAVE
    T = {n: t for n, t in B.TRIS.items() if n.startswith(PFX)}
    print('kit-oilrigfar: %d pieces, %d triangles' % (len(T), sum(T.values())))
    for n in sorted(T, key=lambda q: -T[q]):
        print('  %-44s %6d' % (n, T[n]))
    ib_lib.export(FAM)


FAMILY = FAM
BUILD = build_kit_oilrigfar
