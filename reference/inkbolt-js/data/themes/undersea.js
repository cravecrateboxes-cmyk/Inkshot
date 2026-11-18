/* Theme: Underwater City (kit-undersea, with kit-underseafar for its surroundings) -- map 63: Nerida, a made-up city on
   the floor of a sunlit shallow sea, taken by the robots. Not the deep station (dark steel, black water) or the sea
   platform: great glass domes over plazas and labs, white and teal shells, warm timber, green hydroponics, and all
   round the bright turquoise water with the sandy seabed, kelp, coral, rock arches, shoals of fish, the other domes
   of the city and the sunlight coming down in shafts. Two domes joined by glass tunnels over the seabed; the player
   travels north.
   1 The habitat dome (64 x 64): the lift spine at the middle of the plaza rising to the dome's crown (landmark: its
     planter ring and benches, the lift doors, the glazed shaft, the turning information ring, the NERIDA board),
     mosaics north and south of it, four two-storey habitat pods against the curtain with their deliveries, the cafe
     and its tables, the hydroponic garden, two aquarium columns, benches and lamps, the city map by the airlock.
   2 The research dome (64 x 64): the moon pool with its crane and the ROV hanging (landmark), the survey submersible
     on its cradle, lab benches and specimen tanks, freezers, server racks and dive lockers along the curtain.
   Built by blender/fam_kit_undersea.py and fam_kit_underseafar.py (us_world.py, us_build.py); zone layouts by
   tools/undersea_zones.py.

   Floor plan (1 cell = 1 m; prefab sizes [x, z] as modelled):
     # the dome's glass curtain (Glass_*; the water is seen through it)
     Z the lift spine [6, 6]   H habitat pod [10, 8] (its front away from the curtain; repainted)   K cafe [6, 4]
     t table [2, 2]   p hydroponic bed [4, 2]   A aquarium column [3, 3]   b bench [2, 1]   l lamp   c cargo cases [2, 2]
     n city map [2, 1]   o oxygen rack [2, 1]   W the moon pool [12, 10]   U the submersible [10, 4]   L lab bench [4, 2]
     T specimen tank [2, 2]   F freezers [3, 1]   r server racks [2, 1]   D dive lockers [3, 1] (all three against the
     curtain)   floor paint (no collision): q mosaic [4, 4]   x hatched box [3, 3]   w walkway (run)   m drain
     "@layer 0" (the floor dressing over the deck plating, walked over, no collision): j tile field [4, 4] (sea-green
     ceramic in 1 m squares, its border; diamond insets or a mosaic medallion)   g service grating [2, 2]   u rug [3, 2]
   Backdrop (backdrop.build): the seabed (IB.Horizon) rising into reef slopes, kelp, coral, rocks and arches, the
   dome crowns over the zones, the other domes and towers of the city and the tubes between them, beacons, shoals of
   fish circling, the sunlight in shafts. The tunnels between the domes are the passages' own modules. */
