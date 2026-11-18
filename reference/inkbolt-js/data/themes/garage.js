/* Theme: Giant Garage Workshop (kit-garage, map 54) -- a real suburban double garage and its workshop, seen by a
   toy-sized player and robots (everything x6: the 2.7 m ceiling is 16 m up, the workbench top 5.4 m). A warm
   afternoon: low sun through the window row of the sectional garage door, twin-tube shop lights hanging on chains
   from the exposed joists, grey concrete with oil spots, painted pale grey block walls under cream drywall. Unlike the
   bedroom, the living room and the garden this is a working space: steel, tools, oil and a car up on stands.
   Two zones:
   1 The Car Bay (72 x 64 m): the landmark, a made-up 1960s MARINO coupe in mint green up on four jack stands (25 m
     long, its sills 3 m off the floor: the player and the robots run underneath it between the stands), the hood
     propped open over the straight-six, the front-left wheel off and lying on the floor with its nuts in the hub cap,
     the trolley jack at its nose, a creeper, the drain pan; red rolling tool chests, tyre stacks, parts cartons,
     jerry cans, paint cans and the battery charger corner for cover; steel shelving on the west wall, the old
     fridge and the water heater in the corners, the mower and the wheelbarrow by the sectional garage door (south
     wall), the garage door opener on the ceiling, the side door and a window in the east wall.
   2 The Workshop (72 x 62 m): the second landmark, the workbench run along the north wall (eight modules: a double
     plank top on 4x4 legs, the lower shelf of bins and cans, the pegboard behind with saws, hammers, spanners,
     screwdrivers and a level on hooks, the vise, the site radio, the open toolbox, the drill on its charger, the
     clamp lamp), its top 5.4 m up and walkable, reached by two planks leaning on it; shelving, the mower, the
     barrow, the mop bucket full of water, the shop vac, the ladder, sacks, lumber, the box fan.
   Built by blender/fam_kit_garage.py (gw_*.py); zone layouts by tools/garage_zones.py.

   A zone file has the floor plan and three layers: "@layer 0.01" (floor marks), "@layer 0.02" (wall-art codes on the
   wall cells: a data layer, theme.dataLayers) and "@layer 16" (ceiling bays [4, 4]).
   Floor plan (1 cell = 1 m, prefab sizes [x, z]):
     Q the car [26, 12] (landmark: Landmark_Car with Landmark_CarUnder and Landmark_CarWheels)   J floor jack [8, 3]
     W the loose wheel [4, 4]   d drain pan [4, 4]   R creeper [6, 3]   T tool chest [5, 3] (two variants)
     Y tyre stack [4, 4]   B battery [2, 2]   j jerry can [2, 1]   p paint cans [2, 2]   c cartons [4, 2] (two)
     o oil and spray cans   k floor clutter (no collision)   L lumber [6, 3]   M mower [4, 6]   X wheelbarrow [10, 5]
     U mop bucket [3, 3]   V shop vac [3, 3]   F fridge [5, 5]   H water heater [3, 3]   n box fan [4, 1]
     A step ladder [4, 5]   K sacks [4, 3]   Z steel shelving [6, 3] (back to the wall)   x a toolbox opened out on the
     floor, its tools fanned round it [6, 4]   g a coiled garden hose with its spray gun [5, 5]
     b workbench run [4, 4] (landmark; sequence: BenchL, BenchA / BenchB repeating, BenchR; walkable top at 5.4 m)
     z plank ramp [2, 14] rising north onto the bench (walkable steps, battens along its edges)
     u the landing at the door into the house [10, 5] (back to the wall, four steps up to 1.2 m, walkable)
   Floor marks (0.01): O oil stain [2, 2]   - the charger lead lying on the floor (runs)   C carton drip sheet [4, 4]
     D drop cloth [6, 6]   q floor drain [2, 2]   t trench drain (runs)   l painted bay line (runs)
   Wall art (0.02, data): o outlet  b breaker panel  h hose  r garden tools  c calendar  f extinguisher; runs: D sectional garage door (15 cells), e side door
     (7 cells), w window (6 cells): each module draws its slice of the run
   Ceiling (16): 1 joist bay [4, 4]   2 bay with a shop light   3 bay with the door opener */
