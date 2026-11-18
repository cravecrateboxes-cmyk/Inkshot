/* Theme: Skyscraper Construction Site (kit-towersite) -- map 69: the top of the Meridian Tower under construction,
   170 m over the city on a clear warm afternoon, taken by the robots. Not the office tower's finished floors or the
   spire's white diagrid and gardens: raw concrete, plywood and yellow formwork, rusty rebar, red-primed steel, the
   tower crane's yellow lattice, hi-vis orange, safety green netting, and the whole city below on every side. Two
   zones, two wings of the tower joined by a scaffold bridge:
   1 Level 41 (56 x 60, open sky): the poured slab with its pour bays and saw cuts, the next floor's columns in their
     forms, in their rebar cages or freshly struck, the tower crane (landmark: the lattice mast through its climbing
     collar, the cab, the jib over the floor with a bundle of rebar in the hook, the counter-jib and its weights), the
     next slab's deck going on over the north-east corner at 4.2 m on its props (the scaffold stair and the hoist go up
     to it), the site office, the welding bay, rebar and plywood in their work areas, pallets of cement, a skip, the
     generator; rebar mats and hole covers on the slab.
   2 Level 42 (56 x 60, open sky): the steel frame going up round the concrete core (landmark: the core and its
     self-climbing formwork with the branded screens and the placing boom), red-primed columns, the beams of the next
     floor overhead, a decked bay at 4.2 m with its hoist and stair, girder stacks, decking bundles, a scissor lift,
     the stud-welding station, the welding bay.
   The edges (the ring): the edge protection's mesh panels on their posts and toe boards, the catch fans and debris
   netting below the slab's edge, signs, floodlights, cable bridges and loading bays: the drop and the city beyond
   them. Built by blender/fam_kit_towersite.py (ts_edge.py, ts_site.py on nm_kit.py / nm58_kit.py / nm66_kit.py /
   nm6869_kit.py); zone layouts by tools/towersite_zones.py.

   Floor plan (1 cell = 1 m; prefab sizes [x, z] as modelled):
     # the edge (Edge_A / _B / _Sign / _Light / _Cable / _Bay, Edge_Corner)
     K tower crane [6,6] (landmark, zone 1, with its top)   C core [12,10] (landmark, zone 2, with its jump form)
     Q hoist [3,3] (its gates north, to the 4.2 m deck)   X scaffold stair [3,8] rising north to 4.2 m
     u v w columns: in forms, struck, rebar cage   H J steel columns   i j shoring props [2,2]
     O site office [6,3]   W welding bay [5,4]   n stud welding [3,2]   R rebar [4,2]   y Y plywood / formwork panels [2,2]
     b B cement / blocks [2,2]   k skip [4,2]   T formwork table [3,3]   g generator [3,2]   o cable drum [2,2]
     L girder stack [6,2]   d decking bundle [3,2]   l scissor lift [3,2]
   "@layer 0" (walked over): r rebar mat [4,4]   c hole cover [2,2]
   "@layer 4.2": D formwork deck (zone 1)   F steel deck (zone 2)   + their edge protection   M steel beams [8,8] (overhead)
   Below and beyond (theme.below, zones.js buildCityBelow; backdrop.build): the street grid 170 m down under a warm
   haze, the tower's own lower floors, blocks and towers out to the horizon, a neighbour going up with its crane, a
   finished supertall with a gilt crown, the TV tower; the city's towers massed (theme.below.massing: podiums, set-back
   tiers, plant rooms, crowns, spires and masts). The slab pass (backdrop.build, no collision): rebar mats, formwork
   and plywood stacks, pallets, cable runs, puddles and setting-out marks in work-site clusters (blender/ts_pass.py). */
