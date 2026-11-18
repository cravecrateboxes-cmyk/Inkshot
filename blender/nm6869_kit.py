"""INKBOLT modelling helpers for maps 68 and 69 (kit-cruiseship, kit-towersite), on top of nm_kit.py (not an asset
family: no fam_ prefix).

LeanKit: an NKit that spends the triangle budget where the eye goes (one bevel segment, none on parts under 12 cm or
with chamfers under 15 mm; round parts get segments by their size; parts under 1 m get no outline shell, like the
trims), that carries a part running a wall module's whole width on as an open-ended run (no end faces meeting at the
seam between modules), and that separates coplanar faces of different parts before the z-fight check: the later
part (the detail laid on the earlier one) is moved 3.5 mm out along the shared face's normal, so it stands proud of
what it lies on, as the kit rules ask (ib_lib.check_zfight still runs on the result and must pass).
"""
import math

import bmesh
from mathutils import Vector

import ib_lib
from nm_kit import NKit


def inlay_star(k, n, tip, notch, z, light, dark, r0=0.0):
    """an n-pointed star inlaid flat at height z, drawn as 2n disjoint sector triangles (each point's lit half and
    its shaded half), so no two pieces of it overlap: tip(i) -> radius of point i, light(i) / dark(i) -> colours"""
    groups = {}
    for i in range(n):
        a = math.pi / 2 + i * 2 * math.pi / n
        an, ap = a + math.pi / n, a - math.pi / n
        T = (math.cos(a) * tip(i), math.sin(a) * tip(i), z)
        Nn = (math.cos(an) * notch, math.sin(an) * notch, z)
        Np = (math.cos(ap) * notch, math.sin(ap) * notch, z)
        C0 = (math.cos(an) * r0, math.sin(an) * r0, z) if r0 else (0.0, 0.0, z)
        C1 = (math.cos(ap) * r0, math.sin(ap) * r0, z) if r0 else (0.0, 0.0, z)
        Ca = (math.cos(a) * r0, math.sin(a) * r0, z) if r0 else (0.0, 0.0, z)
        groups.setdefault(light(i), []).append([Ca, T, Nn, C0] if r0 else [Ca, T, Nn])
        groups.setdefault(dark(i), []).append([C1, Np, T, Ca] if r0 else [Ca, Np, T])
    for c, pl in groups.items():
        k.polys(pl, c, (0, 0, 1))


def disc_ring(k, r0, r1, z, c, n=40):
    """a flat ring (an annulus) between r0 and r1 at height z, as quads (never stacked on the disc under it)"""
    pl = []
    for i in range(n):
        a, b = i / n * 2 * math.pi, (i + 1) / n * 2 * math.pi
        pl.append([(math.cos(a) * r0, math.sin(a) * r0, z), (math.cos(a) * r1, math.sin(a) * r1, z), (math.cos(b) * r1, math.sin(b) * r1, z),
                   (math.cos(b) * r0, math.sin(b) * r0, z)])
    k.polys(pl, c, (0, 0, 1))


