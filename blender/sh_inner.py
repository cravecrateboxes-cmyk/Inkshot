"""INKBOLT kit-stronghold, inside the mountain (zone 2): carved rock hall faces (12 m, up to the cavern roof), the
terrace face (rock on the terrace side up to 14.2 m) and its doorway lintels, the cavern roof tiles, the vehicle hangar
(armoured truck, blast door, workbench, tool chests, tyres, engine hoist, bay paint, oil stains), the ammo depot
(ammo racks, shell pallets, gun racks, the armory cage), the barracks (bunks, footlockers, lockers, mess tables), the
command centre (the tactical table, consoles, the video wall, radio racks), mezzanine decks (posts, steel stairs) and
the observation terrace (spotting scopes, the twin AA gun, the flagpole). See sh_base.py for the conventions."""
import kit_base as KB
import upgrade_shapes_i as UI
import math
import random

from sh_base import (CLIFF_H, HALL_H, LINTEL, MEZZ, rock_face, rock_pillar, sandbag_row, sandbag_wall, crate, drum,  # noqa: F401
                     pipe_rail, rock_lump, steps)

CAVE = ('cave', 'cave2', 'cave3', 'cave3')
ROCK = ('rock', 'rock2', 'rock3', 'rockL')


# ================================================================ hall faces (face -Y, 12 m)
def build_halls(k, ao):
    def face(name, w, seed, extra=None, bands=4):
        rnd = random.Random(seed)
        k.begin()
        rock_face(k, rnd, -0.5, -0.5 + w, HALL_H, CAVE, split=0.75)
        if extra:
            extra(rnd)
        k.finish(name, ao=ao)

    face('Rock2_A', 2, 61)
    face('Rock2_B', 2, 62)
    face('Rock1', 1, 63)

    def lamp(rnd):   # caged bulkhead lamp on a bracket, conduit down to a junction box
        UI.cbox(k, 0.3, 0.7, -0.68, -0.48, 3.2, 3.5, 'steelD', ch=0.02)
        for x in (0.4, 0.5, 0.6):   # the guard bars over the lens
            k.bx(x - 0.008, x + 0.008, -0.705, -0.692, 3.215, 3.485, 'steelD', ink=False)
        k.bx(0.33, 0.67, -0.709, -0.696, 3.34, 3.356, 'steelD', ink=False)
        k.bx(0.45, 0.55, -0.6, -0.45, 3.5, 3.62, 'steelD', ink=False)      # the wall bracket
        k.cyl(0.5, -0.6, 0.3, 0.025, 0.025, 2.9, 'steel2', seg=6, ink=False)
        UI.cbox(k, 0.38, 0.62, -0.62, -0.48, 1.2, 1.5, 'olive2', ch=0.015)
        k.bx(0.4, 0.6, -0.632, -0.616, 1.22, 1.48, 'olive', ink=False)    # its lid and screws
        for (x, z) in ((0.42, 1.24), (0.58, 1.24), (0.42, 1.46), (0.58, 1.46)):
            k.bx(x - 0.01, x + 0.01, -0.638, -0.63, z - 0.01, z + 0.01, 'steel', ink=False)
        for z in (0.8, 2.0, 2.9):   # conduit saddles
            k.bx(0.47, 0.53, -0.632, -0.56, z, z + 0.03, 'steelD', ink=False)
    face('Rock2_Lamp', 2, 64, lamp)
    k.begin()
    k.bx(0.33, 0.67, -0.688, -0.684, 3.225, 3.475, 'lamp', ink=False)
    k.finish('Rock2_Lamp_Glow', ao=False)

    def cable(rnd):   # cable tray and a pipe run along the face at 3 m, a stencilled sign
        k.bx(-0.5, 1.5, -0.75, -0.5, 3.0, 3.06, 'steel2', ink=False)
        k.bx(-0.5, 1.5, -0.75, -0.72, 3.06, 3.16, 'steel2', ink=False)
        k.cyl(-0.5, -0.62, 3.45, 0.07, 0.07, 2.0, 'olive', seg=8, rot=(0, 90, 0), caps=False)
        k.cyl(0.47, -0.62, 3.45, 0.1, 0.1, 0.03, 'olive2', seg=8, rot=(0, 90, 0), ink=False)   # a bolted flange mid-run
        for x in (0.1, 0.9):   # pipe brackets into the rock
            k.bx(x - 0.03, x + 0.03, -0.62, -0.45, 3.355, 3.375, 'steelD', ink=False)
        k.bx(0.12, 0.88, -0.72, -0.45, 1.32, 1.88, 'steelD', ink=False)    # the mounting plate, standing clear of the rock
        y = UI.framed_sign(k, 0.1, 0.9, -0.72, 1.3, 1.9, 'amber', 'ink', face=-1)
        k.bx(0.15, 0.85, y - 0.003, y, 1.76, 1.79, 'ink', ink=False)
        k.text('SECTOR %d' % rnd.randint(2, 7), 0.5, y - 0.004, 1.5, 0.18, 'ink', maxw=0.66, font='display')
    face('Rock2_Cable', 2, 65, cable)

    k.begin()   # corner pillar
    rock_pillar(k, random.Random(66), HALL_H, CAVE)
    k.finish('RockC', ao=ao)

    # terrace face modules (column between the halls and the terrace): hall side (-Y) to 12 m in the cave rock, the
    # terrace side (+Y, sunlit rock) up to 14.2 m where the massif's shell starts
    def tface(name, w, seed):
        rnd = random.Random(seed)
        k.begin()
        rock_face(k, rnd, -0.5, -0.5 + w, HALL_H, CAVE, back=0.38, split=0.8)
        rock_face(k, rnd, -0.5, -0.5 + w, CLIFF_H, ROCK, y0=0.5, back=0.38, side=1)
        k.finish(name, ao=ao)
    tface('Face2', 2, 67)
    tface('Face1', 1, 68)
    k.begin()   # terrace face corner: a 14.2 m pillar
    rock_pillar(k, random.Random(69), CLIFF_H, ROCK)
    k.finish('FaceC', ao=ao)
    # doorway lintel (a passage cell of the terrace face): clear up to 4.2 m, a steel beam, rock above both sides
    k.begin()
    rnd = random.Random(70)
    k.bx(-0.5, 0.5, -0.5, 0.5, LINTEL, LINTEL + 0.45, 'conc2')
    for yc in (-0.56, 0.56):
        UI.i_beam(k, -0.494, 0.494, yc, LINTEL - 0.02, LINTEL + 0.3, 0.14, 'steelD', web='steel2')
        for x in (-0.3, 0.3):   # web stiffeners
            k.bx(x - 0.008, x + 0.008, yc - 0.06, yc + 0.06, LINTEL + 0.015, LINTEL + 0.265, 'steelD', ink=False)
    for i, (a, b) in enumerate(((LINTEL + 0.45, 8.0), (8.0, HALL_H))):
        k.bxr(0, -0.25, (a + b) / 2, 0.988 - 0.012 * i, 0.5, b - a - 0.01, CAVE[i], rot=(rnd.uniform(-2, 2), 0, 0))
    for i, (a, b) in enumerate(((LINTEL + 0.45, 8.3), (8.3, 11.2), (11.2, CLIFF_H))):
        k.bxr(0, 0.25, (a + b) / 2, 0.982 - 0.012 * i, 0.5, b - a - 0.01, ROCK[i + 1], rot=(rnd.uniform(-2, 2), 0, 0))
    k.finish('Lintel', ao=ao)

    # cavern roof [6, 8] (layer 12): a rock slab, its underside at the layer height, hanging lumps; B: a steel arch
    # rib with a hanging lamp; C: a vent duct and a cable tray
    def roof(name, seed, extra=None):
        rnd = random.Random(seed)
        k.begin()
        k.bx(-3.0, 3.0, -4.0, 4.0, 0.0, 0.9, 'cave2')
        for i, (y, w) in enumerate(((-2.6, 0.5), (0.4, 0.7), (2.9, 0.45))):   # blasting scars: shallow rock ribs across the tile
            y += rnd.uniform(-0.4, 0.4)
            k.hullp([(-2.98, y - w, 0.06), (2.98, y - w, 0.06 + 0.02 * i), (-2.98, y + w, 0.06), (2.98, y + w, 0.06 + 0.02 * i),
                     (-2.9, y + rnd.uniform(-0.1, 0.1), -rnd.uniform(0.12, 0.2)), (2.9, y + rnd.uniform(-0.1, 0.1), -rnd.uniform(0.12, 0.2))], 'cave')
        for i in range(6):   # hanging rock lumps (the blasted ceiling is never a flat plane)
            x, y = rnd.uniform(-2.4, 2.4), rnd.choice((-1, 1)) * rnd.uniform(2.3, 3.4)   # clear of the ducts, ribs and lamps
            UI.rock(k, rnd, (x, y, 0.08 + 0.011 * i), rnd.uniform(0.35, 0.6), rnd.uniform(0.3, 0.55), -rnd.uniform(0.2, 0.38),
                    UI.shade('cave3', 'cave', 'cave2'), n=6, top=2)
        if extra:
            extra(rnd)
        k.finish(name, ao=ao)
    roof('Roof_A', 71)

    def rib(rnd):
        k.bx(-3.0, 3.0, -0.12, 0.12, -0.35, -0.012, 'steelD')
        k.bx(-3.0, 3.0, -0.2, 0.2, -0.4, -0.35, 'steel2', ink=False)
        k.cyl(0.0, 1.8, -1.6, 0.012, 0.012, 1.6, 'steelD', seg=4, ink=False)
        k.cyl(0.0, 1.8, -1.85, 0.28, 0.12, 0.25, 'steelD', seg=8)
    roof('Roof_B', 72, rib)
    k.begin()
    k.cyl(0.0, 1.8, -1.86, 0.24, 0.24, 0.012, 'lampW', seg=8, ink=False)
    k.finish('Roof_B_Glow', ao=False)

    def duct(rnd):
        k.bx(-3.0, 3.0, -1.6, -0.9, -0.75, -0.05, 'steel')
        for x in (-2.0, 0.0, 2.0):
            k.bx(x - 0.04, x + 0.04, -1.64, -0.86, -0.79, -0.09, 'steel2', ink=False)
            k.cyl(x, -1.25, -0.05, 0.02, 0.02, 0.05, 'steelD', seg=4, ink=False)
        k.bx(-3.0, 3.0, 1.0, 1.5, -0.3, -0.24, 'steel2', ink=False)
    roof('Roof_C', 73, duct)


