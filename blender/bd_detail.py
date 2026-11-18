"""kit-bedroom modelled detail (tactical look plan Stage 11): the finish and fittings a real bedroom has, added to the
pieces the player sees most. Everything is drawn through the bedroom Kit's no-outline detail model (k.dbx / k.dcyl:
no outline shell, no bevel), stands at least 3 mm proud of its face, starts EMBED inside it and keeps horizontal runs
5 mm short of the piece sides. All coordinates are in the current k.m.parent frame (the same frame the piece's own
shapes use); faces that look toward Blender -Y are drawn at the plane y = yf.

Detail is finish and fittings only: skirting grooves, dado and picture rails, cornice, plug sockets and switch plates,
hinges, handles, screw and cam caps, edge banding, label holders, foot caps. Nothing is grime."""
import math

from mathutils import Matrix

EMBED = 0.003
INS = 0.005          # runs stop 5 mm short of a piece's sides


# ------------------------------------------------------------------ small fittings
def screw(k, x, z, yf, s=0.05, c='metal2', d=0.012):
    """a screw head (square, reads as a slotted head at this scale) on a -Y face"""
    k.dbx(x - s / 2, x + s / 2, yf - d, yf + EMBED, z - s / 2, z + s / 2, c)


def disc_y(k, x, z, yf, r, c, d=0.014, seg=8, sign=-1):
    """a round cap / washer standing out of a face that looks toward -Y (sign -1) or +Y (sign +1)"""
    if sign < 0:
        k.dcyl((x, yf + EMBED, z), r, d + EMBED, c, seg=seg, rot=(90, 0, 0))
    else:
        k.dcyl((x, yf - EMBED, z), r, d + EMBED, c, seg=seg, rot=(-90, 0, 0))


def disc_x(k, y, z, xf, r, c, d=0.014, seg=8, sign=1):
    """a round cap on a face looking toward +X (sign +1) or -X (sign -1)"""
    if sign > 0:
        k.dcyl((xf - EMBED, y, z), r, d + EMBED, c, seg=seg, rot=(0, 90, 0))
    else:
        k.dcyl((xf + EMBED, y, z), r, d + EMBED, c, seg=seg, rot=(0, -90, 0))


def edge_band(k, x0, x1, z0, z1, yf, c, d=0.014):
    """edge banding on the front face of a board (run inset 5 mm from its ends)"""
    k.dbx(x0 + INS, x1 - INS, yf - d, yf + EMBED, z0, z1, c)


def frame_lines(k, x0, x1, z0, z1, yf, c, t=0.05, d=0.012):
    """a thin raised rectangle outline: a routed drawer / door panel (butt joints: no shape overlaps another)"""
    k.dbx(x0, x1, yf - d, yf + EMBED, z1 - t, z1, c)
    k.dbx(x0, x1, yf - d, yf + EMBED, z0, z0 + t, c)
    k.dbx(x0, x0 + t, yf - d, yf + EMBED, z0 + t, z1 - t, c)
    k.dbx(x1 - t, x1, yf - d, yf + EMBED, z0 + t, z1 - t, c)


def rosette(k, x, z, yf, r, c='metal', knob_hole=False):
    disc_y(k, x, z, yf, r, c, d=0.02, seg=10)


def label_holder(k, x, z, yf, w=0.8, h=0.13, c='cream', line='tblue'):
    """a card in a drawer-front label slot"""
    k.dbx(x - w / 2, x + w / 2, yf - 0.012, yf + EMBED, z - h / 2, z + h / 2, c)
    k.dbx(x - w * 0.32, x + w * 0.32, yf - 0.019, yf - 0.012 + EMBED, z - h * 0.12, z + h * 0.12, line)


# ------------------------------------------------------------------ wall modules
def socket_plate(k, x, z, y):
    """a 13 A plug socket: faceplate, raised boss, three slots, two screws (y = the wall face plane)"""
    k.dbx(x - 0.25, x + 0.25, y - 0.03, y + EMBED, z - 0.25, z + 0.25, 'white')
    k.dbx(x - 0.17, x + 0.17, y - 0.042, y - 0.03 + EMBED, z - 0.15, z + 0.15, 'trim2')
    k.dbx(x - 0.03, x + 0.03, y - 0.049, y - 0.042 + EMBED, z + 0.05, z + 0.12, 'ink')
    for sx in (-1, 1):
        k.dbx(x + sx * 0.085 - 0.03, x + sx * 0.085 + 0.03, y - 0.049, y - 0.042 + EMBED, z - 0.1, z - 0.02, 'ink')
    for sz in (-1, 1):
        screw(k, x, z + sz * 0.212, y - 0.03 + 0.0, s=0.045, c='metal', d=0.008)


def switch_plate(k, x, z, y):
    """a rocker light switch: faceplate, two-step rocker, two screws"""
    k.dbx(x - 0.25, x + 0.25, y - 0.03, y + EMBED, z - 0.25, z + 0.25, 'white')
    k.dbx(x - 0.13, x + 0.13, y - 0.075, y - 0.03 + EMBED, z + 0.012, z + 0.17, 'cream')
    k.dbx(x - 0.13, x + 0.13, y - 0.05, y - 0.03 + EMBED, z - 0.17, z - 0.012, 'trim2')
    for sz in (-1, 1):
        screw(k, x, z + sz * 0.215, y - 0.03 + 0.0, s=0.04, c='metal', d=0.008)