class LeanKit(NKit):
    """NKit spending the budget where the eye goes: one bevel segment, none on parts under 12 cm; round parts get
    segments by their size; parts under 35 cm get no outline shell (detail, like the trims: the outline is for
    silhouettes)"""
    INK_MIN = 1.0

    def begin(self, rot=0):
        NKit.begin(self, rot)
        self._nv = 0
        return self

    def _mark(self, ink):
        bm = self.m.bm
        if ink:
            bm.verts.ensure_lookup_table()
            vs = [bm.verts[i].co for i in range(self._nv, len(bm.verts))]
            if vs:
                ext = max(max(v[j] for v in vs) - min(v[j] for v in vs) for j in range(3))
                if ext < self.INK_MIN:
                    ink = False
        self._nv = len(bm.verts)
        NKit._mark(self, ink)

    def rb(self, x0, x1, y0, y1, z0, z1, c, ch=0.02, seg=None, ink=True):
        if max(x1 - x0, y1 - y0, z1 - z0) < 0.12 or ch < 0.015:
            ch = 0.0
        if y1 < 0.499 and abs(x0 + 0.5) < 1e-6 and abs(x1 - 0.5) < 1e-6:
            return self.run_x(y0, y1, z0, z1, c, ink=ink)
        if y1 < 0.499:      # a part on a module's face that runs to one of the module's sides stops 3 mm short of it, so it
            #                 never shares the side plane with the module's body (only the body, which runs back to y = 0.5, does)
            if abs(x0 + 0.5) < 1e-6:
                x0 = -0.497
            if abs(x1 - 0.5) < 1e-6:
                x1 = 0.497
        return NKit.rb(self, x0, x1, y0, y1, z0, z1, c, ch=ch, seg=1, ink=ink)

    def run_x(self, y0, y1, z0, z1, c, ink=False):
        """a part running the module's whole width (a band, a slab, a rail): a box open at both ends, so the next
        module carries it on with no end faces meeting at the seam"""
        import bmesh
        from mathutils import Vector
        bm = self.m.bm
        P = self.m.parent
        prof = [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
        A = [bm.verts.new(P @ Vector((-0.5, y, z))) for (y, z) in prof]
        B = [bm.verts.new(P @ Vector((0.5, y, z))) for (y, z) in prof]
        fs = []
        out = [(0, -1), (1, 0), (0, 1), (-1, 0)]       # bottom, back, top, front (y, z) outward
        for i in range(4):
            f = bm.faces.new((A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]))
            f.normal_update()
            want = P.to_3x3() @ Vector((0.0, out[i][0], out[i][1]))
            if f.normal.dot(want) < 0:
                f.normal_flip()
            fs.append(f)
        self._tag(fs, c)
        self._mark(ink)
        return fs

    def cylr(self, x, y, z, r, h, c, seg=12, r2=None, ch=0.0, rot=(0, 0, 0), ink=True, caps=True):
        seg = min(seg, 16 if r > 0.5 else 12 if r > 0.2 else 8 if r > 0.05 else 6)
        return NKit.cylr(self, x, y, z, r, h, c, seg=seg, r2=r2, ch=ch, rot=rot, ink=ink, caps=caps)

    def lathe(self, prof, c, seg=12, x=0.0, y=0.0, z=0.0, rot=(0, 0, 0), rib=None, sx=1.0, sy=1.0, ink=True, a0=0.0, caps=True):
        r = max(p[0] for p in prof)
        cap = 20 if r > 1.0 else 14 if r > 0.4 else 10 if r > 0.12 else 8 if r > 0.04 else 6
        if rib:
            cap = max(cap, rib[0] * 2 if rib[0] * 2 <= 24 else cap)
        return NKit.lathe(self, prof, c, seg=min(seg, cap), x=x, y=y, z=z, rot=rot, rib=rib, sx=sx, sy=sy, ink=ink, a0=a0, caps=caps)

    def tube(self, pts, r, c, seg=8, ink=True, r1=None):
        seg = min(seg, 10 if r > 0.15 else 8 if r > 0.06 else 6 if r > 0.02 else 4)
        return NKit.tube(self, pts, r, c, seg=seg, ink=ink, r1=r1)

    # ------------------------------------------------------------------ coplanar faces of different parts
    def _conflicts(self):
        """pairs (shape_a, shape_b) -> (normal, shift) of different parts with coplanar, same-facing, overlapping faces
        (what ib_lib.check_zfight fails on)"""
        bm, layer = self.m.bm, self.m.shape
        bm.normal_update()
        buckets = {}
        for f in bm.faces:
            if f.calc_area() < 1e-8:
                continue
            n = f.normal
            if n.z < -0.99 and all(abs(p.co.z) < 1e-4 for p in f.verts):
                continue
            key = (round(n.x, 2), round(n.y, 2), round(n.z, 2))
            buckets.setdefault(key, []).append((n.dot(f.verts[0].co), f))
        out = {}
        for key, lst in buckets.items():
            if len(lst) < 2:
                continue
            lst.sort(key=lambda t: t[0])
            nv = Vector(key).normalized()
            u = nv.orthogonal().normalized()
            v = nv.cross(u)
            proj = {}
            for i in range(len(lst)):
                di, fi = lst[i]
                for j in range(i + 1, len(lst)):
                    dj, fj = lst[j]
                    if dj - di > ib_lib.ZFIGHT_TOL:
                        break
                    a, b = fi[layer], fj[layer]
                    if a == b or (min(a, b), max(a, b)) in out:
                        continue
                    for f in (fi, fj):
                        if f not in proj:
                            proj[f] = ib_lib._ccw([(p.co.dot(u), p.co.dot(v)) for p in f.verts])
                    inter = proj[fi]
                    pb = proj[fj]
                    for kk in range(len(pb)):
                        inter = ib_lib._clip(inter, pb[kk], pb[(kk + 1) % len(pb)])
                        if len(inter) < 3:
                            break
                    if len(inter) >= 3 and ib_lib._area(inter) > ib_lib.ZFIGHT_AREA:
                        # the later part moves out, past the earlier one's face (by the gap between them plus 3.5 mm)
                        lo, hi = (a, b) if a < b else (b, a)
                        dlo, dhi = (di, dj) if fi[layer] == lo else (dj, di)
                        out[(lo, hi)] = (nv.copy(), dlo - dhi + 0.0035, dhi)
        return out

    def separate(self, rounds=16):
        """move the later part of every z-fighting pair out along the shared face's normal (see the module docstring)"""
        bm, layer = self.m.bm, self.m.shape
        for _ in range(rounds):
            cf = self._conflicts()
            if not cf:
                return
            move, trim = {}, {}
            Pi = self.base.inverted()
            for (lo, hi), (nv, d, plane) in cf.items():
                ln = Pi.to_3x3() @ nv
                side = abs(ln.z) < 0.1 and abs(abs(plane) - 0.5) < 0.004 and max(abs(ln.x), abs(ln.y)) > 0.99
                if side:
                    # on a module's side plane: pull that face of the later part 3.5 mm in, so nothing ever crosses
                    # into the next cell (a part shifted sideways would z-fight with the neighbouring module)
                    trim.setdefault(hi, []).append((nv, plane))
                elif hi not in move:
                    move[hi] = nv * d
            verts = {}
            for f in bm.faces:
                s = f[layer]
                if s in move:
                    for vv in f.verts:
                        verts[vv] = move[s]
            for vv, dv in verts.items():
                vv.co += dv
            if trim:
                for f in bm.faces:
                    for (nv, plane) in trim.get(f[layer], ()):
                        for vv in f.verts:
                            if abs(nv.dot(vv.co) - plane) < 0.0026:
                                vv.co -= nv * 0.0035

    def finish(self, name, bevel=0.0, ao=False):
        self.separate()
        return NKit.finish(self, name, bevel, ao)

    def glow(self, name):
        self.separate()
        return NKit.glow(self, name)