# ================================================================ hangar
def wheel(k, x, y, z, r, w, c='tire'):
    k.cyl(x - w / 2, y, z, r, r, w, c, seg=10, rot=(0, 90, 0))
    k.cyl(x + (w / 2 + 0.003 if x > 0 else -w / 2 - 0.013), y, z, r * 0.52, r * 0.52, 0.01, 'olive2', seg=8, rot=(0, 90, 0), ink=False)


def build_hangar(k, ao):
    # armoured 6x6 truck [3, 7] (made-up BRUTE 6x6), nose toward -Y
    k.begin()

    def tc(f):
        return 'oliveL' if f.normal.z > 0.6 else ('olive2' if f.normal.z < -0.3 else 'olive')
    k.bx(-1.15, 1.15, -3.3, 3.2, 0.62, 0.92, 'steelD')
    # armoured cab: sloped bonnet and windscreen, slit windows
    k.hullp([(-1.25, -3.35, 0.9), (1.25, -3.35, 0.9), (-1.25, -1.0, 0.9), (1.25, -1.0, 0.9), (-1.2, -3.35, 1.7), (1.2, -3.35, 1.7),
             (-1.2, -2.5, 2.0), (1.2, -2.5, 2.0), (-1.15, -2.0, 2.9), (1.15, -2.0, 2.9), (-1.2, -1.0, 2.95), (1.2, -1.0, 2.95)], tc)
    k.hullp([(-1.0, -2.47, 2.06), (1.0, -2.47, 2.06), (-0.95, -2.06, 2.75), (0.95, -2.06, 2.75), (-1.0, -2.5, 2.04), (0.95, -2.03, 2.79)], 'glassD')
    for s in (-1, 1):
        k.bx(s * 1.227 - 0.005, s * 1.227 + 0.005, -1.9, -1.2, 2.2, 2.55, 'glassD', ink=False)
        k.bx(s * 1.24 - 0.004, s * 1.24 + 0.004, -1.95, -1.1, 1.0, 2.1, 'olive2', ink=False)   # door
    # troop compartment
    k.hullp([(-1.3, -0.95, 0.9), (1.3, -0.95, 0.9), (-1.3, 3.25, 0.9), (1.3, 3.25, 0.9), (-1.3, -0.95, 2.6), (1.3, -0.95, 2.6),
             (-1.3, 3.25, 2.6), (1.3, 3.25, 2.6), (-1.1, -0.95, 3.0), (1.1, -0.95, 3.0), (-1.1, 3.25, 3.0), (1.1, 3.25, 3.0)], tc)
    for s in (-1, 1):
        for y in (0.2, 1.4, 2.5):
            k.bx(s * 1.302 - 0.004, s * 1.302 + 0.004, y - 0.25, y + 0.25, 1.9, 2.1, 'ink', ink=False)
        k.bx(s * 1.31 - 0.004, s * 1.31 + 0.004, -0.6, 3.0, 1.0, 1.08, 'olive2', ink=False)
        k.text('BRUTE', s * 1.312, 1.6, 1.2, 0.36, 'paint', face='x+' if s > 0 else 'x-', font='display')
    k.bx(-0.6, 0.6, 3.25, 3.31, 1.0, 2.5, 'olive2')   # rear door
    for (z0, z1) in ((1.08, 1.68), (1.78, 2.42)):   # pressed panels on the door
        k.bx(-0.5, 0.5, 3.304, 3.314, z0, z1, 'olive', ink=False)
    k.bx(-0.08, 0.08, 3.31, 3.36, 1.6, 1.75, 'steelD', ink=False)
    for z in (1.2, 2.25):   # door hinges, a vision block
        k.bx(-0.66, -0.52, 3.3, 3.34, z, z + 0.12, 'steelD', ink=False)
    k.bx(-0.22, 0.22, 3.3, 3.322, 2.1, 2.25, 'glassD', ink=False)
    for s in (-1, 1):   # side mirrors on arms, grab handles, an exhaust stack
        k.beam((s * 1.22, -2.1, 2.4), (s * 1.45, -2.3, 2.45), 0.03, 'steelD', ink=False)
        k.bx(*sorted((s * 1.42, s * 1.48)), -2.4, -2.2, 2.3, 2.6, 'steelD', ink=False)
        k.bx(*sorted((s * 1.305, s * 1.335)), 0.6, 0.64, 2.0, 2.45, 'steelD', ink=False)
    k.cyl(1.22, -0.98, 1.0, 0.07, 0.07, 2.3, 'steelD', seg=8)
    k.cyl(1.22, -0.98, 3.3, 0.09, 0.07, 0.06, 'steelD', seg=8, ink=False)
    # roof ring with a machine gun, jerry cans, spare tyre, bull bar, winch, lamps
    k.cyl(0, 1.0, 3.0, 0.62, 0.62, 0.18, 'olive2', seg=10)
    k.bx(-0.12, 0.12, 0.5, 1.0, 3.18, 3.45, 'gunmetal')
    k.cyl(0, 0.5, 3.33, 0.045, 0.04, 1.0, 'steelD', seg=6, rot=(90, 0, 0))
    k.bxr(0, 1.25, 3.42, 0.9, 0.06, 0.4, 'olive2', rot=(-12, 0, 0))
    for x in (-0.95, -0.6):   # jerry cans in a rack: pressed sides, a cap, the three-bar handle
        UI.cbox(k, x - 0.15, x + 0.15, 3.0, 3.24, 2.6, 2.92, 'olive', ch=0.02)
        k.bx(x - 0.12, x + 0.12, 3.24, 3.246, 2.65, 2.86, 'olive2', ink=False)
        k.cyl(x + 0.08, 3.12, 2.92, 0.025, 0.025, 0.04, 'steelD', seg=6, ink=False)
        k.bx(x - 0.1, x + 0.0, 3.1, 3.14, 2.92, 2.97, 'steelD', ink=False)
    k.bx(-1.15, -0.4, 3.24, 3.27, 2.55, 2.62, 'steelD', ink=False)
    UI.tyre(k, 0.65, 3.45, 1.85, 0.48, 0.28, axis='y', hub='olive2', seg=12, tread=False, nuts=6)
    k.bx(-1.2, 1.2, -3.55, -3.35, 0.6, 0.85, 'steelD')
    for x in (-1.05, 1.05):
        k.beam((x, -3.5, 0.75), (x * 0.95, -3.4, 1.55), 0.09, 'steelD', ink=False)
    k.bx(-0.35, 0.35, -3.5, -3.35, 0.88, 1.15, 'steel2')
    for x in (-0.85, 0.85):   # headlights: unlit glass in armoured hoods (no glow)
        k.bx(x - 0.18, x + 0.18, -3.39, -3.35, 1.22, 1.48, 'steelD', ink=False)
        k.bx(x - 0.13, x + 0.13, -3.396, -3.39, 1.26, 1.44, 'glass', ink=False)
        k.bx(x - 0.18, x + 0.18, -3.45, -3.35, 1.48, 1.52, 'steelD', ink=False)
    for i in range(6):   # grille bars
        x = -0.3 + i * 0.12
        k.bx(x - 0.025, x + 0.025, -3.362, -3.35, 1.2, 1.6, 'steelD', ink=False)
    for y in (-2.1, 0.4, 2.0):
        for s in (-1, 1):
            UI.tyre(k, s * 1.12, y, 0.6, 0.6, 0.42, axis='x', hub='olive2', seg=12, nuts=6)
    for s in (-1, 1):   # fenders over the front wheel and the rear pair
        for (y0, y1) in ((-2.75, -1.45), (-0.25, 2.65)):
            k.hullp([(s * 0.92, y0, 1.25), (s * 0.92, y1, 1.25), (s * 1.4, y0 + 0.05, 1.25), (s * 1.4, y1 - 0.05, 1.25),
                     (s * 0.92, y0, 1.31), (s * 0.92, y1, 1.31), (s * 1.4, y0 + 0.05, 1.3), (s * 1.4, y1 - 0.05, 1.3)], 'olive2', ink=False)
    k.col(-1.32, 1.32, -3.55, 3.32, 0.0, 3.0)
    k.finish('Landmark_Truck', ao=ao)

    # blast door [8, 1] set into the hangar wall (front -Y, back against the rock): two leaves, frame, stripes
    k.begin()
    k.bx(-4.0, 4.0, -0.2, 0.5, 6.0, 6.8, 'conc')
    for s in (-1, 1):
        x0, x1 = (s * 3.4, s * 4.0) if s > 0 else (s * 4.0, s * 3.4)
        k.bx(x0, x1, -0.2, 0.5, 0.0, 6.0, 'conc')
        k.stripes(x0 + 0.05, x1 - 0.05, 0.2, 2.0, -0.204, -1, 2)
    k.bx(-3.4, 3.4, 0.1, 0.4, 0.0, 6.0, 'steel2')
    for x in (-1.7, 1.7):
        for z in (1.0, 2.5, 4.0, 5.3):
            k.bx(x - 1.6, x + 1.6, 0.06, 0.1, z, z + 0.12, 'steelD', ink=False)
    k.bx(-0.04, 0.04, 0.05, 0.1, 0.0, 6.0, 'ink', ink=False)
    k.text('HANGAR 2', 0.0, -0.205, 6.15, 0.45, 'paint', maxw=4.0, font='display')
    # Stage 11 detail: rivet lines between the bands, a scuffed kick plate on each leaf
    for x in (-1.7, 1.7):
        for z in (1.78, 3.28, 4.7):
            KB.rivet_strip(k, x - 1.5, x + 1.5, z, 0.1, 'steel', every=0.22)
        KB.kick_plate(k, x - 1.6, x + 1.6, 0.1, 'steelD', h=0.55, z0=0.0, bolts='steel')
    k.col(-4.0, -3.4, -0.2, 0.5, 0.0, 6.0)
    k.col(3.4, 4.0, -0.2, 0.5, 0.0, 6.0)
    k.col(-3.4, 3.4, 0.08, 0.5, 0.0, 6.0)
    k.col(-4.0, 4.0, -0.2, 0.5, 6.0, 6.8)
    k.finish('BlastDoor', ao=ao)

    k.begin()   # workbench [2, 1] (front -Y): steel bench, vice, tools on a pegboard, drawers
    UI.slab_top(k, -0.95, 0.95, -0.4, 0.35, 0.86, 0.94, 'wood', edge='crate2')
    for x in (-0.88, 0.88):   # angle-iron legs, a foot rail
        for y in (-0.34, 0.28):
            UI.angle_iron(k, (x, y, 0.0), (x, y, 0.86), 0.05, 0.008, 'steel2', ink=False, turn=0.0 if x < 0 else 1.57)
        k.bx(x - 0.02, x + 0.02, -0.325, 0.265, 0.12, 0.16, 'steel2', ink=False)
    UI.cbox(k, 0.2, 0.82, -0.33, 0.27, 0.1, 0.8, 'olive2', ch=0.012)   # drawer unit
    for z in (0.16, 0.38, 0.6):
        k.bx(0.24, 0.78, -0.342, -0.327, z, z + 0.18, 'olive', ink=False)
        k.bx(0.44, 0.58, -0.352, -0.338, z + 0.12, z + 0.145, 'steel', ink=False)
    k.bx(-0.95, 0.95, 0.35, 0.45, 0.94, 2.0, 'olive')   # pegboard and the tools on it
    for i in range(18):
        for j in range(5):
            if (i * 3 + j) % 4 == 0:
                x, z = -0.88 + i * 0.104, 1.05 + j * 0.2
                k.bx(x - 0.008, x + 0.008, 0.344, 0.35, z - 0.008, z + 0.008, 'olive2', ink=False)
    for (x, z) in ((-0.72, 1.25), (-0.55, 1.22)):   # spanners: a shaft and two open jaws
        k.bx(x - 0.012, x + 0.012, 0.33, 0.343, z, z + 0.42, 'steel', ink=False)
        k.hullp([(x - 0.04, 0.33, z + 0.42), (x + 0.04, 0.33, z + 0.42), (x - 0.04, 0.343, z + 0.42), (x + 0.04, 0.343, z + 0.42),
                 (x - 0.015, 0.33, z + 0.48), (x + 0.015, 0.33, z + 0.48), (x - 0.015, 0.343, z + 0.48), (x + 0.015, 0.343, z + 0.48)], 'steel', ink=False)
    for (x, z) in ((-0.25, 1.15), (0.0, 1.2)):   # hammers: handle and head
        k.bx(x - 0.014, x + 0.014, 0.33, 0.343, z, z + 0.32, 'wood', ink=False)
        k.bx(x - 0.07, x + 0.07, 0.326, 0.343, z + 0.32, z + 0.37, 'steelD', ink=False)
    k.bx(0.25, 0.75, 0.325, 0.343, 1.5, 1.82, 'steel2', ink=False)          # a saw blade on its hook
    k.bx(0.27, 0.73, 0.32, 0.326, 1.76, 1.8, 'wood', ink=False)
    for x in (0.55, 0.62, 0.69, 0.76):   # screwdrivers
        k.bx(x - 0.012, x + 0.012, 0.33, 0.343, 1.15, 1.25, 'flag', ink=False)
        k.bx(x - 0.004, x + 0.004, 0.335, 0.343, 1.25, 1.4, 'steel', ink=False)
    UI.cbox(k, -0.62, -0.34, -0.36, -0.2, 0.94, 1.0, 'steelD', ch=0.01)     # the vice: base, jaws, screw handle
    k.bx(-0.6, -0.36, -0.36, -0.3, 1.0, 1.12, 'steelD')
    k.bx(-0.6, -0.36, -0.26, -0.2, 1.0, 1.12, 'steelD')
    k.cyl(-0.48, -0.36, 1.05, 0.02, 0.02, 0.08, 'steel', seg=6, rot=(90, 0, 0), ink=False)
    k.bx(-0.58, -0.38, -0.46, -0.43, 1.035, 1.065, 'steel', ink=False)
    k.col(-0.95, 0.95, -0.4, 0.45, 0.0, 0.94)
    k.col(-0.95, 0.95, 0.35, 0.45, 0.94, 2.0)
    k.finish('Workbench', ao=ao)

    k.begin()   # rolling tool chest [1, 1] (front -Y)
    UI.cbox(k, -0.36, 0.36, -0.25, 0.25, 0.12, 1.05, 'red', ch=0.015)
    for s in (-1, 1):   # side handles and the lid's hinge strip
        k.bx(*sorted((s * 0.36, s * 0.39)), -0.12, 0.12, 0.98, 1.0, 'steel', ink=False)
    k.bx(-0.34, 0.34, 0.22, 0.26, 1.05, 1.07, 'rust', ink=False)
    for i in range(5):
        z = 0.22 + i * 0.16
        k.bx(-0.33, 0.33, -0.255, -0.25, z, z + 0.12, 'rust', ink=False)
        k.bx(-0.12, 0.12, -0.262, -0.255, z + 0.08, z + 0.1, 'steel', ink=False)
    for x in (-0.28, 0.28):
        k.cyl(x - 0.03, -0.15, 0.06, 0.06, 0.06, 0.06, 'tire', seg=6, rot=(0, 90, 0), ink=False)
        k.cyl(x - 0.03, 0.15, 0.06, 0.06, 0.06, 0.06, 'tire', seg=6, rot=(0, 90, 0), ink=False)
    k.col(-0.36, 0.36, -0.26, 0.26, 0.0, 1.05)
    k.finish('ToolChest', ao=ao)

    k.begin()   # tyre stack [1, 1]
    for i in range(4):
        UI.tyre_flat(k, 0.03 * (i % 2), 0.01 * (i % 3), i * 0.236, 0.42 - 0.005 * (i % 2), 0.232, rim='steelD', seg=14)
    k.col(-0.42, 0.42, -0.42, 0.42, 0.0, 0.95)
    k.finish('Tyres', ao=ao)

    k.begin()   # engine hoist [1, 1] (front -Y): A-frame legs, boom, chain and hook, an engine block hanging
    for s in (-1, 1):   # splayed legs on casters
        k.beam((s * 0.12, 0.35, 0.09), (s * 0.32, -0.38, 0.09), 0.07, 'red')
        k.cyl(s * 0.32, -0.38, 0.0, 0.04, 0.04, 0.05, 'tire', seg=6, rot=(0, 90, 0), ink=False)
    k.bx(-0.2, 0.2, 0.28, 0.42, 0.04, 0.14, 'red')
    for x in (-0.15, 0.15):
        k.cyl(x, 0.35, 0.0, 0.04, 0.04, 0.05, 'tire', seg=6, rot=(0, 90, 0), ink=False)
    k.cyl(0, 0.3, 0.14, 0.06, 0.06, 1.8, 'red', seg=8)
    k.beam((0, 0.3, 1.9), (0, -0.4, 2.1), 0.08, 'red')
    k.tube((0, 0.22, 0.5), (0, -0.05, 1.98), 0.035, 0.03, 'steelD', seg=6)          # hydraulic ram
    k.bx(-0.05, 0.05, 0.12, 0.22, 0.45, 0.6, 'steelD', ink=False)
    k.beam((0, 0.2, 0.55), (0.0, 0.05, 0.75), 0.02, 'steel', ink=False)            # pump handle
    k.cyl(0, -0.4, 1.47, 0.012, 0.012, 0.6, 'steelD', seg=4, ink=False)            # chain and hook
    k.cyl(0, -0.4, 1.38, 0.035, 0.03, 0.1, 'steelD', seg=6, ink=False)
    UI.cbox(k, -0.18, 0.18, -0.6, -0.2, 0.95, 1.28, 'steel2', ch=0.02)             # engine block, head, sump
    k.bx(-0.15, 0.15, -0.58, -0.22, 1.28, 1.36, 'steelD')
    k.bx(-0.14, 0.14, -0.56, -0.24, 0.89, 0.95, 'steelD', ink=False)
    for y in (-0.52, -0.42, -0.32):
        k.cyl(-0.2, y, 1.12, 0.035, 0.03, 0.04, 'steelD', seg=6, rot=(0, -90, 0), ink=False)
    k.col(-0.35, 0.35, -0.42, 0.42, 0.0, 1.4)
    k.finish('Hoist', ao=ao)

    k.begin()   # parking bay paint [4, 8] (no collision): yellow side lines, hatched end, a number
    for x in (-1.9, 1.9):
        k.qz(x - 0.06, x + 0.06, -3.9, 3.9, 0.012, 1, 'amber')
    k.qz(-1.84, 1.84, 3.78, 3.9, 0.012, 1, 'amber')
    for i in range(5):
        x = -1.6 + i * 0.6
        k.poly([(x, 3.2, 0.016), (x + 0.22, 3.2, 0.016), (x + 0.52, 3.72, 0.016), (x + 0.3, 3.72, 0.016)], 'amber', (0, 0, 1))
    k.text('BAY 3', 0.0, 2.2, 0.02, 0.5, 'paint', face='up', font='display')
    k.finish('BayPaint', ao=False)

    k.begin()   # oil stain decal [2, 2]
    rnd = random.Random(81)
    k.disc(0.1, 0.0, 0.01, 0.7, 'asph2', n=9, rnd=rnd, jag=0.25)
    k.disc(-0.4, 0.35, 0.014, 0.3, 'asph2', n=7, rnd=rnd, jag=0.3)
    k.finish('Stain', ao=False)


