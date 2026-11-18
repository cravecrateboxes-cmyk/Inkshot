"""kit-titanworks titans: the two heavy bipedal titans the works builds (no walkers on four legs, anywhere), the
assembly gantry, the test pad, the mech assembly jigs and the giant parts on the floor.

VANGUARD (TW-01, zone 1): ~15 m, ivory armour with signal-orange trims over a gunmetal frame, a rotary cannon on the
right forearm, a power fist on the left, big stepped pauldrons, a reactor in its chest; half built in its gantry (the
left side of the chest still open on its frame, the left pauldron hanging from the gantry's hoist). BASTION (TW-02,
zone 2): finished, heavier, ivory and cobalt, a tower shield on the left arm, a long rail gun on the right, missile
pods on its shoulders, on the turntable of the test pad. The titans are built by one parametric body (leg, pelvis,
torso, head, arms) that also makes the small mechs on the assembly jigs (a bare frame and a half-armoured one) and the
parts lying about (a cannon arm on its cradles, a leg in its fixture, a head on its stand)."""
import math

import bmesh
from mathutils import Vector

import nm_kit as N

TOP = 5.0      # the gantry's walkway deck (the titan's knee)
SY = 7.1       # where the gantry stairs start (Blender +Y, the back)
LOD = [False]  # True while building the small mechs: the finest details are left off


# ================================================================ helpers
def armor(k, pts, c, ch=0.06, ink=True):
    """an armour plate: the convex hull of pts, coplanar facets merged, every hard edge chamfered by ch (a cut,
    machined plate, never a bare hull); c: palette name or fn(face) -> name"""
    bm = k.m.bm
    P = k.m.parent
    vs = [bm.verts.new(P @ Vector(p)) for p in pts]
    res = bmesh.ops.convex_hull(bm, input=vs)
    junk = list({g for g in res['geom_interior'] + res['geom_unused'] if isinstance(g, bmesh.types.BMVert)})
    if junk:
        bmesh.ops.delete(bm, geom=junk, context='VERTS')
    fs = [g for g in res['geom'] if isinstance(g, bmesh.types.BMFace) and g.is_valid]
    es = list({e for f in fs for e in f.edges})
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(2.0), verts=list({v for f in fs for v in f.verts}), edges=es)
    vs2 = [v for v in vs if v.is_valid]
    fs = list({f for v in vs2 for f in v.link_faces})
    bmesh.ops.recalc_face_normals(bm, faces=fs)
    if ch > 0:
        es = [e for e in {e for f in fs for e in f.edges} if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(18)]
        r = bmesh.ops.bevel(bm, geom=es, offset=ch, offset_type='OFFSET', segments=1, profile=0.5, affect='EDGES', clamp_overlap=True)
        vs2 = [v for v in vs2 if v.is_valid] + list(r.get('verts', []))
        fs = list({f for v in vs2 if v.is_valid for f in v.link_faces})
    bmesh.ops.recalc_face_normals(bm, faces=fs)
    k._tag(fs, c)
    k._mark(ink)
    return fs


def by_normal(top, side, front=None, under=None):
    def fn(f):
        n = f.normal
        if n.z > 0.6:
            return top
        if under and n.z < -0.5:
            return under
        if front and n.y < -0.6:
            return front
        return side
    return fn


def ring12(cx, cy, z, hw, hd):
    """a rounded section ring (12 points, counter-clockwise)"""
    return (z, [(cx + math.cos(a) * hw * (1.0 if i % 3 else 0.94), cy + math.sin(a) * hd * (1.0 if i % 3 else 0.94))
                for i, a in enumerate(j / 12 * 2 * math.pi + math.pi / 12 for j in range(12))])


def box8(cx, cy, z, hw, hd, cut=0.25):
    """a chamfered rectangle ring (8 points, counter-clockwise) for lofts"""
    a, b = hw * cut, hd * cut
    return (z, [(cx + hw, cy - hd + b), (cx + hw, cy + hd - b), (cx + hw - a, cy + hd), (cx - hw + a, cy + hd), (cx - hw, cy + hd - b),
                (cx - hw, cy - hd + b), (cx - hw + a, cy - hd), (cx + hw - a, cy - hd)])


def joint(k, x, y, z, r, L, c='servoD', cap='servo', axis='x'):
    """a joint drum on its axis: rounded rims in the cap colour, the drum between them"""
    prof = [(r * 0.84, 0.0), (r, 0.1 * L), (r, 0.9 * L), (r * 0.84, L)]
    if axis == 'x':
        k.lathe(prof, lambda i: cap if i in (0, 2) else c, seg=8, x=x - L / 2, y=y, z=z, rot=(0, 90, 0), ink=not LOD[0])
    else:
        k.lathe(prof, lambda i: cap if i in (0, 2) else c, seg=8, x=x, y=y + L / 2, z=z, rot=(90, 0, 0))


def piston(k, a, b, r, sleeve='servoD', rod='chrome'):
    """a hydraulic ram from a to b: the cylinder over the first 55 %, the chrome rod"""
    a, b = Vector(a), Vector(b)
    m = a.lerp(b, 0.55)
    k.tube([tuple(a), tuple(m)], r, sleeve, seg=6, ink=not LOD[0])
    k.tube([tuple(a.lerp(b, 0.5)), tuple(b)], r * 0.55, rod, seg=5 if LOD[0] else 6, ink=False)



def stencil(k, word, cap, x, y, z, c, face, maxw=None, shadow='servoD'):
    k.text(word, cap, x, y, z, c, face=face, font='display', maxw=maxw, shadow=shadow)


def emblem(k, x, z, yf, r, acc='mechO'):
    """the works emblem built up on a -Y facing plane at yf: a toothed cog disc, the white face inside it, a titan's
    helmeted head in relief with its visor and crest, a bar under it (solid layers, not paint)"""
    k.lathe([(0.0, 0.0), (r, 0.0), (r, 0.03), (0.0, 0.03)], 'cladT', seg=24, x=x, y=yf + 0.003, z=z, rot=(90, 0, 0), rib=(12, 0.13))
    k.lathe([(0.0, 0.0), (r * 0.7, 0.0), (r * 0.7, 0.012), (0.0, 0.012)], 'white', seg=20, x=x, y=yf - 0.027, z=z, rot=(90, 0, 0), ink=False)
    y0, y1 = yf - 0.036, yf - 0.06
    hx = [(-0.38, -0.42), (0.38, -0.42), (0.44, 0.05), (0.22, 0.42), (-0.22, 0.42), (-0.44, 0.05)]
    armor(k, [(x + a * r, y0, z + b * r) for a, b in hx] + [(x + a * r * 0.9, y1, z + b * r * 0.9) for a, b in hx], by_normal('servo', 'mechG', 'mechG'),
          ch=0.006, ink=False)
    k.rb(x - r * 0.32, x + r * 0.32, y1 - 0.012, y1 + 0.004, z - r * 0.02, z + r * 0.1, 'lens', ch=0.004, seg=1, ink=False)
    k.rb(x - r * 0.05, x + r * 0.05, y1 - 0.01, y0 - 0.005, z + r * 0.4, z + r * 0.62, acc, ch=0.004, seg=1, ink=False)
    k.rb(x - r * 0.5, x + r * 0.5, yf - 0.05, yf - 0.032, z - r * 0.64, z - r * 0.5, acc, ch=0.005, seg=1, ink=False)


# ================================================================ the body
VANGUARD = dict(code='TW-01', name='VANGUARD', main='mechW', main2='mechW2', acc='mechO', accD='mechOD', frame='mechG', frameD='mechGD',
                right='cannon', left='fist', head='visor', pods=False, armour=1.0)
BASTION = dict(code='TW-02', name='BASTION', main='mechW', main2='mechW2', acc='mechB', accD='mechBD', frame='mechG', frameD='mechGD',
               right='rail', left='shield', head='dome', pods=True, armour=1.0)


