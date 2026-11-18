/* Theme: Nuclear Plant (kit-nuclearplant, with kit-nuclearfar for its surroundings) -- map 65: Kestrel Point, a made-up
   gas-cooled nuclear power station on a low estuary shore on a bright clear morning, taken by the robots. Not the
   foundry, the factory or the titan works: clean white and pale-blue cladding, safety yellow, mown green bunds, bright
   daylight outside and a bright, clean reactor hall inside, and over it all the cooling towers with their plumes.
   Two zones; the player travels north, from the yard through the big doorway and the station into the reactor hall.
   1 The cooling tower yard (72 x 64, open air): the turbine hall's south front along the north (white profiled
     cladding over a blue dado, the ribbon windows, doors, louvres, pipes, the KESTREL POINT board over the doorway),
     the grassed security bund with its palisade on the other sides, the access road from the security gate past the
     pass office to the doorway; the flask transporter with its spent fuel flask (landmark in the yard), three
     transformers between their fire walls, the pipe bridge down to the valve pit and the water tanks, the container
     laydown, a contractors' compound, the car park; the cooling towers steaming beyond the bund.
   2 The reactor hall (48 x 60, roofed at 15 m): the charge face with its standpipe caps and the refuelling machine on
     its gantry (landmark), the radiation boundary chains round it, the control room behind its glazing on the west
     side (walk in), the cooling pond on the east side with its handling bridge and the flask on its trolley, the
     contamination monitors at the entrance, shielding blocks, cabinets, bins, the bridge crane overhead.
   Built by blender/fam_kit_nuclearplant.py and fam_kit_nuclearfar.py (np_world.py, np_build.py); zone layouts by
   tools/nuclearplant_zones.py.

   Floor plan (1 cell = 1 m; prefab sizes [x, z] as modelled):
     # the zone's edge: zone 1: the turbine hall front along row 0 (TH_*), the bund elsewhere (Bund_<a><b>,
       Bund_Corner<L>; IB.Horizon.edge); zone 2: the hall walls (Hall_*, modelled turned for the passages too)
     K the flask transporter [14, 4] (with the Flask)   X transformer [6, 5]   f fire wall [1, 6]   Y the pipe bridge
     [6, 2] (a run: the valve pit end in the south, the station end in the north)   W the water tanks [9, 9]   c container
     [6, 3]   j barrier [2, 1]   d drums [2, 2]   g gas cage [2, 1]   v lawned verge [4, 2]   u pass office [4, 3]
     n assembly point board [2, 1]   b shrubs [2, 2]   T tree   l floodlight mast   V parked car [3, 5] (kit-parking)
     Q shielding blocks [4, 2]   z scaffold tower [3, 2]   C the charge face [16, 14] (with the refuelling machine)   R the control room [12, 6]
     (its glazing to the east)   O the cooling pond [12, 8]   F the flask on its trolley [6, 3]   k cabinets [3, 1]
     M contamination monitor [2, 2]   B waste bins [2, 2]   y boundary chain (run: on to the east / north)   i its end post
     U fuel-element flask on its stand [3, 3]   t tool trolley [2, 1]   D mobile radiation shield [2, 1] (the work clusters
     round the charge face and the refuelling machine; the gallery and the service pipes along the long walls are
     backdrop pieces)
     floor paint (no collision): r road   = road with its centre dash   [ ] road with its west / east edge line
     x hatched box [3, 3]   m manhole   w walkway (run)
   Backdrop (backdrop.build): its own ground (IB.Horizon) with the estuary to the south and west, the outer fence,
   trees, the far shore; the turbine hall front on beyond the yard, the board over the doorway, the reactor block and
   the stack over the station, the offices, the cooling towers and their plumes (turning slowly), the grid leaving
   east, the hall's crane and its runways (the passages and the exit way get the engine's ceiling and lamps). */
