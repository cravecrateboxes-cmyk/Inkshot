/* Theme: College Lecture Theatre (kit-lecturehall, map 55) -- an old university's great lecture theatre and its
   foyer, mid-morning: honey oak panelling to dado height under cream plaster and blue-grey fabric acoustic panels,
   tall sash windows with velvet curtains and the quad's brick range and trees outside, burgundy upholstered seats,
   navy carpet, brass. Unlike the classroom (a giant room) and the academy (a school's halls), this is one steep
   seat rake facing a stage. Two zones:
   1 The Theatre (64 x 52 m): the oak stage (0.9 m) across the north end under the projection screen (a robotics
     slide: the sense-think-act loop) and two sliding chalkboards; the professor's lectern (landmark) and two
     demonstration benches (a Van de Graaff generator, a robot arm model, glassware, a pendulum) on it; steps up at
     both ends; the pit; the rake of eight tiers (0.45 m each) with three stepped aisles rising south to the cross
     aisle at 3.6 m; side corridors behind glazed oak screens; the rear foyer with two stone stairs up to the cross
     aisle, columns, display cases, benches, plants.
   2 The Foyer (64 x 46 m): the college's great brass orrery (landmark) on its marble plinth under the coffered
     ceiling, ringed by benches between two colonnades with display cases; the gallery round the north end at 3.6 m with brass rails and two stairs;
     display cases under it; the coffee kiosk; an exhibition corner and a reading lounge with leather sofas.
   Built by blender/fam_kit_lecturehall.py (lt_*.py); zone layouts by tools/lecturehall_zones.py.

   Layers: "@layer 0" (the marble flag floor and the rugs over the carpet), "@layer 0.02" (wall-art codes on wall cells: data), "@layer 0.9" (on the stage), "@layer 3.6" (the
   gallery deck and its rails), "@layer 9" (coffered ceiling bays [4, 4]).
   Floor plan (1 cell = 1 m): A B C D F I J K seat rows [4, 2] of tiers 1 - 8 (seats face north)
     m n q r t v w x aisle steps [2, 2] of tiers 1 - 8   X cross aisle [2, 2] (3.6 m)  W its open module over a stair head   z stone stair [2, 8] rising north
     T stage [4, 4] (0.9 m)   U stage steps [2, 2] rising north   | glazed oak screen (runs)   o stone column
     H the orrery [6, 6] (landmark)   Z coffee kiosk [6, 3]   b bench [4, 1]   c display case [3, 1]   p plant [2, 2]
     Y leather sofa [4, 2]   e lecture easel [2, 1]   y book trolley [2, 1]
   Floor overlay (0): f marble flags [4, 4]   g flags with the compass star [4, 4]   R / V patterned rug [6, 4]
   Stage (0.9): L lectern [2, 2] (landmark)   M demonstration bench [6, 2]
   Gallery (3.6): d deck   + brass rail (links)
   Wall art (0.02, data): n notice board  p portrait  x exit sign  c clock  l lecture poster; runs: Q projection
     screen (12 cells), B chalkboards (8 cells), w tall window (4 cells)
   Ceiling (9): 1 coffer [4, 4]   2 coffer with a pendant */
