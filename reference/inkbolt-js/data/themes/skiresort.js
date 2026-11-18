/* Theme: Ski Resort (kit-skiresort) -- map 62: Hochfirn, an alpine ski resort on a bright blue winter morning, taken by
   the robots. Not the mountain pass (rock and a high road) or the arctic base (a dark ice station): groomed pistes in
   fresh corduroy, a big timber-and-stone lodge with its sun deck, a chairlift climbing out of the village up the
   mountain, the piste service garage and its groomers, snow guns, ski racks, snow-laden spruces in clumps, granite
   banks you can see over, and the valley and the snow-capped peaks all round (IB.Horizon). Two zones:
   1 The base village (72 x 64): the lodge (landmark: rubble ground floor, boarded upper floor with shutters and
     balconies, the glazed cross gable, the long roof under its snow load, the walkable sun deck and its steps) on
     the north-west, picnic tables and the fire pit in front of it, the groomed run down the middle from the gate to
     the entry, the chairlift's drive terminal in the east (the bullwheel under its red hood, chairs parked round
     it, the loading mat, the operator's cabin) with the ticket kiosk, two line towers climbing north, the trail map
     and the snowmobiles by the entry, a snow fence across the west slope with drifts behind it, pine groves.
   2 The piste service yard (72 x 62): the snow-cat garage (landmark: red corrugated cladding, the west bay open --
     walk into the workshop -- the east bay's sectional door shut) on the north-west with two groomers, the fuel
     tank, drums and pallets, the ski patrol hut in the east with its rescue sled, snow guns along the runs, the run
     up the middle crossed by a cat track, the lift line climbing on north, groves and rocks along the banks.
   The chairlift's line runs on past both zones up the mountain to its summit station (rope spans, chairs, towers on
   the slope: backdrop.build). The snow is the only ground; no water. Built by blender/fam_kit_skiresort.py
   (ski_world.py, ski_build.py, ski_props.py on nm_kit.py / nm58_kit.py / nm62_kit.py); zone layouts by
   tools/skiresort_zones.py.

   Floor plan (1 cell = 1 m; prefab sizes [x, z] as modelled):
     # the zone's edge: snow banks over granite faces (Rim_<a><b>, Rim_Corner<L>; IB.Horizon.edge)
     L the lodge [20, 10] (landmark, zone 1; with its upper floor, roof and deck)   B the lift's drive terminal [10, 8]
     H the snow-cat garage [16, 10] (landmark, zone 2; with its roof)   Y a lift line tower [2, 2]
     C a groomer [4, 8]   c a groomer turned [8, 4]   K the ticket kiosk [3, 3]   M the trail map [4, 1]
     U the ski patrol hut [4, 5] (door west)   R ski rack [3, 1]   T picnic table [2, 2]   F the fire pit [3, 3]
     m snowmobile [2, 3]   g snow gun [2, 2]   u fuel tank [4, 2]   d drums [2, 2]   k pallets [2, 2]   z rescue sled [2, 1]
     o firewood [2, 1]   p pine clump [3, 3]   q young spruce [2, 2]   r rocks [2, 2]   D drift [3, 2]   w plowed pile [3, 3]
     l lamp post   n signpost   f snow fence (runs)   x safety netting (runs)
     , groomed corduroy [2, 2] (no collision)   ~ trodden snow [2, 2] (no collision)   t ski / snowshoe tracks on the powder [4, 4]
   The lodge's deck and steps and the terminal's pad are walkable collision (<Piece>_WCOL<n>); the garage's open bay
   is a room you walk into. */