def wall_detail(k, motif, dz, S, y, skirt_front):
    """skirting grooves, dado and picture rails, border beads, cornice and the socket / switch plates of one wall module.
    dz = the E/W modules' 6 mm trim lift, y = wall face plane, skirt_front = the skirting face plane."""
    ys = skirt_front
    # skirting: a plinth step along the foot, a routed groove and a fine line on the top bead
    k.dbx(-0.5 + INS, 0.5 - INS, ys - 0.03, ys + EMBED, 0.004, 0.2 + dz, 'trim2')   # + dz: S and E/W plinths met coplanar in inner corners
    k.dbx(-0.5 + INS, 0.5 - INS, ys - 0.012, ys + EMBED, 0.5 + dz, 0.54 + dz, 'trim2')
    k.dbx(-0.5 + INS, 0.5 - INS, ys - 0.035 - 0.014, ys - 0.035 + EMBED, 0.935 + dz, 0.97 + dz, 'trim')
    # dado rail with a bead beneath it
    k.dbx(-0.5 + INS, 0.5 - INS, y - 0.07, y + EMBED, 2.95 + dz, 3.13 + dz, 'trim')
    k.dbx(-0.5 + INS, 0.5 - INS, y - 0.045, y + EMBED, 2.89 + dz, 2.95 + dz, 'trim2')
    # border band: a bead line along each edge of the paper
    for z in (8.09, 9.31):
        k.dbx(-0.5 + INS, 0.5 - INS, y - 0.05 - 0.014, y - 0.05 + EMBED, z - 0.015 + dz, z + 0.015 + dz, S['star'])
    # picture-hook rail and cornice under the ceiling
    k.dbx(-0.5 + INS, 0.5 - INS, y - 0.05, y + EMBED, 14.6 + dz, 14.74 + dz, 'trim2')
    k.dbx(-0.5 + INS, 0.5 - INS, y - 0.1, y + EMBED, 17.66 + dz, 17.99 - dz, 'trim')
    k.dbx(-0.5 + INS, 0.5 - INS, y - 0.055, y + EMBED, 17.5 + dz, 17.66 - 0.003 + dz, 'trim2')
    # upgrade pass: a moulded wainscot panel under the dado rail and a stencilled diamond wallpaper above and below
    # the border (2 triangles each, a half-drop repeat that runs on from module to module)
    frame_lines(k, -0.4, 0.4, 1.22 + dz, 2.62 + dz, y, 'trim', t=0.05, d=0.014)
    with on_detail(k):
        for (x, z, r) in ((-0.25, 4.0, 0.09), (0.25, 5.2, 0.09), (-0.25, 6.6, 0.09), (0.25, 7.6, 0.09),
                          (-0.25, 10.4, 0.11), (0.25, 11.6, 0.11), (-0.25, 12.8, 0.11), (0.25, 14.0, 0.11),
                          (-0.25, 15.5, 0.11), (0.25, 16.7, 0.11)):
            yd = y - 0.003
            zz = z + dz
            k.quad((x + r, yd, zz), (x, yd, zz + r * 1.3), (x - r, yd, zz), (x, yd, zz - r * 1.3), 'trim' if z < 8 else S['lo'])
    if motif == 'Star':
        socket_plate(k, 0.0, 1.95, y)
    elif motif == 'Accent':
        switch_plate(k, 0.0, 6.1, y)


# ------------------------------------------------------------------ bed
def bed_detail(k, posts, leg):
    """bolt covers where the rails join the posts, dowel plugs and battens on the head and foot boards, brass collars"""
    for sx in (-1, 1):
        xf = sx * 5.0
        for (y, z) in ((-6.35, 2.7), (6.35, 2.7), (6.35, 3.05)):
            disc_x(k, y, z, xf, 0.1, 'metal', d=0.02, seg=8, sign=sx)
        k.dbx(min(xf - EMBED * sx, xf + 0.012 * sx), max(xf - EMBED * sx, xf + 0.012 * sx), -6.7, 6.7, 2.53, 2.57, 'wood3')
    # head board back: two cross battens with bolt heads, plank joints
    for (z0, z1) in ((1.5, 1.85), (4.3, 4.65)):
        k.dbx(-4.1, 4.1, 7.35 - EMBED, 7.46, z0, z1, 'wood2')
        for x in (-3.6, -1.2, 1.2, 3.6):
            disc_y(k, x, (z0 + z1) / 2, 7.46, 0.08, 'metal', d=0.02, seg=8, sign=+1)
    for x in (-2.8, -1.4, 0.0, 1.4, 2.8):
        k.dbx(x - 0.015, x + 0.015, 7.35 - 0.01, 7.35 + EMBED, 0.9, 6.4, 'wood3')
    # head board front: dowel plugs down each side
    for sx in (-1, 1):
        for z in (1.6, 3.4, 5.2):
            disc_y(k, sx * 4.0, z, 6.95, 0.11, 'wood3', d=0.02, seg=8, sign=-1)
    # foot board outer face: dowel plugs
    for sx in (-1, 1):
        for z in (2.95, 3.9):
            disc_y(k, sx * 3.9, z, -7.35, 0.11, 'wood3', d=0.02, seg=8, sign=-1)
    # brass collar under each post knob
    for (x, y, top) in posts:
        k.dcyl((x, y, top - EMBED), 0.34, 0.07, 'tyellow', seg=8)


