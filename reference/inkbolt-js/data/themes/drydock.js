/* Theme: Shipyard Drydock (kit-drydock) -- map 59: a shipyard on a harbour in the morning, where the robots have taken
   a half-built ship in a floating drydock. Not the cargo ship (a working ship at sea) and not the seabase: concrete
   quays, red-oxide primer, navy and antifouling red, crane yellow, the harbour water all round. Two zones:
   1 The fitting-out quay (72 x 64 m): the north and east sides are the quay edge on the harbour (coping, rubber
     fenders, chain posts, bollards, ladders; the water, the moored tug, the coast running on and the city across the
     bay beyond them), the yard's sheds close the west and south (ribbed cladding, recessed window bands, doors,
     louvres, the yard's sign; an annex juts in). The portal crane on its rails (landmark: portal legs, the machinery
     house and cab, the luffing jib out over the water), the block assembly area (hull blocks on cribbing, a scaffold
     tower, the welding gear), the stockyard (plates, pipes, a forklift), the site office behind its barriers, the
     propeller and the anchor waiting by the quay, the loading platform along the west shed (walkable at 1.2 m).
   2 The floating drydock (72 x 62 m): its pontoon deck between the wing walls (11 m of stiffened navy plating,
     catwalks, ladders, fender tyres; corner towers with winch houses), its ends open to the sea behind a bulwark
     (bitts, rails). The half-built ship on keel blocks (landmark: the painted bow and forecastle, the open midbody
     showing its frames and tank top, the stern block not yet joined; scaffolding along both sides with decks at
     2.6 m and 5.2 m and stairs at the ends, all walkable), blocks, plates, bottles, reels, crates on the deck.
   The path between the zones is the gangway out over the water (railings on girders: the harbour open both sides).
   Only the water is water ('sea', 'seaD', 'foam'); it lies 2.4 m below the quay and the dock deck, never walkable.
   Built by blender/fam_kit_drydock.py (ddk_yard.py, ddk_ship.py on nm_kit.py / nm58_kit.py); zone layouts by
   tools/drydock_zones.py.

   Floor plan (1 cell = 1 m; prefab sizes [x, z] as modelled):
     # boundary: zone 1 Wall_Quay / _Bollard / _Ladder (north and east), Wall_Shed / _Win / _Door / _Louvre / _Sign
       (west, south and the annex; a roller door four modules wide every 16 m: Wall_Shed_RollL / A / B / R; the yard's
       name a letter a module along the south: Wall_Shed_Ltr<X>), Corner_Quay / Corner_Shed; zone 2 Wall_Wing / _Ladder / _Tyres (east and west),
       Wall_DockEnd / _Bitts (north and south), Corner_Wing
     Y the portal crane [10, 10] (landmark, zone 1; its jib out over the east quay)   = crane rail (runs)
     H the half-built ship [14, 40] (landmark, zone 2; bow north, with its scaffolding both sides)
     K hull block [6, 4] (double-bottom)   k hull block [6, 4] (side shell)   Q plate stack [3, 2]   p pipe bundle [4, 2]
     R propeller on its stand [3, 3]   A anchor and chain [3, 3]   O site office [6, 3]   b gas bottle cage [2, 1]
     w welding set [2, 1]   r cable reel [2, 2]   x crates [2, 2]   d drums [2, 2]   c rope coil   B barriers [3, 1]
     F forklift [2, 3]   L loading platform [10, 3] (walkable 1.2 m, steps at its west end, a ramp at its east end)
     i mooring bitts   T scaffold tower [2, 2]   V a painted laydown bay on its slab [6, 6] (two kinds)   U steel road plates [4, 4]
     C welding bay behind its screens [4, 3]   u pipe spools on their cradles [3, 2]   g loaded pallets [2, 2]
     (V and U are walked over: no collision) */