def leg(k, side, v, armour=True):
    """one leg: the armoured foot, the ankle, the shin with its guard and rams, the knee, the thigh, the hip drum"""
    x = side * 1.55
    W, A, F, FD = v['main'], v['acc'], v['frame'], v['frameD']
    k.rb(x - 0.85, x + 0.85, -2.05, 1.05, 0.0, 0.32, FD, ch=0.08)
    for yy in (() if LOD[0] else (-1.5, 0.5)):
        k.rb(x - 0.86, x + 0.86, yy - 0.12, yy + 0.12, 0.02, 0.18, 'rubber', ch=0.03, seg=1, ink=False)
    if armour:
        armor(k, [(x - 0.8, -2.0, 0.3), (x + 0.8, -2.0, 0.3), (x - 0.8, 0.5, 0.3), (x + 0.8, 0.5, 0.3), (x - 0.68, -1.8, 0.78), (x + 0.68, -1.8, 0.78),
                  (x - 0.62, -0.55, 1.3), (x + 0.62, -0.55, 1.3), (x - 0.6, 0.45, 1.15), (x + 0.6, 0.45, 1.15), (x, -2.1, 0.55)],
              by_normal(W, v['main2'], A), ch=0.07)
        k.rb(x - 0.45, x + 0.45, -2.12, -1.86, 0.34, 0.5, A, ch=0.03, seg=1, ink=False)
    k.rb(x - 0.6, x + 0.6, 0.55, 1.3, 0.25, 1.1, F, ch=0.06)
    joint(k, x, -0.15, 1.45, 0.5, 1.15)
    # the shin: an octagonal loft, the guard on its front, two rams behind
    if armour:
        N.loft_rings(k, [box8(x, -0.1, 1.55, 0.6, 0.66), box8(x, -0.16, 3.4, 0.76, 0.82), box8(x, -0.1, 5.25, 0.84, 0.88)],
                     lambda zm: W if zm > 2.2 else v['main2'], cap_top=True)
        armor(k, [(x - 0.5, -0.82, 2.0), (x + 0.5, -0.82, 2.0), (x - 0.66, -0.9, 4.9), (x + 0.66, -0.9, 4.9), (x - 0.3, -1.12, 2.3),
                  (x + 0.3, -1.12, 2.3), (x - 0.4, -1.2, 4.6), (x + 0.4, -1.2, 4.6), (x, -1.28, 3.6)], by_normal(A, A, A), ch=0.04)
        for zz in (() if LOD[0] else (2.6, 3.2)):
            k.rb(x - 0.32, x + 0.32, -1.24, -1.12, zz, zz + 0.12, v['accD'], ch=0.02, seg=1, ink=False)
    else:
        N.loft_rings(k, [box8(x, -0.05, 1.55, 0.4, 0.42), box8(x, -0.05, 5.2, 0.48, 0.5)], lambda zm: F, cap_top=True)
        for sx in (-1, 1):
            k.rb(x + sx * 0.5 - 0.06, x + sx * 0.5 + 0.06, -0.5, 0.4, 1.8, 5.0, FD, ch=0.02, seg=1)
    for sx in ((-side,) if LOD[0] else (-1, 1)):
        piston(k, (x + sx * 0.42, 0.72, 1.85), (x + sx * 0.48, 0.78, 5.15), 0.13)
    joint(k, x, 0.0, 5.75, 0.62, 1.42)
    if armour:
        armor(k, [(x - 0.75, -0.65, 5.05), (x + 0.75, -0.65, 5.05), (x - 0.8, -0.7, 6.5), (x + 0.8, -0.7, 6.5), (x - 0.5, -1.32, 5.55),
                  (x + 0.5, -1.32, 5.55), (x - 0.45, -1.2, 6.32), (x + 0.45, -1.2, 6.32), (x, -1.52, 5.85), (x - 0.72, -0.25, 5.1),
                  (x + 0.72, -0.25, 5.1), (x - 0.74, -0.25, 6.6), (x + 0.74, -0.25, 6.6)], by_normal(W, W, A), ch=0.06)
    # the thigh: the frame, the front and outer plates, a ram
    N.loft_rings(k, [ring12(x, 0.0, 6.2, 0.7, 0.76), ring12(x, 0.0, 6.7, 0.8, 0.85), ring12(x, 0.0, 7.3, 0.88, 0.92), ring12(x, 0.0, 7.85, 0.92, 0.92),
                     ring12(x, 0.0, 8.3, 0.9, 0.88)], lambda zm: F, cap_top=False)
    if armour:
        armor(k, [(x - 0.75, -0.8, 6.6), (x + 0.75, -0.8, 6.6), (x - 0.86, -0.85, 8.25), (x + 0.86, -0.85, 8.25), (x - 0.5, -1.06, 7.0),
                  (x + 0.5, -1.06, 7.0), (x - 0.55, -1.08, 8.0), (x + 0.55, -1.08, 8.0)], by_normal(W, W), ch=0.05)
    if armour and not LOD[0]:
        armor(k, [(x + side * 0.88, -0.7, 6.5), (x + side * 0.88, 0.7, 6.5), (x + side * 0.92, -0.72, 8.3), (x + side * 0.92, 0.72, 8.3),
                  (x + side * 1.08, -0.5, 6.8), (x + side * 1.08, 0.5, 6.8), (x + side * 1.1, -0.5, 8.1), (x + side * 1.1, 0.5, 8.1)],
              by_normal(A, W), ch=0.05)
    if not LOD[0]:
        piston(k, (x - side * 0.2, 0.86, 6.3), (x - side * 0.25, 0.86, 8.5), 0.12)
    joint(k, x, 0.0, 8.75, 0.66, 1.2)


def pelvis(k, v, armour=True):
    W, A, F, FD = v['main'], v['acc'], v['frame'], v['frameD']
    armor(k, [(-1.25, -0.95, 8.3), (1.25, -0.95, 8.3), (-1.25, 0.9, 8.3), (1.25, 0.9, 8.3), (-1.0, -0.8, 9.75), (1.0, -0.8, 9.75), (-1.0, 0.8, 9.75),
              (1.0, 0.8, 9.75), (-0.45, -1.08, 8.6), (0.45, -1.08, 8.6), (0.0, -1.0, 8.05), (-1.35, 0.0, 8.9), (1.35, 0.0, 8.9), (-1.2, -0.6, 9.5),
              (1.2, -0.6, 9.5), (-1.2, 0.6, 9.5), (1.2, 0.6, 9.5), (0.0, 1.0, 8.1), (-0.6, 1.0, 8.2), (0.6, 1.0, 8.2)], FD, ch=0.08)
    if armour:
        for s in (-1, 1):
            armor(k, [(s * 0.15, -1.08, 9.6), (s * 0.95, -1.05, 9.6), (s * 0.2, -1.3, 8.0), (s * 1.05, -1.22, 8.05), (s * 0.6, -1.32, 7.7),
                      (s * 0.15, -0.95, 9.4), (s * 0.95, -0.92, 9.4), (s * 0.2, -1.12, 8.0), (s * 1.05, -1.04, 8.05), (s * 0.6, -1.14, 7.78),
                      (s * 0.58, -1.2, 9.0), (s * 0.12, -1.15, 8.8), (s * 1.0, -1.1, 8.8)], by_normal(W, W, W), ch=0.04)
            k.rb(min(s * 0.22, s * 0.95), max(s * 0.22, s * 0.95), -1.33, -1.24, 8.12, 8.3, A, ch=0.02, seg=1, ink=False)
            armor(k, [(s * 1.25, -0.7, 9.5), (s * 1.25, 0.7, 9.5), (s * 1.55, -0.6, 8.4), (s * 1.55, 0.6, 8.4), (s * 1.4, 0.0, 8.0), (s * 1.12, -0.6, 8.5),
                      (s * 1.12, 0.6, 8.5), (s * 1.42, -0.72, 9.0), (s * 1.42, 0.72, 9.0), (s * 1.3, 0.0, 9.62), (s * 1.6, 0.0, 8.9)], by_normal(A, A), ch=0.04)
        armor(k, [(-0.75, 0.88, 9.6), (0.75, 0.88, 9.6), (-0.8, 1.15, 8.1), (0.8, 1.15, 8.1), (0.0, 1.25, 7.8), (-0.75, 0.95, 8.15), (0.75, 0.95, 8.15),
                  (0.0, 1.05, 7.9), (-0.82, 1.08, 8.9), (0.82, 1.08, 8.9), (0.0, 1.12, 9.3)], by_normal(W, v['main2']), ch=0.04)
    k.lathe([(1.0, 0.0), (1.08, 0.06), (1.08, 0.84), (1.0, 0.9)], 'servoD', seg=18, z=9.6, rib=(18, 0.07), caps=False)
    k.lathe([(0.98, 0.0), (0.6, 0.02), (0.0, 0.02)], 'servoD', seg=18, z=9.62, ink=False, caps=False)