(function (IB) {
  'use strict';
  var R90 = Math.PI / 2;
  /* The village's edge: no wall. The ring wears Rim_<a><b> (granite faces with snow on every ledge, 1.35 - 6.5 m,
     under snow slopes climbing 3 - 11 m outward), worked out per grid line by IB.Horizon.edge (raised at the gate
     portals); the ring collides to 1.2 m (wall.height), each face to its own height (wall.cols), and zones.js keeps
     everyone in above that with movement-only bounds: the player looks out over the banks at the valley and peaks. */
  var chooseWall = IB.Horizon.edge({ prefix: 'Rim_', corner: 'Rim_Corner', max: 2, seed: 5 });
  var WALLS = chooseWall.pieces();
  function pf(size, pieces, extra) { return Object.assign({ size: size, pieces: pieces, kind: 'cover' }, extra || {}); }
  function flat(size, pieces) { return { size: size, pieces: pieces, collide: false }; }
  // snowmobiles in three paint jobs (palette cells: fam_kit_skiresort.py order): red, blue, green bodies
  var SLED = { from: [35], to: [[35], [40], [41]] };

  var SYMBOLS = {
    // ---- landmarks and buildings
    'L': pf([20, 10], ['Landmark_Lodge'], { face: 0, kind: 'wall', with: { Landmark_Lodge: ['Landmark_LodgeUp', 'Landmark_LodgeRoof', 'Landmark_LodgeDeck'] } }),
    'B': pf([10, 8], ['Landmark_LiftBase'], { face: 0 }),
    'H': pf([16, 10], ['Landmark_Garage'], { face: 0, kind: 'wall', with: { Landmark_Garage: ['Landmark_GarageRoof'] } }),
    'Y': pf([2, 2], ['Lift_Tower'], { face: 0 }),
    'K': pf([3, 3], ['Kiosk'], { face: 0 }),
    'M': pf([4, 1], ['TrailMap'], { face: 0 }),
    'U': pf([4, 5], ['PatrolHut'], { face: -R90 }),
    // ---- vehicles and machines
    'C': pf([4, 8], ['Snowcat'], { face: 0 }),
    'c': pf([8, 4], ['Snowcat'], { face: R90 }),
    'm': pf([2, 3], ['Snowmobile_A'], { flip: true, paint: SLED }),
    'g': pf([2, 2], ['SnowGun'], { rotate: 'random90' }),
    'u': pf([4, 2], ['FuelTank'], { face: 0 }),
    // ---- props
    'R': pf([3, 1], ['SkiRack_A'], { face: 0 }),
    'T': pf([2, 2], ['Table_A', 'Table_B'], { rotate: 'random90' }),
    'F': pf([3, 3], ['FirePit'], { rotate: 'random90' }),
    'd': pf([2, 2], ['Drums'], { rotate: 'random90' }),
    'k': pf([2, 2], ['Pallets'], { rotate: 'random90' }),
    'z': pf([2, 1], ['Sled'], { flip: true }),
    'o': pf([2, 1], ['Logs'], { face: Math.PI }),
    'l': { pieces: ['Lamp'], rotate: 'random90', kind: 'cover' },
    'n': { pieces: ['Signpost'], rotate: 'random90', kind: 'cover' },
    'f': { pieces: ['Fence_A', 'Fence_B', 'Fence_B'], rotate: 'run', kind: 'cover', h: 1.5 },
    'x': { pieces: ['Net_A', 'Net_B', 'Net_B'], rotate: 'run', kind: 'cover', h: 1.9 },
    // ---- trees, rocks and snow
    'p': pf([3, 3], ['Pine_A', 'Pine_B', 'Pine_C', 'Pine_D'], { rotate: 'random90' }),
    'q': pf([2, 2], ['Pine_S'], { rotate: 'random90' }),
    'r': pf([2, 2], ['Rocks_A', 'Rocks_B'], { rotate: 'random90' }),
    'D': pf([3, 2], ['Drift_A', 'Drift_B'], { flip: true }),
    'w': pf([3, 3], ['SnowPile'], { rotate: 'random90' }),
    // ---- the piste floor (no collision)
    ',': flat([2, 2], ['Groom_A', 'Groom_A', 'Groom_B', 'Groom_A', 'Groom_C']),
    '~': flat([2, 2], ['Path_A']),
    't': flat([4, 4], ['Tracks_A'])
  };

  var PIECES = WALLS.concat(['GateFrame', 'GateShutter', 'TrailWall', 'TrailWall_B', 'TrailWall_C', 'TrailEnd', 'Hatch', 'Stand', 'Lift_Rope', 'Lift_Chair', 'Far_Chair', 'Far_Tower', 'Top_Station', 'Far_Forest', 'Far_Chalets', 'Far_Peak_A', 'Far_Peak_B', 'Backdrop_Range']);
  Object.keys(SYMBOLS).forEach(function (ch) {
    var d = SYMBOLS[ch], list = d.pieces.slice();
    if (d.with) Object.keys(d.with).forEach(function (n) { list = list.concat(d.with[n]); });
    list.forEach(function (n) { if (PIECES.indexOf(n) < 0) PIECES.push(n); });
  });

  /* The snowfield (theme.terrain): level under the runs, the trodden paths and every set piece; elsewhere soft swells
     and drifted hummocks up to about a metre. The paint lays blue shade in the hollows, wind-scoured crust on the
     crests and grey slush where the groomers turn by the garage. */
  function sm(t) { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); }
  function terrainHeight(c, r, zi) {
    var n = 0.5 + 0.3 * Math.sin(c * 0.23 + r * 0.17 + zi * 1.3) + 0.2 * Math.sin(c * 0.43 - r * 0.33 + 2.1 * zi);
    var drifts = 0.35 * sm((Math.sin(c * 0.11 - r * 0.29 + zi) - 0.1) * 1.6);
    return (0.2 + 0.7 * n + drifts) * 1.05;
  }
  function terrainPaint(c, r, zi, g) {
    var h = terrainHeight(c, r, zi), v = Math.sin(c * 0.37 + r * 0.53) + Math.sin(c * 0.13 - r * 0.31 + zi);
    if (zi === 1 && c < 32 && r < 24 && v > -0.4) return ['#C9CCCB', 0.35];                // slush and grit where the groomers turn
    if (h < 0.55) return ['#C8D8EA', 0.45];                                                 // blue shade in the hollows
    if (v > 1.35) return ['#E2EAF3', 0.6];                                                  // wind-scoured crust
    if (v < -1.4) return ['#D6E2EE', 0.5];
    return null;
  }

  /* Beyond the banks (IB.Horizon): the valley floor runs on south past the village to a hamlet; the slopes rise east
     and west through spruce forest cut by pistes; to the north the mountain climbs steeply from behind the service
     yard, the chairlift's line running up it to the summit station on the ridge; snow-capped peaks and the far range
     all round in the haze. */
  var LINE = null;
  function lineOf(level) {
    var Z0 = level.zones[0], out = { x: null, z0: null, towers: [] };
    level.zones.forEach(function (Z) {
      var g = Z.grid;
      for (var r = 0; r < g.h; r++) for (var c = 0; c < g.w; c++) {
        var ch = g.at(c, r);
        if (Z === Z0 && ch === 'B' && out.x === null) { out.x = Z.ox + c + 5; out.z0 = Z.oz + r; }
        if (ch === 'Y' && g.at(c - 1, r) !== 'Y' && g.at(c, r - 1) !== 'Y') out.towers.push({ x: Z.ox + c + 1, z: Z.oz + r + 1, zone: true });
      }
    });
    out.towers.sort(function (a, b) { return b.z - a.z; });
    return out;
  }
  function hOut(x, z, d, H) {
    var n1 = H.noise(x, z, 90), n2 = H.noise(x + 300, z - 200, 30), n3 = H.noise(x - 50, z + 90, 10);
    var near = sm((d - 1) / 22) * (0.8 + 3.0 * n2 + 0.7 * n3);
    var side = Math.min(Math.abs(x - H.cx) / 60, 3);
    var mid = sm((d - 20) / 90) * (4 + 18 * n1) * (0.5 + 0.5 * Math.min(1, side));
    var north = z < H.z0 ? sm((H.z0 - z - 6) / 240) * 130 * (1 - 0.35 * sm((Math.abs(x - H.cx) - 120) / 160)) : 0;   // the ski mountain behind the yard
    var south = z > H.z1 ? -sm((z - H.z1 - 30) / 140) * 10 * (1 - Math.min(1, side)) : 0;  // the valley opening south
    var h = near + mid + north + south + sm((d - 160) / 160) * 14 * n1;
    // the ridge between the zones (the path runs through a cutting)
    for (var i = 0; i < H.rects.length; i++) {
      var R = H.rects[i];
      if (R.kind === 'trail' && R !== H.rects[H.rects.length - 1] && z > R.z0 - 2 && z < R.z1 + 2 && x > H.x0 - 6 && x < H.x1 + 6) h = Math.max(h, (5 + 3 * n2) * sm((Math.abs(x - R.x0 - 3.5) - 3) / 5));
    }
    return Math.max(-0.06, h);
  }
  // spruce forest in belts below a wavering tree line, broken by runs cut down the fall line (down the mountain to the
  // north the runs are bands across x, on the valley sides bands across z) and by clearings
  function forest(x, z, H) { return H.noise(x * 1.1 + 30, z * 1.1, 25) > 0.34; }
  function piste(x, z, H) {
    if (z < H.z0 - 10) { var u = x + 26 * Math.sin(z * 0.011); return Math.abs(((u % 96) + 96) % 96 - 48) < 8; }
    var v = z + 22 * Math.sin(x * 0.013); return Math.abs(((v % 110) + 110) % 110 - 55) < 7;
  }
  function cOut(x, z, h, slope, d, H) {
    var n = H.noise(x * 1.3, z * 1.3, 14), n2 = H.noise(x * 0.5 - 20, z * 0.5 + 40, 30), tl = 40 + 22 * H.noise(x * 0.7, z * 0.7, 80);
    if (slope > 0.55 || (slope > 0.42 && n2 > 0.62 && h > 30)) return n > 0.5 ? '#6E7A87' : '#5D6875';     // rock bands and crags on the steeps
    if (LINE && Math.abs(x - LINE.x) < 9 && z < LINE.z0) return n > 0.55 ? '#EEF3F8' : '#E3EBF3';   // the lift's cleared corridor
    if (d > 18 && h < tl && !piste(x, z, H) && forest(x, z, H)) return n > 0.5 ? '#3C5C4A' : '#30503F';   // spruce forest
    if (d > 18 && h < tl + 6 && !piste(x, z, H) && forest(x, z, H)) return '#8FA79A';                   // the forest's ragged upper edge
    if (slope > 0.32) return n > 0.5 ? '#CBD8E6' : '#BCCBDC';
    return n > 0.62 ? '#F3F7FB' : (n < 0.3 ? '#D9E4EF' : '#E7EEF6');
  }
  function buildWorld(level, api) {
    var THREE_ = (typeof window !== 'undefined' && window.THREE) || globalThis.THREE;
    LINE = lineOf(level);
    LINE.zMin = Math.min.apply(null, level.zones.map(function (Z) { return Z.oz; }));
    var keepLine = function (x, z) { return !LINE || LINE.x === null || Math.abs(x - LINE.x) > 7; };
    var Hz = IB.Horizon.build(level, api, {
      theme: IB.THEME_DEFS.skiresort, height: hOut, color: cOut, reach: 470, step: [4, 26],
      bands: [
        { pieces: ['Pine_A', 'Pine_C', 'Rocks_A', 'Pine_B', 'Pine_S', 'Pine_D', 'Pine_S', 'Pine_A', 'Rocks_B', 'Pine_C'], dist: [6, 34], every: 7, scale: [0.9, 1.4], yaw: 'random', sink: 0.1, clear: 7, keep: keepLine },
        { pieces: ['Far_Forest'], dist: [40, 130], every: 26, scale: [0.8, 1.3], yaw: 'random', sink: 0.6, clear: 26, keep: function (x, z) { var H0 = { noise: IB.Horizon.noise, z0: LINE.zMin }; return keepLine(x, z) && forest(x, z, H0) && !piste(x, z, H0); } },
        { pieces: ['Far_Chalets'], dist: [70, 120], every: 120, scale: [1.0, 1.2], sink: 0.5, sides: 'S' },
        { pieces: ['Far_Peak_A', 'Far_Peak_B', 'Far_Peak_B', 'Far_Peak_A'], dist: [230, 330], every: 190, scale: [0.9, 1.4], sink: 4, keep: keepLine },
        { pieces: ['Backdrop_Range'], dist: [480, 560], every: 520, scale: [1.3, 1.7], sink: 6 }
      ]
    });
    if (!LINE || LINE.x === null) return Hz;
    // ---- the lift line: towers between and beyond the zones, rope spans tower to tower, chairs on both lines
    var lists = {};
    function put(name, x, y, z, yaw, q, s) {
      var full = IB.themePiece(IB.THEME_DEFS.skiresort, name);
      if (!IB.Assets.geo || !IB.Assets.geo[full]) return;
      var m = new THREE_.Matrix4().compose(new THREE_.Vector3(x, y, z), q || new THREE_.Quaternion().setFromAxisAngle(new THREE_.Vector3(0, 1, 0), yaw || 0), s || new THREE_.Vector3(1, 1, 1));
      var fam = IB.Assets.family[full];
      (lists[fam] || (lists[fam] = [])).push(IB.Assets.placed(full, m));
    }
    var ROPE = 8.6, ROPE_X = 2.2, pts = [{ x: LINE.x, y: 3.3, z: LINE.z0 }], zt = LINE.towers, last = LINE.z0, i;
    var zEnd = Math.min.apply(null, level.zones.map(function (Z) { return Z.oz; })) - 300;
    for (i = 0; i < zt.length; i++) {
      // towers on the slope between the zones where the 16 m spacing falls outside them
      while (zt[i].z < last - 24) { last -= 16; if (Hz.dist(LINE.x, last) > 2.5) { var gy = Hz.height(LINE.x, last); put('Far_Tower', LINE.x, gy, last, 0); pts.push({ x: LINE.x, y: gy + ROPE, z: last }); } }
      pts.push({ x: zt[i].x, y: ROPE, z: zt[i].z }); last = zt[i].z;
    }
    for (var zz = last - 22; zz > zEnd; zz -= 22) { var ty = Hz.height(LINE.x, zz); put(Hz.dist(LINE.x, zz) < 60 ? 'Lift_Tower' : 'Far_Tower', LINE.x, ty, zz, 0); pts.push({ x: LINE.x, y: ty + ROPE, z: zz }); }
    var top = pts[pts.length - 1];
    put('Top_Station', LINE.x, Hz.height(LINE.x, top.z - 6), top.z - 6, 0);
    var fwd = new THREE_.Vector3(0, 0, -1), chairN = 0;
    for (i = 1; i < pts.length; i++) {
      var A = pts[i - 1], B = pts[i], dir = new THREE_.Vector3(B.x - A.x, B.y - A.y, B.z - A.z), L = dir.length();
      dir.normalize();
      put('Lift_Rope', A.x, A.y, A.z, 0, new THREE_.Quaternion().setFromUnitVectors(fwd, dir), new THREE_.Vector3(1, 1, L / 16));
      for (var t = 6; t < L - 3; t += 13) {
        var k = t / L, cx = A.x + (B.x - A.x) * k, cy = A.y + (B.y - A.y) * k, cz = A.z + (B.z - A.z) * k, up = chairN++ % 2;
        var near = Hz.dist(cx, cz) < 50;
        put(near ? 'Lift_Chair' : 'Far_Chair', cx + (up ? ROPE_X : -ROPE_X), cy, cz, up ? Math.PI : 0);
      }
    }
    Object.keys(lists).forEach(function (fam) {
      var mesh = new THREE_.Mesh(IB.Assets.merge(lists[fam]), IB.Assets.mat[fam]);
      mesh.userData.noShadow = true; level.root.add(mesh);
    });
    return Hz;
  }

  IB.registerTheme({
    id: 'skiresort', name: 'Ski Resort', family: 'kit-skiresort', prefix: 'KIT_SKIRESORT_',
    palette: ['#B8312B', '#F6F9FC', '#2F5E41', '#2D5FA0'],
    // a bright blue winter morning: a deep clear sky, a pale haze over the valley, a crisp high sun
    env: {
      sky: ['#3A7CCB', '#D7E5F1'], fog: { color: '#D7E5F1', near: 140, far: 1100, tierScale: true }, sun: [0.42, 0.66, 0.48], sunColor: '#FFF7EC',
      far: 1300, clouds: { y: [70, 100], count: 3, scale: [1.6, 2.6], lanes: [60, 160] }, ceiling: null
    },
    floor: { color: '#EDF2F7', trail: '#D9DEE2', outside: '#EDF2F7', lines: [] },
    terrain: { height: terrainHeight, paint: terrainPaint, flat: 'LBHYCcKMURTFmgudkzolnfxpqrDw,~', ramp: [1, 4], low: '#E6EDF5', high: '#F7FAFD', patch: '#EEF3F9', top: 1.2 },
    wall: { height: 1.2, roof: '#EEF3F8', facing: 'open', choose: chooseWall, cols: true },
    symbols: SYMBOLS,
    gate: { frame: 'GateFrame', shutter: 'GateShutter', height: 3.6, shutterHeight: 2.75 },
    // the path between the zones: a blown snow bank either side with a slatted snow fence on it, piste poles, spruces
    trail: { wall: 'TrailWall', height: 2.6, variants: ['TrailWall', 'TrailWall_B', 'TrailWall', 'TrailWall_C'], end: 'TrailEnd' },
    hatch: 'Hatch', stand: 'Stand',
    backdrop: { build: buildWorld },
    budget: { prop: 6500, landmark: 9500, total: 100000 },
    allPieces: function () { return PIECES.slice(); },
    borrowed: function () { return []; },
    levels: {
      skiresort: {
        name: 'Ski Resort',
        intro: 'Robots have taken Hochfirn on a perfect powder morning. Clear the base village round the lodge and the chairlift, then the piste service yard: the snow-cat garage\'s open bay, the groomers and the snow guns are your cover.',
        zones: [
          { map: 'skiresort_1', label: 'The base village', waves: [
            [['crawler', 24], ['gunner', 12], ['drone', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 15], ['drone', 6], ['gunner', 10], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['drone', 6], ['soldier', 8], ['blader', 6]]] },
          { map: 'skiresort_2', label: 'The piste service yard', waves: [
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
