/* Theme: Luxury Uptown Plaza (kit-uptown) -- map 60: the grand square of a luxury quarter late in the afternoon,
   taken by the robots. Not Small City, City 2, Downtown or the high-rise: cream limestone and white marble, gilt and
   bronze, emerald, navy and burgundy shopfronts, slate mansards, glass towers rising beyond. Two zones:
   1 Place Aurelia (72 x 64 m): Beaux-Arts blocks round the square (a rusticated ground floor of boutiques, the café,
     the bank and office entrances; two floors of tall windows with their balconies, pediments and keystones; the
     cornice and the mansard with dormers and chimneys), blocks jutting in at two corners, side streets leaving west,
     east and south and running on between more blocks to domes and towers. The grand fountain on the gates' axis
     (landmark: the stepped plinth, the great basin, four bronze sea horses spouting, the tiered shells, the gilded
     armillary sphere), the raised café terrace (1.2 m, walkable), café tables before the blocks, the flower kiosk,
     the advertising column, planters, lamps, benches, hedges, sculpture, parked cars.
   2 The Galerie court (72 x 62 m): the Galleria's entrance on the east side (landmark: the grand stair up to its
     terrace at 1.8 m, walkable; the triumphal arch with paired columns, winged reliefs, the name and the clock; the
     glass and iron vault running away behind it), the fashion pavilion, a second raised terrace, a block jutting in
     at the south-east, side streets leaving west and north, sculpture, cafés, kiosks, planters, lamps, hedges.
   The path between the squares is the Passage des Lumieres (shopfronts, an open iron vault overhead).
   Water only where it is water: the fountain's basins ('water'). Built by blender/fam_kit_uptown.py (upt_city.py,
   upt_plaza.py on nm_kit.py / nm58_kit.py); zone layouts by tools/uptown_zones.py.

   Floor plan (1 cell = 1 m; prefab sizes [x, z] as modelled):
     # the blocks round the square: each exposed cell gets a ground-floor module and an upper-floors module stacked
       in it (the wall chooser): boutique bays 5 m wide (Bay_Jewel / _Bags / _Cafe / _Bank / _Office under Upper_Bay;
       a bay before café tables is the café), 1 m fillers (Wall_Pier / _Door / _Lamp under Upper_Pier), the stops
       beside an inner corner (Wall_Stop_L / _R under Upper_Stop_L / _R), Corner_In (inner corners), Corner_Out
       (outer corners, and the blocks' ends at a side street, turned to return toward it)
     Z a side street's mouth (bollards, planters; solid to the wall's height; the street runs on: Backdrop_Street)
     F the grand fountain [13, 13] (landmark, zone 1)   V the Galleria's entrance [14, 8] (landmark, zone 2; its back
       on the boundary: the wall cells behind it get no module)
     T café terrace [12, 5] (walkable 1.2 m, stairs at both ends)   C café table under its parasol [4, 4]
     p planter [2, 2] (three kinds)   l candelabra lamp   K flower kiosk [3, 3]   N advertising column [3, 3]
     A parked car [2, 5] (painted in one of four colours)   b bench [2, 1]   X bronze sculpture [2, 2]
     Y marble urn [2, 2]   W fashion pavilion [8, 6]   H box hedge [4, 1]   t plane tree in its grate [2, 2] (three kinds)
     J flower parterre [6, 3]   R compass rose let into the paving [10, 10]   Q chequered paving square [6, 6] (R and Q
     are walked over: no collision) */
