/* Theme: Mountains (kit-mountains) -- campaign level 1, "Pine Ridge".
   A high alpine valley chain: snowy pines and spruce stands, a log cabin, an A-frame chalet, a fire-lookout tower, a
   rope bridge and a ski lift on the valley floor, under a crisp pale-blue sky. An open world, not a walled box: the
   valley floor ends in a low slate rock shelf you can see over; to the east and north snow slopes climb past spruce
   stands to ridges and peaks, to the west the shelf is a rock lip with a split-rail fence over a drop to a far valley
   (its river, its forests), and behind the trailhead the valley runs on downhill; layered ridges and peaks fade into
   the haze (IB.Horizon). Built by blender/fam_kit_mountains.py (the edge and the slope trees: mtn_world.py); zone
   layouts by tools/mountains_zones.py (src/data/zones/mountains_*.txt).

   The ring of '#' cells (several cells thick, with notches) wears Edge_<ka><a><kb><b>: one 1 m cell of rock shelf
   (S, levels 0..3 = a 1.35 / 1.9 / 2.7 / 4.2 m face, the snow slope behind it) or of lip over the drop (L, levels
   0..1 = 1.35 / 1.7 m), the kind and level worked out per grid vertex, so neighbouring modules (and the corner
   pieces EdgeC_<k><L>) meet without a seam and a module may change kind along its length. The ring collides to
   1.2 m (wall.height), each face to its own height (wall.cols), and movement-only bounds over every wall cell
   (wall.boundAll) keep everyone in above that, as the old cliffs did: the player looks out over the edge. */
