"""kit-roboticslab: the halls' shell.

Wall modules (1 m, face at y = -0.5, H = 7 m): WL the composite-panel wall (grey dado, a teal stripe, white upper
panels with a reveal joint, a service band of painted block with a perforated cable tray and a round duct on brackets),
WL_P a steel column cased in white with a corner guard and an extinguisher, WL_V a louvred return-air grille and a
data point, WL_EL / WL_ER the module beside an inside corner (tray and duct stop short), WL_Win0..3 a 4 m observation
window into a back lab (sill, mullions, the lab behind: benches, shelving, a robot arm, a lamp), WL_D an airlocked
door (status lamp, card reader, hazard frame), WL_Sign0..2 department signs, WL_Board a whiteboard with a robot
drawn on it, CornerL. Roof bays (8 x 8, laid at 7 m): Roof_A the skylight (an open steel grid to the sky over deep
louvres), Roof_B ceiling tiles with diffuser panels, sprinklers and a vent, Roof_C a services bay (trusses, ducts,
trays under a dark deck). GateFrame / GateShutter: the blast door between the halls. TrailWall / _B / _C: the
service corridor (panels, a handrail, pipes, doors). Hatch, Stand.
"""
import math
import random

import nm_kit as N
import nm58_kit as X  # noqa: F401
import nm66_kit as M
from nm_kit import EMB

H = 7.0
FR = -0.5


# ================================================================ wall modules
def _services(k, x0=-0.5, x1=0.5):
    """the service band (4.6 - 7 m): painted block, a perforated cable tray with cables, a round duct on brackets"""
    x0, x1 = x0 + 0.002, x1 - 0.002     # a hair short of the module's ends: neighbours' runs never touch face to face
    k.rb(x0, x1, -0.78, -0.47, 5.28, 5.3, 'aluD', ch=0.0, ink=False)                      # the tray's floor
    for yy in (-0.78, -0.49):
        k.rb(x0, x1, yy, yy + 0.02, 5.3, 5.42, 'alu', ch=0.0, ink=False)                  # its sides
    for (cy, c, r) in ((-0.72, 'cable', 0.028), (-0.66, 'cableO', 0.022), (-0.6, 'cableB', 0.024), (-0.66, 'cable', 0.02)):
        z = 5.33 if c != 'cable' or cy < -0.7 else 5.37
        k.tube([(x0, cy, z), (x1, cy, z)], r, c, seg=5, ink=False)
    if x0 <= 0.0 <= x1:
        k.rb(-0.02, 0.02, -0.8, -0.47, 5.24, 5.28, 'steel', ch=0.0, ink=False)            # bracket
        k.rb(-0.02, 0.02, -0.47, -0.44, 5.0, 5.24, 'steel', ch=0.0, ink=False)
    k.tube([(x0, -0.78, 6.3), (x1, -0.78, 6.3)], 0.24, 'alu', seg=10, ink=False)          # the duct
    if x0 <= 0.25 <= x1:
        k.tube([(0.22, -0.78, 6.3), (0.28, -0.78, 6.3)], 0.255, 'aluD', seg=10, ink=False)   # a seam band
        k.rb(0.23, 0.27, -0.6, -0.47, 6.3, 6.6, 'steel', ch=0.0, ink=False)               # its hanger


def _panels(k, x0=-0.5, x1=0.5, upper=True):
    """dado, the teal stripe, the white panels with their reveal (each module one panel wide, 1 cm joints)"""
    a, b = x0 + 0.005, x1 - 0.005
    k.rb(x0, x1, -0.5, -0.44, 0.0, 0.14, 'skirt', ch=0.0, ink=False)
    k.rb(a, b, -0.49, -0.44, 0.14, 1.08, 'panelG', ch=0.0, ink=False)
    k.rb(x0, x1, -0.495, -0.44, 1.08, 1.2, 'teal', ch=0.0, ink=False)
    if upper:
        k.rb(a, b, -0.485, -0.44, 1.2, 2.86, 'panelW', ch=0.0, ink=False)
        k.rb(a, b, -0.485, -0.44, 2.88, 4.4, 'panelW', ch=0.0, ink=False)
    k.rb(x0, x1, -0.49, -0.44, 4.4, 4.62, 'panelG', ch=0.0, ink=False)


