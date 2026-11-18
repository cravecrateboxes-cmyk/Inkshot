/* Theme: Arden Falls (kit-hydrodam) -- a made-up hydro power station in a pine canyon on a clear cold morning: the
   concrete arch dam filling the sky to the north with white water thundering down its spillway, the brick
   powerhouse at its foot, the tailrace river below the yard's parapets. Two zones; the player travels north, from
   the yard through the loading passage into the turbine hall.
   1 The tailrace yard (open air): the gantry crane over the draft tube gate slots (landmark: portal legs on rail
     bogies, the box girders, the crab and its cab, a stoplog hanging from the hook beam), four step-up transformers
     in front of the powerhouse, the switchyard in the east (gantries with insulator strings, breakers), jersey
     barriers, parked service cars, stoplog stacks, flood light poles; the powerhouse front along the north, the
     rock cut along the west, the river parapets along the south and east.
   2 The turbine hall (roofed at 12 m): three generator units across the north half with their inlet valves at the
     penstock wall and governor units beside them, the turbine runner out on its repair cradle in the erection bay
     (landmark), the bridge crane across the hall at 8 m, the west gallery at 4 m with the control room on it, the
     switchgear along the east wall.
   Built by blender/fam_kit_hydrodam.py (hd_*.py, shared shapes nk_lib.py); zone layers by tools/hydrodam_zones.py.

   Floor plan symbols (1 cell = 1 m; prefab sizes [x, z] as modelled; built-ins # S P E G a h):
     # zone edge (the powerhouse front, the rock cut, the river parapets, the hall walls; wall chooser below)
     X gantry crane [10,8] (landmark, with Landmark_GantryTop)   Z turbine runner [8,8] (landmark)   U generator unit [8,8]
     (with Unit_Top)   R transformer [4,3]   Y switchyard gantry [2,2]   b breaker [2,1]   L stoplogs [6,1]
     J jersey barrier [2,1]   C parked car [3,5] (kit-parking, repainted)   V inlet valve [3,3]   O governor [2,2]
     K switchgear [3,1]   g gas bottle rack [2,1]   n portable barrier   l flood light pole   d drums   c crates
     w cable reel   o tool chest   m work light   i gallery column   s stair [2,7] rising north   j stair [2,7] rising west
   "@layer 0.01" floor marks: ^ walkway line (runs)   / hatching   % trench cover
   "@layer 0.02" wall-art codes on the edge cells (data): zone 1 d powerhouse door, p brick pier, l lamp post,
     r life ring, s warning board; zone 2 c steel column, w window, D door, f fire point, p penstock wall
   "@layer 4": D the hall gallery / the yard walkway   + its rail (links)   r control room [6,4] (facing the hall); deck props c d
   "@layer 8": the bridge crane: e end truck [2,6] (west)   f end truck (east)   q girder module [2,6]   Q crab [10,6]
   Yard pass (backdrop.build, no collision): transformer bays (bunds), cable trenches, parking bays, KEEP CLEAR boxes,
   the gantry's travel rails, two coned-off work sites (blender/hd_pass.py).
   Backdrop (backdrop.build): the river round the yard 6 m down, the canyon walls with pines, the arch dam to the
   north with its spillway bays, the powerhouse roof over the hall and the passage, transmission towers. */
