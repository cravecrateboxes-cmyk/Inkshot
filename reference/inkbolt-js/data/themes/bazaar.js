/* Theme: Desert Bazaar Town (kit-bazaar) -- map 66: the spice souk and the minaret square of an old walled oasis town
   at the edge of the desert, late morning, taken by the robots. Not the red canyon of the mesa and not the frontier's
   timber: ochre, rose and whitewashed plaster, cobalt and teal zellige, cedar and brass, saffron, madder and indigo
   cloth over the stalls, palms and the dunes beyond the town wall. Two zones:
   1 The spice souk (72 x 64 m): the houses round the square (plaster facades with horseshoe doors, shuttered and barred
     windows, lattice oriels, arched shop fronts with their goods, stepped merlons; a house is 1, 3, 4 or 5 m wide and
     each comes in two or three house colours), alleys leaving west and south, the town wall's walkway along the east
     side looking out over the palm grove and the dunes. The sabil (landmark: the octagonal fountain pavilion on its
     stepped plinth, horseshoe arcades, the green-tiled roof), two double rows of stalls facing each other across their
     lanes (spices, rugs, pierced lanterns, pottery, textiles under striped awnings that throw coloured shade), a
     merchant's house whose outside stair climbs to its roof terrace (3.2 m) and on to the roof room's roof (5.8 m),
     the tea stall, palms in tiled planters, carts, jars and crates in clusters, a market truck.
   2 The minaret square (72 x 62 m): the minaret (landmark: the 31 m tiled tower over the mosque's portal, its
     forecourt), a second merchant's house with the two roofs to climb, the well, the café, stall rows, alleys leaving
     west and north, the wall's walkway along the east side.
   The covered souk between the squares (reed mats on palm joists, shop cells, lanterns) is the trail. Water only where
   it is water: the sabil's basins and troughs, the niches' taps, the well's trough ('water'). Built by
   blender/fam_kit_bazaar.py (bz_town.py, bz_souk.py on nm_kit.py / nm58_kit.py / nm66_kit.py); zone layouts by
   tools/bazaar_zones.py.

   Floor plan (1 cell = 1 m; prefab sizes [x, z] as modelled):
     # the ring: the east column the town wall (Rampart_A / _B / _C, a three-cell wall tower Rampart_TowerL / M / R),
       every other side the houses (House_<T><i>: slice i of house type A 4 m, C 5 m, D 3 m, P a 1 m pier; the runs are
       filled with whole houses, each in one of its colours), Corner_House where two house rows meet, Corner_Tower
       where the houses meet the town wall
     Z an alley mouth (crates, jars and sacks across it, solid to 1.6 m; the alley runs on: Backdrop_Alley)
     F the sabil [10, 10] (landmark, zone 1)   M the minaret [8, 8] (landmark, zone 2, with its top)
     R the merchant's house [12, 8] (walkable stairs and roofs)   A B L O X stalls facing south [4, 3] (spices, rugs,
     lanterns, pottery, textiles), 1 2 3 4 5 the same facing north   T the tea stall [4, 4]   K hand cart [3, 2]
     V market truck [2, 5]   J water jars [2, 2]   C crates [2, 2]   p palm in a tiled planter [2, 2]   W the well
     [3, 3]   N rugs on a line [4, 1]   k moped [1, 2]
   "@layer 0" (walked over, no collision): r a rug laid out for sale [3, 2]   q a terracotta paving square with a zellige
   rosette [6, 6]
   The ground pass (backdrop.build, kit-bazaarfar): packed, rutted sand along the ways, straw in drifts round the stalls
   and carts, old flagstones surfacing, rugs drying by the rug lines. */
