/* Theme: Robotics Research Lab (kit-roboticslab, map 67) -- a working robotics institute taken over by its own
   machines, mid-morning. Clean, bright and busy, unlike the derelict lab of map 57 (decay, rubble, sky through the
   holes), the tech HQ's offices and the data centre's dark aisles: white composite wall panels with a teal stripe,
   pale epoxy floors with painted lanes, glass partitions and observation windows into the back labs, robot arms in
   their fenced cells, prototypes on their stands (humanoid, tracked and walker frames only, sensor slits and visor
   bands, no faces), server racks, airlocked clean rooms, cable trays and ducts overhead, daylight from skylights.
   Two zones:
   1 The atrium and assembly floor (58 x 50): HX-7, the 7 m humanoid prototype in its cradle on a turntable with two
     arms working on it, under four skylight bays (landmark); round it, rooms walled in white panels and glass: the
     clean-room suite (pods, benches, glass partitions, the air shower on its corridor) in the north-west, the
     assembly room of six fenced arm cells in the north-east, the server and control room in the east, the
     prototype bay in the south-west, an open workshop in the south-east.
   2 The test chambers (58 x 50): the proving chamber, a steel-framed glass box with the walker on its test grid
     (landmark), three control desks facing it; the prototype bay behind its room wall on the west, the arm-cell room
     and racks on the east, the server room in the south-west, the clean corridor with its air shower and a pod in
     the south-east.
   Built by blender/fam_kit_roboticslab.py (rl_hall.py, rl_lab.py); zone layouts by tools/roboticslab_zones.py.

   A zone file has the floor plan and three layers: "@layer 0" (no collision: m anti-static mat [2, 1]), "@layer
   0.02" (data: wall-art codes on wall cells: w observation window run (4 cells), d airlock door, o whiteboard, v
   return-air grille, 0 / 1 / 2 department signs) and "@layer 7" (the roof bays [8, 8]: 1 ceiling tiles, 2 skylight,
   3 services bay).
   Floor plan (1 cell = 1 m; prefab sizes [x, z]): X HX-7 [12, 12] (landmark, zone 1)   Y the proving chamber
     [14, 10] (landmark, zone 2)   A / Q arm cells [4, 4] (fences north and west)   H humanoid prototype [2, 2] (its
     stand north)   T tracked prototype [4, 3]   B bench [4, 2]   R server racks [2, 1] (back to the wall)   C control desk
     [4, 2] (facing north)   p / y glass partition [4, 1] (along x / along z)   w / W room wall [4, 1], n / N with a
     doorway   r rack row [2, 1] (free-standing)   k air shower [2, 3] (walk-through along z)   K clean-room pod [6, 4]
     c parts cart [2, 1]   b bins [2, 2]   L planter [2, 2] */
