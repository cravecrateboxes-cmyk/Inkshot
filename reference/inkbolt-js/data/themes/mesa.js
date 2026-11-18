/* Theme: Dust Canyon Mesa (kit-mesa) -- map 46: a red-rock desert canyon in the late afternoon. An archaeological dig
   at ancient cliff dwellings, overrun by robots. An open desert valley: the canyon floor ends in sandstone banks and
   bluffs you can see over, the land runs on in dunes and benches to buttes, mesas, escarpments and far ranges in the
   dust haze (IB.Horizon); the floor swells either side of a dry wash of rippled sand,
   flat-topped mesas 3.6 m high with steps cut into their flanks and rope bridges between them, long sightlines down
   the wash and from the plateaus. Two zones:
   1 The Wash (72 x 66 m): the dry wash runs north from the entry, through the 8 m gap between the two mesas (the
     rope bridge high over it) and under the natural stone arch (landmark) to the exit; the expedition camp in the
     south (wall tents, the shade fly over the finds, the water tank, a generator, a fire pit, crates, barrels,
     sacks, pots, the signpost), a windpump in the west, mine rails and an ore cart in the east, two buttes,
     boulders, saguaro, prickly pear, barrel cactus, ocotillo, junipers and sage for cover; cliff spurs jut from the
     canyon walls.
   2 The Cliff Palace (72 x 64 m): the cliff dwellings (landmark) in their alcove against the north wall: two
     storeys of coursed stone rooms with T-doorways and viga ends, a round tower, roof terraces at 3.6 m reached by
     a flight of stone steps and joined by a timber walkway, ladders, the cliff overhang above; two kivas and a
     horno in front; the central mesa and the east mesa joined by a rope bridge; the dig in the south-west
     (shade fly, sifting screens, survey tripod, a tent); the east camp (water tank, windpump, generator, fire pit).
   Built by blender/fam_kit_mesa.py (mes_rock.py, mes_camp.py on nm_kit.py); zone layouts by tools/mesa_zones.py.

   A zone file has a floor plan and one layer, "@layer 3.6" (the rope bridges between the plateaus, and the crates
   and pots on the plateaus).
   Floor plan (1 cell = 1 m; prefab sizes [x, z] as modelled):
     # the canyon's edge bank (Rim_<a><b>, Rim_Corner<L>; see below)   , the wash (rippled sand)
     Q mesa [10, 8] steps up its south flank (rising west)   q the same turned (steps on the north flank)
     M mesa [8, 6] steps up its south flank   m turned   U butte [4, 4]   R rock pile [2, 2]   r boulder
     A the natural arch [14, 4] (landmark, zone 1: the wash runs under it)
     D the cliff dwellings [20, 8] (landmark, zone 2, against the north wall; with its upper storey and the alcove)
     K kiva [5, 5]   H horno [2, 2]
     c saguaro   p prickly pear   o barrel cactus   O ocotillo   j juniper [2, 2]   b sage (no collision)
     T wall tent [4, 3] (door south)   t the same, door north   F shade fly over the finds table [4, 4]
     x crates   d barrels   k sacks   v pots   g generator [2, 1]   W windpump [3, 3]   w water tank [3, 3]
     = mine rails (runs)   C ore cart [1, 2]   z sifting screen [2, 1]   y survey tripod   n signpost   f fire pit [2, 2]
   Layer 3.6: B rope bridge [8, 2] (east-west; its planks are walkable, people walk under it), x v plateau props.
   The mesa plateaus, their steps, the dwellings' roofs, steps and walkway and the bridge planks are walkable
   collision (<Piece>_WCOL<n>): robots climb onto them. */