def wall_module(k, ao, name, kind):
    k.begin()
    rnd = random.Random(sum(map(ord, name)) * 7 + 3)
    k.rb(-0.5, 0.5, -0.44, 0.5, 0.0, H, 'conc', ch=0.0, ink=False)
    if kind in ('WL', 'WL_V', 'WL_EL', 'WL_ER'):
        _panels(k, -0.5 + (0.07 if kind == 'WL_EL' else 0.0), 0.5 - (0.07 if kind == 'WL_ER' else 0.0))
        if kind not in ('WL_EL', 'WL_ER'):      # beside an inside corner the tray and duct turn into the other wall's run
            _services(k)
        if kind == 'WL_V':     # a louvred return-air grille in the upper panel, a data point in the dado
            k.rb(-0.32, 0.32, -0.5, -0.485, 3.2, 3.9, 'alu', ch=0.0, ink=False)
            k.polys([[(-0.28, -0.504, z), (0.28, -0.504, z), (0.28, -0.504, z + 0.035), (-0.28, -0.504, z + 0.035)] for z in [3.25 + 0.075 * i for i in range(8)]],
                    'aluD', (0, -1, 0))
            k.rb(0.1, 0.24, -0.505, -0.49, 0.45, 0.6, 'paper', ch=0.0, ink=False)
            k.polys([[(0.13 + 0.06 * i, -0.509, 0.5), (0.17 + 0.06 * i, -0.509, 0.5), (0.17 + 0.06 * i, -0.509, 0.55), (0.13 + 0.06 * i, -0.509, 0.55)] for i in range(2)],
                    'dark', (0, -1, 0))
    elif kind == 'WL_P':      # a steel column cased in white panels, a stainless corner guard, an extinguisher
        _services(k)
        k.rb(-0.5, 0.5, -0.49, -0.44, 0.0, 0.14, 'skirt', ch=0.0, ink=False)
        k.rb(-0.3, 0.3, -0.72, -0.446, 0.0, H - 0.38, 'panelW', ch=0.02)     # stops under the roof bay's edge beam
        k.rb(-0.32, 0.32, -0.74, -0.446, H - 0.38, H - 0.3, 'steel', ch=0.0)
        k.rb(-0.31, 0.31, -0.73, -0.6, 0.0, 1.3, 'chrome', ch=0.0, ink=False)
        k.rb(-0.305, 0.305, -0.735, -0.452, 1.3, 1.42, 'teal', ch=0.0, ink=False)
        k.rb(-0.26, -0.18, -0.74, -0.722, 5.6, 6.5, 'aluD', ch=0.0, ink=False)
        # the extinguisher on its bracket with the red sign above
        k.lathe([(0.0, 0.0), (0.08, 0.0), (0.085, 0.05), (0.085, 0.48), (0.06, 0.55), (0.03, 0.58), (0.0, 0.58)], 'red', seg=10, x=0.0, y=-0.84, z=0.75)
        k.tube([(0.0, -0.84, 1.33), (0.0, -0.84, 1.38), (0.07, -0.84, 1.37)], 0.012, 'dark', seg=5, ink=False)
        k.tube([(0.03, -0.84, 1.35), (0.09, -0.86, 1.2), (0.08, -0.9, 0.95)], 0.012, 'black', seg=5, ink=False)
        k.rb(-0.1, 0.1, -0.763, -0.72, 0.95, 1.05, 'dark', ch=0.0, ink=False)
        k.rb(-0.13, 0.13, -0.725, -0.72, 1.55, 1.83, 'red', ch=0.0, ink=False)
        k.text('FIRE', 0.06, 0.0, -0.729, 1.64, 'panelW', face='y-', font='display', maxw=0.22)
        k.col(-0.3, 0.3, -0.75, -0.44, 0.0, H - 0.32)
    elif kind == 'WL_D':      # an airlocked door to the clean side: hazard frame, status lamp, card reader
        _services(k)
        k.rb(-0.5, 0.5, -0.5, -0.44, 0.0, 0.14, 'skirt', ch=0.0, ink=False)
        k.rb(-0.5, -0.46, -0.49, -0.44, 0.14, 4.62, 'panelG', ch=0.0, ink=False)
        k.rb(0.46, 0.5, -0.49, -0.44, 0.14, 4.62, 'panelG', ch=0.0, ink=False)
        k.rb(-0.46, 0.46, -0.49, -0.44, 2.62, 4.62, 'panelW', ch=0.0, ink=False)
        k.rb(-0.46, 0.46, -0.52, -0.44, 2.5, 2.62, 'steel', ch=0.0)
        for s in (-1, 1):
            k.rb(s * 0.46 - (0.0 if s > 0 else -0.0) - 0.06 * (s > 0), s * 0.46 + 0.06 * (s < 0), -0.52, -0.44, 0.14, 2.5, 'steel', ch=0.0)
        k.rb(-0.4, 0.4, -0.46, -0.44, 0.14, 2.5, 'panelD', ch=0.0, ink=False)            # the leaf, set back
        k.rb(-0.12, 0.12, -0.465, -0.46, 1.4, 2.1, 'glassD', ch=0.0, ink=False)
        k.rb(-0.36, 0.36, -0.465, -0.46, 0.25, 0.42, 'chrome', ch=0.0, ink=False)
        M.frame4(k, -0.13, 0.13, 1.39, 2.11, -0.46, 0.02, 0.01, 'alu')
        # yellow and black chevrons up the frame's face
        for s in (-1, 1):
            xa, xb = sorted((s * 0.46, s * 0.52))
            xa, xb = (0.46, 0.5) if s > 0 else (-0.5, -0.46)
            for i in range(12):
                z = 0.2 + i * 0.19
                k.polys([[(xa, -0.524, z), (xb, -0.524, z + 0.04), (xb, -0.524, z + 0.12), (xa, -0.524, z + 0.08)]], 'yellow', (0, -1, 0))
        k.rb(-0.08, 0.08, -0.56, -0.52, 2.66, 2.74, 'dark', ch=0.0, ink=False)
        k.cylr(0.0, -0.565, 2.7, 0.025, 0.012, 'green', seg=8, rot=(90, 0, 0), ink=False)
        k.text('CLEAN SIDE', 0.07, 0.0, -0.526, 2.53, 'panelW', face='y-', font='display', maxw=0.8)
        k.col(-0.5, 0.5, -0.52, -0.44, 0.0, H)
    elif kind.startswith('WL_Sign') or kind == 'WL_Board':
        _panels(k, upper=False)
        _services(k)
        k.rb(-0.495, 0.495, -0.485, -0.44, 1.2, 4.4, 'panelW', ch=0.0, ink=False)
    if kind.startswith('WL_Sign'):
        i = int(kind[-1])
        word, sub, c = (('ROBOTICS 2', 'ASSEMBLY', 'teal'), ('TEST CELLS', 'AUTHORISED ONLY', 'orange'), ('CLEAN ROOM', 'GOWN UP', 'blue'))[i]
        k.rb(-0.47, 0.47, -0.52, -0.485, 2.9, 3.55, c, ch=0.0)
        k.rb(-0.44, 0.44, -0.525, -0.52, 2.93, 3.2, 'panelW', ch=0.0, ink=False)
        k.text(word, 0.13, 0.0, -0.53, 3.25, 'panelW', face='y-', font='display', maxw=0.86)
        k.text(sub, 0.07, 0.0, -0.53, 3.02, c, face='y-', font='display', maxw=0.8)
        # an arrow and a pictogram of an arm
        k.polys([[(-0.38, -0.53, 2.66), (-0.2, -0.53, 2.66), (-0.2, -0.53, 2.6), (-0.1, -0.53, 2.7), (-0.2, -0.53, 2.8), (-0.2, -0.53, 2.74), (-0.38, -0.53, 2.74)]],
                'dark', (0, -1, 0))
        k.rb(0.05, 0.4, -0.505, -0.485, 2.55, 2.85, 'panelG', ch=0.0, ink=False)
        k.tube([(0.12, -0.508, 2.58), (0.15, -0.508, 2.72), (0.27, -0.508, 2.78), (0.33, -0.508, 2.7)], 0.012, c, seg=4, ink=False)
    if kind == 'WL_Board':     # a whiteboard: aluminium frame, the tray, a robot sketched in marker, notes
        k.rb(-0.48, 0.48, -0.52, -0.485, 1.45, 2.65, 'panelW', ch=0.0)
        M.frame4(k, -0.48, 0.48, 1.45, 2.65, -0.52, 0.025, 0.012, 'alu')
        k.rb(-0.4, 0.4, -0.58, -0.5, 1.4, 1.435, 'alu', ch=0.0, ink=False)
        y = -0.524
        lines = [((-0.3, 1.7), (-0.3, 2.2)), ((-0.36, 2.2), (-0.24, 2.2)), ((-0.36, 2.2), (-0.36, 2.36)), ((-0.24, 2.2), (-0.24, 2.36)), ((-0.36, 2.36), (-0.24, 2.36)),
                 ((-0.3, 2.1), (-0.12, 1.95)), ((-0.3, 2.1), (-0.45, 1.95)), ((-0.3, 1.7), (-0.2, 1.55)), ((-0.3, 1.7), (-0.4, 1.55)), ((0.0, 2.4), (0.4, 2.4)),
                 ((0.0, 2.3), (0.32, 2.3)), ((0.0, 2.2), (0.36, 2.2)), ((0.05, 1.6), (0.05, 2.0)), ((0.05, 1.6), (0.42, 1.6)), ((0.05, 1.7), (0.15, 1.8)),
                 ((0.15, 1.8), (0.25, 1.75)), ((0.25, 1.75), (0.38, 1.95))]
        pl = []
        for (a, b) in lines:
            dx, dz = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dz)
            nx, nz = -dz / L * 0.006, dx / L * 0.006
            pl.append([(a[0] + nx, y, a[1] + nz), (b[0] + nx, y, b[1] + nz), (b[0] - nx, y, b[1] - nz), (a[0] - nx, y, a[1] - nz)])
        k.polys(pl[:9], 'blue', (0, -1, 0))
        k.polys(pl[9:], 'red', (0, -1, 0))
        k.polys([[(-0.33, y, 2.25), (-0.27, y, 2.25), (-0.27, y, 2.31), (-0.33, y, 2.31)]], 'dark', (0, -1, 0))
        for (x, z, c) in ((0.3, 2.52, 'yellow'), (0.4, 2.5, 'green')):
            k.rb(x - 0.04, x + 0.04, -0.528, -0.524, z - 0.04, z + 0.04, c, ch=0.0, ink=False)
    if kind.startswith('WL_Win'):
        window_slice(k, int(kind[-1]), rnd)
    elif kind != 'WL_P' and kind != 'WL_D':
        k.col(-0.5, 0.5, -0.5, 0.5, 0.0, H)
    k.finish(name, ao=ao)


