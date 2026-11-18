/* Theme: Kessel Row (kit-secondcity) -- the tram quarter of a made-up old northern city on a warm sunny afternoon.
   Not Small City's sunny brick main street, Downtown at Dusk's neon brownstones or Downtown Standoff's midday towers:
   a warm Art Nouveau district in afternoon sun -- cream limestone, sage glazed tile and oxblood brick house
   fronts four storeys high with tall windows, cast-iron balconettes and slate or verdigris copper mansards; dark
   green, oxblood and navy shopfronts with gilt lines and hanging signs; wet setts, tram rails and puddles that
   mirror the sky; catenary poles and wires over the tram loop. Two zones; the player travels north.
   1 Tramway Avenue (64 x 62): the terminus loop of tram line 14 round the clock pavilion (landmark: a cast-iron and
     glass waiting hall round a four-faced clock tower with a copper dome), a tram standing at the south stop, two
     shelters, catenary poles, the newspaper kiosk, advertising columns, cafe tables on the pavements, plane trees,
     benches, bicycles, parked cars (kit-parking), bollards, the shops and houses all round.
   2 The Market Square (64 x 62): the market hall's glass and iron arches along the north, the bandstand in the middle
     (landmark: an octagonal stage 1.1 m up on its plinth with steps, lacework rails, the ogee copper roof; walkable),
     four rows of market stalls (fruit, flowers) with crates between them, trees, benches, the kiosk, parked cars.
   The trail between the zones is a lane between brick walls; the exit path a lane to the sewer-cover hatch.
   Built by blender/fam_kit_secondcity.py (kr_*.py, shared shapes nk_lib.py); zone layers tools/secondcity_zones.py.

   Floor plan symbols (1 cell = 1 m; prefab sizes [x, z] as modelled; built-ins # S P E G a h):
     # house fronts (buildings 5-8 m wide in three finishes, repainted per building; shop, door, house-window and
       pier modules; corner piers; the market hall arches on zone 2's north side)
     X clock pavilion [8,8] (landmark)   Z bandstand [8,8] (landmark, stage at 1.1 m)   T tram [3,12] (+ Tram_Top)
     Q tram shelter [4,2]   K kiosk [3,3]   M market stall [3,2] (fruit / flowers, awning repainted per copy)
     C parked car [3,5]   V van [3,6] (kit-parking, repainted)   t plane tree in its grate [2,2]   B bench [2,1]
     b bicycles at a rack [2,1]   A advertising column   l lamp post   y Y n u tram pole, arm east / west / south /
     north   c cafe table (with a parasol)   m post box and bin   o hydrant and newspapers   x produce crates
     i bollard
   "@layer 0.01" street pieces: p pavement slabs [2,2]   k kerb (runs)   - | tram rails along X / Z (runs)
     1 2 3 4 the loop's quarter turns [4,4] (north-west, north-east, south-east, south-west)   W U puddles
   "@layer 0.02" codes on house-front cells (data): c cafe sign   b bakery sign   k bookshop sign   r pharmacy sign
   "@layer 0.03" the overhead wire: = ! runs along X / Z   5 6 7 8 quarter turns (as 1 2 3 4)
   Backdrop (backdrop.build): wet setts out to the haze, house blocks behind every house front (mansards, dormers,
   chimney stacks, gable windows) closing the lanes between the zones, the cathedral and taller blocks far out. */
