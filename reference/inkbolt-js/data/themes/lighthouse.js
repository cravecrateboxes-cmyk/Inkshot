/* Theme: Cliffside Lighthouse (kit-lighthouse) -- map 61: a remote light station on a granite headland in the
   north, a bright windy morning, taken by the robots. Not the island's banded lighthouse on its beach: a tall
   unpainted granite tower with a black lantern and a verdigris dome, whitewashed keepers' cottages under slate,
   dry-stone walls, heather and gorse, the old coastal battery's vaulted magazines dug into the headland, the open sea
   all round twenty metres down. Two zones on the headland, one behind the other:
   1 The station (72 x 64 m): the keepers' cottages on the west cliff with their store, cistern, boat and creels,
     the walled garden, the battery's two casemates in the east bank (the underground rooms: vaulted brick chambers
     behind their arched doors), the signal mast, field walls across the headland, gorse, rock outcrops.
   2 The point (72 x 62 m): the lighthouse (landmark: the granite tower, the gallery and the lantern open on its great
     lens, the stair house at its foot), the fog signal house on the east cliff, two gun pits, a third casemate in
     the west bank, outcrops, gorse, field walls.
   The east and west sides are the cliff edge (a fence along the lip, the face down to the surf); the north and south
   sides dry-stone walls across the headland. The path between the zones and on to the exit is the coast path. The
   ground rolls between the set pieces (theme.terrain) with the path worn into it. Only the sea is water ('sea',
   'seaD', 'foam'), twenty metres below the headland, never walkable. Built by blender/fam_kit_lighthouse.py
   (lth_coast.py, lth_station.py on nm_kit.py / nm58_kit.py); zone layouts by tools/lighthouse_zones.py.

   Floor plan (1 cell = 1 m; prefab sizes [x, z] as modelled):
     # the boundary: the east and west columns the cliff edge (Wall_Cliff / _B / _Sign / _Gorse, Corner_Cliff where a
       cliff turns), the north and south rows dry-stone walls (Wall_Stone / _B / _Stile)
     L the lighthouse [10, 10] (landmark, zone 2; walkable plinth and steps)   C the keepers' cottages [12, 6]
     R the store [5, 4]   F the fog signal house [6, 5]   V a casemate (an underground room) [8, 6]
     Q a gun pit [8, 8]   M the signal mast [3, 3]   O rock outcrop [3, 3]   o rock outcrop [2, 2]   g gorse [2, 2]
     B the boat on trestles [4, 2]   K creels [2, 2]   U the cistern [2, 2]   b bench [2, 1]
     w a field wall (runs)
   The ground cover is the theme's own (backdrop.build, moorDress): heather in drifts along the walls and round the
   rocks and on the slopes, tussocks, wind-bent grass, bare granite, gravel on the worn path (blender/lth_moor.py);
   the turf painted in two scales of patches. */