(function (IB) {
  'use strict';
  var WALLISH = '#GEZ';
  function solidAt(g, c, r) { return WALLISH.indexOf(g.at(c, r)) >= 0; }
  function gateDist(grid, c, r) {
    if (r !== 0 && r !== grid.h - 1) return 99;
    var ch = r === 0 ? 'G' : 'E', a = -1, b = -1;
    for (var x = 0; x < grid.w; x++) if (grid.at(x, r) === ch) { if (a < 0) a = x; b = x; }
    return a < 0 ? 99 : Math.abs(c + 0.5 - (a + b + 1) / 2);
  }
  // the engine's facing of a wall cell (zones.js buildWalls)
  function faceAt(g, c, r) {
    var oS = !solidAt(g, c, r + 1), oN = !solidAt(g, c, r - 1), oE = !solidAt(g, c + 1, r), oW = !solidAt(g, c - 1, r);
    var n = oS + oN + oE + oW;
    return n === 0 ? 'none' : n === 1 ? (oS ? 'S' : oN ? 'N' : oE ? 'E' : 'W') : ((oS || oN) && (oE || oW) ? 'corner' : (oS ? 'S' : 'E'));
  }
  function exposed(g, c, r) {
    for (var dr = -1; dr <= 1; dr++) for (var dc = -1; dc <= 1; dc++) if ((dc || dr) && !solidAt(g, c + dc, r + dr)) return true;
    return false;
  }
  // per facing: the module's local +X (along the wall) and its open side, in cells
  var ALONG = { S: [1, 0], N: [-1, 0], E: [0, -1], W: [0, 1] }, OPEN = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] };
  var HALF = Math.PI / 2;
  // cells with no module of their own: the gate tower's, and the wall behind the Galleria (its arch stands there)
  function vacant(g, c, r, f) {
    if (gateDist(g, c, r) < 2.6) return true;
    var o = OPEN[f];
    return !!o && g.at(c + o[0], r + o[1]) === 'V';
  }
  var BRANDS = ['Jewel', 'Bags', 'Bank', 'Office'];
  /* the plan of the blocks round the square, worked out once per zone: every straight run of facade along one wall
     line gets its 5 m bays centred in it (a filler at least at each end), fillers elsewhere; a run's end beside an
     inner corner is a stop, beside a street's mouth or the Galleria the block's end (Corner_Out turned to return) */
  function plan(g) {
    if (g._upt) return g._upt;
    var P = {};
    function key(c, r) { return c + ',' + r; }
    function straight(c, r, f) { return g.at(c, r) === '#' && exposed(g, c, r) && faceAt(g, c, r) === f && !vacant(g, c, r, f); }
    for (var r = 0; r < g.h; r++) for (var c = 0; c < g.w; c++) {
      var ch = g.at(c, r);
      if ((ch !== '#' && ch !== 'Z') || !exposed(g, c, r) || P[key(c, r)] !== undefined) continue;
      var f = faceAt(g, c, r);
      if (ch === 'Z') { P[key(c, r)] = (c + r) % 2 ? 'Wall_Gap_Planter' : 'Wall_Gap'; continue; }
      if (f === 'none') {
        // turned so its open quadrant faces the diagonal the square lies on
        var se = !solidAt(g, c + 1, r + 1), ne = !solidAt(g, c + 1, r - 1), nw = !solidAt(g, c - 1, r - 1);
        P[key(c, r)] = { piece: 'Corner_In', turn: se ? 0 : ne ? HALF : nw ? Math.PI : -HALF };
        continue;
      }
      if (f === 'corner') {
        var oS = !solidAt(g, c, r + 1), oE = !solidAt(g, c + 1, r), oN = !solidAt(g, c, r - 1);
        P[key(c, r)] = { piece: 'Corner_Out', turn: oS && oE ? 0 : oE && oN ? HALF : oN ? Math.PI : -HALF };
        continue;
      }
      if (vacant(g, c, r, f)) { P[key(c, r)] = null; continue; }
      // the run through this cell
      var A = ALONG[f], s0 = 0, s1 = 0;
      while (straight(c - A[0] * (s0 + 1), r - A[1] * (s0 + 1), f)) s0++;
      while (straight(c + A[0] * (s1 + 1), r + A[1] * (s1 + 1), f)) s1++;
      var c0 = c - A[0] * s0, r0 = r - A[1] * s0, n = s0 + s1 + 1, O = OPEN[f], prevBrand = -1;
      // what lies beyond each end of the run (lo: local -X, hi: local +X)
      function beyond(cc, rr) {
        var ch2 = g.at(cc, rr);
        if (ch2 === 'Z') return 'street';
        if (ch2 === '#' && faceAt(g, cc, rr) === 'none' && exposed(g, cc, rr)) return 'inner';
        if (ch2 === '#' && vacant(g, cc, rr, faceAt(g, cc, rr)) && gateDist(g, cc, rr) >= 2.6) return 'street';   // the Galleria's flank
        return '';
      }
      var lo = beyond(c0 - A[0], r0 - A[1]), hi = beyond(c0 + A[0] * n, r0 + A[1] * n);
      var avail = n - 2, nb = avail >= 5 ? Math.floor(avail / 5) : 0, off = 1 + Math.floor((avail - 5 * nb) / 2);
      for (var i = 0; i < n; i++) {
        var cc = c0 + A[0] * i, rr = r0 + A[1] * i, name;
        var k5 = i - off, inBay = nb > 0 && k5 >= 0 && k5 < 5 * nb;
        if (i === 0 && lo === 'street') name = { piece: 'Corner_Out', turn: -HALF };
        else if (i === n - 1 && hi === 'street') name = { piece: 'Corner_Out', turn: 0 };
        else if (i === 0 && lo === 'inner') name = ['Wall_Stop_L', 'Upper_Stop_L'];
        else if (i === n - 1 && hi === 'inner') name = ['Wall_Stop_R', 'Upper_Stop_R'];
        else if (inBay && k5 % 5 === 2) {
          // the café where café tables stand before the bay; elsewhere the boutiques, the bank and an office in turn
          var cafe = false;
          for (var d = 1; d <= 4 && !cafe; d++) for (var t = -2; t <= 2; t++) if (g.at(cc + O[0] * d + A[0] * t, rr + O[1] * d + A[1] * t) === 'C') { cafe = true; break; }
          var bi = Math.floor(((cc * 31 + rr * 17) % 97) / 97 * BRANDS.length);
          if (bi === prevBrand) bi = (bi + 1) % BRANDS.length;
          prevBrand = bi;
          name = [cafe ? 'Bay_Cafe' : 'Bay_' + BRANDS[bi], 'Upper_Bay'];
        } else if (inBay) name = null;
        else {
          var hh = ((cc * 13 + rr * 7) % 11);
          name = [hh === 3 ? 'Wall_Door' : hh === 7 ? 'Wall_Lamp' : 'Wall_Pier', 'Upper_Pier'];
        }
        P[key(cc, rr)] = name;
      }
    }
    g._upt = P;
    return P;
  }
  function chooseWall(c, r, horiz, corner, hash, grid) {
    var v = plan(grid)[c + ',' + r];
    return v === undefined ? ['Wall_Pier', 'Upper_Pier'] : v;
  }
  var WALLS = ['Wall_Pier', 'Wall_Door', 'Wall_Lamp', 'Wall_Stop_L', 'Wall_Stop_R', 'Upper_Pier', 'Upper_Stop_L', 'Upper_Stop_R', 'Corner_Out', 'Corner_In',
    'Bay_Jewel', 'Bay_Bags', 'Bay_Cafe', 'Bay_Bank', 'Bay_Office', 'Upper_Bay', 'Wall_Gap', 'Wall_Gap_Planter'];
  var SYMBOLS = {
    'F': { size: [13, 13], pieces: ['Landmark_Fountain'], face: 0, kind: 'cover' },
    'V': { size: [14, 8], pieces: ['Landmark_Galleria'], orient: 'wall', kind: 'cover' },
    'T': { size: [12, 5], pieces: ['Terrace'], face: 0, kind: 'cover' },
    'C': { size: [4, 4], pieces: ['Cafe_A'], rotate: 'random90', kind: 'cover' },
    'p': { size: [2, 2], pieces: ['Planter_A', 'Planter_B', 'Planter_C'], rotate: 'random90', kind: 'cover' },
    'l': { pieces: ['Lamp'], rotate: 'random90', kind: 'cover' },
    'K': { size: [3, 3], pieces: ['Kiosk_Flower'], orient: 'open', kind: 'cover' },
    'N': { size: [3, 3], pieces: ['Kiosk_News'], rotate: 'random90', kind: 'cover' },
    'A': { size: [2, 5], pieces: ['Car_A'], flip: true, kind: 'cover', paint: { from: ['carR'], to: [['carR'], ['carK'], ['carS'], ['navy']] } },
    'b': { size: [2, 1], pieces: ['Bench'], flip: true, kind: 'cover' },
    'X': { size: [2, 2], pieces: ['Sculpture'], rotate: 'random90', kind: 'cover' },
    'Y': { size: [2, 2], pieces: ['Sculpture_B'], rotate: 'random90', kind: 'cover' },
    'W': { size: [8, 6], pieces: ['Pavilion'], orient: 'open', kind: 'cover' },
    'H': { size: [4, 1], pieces: ['Hedge'], face: 0, kind: 'cover' },
    't': { size: [2, 2], pieces: ['Tree_A', 'Tree_B', 'Tree_C'], rotate: 'random90', kind: 'cover' },
    'J': { size: [6, 3], pieces: ['Parterre'], flip: true, kind: 'cover' },
    'R': { size: [10, 10], pieces: ['Paving_Rose'], face: 0, collide: false },
    'Q': { size: [6, 6], pieces: ['Paving_Square'], face: 0, collide: false }
  };
  var PIECES = WALLS.concat(['GateFrame', 'GateShutter', 'TrailWall', 'TrailWall_Door', 'TrailWall_Lamp', 'TrailEnd', 'Hatch', 'Stand', 'Backdrop_Street',
    'Backdrop_Blocks', 'Backdrop_Dome', 'Backdrop_Towers', 'Backdrop_Towers_B']);
  Object.keys(SYMBOLS).forEach(function (ch) {
    SYMBOLS[ch].pieces.forEach(function (n) { if (PIECES.indexOf(n) < 0) PIECES.push(n); });
  });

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
  /* the city round the squares (zones.js backdrop.build): the street paving everywhere outside, a side street running
     on from every street mouth in a boundary (its blocks, trees, lamps, cars, the vista closing it), rows of tall
     mansion blocks with domed corner pavilions beyond the blocks round each square (clear of the streets), two great
     domes; the glass towers stand further out (backdrop.ring) */
  function city(level, api) {
    var minZ = 0;
    level.zones.forEach(function (z) { minZ = Math.min(minZ, z.oz - 20); });
    var cz = minZ / 2, rad = -minZ / 2 + 70;
    api.geo.flat([[-rad - 60, cz - rad - 60], [rad + 60, cz - rad - 60], [rad + 60, cz + rad + 60], [-rad - 60, cz + rad + 60]], -0.02, '#8E877D');
    var streets = [];
    level.zones.forEach(function (z, zi) {
      var g = z.grid;
      function scan(side) {
        var n = side === 'N' || side === 'S' ? g.w : g.h, run = 0;
        for (var i = 0; i <= n; i++) {
          var c = side === 'W' ? 0 : side === 'E' ? g.w - 1 : i, r = side === 'N' ? 0 : side === 'S' ? g.h - 1 : i;
          var isZ = i < n && g.at(c, r) === 'Z';
          if (isZ) { run++; continue; }
          if (run) {
            var m = i - run / 2, x, zz, yaw;
            if (side === 'N') { x = z.ox + m; zz = z.oz + 0.5; yaw = 0; }
            else if (side === 'S') { x = z.ox + m; zz = z.oz + g.h - 0.5; yaw = Math.PI; }
            else if (side === 'W') { x = z.ox + 0.5; zz = z.oz + m; yaw = HALF; }
            else { x = z.ox + g.w - 0.5; zz = z.oz + m; yaw = -HALF; }
            api.add('Backdrop_Street', x, 0, zz, yaw, 1);
            streets.push({ x: x, z: zz, side: side });
          }
          run = 0;
        }
      }
      ['N', 'S', 'W', 'E'].forEach(scan);
    });
    // the mansion blocks 30 m beyond each square's sides (not across a street, not between the squares)
    function clear(x, zz) {
      for (var i = 0; i < streets.length; i++) {
        var s = streets[i];
        if ((s.side === 'W' || s.side === 'E') && Math.abs(zz - s.z) < 26 && Math.sign(x - s.x) === (s.side === 'E' ? 1 : -1)) return false;
        if ((s.side === 'N' || s.side === 'S') && Math.abs(x - s.x) < 26 && Math.sign(zz - s.z) === (s.side === 'S' ? 1 : -1)) return false;
      }
      return true;
    }
    level.zones.forEach(function (z, zi) {
      var x0 = z.ox, x1 = z.ox + z.w, z0 = z.oz, z1 = z.oz + z.h, D = 30, t;
      for (t = z0 + 20; t < z1; t += 42) {
        if (clear(x1 + D, t)) api.add('Backdrop_Blocks', x1 + D, 0, t, -HALF, 1);
        if (clear(x0 - D, t + 14)) api.add('Backdrop_Blocks', x0 - D, 0, t + 14, HALF, 1);
      }
      if (zi === 0) for (t = x0 + 12; t < x1; t += 44) if (clear(t, z1 + D)) api.add('Backdrop_Blocks', t, 0, z1 + D, Math.PI, 1);
      if (zi === level.zones.length - 1) for (t = x0 + 16; t < x1; t += 44) if (clear(t, z0 - D)) api.add('Backdrop_Blocks', t, 0, z0 - D, 0, 1);
    });
    var Z0 = level.zones[0], ZL = level.zones[level.zones.length - 1];
    api.add('Backdrop_Dome', Z0.ox - 70, 0, Z0.oz + Z0.h + 40, 0.4, 1.2);
    api.add('Backdrop_Dome', ZL.ox + ZL.w + 75, 0, ZL.oz - 30, -0.7, 1.1);
    api.tick(function () { soloZones(level); });
  }

  IB.registerTheme({
    id: 'uptown', name: 'Luxury Uptown Plaza', family: 'kit-uptown', prefix: 'KIT_UPTOWN_',
    palette: ['#E9DFCB', '#1F6B52', '#22345A', '#D6AE4C'],
    // late afternoon: a clear sky going gold toward the west, the sun low in the west
    env: {
      sky: ['#6F9CC8', '#F2DCC0'], fog: { color: '#E8D8C6', near: 90, far: 500, tierScale: true }, sun: [-0.62, 0.52, 0.32], sunColor: '#FFE4BE',
      far: 560, clouds: { y: [70, 95], count: 4, scale: [1.8, 2.8], lanes: [70, 120] }, ceiling: null
    },
    // limestone paving in 3 m squares, each square halved by a fine joint
    floor: { color: '#D9CFBF', trail: '#C9BEAC', outside: '#8E877D',
      lines: [{ dir: 'x', every: 3, width: 0.06, color: '#B8AC99', y: 0.008 }, { dir: 'z', every: 3, width: 0.06, color: '#B8AC99', y: 0.0105 },
        { dir: 'x', every: 1.5, width: 0.02, color: '#C8BDAA', y: 0.006 }] },
    wall: { height: 4.5, roof: '#55606A', facing: 'open', choose: chooseWall, passage: { ch: 'Z', solid: [[0, 4.5]] } },
    symbols: SYMBOLS,
    gate: { frame: 'GateFrame', shutter: 'GateShutter', height: 3.3, shutterHeight: 3.05 },
    // the Passage des Lumieres between the squares: small shopfronts, doors, playbills and lanterns under its open
    // iron vault; its end wall without the vault
    trail: { wall: 'TrailWall', height: 2.6, end: 'TrailEnd', variants: ['TrailWall', 'TrailWall_Door', 'TrailWall', 'TrailWall_Lamp'] },
    hatch: 'Hatch', stand: 'Stand',
    backdrop: { build: city, ring: [{ pieces: ['Backdrop_Towers', 'Backdrop_Towers_B'], count: 9, radius: [80, 130], scale: [0.9, 1.25], squeezeX: 1.0, face: true }] },
    // a bay's ground floor and the floors over it are separate pieces; the Galleria is the biggest landmark
    budget: { prop: 6500, landmark: 11000, total: 100000 },
    allPieces: function () { return PIECES.slice(); },
    levels: {
      uptown: {
        name: 'Luxury Uptown Plaza',
        intro: 'The robots have taken the luxury quarter. Clear Place Aurelia round the grand fountain (the café terrace climbs), walk the Passage des Lumieres, then take the Galerie court: the grand stair climbs to the Galleria.',
        zones: [
          { map: 'uptown_1', label: 'Place Aurelia', waves: [
            [['crawler', 24], ['gunner', 12], ['drone', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 15], ['drone', 6], ['gunner', 10], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['drone', 6], ['soldier', 8], ['blader', 6]]] },
          { map: 'uptown_2', label: 'The Galerie court', floor: { color: '#DCD3C4', lines: [{ dir: 'x', every: 2, width: 0.05, color: '#B9AE9C', y: 0.008 },
            { dir: 'z', every: 2, width: 0.05, color: '#B9AE9C', y: 0.0105 }] }, waves: [
            [['crawler', 18], ['gunner', 10], ['drone', 5], ['soldier', 6]],
            [['crawler', 16], ['drone', 7], ['gunner', 9], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['soldier', 7], ['blader', 5]],
            [['crawler', 15], ['drone', 7], ['gunner', 9], ['soldier', 7], ['blader', 5]],
            [['crawler', 17], ['gunner', 10], ['bomber', 2], ['drone', 3], ['soldier', 5], ['blader', 6]]] }
        ]
      }
    }
  });
})(typeof window !== 'undefined' ? (window.IB = window.IB || {}) : (globalThis.IB = globalThis.IB || {}));