(function (IB) {
  'use strict';
  var H = 7;
  var ART = { d: 'WL_D', o: 'WL_Board', v: 'WL_V', s: 'WL_Screen', '0': 'WL_Sign0', '1': 'WL_Sign1', '2': 'WL_Sign2' };
  var RUNS = { w: ['WL_Win', 4] };
  var LEFT = { S: [-1, 0], N: [1, 0], E: [0, 1], W: [0, -1] };
  function artOf(grid) {
    if (grid._rlA === undefined) {
      grid._rlA = null;
      (grid.layers || []).forEach(function (l) { if (Math.abs(l.y - 0.02) < 1e-6) grid._rlA = l; });
    }
    return grid._rlA;
  }
  function chooseWall(c, r, horiz, corner, hash, grid, face) {
    if (face === 'corner' || face === 'none') return 'CornerL';
    var gate = function (dc, dr) { return 'GE'.indexOf(grid.at(c + dc, r + dr)) >= 0; };
    if (gate(-1, 0) || gate(1, 0) || gate(0, -1) || gate(0, 1)) return null;
    var A = artOf(grid), code = A ? A.at(c, r) : '.';
    // beside an inside corner: the module whose tray and duct stop short on that side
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
    // a cased column on every bay line (8 m), a grille now and then
    if ((horiz ? c : r) % 8 === 1) return 'WL_P';
    return 'WL';
  }
  // art pass: the arm cells' floor plates in the inlays' graphite (palette cells: epoxyD 13 -> inlay 59)
  var CELL = { from: [13], to: [[59]] };
  var SYMBOLS = {
    'X': { size: [12, 12], pieces: ['Landmark_HX7'], face: 0, kind: 'cover' },
    'Y': { size: [14, 10], pieces: ['Landmark_Chamber'], face: 0, kind: 'wall' },
    'A': { size: [4, 4], pieces: ['ArmCell_A'], face: 0, kind: 'cover', paint: CELL },
    'Q': { size: [4, 4], pieces: ['ArmCell_B'], face: 0, kind: 'cover', paint: CELL },
    'H': { size: [2, 2], pieces: ['Proto_Humanoid_A', 'Proto_Humanoid_B'], face: 0, kind: 'cover' },
    'T': { size: [4, 3], pieces: ['Proto_Tracked'], flip: true, kind: 'cover' },
    'B': { size: [4, 2], pieces: ['Bench_A', 'Bench_B'], flip: true, kind: 'cover' },
    'R': { size: [2, 1], pieces: ['Racks'], orient: 'wall', kind: 'cover' },
    'C': { size: [4, 2], pieces: ['Console'], face: 0, kind: 'cover' },
    'p': { size: [4, 1], pieces: ['Partition_A', 'Partition_B'], face: 0, kind: 'cover' },
    'y': { size: [4, 1], pieces: ['Partition_A', 'Partition_B'], face: Math.PI / 2, kind: 'cover' },
    'w': { size: [4, 1], pieces: ['RoomWall_A'], face: 0, kind: 'wall' },
    'W': { size: [4, 1], pieces: ['RoomWall_A'], face: Math.PI / 2, kind: 'wall' },
    'n': { size: [4, 1], pieces: ['RoomWall_B'], face: 0, kind: 'wall' },
    'N': { size: [4, 1], pieces: ['RoomWall_B'], face: Math.PI / 2, kind: 'wall' },
    'r': { size: [2, 1], pieces: ['Racks'], face: 0, kind: 'cover' },
    'k': { size: [2, 3], pieces: ['AirShower'], face: 0, kind: 'cover' },
    'K': { size: [6, 4], pieces: ['CleanPod'], face: 0, kind: 'wall' },
    'c': { size: [2, 1], pieces: ['Cart'], flip: true, kind: 'cover' },
    'b': { size: [2, 2], pieces: ['Bins'], rotate: 'random90', kind: 'cover' },
    'L': { size: [2, 2], pieces: ['Planter', 'Planter_B', 'Planter_C'], rotate: 'random90', kind: 'cover' },
    // layer 0 (no collision)
    'm': { size: [2, 1], pieces: ['Mat'], flip: true, collide: false },
    // art pass (layer 0): graphite inlays, keep-clear strips, the green walkway; (layer 4.6) the overhead bay signs
    'Z': { size: [4, 4], pieces: ['Inlay_A', 'Inlay_B', 'Inlay_C'], rotate: 0, collide: false },
    'U': { size: [4, 1], pieces: ['KeepClear'], flip: true, collide: false },
    'J': { pieces: ['Lane'], rotate: 'run', collide: false },
    '7': { pieces: ['SignHang_A'], rotate: 0, collide: false },
    '8': { pieces: ['SignHang_B'], rotate: 0, collide: false },
    '9': { pieces: ['SignHang_C'], rotate: 0, collide: false },
    // layer 7: the roof bays
    '1': { size: [8, 8], pieces: ['Roof_B'], face: 0, collide: false },
    '2': { size: [8, 8], pieces: ['Roof_A'], face: 0, collide: false },
    '3': { size: [8, 8], pieces: ['Roof_C'], face: 0, collide: false }
  };
  var WALLS = ['WL', 'WL_P', 'WL_V', 'WL_EL', 'WL_ER', 'CornerL'];
  Object.keys(ART).forEach(function (a) { if (WALLS.indexOf(ART[a]) < 0) WALLS.push(ART[a]); });
  for (var k = 0; k < 4; k++) WALLS.push('WL_Win' + k);
  var PIECES = WALLS.concat(['GateFrame', 'GateShutter', 'TrailWall', 'TrailWall_B', 'TrailWall_C', 'Hatch', 'Stand']);
  Object.keys(SYMBOLS).forEach(function (ch) {
    SYMBOLS[ch].pieces.forEach(function (n) { if (PIECES.indexOf(n) < 0) PIECES.push(n); });
  });

  IB.registerTheme({
    id: 'roboticslab', name: 'Robotics Research Lab', family: 'kit-roboticslab', prefix: 'KIT_ROBOTICSLAB_',
    palette: ['#1E9C99', '#EE7A2B', '#EEF1F1', '#2E6DB3'],
    // the sky shows through the skylights; the halls are lit by them and the daylight off the white walls
    env: {
      sky: ['#7FB2DE', '#E4EEF2'], fog: { color: '#E6EDF0', near: 50, far: 180 }, sun: [0.32, 0.86, 0.4], sunColor: '#FFF6E8',
      clouds: { y: [60, 80], count: 3, scale: [1.5, 2.4], lanes: [40, 90] }, ceiling: null
    },
    // pale epoxy, a slightly darker slab every other 4 m, the painted walkway lanes (green) and the bay lines
    floor: {
      color: '#A2ADB0', trail: '#97A2A5', outside: '#A2ADB0', checker: { every: 4, color: '#8F9A9D' },
      lines: [{ dir: 'x', every: 8, width: 0.08, color: '#3F8F5E', y: 0.008 }, { dir: 'z', every: 8, width: 0.08, color: '#3F8F5E', y: 0.0105 }]
    },
    wall: { height: H, roof: '#E4E8E8', facing: 'open', choose: chooseWall, cols: true },
    dataLayers: [0.02],
    symbols: SYMBOLS,
    gate: { frame: 'GateFrame', shutter: 'GateShutter', height: 3.3, shutterHeight: 3.05 },
    // the service corridor between the halls: panels, a handrail, pipes, doors, a fire point
    trail: { wall: 'TrailWall', height: 3.6, variants: ['TrailWall', 'TrailWall_B', 'TrailWall', 'TrailWall_C'] },
    hatch: 'Hatch', stand: 'Stand',
    backdrop: null,
    budget: { prop: 4000, landmark: 9000, total: 90000 },
    allPieces: function () { return PIECES.slice(); },
    borrowed: function () { return []; },
    levels: {
      roboticslab: {
        name: 'Robotics Research Lab',
        intro: 'The lab\'s own machines have locked the staff out. Clear the assembly floor round HX-7, the giant on its turntable, then the test chambers where the walker stands behind blast glass.',
        zones: [
          { map: 'roboticslab_1', label: 'The assembly floor', waves: [
            [['crawler', 24], ['gunner', 12], ['drone', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 15], ['drone', 6], ['gunner', 10], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['drone', 6], ['soldier', 8], ['blader', 6]]] },
          { map: 'roboticslab_2', label: 'The test chambers', waves: [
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