# ------------------------------------------------------------------ toy chest
def chest_detail(k):
    # lid corners: strap plates over the front / back faces and the ends
    for sx in (-1, 1):
        a, b = sorted((sx * 1.85, sx * 2.465))
        for sy in (-1, 1):
            yf = sy * 1.47
            y0, y1 = (yf - 0.014, yf + EMBED) if sy < 0 else (yf - EMBED, yf + 0.014)
            k.dbx(a, b, y0, y1, 2.88, 3.19, 'metal')
            if sy < 0:
                screw(k, sx * 2.1, 3.035, yf - 0.014, s=0.05, c='metal2', d=0.01)
            else:
                k.dbx(sx * 2.1 - 0.025, sx * 2.1 + 0.025, yf + 0.014 - EMBED, yf + 0.024, 3.01, 3.06, 'metal2')
            xe = sx * 2.47
            x0, x1 = (xe - EMBED, xe + 0.014) if sx > 0 else (xe - 0.014, xe + EMBED)
            ya, yb = sorted((sy * 1.465, sy * 1.15))
            k.dbx(x0, x1, ya, yb, 2.88, 3.19, 'metal')
    # clasp: plate on the lid, hasp plate and a toy padlock on the body
    k.dbx(-0.3, 0.3, -1.47 - 0.014, -1.47 + EMBED, 2.9, 3.18, 'metal')
    k.dbx(-0.3, 0.3, -1.35 - 0.016, -1.35 + EMBED, 2.2, 2.8, 'metal')
    k.dbx(-0.19, 0.19, -1.35 - 0.07, -1.35 - 0.016 + EMBED, 2.25, 2.62, 'tyellow')
    k.dbx(-0.025, 0.025, -1.35 - 0.075, -1.35 - 0.07 + EMBED, 2.36, 2.5, 'ink')
    for sx in (-1, 1):
        screw(k, sx * 0.22, 2.7, -1.35 - 0.016, s=0.05, c='metal2', d=0.01)
        screw(k, sx * 0.22, 3.04, -1.47 - 0.014, s=0.05, c='metal2', d=0.01)
    # back hinges: a leaf on the lid, a leaf on the body, a barrel behind the lid overhang
    for x in (-1.2, 1.2):
        k.dbx(x - 0.3, x + 0.3, 1.47 - EMBED, 1.47 + 0.016, 2.9, 3.18, 'metal')
        k.dbx(x - 0.3, x + 0.3, 1.35 - EMBED, 1.35 + 0.016, 2.3, 2.8, 'metal')
        k.dcyl((x - 0.3, 1.42, 2.83), 0.07, 0.6, 'metal2', seg=6, rot=(0, 90, 0))
        for dx in (-0.2, 0.2):
            k.dbx(x + dx - 0.025, x + dx + 0.025, 1.47 + 0.016 - EMBED, 1.47 + 0.026, 3.02, 3.07, 'metal2')
            k.dbx(x + dx - 0.025, x + dx + 0.025, 1.35 + 0.016 - EMBED, 1.35 + 0.026, 2.5, 2.55, 'metal2')


# ------------------------------------------------------------------ desk
def desk_detail(k, top):
    yf = -1.95
    edge_band(k, -3.95, 3.95, top - 0.3 + 0.07, top - 0.07, yf, 'wood3')       # banding on the front edge of the top
    # drawer fronts: routed panel lines, knob rosettes, label holders
    for (z0, z1) in ((0.3, 1.55), (1.68, 2.88), (3.0, 4.06)):
        yd = -1.82
        frame_lines(k, -3.46, -1.84, z0 + 0.14, z1 - 0.14, yd, 'white')
        zm = (z0 + z1) / 2
        disc_y(k, -2.65, zm, yd, 0.18, 'metal', d=0.02, seg=6)
    # screws holding the pedestal legs under the top, grommet in the top
    k.dcyl((3.3, 1.52, top - 0.003), 0.22, 0.018, 'ink', seg=6)       # cable grommet


# ------------------------------------------------------------------ chair
def chair_detail(k, seat):
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * 1.05, sy * 1.05
            k.dbx(cx - 0.175, cx + 0.175, cy - 0.175, cy + 0.175, 0.0, 0.22, 'tyellow')     # foot cap
    for x in (-0.55, 0.0, 0.55):
        disc_y(k, x, 5.02, -1.14, 0.07, 'metal', d=0.02, seg=8)
    for sx in (-1, 1):
        disc_y(k, sx * 1.05, 5.02, -1.22, 0.07, 'metal', d=0.02, seg=8)
    # piping round the seat
    z0, z1 = seat - 0.19, seat - 0.12
    k.dbx(-1.27, 1.27, -1.32 - 0.012, -1.32 + EMBED, z0, z1, 'white')
    k.dbx(-1.27, 1.27, 1.32 - EMBED, 1.32 + 0.012, z0, z1, 'white')
    k.dbx(-1.32 - 0.012, -1.32 + EMBED, -1.27, 1.27, z0, z1, 'white')
    k.dbx(1.32 - EMBED, 1.32 + 0.012, -1.27, 1.27, z0, z1, 'white')


# ------------------------------------------------------------------ bookcase
def bookcase_detail(k, H):
    yf = -0.95
    for zs in (3.1, 5.75, 8.35):
        edge_band(k, -2.28, 2.28, zs - 0.14, zs - 0.02, yf, 'wood')
        disc_y(k, 2.365, zs - 0.08, yf, 0.055, 'trim2', d=0.018, seg=8)            # cam-lock caps on the right post
    k.dbx(-2.28 + INS, 2.28 - INS, -0.85 - 0.012, -0.85 + EMBED, 0.2, 0.24, 'wood3')   # plinth groove
    k.dbx(-2.515, 2.515, -1.0 - 0.05, -1.0 + EMBED, H - 0.24, H - 0.17, 'trim2')       # crown bead
    k.dbx(-2.515, 2.515, -1.0 - 0.022, -1.0 + EMBED, H - 0.08, H - 0.02, 'wood')
    # growth chart ticks up the left post
    for i in range(1, 11):
        z = i * 1.0
        long = (i % 3 == 0)
        k.dbx(-2.43, -2.30 if long else -2.37, yf - 0.012, yf + EMBED, z - 0.02, z + 0.02, 'tblue')


