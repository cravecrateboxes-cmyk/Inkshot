/* Theme: Abandoned Robot Research Facility (kit-derelictlab, map 57) -- the halls where the robot soldiers, titans and
   walkers were first built, abandoned for twenty years. Late morning: daylight pours through the broken roof bays
   and the tall steel windows onto dust, rubble and rain puddles; saplings and moss grow where the roof is open.
   Faded teal and cream paint peels off the concrete, hazard stripes have gone ochre, the prototypes stand dead in
   grey primer and olive. Unlike the clean labs (the robotics lab, the data centre) this is decay, and unlike the
   dark maps it is bright: the light comes from the sky through the holes, the skylights and the windows.
   Two zones:
   1 The Proving Hall (66 x 58): TX-09, the titan in its assembly gantry (landmark), the passage between its legs;
     two blast-proof test bays on the west wall with their target dummies; the soldier-frame line, benches and parts
     racks on the east; a prototype bay south of the titan; the tracked mech in the south-east; the roof fallen in
     over the north-east and the south-west with rubble, a fallen slab, puddles and saplings under the holes.
   2 The Archives (66 x 50): WK-3, the walker crouched in its test arena (landmark); the archive stacks (shelving
     rows, a toppled unit, filing cabinets, drafting tables); the control desks facing the arena, server racks; a
     tracked mech dragged out for parts in the south; the roof open over the stacks and the arena's edge.
   Built by blender/fam_kit_derelictlab.py (dl_*.py); zone layouts by tools/derelictlab_zones.py.

   A zone file has the floor plan and three layers: "@layer 0" (no collision: u rain puddle [4, 4], A the walker's
   test arena [16, 16]), "@layer 0.02" (data: wall-art codes on wall cells: w window run (4 cells), p poster, n
   notice board, s department sign, x exit sign) and "@layer 10" (roof bays [8, 8]: 1 intact with a skylight, 2 half
   fallen in, 3 stripped to the trusses).
   Floor plan (1 cell = 1 m; prefab sizes [x, z]): T the titan in its gantry [12, 10] (landmark, zone 1)   W the
     walker [6, 6] (landmark, zone 2)   K tracked mech [6, 4]   H soldier frame [2, 2] (two)   B test bay [8, 6]
     (back to the wall)   b workbench [4, 2]   R parts rack [4, 1]   c crates [2, 2]   L archive shelving [4, 1]
     (two)   F toppled shelving [4, 2]   f filing cabinets [2, 1]   D drafting table [3, 2]   C control desk [4, 2]
     (facing east)   v server rack [2, 1]   r rubble [2, 2] (two)   X fallen roof slab [4, 2]   y sapling [2, 2]
     w weeds (no collision)   o papers (no collision)   Q test rig [3, 3] (a humanoid in its harness / a walker leg
     on its press)   V overgrowth under a window [2, 1] (against the wall, no collision)   N toppled crates [2, 2]
     Y archive shelving fallen onto its files [4, 2]
   Layer 0 also: s scorch [2, 2]   i oil stain   M a test bay's floor box [4, 4]   Z keep-clear hatch [2, 2]   l a floor
     cable bundle (runs)   p a small rain puddle [2, 2];   art pass: g / j water-stain field [8, 8] / [4, 4]   d debris
     drift [4, 2]   e painted test-bay outline [8, 6]   q broken panels over a cable trench [4, 2]; floor plan: J moss
     creeping in from the wall [4, 2] (against the wall, no collision)
   Wall-art codes also: e distribution board   q pipe riser and hose reel   k bay number, hazard plate, dead lamp */