(function (IB) {
  'use strict';
  var R90 = Math.PI / 2;
  function hh(a, b) { var h = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return h - Math.floor(h); }

  // ---------------------------------------------------------------- house fronts
  function kindOf(g) {   // zone 2 holds the bandstand
    if (g._krK === undefined) { g._krK = 'avenue'; for (var r = 0; r < g.h; r++) if (g.rows[r].indexOf('Z') >= 0) { g._krK = 'market'; break; } }
    return g._krK;
  }
  function artOf(grid) {
    if (grid._krA === undefined) { grid._krA = null; (grid.layers || []).forEach(function (l) { if (Math.abs(l.y - 0.02) < 1e-6) grid._krA = l; }); }
    return grid._krA;
  }
  function gateDist(g, c, r) {
    if (r !== 0 && r !== g.h - 1) return 99;
    var ch = r === 0 ? 'G' : 'E', a = -1, b = -1;
    for (var x = 0; x < g.w; x++) if (g.at(x, r) === ch) { if (a < 0) a = x; b = x; }
    return a < 0 ? 99 : Math.abs(c + 0.5 - (a + b + 1) / 2);
  }
  // the house fronts along one edge, cut into buildings 5-8 m wide (cached per grid and side): [{start, w, id}]
  function houses(g, side, n) {
    var key = '_krH' + side;
    if (!g[key]) {
      var list = [], u = 1, i = 0;
      while (u < n - 1) { var w = 5 + Math.floor(hh(i * 7 + side.charCodeAt(0), n) * 4); list.push({ start: u, w: Math.min(w, n - 1 - u), id: i }); u += w; i++; }
      g[key] = list;
    }
    return g[key];
  }
  function houseAt(g, c, r, face) {
    var side = face, n = (face === 'S' || face === 'N') ? g.w : g.h, u = (face === 'S' || face === 'N') ? c : r;
    var list = houses(g, side, n);
    for (var i = 0; i < list.length; i++) if (u >= list[i].start && u < list[i].start + list[i].w) return { h: list[i], o: u - list[i].start, side: side };
    return null;
  }
  var SIGN = { c: 'Sign_Cafe', b: 'Sign_Bakery', k: 'Sign_Books', r: 'Sign_Pharmacy' };
  function chooseWall(c, r, horiz, corner, hash, grid, face) {
    if (gateDist(grid, c, r) < 2.6) return null;   // the gate arch's piers stand here
    if (face === 'corner' || face === 'none') return 'F_Corner';
    if (kindOf(grid) === 'market' && r === 0 && face === 'S') return 'MH_' + ((c - 1) % 3);
    var H = houseAt(grid, c, r, face);
    if (!H) return 'F_Pier';
    var name;
    if (H.o === 0) name = 'F_Pier';
    else {
      var res = hh(H.h.id * 3 + 1, H.side.charCodeAt(0)) < 0.35;
      name = H.o === 2 ? 'F_Door' : res ? (H.o % 2 ? 'F_Res' : 'F_Shop2') : (H.o % 2 ? 'F_Shop' : 'F_Shop2');
    }
    var A = artOf(grid), code = A ? A.at(c, r) : '.';
    return SIGN[code] && name !== 'F_Pier' ? [name, SIGN[code]] : name;
  }
  // per building: the finish (cream stone, oxblood brick, sage tile), the shopfront paint and the roof (slate or copper)
  var FINISH = [[], [[8, 11], [10, 12], [9, 15]], [[8, 13], [10, 14], [9, 15]], [], [[8, 11], [10, 12], [9, 15]]];
  var SHOP = [[], [[24, 25]], [[24, 26]]], ROOFP = [[], [[19, 17], [20, 18]]];
  function wallPaint(c, r, grid, face, name) {
    if (face === 'corner' || face === 'none' || /^MH_/.test(name)) return null;
    var H = houseAt(grid, c, r, face); if (!H) return null;
    var id = H.h.id * 5 + H.side.charCodeAt(0);
    return FINISH[Math.floor(hh(id, 3) * FINISH.length)].concat(SHOP[Math.floor(hh(id, 5) * SHOP.length)], ROOFP[Math.floor(hh(id, 7) * ROOFP.length)]);
  }
  var WALLS = ['F_Shop', 'F_Shop2', 'F_Door', 'F_Res', 'F_Pier', 'F_Corner', 'MH_0', 'MH_1', 'MH_2', 'Sign_Cafe', 'Sign_Bakery', 'Sign_Books', 'Sign_Pharmacy'];

  // ---------------------------------------------------------------- symbols
  var KP = 'KIT_PARKING_';
  function kp(list) { return list.map(function (n) { return KP + n; }); }
  var CAR = { from: [48], to: [[48], [49], [52], [53], [54], [56], [57], [58], [59], [53], [54]] };   // kit-parking paint cells
  var AWNING = { from: [40, 41], to: [[40, 41], [42, 41], [43, 41], [40, 56], [42, 56]] };       // stall stripes
  function pf(size, pieces, extra) { return Object.assign({ size: size, pieces: pieces, kind: 'cover' }, extra || {}); }
  function cell(pieces, extra) { return Object.assign({ pieces: pieces, rotate: 'random90', kind: 'cover' }, extra || {}); }
  function flat(pieces, extra) { return Object.assign({ pieces: pieces, collide: false }, extra || {}); }
  var SYMBOLS = {
    'X': pf([8, 8], ['Landmark_Pavilion'], { face: 0 }),
    'Z': pf([8, 8], ['Landmark_Bandstand'], { face: 0, kind: 'step' }),
    'T': pf([3, 12], ['Tram'], { flip: true, y: 0.025, with: { Tram: ['Tram_Top'] } }),
    'Q': pf([4, 2], ['Shelter'], { orient: 'open' }),
    'K': pf([3, 3], ['Kiosk'], { flip: true }),
    'M': pf([3, 2], ['Stall_A', 'Stall_B', 'Stall_A'], { flip: true, paint: AWNING }),
    'C': pf([3, 5], kp(['Sedan', 'Hatchback', 'Sedan', 'SUV']), { flip: true, paint: CAR }),
    'V': pf([3, 6], kp(['Van']), { flip: true, paint: CAR }),
    't': pf([2, 2], ['Tree_A', 'Tree_B', 'Tree_C']),
    'F': pf([4, 4], ['Fountain'], { face: 0 }),
    'J': pf([2, 1], ['Planter_A', 'Planter_B'], { flip: true }),
    'B': pf([2, 1], ['Bench'], { orient: 'wall' }),
    'b': pf([2, 1], ['Bikes'], { flip: true }),
    'A': cell(['Morris_A', 'Morris_B']),
    'l': { pieces: ['Lamp'], kind: 'cover' },
    'y': { pieces: ['Pole'], rotate: 0, kind: 'cover' }, 'Y': { pieces: ['Pole'], rotate: Math.PI, kind: 'cover' },
    'n': { pieces: ['Pole'], rotate: -R90, kind: 'cover' }, 'u': { pieces: ['Pole'], rotate: R90, kind: 'cover' },
    'c': cell(['Cafe_A', 'Cafe_B']),
    'm': cell(['Bits_A']), 'o': cell(['Bits_B']), 'x': cell(['Produce_A', 'Produce_B']),
    'i': { pieces: ['Bollard'], kind: 'cover' },
    // street pieces (layer 0.01) and the wire (layer 0.03): the same symbols on the two layers
    'p': flat(['Pave_A', 'Pave_B'], { size: [2, 2] }),
    'k': flat(['Kerb'], { rotate: 'run' }),
    'W': flat(['Puddle_A']), 'U': flat(['Puddle_B'], { rotate: 'random90' })
  };
  // the tram track (layer 0.01) and the wire over it (layer 0.03): straight runs and the loop's quarter turns
  [['-', '|', '1', '2', '3', '4', 'Rails', 'Rails_Curve'], ['=', '!', '5', '6', '7', '8', 'Wire', 'Wire_Curve']].forEach(function (S) {
    SYMBOLS[S[0]] = flat([S[6]], { rotate: 'run' }); SYMBOLS[S[1]] = flat([S[6]], { rotate: 'run' });
    [0, -R90, Math.PI, R90].forEach(function (f, i) { SYMBOLS[S[2 + i]] = flat([S[7]], { size: [4, 4], face: f }); });
  });

  // ---------------------------------------------------------------- backdrop
  function buildCity(level, api) {
    var Z = level.zones, g = api.geo, x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9;
    Z.forEach(function (z) { x0 = Math.min(x0, z.ox); x1 = Math.max(x1, z.ox + z.w); z0 = Math.min(z0, z.oz); z1 = Math.max(z1, z.oz + z.h); });
    var cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
    g.flat([[cx - 600, cz - 600], [cx + 600, cz - 600], [cx + 600, cz + 600], [cx - 600, cz + 600]], -0.02, '#5A5E64');
    var placed = [];
    function free(x, z, hx, hz) {
      // a block never stands on a zone, a trail (lane) or the hatch room
      for (var i = 0; i < Z.length; i++) { var q = Z[i]; if (x + hx > q.ox - 0.01 && x - hx < q.ox + q.w + 0.01 && z + hz > q.oz - 0.01 && z - hz < q.oz + q.h + 0.01) return false; }
      for (i = 0; i < level.trails.length; i++) { var t = level.trails[i]; if (Math.abs(x - t.x) < hx + 3.3 && z + hz > t.z1 - 0.01 && z - hz < t.z0 + 0.01) return false; }
      if (level.hatch && Math.abs(x - level.hatch.x) < hx + 3.6 && Math.abs(z - level.hatch.z) < hz + 3.6) return false;
      for (i = 0; i < placed.length; i++) { var p = placed[i]; if (Math.abs(x - p[0]) < hx + p[2] - 0.01 && Math.abs(z - p[1]) < hz + p[3] - 0.01) return false; }
      return true;
    }
    // ring 1 (the second row out, seen over the first) is the lite block; neighbours differ in scale by 0.4 %, so
    // the sills and bands of two blocks that meet never lie in one plane
    function put(x, z, yaw, k, ring) {
      var along = Math.abs(Math.sin(yaw)) > 0.5, hx = along ? 6 : 5, hz = along ? 5 : 6;
      if (!free(x, z, hx, hz)) return;
      placed.push([x, z, hx, hz]);
      var o = (k % 5) * 0.006;   // and a few mm out and up, so no two blocks share a face plane anywhere
      api.add(ring ? 'Back_Block_C' : k % 2 ? 'Back_Block_B' : 'Back_Block_A', x + Math.sin(yaw) * o, (k % 7) * 0.005, z + Math.cos(yaw) * o, yaw, 1 + (k % 3) * 0.004);
    }
    // two rings of blocks round every zone (their street side toward it), filling the strips between the zones
    var n = 0;
    Z.forEach(function (q) {
      for (var ring = 0; ring < 2; ring++) {
        var d = 6 + ring * 12;
        var o = ring * 5;   // the second row is staggered half a block: no two gables in one plane
        for (var x = q.ox - 12 + o; x <= q.ox + q.w + 12; x += 10) { put(x, q.oz - d, Math.PI, n++, ring); put(x, q.oz + q.h + d, 0, n++, ring); }
        for (var z = q.oz - 12 + o; z <= q.oz + q.h + 12; z += 10) { put(q.ox - d, z, -R90, n++, ring); put(q.ox + q.w + d, z, R90, n++, ring); }
      }
    });
    // close the lanes: blocks hard against the lane walls between the zones and along the exit path
    level.trails.forEach(function (t) {
      for (var z = t.z1 + 5; z < t.z0; z += 10) [-1, 1].forEach(function (s) { put(t.x + s * 8.3, z, s > 0 ? R90 : -R90, n++, 0); put(t.x + s * 7.6, z, s > 0 ? R90 : -R90, n++, 0); });
    });
    // the cathedral and taller blocks out in the haze
    api.add('Back_Cathedral', cx - 70, 0, z0 - 40, 0.4, 1.0);
    for (var i = 0; i < 9; i++) {
      var a = i / 9 * Math.PI * 2 + 0.3, rr = 120 + 30 * hh(i, 9);
      api.add('Back_Far', cx + Math.cos(a) * rr * 0.8, 0, cz + Math.sin(a) * rr, a + R90, 0.9 + 0.4 * hh(i, 2));
    }
  }

  // ---------------------------------------------------------------- pieces
  var OTHER = ['GateFrame', 'GateShutter', 'TrailWall', 'TrailWall_B', 'TrailWall_C', 'Hatch', 'Stand',
    'Back_Block_A', 'Back_Block_B', 'Back_Block_C', 'Back_Cathedral', 'Back_Far'];
  var PIECES = WALLS.concat(OTHER), BORROWED = [];
  Object.keys(SYMBOLS).forEach(function (ch) {
    var d = SYMBOLS[ch], list = d.pieces.slice();
    if (d.with) Object.keys(d.with).forEach(function (k) { list = list.concat(d.with[k]); });
    list.forEach(function (p) { if (p.indexOf(KP) === 0) { if (BORROWED.indexOf(p) < 0) BORROWED.push(p); } else if (PIECES.indexOf(p) < 0) PIECES.push(p); });
  });

  IB.registerTheme({
    id: 'secondcity', name: 'Kessel Row', family: 'kit-secondcity', prefix: 'KIT_SECONDCITY_', families: ['kit-parking'],
    palette: ['#5F9C8A', '#E4D9C2', '#8C3A2D', '#4A6474'],
    // a warm sunny afternoon: deep blue overhead going honey-coloured low down, a light dusty haze
    env: {
      sky: ['#4F86C2', '#E9D9B8'], fog: { color: '#D6CDBA', near: 70, far: 260 }, sun: [0.5, 0.62, 0.42], sunColor: '#FFE1B0',
      clouds: { y: [50, 70], count: 5, scale: [2.0, 3.2], lanes: [30, 140], span: 460, speed: 0.4 }, far: 560, ceiling: null
    },
    // sandstone setts (40 x 60 cm) framed every 4.8 m by darker granite bands; the lanes are brick paving
    floor: {
      color: '#A79B86', trail: '#8E6E5C', outside: '#A79B86',
      lines: [{ dir: 'x', every: 0.6, width: 0.02, color: '#8F846F', y: 0.008 }, { dir: 'z', every: 1.2, width: 0.02, color: '#8F846F', y: 0.0105 },
        { dir: 'x', every: 4.8, width: 0.16, color: '#7E7462', y: 0.0115 }, { dir: 'z', every: 4.8, width: 0.16, color: '#7E7462', y: 0.012 }],
      trailLines: [{ dir: 'x', every: 0.25, width: 0.02, color: '#76594A', y: 0.009 }]
    },
    wall: { height: 6.0, roof: '#4D5864', facing: 'open', choose: chooseWall, paint: wallPaint },
    dataLayers: [0.02],
    symbols: SYMBOLS,
    gate: { frame: 'GateFrame', shutter: 'GateShutter', height: 3.6, shutterHeight: 3.05 },
    trail: { wall: 'TrailWall', variants: ['TrailWall', 'TrailWall_B', 'TrailWall', 'TrailWall_C'], height: 6.0 },
    hatch: 'Hatch', stand: 'Stand',
    backdrop: { build: buildCity },
    budget: { prop: 2500, landmark: 8000, total: 90000 },
    allPieces: function () { return PIECES.slice(); },
    borrowed: function () { return BORROWED.slice(); },
    levels: {
      secondcity: {
        name: 'Kessel Row',
        intro: 'Robots have taken the old tram quarter. Clear the avenue round the clock pavilion, then the market square under the hall.',
        zones: [
          { map: 'secondcity_1', label: 'Tramway Avenue', waves: [
            [['crawler', 24], ['gunner', 12], ['drone', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 15], ['drone', 6], ['gunner', 10], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['drone', 6], ['soldier', 9], ['blader', 5]]] },
          { map: 'secondcity_2', label: 'The market square', waves: [
            [['crawler', 18], ['gunner', 10], ['drone', 5], ['soldier', 6]],
            [['crawler', 16], ['drone', 7], ['gunner', 9], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['soldier', 8], ['blader', 5]],
            [['crawler', 15], ['drone', 7], ['gunner', 9], ['soldier', 6], ['blader', 5]],
            [['crawler', 17], ['gunner', 10], ['bomber', 2], ['drone', 3], ['soldier', 4], ['blader', 5]]] }
        ]
      }
    }
  });
})(typeof window !== 'undefined' ? (window.IB = window.IB || {}) : (globalThis.IB = globalThis.IB || {}));