def torso(k, v, open_left=False):
    """the chest: a stepped loft, the chest plates (the left one off on a half-built titan, its frame showing), the
    reactor housing, the abdomen plates, the collar, vents, the backpack with its exhaust stacks"""
    W, A, F, FD = v['main'], v['acc'], v['frame'], v['frameD']
    rings = [box8(0, 0.05, 10.45, 1.45, 1.05), box8(0, 0.0, 11.3, 2.2, 1.35), box8(0, 0.0, 12.45, 2.6, 1.52), box8(0, 0.05, 13.3, 2.5, 1.4),
             box8(0, 0.1, 13.75, 1.9, 1.08)]
    N.loft_rings(k, rings, lambda zm: FD if zm < 10.9 else (F if open_left else W), cap_top=True)
    for s in (-1, 1):
        if open_left and s < 0:
            # the open side: ribs and cable runs over the frame
            for zz in (11.2, 11.8, 12.4, 13.0):
                k.tube([(-0.3, -1.62, zz), (-2.2, -1.38, zz), (-2.55, -0.3, zz + 0.1)], 0.07, 'servo', seg=6)
            k.tube([(-0.6, -1.6, 10.9), (-1.0, -1.7, 12.0), (-1.6, -1.5, 13.4)], 0.09, 'hose', seg=8, ink=False)
            k.tube([(-0.9, -1.6, 10.8), (-1.4, -1.72, 11.9), (-2.0, -1.45, 13.3)], 0.07, A, seg=8, ink=False)
            for zz in (11.5, 12.7):
                k.lathe([(0.0, 0.0), (0.28, 0.0), (0.3, 0.05), (0.3, 0.4), (0.0, 0.4)], 'servoD', seg=12, x=-1.5, y=-1.45, z=zz, rot=(90, 0, 0))
            continue
        armor(k, [(s * 0.32, -1.58, 11.1), (s * 2.25, -1.36, 11.3), (s * 2.6, -1.5, 13.15), (s * 0.35, -1.7, 13.35), (s * 0.4, -1.92, 12.6),
                  (s * 2.2, -1.75, 12.7), (s * 1.9, -1.72, 11.6), (s * 0.4, -1.8, 11.5)], by_normal(W, W, W), ch=0.07)
        k.rb(min(s * 0.5, s * 2.1), max(s * 0.5, s * 2.1), -1.78, -1.62, 13.22, 13.4, A, ch=0.03, seg=1, ink=False)
        for i in range(0 if LOD[0] else 4):
            zz = 11.0 + i * 0.22
            k.rb(min(s * 1.95, s * 2.3), max(s * 1.95, s * 2.3), -1.52, -1.3, zz, zz + 0.1, FD, ch=0.02, seg=1, ink=False)
    # the reactor
    k.lathe([(0.0, 0.0), (0.82, 0.0), (0.86, 0.08), (0.86, 0.32), (0.76, 0.44), (0.58, 0.44), (0.52, 0.3), (0.0, 0.3)],
            lambda i: 'core' if i >= 5 else 'servoD', seg=10 if LOD[0] else 16, y=-1.55, z=12.2, rot=(90, 0, 0))
    for xx in (() if LOD[0] else (-0.3, 0.0, 0.3)):
        k.rb(xx - 0.04, xx + 0.04, -1.9, -1.84, 11.75, 12.65, 'servoD', ch=0.01, seg=1, ink=False)
    for i in range(1 if LOD[0] else 3):
        w = 1.1 - i * 0.18
        z0 = 10.55 + i * 0.27
        k.rb(-w, w, -1.25 - 0.04 * i, -0.95, z0, z0 + 0.24, F if i % 2 else FD, ch=0.04, seg=1)
    armor(k, [(-1.2, -0.95, 13.6), (1.2, -0.95, 13.6), (-1.3, 0.95, 13.6), (1.3, 0.95, 13.6), (-1.0, -0.75, 14.25), (1.0, -0.75, 14.25),
              (-1.1, 0.9, 14.5), (1.1, 0.9, 14.5)], by_normal(F, F), ch=0.06)
    # the backpack: the reactor pack, its stacks and fins
    k.rb(-1.75, 1.75, 1.2, 2.45, 10.8, 13.5, FD, ch=0.1)
    k.rb(-1.5, 1.5, 2.4, 2.56, 11.1, 13.2, F, ch=0.03, seg=1, ink=False)
    for i in range(0 if LOD[0] else 6):
        xx = -1.25 + i * 0.5
        k.rb(xx - 0.05, xx + 0.05, 2.5, 2.78, 11.3, 12.9, 'servo', ch=0.015, seg=1, ink=False)
    for s in (() if LOD[0] else (-1, 1)):
        k.lathe([(0.0, 0.0), (0.4, 0.0), (0.42, 0.1), (0.36, 0.3), (0.36, 1.8), (0.44, 1.9), (0.44, 2.15), (0.32, 2.15), (0.32, 2.0), (0.0, 2.0)],
                lambda i: 'ink' if i >= 7 else ('servoD' if i < 2 else F), seg=10, x=s * 1.05, y=1.9, z=13.3)


def head(k, v):
    W, A, F = v['main'], v['acc'], v['frame']
    k.lathe([(0.5, 0.0), (0.55, 0.1), (0.55, 0.42), (0.45, 0.5)], 'servoD', seg=12, y=0.0, z=13.9, rib=(12, 0.06), caps=False)
    if v['head'] == 'visor':
        armor(k, [(-0.55, -0.72, 14.2), (0.55, -0.72, 14.2), (-0.62, -0.52, 15.1), (0.62, -0.52, 15.1), (-0.58, 0.55, 14.25), (0.58, 0.55, 14.25),
                  (-0.48, 0.45, 15.15), (0.48, 0.45, 15.15), (0.0, -0.9, 14.55), (-0.3, -0.86, 14.85), (0.3, -0.86, 14.85), (0.0, -0.5, 15.35)],
              by_normal(W, W), ch=0.05)
        k.rb(-0.5, 0.5, -0.92, -0.8, 14.62, 14.8, 'lens', ch=0.02, seg=1)
        armor(k, [(-0.42, -0.78, 14.15), (0.42, -0.78, 14.15), (-0.25, -0.98, 14.3), (0.25, -0.98, 14.3), (-0.35, -0.7, 14.55), (0.35, -0.7, 14.55),
                  (0.0, -1.02, 14.48)], F, ch=0.03)
        k.push(0, 0, 90)
        N.side_poly(k, [(-0.55, 15.25), (-0.2, 15.28), (0.2, 15.3), (0.5, 15.12), (0.58, 15.2), (0.55, 15.32), (0.35, 15.45), (0.1, 15.62), (-0.15, 15.64),
                        (-0.4, 15.6), (-0.52, 15.45)], -0.05, 0.05, A)
        k.pop()
    else:
        k.lathe([(0.0, 0.0), (0.64, 0.0), (0.68, 0.18), (0.62, 0.62), (0.46, 0.92), (0.22, 1.08), (0.0, 1.12)], W, seg=12, z=14.2, sy=1.05)
        k.lathe([(0.66, 0.36), (0.7, 0.42), (0.7, 0.54), (0.66, 0.6)], A, seg=12, z=14.2, sy=1.05, ink=False, caps=False)
        k.rb(-0.14, 0.14, -0.76, -0.58, 14.62, 14.78, 'lens', ch=0.02, seg=1)
        k.rb(-0.36, 0.36, -0.72, -0.6, 14.66, 14.74, 'ink', ch=0.01, seg=1, ink=False)
    for s in (-1, 1):
        k.cylr(s * 0.62, 0.0, 14.7, 0.16, 0.14, 'servoD', seg=12, rot=(0, 90 * s, 0), ch=0.02)
        k.tube([(s * 0.5, 0.25, 15.0), (s * 0.58, 0.45, 15.9)], 0.025, 'steel', seg=5, ink=False)


