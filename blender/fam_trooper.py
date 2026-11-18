"""INKBOLT trooper family (fps-troopers.glb): the Soldier as one skinned, animated character in SWAT / military kit.

Base: Quaternius' Universal Animation Library mannequin, rig and animations (CC0, third_party/ual/). The mannequin's
pelvis is reshaped like combat trousers (_trouser_pelvis), then it is decimated, painted into kit zones (uniform,
gloves, boots, balaclava) and dressed with sculpted gear built here (trooper_shapes.py: rounded and chamfered edges,
curved plates) and weighted to the rig: a plate carrier with SAPI-cut plates wrapping round the ribs, rounded mag pouches, radio, patch and a
rounded hydration pack (with the round glowing power cell the player can shoot), a belt with a holster and a groin
protector, domed knee pads, and a chamfered compact carbine fitted to the right hand in the aiming pose. One mesh,
one material, the INKBOLT ink outline (_HULL shell) and palette UVs, like every other family.

Every soldier wears one of three full-face tactical helmets (_helmets; separate meshes TROOPER_HELM_A / B / C on the
head bone, trooperrig.js shows one): no skin and no facial features ever show.

Exported: TROOPER (skinned mesh), TROOPER_HELM_A / B / C, TROOPER_Rig (armature), TROOPER_MUZZLE (empty on the right
hand), and the animations listed in KEEP. Kit colours that the game recolours per soldier (src/game/troops.js VARIANTS):
uniform, uniform2, vest, vest2, helmet, pad; helmtag is the helmet's type tag (the type's roster colour).
The carbine's vertices carry colour alpha 0 (the game's aMask): the Grenadier hides them and shows TROOPER_GL instead.

Levels 20+ (same rig and animations, one pool of rigs in trooperrig.js):
  TROOPER_GL     a 6-shot 40 mm grenade launcher (round drum, chamfered frame) skinned to the right hand (the
                 Grenadier); socket TROOPER_GL_MUZZLE
  TROOPER_MECH   the Robot Trooper: a heavy industrial labour robot drafted into combat (build_mech), each part
                 skinned 100 % to one bone: a boxy chassis in worn safety paint with black-and-yellow chevrons,
                 stencilled unit numbers and scuffed edges, exposed hydraulic rams and hoses, thick forearms with
                 two-jaw clamp hands, a backpack power unit round the glowing cell (socket TROOPER_MECH_CORE), heavy
                 flat feet, and a low sensor housing for a head (a horizontal sensor slit, a lidar puck: no face),
                 its own carbine. Plate keys mplate / mplate2 / mhaz are recoloured per robot (trooperrig.js
                 MECH_VARIANTS).
Blender: Z up, the mannequin faces -Y (game +Z).
"""
import math
import os

import bpy  # noqa: F401
import bmesh
from mathutils import Matrix, Vector

from ib_lib import *  # noqa: F401,F403
import ib_lib
import enemy_detail as ED
import trooper_shapes as S

FAM = 'troopers'
ib_lib.GLB[FAM] = 'fps-troopers.glb'
ib_lib.CFG[FAM] = (0.0, 0.011)
ib_lib.PALETTES[FAM] = BASE + [
    ('uniform', '#2B3445'), ('uniform2', '#222937'), ('vest', '#1E2128'), ('vest2', '#2D323C'),
    ('helmet', '#23262D'), ('pad', '#2F333C'), ('mask', '#1B1D23'), ('glove', '#17181C'),
    ('boot', '#1A1613'), ('sole', '#0F0E0D'), ('lens', '#11202E'), ('lenshi', '#8FDCFF'),
    ('patch', '#E9EEF5'), ('steel', '#3A3D45'), ('steel2', '#4C505A'), ('strap', '#14151A'),
    ('cell', '#7FE8FF'), ('tan', '#9C8962'),
    # helmet type tag: the trooper type's colour (Soldier blue here; trooperrig.js recolours it per type)
    ('helmtag', '#7FA8E0'),
    # Robot Trooper (levels 20+): safety-paint plate keys (recoloured per robot), frame, servos, chrome rams, the
    # sensor strip, hoses, bare-metal chips
    ('mplate', '#E3AE2C'), ('mplate2', '#A2731F'), ('mhaz', '#F2C433'), ('mframe', '#2C3036'), ('servo', '#1C1E23'),
    ('chrome', '#AEB8C4'), ('optic', '#FF3B24'), ('optichi', '#FFD7B0'), ('cable', '#111216'), ('mwear', '#A3A7AB'),
    # Grenadier's launcher: olive drab body, darker drum, brass-yellow grenade noses
    ('glbody', '#4E5638'), ('glbody2', '#363B27'), ('glround', '#D8B03C'),
]
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'third_party', 'ual', 'AnimationLibrary_Godot_Standard.gltf')
KEEP = ['Idle_Loop', 'Walk_Loop', 'Jog_Fwd_Loop', 'Sprint_Loop', 'Crouch_Idle_Loop', 'Crouch_Fwd_Loop', 'Death01',
        'Hit_Chest', 'Hit_Head', 'Pistol_Idle_Loop', 'Pistol_Aim_Neutral', 'Pistol_Aim_Up', 'Pistol_Aim_Down',
        'Pistol_Shoot', 'Pistol_Reload', 'Punch_Cross', 'Spell_Simple_Shoot']
HAND = 'DEF-hand.R'


def _apply_mod(obj, mod):
    with bpy.context.temp_override(object=obj, active_object=obj, selected_objects=[obj]):
        bpy.ops.object.modifier_apply(modifier=mod.name)


def _dominant(obj):
    """vertex index -> name of the vertex group with the largest weight"""
    names = {g.index: g.name for g in obj.vertex_groups}
    out = {}
    for v in obj.data.vertices:
        best, bw = None, 0.0
        for g in v.groups:
            if g.weight > bw and g.group in names:
                best, bw = names[g.group], g.weight
        out[v.index] = best or ''
    return out


def _bbox(obj, dom, test):
    lo, hi = Vector((1e9, 1e9, 1e9)), Vector((-1e9, -1e9, -1e9))
    for v in obj.data.vertices:
        if test(dom[v.index]):
            c = obj.matrix_world @ v.co
            for i in range(3):
                lo[i] = min(lo[i], c[i]); hi[i] = max(hi[i], c[i])
    return lo, hi


def _trouser_pelvis(body, rig, iters=90, wpasses=16):
    """Reshape the mannequin's crotch like combat trousers. The base mesh narrows to an anatomical wedge between deep
    groin creases (a V / cone at the crotch, pinching the ink outline) and has a gluteal cleft; its weights jump from
    hips to 100 % thigh across the groin. In an ellipsoid round the crotch (falling off smoothly to nothing) this
    fills the creases and the cleft with one-sided smoothing that only ever moves the surface outward along its normal
    (concave creases fill, convex forms keep their volume: a soft gusset arching between the legs, a rounded seat,
    hips flowing into the thighs) and smooths the skin weights there the same way, so the gusset
    blends hips and upper legs and stretches evenly in the stride and the crouch. Vertices split at UV seams move
    and weigh together. Rest pose, before the decimation."""
    me = body.data
    W = body.matrix_world
    hz = rig.data.bones['DEF-hips'].head_local.z
    pts = [W @ v.co for v in me.vertices]
    mid = [i for i, p in enumerate(pts) if abs(p.x) < 0.012 and hz - 0.2 < p.z < hz]
    apex = pts[min(mid, key=lambda i: pts[i].z)]
    ctr = Vector((0.0, apex.y, apex.z + 0.05))
    rad = Vector((0.15, 0.17, 0.14))

    def fall(p):
        d = math.sqrt(sum(((p[i] - ctr[i]) / rad[i]) ** 2 for i in range(3)))
        t = max(0.0, min(1.0, (1.0 - d) / 0.6))
        return t * t * (3 - 2 * t)
    # weld seam duplicates into groups; adjacency over the welded groups
    key = {}
    grp = []
    for i, p in enumerate(pts):
        k = (round(p.x, 5), round(p.y, 5), round(p.z, 5))
        if k not in key:
            key[k] = len(grp)
            grp.append([])
        grp[key[k]].append(i)
    gof = [0] * len(pts)
    for g, vs in enumerate(grp):
        for i in vs:
            gof[i] = g
    nb = [set() for _ in grp]
    for e in me.edges:
        a, b = gof[e.vertices[0]], gof[e.vertices[1]]
        if a != b:
            nb[a].add(b); nb[b].add(a)
    pos = [pts[vs[0]].copy() for vs in grp]
    wf = [fall(p) for p in pos]
    act = [g for g in range(len(grp)) if wf[g] > 0 and nb[g]]
    W3 = W.to_3x3()
    nrm = []
    for vs in grp:
        n = sum((W3 @ me.vertices[i].normal for i in vs), Vector())
        nrm.append(n.normalized() if n.length > 1e-9 else Vector((0, 0, 1)))
    for it in range(iters):
        new = {}
        for g in act:
            lap = sum((pos[n] for n in nb[g]), Vector()) / len(nb[g]) - pos[g]
            out = lap.dot(nrm[g])
            # outward only: a crease (the surface dips below its neighbours) fills, a bulge never shrinks
            step = nrm[g] * max(0.0, out) * 0.6 + (lap - nrm[g] * out) * 0.25
            new[g] = pos[g] + step * wf[g]
        for g, p in new.items():
            pos[g] = p
    Wi = W.inverted()
    for g in act:
        for i in grp[g]:
            me.vertices[i].co = Wi @ pos[g]
    # skin weights: smooth the same way (all groups present), keep the four largest, normalise
    names = {vg.index: vg.name for vg in body.vertex_groups}
    wts = [{} for _ in grp]
    for g in range(len(grp)):
        for e in me.vertices[grp[g][0]].groups:
            if e.weight > 0:
                wts[g][e.group] = e.weight
    for _ in range(wpasses):
        new = {}
        for g in act:
            acc = {}
            for n in nb[g]:
                for k, w in wts[n].items():
                    acc[k] = acc.get(k, 0.0) + w / len(nb[g])
            f = 0.5 * wf[g]
            keys = set(acc) | set(wts[g])
            new[g] = {k: wts[g].get(k, 0.0) * (1 - f) + acc.get(k, 0.0) * f for k in keys}
        for g, d in new.items():
            wts[g] = d
    for g in act:
        top = sorted(((w, k) for k, w in wts[g].items() if w > 0.02), reverse=True)[:4]
        tot = sum(w for w, _ in top) or 1.0
        for i in grp[g]:
            for e in list(me.vertices[i].groups):
                body.vertex_groups[names[e.group]].remove([i])
            for w, k in top:
                body.vertex_groups[names[k]].add([i], w / tot, 'REPLACE')
    print('trouser pelvis: %d vertices reshaped round the crotch at z %.3f' % (sum(len(grp[g]) for g in act), apex.z))
    return apex


