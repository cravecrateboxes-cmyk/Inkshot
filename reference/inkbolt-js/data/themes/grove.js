/* Theme: Redwood Hollow (kit-grove) -- an old-growth redwood forest on rolling ground, with a walkway level 9 m up.
   Rolling mounds and diagonal ridges (theme.terrain: a heightfield the player, robots, bullets, pickups and props all
   follow; terrain.paint tints the ground: dirt trails, wet mud along the creek, needle duff under the giants), mossy
   cliffs and root-bound earth faces for walls, and climbable redwoods ('Z', 8 x 8) whose railed staircase wraps three sides of
   the trunk (0.375 m rises, collision kind 'step') up to a plank platform at 9 m. Plank bridges ('=' in the zone
   file's "@layer 9" grid) on trestle piers join the platforms; the platform rails are layer-9 pieces too, so a bridge
   can land on any side but the stairwell's. Robots climb the stairs: the nav grid holds every walkable surface
   (ground, treads, platforms, bridges) and the flow field leads them up to a player in the trees.
   Built by blender/fam_kit_grove.py; zone layouts by tools/grove_zones.py (src/data/zones/grove_*.txt).
   An open forest, not a walled hollow: the ring wears a low root-bound earth bank (Bank_<a><b>, IB.Horizon.edge:
   1.35 - 2.6 m faces, 4 m by the gates) that you see over; behind it the forest floor climbs away among giant trunks
   and ferns, the redwoods recede in layers onto forested hills, and gaps in them open onto far blue hills in the haze
   (IB.Horizon, src/data/themes.js); a ridge with the trail cut through it stands between the zones. The ring collides
   to 1.2 m, each bank face to its own height (wall.cols), and movement-only bounds keep everyone in above, up on the
   walkways too. Warm light shafts slant down through the canopy in the hollows (additive, unlit, merged per zone).

   Symbols: Z climbable redwood [8,8]  Y giant redwood [4,4]  y young redwood  x snag [2,2]  u stump [2,2]
            L fallen giant [6,2]  l log [3,1]  R boulder [2,2]  r rock  b shrub / huckleberry  n fern  v oxalis
            m mushrooms  w trilliums  p pebbles  e sedge  k creek  W pond [5,5]  C ranger station [7,6]  T tent [3,3]
            F campfire [3,3]  d woodpile [2,1]  i signpost  j lantern  c crate  q barrel  J bridge pier [1,2]
            : dirt trail (ground paint only)   layer 9: = bridge  ^ _ [ ] rail (N S W E edge)  1 2 3 4 rail corner */
