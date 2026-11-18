"""INKBOLT asset family: kit-volcanofar (the surroundings of "Volcano Forge", map 58): the pieces the theme's
backdrop and edge chooser place, kept in a kit of their own so the playable kit (kit-volcanoforge) keeps its full
detail under the size limit: Rim_<a><b>_B / _C / _D (the edge bank's look-alikes: broken blocks on the ledge, scoria
and a glowing crack; a cooled lava flow poured over the lip; a crag on the skyline and a steaming fumarole), the
silhouettes past the edge (Far_Crag, Far_Vent / _B, Far_River, Backdrop_Rim / _Plume / _Cones) and the caldera
floor's own ground (Cinder_A / _B, Cracks_A / _B, Scoria, Vent; no collision, scattered by the theme). Same palette
as kit-volcanoforge. Built by vfg_world.build_far.
Build: python3 build_assets.py --family kit-volcanofar
"""
import ib_lib
import fam_kit_volcanoforge as P

FAM = 'kit-volcanofar'
PFX = 'KIT_VOLCANOFAR_'
ib_lib.GLB[FAM] = 'fps-kit-volcanofar.glb'
ib_lib.CFG[FAM] = (0.02, 0.02)
ib_lib.PALETTES[FAM] = list(ib_lib.PALETTES[P.FAM])
SURFACE_OVERRIDES = dict(P.SURFACE_OVERRIDES)


def build_kit_volcanofar(ao):
    import os
    import vfg_world as V
    from nm_kit import NKit
    if os.environ.get('NM_ZWARN'):
        ib_lib.ZFIGHT_STRICT[FAM] = False
    pal = ib_lib.Palette(FAM)
    k = NKit(pal, PFX, 0.02)
    V.build_far(k, ao)
    T = k.tris
    print('kit-volcanofar: %d pieces, %d triangles' % (len(T), sum(T.values())))
    for n in sorted(T, key=lambda q: -T[q])[:40]:
        print('  %-40s %6d' % (n, T[n]))
    ib_lib.export(FAM)


FAMILY = FAM
BUILD = build_kit_volcanofar
