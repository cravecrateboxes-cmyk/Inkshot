/* Theme: Fontenot Bayou (kit-bayou) -- a made-up fishing camp deep in a cypress swamp on a humid late afternoon: still tea-brown water
   under a pale mist, bald cypresses hung with Spanish moss, grey weathered boardwalks on piles a metre over the water,
   stilt shacks in faded teal, barn red and swamp yellow under rust-red tin, airboats and pirogues, crab traps and
   nets. Two zones; the player travels north, wading the knee-deep water or keeping to the boardwalks.
   1 Fontenot Landing: the bait store (landmark: a long board store on the landing deck with its porch, painted
     board, shop windows, drink cooler and gas pump) over the edge of the channel; the boardwalk north across the
     channel to the north deck and the steps down to the exit; two stilt shacks on their decks by the slough (west) and
     the pond (east); airboats and pirogues in the water, an island in the channel, cypresses in the shallows.
   2 Cypress Hollow: open water from bank to bank round the wrecked sternwheeler aground in the middle (landmark: the
     hull and main deck people fight across, the cabin deck, the pilot house, the twin stacks and the paddle wheel at
     the stern), boardwalks to its gangways from the south bank and from the north bank; two island shacks on their
     decks, boats, cypresses and reeds in the water.
   Built by blender/fam_kit_bayou.py (bu_*.py, shared shapes nk_lib.py); zone layers by tools/bayou_zones.py.

   Floor plan symbols (1 cell = 1 m; prefab sizes [x, z] as modelled; built-ins # S P E G a h):
     # swamp edge (cypresses, reeds, the plank fence by the gates; wall chooser below)
     Z sternwheeler [8,18] (landmark, aground in the water; its main deck at 1 m)   t cypress [2,2]   B airboat [3,5]
     p pirogue in the water [1,4]   q pirogue pulled up on the bank [1,4]   L log [3,1]   N net rack [3,1]
     r reeds   c crab traps   d drums   o cooler   l lantern post   i pile (under the boardwalks)
     s steps [2,3] rising north   n steps [2,3] rising south   e steps [3,2] rising east   v steps [3,2] rising west
   "@layer 0.02" (data): ~ shallow water (sunk 0.26 m: theme.sunk; mud banks round it; robots wade out over them)
   "@layer -0.08": the water surface over it: w plain   y lily pads   Y lily pads and a flower
   "@layer 1": D boardwalk deck   + its rail (links)   X bait store [10,8] (landmark)   K stilt shack [6,5] (repainted
     per copy); deck props l c d
   "@layer 1.01": k plank decking   g gangplank [1,2] onto the sternwheeler
   Backdrop (backdrop.build): open swamp water to the mist, stands of cypresses round the camp, a far stilt shack. */
