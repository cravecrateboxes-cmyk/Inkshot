/* Theme: Freight Rail Yard (kit-railyard, map 56) -- a freight yard and its engine shed in a shallow limestone cutting
   below a hill town, late morning in early autumn: grey-brown ballast and rust-brown rails, oxide-red vans, faded
   container colours, a yellow and blue diesel, green palisade, blue engineering brick, buff limestone strata and
   gold-green grass on the banks. Unlike the cargo ship (a deck at sea) and the metro (underground platforms), this is
   an open yard: the cutting's banks are low enough to see over, the through lines run out of the yard under a
   palisade gate and on to the horizon past the town, woods, pylons and ridges (IB.Horizon). Two zones:
   1 The Yard Throat (72 x 64): three electrified through lines under catenary portals (rows 8 - 20) running out east
     through the gated gap, buffer stops at their west ends, a crossover between the middle and south lines; rakes
     of vans, container flats, tank wagons and the diesel standing on them, gaps to cross between; ASHCOMBE YARD
     signal box (landmark) south of the throat with its stair to a railed balcony at 3.6 m; the container terminal
     (stacks of 20 and 40 ft boxes on the concrete pad, a floodlight mast); the goods dock (1.1 m, walkable) and its
     siding; the permanent-way gang's site (sleepers, cable drums, cabinets).
   2 The Engine Shed (72 x 64): the five-stall roundhouse (landmark) across the north, the turntable and its bridge in
     front of it, the lead south to a buffer stop; the water tower and the servicing line running out west through a
     gated gap, the diesel and a tank wagon on it; the wheel drop in the east (wheelsets, sleepers, drums); the
     stabling siding in the south with a van and a container flat; floodlight masts.
   Built by blender/fam_kit_railyard.py (ry_*.py); zone layouts by tools/railyard_zones.py.

   A zone file has the floor plan and three layers: "@layer 0" (the permanent way, no collision: = track, ~ track
   under the wires, x the crossover [24, 8], p terminal pad [4, 4], O the turntable [20, 20]), "@layer 0.02" (data:
   X on the ring cells of a track gap) and "@layer 1.1" (cargo on the dock: d r).
   Floor plan (1 cell = 1 m; prefab sizes [x, z]):
     L the diesel [14, 3]   V van [14, 3] (two)   F container flat [14, 3] (two)   T tank wagon [14, 3] (each with its
     running gear, Run14)   Q buffer stop, track continuing east [2, 3]   q the same, track continuing west   v the
     same, track continuing north [3, 2]
     K stack of 20 ft boxes [6, 3] (two)   k stack of 40 ft boxes [12, 3]   Y catenary portal (north mast; spans 16 m
     south)   y the portal's south mast foot   M floodlight mast [2, 2]
     A the signal box [8, 6] (landmark, zone 1; front north)   R the roundhouse [36, 10] (landmark, zone 2)
     B the turntable bridge [4, 20]   W water tower [6, 6]   D goods dock [4, 4] (run: steps west, ramp east)
     c cabinet   C double cabinet [2, 1]   d drums [2, 2]   r cable drums [2, 2]   z sleeper stack [3, 2]
     w wheelsets [4, 2]   g signal   n yard speed board [2, 1]   u bush [2, 2]   b birch [2, 2]   o clutter (no
     collision)
   The signal box's stair, its balcony and the dock's deck are walkable collision (<Piece>_WCOL<n>). */