def window_slice(k, i, rnd):
    """one metre of the 4 m observation window into a back lab: the opening 1.0 - 3.6 m, a deep sill, aluminium
    mullions (between slices), the glass set back; behind it the lab: its floor, back wall, benches, shelves, an arm"""
    _services(k)
    k.rb(-0.5, 0.5, -0.5, -0.44, 0.0, 0.14, 'skirt', ch=0.0, ink=False)
    k.rb(-0.495, 0.495, -0.49, -0.44, 0.14, 0.86, 'panelG', ch=0.0, ink=False)
    k.rb(-0.5, 0.5, -0.56, -0.38, 0.86, 1.0, 'panelW', ch=0.012)                   # the sill
    k.rb(-0.495, 0.495, -0.485, -0.44, 3.6, 4.4, 'panelW', ch=0.0, ink=False)
    k.rb(-0.5, 0.5, -0.49, -0.44, 4.4, 4.62, 'panelG', ch=0.0, ink=False)
    k.rb(-0.5, 0.5, -0.5, -0.44, 3.52, 3.6, 'alu', ch=0.0, ink=False)                 # the head
    # the opening through the wall: the concrete core is cut by leaving it out between 1.0 and 3.52
    # (the core box above is drawn by wall_module; the reveal faces here)
    xm = -0.5 if i == 0 else None
    if i == 0:
        k.rb(-0.5, -0.45, -0.44, 0.5, 1.0, 3.52, 'panelW', ch=0.0, ink=False)
    if i == 3:
        k.rb(0.45, 0.5, -0.44, 0.5, 1.0, 3.52, 'panelW', ch=0.0, ink=False)
    del xm
    if i > 0:
        k.rb(-0.53, -0.47, -0.42, -0.32, 1.0, 3.52, 'aluD', ch=0.0, ink=True)   # mullion (shared seam, one slice draws it)
    # the back lab (y 0.5 .. 4.5): its floor, the back wall with shelving, a bench, lights
    k.rb(-0.5, 0.5, 0.5, 4.5, -0.05, 0.0, 'epoxyD', ch=0.0, ink=False)
    k.rb(-0.5, 0.5, 4.5, 4.6, 0.0, 3.8, 'panelW', ch=0.0, ink=False)
    k.rb(-0.5, 0.5, 0.5, 4.6, 3.8, 3.9, 'ceil', ch=0.0, ink=False)
    k.rb(-0.3, 0.3, 2.0, 2.6, 3.76, 3.8, 'diffuser', ch=0.0, ink=False)
    if i in (0, 2):
        k.rb(-0.5, 0.5, 1.2, 2.0, 0.85, 0.9, 'wood', ch=0.0, ink=False)                 # the bench
        k.rb(-0.45, 0.45, 1.25, 1.95, 0.0, 0.85, 'panelG', ch=0.0, ink=False)
        k.rb(-0.2, 0.2, 1.7, 1.75, 0.95, 1.25, 'dark', ch=0.0, ink=False)               # a monitor
        k.rb(-0.18, 0.18, 1.695, 1.7, 0.98, 1.22, 'screen', ch=0.0, ink=False)
    for z in (1.4, 2.1, 2.8):                                                           # shelving on the back wall
        k.rb(-0.5, 0.5, 4.1, 4.5, z, z + 0.03, 'aluD', ch=0.0, ink=False)
        for j in range(3):
            x = -0.35 + j * 0.33
            k.rb(x - 0.12, x + 0.12, 4.15, 4.45, z + 0.03, z + 0.03 + rnd.uniform(0.15, 0.3), rnd.choice(('blue', 'orange', 'panelG', 'teal')), ch=0.0, ink=False)
    if i == 1:     # a small arm on the bench behind (a 4-axis teaching arm)
        k.rb(-0.5, 0.5, 1.2, 2.0, 0.85, 0.9, 'wood', ch=0.0, ink=False)
        k.rb(-0.45, 0.45, 1.25, 1.95, 0.0, 0.85, 'panelG', ch=0.0, ink=False)
        k.cylr(0.0, 1.6, 0.9, 0.12, 0.1, 'robO', seg=10, ink=False)
        k.tube([(0.0, 1.6, 1.0), (0.05, 1.6, 1.45)], 0.05, 'robW', seg=6, ink=False)
        k.tube([(0.05, 1.6, 1.45), (0.35, 1.5, 1.6)], 0.04, 'robW', seg=6, ink=False)
        k.tube([(0.35, 1.5, 1.6), (0.38, 1.45, 1.35)], 0.025, 'robK', seg=5, ink=False)
    if i == 3:     # a parts rack and a cart
        k.rb(-0.3, 0.3, 2.6, 3.2, 0.1, 0.9, 'alu', ch=0.0, ink=False)
        k.rb(-0.28, 0.28, 2.62, 3.18, 0.9, 1.1, 'orange', ch=0.0, ink=False)
    # the glass (set back) and the collision of the window wall
    k.rb(-0.5 + (0.03 if i > 0 else 0.05), 0.5 - (0.03 if i < 3 else 0.05), -0.33, -0.31, 1.0, 3.52, 'glassT', ch=0.0, ink=False)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, H)