(function (IB) {
  'use strict';
  function hgt(c, r, zi) {
    var k = zi * 1.7;
    var mounds = 1.2 * Math.sin(0.19 * c + 1.3 + k) * Math.sin(0.17 * r + 0.6 + k) + 0.6 * Math.sin(0.41 * c - 0.27 * r + k);
    var band = ((r + 0.35 * c + 7 * zi) % 18 + 18) % 18, ridge = 1.8 * Math.max(0, 1 - Math.abs(band - 9) / 3.8);
    return Math.max(0, 0.74 * (1.0 + mounds + ridge));   // slopes stay under the robots' 0.4 m step per nav cell
  }
  // ground tint per terrain vertex (c, r): the four cells around it
  function paint(c, r, zi, g) {
    var trail = 0, water = 0, tree = 0, wet = 0, dc, dr, ch;
    for (dr = -1; dr <= 0; dr++) for (dc = -1; dc <= 0; dc++) {
      ch = g.at(c + dc, r + dr);
      if (ch === ':') trail++; else if (ch === 'k' || ch === 'W') water++; else if ('ZYxu'.indexOf(ch) >= 0) tree++;
    }
    if (water) return ['#5B4733', 0.9];
    for (dr = -3; dr <= 2; dr++) for (dc = -3; dc <= 2; dc++) { ch = g.at(c + dc, r + dr); if (ch === 'k' || ch === 'W') wet++; }
    if (trail) return ['#A9825A', 0.3 + 0.16 * trail];
    if (wet) return ['#4F8A36', Math.min(0.7, 0.12 * wet)];
    if (tree) return ['#8B5E3A', 0.5 + 0.1 * tree];
    var m = Math.sin(c * 0.31 + r * 0.17 + zi * 2.1) + Math.sin(c * 0.13 - r * 0.29 + 2.0) + 0.5 * Math.sin(c * 0.71 + r * 0.53);
    if (m > 0.8) return ['#7DBE4A', Math.min(0.65, (m - 0.8) * 1.3)];      // oxalis carpets
    if (m < -0.9) return ['#7A5636', Math.min(0.6, (-0.9 - m) * 1.1)];     // dark needle duff
    return null;
  }
  // ---------------------------------------------------------------- zone edge: the low forest bank (IB.Horizon.edge)
  var chooseWall = IB.Horizon.edge({ prefix: 'Bank_', corner: 'Bank_Corner', max: 2, gate: 3, seed: 2 });

  // ---------------------------------------------------------------- forest outside the walls (zones.js backdrop.build)
  var SUN = [0.5, 0.82, 0.3];
  function sm(t) { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); }
  function buildForest(level, api) {
    var THREE = (typeof window !== 'undefined' && window.THREE) || globalThis.THREE;
    var zones = level.zones, theme = level.theme, hash = api.hash, _up = new THREE.Vector3(0, 1, 0);
    // beyond the bank: the forest floor climbs away among giant trunks and ferns, redwoods recede onto forested hills,
    // clearings in them open onto far hills in the haze; a ridge with the trail cut through it between the zones
    function clearing(x, z, H) { return H.noise(x + 77, z - 41, 46) < 0.42; }
    IB.Horizon.build(level, api, {
      theme: theme, reach: 320, step: [3, 22], tile: 60,
      height: function (x, z, d, H) {
        var n1 = H.noise(x, z, 85), n2 = H.noise(x + 140, z - 60, 22), n3 = H.noise(x - 30, z + 50, 7);
        var h = sm((d - 1) / 16) * (1.8 + 3.5 * n2 + 0.6 * n3) + sm((d - 22) / 80) * (6 + 28 * n1) + sm((d - 140) / 120) * (30 + 55 * n1);
        h *= 1 - 0.35 * sm((0.48 - H.noise(x + 77, z - 41, 46)) / 0.1) * sm((d - 30) / 25);   // valleys between the hills: the far hills show through them
        return Math.max(h, H.ridge(x, z, 8 + 5 * n2, 4));
      },
      color: function (x, z, h, slope, d, H) {
        var n = H.noise(x * 1.3, z * 1.3, 11);
        if (slope > 0.6) return n > 0.5 ? '#6A4630' : '#5C4532';                        // earth banks
        if (d < 40) return n > 0.6 ? '#7DBE4A' : (n < 0.3 ? '#7A5636' : (n < 0.45 ? '#94643E' : '#62803A'));   // ferns, duff, oxalis
        return n > 0.5 ? '#3F6449' : '#4C7352';                                           // forested hills
      },
      scatter: [
        { pieces: ['Fern_A', 'Fern_B', 'Shrub_A', 'Fern_C', 'Huckleberry'], every: 4, d: [2.2, 14], scale: [0.9, 1.35], chance: 0.3, sink: 0.1 },
        { pieces: ['Backdrop_Trunk_A', 'Backdrop_Trunk_B', 'Backdrop_Trunk_C'], every: 9, d: [4, 30], scale: [0.8, 1.25], chance: 0.62, sink: 0.4, foot: 2.2,
          keep: function (x, z, d) { return d < 13 || !clearing(x, z, { noise: IB.Horizon.noise }); } },
        { pieces: ['Redwood_Far_A', 'Redwood_Far_B', 'Backdrop_Trunk_C'], every: 11, d: [28, 140], scale: [0.85, 1.3], chance: 0.7, sink: 0.6,
          keep: function (x, z) { return !clearing(x, z, { noise: IB.Horizon.noise }); } },
        { pieces: ['Redwood_Far_A', 'Redwood_Far_B'], every: 20, d: [140, 300], scale: [1.2, 1.7], chance: 0.6, sink: 1.0,
          keep: function (x, z) { return !clearing(x, z, { noise: IB.Horizon.noise }); } }
      ]
    });
    // light shafts: crossed quads slanting toward the sun, warm and additive, brightest a few metres up
    var mat = new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false });
    var sv = new THREE.Vector3(SUN[0], SUN[1], SUN[2]).normalize(), u1 = new THREE.Vector3().crossVectors(sv, _up).normalize(), u2 = new THREE.Vector3().crossVectors(sv, u1).normalize();
    var PROF = [[0, 0.0], [0.07, 0.06], [0.4, 0.045], [1, 0.0]];   // (fraction of length, intensity); soft (owner: one glaring beam)
    zones.forEach(function (Z, zi) {
      var pos = [], cols = [], idx = [], n = 0, L = 42;
      for (var tries = 0; tries < 60 && n < 7; tries++) {
        var c = 4 + Math.floor(hash(zi * 31 + tries, 41) * (Z.w - 8)), r = 4 + Math.floor(hash(zi * 31 + tries, 43) * (Z.h - 8));
        if ('.:nvwpe'.indexOf(Z.grid.at(c, r)) < 0) continue;
        n++;
        var x = Z.ox + c + 0.5, z = Z.oz + r + 0.5, y = level.world.groundAt(x, z), w = 1.6 + hash(zi, tries) * 2.2;
        [u1, u2].forEach(function (u) {
          var base = pos.length / 3;
          PROF.forEach(function (P) {
            var t = P[0] * L, wi = w * (0.8 + 0.5 * P[0]), I = P[1];
            for (var sgn = -1; sgn <= 1; sgn += 2) {
              pos.push(x + sv.x * t + u.x * wi * sgn / 2, y + sv.y * t + u.y * wi * sgn / 2, z + sv.z * t + u.z * wi * sgn / 2);
              cols.push(1.0 * I, 0.93 * I, 0.62 * I);
            }
          });
          for (var q = 0; q < PROF.length - 1; q++) { var a = base + q * 2; idx.push(a, a + 1, a + 3, a, a + 3, a + 2); }
        });
      }
      if (!n) return;
      var g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      g.setAttribute('color', new THREE.Float32BufferAttribute(cols, 3));
      g.setIndex(idx);
      var mesh = new THREE.Mesh(g, mat);
      mesh.renderOrder = 5; mesh.frustumCulled = false;
      Z.group.add(mesh);
    });
    api.tick(function (dt, t) { var v = 0.85 + 0.15 * Math.sin(t * 0.45); mat.color.setRGB(v, v, v); });
  }

  var R90 = Math.PI / 2;
  var PIECES = ['Landmark_Redwood_A', 'Landmark_Redwood_B', 'Landmark_Giant_A', 'Landmark_Giant_B', 'Redwood_Young_A', 'Redwood_Young_B',
    'Redwood_Young_C', 'Snag', 'Stump', 'Log_Big', 'Log_Small', 'Rock_A', 'Rock_B', 'Boulder_A', 'Boulder_B', 'Pebbles', 'Fern_A', 'Fern_B',
    'Fern_C', 'Shrub_A', 'Shrub_B', 'Huckleberry', 'Clover_A', 'Clover_B', 'Mushrooms_A', 'Mushrooms_B', 'Trillium', 'Sedge', 'Creek_A',
    'Creek_B', 'Creek_C', 'Pond', 'Landmark_Cabin', 'Tent', 'Campfire', 'Woodpile', 'Signpost', 'Lantern', 'Crate', 'Barrel', 'Bridge',
    'Rail', 'Rail_Corner', 'Pier', 'GateFrame', 'GateShutter', 'TrailWall', 'TrailWall_B', 'TrailWall_C', 'Hatch', 'Backdrop_Trunk_A',
    'Backdrop_Trunk_B', 'Backdrop_Trunk_C', 'Redwood_Far_A', 'Redwood_Far_B'].concat(chooseWall.pieces());

  IB.registerTheme({
    id: 'grove', name: 'Redwood Hollow', family: 'kit-grove', prefix: 'KIT_GROVE_',
    palette: ['#9C4A2B', '#2E7840', '#E3A645', '#7ECB58'],
    env: { sky: ['#86C0E0', '#DEE5C8'], fog: { color: '#DEE5C8', near: 34, far: 200, tierScale: true }, sun: SUN, clouds: true, ceiling: null, far: 500 },
    floor: { color: '#72923F', trail: '#A9825A', outside: '#62803A' },
    terrain: { height: hgt, paint: paint, flat: 'ZWkCTFJ', ramp: [1, 5], low: '#6F8F3C', high: '#A4BA5A', patch: '#9A7347', top: 3 },
    wall: { height: 1.2, roof: '#5E8A3A', facing: 'open', choose: chooseWall, cols: true },
    symbols: {
      'Z': { size: [8, 8], pieces: ['Landmark_Redwood_A', 'Landmark_Redwood_B'], face: 0, kind: 'step' },
      'Y': { size: [4, 4], pieces: ['Landmark_Giant_A', 'Landmark_Giant_B'], flip: true, kind: 'cover' },
      'y': { pieces: ['Redwood_Young_A', 'Redwood_Young_B', 'Redwood_Young_C'], rotate: 'random90', sink: true, kind: 'cover' },
      'x': { size: [2, 2], pieces: ['Snag'], flip: true, kind: 'cover' },
      'u': { size: [2, 2], pieces: ['Stump'], flip: true, kind: 'cover' },
      'L': { size: [6, 2], pieces: ['Log_Big'], flip: true, kind: 'cover' },
      'l': { size: [3, 1], pieces: ['Log_Small'], flip: true, kind: 'cover' },
      'R': { size: [2, 2], pieces: ['Boulder_A', 'Boulder_B'], flip: true, kind: 'cover' },
      'r': { pieces: ['Rock_A', 'Rock_B'], rotate: 'random90', sink: true, kind: 'cover' },
      'b': { pieces: ['Shrub_A', 'Shrub_B', 'Huckleberry'], rotate: 'random90', sink: true, kind: 'cover' },
      'n': { pieces: ['Fern_A', 'Fern_B', 'Fern_C'], rotate: 'random90', sink: true, collide: false },
      'v': { pieces: ['Clover_A', 'Clover_B'], rotate: 'random90', sink: true, collide: false },
      'm': { pieces: ['Mushrooms_A', 'Mushrooms_B'], rotate: 'random90', sink: true, collide: false },
      'w': { pieces: ['Trillium'], rotate: 'random90', sink: true, collide: false },
      'p': { pieces: ['Pebbles'], rotate: 'random90', sink: true, collide: false },
      'e': { pieces: ['Sedge'], rotate: 'random90', sink: true, collide: false },
      'k': { pieces: ['Creek_A', 'Creek_A', 'Creek_B', 'Creek_C'], rotate: 'random90', collide: false },
      'W': { size: [5, 5], pieces: ['Pond'], flip: true, collide: false },
      'C': { size: [7, 6], pieces: ['Landmark_Cabin'], kind: 'cover' },
      'T': { size: [3, 3], pieces: ['Tent'], flip: true, kind: 'cover' },
      'F': { size: [3, 3], pieces: ['Campfire'], kind: 'cover' },
      'd': { size: [2, 1], pieces: ['Woodpile'], flip: true, kind: 'cover' },
      'i': { pieces: ['Signpost'], rotate: 'random90', sink: true, kind: 'cover' },
      'j': { pieces: ['Lantern'], rotate: 'random90', sink: true, kind: 'cover' },
      'c': { pieces: ['Crate'], rotate: 'random90', sink: true, kind: 'cover' },
      'q': { pieces: ['Barrel'], rotate: 'random90', sink: true, kind: 'cover' },
      'J': { size: [1, 2], pieces: ['Pier'], kind: 'cover' },
      '=': { pieces: ['Bridge'], rotate: 'edge', kind: 'deck' },
      '^': { pieces: ['Rail'], rotate: 0, kind: 'cover' },
      '_': { pieces: ['Rail'], rotate: Math.PI, kind: 'cover' },
      '[': { pieces: ['Rail'], rotate: R90, kind: 'cover' },
      ']': { pieces: ['Rail'], rotate: -R90, kind: 'cover' },
      '1': { pieces: ['Rail_Corner'], rotate: 0, kind: 'cover' },
      '2': { pieces: ['Rail_Corner'], rotate: -R90, kind: 'cover' },
      '3': { pieces: ['Rail_Corner'], rotate: Math.PI, kind: 'cover' },
      '4': { pieces: ['Rail_Corner'], rotate: R90, kind: 'cover' }
    },
    gate: { frame: 'GateFrame', shutter: 'GateShutter', height: 3.5, shutterHeight: 3.05 },
    trail: { wall: 'TrailWall', variants: ['TrailWall_B', 'TrailWall_C'], height: 2.6 },
    hatch: 'Hatch', stand: 'Crate',
    backdrop: { build: buildForest },
    budget: { prop: 2500, landmark: 8000, total: 60000 },
    allPieces: function () { return PIECES; },
    levels: {
      grove: {
        name: 'Redwood Hollow',
        intro: 'Climb the stairs up the giant redwoods and hold the walkways. The robots will climb after you.',
        zones: [
          { map: 'grove_1', waves: [[['crawler', 20], ['gunner', 5]], [['crawler', 5], ['bomber', 4], ['gunner', 4], ['blader', 6]], [['crawler', 4], ['drone', 5], ['gunner', 4], ['soldier', 6]], [['crawler', 4], ['bomber', 4], ['gunner', 5], ['soldier', 7]]] },
          { map: 'grove_2', waves: [[['crawler', 20], ['gunner', 5], ['drone', 3]], [['crawler', 5], ['bomber', 5], ['gunner', 5], ['blader', 7]], [['crawler', 5], ['drone', 5], ['gunner', 5], ['soldier', 6]], [['crawler', 4], ['bomber', 4], ['gunner', 5], ['blader', 6]]] },
          { map: 'grove_3', waves: [[['crawler', 20], ['gunner', 8]], [['crawler', 5], ['bomber', 5], ['drone', 5], ['soldier', 7]], [['crawler', 7], ['gunner', 7], ['drone', 5], ['blader', 6]], [['crawler', 8], ['gunner', 8], ['bomber', 7], ['drone', 4], ['soldier', 12]]] }
        ]
      }
    }
  });
})(typeof window !== 'undefined' ? (window.IB = window.IB || {}) : (globalThis.IB = globalThis.IB || {}));
