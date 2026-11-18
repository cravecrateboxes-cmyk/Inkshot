/* Theme: Jungle Home Ruins (kit-jungleruins) -- map 49: an old colonial estate house and its garden taken back by the
   rainforest (a home, not a temple). Humid morning light under a hazy sky. An open world: the garden ends in a
   root-bound jungle bank (the old garden wall still standing in stretches of it), the forest floor rises beyond into
   tree clumps and understory, forested hills and misty far ridges (IB.Horizon); the garden floor rises in root mounds
   between the old gravel drives. Two zones:
   1 The front garden (72 x 64 m): the manor (landmark: a raised veranda on an arcaded basement with twin stairs, its
     plastered facade with tall windows and broken shutters, the upper storey fallen in at the east end with a tree
     growing out of it; the veranda at 2.4 m is walkable), two garden terraces (walkable tops at 1.5 m, steps,
     balustrades), the tiered fountain, collapsed rooms, rainforest trees, palms, bananas, ferns.
   2 The walled courtyard (72 x 62 m): the glasshouse (landmark: an iron-ribbed vault with a strangler fig grown up
     through it, potting benches), fallen rooms and doorway arches, a terrace, a grand piano and a toppled wardrobe
     left out in the rain, salvaged roof tiles, a stone bench.
   Built by blender/fam_kit_jungleruins.py (jr_walls.py, jr_ruins.py, jr_plants.py on nm_kit.py); zone layouts by
   tools/jungleruins_zones.py.

   Floor plan (1 cell = 1 m; prefab sizes [x, z] as modelled):
     # the jungle margin (Edge_<a><b> banks, EdgeW_<a><b> where the old wall stands, Edge_Corner<L>; see below)
     M the manor [20, 8] (landmark, zone 1)   V the glasshouse [12, 12] (landmark, zone 2)
     T terrace [10, 6] (steps on its south side)   F fountain [5, 5]   R fallen room (an L of walls) [6, 6]
     w ruined wall [6, 2]   W the same along z   A doorway arch [4, 2]   C fallen column [3, 1]   c the same along z
     u rubble [2, 2]   Y tree [3, 3]   y tree [3, 3]   p palm [2, 2]   q palm [2, 2]   b bananas [2, 2]
     m monstera [2, 2]   k flowering bush [2, 2]   f fern (no collision)   n grand piano [2, 3]   d wardrobe [2, 1]
     B stone bench [2, 1]   x roof tiles [2, 1]   o planter urn   t tree fern [2, 2]   e heliconia [2, 2]
     g elephant ears [2, 2]   l fallen mossy log [4, 1]   L the same along z   v the stream (runs, wadeable, no collision)
     J the waterfall [3, 3] (back to the margin: the stream's source, its plunge pool flat and wadeable) */