def corner(k, ao):
    k.begin()
    k.rb(-0.47, 0.47, -0.47, 0.47, 0.0, H, 'panelW', ch=0.0, ink=False)
    for (sx, sy) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):     # stainless corner guards on every edge
        k.rb(*sorted((sx * 0.506, sx * 0.512)), *sorted((sy * 0.506, sy * 0.36)), 0.15, 1.07, 'chrome', ch=0.0, ink=False)
        k.rb(*sorted((sx * 0.506, sx * 0.36)), *sorted((sy * 0.506, sy * 0.512)), 0.15, 1.07, 'chrome', ch=0.0, ink=False)
    k.col(-0.5, 0.5, -0.5, 0.5, 0.0, H)
    k.finish('CornerL', ao=ao)


def walls(k, ao):
    for nm in ('WL', 'WL_P', 'WL_V', 'WL_EL', 'WL_ER', 'WL_D', 'WL_Board', 'WL_Sign0', 'WL_Sign1', 'WL_Sign2'):
        wall_module(k, ao, nm, nm)
    for i in range(4):
        k.begin()
        rnd = random.Random(700 + i)
        k.rb(-0.5, 0.5, -0.37, 0.5, 0.0, 1.0, 'conc', ch=0.0, ink=False)
        k.rb(-0.5, 0.5, -0.44, 0.5, 3.52, H, 'conc', ch=0.0, ink=False)
        window_slice(k, i, rnd)
        k.finish('WL_Win%d' % i, ao=ao)
    corner(k, ao)


# ================================================================ the roof bays (laid at 7 m)
def _deck_edges(k, c):
    """the bay's perimeter beams (half on each side of the 8 m grid: every bay draws its own half)"""
    for (x0, x1, y0, y1) in ((-4.0, 4.0, -4.0, -3.85), (-4.0, 4.0, 3.85, 4.0), (-4.0, -3.85, -3.85, 3.85), (3.85, 4.0, -3.85, 3.85)):
        k.rb(x0, x1, y0, y1, -0.25, 0.0, c, ch=0.0, ink=False)     # shallow: clear of the walls' ducts


def roof_a(k, ao):
    """Roof_A: the skylight bay: a steel grid open to the sky over deep white louvres, the bay's beams, the deck round
    the light well"""
    k.begin()
    _deck_edges(k, 'panelD')
    k.rb(-3.85, 3.85, -3.85, -3.0, -0.02, 0.25, 'ceil', ch=0.0, ink=False)
    k.rb(-3.85, 3.85, 3.0, 3.85, -0.02, 0.25, 'ceil', ch=0.0, ink=False)
    k.rb(-3.85, -3.0, -3.0, 3.0, -0.02, 0.25, 'ceil', ch=0.0, ink=False)
    k.rb(3.0, 3.85, -3.0, 3.0, -0.02, 0.25, 'ceil', ch=0.0, ink=False)
    # the light well's sides and the louvres
    for (x0, x1, y0, y1) in ((-3.0, 3.0, -3.0, -2.95), (-3.0, 3.0, 2.95, 3.0), (-3.0, -2.95, -2.95, 2.95), (2.95, 3.0, -2.95, 2.95)):
        k.rb(x0, x1, y0, y1, 0.25, 1.2, 'panelW', ch=0.0, ink=False)
    for j in range(11):
        y = -2.5 + j * 0.5
        k.rb(-2.95, 2.95, y - 0.02, y + 0.02, 0.3, 0.9, 'panelW', ch=0.0, ink=False)
    # the glazing bars (no glass: the sky reads through)
    for j in range(5):
        x = -2.0 + j * 1.0
        k.rb(x - 0.03, x + 0.03, -2.95, 2.95, 1.2, 1.3, 'steel', ch=0.0, ink=False)
    k.rb(-2.95, 2.95, -0.03, 0.03, 1.3, 1.36, 'steel', ch=0.0, ink=False)
    k.finish('Roof_A', ao=ao)


