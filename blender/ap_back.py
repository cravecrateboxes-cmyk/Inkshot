"""kit-airport outside pieces (placed by the theme's backdrop.build, not by zone symbols): the jet bridge in parts
(the rotunda on its column, a tunnel section of unit length along Blender X that the theme stretches and pitches
from the rotunda to the cab, the drive column, the cab with its bellows canopy facing +X), the control tower, a
fuel-farm tank and a low cargo shed. The aircraft outside reuse the hangar's Jet_Body and Engine pieces."""
import math

from ap_base import *  # noqa: F401,F403
import ap_base as B
import ap_detail as D
import upgrade_shapes_f as UF

GY = -4.5        # the apron outside the terminal lies 4.5 m under the departures floor


def build_back(pal, ao):
    # rotunda: a round room at the terminal face (floor at 0) on a concrete column down to the apron
    m = new(pal)
    m.cy((1.6, 0.0, -0.15), 1.6, 1.6, 3.0, 'steelD', seg=10)
    m.cy((1.6, 0.0, 2.85), 1.7, 1.5, 0.25, 'wallL', seg=10)
    m.cy((1.6, 0.0, GY), 0.5, 0.5, -0.15 - GY, 'conc', seg=8, caps=False)
    D.rotunda_fit(m, GY)
    make('Bk_Rotunda', m, ao)
    # tunnel section: 1 m long along X (stretched by the theme), 2.8 wide, 2.7 tall, a window band each side
    m = new(pal)
    m.bx(0.0, 1.0, -1.4, 1.4, 0.0, 2.7, 'steelD', hull='noside')
    for s in (-1, 1):
        (fq if s < 0 else bq)(m, 0.0, 1.0, s * 1.403, 1.0, 1.7, 'glass')
        (fq if s < 0 else bq)(m, 0.0, 1.0, s * 1.406, 0.3, 0.4, 'sky')
    uq(m, 0.0, 1.0, -1.3, 1.3, 2.703, 'wallL')
    D.tunnel_fit(m)
    make('Bk_Tunnel', m, ao)
    # drive column: two telescopic legs on a wheel bogie (from the apron up to 1.3 m under the departures floor,
    # under the tunnel where it hangs lowest)
    m = new(pal)
    for y in (-0.6, 0.6):
        m.bx(-0.15, 0.15, y - 0.15, y + 0.15, GY + 0.6, -1.3, 'steel', cull='t')
    m.bx(-0.5, 0.5, -1.2, 1.2, GY + 0.35, GY + 0.8, 'steelD')
    for y in (-0.9, 0.9):
        m.cy((-0.22, y, GY + 0.35), 0.35, 0.35, 0.44, 'tire', seg=8, rot=(0, 90, 0))
    D.drive_fit(m, GY)
    make('Bk_Drive', m, ao)
    # cab: a short box with a window, the black bellows canopy at +X (it meets the fuselage), a yellow bumper
    m = new(pal)
    m.bx(-1.2, 1.0, -1.6, 1.6, 0.0, 2.8, 'steelD')
    fq(m, -1.0, 0.6, -1.603, 1.0, 1.9, 'glass')
    bq(m, -1.0, 0.6, 1.603, 1.0, 1.9, 'glass')
    m.bx(1.0, 1.7, -1.5, 1.5, 0.0, 2.75, 'black')
    for k in range(4):
        fq(m, 1.05 + k * 0.17, 1.12 + k * 0.17, -1.503, 0.05, 2.7, 'rubber')
    m.bx(1.0, 1.75, -1.5, 1.5, -0.12, 0.0, 'sun')
    D.cab_fit(m)
    make('Bk_Cab', m, ao)
    # control tower (~46 m): a base block with storeys of windows, sills and a coping; a tapered shaft with a glazed
    # lift stripe and banding; the glass cab (an inverted octagonal frustum) with mullions over a catwalk; the roof
    # with a railing, a radar dome on its plinth and two masts with yards
    m = new(pal)
    K = UF.PMX(m)
    m.bx(-6.0, 6.0, -5.0, 5.0, 0.0, 8.0, 'wallL')
    m.bx(-6.15, 6.15, -5.15, 5.15, 8.0, 8.35, 'wallW', hull='none')          # coping
    m.bx(-6.05, 6.05, -5.05, 5.05, 0.0, 0.45, 'stoneD', hull='none')         # plinth course
    for (z0, z1) in ((1.2, 3.0), (4.6, 6.4)):   # two storeys of windows round the base, sills under them
        for i in range(5):
            x = -4.8 + i * 2.4
            if i == 2 and z0 < 2:
                bq(m, x - 0.9, x + 0.9, 5.003, z0, z1, 'glass')
                continue   # the entrance is under this one
            fq(m, x - 0.9, x + 0.9, -5.003, z0, z1, 'glass')
            bq(m, x - 0.9, x + 0.9, 5.003, z0, z1, 'glass')
            m.bx(x - 1.0, x + 1.0, -5.12, -4.98, z0 - 0.14, z0, 'wallW', hull='none')
            m.bx(x - 1.0, x + 1.0, 4.98, 5.12, z0 - 0.14, z0, 'wallW', hull='none')
        for i in range(4):
            y = -3.6 + i * 2.4
            lq(m, -6.003, y - 0.9, y + 0.9, z0, z1, 'glass')
            rq(m, 6.003, y - 0.9, y + 0.9, z0, z1, 'glass')
            m.bx(-6.12, -5.98, y - 1.0, y + 1.0, z0 - 0.14, z0, 'wallW', hull='none')
            m.bx(5.98, 6.12, y - 1.0, y + 1.0, z0 - 0.14, z0, 'wallW', hull='none')
    m.bx(-2.0, 2.0, -6.2, -5.0, 3.4, 3.6, 'wallW')                            # entrance canopy
    fq(m, -1.2, 1.2, -5.003, 0.45, 3.0, 'screen')
    m.cy((0, 0, 8.0), 3.2, 2.4, 28.0, 'wallW', seg=12, caps=False)
    for i in range(6):   # banding round the shaft (follows its taper)
        z = 12.0 + i * 4.0
        r = 3.2 - 0.8 * (z - 8.0) / 28.0
        m.cy((0, 0, z), r + 0.04, r + 0.04 - 0.8 * 0.35 / 28.0, 0.35, 'wallL', seg=12, caps=False, hull='none')
    m.bm_((0.0, -3.12, 8.4), (0.0, -2.33, 35.6), 0.7, 'glass', hull='none')   # the lift shaft's glazed stripe
    m.cy((0, 0, 36.0), 2.6, 5.0, 2.0, 'wallL', seg=8)
    m.cy((0, 0, 37.65), 5.25, 5.25, 0.3, 'steelD', seg=8, hull='none')         # the catwalk under the cab
    m.cy((0, 0, 38.0), 4.6, 5.6, 4.0, 'screen', seg=8, caps=False)
    for i in range(8):   # cab mullions on the frustum's corners
        a = (i + 0.5) / 8 * 2 * math.pi
        r0, r1 = 4.6 / math.cos(math.pi / 8), 5.6 / math.cos(math.pi / 8)
        m.bm_((math.cos(a) * r0, math.sin(a) * r0, 38.0), (math.cos(a) * r1, math.sin(a) * r1, 42.0), 0.18, 'mull', hull='none')
    m.cy((0, 0, 42.0), 5.8, 5.6, 0.6, 'wallW', seg=8)
    for i in range(16):   # roof railing posts
        a = i / 16 * 2 * math.pi
        m.cy((math.cos(a) * 5.3, math.sin(a) * 5.3, 42.6), 0.04, 0.04, 1.0, 'steelD', seg=4, hull='none', caps=False)
    m.cy((0, 0, 43.55), 5.32, 5.32, 0.06, 'steelD', seg=16, hull='none', caps=False)
    m.cy((0, 0, 42.6), 1.6, 1.5, 0.5, 'wallL', seg=10)
    m.sp((0, 0, 43.5), 1.4, 'wallW', seg=(10, 6))
    for x in (-3.0, 3.0):
        m.cy((x, 0.0, 42.6), 0.06, 0.06, 4.0, 'red', seg=4, hull='none', caps=False)
        m.bm_((x - 0.6, 0.0, 45.8), (x + 0.6, 0.0, 45.8), 0.05, 'steelD', hull='none')
    make('Bk_Tower', m, ao)
    # fuel-farm tank: the shell with a wind girder, a cone roof with a railing, a caged ladder
    m = new(pal)
    m.cy((0, 0, 0), 7.0, 7.0, 9.0, 'wallW', seg=16)
    m.cy((0, 0, 9.0), 7.0, 0.5, 1.2, 'wallL', seg=16)
    m.cy((0, 0, 3.0), 7.03, 7.03, 0.6, 'red', seg=16, caps=False, hull='none')
    m.cy((0, 0, 8.7), 7.12, 7.12, 0.2, 'steelD', seg=16, caps=False, hull='none')
    m.cy((0, 0, 0.0), 7.1, 7.1, 0.3, 'concD', seg=16, hull='none')
    for i in range(12):
        a = i / 12 * 2 * math.pi
        m.cy((math.cos(a) * 6.9, math.sin(a) * 6.9, 9.0), 0.03, 0.03, 1.0, 'steelD', seg=4, hull='none', caps=False)
    for x in (-0.3, 0.3):   # the ladder's stiles (on the -Y side), rungs, the cage hoops
        m.bx(x - 0.03, x + 0.03, -7.2, -7.14, 0.3, 9.6, 'steelD', hull='none')
    for i in range(18):
        m.bx(-0.3, 0.3, -7.19, -7.15, 0.6 + i * 0.5, 0.64 + i * 0.5, 'steelD', hull='none')
    for i in range(6):
        m.cy((0.0, -7.25, 3.0 + i * 1.2), 0.42, 0.42, 0.05, 'steelD', seg=8, caps=False, hull='none')
    make('Bk_Tank', m, ao)
    # cargo shed: corrugated walls (ribs), a low-pitched roof with an eaves gutter and ridge vents, five dock doors
    # with frames, slats and canopies, a window band and downpipes
    m = new(pal)
    m.bx(-20.0, 20.0, -9.0, 9.0, 0.0, 9.0, 'corr')
    K = UF.PMX(m)
    K.hullp([(x, y, 9.0) for x in (-20.3, 20.3) for y in (-9.3, 9.3)] + [(x, 0.0, 10.4) for x in (-20.3, 20.3)] +
            [(x, y, 8.85) for x in (-20.3, 20.3) for y in (-9.3, 9.3)], lambda f: 'corrD' if f.normal.z > 0.3 else 'steelD')
    for y in (-9.35, 9.35):
        m.bx(-20.25, 20.25, y - 0.15, y + 0.15, 8.55, 8.95, 'steelD', hull='none')       # eaves gutter
    for x in (-12.0, 0.0, 12.0):
        m.bx(x - 0.8, x + 0.8, -0.6, 0.6, 10.1, 10.8, 'steel')                     # ridge vents
        m.bx(x - 0.95, x + 0.95, -0.75, 0.75, 10.8, 10.9, 'steelD', hull='none')
    for i in range(67):   # corrugation ribs on the front (between the doors) and the ends
        x = -19.8 + i * 0.6
        if any(abs(x - (-16.0 + k * 8.0)) < 3.3 for k in range(5)):
            continue
        fq(m, x - 0.06, x + 0.06, -9.003, 0.0, 9.0, 'corrD')
    for i in range(29):
        y = -8.4 + i * 0.6
        lq(m, -20.003, y - 0.06, y + 0.06, 0.0, 9.0, 'corrD')
        rq(m, 20.003, y - 0.06, y + 0.06, 0.0, 9.0, 'corrD')
    for s in (-1, 1):   # the window band on the ends
        for i in range(6):
            y = -6.25 + i * 2.5
            (lq if s < 0 else rq)(m, s * 20.006, y - 0.9, y + 0.9, 5.4, 6.4, 'glass')
            m.bx(s * 20.0 - 0.1, s * 20.0 + 0.1, y - 1.0, y + 1.0, 5.25, 5.4, 'steelD', hull='none')
    for k in range(5):
        x = -16.0 + k * 8.0
        fq(m, x - 3.0, x + 3.0, -9.003, 0.0, 6.0, 'corrD')
        for j in range(14):   # the roller door's slats
            fq(m, x - 2.95, x + 2.95, -9.006, 0.2 + j * 0.42, 0.24 + j * 0.42, 'steelD')
        for (a, b, z0, z1, d) in ((x - 3.25, x - 3.0, 0.0, 6.25, 0.0), (x + 3.0, x + 3.25, 0.0, 6.25, 0.0), (x - 3.3, x + 3.3, 6.0, 6.28, 0.01)):
            m.bx(a, b, -9.1 - d, -8.99 + d * 0.5, z0, z1, 'steelD', hull='none')                    # frame
        m.bx(x - 3.4, x + 3.4, -10.4, -9.0, 6.6, 6.8, 'steel')                        # canopy and its tie rods
        for dx in (-3.0, 3.0):
            m.bm_((x + dx, -10.3, 6.75), (x + dx, -9.0, 8.0), 0.06, 'steelD', hull='none')
        for dx in (-3.6, 3.6):   # yellow bollards
            m.cy((x + dx, -9.4, 0.0), 0.15, 0.15, 1.1, 'sun', seg=8)
    for x in (-19.85, 19.85):   # downpipes at the corners
        m.cy((x, -9.15, 0.0), 0.1, 0.1, 8.6, 'steelD', seg=6, hull='none')
    fq(m, -20.0, 20.0, -9.006, 7.5, 9.0, 'navy')
    text_front(m, 'MERIDIAN CARGO', 1.2, -9.009, 0.0, 7.7, 'paper', maxw=24.0)
    make('Bk_Shed', m, ao)