# ------------------------------------------------------------------ cube shelf
def cubeshelf_detail(k, H, bins):
    for ys, sg in ((-0.88, -1), (0.88, 1)):
        for (z0, z1) in ((2.12, 2.22), (0.03, 0.22), (H - 0.12, H - 0.02)):
            if sg < 0:
                k.dbx(-2.83 + INS, 2.83 - INS, ys - 0.014 - 0.0, ys + EMBED, z0, z1, 'wood')
            else:
                k.dbx(-2.83 + INS, 2.83 - INS, ys - EMBED, ys + 0.014, z0, z1, 'wood')
    for sg in (-1, 1):
        yf = sg * 0.9
        for x in (-2.95, -1.0, 1.0, 2.95):
            for z in (2.17, H - 0.07):
                disc_y(k, x, z, yf, 0.05, 'metal2', d=0.016, seg=6, sign=sg)
    # label holder on every bin, both sides
    for (cx, z0, c) in bins:
        for sg in (-1, 1):
            yf = sg * 0.82
            if sg < 0:
                k.dbx(cx - 0.4, cx + 0.4, yf - 0.012, yf + EMBED, z0 + 0.4, z0 + 0.7, 'white')
                k.dbx(cx - 0.28, cx + 0.28, yf - 0.019, yf - 0.012 + EMBED, z0 + 0.5, z0 + 0.6, 'tblue')
            else:
                k.dbx(cx - 0.4, cx + 0.4, yf - EMBED, yf + 0.012, z0 + 0.4, z0 + 0.7, 'white')
                k.dbx(cx - 0.28, cx + 0.28, yf + 0.012 - EMBED, yf + 0.019, z0 + 0.5, z0 + 0.6, 'tblue')


# ------------------------------------------------------------------ nightstand
def nightstand_detail(k):
    yd = -1.25
    frame_lines(k, -1.03, 1.03, 2.2, 2.75, yd, 'white', t=0.045)
    rosette(k, 0.0, 2.48, yd, 0.2, 'metal')
    edge_band(k, -1.3, 1.3, 2.88, 2.96, -1.2, 'wood')                                # banding under the top
    edge_band(k, -1.3, 1.3, 0.46, 0.53, -1.2, 'wood')
    # frame round the open cubby
    frame_lines(k, -1.17, 1.17, 0.53, 1.97, -1.2, 'wood', t=0.07, d=0.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.dcyl((sx * 1.05, sy * 0.95, 0.0), 0.125, 0.05, 'tyellow', seg=6)     # foot glide
    # raised panels on the two sides and the back (the nightstands stand free in the room)
    from mathutils import Matrix as _M
    for deg, half in ((90, 1.2), (-90, 1.2), (180, 1.3)):
        k.m.parent = rz(deg)
        frame_lines(k, -half + 0.22, half - 0.22, 0.75, 2.7, -1.3 if deg != 180 else -1.2, 'trim2', t=0.07, d=0.016)
        k.m.parent = _M.Identity(4)


# ------------------------------------------------------------------ door
def door_detail(k, WF):
    yl = WF - 0.2        # leaf plane (0.3)
    ya = WF - 0.26       # architrave plane (0.24)
    for z in (1.8, 6.2, 10.6):
        k.dbx(-2.43, -2.11, yl - 0.014, yl + EMBED, z - 0.55, z + 0.55, 'metal')
        k.dcyl((-2.45, ya - 0.0, z - 0.6), 0.06, 1.2, 'metal2', seg=6)
        for dz in (-0.35, 0.35):
            screw(k, -2.27, z + dz, yl - 0.014, s=0.06, c='metal2', d=0.01)
    # lock plate behind the knob, a keyhole and a kick plate
    k.dbx(1.62, 2.08, yl - 0.016, yl + EMBED, 5.5, 6.5, 'metal')
    k.dbx(1.82, 1.88, yl - 0.022, yl - 0.016 + EMBED, 5.62, 5.78, 'ink')
    k.dbx(-2.0, 2.0, yl - 0.02, yl + EMBED, 0.05, 0.8, 'metal2')
    for x in (-1.7, -0.6, 0.6, 1.7):
        screw(k, x, 0.425, yl - 0.02, s=0.06, c='metal', d=0.01)
    # architrave: plinth blocks at the foot and rosettes at the head corners
    for (a, b) in ((-2.95, -2.45), (2.45, 2.95)):
        k.dbx(a + INS, b - INS, ya - 0.035, ya + EMBED, 0.004, 0.95, 'trim2')
        k.dbx(a + INS, b - INS, ya - 0.035, ya + EMBED, 12.4, 12.9 - 0.005, 'trim2')
        k.dcyl(((a + b) / 2, ya - 0.005, 12.65), 0.17, 0.05, 'tyellow', seg=10, rot=(90, 0, 0))


# ------------------------------------------------------------------ window
def window_detail(k, WF):
    yf = WF - 0.25
    yg = WF - 0.13       # glass plane
    # glazing beads round the four panes
    for (z0, z1) in ((3.95, 9.85), (10.15, 12.65)):
        for (x0, x1) in ((-3.0, -0.15), (0.15, 3.0)):
            t = 0.05
            xa, xb, za, zb = x0 + 0.01, x1 - 0.01, z0 + 0.01, z1 - 0.01
            k.dbx(xa, xb, yg - 0.02, yg + EMBED, zb - t, zb, 'trim2')
            k.dbx(xa, xb, yg - 0.02, yg + EMBED, za, za + t, 'trim2')
            k.dbx(xa, xa + t, yg - 0.02, yg + EMBED, za + t, zb - t, 'trim2')
            k.dbx(xb - t, xb, yg - 0.02, yg + EMBED, za + t, zb - t, 'trim2')
    # casement handles on the centre mullion, catches on the cross bar
    for zc in (7.0, 11.4):
        k.dbx(-0.12, 0.12, yf - 0.014, yf + EMBED, zc - 0.5, zc + 0.5, 'metal')
        k.dbx(0.0, 0.55, yf - 0.06, yf - 0.014 + EMBED, zc - 0.12, zc + 0.04, 'metal2')
        screw(k, 0.0, zc + 0.36, yf - 0.014, s=0.05, c='metal2', d=0.01)
        screw(k, 0.0, zc - 0.36, yf - 0.014, s=0.05, c='metal2', d=0.01)
    for sx in (-1, 1):
        k.dbx(sx * 1.9 - 0.2, sx * 1.9 + 0.2, yf - 0.014, yf + EMBED, 9.9, 10.1, 'metal')
    # sill nosing
    k.dbx(-3.69, 3.69, -0.25 - 0.035, -0.25 + EMBED, 3.3, 3.4, 'trim2')


# ------------------------------------------------------------------ wall shelf
def wallshelf_detail(k, WF):
    yf = -0.42
    edge_band(k, -2.3, 2.3, 10.62, 10.82, yf, 'wood')
    for x in (-1.6, 1.6):
        sx = 1 if x > 0 else -1
        disc_x(k, WF - 0.004 - 0.12, 10.6 - 0.15, x + sx * 0.06, 0.05, 'metal', d=0.014, seg=6, sign=sx)


# ------------------------------------------------------------------ upgrade pass: remodelled props
def rz(deg):
    return Matrix.Rotation(math.radians(deg), 4, 'Z')


def arc_pts(r, cx, cy, a0, a1, seg):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / seg)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / seg))) for i in range(seg + 1)]