def roof_b(k, ao):
    """Roof_B: a ceiling of 1.2 m tiles in a grid, two rows of diffuser panels, sprinkler heads, a square vent"""
    k.begin()
    _deck_edges(k, 'panelD')
    k.rb(-3.85, 3.85, -3.85, 3.85, 0.0, 0.3, 'ceil', ch=0.0, ink=False)
    lines = []
    for j in range(1, 6):
        u = -3.85 + j * 7.7 / 6
        lines.append([(u - 0.012, -3.85, -0.004), (u + 0.012, -3.85, -0.004), (u + 0.012, 3.85, -0.004), (u - 0.012, 3.85, -0.004)])
        lines.append([(-3.85, u - 0.012, -0.0045), (3.85, u - 0.012, -0.0045), (3.85, u + 0.012, -0.0045), (-3.85, u + 0.012, -0.0045)])
    k.polys(lines, 'panelD', (0, 0, -1))
    for x in (-1.92, 1.92):
        for y in (-2.6, 0.0, 2.6):
            k.rb(x - 0.55, x + 0.55, y - 0.25, y + 0.25, -0.03, 0.0, 'alu', ch=0.0, ink=False)
            k.rb(x - 0.5, x + 0.5, y - 0.2, y + 0.2, -0.04, -0.03, 'diffuser', ch=0.0, ink=False)
    for (x, y) in ((0.0, -1.3), (0.0, 1.3), (-3.2, 0.0), (3.2, 0.0)):
        k.cylr(x, y, -0.06, 0.02, 0.06, 'chrome', seg=6, ink=False)
        k.cylr(x, y, -0.07, 0.035, 0.01, 'chrome', seg=8, ink=False)
    k.rb(-0.3, 0.3, -0.3, 0.3, -0.02, 0.0, 'alu', ch=0.0, ink=False)
    k.polys([[(-0.25, -0.25 + 0.1 * i, -0.024), (0.25, -0.25 + 0.1 * i, -0.024), (0.25, -0.2 + 0.1 * i, -0.024), (-0.25, -0.2 + 0.1 * i, -0.024)] for i in range(5)],
            'aluD', (0, 0, -1))
    k.finish('Roof_B', ao=ao)


def roof_c(k, ao):
    """Roof_C: a services bay: a dark deck 2 m up, two steel trusses, a big duct and a cable ladder, a lamp line"""
    k.begin()
    _deck_edges(k, 'steel')
    k.rb(-3.85, 3.85, -3.85, 3.85, 2.0, 2.2, 'dark', ch=0.0, ink=False)
    for (x0, x1, y0, y1) in ((-3.85, 3.85, -3.85, -3.8), (-3.85, 3.85, 3.8, 3.85), (-3.85, -3.8, -3.8, 3.8), (3.8, 3.85, -3.8, 3.8)):
        k.rb(x0, x1, y0, y1, 0.0, 2.0, 'panelD', ch=0.0, ink=False)
    for y in (-2.0, 2.0):     # the trusses: chords and diagonals
        k.rb(-3.8, 3.8, y - 0.08, y + 0.08, 0.1, 0.22, 'steel', ch=0.0, ink=False)
        k.rb(-3.8, 3.8, y - 0.08, y + 0.08, 1.7, 1.82, 'steel', ch=0.0, ink=False)
        for j in range(8):
            xa = -3.6 + j * 0.95
            k.tube([(xa, y, 0.22), (xa + 0.47, y, 1.7)], 0.035, 'steel', seg=4, ink=False)
            k.tube([(xa + 0.47, y, 1.7), (xa + 0.95, y, 0.22)], 0.035, 'steel', seg=4, ink=False)
    k.tube([(0.0, -3.8, 1.0), (0.0, 3.8, 1.0)], 0.4, 'alu', seg=12, ink=False)
    for y in (-2.6, -0.4, 1.6, 3.2):
        k.tube([(0.0, y - 0.04, 1.0), (0.0, y + 0.04, 1.0)], 0.42, 'aluD', seg=12, ink=False)
    k.rb(1.2, 1.8, -3.8, 3.8, 0.5, 0.53, 'aluD', ch=0.0, ink=False)
    for x in (1.2, 1.77):
        k.rb(x, x + 0.03, -3.8, 3.8, 0.53, 0.6, 'alu', ch=0.0, ink=False)
    for (cx, c) in ((1.35, 'cable'), (1.47, 'cableO'), (1.6, 'cableB')):
        k.tube([(cx, -3.8, 0.56), (cx, 3.8, 0.56)], 0.025, c, seg=4, ink=False)
    for y in (-2.5, 0.0, 2.5):     # pendant lamps (fixtures with a diffuser underneath, unlit by day)
        k.tube([(-2.0, y, 1.7), (-2.0, y, 0.4)], 0.008, 'dark', seg=3, ink=False)
        k.rb(-2.6, -1.4, y - 0.14, y + 0.14, 0.3, 0.4, 'alu', ch=0.02, ink=False)
        k.rb(-2.55, -1.45, y - 0.1, y + 0.1, 0.28, 0.3, 'diffuser', ch=0.0, ink=False)
    k.finish('Roof_C', ao=ao)