def pauldron(k, s, v, code=True):
    W, A = v['main'], v['acc']
    joint(k, s * 2.85, 0.0, 12.6, 0.78, 0.7)
    armor(k, [(s * 2.3, -1.3, 14.05), (s * 2.3, 1.3, 14.05), (s * 4.1, -1.12, 13.45), (s * 4.1, 1.12, 13.45), (s * 4.45, -1.22, 11.8),
              (s * 4.45, 1.22, 11.8), (s * 2.55, -1.32, 12.2), (s * 2.55, 1.32, 12.2), (s * 3.4, -1.62, 13.25), (s * 3.4, 1.55, 13.25),
              (s * 3.0, 0.0, 14.4)], by_normal(W, W, W, W), ch=0.08)
    armor(k, [(s * 3.5, -1.12, 12.0), (s * 3.5, 1.12, 12.0), (s * 4.55, -1.05, 11.9), (s * 4.55, 1.05, 11.9), (s * 4.5, -0.95, 11.05),
              (s * 4.5, 0.95, 11.05), (s * 3.6, -1.0, 11.15), (s * 3.6, 1.0, 11.15)], by_normal(A, A), ch=0.05)
    if code:
        k.push(s * 4.548, 0.0, 90 if s > 0 else -90, z=0.0)
        stencil(k, v['code'], 0.4, 0.0, 0.0, 11.22, 'ink', 'y-', maxw=1.5)
        k.pop()


def arm(k, s, v, kind, upper=True):
    """an arm with the forearm held forward: the upper arm, the elbow, then the cannon / fist / rail gun / shield"""
    W, A, F, FD = v['main'], v['acc'], v['frame'], v['frameD']
    x = s * 3.3
    if upper:
        k.rb(x - 0.58, x + 0.58, -0.6, 0.6, 9.9, 12.1, F, ch=0.06)
        armor(k, [(x + s * 0.55, -0.62, 10.0), (x + s * 0.55, 0.62, 10.0), (x + s * 0.55, -0.62, 11.9), (x + s * 0.55, 0.62, 11.9),
                  (x + s * 0.74, -0.45, 10.2), (x + s * 0.74, 0.45, 10.2), (x + s * 0.74, -0.45, 11.7), (x + s * 0.74, 0.45, 11.7)], by_normal(W, W), ch=0.04)
        joint(k, x, 0.0, 9.6, 0.56, 1.25)
        piston(k, (x - s * 0.45, 0.55, 11.6), (x - s * 0.45, 0.2, 9.75), 0.1)
    if kind == 'cannon':
        k.rb(x - 0.66, x + 0.66, -2.4, 0.45, 8.85, 10.35, W, ch=0.08)
        k.rb(x - 0.68, x + 0.68, -1.6, -1.2, 8.83, 10.37, A, ch=0.03, seg=1, ink=False)
        k.rb(x - 0.45, x + 0.45, -1.0, 0.2, 8.6, 8.9, FD, ch=0.03, seg=1)
        k.lathe([(0.0, 0.0), (0.56, 0.0), (0.6, 0.12), (0.52, 0.28), (0.52, 1.75), (0.6, 1.85), (0.6, 2.05), (0.5, 2.05), (0.5, 1.95), (0.0, 1.95)],
                lambda i: 'ink' if i >= 7 else FD, seg=16, x=x, y=-2.35, z=9.6, rot=(90, 0, 0))
        for i in range(6):
            a = i / 6 * 2 * math.pi
            k.cylr(x + math.cos(a) * 0.28, -4.35, 9.6 + math.sin(a) * 0.28, 0.1, 0.6, 'steelD', seg=8, rot=(90, 0, 0), ink=i % 2 == 0)
        k.cylr(x, -4.35, 9.6, 0.12, 0.66, 'steel', seg=12, rot=(90, 0, 0))
        k.tube([(x - s * 0.66, -0.5, 9.2), (x - s * 0.8, -1.4, 9.0), (x - s * 0.6, -2.3, 9.3)], 0.08, 'hose', seg=8, ink=False)
        k.rb(x - 0.5, x + 0.5, -0.3, 0.42, 10.33, 10.8, FD, ch=0.04)
    elif kind == 'fist':
        k.rb(x - 0.7, x + 0.7, -2.15, 0.4, 8.85, 10.4, W, ch=0.09)
        k.rb(x - 0.72, x + 0.72, -1.95, -1.7, 8.83, 10.42, A, ch=0.03, seg=1, ink=False)
        k.rb(x - 0.62, x + 0.62, -3.0, -2.1, 8.95, 10.3, FD, ch=0.08)
        for i in range(4):
            fx = x - 0.45 + i * 0.3
            k.rb(fx - 0.13, fx + 0.13, -3.5, -2.95, 9.85, 10.25, F, ch=0.04)
            k.rb(fx - 0.12, fx + 0.12, -3.7, -3.35, 8.95, 9.95, FD, ch=0.04)
            k.rb(fx - 0.14, fx + 0.14, -3.42, -3.3, 10.12, 10.3, A, ch=0.02, seg=1, ink=False)
        k.rb(x - s * 0.62 - 0.14, x - s * 0.62 + 0.14, -3.3, -2.6, 9.0, 9.5, F, ch=0.05)
        k.rb(x - s * 0.5 - 0.12, x - s * 0.5 + 0.12, -3.5, -3.12, 9.05, 9.45, FD, ch=0.04)
    elif kind == 'rail':
        k.rb(x - 0.62, x + 0.62, -2.0, 0.5, 8.9, 10.3, W, ch=0.08)
        k.rb(x - 0.64, x + 0.64, -1.4, -1.05, 8.88, 10.32, A, ch=0.03, seg=1, ink=False)
        # the rail gun: a long barrel with its coil collars, two guide rails above and below, the muzzle brake
        k.lathe([(0.0, 0.0), (0.34, 0.0), (0.36, 0.12), (0.27, 0.32), (0.27, 3.3), (0.36, 3.4), (0.36, 3.75), (0.22, 3.75), (0.22, 3.6), (0.0, 3.6)],
                lambda i: 'ink' if i >= 7 else FD, seg=12, x=x, y=-1.95, z=9.6, rot=(90, 0, 0))
        for yy in (2.5, 3.5, 4.5):
            k.lathe([(0.27, -0.1), (0.36, -0.06), (0.36, 0.06), (0.27, 0.1)], 'servo', seg=12, x=x, y=-yy, z=9.6, rot=(90, 0, 0), ink=False, caps=False)
        for zz in (9.12, 10.08):
            k.rb(x - 0.08, x + 0.08, -5.5, -2.0, zz - 0.07, zz + 0.07, A, ch=0.02)
        for yy in (-2.9, -4.5):
            k.rb(x - 0.1, x + 0.1, yy - 0.06, yy + 0.06, 9.12, 10.08, F, ch=0.02, seg=1, ink=False)
        k.lathe([(0.0, 0.0), (0.26, 0.0), (0.28, 0.08), (0.28, 0.5), (0.0, 0.5)], 'steelD', seg=12, x=x, y=-1.9, z=10.65, rot=(90, 0, 0))
    elif kind == 'shield':
        k.rb(x - 0.62, x + 0.62, -2.0, 0.4, 8.9, 10.3, W, ch=0.08)
        pts = [(x - s * 0.95, -2.15, 7.0), (x + s * 0.95, -2.15, 7.0), (x - s * 1.25, -2.15, 8.0), (x + s * 1.25, -2.15, 8.0), (x - s * 1.25, -2.15, 11.4),
               (x + s * 1.25, -2.15, 11.4), (x - s * 0.8, -2.15, 12.2), (x + s * 0.8, -2.15, 12.2), (x, -2.15, 6.4),
               (x - s * 0.95, -2.62, 7.2), (x + s * 0.95, -2.62, 7.2), (x - s * 1.18, -2.62, 8.1), (x + s * 1.18, -2.62, 8.1),
               (x - s * 1.18, -2.62, 11.3), (x + s * 1.18, -2.62, 11.3), (x - s * 0.76, -2.62, 12.0), (x + s * 0.76, -2.62, 12.0), (x, -2.62, 6.65)]
        armor(k, pts, by_normal(A, W, W), ch=0.06)
        for zz in (8.2, 11.0):
            k.rb(x - 1.2, x + 1.2, -2.2, -2.05, zz - 0.1, zz + 0.1, FD, ch=0.02, seg=1, ink=False)
        k.rb(x - 0.3, x + 0.3, -2.3, -1.95, 9.2, 10.0, FD, ch=0.04)
        # the shield's face: a white band across the top, the works emblem, the titan's code
        yf = -2.62
        k.rb(x - 1.0, x + 1.0, yf - 0.02, yf + 0.01, 10.6, 10.95, 'white', ch=0.006, seg=1, ink=False)
        emblem(k, x, 9.55, yf, 0.6, acc=A)
        stencil(k, v['code'], 0.32, x, yf - 0.009, 7.6, 'ink', 'y-', maxw=1.4)


