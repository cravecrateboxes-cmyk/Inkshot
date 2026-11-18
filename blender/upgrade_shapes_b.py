"""Shape deformers for the map asset upgrade pass (maps 5-8: bedroom, coalmine, castle, city2).

Not an asset family (no fam_ prefix) and not used by any other kit. Each helper takes the bmesh faces a Model shape
call returned (Model.sphere / Model.cyl, or a kit's wrapper of them), moves that shape's own vertices and returns
the faces, so a primitive becomes a designed form without new shape calls:

  sack(faces, c, rx, ry, h)          a filled sack sitting on the ground: flat foot, rounded-square belly,
                                     shoulders gathered into a neck (tie it with a rope ring at the returned height)
  rough(faces, c, rnd, amp, z_min)   organic jitter along the radius from c (hay, foliage, heaped goods);
                                     vertices below z_min keep their height so the shape still sits on the ground
  taper(faces, c, z0, z1, k0, k1)    scale the radius about the vertical axis through c linearly from k0 at z0 to
                                     k1 at z1 (trunks, posts, stacked tiers)
c is the shape's centre in the model's (parent-applied) space, as a mathutils Vector or a 3-tuple.
"""
import math

from mathutils import Vector


def _verts(faces):
    return {v for f in faces for v in f.verts}


def sack(faces, c, rx, ry, h, neck=0.5):
    """Deform a unit uv sphere (radius 1, centred on c) into a sack standing on z = c.z - 1 (its foot)."""
    c = Vector(c)
    foot = c.z - 1.0
    for v in _verts(faces):
        n = v.co - c
        t = (n.z + 1.0) / 2.0                       # 0 at the foot, 1 at the top
        pinch = 1.0 - (max(0.0, t - 0.74) / 0.26) ** 0.7 * (1.0 - neck)
        belly = 0.9 + 0.1 * math.sin(math.pi * min(1.0, t / 0.8))
        x = math.copysign(abs(n.x) ** 0.6, n.x) * rx * pinch * belly
        y = math.copysign(abs(n.y) ** 0.6, n.y) * ry * pinch * belly
        z = foot + (0.0 if t < 0.1 else min(1.0, (t - 0.1) / 0.8) * h * (0.93 if t < 0.9 else 1.0))
        v.co = Vector((c.x + x, c.y + y, z))
    return faces


def rough(faces, c, rnd, amp, z_min=None):
    c = Vector(c)
    for v in _verts(faces):
        d = v.co - c
        L = d.length
        if L < 1e-6:
            continue
        k = 1.0 + rnd.uniform(-amp, amp)
        p = c + d * k
        if z_min is not None and v.co.z <= z_min + 1e-4:
            p.z = v.co.z
        v.co = p
    return faces


def taper(faces, c, z0, z1, k0, k1):
    c = Vector(c)
    for v in _verts(faces):
        t = 0.0 if z1 == z0 else min(1.0, max(0.0, (v.co.z - z0) / (z1 - z0)))
        k = k0 + (k1 - k0) * t
        v.co = Vector((c.x + (v.co.x - c.x) * k, c.y + (v.co.y - c.y) * k, v.co.z))
    return faces
