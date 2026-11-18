/* Theme: Giant Kitchen (kit-bigkitchen) -- map 47: a sunny retro kitchen at toy scale. A "tiny" theme like the Big
   Bedroom and the Living Room (the same conventions: everything x6, an 18 m ceiling, walls 18.4 m, pieces against a
   wall keep their backs 0.32 m off its face): the player and the robots are toy sized among mint cabinets with cherry
   handles, butcher-block worktops at 5.4 m, a white tiled splashback, cream striped wallpaper over a beadboard dado,
   a chequered cream and mint floor. Morning sun through sash windows round the room, cherry pendant lamps every 16 m;
   giant things on the floor make the routes and the cover (stools, a knocked-over chair, a dropped tea towel, a fallen
   pan, the mop across the floor, rugs, crumbs). Two zones:
   1 The cooking side (72 x 64 m): counter runs along the north wall either side of the back door (door, drawer and
     corner units with their upper cabinets; the range cooker, landmark: oven window, knobs, a stock pot and a kettle
     on the hob, the hood above), the sink run along the west wall under the window, the island in the middle (its
     top at 5.4 m is walkable) with a stair of giant cookbooks up to it, groceries dropped all over the floor as
     cover: cereal boxes, milk cartons, tins, a flour sack, fruit, a spilled shopping bag, a crate of vegetables,
     cookbooks, a wooden spoon, a runner rug, the pedal bin.
   2 The dining end (72 x 62 m): the retro fridge (landmark: a child's drawings, a shopping list and magnets on its
     door) against the north wall beside a short counter run and a corner unit, another counter run east, the dining
     table under its gingham cloth with four chairs (people pass under the table and the seats), the pet corner (its
     bed, its bowls), the bin and the mop bucket, more spilled shopping.
   Built by blender/fam_kit_bigkitchen.py (bk_room.py, bk_props.py on nm_kit.py); zone layouts by
   tools/bigkitchen_zones.py.

   Floor plan (1 cell = 1 m; prefab sizes [x, z] as modelled; counters turn their backs to the nearest wall):
     # wall (Wall_Paint with a socket or a clock now and then; Wall_Tile behind counters; Wall_WinL / M / R behind
       the sink; Wall_Corner)
     A counter with doors [4, 4]   D drawers [4, 4]   k the sink [4, 4]   c corner / utensil unit [4, 4]
     R the range cooker [6, 4] (landmark, zone 1, with its hood)   F the fridge [5, 4] (landmark, zone 2)
     I the island [12, 6] (walkable top)   s the cookbook stair [2, 11] (rises north to the island)
     T the dining table [10, 6]   d chair [3, 3] (back north)   C chair turned (back south)
     x cereal box   X cereal box lying [2, 2]   m milk [2, 1]   t tins [2, 1]   f flour   o fruit [2, 2]
     b shopping bag [3, 2]   r vegetable crate [2, 2]   w pet bowls [2, 1]   B pet bed [3, 3]   n bin [2, 2]
     u mop bucket [2, 2]   q cookbooks [2, 1]   p wooden spoon [2, 1] (no collision)   _ rug [4, 2] (no collision)
     K stool [4, 4]   H chair knocked over [3, 6]   e tea towel [4, 3]   z frying pan [5, 3]   M mop [9, 2]
     y crumbs [3, 3] (no collision)   U kitchen rug [12, 7] (no collision)   g spilled flour bag [4, 4]
     Q pile of cookbooks [3, 3]   O colander on its side [4, 4]   j toaster on its side [4, 3] */
