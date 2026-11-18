"""INKBOLT asset family: kit-bazaarfar (the ground of "Desert Bazaar Town", map 66): the squares' own ground the theme
scatters (Straw_A / _B, Worn_A / _B; bz_far.py), kept in a kit of their own so the playable kit (kit-bazaar) keeps
its full detail under the size limit. Same palette as kit-bazaar.
Build: python3 build_assets.py --family kit-bazaarfar
"""
import ib_lib
import fam_kit_bazaar as P

FAM = 'kit-bazaarfar'
PFX = 'KIT_BAZAARFAR_'
ib_lib.GLB[FAM] = 'fps-kit-bazaarfar.glb'
ib_lib.CFG[FAM] = (0.02, 0.02)
ib_lib.PALETTES[FAM] = list(ib_lib.PALETTES[P.FAM])
SURFACE_OVERRIDES = dict(P.SURFACE_OVERRIDES)


def build_kit_bazaarfar(ao):
    import os
    import bz_far as F
    from nm_kit import NKit
    if os.environ.get('NM_ZWARN'):
        ib_lib.ZFIGHT_STRICT[FAM] = False
    pal = ib_lib.Palette(FAM)
    k = NKit(pal, PFX, 0.02)
    F.build(k, ao)
    T = k.tris
    print('kit-bazaarfar: %d pieces, %d triangles' % (len(T), sum(T.values())))
    for n in sorted(T, key=lambda q: -T[q]):
        print('  %-40s %6d' % (n, T[n]))
    ib_lib.export(FAM)


FAMILY = FAM
BUILD = build_kit_bazaarfar