class on_detail:
    """`with on_detail(k):` routes k.prism / k.strip / k.box ... to the no-outline detail model (k.fm)."""

    def __init__(self, k):
        self.k = k

    def __enter__(self):
        k = self.k
        k.fm.parent = k.m.parent
        k.m, k.fm = k.fm, k.m
        return k

    def __exit__(self, *a):
        k = self.k
        k.m, k.fm = k.fm, k.m


def _slope_glass(k, p0, p1, w, centre, c='glass', t0=0.1, t1=0.9, out=0.004):
    """a thin pane on a sloped cabin face running from p0 to p1 in the side profile (x, z); w = pane width (y);
    centre = a point inside the cabin profile (the pane stands out away from it)."""
    dx, dz = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dz)
    ux, uz = dx / L, dz / L
    nx, nz = uz, -ux
    if (p0[0] - centre[0]) * nx + (p0[1] - centre[1]) * nz < 0:
        nx, nz = -nx, -nz
    mx, mz = p0[0] + dx * (t0 + t1) / 2, p0[1] + dz * (t0 + t1) / 2
    th = math.degrees(math.atan2(ux, uz))
    k.fm.parent = k.m.parent
    return k.fm.box((mx + nx * out, 0.0, mz + nz * out), (0.012, w, L * (t1 - t0)), c, rot=(0, th, 0), bevel=False)


def toy_car(k, pickup, body, wall_mat):
    """Die-cast toy car pointing +X inside x +-1.55, y +-0.95, z 0..1.72 (its collision box): side-profile body with
    rounded ends, fender flares over treaded wheels, bumpers, grille, light bars, door seams and handles, mirrors,
    glazed cabin. pickup=True: a short cab and an open bed with a crate in it; else a coupe with a rear wing."""
    W = 0.78
    prof = [(-1.45, 0.36), (1.45, 0.36), (1.52, 0.5), (1.52, 0.9), (1.3, 1.04), (0.55, 1.08), (-1.1, 1.08), (-1.42, 1.04),
            (-1.52, 0.95), (-1.52, 0.5)]
    k.prism(prof, 0.0, 2 * W, body, mat=wall_mat(0.0, 0.0, -W, 2 * W), bevel=True)
    if pickup:
        cab = [(-0.36, 1.0), (0.6, 1.0), (0.42, 1.66), (-0.36, 1.69)]
        win = [(-0.28, 1.12), (0.5, 1.12), (0.37, 1.58), (-0.28, 1.6)]
        CW = 0.66
    else:
        cab = [(-1.05, 1.0), (0.55, 1.0), (0.22, 1.64), (-0.72, 1.68), (-1.08, 1.32)]
        win = [(-0.95, 1.12), (0.46, 1.12), (0.2, 1.56), (-0.68, 1.59), (-0.96, 1.33)]
        CW = 0.62
    k.prism(cab, 0.0, 2 * CW, body, mat=wall_mat(0.0, 0.0, -CW, 2 * CW), bevel=True)
    with on_detail(k):
        k.prism(win, 0.0, 2 * CW + 0.016, 'glass', mat=wall_mat(0.0, 0.0, -CW - 0.008, 2 * CW + 0.016), bottom=True)
    # pillars between the side panes (prouder than the glass)
    if not pickup:
        k.dbx(-0.34, -0.26, -CW - 0.016, CW + 0.016, 1.1, 1.6, body)
    if pickup:
        _slope_glass(k, (0.6, 1.0), (0.42, 1.66), 1.12, (0.1, 1.3), t0=0.12, t1=0.86)
        k.dbx(-0.36 - 0.012, -0.36 + EMBED, -0.46, 0.46, 1.2, 1.56, 'glass')          # rear pane in the cab back
    else:
        _slope_glass(k, (0.55, 1.0), (0.22, 1.64), 1.04, (-0.3, 1.3), t0=0.12, t1=0.88)
        _slope_glass(k, (-0.72, 1.68), (-1.08, 1.32), 0.98, (-0.3, 1.3), t0=0.14, t1=0.86)
    # fender flares over the wheels (outlined: they carry the silhouette), both sides
    for x in (-0.92, 0.92):
        for side in (0, 1):
            M = (rz(180) if side else Matrix.Identity(4)) @ wall_mat(-x if side else x, 0.36, -0.95, 0.175)
            k.strip(list(reversed(arc_pts(0.52, 0, 0, 5, 175, 6))), list(reversed(arc_pts(0.42, 0, 0, 5, 175, 6))), 0.0, 0.175, 'ink' if body != 'ink' else 'rubber', mat=M)
    # wheels: tyre, white hub and a metal cap
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y0 = sx * 0.92, sy * 0.92
            k.cyl((x, y0, 0.36), 0.36, 0.36, 0.26, 'rubber', seg=10, rot=(90 if sy > 0 else -90, 0, 0), bevel=False)
            k.dcyl((x, y0 - sy * EMBED, 0.36), 0.22, 0.016 + EMBED, 'white', seg=10, rot=(-90 if sy > 0 else 90, 0, 0))
            k.dcyl((x, y0 + sy * 0.013, 0.36), 0.085, 0.016, 'metal', seg=8, rot=(-90 if sy > 0 else 90, 0, 0))
    # bumpers, grille, light bars, number plate
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 1.49, sx * 1.55))
        k.bx(x0, x1, -0.72, 0.72, 0.42, 0.58, 'metal', bevel=False)
        xf = sx * 1.52
        a, b = sorted((xf - sx * EMBED, xf + sx * 0.02))
        k.dbx(a, b, -0.55, 0.55, 0.76, 0.86, 'tyellow' if sx > 0 else 'torange')
    a, b = 1.52 - EMBED, 1.535
    k.dbx(a, b, -0.42, 0.42, 0.6, 0.72, 'rubber')
    for i in range(5):
        z = 0.615 + i * 0.022
        k.dbx(b - EMBED, b + 0.01, -0.4, 0.4, z, z + 0.01, 'metal')
    k.dbx(-1.535, -1.52 + EMBED, -0.24, 0.24, 0.6, 0.72, 'cream')
    k.dbx(-1.542, -1.535 + EMBED, -0.16, 0.16, 0.645, 0.675, 'navy')
    # door seams, handles, mirrors, both sides
    for sy in (-1, 1):
        y0, y1 = (-W - 0.006, -W + EMBED) if sy < 0 else (W - EMBED, W + 0.006)
        h0, h1 = (-W - 0.03, -W + EMBED) if sy < 0 else (W - EMBED, W + 0.03)
        seams = (-0.36, 0.36) if not pickup else (-0.34, 0.34)
        for x in seams:
            k.dbx(x - 0.012, x + 0.012, y0, y1, 0.46, 1.02, 'ink')
        k.dbx(-0.3, -0.12, h0, h1, 0.9, 0.95, 'metal')
        mx = 0.5 if not pickup else 0.56
        k.bx(mx - 0.06, mx + 0.06, *sorted((sy * 0.6, sy * 0.86)), 1.12, 1.24, 'ink', bevel=False)
    # the coupe's rear wing; the pickup's bed with a toy crate in it and a beacon on the cab
    if not pickup:
        for y in (-0.45, 0.45):
            k.bx(-1.36, -1.28, y - 0.04, y + 0.04, 1.02, 1.22, 'ink', bevel=False)
        k.bx(-1.5, -1.16, -0.72, 0.72, 1.22, 1.29, 'ink', bevel=False)
        k.cyl((-1.54, 0.42, 0.44), 0.07, 0.07, 0.1, 'metal2', seg=8, rot=(0, -90, 0), bevel=False)
    else:
        for sy in (-1, 1):
            k.bx(-1.4, -0.36, *sorted((sy * 0.66, sy * 0.775)), 1.06, 1.42, body, bevel=False)
            k.dbx(-1.38, -0.4, *sorted((sy * 0.66 - sy * 0.008, sy * 0.66 + sy * EMBED)), 1.3, 1.34, 'ink')
        k.bx(-1.515, -1.4, -0.775, 0.775, 1.06, 1.42, body, bevel=False)
        k.dbx(-1.527, -1.515 + EMBED, -0.5, 0.5, 1.18, 1.3, 'white')
        k.bx(-1.22, -0.62, -0.34, 0.3, 1.08, 1.5, 'wood2', bevel=False)
        for z in (1.2, 1.36):
            k.dbx(-1.22 - 0.008, -0.62 + 0.008, -0.34 - 0.008, 0.3 + 0.008, z, z + 0.03, 'wood3')
        k.bx(-0.12, 0.12, -0.25, 0.25, 1.66, 1.72, 'torange', bevel=False)