(function (IB) {
  'use strict';
  var CEIL = 9;
  var ART = { n: 'WL_N', p: 'WL_P', x: 'WL_X', c: 'WL_C', l: 'WL_L' };
  var RUNS = { Q: ['WL_Scr', 12], B: ['WL_Board', 8], w: ['WL_Win', 4] };
  var LEFT = { S: [-1, 0], N: [1, 0], E: [0, 1], W: [0, -1] }, FRONT = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] };
  function artOf(grid) {
    if (grid._ltA === undefined) {
      grid._ltA = null;
      (grid.layers || []).forEach(function (l) { if (Math.abs(l.y - 0.02) < 1e-6) grid._ltA = l; });
    }
    return grid._ltA;
  }
  function chooseWall(c, r, horiz, corner, hash, grid, face) {
    if (face === 'corner' || face === 'none') return 'CornerL';
    var A = artOf(grid), code = A ? A.at(c, r) : '.';
    if (RUNS[code] && LEFT[face]) {
      var L = LEFT[face], k = 0, R = RUNS[code];
      while (k < R[1] && A.at(c + L[0] * (k + 1), r + L[1] * (k + 1)) === code) k++;
      return R[0] + Math.min(R[1] - 1, k);
    }
    if (ART[code]) return ART[code];
    var F = FRONT[face], Lf = LEFT[face];
    if (F && Lf) {
      var wall = function (dc, dr) { return grid.at(c + dc, r + dr) === '#'; };
      if (wall(Lf[0], Lf[1]) && wall(Lf[0] + F[0], Lf[1] + F[1])) return 'WL_EndL';
      if (wall(-Lf[0], -Lf[1]) && wall(-Lf[0] + F[0], -Lf[1] + F[1])) return 'WL_EndR';
    }
    return 'WL';
  }
  var ROWS = 'ABCDFIJK', AISLES = 'mnqrtvwx';
  var SYMBOLS = {
    'X': { size: [2, 2], pieces: ['Cross'], face: 0, kind: 'step' },
    'W': { size: [2, 2], pieces: ['CrossOpen'], face: 0, kind: 'step' },
    'z': { size: [2, 8], pieces: ['Stair'], face: 0, kind: 'step' },
    'T': { size: [4, 4], pieces: ['Stage'], face: 0, kind: 'step' },
    'U': { size: [2, 2], pieces: ['StageStep'], face: 0, kind: 'step' },
    '|': { pieces: ['Partition'], rotate: 'run', kind: 'wall' },
    'o': { pieces: ['Column'], kind: 'cover' },
    'H': { size: [6, 6], pieces: ['Landmark_Orrery'], face: 0, kind: 'cover' },
    'Z': { size: [6, 3], pieces: ['Kiosk'], orient: 'wall', kind: 'cover' },
    'b': { size: [4, 1], pieces: ['Bench'], flip: true, kind: 'cover' },
    'c': { size: [3, 1], pieces: ['Case'], flip: true, kind: 'cover' },
    'p': { size: [2, 2], pieces: ['Plant'], kind: 'cover' },
    'Y': { size: [4, 2], pieces: ['Sofa'], flip: true, kind: 'cover' },
    'e': { size: [2, 1], pieces: ['Easel'], flip: true, kind: 'cover' },
    'y': { size: [2, 1], pieces: ['Trolley'], flip: true, kind: 'cover' },
    'f': { size: [4, 4], pieces: ['Flags'], face: 0, collide: false }, 'g': { size: [4, 4], pieces: ['Flags_B'], face: 0, collide: false },
    'R': { size: [6, 4], pieces: ['Rug'], face: 0, collide: false }, 'V': { size: [6, 4], pieces: ['Rug_B'], face: 0, collide: false },
    'L': { size: [2, 2], pieces: ['Landmark_Lectern'], face: 0, kind: 'cover' },
    'M': { size: [6, 2], pieces: ['Landmark_Demo'], face: 0, kind: 'cover' },
    'd': { deck: { thick: 0.4, color: '#C9A06A', edge: '#7E5328', under: '#E8E1D2', with: '*' } },
    '+': { pieces: ['RailHalf'], full: 'RailFull', links: '+', post: 'RailPost', kind: 'wall' },
    '1': { size: [4, 4], pieces: ['Roof_C'], collide: false }, '2': { size: [4, 4], pieces: ['Roof_P'], collide: false }
  };
  for (var k = 0; k < 8; k++) {
    SYMBOLS[ROWS[k]] = { size: [4, 2], pieces: ['Row_' + (k + 1)], face: 0, kind: 'step' };
    SYMBOLS[AISLES[k]] = { size: [2, 2], pieces: ['Aisle_' + (k + 1)], face: 0, kind: 'step' };
  }
  var GLOW = { GateFrame: { piece: 'GateFrame_LED' }, Roof_P: { piece: 'Roof_P_LED' }, Landmark_Lectern: { piece: 'Landmark_Lectern_LED' },
    Kiosk: { piece: 'Kiosk_LED' } };
  for (k = 1; k <= 8; k++) GLOW['Aisle_' + k] = { piece: 'Aisle_' + k + '_LED' };
  var WALLS = ['WL', 'WL_EndL', 'WL_EndR', 'CornerL'];
  Object.keys(ART).forEach(function (a) { WALLS.push(ART[a]); });
  Object.keys(RUNS).forEach(function (a) {
    var R = RUNS[a];
    for (var i = 0; i < R[1]; i++) {
      WALLS.push(R[0] + i);
      if (a === 'w' || (a === 'Q' && i > 0 && i < R[1] - 1)) GLOW[R[0] + i] = { piece: R[0] + i + '_LED' };
    }
  });
  var PIECES = WALLS.concat(['GateFrame', 'GateShutter', 'TrailWall', 'TrailWall_B', 'TrailWall_C', 'Hatch', 'Stand']);
  Object.keys(SYMBOLS).forEach(function (ch) {
    var d = SYMBOLS[ch];
    if (d.deck) return;
    d.pieces.concat(d.full ? [d.full] : [], d.post ? [d.post] : []).forEach(function (n) { if (PIECES.indexOf(n) < 0) PIECES.push(n); });
  });
  Object.keys(GLOW).forEach(function (g) { if (PIECES.indexOf(GLOW[g].piece) < 0) PIECES.push(GLOW[g].piece); });

  IB.registerTheme({
    id: 'lecturehall', name: 'College Lecture Theatre', family: 'kit-lecturehall', prefix: 'KIT_LECTUREHALL_',
    palette: ['#8E2B32', '#C08A4E', '#2E3B5E', '#D2A24A'],
    env: {
      sky: null, clear: '#EFE4CC', fog: { color: '#EEE5D2', near: 50, far: 140 }, clouds: false,
      sun: [0.62, 0.7, 0.36],             // morning sun through the east windows
      sunColor: '#FFF0D8',
      ceiling: { height: CEIL, color: '#E8E1D2' }
    },
    floor: {
      color: '#3A4767', trail: '#8C7A5E', outside: '#3A4767',
      lines: [{ dir: 'x', every: 1, width: 0.012, color: '#33405E', y: 0.008 }]
    },
    wall: { height: CEIL, roof: '#E8E1D2', facing: 'open', choose: chooseWall, cols: true },
    dataLayers: [0.02],
    symbols: SYMBOLS,
    glow: GLOW,
    gate: { frame: 'GateFrame', shutter: 'GateShutter', height: 3.3, shutterHeight: 3.05 },
    trail: { wall: 'TrailWall', variants: ['TrailWall_B', 'TrailWall', 'TrailWall_C', 'TrailWall'], height: CEIL },
    hatch: 'Hatch', stand: 'Stand',
    backdrop: null,
    budget: { prop: 4800, landmark: 8000, total: 100000 },   // the seat rows carry six upholstered seats and a desk each; the book trolley its books
    allPieces: function () { return PIECES.slice(); },
    borrowed: function () { return []; },
    levels: {
      lecturehall: {
        name: 'College Lecture Theatre',
        intro: 'Robots have taken the great lecture theatre. Fight down the seat rake to the stage, then through the foyer round the old orrery.',
        zones: [
          { map: 'lecturehall_1', label: 'The theatre', waves: [
            [['crawler', 24], ['gunner', 12], ['drone', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 15], ['drone', 6], ['gunner', 10], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['drone', 6], ['soldier', 8], ['blader', 6]]] },
          { map: 'lecturehall_2', label: 'The foyer', waves: [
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