(function (IB) {
  'use strict';
  var SOLID = '#GE';
  function solid(grid, c, r) { return SOLID.indexOf(grid.at(c, r)) >= 0; }
  function sm(t) { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); }
  var YAW = { S: 0, N: Math.PI, E: Math.PI / 2, W: -Math.PI / 2 };
  // the gates' centres (vertex coordinates) per grid: the shelf rises into a rock cut round them
  function gates(grid) {
    if (grid._mtGates) return grid._mtGates;
    var out = [];
    [0, grid.h - 1].forEach(function (r) {
      var a = -1, b = -1;
      for (var x = 0; x < grid.w; x++) if (grid.at(x, r) === 'G' || grid.at(x, r) === 'E') { if (a < 0) a = x; b = x; }
      if (a >= 0) out.push([(a + b + 1) / 2, r === 0 ? 1 : grid.h - 1]);
    });
    return (grid._mtGates = out);
  }
  // level at a grid vertex (x, z): a slow wave (0..2, under one level per metre), raised to 3 at the gate cuts
  function level(grid, x, z) {
    var ph = (grid.w * 7 + grid.h * 3) % 11;
    var v = Math.round(0.5 + 0.7 * Math.sin(0.21 * x + 0.17 * z + ph) + 0.4 * Math.sin(0.47 * x - 0.39 * z + 2 * ph));
    v = Math.max(0, Math.min(1, v));   // a low shelf you see over (1.35 / 1.9 m); only the gate cuts stand higher
    gates(grid).forEach(function (g) { v = Math.max(v, 3 - Math.ceil(Math.max(0, Math.hypot(x - g[0], z - g[1]) - 4.6))); });
    return v;
  }
  // kind at a vertex: the lip over the drop along the valley's west edge (the outer ring's inner line) and along the
  // trailhead's south edge (the valley falls away below it), else the shelf
  function lipLine(grid, x, z) {
    if (Math.abs(x - 3) < 0.01) return true;
    if (grid.rows && grid.rows[grid.h - 1].indexOf('E') < 0 && Math.abs(z - (grid.h - 3)) < 0.01) return true;   // the first zone's south edge
    return false;
  }
  function kind(grid, x, z) {
    if (!lipLine(grid, x, z)) return 'S';
    var near = false;
    gates(grid).forEach(function (g) { if (Math.hypot(x - g[0], z - g[1]) < 9) near = true; });
    return near ? 'S' : 'L';
  }
  function vert(grid, x, z) { var k = kind(grid, x, z), L = level(grid, x, z); return [k, k === 'L' ? Math.min(1, L) : L]; }
  function moduleName(A, B) {
    var a = A[1], b = B[1];
    if (Math.abs(a - b) > 1) b = a + (b > a ? 1 : -1);
    return 'Edge_' + A[0] + a + B[0] + b;
  }
  function faceModule(grid, c, r, F) {
    if (F === 'S') return moduleName(vert(grid, c, r + 1), vert(grid, c + 1, r + 1));
    if (F === 'N') return moduleName(vert(grid, c + 1, r), vert(grid, c, r));
    if (F === 'E') return moduleName(vert(grid, c + 1, r + 1), vert(grid, c + 1, r));
    return moduleName(vert(grid, c, r), vert(grid, c, r + 1));
  }
  function chooseWall(c, r, horiz, corner, hash, grid) {
    var oS = !solid(grid, c, r + 1), oN = !solid(grid, c, r - 1), oE = !solid(grid, c + 1, r), oW = !solid(grid, c - 1, r);
    var n = oS + oN + oE + oW, vt = solid(grid, c, r - 1) || solid(grid, c, r + 1), base = (!horiz && vt) ? Math.PI / 2 : 0;
    if (n === 1) return faceModule(grid, c, r, oS ? 'S' : oN ? 'N' : oE ? 'E' : 'W');   // the engine turns it to the open side (facing: 'open')
    var jamb = (r <= 1 || r >= grid.h - 2) && gates(grid).some(function (g) { return Math.abs(c + 0.5 - g[0]) < 3; });
    if (n === 0 && jamb) {   // beside a gate frame: the rock face of the cut, turned to the passage (no corner sweep into the frame)
      var gx = gates(grid).filter(function (g) { return Math.abs(c + 0.5 - g[0]) < 3; })[0][0], F2 = gx > c + 0.5 ? 'E' : 'W';
      return { piece: faceModule(grid, c, r, F2), turn: YAW[F2] - base };
    }
    if (n === 0) {   // open only across a corner: a convex corner of the valley floor
      var D = [[1, 1, 0], [1, -1, Math.PI / 2], [-1, 1, -Math.PI / 2], [-1, -1, Math.PI]];
      for (var i = 0; i < 4; i++) {
        var dc = D[i][0], dr = D[i][1];
        if (solid(grid, c + dc, r + dr)) continue;
        var V = vert(grid, c + (dc > 0 ? 1 : 0), r + (dr > 0 ? 1 : 0));
        return { piece: 'EdgeC_' + V[0] + V[1], turn: D[i][2] - base };
      }
      return null;
    }
    // open on two or more sides (rock jutting into the valley): one shelf module per open side; beside a gate's
    // passage only the face into the passage (the gate frame's header ends where a face along the rim would start)
    var out = [], deep = jamb || ((r <= 2 || r >= grid.h - 3) && gates(grid).some(function (g) { return Math.abs(c + 0.5 - g[0]) < 3; }));
    // (a cell open on two opposite sides gets one module: two back to back would share their end planes)
    if (oS && !deep) out.push({ piece: faceModule(grid, c, r, 'S'), turn: YAW.S - base });
    if (oN && !oS && !deep) out.push({ piece: faceModule(grid, c, r, 'N'), turn: YAW.N - base });
    if (oE) out.push({ piece: faceModule(grid, c, r, 'E'), turn: YAW.E - base });
    if (oW && !oE) out.push({ piece: faceModule(grid, c, r, 'W'), turn: YAW.W - base });
    return out;
  }
  function edgeNames() {
    var out = [], K = [['S', 4], ['L', 2]];
    K.forEach(function (A) {
      K.forEach(function (B) {
        for (var a = 0; a < A[1]; a++) for (var b = 0; b < B[1]; b++) if (Math.abs(a - b) <= 1) out.push('Edge_' + A[0] + a + B[0] + b);
      });
    });
    K.forEach(function (A) { for (var L = 0; L < A[1]; L++) out.push('EdgeC_' + A[0] + L); });
    return out;
  }

  /* Beyond the edge (IB.Horizon, ring-aware: the thick ring's inner cells count as outside). East and north: a snow
     slope climbs behind the shelf, spruces on it, then ridges and peaks; between the zones a ridge with the trail cut
     through it; west: past the lip the ground drops 50 m and falls on into a far valley (its river, its forests)
     whose far side climbs to the ranges; south of the trailhead the valley runs on downhill. */
  var LEVEL = null;
  function westLine(z) {   // world x of the valley floor's west edge (the outer ring's inner line) at z
    var Z = LEVEL.zones, i;
    for (i = 0; i < Z.length; i++) if (z >= Z[i].oz && z <= Z[i].oz + Z[i].h) return Z[i].ox + 3;
    for (i = 0; i < Z.length - 1; i++) {
      var za = Z[i].oz, zb = Z[i + 1].oz + Z[i + 1].h;
      if (z < za && z > zb) return Z[i].ox + 3 + (Z[i + 1].ox - Z[i].ox) * (za - z) / (za - zb);
    }
    return z > Z[0].oz ? Z[0].ox + 3 : Z[Z.length - 1].ox + 3;
  }
  function hOut(x, z, d, H) {
    var n1 = H.noise(x, z, 90), n2 = H.noise(x + 210, z - 80, 24), n3 = H.noise(x - 40, z + 70, 8);
    var near = sm((d - 1) / 7) * (2.2 + 3.2 * n2 + 0.7 * n3);
    var mid = sm((d - 12) / 60) * (8 + 26 * n1);
    var far = sm((d - 110) / 130) * (26 + 36 * n1);
    var h = near + mid + far;
    // south of the trailhead the valley runs on downhill between its slopes: the floor falls away (down to -40 m)
    // in a broad trough, the slopes and the ranges stand either side of it
    if (z > H.z1 - 6) {
      var s = z - H.z1, tw = 34 + Math.max(0, s) * 0.45, tx = (x - H.gateX - 14 * Math.sin(s * 0.02)) / tw, tr = Math.exp(-tx * tx * 1.4);
      var floor = -Math.min(40, Math.max(0, s - 1) * 0.3) - 3 * sm((s - 1) / 4) + 2.5 * n2 * sm(s / 20) + 1.2 * n3 * sm(s / 10);
      var k = sm((s + 5) / 5) * tr;
      h = h * (1 - k) + floor * k;
    }
    // ridges between the zones, the trail cut through them
    h = Math.max(h, H.ridge(x, z, 9 + 6 * n2, 4));
    // west: the drop to the far valley
    var o = westLine(z) - x;
    if (o > 0.5) {
      var river = -7 * Math.exp(-Math.pow((o - 105 - 18 * Math.sin(z * 0.012)) / 9, 2));
      var farSide = sm((o - 140) / 120) * (85 + 45 * n1);
      var drop = -58 - 10 * n1 + 6 * n2 + river + farSide + sm((o - 20) / 60) * 10 * n3;
      var k = sm((o - 1.2) / 3.5);
      h = h * (1 - k) + drop * k;
    }
    return h;
  }
  function cOut(x, z, h, slope, d, H) {
    var n = H.noise(x * 1.3, z * 1.3, 12), o = westLine(z) - x;
    if (o > 0.5 && h < -40) {   // the far valley's floor: meadows, forest, the river
      if (h < -63.5) return '#8FBFD8';
      return n > 0.55 ? '#4E7F62' : (n < 0.3 ? '#9DB98A' : '#6F9A72');
    }
    if (slope > 0.62) return n > 0.5 ? '#7F8FA8' : '#8E9CB3';          // rock faces
    if (slope > 0.42) return n > 0.5 ? '#B4C1D3' : '#C9D3E0';          // scree under the snow
    if (h > 40) return '#F2F6FB';                                       // high snowfields
    return n > 0.62 ? '#DCE6F0' : (n < 0.3 ? '#F4F8FC' : '#E8EFF6');    // snow
  }
  function south(z) { var Z0 = LEVEL.zones[0]; return z > Z0.oz + Z0.h + 4; }   // the valley below the trailhead
  function buildWorld(level, api) {
    LEVEL = level;
    var T = IB.THEME_DEFS.mountains;
    var H = IB.Horizon.build(level, api, {
      theme: T, height: hOut, color: cOut, reach: 320, step: [2, 22], ring: true, min: -80, tile: 60,
      scatter: [
        // spruces and boulders on the snow slopes (not past the lip: that ground has dropped away)
        { pieces: ['Spruce_Lo_A', 'Spruce_Lo_B', 'Spruce_Lo_A', 'Boulder_A', 'Boulder_C'], every: 6, d: [3.5, 34], scale: [0.85, 1.35], chance: 0.55, sink: 0.25,
          keep: function (x, z, d, h) { return h > 0.3 || (h > -42 && south(z)); } },
        { pieces: ['Spruce_Stand', 'Spruce_Lo_B', 'Spruce_Stand'], every: 22, d: [30, 110], scale: [0.9, 1.4], chance: 0.6, sink: 0.4,
          keep: function (x, z, d, h) { return (h > 2 && h < 45) || (h > -42 && south(z)); } },
        // the far valley's forests
        { pieces: ['Spruce_Stand', 'Backdrop_Forest'], every: 26, d: [40, 190], scale: [1.0, 1.5], chance: 0.55, sink: 0.6, keep: function (x, z, d, h) { return h < -45 && h > -63; } }
      ],
      bands: [
        { pieces: ['Far_Ridge'], dist: [150, 200], every: 95, scale: [1.0, 1.5], sink: 2.0 },
        { pieces: ['Far_Peak_A', 'Far_Peak_B', 'Far_Peak_A'], dist: [240, 310], every: 105, scale: [0.55, 0.85], sink: 6.0 }
      ]
    });
    // a split-rail fence along the lip, on the rock over the drop (one 2 m length every 2 m)
    var THREE_ = (typeof window !== 'undefined' && window.THREE) || globalThis.THREE, full = IB.themePiece(T, 'Rail_Fence'), fence = [];
    function put(x, y, z, yaw) {
      fence.push(IB.Assets.placed(full, new THREE_.Matrix4().compose(new THREE_.Vector3(x, y, z), new THREE_.Quaternion().setFromAxisAngle(new THREE_.Vector3(0, 1, 0), yaw), new THREE_.Vector3(1, 1, 1))));
    }
    function top(A, B) { return Math.min(A[1], B[1]) ? 1.78 : 1.43; }
    level.zones.forEach(function (Z) {
      var g = Z.grid, r, c, S = g.h - 3;
      for (r = 1; r < g.h - 2; r += 2) {   // west lip: the cells x = 2 (faces east at x = 3)
        if (g.at(2, r) !== '#' || g.at(2, r + 1) !== '#' || g.at(3, r) === '#' || g.at(3, r + 1) === '#') continue;
        if (kind(g, 3, r) !== 'L' || kind(g, 3, r + 2) !== 'L') continue;
        put(Z.ox + 2.45, top(vert(g, 3, r), vert(g, 3, r + 2)), Z.oz + r + 1, Math.PI / 2);
      }
      for (c = 3; c < g.w - 2; c += 2) {   // the trailhead's south lip: the cells z = h - 3 (face north at z = h - 3)
        if (g.at(c, S) !== '#' || g.at(c + 1, S) !== '#' || g.at(c, S - 1) === '#' || g.at(c + 1, S - 1) === '#') continue;
        if (kind(g, c, S) !== 'L' || kind(g, c + 2, S) !== 'L') continue;
        put(Z.ox + c + 1, top(vert(g, c, S), vert(g, c + 2, S)), Z.oz + S + 0.55, 0);
      }
    });
    if (fence.length) {
      var fm = new THREE_.Mesh(IB.Assets.merge(fence), IB.Assets.mat[IB.Assets.family[full]]);
      fm.userData.noShadow = true; level.root.add(fm);
    }
    return H;
  }

  var ROCKS = ['Boulder_A', 'Boulder_B', 'Boulder_C'];
  var OTHER = ['Treeline_A', 'Treeline_B', 'Outcrop_A', 'Outcrop_B', 'StoneWall_A', 'StoneWall_B', 'Fence', 'LogPile',
    'Crate', 'Bundle', 'Pine_A', 'Pine_B', 'Pine_C', 'SpruceCluster_A', 'SpruceCluster_B', 'Drift_A', 'Drift_B',
    'Meadow_A', 'Meadow_B', 'Pond', 'Creek', 'Signpost', 'LanternPost', 'Skis', 'Campfire',
    'Landmark_Cabin', 'Landmark_Chalet', 'Landmark_Lookout', 'Landmark_RopeBridge', 'Landmark_LiftStation', 'Landmark_LiftLine',
    'GateFrame', 'GateShutter', 'TrailWall', 'TrailWall_Wood', 'TrailWall_Lantern', 'TrailWall_Drift', 'Hatch',
    'Backdrop_PeakA', 'Backdrop_PeakB', 'Backdrop_PeakC', 'Backdrop_Forest', 'Spruce_Lo_A', 'Spruce_Lo_B', 'Spruce_Stand', 'Far_Ridge', 'Rail_Fence', 'Far_Peak_A', 'Far_Peak_B'];

  IB.registerTheme({
    id: 'mountains', name: 'Mountains', family: 'kit-mountains', prefix: 'KIT_MOUNTAINS_',
    // brief section 6 palette: sky blue, pine green, tangerine accent, snow-cream ground
    palette: ['#7AA7E0', '#3F8F6A', '#FF8A3D', '#E8E2D2'],
    // crisp pale-blue sky; the haze (the sky's horizon colour) turns the far ridges and peaks into pale silhouettes
    env: { sky: ['#7FBDEE', '#D5E3F0'], fog: { color: '#D5E3F0', near: 70, far: 420, tierScale: true }, sun: [0.5, 0.8, 0.35], clouds: true, ceiling: null, far: 560 },
    // packed snow ground, a trodden earth trail between zones, snowfields outside
    floor: { color: '#E1E8EE', trail: '#CDBDA3', outside: '#D9E3EC' },
    wall: { height: 1.2, roof: false, facing: 'open', choose: chooseWall, cols: true, boundAll: true },
    symbols: {
      '%': { size: [2, 2], pieces: ['Treeline_A', 'Treeline_B'], kind: 'wall' },
      'o': { pieces: ROCKS, rotate: 'random90', kind: 'cover' },
      'O': { size: [2, 2], pieces: ['Outcrop_A', 'Outcrop_B'], flip: true, kind: 'cover' },
      '=': { pieces: ['StoneWall_A', 'StoneWall_B'], rotate: 'run', alternate: true, kind: 'cover' },
      'f': { pieces: ['Fence'], rotate: 'run', kind: 'cover' },
      'x': { pieces: ['LogPile'], rotate: 'run', kind: 'cover' },
      'c': { pieces: ['Crate'], rotate: 'random90', h: 1, stack: { piece: 'Bundle', chance: 0.3, h: 0.62 }, kind: 'cover' },
      't': { pieces: ['Pine_A', 'Pine_B', 'Pine_C'], rotate: 'random90', kind: 'cover' },
      'F': { size: [2, 2], pieces: ['SpruceCluster_A', 'SpruceCluster_B'], flip: true, kind: 'cover' },
      'H': { size: [6, 5], pieces: ['Landmark_Cabin'], kind: 'wall' },
      'A': { size: [5, 6], pieces: ['Landmark_Chalet'], kind: 'wall' },
      'T': { size: [4, 4], pieces: ['Landmark_Lookout'], kind: 'wall' },
      'Y': { size: [14, 4], pieces: ['Landmark_RopeBridge'], kind: 'wall' },
      'J': { size: [5, 4], pieces: ['Landmark_LiftStation'], kind: 'wall' },
      'K': { size: [3, 12], pieces: ['Landmark_LiftLine'], kind: 'wall' },
      'Q': { size: [3, 3], pieces: ['Campfire'], kind: 'cover' },
      'D': { size: [3, 3], pieces: ['Drift_A', 'Drift_B'], collide: false, flip: true },
      'M': { size: [3, 3], pieces: ['Meadow_A', 'Meadow_B'], collide: false, flip: true },
      'W': { size: [4, 4], pieces: ['Pond'], collide: false, flip: true },
      'w': { size: [2, 2], pieces: ['Creek'], collide: false },
      'p': { pieces: ['Signpost', 'LanternPost'], sequence: true, kind: 'deco' },
      'k': { pieces: ['Skis'], rotate: 'random90', kind: 'deco' }
    },
    gate: { frame: 'GateFrame', shutter: 'GateShutter', height: 3.2, shutterHeight: 3.05 },
    // log palisade; firewood, a lantern and a snow drift with skis mixed in per module
    trail: { wall: 'TrailWall', height: 2.6, variants: ['TrailWall', 'TrailWall_Wood', 'TrailWall_Lantern', 'TrailWall_Drift'] },
    hatch: 'Hatch', stand: 'Crate',
    // the open valley beyond the edge: snow slopes and spruces, the drop to the far valley, ridges and peaks in the haze
    backdrop: { build: buildWorld },
    budget: { prop: 2500, landmark: 6000, total: 72000 },   // total raised for the small-things pass (rounded logs, snow caps, chairs)
    allPieces: function () { return edgeNames().concat(ROCKS, OTHER); },
    levels: {
      mountains: {
        name: 'Pine Ridge',
        intro: 'Robots have overrun the ridge trail. Clear each valley to open its gate.',
        zones: [
          // Trailhead Meadow: a gentle first wave, Gunners join from the second wave
          { map: 'mountains_1', waves: [[['crawler', 7]], [['crawler', 7], ['gunner', 1]], [['crawler', 8], ['gunner', 2]]] },
          // Gorge Crossing: three ways past the rope-bridge towers
          { map: 'mountains_2', waves: [[['crawler', 7], ['gunner', 1]], [['crawler', 7], ['gunner', 2]], [['crawler', 7], ['gunner', 2]]] },
          // Summit Lift: the first Drones over the lift line, a pair of Bombers at the very end
          { map: 'mountains_3', waves: [[['crawler', 6], ['drone', 1]], [['crawler', 5], ['gunner', 2]], [['crawler', 4], ['gunner', 1], ['drone', 1], ['bomber', 2]]] }
        ]
      }
    }
  });
})(typeof window !== 'undefined' ? (window.IB = window.IB || {}) : (globalThis.IB = globalThis.IB || {}));