(function (IB) {
  'use strict';
  var R90 = Math.PI / 2, RIVER = -6.2;
  function hh(a, b) { var h = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return h - Math.floor(h); }

  // ---------------------------------------------------------------- walls
  function kindOf(g) {   // zone 2 holds the generator units
    if (g._hdK === undefined) { g._hdK = 'yard'; for (var r = 0; r < g.h; r++) if (g.rows[r].indexOf('U') >= 0) { g._hdK = 'hall'; break; } }
    return g._hdK;
  }
  function artOf(grid) {
    if (grid._hdA === undefined) { grid._hdA = null; (grid.layers || []).forEach(function (l) { if (Math.abs(l.y - 0.02) < 1e-6) grid._hdA = l; }); }
    return grid._hdA;
  }
  function gateDist(g, c, r) {
    if (r !== 0 && r !== g.h - 1) return 99;
    var ch = r === 0 ? 'G' : 'E', a = -1, b = -1;
    for (var x = 0; x < g.w; x++) if (g.at(x, r) === ch) { if (a < 0) a = x; b = x; }
    return a < 0 ? 99 : Math.abs(c + 0.5 - (a + b + 1) / 2);
  }
  // the corner pier sits at the inner corner of the cell: turn the NW-modelled piece to the corner it stands in
  function cornerTurn(c, r, g) { var n = r < g.h / 2, w = c < g.w / 2; return n ? (w ? 0 : -R90) : (w ? R90 : Math.PI); }
  var YARD = { d: 'PH_Door', p: 'PH_Pier' }, RIV = { l: 'Par_Lamp', r: 'Par_Ring', s: 'Par_Sign' };
  var HALL = { c: 'Hall_Col', w: 'Hall_Win', D: 'Hall_Door', f: 'Hall_Panel', p: 'Hall_Pen' };
  function chooseWall(c, r, horiz, corner, hash, grid, face) {
    if (gateDist(grid, c, r) < 2.6) return null;   // the gate portal stands here
    var hall = kindOf(grid) === 'hall', A = artOf(grid), code = A ? A.at(c, r) : '.';
    if (face === 'corner' || face === 'none') {
      var style = hall ? 'Corner_Hall' : (r === 0 ? 'Corner_PH' : 'Corner_Par');
      return { piece: style, turn: cornerTurn(c, r, grid) };
    }
    if (hall && (r === 0 || r === grid.h - 1) && (c === 1 || c === grid.w - 2)) return 'Hall_End';   // nothing proud beside a corner
    if (hall) return HALL[code] || (r === 0 || r === grid.h - 1 ? 'Hall_Panel' : 'Hall_Win');
    if (r === 0) return YARD[code] || 'PH_Win';
    if (c === 0) return ['Rock_A', 'Rock_B', 'Rock_C'][Math.floor(hash(c * 7 + 3, r * 13 + 1) * 3)];
    return RIV[code] || 'Par_A';
  }
  var WALLS = ['PH_Win', 'PH_Pier', 'PH_Door', 'Par_A', 'Par_Lamp', 'Par_Ring', 'Par_Sign', 'Rock_A', 'Rock_B', 'Rock_C',
    'Hall_Win', 'Hall_Col', 'Hall_Panel', 'Hall_Door', 'Hall_Pen', 'Hall_End', 'Corner_PH', 'Corner_Hall', 'Corner_Par'];

  // ---------------------------------------------------------------- paint jobs (palette cells: hd_base.py order)
  // stoplogs and drums: blue (26, 27) or green / red
  var LOGS = { from: [26, 27], to: [[26, 27], [20, 21], [26, 27], [24, 25]] };
  var KP = 'KIT_PARKING_';
  var CAR = { from: [48], to: [[48], [49], [52], [53], [54], [56], [57], [58], [59], [53], [54]] };   // kit-parking paint cells
  function kp(list) { return list.map(function (n) { return KP + n; }); }

  function pf(size, pieces, extra) { return Object.assign({ size: size, pieces: pieces, kind: 'cover' }, extra || {}); }
  function cell(pieces, extra) { return Object.assign({ pieces: pieces, rotate: 'random90', kind: 'cover' }, extra || {}); }
  function flat(pieces, extra) { return Object.assign({ pieces: pieces, collide: false }, extra || {}); }

  var SYMBOLS = {
    // ---- landmarks
    'X': pf([10, 8], ['Landmark_Gantry'], { face: 0, with: { Landmark_Gantry: ['Landmark_GantryTop'] } }),
    'Z': pf([8, 8], ['Landmark_Runner'], { face: 0 }),
    'U': pf([8, 8], ['Landmark_Unit'], { face: 0, with: { Landmark_Unit: ['Unit_Top'] } }),
    // ---- the yard
    'R': pf([4, 3], ['Transformer'], { face: 0, with: { Transformer: ['Transformer_Top'] } }),
    'Y': pf([2, 2], ['YardGantry'], { face: 0 }),
    'b': pf([2, 1], ['Breaker'], { flip: true }),
    'L': pf([6, 1], ['Stoplogs'], { flip: true, paint: LOGS }),
    'J': pf([2, 1], ['Jersey'], { flip: true }),
    'C': pf([3, 5], kp(['Sedan', 'Hatchback', 'SUV']), { flip: true, paint: CAR }),
    'l': { pieces: ['LightPole'], kind: 'cover' },
    // ---- the hall
    'V': pf([3, 3], ['InletValve'], { face: 0 }),
    'O': pf([2, 2], ['Governor'], { flip: true }),
    'K': pf([3, 1], ['Cabinet'], { orient: 'wall' }),
    // ---- both
    'g': pf([2, 1], ['GasRack'], { flip: true }),
    'n': cell(['Barrier']),
    'd': cell(['Drums_A', 'Drums_B'], { paint: LOGS }),
    'c': cell(['Crate_A', 'Crate_B']),
    'w': cell(['CableReel']),
    'o': cell(['Toolbox']),
    'm': cell(['WorkLight']),
    'i': { pieces: ['DeckColumn'], kind: 'cover' },
    // ---- the gallery: stairs, deck, rails, the control room (layer 4)
    's': pf([2, 7], ['Stair'], { face: 0, kind: 'step' }),
    'j': pf([2, 7], ['Stair'], { face: R90, kind: 'step' }),
    'D': { deck: { thick: 0.4, color: '#8E949A', edge: '#E5A92A', under: '#6E7479', with: '*' } },
    '+': { pieces: ['RailHalf'], full: 'RailFull', links: '+', post: 'RailPost', kind: 'wall' },
    'r': pf([6, 4], ['ControlRoom'], { face: R90 }),
    // ---- the bridge crane (layer 8): overhead, no collision
    'e': flat(['Crane_End'], { size: [2, 6], face: 0 }),
    'f': flat(['Crane_End'], { size: [2, 6], face: Math.PI }),
    'q': flat(['Crane_Girder'], { size: [2, 6], face: 0 }),
    'Q': flat(['Landmark_CraneMid'], { size: [10, 6], face: 0 }),
    // ---- floor marks (layer 0.01)
    '^': flat(['F_Line'], { rotate: 'run' }),
    '/': flat(['F_Hatch']),
    '%': flat(['F_Trench'], { rotate: 'run' })
  };

  // ---------------------------------------------------------------- the backdrop: river, canyon, dam, roof
  function buildDam(level, api) {
    var Z = level.zones, hash = api.hash, x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9;
    Z.forEach(function (z) { x0 = Math.min(x0, z.ox); x1 = Math.max(x1, z.ox + z.w); z0 = Math.min(z0, z.oz); z1 = Math.max(z1, z.oz + z.h); });
    if (level.hatch) z0 = Math.min(z0, level.hatch.z - 6);
    var cx = (x0 + x1) / 2, Z1 = Z[0], Z2 = Z[Z.length - 1];
    // the river below the yard's parapets and on downstream (40 m tiles)
    for (var i = -5; i <= 5; i++) for (var j = -2; j <= 6; j++) {
      var tz = Z1.oz + j * 40;
      api.add(hash(i + 7, j + 3) < 0.5 ? 'River_A' : 'River_B', cx + i * 40, RIVER, tz, Math.floor(hash(i + 1, j + 2) * 4) * R90, 1);
    }
    // the canyon walls: the west wall behind the rock cut, the east wall across the river
    for (var zz = z0 - 120; zz <= z1 + 220; zz += 26) {
      api.add(hash(zz, 1) < 0.5 ? 'Backdrop_Cliff_A' : 'Backdrop_Cliff_B', x0 - 10, RIVER, zz, R90, 1.3);
      api.add(hash(zz, 2) < 0.5 ? 'Backdrop_Cliff_A' : 'Backdrop_Cliff_B', x1 + 110 + hash(zz, 3) * 10, RIVER, zz, -R90, 1.4);
    }
    // the arch dam to the north: 24 m segments on a curve, the spillway bays in the east part
    var dz = Z2.oz - 40, R = 260;
    for (var k = -6; k <= 6; k++) {
      var a = k * 24 / R, x = cx + Math.sin(a) * R, z = dz - (1 - Math.cos(a)) * R * -1;
      api.add(k >= 2 && k <= 4 ? 'Dam_Spill' : 'Dam_Wall', x, RIVER - 2 - (k & 1) * 0.04, z, -a, 1);   // neighbours 4 cm apart in height: no shared crest plane
    }
    // the powerhouse roof over the hall, the passage and the exit way (2 cm over the hall ceiling)
    for (var rx = Z2.ox - 4; rx < Z2.ox + Z2.w + 4; rx += 8) for (var rz = Z2.oz - 20; rz < Z1.oz; rz += 8) {
      api.add(hash(rx, rz) < 0.25 ? 'PH_Roof' : 'PH_Roof_B', rx + 4, 12.05, rz + 4, 0, 1);
    }
    // the valley's ridges in layers out into the haze: behind the dam, up both sides
    [[0, -330, 0, 1.0], [-260, -480, 0.3, 1.4], [240, -520, -0.3, 1.5]].forEach(function (p, k) { api.add(k % 2 ? 'Backdrop_Ridge_B' : 'Backdrop_Ridge_A', cx + p[0], RIVER - 4 - k * 0.35 - 0.7, dz + p[1], p[2], p[3]); });
    for (var rz = z0 - 200; rz <= z1 + 300; rz += 210) {
      var dip = (Math.round((rz - z0) / 210) % 2) * 0.35;   // neighbouring ridges overlap: never in one plane
      api.add('Backdrop_Ridge_A', x0 - 190, RIVER - 4 - dip, rz, R90, 1.1);
      api.add('Backdrop_Ridge_B', x1 + 330, RIVER - 4 - dip, rz + 100, -R90, 1.2);
    }
    yardPass(level, api);
    // transmission towers leaving across the river
    for (i = 0; i < 4; i++) api.add('Pylon_Far', x1 + 30 + i * 45, RIVER, Z1.oz + 20 + i * 30, 0.5, 1);
  }

  /* the yard pass (no collision, gameplay untouched): each transformer in its bay (the oil bund's kerb and gravel),
     the cable trenches from the bays along the powerhouse and on to the switchyard, parking bays round the service
     cars, a KEEP CLEAR box before each powerhouse door, the gantry crane's travel rails let into the slab, and two
     work sites coned off in the open yard; pour bays in the slab (floor.checker) */
  function yardPass(level, api) {
    level.zones.forEach(function (Z) {
      var g = Z.grid;
      if (kindOf(g) !== 'yard') return;
      var L = null, A = artOf(g);
      (g.layers || []).forEach(function (l) { if (Math.abs(l.y - 0.01) < 1e-6) L = l; });
      function free(c, r) { return g.at(c, r) === '.' && (!L || L.at(c, r) === '.'); }
      function rect(c0, r0, w, h) { for (var r = r0; r < r0 + h; r++) for (var c = c0; c < c0 + w; c++) if (!free(c, r)) return false; return true; }
      function blocks(ch, w, h) {
        var out = [];
        for (var r = 0; r < g.h; r++) for (var c = 0; c < g.w; c++) if (g.at(c, r) === ch && g.at(c - 1, r) !== ch && g.at(c, r - 1) !== ch) out.push([c, r]);
        return out;
      }
      function put(n, x, z, yaw) { api.add(n, Z.ox + x, 0.01, Z.oz + z, yaw || 0, 1); }
      var R = blocks('R');
      R.forEach(function (b) { put('F_Bund', b[0] + 2, b[1] + 1.5, 0); });
      // the trench: from each bay north to row 2, then along row 2 east to the switchyard (free cells only)
      var east = 0;
      for (var r = 0; r < g.h; r++) for (var c = 0; c < g.w; c++) if (g.at(c, r) === 'Y') east = Math.max(east, c);
      if (R.length) {
        var x0 = 1e9;
        R.forEach(function (b) { x0 = Math.min(x0, b[0] + 2); for (var rr = b[1] - 1; rr >= 3; rr--) if (free(b[0] + 2, rr)) put('F_Trench', b[0] + 2.5, rr + 0.5, R90); });
        for (var cc = x0; cc <= Math.max(east, x0); cc++) if (free(cc, 2)) put('F_Trench', cc + 0.5, 2.5, 0);
        for (var r2 = 3; r2 < g.h - 3 && east && east - 3 !== x0; r2++) { if (g.at(east - 3, r2) === 'Y') break; if (free(east - 3, r2)) put('F_Trench', east - 2.5, r2 + 0.5, R90); }
      }
      blocks('C').forEach(function (b) { put('F_Bay', b[0] + 1.5, b[1] + 2.5, 0); });
      if (A) for (var c3 = 2; c3 < g.w - 4; c3++) if (A.at(c3, 0) === 'd' && A.at(c3 - 1, 0) !== 'd' && rect(c3 - 1, 1, 4, 3)) api.add('F_Keep', Z.ox + c3 + 1, 0.019, Z.oz + 2.5, 0, 1);
      // the gantry's travel rails under its legs, north and south of it
      blocks('X').forEach(function (b) {
        [b[0] + 0.5, b[0] + 9.5].forEach(function (x) {
          for (var r4 = 2; r4 < g.h - 2; r4++) if (free(Math.floor(x), r4) && (r4 < b[1] || r4 >= b[1] + 8) && Math.abs(r4 - b[1] - 4) < 16) put('F_Rails', x, r4 + 0.5, R90);
        });
      });
      // two work sites in the open yard (the first free 4 x 3 rects on a coarse search, apart)
      var sites = [];
      for (var r5 = 26; r5 < g.h - 8 && sites.length < 2; r5 += 3) for (var c5 = 4; c5 < g.w - 8 && sites.length < 2; c5 += 5) {
        if (!rect(c5 - 1, r5 - 1, 6, 5) || sites.some(function (s0) { return Math.abs(s0[0] - c5) < 20; })) continue;
        sites.push([c5, r5]); put('F_Work', c5 + 2, r5 + 1.5, (sites.length - 1) * Math.PI);
      }
    });
  }

  // ---------------------------------------------------------------- pieces
  var OTHER = ['GateFrame', 'GateShutter', 'TrailWall', 'TrailWall_B', 'TrailWall_C', 'Hatch', 'Stand', 'HallLamp',
    'F_Bund', 'F_Bay', 'F_Keep', 'F_Rails', 'F_Work', 'Dam_Wall', 'Dam_Spill', 'River_A', 'River_B', 'Backdrop_Cliff_A', 'Backdrop_Cliff_B', 'Backdrop_Ridge_A', 'Backdrop_Ridge_B', 'PH_Roof', 'PH_Roof_B', 'Pylon_Far'];
  var PIECES = WALLS.concat(OTHER), BORROWED = [];
  Object.keys(SYMBOLS).forEach(function (ch) {
    var d = SYMBOLS[ch];
    if (d.deck) return;
    var list = d.pieces.concat(d.full ? [d.full] : [], d.post ? [d.post] : []);
    if (d.with) Object.keys(d.with).forEach(function (n) { list = list.concat(d.with[n]); });
    list.forEach(function (p) { if (p.indexOf(KP) === 0) { if (BORROWED.indexOf(p) < 0) BORROWED.push(p); } else if (PIECES.indexOf(p) < 0) PIECES.push(p); });
  });

  IB.registerTheme({
    id: 'hydrodam', name: 'Arden Falls', family: 'kit-hydrodam', prefix: 'KIT_HYDRODAM_', families: ['kit-parking'],
    palette: ['#E5A92A', '#4E7E76', '#B7B2A6', '#97573F'],
    // a clear cold morning in the canyon: deep blue overhead to a pale horizon, a light haze; far plane for the dam
    env: {
      sky: ['#5F8DBA', '#DCE5EA'], fog: { color: '#C3D0D8', near: 240, far: 1400, tierScale: true }, sun: [0.45, 0.7, 0.55], sunColor: '#FFF0D8',
      clouds: { y: [70, 100], count: 4, scale: [2.0, 3.0], lanes: [60, 180], span: 600, speed: 0.6 }, far: 1300,
      // the hall roof (zone 1 is open air: its plan sets ceiling false); the passage and the exit way are roofed too
      ceiling: { height: 12.0, color: '#D6D0BE', light: 'HallLamp', every: 8, clear: 'XZUVR', clearR: 1 }
    },
    // power-floated concrete with saw-cut joints every 4 m; the passage is the same
    floor: {
      color: '#A9A498', trail: '#9C978B', outside: '#A9A498', checker: { every: 8, color: '#A39E92' },
      lines: [{ dir: 'x', every: 4, width: 0.02, color: '#8F8A7F', y: 0.008 }, { dir: 'z', every: 4, width: 0.02, color: '#8F8A7F', y: 0.0105 }],
      trailLines: [{ dir: 'x', every: 2, width: 0.02, color: '#86817A', y: 0.009 }]
    },
    wall: { height: 12.0, roof: '#8E8A81', facing: 'open', choose: chooseWall },
    dataLayers: [0.02],
    symbols: SYMBOLS,
    gate: { frame: 'GateFrame', shutter: 'GateShutter', height: 3.6, shutterHeight: 3.05 },
    trail: { wall: 'TrailWall', variants: ['TrailWall', 'TrailWall_B', 'TrailWall', 'TrailWall_C'], height: 12.0 },
    hatch: 'Hatch', stand: 'Stand',
    backdrop: { build: buildDam },
    budget: { prop: 2500, landmark: 8000, total: 90000 },
    allPieces: function () { return PIECES.slice(); },
    borrowed: function () { return BORROWED.slice(); },
    levels: {
      hydrodam: {
        name: 'Arden Falls',
        intro: 'Robots hold the power station under the dam. Clear the tailrace yard round the gantry crane, then take the turbine hall.',
        zones: [
          { map: 'hydrodam_1', label: 'The tailrace yard', ceiling: false, waves: [
            [['crawler', 24], ['gunner', 12], ['drone', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 15], ['drone', 6], ['gunner', 10], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['drone', 6], ['soldier', 8], ['blader', 6]]] },
          { map: 'hydrodam_2', label: 'The turbine hall', waves: [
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