# ================================================================ gate, corridor, hatch, stand
def gate(k, ao):
    """GateFrame (half width 2.5): the blast door between the halls: a concrete portal faced in white panels, a deep
    steel frame with chevrons, the header sign, lamps and a camera; GateShutter: the segmented door (rolls up)"""
    k.begin()
    Y0, Y1 = -1.0, 0.6
    OW = 1.55
    TOP = 6.7
    k.rb(-2.5, -OW, Y0 + 0.2, Y1, 0.0, TOP, 'conc', ch=0.0, ink=False)
    k.rb(OW, 2.5, Y0 + 0.2, Y1, 0.0, TOP, 'conc', ch=0.0, ink=False)
    k.rb(-OW, OW, Y0 + 0.2, Y1, 3.4, TOP, 'conc', ch=0.0, ink=False)
    for face in (-1, 1):
        k.push(0, 0, 0 if face < 0 else 180)
        yf = Y0 + 0.2 if face < 0 else -Y1
        # the steel frame round the opening, chevrons on its face
        for (a, b, za, zb) in ((-OW - 0.25, -OW, 0.0, 3.4), (OW, OW + 0.25, 0.0, 3.4), (-OW - 0.25, OW + 0.25, 3.4, 3.65)):
            k.rb(a, b, yf - 0.2, yf + EMB, za, zb, 'steel', ch=0.01)
        chev = []
        for s in (-1, 1):
            xa, xb = (-OW - 0.23, -OW - 0.02) if s < 0 else (OW + 0.02, OW + 0.23)
            for i in range(9):
                z = 0.1 + i * 0.37
                chev.append([(xa, yf - 0.204, z), (xb, yf - 0.204, z + 0.12), (xb, yf - 0.204, z + 0.26), (xa, yf - 0.204, z + 0.14)])
        k.polys(chev, 'yellow', (0, -1, 0))
        # the panels either side, the teal stripe
        for (a, b) in ((-2.495, -OW - 0.25), (OW + 0.25, 2.495)):
            k.rb(a, b, yf - 0.05, yf + EMB, 0.14, 1.08, 'panelG', ch=0.0, ink=False)
            k.rb(a, b, yf - 0.06, yf + EMB, 1.08, 1.2, 'teal', ch=0.0, ink=False)
            k.rb(a, b, yf - 0.05, yf + EMB, 1.2, 4.4, 'panelW', ch=0.0, ink=False)
            k.rb(a, b, yf - 0.06, yf + EMB, 0.0, 0.14, 'skirt', ch=0.0, ink=False)
        k.rb(-OW - 0.25, OW + 0.25, yf - 0.05, yf + EMB, 3.65, 4.4, 'panelW', ch=0.0, ink=False)
        # the header sign and the lamps
        k.rb(-1.5, 1.5, yf - 0.1, yf - 0.05, 3.85, 4.3, 'dark', ch=0.0)
        k.text('TEST CHAMBERS' if face < 0 else 'ASSEMBLY', 0.2, 0.0, yf - 0.104, 3.98, 'panelW', face='y-', font='display', maxw=2.6)
        k.rb(-2.2, -1.9, yf - 0.12, yf - 0.05, 3.9, 4.2, 'dark', ch=0.0)
        k.cylr(-2.05, yf - 0.125, 4.05, 0.08, 0.02, 'orange', seg=10, rot=(90, 0, 0), ink=False)
        k.rb(1.85, 2.15, yf - 0.3, yf - 0.05, 4.0, 4.12, 'chrome', ch=0.0)
        k.tube([(2.0, yf - 0.3, 4.06), (2.0, yf - 0.42, 4.02)], 0.05, 'panelW', seg=8)
        k.pop()
    k.col(-2.5, -OW, Y0, Y1, 0.0, TOP)
    k.col(OW, 2.5, Y0, Y1, 0.0, TOP)
    k.col(-OW, OW, Y0 + 0.2, Y1, 3.35, TOP)
    k.finish('GateFrame', ao=ao)
    # the door: horizontal steel slats with a vision strip
    k.begin()
    for i in range(9):
        z0 = i * 0.34
        k.rb(-1.5, 1.5, -0.06, 0.06, z0 + 0.004, z0 + 0.336, 'alu' if i % 2 else 'panelD', ch=0.01)
    for face in (-1, 1):
        k.rb(-1.0, 1.0, face * 0.064 - 0.002, face * 0.064 + 0.002, 1.75, 1.95, 'glassD', ch=0.0, ink=False)
        k.rb(-1.48, 1.48, *sorted((face * 0.062, face * 0.072)), 0.0, 0.1, 'yellow', ch=0.0, ink=False)
    obj = k.finish('GateShutter', ao=False)
    from kit_base import shutter_hull
    shutter_hull(k.pal, obj)
    k.tris[k.prefix + 'GateShutter'] = sum(len(p.vertices) - 2 for p in obj.data.polygons)


def trail_wall(k, name, ao, kind):
    """1 m of the service corridor's side (turned: its face toward the corridor's middle): panels, a handrail, pipes
    under the ceiling, the ceiling over its half of the corridor with a light line; _B a door, _C a fire point"""
    k.begin()
    k.push(0, 0, 90)
    yf = -0.3
    k.rb(-0.5, 0.5, yf, yf + 0.5, 0.0, 3.6, 'conc', ch=0.0, ink=False)
    k.rb(-0.5, 0.5, yf - 0.05, yf, 0.0, 0.14, 'skirt', ch=0.0, ink=False)
    k.rb(-0.495, 0.495, yf - 0.04, yf, 0.14, 1.1, 'panelG', ch=0.0, ink=False)
    k.rb(-0.5, 0.5, yf - 0.045, yf, 1.1, 1.2, 'teal', ch=0.0, ink=False)
    if kind == 'door':
        k.rb(-0.45, 0.45, yf - 0.06, yf - 0.005, 0.0, 2.3, 'steel', ch=0.0)
        k.rb(-0.4, 0.4, yf - 0.064, yf - 0.06, 0.05, 2.25, 'blue', ch=0.0, ink=False)
        k.rb(0.25, 0.33, yf - 0.11, yf - 0.068, 1.0, 1.06, 'chrome', ch=0.0, ink=False)
        k.rb(-0.495, 0.495, yf - 0.04, yf, 2.3, 3.0, 'panelW', ch=0.0, ink=False)
        k.text('PLANT 2', 0.08, 0.0, yf - 0.068, 1.9, 'panelW', face='y-', font='display', maxw=0.6)
    else:
        k.rb(-0.495, 0.495, yf - 0.04, yf, 1.2, 3.0, 'panelW', ch=0.0, ink=False)
        k.polys([[(-0.495, yf - 0.044, 2.08), (0.495, yf - 0.044, 2.08), (0.495, yf - 0.044, 2.1), (-0.495, yf - 0.044, 2.1)]], 'panelD', (0, -1, 0))
        k.tube([(-0.5, yf - 0.12, 0.95), (0.5, yf - 0.12, 0.95)], 0.025, 'chrome', seg=6, ink=False)
        k.rb(-0.02, 0.02, yf - 0.12, yf - 0.035, 0.9, 0.93, 'chrome', ch=0.0, ink=False)
        if kind == 'fire':
            k.rb(-0.25, 0.25, yf - 0.16, yf - 0.04, 1.3, 2.2, 'red', ch=0.01)
            k.rb(-0.2, 0.2, yf - 0.164, yf - 0.16, 1.4, 2.05, 'glassD', ch=0.0, ink=False)
            k.text('FIRE POINT', 0.05, 0.0, yf - 0.165, 2.1, 'panelW', face='y-', font='display', maxw=0.4)
    k.rb(-0.5, 0.5, yf - 0.05, yf, 3.0, 3.6, 'panelG', ch=0.0, ink=False)
    for (z, r, c) in ((3.25, 0.06, 'green'), (3.42, 0.045, 'blue'), (3.25, 0.04, 'red')):
        yy = yf - 0.12 - (0.14 if c == 'red' else 0.0)
        k.tube([(-0.5, yy, z), (0.5, yy, z)], r, c, seg=8, ink=False)
    # the ceiling over this half of the corridor and the light line along its middle
    k.rb(-0.5, 0.5, yf - 1.94, yf - 0.05, 3.6, 3.75, 'ceil', ch=0.0, ink=False)     # to 1 cm short of the corridor's middle
    k.rb(-0.5, 0.5, yf - 1.94, yf - 1.8, 3.55, 3.6, 'alu', ch=0.0, ink=False)
    k.rb(-0.5, 0.5, yf - 1.92, yf - 1.82, 3.54, 3.55, 'diffuser', ch=0.0, ink=False)
    k.pop()
    k.col(-0.5 + 0.0, 0.0, -0.5, 0.5, 0.0, 3.6)
    k.finish(name, ao=ao)