BIN_TRIM = {'pink': 'tpink', 'tsky': 'tblue', 'butter': 'tyellow', 'tmint': 'tgreen'}


def fabric_bin(k, cx, z0, c):
    """A fabric storage bin (body cx +-0.8, y +-0.82, z0..z0+1.62): a turned-down cuff round the top, a bound rim
    round the hand hole, piped corners and a base band, in the bin's darker partner colour."""
    c2 = BIN_TRIM[c]
    k.bx(cx - 0.815, cx + 0.815, -0.836, 0.836, z0 + 1.46, z0 + 1.64, c, bevel=True)
    k.dbx(cx - 0.812, cx + 0.812, -0.832, 0.832, z0 + 0.004, z0 + 0.1, c2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = sorted((cx + sx * 0.78, cx + sx * 0.812))
            y0, y1 = sorted((sy * 0.8, sy * 0.832))
            k.dbx(x0, x1, y0, y1, z0 + 0.1, z0 + 1.46, c2)
    for sy in (-1, 1):
        yf = sy * 0.825
        if sy < 0:
            frame_lines(k, cx - 0.37, cx + 0.37, z0 + 1.1, z0 + 1.43, yf, c2, t=0.05, d=0.014)
        else:
            for (x0, x1, za, zb) in ((cx - 0.37, cx + 0.37, z0 + 1.38, z0 + 1.43), (cx - 0.37, cx + 0.37, z0 + 1.1, z0 + 1.15),
                                     (cx - 0.37, cx - 0.32, z0 + 1.15, z0 + 1.38), (cx + 0.32, cx + 0.37, z0 + 1.15, z0 + 1.38)):
                k.dbx(x0, x1, yf - EMBED, yf + 0.014, za, zb, c2)


def toy_castle(k, wall_mat):
    """Painted toy-castle finish over the plain birch keep: stone courses on the curtain walls, a planked gate with
    iron straps and a pink arch, corbel bands, string courses and arrow slits on the towers, bunting between the
    front towers. Detail stays within 7 mm of the faces (the castle's collision is fitted from its mesh)."""
    import random
    rnd = random.Random(7)
    # stone courses on the four curtain faces between the towers (|u| < 1.55), skipping the gate on the front
    for d in range(4):
        R = rz(90 * d)
        k.m.parent = R
        yf = -2.6
        for row in range(4):
            z0 = 0.12 + row * 0.48
            off = 0.0 if row % 2 == 0 else 0.3
            x = -1.55 + off
            while x < 1.5:
                w = min(0.56 + rnd.uniform(-0.06, 0.06), 1.55 - x)
                if w > 0.2 and not (d == 0 and x + w > -0.85 and x < 0.85 and z0 < 1.8):
                    c = 'cream' if rnd.random() < 0.6 else 'wood'
                    k.dbx(x + 0.03, x + w - 0.03, yf - 0.006, yf + EMBED, z0 + 0.03, z0 + 0.42, c)
                x += w
        k.m.parent = Matrix.Identity(4)
    # gate: planks, iron straps with studs, ring pull, a pink arch round it
    yd = -2.63
    for x in (-0.45, -0.15, 0.15, 0.45):
        k.dbx(x - 0.012, x + 0.012, yd - 0.006, yd + EMBED, 0.05, 1.5, 'wood2')
    for z in (0.35, 1.1):
        k.dbx(-0.7, 0.7, yd - 0.012, yd + 2 * EMBED, z, z + 0.09, 'gunmetal')
        for x in (-0.6, -0.3, 0.0, 0.3, 0.6):
            k.dbx(x - 0.025, x + 0.025, yd - 0.02, yd - 0.012 + EMBED, z + 0.02, z + 0.07, 'metal')
    k.dcyl((0.3, yd + EMBED, 0.75), 0.09, 0.02 + EMBED, 'tyellow', seg=8, rot=(90, 0, 0))
    with on_detail(k):
        k.strip(arc_pts(0.9, 0, 0, 0, 180, 8), arc_pts(0.76, 0, 0, 0, 180, 8), 0.0, 0.03, 'tpink', mat=wall_mat(0.0, 1.5, -2.66, 0.03))
        k.prism([(-0.9, 0.0), (-0.76, 0.0), (-0.76, 1.5), (-0.9, 1.5)], 0.0, 0.03, 'tpink', mat=wall_mat(0.0, 0.0, -2.66, 0.03), bottom=False)
        k.prism([(0.76, 0.0), (0.9, 0.0), (0.9, 1.5), (0.76, 1.5)], 0.0, 0.03, 'tpink', mat=wall_mat(0.0, 0.0, -2.66, 0.03), bottom=False)
    # towers: string course, corbel band under the merlons, arrow slits facing out
    for i, (x, y) in enumerate(((-2.55, -2.55), (2.55, -2.55), (-2.55, 2.55), (2.55, 2.55))):
        top = 4.2 if i < 2 else 3.6
        c2 = 'tblue' if i % 2 == 0 else 'tpink'
        k.cyl((x, y, top - 0.44), 1.0, 1.06, 0.4, c2, seg=10, bevel=False)
        k.dcyl((x, y, 2.3), 0.975, 0.08, 'white', seg=10)
        out_a = math.atan2(y, x)
        angles = (out_a - 0.6, out_a + 0.6) if i >= 2 else ((math.pi if x < 0 else 0.0),)
        for a in angles:
            for z0 in ((2.6,) if i >= 2 else (2.5, 3.25)):
                k.fm.parent = k.m.parent
                k.fm.box((x + math.cos(a) * 0.93, y + math.sin(a) * 0.93, z0 + 0.25), (0.08, 0.09, 0.5), 'ink',
                         rot=(0, 0, math.degrees(a)), bevel=False)
    # bunting between the two front towers: a sagging cord with pennants
    pts = [(-1.65 + 3.3 * t / 8, -2.75, 3.55 - 0.35 * math.sin(math.pi * t / 8)) for t in range(9)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        k.fm.parent = k.m.parent
        k.fm.beam(a, b, 0.024 if i % 2 else 0.032, 'ink')
    for t in range(8):
        (x0, y0, z0), (x1, _, z1) = pts[t], pts[t + 1]
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        with on_detail(k):
            dy = 0.004 * (t % 2)
            k.prism([(-0.16, 0.0), (0.16, 0.0), (0.0, -0.36)], -0.004 - dy, 0.004 + dy, ('red', 'tyellow', 'tblue', 'tgreen')[t % 4],
                    mat=Matrix.Translation((cx, y0, cz - 0.03)) @ Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))))