(function (IB) {
  'use strict';
  var R90 = Math.PI / 2;
  var CEIL = 16;
  var ART = { o: 'WG_O', b: 'WG_B', h: 'WG_H', r: 'WG_R', c: 'WG_C', f: 'WG_F' };
  var RUNS = { D: ['WG_Door', 15], e: ['WG_Side', 7], w: ['WG_Win', 6] };
  var LEFT = { S: [-1, 0], N: [1, 0], E: [0, 1], W: [0, -1] };
  function artOf(grid) {
    if (grid._gwA === undefined) {
      grid._gwA = null;
      (grid.layers || []).forEach(function (l) { if (Math.abs(l.y - 0.02) < 1e-6) grid._gwA = l; });
    }
    return grid._gwA;
  }
  function chooseWall(c, r, horiz, corner, hash, grid, face) {
    if (face === 'corner' || face === 'none') return 'CornerG';
    var A = artOf(grid), code = A ? A.at(c, r) : '.';
    if (RUNS[code] && LEFT[face]) {   // a cut run: module k counts the run's cells on the module's left
      var L = LEFT[face], k = 0, R = RUNS[code];
      while (k < R[1] && A.at(c + L[0] * (k + 1), r + L[1] * (k + 1)) === code) k++;
      return R[0] + Math.min(R[1] - 1, k);
    }
    if (ART[code]) return ART[code];
    // beside an inside corner: the module whose mouldings stop short on that side
    var F = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] }[face], Lf = LEFT[face];
    if (F && Lf) {
      var wall = function (dc, dr) { return grid.at(c + dc, r + dr) === '#'; };
      if (wall(Lf[0], Lf[1]) && wall(Lf[0] + F[0], Lf[1] + F[1])) return 'WG_EndL';
      if (wall(-Lf[0], -Lf[1]) && wall(-Lf[0] + F[0], -Lf[1] + F[1])) return 'WG_EndR';
    }
    return 'WG';
  }
  function flat(pieces, rot) { return { pieces: pieces, collide: false, rotate: rot || 0 }; }

  var SYMBOLS = {
    // ---- the car bay
    'Q': { size: [26, 12], pieces: ['Landmark_Car'], face: 0, kind: 'cover', with: { Landmark_Car: ['Landmark_CarUnder', 'Landmark_CarWheels'] } },
    'J': { size: [8, 3], pieces: ['FloorJack'], face: 0, kind: 'cover' },
    'W': { size: [4, 4], pieces: ['Wheel_Off'], rotate: 0, kind: 'cover' },
    'd': { size: [4, 4], pieces: ['DrainPan'], rotate: 0, kind: 'cover' },
    'R': { size: [6, 3], pieces: ['Creeper'], flip: true, kind: 'cover' },
    'T': { size: [5, 3], pieces: ['ToolChest_A', 'ToolChest_B'], flip: true, kind: 'cover' },
    'Y': { size: [4, 4], pieces: ['TyreStack'], kind: 'cover' },
    'B': { size: [2, 2], pieces: ['Battery'], flip: true, kind: 'cover' },
    'j': { size: [2, 1], pieces: ['JerryCan'], flip: true, kind: 'cover' },
    'p': { size: [2, 2], pieces: ['PaintStack'], kind: 'cover' },
    'c': { size: [4, 2], pieces: ['Cartons_A', 'Cartons_B'], flip: true, kind: 'cover' },
    'o': { pieces: ['OilCans'], rotate: 'random90', kind: 'cover' },
    'k': { pieces: ['Clutter_A'], rotate: 'random90', collide: false },
    'L': { size: [6, 3], pieces: ['Lumber'], flip: true, kind: 'cover' },
    'M': { size: [4, 6], pieces: ['Mower'], face: 0, kind: 'cover' },
    'X': { size: [10, 5], pieces: ['Barrow'], flip: true, kind: 'cover' },
    'U': { size: [3, 3], pieces: ['MopBucket'], rotate: 0, kind: 'cover' },
    'V': { size: [3, 3], pieces: ['ShopVac'], kind: 'cover' },
    'F': { size: [5, 5], pieces: ['Fridge'], orient: 'open', kind: 'cover' },
    'H': { size: [3, 3], pieces: ['Heater'], kind: 'cover' },
    'n': { size: [4, 1], pieces: ['BoxFan'], flip: true, kind: 'cover' },
    'A': { size: [4, 5], pieces: ['Ladder'], face: 0, kind: 'cover' },
    'K': { size: [4, 3], pieces: ['Sacks'], flip: true, kind: 'cover' },
    'Z': { size: [6, 3], pieces: ['Shelving_A'], orient: 'wall', kind: 'cover' },
    'x': { size: [6, 4], pieces: ['ToolSpill'], flip: true, kind: 'cover' },
    'g': { size: [5, 5], pieces: ['Hose'], flip: true, kind: 'cover' },
    // ---- the workshop
    'b': { size: [4, 4], pieces: ['Landmark_BenchL', 'Landmark_BenchA', 'Landmark_BenchB', 'Landmark_BenchR'], sequence: 'run', face: 0, kind: 'cover' },
    'z': { size: [2, 14], pieces: ['Plank_A', 'Plank_B'], face: 0, kind: 'step' },
    'u': { size: [10, 5], pieces: ['Landing'], orient: 'wall', kind: 'step' },
    // ---- floor marks (layer 0.01)
    'O': { size: [2, 2], pieces: ['F_Oil'], collide: false, rotate: 0 },
    '-': { pieces: ['F_Cable'], rotate: 'run', collide: false },
    'C': { size: [4, 4], pieces: ['F_Card'], collide: false, rotate: 0 },   // a flattened carton laid as a drip sheet
    'D': { size: [6, 6], pieces: ['F_Tarp'], collide: false, rotate: 0 },   // a painter's drop cloth
    'q': { size: [2, 2], pieces: ['F_Drain'], collide: false, rotate: 0 },
    't': { pieces: ['F_Trench'], rotate: 'run', collide: false },
    'l': { pieces: ['F_Line'], rotate: 'run', collide: false },
    // ---- ceiling (layer 16)
    '1': { size: [4, 4], pieces: ['Roof_J'], collide: false }, '2': { size: [4, 4], pieces: ['Roof_L'], collide: false },
    '3': { size: [4, 4], pieces: ['Roof_D'], collide: false }
  };

  // glow companions: the garage door's window row, the side door's fan light, the window, the shop light tubes, the
  // opener's lamp, the work light on the gate collar, the bench's clamp lamp
  var GLOW = { GateFrame: { piece: 'GateFrame_LED' }, Roof_L: { piece: 'Roof_L_LED' }, Roof_D: { piece: 'Roof_D_LED' },
    Landmark_BenchR: { piece: 'Landmark_BenchR_LED' } };
  var WALLS = ['WG', 'WG_EndL', 'WG_EndR', 'CornerG'];
  Object.keys(ART).forEach(function (k) { WALLS.push(ART[k]); });
  var LIT = { WG_Door: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13], WG_Side: [1, 2, 3, 4, 5], WG_Win: [0, 1, 2, 3, 4, 5] };
  Object.keys(RUNS).forEach(function (k) {
    var R = RUNS[k];
    for (var i = 0; i < R[1]; i++) {
      WALLS.push(R[0] + i);
      if (LIT[R[0]].indexOf(i) >= 0) GLOW[R[0] + i] = { piece: R[0] + i + '_LED' };
    }
  });
  var PIECES = WALLS.concat(['GateFrame', 'GateShutter', 'TrailWall', 'TrailWall_B', 'Hatch', 'Stand']);
  Object.keys(SYMBOLS).forEach(function (ch) {
    var d = SYMBOLS[ch];
    d.pieces.concat(d.with ? [].concat.apply([], Object.keys(d.with).map(function (k) { return d.with[k]; })) : []).forEach(function (n) { if (PIECES.indexOf(n) < 0) PIECES.push(n); });
  });
  Object.keys(GLOW).forEach(function (k) { if (PIECES.indexOf(GLOW[k].piece) < 0) PIECES.push(GLOW[k].piece); });

  IB.registerTheme({
    id: 'garage', name: 'Giant Garage Workshop', family: 'kit-garage', prefix: 'KIT_GARAGE_',
    palette: ['#5DB6A5', '#D3352B', '#F2C12E', '#B98953'],
    env: {
      sky: null, clear: '#E9E2D2', fog: { color: '#EAE3D3', near: 60, far: 170 }, clouds: false,
      sun: [0.25, 0.62, 0.74],            // low afternoon sun in through the garage door (south)
      sunColor: '#FFE7C4',
      ceiling: { height: CEIL, color: '#E3DFD4' }   // joists and lights come from the zone's "@layer 16" grid
    },
    // grey power-floated concrete poured in bays (a real metre: 6 m here), every other bay a shade darker, saw-cut
    // joints between them
    floor: {
      color: '#B6B3AA', trail: '#ADAAA1', outside: '#B6B3AA', checker: { every: 6, color: '#B0ADA4' },
      lines: [{ dir: 'x', every: 6, width: 0.05, color: '#97948C', y: 0.008 }, { dir: 'z', every: 6, width: 0.05, color: '#97948C', y: 0.0105 }]
    },
    wall: { height: CEIL, roof: '#E3DFD4', facing: 'open', choose: chooseWall, cols: true },
    dataLayers: [0.02],
    symbols: SYMBOLS,
    glow: GLOW,
    gate: { frame: 'GateFrame', shutter: 'GateShutter', height: 3.3, shutterHeight: 3.05 },
    trail: { wall: 'TrailWall', variants: ['TrailWall_B', 'TrailWall', 'TrailWall'], height: CEIL },
    hatch: 'Hatch', stand: 'Stand',
    backdrop: null,
    budget: { prop: 4000, landmark: 8000, total: 102000 },   // giant-scale props: every millimetre of detail is 6 mm here
    allPieces: function () { return PIECES.slice(); },
    borrowed: function () { return []; },
    levels: {
      garage: {
        name: 'Giant Garage Workshop',
        intro: 'Shrunk to toy size, you face robots swarming a giant garage. Fight under the car up on its stands, then take the workshop and its towering workbench.',
        zones: [
          { map: 'garage_1', label: 'The car bay', waves: [
            [['crawler', 24], ['gunner', 12], ['drone', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 15], ['drone', 6], ['gunner', 10], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['drone', 6], ['soldier', 8], ['blader', 6]]] },
          { map: 'garage_2', label: 'The workshop', waves: [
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