def missile_pod(k, s, v):
    F, FD, A = v['frame'], v['frameD'], v['acc']
    x0, x1 = sorted((s * 2.35, s * 4.15))
    k.rb(x0, x1, -1.0, 0.95, 14.0, 15.25, v['main'], ch=0.08)
    k.rb(x0 + 0.05, x1 - 0.05, -1.04, -0.96, 14.08, 15.17, FD, ch=0.02, seg=1, ink=False)
    for i in range(3):
        for j in range(1):
            cx = x0 + 0.35 + i * 0.55
            cz = 14.62
            k.lathe([(0.0, 0.0), (0.2, 0.0), (0.2, 0.06), (0.16, 0.06), (0.16, 0.02), (0.0, 0.02)], 'ink', seg=8, x=cx, y=-1.04, z=cz, rot=(90, 0, 0),
                    ink=False)
            k.lathe([(0.0, 0.0), (0.14, 0.0), (0.1, 0.12), (0.0, 0.18)], 'red', seg=8, x=cx, y=-1.06, z=cz, rot=(90, 0, 0), ink=False)
    k.rb(x0 - 0.02, x1 + 0.02, -0.3, 0.3, 13.7, 14.02, F, ch=0.04)
    k.rb(x0 + 0.1, x1 - 0.1, -0.9, -0.78, 15.24, 15.32, A, ch=0.02, seg=1, ink=False)


def titan_lower(k, v, armour=True):
    for s in (-1, 1):
        leg(k, s, v, armour)
    pelvis(k, v, armour)


def titan_upper(k, v, open_left=False, left_pauldron=True):
    torso(k, v, open_left)
    head(k, v)
    for s in (-1, 1):
        if s < 0 and not left_pauldron:
            joint(k, -2.85, 0.0, 12.6, 0.78, 0.7)
            k.cylr(-3.25, 0.0, 12.6, 0.36, 0.1, 'steel', seg=12, rot=(0, 90, 0), ink=False)
        else:
            pauldron(k, s, v)
        arm(k, s, v, v['right'] if s > 0 else v['left'])
        if v['pods']:
            missile_pod(k, s, v)


def titan_cols(k):
    for s in (-1, 1):
        x = s * 1.55
        k.col(x - 0.85, x + 0.85, -2.1, 1.3, 0.0, 1.4)
        k.col(x - 0.85, x + 0.85, -1.0, 0.95, 1.4, 8.6)
    k.col(-1.3, 1.3, -1.0, 0.95, 8.3, 9.8)