(function (IB) {
  'use strict';
  var R90 = Math.PI / 2;
  function hh(a, b) { var h = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return h - Math.floor(h); }

  // ---------------------------------------------------------------- walls: the swamp edge
  function gateDist(g, c, r) {
    if (r !== 0 && r !== g.h - 1) return 99;
    var ch = r === 0 ? 'G' : 'E', a = -1, b = -1;
    for (var x = 0; x < g.w; x++) if (g.at(x, r) === ch) { if (a < 0) a = x; b = x; }
    return a < 0 ? 99 : Math.abs(c + 0.5 - (a + b + 1) / 2);
  }
  function chooseWall(c, r, horiz, corner, hash, grid, face) {
    var gd = gateDist(grid, c, r);
    if (gd < 2.6) return null;   // the gate posts stand here
    if (face === 'corner' || face === 'none') return 'Corner';
    if (gd < 6) return 'Edge_Fence';   // a plank fence either side of the gates
    var h = hash(c * 3 + 1, r * 5 + 2);
    return h < 0.25 ? 'Edge_Reeds' : h < 0.4 ? 'Edge_A' : h < 0.7 ? 'Edge_B' : 'Edge_C';   // a cypress now and then, thicket between
  }
  var WALLS = ['Edge_A', 'Edge_B', 'Edge_C', 'Edge_Reeds', 'Edge_Fence', 'Corner'];

  // ---------------------------------------------------------------- the shallow water: mud banks round it
  function bankSide(c, r, dc, dr, code, grid, hash) { return hash(c * 7 + dc * 3 + 11, r * 5 + dr * 13 + 7) < 0.5 ? 'Bank_A' : 'Bank_B'; }

  // ---------------------------------------------------------------- paint jobs (palette cells: bu_base.py order)
  // the shacks: teal (14, 15), barn red (16, 17), swamp yellow (18) over brown
  var SHACK = { from: [14, 15], to: [[14, 15], [16, 17], [18, 12], [14, 15], [16, 17]] };

  function pf(size, pieces, extra) { return Object.assign({ size: size, pieces: pieces, kind: 'cover' }, extra || {}); }
  function cell(pieces, extra) { return Object.assign({ pieces: pieces, rotate: 'random90', kind: 'cover' }, extra || {}); }
  function flat(pieces, extra) { return Object.assign({ pieces: pieces, collide: false }, extra || {}); }

  var SYMBOLS = {
    // ---- landmarks
    'Z': pf([8, 18], ['Landmark_Steamboat'], { face: 0 }),
    'X': pf([10, 8], ['Landmark_Store'], { face: 0 }),
    'K': pf([6, 5], ['Shack_A', 'Shack_B'], { face: 0, paint: SHACK }),
    // ---- the swamp
    't': pf([2, 2], ['Cypress_A', 'Cypress_B', 'Cypress_C', 'Cypress_D'], { flip: true }),
    'r': cell(['Reeds_A', 'Reeds_B'], { collide: false }),
    'B': pf([3, 5], ['Airboat'], { flip: true }),
    'p': pf([1, 4], ['Pirogue_Water'], { flip: true }),
    'q': pf([1, 4], ['Pirogue_Bank'], { flip: true }),
    'L': pf([3, 1], ['Log'], { flip: true }),
    'N': pf([3, 1], ['NetRack'], { flip: true }),
    'c': cell(['Traps_A', 'Traps_B']),
    'd': cell(['Drums_A', 'Drums_B']),
    'o': cell(['Cooler']),
    'l': { pieces: ['Lantern'], kind: 'cover' },
    'i': { pieces: ['Pile'], rotate: 'random90', kind: 'cover' },
    // ---- the boardwalks: steps, decks, rails, planks, gangplanks
    's': pf([2, 3], ['Steps'], { face: 0, kind: 'step' }),
    'n': pf([2, 3], ['Steps'], { face: Math.PI, kind: 'step' }),
    'e': pf([2, 3], ['Steps'], { face: -R90, kind: 'step' }),
    'v': pf([2, 3], ['Steps'], { face: R90, kind: 'step' }),
    'D': { deck: { thick: 0.5, color: '#857B6B', edge: '#5F574B', under: '#3F3830', with: '*' } },
    '+': { pieces: ['RailHalf'], full: 'RailFull', links: '+', post: 'RailPost', kind: 'wall' },
    'k': flat(['Planks_A', 'Planks_B']),
    'g': pf([1, 2], ['Gangplank'], { face: 0, kind: 'step' }),
    // ---- the water surface (layer -0.08)
    'w': flat(['Water_A'], { rotate: 'random90' }),
    'y': flat(['Water_B'], { rotate: 'random90' }),
    'Y': flat(['Water_C'], { rotate: 'random90' }),
    'u': flat(['Water_D'], { rotate: 'random90' })
  };

  // ---------------------------------------------------------------- the backdrop: open water, cypress stands
  function buildSwamp(level, api) {
    var Z = level.zones, hash = api.hash, x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9;
    Z.forEach(function (z) { x0 = Math.min(x0, z.ox); x1 = Math.max(x1, z.ox + z.w); z0 = Math.min(z0, z.oz); z1 = Math.max(z1, z.oz + z.h); });
    if (level.hatch) z0 = Math.min(z0, level.hatch.z - 6);
    var cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
    // open water under everything (2 cm under the zones' own water: hidden under their banks), well past the mist
    for (var i = -3; i <= 3; i++) for (var j = -4; j <= 4; j++) {
      api.add(hash(i + 5, j + 5) < 0.5 ? 'Back_Water_A' : 'Back_Water_B', cx + i * 60, -0.1, cz + j * 60, Math.floor(hash(i + 2, j + 8) * 4) * R90, 1);
    }
    // keep-out boxes: the zones, the lanes between them and the exit path (a margin for the edge trees)
    var keep = Z.map(function (z) { return [z.ox - 2, z.oz - 2, z.ox + z.w + 2, z.oz + z.h + 2]; });
    level.trails.forEach(function (t) { keep.push([t.x - 6, t.z1 - 1, t.x + 6, t.z0 + 1]); });
    if (level.hatch) keep.push([level.hatch.x - 6, level.hatch.z - 6, level.hatch.x + 6, level.hatch.z + 8]);
    function free(x, z, r) { return keep.every(function (k) { return x + r < k[0] || x - r > k[2] || z + r < k[1] || z - r > k[3]; }); }
    // cypress stands in clumps, never rows: clump centres scattered round each zone (near ones full stands, the
    // ones out in the haze lighter), two or three stands to a clump at odd spacings and sizes
    var n = 0, stands = [];
    Z.forEach(function (q, qi) {
      var qx = q.ox + q.w / 2, qz = q.oz + q.h / 2;
      for (var c = 0; c < 34; c++) {
        var a = hash(qi * 97 + c, 11) * 6.283, d = 4 + Math.pow(hash(qi * 97 + c, 12), 0.8) * 70;
        var rx = q.w / 2 + d, rz = q.h / 2 + d;
        var cx2 = qx + Math.cos(a) * rx, cz2 = qz + Math.sin(a) * rz, m = 1 + Math.floor(hash(c, qi + 13) * 3);
        for (var j = 0; j < m; j++) put(cx2 + (hash(c, j + 21) - 0.5) * 12, cz2 + (hash(c, j + 31) - 0.5) * 12, d > 22 ? 1 : 0);
      }
    });
    function put(x, z, ri) {
      n++;
      if (!free(x, z, 4.5)) return;
      for (var q = 0; q < stands.length; q++) if (Math.abs(stands[q][0] - x) < 6 && Math.abs(stands[q][1] - z) < 6) return;   // stands never overlap
      stands.push([x, z]);
      var s = 0.85 + hash(n, 5) * 0.4 + ri * 0.08;
      api.add(ri ? 'Backdrop_Stand_L' : ['Backdrop_Stand_A', 'Backdrop_Stand_B', 'Backdrop_Stand_C'][Math.floor(hash(n, 6) * 3)], x, -0.1 - (n % 4) * 0.006, z, hash(n, 7) * 6.28, s);
    }
    // the lanes between the zones and the exit path: stands either side
    level.trails.forEach(function (t) {
      for (var z = t.z1 + 3; z < t.z0; z += 10) [-1, 1].forEach(function (sd) { put(t.x + sd * (9 + hash(z, sd + 3) * 3), z, 1); });
    });
    // far shacks out in the mist
    [[-48, -30, 0.6], [52, 20, 2.4], [-40, 70, 1.2], [60, -70, 3.6]].forEach(function (p, k) {
      var x = cx + p[0] * (1 + k * 0.1), z = cz + p[1];
      if (free(x, z, 6)) api.add('Back_Shack', x, -0.1, z, p[2], 1);
    });
  }

  // ---------------------------------------------------------------- pieces
  var OTHER = ['GateFrame', 'GateShutter', 'TrailWall', 'TrailWall_B', 'TrailWall_C', 'Hatch', 'Stand', 'Bank_A', 'Bank_B',
    'Back_Water_A', 'Back_Water_B', 'Backdrop_Stand_A', 'Backdrop_Stand_B', 'Backdrop_Stand_C', 'Backdrop_Stand_L', 'Back_Shack'];
  var PIECES = WALLS.concat(OTHER);
  Object.keys(SYMBOLS).forEach(function (ch) {
    var d = SYMBOLS[ch];
    if (d.deck) return;
    var list = d.pieces.concat(d.full ? [d.full] : [], d.post ? [d.post] : []);
    list.forEach(function (p) { if (PIECES.indexOf(p) < 0) PIECES.push(p); });
  });

  IB.registerTheme({
    id: 'bayou', name: 'Fontenot Bayou', family: 'kit-bayou', prefix: 'KIT_BAYOU_',
    palette: ['#6E9A93', '#9C4A3C', '#4E5A3C', '#C9A84E'],
    // a humid late afternoon: blue overhead going gold low down, a warm haze over the water
    env: {
      sky: ['#6F97AE', '#F4C98C'], fog: { color: '#D9C08E', near: 35, far: 170 }, sun: [0.55, 0.28, -0.55], sunColor: '#FFC47E',
      clouds: { y: [40, 60], count: 4, scale: [2.0, 3.4], lanes: [30, 120], span: 380, speed: 0.25 }, far: 400, ceiling: null
    },
    // the banks: dark wet mud with grass; the lanes between the zones are a plank causeway
    floor: {
      color: '#5B5340', trail: '#7C7364', outside: '#5B5340',
      lines: [{ dir: 'x', every: 1.3, width: 0.08, color: '#66603F', y: 0.008 }, { dir: 'z', every: 1.7, width: 0.06, color: '#4F4836', y: 0.0105 }],
      trailLines: [{ dir: 'x', every: 0.22, width: 0.03, color: '#4F473C', y: 0.009 }]
    },
    wall: { height: 4.0, roof: '#3F4A33', facing: 'open', choose: chooseWall },
    dataLayers: [0.02],
    sunk: { layer: 0.02, depth: { '~': 0.26 }, floor: { '~': { color: '#3B3226' } }, side: bankSide },
    symbols: SYMBOLS,
    gate: { frame: 'GateFrame', shutter: 'GateShutter', height: 3.6, shutterHeight: 3.05 },
    trail: { wall: 'TrailWall', variants: ['TrailWall', 'TrailWall_B', 'TrailWall', 'TrailWall_C'], height: 4.0 },
    hatch: 'Hatch', stand: 'Stand',
    backdrop: { build: buildSwamp },
    budget: { prop: 2500, landmark: 8000, total: 90000 },
    allPieces: function () { return PIECES.slice(); },
    borrowed: function () { return []; },
    levels: {
      bayou: {
        name: 'Fontenot Bayou',
        intro: 'Robots have overrun a fishing camp deep in the swamp. Clear the landing round the bait store, then wade into the hollow where the old sternwheeler ran aground.',
        zones: [
          { map: 'bayou_1', label: 'Fontenot Landing', waves: [
            [['crawler', 24], ['gunner', 12], ['drone', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 15], ['drone', 6], ['gunner', 10], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['drone', 6], ['soldier', 9], ['blader', 5]]] },
          { map: 'bayou_2', label: 'Cypress Hollow', waves: [
            [['crawler', 18], ['gunner', 10], ['drone', 5], ['soldier', 6]],
            [['crawler', 16], ['drone', 7], ['gunner', 9], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['soldier', 7], ['blader', 5]],
            [['crawler', 15], ['drone', 7], ['gunner', 9], ['soldier', 7], ['blader', 5]],
            [['crawler', 17], ['gunner', 10], ['bomber', 2], ['drone', 3], ['soldier', 4], ['blader', 6]]] }
        ]
      }
    }
  });
})(typeof window !== 'undefined' ? (window.IB = window.IB || {}) : (globalThis.IB = globalThis.IB || {}));
