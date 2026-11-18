/* Theme: Wind Farm Ridge (kit-windfarm) -- map 64: Ardlow Ridge, a wind farm on a broad moorland ridge on a breezy
   spring day, taken by the robots. Not the lighthouse headland (granite, heather, the sea) or the mountain pass:
   moor grass in tussocks and drifts, rushes and last year's bracken, gritstone tors and wind-bent thorns, gravel
   access tracks with their ruts, post-and-wire fences on real posts, and all round the land falling away from the
   ridge to patchwork valleys, a reservoir, farms and woods, far hills, and more turbines turning along the ridges.
   Two zones on the ridge top, one behind the other:
   1 The turbine pad (72 x 64): turbine T1 (landmark: the 58 m tower on its foundation with the stair and landing up
     to its door, the nacelle, the rotor turning slowly overhead) on its crane hardstanding, the transformer kiosk,
     the delivered blade on its transport cradles, two tower sections on their saddles, the site cabins, cable drums
     and bulk bags, the safety board, the track from the entry to the pad and the gate, field fences with gates.
   2 The control station (72 x 62): the substation control building (landmark: coursed gritstone, steel double
     doors with louvres, barred windows, the plaque, the slate roof) and the transformer bay with its gantry beside
     it, turbine T2 on its pad, the met mast and its guys, a tower section, a cabin, fences, tors and thorns.
   The ground beyond the banks is this theme's own (not IB.Horizon's, whose ground never falls below the floor): it
   stays level for a few metres past the banks, then drops away off the ridge into the valleys. The reservoir is the
   only water. Built by blender/fam_kit_windfarm.py (wf_world.py, wf_build.py on nm_kit.py / nm58_kit.py /
   nm62_kit.py); zone layouts by tools/windfarm_zones.py.

   Floor plan (1 cell = 1 m; prefab sizes [x, z] as modelled):
     # the zone's edge: grassy banks over gritstone (Rim_<a><b>, Rim_Corner<L>; IB.Horizon.edge)
     T a turbine [8, 8] (landmark; its rotor is placed and turned by backdrop.build)   L the control building [16, 10]
     (landmark, zone 2; with its roof)   X the transformer bay [12, 10]   M the met mast [3, 3]   B the delivered blade
     [24, 4]   Q a tower section [12, 5]   C site cabin [6, 3]   d cable drums [2, 2]   g bulk bags [2, 2]
     K transformer kiosk [3, 2]   N safety board [3, 1]   F field gate [4, 1]   f post-and-wire fence (runs)
     R tor [4, 3]   r tor [3, 3]   o boulders [2, 2]   H thorn [3, 3]   t tussocks [2, 2]   u rushes [2, 2]   b bracken [2, 2]
     w dry-stone wall (runs)   Y the mobile crane over the blade's root [8, 4]   j the site generator [3, 2]   p stacked
     materials [3, 2]
   The work sites: the turbine pad (its tower door open, the transformer kiosk), the blade laydown (the blade on its
   cradles, the crane), the site compound (cabins, the generator, stacked materials, drums and bags). Over the turf the
   theme scatters the moor itself (backdrop.build): sward, wildflower drifts, gritstone breaking through, gravel and
   puddles along the tracks; beyond the banks the moor runs on with its field walls, and big turbines stand on the
   slopes all round with more along the far ridges.
   The turbine's foundation, its stair and landing, the cabins' steps and the control building's step are walkable
   collision (<Piece>_WCOL<n>). */