(function (IB) {
  'use strict';
  var R90 = Math.PI / 2, KF = 'KIT_NUCLEARFAR_', KP = 'KIT_PARKING_';
  function pf(size, pieces, extra) { return Object.assign({ size: size, pieces: pieces, kind: 'cover' }, extra || {}); }
  function flat(pieces, extra) { return Object.assign({ pieces: pieces, collide: false }, extra || {}); }
  function kp(list) { return list.map(function (n) { return KP + n; }); }
  function isHall(g) {
    if (g._npH === undefined) { g._npH = false; for (var r = 0; r < g.h; r++) if (g.rows[r].indexOf('C') >= 0) { g._npH = true; break; } }
    return g._npH;
  }
  function gateDist(g, c, r) {
    if (r !== 0 && r !== g.h - 1) return 99;
    var ch = r === 0 ? 'G' : 'E', a = -1, b = -1;
    for (var x = 0; x < g.w; x++) if (g.at(x, r) === ch) { if (a < 0) a = x; b = x; }
    return a < 0 ? 99 : Math.abs(c + 0.5 - (a + b + 1) / 2);
  }

  // ---------------------------------------------------------------- walls
  var rim = IB.Horizon.edge({ prefix: 'Bund_', corner: 'Bund_Corner', max: 1, seed: 7,
    variant: function (name, c, r, a, b) { return a === b && IB.Horizon.hash(c * 7 + 1, r * 13 + 5) < 0.18 ? name + 'B' : null; } });
  // the hall's corner block is modelled at the inner corner +X, -Y of its cell: turn it to the corner it stands in
  function cornerTurn(c, r, g) { var n = r < g.h / 2, w = c < g.w / 2; return n ? (w ? 0 : -R90) : (w ? R90 : Math.PI); }
  function chooseWall(c, r, horiz, corner, hash, grid, face) {
    if (isHall(grid)) {
      if (gateDist(grid, c, r) < 2.6) return null;
      if (face === 'corner' || face === 'none') return { piece: 'Hall_Corner', turn: cornerTurn(c, r, grid) };
      var ns = r === 0 || r === grid.h - 1, u = ns ? c : r, n = ns ? grid.w : grid.h, name;
      if (u === 1 || u === n - 2) name = 'Hall_End';
      else if (u % 6 === 0) name = 'Hall_Col';
      else if (u % 6 === 3) name = ns ? (u % 12 === 3 ? 'Hall_Duct' : 'Hall_Win') : 'Hall_Win';
      else if (u % 12 === 8) name = ns ? 'Hall_Sign' : 'Hall_Door';
      else if (u % 12 === 4 && !ns) name = 'Hall_Sign';
      else name = 'Hall_A';
      return { piece: name, turn: -R90 };   // the hall modules are modelled turned for the passages (np_world.hall_module)
    }
    if (r === 0) {
      if (gateDist(grid, c, r) < 2.6) return null;
      if (c === 0 || c === grid.w - 1) return 'TH_Corner';
      if (c % 6 === 0) return 'TH_Col';
      if (c === 29 || c === 43 || c === 62) return 'TH_Door';
      if (c === 9 || c === 27 || c === 52) return 'TH_Pipe';
      if (c % 12 === 3) return 'TH_Louvre';
      if (c % 6 === 3) return 'TH_Win';
      return 'TH_A';
    }
    return rim(c, r, horiz, corner, hash, grid, face);
  }
  var WALLS = rim.pieces().concat(['Bund_00B', 'Bund_11B', 'Bund_22B', 'TH_A', 'TH_Win', 'TH_Door', 'TH_Col', 'TH_Louvre', 'TH_Pipe', 'TH_Corner',
    'Hall_A', 'Hall_Win', 'Hall_Col', 'Hall_Door', 'Hall_Sign', 'Hall_Duct', 'Hall_End', 'Hall_Corner', 'Hall_Lit']);

  // ---------------------------------------------------------------- paint jobs (palette cells: fam_kit_nuclearplant.py)
  var BOX = { from: [38, 39], to: [[38, 39], [15, 16], [31, 32], [29, 30], [15, 16]] };   // containers: green-grey, blue, red, yellow
  var CAR = { from: [48], to: [[48], [49], [52], [53], [54], [52], [49], [54]] };            // kit-parking body paint

  var SYMBOLS = {
    // ---- the yard
    'K': pf([14, 4], ['Landmark_Flask'], { face: 0, with: { Landmark_Flask: ['Flask'] } }),
    'X': pf([6, 5], ['Transformer'], { face: 0 }),
    'f': pf([1, 6], ['FireWall'], { face: 0, kind: 'wall' }),
    'Y': pf([6, 2], ['PipeBridge_S', 'PipeBridge', 'PipeBridge_V', 'PipeBridge', 'PipeBridge_N'], { sequence: 'run' }),
    'W': pf([9, 9], ['Tanks'], { face: 0 }),
    'c': pf([6, 3], ['Container'], { flip: true, paint: BOX }),
    'j': pf([2, 1], ['Jersey'], { flip: true }),
    'd': pf([2, 2], ['Drums'], { rotate: 'random90' }),
    'g': pf([2, 1], ['GasCage'], { flip: true }),
    'v': pf([4, 2], ['Verge'], { flip: true }),
    'u': pf([4, 3], ['GuardHut'], { face: 0 }),
    'n': pf([2, 1], ['MusterSign'], { face: 0 }),
    'b': pf([2, 2], ['Shrubs_A', 'Shrubs_B'], { rotate: 'random90' }),
    'T': { pieces: ['Tree_A'], rotate: 'random90', kind: 'cover' },
    'l': { pieces: ['LampMast'], kind: 'cover' },
    'V': pf([3, 5], kp(['Sedan', 'Hatchback', 'SUV']), { flip: true, paint: CAR }),
    'Q': pf([4, 2], ['ShieldBlocks', 'ShieldBlocks_B'], { flip: true }),
    'z': pf([3, 2], ['Scaffold'], { flip: true }),
    // ---- the hall
    'C': pf([16, 14], ['Landmark_PileCap'], { face: 0, with: { Landmark_PileCap: ['Landmark_Machine'] } }),
    'R': pf([12, 6], ['Landmark_Control'], { face: -R90 }),
    'O': pf([12, 8], ['Pond'], { face: 0 }),
    'F': pf([6, 3], ['FlaskCart'], { face: 0, with: { FlaskCart: ['Flask'] } }),
    'k': pf([3, 1], ['Cabinets'], { orient: 'wall' }),
    'M': pf([2, 2], ['Monitor'], { face: 0 }),
    'B': pf([2, 2], ['Bins'], { rotate: 'random90' }),
    'y': { pieces: ['Chain'], rotate: 'run', kind: 'cover', h: 1.0 },
    'U': pf([3, 3], ['FlaskStand'], { face: 0 }),
    't': pf([2, 1], ['ToolCart'], { flip: true }),
    'D': pf([2, 1], ['Barrier'], { flip: true }),
    'i': { pieces: ['Chain_Post'], kind: 'cover', h: 1.0 },
    // ---- floor paint
    'r': flat(['Road']),
    '=': flat(['RoadLine']),
    '[': flat(['RoadEdge'], { rotate: 0 }),
    ']': flat(['RoadEdge'], { rotate: Math.PI }),
    'x': flat(['HatchBox'], { size: [3, 3] }),
    'm': flat(['Manhole'], { rotate: 'random90' }),
    'w': flat(['Walkway'], { rotate: 'run' })
  };
  var PIECES = WALLS.concat(['GateFrame', 'GateShutter', 'TrailEnd', 'Hatch', 'Stand', 'HallLamp']);
  var BORROWED = [KF + 'TH_Over', KF + 'Hall_Over', KF + 'Crane_Runway', KF + 'Crane_Bridge', KF + 'Cooling_Tower', KF + 'Plume',
    KF + 'Reactor_Block', KF + 'Stack', KF + 'Backdrop_TH', KF + 'Backdrop_TH_E', KF + 'Backdrop_TH_W', KF + 'Admin_Block', KF + 'Pylon', KF + 'Line_Span',
    KF + 'Perim_Fence', KF + 'Far_Trees', KF + 'Far_Shore', KF + 'Backdrop_Sea', KF + 'Catwalk', KF + 'Pipe_Bank'];
  Object.keys(SYMBOLS).forEach(function (ch) {
    var d = SYMBOLS[ch], list = d.pieces.slice();
    if (d.with) Object.keys(d.with).forEach(function (n) { list = list.concat(d.with[n]); });
    list.forEach(function (n) { if (n.indexOf(KP) === 0) { if (BORROWED.indexOf(n) < 0) BORROWED.push(n); } else if (PIECES.indexOf(n) < 0) PIECES.push(n); });
  });

  // ---------------------------------------------------------------- the surroundings
  function sm(t) { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); }
  /* the site beyond the bund: the bund's mound running on behind it, the mown site with its perimeter road and the
     outer fence, then fields and trees; the estuary to the south and the west (the ground drops under its water),
     the far shore rising across it */
  function sea(x, z, H) { return Math.max(sm((z - (H.z1 + 120)) / 70), sm(((H.x0 - 170) - x) / 70)); }
  function hOut(x, z, d, H) {
    var n = H.noise(x, z, 40), s = sea(x, z, H);
    var h = 0.15 + 0.5 * n + 1.7 * sm((d - 2) / 6) * (1 - sm((d - 13) / 9)) + 0.6 * sm((d - 60) / 120) * H.noise(x + 200, z, 90);
    h = h * (1 - s) - 1.2 * s;
    return h + sm((z - H.z1 - 760) / 140) * 14 + sm(((H.x0 - 820) - x) / 140) * 12;
  }
  function cOut(x, z, h, slope, d, H) {
    var n = H.noise(x * 1.3, z * 1.3, 14), s = sea(x, z, H);
    if (s > 0.05 && h < 0.35) return n > 0.5 ? '#A89E86' : '#958B74';                       // the shingle and the mud on the shore
    if (d > 16.5 && d < 20.5 && z > H.z0 - 4) return n > 0.5 ? '#5E6165' : '#575A5E';        // the perimeter road
    if (d > 20.5 && d < 23.5 && z > H.z0 - 4) return '#9C978C';                              // the gravel under the outer fence
    if (slope > 0.3) return '#6E9945';
    if (d > 60 && H.noise(x * 0.6 + 40, z * 0.6, 80) > 0.6) return n > 0.5 ? '#C2B66A' : '#B3A85E';   // fields of barley
    return n > 0.62 ? '#8DB25A' : (n < 0.3 ? '#6E9945' : '#7EA74F');
  }
  function buildWorld(level, api) {
    var THREE_ = (typeof window !== 'undefined' && window.THREE) || globalThis.THREE, HZ = IB.Horizon, TH = IB.THEME_DEFS.nuclearplant;
    var Z1 = level.zones[0], Z2 = level.zones[level.zones.length - 1];
    var H = { x0: 1e9, x1: -1e9, z0: 1e9, z1: -1e9 };
    HZ.rects(level).forEach(function (r) { H.x0 = Math.min(H.x0, r.x0); H.x1 = Math.max(H.x1, r.x1); H.z0 = Math.min(H.z0, r.z0); H.z1 = Math.max(H.z1, r.z1); });
    var keepLand = function (x, z) { return z > Z1.oz - 2 && sea(x, z, H) < 0.05; };
    var Hz = HZ.build(level, api, {
      theme: TH, height: hOut, color: cOut, reach: 900, step: [4, 32],
      bands: [
        { pieces: ['Tree_A', 'Shrubs_A', 'Shrubs_B', 'Tree_A', 'Shrubs_B'], dist: [10, 15], every: 14, scale: [0.9, 1.3], yaw: 'random', sink: 0.05, clear: 9, sides: 'SEW', keep: function (x, z) { return keepLand(x, z); } },
        { pieces: [KF + 'Perim_Fence'], dist: [21, 23], every: 12, scale: [1.0, 1.0], sink: 0.05, clear: 20, sides: 'SEW', keep: function (x, z) { return keepLand(x, z); } },
        { pieces: [KF + 'Far_Trees'], dist: [45, 160], every: 40, scale: [0.9, 1.4], yaw: 'random', sink: 0.3, clear: 40, keep: function (x, z) { return sea(x, z, H) < 0.02; } },
        { pieces: [KF + 'Far_Shore'], dist: [700, 760], every: 520, scale: [1.0, 1.3], sink: 2, sides: 'SW' }
      ]
    });
    var lists = {}, plumes = [];
    function put(full, x, y, z, yaw, s) {
      if (full.indexOf('KIT_') !== 0) full = IB.themePiece(TH, full);
      if (!IB.Assets.geo || !IB.Assets.geo[full]) return;
      var m = new THREE_.Matrix4().compose(new THREE_.Vector3(x, y, z), new THREE_.Quaternion().setFromAxisAngle(new THREE_.Vector3(0, 1, 0), yaw || 0), new THREE_.Vector3(s || 1, s || 1, s || 1));
      var fam = IB.Assets.family[full];
      (lists[fam] || (lists[fam] = [])).push(IB.Assets.placed(full, m));
    }
    function gy(x, z) { return Hz && Hz.height ? Hz.height(x, z) : 0; }
    // the turbine hall front on beyond the yard (two 24 m runs each way, the far ends returning back), the board
    // over the doorway; the hall walls over the hall's two portals; the roof over the passages and the exit
    var fz = Z1.oz + 0.5;
    put(KF + 'Backdrop_TH', Z1.ox - 12.0, 0, fz, 0); put(KF + 'Backdrop_TH_W', Z1.ox - 36.0, 0, fz, 0);
    put(KF + 'Backdrop_TH', Z1.ox + Z1.w + 12.0, 0, fz, 0); put(KF + 'Backdrop_TH_E', Z1.ox + Z1.w + 36.0, 0, fz, 0);
    if (Z1.exitGate) put(KF + 'TH_Over', Z1.exitGate.x, 0, Z1.exitGate.z, 0);
    if (Z2 !== Z1) {
      if (Z2.exitGate) put(KF + 'Hall_Over', Z2.exitGate.x, 0, Z2.exitGate.z, 0);
      if (Z2.entryGate) put(KF + 'Hall_Over', Z2.entryGate.x, 0, Z2.entryGate.z, Math.PI);
    }
    // the hall's crane on its runways (over the north end of the charge face, between the roof's lamp rows)
    if (Z2 !== Z1) {
      put(KF + 'Crane_Runway', Z2.ox + 0.92, 0, Z2.oz + Z2.h / 2, R90);
      put(KF + 'Crane_Runway', Z2.ox + Z2.w - 0.92, 0, Z2.oz + Z2.h / 2, -R90);
      put(KF + 'Crane_Bridge', Z2.ox + Z2.w / 2, 0, Z2.oz + 16.0, 0);
      // the gallery along both long walls at 7.4 m (its ladder at one end), the service pipes under it
      put(KF + 'Catwalk', Z2.ox + 0.92, 0, Z2.oz + Z2.h / 2, R90);
      put(KF + 'Catwalk', Z2.ox + Z2.w - 0.92, 0, Z2.oz + Z2.h / 2, -R90);
      put(KF + 'Pipe_Bank', Z2.ox + 0.92, 0, Z2.oz + Z2.h / 2, R90);
      put(KF + 'Pipe_Bank', Z2.ox + Z2.w - 0.92, 0, Z2.oz + Z2.h / 2, -R90);
    }
    // the reactor block over the hall, the stack, the offices west of the yard
    put(KF + 'Reactor_Block', Z2.ox + Z2.w / 2, 0, Z2.oz + Z2.h / 2, 0);
    put(KF + 'Stack', Z2.ox + Z2.w + 14, 0, Z2.oz + 12, 0);
    put(KF + 'Admin_Block', Z1.ox - 48, gy(Z1.ox - 48, Z1.oz + 30), Z1.oz + 30, R90);
    // the cooling towers east of the station, each with its plume (turned slowly, its own mesh)
    var cz = Z1.oz + Z1.h / 2;
    [[H.x1 + 170, cz - 20, 1.0], [H.x1 + 180, cz - 140, 0.95], [H.x1 + 300, cz - 70, 1.05], [H.x1 + 310, cz - 200, 0.92]].forEach(function (p, i) {
      var y = gy(p[0], p[1]) - 0.5;
      put(KF + 'Cooling_Tower', p[0], y, p[1], i * 0.7, p[2]);
      if (THREE_.Group && IB.Assets.geo && IB.Assets.geo[KF + 'Plume']) {
        // steam: drawn unlit and a touch see-through (its own shading is in its colours), never casting shadows
        var pbase = IB.Assets.mat && IB.Assets.mat[IB.Assets.family[KF + 'Plume']];
        var pmat = THREE_.MeshBasicMaterial && pbase ? new THREE_.MeshBasicMaterial({ map: pbase.map, transparent: true, opacity: 0.9, depthWrite: false }) : IB.Assets.material(KF + 'Plume');
        var m = new THREE_.Mesh(IB.Assets.get(KF + 'Plume'), pmat);
        m.position.set(p[0], y + 115 * p[2] - 6, p[1]); m.scale.set(p[2], p[2], p[2]); m.rotation.y = -0.4 + i * 0.15;
        m.userData.noShadow = true; level.root.add(m); plumes.push({ m: m, s: p[2], ph: i * 1.7 });
      }
    });
    // the grid leaving the station to the east: pylons every 110 m and the conductors between them
    for (var k = 0; k < 6; k++) {
      var px = H.x1 + 60 + k * 110, pz = Z2.oz - 30, py = gy(px, pz);
      put(KF + 'Pylon', px, py, pz, R90);
      if (k < 5) put(KF + 'Line_Span', px, py, pz, R90);
    }
    // the estuary's water over the low ground south and west (big tiles; the ground under it falls below them)
    for (var sx = H.x0 - 1000; sx < H.x1 + 1000; sx += 320) for (var sz = H.z0 - 700; sz < H.z1 + 1100; sz += 320) {
      var hit = false;
      for (var q = 0; q < 9 && !hit; q++) { var qx = sx - 140 + (q % 3) * 140, qz = sz - 140 + Math.floor(q / 3) * 140; if (sea(qx, qz, H) > 0.2) hit = true; }
      if (hit) put(KF + 'Backdrop_Sea', sx, -0.03, sz, 0, 4);
    }
    Object.keys(lists).forEach(function (fam) {
      var mesh = new THREE_.Mesh(IB.Assets.merge(lists[fam]), IB.Assets.mat[fam]);
      mesh.userData.noShadow = true; level.root.add(mesh);
    });
    api.tick(function (dt, t) {
      for (var i = 0; i < plumes.length; i++) {
        var P = plumes[i], w = 1 + 0.04 * Math.sin((t || 0) * 0.25 + P.ph);
        P.m.rotation.y += (dt || 0.016) * 0.03;
        P.m.scale.set(P.s * w, P.s * (2 - w), P.s * w);
      }
    });
    return Hz;
  }

  IB.registerTheme({
    id: 'nuclearplant', name: 'Nuclear Plant', family: 'kit-nuclearplant', prefix: 'KIT_NUCLEARPLANT_', families: ['kit-nuclearfar', 'kit-parking'],
    palette: ['#EDEFEF', '#5E8DBF', '#F2B829', '#7EA74F'],
    // a bright clear morning on the estuary: a deep blue sky, a few high clouds, a long clean view; the reactor hall
    // under its roof (zone 1 is open air: its plan sets ceiling false) with its high-bay lamps on the roof girders
    env: {
      sky: ['#3E7FCB', '#DDE8F0'], fog: { color: '#D5E2EA', near: 200, far: 1500, tierScale: true }, sun: [0.55, 0.72, 0.42], sunColor: '#FFF4E4',
      far: 2000, clouds: { y: [90, 130], count: 5, scale: [2.2, 3.2], lanes: [80, 260], span: 900, speed: 0.8 },
      ceiling: { height: 15.0, color: '#E4DFD2', light: 'HallLamp', every: 8, clear: '' }
    },
    // the hall's sealed floor (pale grey-green, the bay lines every 6 m); the yard's concrete in its plan
    floor: {
      color: '#BAC4BE', trail: '#B0B9B4', outside: '#B4B0A6',
      checker: { every: 6, color: '#B0BBB5' },
      lines: [{ dir: 'x', every: 6, width: 0.03, color: '#9DA8A2', y: 0.008 }, { dir: 'z', every: 6, width: 0.03, color: '#9DA8A2', y: 0.0105 }],
      trailLines: [{ dir: 'x', every: 3, width: 0.03, color: '#9DA8A2', y: 0.009 }]
    },
    wall: { height: 15.0, roof: '#8D969C', facing: 'open', choose: chooseWall, cols: true },
    symbols: SYMBOLS,
    gate: { frame: 'GateFrame', shutter: 'GateShutter', height: 4.62, shutterHeight: 4.56 },
    // the passages through the station: the hall's own wall modules
    // (Hall_Lit: a plain module with its wall light, every 4 m along the passages so they are lit evenly end to end)
    trail: { wall: 'Hall_A', variants: ['Hall_A', 'Hall_Door', 'Hall_Lit', 'Hall_Duct', 'Hall_A', 'Hall_Sign', 'Hall_Lit', 'Hall_Win'], height: 15.0, end: 'TrailEnd' },
    hatch: 'Hatch', stand: 'Stand',
    backdrop: { build: buildWorld },
    budget: { prop: 6500, landmark: 9500, total: 90000 },
    allPieces: function () { return PIECES.slice(); },
    borrowed: function () { return BORROWED.slice(); },
    levels: {
      nuclearplant: {
        name: 'Nuclear Plant',
        intro: 'Robots hold Kestrel Point power station. Clear the cooling tower yard (the flask transporter, the transformers and the tanks are your cover), then take the reactor hall.',
        zones: [
          { map: 'nuclearplant_1', label: 'The cooling tower yard', ceiling: false,
            floor: { color: '#B4B0A6', lines: [{ dir: 'x', every: 5, width: 0.025, color: '#908C83', y: 0.008 }, { dir: 'z', every: 5, width: 0.025, color: '#908C83', y: 0.0105 }] },
            waves: [
            [['crawler', 24], ['gunner', 12], ['drone', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 15], ['drone', 6], ['gunner', 10], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['drone', 6], ['soldier', 8], ['blader', 6]]] },
          { map: 'nuclearplant_2', label: 'The reactor hall', waves: [
              [['crawler', 18], ['gunner', 10], ['drone', 5], ['soldier', 6]],
              [['crawler', 16], ['drone', 7], ['gunner', 9], ['soldier', 7], ['blader', 5]],
              [['crawler', 16], ['gunner', 10], ['bomber', 2], ['soldier', 7], ['blader', 5]],
              [['crawler', 15], ['drone', 7], ['gunner', 9], ['soldier', 7], ['blader', 5]],
              [['crawler', 17], ['gunner', 10], ['bomber', 2], ['drone', 3], ['soldier', 6], ['blader', 6]]] }
        ]
      }
    }
  });
})(typeof window !== 'undefined' ? (window.IB = window.IB || {}) : (globalThis.IB = globalThis.IB || {}));