# ================================================================ ammo depot
def build_depot(k, ao):
    # ammo rack [4, 1] along X: steel shelving (three shelves) packed with ammo crates and shell cases, open both sides
    for name, seed in (('AmmoRack_A', 91), ('AmmoRack_B', 92)):
        rnd = random.Random(seed)
        k.begin()
        for x in (-1.95, -0.65, 0.65, 1.95):
            for y in (-0.42, 0.42):
                UI.angle_iron(k, (x, y, 0.0), (x, y, 2.4), 0.083, 0.012, 'steel2', turn=-1.5708 if y < 0 else 0.0)   # legs outside the crates
                k.bx(x - 0.07, x + 0.07, y - 0.07, y + 0.07, 0.0, 0.012, 'steelD', ink=False)
            k.beam((x, -0.4, 0.2), (x, 0.4, 0.78), 0.025, 'steel2', ink=False)   # side bracing
            k.beam((x, 0.4, 0.98), (x, -0.4, 1.56), 0.025, 'steel2', ink=False)
        for z in (0.08, 0.86, 1.64):
            k.bx(-2.0, 2.0, -0.45, 0.45, z, z + 0.05, 'amber' if z < 0.1 else 'steel', ink=z < 0.1)
            k.bx(-2.0, 2.0, -0.47, -0.43, z + 0.05, z + 0.12, 'amber', ink=False)
            k.bx(-2.0, 2.0, 0.43, 0.47, z + 0.05, z + 0.12, 'amber', ink=False)
            x = -1.9
            while x < 1.8:
                w = rnd.choice((0.55, 0.7, 0.9))
                if x + w > 1.92:
                    w = 1.92 - x
                if w < 0.3:
                    break
                kind = rnd.random()
                h = 0.62 if z < 1.6 else rnd.uniform(0.45, 0.6)
                if kind < 0.65:
                    c = rnd.choice(('olive', 'oliveL', 'olive2'))
                    x0, x1 = x + 0.025, x + w - 0.025
                    UI.cbox(k, x0, x1, -0.41, 0.41, z + 0.05, z + 0.05 + h, c, ch=0.015)
                    zl = z + 0.05 + h * 0.8
                    for sg in (-1, 1):   # lid seam, latches and a stencil band on both faces
                        yf = sg * 0.41

                        def ys(din, dout):
                            return sorted((yf - sg * din, yf + sg * dout))
                        k.bx(x0 + 0.015, x1 - 0.015, *ys(0.004, 0.005), zl, zl + 0.022, 'olive2' if c != 'olive2' else 'steelD', ink=False)
                        for xx in (x0 + 0.08, x1 - 0.08):
                            if min(abs(xx - u) for u in (-1.95, -0.65, 0.65, 1.95)) < 0.13:
                                continue   # clear of the uprights
                            k.bx(xx - 0.02, xx + 0.02, *ys(0.008, 0.011), zl - 0.05, zl + 0.03, 'steelD', ink=False)
                        k.bx((x0 + x1) / 2 - 0.12, (x0 + x1) / 2 + 0.12, *ys(0.002, 0.005), z + 0.05 + h * 0.35,
                             z + 0.05 + h * 0.45, 'hazard' if rnd.random() < 0.5 else 'paint', ink=False)
                else:   # an open shell box: brass cases with olive tips showing over the rim
                    UI.cbox(k, x + 0.03, x + w - 0.03, -0.4, 0.4, z + 0.05, z + 0.45, 'olive2', ch=0.012)
                    n = int((w - 0.05) / 0.2)
                    for i in range(n):
                        cx = x + 0.13 + i * 0.2
                        k.cyl(cx, 0.0, z + 0.42, 0.065, 0.065, 0.06, 'brass', seg=8, ink=False)
                        k.cyl(cx, 0.0, z + 0.48, 0.065, 0.02, 0.14, 'oliveL', seg=8, ink=False)
                x += w
        k.bx(-2.0, 2.0, -0.45, 0.45, 2.4, 2.44, 'steel2')
        k.col(-2.0, 2.0, -0.47, 0.47, 0.0, 2.44)
        k.finish(name, ao=ao)

    k.begin()   # artillery shells on a pallet [1, 1]: brass cases in an open crate, olive tips showing
    for y in (-0.4, 0.0, 0.4):
        k.bx(-0.45, 0.45, y - 0.05, y + 0.05, 0.0, 0.1, 'crate2')
    for x in (-0.38, 0.0, 0.38):
        k.bx(x - 0.06, x + 0.06, -0.45, 0.45, 0.1, 0.13, 'wood', ink=False)
    UI.plank_crate(k, 0.0, 0.0, 0.13, 0.84, 0.84, 0.49, 'olive2', 'olive', brace=False)
    for i in range(3):
        for j in range(3):
            x, y = -0.27 + i * 0.27, -0.27 + j * 0.27
            k.cyl(x, y, 0.56, 0.1, 0.1, 0.08, 'brass', seg=10, ink=False)
            k.cyl(x, y, 0.64, 0.105, 0.105, 0.03, 'rust', seg=10, ink=False)    # driving band
            k.cyl(x, y, 0.67, 0.1, 0.06, 0.12, 'olive', seg=10, ink=False)      # ogive
            k.cyl(x, y, 0.79, 0.06, 0.02, 0.07, 'olive', seg=10, ink=False)
            k.cyl(x, y, 0.855, 0.022, 0.012, 0.03, 'steelD', seg=6, ink=False)  # fuze
    k.text('HE 155', 0.0, -0.43, 0.3, 0.12, 'paint', font='display', maxw=0.5)
    k.col(-0.45, 0.45, -0.45, 0.45, 0.0, 0.9)
    k.finish('Shells', ao=ao)

    k.begin()   # wall gun rack [2, 1] (front -Y, back to the wall): rifles in a steel rack, ammo boxes below
    k.bx(-0.95, 0.95, 0.2, 0.42, 0.0, 1.95, 'steel2')
    for (x0, x1, z0, z1) in ((-0.95, -0.89, 0.55, 1.95), (0.89, 0.95, 0.55, 1.95), (-0.89, 0.89, 1.89, 1.95), (-0.89, 0.89, 1.0, 1.04)):
        k.bx(x0, x1, 0.192, 0.2, z0, z1, 'steelD', ink=False)          # the back board's frame and rail
    k.bx(-0.94, 0.94, -0.25, 0.19, 0.0, 0.55, 'olive2')
    k.bx(-0.94, 0.94, -0.27, 0.19, 0.55, 0.6, 'steel')
    for i in range(7):
        x = -0.78 + i * 0.26
        UI.rifle(k, x, 0.06, 0.6, 1.2, wood='wood', metal='gunmetal', mag='steelD', face=-1)
        k.bx(x - 0.05, x + 0.05, -0.08, 0.2, 0.594, 0.64, 'steelD', ink=False)       # butt cradle
    k.bx(-0.94, 0.94, -0.08, 0.16, 1.5, 1.56, 'steel', ink=False)
    for i in range(8):   # the slotted muzzle rail: a tooth between every two rifles
        x = -0.91 + i * 0.26
        k.bx(x - 0.02, x + 0.02, -0.1, -0.075, 1.48, 1.58, 'steel', ink=False)
    k.beam((-0.9, -0.12, 1.53), (0.9, -0.12, 1.53), 0.014, 'steelD', ink=False)       # the lock chain and padlock
    k.bx(0.86, 0.94, -0.15, -0.1, 1.45, 1.53, 'brass', ink=False)
    for x in (-0.6, 0.0, 0.6):   # cabinet doors: a panel, hinge side and a pull
        k.bx(x - 0.27, x + 0.27, -0.262, -0.25, 0.08, 0.5, 'olive', ink=False)
        k.bx(x + 0.12, x + 0.2, -0.272, -0.262, 0.4, 0.43, 'steel', ink=False)
        k.bx(x - 0.24, x + 0.24, -0.266, -0.262, 0.15, 0.17, 'olive2', ink=False)
    k.col(-0.95, 0.95, -0.27, 0.42, 0.0, 1.95)
    k.finish('GunRack', ao=ao)

    # armory cage fence (link runs along Blender Y): square tube frame, bars every 0.25 m, 2.4 m tall
    def fence(y0, y1, post):
        k.bx(-0.03, 0.03, y0, y1, 2.34, 2.4, 'steel2')
        k.bx(-0.025, 0.025, y0, y1, 0.08, 0.13, 'steel2', ink=False)
        k.bx(-0.02, 0.02, y0, y1, 1.2, 1.24, 'steel2', ink=False)
        n = max(1, int(round((y1 - y0) / 0.25)))
        for i in range(n):
            y = y0 + (i + 0.5) * (y1 - y0) / n
            k.bx(-0.012, 0.012, y - 0.012, y + 0.012, 0.13, 2.34, 'steelD', ink=False)
        if post:
            k.bx(-0.04, 0.04, -0.04, 0.04, 0.0, 2.45, 'steel2')
    k.begin(); fence(-0.5, 0.5, True); k.col(-0.05, 0.05, -0.5, 0.5, 0.0, 2.4); k.finish('FenceFull', ao=ao)
    k.begin(); fence(-0.5, -0.04, False); k.col(-0.05, 0.05, -0.5, 0.0, 0.0, 2.4); k.finish('FenceHalf', ao=ao)
    k.begin()
    k.bx(-0.05, 0.05, -0.05, 0.05, 0.0, 2.48, 'steel2')
    k.finish('FencePost', ao=ao)


