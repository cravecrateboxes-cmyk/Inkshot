/* Theme: Coral Star Cruise Ship (kit-cruiseship) -- map 68: the Coral Star Line's MS Aurora Serenade at sea on a bright
   Caribbean noon, taken by the robots. Not the cargo ship's rust and containers: gloss white superstructure, a navy
   hull, coral and gold livery, teak decks, turquoise pool water, polished brass, cream marble and burgundy carpet in
   the atrium, engine-room green and pipe colours below. The player goes forward and down: the lido deck under the sky,
   the crew corridor, then the grand atrium and, through the crew door in its bulkhead, the engine room. Two zones:
   1 The lido deck (44 x 66, no ceiling): the ship's rails along both sides with the open sea to the horizon past them
     (four lifeboats a side hang outboard in their davits), the white superstructure fronts closing the deck fore
     and aft (the lido's glazing, balconies, the LIDO MARKET sign, doors under a canopy). The funnel (landmark: the
     flared coral-banded stack swept aft on its deckhouse; the stair along the deckhouse's south face climbs to its
     railed sun terrace at 3.2 m), the lido pool brim-full between two hot tubs on its tiled surround, the Splash Bar
     under its sail shade, loungers in groups under parasols, palms in teak planters, towel stations, lifejacket
     lockers along the rails, ventilator cowls, table tennis and the compass rose in the teak.
   2 The atrium and the engine room (44 x 70, under the 12 m deckhead): the grand atrium in the south (landmark: the
     crystal chandelier under the skylight; the galleries at 4.5 m on three sides with their shops, the grand stair,
     the glass lift, the café, guest services, the grand piano, the ship's model, sofas on rugs round the marble
     medallion); the bulkhead with the crew door; the engine room in the north (two diesel generator sets, one opened
     up for an overhaul, the control console, pumps, purifiers, the workbench, a valve manifold, the catwalk along the
     north and east sides at 4.5 m with its stair, work lamps and ducts under the deckhead, chequer floor plates).
   Water only where it is water: the pool and the hot tubs ('pool'), the open sea ('sea', 'seaD'); the look's water
   (looks.js) makes both read as water. Built by blender/fam_kit_cruiseship.py (cs_ship.py, cs_deck.py, cs_inside.py on
   nm_kit.py / nm58_kit.py / nm66_kit.py / nm6869_kit.py); zone layouts by tools/cruiseship_zones.py.

   Floor plan (1 cell = 1 m; prefab sizes [x, z] as modelled):
     # the ring: zone 1 the rails down both sides (Rail_A / _Ring / _Lamp / _Scope / _Sign / _Davit, the davits where
       the lifeboats hang), the superstructure fronts fore and aft (Fa_*), Corner_Deck; zone 2 the atrium's shop fronts
       (Shop_L / M / R with ShopUp_L / M / R over them), marble piers (At_Pier), panelled walls (At_WallA / B / C), the
       engine room's bulkheads (Er_*), Corner_In; the bulkhead between them two cells thick (its atrium face At_*, its
       engine face Er_*)
     Z the crew door in the bulkhead (a passage cell: Door_A* / Door_E*, solid over 3 m)
     lido   F funnel [10,10] (landmark)   W pool [8,14]   J hot tub [3,3]   B pool bar [6,3]   l m n loungers [3,2]
            u parasol [2,2]   p planter [2,2]   T towel station [2,1]   L lifejacket locker [2,1]   v cowls [2,2]
            q table tennis [3,2]
     atrium Y grand stair [6,10] rising north to 4.5 m   Q glass lift [3,3] (to the west gallery)   i column
            s sofas [3,2]   o piano [3,3]   b café [5,2]   I guest services [5,2]   M ship's model [3,2]
     engine g generator set [5,12]   R overhaul [4,2]   K console [4,2]   U V pumps [2,1]   f purifiers [2,2]
            H workbench [4,1]   y manifold [4,1]   X stair [2,8] rising north to the catwalk
   "@layer 0" (walked over, no collision): t pool tiles [2,2]   c compass rose [6,6]
            x atrium medallion [8,8]   r rug [4,6]   e floor plates [4,4]
   "@layer 4.5": D gallery deck   + gallery rail   w catwalk   = catwalk rail
   "@layer 12" (hung from the deckhead): C chandelier [8,8] (landmark)   j work lamp   d ducts [2,8]
   Backdrop (backdrop.build): the sea to the horizon all round, the hull sides with their balcony decks, the
   superstructure's sides over the rest of the ship, the decks over the forward part with the bridge and the mast,
   the sports deck aft, the bow and the stern with the wake, the lifeboats outboard of the davits, islands, a liner
   and a yacht on the horizon. */
