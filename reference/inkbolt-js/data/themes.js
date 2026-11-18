/* INKBOLT theme registry. A theme = one Blender kit family + how ASCII zone symbols become kit pieces, plus its
   environment (sky or indoor ceiling, fog, floor) and its level plans. Each theme lives in its own file
   src/data/themes/<id>.js (bundled into themes.gen.js by tools/build.py) and calls IB.registerTheme(def).

   def = {
     id, name, family: 'kit-<id>', prefix: 'KIT_<ID>_',
     env: {
       sky: ['#top', '#horizon'] | null (indoor: no sky dome),   clear: '#hex' (background when sky is null),
       fog: { color: '#hex', near: 40, far: 120 },
       sun: [x, y, z] (light direction, optional),
       sunColor: '#hex' (optional: the sun light's colour, white by default; a warm low evening sun),
       far: 420 (optional: the camera's far plane, for levels that look a long way out),
       ceiling: null | { height: 4, color: '#hex', light: 'PieceName' | ['BayA', 'BayB'] (optional, a list is mixed
                 per bay), every: 4 },
       clouds: true|false
     },
     floor: { color: '#hex', lines: [{ dir: 'x'|'z', every: 2, width: 0.05, color: '#hex', y: 0.01 }], trail: '#hex' },
     wall: { height: 3, roof: '#hex', faceOpen: bool,
             facing: 'open' (turn each module's +Z face toward its single open side: S/N/E/W; corners keep 0),
             pieces: ['Wall_A', ...] | choose: function (c, r, horiz, corner, hash, grid, face) -> name | null (no module) },
             (face = 'S'|'N'|'E'|'W' open side, 'corner' (two adjacent open sides) or 'none')
             faceOf: function (c, r, grid, face) -> 'S'|'N'|'E'|'W' | null (optional: settles the facing of a cell open on
               two opposite sides, e.g. a shop front with the hall in front and a walk-in room behind)
             passage: { ch: 'n', solid: [[y0, y1], ...] } (optional: a doorway cell in a wall line; it counts as wall for
               the modules round it and gets a module from the chooser, but collides only in the given height bands, so
               people walk through below / between its lintels; e.g. themes/mall.js walk-in shops on two storeys)
             (grid: {w, h, at(c, r)}; c/r = cell; modules face +/-Z and are turned 90 for vertical runs; with faceOpen the
              module's +Z face (= Blender -Y face) is turned toward the open side, so one-sided walls face the room)
     symbols: {                    // any ASCII symbol except the built-ins below
       '=': { pieces: [...], h: 1, rotate: 'run'|'random90'|<radians>, stack: { piece, chance, h }, collide: true },
       'K': { size: [w, d], pieces: [...], h: 1.4, flip: true },   // multi-cell prefab tiled over each block of K
                                                                  // (orient: 'wall' turns its back to the side with the most
                                                                  // '#' cells, 'open' its front to the side with the smallest
                                                                  // share of them: a room fronted by a doorway line)
                                                                  // (turn: <radians> turns every prefab, e.g. Math.PI)
       'p': { pieces: [...], collide: false },
       'L': { size: [12, 8], pieces: ['Feed', 'Mid', 'Out'], sequence: 'run' (first / last piece cap each run, the
              middle ones repeat), conveyor: { ... } }   // a moving line: see zones.js "moving lines" for the options
              (items riding the run, end hoods, stage stations, belt cleats, closed test-track loops, carrying the player)
     },
     gate: { frame: 'GateFrame', shutter: 'GateShutter', height: 3.2,     // 3 m wide opening, shutter rolls up; the frame
             dress: ['GateBooks'] (optional pieces placed with the frame) },
                                                                          // must close the trail end (|x| <= 2.5, full trail
                                                                          // wall height) and may carry _COL boxes
     trail: { wall: 'TrailWall', height: 2.6, variants: ['TrailWall_B', ...] },   // 1 m wall module along the trail;
                                                                          // optional variants are mixed in per module;
                                                                          // end: module for the hatch room's back wall
     hatch: 'Hatch', stand: 'Crate',                                      // exit pad; what new weapons lean on
     backdrop: { ring: [{ piece, count, radius: [a, b], scale: [a, b], y: 0 }] } | null,
     allPieces: function () -> every piece name the theme can place (unit test checks they exist and fit budgets),
     budget: { prop: 1200, landmark: 4000, total: 60000 },
     levels: { '<planId>': { name, intro, zones: [{ map, waves }] } }    // registered into IB.LEVEL_PLANS
   }
   Built-in symbols (all themes): # wall (theme.wall), S spawn can, P entry, E entry gate, G exit gate,
   a ammo, h health, . floor.
   Collision: a piece node may carry empty children named <Piece>_COL<n> (Blender cube empties; position = box centre,
   scale = half extents); otherwise the cell (or prefab footprint) up to `h` is solid. Boxes may float (e.g. a bed
   frame): robots and the player walk under boxes whose bottom is above 1.2 m.
   No invisible walls: a box must not block open air the player can see (tests/e2e/collision-audit.spec.js checks every
   map). A prop whose single authored box is bigger than what it shows at player height (a round planter, a skewed
   car, an open rack, a booth) is listed in blender/col_fit.py, which re-cuts its boxes to the drawn shape on export.
   Walkable surfaces: name an empty <Piece>_WCOL<n> instead and its box is one robots may walk ON (a deck, a stair
   step, a ramp as stepped boxes, a bridge plank). The player stands on any box top anyway; ground robots climb
   walkable boxes up to 0.4 m higher than the floor they stand on, and a zone holding walkable boxes gets a two-layer
   nav grid whose flow field leads up stairs and across bridges (src/game/zones.js, src/game/ai.js). Keep each rise
   <= 0.35 m (the player's step-up), steps >= 0.5 m deep (the nav cell) and deck undersides >= 1.9 m if people
   should walk under them. Example: themes/garden.js (blender/fam_kit_garden.py).
   Big landmarks: a prefab symbol may add `with: { Piece: ['PieceB', ...] }`: extra pieces placed with the same
   transform (their collision too), so one structure can be split into parts that each keep to the piece budget. */