def bedside_lamp(k, x, y, z):
    """Bedside lamp standing at (x, y) on a top at z (was a ball, a stick and a drum): a turned foot, a glazed
    ginger-jar body, a brass neck with a switch, a harp and finial, a pleated drum shade with bound rims and the bulb
    showing under it."""
    k.cyl((x, y, z), 0.4, 0.36, 0.1, 'white', seg=12, bevel=True)
    k.sphere((x, y, z + 0.52), 0.46, 'tsky', seg=(12, 8), scale=(1.0, 1.0, 0.95))
    k.dcyl((x, y, z + 0.5), 0.475, 0.07, 'white', seg=12)                      # painted band round the belly
    k.cyl((x, y, z + 0.92), 0.2, 0.15, 0.16, 'white', seg=10, bevel=False)     # shoulder collar
    k.cyl((x, y, z + 1.07), 0.06, 0.06, 0.85, 'tyellow', seg=8, bevel=False)    # brass rod
    k.cyl((x, y, z + 1.55), 0.11, 0.11, 0.2, 'tyellow', seg=8, bevel=False)    # switch housing
    k.dcyl((x + 0.11 - EMBED, y, z + 1.65), 0.035, 0.08, 'ink', seg=6, rot=(0, 90, 0))
    k.sphere((x, y, z + 1.84), 0.13, 'glint', seg=(8, 5))                       # bulb peeping under the shade
    shade = k.cyl((x, y, z + 1.9), 0.95, 0.72, 1.15, 'lampshade', seg=16, bevel=False)
    k.recolor(shade, lambda f: 'lampshade' if abs(f.normal.z) > 0.9 or int((math.atan2(f.calc_center_median().y - y, f.calc_center_median().x - x) + math.pi) / (2 * math.pi) * 16 + 0.5) % 2 else 'butter')
    k.cyl((x, y, z + 1.86), 0.975, 0.97, 0.1, 'tpink', seg=16, bevel=False, caps=False)
    k.cyl((x, y, z + 2.98), 0.745, 0.74, 0.09, 'tpink', seg=16, bevel=False, caps=False)
    k.sphere((x, y, z + 3.12), 0.09, 'tyellow', seg=(8, 5))                    # finial