(function (IB) {
  'use strict';
  var H = 10;
  var ART = { p: 'WL_Pos', n: 'WL_Board', s: 'WL_Sign', x: 'WL_Exit', e: 'WL_Panel', q: 'WL_Riser', k: 'WL_Bay' };
  var RUNS = { w: ['WL_Win', 4] };
  var LEFT = { S: [-1, 0], N: [1, 0], E: [0, 1], W: [0, -1] };
  function artOf(grid) {
    if (grid._dlA === undefined) {
      grid._dlA = null;
      (grid.layers || []).forEach(function (l) { if (Math.abs(l.y - 0.02) < 1e-6) grid._dlA = l; });
    }
    return grid._dlA;
  }
  function chooseWall(c, r, horiz, corner, hash, grid, face) {
    if (face === 'corner' || face === 'none') return 'CornerL';
    // beside a gate: the blast door frame's concrete flank stands in this cell
    var gate = function (dc, dr) { return 'GE'.indexOf(grid.at(c + dc, r + dr)) >= 0; };
    if (gate(-1, 0) || gate(1, 0) || gate(0, -1) || gate(0, 1)) return null;
    var A = artOf(grid), code = A ? A.at(c, r) : '.';
    // beside an inside corner: the module whose runs stop short on that side (the other wall's pass in front)
    var F = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] }[face], Lf = LEFT[face];
    if (code === '.' && F && Lf) {
      var wall = function (dc, dr) { return grid.at(c + dc, r + dr) === '#'; };
      if (wall(Lf[0], Lf[1]) && wall(Lf[0] + F[0], Lf[1] + F[1])) return 'WL_EL';
      if (wall(-Lf[0], -Lf[1]) && wall(-Lf[0] + F[0], -Lf[1] + F[1])) return 'WL_ER';
    }
    if (RUNS[code] && LEFT[face]) {
      var L = LEFT[face], k = 0, R = RUNS[code];
      while (k < R[1] && A.at(c + L[0] * (k + 1), r + L[1] * (k + 1)) === code) k++;
      return R[0] + Math.min(R[1] - 1, k);
    }
    if (ART[code]) return ART[code];
    if ((c + r) % 4 === 0) return 'WL_P';       // a concrete pilaster every 4 m
    return hash(c * 7 + 1, r * 13 + 3) < 0.18 ? 'WL_V' : 'WL';
  }
  var SYMBOLS = {
    'T': { size: [12, 10], pieces: ['Landmark_Titan'], face: 0, kind: 'wall', with: { Landmark_Titan: ['Landmark_TitanGantry'] } },
    'W': { size: [6, 6], pieces: ['Landmark_Walker'], face: 0, kind: 'cover' },
    'K': { size: [6, 4], pieces: ['Proto_Tracked'], flip: true, kind: 'wall' },
    'H': { size: [2, 2], pieces: ['Proto_Soldier_A', 'Proto_Soldier_B'], flip: true, kind: 'cover' },
    'B': { size: [8, 6], pieces: ['TestBay'], orient: 'wall', kind: 'wall' },
    'b': { size: [4, 2], pieces: ['Bench', 'BenchB'], flip: true, kind: 'cover' },
    'R': { size: [4, 1], pieces: ['Rack'], orient: 'wall', kind: 'cover' },
    'c': { size: [2, 2], pieces: ['Crates'], flip: true, kind: 'cover' },
    'L': { size: [4, 1], pieces: ['Shelf_A', 'Shelf_B', 'Shelf_B'], flip: true, kind: 'wall' },
    'F': { size: [4, 2], pieces: ['Shelf_Fallen'], flip: true, kind: 'cover' },
    'f': { size: [2, 1], pieces: ['Files'], orient: 'wall', kind: 'cover' },
    'D': { size: [3, 2], pieces: ['Drafting'], flip: true, kind: 'cover' },
    'C': { size: [4, 2], pieces: ['Console'], face: -Math.PI / 2, kind: 'cover' },
    'v': { size: [2, 1], pieces: ['Server'], orient: 'wall', kind: 'cover' },
    'r': { size: [2, 2], pieces: ['Rubble_A', 'Rubble_B'], flip: true, kind: 'cover' },
    'X': { size: [4, 2], pieces: ['Slab'], flip: true, kind: 'cover' },
    'y': { size: [2, 2], pieces: ['Sapling'], rotate: 0, kind: 'cover' },
    'w': { pieces: ['Weeds'], rotate: 'random90', collide: false },
    'o': { pieces: ['Papers'], rotate: 'random90', collide: false },
    // composition pass: test rigs (humanoid in its harness, a walker leg on a press), overgrowth under the windows
    'Q': { size: [3, 3], pieces: ['TestRig', 'TestRigB'], flip: true, kind: 'cover' },
    'V': { size: [2, 1], pieces: ['Ivy'], orient: 'wall', collide: false },
    'N': { size: [2, 2], pieces: ['CratesFallen'], flip: true, kind: 'cover' },
    'Y': { size: [4, 2], pieces: ['ShelfSpill'], flip: true, kind: 'cover' },
    // layer 0 (no collision)
    'u': { size: [4, 4], pieces: ['Puddle'], rotate: 0, collide: false },
    'A': { size: [16, 16], pieces: ['Landmark_WalkerArena'], face: 0, collide: false },
    's': { size: [2, 2], pieces: ['Scorch'], flip: true, collide: false },
    'i': { pieces: ['Oil_A', 'Oil_B'], rotate: 'random90', collide: false },
    'M': { size: [4, 4], pieces: ['BayMark'], face: 0, collide: false },
    'Z': { size: [2, 2], pieces: ['HatchFloor'], flip: true, collide: false },
    'l': { pieces: ['Cables'], rotate: 'run', collide: false },
    'p': { size: [2, 2], pieces: ['PuddleS'], flip: true, collide: false },
    // art pass (layer 0): water-stain fields under the open bays, debris drifts, painted test-bay outlines, broken
    // panels over cable trenches; (floor plan, no collision) moss creeping in from the walls
    'g': { size: [8, 8], pieces: ['StainField'], rotate: 'random90', collide: false },
    'j': { size: [4, 4], pieces: ['StainFieldS'], rotate: 'random90', collide: false },
    'd': { size: [4, 2], pieces: ['Debris'], flip: true, collide: false },
    'e': { size: [8, 6], pieces: ['TestBayLine'], flip: true, collide: false },
    'q': { size: [4, 2], pieces: ['Trench'], flip: true, collide: false },
    'J': { size: [4, 2], pieces: ['MossEdge'], orient: 'wall', collide: false },
    // layer 10: the roof bays
    '1': { size: [8, 8], pieces: ['Roof_A'], face: 0, collide: false },
    '2': { size: [8, 8], pieces: ['Roof_B'], face: 0, collide: false },
    '3': { size: [8, 8], pieces: ['Roof_C'], face: 0, collide: false }
  };
  var GLOW = { Roof_A: { piece: 'Roof_A_LED' } };
  var WALLS = ['WL', 'WL_P', 'WL_V', 'WL_EL', 'WL_ER', 'CornerL'];
  Object.keys(ART).forEach(function (a) { WALLS.push(ART[a]); });
  for (var k = 0; k < 4; k++) { WALLS.push('WL_Win' + k); GLOW['WL_Win' + k] = { piece: 'WL_Win' + k + '_LED' }; }
  var PIECES = WALLS.concat(['GateFrame', 'GateShutter', 'TrailWall', 'TrailWall_B', 'TrailWall_C', 'Hatch', 'Stand']);
  Object.keys(SYMBOLS).forEach(function (ch) {
    var d = SYMBOLS[ch], list = d.pieces.slice();
    if (d.with) Object.keys(d.with).forEach(function (n) { list = list.concat(d.with[n]); });
    list.forEach(function (n) { if (PIECES.indexOf(n) < 0) PIECES.push(n); });
  });
  Object.keys(GLOW).forEach(function (g) { if (PIECES.indexOf(GLOW[g].piece) < 0) PIECES.push(GLOW[g].piece); });

  IB.registerTheme({
    id: 'derelictlab', name: 'Abandoned Robot Research Facility', family: 'kit-derelictlab', prefix: 'KIT_DERELICTLAB_',
    palette: ['#4E8A82', '#6D7350', '#D7A940', '#B6B2A8'],
    // the sky shows through the broken roof; the halls are lit by it, the skylights and the windows
    env: {
      sky: ['#6FA6DA', '#DCE7EC'], fog: { color: '#DCE6EA', near: 45, far: 170 }, sun: [0.42, 0.82, 0.38], sunColor: '#FFF2DA',
      clouds: { y: [60, 80], count: 3, scale: [1.5, 2.4], lanes: [40, 90] }, ceiling: null
    },
    // dusty power-floated concrete, a darker slab every other bay, the faded yellow lines of the old test lanes
    floor: {
      color: '#ADA89C', trail: '#8E8A7E', outside: '#ADA89C', checker: { every: 4, color: '#9C978B' },
      lines: [{ dir: 'x', every: 8, width: 0.1, color: '#B8A35A', y: 0.008 }, { dir: 'z', every: 8, width: 0.1, color: '#B8A35A', y: 0.0105 }]
    },
    wall: { height: H, roof: '#8C887F', facing: 'open', choose: chooseWall, cols: true },
    dataLayers: [0.02],
    symbols: SYMBOLS,
    glow: GLOW,
    gate: { frame: 'GateFrame', shutter: 'GateShutter', height: 3.3, shutterHeight: 3.05 },
    // the service alley between the lab blocks: rendered walls, boarded windows, a drain pipe, ivy
    trail: { wall: 'TrailWall', height: H, variants: ['TrailWall', 'TrailWall_B', 'TrailWall', 'TrailWall_C'] },
    hatch: 'Hatch', stand: 'Stand',
    backdrop: null,
    budget: { prop: 4000, landmark: 8000, total: 90000 },
    allPieces: function () { return PIECES.slice(); },
    borrowed: function () { return []; },
    levels: {
      derelictlab: {
        name: 'Abandoned Robot Research Facility',
        intro: 'The robots have come home to the lab where they were born. Fight through the proving hall past the dead titan, then clear the archives round the old walker.',
        zones: [
          { map: 'derelictlab_1', label: 'The proving hall', waves: [
            [['crawler', 24], ['gunner', 12], ['drone', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 15], ['drone', 6], ['gunner', 10], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['drone', 6], ['soldier', 8], ['blader', 6]]] },
          { map: 'derelictlab_2', label: 'The archives', waves: [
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