def hatch(k, ao):
    """the exit: a floor service hatch: a steel plate in a hazard-striped frame, its lifting ring and the stencil"""
    k.begin()
    k.rb(-1.2, 1.2, -0.9, 0.9, 0.0, 0.05, 'steel', ch=0.02, ink=False)
    st = []
    for i in range(14):
        x = -1.15 + i * 0.17
        st.append([(x, -0.88, 0.054), (x + 0.08, -0.88, 0.054), (x + 0.16, -0.8, 0.054), (x + 0.08, -0.8, 0.054)])
        st.append([(x, 0.8, 0.054), (x + 0.08, 0.8, 0.054), (x + 0.16, 0.88, 0.054), (x + 0.08, 0.88, 0.054)])
    k.polys([q for q in st if q[1][0] < 1.18], 'yellow', (0, 0, 1))
    k.rb(-1.0, 1.0, -0.72, 0.72, 0.05, 0.08, 'aluD', ch=0.01, ink=False)
    k.polys([[(x - 0.4, y - 0.02, 0.084), (x + 0.4, y - 0.02, 0.084), (x + 0.4, y + 0.02, 0.084), (x - 0.4, y + 0.02, 0.084)] for x in (-0.45, 0.45) for y in (-0.5, -0.25, 0.0, 0.25, 0.5)],
            'alu', (0, 0, 1))
    X.ring(k, 0.0, -0.55, 0.09, 0.08, 0.012, 'chrome', seg=10, tseg=4)
    k.finish('Hatch', ao=ao)


def stand(k, ao):
    """the stand: an instrument trolley (two shelves, a scope and a tool tray)"""
    k.begin()
    for (x, y) in ((-0.35, -0.25), (0.35, -0.25), (-0.35, 0.25), (0.35, 0.25)):
        k.tube([(x, y, 0.08), (x, y, 0.93)], 0.018, 'alu', seg=6, ink=False)
        k.cylr(x, y, 0.0, 0.04, 0.08, 'rubber', seg=8, ink=False)
    for z in (0.3, 0.92):
        k.rb(-0.4, 0.4, -0.3, 0.3, z, z + 0.03, 'panelG', ch=0.01, ink=False)
    k.rb(-0.3, 0.1, -0.2, 0.2, 0.95, 1.12, 'dark', ch=0.02, ink=False)
    k.rb(-0.28, 0.08, -0.205, -0.2, 0.97, 1.1, 'screen', ch=0.0, ink=False)
    k.rb(0.15, 0.38, -0.2, 0.2, 0.95, 1.0, 'orange', ch=0.01, ink=False)
    k.rb(-0.3, 0.3, -0.2, 0.2, 0.33, 0.5, 'blue', ch=0.02, ink=False)
    k.col(-0.42, 0.42, -0.32, 0.32, 0.0, 1.0)
    k.finish('Stand', ao=ao)