# ================================================================ the gantry (zone 1 landmark, walkable decks at 6 m)
def gantry(k, ao):
    """Landmark_Gantry [20, 14]: two lattice towers either side of the titan with walkway decks at 5 m (stairs up the
    outer side of each tower from the back, a cantilever arm reaching in to the titan's knee), a bridge girder across the top
    with a hoist holding the titan's left pauldron, festooned cables, cage lamps, the bay sign"""
    k.begin()
    for s in (-1, 1):
        x0, x1 = sorted((s * 5.6, s * 8.0))
        y0, y1 = -3.4, -1.0
        # tower: four corner posts, bracing, a deck at 5 m and the top at 17.2 m
        for xx in (x0, x1):
            for yy in (y0, y1):
                k.rb(xx - 0.14, xx + 0.14, yy - 0.14, yy + 0.14, 0.0, 17.2, 'hazY', ch=0.03)
        for (za, zb) in ((0.4, 3.2), (3.2, 5.8), (6.4, 9.4), (9.4, 12.4), (12.4, 15.4), (15.4, 17.0)):
            ln = math.hypot(x1 - x0, zb - za)
            ang = math.degrees(math.atan2(zb - za, x1 - x0))
            k.rbr((x0 + x1) / 2, y0 - 0.03, (za + zb) / 2, ln, 0.03, 0.12, 'hazY', rot=(0, -ang, 0), ch=0.01, ink=False)
            k.rbr((x0 + x1) / 2, y1 + 0.03, (za + zb) / 2, ln, 0.03, 0.12, 'hazY', rot=(0, ang, 0), ch=0.01, ink=False)
            if za > 9.0 or zb < TOP:     # the deck runs through the tower: no brace across the walkway
                xo = x1 if s > 0 else x0
                ln2 = math.hypot(y1 - y0, zb - za)
                k.rbr(xo + s * 0.03, (y0 + y1) / 2, (za + zb) / 2, 0.03, ln2, 0.12, 'hazY', rot=(math.degrees(math.atan2(zb - za, y1 - y0)), 0, 0), ch=0.01,
                      ink=False)
            if zb in (5.8, 12.4, 17.0):
                k.rb(x0, x1, y0 - 0.08, y0 + 0.08, zb - 0.08, zb + 0.08, 'hazY', ch=0.02, seg=1, ink=False)
                k.rb(x0, x1, y1 - 0.08, y1 + 0.08, zb - 0.08, zb + 0.08, 'hazY', ch=0.02, seg=1, ink=False)
        # the decks: the tower deck and the stair landing at 6 m, the arm reaching in toward the titan
        dx0, dx1 = sorted((s * 2.7, s * 9.7))
        k.rb(dx0, dx1, -3.5, -0.9, TOP - 0.16, TOP, 'grate', ch=0.02, seg=1)
        k.polys([[(xx - 0.02, -3.45, TOP + 0.003), (xx + 0.02, -3.45, TOP + 0.003), (xx + 0.02, -0.95, TOP + 0.003), (xx - 0.02, -0.95, TOP + 0.003)]
                 for xx in [dx0 + 0.2 + 0.3 * i for i in range(int((dx1 - dx0 - 0.3) / 0.3))]], 'steelD', (0, 0, 1))
        k.wcol(dx0, dx1, -3.5, -0.9, TOP - 0.16, TOP)
        k.rb(dx0 + 0.02, dx1 - 0.02, -3.58, -3.5, TOP - 0.36, TOP - 0.005, 'hazY', ch=0.02, seg=1)
        k.rb(dx0 + 0.02, dx1 - 0.02, -0.9, -0.84, TOP - 0.36, TOP - 0.005, 'hazY', ch=0.02, seg=1)
        # handrails on the decks (the inner end stays open toward the titan's knee)
        for yy in (-3.5, -0.9):
            ra, rb_ = (dx0, dx1) if yy < -2 else sorted((s * 2.7, s * 8.1))     # the back rail stops at the stair head
            k.tube([(ra, yy, TOP + 1.05), (rb_, yy, TOP + 1.05)], 0.035, 'hazY', seg=8, ink=False)
            k.tube([(ra, yy, TOP + 0.55), (rb_, yy, TOP + 0.55)], 0.025, 'hazY', seg=6, ink=False)
            for i in range(5):
                xx = ra + (rb_ - ra) * i / 4
                k.tube([(xx, yy, TOP), (xx, yy, TOP + 1.05)], 0.03, 'hazY', seg=6, ink=False)
            k.col(ra, rb_, yy - 0.05, yy + 0.05, TOP, TOP + 1.1)
        # the deck's outer end
        ex = s * 9.7
        k.tube([(ex, -3.5, TOP + 1.05), (ex, -0.9, TOP + 1.05)], 0.035, 'hazY', seg=8, ink=False)
        k.col(*sorted((ex - 0.05, ex + 0.05)), -3.5, -0.9, TOP, TOP + 1.1)
        # the stair: 16 steps up the outer side from the back (y SY) to the landing (y -0.9); half-metre treads, so no
        # two neighbouring nav cells are more than one riser apart
        sx0, sx1 = sorted((s * 8.15, s * 9.65))
        n = 16
        run = (SY + 0.9) / n
        prof = [(SY, 0.0)]
        nos = []
        for i in range(n):
            ya = SY - (i + 1) * run
            yb = SY - i * run + 0.02
            z = (i + 1) * TOP / n
            prof += [(SY - i * run, z), (ya, z)]
            nos.append([(sx0 + 0.06, SY - i * run - 0.07, z + 0.003), (sx1 - 0.06, SY - i * run - 0.07, z + 0.003), (sx1 - 0.06, SY - i * run, z + 0.003),
                        (sx0 + 0.06, SY - i * run, z + 0.003)])
            k.wcol(sx0, sx1, ya, min(yb, SY), 0.0, z)
        prof[-1] = (-0.84, TOP)
        prof += [(-0.84, TOP - 0.3), (SY - 0.3 * run / (TOP / n), 0.0)]
        k.prism(prof, sx0 + 0.04, sx1 - 0.04, 'grate', ink=False)
        k.polys(nos, 'hazY', (0, 0, 1))
        for xx in (sx0, sx1):
            k.push(xx, 0.0, 90)
            sp = [(SY + 0.15, 0.0), (SY - 0.2, 0.0), (-0.87, TOP - 0.45), (-0.87, TOP + 0.12)]
            for i in range(n - 1, -1, -1):        # the stringer's top edge follows the steps, a bracket under each tread
                yy = SY - i * run
                sp += [(yy - run + 0.04, (i + 1) * TOP / n + 0.12), (yy + 0.04, (i + 1) * TOP / n + 0.12)]
            sp += [(SY + 0.15, 0.42)]
            N.side_poly(k, sp, -0.05, 0.05, 'hazY', ink=False)
            k.pop()
            k.tube([(xx, SY, 1.0), (xx, -0.9, TOP + 1.05)], 0.035, 'hazY', seg=8, ink=False)
            for i in range(3):
                t = i / 2
                yy = SY - (SY + 0.9) * t
                k.tube([(xx, yy, TOP * t + 0.1), (xx, yy, TOP * t + 1.0)], 0.03, 'hazY', seg=6, ink=False)
        k.col(sx0 - 0.06, sx0 + 0.06, -0.9, SY, 0.0, TOP + 1.1)
        k.col(sx1 - 0.06, sx1 + 0.06, -0.9, SY, 0.0, TOP + 1.1)
        # the tower's base is the hydraulic plant room: profiled cladding on its four faces under the deck, a door
        for (cx, cy, deg) in (((x0 + x1) / 2, y0, 0), ((x0 + x1) / 2, y1, 180), (x1, (y0 + y1) / 2, 90), (x0, (y0 + y1) / 2, -90)):
            k.push(cx, cy, deg)
            N.relief_slab(k, [-1.2 + 0.2 * i for i in range(13)], [0.1, (TOP - 0.2) / 2, TOP - 0.2], lambda xx, zz: 0.035 if int(round((xx + 1.2) / 0.2)) % 2 else 0.0,
                          0.05, lambda xm, zm: 'cladT' if zm < 1.2 or int((xm + 1.2) / 0.2) % 2 else 'cladT2', yf=-0.02, top=False, sides=False, ink=False)
            k.pop()
        k.rb((x0 + x1) / 2 - 0.45, (x0 + x1) / 2 + 0.45, y0 - 0.1, y0 - 0.04, 0.1, 2.2, 'servo', ch=0.02, seg=1)
        N.handle(k, (x0 + x1) / 2 + 0.3, 1.1, y0 - 0.1, 0.18, 'steel', vertical=True, off=0.03, r=0.01)
        N.hinge(k, (x0 + x1) / 2 - 0.42, 0.4, 0.8, y0 - 0.1, 'steel')
        N.hinge(k, (x0 + x1) / 2 - 0.42, 1.5, 1.9, y0 - 0.1, 'steel')
        k.col(x0 + 0.02, x1 - 0.02, y0 + 0.02, y1 - 0.02, 0.0, TOP - 0.16)
        for xx in (x0, x1):
            for yy in (y0, y1):
                k.col(xx - 0.14, xx + 0.14, yy - 0.14, yy + 0.14, TOP + 2.0, 17.2)
        # cage lamps (unlit fixtures) and the control box on the deck
        N.lamp_fixture(k, s * 6.8, -1.0, 9.32 - 0.34, 'steelD', 'glass', kind='cage', s=1.6)
        k.rb(s * 7.0 - 0.3, s * 7.0 + 0.3, -3.4, -3.0, TOP, TOP + 1.2, 'servo', ch=0.03)
        k.col(s * 7.0 - 0.3, s * 7.0 + 0.3, -3.4, -3.0, TOP, TOP + 1.2)
        k.rb(s * 7.0 - 0.24, s * 7.0 + 0.24, -3.42, -3.39, TOP + 0.6, TOP + 1.05, 'scrdead', ch=0.005, seg=1, ink=False)
        for i, c in enumerate(('red', 'hazY', 'teal')):
            k.cylr(s * 7.0 - 0.15 + i * 0.15, -3.43, TOP + 0.4, 0.035, 0.03, c, seg=8, rot=(90, 0, 0), ink=False)
    # the bridge girder across the towers at 16.6 m (a box girder with stiffeners), the hoist, the pauldron on slings
    k.rb(-8.2, 8.2, -3.35, -1.05, 16.6, 18.0, 'hazY', ch=0.05)
    for i in range(9):
        xx = -7.2 + i * 1.8
        if abs(xx - 4.5) < 2.6:
            continue
        k.rb(xx - 0.06, xx + 0.06, -3.4, -3.3, 16.65, 17.95, 'mechOD', ch=0.01, seg=1, ink=False)
    k.rb(-4.6, -3.0, -3.6, -0.8, 15.9, 16.6, 'servoD', ch=0.06)
    k.lathe([(0.0, 0.0), (0.36, 0.0), (0.4, 0.06), (0.4, 0.94), (0.36, 1.0), (0.12, 1.06), (0.0, 1.06)], lambda i: 'servoD' if i in (0, 4) else 'servo', seg=14,
            x=-4.3, y=-2.2, z=16.25, rot=(0, 90, 0))
    for yy in (-2.5, -1.9):
        k.tube([(-3.6, yy, 15.9), (-3.6, yy, 13.6)], 0.03, 'steel', seg=5, ink=False)
    k.rb(-4.0, -3.2, -2.5, -1.9, 13.3, 13.6, 'hazY', ch=0.04)
    v = VANGUARD
    k.push(-0.6, -2.2, 0, z=-0.6)
    armor(k, [(-2.7, -1.3, 13.05), (-2.7, 1.3, 13.05), (-3.9, -1.12, 12.65), (-3.9, 1.12, 12.65), (-4.15, -1.22, 11.8), (-4.15, 1.22, 11.8),
              (-2.85, -1.32, 12.2), (-2.85, 1.32, 12.2), (-3.4, -1.62, 12.45), (-3.4, 1.55, 12.45)], by_normal(v['main'], v['main']), ch=0.08)
    k.pop()
    for (a_, b_) in (((-3.6, -2.5, 13.3), (-3.3, -3.4, 12.0)), ((-3.6, -1.9, 13.3), (-3.3, -1.0, 12.0)), ((-3.6, -2.5, 13.3), (-4.3, -3.3, 11.9)),
                     ((-3.6, -1.9, 13.3), (-4.3, -1.1, 11.9))):
        k.tube([a_, b_], 0.03, 'tarp', seg=5, ink=False)
    # festooned cables along the girder
    for i in range(2):
        xa = -7.0 + i * 3.6
        k.rope((xa, -0.98, 16.6), (xa + 3.4, -0.98, 16.6), 0.5, 0.04, 'cable', n=8, seg=5)
    # the bay sign on the girder's face
    N.sign_board(k, 2.0, 7.0, 16.75, 17.85, -3.35, 'cladT', 'white', 'ASSEMBLY BAY 1', 'white', font='display', d=0.05, shadow='cladT2', maxw=4.6, sub='TW-01 VANGUARD', sub_c='hazY')
    # floor: the bay's base plate and its markings
    for s in (-1, 1):
        k.rb(*sorted((s * 5.2, s * 9.8)), -3.9, 6.0, 0.0, 0.05, 'steelD', ch=0.015, seg=1, ink=False)
    k.finish('Landmark_Gantry', ao=ao)