(function (IB) {
  'use strict';
  var R90 = Math.PI / 2, KF = 'KIT_UNDERSEAFAR_';
  function pf(size, pieces, extra) { return Object.assign({ size: size, pieces: pieces, kind: 'cover' }, extra || {}); }
  function flat(pieces, extra) { return Object.assign({ pieces: pieces, collide: false }, extra || {}); }
  function gateDist(g, c, r) {
    if (r !== 0 && r !== g.h - 1) return 99;
    var ch = r === 0 ? 'G' : 'E', a = -1, b = -1;
    for (var x = 0; x < g.w; x++) if (g.at(x, r) === ch) { if (a < 0) a = x; b = x; }
    return a < 0 ? 99 : Math.abs(c + 0.5 - (a + b + 1) / 2);
  }

  // ---------------------------------------------------------------- the glass curtain
  function chooseWall(c, r, horiz, corner, hash, grid, face) {
    if (gateDist(grid, c, r) < 2.6) return null;
    if (face === 'corner' || face === 'none') return 'Glass_Corner';
    var u = (r === 0 || r === grid.h - 1) ? c : r;
    if (u % 8 === 0) return 'Glass_Rib';
    if (u % 8 === 4) return 'Glass_Seat';
    if (u % 8 === 2 || u % 8 === 6) return 'Glass_B';
    return 'Glass_A';
  }
  var WALLS = ['Glass_A', 'Glass_B', 'Glass_Rib', 'Glass_Seat', 'Glass_Corner'];

  // ---------------------------------------------------------------- paint jobs (palette cells: fam_kit_undersea.py)
  var POD = { from: [10], to: [[10], [12], [14], [10]] };      // the pods' accent band: blue, teal, orange

  var SYMBOLS = {
    'Z': pf([6, 6], ['Landmark_Spine'], { face: 0 }),
    'H': pf([10, 8], ['Pod'], { orient: 'wall', paint: POD }),
    'K': pf([6, 4], ['Cafe'], { face: 0 }),
    't': pf([2, 2], ['Table_A'], { rotate: 'random90' }),
    'p': pf([4, 2], ['Planter'], { flip: true }),
    'A': pf([3, 3], ['Aquarium'], { face: 0 }),
    'b': pf([2, 1], ['Bench'], { flip: true }),
    'l': { pieces: ['Lamp'], rotate: 'random90', kind: 'cover' },
    'c': pf([2, 2], ['Crates'], { rotate: 'random90' }),
    'n': pf([2, 1], ['InfoBoard'], { face: 0 }),
    'o': pf([2, 1], ['O2Rack'], { flip: true }),
    'W': pf([12, 10], ['Landmark_MoonPool'], { face: 0 }),
    'U': pf([10, 4], ['Sub'], { face: 0 }),
    'L': pf([4, 2], ['LabBench'], { flip: true }),
    'T': pf([2, 2], ['Tank'], { rotate: 'random90' }),
    'F': pf([3, 1], ['Freezers'], { orient: 'wall' }),
    'r': pf([2, 1], ['Racks'], { orient: 'wall' }),
    'D': pf([3, 1], ['Lockers'], { orient: 'wall' }),
    'q': flat(['Inlay'], { size: [4, 4] }),
    'x': flat(['HatchBox'], { size: [3, 3] }),
    'w': flat(['Walkway'], { rotate: 'run' }),
    'm': flat(['Drain']),
    'j': flat(['Tiles_A', 'Tiles_A', 'Tiles_A', 'Tiles_B'], { size: [4, 4] }),
    'g': flat(['Grate'], { size: [2, 2] }),
    'u': flat(['Rug_A', 'Rug_B'], { size: [3, 2] })
  };
  var PIECES = WALLS.concat(['GateFrame', 'GateShutter', 'Tunnel_A', 'Tunnel_B', 'Tunnel_C', 'TunnelEnd', 'Hatch', 'Stand']);
  var BORROWED = ['Dome_Crown', 'Dome_Crown_B', 'Rock_Arch_A', 'Rock_Arch_B', 'Rocks_A', 'Rocks_B', 'Kelp_A', 'Kelp_B', 'Coral', 'Fish_Shoal', 'Shaft', 'Far_Dome', 'Far_Tower',
    'Far_Tube', 'Seabed_Light'].map(function (n) { return KF + n; });
  Object.keys(SYMBOLS).forEach(function (ch) {
    SYMBOLS[ch].pieces.forEach(function (n) { if (PIECES.indexOf(n) < 0) PIECES.push(n); });
  });

  // ---------------------------------------------------------------- the seabed
  function sm(t) { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); }
  /* sand round the domes in low ripples and dunes, rising into reef slopes and walls further out */
  function hOut(x, z, d, H) {
    var n1 = H.noise(x, z, 60), n2 = H.noise(x + 140, z - 90, 18);
    var rip = 0.12 * Math.sin(x * 0.9 + z * 0.35 + 3 * n2);
    return 0.2 + rip + sm((d - 3) / 25) * (0.8 + 2.4 * n2) + sm((d - 60) / 140) * (6 + 14 * n1) + sm((d - 180) / 160) * (18 + 26 * n1);
  }
  function cOut(x, z, h, slope, d, H) {
    var n = H.noise(x * 1.3, z * 1.3, 12), m = H.noise(x * 0.6 + 50, z * 0.6, 40);
    if (slope > 0.45) return n > 0.5 ? '#6C8088' : '#5A6E77';                               // reef rock on the steeps
    if (m > 0.64 && d > 8) return n > 0.5 ? '#6E9B4C' : '#5F8C42';                            // seagrass meadows
    if (Math.sin(x * 0.7 + z * 0.3 + n * 3) > 0.75) return '#E6D8AE';                         // sunlit ripple crests
    return n > 0.62 ? '#D9C89C' : (n < 0.3 ? '#C4B387' : '#D0BF92');
  }
  function buildWorld(level, api) {
    var THREE_ = (typeof window !== 'undefined' && window.THREE) || globalThis.THREE, HZ = IB.Horizon, TH = IB.THEME_DEFS.undersea;
    var Z1 = level.zones[0];
    var Hz = HZ.build(level, api, {
      theme: TH, height: hOut, color: cOut, reach: 500, step: [4, 26],
      bands: [
        { pieces: [KF + 'Kelp_A', KF + 'Coral', KF + 'Rocks_A', KF + 'Kelp_B', KF + 'Coral', KF + 'Kelp_A', KF + 'Rocks_B'], dist: [4, 22], every: 6, scale: [0.8, 1.3], yaw: 'random', sink: 0.2, clear: 4 },
        { pieces: [KF + 'Seabed_Light'], dist: [9, 11], every: 26, scale: [1.0, 1.0], sink: 0.3, clear: 8 },
        { pieces: [KF + 'Kelp_B', KF + 'Kelp_A', KF + 'Rocks_B', KF + 'Kelp_A'], dist: [26, 70], every: 9, scale: [1.0, 1.6], yaw: 'random', sink: 0.3, clear: 20 },
        { pieces: [KF + 'Rock_Arch_A', KF + 'Rock_Arch_B'], dist: [36, 80], every: 70, scale: [1.0, 1.4], yaw: 'random', sink: 1.0, clear: 30 },
        { pieces: [KF + 'Far_Dome', KF + 'Far_Tower', KF + 'Far_Dome'], dist: [110, 170], every: 110, scale: [0.9, 1.3], yaw: 'random', sink: 1.5, clear: 90 },
        { pieces: [KF + 'Far_Tube'], dist: [80, 100], every: 150, scale: [1.0, 1.0], sink: 0.5, clear: 70 }
      ]
    });
    var lists = {}, spin = [];
    function put(full, x, y, z, yaw, s) {
      if (!IB.Assets.geo || !IB.Assets.geo[full]) return;
      var m = new THREE_.Matrix4().compose(new THREE_.Vector3(x, y, z), new THREE_.Quaternion().setFromAxisAngle(new THREE_.Vector3(0, 1, 0), yaw || 0), new THREE_.Vector3(s || 1, s || 1, s || 1));
      var fam = IB.Assets.family[full];
      (lists[fam] || (lists[fam] = [])).push(IB.Assets.placed(full, m));
    }
    function gy(x, z) { return Hz && Hz.height ? Hz.height(x, z) : 0; }
    // the dome crowns over the zones (their lunettes start on the curtain's ring beam)
    level.zones.forEach(function (Z, i) { put(KF + (i ? 'Dome_Crown_B' : 'Dome_Crown'), Z.ox + Z.w / 2, 0, Z.oz + Z.h / 2, 0); });   // the spine only in the first
    // the sunlight in shafts (additive, one mesh): over and round the domes
    var shafts = [], k;
    for (k = 0; k < 10; k++) {   // outside the domes only (the crowns' glass would light up in them)
      var a = k * 2.4, r = 52 + (k % 5) * 14, Zs = level.zones[k % level.zones.length];
      shafts.push([Zs.ox + Zs.w / 2 + Math.cos(a) * r, gy(Zs.ox + Zs.w / 2 + Math.cos(a) * r, Zs.oz + Zs.h / 2 + Math.sin(a) * r) - 0.5, Zs.oz + Zs.h / 2 + Math.sin(a) * r, a]);
    }
    var sh = KF + 'Shaft';
    if (IB.Assets.geo && IB.Assets.geo[sh] && THREE_.MeshBasicMaterial) {
      var sl = shafts.map(function (p) { return IB.Assets.placed(sh, new THREE_.Matrix4().compose(new THREE_.Vector3(p[0], p[1], p[2]), new THREE_.Quaternion().setFromAxisAngle(new THREE_.Vector3(0, 1, 0), p[3]), new THREE_.Vector3(1, 1, 1))); });
      var sbase = IB.Assets.mat && IB.Assets.mat[IB.Assets.family[sh]];
      // soft: a faint additive veil, no fog (fog on an additive mesh adds the fog colour itself and turns every ribbon
      // into a hard bright bar), each ribbon drawn once
      var smat = new THREE_.MeshBasicMaterial({ map: sbase && sbase.map, transparent: true, opacity: 0.35, blending: THREE_.AdditiveBlending, depthWrite: false, fog: false });
      var smesh = new THREE_.Mesh(IB.Assets.merge(sl), smat);
      smesh.userData.noShadow = true; level.root.add(smesh);
    } else if (IB.Assets.geo && IB.Assets.geo[sh]) shafts.forEach(function (p) { put(sh, p[0], p[1], p[2], p[3]); });
    // shoals of fish circling over the seabed (each its own mesh, turned about its pivot)
    var F = KF + 'Fish_Shoal';
    if (IB.Assets.geo && IB.Assets.geo[F] && THREE_.Group) {
      [[-1, 0.6, 46, 6], [1, 0.4, 52, 9], [-1, 0.8, 38, 4], [1, 0.5, 70, 12], [-1, 0.3, 60, 7], [1, 0.7, 44, 14]].forEach(function (q, i) {
        var Zq = level.zones[i % level.zones.length], grp = new THREE_.Group(), m = new THREE_.Mesh(IB.Assets.get(F), IB.Assets.material(F));
        grp.position.set(Zq.ox + Zq.w / 2, q[3], Zq.oz + Zq.h / 2); m.position.set(q[2], 0, 0); m.rotation.y = q[0] > 0 ? 0 : Math.PI;
        m.userData.noShadow = true; grp.add(m); level.root.add(grp); spin.push({ g: grp, w: q[0] * q[1] * 0.12, ph: i });
      });
    }
    Object.keys(lists).forEach(function (fam) {
      var mesh = new THREE_.Mesh(IB.Assets.merge(lists[fam]), IB.Assets.mat[fam]);
      mesh.userData.noShadow = true; level.root.add(mesh);
    });
    api.tick(function (dt, t) {
      for (var i = 0; i < spin.length; i++) { var S = spin[i]; S.g.rotation.y += (dt || 0.016) * S.w; S.g.position.y += Math.sin((t || 0) * 0.4 + S.ph) * 0.004; }
    });
    return Hz;
  }

  IB.registerTheme({
    id: 'undersea', name: 'Underwater City', family: 'kit-undersea', prefix: 'KIT_UNDERSEA_', families: ['kit-underseafar'],
    palette: ['#E9EFF0', '#2BA79E', '#2F7FA6', '#DCCB9E'],
    // a sunlit shallow sea: clear blue-green water overhead deepening to teal round the horizon, the light from above
    env: {
      sky: ['#56AFC0', '#1C6A80'], fog: { color: '#237C90', near: 30, far: 260, tierScale: true }, sun: [0.22, 0.94, 0.26], sunColor: '#D2F2F8',
      far: 420, clouds: false, ceiling: null
    },
    // the domes' deck plating (2 x 1 m plates in two tones, their seams); the tile fields, gratings and rugs lie on it
    // ("@layer 0"); the passages' teal-grey deck
    floor: {
      color: '#7C9196', trail: '#7F969B', outside: '#D0BF92', checker: { every: 2, color: '#86999C' },
      lines: [{ dir: 'x', every: 1, width: 0.02, color: '#63777C', y: 0.008 }, { dir: 'z', every: 2, width: 0.03, color: '#5D7176', y: 0.0105 }],
      trailLines: [{ dir: 'x', every: 1, width: 0.03, color: '#62767B', y: 0.009 }]
    },
    wall: { height: 9.0, roof: '#E9EFF0', facing: 'open', choose: chooseWall, cols: true },
    symbols: SYMBOLS,
    gate: { frame: 'GateFrame', shutter: 'GateShutter', height: 3.4, shutterHeight: 3.36 },
    // the glass tunnels over the seabed between the domes and on to the exit airlock
    trail: { wall: 'Tunnel_A', variants: ['Tunnel_A', 'Tunnel_B', 'Tunnel_A', 'Tunnel_C', 'Tunnel_A'], height: 4.0, end: 'TunnelEnd' },
    hatch: 'Hatch', stand: 'Stand',
    backdrop: { build: buildWorld },
    budget: { prop: 6500, landmark: 9500, total: 90000 },
    allPieces: function () { return PIECES.slice(); },
    borrowed: function () { return BORROWED.slice(); },
    levels: {
      undersea: {
        name: 'Underwater City',
        intro: 'Robots have taken Nerida, the city under the sea. Clear the habitat dome (the pods, the garden and the spine are your cover), then take the research dome.',
        zones: [
          { map: 'undersea_1', label: 'The habitat dome', waves: [
            [['crawler', 24], ['gunner', 12], ['drone', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 15], ['drone', 6], ['gunner', 10], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['drone', 6], ['soldier', 8], ['blader', 6]]] },
          { map: 'undersea_2', label: 'The research dome', floor: { color: '#7A8C90', checker: { every: 2, color: '#83959A' }, lines: [{ dir: 'x', every: 1, width: 0.02, color: '#61737A', y: 0.008 }, { dir: 'z', every: 2, width: 0.03, color: '#5B6D72', y: 0.0105 }] },
            waves: [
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