(function (IB) {
  'use strict';
  IB.THEME_DEFS = IB.THEME_DEFS || {};
  IB.LEVEL_PLANS = IB.LEVEL_PLANS || {};
  IB.registerTheme = function (def) {
    def.prefix = def.prefix || ('KIT_' + def.id.toUpperCase() + '_');
    def.family = def.family || ('kit-' + def.id);
    IB.THEME_DEFS[def.id] = def;
    Object.keys(def.levels || {}).forEach(function (pid) {
      var L = def.levels[pid];
      L.id = pid; L.themeId = def.id;
      IB.LEVEL_PLANS[pid] = L;
    });
    return def;
  };
  // every piece a symbol's moving line (conveyor option) can place: items and their stages, end pieces, cleats
  IB.conveyorPieces = function (C) {
    if (!C) return [];
    var out = [];
    (C.items || []).forEach(function (it) { (Array.isArray(it) ? it : [it]).forEach(function (n) { out.push(n); }); });
    if (C.ends) ['start', 'end'].forEach(function (k) { if (C.ends[k]) out.push(C.ends[k]); });
    if (C.cleat) out.push(C.cleat);
    return out.filter(function (n, i) { return out.indexOf(n) === i; });
  };
  /* IB.Horizon: an open-world surround for outdoor maps (docs/NEW-MAP-BRIEF.md, "World, composition and light"). Call
     it from a theme's backdrop.build(level, api): IB.Horizon.build(level, api, opts). It paints its own ground, so the
     flat outside plane is not drawn.
       opts.height(x, z, d, H) -> m: ground height outside the playable area; d = metres outside the nearest keep-out
         rectangle (zones, trails, the exit path and the hatch room; < 0 inside one). The helper holds the ground under
         every keep-out rectangle (plus opts.margin, default 1 m) just below the floor, so whatever the function returns
         there never shows through. H = { cx, cz, x0, x1, z0, z1 (level bounds), rects, gateX, noise(x, z, scale) }.
       opts.color(x, z, h, slope, d, H) -> '#hex': the ground colour at a vertex (slope 0 flat .. 1 vertical).
       opts.reach (m, default 300) past the level bounds; opts.step [near, far] (m, default [4, 20]) grid spacing,
         growing with the distance from the level.
       opts.bands: [{ pieces: [...], dist: [a, b] (m outside the level bounds), every: m (spacing along the band),
         scale: [a, b], sink: m (into the ground), sides: 'NSEW' (default all), keep: fn(x, z) -> false to skip a spot,
         yaw: 'face' (default: the piece's front, game +Z, toward the level) | 'random', shadow: true (this band casts
         shadows: trees leaning in over the edge dapple the ground) }] -- near, mid and far rings of cheap kit
         silhouettes (no shadow casting unless asked), each standing on the ground height at its spot.
     Near terrain (real height, slopes, washes, hills) + mid silhouettes + far ranges fading into the fog give the
     layered horizon of an open world; the theme's edge modules and the zone ring's movement-only bounds (zones.js
     addZoneBounds) keep the player in. Returns { height(x, z) } for further dressing. */
  IB.Horizon = (function () {
    function hash(a, b) { var h = (a * 374761393 + b * 668265263) | 0; h = (h ^ (h >>> 13)) * 1274126177; return ((h ^ (h >>> 16)) >>> 0) / 4294967296; }
    function vnoise(x, z) {
      var i = Math.floor(x), j = Math.floor(z), fx = x - i, fz = z - j;
      fx = fx * fx * (3 - 2 * fx); fz = fz * fz * (3 - 2 * fz);
      var a = hash(i, j), b = hash(i + 1, j), c = hash(i, j + 1), d = hash(i + 1, j + 1);
      return (a * (1 - fx) + b * fx) * (1 - fz) + (c * (1 - fx) + d * fx) * fz;
    }
    // fractal value noise in 0..1 at feature size `scale` (m)
    function noise(x, z, scale) { var s = scale || 40, v = 0, amp = 0.5, tot = 0; for (var o = 0; o < 3; o++) { v += vnoise(x / s + o * 17.3, z / s - o * 9.1) * amp; tot += amp; s /= 2.1; amp *= 0.5; } return v / tot; }
    function rects(level) {
      var out = [];
      level.zones.forEach(function (z) { out.push({ x0: z.ox, x1: z.ox + z.w, z0: z.oz, z1: z.oz + z.h, kind: 'zone' }); });
      (level.trails || []).forEach(function (t) { out.push({ x0: t.x - 3.5, x1: t.x + 3.5, z0: Math.min(t.z0, t.z1), z1: Math.max(t.z0, t.z1), kind: 'trail' }); });
      if (level.hatch) out.push({ x0: level.hatch.x - 4, x1: level.hatch.x + 4, z0: level.hatch.z - 4, z1: level.hatch.z0, kind: 'hatch' });
      return out;
    }
    function dist(R, x, z) {
      var d = 1e9;
      for (var i = 0; i < R.length; i++) {
        var r = R[i], qx = Math.max(r.x0 - x, x - r.x1), qz = Math.max(r.z0 - z, z - r.z1);
        d = Math.min(d, qx > 0 || qz > 0 ? Math.hypot(Math.max(qx, 0), Math.max(qz, 0)) : Math.max(qx, qz));
      }
      return d;
    }
    function axis(a0, a1, reach, step) {   // grid lines: fine next to the level, coarser outward
      var out = [], x;
      for (x = a0; x <= a1 + 1e-6; x += step[0]) out.push(x);
      if (out[out.length - 1] < a1) out.push(a1);
      var lo = [], hi = [], s, d;
      for (d = 0, s = step[0]; d < reach; ) { s = Math.min(step[1], step[0] + d * 0.08); d += s; lo.push(a0 - d); hi.push(a1 + d); }
      return lo.reverse().concat(out, hi);
    }
    /* opts.ring (maps whose wall ring is several cells thick, with notches): the wall cells count as outside, so d is
       measured from the walkable cells (and gates) and the terrain rises over the ring's inner cells. Per zone: the
       distance (m) from each wall cell's centre to the nearest open cell (-0.5 on open cells), sampled bilinearly;
       outside the zone's rectangle the distance to it is added, so d runs on without a step. */
    function ringField(z) {
      var g = z.grid, w = g.w, h = g.h, f = new Float32Array(w * h), RAD = 14, c, r, i, j;
      for (r = 0; r < h; r++) for (c = 0; c < w; c++) {
        if (g.at(c, r) !== '#') { f[r * w + c] = -0.5; continue; }
        var best = RAD;
        for (j = Math.max(0, r - RAD); j <= Math.min(h - 1, r + RAD); j++) for (i = Math.max(0, c - RAD); i <= Math.min(w - 1, c + RAD); i++) {
          if (g.at(i, j) === '#') continue;
          var dd = Math.hypot(Math.max(Math.abs(i - c) - 0.5, 0), Math.max(Math.abs(j - r) - 0.5, 0));
          if (dd < best) best = dd;
        }
        f[r * w + c] = best;
      }
      return { ox: z.ox, oz: z.oz, w: w, h: h, f: f };
    }
    function ringDist(F, x, z) {
      var u = x - F.ox - 0.5, v = z - F.oz - 0.5, qx = Math.max(-0.5 - u, u - (F.w - 0.5), 0), qz = Math.max(-0.5 - v, v - (F.h - 0.5), 0);
      u = Math.max(0, Math.min(F.w - 1.001, u)); v = Math.max(0, Math.min(F.h - 1.001, v));
      var i = Math.floor(u), j = Math.floor(v), fu = u - i, fv = v - j, w = F.w, f = F.f;
      var s = (f[j * w + i] * (1 - fu) + f[j * w + i + 1] * fu) * (1 - fv) + (f[(j + 1) * w + i] * (1 - fu) + f[(j + 1) * w + i + 1] * fu) * fv;
      return s + Math.hypot(qx, qz);
    }
    function build(level, api, o) {
      var THREE_ = (typeof window !== 'undefined' && window.THREE) || globalThis.THREE;
      var R = rects(level), x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9, margin = o.margin === undefined ? 1 : o.margin, LOW = o.min === undefined ? -0.08 : o.min;
      R.forEach(function (r) { x0 = Math.min(x0, r.x0); x1 = Math.max(x1, r.x1); z0 = Math.min(z0, r.z0); z1 = Math.max(z1, r.z1); });
      var RF = o.ring ? level.zones.map(ringField) : null, RO = RF ? R.filter(function (r) { return r.kind !== 'zone'; }) : R;
      function dOut(x, z) {
        if (!RF) return dist(R, x, z);
        var d = RO.length ? dist(RO, x, z) : 1e9;
        for (var k = 0; k < RF.length; k++) d = Math.min(d, ringDist(RF[k], x, z));
        return d;
      }
      var H = { cx: (x0 + x1) / 2, cz: (z0 + z1) / 2, x0: x0, x1: x1, z0: z0, z1: z1, rects: R, noise: noise, hash: hash,
        gateX: level.trails && level.trails.length ? level.trails[0].x : (x0 + x1) / 2, dist: dOut };
      // opts.over(x, z) -> m or null (optional): ground over a keep-out area instead of under its floor (snow over a buried
      // station, an ice sheet over underground labs); a cell between such ground and a held-down floor is left out
      function overAt(x, z) { var v = o.over ? o.over(x, z) : null; return v === null || v === undefined ? null : v; }
      function height(x, z) { var d = dOut(x, z); if (d <= margin) { var ov = overAt(x, z); return ov === null ? -0.08 : ov; } return Math.max(LOW, o.height(x, z, d, H)); }
      H.height = height;
      /* H.ridge(x, z, top, inner) -> m: the ridge between two zones (the next zone hides behind it), with the trail cut
         through it (a slot `inner` m either side of the trail's centre line), falling away smoothly past the gap
         between the zones and past the level's sides, so it reads as a spur of the hills, not a block */
      var lastTrail = R.filter(function (r) { return r.kind === 'trail'; }).pop();
      H.ridge = function (x, z, top, inner) {
        var best = 0;
        for (var i = 0; i < R.length; i++) {
          var r = R[i];
          if (r.kind !== 'trail' || r === lastTrail) continue;
          var dz = Math.max(r.z0 - z, z - r.z1, 0), dx = Math.max(x0 - x, x - x1, 0);
          var cut = Math.min(1, Math.max(0, (Math.abs(x - (r.x0 + r.x1) / 2) - (inner || 4)) / 6)), c2 = cut * cut * (3 - 2 * cut);
          var fz = Math.min(1, dz / 16), fx = Math.min(1, dx / 45);
          best = Math.max(best, top * c2 * (1 - fz * fz * (3 - 2 * fz)) * (1 - fx * fx * (3 - 2 * fx)));
        }
        return best;
      };
      var step = o.step || [4, 20], reach = o.reach || 300, xs = axis(x0, x1, reach, step), zs = axis(z0, z1, reach, step);
      var NX = xs.length, NZ = zs.length, hf = new Float32Array(NX * NZ), i, j;
      // with opts.min (drop-offs below the floor) or opts.over: per vertex 1 = held under a floor, 2 = ground over a keep-out
      var kept = o.min === undefined && !o.over ? null : new Uint8Array(NX * NZ);
      for (j = 0; j < NZ; j++) for (i = 0; i < NX; i++) {
        hf[j * NX + i] = height(xs[i], zs[j]);
        if (kept) kept[j * NX + i] = dOut(xs[i], zs[j]) <= margin ? (overAt(xs[i], zs[j]) === null ? 1 : 2) : 0;
      }
      function low(v) { return kept ? kept[v] === 1 : hf[v] < 0; }
      function mixed(a, b, c, d) { var k = [kept[a], kept[b], kept[c], kept[d]]; return k.indexOf(1) >= 0 && k.indexOf(2) >= 0; }
      var g = new IB.Geo(), cache = {}, base = 0;
      function colr(hex) { return cache[hex] || (cache[hex] = new THREE_.Color(hex)); }
      for (j = 0; j < NZ; j++) for (i = 0; i < NX; i++) {
        var ia = Math.max(0, i - 1), ib = Math.min(NX - 1, i + 1), ja = Math.max(0, j - 1), jb = Math.min(NZ - 1, j + 1);
        var gx = (hf[j * NX + ib] - hf[j * NX + ia]) / (xs[ib] - xs[ia]), gz = (hf[jb * NX + i] - hf[ja * NX + i]) / (zs[jb] - zs[ja]);
        var L = Math.sqrt(gx * gx + gz * gz + 1), h = hf[j * NX + i];
        g._vert(xs[i], h, zs[j], -gx / L, 1 / L, -gz / L, colr(o.color(xs[i], zs[j], h, 1 - 1 / L, dOut(xs[i], zs[j]), H)));
      }
      for (j = 0; j < NZ - 1; j++) for (i = 0; i < NX - 1; i++) {
        var a = base + j * NX + i, b = a + 1, c = a + NX, d2 = c + 1;
        if (low(a - base) && low(b - base) && low(c - base) && low(d2 - base)) continue;   // under the floor: nothing to draw
        if (o.over && mixed(a - base, b - base, c - base, d2 - base)) continue;
        if ((i + j) % 2) g.idx.push(a, c, b, b, c, d2); else g.idx.push(a, c, d2, a, d2, b);
      }
      var mesh = new THREE_.Mesh(g.build(), IB.Zones.mat);
      mesh.userData.noShadow = true;
      level.root.add(mesh);
      // the bands: kit silhouettes along rounded rectangles round the level bounds
      var lists = {};
      (o.bands || []).forEach(function (B, bi) {
        var D0 = B.dist[0], D1 = B.dist[1], Dm = (D0 + D1) / 2, sides = B.sides || 'NSEW';
        var W = x1 - x0, Hh = z1 - z0, per = 2 * (W + Hh) + 2 * Math.PI * Dm, n = Math.max(1, Math.round(per / B.every));
        for (var k = 0; k < n; k++) {
          var t = ((k + hash(k, 31 + bi) * 0.6) / n) * per, px, pz, nx, nz;
          var segs = [W, Math.PI * Dm / 2, Hh, Math.PI * Dm / 2, W, Math.PI * Dm / 2, Hh, Math.PI * Dm / 2];
          var s = 0, u = t;
          while (s < 7 && u > segs[s]) { u -= segs[s]; s++; }
          var ang;
          if (s === 0) { px = x0 + u; pz = z0; nx = 0; nz = -1; }                         // north side (-z)
          else if (s === 2) { px = x1; pz = z0 + u; nx = 1; nz = 0; }                     // east
          else if (s === 4) { px = x1 - u; pz = z1; nx = 0; nz = 1; }                     // south
          else if (s === 6) { px = x0; pz = z1 - u; nx = -1; nz = 0; }                    // west
          else {
            var cxk = s === 1 || s === 3 ? x1 : x0, czk = s === 1 || s === 7 ? z0 : z1, a0 = { 1: -Math.PI / 2, 3: 0, 5: Math.PI / 2, 7: Math.PI }[s];
            ang = a0 + u / Dm; px = cxk; pz = czk; nx = Math.cos(ang); nz = Math.sin(ang);
          }
          var side = Math.abs(nz) > Math.abs(nx) ? (nz < 0 ? 'N' : 'S') : (nx > 0 ? 'E' : 'W');
          if (sides.indexOf(side) < 0) continue;
          var D = D0 + (D1 - D0) * hash(k, 41 + bi);
          var X = px + nx * D, Z = pz + nz * D;
          if (B.keep && B.keep(X, Z) === false) continue;
          if (dOut(X, Z) < (B.clear || 6)) continue;
          var sc = B.scale[0] + (B.scale[1] - B.scale[0]) * hash(k, 51 + bi);
          var yaw = B.yaw === 'random' ? hash(k, 61 + bi) * 6.283 : Math.atan2(-nx, -nz);
          var name = B.pieces[Math.floor(hash(k, 71 + bi) * B.pieces.length) % B.pieces.length];
          var full = IB.themePiece(o.theme || level.theme, name);
          var gy = Math.min(height(X - 3 * sc, Z), height(X + 3 * sc, Z), height(X, Z - 3 * sc), height(X, Z + 3 * sc), height(X, Z));
          var m = new THREE_.Matrix4().compose(new THREE_.Vector3(X, gy - (B.sink || 0) * sc, Z), new THREE_.Quaternion().setFromAxisAngle(new THREE_.Vector3(0, 1, 0), yaw), new THREE_.Vector3(sc, sc * (B.squash || 1), sc));
          put(full, m, B.shadow, X, Z, B.tile);
        }
      });
      /* opts.scatter: [{ pieces, every: m (a jittered grid over the whole surround), d: [a, b] (m from the playable
         area), scale, sink, yaw ('random' default | 'face'), keep: fn(x, z, d, h) -> false to skip, chance (0..1),
         shadow, tile }] -- near dressing that follows the edge's real shape (notches, thick rings, the trails) */
      (o.scatter || []).forEach(function (S, si) {
        var ev = S.every, gx, gz, k = 0, pad = S.d[1] + ev;
        for (gx = x0 - pad; gx <= x1 + pad; gx += ev) for (gz = z0 - pad; gz <= z1 + pad; gz += ev) {
          k++;
          var X = gx + (hash(k, 811 + si) - 0.5) * ev * 0.9, Z = gz + (hash(k, 823 + si) - 0.5) * ev * 0.9, dd = dOut(X, Z);
          if (dd < S.d[0] || dd > S.d[1]) continue;
          if (S.chance !== undefined && hash(k, 829 + si) > S.chance) continue;
          var gy = height(X, Z);
          if (S.keep && S.keep(X, Z, dd, gy) === false) continue;
          var sc = S.scale[0] + (S.scale[1] - S.scale[0]) * hash(k, 839 + si);
          var yaw = S.yaw === 'face' ? Math.atan2(H.cx - X, H.cz - Z) : hash(k, 853 + si) * 6.283;
          var name = S.pieces[Math.floor(hash(k, 857 + si) * S.pieces.length) % S.pieces.length], full = IB.themePiece(o.theme || level.theme, name);
          var r = (S.foot || 1.5) * sc;
          gy = Math.min(gy, height(X - r, Z), height(X + r, Z), height(X, Z - r), height(X, Z + r));
          put(full, new THREE_.Matrix4().compose(new THREE_.Vector3(X, gy - (S.sink || 0) * sc, Z), new THREE_.Quaternion().setFromAxisAngle(new THREE_.Vector3(0, 1, 0), yaw),
            new THREE_.Vector3(sc, sc, sc)), S.shadow, X, Z, S.tile);
        }
      });
      // one merged mesh per family (and shadow flag), cut into ground tiles of opts.tile m (a band's own `tile` wins)
      // when given, so the camera's frustum drops the parts of the surround behind it
      function put(full, m, shadow, X, Z, tile) {
        // tiles on the high tier only (phones: fewer draws, as zones.js meshesFor's fine tiles)
        var T = IB.Render && IB.Render.tier && IB.Render.tier !== 'high' ? 0 : (tile || o.tile), key = IB.Assets.family[full] + (shadow ? '|shadow' : '') + (T ? '|' + Math.floor(X / T) + ',' + Math.floor(Z / T) : '');
        (lists[key] || (lists[key] = [])).push(IB.Assets.placed(full, m));
      }
      Object.keys(lists).forEach(function (key) {
        var fam = key.split('|')[0], bm = new THREE_.Mesh(IB.Assets.merge(lists[key]), IB.Assets.mat[fam]);
        bm.userData.noShadow = !/\|shadow/.test(key); level.root.add(bm);
      });
      return H;
    }
    /* IB.Horizon.edge(opts) -> a wall chooser (theme.wall.choose) for a natural edge instead of a wall ring: the ring
       cells wear one-cell bank modules <prefix><a><b> (nm_kit.edge_bank) whose levels a / b at their two edges come
       from a slow wave along each side (0 .. opts.max), raised to opts.gate (default max + 1) round the gate portals
       (within opts.gateNear cells; at least max within opts.gateFar), never stepping more than one level between grid
       lines, so neighbouring modules share their edge profile exactly; the ring corners get <corner><L> turned to
       their corner. opts.raise(grid, L) may raise lines further (L.top / L.bottom: x lines 0..w, L.left / L.right:
       z lines 0..h); opts.variant(name, c, r, a, b, face, grid) may swap in a look-alike module (same levels). Cells
       beside a gate (the portal fills them) get nothing. Used by themes/mesa.js and themes/jungleruins.js. */
    function edge(o) {
      var cache = typeof WeakMap !== 'undefined' ? new WeakMap() : null, MAX = o.max === undefined ? 2 : o.max, GL = o.gate === undefined ? MAX + 1 : o.gate;
      function gateCol(grid, r, ch) { var a = -1, b = -1; for (var x = 0; x < grid.w; x++) if (grid.at(x, r) === ch) { if (a < 0) a = x; b = x; } return a < 0 ? -99 : (a + b + 1) / 2; }
      function gateDist(grid, c, r) {
        if (r !== 0 && r !== grid.h - 1) return 99;
        var g = gateCol(grid, r, r === 0 ? 'G' : 'E');
        return g < -50 ? 99 : Math.abs(c + 0.5 - g);
      }
      function levels(grid) {
        var L = cache && cache.get(grid); if (L) return L;
        var w = grid.w, h = grid.h, seed = (o.seed || 0) + (w * 7 + h * 13) % 17, C = [['top', 1, 'left', 1], ['top', w - 1, 'right', 1], ['bottom', 1, 'left', h - 1], ['bottom', w - 1, 'right', h - 1]];
        function wave(n, ph) {
          var out = [];
          for (var i = 0; i <= n; i++) out.push(Math.max(0, Math.min(MAX, Math.round(MAX / 2 + 0.95 * MAX / 2 * Math.sin(0.13 * i + ph) + 0.55 * MAX / 2 * Math.sin(0.37 * i + 2.1 * ph)))));
          return out;
        }
        L = { top: wave(w, 0.7 + seed), bottom: wave(w, 2.3 + seed), left: wave(h, 4.1 + seed), right: wave(h, 5.6 + seed) };
        [['top', 0, 'G'], ['bottom', h - 1, 'E']].forEach(function (S) {
          var g = gateCol(grid, S[1], S[2]), A = L[S[0]];
          if (g < -50) return;
          for (var i = 0; i <= w; i++) { var d = Math.abs(i - g); if (d <= (o.gateNear || 4.6)) A[i] = GL; else if (d <= (o.gateFar || 9)) A[i] = Math.max(A[i], MAX); }
        });
        if (o.raise) o.raise(grid, L);
        function meet() { C.forEach(function (k) { var m = Math.max(L[k[0]][k[1]], L[k[2]][k[3]]); L[k[0]][k[1]] = m; L[k[2]][k[3]] = m; }); }
        meet();
        for (var it = 0; it < 8; it++) {   // neighbours at most one level apart: raise the lower side, the corners tied
          ['top', 'bottom', 'left', 'right'].forEach(function (k) {
            var A = L[k], i;
            for (i = 1; i < A.length; i++) A[i] = Math.max(A[i], A[i - 1] - 1);
            for (i = A.length - 2; i >= 0; i--) A[i] = Math.max(A[i], A[i + 1] - 1);
          });
          meet();
        }
        if (cache) cache.set(grid, L);
        return L;
      }
      var choose = function (c, r, horiz, corner, hash, grid, face) {
        if (gateDist(grid, c, r) < 2.6) return null;
        var L = levels(grid), w = grid.w, h = grid.h, P = o.prefix, K = o.corner;
        if (face === 'none') {
          if (c === 0 && r === 0) return { piece: K + L.top[1], turn: 0 };
          if (c === w - 1 && r === 0) return { piece: K + L.top[w - 1], turn: -Math.PI / 2 };
          if (c === 0 && r === h - 1) return { piece: K + L.bottom[1], turn: Math.PI / 2 };
          if (c === w - 1 && r === h - 1) return { piece: K + L.bottom[w - 1], turn: Math.PI };
          return P + '11';
        }
        var a, b;   // the module's local -X / +X edges on the grid lines (yaw S 0, N pi, E pi/2, W -pi/2)
        if (face === 'S') { a = L.top[c]; b = L.top[c + 1]; }
        else if (face === 'N') { a = L.bottom[c + 1]; b = L.bottom[c]; }
        else if (face === 'E') { a = L.left[r + 1]; b = L.left[r]; }
        else if (face === 'W') { a = L.right[r]; b = L.right[r + 1]; }
        else return P + '11';
        if (a === undefined || b === undefined) return P + '11';
        if (Math.abs(a - b) > 1) b = a + (b > a ? 1 : -1);
        var name = P + a + b;
        return o.variant ? o.variant(name, c, r, a, b, face, grid) || name : name;
      };
      choose.levels = levels;
      choose.pieces = function () {
        var out = [];
        for (var a = 0; a <= GL; a++) { out.push(o.corner + a); for (var b = 0; b <= GL; b++) if (Math.abs(a - b) <= 1) out.push(o.prefix + a + b); }
        return out;
      };
      return choose;
    }
    return { build: build, edge: edge, rects: rects, dist: dist, noise: noise, hash: hash, ringField: ringField, ringDist: ringDist };
  })();
  // full kit name for a short piece name ('Crate' -> 'KIT_TOYTOWN_Crate'); names that already carry a prefix pass through
  IB.themePiece = function (theme, n) {
    if (IB.Assets && IB.Assets.geo && IB.Assets.geo[theme.prefix + n]) return theme.prefix + n;   // the theme's own piece wins over a common name
    return /^(KIT_|BOT_|WPN_|PICKUP_)/.test(n) || /^(SpawnCan|TrailArrow|Hill|Tree|Cloud_[ABC]|InkChunk_\d)$/.test(n) ? n : theme.prefix + n; };
})(typeof window !== 'undefined' ? (window.IB = window.IB || {}) : (globalThis.IB = globalThis.IB || {}));