(function (IB) {
  'use strict';
  var HALF = Math.PI / 2;
  function gateDist(grid, c, r) {
    if (r !== 0 && r !== grid.h - 1) return 99;
    var ch = r === 0 ? 'G' : 'E', a = -1, b = -1;
    for (var x = 0; x < grid.w; x++) if (grid.at(x, r) === ch) { if (a < 0) a = x; b = x; }
    return a < 0 ? 99 : Math.abs(c + 0.5 - (a + b + 1) / 2);
  }
  function chooseWall(c, r, horiz, corner, hash, grid, face) {
    if (gateDist(grid, c, r) < 2.6) return null;            // the gateway's piers stand over these cells
    var side = c === 0 || c === grid.w - 1, along = side ? r : c, h = hash(c * 7 + 3, r * 13 + 1);
    if (side) {
      var name = along % 13 === 6 ? 'Wall_Cliff_Sign' : along % 7 === 3 ? 'Wall_Cliff_B' : along % 5 === 1 ? 'Wall_Cliff_Gorse' : 'Wall_Cliff';
      // a corner cell of the boundary: the cliff runs on along the side (the walls across the headland meet it)
      if (face === 'none' || face === 'corner') return { piece: name, turn: c === 0 ? HALF : -HALF };
      return name;
    }
    return along % 17 === 8 ? 'Wall_Stone_Stile' : (h < 0.5 ? 'Wall_Stone' : 'Wall_Stone_B');
  }
  var WALLS = ['Wall_Cliff', 'Wall_Cliff_B', 'Wall_Cliff_Sign', 'Wall_Cliff_Gorse', 'Corner_Cliff', 'Wall_Stone', 'Wall_Stone_B', 'Wall_Stone_Stile'];
  var SYMBOLS = {
    'L': { size: [10, 10], pieces: ['Landmark_Lighthouse'], face: 0, kind: 'cover' },
    'C': { size: [12, 6], pieces: ['Cottages'], orient: 'wall', kind: 'cover' },
    'R': { size: [5, 4], pieces: ['Store'], orient: 'wall', kind: 'cover' },
    'F': { size: [6, 5], pieces: ['Foghorn'], orient: 'wall', kind: 'cover' },
    'V': { size: [8, 6], pieces: ['Vault'], orient: 'wall', kind: 'cover' },
    'Q': { size: [8, 8], pieces: ['GunPit'], rotate: 'random90', kind: 'cover' },
    'M': { size: [3, 3], pieces: ['Mast'], face: 0, kind: 'cover' },
    'O': { size: [3, 3], pieces: ['Outcrop_A'], rotate: 'random90', kind: 'cover' },
    'o': { size: [2, 2], pieces: ['Outcrop_B'], rotate: 'random90', kind: 'cover' },
    'g': { size: [2, 2], pieces: ['Gorse_A', 'Gorse_B'], rotate: 'random90', kind: 'cover' },
    'B': { size: [4, 2], pieces: ['Boat'], flip: true, kind: 'cover' },
    'K': { size: [2, 2], pieces: ['Creels'], rotate: 'random90', kind: 'cover' },
    'U': { size: [2, 2], pieces: ['Cistern'], rotate: 'random90', kind: 'cover' },
    'b': { size: [2, 1], pieces: ['Bench'], flip: true, kind: 'cover' },
    'w': { pieces: ['Wall_Stone', 'Wall_Stone_B'], rotate: 'run', kind: 'cover', h: 1.15 },
    'T': { size: [4, 3], pieces: ['Tor_A'], rotate: 'random90', kind: 'cover' },
    't': { size: [3, 3], pieces: ['Tor_B'], rotate: 'random90', kind: 'cover' },
    'n': { size: [2, 2], pieces: ['Boulders'], rotate: 'random90', kind: 'cover' },
    'y': { size: [2, 2], pieces: ['Heather_A', 'Heather_B'], rotate: 'random90', collide: false },
    'f': { size: [2, 2], pieces: ['Flags_A', 'Flags_B'], rotate: 'random90', collide: false },
    'D': { size: [6, 4], pieces: ['Garden'], face: 0, kind: 'cover' },
    'N': { size: [3, 2], pieces: ['Nets'], flip: true, kind: 'cover' },
    'W': { size: [2, 2], pieces: ['Winch'], face: -HALF, kind: 'cover' }
  };
  var PIECES = WALLS.concat(['GateFrame', 'GateShutter', 'TrailWall', 'TrailWall_Mark', 'TrailWall_Gorse', 'Hatch', 'Stand', 'Backdrop_Sea', 'Backdrop_Coast',
    'Backdrop_Coast_S', 'Backdrop_Moor', 'Backdrop_Stack', 'Backdrop_Headland', 'Backdrop_Village', 'Backdrop_Slip', 'Heather_C', 'Tussock_A',
    'Tussock_B', 'Bent_A', 'Bent_B', 'Slab_A', 'Slab_B', 'Gravel_A', 'Gravel_B']);
  Object.keys(SYMBOLS).forEach(function (ch) {
    SYMBOLS[ch].pieces.forEach(function (n) { if (PIECES.indexOf(n) < 0) PIECES.push(n); });
  });

  // the headland rolls: a broad swell along its spine and slow undulations; level round every set piece and wall
  function hgt(c, r, zi) {
    var sw = 1.5 * Math.exp(-((c - 36) * (c - 36)) / 500), u = 0.45 * Math.sin(c * 0.21 + zi * 1.7) * Math.cos(r * 0.17 + zi), v = 0.3 * Math.sin(r * 0.29 + c * 0.07);
    return Math.max(0, sw + u + v + 0.2);
  }
  // the worn path along the headland's spine and over to the cottages
  function pathDist(c, r, zi) {
    var d = Math.abs(c - 35.5 - 1.6 * Math.sin(r * 0.12));
    if (zi === 0 && r > 36 && r < 40 && c > 7 && c < 34) d = Math.min(d, Math.abs(r - 38) * 0.9);
    return d;
  }
  // the turf is never one green: rough grass in two scales of patches (lush in the hollows, tawny and dry on the
  // knolls, moss), bare earth and grit where the path is worn, granite showing round the tors, thrift by the cliffs
  function paint(c, r, zi, g) {
    var dp = pathDist(c, r, zi);
    if (dp < 1.3) return ['#9C8A6C', 0.85];
    if (dp < 2.3) return ['#8E8A5E', 0.45];
    for (var dr = -1; dr <= 1; dr++) for (var dc2 = -1; dc2 <= 1; dc2++) if ('TtnO'.indexOf(g.at(c + dc2, r + dr)) >= 0) return ['#8C8B83', 0.5];
    if (c < 3 || c > 68) return ['#B97FA0', 0.3 + 0.2 * Math.abs(Math.sin(r * 0.9))];
    var big = Math.sin(c * 0.13 + r * 0.07 + zi * 1.7) + Math.sin(c * 0.05 - r * 0.15 + 2.0), sm = Math.sin(c * 0.61 + r * 0.37 + zi) * Math.cos(r * 0.53 - c * 0.23);
    if (big > 1.05) return ['#9C9A5A', Math.min(0.55, 0.25 + (big - 1.05) * 0.6)];       // tawny dry grass on the knolls
    if (big < -1.1) return ['#4E6B34', Math.min(0.55, 0.3 + (-1.1 - big) * 0.5)];       // lush dark grass in the hollows
    if (sm > 0.55) return ['#7C8E46', 0.35 + 0.2 * (sm - 0.55)];                       // moss and sedge
    if (sm < -0.6) return ['#8A9F57', 0.3];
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
  var WATER = -20;
  /* the headland and the sea round it (zones.js backdrop.build): the land along the headland from the moor inland to
     its tip beyond the point (a ground plane), its cliffs running on along both coasts and round the tip, the sea
     twenty metres down everywhere (tiles), sea stacks off the coasts, the moor inland, far headlands across the
     water, the fishing village in its cove */
  function headland(level, api) {
    var Z1 = level.zones[0], ZL = level.zones[level.zones.length - 1];
    var x0 = Z1.ox, x1 = Z1.ox + Z1.w, south = Z1.oz + Z1.h, tip = ZL.oz - 38, x, z;
    api.geo.flat([[x0, tip], [x1, tip], [x1, 420], [x0, 420]], -0.02, '#6E8C4A');
    // the near sea in 120 m tiles over a 960 m square, the open sea on to the horizon in tiles four times the size
    // round it (their swell four times as high); the tiles meet edge to edge, never overlapping
    for (x = -480; x <= 360; x += 120) for (z = -600; z <= 240; z += 120) api.add('Backdrop_Sea', x, WATER, z, 0, 1);
    for (x = -1260; x <= 1140; x += 480) for (z = -1380; z <= 1020; z += 480) {
      if ((x === -300 || x === 180) && (z === -420 || z === 60)) continue;
      api.add('Backdrop_Sea', x, WATER, z, 0, 4);
    }
    // the cliffs along both coasts: south of the station, between the zones, beyond the point, round the tip
    for (z = south + 20; z < 400; z += 40) { api.add('Backdrop_Coast', x0 + 0.5, 0, z, HALF, 1); api.add('Backdrop_Coast', x1 - 0.5, 0, z, -HALF, 1); }
    for (var i = 1; i < level.zones.length; i++) {
      var A = level.zones[i - 1], B = level.zones[i], zm = (A.oz + B.oz + B.h) / 2;
      api.add('Backdrop_Coast_S', x0 + 0.5, 0, zm, HALF, 1); api.add('Backdrop_Coast_S', x1 - 0.5, 0, zm, -HALF, 1);
    }
    api.add('Backdrop_Coast', x0 + 0.5, 0, ZL.oz - 19, HALF, 1); api.add('Backdrop_Coast', x1 - 0.5, 0, ZL.oz - 19, -HALF, 1);
    // round the tip: each piece's turf (it runs 30 m inland, under the ground) a few cm under the last one's where they
    // overlap (the coast pieces along the sides reach in over them)
    api.add('Backdrop_Coast', x0 + 16.5, -0.03, tip + 0.5, 0, 1); api.add('Backdrop_Coast', x1 - 20.5, -0.06, tip + 0.6, 0, 1);
    api.add('Backdrop_Moor', (x0 + x1) / 2, 0, south + 36, Math.PI, 1);
    api.add('Backdrop_Stack', x0 - 48, 0, Z1.oz + 20, 0.4, 1);
    api.add('Backdrop_Stack', x1 + 62, 0, ZL.oz + 10, 1.9, 0.8);
    api.add('Backdrop_Stack', x0 - 70, 0, tip - 30, 2.6, 1.2);
    api.add('Backdrop_Stack', x1 + 38, 0, Z1.oz + 44, 4.1, 0.7);
    api.add('Backdrop_Stack', x0 - 30, 0, ZL.oz + 40, 5.2, 0.6);
    // the boathouse at the foot of the west cliff by the station, the steps cut down to it from the winch
    api.add('Backdrop_Slip', x0 - 0.2, 0, Z1.oz + 27, HALF, 1);
    api.add('Backdrop_Headland', -330, 0, -60, HALF, 1.3);
    api.add('Backdrop_Headland', 340, 0, -140, -HALF, 1.1);
    api.add('Backdrop_Headland', 40, 0, -560, 0, 1.4);
    api.add('Backdrop_Village', x1 + 170, 0, south + 140, -HALF, 1);
    moorDress(level);
    api.tick(function () { soloZones(level); });
  }
  /* the headland's ground cover over the zones (one merged mesh per zone, drawn with its zone; walked through, no
     collision): heather in drifts at the foot of the walls and round the rocks and on the slopes, where it gathers
     into cushions; tussock grass in the rough; grass combed flat by the west wind on the open tops; the granite
     breaking through the turf; gravel where the path is worn through. Drifts come from two slow noise fields, never
     a scatter of single clumps */
  function moorDress(level) {
    var THREE_ = (typeof window !== 'undefined' && window.THREE) || globalThis.THREE;
    if (!THREE_ || !THREE_.Mesh || !IB.Assets || !IB.Assets.geo || !IB.Assets.placed) return;
    var V3 = THREE_.Vector3, UP = new V3(0, 1, 0), TH = IB.THEME_DEFS.lighthouse;
    function hv(a, b) { var h = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return h - Math.floor(h); }
    level.zones.forEach(function (Z) {
      var g = Z.grid, zi = level.zones.indexOf(Z), hf = Z.terrain, W = g.w + 1, L = [];
      function ty(x, z) {
        if (!hf) return 0;
        var u = Math.max(0, Math.min(g.w - 0.001, x - Z.ox)), v = Math.max(0, Math.min(g.h - 0.001, z - Z.oz)), i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j;
        return (hf[j * W + i] * (1 - a) + hf[j * W + i + 1] * a) * (1 - b) + (hf[(j + 1) * W + i] * (1 - a) + hf[(j + 1) * W + i + 1] * a) * b;
      }
      function add(name, x, z, yaw, sc) {
        var full = IB.themePiece(TH, name);
        if (!IB.Assets.geo[full]) return;
        var n = new V3(ty(x - 0.6, z) - ty(x + 0.6, z), 1.2, ty(x, z - 0.6) - ty(x, z + 0.6)).normalize();
        var q = new THREE_.Quaternion().setFromUnitVectors(UP, n).multiply(new THREE_.Quaternion().setFromAxisAngle(UP, yaw));
        L.push(IB.Assets.placed(full, new THREE_.Matrix4().compose(new V3(x, ty(x, z) - 0.01, z), q, new V3(sc, sc, sc))));
      }
      // what is next to a cell: a wall run (and which way it runs), a rock, a building
      function near(c, r, set, rad) {
        for (var d = 1; d <= rad; d++) for (var dr = -d; dr <= d; dr++) for (var dc = -d; dc <= d; dc++) {
          if (Math.max(Math.abs(dr), Math.abs(dc)) !== d) continue;
          if (set.indexOf(g.at(c + dc, r + dr)) >= 0) return { d: d, dc: dc, dr: dr };
        }
        return null;
      }
      function clear(c, r) { return g.at(c, r) === '.' && g.at(c + 1, r) !== 'S' && g.at(c - 1, r) !== 'S' && g.at(c, r + 1) !== 'S' && g.at(c, r - 1) !== 'S'; }
      for (var r = 1; r < g.h - 1; r++) for (var c = 1; c < g.w - 1; c++) {
        if (!clear(c, r)) continue;
        var x = Z.ox + c + 0.5, z = Z.oz + r + 0.5, h = hv(c * 3 + zi * 101, r * 7 + 13), yaw = h * 37.7, sc = 0.85 + 0.4 * hv(r, c);
        var dp = pathDist(c, r, zi);
        if (dp < 2.4) {     // the worn path: gravel through it, the grass bent along its edges
          if (dp < 1.2 && h < 0.22) add(h < 0.11 ? 'Gravel_A' : 'Gravel_B', x + (h - 0.1), z, yaw, 0.9 + h);
          else if (dp >= 1.4 && h < 0.18) add(h < 0.09 ? 'Bent_A' : 'Bent_B', x, z, (h - 0.09) * 1.5, sc * 0.8);
          continue;
        }
        var nh = 0.5 + 0.5 * Math.sin(x * 0.17 + zi * 2.1) * Math.cos(z * 0.21 - 0.8) + 0.18 * Math.sin(x * 0.53 - z * 0.41);
        var nt = 0.5 + 0.5 * Math.sin(x * 0.29 - z * 0.13 + 1.9 + zi);
        var slope = Math.abs(ty(x + 1, z) - ty(x - 1, z)) + Math.abs(ty(x, z + 1) - ty(x, z - 1));
        var wall = near(c, r, 'w#', 1), rock = near(c, r, 'TtnOo', 2), bld = near(c, r, 'CRFVQMLDNUKBWbg', 1);
        if (wall && (c + r) % 3 === 0) {        // a drift of heather along the wall's foot, turned along the wall
          var along = wall.dc === 0 ? 0 : (wall.dr === 0 ? Math.PI / 2 : Math.PI / 4);
          if (h < 0.62) add(h < 0.5 ? 'Heather_C' : 'Tussock_A', x, z, along + (h - 0.3) * 0.3, sc);
          continue;
        }
        if (rock && rock.d <= 2 && (c * 7 + r * 3) % 4 === 0) {     // heather and the rock breaking through round the tors
          if (h < 0.5) add(h < 0.3 ? 'Heather_A' : 'Heather_B', x, z, yaw, sc);
          else if (h < 0.62) add(h < 0.56 ? 'Slab_A' : 'Slab_B', x, z, yaw, 0.8 + 0.3 * h);
          continue;
        }
        if (bld) continue;
        if ((c + 2 * r) % 2) continue;          // the rest in 2 m steps
        var heath = nh + Math.min(0.3, slope * 0.35);
        if (heath > 0.78 && h < 0.8) add(h < 0.45 ? 'Heather_A' : h < 0.65 ? 'Heather_B' : 'Heather_C', x + (h - 0.4), z, yaw, sc);
        else if (heath > 0.68 && h < 0.35) add('Tussock_B', x, z, yaw, sc);
        else if (nt > 0.74 && h < 0.55) add(h < 0.3 ? 'Bent_A' : 'Bent_B', x, z, (h - 0.25) * 0.8, sc);
        else if (nt < 0.24 && h < 0.5) add(h < 0.25 ? 'Tussock_A' : 'Tussock_B', x, z, yaw, sc);
        else if (h < 0.035) add(h < 0.018 ? 'Slab_A' : 'Slab_B', x, z, yaw, 0.9);
        else if (h < 0.1) add('Tussock_A', x, z, yaw, sc * 0.8);
      }
      if (L.length) {
        var fam = IB.Assets.family[IB.themePiece(TH, 'Heather_A')], mm = new THREE_.Mesh(IB.Assets.merge(L), IB.Assets.mat[fam]);
        mm.userData.noShadow = true; (Z.group || level.root).add(mm);
      }
    });
  }

  IB.registerTheme({
    id: 'lighthouse', name: 'Cliffside Lighthouse', family: 'kit-lighthouse', prefix: 'KIT_LIGHTHOUSE_',
    palette: ['#7E8082', '#ECE8DC', '#2E6C84', '#DDB93B'],
    // a bright windy morning: blue overhead, a pale sea haze, clouds driving over, the sun high in the south-east
    env: {
      sky: ['#5F98C8', '#DCE8EE'], fog: { color: '#C4D5E0', near: 250, far: 1500, tierScale: true }, sun: [0.42, 0.66, 0.36], sunColor: '#FFF4E2',
      far: 1600, clouds: { y: [55, 80], count: 6, scale: [1.6, 2.8], lanes: [50, 110] }, ceiling: null
    },
    floor: { color: '#6F8E4B', trail: '#A08D70', outside: '#6E8C4A' },
    terrain: { height: hgt, paint: paint, flat: 'LCRFVQMOogBKUbwTtnyfDNW', ramp: [1, 5], low: '#6C8A49', high: '#8AA35B', patch: '#7E9550', top: 2.0 },
    wall: { height: 4.5, roof: '#5D6063', facing: 'open', choose: chooseWall },
    symbols: SYMBOLS,
    gate: { frame: 'GateFrame', shutter: 'GateShutter', height: 3.3, shutterHeight: 2.65 },
    // the coast path between the zones and on to the exit: a dry-stone dyke under a fence, heather, gorse, waymarks
    trail: { wall: 'TrailWall', height: 2.6, variants: ['TrailWall', 'TrailWall', 'TrailWall_Gorse', 'TrailWall', 'TrailWall_Mark'] },
    hatch: 'Hatch', stand: 'Stand',
    backdrop: { build: headland },
    budget: { prop: 6500, landmark: 8500, total: 100000 },
    allPieces: function () { return PIECES.slice(); },
    levels: {
      lighthouse: {
        name: 'Cliffside Lighthouse',
        intro: 'The robots hold the light station on the headland. Clear the station (the casemates are dug into the bank), take the coast path out to the point, then the lighthouse: the gun pits and the rocks are the only cover.',
        zones: [
          { map: 'lighthouse_1', label: 'The station', waves: [
            [['crawler', 24], ['gunner', 12], ['drone', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 15], ['drone', 6], ['gunner', 10], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['drone', 6], ['soldier', 8], ['blader', 6]]] },
          { map: 'lighthouse_2', label: 'The point', waves: [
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