# ================================================================ rooms inside the halls
def room_wall(k, ao, name, door):
    """RoomWall_A / _B (4 x 1): a 3.2 m room wall of white panels on both faces (grey dado, the teal stripe, panel
    joints) under a clerestory of glass between aluminium mullions and a head; a sign on one face; _B has a 1.4 m
    doorway with a steel frame, the sliding leaf parked open on its track and a card reader"""
    k.begin()
    T, HH = 0.09, 3.2
    spans = [(-2.0, -0.75), (0.75, 2.0)] if door else [(-2.0, 2.0)]
    for (a, b) in spans:
        k.rb(a, b, -T, T, 0.0, 2.2, 'panelW', ch=0.0, ink=True)
        for sd in (-1, 1):
            y0, y1 = sorted((sd * T, sd * (T + 0.012)))
            k.rb(a, b, y0, y1, 0.0, 0.14, 'skirt', ch=0.0, ink=False)
            k.rb(a, b, y0, y1, 0.14, 1.06, 'panelG', ch=0.0, ink=False)
            k.rb(a, b, y0, y1, 1.08, 1.2, 'teal', ch=0.0, ink=False)
            k.polys([[(x - 0.006, sd * (T + 0.004), 1.22), (x + 0.006, sd * (T + 0.004), 1.22), (x + 0.006, sd * (T + 0.004), 2.18), (x - 0.006, sd * (T + 0.004), 2.18)]
                     for x in [a + (b - a) * q / 3 for q in (1, 2)]], 'panelG', (0, sd, 0))
        k.col(a, b, -T - 0.01, T + 0.01, 0.0, HH)
    # the clerestory: a sill, glass between mullions, the head
    for (a, b) in spans:
        k.rb(a, b, -0.1, 0.1, 2.2, 2.26, 'alu', ch=0.0)
    if door:
        k.rb(-0.75, 0.75, -0.1, 0.1, 2.33, 2.45, 'panelD', ch=0.0)                            # the door head
    for q in range(6):
        xa, xb = -2.0 + q * 4.0 / 6, -2.0 + (q + 1) * 4.0 / 6
        z0 = 2.45 if door and -0.75 < (xa + xb) / 2 < 0.75 else 2.26
        k.rb(xa + 0.025, xb - 0.025, -0.01, 0.01, z0 + 0.01, 3.07, 'glassT', ch=0.0, ink=False)
        if q < 5:
            k.rb(xb - 0.025, xb + 0.025, -0.05, 0.05, 2.26, 3.08, 'alu', ch=0.0, ink=False)
    for x in (-2.0, 2.0):
        k.rb(min(x, x - 0.05 * (1 if x > 0 else -1)), max(x, x - 0.05 * (1 if x > 0 else -1)), -0.1, 0.1, 2.26, 3.08, 'alu', ch=0.0, ink=False)
    k.rb(-2.0, 2.0, -0.1, 0.1, 3.08, HH, 'alu', ch=0.0)
    if door:
        for x in (-0.75, 0.7):
            k.rb(x, x + 0.05, -T - 0.03, T + 0.03, 0.0, 2.33, 'steel', ch=0.0)
        k.rb(-0.68, 1.95, -T - 0.07, -T - 0.05, 2.36, 2.42, 'alu', ch=0.0, ink=False)            # the track
        k.rb(0.82, 1.94, -T - 0.06, -T - 0.025, 0.02, 2.34, 'panelD', ch=0.0)                # the leaf, parked open
        k.rb(1.2, 1.5, -T - 0.065, -T - 0.06, 1.3, 2.0, 'glassD', ch=0.0, ink=False)
        k.rb(-1.08, -0.94, -T - 0.035, -T - 0.012, 1.1, 1.3, 'dark', ch=0.0, ink=False)
        k.cylr(-1.01, -T - 0.037, 1.26, 0.012, 0.004, 'green', seg=6, rot=(90, 0, 0), ink=False)
        k.col(0.82, 1.94, -T - 0.07, -T - 0.02, 0.0, 2.34)
        k.col(-0.75, 0.75, -0.1, 0.1, 2.33, HH)
    # a sign on the -Y face
    sx0, sx1 = (-1.75, -1.15) if door else (-0.6, 0.6)
    k.rb(sx0, sx1, -T - 0.022, -T - 0.012, 1.5, 1.85, 'teal', ch=0.0, ink=False)
    k.text('LAB 2B' if door else 'ROBOTICS', 0.1, (sx0 + sx1) / 2, -T - 0.025, 1.6, 'panelW', face='y-', font='display', maxw=(sx1 - sx0) - 0.08)
    k.finish(name, ao=ao)


def air_shower(k, ao):
    """AirShower (2 x 3, a walk-through along Y): the airlock booth on the clean-room corridor: two side walls with
    nozzle grilles, the roof with its fan housing, steel portals at both ends with the doors slid open, a floor grate"""
    k.begin()
    for sd in (-1, 1):
        k.rb(sd * 0.92 - 0.08, sd * 0.92 + 0.08, -1.3, 1.3, 0.0, 2.5, 'panelW', ch=0.02)
        g = []
        for j in range(5):
            for i in range(4):
                z = 0.6 + j * 0.32
                y = -0.9 + i * 0.6
                g.append([(sd * 0.835, y - 0.06, z), (sd * 0.835, y + 0.06, z), (sd * 0.835, y + 0.06, z + 0.12), (sd * 0.835, y - 0.06, z + 0.12)])
        k.polys(g, 'aluD', (-sd, 0, 0))
    k.rb(-1.0, 1.0, -1.3, 1.3, 2.5, 2.62, 'panelG', ch=0.0)
    k.rb(-0.6, 0.6, -0.8, 0.8, 2.62, 3.0, 'panelW', ch=0.03)
    k.cylr(0.0, 0.0, 3.0, 0.3, 0.08, 'alu', seg=10, ink=False)
    for yy in (-1.5, 1.3):
        k.rb(-1.0, 1.0, yy, yy + 0.2, 2.2, 2.62, 'steel', ch=0.0)
        for sd in (-1, 1):
            k.rb(sd * 0.92 - 0.08, sd * 0.92 + 0.08, yy, yy + 0.2, 0.0, 2.2, 'steel', ch=0.0)
        k.rb(-0.3, 0.3, yy - 0.006, yy, 2.32, 2.5, 'dark', ch=0.0, ink=False)
        k.text('AIR SHOWER', 0.07, 0.0, yy - 0.011, 2.36, 'green', face='y-', font='display', maxw=0.55)
    k.rb(-0.83, 0.83, -1.3, 1.3, 0.0, 0.03, 'aluD', ch=0.0, ink=False)
    k.polys([[(-0.78, y - 0.012, 0.034), (0.78, y - 0.012, 0.034), (0.78, y + 0.012, 0.034), (-0.78, y + 0.012, 0.034)] for y in [-1.2 + 0.1 * i for i in range(25)]],
            'steel', (0, 0, 1))
    for sd in (-1, 1):
        k.col(sd * 0.92 - 0.08, sd * 0.92 + 0.08, -1.5, 1.5, 0.0, 2.6)
    k.col(-1.0, 1.0, -1.5, 1.5, 2.2, 3.0)
    k.finish('AirShower', ao=ao)


def _rooms(k, ao):
    room_wall(k, ao, 'RoomWall_A', False)
    room_wall(k, ao, 'RoomWall_B', True)
    air_shower(k, ao)


def build(k, ao):
    _rooms(k, ao)
    walls(k, ao)
    roof_a(k, ao)
    roof_b(k, ao)
    roof_c(k, ao)
    gate(k, ao)
    trail_wall(k, 'TrailWall', ao, 'plain')
    trail_wall(k, 'TrailWall_B', ao, 'door')
    trail_wall(k, 'TrailWall_C', ao, 'fire')
    hatch(k, ao)
    stand(k, ao)