(function (IB) {
  'use strict';
  var HALF = Math.PI / 2;
  var WALLISH = '#GEZ';
  function solidAt(g, c, r) { return WALLISH.indexOf(g.at(c, r)) >= 0; }
  function gateDist(grid, c, r) {
    if (r !== 0 && r !== grid.h - 1) return 99;
    var ch = r === 0 ? 'G' : 'E', a = -1, b = -1;
    for (var x = 0; x < grid.w; x++) if (grid.at(x, r) === ch) { if (a < 0) a = x; b = x; }
    return a < 0 ? 99 : Math.abs(c + 0.5 - (a + b + 1) / 2);
  }
  function faceAt(g, c, r) {
    var oS = !solidAt(g, c, r + 1), oN = !solidAt(g, c, r - 1), oE = !solidAt(g, c + 1, r), oW = !solidAt(g, c - 1, r);
    var n = oS + oN + oE + oW;
    return n === 0 ? 'none' : n === 1 ? (oS ? 'S' : oN ? 'N' : oE ? 'E' : 'W') : ((oS || oN) && (oE || oW) ? 'corner' : (oS ? 'S' : 'E'));
  }
  function exposed(g, c, r) {
    for (var dr = -1; dr <= 1; dr++) for (var dc = -1; dc <= 1; dc++) if ((dc || dr) && !solidAt(g, c + dc, r + dr)) return true;
    return false;
  }
  var ALONG = { S: [1, 0], N: [-1, 0], E: [0, -1], W: [0, 1] };
  // house types: slices and colours (palette cells: plasterO 8 / OD 9, plasterW 10 / WD 11, plasterR 12 / RD 13, adobe 14 /
  // adobeD 15, glazeG 47, tileB 28, tileY 31, tileT 29)
  var WIDTH = { A: 4, C: 5, D: 3 }, ORDER = ['A', 'C', 'D', 'A', 'D', 'C'];
  var PAINTS = {
    A: [null, [[8, 10], [9, 11], [47, 28]], [[8, 12], [9, 13], [29, 31]]],
    C: [null, [[12, 8], [13, 9], [31, 29]]],
    D: [null, [[14, 10], [15, 11]]]
  };
  function h2(a, b) { var x = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return x - Math.floor(x); }
  function cornerTurn(g, c, r) {
    var se = !solidAt(g, c + 1, r + 1), ne = !solidAt(g, c + 1, r - 1), nw = !solidAt(g, c - 1, r - 1);
    return se ? 0 : ne ? HALF : nw ? Math.PI : -HALF;
  }
  /* the plan of the ring, worked out once per zone: the east column is the town wall; every straight run of house
     cells along one wall line is filled with whole houses (no type twice in a row, a 1 m pier where a house will not
     fit), each house in one of its colours; corners and alley mouths get their own pieces */
  function plan(g) {
    if (g._bz) return g._bz;
    var P = {}, PAINT = {}, w = g.w, h = g.h;
    function key(c, r) { return c + ',' + r; }
    function isWallCol(c) { return c === w - 1; }
    function straight(c, r, f) { return g.at(c, r) === '#' && !isWallCol(c) && exposed(g, c, r) && faceAt(g, c, r) === f && gateDist(g, c, r) >= 2.6; }
    for (var r = 0; r < h; r++) for (var c = 0; c < w; c++) {
      var ch = g.at(c, r);
      if ((ch !== '#' && ch !== 'Z') || !exposed(g, c, r) || P[key(c, r)] !== undefined) continue;
      var f = faceAt(g, c, r);
      if (ch === 'Z') { P[key(c, r)] = ['Wall_Gap_A', 'Wall_Gap_B', 'Wall_Gap_C'][(c + r) % 3]; continue; }
      if (gateDist(g, c, r) < 2.6) { P[key(c, r)] = null; continue; }
      if (f === 'none' || f === 'corner') {
        P[key(c, r)] = { piece: (isWallCol(c) || isWallCol(c + 1)) ? 'Corner_Tower' : 'Corner_House', turn: cornerTurn(g, c, r) };
        continue;
      }
      if (isWallCol(c)) {      // the town wall: plain parapet, the loophole and the patched kinds, a wall tower every 16 m
        var m = r % 16;
        P[key(c, r)] = m === 7 ? 'Rampart_TowerL' : m === 8 ? 'Rampart_TowerM' : m === 9 ? 'Rampart_TowerR' : ['Rampart_A', 'Rampart_B', 'Rampart_A', 'Rampart_C'][Math.floor(h2(c, r) * 4)];
        continue;
      }
      // the run of house cells through this cell
      var A = ALONG[f], s0 = 0, s1 = 0;
      while (straight(c - A[0] * (s0 + 1), r - A[1] * (s0 + 1), f) && P[key(c - A[0] * (s0 + 1), r - A[1] * (s0 + 1))] === undefined) s0++;
      while (straight(c + A[0] * (s1 + 1), r + A[1] * (s1 + 1), f)) s1++;
      var c0 = c - A[0] * s0, r0 = r - A[1] * s0, n = s0 + s1 + 1, i = 0, prev = '', kk = Math.floor(h2(c0, r0) * 6);
      while (i < n) {
        var rem = n - i, pick = null;
        for (var t = 0; t < 6 && !pick; t++) { var T = ORDER[(kk + t) % 6]; if (WIDTH[T] <= rem && T !== prev) pick = T; }
        var wd = pick ? WIDTH[pick] : 1, pt = pick ? PAINTS[pick][Math.floor(h2(c0 + i * A[0], r0 + i * A[1] + 7) * PAINTS[pick].length)] : null;
        for (var j = 0; j < wd; j++) {
          var cc = c0 + A[0] * (i + j), rr = r0 + A[1] * (i + j);
          P[key(cc, rr)] = 'House_' + (pick || 'P') + (pick ? j : 0);
          if (pt) PAINT[key(cc, rr)] = pt;
        }
        i += wd; prev = pick || 'P'; kk++;
        if (pick && n - i > 5 && h2(c0 + i, r0 - i) < 0.35) { P[key(c0 + A[0] * i, r0 + A[1] * i)] = 'House_P0'; i++; prev = 'P'; }   // a pier between two houses
      }
    }
    g._bz = P; g._bzPaint = PAINT;
    return P;
  }
  function chooseWall(c, r, horiz, corner, hash, grid) {
    var v = plan(grid)[c + ',' + r];
    return v === undefined ? 'House_P0' : v;
  }
  function wallPaint(c, r, grid) { plan(grid); return grid._bzPaint[c + ',' + r] || null; }

  var STALL = { A: 'Stall_Spice', B: 'Stall_Rug', L: 'Stall_Lamp', O: 'Stall_Pottery', X: 'Stall_Textile' };
  // awning repaints per stall copy (fabR 33, fabI 34, fabS 35, fabG 36, fabP 38, rugR 39)
  var AWNINGS = { Stall_Spice: [33], Stall_Rug: [36], Stall_Lamp: [34], Stall_Pottery: [35], Stall_Textile: [38] };
  var SYMBOLS = {
    'F': { size: [10, 10], pieces: ['Landmark_Sabil'], face: 0, kind: 'cover' },
    'M': { size: [8, 8], pieces: ['Landmark_Minaret'], face: 0, kind: 'wall', with: { Landmark_Minaret: ['Landmark_MinaretTop'] } },
    'R': { size: [12, 8], pieces: ['MerchantHouse'], face: 0, kind: 'wall' },
    'T': { size: [4, 4], pieces: ['TeaStall'], rotate: 'random90', kind: 'cover' },
    'K': { size: [3, 2], pieces: ['Cart'], flip: true, kind: 'cover' },
    'V': { size: [2, 5], pieces: ['Truck'], flip: true, kind: 'cover', paint: { from: [59], to: [[59], [33], [27], [36]] } },
    'J': { size: [2, 2], pieces: ['Jars'], rotate: 'random90', kind: 'cover' },
    'C': { size: [2, 2], pieces: ['Crates'], rotate: 'random90', kind: 'cover' },
    'p': { size: [2, 2], pieces: ['Palm_A', 'Palm_B'], rotate: 'random90', kind: 'cover' },
    'W': { size: [3, 3], pieces: ['Well'], rotate: 'random90', kind: 'cover' },
    'N': { size: [4, 1], pieces: ['RugLine'], flip: true, kind: 'cover' },
    'k': { size: [1, 2], pieces: ['Scooter'], flip: true, kind: 'cover', paint: { from: [59], to: [[59], [33], [35]] } },
    'r': { size: [3, 2], pieces: ['Rug_A'], rotate: 'random90', collide: false, paint: { from: [39, 40], to: [[39, 40], [40, 39], [33, 37], [34, 35]] } },
    'q': { size: [6, 6], pieces: ['Paving'], face: 0, collide: false },
    'f': { size: [2, 2], pieces: ['Flags_A', 'Flags_B', 'Flags_C'], rotate: 'random90', collide: false },
    'U': { size: [3, 3], pieces: ['Parasol_A', 'Parasol_B'], rotate: 'random90', kind: 'cover', paint: { from: [33, 37], to: [[33, 37], [36, 37], [38, 35], [34, 37]] } }
  };
  Object.keys(STALL).forEach(function (ch, i) {
    var p = STALL[ch], paint = { from: AWNINGS[p], to: [AWNINGS[p], [33], [34], [35], [36], [39]] };
    SYMBOLS[ch] = { size: [4, 3], pieces: [p], face: 0, kind: 'cover', paint: paint };
    SYMBOLS['12345'[i]] = { size: [4, 3], pieces: [p], face: Math.PI, kind: 'cover', paint: paint };
  });
  var WALLS = ['House_A0', 'House_A1', 'House_A2', 'House_A3', 'House_C0', 'House_C1', 'House_C2', 'House_C3', 'House_C4', 'House_D0', 'House_D1', 'House_D2',
    'House_P0', 'Corner_House', 'Corner_Tower', 'Rampart_A', 'Rampart_B', 'Rampart_C', 'Rampart_TowerL', 'Rampart_TowerM', 'Rampart_TowerR', 'Wall_Gap_A',
    'Wall_Gap_B', 'Wall_Gap_C'];
  var PIECES = WALLS.concat(['GateFrame', 'GateShutter', 'TrailWall', 'TrailWall_Door', 'TrailWall_Rug', 'Hatch', 'Stand', 'Backdrop_Alley', 'Backdrop_TownA',
    'Backdrop_TownB', 'Backdrop_Dome', 'Backdrop_Kasbah', 'Backdrop_Rampart', 'Backdrop_Palms', 'Backdrop_Dune', 'Backdrop_Jebel']);
  Object.keys(SYMBOLS).forEach(function (ch) {
    var d = SYMBOLS[ch], list = d.pieces.slice();
    if (d.with) Object.keys(d.with).forEach(function (n) { list = list.concat(d.with[n]); });
    list.forEach(function (n) { if (PIECES.indexOf(n) < 0) PIECES.push(n); });
  });

  // the squares' ground: packed earth with low swells, level round every set piece; a worn way along the gates'
  // axis, flagged ground by the landmarks, darker trodden earth in the stall lanes, sand drifted against the walls
  function sm(t) { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); }
  function hgt(c, r, zi) {
    // level under the flagged streets (the gates' axis, the way across each square)
    var rc = zi === 0 ? 30.5 : 14.5, lv = Math.min(sm((Math.abs(c - 36) - 3.5) / 3), sm((Math.abs(r - rc) - 1.5) / 3));
    return lv * Math.max(0, 0.12 + 0.1 * Math.sin(c * 0.23 + zi * 1.3) * Math.cos(r * 0.19 + zi) + 0.06 * Math.sin(r * 0.37 + c * 0.11));
  }
  function paint(c, r, zi, g) {
    var dc = Math.abs(c - 35.5 - 1.3 * Math.sin(r * 0.15)), p = dc < 1.6 ? 0.55 : dc < 2.6 ? 0.25 : 0;
    if (p) return ['#E6D0A6', p];
    for (var dr = -2; dr <= 2; dr++) for (var dd = -2; dd <= 2; dd++) { var q = g.at(c + dd, r + dr); if (q === 'F' || q === 'M' || q === 'W') return ['#CDBFA8', 0.55]; }
    for (dr = -1; dr <= 1; dr++) for (dd = -1; dd <= 1; dd++) if ('ABLOX12345'.indexOf(g.at(c + dd, r + dr)) >= 0) return ['#B4936A', 0.4];
    var e = Math.min(c, r, g.w - 1 - c, g.h - 1 - r);
    if (e < 2) return ['#E3C896', 0.45];
    var n = Math.sin(c * 0.41 + r * 0.13) + Math.sin(c * 0.17 - r * 0.33 + zi * 2.0);
    if (n > 1.1) return ['#C3A275', 0.35];
    if (n < -1.15) return ['#E0C79B', 0.35];
    return null;
  }

  /* only the zones the player can see are drawn (zones.js keeps the current zone and both neighbours drawn): a zone
     shows while the player stands in it, or within 26 m of it and looking its way (never behind the player) */
  function soloZones(level) {
    var G = IB.Game;
    if (!G || G.level !== level || !G.player) return;
    var p = G.player, fz = -Math.cos(p.yaw || 0), Zs = level.zones;
    for (var i = 0; i < Zs.length; i++) {
      var z = Zs[i], top = z.oz, bot = z.oz + z.h, d, vis;
      if (p.z >= top && p.z <= bot) vis = true;
      else if (p.z < top) { d = top - p.z; vis = d < 26 && fz > -0.2; }
      else { d = p.z - bot; vis = d < 26 && fz < 0.2; }
      z.group.visible = vis;
    }
  }
  /* the squares' ground (walked over, no collision): the sand packed hard and rutted along the ways between the
     gates and across the squares, straw and chaff dropped in drifts round the stalls, the carts and the crates, old
     flagstones surfacing in patches of the open sand, rugs laid out drying by the rug lines; laid in drifts from two
     slow noise fields, never one by one */
  var KF = 'KIT_BAZAARFAR_';
  function groundPass(level, api) {
    function hv(a, b) { var h = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return h - Math.floor(h); }
    level.zones.forEach(function (Z, zi) {
      var g = Z.grid, L = (g.layers || [])[0];
      function free(c, r) { return g.at(c, r) === '.' && (!L || L.at(c, r) === '.'); }
      function near(c, r, set, d) { for (var dr = -d; dr <= d; dr++) for (var dc = -d; dc <= d; dc++) if (set.indexOf(g.at(c + dc, r + dr)) >= 0) return true; return false; }
      function flagged(c, r) { return L && L.at(c, r) === 'f'; }
      var worn = [], taken = {};
      function claim(c0, r0, w, h) {   // the flat pieces never overlap one another
        var r, c;
        for (r = r0; r < r0 + h; r++) for (c = c0; c < c0 + w; c++) if (taken[c + ',' + r]) return false;
        for (r = r0; r < r0 + h; r++) for (c = c0; c < c0 + w; c++) taken[c + ',' + r] = 1;
        return true;
      }
      function wornAt(x, z) {     // the worn patches never overlap one another (4.4 m apart at least)
        for (var i = 0; i < worn.length; i++) if (Math.abs(worn[i][0] - x) < 4.4 && Math.abs(worn[i][1] - z) < 4.4) return false;
        worn.push([x, z]); return true;
      }
      for (var r = 2; r < g.h - 2; r += 2) for (var c = 2; c < g.w - 2; c += 2) {
        if (!free(c, r) || !free(c + 1, r) || !free(c, r + 1) || near(c, r, 'SahPGE', 1)) continue;
        var x = Z.ox + c + 1, z = Z.oz + r + 1, h = hv(c * 3 + zi * 37, r * 5 + 11), yaw = h * 40, lift = ((c / 2 + r / 2) % 3) * 0.009;
        var n1 = 0.5 + 0.5 * Math.sin(x * 0.23 + zi) * Math.cos(z * 0.19 - 0.6), n2 = 0.5 + 0.5 * Math.sin(x * 0.13 - z * 0.29 + 1.7 + zi);
        var byFlags = (flagged(c - 2, r) || flagged(c + 3, r) || flagged(c, r - 2) || flagged(c, r + 3)) && !flagged(c, r);
        if (byFlags && h < 0.55) { if (wornAt(x, z)) api.add(KF + (h < 0.27 ? 'Worn_A' : 'Worn_B'), x, lift, z, flagged(c - 2, r) || flagged(c + 3, r) ? HALF : 0, 1); continue; }
        if (near(c, r, 'ABLOX12345TKCJVU', 2)) { if (n1 > 0.45 && h < 0.28) api.add(KF + (h < 0.14 ? 'Straw_A' : 'Straw_B'), x, lift, z, yaw, 0.9 + h * 0.5); continue; }
        if (near(c, r, 'N', 3)) { if (h < 0.3 && claim(c - 1, r - 1, 4, 4)) api.add('Rug_A', x, 0.004 + lift, z, Math.round(h * 8) * HALF, 1); continue; }
        if (n2 > 0.66 && h < 0.42 && claim(c, r, 2, 2)) api.add(h < 0.2 ? 'Flags_C' : 'Flags_B', x, lift, z, Math.round(h * 9) * HALF, 1);
        else if (n1 > 0.8 && h < 0.15) api.add(KF + 'Straw_B', x, lift, z, yaw, 0.8);
        else if (n2 < 0.3 && h < 0.4 && wornAt(x, z)) api.add(KF + (h < 0.2 ? 'Worn_A' : 'Worn_B'), x, lift, z, yaw, 0.9);
      }
    });
  }
  /* the town round the squares and the land beyond the wall (zones.js backdrop.build): an alley running on from
     every alley mouth; blocks of houses, domes and a second minaret on the town's slope to the west, north and south,
     the kasbah on its hill far west; the town wall running on past the squares; east of the wall the ground falls
     nine metres to the palm grove, then sand rising into dunes; the jebel all round on the horizon (IB.Horizon) */
  function town(level, api) {
    groundPass(level, api);
    var Z0 = level.zones[0], ZL = level.zones[level.zones.length - 1], alleys = [];
    level.zones.forEach(function (z) {
      var g = z.grid;
      ['N', 'S', 'W'].forEach(function (side) {
        var n = side === 'W' ? g.h : g.w, run = 0;
        for (var i = 0; i <= n; i++) {
          var c = side === 'W' ? 0 : i, r = side === 'N' ? 0 : side === 'S' ? g.h - 1 : i;
          if (i < n && g.at(c, r) === 'Z') { run++; continue; }
          if (run) {
            var m = i - run / 2, x, zz, yaw;
            if (side === 'N') { x = z.ox + m; zz = z.oz + 0.5; yaw = 0; }
            else if (side === 'S') { x = z.ox + m; zz = z.oz + g.h - 0.5; yaw = Math.PI; }
            else { x = z.ox + 0.5; zz = z.oz + m; yaw = HALF; }
            api.add('Backdrop_Alley', x, 0, zz, yaw, 1);
            alleys.push({ x: x, z: zz, side: side });
          }
          run = 0;
        }
      });
    });
    // the town wall runs on between the squares and past both ends
    var xw = Z0.ox + Z0.w - 0.5;
    for (var i = 1; i < level.zones.length; i++) {
      var A = level.zones[i - 1], B = level.zones[i];
      for (var zz = B.oz + B.h + 6; zz < A.oz; zz += 12) api.add('Backdrop_Rampart', xw, 0, zz, -HALF, 1);
    }
    api.add('Backdrop_Rampart', xw, 0, Z0.oz + Z0.h + 6, -HALF, 1); api.add('Backdrop_Rampart', xw, 0, Z0.oz + Z0.h + 18, -HALF, 1);
    api.add('Backdrop_Rampart', xw, 0, ZL.oz - 6, -HALF, 1); api.add('Backdrop_Rampart', xw, 0, ZL.oz - 18, -HALF, 1);
    function inAlley(x, z) {
      for (var k = 0; k < alleys.length; k++) {
        var a = alleys[k];
        if (a.side === 'W' && x < a.x + 2 && x > a.x - 48 && Math.abs(z - a.z) < 6.5) return true;
        if (a.side === 'N' && z < a.z + 2 && z > a.z - 48 && Math.abs(x - a.x) < 6.5) return true;
        if (a.side === 'S' && z > a.z - 2 && z < a.z + 48 && Math.abs(x - a.x) < 6.5) return true;
      }
      return false;
    }
    function hOut(x, z, d, H) {
      var e = x - H.x1;
      if (e > -0.01) {
        var dunes = 32 * sm((e - 70) / 170) * (0.55 + 0.45 * H.noise(x, z, 70)) + 12 * sm((e - 160) / 60) * H.noise(x + 300, z, 35);
        return -9.6 * sm(e / 3.5) + 1.4 * (H.noise(x, z, 16) - 0.5) * sm(e / 25) + dunes;
      }
      var wv = Math.max(0, H.x0 - x);
      return 0.5 * sm(d / 25) * H.noise(x, z, 22) + 9 * sm((wv - 30) / 150) + 16 * sm((wv - 150) / 70) + 3 * sm((d - 40) / 120) * H.noise(x, z, 90);
    }
    function cOut(x, z, h, slope, d, H) {
      var n = H.noise(x * 1.2, z * 1.2, 14), e = x - H.x1;
      if (e > -0.01) {
        if (h < -6 && e < 75) return n > 0.55 ? '#6E8440' : n < 0.35 ? '#8A8A4C' : '#7C8A46';      // the palm grove's floor
        if (slope > 0.35) return n > 0.5 ? '#D4B07A' : '#C99F6A';
        return n > 0.6 ? '#EBD2A2' : n < 0.3 ? '#DDBE88' : '#E5C894';
      }
      if (slope > 0.4) return '#B9976B';
      return n > 0.62 ? '#D2B68C' : n < 0.32 ? '#C1A47A' : '#CBAE84';
    }
    IB.Horizon.build(level, api, {
      theme: IB.THEME_DEFS.bazaar, height: hOut, color: cOut, reach: 320, step: [4, 22], margin: 0.3, min: -10,
      bands: [
        { pieces: ['Backdrop_TownA', 'Backdrop_TownB'], dist: [7, 14], every: 31, scale: [1.0, 1.0], sides: 'NSW', sink: 0.1, clear: 2, keep: function (x, z) { return !inAlley(x, z); } },
        { pieces: ['Backdrop_TownB', 'Backdrop_TownA', 'Backdrop_Palms'], dist: [36, 62], every: 34, scale: [1.0, 1.2], sides: 'NSW', sink: 0.3, clear: 20, keep: function (x, z) { return !inAlley(x, z); } },
        { pieces: ['Backdrop_Dome', 'Backdrop_TownA'], dist: [75, 120], every: 70, scale: [1.0, 1.25], sides: 'NW', sink: 0.5, clear: 40 },
        { pieces: ['Backdrop_Kasbah'], dist: [160, 190], every: 260, scale: [1.0, 1.2], sides: 'W', sink: 1.0, clear: 80 },
        { pieces: ['Backdrop_Palms'], dist: [5, 55], every: 7, scale: [0.85, 1.35], sides: 'E', yaw: 'random', sink: 0.1, clear: 4, shadow: false },
        { pieces: ['Backdrop_Palms'], dist: [55, 110], every: 15, scale: [0.9, 1.3], sides: 'E', yaw: 'random', sink: 0.1, clear: 30 },
        { pieces: ['Backdrop_Dune'], dist: [130, 210], every: 75, scale: [1.0, 1.6], sides: 'ENS', sink: 1.5, clear: 60, keep: function (x) { return x > Z0.ox + Z0.w + 40; } },
        { pieces: ['Backdrop_Jebel'], dist: [235, 300], every: 130, scale: [1.2, 1.8], sink: 2.0, clear: 120 }
      ]
    });
    api.tick(function () { soloZones(level); });
  }

  IB.registerTheme({
    id: 'bazaar', families: ['kit-bazaarfar'], name: 'Desert Bazaar Town', family: 'kit-bazaar', prefix: 'KIT_BAZAAR_',
    palette: ['#DDAA6E', '#2456A8', '#E6A31B', '#B9302A'],
    // late morning: a deep clear blue overhead going pale and warm at the horizon, the sun high in the south-east
    env: {
      sky: ['#3F7FC6', '#F0DCB6'], fog: { color: '#F0DCB6', near: 120, far: 760, tierScale: true }, sun: [0.38, 0.82, 0.42], sunColor: '#FFF1D8',
      far: 900, clouds: { y: [80, 110], count: 3, scale: [1.4, 2.2], lanes: [80, 130] }, ceiling: null
    },
    floor: { color: '#D8BA88', trail: '#C8AE84', outside: '#D8BA88' },
    terrain: { height: hgt, paint: paint, flat: 'FMRTKVJCpWNkUABLOX12345Z', ramp: [1, 4], low: '#D6B886', high: '#CFAE7C', patch: '#DCC196', top: 0.5 },
    wall: { height: 1.3, roof: '#C3925F', facing: 'open', choose: chooseWall, paint: wallPaint, cols: true, passage: { ch: 'Z', solid: [[0, 1.6]] } },
    symbols: SYMBOLS,
    gate: { frame: 'GateFrame', shutter: 'GateShutter', height: 3.3, shutterHeight: 3.05 },
    // the covered souk between the squares: shop cells, doors and hung rugs under reed mats on palm joists
    trail: { wall: 'TrailWall', height: 3.6, end: 'TrailWall_Door', variants: ['TrailWall', 'TrailWall_Door', 'TrailWall', 'TrailWall_Rug'] },
    hatch: 'Hatch', stand: 'Stand',
    backdrop: { build: town },
    // the merchant's house (two storeys, two stairs, its roof terraces) is the biggest prop
    budget: { prop: 4500, landmark: 7000, total: 90000 },
    allPieces: function () { return PIECES.slice(); },
    borrowed: function () { return [KF + 'Straw_A', KF + 'Straw_B', KF + 'Worn_A', KF + 'Worn_B']; },
    levels: {
      bazaar: {
        name: 'Desert Bazaar Town',
        intro: 'Robots hold the old oasis town. Fight through the spice souk round the sabil (the merchant\'s stair climbs to the roofs), walk the covered souk, then take the minaret square: its roofs and the town wall look out over the desert.',
        zones: [
          { map: 'bazaar_1', label: 'The spice souk', waves: [
            [['crawler', 24], ['gunner', 12], ['drone', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 15], ['drone', 6], ['gunner', 10], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['drone', 6], ['soldier', 8], ['blader', 6]]] },
          { map: 'bazaar_2', label: 'The minaret square', waves: [
            [['crawler', 18], ['gunner', 10], ['drone', 5], ['soldier', 6]],
            [['crawler', 16], ['drone', 7], ['gunner', 9], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['soldier', 7], ['blader', 5]],
            [['crawler', 18], ['drone', 7], ['gunner', 9], ['soldier', 8], ['blader', 5]],
            [['crawler', 20], ['gunner', 10], ['bomber', 2], ['drone', 3], ['soldier', 6], ['blader', 6]]] }
        ]
      }
    }
  });
})(typeof window !== 'undefined' ? (window.IB = window.IB || {}) : (globalThis.IB = globalThis.IB || {}));
