/* Theme: Volcano Forge (kit-volcanoforge) -- map 58: a robot smelter built on the floor of a live volcano's caldera.
   Not a factory hall (that is the foundry): raw volcanic ground under a hazy afternoon sky, warm and bright through the ash plume. The
   ground between the set pieces heaves in tumuli and pressure ridges (theme.terrain: players, robots, bullets and
   props follow it). The edge is no wall: banks of broken lava rock and basalt with jagged spires, low enough to look
   over (IB.Horizon.edge), and past them the lava field goes on, the lava river flows in its trough along the east, steam
   vents smoke on the field and the ground climbs west and north into the volcano's flank to the crater rim and the
   eruption plume (IB.Horizon.build). Lava runs in kerbed channels behind yellow guard rails. Two zones:
   1 The lava fields (72 x 64 m): the cinder cone (landmark: its crater glowing, the lava breaking out of its east
     flank into the channel; the robots' tapping deck on its south flank, stairs from the west, walkable at 2.8 m),
     the channel running east across the zone to the sluice (three steel footbridges, a shield-and-crate fire
     position at each end; open ground round both ends of the channel). The ore camp in the north-east (the core
     drill, the ore heap, tubs on their track, stores behind heat shields), the fumarole field in the south-west
     (column stands, bombs, sulfur vents, a crusted pool), the heat pipe and the second track in the south-east.
   2 The casting floor (72 x 62 m): the smelter (landmark: a blast-furnace shaft on a firebrick hearth, bustle pipe
     and tuyeres, gas uptakes and the downcomer, the skip incline, the runner pouring into the ladle; the cast-house
     deck at 2.8 m on its east side with the pulpit and a tapping arm, stairs from the south; the lava channel from
     the spring in the west feeding its heat jacket, one footbridge, the ore conveyor to the skip). The casting cell
     east of it (two mold lines tended by robot arms, their console, ingots at the line ends), the ladle yard in the
     south-west, the stores against an outcrop in the south-east.
   The molten surfaces are glow companions (drawn unlit: no floor is overexposed); the lava cells carry a small emit
   weight so the light round them warms evenly. The lava is never walkable: every channel, pool and spring carries a
   box to its guard-rail height, the river lies past the boundary.
   The floor between the set pieces carries its own ground in drifts (black cinder spreads, crust broken into plates,
   scoria, small steaming vents; groundDress below). Built by blender/fam_kit_volcanoforge.py (vfg_rock.py,
   vfg_works.py, vfg_world.py on nm_kit.py / nm58_kit.py) and fam_kit_volcanofar.py (the bank's look-alikes, the
   silhouettes past the edge, the floor's ground); zone layouts by tools/volcanoforge_zones.py.

   Floor plan (1 cell = 1 m; prefab sizes [x, z] as modelled):
     # boundary: Rim_<a><b> lava-rock banks (levels 0 - 3 at the module's two edges), Rim_Corner<L> at the corners
     C the cinder cone [12, 9] (landmark, zone 1; the channel leaves its east side on its rows 3-5)
     M the smelter [16, 12] (landmark, zone 2; the channel enters its west side on its rows 5-7)
     L lava channel [4, 3] (east-west)   B footbridge over the channel [4, 7] (the channel on its rows 2-4)
     U sluice (the channel's east end) [4, 3]   V spring (the channel's west start) [4, 5] (the channel on its rows 1-3)
     O crusted lava pool [4, 4]   K lava-rock outcrop [2, 2]   r volcanic bomb   f fumarole [2, 2]
     H ore heap with its skip [3, 3]   c ore tub [1, 2] on = track (runs)   T core drill [3, 3]
     W wall of stacked pig iron [3, 1]   w the same along z   u crucible stand [2, 2]   m pipe manifold [3, 1]   j the same
     along z   k quench tank [2, 2]   e cooled pahoehoe plates let into the ground [4, 4] (walked over)
     x crates [2, 2]   d drums [2, 2]   y sensor mast   - heat pipe (runs)
     D casting molds [6, 2]   I ingot stack [2, 2]   Q ladle car [3, 3]   p slag pot [2, 2]   A robot arm [2, 2]
     z conveyor (runs)   n console [3, 1]   N console facing north   R parts rack [3, 1] */
