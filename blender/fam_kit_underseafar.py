"""INKBOLT asset family: kit-underseafar (the surroundings of "Underwater City", map 63): the pieces the theme's
backdrop places, in a kit of their own so the playable kit (kit-undersea) keeps its detail under the size limit:
Dome_Crown (the glass dome over a zone: its lunettes over the curtain and the ribbed crown), Rock_Arch_A / B, Rocks_A /
B, Kelp_A / B (kelp forest clumps), Coral (coral and sponge heads), Fish_Shoal (a shoal, turned by the theme), Shaft (the
sunlight coming down, drawn additive), Far_Dome / Far_Tower / Far_Tube (the rest of the city), Seabed_Light.
Same palette as kit-undersea. Built by us_world.build_far. Build: python3 build_assets.py --family kit-underseafar
"""
import ib_lib
import fam_kit_undersea as P

FAM = 'kit-underseafar'
PFX = 'KIT_UNDERSEAFAR_'
ib_lib.GLB[FAM] = 'fps-kit-underseafar.glb'
ib_lib.CFG[FAM] = (0.02, 0.02)
ib_lib.PALETTES[FAM] = list(ib_lib.PALETTES[P.FAM])
SURFACE_OVERRIDES = dict(P.SURFACE_OVERRIDES)


def build_kit_underseafar(ao):
    import os
    import us_world as W
    from nm_kit import NKit
    if os.environ.get('NM_ZWARN'):
        ib_lib.ZFIGHT_STRICT[FAM] = False
    pal = ib_lib.Palette(FAM)
    k = NKit(pal, PFX, 0.02)
    W.build_far(k, ao)
    T = k.tris
    print('kit-underseafar: %d pieces, %d triangles' % (len(T), sum(T.values())))
    for n in sorted(T, key=lambda q: -T[q]):
        print('  %-40s %6d' % (n, T[n]))
    ib_lib.export(FAM)


FAMILY = FAM
BUILD = build_kit_underseafar
