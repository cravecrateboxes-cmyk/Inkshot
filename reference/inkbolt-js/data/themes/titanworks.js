/* Theme: Titan Works (kit-titanworks) -- map 48: the bright assembly works where the heaviest bipedal titans are
   built (never a four-legged walker, not even as a prop). Daylight halls under a sawtooth north-light roof (the roof
   bays hang from the ceiling: trusses, purlins, glazing showing the sky, high-bay lamp fittings that stay dark in the
   day); concrete plinths, teal profiled sheeting to 3.4 m, cream sheeting above, a clerestory window band, the crane
   runway girder on every wall, blue-grey portal columns every 8 m (one in four carries the works banner). Two zones:
   1 The assembly hall (72 x 64 m): the VANGUARD titan (TW-01, ~15 m: ivory armour, signal-orange trims, a rotary
     cannon and a power fist) half built in its gantry (landmark; walkable decks at 5 m, stairs up the back of both
     towers, the left pauldron hanging from the hoist), four mechs on their assembly jigs, a cannon arm on its
     cradles, a leg in its fixture, a head on its stand, the stores along the north wall.
   2 The test bays (72 x 62 m): the finished BASTION titan (TW-02: ivory and cobalt, tower shield, rail gun, missile
     pods) on its turntable test pad (landmark), two firing lanes between precast blast walls with sandbag berms and
     targets at their north ends, lane consoles, a mech in its test cell either side, stores in the south.
   Built by blender/fam_kit_titanworks.py (tw_hall.py, tw_titan.py, tw_props.py on nm_kit.py); zone layouts by
   tools/titanworks_zones.py.

   Floor plan (1 cell = 1 m; prefab sizes [x, z] as modelled):
     # wall (Wall_Clad; a portal column every 8 m, Wall_ColumnSign now and then; pipe runs, electrics; Wall_Corner)
     Y the gantry with VANGUARD [20, 14] (landmark, zone 1)   Z the test pad with BASTION [16, 14] (landmark, zone 2)
     J mech jig, bare frame [6, 6]   K mech jig, half armoured [6, 6]   Q the same turned round
     A cannon arm on its cradles [3, 6]   L leg in its fixture [4, 4]   H head on its stand [3, 3]
     p armour plates [3, 2]   C reactor cells [3, 2]   x crates [2, 2]   X long crates [3, 2]   d drums [2, 2]
     o cable spool [2, 2]   w welding cart [2, 1]   n console [3, 1]   N console facing north   g barrier [2, 1]
     W weld screens [3, 1]   B blast wall [4, 1]   b blast wall along z   M sandbag berm with targets [6, 2]
     R parts racking [6, 2]   F forklift [2, 4]   O a load on the overhead crane [3, 3] (7 - 9 m up)
     l walkway line (runs, no collision)   c cable protector (runs, no collision) */