(function (IB) {
  'use strict';
  var R90 = Math.PI / 2;
  /* The cutting: no wall. The ring wears Rim_<a><b> (limestone faces 1.35 - 6.5 m under grass slopes), worked out per
     grid line by IB.Horizon.edge; the cells marked X in "@layer 0.02" (a track gap) wear Gap_* (ballast and rails
     running out under a cantilever palisade gate between blue-brick piers: one module per cell, P0 / P1 the piers,
     L M R the cells of a track, C S the cess between); the bank runs on behind the roundhouse's back wall. */
  var edge = IB.Horizon.edge({ prefix: 'Rim_', corner: 'Rim_Corner', max: 2, seed: 3 });
  var LEFT = { S: [-1, 0], N: [1, 0], E: [0, 1], W: [0, -1] };
  function gapOf(grid) {
    if (grid._ryG === undefined) {
      grid._ryG = null;
      (grid.layers || []).forEach(function (l) { if (Math.abs(l.y - 0.02) < 1e-6) grid._ryG = l; });
    }
    return grid._ryG;
  }
  function chooseWall(c, r, horiz, corner, hash, grid, face) {
    var G = gapOf(grid);
    if (G && G.at(c, r) === 'X' && LEFT[face]) {
      var L = LEFT[face], k = 0, n = 1;
      while (G.at(c + L[0] * (k + 1), r + L[1] * (k + 1)) === 'X') k++;
      while (G.at(c - L[0] * n, r - L[1] * n) === 'X') n++;
      n += k;
      if (k === 0) return 'Gap_P0';
      if (k === n - 1) return 'Gap_P1';
      var m = k % 5;
      return m === 1 ? 'Gap_L' : m === 2 ? 'Gap_M' : m === 3 ? 'Gap_R' : (k === 4 ? 'Gap_S' : 'Gap_C');
    }
    return edge(c, r, horiz, corner, hash, grid, face);
  }

  /* The yard floor (theme.terrain): flat where trains run and things stand; a low grassy swell along the foot of the
     banks away from the track ends and the gates. The paint marks the ballast under the track, the terminal pad,
     grass and weeds near the banks and gravel patches in the cess. */
  var KEEP = [[[6, 22], [55, 59]], [[44, 50], [52, 56]]];   // per zone: row bands kept flat at the ring (track ends)
  function sm(t) { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); }
  function terrainHeight(c, r, zi) {
    var d = Math.min(c, r, 71 - c, 63 - r);
    if (d > 4) return 0;
    var K = KEEP[Math.min(zi, 1)];
    for (var i = 0; i < K.length; i++) if (r >= K[i][0] && r <= K[i][1] && (c < 8 || c > 63)) return 0;
    var n = 0.5 + 0.3 * Math.sin(c * 0.37 + r * 0.21 + zi) + 0.2 * Math.sin(c * 0.11 - r * 0.47);
    return sm((4 - d) / 3) * 0.75 * n;
  }
  function over(grid) {
    if (grid._ryO === undefined) {
      grid._ryO = null;
      (grid.layers || []).forEach(function (l) { if (Math.abs(l.y) < 1e-6) grid._ryO = l; });
    }
    return grid._ryO;
  }
  function terrainPaint(c, r, zi, grid) {
    var O = over(grid), ch = O ? O.at(Math.min(c, grid.w - 1), Math.min(r, grid.h - 1)) : '.';
    if (ch === '=' || ch === '~' || ch === 'x') return ['#6E665D', 0.55];
    if (ch === 'p') return ['#B3AEA2', 0.7];
    if (ch === 'O') return ['#8E897F', 0.5];
    var d = Math.min(c, r, grid.w - c, grid.h - r);
    if (d < 4) return ['#869650', 0.75 * (1 - d / 4) + 0.15];
    var v = Math.sin(c * 0.31 + r * 0.53) + Math.sin(c * 0.13 - r * 0.29 + zi);
    if (v > 1.25) return ['#7E8A4C', 0.35];   // weeds in the cess
    if (v < -1.3) return ['#7A6E60', 0.4];    // oil-dark gravel
    return null;
  }

  /* Beyond the cutting (IB.Horizon): grass slopes rising to the hill town in the north, fields and a wooded ridge in
     the east, a valley opening to the west; the through lines run on east from zone 1's gap and west from zone 2's
     on a level formation with their catenary, a rake of wagons standing out on them. */
  function buildWorld(level, api) {
    var Z0 = level.zones[0], Z1 = level.zones[1] || Z0, THREE_ = (typeof window !== 'undefined' && window.THREE) || globalThis.THREE;
    var corr = [{ x0: Z0.ox + Z0.w - 1, x1: Z0.ox + 400, z0: Z0.oz + 7, z1: Z0.oz + 22, lines: [9.5, 14.5, 19.5].map(function (v) { return Z0.oz + v; }), dir: 1 },
      { x0: Z1.ox - 400, x1: Z1.ox + 1, z0: Z1.oz + 45, z1: Z1.oz + 50, lines: [Z1.oz + 47.5], dir: -1 }];
    function inCorr(x, z) {
      var best = 0;
      corr.forEach(function (C) {
        if (x < C.x0 || x > C.x1) return;
        var dz = Math.max(C.z0 - z, z - C.z1, 0);
        best = Math.max(best, 1 - sm((dz - 2) / 7));
      });
      return best;
    }
    function hOut(x, z, d, H) {
      var n1 = H.noise(x, z, 80), n2 = H.noise(x + 200, z - 300, 25), n3 = H.noise(x - 40, z + 70, 9);
      var north = z < H.z0 ? 1.6 : (z > H.z1 ? 0.7 : 1.0);
      var near = sm((d - 1) / 20) * (1.0 + 2.6 * n2 + 0.6 * n3);
      var mid = sm((d - 20) / 70) * (4 + 20 * n1) * north;
      var far = sm((d - 120) / 140) * 24 * n1;
      var h = near + mid + far;
      var k = inCorr(x, z);
      return h * (1 - k) - 0.06 * k;
    }
    function cOut(x, z, h, slope, d, H) {
      var n = H.noise(x * 1.3, z * 1.3, 16);
      if (inCorr(x, z) > 0.6 && h < 0.5) return '#7C736A';
      if (slope > 0.5) return n > 0.5 ? '#A9A293' : '#958E80';
      if (h > 22) return n > 0.5 ? '#7F9558' : '#748A50';
      return n > 0.62 ? '#9AAE5E' : (n < 0.3 ? '#7E9A4A' : '#8CA454');
    }
    var Hz = IB.Horizon.build(level, api, {
      theme: IB.THEME_DEFS.railyard, height: hOut, color: cOut, reach: 310, step: [5, 24],
      bands: [
        { pieces: ['Bush_A', 'Pole_A', 'Bush_B', 'Bush_A', 'Bush_B'], dist: [6, 34], every: 16, scale: [0.9, 1.4], yaw: 'random', sink: 0.05, clear: 8, keep: function (x, z) { return inCorr(x, z) < 0.2; } },
        { pieces: ['Backdrop_Trees', 'Far_Pylon', 'Backdrop_Trees'], dist: [45, 120], every: 62, scale: [0.8, 1.2], yaw: 'random', sink: 0.5, clear: 24, keep: function (x, z) { return inCorr(x, z) < 0.1; } },
        { pieces: ['Backdrop_TownA'], dist: [120, 170], every: 95, scale: [1.0, 1.3], sink: 1.0, sides: 'NW', keep: function (x, z) { return inCorr(x, z) < 0.1; } },
        { pieces: ['Backdrop_Trees', 'Backdrop_TownA'], dist: [120, 170], every: 70, scale: [1.0, 1.4], sink: 1.0, sides: 'SE', keep: function (x, z) { return inCorr(x, z) < 0.1; } },
        { pieces: ['Backdrop_Ridge'], dist: [210, 270], every: 110, scale: [1.3, 1.8], sink: 1.5 }
      ]
    });
    // the main lines running off to the horizon, with a rake of wagons standing out on zone 1's
    var lists = {};
    function put(name, x, y, z, yaw) {
      var full = IB.themePiece(IB.THEME_DEFS.railyard, name);
      if (!IB.Assets.geo || !IB.Assets.geo[full]) return;
      var m = new THREE_.Matrix4().compose(new THREE_.Vector3(x, y, z), new THREE_.Quaternion().setFromAxisAngle(new THREE_.Vector3(0, 1, 0), yaw || 0), new THREE_.Vector3(1, 1, 1));
      var fam = IB.Assets.family[full];
      (lists[fam] || (lists[fam] = [])).push(IB.Assets.placed(full, m));
    }
    corr.forEach(function (C) {
      C.lines.forEach(function (lz) {
        for (var i = 0; i < 9; i++) put('Far_Track', C.dir > 0 ? C.x0 + 1 + i * 30 : C.x1 - 1 - (i + 1) * 30, -0.02, lz, 0);
      });
    });
    [['Van_A', 46], ['Tank_A', 60.2]].forEach(function (w) {
      put(w[0], corr[0].x0 + w[1], 0, corr[0].lines[0], 0); put('Run14', corr[0].x0 + w[1], 0, corr[0].lines[0], 0);
    });
    put('Loco', corr[1].x1 - 60, 0, corr[1].lines[0], Math.PI); put('Run14', corr[1].x1 - 60, 0, corr[1].lines[0], Math.PI);
    Object.keys(lists).forEach(function (fam) {
      var mesh = new THREE_.Mesh(IB.Assets.merge(lists[fam]), IB.Assets.mat[fam]);
      mesh.userData.noShadow = true; level.root.add(mesh);
    });
    return Hz;
  }

  var RUN = function (p) { var o = {}; p.forEach(function (n) { o[n] = ['Run14']; }); return o; };
  var SYMBOLS = {
    // ---- rolling stock (each with its running gear)
    'L': { size: [14, 3], pieces: ['Loco'], flip: true, kind: 'wall', with: RUN(['Loco']) },
    'V': { size: [14, 3], pieces: ['Van_A', 'Van_B'], flip: true, kind: 'wall', with: RUN(['Van_A', 'Van_B']) },
    'F': { size: [14, 3], pieces: ['Flat_A', 'Flat_B'], flip: true, kind: 'wall', with: RUN(['Flat_A', 'Flat_B']) },
    'T': { size: [14, 3], pieces: ['Tank_A'], flip: true, kind: 'wall', with: RUN(['Tank_A']) },
    'Q': { size: [2, 3], pieces: ['BufferStop_A'], face: 0, kind: 'cover' },
    'q': { size: [2, 3], pieces: ['BufferStop_A'], face: Math.PI, kind: 'cover' },
    'v': { size: [2, 3], pieces: ['BufferStop_A'], face: R90, kind: 'cover' },
    // ---- the terminal, the overhead line, masts
    'K': { size: [6, 3], pieces: ['Stack20_A', 'Stack20_A', 'Stack20_C'], flip: true, kind: 'wall' },
    'k': { size: [12, 3], pieces: ['Stack40_A'], flip: true, kind: 'wall' },
    'Y': { pieces: ['Portal'], rotate: 0, kind: 'cover' },
    'y': { pieces: ['MastFoot'], rotate: 0, collide: false },
    'M': { size: [2, 2], pieces: ['Mast'], face: 0, kind: 'cover' },
    // ---- buildings
    'A': { size: [8, 6], pieces: ['Landmark_SignalTower'], face: Math.PI, kind: 'wall', with: { Landmark_SignalTower: ['Landmark_SignalTowerTop'] } },
    'R': { size: [36, 10], pieces: ['Landmark_Roundhouse'], face: 0, kind: 'wall', with: { Landmark_Roundhouse: ['Landmark_RoundhouseRoof'] } },
    'B': { size: [4, 20], pieces: ['TT_Bridge'], face: 0, kind: 'cover' },
    'W': { size: [6, 6], pieces: ['WaterTower'], face: 0, kind: 'wall' },
    'D': { size: [4, 4], pieces: ['DockL', 'DockM', 'DockR'], sequence: 'run', face: 0, kind: 'step' },
    // ---- lineside props
    'c': { pieces: ['Cabinet_A'], rotate: 'random90', kind: 'cover' },
    'C': { size: [2, 1], pieces: ['Cabinet_B'], flip: true, kind: 'cover' },
    'd': { size: [2, 2], pieces: ['Drums'], rotate: 0, kind: 'cover' },
    'r': { size: [2, 2], pieces: ['CableDrums'], flip: true, kind: 'cover' },
    'z': { size: [3, 2], pieces: ['Sleepers'], flip: true, kind: 'cover' },
    'w': { size: [4, 2], pieces: ['Wheelsets'], flip: true, kind: 'cover' },
    'g': { pieces: ['Signal'], rotate: R90, kind: 'cover' },
    'n': { size: [2, 1], pieces: ['YardSign'], face: 0, kind: 'cover' },
    'u': { size: [2, 2], pieces: ['Bush_A', 'Bush_B'], kind: 'cover' },
    'b': { size: [2, 2], pieces: ['Birch_A'], kind: 'cover' },
    'o': { pieces: ['Clutter_A', 'Clutter_B'], rotate: 'random90', collide: false },
    // ---- layer 0: the permanent way (no collision)
    '=': { size: [2, 3], pieces: ['Track_A', 'Track_A', 'Track_B'], collide: false },
    '~': { size: [2, 3], pieces: ['Track_EA'], collide: false },
    'x': { size: [24, 8], pieces: ['Xover'], face: 0, collide: false },
    'p': { size: [4, 4], pieces: ['Pad_A', 'Pad_B', 'Pad_B'], face: 0, collide: false },
    'O': { size: [20, 20], pieces: ['Turntable'], face: 0, collide: false }
  };

  var WALLS = edge.pieces().concat(['Gap_P0', 'Gap_P1', 'Gap_C', 'Gap_S', 'Gap_L', 'Gap_M', 'Gap_R']);
  var PIECES = WALLS.concat(['GateFrame', 'GateShutter', 'TrailWall', 'TrailWall_B', 'TrailWall_C', 'Hatch', 'Stand', 'Run14', 'Far_Track', 'Far_Pylon',
    'Backdrop_Trees', 'Backdrop_TownA', 'Backdrop_Ridge', 'Pole_A']);
  Object.keys(SYMBOLS).forEach(function (ch) {
    var d = SYMBOLS[ch], list = d.pieces.slice();
    if (d.with) Object.keys(d.with).forEach(function (n) { list = list.concat(d.with[n]); });
    list.forEach(function (n) { if (PIECES.indexOf(n) < 0) PIECES.push(n); });
  });

  IB.registerTheme({
    id: 'railyard', name: 'Freight Rail Yard', family: 'kit-railyard', prefix: 'KIT_RAILYARD_',
    palette: ['#8F3B2B', '#F0BE2E', '#2F608F', '#8C9F52'],
    // late morning in early autumn: a clear blue overhead, a pale hazy horizon, a warm high sun
    env: {
      sky: ['#4F8ED6', '#DCE5EA'], fog: { color: '#DCE5EA', near: 80, far: 280 }, sun: [0.45, 0.72, 0.35], sunColor: '#FFF0D6',
      far: 470, clouds: { y: [60, 85], count: 4, scale: [1.5, 2.6], lanes: [55, 100] }, ceiling: null
    },
    floor: { color: '#9A9081', trail: '#8E8679', outside: '#9A9081', lines: [] },
    terrain: { height: terrainHeight, paint: terrainPaint, flat: 'LVFTQqvKkYyMABRWDcCdrzwgnu', ramp: [1, 3], low: '#9A9081', high: '#8A9A55', patch: '#958B7C', top: 0.8 },
    wall: { height: 1.2, roof: '#8C9F52', facing: 'open', choose: chooseWall, cols: true },
    dataLayers: [0.02],
    symbols: SYMBOLS,
    gate: { frame: 'GateFrame', shutter: 'GateShutter', height: 3.3, shutterHeight: 3.05 },
    // the subway under the main line between the zones: blue-brick walls, a cable run and a drain pipe, a faded mural
    trail: { wall: 'TrailWall', height: 6.5, variants: ['TrailWall', 'TrailWall_B', 'TrailWall', 'TrailWall_C'] },
    hatch: 'Hatch', stand: 'Stand',
    backdrop: { build: buildWorld },
    // rolling stock, container stacks and portals carry more than a small prop
    budget: { prop: 4000, landmark: 8000, total: 90000 },
    allPieces: function () { return PIECES.slice(); },
    borrowed: function () { return []; },
    levels: {
      railyard: {
        name: 'Freight Rail Yard',
        intro: 'Robots have seized the freight yard at Ashcombe. Fight across the tracks and through the container terminal to the signal box, then clear the engine shed round the turntable.',
        zones: [
          { map: 'railyard_1', label: 'The yard throat', waves: [
            [['crawler', 24], ['gunner', 12], ['drone', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 15], ['drone', 6], ['gunner', 10], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['drone', 6], ['soldier', 8], ['blader', 6]]] },
          { map: 'railyard_2', label: 'The engine shed', waves: [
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