(function (IB) {
  'use strict';
  /* The canyon floor's edge: no wall. The ring of '#' cells wears Rim_<a><b>, one 1 m cell of sandstone bank whose
     levels a / b (0 low ledge 1.35 m, 1 bank 2.2 m, 2 bluff 3.4 m, 3 the cliff by a gate portal 6.5 m; the slope
     behind climbs to 3 - 15 m) are worked out per grid line along each side: a slow wave, raised by the gate portals
     and behind the cliff dwellings, never stepping more than one level between neighbours, so the bank runs on
     without a seam. The ring collides to 1.2 m (wall.height), each bank's face to its own height (its _COL box,
     wall.cols), and zones.js keeps everyone in above that with movement-only bounds: the player looks out over the edge at the land, the buttes and the far ranges. */
  var chooseWall = IB.Horizon.edge({
    prefix: 'Rim_', corner: 'Rim_Corner', max: 2, seed: 0,
    // the cliff over the dwellings' alcove (D against the north wall)
    raise: function (grid, L) { for (var c = 0; c < grid.w; c++) for (var r = 1; r < 4; r++) if (grid.at(c, r) === 'D') { L.top[c] = 3; L.top[c + 1] = 3; } }
  });
  var WALLS = chooseWall.pieces();
  function flat(pieces) { return { pieces: pieces, collide: false, alternate: true }; }

  /* The canyon floor (theme.terrain): the wash runs level down the middle of each zone; either side of it the sand
     rises in low swells and benches (up to about 1.1 m) round the rocks; structures and the camp stand level. */
  var WASH = [[35, 3.0, 8.0, 24], [35, 4.0, 9.0, 10]];   // per zone: centre column, amplitude, period, phase (tools/mesa_zones.py)
  function washC(zi, r) { var W = WASH[Math.min(zi, WASH.length - 1)]; return W[0] + W[1] * Math.sin((r - W[3]) / W[2]); }
  function sm(t) { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); }
  function terrainHeight(c, r, zi) {
    var off = Math.abs(c - washC(zi, r)), k = sm((off - 4.2) / 7);
    var n = 0.5 + 0.3 * Math.sin(c * 0.21 + r * 0.13 + zi) + 0.2 * Math.sin(c * 0.47 - r * 0.31 + 1.7 * zi);
    var bench = 0.35 * sm((Math.sin(r * 0.09 + c * 0.05 + zi * 2) - 0.2) * 3);
    return k * (0.25 + 0.75 * n + bench) * 1.05;
  }
  function terrainPaint(c, r, zi) {
    var off = Math.abs(c - washC(zi, r));
    if (off < 3.4) return ['#E3B97F', 0.7 * (1 - off / 3.4) + 0.2];
    if (Math.sin(c * 0.31 + r * 0.53) + Math.sin(c * 0.11 - r * 0.23) > 1.3) return ['#B98552', 0.35];   // gravel and rubble patches
    return null;
  }

  /* Beyond the edge (IB.Horizon): the canyon floor goes on in dunes and hummocks of sand and rock, the valley sides rise
     in benches to mesas 60 - 130 m out, eroded escarpments and far ranges stand in the dust haze; the dry wash runs on
     past the level's ends. Saguaros, junipers and boulders stand out on the near ground. */
  function hOut(x, z, d, H) {
    var n1 = H.noise(x, z, 70), n2 = H.noise(x + 300, z - 200, 24), n3 = H.noise(x - 50, z + 90, 9);
    var west = x < H.x0 ? 0.55 : 1.0;                   // the west opens onto the plain, the east climbs to an escarpment
    var near = sm((d - 2) / 26) * (0.6 + 3.2 * n2 + 0.8 * n3);
    var mid = sm((d - 26) / 80) * (5 + 26 * n1) * west;
    var far = sm((d - 110) / 140) * 26 * n1;
    var h = near + mid + far;
    // the dry wash carries on past the ends of the level
    if (z < H.z0 + 20 || z > H.z1 - 20) { var wx = (x - H.gateX - 6 * Math.sin(z * 0.03)) / 9; h *= 1 - 0.85 * Math.exp(-wx * wx); }
    // the ridges between the zones (the trail runs through a slot in them)
    for (var i = 0; i < H.rects.length; i++) {
      var R = H.rects[i];
      if (R.kind === 'trail' && R !== H.rects[H.rects.length - 1] && z > R.z0 - 2 && z < R.z1 + 2 && x > H.x0 - 6 && x < H.x1 + 6) h = Math.max(h, (8 + 5 * n2) * sm((Math.abs(x - R.x0 - 3.5) - 3) / 5));
    }
    return h;
  }
  function cOut(x, z, h, slope, d, H) {
    var n = H.noise(x * 1.3, z * 1.3, 14);
    if (slope > 0.55) return h > 14 ? '#B45F3C' : (n > 0.5 ? '#A9502F' : '#9A472C');     // rock faces
    if (slope > 0.32) return n > 0.55 ? '#C27347' : '#B8693F';                              // rubble slopes
    if (z < H.z0 + 20 || z > H.z1 - 20) { var wx = (x - H.gateX - 6 * Math.sin(z * 0.03)) / 9; if (wx * wx < 0.5 && h < 3) return '#E2B985'; }   // the wash
    if (h > 18) return n > 0.5 ? '#C98656' : '#BE7B4E';
    return n > 0.62 ? '#C99A62' : (n < 0.3 ? '#D9AD72' : '#D3A46A');
  }
  function buildWorld(level, api) {
    IB.Horizon.build(level, api, {
      theme: IB.THEME_DEFS.mesa, height: hOut, color: cOut, reach: 320, step: [4, 22],
      bands: [
        { pieces: ['Boulder_A', 'Rocks_A', 'Scrub_A', 'Boulder_C', 'Saguaro_B', 'Rocks_B', 'Scrub_B', 'Boulder_B', 'Juniper_A', 'Ocotillo'], dist: [10, 38], every: 8, scale: [1.0, 1.6], yaw: 'random', sink: 0.08, clear: 9 },
        { pieces: ['Far_Butte', 'Rocks_A', 'Far_Mesa_A'], dist: [40, 66], every: 40, scale: [0.3, 0.5], yaw: 'random', sink: 0.3, clear: 26 },
        { pieces: ['Far_Mesa_A', 'Far_Butte', 'Far_Mesa_B', 'Far_Butte'], dist: [70, 140], every: 62, scale: [0.55, 1.0], sink: 1.0 },
        { pieces: ['Far_Ridge', 'Far_Mesa_B', 'Far_Ridge'], dist: [170, 230], every: 85, scale: [1.2, 1.8], sink: 1.5 },
        { pieces: ['Backdrop_Range'], dist: [260, 290], every: 200, scale: [1.5, 1.8], sink: 0 }
      ]
    });
  }

  var SYMBOLS = {
    ',': flat(['Wash_A', 'Wash_B']),
    'b': { pieces: ['Scrub_A', 'Scrub_B'], rotate: 'random90', collide: false },
    // rock: mesas (walkable plateaus and steps), the butte, piles and boulders
    'Q': { size: [10, 8], pieces: ['Mesa_A'], face: 0, kind: 'wall' },
    'q': { size: [10, 8], pieces: ['Mesa_A'], face: Math.PI, kind: 'wall' },
    'M': { size: [8, 6], pieces: ['Mesa_B'], face: 0, kind: 'wall' },
    'm': { size: [8, 6], pieces: ['Mesa_B'], face: Math.PI, kind: 'wall' },
    'U': { size: [4, 4], pieces: ['Butte'], kind: 'wall' },
    'R': { size: [2, 2], pieces: ['Rocks_A', 'Rocks_B'], kind: 'cover' },
    'r': { pieces: ['Boulder_A', 'Boulder_B', 'Boulder_C'], rotate: 'random90', kind: 'cover' },
    'A': { size: [14, 4], pieces: ['Landmark_Arch'], face: 0, kind: 'wall' },
    'D': { size: [20, 8], pieces: ['Landmark_Dwellings'], face: 0, kind: 'wall',
           with: { Landmark_Dwellings: ['Landmark_DwellingsUp', 'Landmark_DwellingsRock'] } },
    'K': { size: [5, 5], pieces: ['Kiva'], kind: 'cover' },
    'H': { size: [2, 2], pieces: ['Horno'], kind: 'cover' },
    // plants
    'c': { pieces: ['Saguaro_A', 'Saguaro_B'], rotate: 'random90', kind: 'cover' },
    'p': { pieces: ['Prickly'], rotate: 'random90', kind: 'cover' },
    'o': { pieces: ['BarrelCactus'], rotate: 'random90', kind: 'cover' },
    'O': { pieces: ['Ocotillo'], rotate: 'random90', kind: 'cover' },
    'j': { size: [2, 2], pieces: ['Juniper_A', 'Juniper_B'], kind: 'cover' },
    // the expedition camp and the dig
    'T': { size: [4, 3], pieces: ['Tent'], face: 0, kind: 'cover' },
    't': { size: [4, 3], pieces: ['Tent'], face: Math.PI, kind: 'cover' },
    'F': { size: [4, 4], pieces: ['ShadeFly'], kind: 'cover' },
    'x': { pieces: ['Crates_A', 'Crates_B'], rotate: 'random90', kind: 'cover' },
    'd': { pieces: ['Barrels'], rotate: 'random90', kind: 'cover' },
    'k': { pieces: ['Sacks'], rotate: 'random90', kind: 'cover' },
    'v': { pieces: ['Pots_A', 'Pots_B'], rotate: 'random90', kind: 'cover' },
    'g': { size: [2, 1], pieces: ['Generator'], flip: true, kind: 'cover' },
    'W': { size: [3, 3], pieces: ['Windmill'], kind: 'cover' },
    'w': { size: [3, 3], pieces: ['WaterTank'], kind: 'cover' },
    '=': { pieces: ['Rails'], rotate: 'run', collide: false },
    'C': { size: [1, 2], pieces: ['Cart'], kind: 'cover' },
    'z': { size: [2, 1], pieces: ['Sieve'], flip: true, kind: 'cover' },
    'y': { pieces: ['Tripod'], rotate: 'random90', kind: 'cover' },
    'n': { pieces: ['Signpost'], kind: 'cover' },
    'f': { size: [2, 2], pieces: ['FirePit'], kind: 'cover' },
    // layer 3.6: the rope bridges
    'B': { size: [8, 2], pieces: ['Bridge'], face: 0, kind: 'cover' }
  };

  var PIECES = WALLS.concat(['GateFrame', 'GateShutter', 'TrailWall', 'TrailWall_B', 'TrailWall_C', 'Hatch', 'Stand', 'Far_Mesa_A', 'Far_Mesa_B', 'Far_Butte',
    'Far_Ridge', 'Backdrop_Range']);
  Object.keys(SYMBOLS).forEach(function (ch) {
    var d = SYMBOLS[ch], list = d.pieces.slice();
    if (d.with) Object.keys(d.with).forEach(function (n) { list = list.concat(d.with[n]); });
    list.forEach(function (n) { if (PIECES.indexOf(n) < 0) PIECES.push(n); });
  });

  IB.registerTheme({
    id: 'mesa', name: 'Dust Canyon Mesa', family: 'kit-mesa', prefix: 'KIT_MESA_',
    palette: ['#B4532F', '#E8BC8C', '#3E6F9E', '#5C8B4E'],
    // late afternoon over the canyon: deep blue overhead to a dusty gold horizon, a warm low sun, long dust haze
    env: {
      sky: ['#3B79C2', '#F3D2A2'], fog: { color: '#EACDA4', near: 70, far: 240 }, sun: [0.55, 0.6, 0.45], sunColor: '#FFE0B6',
      far: 460, clouds: { y: [60, 80], count: 3, scale: [1.6, 2.6], lanes: [55, 95] }, ceiling: null
    },
    floor: { color: '#D6A469', trail: '#C8955A', outside: '#D2A066', lines: [] },
    terrain: { height: terrainHeight, paint: terrainPaint, flat: 'QqMmUADKHTtFgWwCzfB=x', ramp: [1, 4], low: '#D8A86C', high: '#C99556', patch: '#D2A165', top: 1.2 },
    wall: { height: 1.2, roof: '#A44B2C', facing: 'open', choose: chooseWall, cols: true },
    symbols: SYMBOLS,
    gate: { frame: 'GateFrame', shutter: 'GateShutter', height: 3.3, shutterHeight: 3.05 },
    // the slot canyon between the zones: banded walls, a petroglyph panel and a rope hand line mixed in
    trail: { wall: 'TrailWall', height: 14, variants: ['TrailWall', 'TrailWall_B', 'TrailWall', 'TrailWall_C'] },
    hatch: 'Hatch', stand: 'Stand',
    // the open desert beyond the edge: near hummocks and scrub, buttes, mesas, escarpments and far ranges in the haze
    backdrop: { build: buildWorld },
    // big set pieces carry more than a small prop: the gate portal in its 14 m of cliff, the windpump, the 10 x 8 m
    // mesas with their steps
    budget: { prop: 4700, landmark: 8000, total: 90000 },
    allPieces: function () { return PIECES.slice(); },
    levels: {
      mesa: {
        name: 'Dust Canyon Mesa',
        intro: 'The robots have overrun the dig at Dust Canyon. Clear the wash from the camp to the arch, then take the cliff dwellings. Use the mesas: they climb too.',
        zones: [
          // The Wash: the camp, the mesas and their bridge, the arch
          { map: 'mesa_1', label: 'The wash', waves: [
            [['crawler', 24], ['gunner', 12], ['drone', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 3], ['soldier', 6], ['blader', 5]],
            [['crawler', 15], ['drone', 6], ['gunner', 10], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['drone', 6], ['soldier', 9], ['blader', 4]]] },
          // The Cliff Palace: the dwellings, the kivas, the central and east mesas, the dig
          { map: 'mesa_2', label: 'The cliff palace', waves: [
            [['crawler', 18], ['gunner', 10], ['drone', 5], ['soldier', 6]],
            [['crawler', 16], ['drone', 7], ['gunner', 9], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['soldier', 7], ['blader', 5]],
            [['crawler', 15], ['drone', 7], ['gunner', 9], ['soldier', 6], ['blader', 5]],
            [['crawler', 17], ['gunner', 10], ['bomber', 2], ['drone', 3], ['soldier', 3], ['blader', 4]]] }
        ]
      }
    }
  });
})(typeof window !== 'undefined' ? (window.IB = window.IB || {}) : (globalThis.IB = globalThis.IB || {}));