(function (IB) {
  'use strict';
  function gateDist(grid, c, r) {
    if (r !== 0 && r !== grid.h - 1) return 99;
    var ch = r === 0 ? 'G' : 'E', a = -1, b = -1;
    for (var x = 0; x < grid.w; x++) if (grid.at(x, r) === ch) { if (a < 0) a = x; b = x; }
    return a < 0 ? 99 : Math.abs(c + 0.5 - (a + b + 1) / 2);
  }
  function chooseWall(c, r, horiz, corner, hash, grid, face) {
    if (gateDist(grid, c, r) < 2.6) return null;            // the gate's portal covers these cells
    if (face === 'none' || face === 'corner') return 'Wall_Corner';
    var along = (face === 'N' || face === 'S') ? c : r, len = (face === 'N' || face === 'S') ? grid.w : grid.h;
    if (along % 8 === 4 && along >= 2 && along <= len - 3 && gateDist(grid, c, r) > 4) return hash(c * 5 + 1, r * 3 + 7) < 0.3 ? 'Wall_ColumnSign' : 'Wall_Column';
    if ((face === 'E' || face === 'W') && (along <= 1 || along >= len - 2)) return 'Wall_CladX';   // its girder crosses the corner a few mm higher
    if (along % 8 === 3 || along % 8 === 5) return 'Wall_Clad';     // nothing tucked against a column
    var h = hash(c * 7 + 3, r * 13 + 1);
    if (h < 0.06) return 'Wall_Pipe';
    if (h < 0.1) return 'Wall_Panel';
    return 'Wall_Clad';
  }
  var WALLS = ['Wall_Clad', 'Wall_CladX', 'Wall_Column', 'Wall_ColumnSign', 'Wall_Pipe', 'Wall_Panel', 'Wall_Corner'];
  var BAYS = ['CeilBay', 'CeilBay_Lamp', 'CeilBay', 'CeilBay', 'CeilBay_Lamp'];
  var SYMBOLS = {
    // what fills the hall between the titans: pallet racking, the forklift, loads on the overhead crane (hung 7 - 9 m
    // up: people walk under them), walkway lines and cable protectors on the floor (walked over)
    'R': { size: [6, 2], pieces: ['PartsRack'], orient: 'wall', kind: 'cover' },
    'F': { size: [2, 4], pieces: ['Forklift'], face: 0, kind: 'cover' },
    'O': { size: [3, 3], pieces: ['CraneLoad'], kind: 'cover' },
    'l': { pieces: ['Lane'], rotate: 'run', collide: false },
    'c': { pieces: ['CableRun'], rotate: 'run', collide: false },
    'Y': { size: [20, 14], pieces: ['Landmark_Gantry'], face: 0, kind: 'wall', with: { Landmark_Gantry: ['Landmark_TitanA', 'Landmark_TitanA_Top'] } },
    'Z': { size: [16, 14], pieces: ['Landmark_TestPad'], face: 0, kind: 'wall', with: { Landmark_TestPad: ['Landmark_TitanB', 'Landmark_TitanB_Top'] } },
    'J': { size: [6, 6], pieces: ['MechJig_A'], face: 0, kind: 'wall' },
    'K': { size: [6, 6], pieces: ['MechJig_B'], face: 0, kind: 'wall' },
    'Q': { size: [6, 6], pieces: ['MechJig_B'], face: Math.PI, kind: 'wall' },
    'A': { size: [3, 6], pieces: ['ArmCradle'], face: 0, kind: 'cover' },
    'L': { size: [4, 4], pieces: ['LegFixture'], face: 0, kind: 'cover' },
    'H': { size: [3, 3], pieces: ['HeadStand'], rotate: 'random90', kind: 'cover' },
    'p': { size: [3, 2], pieces: ['Plates'], face: 0, kind: 'cover' },
    'C': { size: [3, 2], pieces: ['PowerCells'], face: 0, kind: 'cover' },
    'x': { size: [2, 2], pieces: ['Crates_A'], rotate: 'random90', kind: 'cover' },
    'X': { size: [3, 2], pieces: ['Crates_B'], face: 0, kind: 'cover' },
    'd': { size: [2, 2], pieces: ['Drums'], rotate: 'random90', kind: 'cover' },
    'o': { size: [2, 2], pieces: ['Spool'], rotate: 'random90', kind: 'cover' },
    'w': { size: [2, 1], pieces: ['WeldCart'], face: 0, kind: 'cover' },
    'n': { size: [3, 1], pieces: ['Console'], face: 0, kind: 'cover' },
    'N': { size: [3, 1], pieces: ['Console'], face: Math.PI, kind: 'cover' },
    'g': { size: [2, 1], pieces: ['Barrier'], face: 0, kind: 'cover' },
    'W': { size: [3, 1], pieces: ['WeldScreen'], face: 0, kind: 'cover' },
    'B': { size: [4, 1], pieces: ['BlastWall'], face: 0, kind: 'cover' },
    'b': { size: [4, 1], pieces: ['BlastWall'], face: Math.PI / 2, kind: 'cover' },
    'M': { size: [6, 2], pieces: ['Berm'], face: 0, kind: 'cover' }
  };
  // the sky through the clerestory, the gate's window strip and the north lights (glow companions: drawn unlit, they
  // light nothing)
  var GLOW = { GateFrame: { piece: 'GateGlow' }, CeilBay: { piece: 'CeilSky' }, CeilBay_Lamp: { piece: 'CeilSky' } };
  WALLS.forEach(function (w) { if (w !== 'Wall_Corner') GLOW[w] = { piece: 'WallGlow' }; });
  var PIECES = WALLS.concat(BAYS.filter(function (b, i) { return BAYS.indexOf(b) === i; }),
    ['GateFrame', 'GateShutter', 'TrailWall', 'TrailWall_Board', 'TrailWall_Lockers', 'TrailWall_Ext', 'TrailWall_End', 'Hatch', 'Stand', 'WallGlow', 'GateGlow', 'CeilSky']);
  Object.keys(SYMBOLS).forEach(function (ch) {
    var d = SYMBOLS[ch], list = d.pieces.slice();
    if (d.with) Object.keys(d.with).forEach(function (n) { list = list.concat(d.with[n]); });
    list.forEach(function (n) { if (PIECES.indexOf(n) < 0) PIECES.push(n); });
  });

  IB.registerTheme({
    id: 'titanworks', name: 'Titan Works', family: 'kit-titanworks', prefix: 'KIT_TITANWORKS_',
    palette: ['#EEEBE2', '#E8692A', '#2F8088', '#2F6DB5'],
    env: {
      sky: null, clear: '#E6ECF0',
      fog: { color: '#E4E7E6', near: 60, far: 230 },
      sun: [0.35, 0.8, -0.45],          // the north light falls steeply through the sawtooth glazing
      ceiling: { height: 26.0, color: '#C9CFD2', light: BAYS, every: 8 },
      clouds: false
    },
    // power-floated concrete: 6 m saw-cut joints, the yellow walkway lines come from the joints' colour
    floor: { color: '#C8C3B8', trail: '#BDB8AD', outside: '#A9A49A',
      lines: [{ dir: 'x', every: 6, width: 0.05, color: '#A39E93', y: 0.008 }, { dir: 'z', every: 6, width: 0.05, color: '#A39E93', y: 0.0105 }] },
    wall: { height: 26.4, roof: '#C9CFD2', facing: 'open', choose: chooseWall, cols: true },
    symbols: SYMBOLS,
    glow: GLOW,
    gate: { frame: 'GateFrame', shutter: 'GateShutter', height: 3.2, shutterHeight: 3.05 },
    trail: { wall: 'TrailWall', height: 26.3, variants: ['TrailWall', 'TrailWall_Board', 'TrailWall', 'TrailWall_Lockers', 'TrailWall', 'TrailWall_Ext'],
      end: 'TrailWall_End' },
    hatch: 'Hatch', stand: 'Stand',
    backdrop: null,
    // the titans are the biggest pieces in the game (each split in two: legs, then the rest); the mech jigs are props
    budget: { prop: 8000, landmark: 10000, total: 106000 },
    allPieces: function () { return PIECES.slice(); },
    levels: {
      titanworks: {
        name: 'Titan Works',
        intro: 'The works where they build the titans. Clear the assembly hall (the gantry stairs take you up beside VANGUARD), then the test bays round BASTION.',
        zones: [
          { map: 'titanworks_1', label: 'The assembly hall', waves: [
            [['crawler', 24], ['gunner', 12], ['drone', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 15], ['drone', 6], ['gunner', 10], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['drone', 6], ['soldier', 9], ['blader', 4]]] },
          { map: 'titanworks_2', label: 'The test bays', waves: [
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