# ================================================================ barracks
def build_barracks(k, ao):
    k.begin()   # double bunk [1, 2] along Y, head at +Y (against the wall), ladder at the foot
    for (x, y) in ((-0.43, -0.95), (0.43, -0.95), (-0.43, 0.95), (0.43, 0.95)):
        k.cyl(x, y, 0.0, 0.03, 0.03, 1.85, 'olive2', seg=8)
        k.cyl(x, y, 1.85, 0.032, 0.02, 0.03, 'olive2', seg=8, ink=False)
        k.cyl(x, y, 0.0, 0.04, 0.035, 0.02, 'steelD', seg=8, ink=False)
    for (y0, y1) in ((0.93, 0.97), (-0.97, -0.93)):   # head and foot rails
        k.bx(-0.42, 0.42, y0, y1, 1.62, 1.66, 'olive2', ink=False)
        k.bx(-0.42, 0.42, y0, y1, 0.68, 0.72, 'olive2', ink=False)
    for z in (0.3, 1.25):
        for x in (-0.45, 0.45):   # side rails of the frame
            k.bx(x - 0.02 if x < 0 else x - 0.02, x + 0.02, -0.93, 0.93, z, z + 0.06, 'olive2')
        for y in (-0.6, -0.2, 0.2, 0.6):   # slats
            k.bx(-0.43, 0.43, y - 0.03, y + 0.03, z + 0.035, z + 0.055, 'steel2', ink=False)
        UI.soft_box(k, -0.42, 0.42, -0.94, 0.94, z + 0.06, z + 0.2, 'linen', c=0.04)
        UI.soft_box(k, -0.435, 0.435, -0.95, 0.42, z + 0.17, z + 0.235, 'blanket', c=0.025)
        k.bx(-0.441, 0.441, 0.3, 0.426, z + 0.175, z + 0.245, 'linen', ink=False)        # the sheet turned down over it
        UI.soft_box(k, -0.3, 0.3, 0.58, 0.9, z + 0.19, z + 0.31, 'paint', c=0.05)
    for z in (0.5, 0.8, 1.05):   # ladder rungs on two rails at the foot
        k.cyl(0.28, -0.99, z, 0.014, 0.014, 0.16, 'steel2', seg=6, rot=(0, 90, 0), ink=False)
    for x in (0.27, 0.45):
        k.bx(x - 0.012, x + 0.012, -1.0, -0.976, 0.3, 1.3, 'olive2', ink=False)
    k.col(-0.47, 0.47, -0.99, 0.99, 0.0, 1.85)
    k.finish('Bunk', ao=ao)
    k.begin()   # footlocker [1, 1] (front -Y)
    UI.cbox(k, -0.4, 0.4, -0.24, 0.24, 0.0, 0.45, 'olive', ch=0.015)
    UI.cbox(k, -0.42, 0.42, -0.26, 0.26, 0.44, 0.5, 'olive2', ch=0.012)
    for (x, y) in ((-0.4, -0.24), (0.4, -0.24), (0.4, 0.24), (-0.4, 0.24)):   # corner caps
        k.bx(x - 0.03, x + 0.03, y - 0.03, y + 0.03, 0.0, 0.06, 'steelD', ink=False)
    k.bx(-0.04, 0.04, -0.252, -0.24, 0.32, 0.47, 'brass', ink=False)
    k.bx(-0.03, 0.03, -0.27, -0.252, 0.27, 0.33, 'brass', ink=False)
    for s in (-1, 1):
        k.bx(*sorted((s * 0.4, s * 0.415)), -0.08, 0.08, 0.32, 0.36, 'steelD', ink=False)
    k.text('%d' % 17, 0.25, -0.243, 0.12, 0.1, 'paint', font='display')
    k.col(-0.42, 0.42, -0.26, 0.26, 0.0, 0.5)
    k.finish('Footlocker', ao=ao)
    k.begin()   # steel locker pair [1, 1] (front -Y)
    for x in (-0.23, 0.23):
        UI.cbox(k, x - 0.22, x + 0.22, -0.25, 0.25, 0.0, 1.95, 'olive', ch=0.012)
        k.bx(x - 0.2, x + 0.2, -0.258, -0.248, 0.1, 1.9, 'olive2', ink=False)
        k.bx(x - 0.2, x + 0.2, -0.256, -0.248, 0.0, 0.08, 'steelD', ink=False)
        for z in (1.58, 1.66, 1.74, 0.3, 0.38):
            k.bx(x - 0.12, x + 0.12, -0.265, -0.258, z, z + 0.035, 'ink', ink=False)
        k.bx(x + 0.13, x + 0.165, -0.268, -0.258, 0.92, 1.12, 'steel', ink=False)
        k.bx(x + 0.135, x + 0.16, -0.278, -0.268, 0.95, 0.99, 'brass', ink=False)
        k.bx(x - 0.08, x + 0.08, -0.264, -0.258, 1.82, 1.87, 'paper', ink=False)
    k.col(-0.46, 0.46, -0.26, 0.26, 0.0, 1.95)
    k.finish('Locker', ao=ao)
    k.begin()   # mess table [3, 2] along X with two benches, mugs and trays
    UI.slab_top(k, -1.4, 1.4, -0.42, 0.42, 0.72, 0.78, 'olive2', edge='steelD')
    for x in (-1.2, 1.2):
        for y in (-0.33, 0.33):
            UI.round_leg(k, x, y, 0.0, 0.72, 0.025, 'steel2', foot='steelD')
        k.bx(x - 0.015, x + 0.015, -0.33, 0.33, 0.15, 0.18, 'steel2', ink=False)
    for y in (-0.82, 0.82):
        UI.slab_top(k, -1.4, 1.4, y - 0.15, y + 0.15, 0.42, 0.47, 'wood', edge='crate2')
        for x in (-1.2, 1.2):
            for dy in (-0.1, 0.1):
                UI.round_leg(k, x, y + dy, 0.0, 0.42, 0.02, 'steel2', foot='steelD')
    for (x, y) in ((-0.9, -0.2), (-0.1, 0.2), (0.7, -0.2)):   # mess trays with food in the wells, a mug with a handle
        UI.cbox(k, x - 0.2, x + 0.2, y - 0.15, y + 0.15, 0.78, 0.805, 'steel', ch=0.008, ink=False)
        k.bx(x - 0.17, x - 0.02, y - 0.12, y + 0.12, 0.802, 0.81, 'map2', ink=False)
        k.bx(x + 0.02, x + 0.17, y - 0.12, y - 0.01, 0.802, 0.81, 'tan', ink=False)
        k.bx(x + 0.02, x + 0.17, y + 0.01, y + 0.12, 0.802, 0.81, 'rust', ink=False)
        k.cyl(x + 0.28, y, 0.78, 0.045, 0.04, 0.1, 'paint', seg=8, ink=False)
        k.cyl(x + 0.28, y, 0.873, 0.035, 0.035, 0.004, 'crate2', seg=8, ink=False)
        k.bx(x + 0.32, x + 0.345, y - 0.008, y + 0.008, 0.8, 0.86, 'paint', ink=False)
    k.col(-1.4, 1.4, -0.97, 0.97, 0.0, 0.78)
    k.finish('MessTable', ao=ao)