(function (IB) {
  'use strict';
  var COUNTER = 'ADkcRF';
  function gateDist(grid, c, r) {
    if (r !== 0 && r !== grid.h - 1) return 99;
    var ch = r === 0 ? 'G' : 'E', a = -1, b = -1;
    for (var x = 0; x < grid.w; x++) if (grid.at(x, r) === ch) { if (a < 0) a = x; b = x; }
    return a < 0 ? 99 : Math.abs(c + 0.5 - (a + b + 1) / 2);
  }
  var OPEN = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] };
  // the module's own +x along the wall, per facing (three.js yaw: S 0, N pi, E pi/2, W -pi/2)
  var ALONG = { S: [1, 0], N: [-1, 0], E: [0, -1], W: [0, 1] };
  function chooseWall(c, r, horiz, corner, hash, grid, face) {
    if (gateDist(grid, c, r) < 2.6) return null;            // the back door's frame covers these two cells
    if (face === 'none' || face === 'corner') return 'Wall_Corner';
    var o = OPEN[face], front = grid.at(c + o[0], r + o[1]);
    if (front === 'k') {                                      // the window over the sink: left end, middle, right end
      var a = ALONG[face];
      var lo = grid.at(c - a[0] + o[0], r - a[1] + o[1]) === 'k', hi = grid.at(c + a[0] + o[0], r + a[1] + o[1]) === 'k';
      return !lo ? 'Wall_WinL' : !hi ? 'Wall_WinR' : 'Wall_WinM';
    }
    if (COUNTER.indexOf(front) >= 0) return 'Wall_Tile';
    // daylight: a 4 m sash window every 16 m along the plain walls (the sun comes in through them; their panes are
    // the glow companions, so every light in the room has a source you can see)
    var along = (face === 'N' || face === 'S') ? c : r, len = (face === 'N' || face === 'S') ? grid.w : grid.h, k = (along + 5) % 16;
    if (along > 5 && along < len - 6 && gateDist(grid, c, r) > 6 && k >= 6 && k <= 9) {
      var hz = face === 'N' || face === 'S', free = function (dk) { var cc = c + (hz ? dk : 0), rr = r + (hz ? 0 : dk); return grid.at(cc + o[0], rr + o[1]) !== '#' && COUNTER.indexOf(grid.at(cc + o[0], rr + o[1])) < 0; };
      if (free(6 - k) && free(9 - k) && free(7 - k) && free(8 - k)) {
        var lo2 = (face === 'S' || face === 'W') ? 6 : 9;
        return k === lo2 ? 'Wall_WinPL' : k === 15 - lo2 ? 'Wall_WinPR' : 'Wall_WinPM';
      }
    }
    var h = hash(c * 7 + 3, r * 13 + 1);
    if (h < 0.012) return 'Wall_Clock';
    if (h < 0.07) return 'Wall_Socket';
    return 'Wall_Paint';
  }
  var WALLS = ['Wall_Paint', 'Wall_Socket', 'Wall_Clock', 'Wall_Tile', 'Wall_WinL', 'Wall_WinM', 'Wall_WinR', 'Wall_WinPL', 'Wall_WinPM', 'Wall_WinPR', 'Wall_Corner'];
  var SYMBOLS = {
    'A': { size: [4, 4], pieces: ['Counter_A'], orient: 'wall', kind: 'wall' },
    'D': { size: [4, 4], pieces: ['Counter_D'], orient: 'wall', kind: 'wall' },
    'k': { size: [4, 4], pieces: ['Counter_Sink'], orient: 'wall', kind: 'wall' },
    'c': { size: [4, 4], pieces: ['Counter_C'], orient: 'wall', kind: 'wall' },
    'R': { size: [6, 4], pieces: ['Landmark_Range'], orient: 'wall', kind: 'wall', with: { Landmark_Range: ['Landmark_RangeHood'] } },
    'F': { size: [5, 4], pieces: ['Landmark_Fridge'], orient: 'wall', kind: 'wall' },
    'I': { size: [12, 6], pieces: ['Island'], face: 0, kind: 'wall' },
    's': { size: [2, 11], pieces: ['BookStair'], face: 0, kind: 'cover' },
    'T': { size: [10, 6], pieces: ['Table'], face: 0, kind: 'cover' },
    'd': { size: [3, 3], pieces: ['Chair'], face: 0, kind: 'cover' },
    'C': { size: [3, 3], pieces: ['Chair'], face: Math.PI, kind: 'cover' },
    'x': { pieces: ['Cereal_A'], rotate: 'random90', kind: 'cover' },
    'X': { size: [2, 2], pieces: ['Cereal_B'], flip: true, kind: 'cover' },
    'm': { size: [2, 1], pieces: ['Milk'], flip: true, kind: 'cover' },
    't': { size: [2, 1], pieces: ['Tins_A', 'Tins_B'], flip: true, kind: 'cover' },
    'f': { pieces: ['Flour'], rotate: 'random90', kind: 'cover' },
    'o': { size: [2, 2], pieces: ['Fruit'], flip: true, kind: 'cover' },
    'b': { size: [3, 2], pieces: ['Shopping'], flip: true, kind: 'cover' },
    'r': { size: [2, 2], pieces: ['Crate'], flip: true, kind: 'cover' },
    'w': { size: [2, 1], pieces: ['Bowls'], flip: true, kind: 'cover' },
    'B': { size: [3, 3], pieces: ['CatBed'], kind: 'cover' },
    'n': { size: [2, 2], pieces: ['Bin'], flip: true, kind: 'cover' },
    'u': { size: [2, 2], pieces: ['Bucket'], flip: true, kind: 'cover' },
    'q': { size: [2, 1], pieces: ['Books'], flip: true, kind: 'cover' },
    'p': { size: [2, 1], pieces: ['Spoon'], flip: true, collide: false },
    '_': { size: [4, 2], pieces: ['Rug'], collide: false },
    // the big things on the floor (toy scale: routes and cover)
    'K': { size: [4, 4], pieces: ['Stool'], kind: 'cover' },
    'H': { size: [3, 6], pieces: ['ChairDown'], face: 0, kind: 'cover' },
    'e': { size: [4, 3], pieces: ['Towel'], flip: true, kind: 'cover' },
    'z': { size: [5, 3], pieces: ['Pan'], flip: true, kind: 'cover' },
    'M': { size: [9, 2], pieces: ['Mop'], flip: true, kind: 'cover' },
    'y': { size: [3, 3], pieces: ['Crumbs'], collide: false },
    'U': { size: [12, 7], pieces: ['RugBig'], collide: false },
    'g': { size: [4, 4], pieces: ['FlourDrift'], flip: true, kind: 'cover' },
    'Q': { size: [3, 3], pieces: ['BookPile'], kind: 'cover' },
    'O': { size: [4, 4], pieces: ['Colander'], flip: true, kind: 'cover' },
    'j': { size: [4, 3], pieces: ['Toaster'], flip: true, kind: 'cover' }
  };
  // the window panes are lit by the morning (glow companions: drawn unlit, they light nothing)
  var GLOW = { Wall_WinL: { piece: 'WinGlowL' }, Wall_WinM: { piece: 'WinGlowM' }, Wall_WinR: { piece: 'WinGlowR' },
    Wall_WinPL: { piece: 'WinGlowL' }, Wall_WinPM: { piece: 'WinGlowM' }, Wall_WinPR: { piece: 'WinGlowR' } };
  var PIECES = WALLS.concat(['GateFrame', 'GateShutter', 'TrailWall', 'TrailWall_Coats', 'TrailWall_Radiator', 'Hatch', 'Stand', 'WinGlowL', 'WinGlowM', 'WinGlowR', 'Pendant']);
  Object.keys(SYMBOLS).forEach(function (ch) {
    var d = SYMBOLS[ch], list = d.pieces.slice();
    if (d.with) Object.keys(d.with).forEach(function (n) { list = list.concat(d.with[n]); });
    list.forEach(function (n) { if (PIECES.indexOf(n) < 0) PIECES.push(n); });
  });

  IB.registerTheme({
    id: 'bigkitchen', name: 'Giant Kitchen', family: 'kit-bigkitchen', prefix: 'KIT_BIGKITCHEN_',
    palette: ['#9FD9C4', '#D7383E', '#F6EAD0', '#C99159'],
    env: {
      sky: null, clear: '#F7ECD6',
      fog: { color: '#F8EEDC', near: 50, far: 170 },
      sun: [-0.5, 0.72, 0.3],           // morning sun through the west window over the sink
      // the pendant lights hang over the room every 16 m (not over the counter runs): their shades glow and light the
      // floor under them (the light volume), the windows bring the daylight
      ceiling: { height: 18, color: '#EEE0C2', light: 'Pendant', every: 16, clear: 'ADkcRF#', clearR: 3 },
      clouds: false
    },
    // cream vinyl tiles a real 30 cm square (1.8 m here), teal-grey joints
    // retro chequered vinyl, a real 30 cm square (1.8 m here): cream and mint, fine joints
    floor: { color: '#F4EAD2', trail: '#E6D8B8', checker: { every: 1.8, color: '#8ECDB8' },
      lines: [{ dir: 'x', every: 1.8, width: 0.035, color: '#D9D2C2', y: 0.008 }, { dir: 'z', every: 1.8, width: 0.035, color: '#D9D2C2', y: 0.0105 }] },
    wall: { height: 18.4, roof: '#FFFFFF', facing: 'open', choose: chooseWall },
    symbols: SYMBOLS,
    glow: GLOW,
    gate: { frame: 'GateFrame', shutter: 'GateShutter', height: 3.2, shutterHeight: 3.05 },
    trail: { wall: 'TrailWall', height: 18.3, variants: ['TrailWall', 'TrailWall_Coats', 'TrailWall', 'TrailWall_Radiator'] },
    hatch: 'Hatch', stand: 'Stand',
    backdrop: null,
    // the island (12 x 6 m with its top dressing) and the cookbook stair are the big props
    budget: { prop: 5100, landmark: 8000, total: 90000 },
    allPieces: function () { return PIECES.slice(); },
    levels: {
      bigkitchen: {
        name: 'Giant Kitchen',
        intro: 'Toy-sized in a giant kitchen, and the robots got in first. Clear the cooking side (the cookbook stair takes you up onto the island), then the dining end by the fridge.',
        zones: [
          { map: 'bigkitchen_1', label: 'The cooking side', waves: [
            [['crawler', 24], ['gunner', 12], ['drone', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 3], ['soldier', 7], ['blader', 5]],
            [['crawler', 15], ['drone', 6], ['gunner', 10], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['drone', 6], ['soldier', 9], ['blader', 4]]] },
          { map: 'bigkitchen_2', label: 'The dining end', waves: [
            [['crawler', 18], ['gunner', 10], ['drone', 5], ['soldier', 6], ['blader', 1]],
            [['crawler', 16], ['drone', 7], ['gunner', 9], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['soldier', 8], ['blader', 5]],
            [['crawler', 15], ['drone', 7], ['gunner', 9], ['soldier', 6], ['blader', 5]],
            [['crawler', 17], ['gunner', 10], ['bomber', 2], ['drone', 3], ['soldier', 3], ['blader', 4]]] }
        ]
      }
    }
  });
})(typeof window !== 'undefined' ? (window.IB = window.IB || {}) : (globalThis.IB = globalThis.IB || {}));