def train_detail(k):
    """Wooden toy engine fittings: boiler bands, smokebox door with hinge straps and a dart handle, a headlamp on its
    bracket, chimney and dome rims, coupling rods across the wheels, a buffer beam, cab window frames and a whistle."""
    for x in (-1.25, -0.55, 0.15):                                   # boiler bands
        k.dcyl((x, 0.0, 1.27), 0.655, 0.09, 'tyellow', seg=12, rot=(0, 90, 0))
    # smokebox door (ink disc at x = -1.94): hinge straps, dart handle
    for z in (1.12, 1.42):
        k.dbx(-1.952, -1.94 + EMBED, -0.42, 0.12, z - 0.03, z + 0.03, 'metal2')
    k.dcyl((-1.94 + EMBED, 0.0, 1.27), 0.06, 0.03 + EMBED, 'metal', seg=8, rot=(0, -90, 0))
    k.dbx(-1.99, -1.965, -0.015, 0.015, 1.17, 1.37, 'metal')
    # headlamp on the smokebox top (a lamp with its own bracket and lens)
    k.bx(-1.88, -1.62, -0.13, 0.13, 1.86, 2.14, 'ink')
    k.dbx(-1.893, -1.88 + EMBED, -0.09, 0.09, 1.92, 2.08, 'lampshade')
    k.bx(-1.8, -1.7, -0.06, 0.06, 1.8, 1.87, 'metal2')
    # chimney rim, dome base ring
    k.dcyl((-1.35, 0.0, 2.6), 0.36, 0.06, 'metal2', seg=10)
    k.dcyl((-0.5, 0.0, 1.88), 0.3, 0.05, 'tyellow', seg=8)
    # whistle on the boiler in front of the cab
    k.cyl((0.0, 0.0, 1.85), 0.05, 0.05, 0.25, 'metal', seg=6, bevel=False)
    k.cyl((0.0, 0.0, 2.1), 0.075, 0.035, 0.12, 'metal', seg=6, bevel=False)
    # buffer beam with two buffers
    k.bx(-1.99, -1.95, -0.72, 0.72, 0.32, 0.6, 'red')
    for y in (-0.48, 0.48):
        k.dcyl((-1.99 + EMBED, y, 0.46), 0.08, 0.008 + EMBED, 'metal', seg=8, rot=(0, -90, 0))
    for sy in (-1, 1):
        # coupling rod over the wheel hubs
        y0, y1 = sorted((sy * (0.95 - EMBED), sy * 0.97))
        k.dbx(-1.3, 0.95, y0, y1, 0.35, 0.41, 'metal')
        # cab side window frame
        for (x0, x1, z0, z1) in ((0.75, 1.5, 1.89, 1.95), (0.75, 1.5, 1.3, 1.36), (0.75, 0.81, 1.36, 1.89), (1.44, 1.5, 1.36, 1.89)):
            a, b = sorted((sy * (0.71 - EMBED), sy * 0.724))
            k.dbx(x0, x1, a, b, z0, z1, 'tyellow')


TEE_TRIM = {'tsky': 'tblue', 'pink': 'tpink', 'butter': 'tyellow'}


def folded_tee(k, w, d, t, c, i):
    """A folded tee shirt (in the current fold frame, top at z = t): a ribbed collar half-ring at the back, the
    sleeve folds down both sides, a hem line, and a printed star on the top shirt."""
    c2 = TEE_TRIM.get(c, 'white')
    yc = d / 2 - 0.32
    with on_detail(k):
        k.strip(arc_pts(0.34, 0.0, yc, 200, 340, 6), arc_pts(0.24, 0.0, yc, 200, 340, 6), t - 0.003, t + 0.012, c2)
        k.strip(arc_pts(0.34, 0.0, yc, 20, 160, 6), arc_pts(0.27, 0.0, yc, 20, 160, 6), t - 0.003, t + 0.008, c2)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * (w / 2 - 0.36), sx * (w / 2 - 0.32)))
        k.dbx(x0, x1, -d / 2 + 0.34, d / 2 - 0.1, t - EMBED, t + 0.006, c2)
    k.dbx(-w / 2 + 0.4, w / 2 - 0.4, -d / 2 + 0.36, -d / 2 + 0.4, t - EMBED, t + 0.01, c2)
    if i == 2:
        with on_detail(k):
            k.prism([(x * 1.0, y - 0.2) for x, y in _star(0.3)], t - 0.003, t + 0.017, 'torange', fan=True, bottom=False)


def _star(R, n=5, inner=0.46):
    out = []
    for j in range(n * 2):
        a = math.radians(90) + j * math.pi / n
        r = R if j % 2 == 0 else R * inner
        out.append((r * math.cos(a), r * math.sin(a)))
    return out


def cushion(k, c, size, color, tilt=0.0, seg=(16, 8)):
    """A plump pillow / cushion: a uv sphere pushed out to a rounded-square plan (superellipse) so it has corners and a
    thin seamed edge instead of reading as a squashed ball; size = half extents; tilt = a small yaw (deg)."""
    from mathutils import Vector
    faces = k.sphere(c, 1.0, color, seg=seg)
    P = k.m.parent
    cw = P @ Vector(c)
    R = P.to_3x3() @ rz(tilt).to_3x3()
    verts = {v for f in faces for v in f.verts}
    for v in verts:
        n = v.co - cw
        sx, sy, sz = size
        x = math.copysign(abs(n.x) ** 0.5, n.x) * sx
        y = math.copysign(abs(n.y) ** 0.5, n.y) * sy
        z = n.z * sz * (1.0 - 0.18 * (abs(n.x) ** 4 + abs(n.y) ** 4))
        v.co = cw + R @ Vector((x, y, z))
    return faces