# ================================================================ command centre
def build_command(k, ao):
    # the tactical table [6, 4]: steel base, a sand-table relief of the massif and the valley, a river, markers,
    # a model helicopter, a glowing grid rim (glow companion)
    k.begin()
    rnd = random.Random(101)
    UI.cbox(k, -2.8, 2.8, -1.8, 1.8, 0.1, 0.85, 'steelD', ch=0.025)
    k.bx(-2.7, 2.7, -1.7, 1.7, 0.0, 0.1, 'ink', ink=False)                         # the kick recess
    UI.cbox(k, -2.9, 2.9, -1.9, 1.9, 0.85, 0.95, 'steel2', ch=0.02)
    for x in (-1.85, -0.92, 0.0, 0.92, 1.85):   # access panels round the plinth
        for s in (-1, 1):
            k.bx(x - 0.008, x + 0.008, *sorted((s * 1.8, s * 1.806)), 0.15, 0.8, 'ink', ink=False)
    for y in (-0.9, 0.0, 0.9):
        for s in (-1, 1):
            k.bx(*sorted((s * 2.8, s * 2.806)), y - 0.008, y + 0.008, 0.15, 0.8, 'ink', ink=False)
    k.bx(-2.7, 2.7, -1.7, 1.7, 0.95, 1.0, 'map2')
    for s in (-1, 1):
        k.bx(-2.6, 2.6, s * 1.81 - 0.004, s * 1.81 + 0.004, 0.25, 0.7, 'gunmetal', ink=False)
    # the massif along the east edge, the opposite range along the west, the valley floor between
    for i in range(7):
        y = -1.45 + i * 0.48
        h = rnd.uniform(0.32, 0.55)
        zb = 1.002 + 0.005 * (i % 2)
        k.hullp([(1.2, y - 0.3, zb), (2.6, y - 0.3, zb), (1.2, y + 0.3, zb), (2.6, y + 0.3, zb), (2.0 + rnd.uniform(-0.2, 0.2), y, 1.0 + h)],
                lambda f: 'snow' if f.normal.z > 0.8 else ('map' if f.normal.z > 0.3 else 'rock'))
        h = rnd.uniform(0.18, 0.34)
        k.hullp([(-2.6, y - 0.28, zb), (-1.4, y - 0.28, zb), (-2.6, y + 0.28, zb), (-1.4, y + 0.28, zb), (-2.1 + rnd.uniform(-0.2, 0.2), y, 1.0 + h)],
                lambda f: 'map' if f.normal.z > 0.3 else 'rock')
    pts = [(-0.3, -1.7), (0.1, -0.9), (-0.25, 0.0), (0.2, 0.8), (-0.1, 1.7)]
    for (a, b) in zip(pts, pts[1:]):
        k.beam((a[0], a[1], 1.006), (b[0], b[1], 1.006), 0.12, 'mapW', ink=False)
    for (x, y, c) in ((1.0, -0.6, 'red'), (0.6, 0.9, 'red'), (-0.9, 0.3, 'mapW'), (-1.1, -1.0, 'mapW'), (0.3, -1.3, 'amber')):
        k.cyl(x, y, 1.0, 0.012, 0.012, 0.24, 'steelD', seg=4, ink=False)
        k.bx(x, x + 0.12, y - 0.005, y + 0.005, 1.14, 1.22, c, ink=False)
    k.bx(0.55, 0.95, -0.15, -0.05, 1.12, 1.2, 'olive')
    k.cyl(0.75, -0.1, 1.2, 0.01, 0.01, 0.04, 'steelD', seg=4, ink=False)
    k.bx(0.5, 1.0, -0.115, -0.085, 1.24, 1.245, 'steelD', ink=False)
    k.col(-2.9, 2.9, -1.9, 1.9, 0.0, 1.0)
    k.finish('Landmark_Table', ao=ao)
    k.begin()   # rim glow + the valley's grid lines
    for s in (-1, 1):
        y0, y1 = sorted((s * 1.902, s * 1.906))
        k.bx(-2.9, 2.9, y0, y1, 0.88, 0.92, 'screen', ink=False)
        x0, x1 = sorted((s * 2.902, s * 2.906))
        k.bx(x0, x1, -1.9, 1.9, 0.88, 0.92, 'screen', ink=False)
    for i in range(1, 6):
        x = -1.2 + i * 0.4
        k.bx(x - 0.008, x + 0.008, -1.7, 1.7, 1.003, 1.004, 'screen', ink=False)
    k.finish('Landmark_Table_Glow', ao=False)

    # operator console [2, 1]: a steel desk with screens back to back (operators on both sides)
    k.begin()
    UI.cbox(k, -0.95, 0.95, -0.4, 0.4, 0.06, 0.74, 'steel2', ch=0.02)
    k.bx(-0.9, 0.9, -0.36, 0.36, 0.0, 0.06, 'ink', ink=False)
    UI.slab_top(k, -0.98, 0.98, -0.45, 0.45, 0.74, 0.8, 'steelD', edge='gunmetal')
    for s in (-1, 1):
        for x in (-0.48, 0.48):
            k.bxr(x, s * 0.08, 1.1, 0.78, 0.07, 0.5, 'gunmetal', rot=(s * -8, 0, 0))
            k.bx(x - 0.05, x + 0.05, s * 0.08 - 0.03, s * 0.08 + 0.03, 0.8, 0.86, 'gunmetal', ink=False)    # stand
            UI.push_rot(k, (x, s * 0.08, 1.1), rx=s * -8)
            for (a, b, c0, c1) in ((-0.39, 0.39, -0.25, -0.215), (-0.39, 0.39, 0.215, 0.25), (-0.39, -0.355, -0.215, 0.215), (0.355, 0.39, -0.215, 0.215)):
                k.bx(a, b, *sorted((s * 0.035, s * 0.047)), c0, c1, 'steelD', ink=False)     # bezel round the screen
            k.pop()
        UI.cbox(k, -0.6, 0.6, s * 0.33 - 0.12, s * 0.33 + 0.12, 0.8, 0.83, 'steelD', ch=0.006, ink=False)   # keyboard
        for i in range(4):
            k.bx(-0.55, 0.55, s * 0.33 - 0.09 + i * 0.05, s * 0.33 - 0.06 + i * 0.05, 0.83, 0.836, 'gunmetal', ink=False)
        k.bx(-0.9, 0.9, s * 0.4 - 0.004, s * 0.4 + 0.004, 0.12, 0.7, 'steelD', ink=False)
        UI.louvre(k, -0.85, -0.45, s * 0.404, 0.2, 0.5, 'steelD', 'gunmetal', face=s, n=4)
    k.col(-0.98, 0.98, -0.45, 0.45, 0.0, 1.4)
    k.finish('Console', ao=ao)
    k.begin()
    for s in (-1, 1):
        for x in (-0.48, 0.48):
            k.bxr(x, s * 0.08 + s * 0.04, 1.1, 0.7, 0.006, 0.42, 'screen' if x < 0 else 'mapW', rot=(s * -8, 0, 0), ink=False)
    k.finish('Console_Glow', ao=False)

    # video wall [6, 1] against the wall (front -Y): steel frame, 3 x 2 screens (glow), a clock strip
    k.begin()
    UI.cbox(k, -2.95, 2.95, 0.05, 0.45, 0.0, 0.9, 'steel2', ch=0.02)
    for x in (-1.95, -0.98, 0.0, 0.98, 1.95):   # cabinet doors and their pulls
        k.bx(x - 0.44, x + 0.44, 0.042, 0.054, 0.1, 0.8, 'steelD', ink=False)
        k.bx(x + 0.3, x + 0.4, 0.036, 0.042, 0.62, 0.66, 'steel', ink=False)
    k.bx(-2.95, 2.95, 0.1, 0.4, 0.9, 4.2, 'steelD')
    UI.cbox(k, -2.95, 2.95, 0.05, 0.45, 4.2, 4.6, 'steel2', ch=0.02)
    for i in range(3):   # bezels: a frame and mullion round every screen
        for j in range(2):
            x0 = -2.85 + i * 1.92
            z0 = 1.0 + j * 1.6
            UI.screen(k, x0 + 0.0, x0 + 1.88, 0.1, z0 - 0.04, z0 + 1.56, 'gunmetal', face=-1, d=0.025)
    k.bx(-2.85, -2.35, 0.042, 0.054, 4.28, 4.52, 'gunmetal', ink=False)   # a speaker grille in the header
    k.bx(-1.0, 1.0, 0.045, 0.05, 4.28, 4.52, 'ink', ink=False)
    k.text('OPS 24', 2.3, 0.04, 4.3, 0.2, 'amber', font='display')
    k.col(-2.95, 2.95, 0.05, 0.45, 0.0, 4.6)
    k.finish('VideoWall', ao=ao)
    k.begin()
    for i in range(3):
        for j in range(2):
            x0 = -2.85 + i * 1.92
            z0 = 1.0 + j * 1.6
            c = ('screen', 'mapW', 'screenD', 'mapW', 'screen', 'screenD')[i * 2 + j]
            k.qy(x0 + 0.04, x0 + 1.84, z0, z0 + 1.52, 0.095, -1, c)
            ink2 = 'screen' if c == 'screenD' else 'screenD'
            if c == 'mapW':   # a map: a coast outline of land blocks and a grid
                for (a, b, c0, c1) in ((0.15, 0.7, 0.2, 0.9), (0.75, 1.1, 0.75, 1.3), (1.2, 1.7, 0.3, 0.7)):
                    k.qy(x0 + a, x0 + b, z0 + c0, z0 + c1, 0.092, -1, 'screen')
                for t in (0.38, 0.76, 1.14):
                    k.qy(x0 + 0.06, x0 + 1.82, z0 + t, z0 + t + 0.012, 0.089, -1, 'screenD')
            else:   # a status page: a header bar, bar graph columns, list rows
                k.qy(x0 + 0.08, x0 + 1.8, z0 + 1.3, z0 + 1.45, 0.092, -1, ink2)
                for n_ in range(6):
                    h = 0.2 + 0.12 * ((n_ * 5 + i + j) % 5)
                    k.qy(x0 + 0.12 + n_ * 0.14, x0 + 0.22 + n_ * 0.14, z0 + 0.12, z0 + 0.12 + h, 0.092, -1, ink2)
                for r_ in range(4):
                    k.qy(x0 + 1.05, x0 + 1.75, z0 + 0.2 + r_ * 0.25, z0 + 0.26 + r_ * 0.25, 0.092, -1, ink2)
    for (x, z) in ((-2.0, 1.6), (-1.4, 2.0), (0.2, 3.1), (1.6, 1.4), (2.0, 3.6)):
        k.qy(x - 0.08, x + 0.08, z - 0.08, z + 0.08, 0.086, -1, 'beacon')
    k.text('0742', 0.0, 0.044, 4.31, 0.18, 'beacon', font='display')
    k.finish('VideoWall_Glow', ao=False)

    k.begin()   # radio rack [1, 1] (front -Y)
    k.bx(-0.4, 0.4, -0.3, 0.3, 0.0, 1.8, 'steelD')
    for i in range(5):
        z = 0.2 + i * 0.32
        k.bx(-0.36, 0.36, -0.306, -0.296, z, z + 0.26, 'gunmetal', ink=False)
        for x in (-0.33, 0.33):   # rack handles
            k.bx(x - 0.012, x + 0.012, -0.34, -0.306, z + 0.04, z + 0.06, 'steel', ink=False)
            k.bx(x - 0.012, x + 0.012, -0.34, -0.306, z + 0.2, z + 0.22, 'steel', ink=False)
            k.bx(x - 0.007, x + 0.007, -0.345, -0.334, z + 0.035, z + 0.225, 'steel', ink=False)
        for x in (-0.2, -0.08):   # knobs
            k.cyl(x, -0.306, z + 0.13, 0.03, 0.026, 0.025, 'steelD', seg=8, rot=(90, 0, 0), ink=False)
        k.bx(0.02, 0.26, -0.311, -0.306, z + 0.08, z + 0.2, 'screenD', ink=False)   # the dial window
        k.bx(0.12, 0.13, -0.315, -0.311, z + 0.09, z + 0.19, 'amber', ink=False)
    k.cyl(0.25, 0.1, 1.8, 0.012, 0.01, 0.9, 'steelD', seg=4, ink=False)
    k.col(-0.4, 0.4, -0.3, 0.3, 0.0, 1.8)
    k.finish('RadioRack', ao=ao)