(function (IB) {
  'use strict';
  var R90 = Math.PI / 2, DEPTH = 170;
  function hh(a, b) { var h = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return h - Math.floor(h); }
  function gateDist(g, c, r) {
    if (r !== 0 && r !== g.h - 1) return 99;
    var ch = r === 0 ? 'G' : 'E', a = -1, b = -1;
    for (var x = 0; x < g.w; x++) if (g.at(x, r) === ch) { if (a < 0) a = x; b = x; }
    return a < 0 ? 99 : Math.abs(c + 0.5 - (a + b + 1) / 2);
  }
  function cornerTurn(c, r, g) { var n = r < g.h / 2, w = c < g.w / 2; return n ? (w ? 0 : -R90) : (w ? R90 : Math.PI); }
  // the loading bays (pairs of cells along a side), counted from the north-west corner clockwise
  function bayAt(c, r, g) { return ((c === 0 && (r === 30 || r === 31)) || (c === g.w - 1 && (r === 44 || r === 45)) || (r === g.h - 1 && (c === 12 || c === 13))); }
  function chooseWall(c, r, horiz, corner, hash, grid, face) {
    if (gateDist(grid, c, r) < 2.6) return null;   // the gantry's towers stand here
    if (face === 'corner' || face === 'none') return { piece: 'Edge_Corner', turn: cornerTurn(c, r, grid) };
    if (bayAt(c, r, grid)) return 'Edge_Bay';
    var k = (c === 0 || c === grid.w - 1) ? r : c, side = c === 0 ? 0 : c === grid.w - 1 ? 1 : r === 0 ? 2 : 3;
    var m = (k + side * 5) % 22;
    if (m === 7) return 'Edge_Sign';
    if (m === 15) return 'Edge_Light';
    if (m === 19 && side % 2 === 0) return 'Edge_Cable';
    return k % 2 ? 'Edge_B' : 'Edge_A';
  }
  var DRESSING = ['Mat_A', 'Mat_B', 'Sheets_A', 'Sheets_B', 'Skid_A', 'Skid_B', 'Cables', 'Puddle_A', 'Puddle_B', 'Marks_A', 'Marks_B'];
  var WALLS = ['Edge_A', 'Edge_B', 'Edge_Sign', 'Edge_Light', 'Edge_Cable', 'Edge_Bay', 'Edge_Corner'];

  var HOIST = { top: 4.2, wait: 4.0, speed: 1.2, cab: 'Hoist_Cab', inner: [2.5, 2.5], floor: 0.06, wall: 2.4,
    doors: { cab: 'Hoist_CabDoor', landing: 'Hoist_LandDoor', width: 1.3, slide: 0.6, time: 0.8, cabZ: 1.29, landZ: [1.39, 1.45], half: 1.42 } };
  function pf(size, pieces, extra) { return Object.assign({ size: size, pieces: pieces, kind: 'cover' }, extra || {}); }
  var SYMBOLS = {
    'K': pf([6, 6], ['Landmark_Crane'], { face: 0, with: { Landmark_Crane: ['Landmark_CraneTop'] } }),
    'C': pf([12, 10], ['Landmark_Core'], { face: 0, kind: 'wall', with: { Landmark_Core: ['Landmark_CoreTop'] } }),
    'Q': { size: [3, 3], pieces: ['Hoist_Shaft'], face: Math.PI, kind: 'wall', elevator: HOIST },
    'X': pf([3, 8], ['ScaffStair'], { face: 0 }),
    'u': { pieces: ['Col_Form'], kind: 'cover' },
    'v': { pieces: ['Col_Bare'], kind: 'cover', rotate: 'random90' },
    'w': { pieces: ['Col_Rebar'], kind: 'cover', rotate: 'random90' },
    'H': { pieces: ['SteelCol_A'], kind: 'cover' },
    'J': { pieces: ['SteelCol_B'], kind: 'cover', rotate: 'random90' },
    'i': pf([2, 2], ['Props_A'], { rotate: 'random90' }),
    'j': pf([2, 2], ['Props_B'], { rotate: 'random90' }),
    'O': pf([6, 3], ['SiteOffice'], { flip: true }),
    'W': pf([5, 4], ['WeldBay'], { flip: true }),
    'n': pf([3, 2], ['StudStation'], { flip: true }),
    'R': pf([4, 2], ['RebarStack'], { flip: true }),
    'y': pf([2, 2], ['PlyStack'], { rotate: 'random90' }),
    'Y': pf([2, 2], ['PlyStack_B'], { rotate: 'random90' }),
    'b': pf([2, 2], ['Pallets'], { rotate: 'random90' }),
    'B': pf([2, 2], ['Pallets_B'], { rotate: 'random90' }),
    'k': pf([4, 2], ['Skip'], { flip: true }),
    'T': pf([3, 3], ['FormTable'], { rotate: 'random90' }),
    'g': pf([3, 2], ['Generator'], { flip: true }),
    'o': pf([2, 2], ['CableDrum'], { rotate: 'random90' }),
    'L': pf([6, 2], ['GirderStack'], { flip: true }),
    'd': pf([3, 2], ['DeckBundle'], { flip: true }),
    'l': pf([3, 2], ['ScissorLift'], { flip: true }),
    'r': { size: [4, 4], pieces: ['RebarMat'], rotate: 'random90', collide: false },
    'c': { size: [2, 2], pieces: ['Cover'], rotate: 'random90', collide: false },
    'D': { deck: { thick: 0.3, color: '#D49A55', edge: '#F4C21A', under: '#A36F38', with: '+' } },
    'F': { deck: { thick: 0.25, color: '#B8BEC1', edge: '#B5452F', under: '#8E969B', with: '+' } },
    '+': { pieces: ['DRailHalf'], full: 'DRailFull', links: '+', post: 'DRailPost', kind: 'wall' },
    'M': { size: [8, 8], pieces: ['Beams'], face: 0, collide: false }
  };
  var PIECES = WALLS.concat(['GateFrame', 'GateShutter', 'TrailWall', 'TrailWall_B', 'TrailWall_C', 'TrailWall_End', 'Hatch', 'Stand',
    'Hoist_Cab', 'Hoist_CabDoor', 'Hoist_LandDoor', 'Tower_Build', 'Tower_Glass', 'Tower_Needle', 'Tower_Block', 'Tower_Office', 'Tower_Slab']).concat(DRESSING);
  Object.keys(SYMBOLS).forEach(function (ch) {
    var d = SYMBOLS[ch], list = (d.pieces || []).slice();
    if (d.full) list.push(d.full);
    if (d.post) list.push(d.post);
    if (d.with) Object.keys(d.with).forEach(function (n) { list = list.concat(d.with[n]); });
    list.forEach(function (n) { if (PIECES.indexOf(n) < 0) PIECES.push(n); });
  });

  /* the skyline's own towers on the city below (theme.below draws the streets, the blocks and the far towers): a
     neighbour going up with its luffing crane, a finished supertall with a gilt crown, the TV tower, mid towers */
  /* the slabs' work (walked over, no collision, all low): rebar mats laid out, formwork and plywood stacked on
     bearers, pallets, cable runs through their protectors, rain standing in the low spots, the setting-out painted
     on the slab; gathered into work sites round the formwork tables, the rebar, the columns going up and the plant,
     a few puddles and marks over the open slab between them */
  function slabPass(level, api) {
    var DRESS = { Mat_A: [4, 3], Mat_B: [4, 3], Sheets_A: [3, 2], Sheets_B: [3, 2], Skid_A: [2, 1], Skid_B: [3, 2], Cables: [5, 1], Puddle_A: [4, 2],
      Puddle_B: [3, 2], Marks_A: [3, 3], Marks_B: [4, 2] };
    level.zones.forEach(function (Z, zi) {
      var g = Z.grid, L = (g.layers || [])[0], used = {};
      function free(c, r) { return g.at(c, r) === '.' && (!L || L.at(c, r) === '.') && !used[c + ',' + r]; }
      function fits(cx, cz, w, h) {
        var c0 = Math.round(cx - w / 2), r0 = Math.round(cz - h / 2);
        for (var r = r0; r < r0 + h; r++) for (var c = c0; c < c0 + w; c++) if (!free(c, r) || g.at(c, r - 1) === 'S' || g.at(c, r + 1) === 'S') return false;
        for (r = r0; r < r0 + h; r++) for (c = c0; c < c0 + w; c++) used[c + ',' + r] = 1;
        return true;
      }
      function near(c, r, set, d) { for (var dr = -d; dr <= d; dr++) for (var dc = -d; dc <= d; dc++) if (set.indexOf(g.at(c + dc, r + dr)) >= 0) return true; return false; }
      function put(n, cx, cz, turn) {
        var sz = DRESS[n], w = turn ? sz[1] : sz[0], h = turn ? sz[0] : sz[1];
        if (!fits(cx, cz, w, h)) return false;
        api.add(n, Z.ox + cx, 0.008, Z.oz + cz, turn ? R90 : 0, 1);
        return true;
      }
      for (var r = 2; r < g.h - 2; r += 2) for (var c = 2; c < g.w - 2; c += 2) {
        var h = hh(c * 3 + zi * 41, r * 7 + 5), t = hh(r, c) < 0.5, x = c + 1, z = r + 1;
        var n1 = 0.5 + 0.5 * Math.sin(c * 0.21 + zi * 2) * Math.cos(r * 0.17 - 0.4);
        if (near(c, r, 'RTyYbBLdkW', 2)) {          // the formwork, rebar and materials sites
          if (h < 0.25) put(h < 0.12 ? 'Mat_A' : 'Mat_B', x, z, t);
          else if (h < 0.45) put(h < 0.35 ? 'Sheets_A' : 'Sheets_B', x, z, t);
          else if (h < 0.62) put(h < 0.53 ? 'Skid_A' : 'Skid_B', x, z, t);
        } else if (near(c, r, 'uvwHJij', 2)) {      // columns going up: their setting-out, a pallet, a puddle at the foot
          if (h < 0.3) put('Marks_A', x, z, false);
          else if (h < 0.45) put('Skid_A', x, z, t);
          else if (h < 0.55) put('Puddle_B', x, z, t);
        } else if (near(c, r, 'goln', 2)) {         // the plant's cable runs
          if (h < 0.6) put('Cables', x, z, t);
        } else if (n1 > 0.78 && h < 0.45) put(h < 0.25 ? 'Puddle_A' : 'Puddle_B', x, z, t);
        else if (h < 0.06) put('Marks_B', x, z, t);
        else if (h < 0.1) put('Sheets_A', x, z, t);
      }
    });
  }
  function buildTowers(level, api) {
    slabPass(level, api);
    var Z = level.zones, Z0 = Z[0], ZL = Z[Z.length - 1];
    var cx = Z0.ox + Z0.w / 2, cz = (Z0.oz + Z0.h + ZL.oz) / 2, y = -DEPTH;
    api.add('Tower_Build', cx - 120, y, cz - 40, 0.3, 1);
    api.add('Tower_Glass', cx + 150, y, cz - 160, -0.2, 1);
    api.add('Tower_Needle', cx - 260, y, cz - 330, 0, 1);
    api.add('Tower_Block', cx + 130, y, cz + 110, 0.6, 1);
    api.add('Tower_Block', cx - 150, y, cz + 170, -0.4, 1.1);
    api.add('Tower_Build', cx + 320, y, cz + 260, 1.9, 0.95);
    api.add('Tower_Block', cx + 260, y, cz - 20, 1.2, 0.9);
    api.add('Tower_Glass', cx - 340, y, cz + 40, 2.4, 0.85);
    // office slabs and residential towers round the site at every distance, so the skyline has set-backs and crowns
    // all round, not only the four landmarks
    api.add('Tower_Office', cx + 210, y, cz + 30, 0.9, 1.2);
    api.add('Tower_Office', cx - 230, y, cz - 150, 2.1, 1.1);
    api.add('Tower_Office', cx + 70, y, cz + 290, 0.2, 1.3);
    api.add('Tower_Slab', cx - 120, y, cz + 270, 1.3, 1.25);
    api.add('Tower_Slab', cx + 290, y, cz - 120, 0.4, 1.2);
    api.add('Tower_Slab', cx - 300, y, cz - 60, 2.8, 1.3);
    api.add('Tower_Block', cx + 40, y, cz - 310, 0.1, 1.15);
    api.tick(function () {
      var G = IB.Game;
      if (!G || G.level !== level || !G.player) return;
      var p = G.player, fz = -Math.cos(p.yaw || 0);
      level.zones.forEach(function (z) {
        var top = z.oz, bot = z.oz + z.h, d;
        if (p.z >= top && p.z <= bot) z.group.visible = true;
        else if (p.z < top) { d = top - p.z; z.group.visible = d < 40 && fz > -0.3; }
        else { d = p.z - bot; z.group.visible = d < 40 && fz < 0.3; }
      });
    });
  }

  IB.registerTheme({
    id: 'towersite', name: 'Skyscraper Construction Site', family: 'kit-towersite', prefix: 'KIT_TOWERSITE_',
    palette: ['#F2B91E', '#B5452F', '#BDB9B0', '#F27322'],
    // a clear warm afternoon: blue overhead going to a warm haze at the horizon (the fog colour); no ceiling anywhere
    env: {
      sky: ['#3F7EC4', '#EEDCC4'], fog: { color: '#EEDCC4', near: 160, far: 1100, tierScale: true }, sun: [0.5, 0.62, 0.6], sunColor: '#FFE8C8',
      far: 1400, clouds: { y: [30, 80], count: 4, scale: [1.4, 2.4], lanes: [70, 160] }, ceiling: null
    },
    // the poured slab: pour bays in two greys, saw cuts every 6 m, the setting-out lines
    floor: {
      color: '#BDB9B0', trail: '#B88A55', outside: '#BDB9B0', checker: { every: 6, color: '#B3AFA6' },
      lines: [{ dir: 'x', every: 6, width: 0.02, color: '#8E8A82', y: 0.008 }, { dir: 'z', every: 6, width: 0.02, color: '#8E8A82', y: 0.009 },
        { dir: 'z', every: 8, width: 0.012, color: '#2F7FC1', y: 0.01 }],
      trailLines: [{ dir: 'x', every: 0.23, width: 0.02, color: '#7D5A35', y: 0.009 }]
    },
    wall: { height: 1.2, roof: '#9B978E', facing: 'open', choose: chooseWall, cols: true },
    symbols: SYMBOLS,
    gate: { frame: 'GateFrame', shutter: 'GateShutter', height: 3.3, shutterHeight: 3.05 },
    // the scaffold bridge between the wings: mesh, debris net, a sign; trusses under the boards
    trail: { wall: 'TrailWall', height: 1.2, end: 'TrailWall_End', variants: ['TrailWall', 'TrailWall', 'TrailWall_B', 'TrailWall', 'TrailWall_C', 'TrailWall_B'] },
    hatch: 'Hatch', stand: 'Stand',
    backdrop: { build: buildTowers },
    below: {
      depth: DEPTH, haze: '#E8D6C2', hazeTop: 0.06, hazeBottom: 0.34, hazeDist: [160, 800, 0.9], hazeMax: 1,
      glass: '#5C7A96', facade: '#CFC8BC', roof: '#8E8A84', street: '#5E5E62',
      blocks: ['#C9B49A', '#A58F7B', '#9FB2C4', '#D6CDBD', '#8E9DAE', '#B9A48E', '#C4A88E', '#98A898'],
      extent: 600, detail: 230, horizon: 1400, massing: true,
      bridges: true, bridgeHole: [2.6, -1.15, 1.6],
      far: { count: 34, radius: [700, 1200], height: [-140, 60], width: [24, 52] }
    },
    budget: { prop: 6500, landmark: 8000, total: 100000 },
    allPieces: function () { return PIECES.slice(); },
    borrowed: function () { return []; },
    levels: {
      towersite: {
        name: 'Skyscraper Construction Site',
        intro: 'Robots have taken the Meridian Tower site, 170 m over the city. Clear level 41 round the tower crane and the formwork, cross the scaffold bridge, then take level 42 and the steel going up round the core. Stay inside the edge protection.',
        zones: [
          { map: 'towersite_1', label: 'Level 41', waves: [
            [['crawler', 24], ['gunner', 12], ['drone', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 19], ['drone', 6], ['gunner', 10], ['soldier', 8], ['blader', 5]],
            [['crawler', 20], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 8], ['blader', 5]],
            [['crawler', 21], ['gunner', 10], ['drone', 6], ['soldier', 9], ['blader', 6]]] },
          { map: 'towersite_2', label: 'Level 42', waves: [
            [['crawler', 18], ['gunner', 10], ['drone', 5], ['soldier', 6]],
            [['crawler', 16], ['drone', 7], ['gunner', 9], ['soldier', 7], ['blader', 5]],
            [['crawler', 20], ['gunner', 10], ['bomber', 2], ['soldier', 8], ['blader', 5]],
            [['crawler', 23], ['drone', 7], ['gunner', 9], ['soldier', 9], ['blader', 5]],
            [['crawler', 24], ['gunner', 10], ['bomber', 2], ['drone', 3], ['soldier', 7], ['blader', 6]]] }
        ]
      }
    }
  });
})(typeof window !== 'undefined' ? (window.IB = window.IB || {}) : (globalThis.IB = globalThis.IB || {}));