(function (IB) {
  'use strict';

  /* The edge (IB.Horizon.edge): the ring cells wear banks of broken lava rock and basalt (Rim_<a><b>, levels 0 rubble
     bank .. 2 bluff, 3 the crag by a gate portal; jagged spires on some of them) worked out per grid line along each
     side, so the bank runs on without a seam. The ring collides to 1.2 m (wall.height), each bank's face to its own
     height (wall.cols); zones.js keeps everyone in above that with movement-only bounds, so the player looks out over
     the edge at the lava field, the river, the steam vents and the volcano's flank. */
  function hv(a, b) { var h = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return h - Math.floor(h); }
  /* the bank's look-alikes (same levels, the bank's features): _B broken blocks on the ledge, scoria, a glowing crack;
     _C a cooled lava flow poured over the lip; _D a crag on the skyline and a steaming fumarole. On every other cell
     along a side at most, so no feature ever repeats metre by metre. */
  var RIM_V = ['_B', '_C', '_D'], KF = 'KIT_VOLCANOFAR_';
  var chooseWall = IB.Horizon.edge({ prefix: 'Rim_', corner: 'Rim_Corner', max: 2, seed: 3, variant: function (name, c, r, a, b, face) {
    var i = face === 'S' || face === 'N' ? c : r, h = hv(c * 3 + 1, r * 5 + 2);
    if (i % 2) return name;
    return h < 0.3 ? name : KF + name + (h < 0.56 ? '_B' : h < 0.78 ? '_C' : '_D');
  } });
  // the heaved lava ground between the set pieces: rolling tumuli and pressure ridges (slopes under the robots' step)
  function hgt(c, r, zi) {
    var k = zi * 2.3 + 0.7;
    var mounds = 1.0 * Math.sin(0.21 * c + 0.9 + k) * Math.sin(0.19 * r + 0.4 + k) + 0.45 * Math.sin(0.43 * c - 0.29 * r + k);
    var band = ((0.6 * c - r + 11 * zi) % 22 + 22) % 22, ridge = 1.3 * Math.max(0, 1 - Math.abs(band - 11) / 5);
    return Math.max(0, 0.62 * (0.6 + mounds + ridge));
  }
  // ground tint: dark crust near the lava; over the ash, drifts of black cinder, rust-red scoria and pale ash at two
  // scales (the big fields and the patches inside them), so no stretch of the floor is one plain brown
  function paint(c, r, zi, g) {
    for (var dr = -2; dr <= 1; dr++) for (var dc = -2; dc <= 1; dc++) if ('LBUVOC'.indexOf(g.at(c + dc, r + dr)) >= 0) return ['#3E3534', 0.55];
    var m = Math.sin(c * 0.29 + r * 0.17 + zi * 1.9) + Math.sin(c * 0.11 - r * 0.31 + 2.0);
    var s = Math.sin(c * 0.71 + r * 0.43 + zi) * Math.cos(r * 0.67 - c * 0.29 + 1.3) + 0.35 * Math.sin(c * 1.37 - r * 1.11);
    if (m > 1.0) return ['#7A4A3C', Math.min(0.55, (m - 1.0) * 1.2 + 0.1)];
    if (m < -1.1) return ['#3F393B', Math.min(0.6, (-1.1 - m) + 0.15)];
    if (s > 0.62) return ['#4A4142', Math.min(0.5, (s - 0.62) * 1.6 + 0.15)];
    if (s < -0.7) return ['#A0948A', Math.min(0.4, (-0.7 - s) * 1.4 + 0.1)];
    if (m > 0.55 && s > 0.2) return ['#6A4236', 0.3];
    return null;
  }
  /* only the zones the player can see are drawn (zones.js keeps the current zone and both neighbours drawn; their
     merged meshes and shadows then cost triangles while hidden behind the cliffs): a zone shows while the player
     stands in it, or within 26 m of it and looking its way (never behind the player). Run every frame from the
     backdrop's tick; the outside ground plane is drawn here as zones.js draws it for themes without a build. */
  function soloZones(level) {
    var G = IB.Game;
    if (!G || G.level !== level || !G.player) return;
    var p = G.player, fz = -Math.cos(p.yaw || 0), Zs = level.zones;
    for (var i = 0; i < Zs.length; i++) {
      var z = Zs[i], top = z.oz, bot = z.oz + z.h, d, vis;
      if (p.z >= top && p.z <= bot) vis = true;
      else if (p.z < top) { d = top - p.z; vis = d < 26 && fz > -0.2; }
      else { d = p.z - bot; vis = d < 26 && fz < 0.2; }
      z.group.visible = vis;
    }
  }
  /* Beyond the edge (IB.Horizon): the lava field goes on in pressure ridges and tumuli of crust and cinder; past the
     east edge the lava river flows in its trough between crusted banks; to the west and north the ground climbs into
     the volcano's flank (ash slopes over lava-rock bluffs) toward the crater rim and the plume; steam vents smoke on
     the field. */
  function sm(t) { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); }
  var RIVER = 19;            // the river's line, metres east of the level
  function hOut(x, z, d, H) {
    var n1 = H.noise(x, z, 60), n2 = H.noise(x + 200, z - 150, 18), n3 = H.noise(x - 40, z + 70, 7);
    var near = sm((d - 2) / 18) * (0.5 + 2.2 * n2 + 0.9 * n3);
    var flank = (x < H.x0 ? 1.0 : 0.35) * sm((d - 30) / 120) * (14 + 40 * n1);
    var h = near + flank + sm((d - 140) / 120) * 30 * n1;
    if (x > H.x1) {          // the river trough: level at the lava, banks either side
      var r = Math.abs(x - H.x1 - RIVER - 1.5 * Math.sin(z * 0.04));
      h = r < 4 ? -0.05 : Math.min(h, -0.05 + (r - 4) * 0.55 + (r > 9 ? h * sm((r - 9) / 10) : 0));
    }
    return h;
  }
  function cOut(x, z, h, slope, d, H) {
    var n = H.noise(x * 1.4, z * 1.4, 11);
    if (x > H.x1 && Math.abs(x - H.x1 - RIVER - 1.5 * Math.sin(z * 0.04)) < 5.5) return n > 0.5 ? '#2E2626' : '#3A2C29';   // the river's crusted banks
    if (slope > 0.5) return h > 12 ? '#4B4652' : (n > 0.5 ? '#3E3A44' : '#55505A');                                        // lava-rock bluffs
    if (slope > 0.28) return n > 0.55 ? '#6A3E33' : '#5A4A46';                                                            // cinder slopes
    if (h > 16) return n > 0.5 ? '#8A7E78' : '#7A6E69';                                                                    // ash on the flank
    return n > 0.62 ? '#4A3C3A' : (n < 0.32 ? '#6E4A3E' : '#5E5452');                                                     // crust and cinder
  }
  function world(level, api) {
    var H = IB.Horizon.build(level, api, {
      theme: IB.THEME_DEFS.volcanoforge, height: hOut, color: cOut, reach: 300, step: [4, 22],
      bands: [
        { pieces: [KF + 'Far_Crag', 'Bomb_A', 'Columns_A', KF + 'Far_Vent', 'Bomb_B', 'Columns_B', KF + 'Far_Crag'], dist: [7, 34], every: 7, scale: [0.9, 1.5], yaw: 'random', sink: 0.1, clear: 8,
          keep: function (x, z) { return !(x > H0.x1 + RIVER - 7 && x < H0.x1 + RIVER + 7); } },
        { pieces: [KF + 'Far_Vent', KF + 'Far_Crag', KF + 'Backdrop_Cones', KF + 'Far_Vent_B'], dist: [40, 95], every: 34, scale: [1.0, 1.8], yaw: 'random', sink: 0.3, clear: 30 },
        { pieces: [KF + 'Backdrop_Cones', KF + 'Far_Vent_B', KF + 'Backdrop_Cones'], dist: [110, 170], every: 70, scale: [1.6, 2.4], sink: 0.8 },
        { pieces: [KF + 'Backdrop_Rim'], dist: [200, 260], every: 110, scale: [1.6, 2.0], sink: 0 }
      ]
    });
    // the eruption plume over the crater, far to the north-west
    api.add(KF + 'Backdrop_Plume', H.x0 - 120, 0, H.z0 - 230, 0.6, 2.2);
    // the lava river along the east edge, from past the far end of the level to past its near end
    for (var z = H.z0 - 60; z < H.z1 + 80; z += 40) api.add(KF + 'Far_River', H.x1 + RIVER + 1.5 * Math.sin((z + 20) * 0.04), -0.08, z + 20, Math.PI / 2, 1);
    groundDress(level);
    api.tick(function () { soloZones(level); });
  }
  /* the caldera floor's own ground over the zones (one merged mesh per zone, drawn with its zone): black cinder
     spreads, crust broken into plates (glowing in its joints near the lava), rust-red scoria drifts, small steaming
     vents; in drifts (two noise fields), each piece tilted to the heaved ground under it, never on the set pieces */
  function groundDress(level) {
    var THREE_ = (typeof window !== 'undefined' && window.THREE) || globalThis.THREE;
    if (!THREE_ || !THREE_.Mesh || !IB.Assets || !IB.Assets.geo || !IB.Assets.placed) return;
    var V3 = THREE_.Vector3, UP = new V3(0, 1, 0);
    level.zones.forEach(function (Z) {
      var g = Z.grid, zi = level.zones.indexOf(Z), hf = Z.terrain, W = g.w + 1, L = [];
      function ty(x, z) {
        if (!hf) return 0;
        var u = Math.max(0, Math.min(g.w - 0.001, x - Z.ox)), v = Math.max(0, Math.min(g.h - 0.001, z - Z.oz)), i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j;
        return (hf[j * W + i] * (1 - a) + hf[j * W + i + 1] * a) * (1 - b) + (hf[(j + 1) * W + i] * (1 - a) + hf[(j + 1) * W + i + 1] * a) * b;
      }
      function free(c, r, n) { for (var dr = -n; dr <= n; dr++) for (var dc = -n; dc <= n; dc++) if (g.at(c + dc, r + dr) !== '.') return false; return true; }
      function nearLava(c, r) { for (var dr = -4; dr <= 4; dr++) for (var dc = -4; dc <= 4; dc++) if ('LBUVO'.indexOf(g.at(c + dc, r + dr)) >= 0) return true; return false; }
      var lift = 0;
      function add(name, x, z, yaw, sc) {
        var full = IB.themePiece(IB.THEME_DEFS.volcanoforge, name);
        if (!IB.Assets.geo[full]) return;
        var y = ty(x, z), n = new V3(ty(x - 0.7, z) - ty(x + 0.7, z), 1.4, ty(x, z - 0.7) - ty(x, z + 0.7)).normalize();
        var q = new THREE_.Quaternion().setFromUnitVectors(UP, n).multiply(new THREE_.Quaternion().setFromAxisAngle(UP, yaw));
        L.push(IB.Assets.placed(full, new THREE_.Matrix4().compose(new V3(x, y - 0.01 + lift, z), q, new V3(sc, sc, sc))));
      }
      for (var r = 2; r < g.h - 2; r += 2) for (var c = 2; c < g.w - 2; c += 2) {
        if (!free(c, r, 1)) continue;
        var x = Z.ox + c + 0.5 + (hv(c, r * 3) - 0.5) * 1.2, z = Z.oz + r + 0.5 + (hv(c * 5, r) - 0.5) * 1.2, h = hv(c * 7 + zi * 31, r * 11 + 3), yaw = h * 37.7;
        var n1 = 0.5 + 0.5 * Math.sin(x * 0.19 + 1.3 * zi) * Math.cos(z * 0.23 - 0.7), n2 = 0.5 + 0.5 * Math.sin(x * 0.31 - z * 0.17 + 2.1 + zi);
        var sc = 0.85 + 0.45 * hv(r, c);
        lift = ((c / 2 + r / 2) % 3) * 0.0035;   // neighbours never share a plane
        if (nearLava(c, r)) { if (h < 0.55) add(h < 0.3 ? KF + 'Cracks_B' : KF + 'Cracks_A', x, z, yaw, sc); continue; }
        if (n1 > 0.68 && h < 0.75) add(h < 0.4 ? KF + 'Cinder_A' : KF + 'Cinder_B', x, z, yaw, sc);
        else if (n2 > 0.72 && h < 0.6) add(KF + 'Cracks_A', x, z, yaw, sc);
        else if (n1 < 0.22 && h < 0.5) add(KF + 'Scoria', x, z, yaw, sc);
        else if (h < 0.035) add(KF + 'Vent', x, z, yaw, 1);
        else if (h < 0.14) add(h < 0.09 ? KF + 'Scoria' : KF + 'Cinder_A', x, z, yaw, sc * 0.8);
      }
      if (L.length) {
        var fam = IB.Assets.family[IB.themePiece(IB.THEME_DEFS.volcanoforge, KF + 'Cinder_A')], mm = new THREE_.Mesh(IB.Assets.merge(L), IB.Assets.mat[fam]);
        mm.userData.noShadow = true; (Z.group || level.root).add(mm);
      }
    });
  }
  var H0 = { x1: 0 };
  function worldBuild(level, api) {
    var x1 = -1e9;
    level.zones.forEach(function (z) { x1 = Math.max(x1, z.ox + z.w); });
    H0.x1 = x1;
    world(level, api);
  }
  var WALLS = chooseWall.pieces();
  var SYMBOLS = {
    'C': { size: [12, 9], pieces: ['Landmark_Cone'], face: 0, kind: 'wall', with: { Landmark_Cone: ['Landmark_ConeDeck'] } },
    'M': { size: [16, 12], pieces: ['Landmark_Smelter'], face: 0, kind: 'wall', with: { Landmark_Smelter: ['Landmark_SmelterDeck'] } },
    'L': { size: [4, 3], pieces: ['Lava'], face: 0, kind: 'cover' },
    'B': { size: [4, 7], pieces: ['Bridge'], face: 0, kind: 'cover' },
    'U': { size: [4, 3], pieces: ['Sluice'], face: 0, kind: 'cover' },
    'V': { size: [4, 5], pieces: ['Spring'], face: 0, kind: 'cover' },
    'O': { size: [4, 4], pieces: ['Pool'], rotate: 'random90', kind: 'cover' },
    'K': { size: [2, 2], pieces: ['Columns_A', 'Columns_B'], rotate: 'random90', kind: 'cover' },
    'r': { pieces: ['Bomb_A', 'Bomb_B'], rotate: 'random90', kind: 'cover' },
    'f': { size: [2, 2], pieces: ['Fumarole'], rotate: 'random90', kind: 'cover' },
    'H': { size: [3, 3], pieces: ['OreHeap'], rotate: 'random90', kind: 'cover' },
    'c': { size: [1, 2], pieces: ['Cart'], face: 0, kind: 'cover' },
    '=': { pieces: ['Rails'], rotate: 'run', collide: false },
    'T': { size: [3, 3], pieces: ['Drill'], rotate: 'random90', kind: 'cover' },
    'W': { size: [3, 1], pieces: ['IngotWall'], face: 0, kind: 'cover' },
    'w': { size: [3, 1], pieces: ['IngotWall'], face: Math.PI / 2, kind: 'cover' },
    'u': { size: [2, 2], pieces: ['Crucible'], rotate: 'random90', kind: 'cover' },
    'm': { size: [3, 1], pieces: ['Manifold'], face: 0, kind: 'cover' },
    'j': { size: [3, 1], pieces: ['Manifold'], face: Math.PI / 2, kind: 'cover' },
    'k': { size: [2, 2], pieces: ['Tank'], rotate: 'random90', kind: 'cover' },
    'e': { size: [4, 4], pieces: ['Crust_A', 'Crust_B'], rotate: 'random90', collide: false },
    'x': { size: [2, 2], pieces: ['Crates_A', 'Crates_B'], rotate: 'random90', kind: 'cover' },
    'd': { size: [2, 2], pieces: ['Drums'], rotate: 'random90', kind: 'cover' },
    'y': { pieces: ['Mast'], rotate: 'random90', kind: 'cover' },
    '-': { pieces: ['HeatPipe'], rotate: 'run', kind: 'cover' },
    'D': { size: [6, 2], pieces: ['Molds'], face: 0, kind: 'cover' },
    'I': { size: [2, 2], pieces: ['Ingots_A', 'Ingots_B'], rotate: 'random90', kind: 'cover' },
    'Q': { size: [3, 3], pieces: ['Ladle'], rotate: 'random90', kind: 'cover' },
    'p': { size: [2, 2], pieces: ['SlagPot'], rotate: 'random90', kind: 'cover' },
    'A': { size: [2, 2], pieces: ['Arm_A', 'Arm_B'], rotate: 'random90', kind: 'cover' },
    'z': { pieces: ['Belt'], rotate: 'run', kind: 'cover' },
    'n': { size: [3, 1], pieces: ['Console'], face: 0, kind: 'cover' },
    'N': { size: [3, 1], pieces: ['Console'], face: Math.PI, kind: 'cover' },
    'R': { size: [3, 1], pieces: ['Rack'], face: 0, kind: 'cover' }
  };
  // the molten surfaces: drawn unlit (they light nothing)
  var GLOW = {
    Lava: { piece: 'Lava_Glow' }, Bridge: { piece: 'Bridge_Glow' }, Sluice: { piece: 'Sluice_Glow' },
    Spring: { piece: 'Spring_Glow' }, Pool: { piece: 'Pool_Glow' }, Landmark_Cone: { piece: 'Cone_Glow' }, Landmark_Smelter: { piece: 'Smelter_Glow' },
    Molds: { piece: 'Molds_Glow' }
  };
  var PIECES = WALLS.concat(['GateFrame', 'GateShutter', 'TrailWall', 'TrailWall_Cable', 'TrailWall_Crust', 'Hatch', 'Stand', 'Bomb_A', 'Bomb_B']);
  // kit-volcanofar: the bank's look-alikes, the silhouettes past the edge, the floor's own ground
  var BORROWED = [];
  WALLS.forEach(function (n) { if (!/_Corner/.test(n)) RIM_V.forEach(function (v) { BORROWED.push(KF + n + v); }); });
  ['Far_Crag', 'Far_Vent', 'Far_Vent_B', 'Far_River', 'Backdrop_Rim', 'Backdrop_Plume', 'Backdrop_Cones', 'Cinder_A', 'Cinder_B', 'Cracks_A', 'Cracks_B',
    'Scoria', 'Vent'].forEach(function (n) { BORROWED.push(KF + n); });
  Object.keys(SYMBOLS).forEach(function (ch) {
    var d = SYMBOLS[ch], list = d.pieces.slice();
    if (d.with) Object.keys(d.with).forEach(function (n) { list = list.concat(d.with[n]); });
    list.forEach(function (n) { if (PIECES.indexOf(n) < 0) PIECES.push(n); });
  });
  Object.keys(GLOW).forEach(function (n) { if (PIECES.indexOf(GLOW[n].piece) < 0) PIECES.push(GLOW[n].piece); });

  IB.registerTheme({
    id: 'volcanoforge', name: 'Volcano Forge', family: 'kit-volcanoforge', prefix: 'KIT_VOLCANOFORGE_', families: ['kit-volcanofar'],
    palette: ['#4B4A54', '#FF9A2E', '#F2B630', '#B85A3C'],
    // inside the caldera on a bright hazy afternoon: blue overhead going warm amber down at the rim, the sun high through the ash
    env: {
      sky: ['#6F8AAB', '#F2BC8E'], fog: { color: '#CDA587', near: 70, far: 420, tierScale: true }, sun: [0.42, 0.74, 0.35], sunColor: '#FFE2BA',
      far: 420, clouds: false, ceiling: null
    },
    floor: { color: '#776A62', trail: '#6C6059', outside: '#62574F', lines: [] },
    // a low edge (1.2 m) with movement-only bounds above it: the player looks out over the banks
    wall: { height: 1.2, roof: '#37363E', facing: 'open', choose: chooseWall, cols: true },
    terrain: { height: hgt, paint: paint, flat: 'CMLBUVODHTQKfcWwxdpAInNR=-zyrumjke', ramp: [1, 5], low: '#6E625C', high: '#8A7C72', patch: '#5E5552', top: 2.2 },
    symbols: SYMBOLS,
    glow: GLOW,
    gate: { frame: 'GateFrame', shutter: 'GateShutter', height: 3.3, shutterHeight: 3.05 },
    // the lava tube between the zones: shorter basalt columns, a cable run with its lamps, frozen lava ropes
    trail: { wall: 'TrailWall', height: 7, variants: ['TrailWall', 'TrailWall_Cable', 'TrailWall', 'TrailWall_Crust'] },
    hatch: 'Hatch', stand: 'Stand',
    // past the edge (IB.Horizon): the lava field, the river in the east, steam vents, the volcano's flank and its rim
    backdrop: { build: worldBuild },
    // the smelter is a whole blast furnace in two pieces (hearth and shaft, the deck and incline); the gate's basalt
    // piers and the rigs are the biggest props
    budget: { prop: 7500, landmark: 11000, total: 105000 },
    allPieces: function () { return PIECES.slice(); },
    borrowed: function () { return BORROWED.slice(); },
    levels: {
      volcanoforge: {
        name: 'Volcano Forge',
        intro: 'The robots have built a smelter in the crater of a live volcano. Cross the lava fields by the footbridges (the cinder cone\'s tapping deck climbs), then take the casting floor round the furnace. Keep out of the lava.',
        zones: [
          { map: 'volcanoforge_1', label: 'The lava fields', waves: [
            [['crawler', 24], ['gunner', 12], ['drone', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 15], ['drone', 6], ['gunner', 10], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['drone', 6], ['soldier', 8], ['blader', 6]]] },
          { map: 'volcanoforge_2', label: 'The casting floor', waves: [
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