# ================================================================ decks, stairs, terrace
def build_decks(k, ao):
    k.begin()   # mezzanine deck post (floor to the slab underside)
    k.bx(-0.16, 0.16, -0.16, 0.16, 0.0, 0.03, 'steelD')
    for (x, y) in ((-0.12, -0.12), (0.12, 0.12), (0.12, -0.12), (-0.12, 0.12)):
        k.cyl(x, y, 0.03, 0.018, 0.018, 0.03, 'steelD', seg=6, ink=False)
    k.bx(-0.1, 0.1, -0.1, -0.08, 0.025, MEZZ - 0.31, 'steel2')
    k.bx(-0.1, 0.1, 0.08, 0.1, 0.025, MEZZ - 0.31, 'steel2')
    k.bx(-0.012, 0.012, -0.084, 0.084, 0.034, MEZZ - 0.304, 'steel2', ink=False)
    k.bx(-0.13, 0.13, -0.13, 0.13, MEZZ - 0.33, MEZZ - 0.3, 'steelD', ink=False)
    k.col(-0.1, 0.1, -0.1, 0.1, 0.0, MEZZ - 0.3)
    k.finish('DeckPost', ao=ao)
    k.begin()   # steel stair [2, 6] rising toward +Y to the deck top (2.4 m), stringers, hand rails, treads
    Y = 3.0
    n = 24
    for i in range(n):
        y0 = -Y + i * 6.0 / n
        top = (i + 1) * MEZZ / n
        k.bx(-0.85, 0.85, y0 + 0.01, y0 + 0.24, top - 0.04, top, 'steel' if i % 2 else 'steel2', ink=False)
        k.bx(-0.84, 0.84, y0 + 0.006, y0 + 0.035, top - 0.05, top + 0.004, 'hazard', ink=False)       # nosing
        for r in (0.09, 0.15, 0.21):
            k.bx(-0.8, 0.8, y0 + r - 0.006, y0 + r + 0.006, top - 0.01, top + 0.005, 'steelD', ink=False)
    for s in (-1, 1):
        x = s * 0.9
        k.hullp([(x - 0.05, -Y, 0.0), (x + 0.05, -Y, 0.0), (x - 0.05, Y, MEZZ - 0.3), (x + 0.05, Y, MEZZ - 0.3),
                 (x - 0.05, -Y, 0.25), (x + 0.05, -Y, 0.25), (x - 0.05, Y, MEZZ), (x + 0.05, Y, MEZZ)], 'olive2')
        k.beam((x, -Y + 0.05, 1.0), (x, Y - 0.05, MEZZ + 1.0), 0.05, 'amber')
        for j in range(4):
            y = -Y + 0.2 + j * (2 * Y - 0.4) / 3
            z = (y + Y) * MEZZ / (2 * Y)
            k.cyl(x, y, z + 0.12, 0.025, 0.025, 0.88, 'steel2', seg=5, ink=False)
        for j in range(3):
            ya, yb = -Y + j * 2.0, -Y + (j + 1) * 2.0
            k.col(x - 0.07, x + 0.07, ya, yb, 0.0, (yb + Y) * MEZZ / (2 * Y) + 1.05)
    steps(k, -0.84, 0.84, -Y, Y, 0.0, MEZZ, n // 2)   # walkable: 0.5 m treads (the nav cell), 0.2 m rise
    k.finish('Stair', ao=ao)


def build_terrace(k, ao):
    k.begin()   # spotting scope on a pedestal [1, 1], looking out toward -Y
    k.bx(-0.25, 0.25, -0.25, 0.25, 0.0, 0.12, 'conc2')
    k.cyl(0, 0, 0.12, 0.06, 0.05, 1.05, 'steel2', seg=6)
    k.bx(-0.12, 0.12, -0.1, 0.1, 1.15, 1.25, 'steelD')
    for x in (-0.085, 0.085):
        k.cyl(x, 0.15, 1.36, 0.055, 0.075, 0.62, 'olive', seg=8, rot=(90, 0, 0))
    k.bx(-0.12, 0.12, -0.12, 0.12, 1.28, 1.44, 'olive2')
    k.col(-0.25, 0.25, -0.25, 0.25, 0.0, 1.3)
    k.finish('Scope', ao=ao)
    k.begin()   # twin AA gun [3, 3] in a sandbag ring (barrels toward -Y)
    for a in range(10):
        if a in (4, 5):
            continue
        ang = math.radians(a * 36 + 90)
        dz = 0.008 * (a % 2)
        k.push(math.cos(ang) * 1.25, math.sin(ang) * 1.25, a * 36 + 180)
        sandbag_row(k, -0.36, 0.36, 0.0, dz, n=2, h=0.24, d=0.36)
        sandbag_row(k, -0.3, 0.3, 0.0, 0.25 + dz, n=1, h=0.21, d=0.32)
        k.pop()
    k.cyl(0, 0, 0, 0.6, 0.55, 0.3, 'olive2', seg=12)                       # pedestal with its bolt ring
    for i in range(10):
        a = i / 10 * 2 * math.pi
        k.cyl(math.cos(a) * 0.5, math.sin(a) * 0.5, 0.3, 0.025, 0.025, 0.03, 'steelD', seg=6, ink=False)
    k.cyl(0, 0, 0.3, 0.46, 0.42, 0.12, 'steelD', seg=12)                     # traverse ring
    k.cyl(0, 0, 0.42, 0.4, 0.36, 0.33, 'olive', seg=12)
    k.hullp([(-0.5, -0.25, 0.75), (0.5, -0.25, 0.75), (-0.5, 0.3, 0.75), (0.5, 0.3, 0.75), (-0.45, -0.32, 1.05), (0.45, -0.32, 1.05),
             (-0.5, 0.3, 1.2), (0.5, 0.3, 1.2), (-0.35, -0.05, 1.27), (0.35, -0.05, 1.27)], UI.shade('oliveL', 'olive', 'olive2'))
    for x in (-0.38, 0.38):   # receivers, barrels with cooling jackets and flash hiders, drum magazines
        UI.cbox(k, x - 0.09, x + 0.09, -0.4, 0.2, 0.98, 1.16, 'gunmetal', ch=0.015)
        k.cyl(x, -0.2, 1.05, 0.06, 0.05, 1.7, 'steelD', seg=8, rot=(80, 0, 0))
        k.cyl(x, -0.43, 1.09, 0.075, 0.075, 0.5, 'gunmetal', seg=8, rot=(80, 0, 0), ink=False)
        k.cyl(x, -1.85, 1.34, 0.07, 0.06, 0.14, 'gunmetal', seg=8, rot=(80, 0, 0), ink=False)
        k.cyl(x + (0.17 if x > 0 else -0.17), -0.1, 1.07, 0.16, 0.16, 0.08, 'olive2', seg=10, rot=(0, 90, 0))
    k.bx(-0.06, 0.06, 0.2, 0.75, 0.76, 0.82, 'steelD', ink=False)
    k.bx(-0.3, 0.3, 0.31, 0.43, 0.77, 1.05, 'steelD')
    UI.soft_box(k, -0.2, 0.2, 0.55, 0.8, 0.82, 0.88, 'olive2', c=0.02)                 # gunner's seat and back
    UI.soft_box(k, -0.18, 0.18, 0.78, 0.84, 0.88, 1.15, 'olive2', c=0.015)
    k.beam((-0.55, 0.1, 1.1), (-0.55, 0.42, 1.0), 0.03, 'steelD', ink=False)          # handwheels
    k.cyl(-0.58, 0.42, 1.0, 0.1, 0.1, 0.02, 'steelD', seg=10, rot=(0, 90, 0), ink=False)
    k.col(-0.62, 0.62, -0.62, 0.62, 0.0, 1.3)
    for a in range(10):
        if a in (4, 5):
            continue
        ang = math.radians(a * 36 + 90)
        cx, cy = math.cos(ang) * 1.25, math.sin(ang) * 1.25
        k.col(cx - 0.3, cx + 0.3, cy - 0.3, cy + 0.3, 0.0, 0.46)
    k.finish('AAGun', ao=ao)
    k.begin()   # flagpole [1, 1] with a made-up emblem flag
    UI.cbox(k, -0.3, 0.3, -0.3, 0.3, 0.0, 0.25, 'conc', ch=0.025)
    k.cyl(0, 0, 0.24, 0.1, 0.07, 0.13, 'steel2', seg=8, ink=False)
    k.cyl(0, 0, 0.25, 0.06, 0.04, 8.0, 'steel', seg=8)
    k.cyl(0, 0, 8.25, 0.06, 0.06, 0.05, 'steel2', seg=8, ink=False)               # the truck
    k.sph(0, 0, 8.37, 0.09, 'brass', seg=(8, 5))
    k.cyl(0, 0, 8.28, 0.03, 0.03, 0.06, 'brass', seg=6, ink=False)
    # the flag: four panels, each turned a little the other way (a ripple), the stripe drawn over it on both faces
    xs = [0.06, 0.58, 1.1, 1.6, 2.1]
    ys = [0.0, 0.09, -0.06, 0.08, -0.04]
    for i in range(4):
        a, b = (xs[i], ys[i]), (xs[i + 1], ys[i + 1])
        zt0, zt1 = 8.1 - 0.03 * i, 8.1 - 0.03 * (i + 1)
        zb0, zb1 = 6.9 - 0.05 * i, 6.9 - 0.05 * (i + 1)
        k.hullp([(a[0], a[1] - 0.008, zb0), (a[0], a[1] + 0.008, zb0), (a[0], a[1] - 0.008, zt0), (a[0], a[1] + 0.008, zt0),
                 (b[0], b[1] - 0.008, zb1), (b[0], b[1] + 0.008, zb1), (b[0], b[1] - 0.008, zt1), (b[0], b[1] + 0.008, zt1)], 'flag')
        zm0, zm1 = (zt0 + zb0) / 2, (zt1 + zb1) / 2
        for sg in (-1, 1):
            k.poly([(a[0], a[1] + sg * 0.012, zm0 - 0.12), (b[0], b[1] + sg * 0.012, zm1 - 0.12), (b[0], b[1] + sg * 0.012, zm1 + 0.12),
                    (a[0], a[1] + sg * 0.012, zm0 + 0.12)], 'paint', (0, sg, 0))
    k.cyl(0.045, 0.0, 1.0, 0.006, 0.006, 7.2, 'paint', seg=4, ink=False)          # halyard and cleat
    k.bx(0.04, 0.07, -0.03, 0.03, 1.2, 1.24, 'steelD', ink=False)
    k.col(-0.3, 0.3, -0.3, 0.3, 0.0, 2.0)
    k.finish('Flagpole', ao=ao)


def build_inner(k, ao):
    build_halls(k, ao)
    build_hangar(k, ao)
    build_depot(k, ao)
    build_barracks(k, ao)
    build_command(k, ao)
    build_decks(k, ao)
    build_terrace(k, ao)