def titan_a(k, ao):
    v = VANGUARD
    k.begin()
    k.push(0, -2.0, 0)
    titan_lower(k, v)
    k.pop()
    for s in (-1, 1):
        x = s * 1.55
        k.col(x - 0.85, x + 0.85, -4.1, -0.7, 0.0, 1.4)
        k.col(x - 0.85, x + 0.85, -3.0, -1.05, 1.4, 8.6)
    k.col(-1.3, 1.3, -3.0, -1.05, 8.3, 9.8)
    k.finish('Landmark_TitanA', ao=ao)
    k.begin()
    k.push(0, -2.0, 0)
    titan_upper(k, v, open_left=True, left_pauldron=False)
    k.pop()
    k.col(-2.6, 2.6, -3.6, 0.6, 9.8, 15.2)
    k.finish('Landmark_TitanA_Top', ao=ao)


# ================================================================ the test pad (zone 2 landmark)
def test_pad(k, ao):
    """Landmark_TestPad [16, 14]: a round turntable plinth with its hazard ring and degree marks, the drive housing,
    the paint markings, two sensor masts with (unlit) floodlight heads, the stencilled pad number"""
    k.begin()
    k.lathe([(0.0, 0.0), (6.4, 0.0), (6.4, 0.2), (6.25, 0.3), (0.0, 0.3)], 'concP', seg=32)
    k.lathe([(5.6, 0.3), (5.6, 0.33), (5.5, 0.35), (0.0, 0.35)], 'steelD', seg=32)
    marks = []
    for i in range(36):
        a = i / 36 * 2 * math.pi
        r0, r1 = (5.05, 5.45) if i % 3 == 0 else (5.25, 5.45)
        w = 0.035
        c, s_ = math.cos(a), math.sin(a)
        marks.append([(c * r0 - s_ * w, s_ * r0 + c * w, 0.353), (c * r0 + s_ * w, s_ * r0 - c * w, 0.353), (c * r1 + s_ * w, s_ * r1 - c * w, 0.353),
                      (c * r1 - s_ * w, s_ * r1 + c * w, 0.353)])
    k.polys(marks, 'white', (0, 0, 1))
    k.lathe([(6.2, 0.303), (5.7, 0.303)], lambda i, j: 'hazY' if j % 2 else 'hazK', seg=48, ink=False, caps=False)
    k.text('TEST PAD No 2', 0.8, 0.0, -4.5, 0.353, 'white', face='up', font='display', shadow='ink', maxw=6.5)
    k.text('LOAD TEST 400 TONNES', 0.34, 0.0, -3.0, 0.353, 'hazY', face='up', font='display', maxw=5.0, shadow='ink')
    # the drive housing at the back, the cable trench cover
    k.rb(-1.6, 1.6, 6.3, 7.4, 0.0, 1.3, 'servo', ch=0.06)
    for i in range(5):
        k.rb(-1.4 + i * 0.6, -1.0 + i * 0.6, 7.38, 7.44, 0.3, 1.1, 'servoD', ch=0.01, seg=1, ink=False)
    k.rb(-0.4, 0.4, 7.4, 7.9, 0.0, 0.12, 'grate', ch=0.01, seg=1)
    # two sensor masts with floodlight heads (fixtures only: the hall is lit by the day)
    for s in (-1, 1):
        x = s * 7.2
        k.rb(x - 0.4, x + 0.4, 4.6, 5.4, 0.0, 0.3, 'concP', ch=0.04)
        k.cylr(x, 5.0, 0.3, 0.16, 8.95, 'hazY', seg=12)
        k.rb(x - 0.7, x + 0.7, 4.85, 5.15, 9.1, 9.3, 'steelD', ch=0.02)
        for xx in (x - 0.45, x + 0.45):
            k.lathe([(0.0, 0.0), (0.3, 0.0), (0.32, 0.03), (0.32, 0.08), (0.28, 0.22), (0.24, 0.38), (0.12, 0.42), (0.0, 0.43)], 'servoD', seg=12, x=xx, y=4.75,
                    z=9.5, rot=(70, 0, 0))
            k.cylr(xx, 4.68, 9.42, 0.27, 0.02, 'glass', seg=12, rot=(70, 0, 0), ink=False)
        k.rb(x - 0.25, x + 0.25, 4.7, 4.88, 4.0, 4.8, 'servo', ch=0.02)
        k.rb(x - 0.18, x + 0.18, 4.68, 4.71, 4.25, 4.65, 'scrdead', ch=0.004, seg=1, ink=False)
        k.col(x - 0.4, x + 0.4, 4.6, 5.4, 0.0, 9.3)
    k.col(-1.6, 1.6, 6.3, 7.4, 0.0, 1.3)
    k.wcol(-4.3, 4.3, -4.3, 4.3, 0.0, 0.35)
    for (x0, x1, y0, y1) in ((-6.1, -4.3, -3.0, 3.0), (4.3, 6.1, -3.0, 3.0), (-3.0, 3.0, -6.1, -4.3), (-3.0, 3.0, 4.3, 6.1)):
        k.wcol(x0, x1, y0, y1, 0.0, 0.35)
    k.finish('Landmark_TestPad', ao=ao)
    v = BASTION
    k.begin()
    k.push(0, 0.0, 0, z=0.35)
    titan_lower(k, v)
    k.pop()
    for s in (-1, 1):
        x = s * 1.55
        k.col(x - 0.85, x + 0.85, -2.1, 1.3, 0.35, 1.75)
        k.col(x - 0.85, x + 0.85, -1.0, 0.95, 1.75, 8.95)
    k.col(-1.3, 1.3, -1.0, 0.95, 8.65, 10.15)
    k.finish('Landmark_TitanB', ao=ao)
    k.begin()
    k.push(0, 0.0, 0, z=0.35)
    LOD[0] = True           # the finest details off the upper body (seen from the test-bay floor 10 - 15 m below)
    titan_upper(k, v)
    LOD[0] = False
    k.pop()
    k.col(-2.6, 2.6, -1.6, 2.6, 10.15, 15.5)
    k.col(2.7, 4.6, -6.0, 0.6, 9.2, 10.8)
    k.col(-4.6, -2.0, -2.7, -1.95, 6.7, 12.6)
    k.finish('Landmark_TitanB_Top', ao=ao)


# ================================================================ assembly jigs with the small mechs (6 x 6)
def _jig_base(k, label):
    k.rb(-2.8, 2.8, -2.8, 2.8, 0.0, 0.2, 'steelD', ch=0.04)
    for yy in (-1.6, 1.6):
        k.rb(-2.7, 2.7, yy - 0.12, yy + 0.12, 0.2, 0.32, 'steel', ch=0.02, seg=1)
    for s in (-1, 1):
        k.rb(*sorted((s * 2.6, s * 2.75)), -2.75, 2.75, 0.19, 0.212, 'hazY', ch=0.006, seg=1, ink=False)
    # the two fixture posts with their clamp arms holding the pelvis
    for s in (-1, 1):
        x = s * 2.2
        k.rb(x - 0.22, x + 0.22, 0.6, 1.2, 0.5, 5.2, 'hazY', ch=0.04)
        k.rb(x - 0.3, x + 0.3, 0.5, 1.3, 0.2, 0.5, 'servoD', ch=0.04)
        k.rb(min(x, s * 0.8), max(x, s * 0.8), 0.7, 1.1, 3.7, 4.0, 'hazY', ch=0.03)
        k.rb(s * 0.72 - 0.1, s * 0.72 + 0.1, 0.55, 1.25, 3.55, 4.15, 'servoD', ch=0.02)
        piston(k, (x, 0.9, 1.0), (s * 1.3, 0.9, 3.72), 0.07)
    k.rb(-0.8, 0.8, -2.7, -2.2, 0.2, 1.1, 'servo', ch=0.04)
    k.rb(-0.62, 0.62, -2.72, -2.69, 0.55, 1.0, 'scrdead', ch=0.004, seg=1, ink=False)
    k.text(label, 0.16, 0.0, -2.73, 0.32, 'white', face='y-', font='cond', maxw=1.3)