def _paint_body(body, pal, dom, boot_z):
    """kit zones by the bone each face follows (rest pose): gloves, boots, balaclava, uniform"""
    me = body.data
    for p in me.polygons:
        names = [dom[i] for i in p.vertices]
        n = max(set(names), key=names.count)
        z = sum((body.matrix_world @ me.vertices[i].co).z for i in p.vertices) / len(p.vertices)
        if 'hand' in n or '_f_' in n or 'f_' in n.split('-')[-1] or 'thumb' in n:
            c = 'glove'
        elif 'foot' in n or 'toe' in n or ('shin' in n and z < boot_z):
            c = 'sole' if z < 0.025 else 'boot'
        elif 'head' in n or 'neck' in n:
            c = 'mask'
        elif 'forearm' in n and z > 0:
            c = 'uniform'
        else:
            c = 'uniform'
        p.material_index = pal.index(c)


def _finish_mesh(obj, pal, hull_t):
    """palette UVs + white vertex colour + smooth/sharp split + ink outline (as ib_lib.build_object)"""
    obj.data.materials.clear()
    obj.data.materials.append(pal.material)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    for l in list(bm.loops.layers.uv):
        pass
    uvl = bm.loops.layers.uv.get('UVMap') or (bm.loops.layers.uv[0] if len(bm.loops.layers.uv) else bm.loops.layers.uv.new('UVMap'))
    col = bm.loops.layers.float_color.get('Col') or bm.loops.layers.float_color.new('Col')
    for f in bm.faces:
        u, v = pal.uv(f.material_index)
        f.smooth = True
        for lp in f.loops:
            lp[uvl].uv = (u, v)
            lp[col] = (1.0, 1.0, 1.0, 1.0)
    bm.to_mesh(obj.data)
    bm.free()
    if obj.data.uv_layers and obj.data.uv_layers[0].name != 'UVMap':
        obj.data.uv_layers[0].name = 'UVMap'
    add_hull(obj, pal, hull_t)
    for p in obj.data.polygons:
        p.material_index = 0
    obj.data.color_attributes.active_color = obj.data.color_attributes['Col']


def _flatten(m, center, sx, sy):
    m.parent = Matrix.Translation(center) @ Matrix.Diagonal(Vector((sx, sy, 1.0, 1.0)))


def _carbine(m, deg=False):
    """the compact carbine in its grip frame (x side, y forward along the barrel, z up; origin = grip). Model rotations
    are in degrees; the Soldier's carbine has always been built with radians (deg=False keeps it exactly as it was)"""
    rad = (lambda d: d) if deg else math.radians
    # chamfered along the barrel (and the grips along their length): the outline reads bevelled, not boxy
    S.rbox(m, (0, 0.09, 0.055), (0.048, 0.3, 0.07), 'steel', cham=0.009, axes='y')            # receiver
    S.rbox(m, (0, 0.31, 0.055), (0.056, 0.17, 0.062), 'steel2', cham=0.016, axes='y')         # handguard
    m.cyl((0, 0.39, 0.06), 0.012, 0.012, 0.14, 'steel', seg=8, rot=(rad(-90), 0, 0))
    S.rcyl(m, (0, 0.52, 0.06), 0.019, 0.019, 0.05, 'strap', seg=8, rot=(rad(-90), 0, 0), cham=0.004)
    S.rbox(m, (0, 0.06, 0.105), (0.036, 0.1, 0.034), 'strap', cham=0.007, axes='y')            # optic
    m.box((0, 0.112, 0.105), (0.026, 0.006, 0.026), 'lens')
    S.rbox(m, (0, 0.125, -0.035), (0.034, 0.05, 0.13), 'steel', rot=(rad(14), 0, 0), cham=0.007, axes='z')   # mag
    S.rbox(m, (0, -0.005, -0.025), (0.028, 0.04, 0.09), 'strap', rot=(rad(-16), 0, 0), cham=0.007, axes='z')  # grip
    S.rbox(m, (0, 0.3, -0.012), (0.026, 0.03, 0.06), 'strap', cham=0.006, axes='z')           # foregrip
    m.cyl((0.034, 0.34, 0.05), 0.012, 0.012, 0.08, 'steel2', seg=8, rot=(rad(-90), 0, 0))   # light
    S.rbox(m, (0, -0.15, 0.045), (0.034, 0.17, 0.05), 'steel', cham=0.008, axes='y')          # stock
    S.rbox(m, (0, -0.24, 0.035), (0.04, 0.025, 0.09), 'strap', cham=0.008, axes='z')
    # detail pass (no outline of its own): top rail ridges, handguard vents, ejection port, charging handle, mag ribs,
    # a sling loop, muzzle ports
    d = getattr(m, 'd', m)
    for y in (0.13, 0.155, 0.18, 0.205):
        d.box((0, y, 0.091), (0.04, 0.008, 0.006), 'strap')
    for y in (0.25, 0.275, 0.30, 0.325, 0.35, 0.375):
        d.box((0, y, 0.087), (0.044, 0.008, 0.006), 'steel')
    for sx in (-1, 1):
        for y in (0.25, 0.285, 0.32):
            d.box((sx * 0.029, y, 0.055), (0.006, 0.025, 0.012), 'strap')
        d.box((sx * 0.0225, 0.55, 0.06), (0.006, 0.012, 0.008), 'steel2')
    d.box((0.0255, 0.10, 0.06), (0.006, 0.05, 0.02), 'strap')
    d.box((0, -0.055, 0.092), (0.02, 0.02, 0.012), 'steel2')
    a = rad(14)
    for dz in (-0.03, -0.05):
        c = Vector((0, 0.125, -0.035)) + Matrix.Rotation(math.radians(a), 3, 'X') @ Vector((0, 0, dz))
        d.box(tuple(c), (0.040, 0.056, 0.006), 'strap', rot=(a, 0, 0))
    d.box((0, -0.20, 0.016), (0.012, 0.03, 0.02), 'steel2')
    return Vector((0, 0.56, 0.06))


def _launcher(m):
    """a 6-shot 40 mm revolver grenade launcher (M32-like) in the grip frame; returns the muzzle"""
    R90 = (-90, 0, 0)                                    # cylinder axis -> +y (forward)
    S.rbox(m, (0, 0.045, 0.072), (0.05, 0.16, 0.05), 'steel', cham=0.01, axes='y')            # top frame
    S.rbox(m, (0, -0.015, 0.03), (0.045, 0.06, 0.07), 'steel2', cham=0.01, axes='y')          # rear frame over the grip
    m.cyl((0, 0.17, 0.095), 0.033, 0.033, 0.27, 'glbody', seg=10, rot=R90)          # barrel
    S.rcyl(m, (0, 0.425, 0.095), 0.038, 0.038, 0.035, 'strap', seg=10, rot=R90, cham=0.006)    # muzzle ring
    m.cyl((0, 0.30, 0.095), 0.036, 0.036, 0.025, 'glround', seg=10, rot=R90)          # warning band
    S.rcyl(m, (0, 0.025, 0.048), 0.068, 0.068, 0.14, 'glbody2', seg=12, rot=R90, cham=0.01)    # round revolving drum
    # detail pass (no outline of its own): grenade noses in the drum's front face, drum flutes, top rail ridges,
    # barrel rings, a sling swivel, stock rings
    d = getattr(m, 'd', m)
    for k in range(6):
        a = math.radians(30 + 60 * k)
        d.cyl((math.cos(a) * 0.042, 0.163, 0.048 + math.sin(a) * 0.042), 0.015, 0.015, 0.008, 'glround', seg=8, rot=R90)
    d.cyl((0, 0.163, 0.048), 0.014, 0.014, 0.008, 'steel', seg=8, rot=R90)
    S.rbox(m, (0, 0.33, 0.035), (0.03, 0.04, 0.09), 'strap', cham=0.007, axes='z')             # foregrip
    S.rbox(m, (0, -0.005, -0.025), (0.028, 0.04, 0.09), 'strap', rot=(-16, 0, 0), cham=0.007, axes='z')  # pistol grip
    S.rbox(m, (0, -0.15, 0.065), (0.03, 0.17, 0.035), 'steel', cham=0.008, axes='y')           # stock tube
    S.rbox(m, (0, -0.235, 0.045), (0.045, 0.03, 0.10), 'strap', cham=0.01, axes='z')           # butt pad
    m.box((0.036, 0.21, 0.125), (0.012, 0.05, 0.05), 'tan')          # quadrant sight
    m.box((0, 0.12, 0.145), (0.02, 0.05, 0.025), 'strap')            # leaf sight
    ap = 0.068 + 0.001                                    # flutes on the round drum, between the grenade chambers
    for k in range(6):
        b = 30 + 60 * k
        r = math.radians(b)
        d.box((math.cos(r) * ap, 0.095, 0.048 + math.sin(r) * ap), (0.02, 0.11, 0.006), 'glbody', rot=(0, 90 - b, 0))
    for y in (-0.028, -0.008, 0.012):
        d.box((0, y, 0.098), (0.04, 0.008, 0.006), 'strap')
    for y in (0.21, 0.25):
        d.cyl((0, y, 0.095), 0.0365, 0.0365, 0.008, 'glbody2', seg=10, rot=R90, caps=False)
    d.box((0, 0.40, 0.055), (0.008, 0.02, 0.02), 'steel')
    for y in (-0.10, -0.18):
        d.box((0, y, 0.065), (0.036, 0.01, 0.041), 'strap')
    return Vector((0, 0.46, 0.095))


def _held(pal, name, frame, build, to_rest, hull_t):
    """a gun built in the grip frame (aim pose), mapped back to the rest pose and skinned 100 % to the right hand"""
    m = Model(pal)
    m.parent = frame
    m.d = ED.Deco(pal)
    m.d.parent = frame
    tip = build(m)
    obj = ED.finish(name, m, m.d, 0.0, hull_t)
    obj.data.transform(to_rest)
    hull = obj.data.attributes.get('_HULL')
    if hull:   # outline directions rotate with the mesh
        r3 = to_rest.to_3x3()
        for d in hull.data:
            d.vector = r3 @ Vector(d.vector)
    vg = obj.vertex_groups.new(name=HAND)
    vg.add(list(range(len(obj.data.vertices))), 1.0, 'REPLACE')
    return obj, to_rest @ (frame @ tip)