(function (IB) {
  'use strict';
  function gateDist(grid, c, r) {
    if (r !== 0 && r !== grid.h - 1) return 99;
    var ch = r === 0 ? 'G' : 'E', a = -1, b = -1;
    for (var x = 0; x < grid.w; x++) if (grid.at(x, r) === ch) { if (a < 0) a = x; b = x; }
    return a < 0 ? 99 : Math.abs(c + 0.5 - (a + b + 1) / 2);
  }
  // zone 2 is the floating dock (it holds the ship)
  function isDock(grid) {
    if (grid._dock === undefined) {
      grid._dock = false;
      for (var r = 0; r < grid.h && !grid._dock; r++) for (var c = 0; c < grid.w; c++) if (grid.at(c, r) === 'H') { grid._dock = true; break; }
    }
    return grid._dock;
  }
  function chooseWall(c, r, horiz, corner, hash, grid, face) {
    if (gateDist(grid, c, r) < 2.6) return null;            // the gangway tower stands over these cells
    var h = hash(c * 7 + 3, r * 13 + 1), along = (face === 'N' || face === 'S') ? c : r;
    if (isDock(grid)) {
      if (face === 'none' || face === 'corner') return 'Corner_Wing';
      if (r === 0 || r === grid.h - 1) return along % 7 === 3 && gateDist(grid, c, r) > 5 ? 'Wall_DockEnd_Bitts' : 'Wall_DockEnd';
      return along % 9 === 4 ? 'Wall_Wing_Ladder' : (along % 9 === 7 ? 'Wall_Wing_Tyres' : 'Wall_Wing');
    }
    var quay = (r === 0 || c === grid.w - 1) && !((c === 0 || r === grid.h - 1));
    if (face === 'none' || face === 'corner') return quay && !(c === 0) ? 'Corner_Quay' : 'Corner_Shed';
    if (quay && (r === 0 || c === grid.w - 1) && (r === 0 ? grid.at(c, 1) !== '#' : grid.at(c - 1, r) !== '#')) {
      if (along % 6 === 3 && gateDist(grid, c, r) > 4) return 'Wall_Quay_Bollard';
      return along % 15 === 7 ? 'Wall_Quay_Ladder' : 'Wall_Quay';
    }
    // a roller door four modules wide every 16 m, the yard's name painted letter by letter along the north and south
    // sheds (the module's local +X runs against `along` on N and E faces: their door jambs and letters go in reverse)
    var rev = face === 'N' || face === 'E', t = along % 16 - 8, len = face === 'N' || face === 'S' ? grid.w : grid.h;
    var edge = Math.min(along, len - 1 - along), doorEdge = Math.min(along - t, len - 1 - (along - t + 3));
    if (t >= 0 && t < 4 && doorEdge > 5 && gateDist(grid, c, r) > 5) {
      var q = rev ? 3 - t : t;
      return ['Wall_Shed_RollL', 'Wall_Shed_RollA', 'Wall_Shed_RollB', 'Wall_Shed_RollR'][q];
    }
    var u = along % 32 - 12;   // clear of the roller doors (along % 16 in 8 .. 11)
    if ((face === 'N' || face === 'S') && u >= 0 && u < 7 && edge > 5) return 'Wall_Shed_Ltr' + 'HARBOUR'[rev ? 6 - u : u];
    var nearRoll = [-1, 1].some(function (d) { var t2 = (along + d) % 16 - 8; return t2 >= 0 && t2 < 4; });
    if (along % 11 === 5 && !nearRoll) return 'Wall_Shed_Door';   // a door's canopy and step reach over its neighbours
    if (along % 11 === 8) return 'Wall_Shed_Louvre';
    if (along % 23 === 12) return 'Wall_Shed_Sign';
    return along % 2 ? 'Wall_Shed_Win' : 'Wall_Shed';
  }
  var WALLS = ['Wall_Quay', 'Wall_Quay_Bollard', 'Wall_Quay_Ladder', 'Wall_Shed', 'Wall_Shed_Win', 'Wall_Shed_Door', 'Wall_Shed_Louvre', 'Wall_Shed_Sign',
    'Wall_Shed_RollL', 'Wall_Shed_RollA', 'Wall_Shed_RollB', 'Wall_Shed_RollR', 'Wall_Shed_LtrH', 'Wall_Shed_LtrA', 'Wall_Shed_LtrR', 'Wall_Shed_LtrB',
    'Wall_Shed_LtrO', 'Wall_Shed_LtrU',
    'Wall_Wing', 'Wall_Wing_Ladder', 'Wall_Wing_Tyres', 'Wall_DockEnd', 'Wall_DockEnd_Bitts', 'Corner_Quay', 'Corner_Shed', 'Corner_Wing'];
  var SYMBOLS = {
    'Y': { size: [10, 10], pieces: ['Landmark_Crane'], face: 0, kind: 'cover', with: { Landmark_Crane: ['Landmark_CraneJib'] } },
    'H': { size: [14, 40], pieces: ['Landmark_HullMid'], face: 0, kind: 'wall',
           with: { Landmark_HullMid: ['Landmark_HullBow', 'Landmark_HullStern', 'Landmark_ScaffoldE', 'Landmark_ScaffoldW'] } },
    '=': { pieces: ['Rails'], rotate: 'run', collide: false },
    'K': { size: [6, 4], pieces: ['Blocks_A'], face: 0, kind: 'cover' },
    'k': { size: [6, 4], pieces: ['Blocks_B'], face: 0, kind: 'cover' },
    'Q': { size: [3, 2], pieces: ['Plates_A', 'Plates_B'], face: 0, kind: 'cover' },
    'p': { size: [4, 2], pieces: ['Pipes'], face: 0, kind: 'cover' },
    'R': { size: [3, 3], pieces: ['Prop'], rotate: 'random90', kind: 'cover' },
    'A': { size: [3, 3], pieces: ['Anchor'], rotate: 'random90', kind: 'cover' },
    'O': { size: [6, 3], pieces: ['Cabin'], face: 0, kind: 'cover' },
    'b': { size: [2, 1], pieces: ['Bottles'], face: 0, kind: 'cover' },
    'w': { size: [2, 1], pieces: ['Welder'], face: 0, kind: 'cover' },
    'r': { size: [2, 2], pieces: ['Reel'], rotate: 'random90', kind: 'cover' },
    'x': { size: [2, 2], pieces: ['Crates_A', 'Crates_B'], rotate: 'random90', kind: 'cover' },
    'd': { size: [2, 2], pieces: ['Drums'], rotate: 'random90', kind: 'cover' },
    'c': { pieces: ['Coil'], rotate: 'random90', kind: 'cover' },
    'B': { size: [3, 1], pieces: ['Barrier'], face: 0, kind: 'cover' },
    'F': { size: [2, 3], pieces: ['Forklift'], face: 0, kind: 'cover' },
    'L': { size: [10, 3], pieces: ['Platform'], face: 0, kind: 'cover' },
    'i': { pieces: ['Bitts'], rotate: 'random90', kind: 'cover' },
    'T': { size: [2, 2], pieces: ['Scaffold'], rotate: 'random90', kind: 'cover' },
    'C': { size: [4, 3], pieces: ['WeldBay'], face: 0, kind: 'cover' },
    'u': { size: [3, 2], pieces: ['Spools'], face: 0, kind: 'cover' },
    'g': { size: [2, 2], pieces: ['Pallets'], rotate: 'random90', kind: 'cover' },
    'V': { size: [6, 6], pieces: ['Floor_Bay', 'Floor_Bay_B'], rotate: 'random90', collide: false },
    'U': { size: [4, 4], pieces: ['Floor_Plates'], rotate: 'random90', collide: false }
  };
  var PIECES = WALLS.concat(['GateFrame', 'GateShutter', 'TrailWall', 'TrailWall_Lamp', 'TrailWall_Buoy', 'Hatch', 'Stand', 'Backdrop_Sea', 'Backdrop_Quay',
    'Backdrop_Tug', 'Backdrop_City', 'Backdrop_City_B', 'Backdrop_Hills', 'Backdrop_Goliath']);
  Object.keys(SYMBOLS).forEach(function (ch) {
    var d = SYMBOLS[ch], list = d.pieces.slice();
    if (d.with) Object.keys(d.with).forEach(function (n) { list = list.concat(d.with[n]); });
    list.forEach(function (n) { if (PIECES.indexOf(n) < 0) PIECES.push(n); });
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
  var WATER = -2.4;
  /* the harbour (zones.js backdrop.build): the yard's land south and west of zone 1's quays (a ground plane), the
     sea everywhere else 2.4 m down (tiles), the quay face running on along the coast, the tug moored off the east
     quay, the city across the bay, the hills and the yard's goliath crane behind the sheds */
  function harbour(level, api) {
    var Z1 = level.zones[0], qx = Z1.ox + Z1.w, qz = Z1.oz, x, z;
    api.geo.flat([[-420, qz], [qx, qz], [qx, 420], [-420, 420]], -0.02, '#ABA69C');
    for (x = -420; x < 540; x += 120) for (z = -540; z < 420; z += 120) {
      if (x + 60 < qx && z - 60 > qz) continue;            // under the land
      api.add('Backdrop_Sea', x, WATER + (((x + z) / 120) % 2 ? 0.004 : 0), z, 0, 1);   // a chequer of 4 mm: no two tiles meet in one plane
    }
    for (x = Z1.ox - 10; x > -400; x -= 20) api.add('Backdrop_Quay', x, 0, qz + 0.5, 0, 1);
    for (z = Z1.oz + Z1.h + 10; z < 400; z += 20) api.add('Backdrop_Quay', qx - 0.5, 0, z, -Math.PI / 2, 1);
    api.add('Backdrop_Tug', qx + 9, WATER + 0.3, Z1.oz + 22, Math.PI / 2, 1);
    for (z = -420; z < 300; z += 160) api.add(z % 320 === 0 ? 'Backdrop_City' : 'Backdrop_City_B', 262.5, WATER + 0.03, z, -Math.PI / 2, 1);   // 160 m slices end to end
    for (x = -340; x < 340; x += 220) api.add(x % 440 === 0 ? 'Backdrop_City_B' : 'Backdrop_City', x + 127, WATER + 0.08, -470, 0, 1);   // a few cm over the sea and the east row (they cross at the corner)
    for (z = -300; z < 400; z += 288) api.add('Backdrop_Hills', -260, 0, z, Math.PI / 2, 1.2);   // 288 m slices end to end
    api.add('Backdrop_Hills', -60, 0, 300, Math.PI, 1.2);
    api.add('Backdrop_Goliath', Z1.ox - 47.3, 0, Z1.oz + 36, Math.PI / 2, 1);   // its legs clear of the quay
    api.tick(function () { soloZones(level); });
  }

  IB.registerTheme({
    id: 'drydock', name: 'Shipyard Drydock', family: 'kit-drydock', prefix: 'KIT_DRYDOCK_',
    palette: ['#2F4C70', '#B65A3B', '#EBB22B', '#3F8096'],
    // a clear harbour morning: blue overhead, a pale sea haze at the horizon, the sun low in the east
    env: {
      sky: ['#5C9AD1', '#DCEAF1'], fog: { color: '#C8D9E2', near: 70, far: 520, tierScale: true }, sun: [0.55, 0.7, 0.2], sunColor: '#FFF2DC',
      far: 520, clouds: { y: [60, 85], count: 4, scale: [1.8, 2.8], lanes: [60, 110] }, ceiling: null
    },
    // the quay's concrete in 6 m bays (saw-cut joints); zone 2 paints its own steel deck (the zone plan's floor)
    floor: { color: '#B6B1A7', trail: '#7E868C', outside: '#ABA69C',
      lines: [{ dir: 'x', every: 6, width: 0.05, color: '#9C978E', y: 0.008 }, { dir: 'z', every: 6, width: 0.05, color: '#9C978E', y: 0.0105 }] },
    wall: { height: 4.5, roof: '#6F777D', facing: 'open', choose: chooseWall },
    symbols: SYMBOLS,
    gate: { frame: 'GateFrame', shutter: 'GateShutter', height: 3.3, shutterHeight: 3.05 },
    // the gangway between the zones: a railed walkway on girders out over the water, lamps and a lifebuoy now and then
    trail: { wall: 'TrailWall', height: 2.6, variants: ['TrailWall', 'TrailWall', 'TrailWall_Lamp', 'TrailWall', 'TrailWall', 'TrailWall_Buoy'] },
    hatch: 'Hatch', stand: 'Stand',
    backdrop: { build: harbour },
    // the ship is five pieces (bow, midbody, stern, the two scaffolds); the gangway tower is the biggest prop
    budget: { prop: 7000, landmark: 9000, total: 101000 },
    allPieces: function () { return PIECES.slice(); },
    levels: {
      drydock: {
        name: 'Shipyard Drydock',
        intro: 'The robots hold the shipyard and the half-built ship in the floating dock. Clear the fitting-out quay (the loading platform climbs), cross the gangway, then take the dock round the hull: the scaffolding climbs two decks.',
        zones: [
          { map: 'drydock_1', label: 'The fitting-out quay', waves: [
            [['crawler', 24], ['gunner', 12], ['drone', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 15], ['drone', 6], ['gunner', 10], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['drone', 6], ['soldier', 8], ['blader', 6]]] },
          { map: 'drydock_2', label: 'The floating dock', floor: { color: '#7E868C', lines: [{ dir: 'x', every: 2, width: 0.03, color: '#6B7379', y: 0.008 },
            { dir: 'z', every: 6, width: 0.03, color: '#6B7379', y: 0.0105 }] }, waves: [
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