def mech_jig(k, name, armoured, ao):
    """MechJig_A / _B [6, 6]: a smaller mech on its assembly jig (fixture posts clamping its hips, a console); A is
    the bare frame, B is half armoured (legs and chest plated, the arms still to come)"""
    k.begin()
    LOD[0] = True
    _jig_base(k, 'CELL A2 - FRAME' if not armoured else 'CELL B4 - ARMOUR')
    v = dict(VANGUARD, code='TW-M3', head='visor')
    k.push(0, 0.2, 0, z=0.32, s=0.42)
    titan_lower(k, v, armour=armoured)
    if armoured:
        torso(k, v, open_left=False)
        head(k, v)
        for s in (-1, 1):
            joint(k, s * 2.85, 0.0, 12.6, 0.78, 0.7)
    else:
        rings = [box8(0, 0.05, 10.45, 1.0, 0.8), box8(0, 0.0, 12.45, 1.6, 1.0), box8(0, 0.05, 13.5, 1.3, 0.85)]
        N.loft_rings(k, rings, lambda zm: 'mechG', cap_top=True)
        for zz in (11.0, 11.7, 12.4, 13.1):
            k.tube([(-1.9, -1.3, zz), (0.0, -1.5, zz + 0.1), (1.9, -1.3, zz)], 0.08, 'servo', seg=6)
        joint(k, 0.0, -1.1, 12.2, 0.5, 0.3, axis='y')
        for s in (-1, 1):
            joint(k, s * 2.1, 0.0, 12.6, 0.6, 0.6)
            arm(k, s, v, 'none')
        k.lathe([(0.4, 0.0), (0.45, 0.1), (0.45, 0.5), (0.35, 0.6)], 'servoD', seg=12, z=13.5, caps=True)
    k.pop()
    LOD[0] = False
    k.col(-2.8, 2.8, -2.8, 2.8, 0.0, 0.32)
    k.col(-1.05, 1.05, -0.8, 0.8, 0.32, 6.2)
    for s in (-1, 1):
        k.col(*sorted((s * 1.98, s * 2.42)), 0.6, 1.2, 0.2, 5.2)
    k.col(-0.8, 0.8, -2.7, -2.2, 0.2, 1.1)
    k.finish(name, ao=ao)


# ================================================================ giant parts on the floor
def arm_cradle(k, ao):
    """ArmCradle [3, 6]: a titan's rotary-cannon forearm lying on two padded cradles, its hoses capped"""
    k.begin()
    for yy in (-1.6, 1.4):
        k.rb(-1.2, 1.2, yy - 0.3, yy + 0.3, 0.0, 0.25, 'steelD', ch=0.04)
        N.side_poly(k, [(-1.2, 0.25), (1.2, 0.25), (1.15, 0.5), (1.0, 0.85), (0.62, 0.88), (0.55, 0.85), (0.48, 0.7), (0.4, 0.58), (0.2, 0.52), (-0.2, 0.52),
                        (-0.4, 0.58), (-0.48, 0.7), (-0.55, 0.85), (-0.62, 0.88), (-1.0, 0.85), (-1.15, 0.5)], yy - 0.25, yy + 0.25, 'hazY')
        k.rb(-0.6, 0.6, yy - 0.26, yy + 0.26, 0.5, 0.58, 'rubber', ch=0.02, seg=1, ink=False)
    k.push(-3.3, 1.8, 0, z=-8.25)
    arm(k, 1, VANGUARD, 'cannon', upper=False)
    k.pop()
    k.cylr(0.0, 2.29, 1.35, 0.4, 0.06, 'red', seg=14, rot=(90, 0, 0), ink=False)
    k.text('CANNON UNIT 03', 0.12, 0.0, -1.905, 0.06, 'ink', face='y-', font='cond', maxw=2.0)
    k.col(-1.2, 1.2, -3.2, 2.3, 0.0, 2.2)
    k.finish('ArmCradle', ao=ao)


def leg_fixture(k, ao):
    """LegFixture [4, 4]: a titan's lower leg standing in its fixture frame for fitting (foot, shin, knee), a tool tray"""
    k.begin()
    k.rb(-1.9, 1.9, -1.9, 1.9, 0.0, 0.15, 'steelD', ch=0.03)
    for (x, y) in ((-1.7, -1.7), (1.7, -1.7), (-1.7, 1.7), (1.7, 1.7)):
        k.rb(x - 0.1, x + 0.1, y - 0.1, y + 0.1, 0.15, 6.4, 'hazY', ch=0.025)
    for z in (3.2, 6.3):
        for (a, b) in (((-1.7, -1.7), (1.7, -1.7)), ((-1.7, 1.7), (1.7, 1.7)), ((-1.7, -1.7), (-1.7, 1.7)), ((1.7, -1.7), (1.7, 1.7))):
            k.tube([(a[0], a[1], z), (b[0], b[1], z)], 0.07, 'hazY', seg=8, ink=False)
    for s in (-1, 1):
        k.tube([(s * 1.7, 0.0, 3.2), (s * 0.95, 0.0, 3.4)], 0.06, 'servoD', seg=8, ink=False)
        k.rb(s * 0.9 - 0.08, s * 0.9 + 0.08, -0.2, 0.2, 3.2, 3.6, 'rubber', ch=0.02, seg=1, ink=False)
    k.push(-1.55 * 0.85, 0.3, 0, z=0.15, s=0.85)
    v = dict(VANGUARD)
    x = 1.55
    k.rb(x - 0.85, x + 0.85, -2.05, 1.05, 0.0, 0.32, v['frameD'], ch=0.08)
    armor(k, [(x - 0.8, -2.0, 0.3), (x + 0.8, -2.0, 0.3), (x - 0.8, 0.5, 0.3), (x + 0.8, 0.5, 0.3), (x - 0.68, -1.8, 0.78), (x + 0.68, -1.8, 0.78),
              (x - 0.62, -0.55, 1.3), (x + 0.62, -0.55, 1.3), (x - 0.6, 0.45, 1.15), (x + 0.6, 0.45, 1.15), (x, -2.1, 0.55)],
          by_normal(v['main'], v['main2'], v['acc']), ch=0.07)
    joint(k, x, -0.15, 1.45, 0.5, 1.15)
    N.loft_rings(k, [box8(x, -0.1, 1.55, 0.6, 0.66), box8(x, -0.16, 3.4, 0.76, 0.82), box8(x, -0.1, 5.25, 0.84, 0.88)],
                 lambda zm: v['main'] if zm > 2.2 else v['main2'], cap_top=True)
    for sx in (-1, 1):
        piston(k, (x + sx * 0.42, 0.72, 1.85), (x + sx * 0.48, 0.78, 5.15), 0.13)
    joint(k, x, 0.0, 5.75, 0.62, 1.42)
    k.pop()
    k.text('LEG L - FIT', 0.11, 0.0, -1.905, 0.02, 'ink', face='y-', font='cond', maxw=1.5)
    k.rb(0.4, 1.4, -1.85, -1.4, 0.15, 0.95, 'red', ch=0.03)
    k.col(-1.9, 1.9, -1.9, 1.9, 0.0, 6.5)
    k.finish('LegFixture', ao=ao)


def head_stand(k, ao):
    """HeadStand [3, 3]: a titan head on a padded stand, half masked for paint (tape, paper), a paint gun on a hook"""
    k.begin()
    k.lathe([(0.0, 0.0), (1.1, 0.0), (1.1, 0.12), (0.4, 0.2), (0.3, 1.4), (0.5, 1.5), (0.5, 1.6), (0.0, 1.6)], lambda i: 'steelD' if i < 2 else 'servo',
            seg=14)
    k.push(0, 0.0, 0, z=1.6 - 13.9 * 1.2, s=1.2)
    head(k, VANGUARD)
    k.pop()
    k.rb(-0.78, 0.78, -1.02, 0.78, 2.3 - 0.035, 2.3 + 0.035, 'hazY', ch=0.01, seg=1, ink=False)
    k.tube([(1.0, 0.0, 0.12), (1.05, 0.0, 1.5)], 0.03, 'steel', seg=6, ink=False)
    k.rb(0.95, 1.2, -0.08, 0.08, 1.2, 1.45, 'mechB', ch=0.02)
    k.col(-1.1, 1.1, -1.1, 1.1, 0.0, 3.7)
    k.finish('HeadStand', ao=ao)


def build(k, ao):
    gantry(k, ao)
    titan_a(k, ao)
    test_pad(k, ao)
    mech_jig(k, 'MechJig_A', False, ao)
    mech_jig(k, 'MechJig_B', True, ao)
    arm_cradle(k, ao)
    leg_fixture(k, ao)
    head_stand(k, ao)