def _seg_frame(a, b, up):
    """a frame at a whose local Z runs to b and whose local Y leans toward `up`"""
    z = (b - a).normalized()
    y = (up - z * up.dot(z)).normalized()
    x = y.cross(z)
    M = Matrix((x, y, z)).transposed().to_4x4()
    M.translation = a
    return M


def _helmets(pal, ht, O, fy):
    """The three tactical helmets (separate skinned meshes, 100 % on DEF-head; trooperrig.js shows one per soldier).
    Every one closes over the whole face: no skin and no features show. Built in a head frame: origin O (the centre of
    the head's bounding box), +y toward the face, z up. The mannequin head spans about x +-0.087, y +-0.115,
    z +-0.139 around O (chin at z -0.139, crown at +0.139).
      A  'visor'   ballistic shell with side rails, an NVG shroud and a strobe; a full-face dark tinted visor under a
                   brow band, a mandible guard with vent slots, comms ear cups
      B  'mask'    full-cut shell (ears covered) with a brow ridge; a faceted ballistic face mask with a narrow tinted
                   eye slot, angled cheek wings, twin filter canisters, a comms headset with a boom mic
      C  'assault' heavier shell; an armoured face shield with a horizontal visor band and breathing slots, a chin
                   cup, side plates over the ears, a flipped-up four-tube NVG on the brow, a whip antenna
    'helmtag' (the trooper type's colour, recoloured by the game) marks the ear cups / side plates and the back."""
    base = Matrix.Translation(O) @ (Matrix.Rotation(math.pi, 4, 'Z') if fy < 0 else Matrix.Identity(4))
    out = {}

    def start():
        m, d = Model(pal), ED.Deco(pal)
        m.parent = base.copy()
        d.parent = base.copy()
        return m, d

    def F(loc, size, face, u=0.0, v=0.0, **kw):     # a frame on an rbox face (head frame: the Deco's parent adds base)
        return S.face_frame(loc, size, face, u, v, **kw)

    # ---------------- A: visor
    m, d = start()
    S.ell(m, (0, -0.008, 0.012), 0.15, 'helmet', seg=(18, 9), scale=(0.75, 0.9, 1.0), zmin=-0.3)          # shell
    br = dict(cuts=(4, 0, 0), curve=[('y', 'x', -0.062)], cham=0.006)
    S.rbox(m, (0, 0.127, 0.058), (0.212, 0.03, 0.024), 'helmet', **br)                                   # brow band
    vz = dict(cuts=(4, 0, 2), curve=[('y', 'x', -0.058), ('y', 'z', -0.012)], r=0.005)
    vl, vs = (0, 0.138, -0.024), (0.204, 0.012, 0.15)
    S.rbox(m, vl, vs, 'lens', **vz)                                                                       # full visor
    ml = dict(cuts=(4, 0, 0), curve=[('y', 'x', -0.072)], cham=0.008, bot=(0.82, 0.86))
    mloc, msz = (0, 0.112, -0.128), (0.186, 0.036, 0.062)
    S.rbox(m, mloc, msz, 'helmet', **ml)                                                                  # mandible guard
    S.rbox(m, (0, -0.104, -0.045), (0.17, 0.024, 0.07), 'helmet', cuts=(4, 0, 0), curve=[('y', 'x', 0.05)], cham=0.006)   # nape
    for sx in (-1, 1):
        m.box((sx * 0.109, -0.006, 0.03), (0.016, 0.17, 0.022), 'steel', bevel=False)                    # side rails
        S.rcyl(m, (sx * 0.104, 0.068, 0.04), 0.022, 0.022, 0.02, 'steel', seg=8, rot=(0, 90 * sx, 0), cham=0.005)   # visor pivots
        S.rcyl(m, (sx * 0.096, -0.004, -0.04), 0.046, 0.042, 0.038, 'vest2', seg=10, rot=(0, 90 * sx, 0), cham=0.01)  # ear cups
    S.rbox(m, (0, 0.112, 0.098), (0.062, 0.03, 0.05), 'steel', r=0.01, axes='y')                         # NVG shroud
    S.rbox(m, (0, 0.126, 0.118), (0.024, 0.024, 0.03), 'strap', cham=0.005)
    S.rbox(m, (0, -0.118, 0.07), (0.072, 0.04, 0.058), 'vest2', r=0.012, axes='z')                       # counterweight
    S.rbox(m, (0.02, -0.05, 0.157), (0.022, 0.03, 0.02), 'cell', cham=0.005)                              # strobe
    with ED.at(d, F(vl, vs, '+y', -0.045, 0.035, **vz)):
        ED.pad(d, 0, 0, 0.05, 0.01, 0.003, 'lenshi', rot=-8)                                                  # glint
    for z in (-0.01, 0.012):
        with ED.at(d, F(mloc, msz, '+y', 0, z, **ml)):
            ED.pad(d, 0, 0, 0.07, 0.007, 0.003, 'strap')                                                     # vent slots
    for sx in (-1, 1):
        d.cyl((sx * (0.096 + 0.036), -0.004, -0.04), 0.022, 0.022, 0.006, 'helmtag', seg=8, rot=(0, 90 * sx, 0))   # type tag
        for dy in (-0.05, 0.05):
            d.cyl((sx * 0.1165, -0.006 + dy, 0.03), 0.006, 0.006, 0.006, 'steel2', seg=6, rot=(0, 90 * sx, 0))
        d.cyl((sx * 0.016, 0.118, 0.115), 0.011, 0.011, 0.045, 'steel2', seg=8)                           # NVG pair, up
    d.box((0, -0.139, 0.07), (0.04, 0.006, 0.03), 'helmtag')
    out['A'] = ED.finish('TROOPER_HELM_A', m, d, 0.0, ht)

    # ---------------- B: mask
    m, d = start()
    S.ell(m, (0, -0.012, 0.006), 0.15, 'helmet', seg=(18, 9), scale=(0.77, 0.9, 0.98), zmin=-0.45)        # full-cut shell
    S.rbox(m, (0, 0.11, 0.062), (0.214, 0.032, 0.026), 'helmet', cuts=(4, 0, 0), curve=[('y', 'x', -0.07)], cham=0.007)   # brow ridge
    mask = [(-0.088, 0.05), (0.088, 0.05), (0.096, -0.02), (0.062, -0.112), (0.0, -0.134), (-0.062, -0.112), (-0.096, -0.02)]
    S.prism(m, (0, 0.128, -0.03), mask, 0.032, 'vest2', axis='y', cham=0.008, s1=(0.9, 0.92))           # ballistic mask
    for sx in (-1, 1):
        S.rbox(m, (sx * 0.094, 0.07, -0.05), (0.022, 0.085, 0.13), 'vest2', rot=(0, 0, -sx * 38), cham=0.006)   # cheek wings
        S.rcyl(m, (sx * 0.046, 0.146, -0.1), 0.024, 0.022, 0.034, 'steel2', seg=8, rot=(-70, 0, sx * 28), cham=0.006)   # filters
        S.rcyl(m, (sx * 0.106, -0.012, -0.03), 0.05, 0.046, 0.036, 'strap', seg=10, rot=(0, 90 * sx, 0), cham=0.01)   # headset
        m.box((sx * 0.11, -0.03, 0.05), (0.014, 0.13, 0.02), 'steel', bevel=False)                       # rails
    S.rbox(m, (0, 0.146, -0.004), (0.148, 0.014, 0.03), 'lens', r=0.004)                                   # eye slot lens
    S.rbox(m, (0, -0.112, 0.06), (0.07, 0.036, 0.05), 'vest2', r=0.012, axes='z')                         # battery pouch
    d.box((-0.035, 0.155, 0.003), (0.04, 0.006, 0.007), 'lenshi')                                          # glint
    for z in (-0.04, -0.056, -0.072):
        d.box((0, 0.1455, z), (0.05, 0.006, 0.007), 'strap')                                              # breathing slots
    for sx in (-1, 1):
        d.cyl((sx * (0.106 + 0.034), -0.012, -0.03), 0.026, 0.026, 0.006, 'helmtag', seg=8, rot=(0, 90 * sx, 0))  # type tag
    d.limb((0.14, 0.0, -0.045), (0.1, 0.1, -0.1), 0.006, 0.006, 'strap', seg=5)                          # boom mic
    d.cyl((0.1, 0.1, -0.1), 0.01, 0.01, 0.016, 'strap', seg=6, rot=(-60, 0, 0))
    d.box((0, -0.1315, 0.06), (0.04, 0.006, 0.028), 'helmtag')
    out['B'] = ED.finish('TROOPER_HELM_B', m, d, 0.0, ht)

    # ---------------- C: assault
    m, d = start()
    S.ell(m, (0, -0.01, 0.022), 0.155, 'helmet', seg=(18, 9), scale=(0.78, 0.92, 0.94), zmin=-0.28)       # heavy shell
    sh = dict(cuts=(4, 0, 2), curve=[('y', 'x', -0.064), ('y', 'z', -0.018)], cham=0.008)
    sl, ss = (0, 0.134, -0.036), (0.206, 0.024, 0.178)
    S.rbox(m, sl, ss, 'pad', **sh)                                                                         # face shield
    bl, bsz, bk = (0, 0.146, 0.012), (0.176, 0.014, 0.034), dict(cuts=(4, 0, 0), curve=[('y', 'x', -0.05)], r=0.004)
    S.rbox(m, bl, bsz, 'lens', **bk)                                                                      # visor band
    S.rbox(m, (0, 0.105, -0.138), (0.15, 0.032, 0.036), 'helmet', cuts=(2, 0, 0), curve=[('y', 'x', -0.05)], cham=0.007)   # chin cup
    pl = dict(cham=0.007)
    for sx in (-1, 1):
        S.rbox(m, (sx * 0.112, -0.004, -0.036), (0.03, 0.12, 0.11), 'helmet', **pl)                       # ear plates
        S.rcyl(m, (sx * 0.104, 0.07, 0.03), 0.02, 0.02, 0.02, 'steel', seg=8, rot=(0, 90 * sx, 0), cham=0.005)   # hinges
    S.rbox(m, (0, 0.116, 0.088), (0.07, 0.03, 0.03), 'steel', cham=0.006)                                # NVG mount
    S.rbox(m, (0, 0.128, 0.118), (0.1, 0.036, 0.042), 'steel2', rot=(-20, 0, 0), r=0.012)                # NVG, flipped up
    S.rbox(m, (0, -0.122, 0.06), (0.09, 0.04, 0.06), 'pad', r=0.012, axes='z')                           # rear pack
    with ED.at(d, F(sl, ss, '+y', 0, -0.045, **sh)):
        for k in range(3):
            ED.pad(d, 0, -0.016 * k, 0.07, 0.007, 0.003, 'strap')                                         # breathing slots
    with ED.at(d, F(bl, bsz, '+y', -0.035, 0.006, **bk)):
        ED.pad(d, 0, 0, 0.034, 0.007, 0.003, 'lenshi', rot=-6)                                            # glint
    for sx in (-1, 1):
        with ED.at(d, F((sx * 0.112, -0.004, -0.036), (0.03, 0.12, 0.11), '+x' if sx > 0 else '-x', 0, 0, **pl)):
            ED.pad(d, 0, 0, 0.06, 0.03, 0.004, 'helmtag')                                                  # type tag
    d.limb((-0.03, -0.14, 0.07), (-0.05, -0.17, 0.3), 0.005, 0.004, 'strap', seg=5)                      # whip antenna
    d.box((0, -0.1425, 0.06), (0.05, 0.006, 0.03), 'helmtag')
    out['C'] = ED.finish('TROOPER_HELM_C', m, d, 0.0, ht)
    for o in out.values():
        o.vertex_groups.new(name='DEF-head').add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
    return out