(function (IB) {
  'use strict';
  /* The estate's edge is the rainforest, not a wall: the ring of '#' cells wears Edge_<a><b>, one 1 m cell of
     root-bound jungle bank (ferns, leaf litter, buttress roots spilling over its lip; levels 0 1.35 m, 1 1.8 m,
     2 2.6 m, 3 4.2 m by the gateway; the bank climbs 3 - 11 m behind into the forest), and where the old garden wall
     still stands, EdgeW_<a><b>: the same bank with the wall's broken coursed face in it. IB.Horizon.edge works out the
     levels so neighbouring modules meet exactly. The ring collides to 1.2 m (wall.height), each face to its own height
     (wall.cols), and movement-only bounds keep everyone in above that: the player sees over the margin into the
     jungle, the hills and the misty ridges. */
  function wallSurvives(c, r, face, grid) {
    var u = (face === 'N' || face === 'S') ? c : r, side = { N: 0.3, S: 2.1, E: 4.0, W: 5.2 }[face] || 0;
    return Math.sin(u * 0.19 + side) + 0.45 * Math.sin(u * 0.53 + 2 * side) > 0.55;
  }
  var LOOK = { '01': 1, '10': 1, '11': 1, '12': 1, '21': 1 };   // the levels with a planted look-alike module (Edge_<a><b>v)
  var chooseWall = IB.Horizon.edge({
    prefix: 'Edge_', corner: 'Edge_Corner', max: 2, seed: 5,
    variant: function (name, c, r, a, b, face, grid) {
      if (a > 2 || b > 2) return null;
      if (wallSurvives(c, r, face, grid)) return 'EdgeW_' + a + b;
      // the planted look-alike on about half the cells (its own ferns, stones, roots and shrubs), picked by a hash so
      // the bank never repeats a module's planting metre after metre
      var h = Math.sin(c * 12.9898 + r * 78.233 + a * 3.1 + b * 1.7) * 43758.5453;
      return LOOK[a + '' + b] && h - Math.floor(h) < 0.5 ? name + 'v' : null;
    }
  });
  var WALLS = chooseWall.pieces();
  for (var wa = 0; wa < 3; wa++) for (var wb = 0; wb < 3; wb++) if (Math.abs(wa - wb) <= 1) WALLS.push('EdgeW_' + wa + wb);
  Object.keys(LOOK).forEach(function (ab) { WALLS.push('Edge_' + ab + 'v'); });

  /* The garden floor (theme.terrain): root mounds and hollows up to 0.7 m under the trees and round the ruins; the
     old gravel drives stay level (the walks between the gateways), the ruins, terraces and the house stand level. */
  var PATHS = [
    [[35.5, 64], [35.5, 40], [30.5, 36], [30.5, 28], [35.5, 24], [35.5, 0]],
    [[35.5, 62], [34.5, 58], [34.5, 30], [26.5, 28.5], [26.5, 10], [35.5, 9], [35.5, 0]]
  ];
  function pathDist(zi, c, r) {
    var P = PATHS[Math.min(zi, PATHS.length - 1)], d = 1e9;
    for (var i = 0; i < P.length - 1; i++) {
      var ax = P[i][0], az = P[i][1], bx = P[i + 1][0], bz = P[i + 1][1], vx = bx - ax, vz = bz - az, L = vx * vx + vz * vz;
      var t = Math.max(0, Math.min(1, ((c - ax) * vx + (r - az) * vz) / L));
      d = Math.min(d, Math.hypot(c - ax - vx * t, r - az - vz * t));
    }
    return d;
  }
  function sm(t) { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); }
  function terrainHeight(c, r, zi) {
    var k = sm((pathDist(zi, c, r) - 2.2) / 4);
    var n = 0.5 + 0.28 * Math.sin(c * 0.29 + r * 0.17 + zi) + 0.22 * Math.sin(c * 0.61 - r * 0.43 + 2.3 * zi);
    var mound = Math.max(0, Math.sin(c * 0.13 + 1.1) * Math.sin(r * 0.15 + 0.4 * zi)) * 0.35;
    return k * (0.15 + 0.45 * n + mound);
  }
  function terrainPaint(c, r, zi) {
    var d = pathDist(zi, c, r);
    if (d < 1.9) return ['#6E5638', 0.8];                                     // the old drive: a mud path now
    if (d < 2.8) return ['#59452E', 0.5];                                     // trodden mud
    var v = Math.sin(c * 0.37 + r * 0.29) + Math.sin(c * 0.13 - r * 0.41 + 1.7);
    if (v > 0.6) return ['#8C6334', 0.65];                                    // leaf litter
    if (v < -0.6) return ['#4C4230', 0.5];                                    // dark loam
    if (Math.sin(c * 0.23 + r * 0.61 + zi) > 0.5) return ['#5E6A2E', 0.4];   // a moss mat between the roots
    if (Math.sin(c * 0.71 - r * 0.53) > 0.7) return ['#5E4A30', 0.35];        // bare soil between the roots
    return null;
  }

  /* Beyond the edge (IB.Horizon): the forest floor rises into jungle hills; clumps of rainforest trees and understory
     stand on the near slopes, forested hills behind them, misty ridges far out fading into the steam. */
  function hOut(x, z, d, H) {
    var n1 = H.noise(x, z, 60), n2 = H.noise(x + 140, z - 60, 20);
    var near = sm((d - 1) / 22) * (1.5 + 4 * n2);
    var mid = sm((d - 20) / 70) * (8 + 26 * n1);
    var far = sm((d - 100) / 120) * 30 * n1;
    var h = near + mid + far;
    for (var i = 0; i < H.rects.length; i++) {
      var R = H.rects[i];
      if (R.kind === 'trail' && z > R.z0 - 2 && z < R.z1 + 2 && x > H.x0 - 6 && x < H.x1 + 6) h = Math.max(h, (6 + 4 * n2) * sm((Math.abs(x - R.x0 - 3.5) - 3) / 5));
    }
    return h;
  }
  function cOut(x, z, h, slope, d, H) {
    var n = H.noise(x * 1.2, z * 1.2, 12);
    if (slope > 0.6) return n > 0.5 ? '#5B4A33' : '#4C5A2E';                 // root-bound banks
    if (d < 30) return n > 0.55 ? '#3E6B2A' : (n < 0.3 ? '#4F5A2E' : '#47722F');   // forest floor under the canopy
    return n > 0.5 ? '#3C6E33' : '#46783A';                                    // canopy seen from afar
  }
  function buildWorld(level, api) {
    IB.Horizon.build(level, api, {
      theme: IB.THEME_DEFS.jungleruins, height: hOut, color: cOut, reach: 300, step: [4, 22], tile: 48,
      bands: [
        { pieces: ['Jungle_Under', 'Jungle_Under', 'Fern', 'Jungle_Under'], dist: [3, 14], every: 4.8, scale: [0.9, 1.4], yaw: 'random', sink: 0.1, clear: 3 },
        // trees outside the margin leaning in over it: their crowns close the sky over the edge and dapple the ground
        { pieces: ['Jungle_Lean_A', 'Jungle_Lean_B'], dist: [1.5, 3.5], every: 8, scale: [0.9, 1.15], sink: 0.4, clear: 1, shadow: true },
        { pieces: ['Jungle_Giant'], dist: [8, 22], every: 15, scale: [0.85, 1.2], yaw: 'random', sink: 0.4, clear: 5 },
        { pieces: ['Jungle_Clump_A', 'Jungle_Clump_B', 'Jungle_Clump_C', 'Jungle_Clump_D'], dist: [10, 32], every: 11, scale: [0.85, 1.25], yaw: 'random', sink: 0.2, clear: 7 },
        // the far canopy: card crowns (crossed two-sided lobed outlines), a handful of triangles a tree
        { pieces: ['Jungle_ClumpF_B', 'Jungle_ClumpF_A', 'Jungle_ClumpF_B'], dist: [32, 60], every: 11, scale: [1.1, 1.6], yaw: 'random', sink: 0.4, clear: 20 },
        { pieces: ['Jungle_Hill'], dist: [70, 120], every: 45, scale: [0.9, 1.3], sink: 1.0 },
        { pieces: ['Jungle_Far'], dist: [170, 240], every: 95, scale: [1.2, 1.7], sink: 2.0 }
      ]
    });
  }

  var SYMBOLS = {
    'M': { size: [20, 8], pieces: ['Landmark_Manor'], face: 0, kind: 'wall', with: { Landmark_Manor: ['Landmark_ManorTree'] } },
    'V': { size: [12, 12], pieces: ['Landmark_Glasshouse'], face: 0, kind: 'wall' },
    'T': { size: [10, 6], pieces: ['Terrace'], face: 0, kind: 'wall' },
    'F': { size: [5, 5], pieces: ['Fountain'], face: 0, kind: 'cover' },
    'R': { size: [6, 6], pieces: ['Ruin_Corner'], rotate: 'random90', kind: 'cover' },
    'w': { size: [6, 2], pieces: ['Ruin_Wall'], face: 0, kind: 'cover' },
    'W': { size: [6, 2], pieces: ['Ruin_Wall'], face: Math.PI / 2, kind: 'cover' },
    'A': { size: [4, 2], pieces: ['Ruin_Arch'], face: 0, kind: 'cover' },
    'C': { size: [3, 1], pieces: ['ColumnFallen'], face: 0, kind: 'cover' },
    'c': { size: [3, 1], pieces: ['ColumnFallen'], face: Math.PI / 2, kind: 'cover' },
    'u': { size: [2, 2], pieces: ['Rubble'], rotate: 'random90', kind: 'cover' },
    'Y': { size: [3, 3], pieces: ['Tree_A', 'Tree_C'], rotate: 'random90', kind: 'cover' },
    'y': { size: [3, 3], pieces: ['Tree_B'], rotate: 'random90', kind: 'cover' },
    'p': { size: [2, 2], pieces: ['Palm_A'], rotate: 'random90', kind: 'cover' },
    'q': { size: [2, 2], pieces: ['Palm_B'], rotate: 'random90', kind: 'cover' },
    'b': { size: [2, 2], pieces: ['Banana'], rotate: 'random90', kind: 'cover' },
    'm': { size: [2, 2], pieces: ['Monstera'], rotate: 'random90', kind: 'cover' },
    'k': { size: [2, 2], pieces: ['Bush'], rotate: 'random90', kind: 'cover' },
    'f': { pieces: ['Fern'], rotate: 'random90', collide: false },
    'n': { size: [2, 3], pieces: ['Piano'], face: 0, kind: 'cover' },
    'd': { size: [2, 1], pieces: ['Wardrobe'], face: 0, kind: 'cover' },
    'B': { size: [2, 1], pieces: ['Bench'], face: 0, kind: 'cover' },
    'x': { size: [2, 1], pieces: ['Tiles'], face: 0, kind: 'cover' },
    'o': { pieces: ['Planter'], rotate: 'random90', kind: 'cover' },
    't': { size: [2, 2], pieces: ['TreeFern'], rotate: 'random90', kind: 'cover' },
    'e': { size: [2, 2], pieces: ['Heliconia'], rotate: 'random90', kind: 'cover' },
    'g': { size: [2, 2], pieces: ['ElephantEar'], rotate: 'random90', kind: 'cover' },
    'l': { size: [4, 1], pieces: ['LogMossy'], face: 0, kind: 'cover' },
    'L': { size: [4, 1], pieces: ['LogMossy'], face: Math.PI / 2, kind: 'cover' },
    'v': { pieces: ['Stream'], rotate: 'run', collide: false },
    'J': { size: [3, 3], pieces: ['Waterfall'], orient: 'wall', kind: 'cover' }
  };
  var PIECES = WALLS.concat(['GateFrame', 'GateShutter', 'TrailWall', 'TrailWall_Roots', 'TrailWall_Ferns', 'Hatch', 'Stand', 'Jungle_Clump_A', 'Jungle_Clump_B',
    'Jungle_Clump_C', 'Jungle_Clump_D', 'Jungle_ClumpF_A', 'Jungle_ClumpF_B', 'Jungle_Under', 'Jungle_Hill', 'Jungle_Far', 'Jungle_Giant', 'Jungle_Lean_A', 'Jungle_Lean_B']);
  Object.keys(SYMBOLS).forEach(function (ch) {
    var d = SYMBOLS[ch], list = d.pieces.slice();
    if (d.with) Object.keys(d.with).forEach(function (n) { list = list.concat(d.with[n]); });
    list.forEach(function (n) { if (PIECES.indexOf(n) < 0) PIECES.push(n); });
  });

  IB.registerTheme({
    id: 'jungleruins', name: 'Jungle Home Ruins', family: 'kit-jungleruins', prefix: 'KIT_JUNGLERUINS_',
    palette: ['#4E8A32', '#E4D5B6', '#C66C44', '#5E9C8D'],
    // a humid morning: a hazy blue overhead going milky at the horizon, warm sun through the steam, green fog
    env: {
      sky: ['#6FA9C4', '#C2D8B8'], fog: { color: '#B6CEA8', near: 36, far: 180 }, sun: [0.45, 0.75, 0.3], sunColor: '#FFF1D2',
      far: 420, clouds: { y: [55, 75], count: 4, scale: [1.6, 2.4], lanes: [50, 90] }, ceiling: null
    },
    floor: { color: '#6A5C3C', trail: '#6E7C47', outside: '#748349', lines: [] },
    terrain: { height: terrainHeight, paint: terrainPaint, flat: 'MVTFRwWACcndBxolLvJ', ramp: [1, 3], low: '#665238', high: '#6F5A3B', patch: '#7E6239', top: 0.8 },
    wall: { height: 1.2, roof: '#6E9038', facing: 'open', choose: chooseWall, cols: true },
    symbols: SYMBOLS,
    gate: { frame: 'GateFrame', shutter: 'GateShutter', height: 3.3, shutterHeight: 3.05 },
    // the jungle path between the zones: the same overgrown rubble walls, roots prying them, ferns
    trail: { wall: 'TrailWall', height: 5.3, variants: ['TrailWall', 'TrailWall_Roots', 'TrailWall', 'TrailWall_Ferns'] },
    hatch: 'Hatch', stand: 'Stand',
    // the rainforest beyond the margin: understory and tree clumps on the rising forest floor, forested hills, misty ridges
    backdrop: { build: buildWorld },
    // the manor is a whole house front (veranda, stairs, facade, roof, the tree in its ruin); the gateway and the
    // terrace are the biggest props
    budget: { prop: 6000, landmark: 15500, total: 97000 },   // (art pass: the manor's vines and moss)
    allPieces: function () { return PIECES.slice(); },
    levels: {
      jungleruins: {
        name: 'Jungle Home Ruins',
        intro: 'The old estate is ruins and rainforest now, and the robots have moved in. Clear the front garden round the manor (its veranda stairs and the terraces climb), then the courtyard by the glasshouse.',
        zones: [
          { map: 'jungleruins_1', label: 'The front garden', waves: [
            [['crawler', 24], ['gunner', 12], ['drone', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 15], ['drone', 6], ['gunner', 10], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['drone', 6], ['soldier', 9], ['blader', 4]]] },
          { map: 'jungleruins_2', label: 'The walled courtyard', waves: [
            [['crawler', 18], ['gunner', 10], ['drone', 5], ['soldier', 6], ['blader', 1]],
            [['crawler', 16], ['drone', 8], ['gunner', 9], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['soldier', 8], ['blader', 5]],
            [['crawler', 15], ['drone', 7], ['gunner', 9], ['soldier', 6], ['blader', 5]],
            [['crawler', 17], ['gunner', 10], ['bomber', 2], ['drone', 3], ['soldier', 3], ['blader', 4]]] }
        ]
      }
    }
  });
})(typeof window !== 'undefined' ? (window.IB = window.IB || {}) : (globalThis.IB = globalThis.IB || {}));