(function (IB) {
  'use strict';
  var R90 = Math.PI / 2, SEA = -30;
  function hh(a, b) { var h = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return h - Math.floor(h); }
  function isLido(g) {
    if (g._csK === undefined) { g._csK = false; for (var r = 0; r < g.h; r++) if (g.rows[r].indexOf('F') >= 0) { g._csK = true; break; } }
    return g._csK;
  }
  function bulkRow(g) {   // zone 2: the first row of the two-cell bulkhead (its engine face)
    if (g._csB === undefined) { g._csB = -1; for (var r = 1; r < g.h - 1; r++) if (g.rows[r][1] === '#' && g.rows[r][2] === '#' && g.rows[r][10] === '#') { g._csB = r; break; } }
    return g._csB;
  }
  function gateDist(g, c, r) {
    if (r !== 0 && r !== g.h - 1) return 99;
    var ch = r === 0 ? 'G' : 'E', a = -1, b = -1;
    for (var x = 0; x < g.w; x++) if (g.at(x, r) === ch) { if (a < 0) a = x; b = x; }
    return a < 0 ? 99 : Math.abs(c + 0.5 - (a + b + 1) / 2);
  }
  // the lifeboats: centred on these rows of the lido, a davit three rows either side
  var BOATS = [13, 27, 41, 55];
  function railPiece(r) {
    for (var i = 0; i < BOATS.length; i++) { var d = r - BOATS[i]; if (d === -3 || d === 3) return 'Rail_Davit'; if (d === 0) return 'Rail_Sign'; }
    var m = r % 12;
    return m === 6 ? 'Rail_Ring' : m === 9 ? 'Rail_Lamp' : 'Rail_A';
  }
  // the fronts' slices along a row (the gate's frame covers its five cells)
  function frontPiece(c, r, g) {
    var fore = r === 0, k = fore ? c : g.w - 1 - c;
    if (k === 1 || k === 7 || k === 13 || k === g.w - 2 || k === g.w - 8 || k === g.w - 14) return 'Fa_Pier';
    if (k === 9) return 'Fa_DoorL';
    if (k === 10) return 'Fa_DoorR';
    if (!fore && k >= 26 && k <= 28) return 'Fa_Sign' + (k - 26);
    if (fore && k >= 15 && k <= 17) return 'Fa_Sign' + (k - 15);
    return ['Fa_WinA', 'Fa_WinC', 'Fa_WinA'][Math.floor(hh(c, r) * 3)];
  }
  // shop slices along a wall line: a pier, then L M R in the module's own X order
  function shopPiece(i, rev) { var m = i % 4; if (m === 0) return 'At_Pier'; var p = 'LMR'[rev ? 3 - m : m - 1]; return ['Shop_' + p, 'ShopUp_' + p]; }
  function cornerTurn(c, r, g) { var n = r < g.h / 2, w = c < g.w / 2; return n ? (w ? 0 : -R90) : (w ? R90 : Math.PI); }
  var ERW = ['Er_Plain', 'Er_Pipes', 'Er_Plain', 'Er_Panel', 'Er_Tray', 'Er_Plain', 'Er_Lamp', 'Er_Sign', 'Er_Plain', 'Er_Pipes', 'Er_Lamp', 'Er_Tray'];
  function chooseWall(c, r, horiz, corner, hash, grid, face) {
    if (gateDist(grid, c, r) < 2.6) return null;   // the gate frame's legs stand here
    var lido = isLido(grid), W = grid.w, H = grid.h;
    if (face === 'corner' || face === 'none') {
      if (lido) return { piece: 'Corner_Deck', turn: cornerTurn(c, r, grid) };
      return { piece: 'Corner_In', turn: cornerTurn(c, r, grid) };
    }
    if (lido) {
      if (r === 0 || r === H - 1) return frontPiece(c, r, grid);
      return railPiece(r);
    }
    var B = bulkRow(grid), ch = grid.at(c, r);
    var solidC = function (x, y) { return '#GEZ'.indexOf(grid.at(x, y)) >= 0; };
    var nearCorner = [[1, 0], [-1, 0], [0, 1], [0, -1], [2, 0], [-2, 0], [0, 2], [0, -2]].some(function (d) {     // a slice by a corner
      var x = c + d[0], y = r + d[1];
      if (x < 0 || y < 0 || x >= W || y >= H || !solidC(x, y)) return false;
      var o = (!solidC(x + 1, y)) + (!solidC(x - 1, y)) + (!solidC(x, y + 1)) + (!solidC(x, y - 1));
      return o !== 1;
    });
    if (ch === 'Z') {   // the crew door's slices, L M R along the module's own X (the engine face is turned round)
      var c0 = c; while (grid.at(c0 - 1, r) === 'Z') c0--;
      var i3 = Math.max(0, Math.min(2, c - c0));
      return (face === 'N' ? 'Door_E' : 'Door_A') + 'LMR'[face === 'N' ? 2 - i3 : i3];
    }
    var atrium = r > B + 1 || (r === B + 1 && face === 'S');
    // the slices beside a corner are plain (nothing standing out to cross the corner's other wall)
    if (!atrium) return nearCorner ? 'Er_Plain' : ERW[(c * 7 + r * 5) % ERW.length];
    if (nearCorner) return 'At_Plain';
    if (r === B + 1 || r === H - 1) {   // the bulkhead's atrium face and the south wall: piers and panelled walls with art
      var k = r === H - 1 ? W - 1 - c : c;
      return k % 5 === 0 ? 'At_Pier' : ['At_WallA', 'At_WallB', 'At_WallC', 'At_WallB'][Math.floor(hh(c, r) * 4)];
    }
    // the side walls: shop fronts under the galleries and on them (the west wall reads north to south R M L)
    var i = r - (B + 2);
    return shopPiece(i, c === 0);
  }
  var WALLS = ['Rail_A', 'Rail_Ring', 'Rail_Lamp', 'Rail_Sign', 'Rail_Davit', 'Fa_WinA', 'Fa_WinC', 'Fa_DoorL', 'Fa_DoorR', 'Fa_Pier',
    'Fa_Sign0', 'Fa_Sign1', 'Fa_Sign2', 'Corner_Deck', 'Corner_In', 'Shop_L', 'Shop_M', 'Shop_R', 'ShopUp_L', 'ShopUp_M', 'ShopUp_R', 'At_Pier', 'At_WallA',
    'At_WallB', 'At_WallC', 'At_Plain', 'Door_AL', 'Door_AM', 'Door_AR', 'Door_EL', 'Door_EM', 'Door_ER', 'Er_Plain', 'Er_Pipes', 'Er_Panel', 'Er_Tray', 'Er_Sign', 'Er_Lamp'];

  // the glass lift: cab and landing doors (zones.js makeElevator), the gallery at 4.5 m
  var LIFT = { top: 4.5, wait: 4.0, speed: 1.4, cab: 'Lift_Cab', inner: [2.5, 2.5], floor: 0.06, wall: 2.4,
    doors: { cab: 'Lift_CabDoor', landing: 'Lift_LandDoor', width: 1.3, slide: 0.6, time: 0.8, cabZ: 1.29, landZ: [1.39, 1.45], half: 1.42 } };
  // repaints: lounger cushions (fabB 31 / fabS 34 / fabW 33), parasols (coral 12 / navy 10), sofas (fabV 62 / gold 14 / coral 12)
  var CUSH = { from: [31], to: [[31], [34], [33], [31]] };
  var SOFA = { from: [62], to: [[62], [14], [41], [62]] };
  function pf(size, pieces, extra) { return Object.assign({ size: size, pieces: pieces, kind: 'cover' }, extra || {}); }
  var SYMBOLS = {
    // ---- the lido
    'F': pf([10, 10], ['Landmark_Funnel'], { face: 0 }),
    'W': pf([8, 14], ['Pool'], { face: 0 }),
    'J': pf([3, 3], ['HotTub'], { rotate: 'random90' }),
    'B': pf([6, 3], ['PoolBar'], { face: 0 }),
    'l': pf([3, 2], ['Loungers_A'], { flip: true, paint: CUSH }),
    'm': pf([3, 2], ['Loungers_B'], { flip: true }),
    'n': pf([3, 2], ['Loungers_B'], { flip: true, paint: { from: [34], to: [[31], [33], [32]] } }),
    'u': pf([2, 2], ['Parasol'], { rotate: 'random90', paint: { from: [12], to: [[12], [10], [12], [26]] } }),
    'p': pf([2, 2], ['Planter'], { rotate: 'random90' }),
    'T': pf([2, 1], ['TowelStation'], { flip: true }),
    'L': pf([2, 1], ['JacketBox'], { flip: true }),
    'v': pf([2, 2], ['Cowls'], { rotate: 'random90' }),
    'q': pf([3, 2], ['PingPong'], { flip: true }),
    // ---- the atrium
    'Y': pf([6, 10], ['GrandStair'], { face: 0, kind: 'step' }),
    'Q': { size: [3, 3], pieces: ['Lift_Shaft'], face: -R90, kind: 'wall', elevator: LIFT },
    'i': { pieces: ['GColumn'], kind: 'cover' },
    's': pf([3, 2], ['Sofas_A'], { flip: true, paint: SOFA }),
    'o': pf([3, 3], ['Piano'], { rotate: 'random90' }),
    'b': pf([5, 2], ['CafeBar'], { flip: true }),
    'I': pf([5, 2], ['InfoDesk'], { flip: true }),
    'M': pf([3, 2], ['ShipModel'], { flip: true }),
    // ---- the engine room
    'g': pf([5, 12], ['Genset'], { flip: true }),
    'R': pf([4, 2], ['GensetService'], { flip: true }),
    'K': pf([4, 2], ['Console'], { flip: true }),
    'U': pf([2, 1], ['Pump_A'], { flip: true }),
    'V': pf([2, 1], ['Pump_B'], { flip: true }),
    'f': pf([2, 2], ['Purifier'], { rotate: 'random90' }),
    'H': pf([4, 1], ['Bench'], { flip: true }),
    'y': pf([4, 1], ['Manifold'], { flip: true }),
    'X': pf([2, 8], ['EStair'], { face: 0, kind: 'step' }),
    // ---- the 4.5 m decks and their rails
    'D': { deck: { thick: 0.45, color: '#E9E1D2', edge: '#CFA54A', under: '#E2D9C8', with: '+' } },
    '+': { pieces: ['GRailHalf'], full: 'GRailFull', links: '+', post: 'GRailPost', kind: 'wall' },
    'w': { deck: { thick: 0.3, color: '#7D868A', edge: '#F2C230', under: '#6E777D', with: '=' } },
    '=': { pieces: ['CRailHalf'], full: 'CRailFull', links: '=', post: 'CRailPost', kind: 'wall' },
    // ---- the floor layer (walked over)
    't': { size: [2, 2], pieces: ['PoolDeck'], rotate: 'random90', collide: false },
    'c': { size: [6, 6], pieces: ['Compass'], face: 0, collide: false },
    'x': { size: [8, 8], pieces: ['Medallion'], face: 0, collide: false },
    'r': { size: [4, 6], pieces: ['Rug'], flip: true, collide: false },
    'e': { size: [4, 4], pieces: ['Plates'], rotate: 'random90', collide: false },
    'z': { size: [4, 4], pieces: ['Rosette'], rotate: 0, collide: false },
    // art pass (layer 11.9): the engine room's steel deckhead
    'k': { size: [2, 2], pieces: ['Deckhead'], rotate: 0, collide: false },
    // ---- hung from the deckhead (@layer 12)
    'C': { size: [8, 8], pieces: ['Landmark_Chandelier'], face: 0, collide: false },
    'j': { pieces: ['WorkLamp'], collide: false },
    'd': { size: [2, 8], pieces: ['Ducts'], flip: true, collide: false }
  };
  var PIECES = WALLS.concat(['GateFrame', 'GateShutter', 'TrailWall', 'TrailWall_B', 'TrailWall_End', 'Hatch', 'Stand',
    'Lift_Cab', 'Lift_CabDoor', 'Lift_LandDoor', 'Hull_Side', 'Super_Side', 'Upper_Fwd', 'Hull_Bow', 'Hull_Stern', 'Lifeboat', 'Sea_A',
    'Island_A', 'Island_B', 'Far_Liner']);
  Object.keys(SYMBOLS).forEach(function (ch) {
    var d = SYMBOLS[ch];
    [].concat(d.pieces || [], d.full ? [d.full] : [], d.post ? [d.post] : []).forEach(function (n) { if (PIECES.indexOf(n) < 0) PIECES.push(n); });
  });

  /* only the zones the player can see are drawn: a zone shows while the player stands in it, or within 26 m of it and
     looking its way (zone 2 is closed in: from the lido it only shows through the open gate) */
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
  /* the ship and the sea (zones.js backdrop.build): the ocean to the horizon 30 m down; the hull sides from the stern
     to the bow with their balcony decks; along the lido the rails show it, elsewhere the superstructure's sides
     stand on it; the decks over the forward part, the sports deck aft; the bow, the stern and the wake; the lifeboats
     outboard of the lido's davits; islands and a liner on the horizon; below decks (zone 2) the outside is hidden */
  function buildShip(level, api) {
    var Z = level.zones, Z0 = Z[0], ZL = Z[Z.length - 1], hash = api.hash, n0 = level.root.children.length;
    var x0 = Z0.ox, x1 = Z0.ox + Z0.w, cx = (x0 + x1) / 2;
    var zS = Z0.oz + Z0.h, zN = ZL.oz;
    if (level.hatch) zN = Math.min(zN, level.hatch.z - 6);
    var aftEnd = zS + 24, fwdEnd = zN - 6, cz = (zN + aftEnd) / 2;
    /* the repeated pieces (the sea tiles, the hull and superstructure sides, the lifeboats) go into one instanced mesh
       per piece: a draw each, where the merged backdrop would split them into a mesh per 40 m tile */
    var THREE_ = (typeof window !== 'undefined' && window.THREE) || globalThis.THREE, A = IB.Assets, TH = IB.THEME_DEFS && IB.THEME_DEFS.cruiseship;
    var many = {};
    /* the light volume covers the zones only and repeats its edge outward: off the ship, beside the covered engine
       room's rows, it would read as no sky (the sea and the hull in a dark band to the horizon). The pieces out there
       use the kit material without the light volume: open sky everywhere. */
    var outMat = null;
    function outsideMat(base) {
      if (outMat || !base || !base.onBeforeCompile || !(base.userData && base.userData.look)) return outMat || base;
      outMat = base.clone();
      outMat.onBeforeCompile = function (sh, r) { base.onBeforeCompile(sh, r); sh.uniforms.uGridOn = { value: 0 }; if (sh.uniforms.uIndoor) sh.uniforms.uIndoor = { value: 0 }; };
      outMat.customProgramCacheKey = function () { return base.customProgramCacheKey() + 'nogrid'; };
      outMat.userData = Object.assign({}, base.userData);
      if (IB.Look && IB.Look.register) IB.Look.register(outMat);
      return outMat;
    }
    function put(n, x, y, z, yaw, s) { (many[n] || (many[n] = [])).push([x, y, z, yaw, s]); }
    // the ocean to well past the fog: 200 m swell tiles turned four ways
    for (var i = -4; i <= 4; i++) for (var j = -4; j <= 4; j++) {
      put('Sea_A', cx + i * 200, SEA + 0.03 * ((i + j + 8) % 3), cz + j * 200, Math.floor(hash(i + 3, j + 7) * 4) * R90, 1);
    }
    // the hull sides (deck edge down to the sea) and, off the lido, the superstructure's sides over them
    function lido(z) { return z > Z0.oz - 0.5 && z < Z0.oz + Z0.h + 0.5; }
    for (var z = aftEnd - 6; z > fwdEnd; z -= 12) {
      put('Hull_Side', x0, 0, z, -R90, 1); put('Hull_Side', x1, 0, z, R90, 1);
      if (!lido(z - 6) || !lido(z + 6)) { put('Super_Side', x0, 0, z, -R90, 1); put('Super_Side', x1, 0, z, R90, 1); }
    }
    api.add('Upper_Fwd', cx, 12, Z0.oz, 0, 1);
    api.add('Hull_Bow', cx, 0, fwdEnd, 0, 1);
    api.add('Hull_Stern', cx, 0, aftEnd, Math.PI, 1);
    // the lifeboats outboard of the davits
    BOATS.forEach(function (r) {
      put('Lifeboat', x0, 0, Z0.oz + r + 0.5, -R90, 1);
      put('Lifeboat', x1, 0, Z0.oz + r + 0.5, R90, 1);
    });
    var inst = [];
    Object.keys(many).forEach(function (n) {
      var L = many[n], full = TH && IB.themePiece ? IB.themePiece(TH, n) : null, geo = full && A && A.get ? A.get(full) : null;
      if (!THREE_ || !geo || !level.root) { L.forEach(function (q) { api.add(n, q[0], q[1], q[2], q[3], q[4]); }); return; }
      var im = new THREE_.InstancedMesh(geo, outsideMat(A.material(full)), L.length), m = new THREE_.Matrix4(), q4 = new THREE_.Quaternion(), up = new THREE_.Vector3(0, 1, 0);
      L.forEach(function (q, k) { q4.setFromAxisAngle(up, q[3]); im.setMatrixAt(k, m.compose(new THREE_.Vector3(q[0], q[1], q[2]), q4, new THREE_.Vector3(q[4], q[4], q[4]))); });
      im.frustumCulled = false; im.userData.noShadow = true; im.name = 'Ship_' + n;
      level.root.add(im); inst.push(im);
    });
    // the horizon: a volcanic island with its town and lighthouse, a low island, a liner and a yacht
    api.add('Island_A', cx - 430, SEA, cz - 260, 0.4, 1.3);
    api.add('Island_B', cx + 470, SEA, cz + 120, -0.9, 1.4);
    api.add('Island_B', cx - 520, SEA, cz + 330, 2.2, 1.1);
    api.add('Far_Liner', cx + 360, SEA, cz - 420, 2.6, 1.2);
    var outside = null, hidden = false;
    api.tick(function () {
      soloZones(level);
      var G = IB.Game;
      if (!G || G.level !== level || !G.player) return;
      if (!outside) {   // the meshes this backdrop added (the ship's outside and the sea) and the clouds
        var clouds = level.cloudMeshes || [];
        outside = level.root.children.slice(n0).filter(function (o) { return o.visible && (o.userData.staticMerge || clouds.indexOf(o) >= 0 || inst.indexOf(o) >= 0); });
      }
      var Z2 = level.zones[1], inside = !!Z2 && G.player.z < Z2.oz + Z2.h - 4;   // below decks, past the corridor's door
      if (inside !== hidden) { hidden = inside; outside.forEach(function (o) { o.visible = !inside; }); }
    });
  }

  IB.registerTheme({
    id: 'cruiseship', name: 'Coral Star Cruise Ship', family: 'kit-cruiseship', prefix: 'KIT_CRUISESHIP_',
    palette: ['#F06A4E', '#1F3A63', '#3FB7C9', '#D9A441'],
    // a bright Caribbean noon: deep blue overhead, pale turquoise haze on the horizon (the fog colour, so the sea runs
    // into the sky with no edge); zone 2 is under the 12 m deckhead (the lido's zone plan has none)
    env: {
      sky: ['#2F7FD0', '#CFEAF2'], fog: { color: '#CFEAF2', near: 140, far: 900, tierScale: true }, sun: [0.32, 0.88, 0.36], sunColor: '#FFF6E6',
      far: 1100, clouds: { y: [70, 110], count: 4, scale: [1.3, 2.2], lanes: [90, 150] }, ceiling: { height: 12, color: '#EDE6D8' }
    },
    // the lido's teak: planks along the ship with dark caulking, butt joints, weathered bays
    floor: {
      color: '#B98049', trail: '#8C2433', outside: '#B98049', checker: { every: 6, color: '#B27A44' },
      lines: [{ dir: 'z', every: 0.16, width: 0.014, color: '#4A3322', y: 0.008 }, { dir: 'x', every: 4.8, width: 0.012, color: '#5A3E28', y: 0.009 }],
      trailLines: [{ dir: 'x', every: 0.5, width: 0.02, color: '#6B1A26', y: 0.009 }]
    },
    wall: { height: 12, roof: '#EDE6D8', facing: 'open', choose: chooseWall, cols: true,
      heightAt: function (c, r, g) { return isLido(g) && r > 0 && r < g.h - 1 ? 1.2 : 12; },
      passage: { ch: 'Z', solid: [[3.0, 12]] } },
    symbols: SYMBOLS,
    gate: { frame: 'GateFrame', shutter: 'GateShutter', height: 3.3, shutterHeight: 3.05 },
    // the crew corridor between the decks: cabin doors, prints, the deck plan, an extinguisher
    trail: { wall: 'TrailWall', height: 2.8, end: 'TrailWall_End', variants: ['TrailWall', 'TrailWall_B', 'TrailWall', 'TrailWall', 'TrailWall_B'] },
    hatch: 'Hatch', stand: 'Stand',
    backdrop: { build: buildShip },
    budget: { prop: 6500, landmark: 8000, total: 100000 },
    allPieces: function () { return PIECES.slice(); },
    borrowed: function () { return []; },
    levels: {
      cruiseship: {
        name: 'Coral Star Cruise Ship',
        intro: 'Robots have taken the Aurora Serenade at sea. Clear the lido deck round the funnel and the pool, then go below: the grand atrium, its galleries and the glass lift, and through the crew door into the engine room.',
        zones: [
          { map: 'cruiseship_1', label: 'The lido deck', ceiling: false, waves: [
            [['crawler', 24], ['gunner', 12], ['drone', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 15], ['drone', 6], ['gunner', 10], ['soldier', 7], ['blader', 5]],
            [['crawler', 20], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 8], ['blader', 5]],
            [['crawler', 21], ['gunner', 10], ['drone', 6], ['soldier', 9], ['blader', 6]]] },
          { map: 'cruiseship_2', label: 'The atrium and the engine room', ceiling: 'plain', floor: { color: '#E9E1D2', checker: { every: 1, color: '#D8CBB4' } }, waves: [
            [['crawler', 18], ['gunner', 10], ['drone', 5], ['soldier', 6]],
            [['crawler', 16], ['drone', 7], ['gunner', 9], ['soldier', 7], ['blader', 5]],
            [['crawler', 20], ['gunner', 10], ['bomber', 2], ['soldier', 8], ['blader', 5]],
            [['crawler', 23], ['drone', 7], ['gunner', 9], ['soldier', 9], ['blader', 5]],
            [['crawler', 20], ['gunner', 10], ['bomber', 2], ['drone', 3], ['soldier', 6], ['blader', 6]]] }
        ]
      }
    }
  });
})(typeof window !== 'undefined' ? (window.IB = window.IB || {}) : (globalThis.IB = globalThis.IB || {}));