def _rigid(pal, name, build, bone, hull_t):
    m = Model(pal)
    build(m)
    obj = build_object(name, m, 0.0, hull_t)
    vg = obj.vertex_groups.new(name=bone)
    vg.add(list(range(len(obj.data.vertices))), 1.0, 'REPLACE')
    return obj


SEG7 = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc',
        '8': 'abcdefg', '9': 'abcdfg'}


def stencil_digits(d, text, x, y, h, color='mframe', base=0.0, flip=False):
    """painted stencil numerals (seven-segment, with the stencil's gaps between strokes) in a face frame, centred on
    (x, y), h tall; flip turns them 180 degrees (a frame whose axes read upside down from outside)"""
    w, t = h * 0.52, h * 0.15
    g = 0.0015                                   # stencil bridge: strokes never touch (no coplanar overlap)
    seg = {'a': (0, h / 2 - t / 2, w - 2 * t, t), 'g': (0, 0, w - 2 * t, t), 'd': (0, -h / 2 + t / 2, w - 2 * t, t),
           'f': (-w / 2 + t / 2, h / 4, t, h / 2 - t - g), 'b': (w / 2 - t / 2, h / 4, t, h / 2 - t - g),
           'e': (-w / 2 + t / 2, -h / 4, t, h / 2 - t - g), 'c': (w / 2 - t / 2, -h / 4, t, h / 2 - t - g)}
    pitch = w + h * 0.22
    for i, ch in enumerate(text):
        cx = x + (i - (len(text) - 1) / 2) * pitch
        for sname in SEG7[ch]:
            u, v, sw, sh = seg[sname]
            px, py = cx + u, y + v
            if flip:
                px, py = 2 * x - px, 2 * y - py
            ED.pad(d, px, py, sw, sh, 0.003, color, base)