(function (IB) {
  'use strict';
  var R90 = Math.PI / 2;
  var chooseWall = IB.Horizon.edge({ prefix: 'Rim_', corner: 'Rim_Corner', max: 1, seed: 9 });
  var WALLS = chooseWall.pieces();
  function pf(size, pieces, extra) { return Object.assign({ size: size, pieces: pieces, kind: 'cover' }, extra || {}); }
  var CABIN = { from: [38], to: [[38], [37], [38]] };   // site cabins in blue or green (palette cells: fam_kit_windfarm.py)

  var SYMBOLS = {
    'T': pf([8, 8], ['Landmark_Turbine'], { face: 0, kind: 'wall' }),
    'L': pf([16, 10], ['Landmark_Control'], { face: 0, kind: 'wall', with: { Landmark_Control: ['Landmark_ControlRoof'] } }),
    'X': pf([12, 10], ['Substation'], { face: 0 }),
    'M': pf([3, 3], ['MetMast'], { face: 0 }),
    'B': pf([24, 4], ['Blade'], { face: 0 }),
    'Q': pf([12, 5], ['TowerSec'], { flip: true }),
    'C': pf([6, 3], ['Cabin'], { face: 0, paint: CABIN }),
    'd': pf([2, 2], ['Drums'], { rotate: 'random90' }),
    'g': pf([2, 2], ['Bags'], { rotate: 'random90' }),
    'K': pf([3, 2], ['Kiosk'], { face: 0 }),
    'N': pf([3, 1], ['SignBoard'], { face: 0 }),
    'F': pf([4, 1], ['FieldGate'], { face: 0 }),
    'f': { pieces: ['Fence_A', 'Fence_B', 'Fence_B', 'Fence_A', 'Fence_B', 'Fence_S'], rotate: 'run', kind: 'cover', h: 1.1 },
    'w': { pieces: ['StoneWall_A', 'StoneWall_B', 'StoneWall_A', 'StoneWall_A', 'StoneWall_B'], rotate: 'run', kind: 'cover', h: 1.0 },
    'Y': pf([8, 4], ['Crane'], { face: 0 }),
    'j': pf([3, 2], ['Gen'], { face: 0 }),
    'p': pf([3, 2], ['Pallets'], { flip: true }),
    'R': pf([4, 3], ['Tor_A'], { rotate: 'random90' }),
    'r': pf([3, 3], ['Tor_B'], { rotate: 'random90' }),
    'o': pf([2, 2], ['Boulders'], { rotate: 'random90' }),
    'H': pf([3, 3], ['Thorn_A', 'Thorn_B'], { face: 0 }),
    't': pf([2, 2], ['Tussock_A', 'Tussock_B'], { rotate: 'random90' }),
    'u': { size: [2, 2], pieces: ['Rushes'], rotate: 'random90', collide: false },
    'b': { size: [2, 2], pieces: ['Bracken'], rotate: 'random90', collide: false }
  };
  var PIECES = WALLS.concat(['GateFrame', 'GateShutter', 'TrailWall', 'TrailWall_B', 'TrailWall_C', 'TrailEnd', 'Hatch', 'Stand', 'Rotor',
    'Far_Turbine', 'Far_Rotor', 'Far_Farm', 'Far_Wood', 'Far_Wall', 'Backdrop_Lake', 'Sward_A', 'Sward_B', 'Flowers_A', 'Flowers_B', 'Outcrop_A',
    'Outcrop_B', 'Puddle_A', 'Puddle_B', 'Gravel', 'StoneWall_End']);
  Object.keys(SYMBOLS).forEach(function (ch) {
    var d = SYMBOLS[ch], list = d.pieces.slice();
    if (d.with) Object.keys(d.with).forEach(function (n) { list = list.concat(d.with[n]); });
    list.forEach(function (n) { if (PIECES.indexOf(n) < 0) PIECES.push(n); });
  });

  /* The access tracks (zone-local polylines, cells) and the crane hardstandings: gravel with two darker wheel ruts and a
     grass strip down the middle; level ground under them. */
  var TRACKS = [
    [[[35, 63], [35, 44], [38, 34], [44, 27], [50, 26]], [[46, 15], [40, 12], [36, 6], [35, 0]], [[35, 44], [24, 50], [12, 56]]],
    [[[35, 62], [35, 40], [40, 32], [50, 28]], [[35, 40], [34, 22], [28, 15], [12, 15]], [[34, 22], [36, 0]]]
  ];
  var PADS = [[[41, 11, 59, 28]], [[47, 19, 66, 36], [20, 14, 34, 16]]];
  function segDist(px, pz, a, b) {
    var dx = b[0] - a[0], dz = b[1] - a[1], L = dx * dx + dz * dz, t = L ? Math.max(0, Math.min(1, ((px - a[0]) * dx + (pz - a[1]) * dz) / L)) : 0;
    return Math.hypot(px - a[0] - t * dx, pz - a[1] - t * dz);
  }
  function trackDist(c, r, zi) {
    var d = 1e9;
    (TRACKS[Math.min(zi, 1)] || []).forEach(function (P) { for (var i = 1; i < P.length; i++) d = Math.min(d, segDist(c, r, P[i - 1], P[i])); });
    return d;
  }
  function onPad(c, r, zi) { return (PADS[Math.min(zi, 1)] || []).some(function (p) { return c >= p[0] && c <= p[2] && r >= p[1] && r <= p[3]; }); }
  function padDist(c, r, zi) {
    var d = 1e9;
    (PADS[Math.min(zi, 1)] || []).forEach(function (p) { d = Math.min(d, Math.hypot(Math.max(p[0] - c, 0, c - p[2]), Math.max(p[1] - r, 0, r - p[3]))); });
    return d;
  }
  function sm(t) { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); }
  function terrainHeight(c, r, zi) {
    var n = 0.5 + 0.3 * Math.sin(c * 0.19 + r * 0.13 + zi * 1.7) + 0.2 * Math.sin(c * 0.41 - r * 0.29 + zi);
    var swell = 0.5 * sm((Math.sin(c * 0.07 + r * 0.05 + zi * 2.2) + 0.2) * 1.2);
    return (0.15 + 0.75 * n + swell) * sm((trackDist(c, r, zi) - 2.2) / 6.5) * sm(padDist(c, r, zi) / 6.5);
  }
  function terrainPaint(c, r, zi) {
    var d = trackDist(c, r, zi);
    if (d < 2.2) {
      var rut = Math.abs(d - 0.75) < 0.28;
      return rut ? ['#7F7565', 0.85] : (d < 0.35 ? ['#8BA052', 0.55] : ['#A0927B', 0.8]);
    }
    if (onPad(c, r, zi)) return ['#A39782', 0.72 + 0.1 * Math.sin(c * 1.7 + r * 2.3)];
    if (d < 3.2) return ['#8E7D5E', 0.35];                                                  // trodden verge
    var v = Math.sin(c * 0.29 + r * 0.17 + zi) + Math.sin(c * 0.11 - r * 0.37);
    if (v > 1.25) return ['#C4B45D', 0.45];                                                  // bleached moor grass
    if (v < -1.35) return ['#5C6D39', 0.4];                                                  // rushy hollows
    if (Math.sin(c * 0.53 - r * 0.21) * Math.sin(r * 0.47 + c * 0.09) > 0.6) return ['#A08C57', 0.35];   // dead bent
    return null;
  }

  /* The land off the ridge (the theme's own ground): level for the first 14 m past the banks (the banks' backs fall
     under it), then falling into the valleys on every side, rising again to the far ridges; patchwork fields walled
     in the valleys, moor on the tops, plantations, the reservoir in the west valley. */
  var LAKE = { x: -330, z: -140, y: -58 };
  function hOut(x, z, d, H) {
    var n1 = H.noise(x, z, 110), n2 = H.noise(x + 300, z - 200, 36), n3 = H.noise(x - 50, z + 90, 12);
    var fall = -sm((d - 10) / 160) * (75 + 30 * n1) * (1 - sm((d - 300) / 260));
    var far = sm((d - 290) / 330) * (95 + 80 * n1 + 30 * Math.sin(x * 0.0045 + 1.3) * Math.cos(z * 0.0038));
    var h = 0.6 * sm((d - 2) / 10) * (0.6 + n3) + fall + far + 6 * (n2 - 0.5) * sm((d - 40) / 80) * (1 - sm((d - 250) / 100));
    var lk = Math.hypot((x - LAKE.x) / 2.2, z - LAKE.z);
    if (lk < 90) h = Math.min(h, LAKE.y - 1 + lk * 0.02);
    // the ridge runs on north and south between and beyond the zones: the ground stays high along its spine
    var spine = Math.max(0, 1 - Math.abs(x - H.gateX) / 60) * (z < H.z1 ? 1 : 0.4);
    return h * (1 - 0.7 * spine * sm((d - 14) / 40) * (Math.abs(x - H.gateX) < 45 ? 1 : 0));
  }
  function cOut(x, z, h, slope, d, H) {
    var n = H.noise(x * 1.2, z * 1.2, 16);
    if (slope > 0.6) return n > 0.5 ? '#8C8576' : '#6E685B';                                  // gritstone edges
    if (h < -35 && h > LAKE.y + 0.5) {                                                        // walled fields in the valleys
      var fx = Math.floor((x + 1000) / 55), fz = Math.floor((z + 1000) / 38), fh = IB.Horizon.hash(fx, fz);
      var wx = ((x + 1000) % 55 + 55) % 55, wz = ((z + 1000) % 38 + 38) % 38;
      if (wx < 1.2 || wz < 1.2) return '#6F6A5C';
      return fh > 0.7 ? '#C2B460' : fh > 0.4 ? '#7FA24B' : fh > 0.15 ? '#93B058' : '#6C8F40';
    }
    if (H.noise(x * 0.7 + 40, z * 0.7, 70) > 0.62 && h < 10 && h > -60) return n > 0.5 ? '#3E5B3E' : '#344F35';   // plantations
    if (h > 25) return n > 0.55 ? '#9AA36A' : '#8A955C';                                       // the far tops
    return n > 0.62 ? '#B9AE60' : (n < 0.3 ? '#6E9443' : '#82A24D');
  }
  /* own ground builder (IB.Horizon.build's, without its floor clamp: this ground falls away below the ridge top) */
  function ground(level, H) {
    var THREE_ = (typeof window !== 'undefined' && window.THREE) || globalThis.THREE;
    var reach = 700, xs = [], zs = [], x, i, j;
    function axis(a0, a1) {
      var out = [], lo = [], hi = [], v, d = 0, s;
      for (v = a0; v <= a1 + 1e-6; v += 4) out.push(v);
      if (out[out.length - 1] < a1) out.push(a1);
      while (d < reach) { s = Math.min(36, 4 + d * 0.09); d += s; lo.push(a0 - d); hi.push(a1 + d); }
      return lo.reverse().concat(out, hi);
    }
    xs = axis(H.x0, H.x1); zs = axis(H.z0, H.z1);
    var NX = xs.length, NZ = zs.length, hf = new Float32Array(NX * NZ), g = new IB.Geo(), cache = {};
    function colr(hex) { return cache[hex] || (cache[hex] = new THREE_.Color(hex)); }
    for (j = 0; j < NZ; j++) for (i = 0; i < NX; i++) hf[j * NX + i] = H.height(xs[i], zs[j]);
    for (j = 0; j < NZ; j++) for (i = 0; i < NX; i++) {
      var ia = Math.max(0, i - 1), ib = Math.min(NX - 1, i + 1), ja = Math.max(0, j - 1), jb = Math.min(NZ - 1, j + 1);
      var gx = (hf[j * NX + ib] - hf[j * NX + ia]) / (xs[ib] - xs[ia]), gz = (hf[jb * NX + i] - hf[ja * NX + i]) / (zs[jb] - zs[ja]);
      var L = Math.sqrt(gx * gx + gz * gz + 1), h = hf[j * NX + i];
      g._vert(xs[i], h, zs[j], -gx / L, 1 / L, -gz / L, colr(cOut(xs[i], zs[j], h, 1 - 1 / L, H.dist(xs[i], zs[j]), H)));
    }
    for (j = 0; j < NZ - 1; j++) for (i = 0; i < NX - 1; i++) {
      var a = j * NX + i, b = a + 1, c = a + NX, d2 = c + 1;
      if (H.dist(xs[i], zs[j]) < -0.5 && H.dist(xs[i + 1], zs[j + 1]) < -0.5) continue;   // under the zones and trails
      if ((i + j) % 2) g.idx.push(a, c, b, b, c, d2); else g.idx.push(a, c, d2, a, d2, b);
    }
    var mesh = new THREE_.Mesh(g.build(), IB.Zones.mat);
    mesh.userData.noShadow = true;
    level.root.add(mesh);
  }
  function buildWorld(level, api) {
    var THREE_ = (typeof window !== 'undefined' && window.THREE) || globalThis.THREE, HZ = IB.Horizon;
    var R = HZ.rects(level), x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9;
    R.forEach(function (r) { x0 = Math.min(x0, r.x0); x1 = Math.max(x1, r.x1); z0 = Math.min(z0, r.z0); z1 = Math.max(z1, r.z1); });
    var H = { cx: (x0 + x1) / 2, cz: (z0 + z1) / 2, x0: x0, x1: x1, z0: z0, z1: z1, rects: R, noise: HZ.noise, hash: HZ.hash,
      gateX: level.trails && level.trails.length ? level.trails[0].x : (x0 + x1) / 2, dist: function (x, z) { return HZ.dist(R, x, z); } };
    H.height = function (x, z) { var d = HZ.dist(R, x, z); return d <= 1 ? -0.08 : hOut(x, z, d, H); };
    ground(level, H);
    var lists = {}, spin = [];
    function put(name, x, y, z, yaw, s) {
      var full = IB.themePiece(IB.THEME_DEFS.windfarm, name);
      if (!IB.Assets.geo || !IB.Assets.geo[full]) return;
      var m = new THREE_.Matrix4().compose(new THREE_.Vector3(x, y, z), new THREE_.Quaternion().setFromAxisAngle(new THREE_.Vector3(0, 1, 0), yaw || 0), new THREE_.Vector3(s || 1, s || 1, s || 1));
      var fam = IB.Assets.family[full];
      (lists[fam] || (lists[fam] = [])).push(IB.Assets.placed(full, m));
    }
    // a rotor turning on its own: a group at the hub (the turbine's yaw), the blades spun about the hub's axis
    function rotor(name, x, y, z, yaw, s, phase) {
      var full = IB.themePiece(IB.THEME_DEFS.windfarm, name);
      if (!IB.Assets.geo || !IB.Assets.geo[full] || !THREE_.Group) return;
      var grp = new THREE_.Group(), mesh = new THREE_.Mesh(IB.Assets.get(full), IB.Assets.material(full));
      grp.position.set(x, y, z); grp.rotation.y = yaw; grp.scale.set(s, s, s);
      mesh.rotation.z = phase; mesh.userData.noShadow = s < 1;
      grp.add(mesh); level.root.add(grp); spin.push({ m: mesh, w: 0.55 + 0.1 * Math.sin(phase * 3) });
    }
    var HUB = [0.0, 59.2, 3.4];   // the hub over a turbine's origin (game axes: the rotor faces +z)
    // the turbines in the zones: their rotors
    level.zones.forEach(function (Z) {
      var g = Z.grid;
      for (var r = 0; r < g.h; r++) for (var c = 0; c < g.w; c++) {
        if (g.at(c, r) !== 'T' || g.at(c - 1, r) === 'T' || g.at(c, r - 1) === 'T') continue;
        rotor('Rotor', Z.ox + c + 4 + HUB[0], HUB[1], Z.oz + r + 4 + HUB[2], 0, 1, (c * 0.37 + r) % 6.28);
      }
    });
    // the moor over the zones' turf (per zone, drawn with its zone): sward, wildflower drifts, gritstone breaking the
    // turf; gravel along the tracks and on the hardstandings, rain standing in the ruts. One mesh per zone.
    level.zones.forEach(function (Z) {
      var g = Z.grid, zi = Z.idx !== undefined ? Z.idx : level.zones.indexOf(Z), hf = Z.terrain, W = g.w + 1, L = [];
      function ty(x, z) {
        if (!hf) return 0;
        var u = Math.max(0, Math.min(g.w - 0.001, x - Z.ox)), v = Math.max(0, Math.min(g.h - 0.001, z - Z.oz)), i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j;
        return (hf[j * W + i] * (1 - a) + hf[j * W + i + 1] * a) * (1 - b) + (hf[(j + 1) * W + i] * (1 - a) + hf[(j + 1) * W + i + 1] * a) * b;
      }
      function add(name, x, z, yaw, sc) {
        var full = IB.themePiece(IB.THEME_DEFS.windfarm, name);
        if (!IB.Assets.geo || !IB.Assets.geo[full]) return;
        L.push(IB.Assets.placed(full, new THREE_.Matrix4().compose(new THREE_.Vector3(x, ty(x, z), z), new THREE_.Quaternion().setFromAxisAngle(new THREE_.Vector3(0, 1, 0), yaw), new THREE_.Vector3(sc, sc, sc))));
      }
      for (var r = 1; r < g.h - 1; r++) for (var c = 1; c < g.w - 1; c++) {
        if (g.at(c, r) !== '.') continue;
        var x = Z.ox + c + 0.5, z = Z.oz + r + 0.5, h = HZ.hash(c * 3 + zi * 101, r * 7 + 13), d = trackDist(c + 0.5, r + 0.5, zi), yaw = h * 37.7;
        if (d < 2.3) {
          if (Math.abs(d - 0.75) < 0.3 && h < 0.05) add(h < 0.025 ? 'Puddle_A' : 'Puddle_B', x, z, yaw, 0.9 + h * 6);
          else if (d > 1.5 && h < 0.16) add('Gravel', x, z, yaw, 0.9 + h * 2);
          continue;
        }
        if (onPad(c, r, zi)) { if (h < 0.08) add('Gravel', x, z, yaw, 1.0 + h * 3); continue; }
        if ((c + r) % 2) continue;    // the moor in 2 m steps
        var n = HZ.noise(x, z, 11), n2 = HZ.noise(x + 300, z - 170, 23), sc = 0.95 + 0.5 * HZ.hash(r, c);
        if (n > 0.64 && h < 0.55) add(n2 > 0.5 ? 'Flowers_A' : 'Flowers_B', x, z, yaw, sc);
        else if (n2 > 0.74 && h < 0.22) add(h < 0.11 ? 'Outcrop_A' : 'Outcrop_B', x, z, yaw, 0.9 + h * 2);
        else if (h < 0.32) add(h < 0.17 ? 'Sward_A' : 'Sward_B', x, z, yaw, sc * 1.15);
      }
      if (L.length && THREE_.Mesh) {
        var fam = IB.Assets.family[IB.themePiece(IB.THEME_DEFS.windfarm, 'Sward_A')], mm = new THREE_.Mesh(IB.Assets.merge(L), IB.Assets.mat[fam]);
        mm.userData.noShadow = true; (Z.group || level.root).add(mm);
      }
    });
    // big turbines on the slopes all round the ridge top (the ground falls away under them), their rotors turning
    var Z1 = level.zones[0], Z2 = level.zones[level.zones.length - 1];
    [[Z1.ox - 40, Z1.oz + 22], [Z1.ox + Z1.w + 44, Z1.oz + 46], [Z2.ox - 48, Z2.oz + 30], [Z2.ox + Z2.w + 38, Z2.oz + 6], [Z2.ox + 14, Z2.oz - 64]].forEach(function (p, i) {
      var gmin = 1e9;
      for (var q = 0; q < 6; q++) gmin = Math.min(gmin, H.height(p[0] + Math.cos(q) * 3.4, p[1] + Math.sin(q) * 3.4));
      put('Landmark_Turbine', p[0], gmin + 0.08, p[1], 0, 1);
      rotor('Rotor', p[0] + HUB[0], gmin + 0.08 + HUB[1], p[1] + HUB[2], 0, 1, i * 1.9 + 0.4);
      for (var q2 = 0; q2 < 3; q2++) put('Gravel', p[0] - 3 + q2 * 3, H.height(p[0] - 3 + q2 * 3, p[1] + 5.5) - 0.05, p[1] + 5.5, q2, 1.3);
    });
    // field walls running off the ridge across the moor (4 m stretches on the ground)
    [[Z1.ox - 6, Z1.oz + 40, Math.PI * 1.02, 46], [Z1.ox + Z1.w + 5, Z1.oz + 14, 0.05, 40], [Z2.ox - 6, Z2.oz + 12, Math.PI * 0.97, 52],
      [Z2.ox + Z2.w + 5, Z2.oz + 40, -0.08, 44], [Z1.ox + 18, Z1.oz + Z1.h + 6, Math.PI / 2 + 0.06, 30]].forEach(function (Wl) {
      var dx = Math.cos(Wl[2]), dz = Math.sin(Wl[2]), yaw = -Wl[2];
      for (var t = 0; t < Wl[3]; t += 3.9) {
        var wx = Wl[0] + dx * t, wz = Wl[1] + dz * t;
        put('Far_Wall', wx, H.height(wx, wz) - 0.08, wz, yaw, 1);
      }
    });
    // the other turbines: rows along the ridge north and south and along the far ridges, each on the ground
    var far = [], k;
    for (k = 0; k < 7; k++) far.push([H.gateX + (k % 2 ? 60 : -55) + 8 * Math.sin(k), z0 - 120 - k * 110]);
    for (k = 0; k < 4; k++) far.push([H.gateX + (k % 2 ? 70 : -70), z1 + 140 + k * 120]);
    for (k = 0; k < 9; k++) far.push([x1 + 240 + 30 * Math.sin(k * 1.3), z0 - 260 + k * 85]);
    for (k = 0; k < 8; k++) far.push([x0 - 260 - 40 * Math.cos(k), z0 - 200 + k * 95]);
    far.forEach(function (p, i) {
      var gy = H.height(p[0], p[1]), near = Math.hypot(p[0] - H.cx, p[1] - H.cz) < 420 && i < 6;   // a few far rotors turn (each its own draw call)
      put('Far_Turbine', p[0], gy, p[1], 0, 1);
      if (near) rotor('Far_Rotor', p[0], gy + 59.0, p[1] + 3.0, 0, 1, i * 1.7);
      else put('Far_Rotor', p[0], gy + 59.0, p[1] + 3.0, 0, 1);
    });
    // the far land (the hills are the ground's own): farms, plantations, the reservoir
    [[x0 - 180, z0 + 90], [x1 + 200, z1 - 20], [x1 + 160, z0 - 160], [x0 - 220, z1 + 120]].forEach(function (p, i) { put('Far_Farm', p[0], H.height(p[0], p[1]) - 0.5, p[1], i * 1.3, 1); });
    for (k = 0; k < 10; k++) {
      var ax = H.cx + Math.cos(k * 0.63) * (260 + 60 * (k % 3)), az = H.cz + Math.sin(k * 0.63) * (230 + 50 * (k % 2));
      if (Math.hypot((ax - LAKE.x) / 2.2, az - LAKE.z) < 95) continue;
      put('Far_Wood', ax, H.height(ax, az) - 1.5, az, k * 0.9, 1.0 + 0.3 * (k % 2));
    }
    put('Backdrop_Lake', LAKE.x, LAKE.y, LAKE.z, 0, 1);
    // the near moor beyond the banks: tussocks, tors, thorns, boulders in drifts (on the ground's real height)
    for (k = 0; k < 200; k++) {
      var t = HZ.hash(k, 3), side = Math.floor(HZ.hash(k, 5) * 4), dd = 4 + 30 * HZ.hash(k, 7) * HZ.hash(k, 9);
      var px = side < 2 ? x0 + (x1 - x0) * t : (side === 2 ? x0 - dd : x1 + dd), pz = side < 2 ? (side ? z1 + dd : z0 - dd) : z0 + (z1 - z0) * t;
      if (H.dist(px, pz) < 3.5) continue;
      var pick = ['Tussock_A', 'Sward_A', 'Tussock_B', 'Flowers_A', 'Boulders', 'Sward_B', 'Thorn_A', 'Outcrop_A', 'Tor_B', 'Sward_A', 'Flowers_B', 'Tussock_A',
        'Thorn_B', 'Outcrop_B', 'Tor_A', 'Sward_B'][Math.floor(HZ.hash(k, 11) * 16)];
      put(pick, px, H.height(px, pz) - 0.05, pz, HZ.hash(k, 13) * 6.28, 0.9 + 0.5 * HZ.hash(k, 17));
    }
    Object.keys(lists).forEach(function (fam) {
      var mesh = new THREE_.Mesh(IB.Assets.merge(lists[fam]), IB.Assets.mat[fam]);
      mesh.userData.noShadow = true; level.root.add(mesh);
    });
    api.tick(function (dt) { for (var i = 0; i < spin.length; i++) spin[i].m.rotation.z -= (dt || 0.016) * spin[i].w; });
    return H;
  }

  IB.registerTheme({
    id: 'windfarm', name: 'Wind Farm Ridge', family: 'kit-windfarm', prefix: 'KIT_WINDFARM_',
    palette: ['#EEF0EF', '#7FA14A', '#C4B45D', '#3F7A55'],
    // a breezy spring day: a deep blue sky with big clouds driving over, a clear horizon, a high bright sun
    env: {
      sky: ['#4A86C8', '#D8E5EC'], fog: { color: '#D3E0E8', near: 180, far: 1400, tierScale: true }, sun: [0.5, 0.68, 0.38], sunColor: '#FFF6E6',
      far: 1700, clouds: { y: [80, 120], count: 7, scale: [2.2, 3.4], lanes: [70, 260], span: 900, speed: 1.4 }, ceiling: null
    },
    floor: { color: '#82A24D', trail: '#A0927B', outside: '#82A24D', lines: [] },
    terrain: { height: terrainHeight, paint: terrainPaint, flat: 'TLXMBQCdgKNFfRroHwYjp', ramp: [1, 4], low: '#7DA04A', high: '#93AE58', patch: '#8DAA52', top: 1.4 },
    wall: { height: 1.2, roof: '#82A24D', facing: 'open', choose: chooseWall, cols: true },
    symbols: SYMBOLS,
    gate: { frame: 'GateFrame', shutter: 'GateShutter', height: 3.4, shutterHeight: 1.35 },
    // the cutting through the ridge between the zones: turf over gritstone beds, a wire fence on top, waymarks
    trail: { wall: 'TrailWall', height: 2.4, variants: ['TrailWall', 'TrailWall_B', 'TrailWall', 'TrailWall_C'], end: 'TrailEnd' },
    hatch: 'Hatch', stand: 'Stand',
    backdrop: { build: buildWorld },
    budget: { prop: 8000, landmark: 9500, total: 100000 },
    allPieces: function () { return PIECES.slice(); },
    borrowed: function () { return []; },
    levels: {
      windfarm: {
        name: 'Wind Farm Ridge',
        intro: 'Robots have overrun the wind farm on Ardlow Ridge. Clear the turbine pad (the blade, the tower sections and the tors are your cover), then take the control station.',
        zones: [
          { map: 'windfarm_1', label: 'The turbine pad', waves: [
            [['crawler', 24], ['gunner', 12], ['drone', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 15], ['drone', 6], ['gunner', 10], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['drone', 6], ['soldier', 8], ['blader', 6]]] },
          { map: 'windfarm_2', label: 'The control station', waves: [
              [['crawler', 18], ['gunner', 10], ['drone', 5], ['soldier', 6]],
              [['crawler', 16], ['drone', 7], ['gunner', 9], ['soldier', 7], ['blader', 5]],
              [['crawler', 16], ['gunner', 10], ['bomber', 2], ['soldier', 7], ['blader', 5]],
              [['crawler', 15], ['drone', 7], ['gunner', 9], ['soldier', 7], ['blader', 5]],
              [['crawler', 17], ['gunner', 10], ['bomber', 2], ['drone', 3], ['soldier', 6], ['blader', 6]]] }
        ]
      }
    }
  });
})(typeof window !== 'undefined' ? (window.IB = window.IB || {}) : (globalThis.IB = globalThis.IB || {}));