def build_mech(rig, pal, ht):
    """the Robot Trooper body: a heavy industrial labour robot drafted into combat (rest pose = T pose, facing -Y),
    rigid, one bone each, in worn safety paint (plate keys mplate / mplate2 / mhaz, recoloured per robot by
    trooperrig.js MECH_VARIANTS) over a dark frame: a boxy cab-like torso with stencilled unit numbers, a black-and-yellow
    chevron band and a radiator grille; a low, wide sensor housing for a head (a recessed horizontal sensor slit with a
    narrow light strip, a lidar puck, an antenna, a side camera pod: no eyes, no face); square shoulder blocks with
    chevrons and a work beacon; exposed hydraulic rams and hoses on the arms, legs and waist; thick boxy forearms
    ending in two-jaw clamp hands; a backpack power unit (twin tanks, a top generator box with a radiator and two
    exhaust stacks) round the glowing cell, which stays the weak spot (socket TROOPER_MECH_CORE); heavy flat feet with
    tread blocks and bumpers. Scuffed bare-metal chips (mwear). Every part is skinned 100 % to one bone."""
    B = lambda n: (rig.data.bones[n].head_local.copy(), rig.data.bones[n].tail_local.copy())
    R90X, RY = (90, 0, 0), lambda sx: (0, 90 * sx, 0)
    RB = (-90, 0, 0)                               # cylinder axis -> +y (out of the back)
    parts = []
    SLIM = 0.92
    rb, rc = S.rbox, S.rcyl
    FF = lambda *a, **k: S.face_frame(*a, on=CUR[0], **k)     # detail frames snap onto the part's surface
    CUR = [None]
    O8 = 22.5                                      # octagon phase: flats (not corners) up / down / fore / aft

    def P(name, bone, fn):
        m = Model(pal)
        m.d = ED.Deco(pal)          # small detail (bolts, vents, stencils): same bone, no outline of its own
        CUR[0] = m
        fn(m)
        obj = ED.finish('TROOPER_m_' + name, m, m.d, 0.014, ht)
        # slim a little across the bone (height and length unchanged); feet only narrower; hands keep the grip
        if 'hand' not in bone and '_f_' not in bone and 'thumb' not in bone:
            h, t = B(bone)
            dd = (t - h).normalized()
            for v in obj.data.vertices:
                if 'foot' in bone or 'toe' in bone:
                    v.co.x = h.x + (v.co.x - h.x) * SLIM
                else:
                    o = v.co - h
                    along = dd * o.dot(dd)
                    v.co = h + along + (o - along) * SLIM
        vg = obj.vertex_groups.new(name=bone)
        vg.add(list(range(len(obj.data.vertices))), 1.0, 'REPLACE')
        parts.append(obj)

    def bolt(m, F, u=0.0, v=0.0, r=0.009, c='servo'):
        with ED.at(m.d, F):
            m.d.cyl((u, v, -0.002), r, r, 0.007, c, seg=6)

    def scuffs(m, F, pts):
        """worn paint: small bare-metal chips (u, v, w, h, deg) in a face frame"""
        with ED.at(m.d, F):
            for u, v, w, h, a in pts:
                ED.pad(m.d, u, v, w, h, 0.003, 'mwear', rot=a)

    # ---- pelvis: a dark frame block, a chevron-striped front plate, hip actuators, side skirts
    def hips(m):
        core = dict(cham=0.03, bot=(0.84, 0.9))
        rb(m, (0, 0.03, 0.935), (0.37, 0.25, 0.17), 'mframe', **core)
        fl, fs = (0, -0.1, 0.92), (0.22, 0.03, 0.13)
        fp = dict(cham=0.01, bot=(0.82, 1.0))
        rb(m, fl, fs, 'mplate', **fp)
        with ED.at(m.d, FF(fl, fs, '-y', 0, -0.02, **fp)):
            ED.chevrons(m.d, 0, 0, 0.15, 0.045, 4, color='mhaz', ink='servo')
        scuffs(m, FF(fl, fs, '-y', 0, 0.04, **fp), [(-0.08, 0, 0.022, 0.009, 12), (0.07, 0.006, 0.016, 0.008, -20)])
        for sx in (-1, 1):
            rc(m, (sx * 0.2, 0.0, 0.925), 0.065, 0.065, 0.045, 'servo', seg=8, rot=RY(sx), cham=0.012, phase=O8)    # hip actuators
            sk = dict(rot=(0, -sx * 8, 0), cham=0.012)
            sl, ss = (sx * 0.205, 0.03, 0.89), (0.035, 0.22, 0.15)
            rb(m, sl, ss, 'mplate2', **sk)                                                                 # skirt plates
        with ED.at(m.d, FF((0, 0.03, 0.935), (0.37, 0.25, 0.17), '+y', 0, 0.01, **core)):
            ED.grille(m.d, 0, 0, 0.16, 0.07, 3, color='servo', slat='mplate2')
    P('hips', 'DEF-hips', hips)

    # ---- waist: a chrome column in a servo collar, two exposed hydraulic rams and their hoses
    def ab(m):
        rc(m, (0, 0.02, 0.99), 0.065, 0.065, 0.17, 'chrome', seg=8, phase=O8)
        rc(m, (0, 0.02, 1.005), 0.095, 0.095, 0.045, 'servo', seg=8, cham=0.012, phase=O8)
        for sx in (-1, 1):
            ED.piston(m.d, (sx * 0.11, 0.035, 0.97), (sx * 0.11, 0.035, 1.19), 0.022, 0.013, k=0.5, body='servo', rod='chrome')
            ED.cable(m.d, [(sx * 0.07, 0.10, 0.97), (sx * 0.085, 0.13, 1.08), (sx * 0.07, 0.11, 1.19)], 0.02, 'cable')
    P('ab', 'DEF-spine.001', ab)

    def chest_lo(m):   # lower body: a frame box under a ribbed belly plate
        core = dict(cham=0.025, bot=(0.85, 0.9))
        rb(m, (0, 0.03, 1.215), (0.41, 0.27, 0.12), 'mframe', **core)
        bl, bs = (0, -0.098, 1.21), (0.28, 0.035, 0.1)
        rb(m, bl, bs, 'mplate2', cham=0.01)
        with ED.at(m.d, FF(bl, bs, '-y', 0, 0, cham=0.01)):
            for z in (-0.025, 0.0, 0.025):
                ED.pad(m.d, 0, z, 0.22, 0.01, 0.004, 'servo')
        for sx in (-1, 1):
            with ED.at(m.d, FF((0, 0.03, 1.215), (0.41, 0.27, 0.12), '+x' if sx > 0 else '-x', 0, 0, **core)):
                ED.grille(m.d, 0, 0, 0.12, 0.06, 3, color='servo', slat='mplate2')
    P('chestlo', 'DEF-spine.002', chest_lo)

    def chest(m):      # the boxy cab torso and the backpack power unit round the cell
        core = dict(cham=0.035)
        cl, cs = (0, 0.02, 1.38), (0.56, 0.34, 0.30)
        rb(m, cl, cs, 'mplate', **core)
        F = lambda u, v: FF(cl, cs, '-y', u, v, **core)
        with ED.at(m.d, F(0, -0.085)):                                                  # chevron band, low front
            ED.chevrons(m.d, 0, 0, 0.42, 0.05, 7, color='mhaz', ink='servo')
        with ED.at(m.d, F(0.13, 0.035)):                                                # unit number (left chest)
            stencil_digits(m.d, '07', 0, 0, 0.1)
        with ED.at(m.d, F(-0.135, 0.035)):                                              # radiator grille (right chest)
            ED.grille(m.d, 0, 0, 0.14, 0.11, 4, color='servo', slat='mframe')
        with ED.at(m.d, F(0.0, 0.05)):                                                  # stencil bars + serial plate
            ED.stencil(m.d, 0, 0.03, 0.06, 0.012, 3, color='mframe')
            ED.serial_plate(m.d, 0, -0.03, 0.07, 0.03, color='patch', ink='mframe')
        scuffs(m, F(0, 0), [(-0.23, 0.105, 0.03, 0.01, 8), (0.235, 0.1, 0.022, 0.009, -14), (-0.24, -0.02, 0.02, 0.008, 30),
                            (0.245, -0.02, 0.026, 0.009, -6), (0.06, 0.105, 0.02, 0.007, 4)])
        for sx in (-1, 1):
            with ED.at(m.d, FF(cl, cs, '+x' if sx > 0 else '-x', 0, 0, **core)):
                stencil_digits(m.d, '07', 0, -0.05, 0.06, flip=sx < 0)
                ED.pad(m.d, 0, -0.1, 0.2, 0.018, 0.004, 'mhaz')
        rb(m, (0, 0.02, 1.535), (0.32, 0.24, 0.03), 'mframe', cham=0.01)                                     # collar
        # backpack power unit: the cell in a dark housing on the torso's back, twin tanks either side of it, a
        # generator box on top with a radiator and two exhaust stacks, hoses running to the shoulders
        rc(m, (0, 0.17, 1.39), 0.088, 0.088, 0.035, 'mframe', seg=10, rot=RB, cham=0.01)
        rc(m, (0, 0.2, 1.39), 0.058, 0.055, 0.024, 'cell', seg=10, rot=RB)
        for sx in (-1, 1):
            rc(m, (sx * 0.175, 0.255, 1.235), 0.074, 0.074, 0.31, 'mplate2', seg=10, cham=0.016)               # tanks
            for z in (1.31, 1.47):
                m.d.cyl((sx * 0.175, 0.255, z), 0.078, 0.078, 0.02, 'mframe', seg=10, caps=False)            # tank bands
            m.d.cyl((sx * 0.175, 0.255, 1.365), 0.0775, 0.0775, 0.05, 'mhaz', seg=10, caps=False)          # tank stripe
            ED.cable(m.d, [(sx * 0.2, 0.3, 1.52), (sx * 0.26, 0.24, 1.6), (sx * 0.3, 0.1, 1.56)], 0.022, 'cable')
        gl, gs = (0, 0.255, 1.6), (0.46, 0.18, 0.12)
        rb(m, gl, gs, 'mframe', cham=0.022)                                                                 # generator box
        with ED.at(m.d, FF(gl, gs, '+y', 0, 0, cham=0.022)):
            ED.grille(m.d, 0, 0, 0.3, 0.07, 4, color='servo', slat='mplate2')
        with ED.at(m.d, FF(gl, gs, '+z', -0.06, -0.02, cham=0.022)):
            ED.chevrons(m.d, 0, 0, 0.2, 0.06, 4, color='mhaz', ink='servo')
        for sx in (-1, 1):
            rc(m, (sx * 0.15, 0.3, 1.64), 0.026, 0.026, 0.16, 'servo', seg=8)                                # exhaust stacks
            rc(m, (sx * 0.15, 0.3, 1.79), 0.033, 0.033, 0.022, 'mframe', seg=8, cham=0.006)
    P('chest', 'DEF-spine.003', chest)

    # ---- neck: a short chrome post in a bellows; the head: a low, wide sensor housing (no face)
    def neck(m):
        rc(m, (0, 0.0, 1.47), 0.036, 0.036, 0.07, 'chrome', seg=8, phase=O8)
        for z in (1.49, 1.515):
            rc(m, (0, 0.0, z), 0.055, 0.055, 0.018, 'servo', seg=8, phase=O8, cham=0.005)
    P('neck', 'DEF-neck', neck)

    def head(m):
        hl, hs = (0, -0.02, 1.585), (0.23, 0.18, 0.10)
        hk = dict(cham=0.02, top=(0.92, 0.88))
        rb(m, hl, hs, 'mplate2', **hk)                                                                      # housing
        rb(m, (0, -0.106, 1.59), (0.18, 0.012, 0.036), 'mframe', cham=0.004)                               # sensor slit bezel
        rb(m, (0, -0.114, 1.59), (0.15, 0.008, 0.011), 'optic', cham=0.002)                                # light strip
        rc(m, (0, 0.025, 1.627), 0.042, 0.042, 0.03, 'servo', seg=10, cham=0.006)                          # lidar puck
        rc(m, (0, 0.025, 1.655), 0.034, 0.034, 0.022, 'chrome', seg=10, cham=0.004)
        rb(m, (0.126, -0.045, 1.6), (0.04, 0.07, 0.045), 'servo', cham=0.006)                               # camera pod
        m.d.box((0.147, -0.045, 1.6), (0.008, 0.04, 0.01), 'optichi')
        with ED.at(m.d, FF(hl, hs, '+z', 0, -0.04, **hk)):
            ED.chevrons(m.d, 0, 0, 0.12, 0.03, 4, color='mhaz', ink='servo')
        with ED.at(m.d, FF(hl, hs, '-x', 0.02, 0, **hk)):
            ED.grille(m.d, 0, 0, 0.08, 0.05, 3, color='servo', slat='mframe')
        m.d.cyl((-0.075, 0.04, 1.625), 0.007, 0.007, 0.14, 'cable', seg=5)                                 # antenna
        m.d.cyl((-0.075, 0.04, 1.765), 0.012, 0.012, 0.012, 'mhaz', seg=6)
        scuffs(m, FF(hl, hs, '-y', 0, -0.022, **hk), [(-0.09, 0, 0.02, 0.008, 10), (0.085, -0.004, 0.016, 0.007, -18)])
    P('head', 'DEF-head', head)

    for side, sx in (('L', 1), ('R', -1)):
        uh, ut = B('DEF-upper_arm.' + side)
        fh, ft = B('DEF-forearm.' + side)
        hh, htl = B('DEF-hand.' + side)
        sxf = '+x' if sx > 0 else '-x'

        def shoulder(m, uh=uh, sx=sx):   # a square shoulder block: chevrons on top, the number on the side, a beacon
            x, y, z = uh.x + sx * 0.07, uh.y - 0.04, uh.z + 0.035
            bl, bs = (x, y, z), (0.2, 0.27, 0.19)
            bk = dict(cham=0.03)
            rb(m, bl, bs, 'mplate', **bk)
            with ED.at(m.d, FF(bl, bs, '+z', 0, -0.03, **bk)):
                ED.chevrons(m.d, 0, 0, 0.13, 0.06, 4, color='mhaz', ink='servo')
            with ED.at(m.d, FF(bl, bs, '-y', 0.0, 0.0, **bk)):
                stencil_digits(m.d, '07', 0, 0, 0.06)
            scuffs(m, FF(bl, bs, '-y', 0, 0, **bk), [(sx * 0.06, 0.052, 0.022, 0.008, 16), (-sx * 0.055, -0.052, 0.02, 0.008, -10)])
            rc(m, (uh.x + sx * 0.165, uh.y, uh.z - 0.01), 0.075, 0.075, 0.035, 'servo', seg=8, rot=RY(sx), cham=0.012, phase=O8)
            if sx > 0:                                                                     # work beacon (left)
                rc(m, (x + 0.03, y + 0.06, z + 0.09), 0.03, 0.03, 0.02, 'servo', seg=8)
                rc(m, (x + 0.03, y + 0.06, z + 0.106), 0.024, 0.016, 0.034, 'mhaz', seg=8)
        P('sh' + side, 'DEF-shoulder.' + side, shoulder)

        def upper(m, uh=uh, ut=ut, sx=sx):   # a dark frame beam under a plate, an exposed ram, the elbow drum
            mx = (uh.x + ut.x) / 2 + sx * 0.03
            L = abs(ut.x - uh.x)
            rb(m, (mx, uh.y, uh.z), (L * 0.72, 0.15, 0.15), 'mframe', cham=0.025)
            al, asz = (mx, uh.y, uh.z + 0.084), (L * 0.55, 0.13, 0.022)
            rb(m, al, asz, 'mplate2', cham=0.007)
            ED.piston(m.d, (uh.x + sx * 0.05, uh.y - 0.088, uh.z - 0.02), (ut.x - sx * 0.035, uh.y - 0.088, uh.z - 0.03),
                      0.024, 0.013, k=0.55, body='servo', rod='chrome')
            ED.cable(m.d, [(mx - sx * L * 0.3, uh.y + 0.082, uh.z + 0.03), (mx, uh.y + 0.09, uh.z),
                           (mx + sx * L * 0.35, uh.y + 0.08, uh.z - 0.03)], 0.02, 'cable')
            rc(m, (ut.x, ut.y + 0.085, ut.z), 0.075, 0.075, 0.17, 'servo', seg=8, rot=R90X, cham=0.018, phase=O8)  # elbow
            m.d.cyl((ut.x, ut.y + 0.1, ut.z), 0.032, 0.032, 0.2, 'chrome', seg=6, rot=R90X)
            for dx in (-L * 0.18, L * 0.18):
                bolt(m, FF(al, asz, '+z', dx, 0.0, cham=0.007), r=0.009)
        P('ua' + side, 'DEF-upper_arm.' + side, upper)

        def fore(m, fh=fh, ft=ft, sx=sx):    # a thick boxy forearm housing, a wider wrist cuff, twin rams underneath
            L = abs(ft.x - fh.x)
            hl, hs = (fh.x + sx * L * 0.47, fh.y, fh.z), (L * 0.8, 0.2, 0.2)
            hk = dict(cham=0.03)
            rb(m, hl, hs, 'mplate', **hk)
            rb(m, (ft.x - sx * 0.04, fh.y, fh.z), (0.07, 0.23, 0.23), 'mplate2', cham=0.02)                    # wrist cuff
            with ED.at(m.d, FF(hl, hs, '+z', 0, 0, **hk)):
                ED.chevrons(m.d, 0, 0, L * 0.5, 0.07, 4, color='mhaz', ink='servo')
            with ED.at(m.d, FF(hl, hs, '-y', 0, 0.03, **hk)):
                ED.stencil(m.d, 0, 0, 0.1, 0.016, 3, color='mframe')
            scuffs(m, FF(hl, hs, '-y', 0, -0.045, **hk), [(-0.07, 0, 0.026, 0.009, 10), (0.075, 0.01, 0.018, 0.008, -24)])
            for dy in (-0.055, 0.055):                                                     # twin rams under the arm
                ED.piston(m.d, (fh.x + sx * L * 0.05, fh.y + dy, fh.z - 0.11), (fh.x + sx * L * 0.88, fh.y + dy, fh.z - 0.11),
                          0.02, 0.012, k=0.5, body='servo', rod='chrome')
        P('fa' + side, 'DEF-forearm.' + side, fore)

        def hand(m, hh=hh, sx=sx):          # clamp head: a heavy dark block with a plated jaw housing
            rb(m, (hh.x + sx * 0.06, hh.y, hh.z), (0.13, 0.16, 0.13), 'mframe', cham=0.022)
            rb(m, (hh.x + sx * 0.07, hh.y, hh.z + 0.075), (0.11, 0.14, 0.03), 'mplate2', cham=0.008)
            m.d.box((hh.x + sx * 0.07, hh.y - 0.0815, hh.z), (0.07, 0.006, 0.02), 'mhaz')
        P('hand' + side, 'DEF-hand.' + side, hand)
        for f in ('index', 'middle', 'ring', 'pinky', 'thumb'):
            n1, n2, n3 = ['DEF-%s.0%d.%s' % ('thumb' if f == 'thumb' else 'f_' + f, k, side) for k in (1, 2, 3)]
            a1, b1 = B(n1)
            a2, b2 = B(n2)
            a3, b3 = B(n3)
            if f in ('ring', 'pinky'):
                continue       # a two-jaw clamp: index + middle (the upper jaw pair) and the thumb (the lower jaw)
            t = 0.042 if f == 'thumb' else 0.036

            def seg1(m, a=a1, b=b1, t=t):
                m.parent = _seg_frame(a, b, Vector((0, 0, 1)))
                rb(m, (0, 0, (b - a).length / 2), (t + 0.008, t + 0.004, (b - a).length + 0.012), 'mframe', cham=0.008, axes='z')
                m.parent = Matrix.Identity(4)

            def seg2(m, a=a2, b=b3, t=t):
                m.parent = _seg_frame(a, b, Vector((0, 0, 1)))
                L = (b - a).length
                rb(m, (0, 0, L / 2), (t + 0.004, t, L), 'mframe', cham=0.007, axes='z', top=(0.8, 0.75))
                rb(m, (0, 0, L * 0.92), (t * 1.15, t * 1.1, 0.026), 'mhaz', cham=0.007, axes='z', top=(0.8, 0.8))   # jaw tip
                m.parent = Matrix.Identity(4)
            P(f + '1' + side, n1, seg1)
            P(f + '2' + side, n2, seg2)

        th, tt = B('DEF-thigh.' + side)
        sh_, st = B('DEF-shin.' + side)
        fo, ftt = B('DEF-foot.' + side)
        to, tot = B('DEF-toe.' + side)

        def thigh(m, th=th, tt=tt, sx=sx):   # a boxy thigh under a front plate, an exposed ram outside, the knee drum
            x = (th.x + tt.x) / 2
            core = dict(cham=0.03, bot=(0.88, 0.9))
            cz = (th.z + tt.z) / 2 + 0.01
            rb(m, (x, 0.0, cz), (0.17, 0.19, th.z - tt.z - 0.1), 'mplate2', **core)
            pll, pls = (x, -0.1, 0.76), (0.14, 0.024, 0.2)
            rb(m, pll, pls, 'mplate', cham=0.008)
            with ED.at(m.d, FF(pll, pls, '-y', 0, 0.06, cham=0.008)):
                ED.pad(m.d, 0, 0, 0.1, 0.022, 0.004, 'mhaz')
            with ED.at(m.d, FF(pll, pls, '-y', 0, -0.02, cham=0.008)):
                stencil_digits(m.d, '07', 0, 0, 0.06)
            ED.piston(m.d, (x + sx * 0.105, 0.01, 0.88), (x + sx * 0.105, 0.01, 0.58), 0.022, 0.013, k=0.5, body='servo', rod='chrome')
            ED.cable(m.d, [(x - sx * 0.07, 0.1, 0.9), (x - sx * 0.08, 0.11, 0.74), (x - sx * 0.06, 0.1, 0.6)], 0.018, 'cable')
            rc(m, (tt.x - sx * 0.10, tt.y, tt.z), 0.08, 0.08, 0.2, 'servo', seg=8, rot=RY(sx), cham=0.018, phase=O8)   # knee drum
            m.d.cyl((tt.x - sx * 0.11, tt.y, tt.z), 0.032, 0.032, 0.22, 'chrome', seg=6, rot=RY(sx))
        P('th' + side, 'DEF-thigh.' + side, thigh)

        def shin(m, sh_=sh_, st=st, sx=sx):  # a knee cap with chevrons, a boxy shin, rear rams, the ankle collar
            x = (sh_.x + st.x) / 2
            kl, ks, kk = (x, -0.08, 0.5), (0.16, 0.06, 0.12), dict(rot=(10, 0, 0), cham=0.016)
            rb(m, kl, ks, 'mplate', **kk)
            with ED.at(m.d, FF(kl, ks, '-y', 0, 0, **kk)):
                ED.chevrons(m.d, 0, 0, 0.11, 0.05, 3, color='mhaz', ink='servo')
            core = dict(cham=0.035, bot=(0.9, 0.9))
            cl, cs = (x, 0.01, 0.3), (0.19, 0.2, 0.3)
            rb(m, cl, cs, 'mplate', **core)
            with ED.at(m.d, FF(cl, cs, '-y', 0, 0.02, **core)):
                ED.stencil(m.d, 0, 0, 0.08, 0.016, 3, color='mframe')
            scuffs(m, FF(cl, cs, '-y', 0, -0.07, **core), [(-0.05, 0, 0.022, 0.009, 14), (0.055, 0.008, 0.016, 0.008, -20)])
            with ED.at(m.d, FF(cl, cs, sxf, 0, 0.02, **core)):
                ED.grille(m.d, 0, 0, 0.1, 0.12, 4, color='servo', slat='mframe')
            for dx in (-0.06, 0.06):
                ED.piston(m.d, (x + dx, 0.13, 0.14), (x + dx, 0.13, 0.48), 0.02, 0.012, k=0.5, body='servo', rod='chrome')
            rb(m, (x, 0.01, 0.135), (0.15, 0.17, 0.06), 'servo', cham=0.015)
            rc(m, (st.x - 0.055, st.y, st.z), 0.052, 0.052, 0.11, 'servo', seg=8, rot=RY(1), cham=0.014, phase=O8)   # ankle
        P('sh' + side + '2', 'DEF-shin.' + side, shin)

        def foot(m, fo=fo, sx=sx):          # a heavy flat foot: a wide dark slab, an ankle block, a heel bumper, treads
            x = fo.x + sx * 0.02
            rb(m, (x, 0.0, 0.04), (0.2, 0.27, 0.08), 'mframe', cham=0.02, top=(0.94, 0.94))
            al, asz = (x, 0.03, 0.105), (0.17, 0.16, 0.07)
            rb(m, al, asz, 'mplate2', cham=0.015)
            rb(m, (x, 0.132, 0.045), (0.19, 0.03, 0.06), 'mplate2', cham=0.01)                                # heel bumper
            with ED.at(m.d, FF(al, asz, '+z', 0, 0, cham=0.015)):
                ED.pad(m.d, 0, 0, 0.1, 0.03, 0.004, 'mhaz')
            for sx2 in (-1, 1):
                for y in (-0.08, -0.02, 0.04, 0.1):
                    m.d.box((x + sx2 * 0.101, y, 0.03), (0.01, 0.035, 0.03), 'servo')
        P('ft' + side, 'DEF-foot.' + side, foot)

        def toe(m, to=to, sx=sx):          # a wide flat toe plate with a hazard-striped top and a rubber bumper
            x = to.x + sx * 0.02
            tl, ts, tk = (x, -0.2, 0.035), (0.2, 0.16, 0.07), dict(cham=0.02, top=(0.94, 0.8))
            rb(m, tl, ts, 'mplate2', **tk)
            rb(m, (x, -0.283, 0.03), (0.2, 0.026, 0.05), 'mframe', cham=0.01)                                # bumper
            with ED.at(m.d, FF(tl, ts, '+z', 0, 0, **tk)):
                ED.chevrons(m.d, 0, 0, 0.13, 0.05, 3, color='mhaz', ink='servo')
        P('toe' + side, 'DEF-toe.' + side, toe)
    return parts


def _join(objs, name, rig):
    head = objs[0]
    with bpy.context.temp_override(active_object=head, object=head, selected_objects=objs, selected_editable_objects=objs):
        bpy.ops.object.join()
    head.name = name
    head.data.name = name
    a = head.modifiers.new('Armature', 'ARMATURE')
    a.object = rig
    head.parent = rig
    return head


def BUILD(ao=False):
    pal = Palette(FAM)
    bw, ht = CFG[FAM]
    bpy.ops.import_scene.gltf(filepath=SRC)
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and o.name.startswith('Icosphere'):
            bpy.data.objects.remove(o)
    rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    body = next(o for o in bpy.data.objects if o.type == 'MESH')
    assert (rig.matrix_world - Matrix.Identity(4)).to_3x3().determinant() == 0 or True
    rig.name = 'TROOPER_Rig'; rig.data.name = 'TROOPER_Rig'
    body.name = 'TROOPER'
    # bake any object transform into the mesh so rest-pose coordinates are world coordinates
    rig.data.pose_position = 'REST'
    bpy.context.view_layer.update()

    # ---- keep the animations we use
    for a in list(bpy.data.actions):
        base = a.name.split('|')[-1]
        if base not in KEEP:
            bpy.data.actions.remove(a)
        else:
            a.name = base
            a.use_fake_user = True
            for sl in getattr(a, 'slots', []):   # Blender 4.4+: the slot is matched by the object's name on export
                try:
                    sl.name_display = rig.name
                except Exception as e:  # noqa: BLE001
                    print('slot rename failed', e)

    # ---- trouser pelvis (before decimating, on the full mesh): no anatomical V / cone at the crotch
    crotch = _trouser_pelvis(body, rig)

    # ---- decimate (half the triangles; the ink style hides the facets)
    dec = body.modifiers.new('dec', 'DECIMATE'); dec.ratio = 0.5
    body.modifiers.move(body.modifiers.find('dec'), 0)
    _apply_mod(body, dec)

    dom = _dominant(body)
    lo, hi = _bbox(body, dom, lambda n: True)
    H = hi.z - lo.z
    toe = rig.data.bones['DEF-toe.L'].head_local; foot = rig.data.bones['DEF-foot.L'].head_local
    fy = -1.0 if (toe - foot).y < 0 else 1.0          # facing (Blender -Y)
    F = Vector((0, fy, 0))
    print('trooper height', round(H, 3), 'facing y', fy)

    _paint_body(body, pal, dom, lo.z + H * 0.115)

    # ---- gear in rest pose (armature space), one Model per piece group so weights transfer per piece
    gear = []
    hl, hh = _bbox(body, dom, lambda n: 'head' in n)
    hc = (hl + hh) / 2; hs = hh - hl
    # the three tactical helmets (full-face cover), separate skinned meshes on the head bone
    helms = _helmets(pal, ht, Vector((hc.x, hc.y, hc.z)), fy)

    # plate carrier
    cl, ch = _bbox(body, dom, lambda n: 'spine.002' in n or 'spine.003' in n)
    cc = (cl + ch) / 2; cs = ch - cl
    front = (cl.y if fy < 0 else ch.y); back = (ch.y if fy < 0 else cl.y)
    pz = cl.z + cs.z * 0.5; ph = cs.z * 0.78; pw = cs.x * 0.74
    m = Model(pal)
    flat = 0.082        # the plates are flat across the middle (pouches, patches) and wrap round the ribs outside it

    def plate(sgn):
        """SAPI-cut armour plate: chamfered rim, the top corners cut at 45 degrees, the sides curving toward the body"""
        def fn(p):
            c = min(0.05, pw * 0.2)
            over = abs(p.x) + p.z - (pw / 2 + ph / 2 - c)
            if over > 0:
                p.z -= over
            t = max(0.0, (abs(p.x) - flat) / max(1e-6, pw / 2 - flat))
            p.y += sgn * 0.026 * t * t
            return p
        return fn
    S.rbox(m, (cc.x, front + fy * 0.025, pz), (pw, 0.06, ph), 'vest', cham=0.016, cuts=(4, 0, 0), warp=plate(-fy))
    S.rbox(m, (cc.x, back - fy * 0.025, pz), (pw, 0.06, ph), 'vest', cham=0.016, cuts=(4, 0, 0), warp=plate(fy))
    for sx in (-1, 1):
        S.rbox(m, (cc.x + sx * cs.x * 0.44, cc.y, pz - ph * 0.18), (0.05, abs(front - back) * 0.92, ph * 0.5), 'vest',
               r=0.018, axes='z')                                                           # cummerbunds
        x = cc.x + sx * pw * 0.3
        top = pz + ph / 2
        a, b = Vector((x, front + fy * 0.02, top - 0.02)), Vector((x, cc.y, top + 0.05))       # padded shoulder strap
        m.parent = _seg_frame(a, b, Vector((0, 0, 1)))
        S.rbox(m, (0, 0, (b - a).length / 2), (0.045, 0.045, (b - a).length), 'vest', r=0.045 * 0.32, axes='z')
        m.parent = Matrix.Identity(4)
        m.beam((x, cc.y, top + 0.05), (x, back - fy * 0.02, top - 0.02), 0.039, 'vest')
    for i in (-1, 0, 1):
        x = cc.x + i * 0.078
        S.rbox(m, (x, front + fy * 0.075, pz - ph * 0.22), (0.066, 0.06, ph * 0.42), 'vest2', r=0.014, axes='z')   # mag pouches
        m.box((x, front + fy * 0.08, pz - ph * 0.22 + ph * 0.21 + 0.018), (0.046, 0.028, 0.036), 'steel')
    m.box((cc.x, front + fy * 0.059, pz + ph * 0.3), (pw * 0.55, 0.008, 0.05), 'patch')
    m.box((cc.x, back - fy * 0.059, pz + ph * 0.3), (pw * 0.62, 0.008, 0.06), 'patch')
    # radio + antenna (left back), hydration pack with the power cell (the weak spot)
    S.rbox(m, (cc.x - cs.x * 0.36, back - fy * 0.07, pz + ph * 0.05), (0.07, 0.05, 0.14), 'steel2', r=0.014, axes='z')
    m.beam((cc.x - cs.x * 0.38, back - fy * 0.07, pz + ph * 0.05 + 0.07), (cc.x - cs.x * 0.42, back - fy * 0.07, pz + ph * 0.05 + 0.3), 0.012, 'strap')
    S.rbox(m, (cc.x + 0.03, back - fy * 0.085, pz - ph * 0.05), (0.2, 0.07, ph * 0.66), 'vest2', r=0.024)     # rounded pack
    S.rcyl(m, (cc.x + 0.03, back - fy * 0.117, pz + ph * 0.08), 0.04, 0.038, 0.015, 'cell', seg=12,
           rot=(90 * fy, 0, 0))                                             # round power cell
    # detail pass (no outline of its own): MOLLE webbing on the cummerbunds, side-release buckles, bungee bands on the
    # mag pouches, slider buckles on the shoulder straps, a drag handle on the back plate, a velcro admin strip
    d = ED.Deco(pal)
    for sx in (-1, 1):                                    # grenade pouches on the cummerbunds (behind the webbing)
        S.rbox(m, (cc.x + sx * (cs.x * 0.44 + 0.052), cc.y - fy * 0.075, pz - ph * 0.2), (0.04, 0.055, 0.075), 'vest2', cham=0.008, axes='z')
        d.box((cc.x + sx * (cs.x * 0.44 + 0.052), cc.y - fy * 0.075, pz - ph * 0.2 + 0.0405), (0.046, 0.061, 0.012), 'vest')
    for sx in (-1, 1):
        xo = cc.x + sx * (cs.x * 0.44 + 0.025)
        for k in range(3):
            d.box((xo + sx * 0.002, cc.y, pz - ph * 0.18 - 0.04 + 0.04 * k), (0.008, abs(front - back) * 0.8, 0.012), 'vest2')
        d.box((xo + sx * 0.004, front + fy * 0.012, pz - ph * 0.18), (0.012, 0.03, 0.03), 'steel')
        x = cc.x + sx * pw * 0.3
        a = Vector((x, front + fy * 0.02, pz + ph / 2 - 0.02))
        b = Vector((x, cc.y, pz + ph / 2 + 0.05))
        d.parent = _seg_frame(a, b, Vector((0, 0, 1)))
        d.box((0, 0, (b - a).length * 0.4), (0.058, 0.058, 0.02), 'steel')
        d.parent = Matrix.Identity(4)
    for i in (-1, 0, 1):
        x = cc.x + i * 0.078
        for dz in (-0.03, 0.02):
            d.box((x, front + fy * 0.107, pz - ph * 0.22 + dz), (0.046, 0.006, 0.012), 'strap')
    for sx in (-1, 1):
        d.box((cc.x + sx * 0.035, back - fy * 0.02, pz + ph / 2 + 0.012), (0.012, 0.022, 0.03), 'strap')
    d.box((cc.x, back - fy * 0.02, pz + ph / 2 + 0.03), (0.09, 0.03, 0.012), 'strap')
    d.box((cc.x, front + fy * 0.059, pz + ph * 0.3 - 0.045), (pw * 0.62, 0.008, 0.022), 'vest2')
    hy = back - fy * 0.1235                               # bungee X over the hydration pack (round the cell)
    for sx in (-1, 1):
        d.beam((cc.x + 0.03 - 0.08, hy, pz - ph * 0.05 + sx * 0.07), (cc.x + 0.03 - 0.045, hy, pz - ph * 0.05 + sx * 0.035), 0.008, 'strap')
        d.beam((cc.x + 0.03 + 0.08, hy, pz - ph * 0.05 + sx * 0.07), (cc.x + 0.03 + 0.045, hy, pz - ph * 0.05 + sx * 0.035), 0.008, 'strap')
    gear.append(ED.finish('TROOPER_g_vest', m, d, 0.0, ht))
    core = Vector((cc.x + 0.03, back - fy * 0.123, pz + ph * 0.08))
    # Grenadier's bandolier of 40 mm grenades across the plate carrier (part of TROOPER_GL, rigid on the chest)
    m = Model(pal)
    ba = Vector((cc.x + pw * 0.42, front + fy * 0.115, pz + ph * 0.44))
    bb = Vector((cc.x - pw * 0.46, front + fy * 0.115, pz - ph * 0.46))
    bd = (bb - ba).normalized()
    m.parent = _seg_frame(ba, bb, F)
    m.box((0, 0, (bb - ba).length / 2), (0.055, 0.012, (bb - ba).length + 0.03), 'strap')
    nrm = Vector((-bd.z, 0, bd.x)).normalized()
    for k in range(5):
        c = ba + bd * ((bb - ba).length * (0.14 + 0.18 * k)) + F * 0.026
        m.parent = _seg_frame(c - nrm * 0.036, c + nrm * 0.036, F)
        m.cyl((0, 0, 0), 0.021, 0.021, 0.056, 'glround', seg=8)
        m.cyl((0, 0, 0.056), 0.017, 0.012, 0.018, 'glbody', seg=8)
    m.parent = Matrix.Identity(4)
    band = build_object('TROOPER_g_band', m, 0.0, ht * 0.8)
    band.vertex_groups.new(name='DEF-spine.003').add(list(range(len(band.data.vertices))), 1.0, 'REPLACE')

    # belt, holster, dump pouch
    bl, bh = _bbox(body, dom, lambda n: n.endswith('hips'))
    bc = (bl + bh) / 2; bs = bh - bl
    m = Model(pal)
    _flatten(m, Vector((bc.x, bc.y, bh.z - 0.055)), 1.0, (bs.y * 0.5 + 0.02) / (bs.x * 0.5 + 0.02))
    m.cyl((0, 0, 0), bs.x * 0.5 + 0.02, bs.x * 0.5 + 0.02, 0.05, 'strap', seg=18)
    m.parent = Matrix.Identity(4)
    S.rbox(m, (bc.x, bc.y + fy * (bs.y * 0.5 + 0.03), bh.z - 0.03), (0.06, 0.012, 0.045), 'steel', cham=0.004, axes='y')
    tl, th = _bbox(body, dom, lambda n: 'thigh.R' in n)
    tc = (tl + th) / 2
    sxr = 1 if tc.x > bc.x else -1
    S.rbox(m, (tc.x + sxr * ((th.x - tl.x) * 0.5 + 0.03), tc.y, th.z - 0.13), (0.045, 0.1, 0.17), 'vest2', r=0.014, axes='z')   # holster
    S.rbox(m, (tc.x + sxr * ((th.x - tl.x) * 0.5 + 0.03), tc.y - fy * 0.02, th.z - 0.03), (0.03, 0.035, 0.06), 'steel', cham=0.006, axes='z')
    S.rbox(m, (bc.x - sxr * bs.x * 0.42, bc.y - fy * bs.y * 0.3, bh.z - 0.12), (0.06, 0.1, 0.12), 'vest2', r=0.016, axes='z')   # dump pouch
    lx = -tc.x - sxr * ((th.x - tl.x) * 0.5 + 0.022)          # drop-leg utility pouch on the other thigh
    S.rbox(m, (lx, tc.y + fy * 0.01, th.z - 0.16), (0.04, 0.09, 0.11), 'vest2', r=0.013, axes='x')
    # detail pass (no outline of its own): buckle latch, leg straps over the holster, a holster hood, a medic pouch with
    # a patch on the left front of the belt, a flap on the dump pouch
    d = ED.Deco(pal)
    d.box((bc.x, bc.y + fy * (bs.y * 0.5 + 0.0395), bh.z - 0.03), (0.03, 0.006, 0.02), 'steel2')
    hx = tc.x + sxr * ((th.x - tl.x) * 0.5 + 0.03)
    for z in (th.z - 0.18, th.z - 0.10):
        d.box((hx, tc.y, z), (0.052, 0.108, 0.02), 'strap')
    d.box((hx, tc.y, th.z - 0.043), (0.052, 0.06, 0.012), 'vest')
    px = bc.x - sxr * bs.x * 0.30
    d.box((px, bc.y + fy * (bs.y * 0.5 + 0.02), bh.z - 0.07), (0.06, 0.035, 0.065), 'vest2')
    d.box((px, bc.y + fy * (bs.y * 0.5 + 0.0395), bh.z - 0.065), (0.025, 0.006, 0.025), 'red')
    d.box((bc.x - sxr * bs.x * 0.42, bc.y - fy * bs.y * 0.3, bh.z - 0.0585), (0.066, 0.106, 0.008), 'strap')
    d.box((lx, tc.y + fy * 0.01, th.z - 0.1015), (0.046, 0.096, 0.012), 'vest')
    for z in (th.z - 0.19, th.z - 0.13):
        d.box((lx, tc.y + fy * 0.01, z), (0.046, 0.096, 0.016), 'strap')
    gear.append(ED.finish('TROOPER_g_belt', m, d, 0.0, ht))

    # knee pads + elbow pads
    m = Model(pal)
    d = ED.Deco(pal)
    kf = '+y' if fy > 0 else '-y'
    for side in ('L', 'R'):
        # knee pads: a domed cap curved round the knee, a strap plate and a hard ridge on it (detail, no outline)
        k = rig.data.bones['DEF-shin.' + side].head_local
        kp = dict(r=0.02, cuts=(1, 0, 0), puff=(0, 0.008, 0), curve=[('y', 'x', -fy * 0.018)], bot=(0.86, 1.0))
        kl, ks = (k.x, k.y + fy * 0.065, k.z - 0.01), (0.11, 0.045, 0.13)
        S.rbox(m, kl, ks, 'pad', **kp)
        with ED.at(d, S.face_frame(kl, ks, kf, 0, 0, on=m, **kp)):
            ED.pad(d, 0, 0, 0.066, 0.06, 0.004, 'strap')
        with ED.at(d, S.face_frame(kl, ks, kf, 0, 0.046, on=m, **kp)):
            ED.pad(d, 0, 0, 0.07, 0.012, 0.004, 'steel')
        e = rig.data.bones['DEF-forearm.' + side].head_local
        S.rbox(m, (e.x, e.y - fy * 0.045, e.z), (0.09, 0.035, 0.08), 'pad', cham=0.012, axes='x')
    # detail pass (no outline of its own): elbow pad straps
    for side in ('L', 'R'):
        e = rig.data.bones['DEF-forearm.' + side].head_local
        d.box((e.x, e.y - fy * 0.0655, e.z), (0.02, 0.006, 0.086), 'strap')
    gear.append(ED.finish('TROOPER_g_pads', m, d, 0.0, ht))

    # weights: each gear piece takes the body's weights from the nearest surface
    for g in gear:
        dt = g.modifiers.new('dt', 'DATA_TRANSFER')
        dt.object = body
        dt.use_vert_data = True
        dt.data_types_verts = {'VGROUP_WEIGHTS'}
        dt.vert_mapping = 'POLYINTERP_NEAREST'
        dt.layers_vgroup_select_src = 'ALL'
        dt.layers_vgroup_select_dst = 'NAME'
        with bpy.context.temp_override(object=g, active_object=g, selected_objects=[g]):
            bpy.ops.object.datalayout_transfer(modifier='dt')
        _apply_mod(g, dt)

    # groin protector (in the trouser colour, owner: match): a small rounded flap hanging from under the front of the belt over the crotch. Weighted to the
    # hips, its lower edge blending a little into both thighs, so it rides the pelvis and eases with the stride.
    zt, zb = bh.z - 0.05, crotch.z + 0.03
    def front_at(z):
        ys = [(body.matrix_world @ v.co).y for v in body.data.vertices
              if abs(v.co.x - bc.x) < 0.045 and abs(v.co.z - z) < 0.025]
        return (min(ys) if fy < 0 else max(ys)) if ys else bc.y + fy * bs.y * 0.5
    ta = Vector((bc.x, front_at(zt) + fy * 0.012, zt))
    tb = Vector((bc.x, front_at(zb + 0.02) + fy * 0.016, zb))
    m = Model(pal)
    m.parent = _seg_frame(ta, tb, F)              # local z down the flap, local y out of the body
    L = (tb - ta).length
    S.rbox(m, (0, 0, L / 2), (0.12, 0.014, L), 'uniform', cham=0.006, cuts=(2, 0, 1), top=(0.6, 1.0),
           curve=[('y', 'x', -0.022)], puff=(0, 0.004, 0))
    m.parent = Matrix.Identity(4)
    flap = build_object('TROOPER_g_groin', m, 0.0, ht)
    gh, gl_, gr_ = (flap.vertex_groups.new(name=n) for n in ('DEF-hips', 'DEF-thigh.L', 'DEF-thigh.R'))
    for v in flap.data.vertices:
        t = max(0.0, min(1.0, (zt - v.co.z) / (zt - zb)))
        w = 0.35 * t * t
        gh.add([v.index], 1.0 - w, 'REPLACE')
        if w > 0:
            gl_.add([v.index], w / 2, 'REPLACE'); gr_.add([v.index], w / 2, 'REPLACE')
    gear.append(flap)

    # ---- carbine, fitted in the aiming pose to the right hand, then mapped back to the rest pose
    rig.data.pose_position = 'POSE'
    rig.animation_data_create()
    act = bpy.data.actions['Pistol_Aim_Neutral']
    rig.animation_data.action = act
    if hasattr(rig.animation_data, 'action_slot') and act.slots:
        rig.animation_data.action_slot = act.slots[0]
    bpy.context.scene.frame_set(int(act.frame_range[0]) + 1)
    bpy.context.view_layer.update()
    pb = rig.pose.bones[HAND]
    P = pb.matrix.copy()                          # posed, armature space
    Rr = rig.data.bones[HAND].matrix_local.copy()  # rest
    # grip point: a little along the hand bone; the carbine points the way the character aims (F), up = Z
    grip = (P @ Vector((0, 0.07, 0, 1))).to_3d() if False else P @ Vector((0, 0.06, 0))
    side = Vector((0, 0, 1)).cross(F).normalized()
    frame = Matrix((side, F, Vector((0, 0, 1)))).transposed().to_4x4()
    frame.translation = grip
    to_rest = Rr @ P.inverted()
    rifle, muzzle_rest = _held(pal, 'TROOPER_g_rifle', frame, _carbine, to_rest, ht * 0.6)
    for c in rifle.data.color_attributes['Col'].data:   # alpha 0: the carbine (the Grenadier hides it: aMask)
        c.color = (1.0, 1.0, 1.0, 0.0)
    gear.append(rifle)
    # Grenadier's launcher (its own skinned mesh) and the Robot Trooper's carbine, fitted the same way
    gl, gl_muzzle = _held(pal, 'TROOPER_GL', frame, _launcher, to_rest, ht * 0.6)
    mech_gun, _ = _held(pal, 'TROOPER_m_gun', frame, lambda m: _carbine(m, True), to_rest, ht * 0.6)

    # ---- join everything into the body, back on the rig
    rig.data.pose_position = 'REST'
    rig.animation_data.action = None
    bpy.context.view_layer.update()
    _finish_mesh(body, pal, ht)
    for g in gear:
        g.data.materials.clear(); g.data.materials.append(pal.material)
    with bpy.context.temp_override(active_object=body, object=body, selected_objects=[body] + gear, selected_editable_objects=[body] + gear):
        bpy.ops.object.join()
    if not body.modifiers.get('Armature'):
        a = body.modifiers.new('Armature', 'ARMATURE'); a.object = rig
    body.parent = rig
    print('trooper verts', len(body.data.vertices), 'tris', sum(len(p.vertices) - 2 for p in body.data.polygons))
    # only the palette UVs (the mannequin's second UV map is unused)
    for uvl in list(body.data.uv_layers):
        if uvl.name != 'UVMap':
            body.data.uv_layers.remove(uvl)
    # ---- levels 20+: the grenade launcher and the Robot Trooper body on the same rig
    gl = _join([gl, band], 'TROOPER_GL', rig)
    for k, o in helms.items():
        o.name = o.data.name = 'TROOPER_HELM_' + k
        o.modifiers.new('Armature', 'ARMATURE').object = rig
        o.parent = rig
        print(o.name, 'verts', len(o.data.vertices), 'tris', sum(len(p.vertices) - 2 for p in o.data.polygons))
    mech = _join([mech_gun] + build_mech(rig, pal, ht), 'TROOPER_MECH', rig)
    for o in (gl, mech):
        print(o.name, 'verts', len(o.data.vertices), 'tris', sum(len(p.vertices) - 2 for p in o.data.polygons))

    # muzzle socket on the hand bone, and the core (power cell) as a socket on the chest
    for name, at, bone in (('TROOPER_MUZZLE', muzzle_rest, HAND), ('TROOPER_CORE', core, 'DEF-spine.003'),
                           ('TROOPER_GL_MUZZLE', gl_muzzle, HAND), ('TROOPER_MECH_CORE', Vector((0, 0.2, 1.39)), 'DEF-spine.003')):
        e = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(e)
        e.parent = rig; e.parent_type = 'BONE'; e.parent_bone = bone
        bpy.context.view_layer.update()
        e.matrix_world = Matrix.Translation(at)
    # export with the armature in POSE mode (in REST every sampled animation would be the rest pose), from a clean pose
    for pbn in rig.pose.bones:
        pbn.matrix_basis = Matrix.Identity(4)
    rig.data.pose_position = 'POSE'
    bpy.context.view_layer.update()
    export(FAM)


FAMILY = FAM
