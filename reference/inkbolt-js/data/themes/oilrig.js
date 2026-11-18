/* Theme: Kestrel Bank Alpha (kit-oilrig) -- a made-up North Sea production platform in the low gold sun of a
   clearing storm: two 65 x 65 m decks on steel jackets 26 m over a teal-grey sea, joined by truss bridges. Grey-green
   deck plate with yellow walkway lines, galvanised railings and wind walls round the deck edges, orange module steel,
   the drilling derrick over the first deck, the helideck and the white quarters on the second, the flare burning at
   the end of its boom over the sea. Two zones; the player travels north.
   1 The drilling and process deck: the derrick (landmark: the substructure people fight under, round the BOP stack,
     the drill floor and doghouse at 6 m, the 36 m lattice mast with its racking board and crown) in the middle of
     the north half; the well bay in the west (nine wellhead trees in three rows over their grating, a pipe run south
     of them); the process deck in the north-east under the 4 m walkway deck (two separators, pumps, deck columns;
     two stairs, one from the south, one from the derrick side); vertical vessels, a pump and the pipe runs south of
     it; the deck crane on the east edge; two lifeboats in their davits on the west rail; the laydown area in the
     south-west (containers, a cargo basket, totes, drums on spill pallets, crates, gas racks); the muster point by
     the entry.
   2 The helideck and utilities deck: the helideck on its columns in the middle (landmark: a 4 m deck with its
     touchdown circle, H, perimeter lights, safety nets and windsock; two stairs) with the crew helicopter parked on
     it; the white quarters block along the east edge (doors, vents, the roof rail); two turbine generator packages
     and a switch-room container in the north-west, vessels and a pump in the north-east, the crane and two lifeboats
     on the west rail, the helifuel skid, containers and baskets in the south.
   Built by blender/fam_kit_oilrig.py (or_*.py, shared shapes nk_lib.py); zone layers by tools/oilrig_zones.py.

   Floor plan symbols (1 cell = 1 m; prefab sizes [x, z] as modelled; built-ins # S P E G a h):
     # deck edge (railings, wind walls, the quarters front on zone 2's east edge; wall chooser below)
     H derrick [10,10] (landmark, with Landmark_DerrickTop)   X helideck [14,14] (landmark)   W wellhead tree [2,2]
     V separator [8,3]   T vertical vessel [3,3]   p pump skid [3,2]   = pipe run [2,1] (flanged spools)
     C cargo container [6,3]   B cargo basket [6,3]   g gas bottle rack [2,1]   U turbine package [6,3]
     R equipment room [6,4] (repainted per copy)   F helifuel skid [3,2]   K deck crane [4,4] (boom over the deck, back to the edge)   L lifeboat [7,3] (back to the
     edge)   d drums   c crates   u IBC tote   o hose reel   m fire monitor   w cable reel   i deck column
     s stair [2,7] rising north   k stair [7,2] rising east   j stair [7,2] rising west (to the 4 m decks)
   "@layer 0.01" floor marks: ^ walkway line (runs)   / hatching   % grating panel   M muster point [3,3]
   "@layer 0.02" wall-art codes on the edge cells (data): r life ring   l flood light   f life rafts   w wind wall
     n no-smoking wind wall   m muster wind wall   D quarters door   P quarters panel
   "@layer 2.55": C a second container stacked on a first
   "@layer 4": D walkway deck   + deck rail (links)   Q helicopter [5,12] (on the helideck); deck props d c u w g
   Deck pass (backdrop.build, no collision): painted walkway lanes gate to gate, chequer plate round the equipment,
   drains on a grid, kick plates round the well bay, the production header over the trees, the laydown area under the
   crane's hook (blender/or_pass.py); '=' is a pipe-rack run (a bent on every third module).
   Backdrop (backdrop.build, kit-oilrigfar): the sea to the haze (water tiles over a sea plane), the quarters' escape
   stair and lifeboat davits, the jacket legs and brace bays under both decks and
   under the hatch platform, the bridge girders under the trails, the rest of the quarters block behind zone 2's east
   edge, the flare boom off zone 2's west edge with its flickering flame, a far platform on the horizon, the standby
   vessel, gulls and sea glints (kit-cargoship pieces). */
(function (IB) {
  'use strict';
  var R90 = Math.PI / 2, SEA = -26, KF = 'KIT_OILRIGFAR_';
  function hh(a, b) { var h = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return h - Math.floor(h); }

  // ---------------------------------------------------------------- walls
  function kindOf(g) {   // zone 2 holds the helideck
    if (g._orK === undefined) { g._orK = 'process'; for (var r = 0; r < g.h; r++) if (g.rows[r].indexOf('X') >= 0) { g._orK = 'heli'; break; } }
    return g._orK;
  }
  function artOf(grid) {
    if (grid._orA === undefined) { grid._orA = null; (grid.layers || []).forEach(function (l) { if (Math.abs(l.y - 0.02) < 1e-6) grid._orA = l; }); }
    return grid._orA;
  }
  function gateDist(g, c, r) {
    if (r !== 0 && r !== g.h - 1) return 99;
    var ch = r === 0 ? 'G' : 'E', a = -1, b = -1;
    for (var x = 0; x < g.w; x++) if (g.at(x, r) === ch) { if (a < 0) a = x; b = x; }
    return a < 0 ? 99 : Math.abs(c + 0.5 - (a + b + 1) / 2);
  }
  var ART = { r: 'Rail_Ring', l: 'Rail_Lamp', f: 'Rail_Raft', w: 'Wind_A', n: 'Wind_NoSmoke', m: 'Wind_Muster' };
  // the corner post sits at the inner corner of the cell: turn the NW-modelled piece to the corner it stands in
  function cornerTurn(c, r, g) { var n = r < g.h / 2, w = c < g.w / 2; return n ? (w ? 0 : -R90) : (w ? R90 : Math.PI); }
  function chooseWall(c, r, horiz, corner, hash, grid, face) {
    if (gateDist(grid, c, r) < 2.6) return null;   // the gate frame's legs stand here
    var quarters = kindOf(grid) === 'heli' && c === grid.w - 1;
    if (face === 'corner' || face === 'none') return { piece: quarters ? 'LQ_Corner' : 'Corner', turn: cornerTurn(c, r, grid) };
    var A = artOf(grid), code = A ? A.at(c, r) : '.';
    if (quarters) return code === 'D' ? 'LQ_Door' : code === 'P' ? 'LQ_Panel' : r % 2 ? 'LQ_Blank' : 'LQ_Win';   // a window every other metre
    return ART[code] || 'Rail_A';
  }
  var WALLS = ['Rail_A', 'Rail_Ring', 'Rail_Lamp', 'Rail_Raft', 'Wind_A', 'Wind_NoSmoke', 'Wind_Muster', 'Corner',
    'LQ_Win', 'LQ_Blank', 'LQ_Panel', 'LQ_Door', 'LQ_Corner'];

  // ---------------------------------------------------------------- paint jobs (palette cells: or_base.py order)
  // containers and baskets: the operator red (22, 23) or blue / teal / green / orange
  var BOX = { from: [22, 23], to: [[22, 23], [26, 27], [28, 29], [24, 25], [20, 21], [22, 23], [26, 27]] };
  // separators: the blue band (26) or green / teal / orange
  var BAND = { from: [26], to: [[26], [24], [28], [20]] };
  // equipment rooms: blue cladding (26, 27) or orange / green / teal
  var ROOM = { from: [26, 27], to: [[26, 27], [20, 21], [24, 25], [28, 29]] };
  // wellhead trees: the yellow body (36) or green / red
  var TREE = { from: [36], to: [[36], [36], [37], [22]] };

  function pf(size, pieces, extra) { return Object.assign({ size: size, pieces: pieces, kind: 'cover' }, extra || {}); }
  function cell(pieces, extra) { return Object.assign({ pieces: pieces, rotate: 'random90', kind: 'cover' }, extra || {}); }
  function flat(pieces, extra) { return Object.assign({ pieces: pieces, collide: false }, extra || {}); }

  var SYMBOLS = {
    // ---- zone landmarks
    'H': pf([10, 10], ['Landmark_Derrick'], { face: 0, with: { Landmark_Derrick: ['Landmark_DerrickTop'] } }),
    'X': pf([14, 14], ['Landmark_Helideck'], { face: 0 }),
    // ---- process equipment
    'W': pf([2, 2], ['Wellhead'], { flip: true, paint: TREE, with: { Wellhead: ['Wellhead_Slot'] } }),
    'V': pf([8, 3], ['Separator'], { flip: true, paint: BAND, with: { Separator: ['Separator_Pipes'] } }),
    'T': pf([3, 3], ['VTank'], { flip: true, with: { VTank: ['VTank_Top'] } }),
    'p': pf([3, 2], ['Pump'], { flip: true }),
    '=': pf([2, 1], ['Pipes', 'Pipes_R', 'Pipes'], { flip: true }),   // the pipe rack: a bent on about one module in three
    'U': pf([6, 3], ['Turbine'], { flip: true }),
    'R': pf([6, 4], ['Module'], { flip: true, paint: ROOM }),
    'F': pf([3, 2], ['FuelSkid'], { flip: true }),
    // ---- cargo and deck gear
    'C': pf([6, 3], ['Cont_A'], { flip: true, paint: BOX }),
    'B': pf([6, 3], ['Cont_Basket'], { flip: true, paint: BOX }),
    'g': pf([2, 1], ['GasRack'], { flip: true }),
    'K': pf([4, 4], ['Crane'], { orient: 'wall', with: { Crane: ['Crane_Boom'] } }),
    'L': pf([7, 3], ['Lifeboat'], { orient: 'wall' }),
    'd': cell(['Drums_A', 'Drums_B', 'Drums_C']),
    'c': cell(['Crate_A', 'Crate_B']),
    'u': cell(['Tote']),
    'o': cell(['HoseReel']),
    'm': cell(['Monitor']),
    'w': cell(['CableReel']),
    'i': { pieces: ['DeckColumn'], kind: 'cover' },
    // ---- the 4 m decks: stairs, the walkway deck and its rails, the helicopter on the helideck
    's': pf([2, 7], ['Stair'], { face: 0, kind: 'step' }),
    'k': pf([2, 7], ['Stair'], { face: -R90, kind: 'step' }),
    'j': pf([2, 7], ['Stair'], { face: R90, kind: 'step' }),
    'D': { deck: { thick: 0.4, color: '#727B78', edge: '#F2C230', under: '#5E6964', with: '*' } },
    '+': { pieces: ['RailHalf'], full: 'RailFull', links: '+', post: 'RailPost', kind: 'wall' },
    'Q': pf([5, 12], ['Helicopter'], { face: 0 }),
    // ---- floor marks (layer 0.01)
    '^': flat(['F_Line'], { rotate: 'run' }),
    '/': flat(['F_Hatch']),
    '%': flat(['F_Grate']),
    'M': flat(['F_Muster'], { size: [3, 3] })
  };

  // ---------------------------------------------------------------- the backdrop: sea, jackets, bridges, flare
  function buildRig(level, api) {
    var THREE = (typeof window !== 'undefined' && window.THREE) || globalThis.THREE;
    var Z = level.zones, hash = api.hash, x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9;
    Z.forEach(function (z) { x0 = Math.min(x0, z.ox); x1 = Math.max(x1, z.ox + z.w); z0 = Math.min(z0, z.oz); z1 = Math.max(z1, z.oz + z.h); });
    if (level.hatch) z0 = Math.min(z0, level.hatch.z - 6);
    var cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
    // the sea: 100 m swell tiles round the platform (two patterns, turned), and the open sea on to the horizon a
    // plain swell-coloured plane under them, so the water shows past the rails from eye height (the haze only far out)
    api.geo.flat([[cx - 3000, cz - 3000], [cx + 3000, cz - 3000], [cx + 3000, cz + 3000], [cx - 3000, cz + 3000]], SEA - 0.9, '#2D5F70');
    for (var i = -4; i <= 4; i++) for (var j = -5; j <= 5; j++) {
      var tx = cx + i * 100, tz = cz + j * 100;
      api.add(KF + (hash(i + 9, j + 9) < 0.5 ? 'Sea_A' : 'Sea_B'), tx, SEA, tz, Math.floor(hash(i + 3, j + 7) * 4) * R90, 1);
    }
    // jackets: eight legs round each deck (one with the boat landing), the brace bays between them
    Z.forEach(function (z, zi) {
      var xs = [z.ox + 0.5, z.ox + z.w / 2, z.ox + z.w - 0.5], zs = [z.oz + 0.5, z.oz + z.h / 2, z.oz + z.h - 0.5];
      for (var a = 0; a < 3; a++) for (var b = 0; b < 3; b++) {
        if (a === 1 && b === 1) continue;
        var land = zi === 0 ? (a === 2 && b === 2) : (a === 0 && b === 1);
        // the leg is battered toward its local (+x, -z): turn it to lean out from the deck's centre
        api.add(land ? KF + 'Jacket_Landing' : KF + 'Jacket_Leg', xs[a], 0, zs[b], -Math.PI / 4 - Math.atan2(b - 1, a - 1), 1);
      }
      for (var s = 0; s < 2; s++) {
        api.add(KF + 'Jacket_Bay', (xs[s] + xs[s + 1]) / 2, 0, zs[0], 0, 1);
        api.add(KF + 'Jacket_Bay', (xs[s] + xs[s + 1]) / 2, 0, zs[2], Math.PI, 1);
        api.add(KF + 'Jacket_Bay', xs[0], 0, (zs[s] + zs[s + 1]) / 2, R90, 1);
        api.add(KF + 'Jacket_Bay', xs[2], 0, (zs[s] + zs[s + 1]) / 2, -R90, 1);
      }
    });
    // the bridge girders under every trail (12 m spans) and under the exit path, the hatch platform
    level.trails.forEach(function (t) {
      for (var zz = t.z1; zz < t.z0 - 0.01; zz += 2) {
        if (level.hatch && Math.abs(zz + 1 - level.hatch.z) < 4.5 && Math.abs(t.x - level.hatch.x) < 4.5) continue;   // the hatch platform's own deck
        api.add(KF + 'Bridge_Under', t.x, 0, zz + 1, 0, 1);
      }
    });
    if (level.hatch) api.add(KF + 'Hatch_Under', level.hatch.x, 0, level.hatch.z, 0, 1);
    // the rest of the quarters block behind zone 2's east edge
    var Z2 = Z[Z.length - 1];
    api.add(KF + 'LQ_Block', Z2.ox + Z2.w, 0, Z2.oz + Z2.h / 2, 0, 1);
    // the flare boom off zone 2's west edge, the far platform, the standby vessel
    var fx = Z2.ox - 1, fz = Z2.oz + 14;
    api.add(KF + 'Flare_Boom', fx, -1.0, fz, -R90, 1);
    api.add(KF + 'Far_Rig', cx - 330, 0, cz - 260, 0.7, 1.3);
    api.add(KF + 'Supply_Ship', x1 + 110, SEA, cz + 40, 2.6, 1);
    // the quarters' front: the external escape stair and two lifeboats in their davits over the deck
    var LX = Z2.ox + Z2.w - 0.5;
    api.add(KF + 'LQ_Stair', LX, 0, Z2.oz + 25, -R90, 1);
    api.add(KF + 'LQ_Davit', LX, 0, Z2.oz + 34, -R90, 1);
    api.add(KF + 'LQ_Davit', LX, 0, Z2.oz + 43, -R90, 1);
    deckPass(level, api);
    if (!THREE || !IB.Assets || !level.root) return;
    var TH = IB.THEME_DEFS.oilrig, A = IB.Assets;
    function mesh(name) {
      var full = IB.themePiece(TH, name), geo = A.get(full);
      return geo ? new THREE.Mesh(geo, A.material(full)) : null;
    }
    function inst(name, n) {
      var full = IB.themePiece(TH, name), geo = A.get(full);
      if (!geo) return null;
      var im = new THREE.InstancedMesh(geo, A.material(full), n);
      im.frustumCulled = false; level.root.add(im); return im;
    }
    // the flame flickers and leans with the wind; the boom's tip is FLARE_TIP in or_back.py (60 m out, 20 degrees up)
    var flame = mesh(KF + 'Flare_Flame'), tipX = fx - (60 * Math.cos(20 * Math.PI / 180) + 0.8), tipY = -1.0 + 60 * Math.sin(20 * Math.PI / 180) + 6.6;
    if (flame) { flame.position.set(tipX, tipY, fz); flame.rotation.y = -R90; level.root.add(flame); }
    // gulls wheeling round the derrick and the quarters, sea glints blinking under the decks (kit-cargoship pieces)
    var NGU = 8, gu = inst('KIT_CARGOSHIP_Gull', NGU), gulls = [];
    for (i = 0; i < NGU; i++) gulls.push({ cx: cx + (hash(i, 801) - 0.5) * 80, cz: (i < 4 ? Z[0].oz + 20 : Z2.oz + 30) + (hash(i, 802) - 0.5) * 30,
      r: 14 + hash(i, 803) * 22, y: 16 + hash(i, 804) * 22, w: (0.16 + hash(i, 805) * 0.12) * (i % 2 ? 1 : -1), ph: hash(i, 806) * 6.28 });
    var NG = 160, gl = inst('KIT_CARGOSHIP_Sea_Glint', NG), glints = [];
    for (i = 0; i < NG; i++) {
      var ang = hash(i, 601) * 6.28, d = 40 + Math.pow(hash(i, 602), 1.3) * 160;
      glints.push({ x: cx + Math.cos(ang) * d, z: cz + Math.sin(ang) * d * 1.3, ph: hash(i, 603) * 6.28, sp: 0.5 + hash(i, 604) * 0.8, s: 1.0 + hash(i, 605) * 1.6, yaw: hash(i, 606) * 6.28 });
    }
    var _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _p = new THREE.Vector3(), _s = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0);
    api.tick(function (dt, t) {
      if (flame) {
        var f = 1 + 0.08 * Math.sin(t * 7.3) + 0.05 * Math.sin(t * 13.1 + 1.7) + 0.04 * Math.sin(t * 3.1);
        flame.scale.set(1 + 0.05 * Math.sin(t * 5.7), f, 1 + 0.05 * Math.sin(t * 6.4 + 2.0));
        flame.rotation.z = 0.05 * Math.sin(t * 1.3);
      }
      if (gu) {
        for (var a = 0; a < gulls.length; a++) {
          var U = gulls[a], an = U.ph + t * U.w;
          _p.set(U.cx + Math.cos(an) * U.r, U.y + Math.sin(t * 0.5 + U.ph) * 1.5, U.cz + Math.sin(an) * U.r);
          _q.setFromAxisAngle(UP, -an + (U.w > 0 ? Math.PI : 0)); _s.set(1.6, 1.6, 1.6);
          gu.setMatrixAt(a, _m.compose(_p, _q, _s));
        }
        gu.instanceMatrix.needsUpdate = true;
      }
      if (gl) {
        for (var b = 0; b < glints.length; b++) {
          var G = glints[b], sc = Math.max(0, Math.sin(t * G.sp + G.ph)) * G.s;
          _q.setFromAxisAngle(UP, G.yaw); _p.set(G.x, SEA + 0.25, G.z); _s.set(sc + 0.001, 1, sc + 0.001);
          gl.setMatrixAt(b, _m.compose(_p, _q, _s));
        }
        gl.instanceMatrix.needsUpdate = true;
      }
    });
  }

  /* the deck pass (no collision, gameplay untouched): painted walkway lanes down the deck from gate to gate,
     chequer-plate panels round the equipment, deck drains on a grid, kick plates round the open well bay, the
     production header slung over each row of wellhead trees, the laydown area painted under the crane's hook */
  function deckPass(level, api) {
    level.zones.forEach(function (Z) {
      var g = Z.grid, L = (g.layers || [])[0], hv = api.hash, used = {};
      function free(c, r) { return g.at(c, r) === '.' && (!L || L.at(c, r) === '.') && !used[c + ',' + r]; }
      function rect(c0, r0, w, h) { for (var r = r0; r < r0 + h; r++) for (var c = c0; c < c0 + w; c++) if (!free(c, r)) return false; return true; }
      function take(c0, r0, w, h) { for (var r = r0; r < r0 + h; r++) for (var c = c0; c < c0 + w; c++) used[c + ',' + r] = 1; }
      function near(c, r, set, d) { for (var dr = -d; dr <= d; dr++) for (var dc = -d; dc <= d; dc++) if (set.indexOf(g.at(c + dc, r + dr)) >= 0) return true; return false; }
      var gc = -1;
      for (var x = 0; x < g.w; x++) if (g.at(x, 0) === 'G') { gc = x + 1; break; }
      // the walkway lane from the entry gate to the exit gate (runs of four or more free cells)
      if (gc > 0) {
        var run = [];
        var flush = function () { if (run.length >= 4) run.forEach(function (r) { api.add('F_Line', Z.ox + gc + 0.5, 0.01, Z.oz + r + 0.5, R90, 1); }); run = []; };
        for (var r = 1; r < g.h - 1; r++) { if (free(gc, r) && free(gc - 1, r) && free(gc + 1, r)) run.push(r); else flush(); }
        flush();
      }
      // chequer plate round the process equipment, drains on an 8 m grid
      for (var r2 = 2; r2 < g.h - 5; r2 += 3) for (var c2 = 2; c2 < g.w - 3; c2 += 2) {
        if (Math.abs(c2 - gc) < 3 || !rect(c2, r2, 2, 3) || hv(c2 * 3, r2 * 7) > 0.55 || !near(c2, r2 + 1, 'WpVTUsjkFKR=H', 2)) continue;
        take(c2 - 1, r2 - 1, 4, 5);
        api.add('F_Tread', Z.ox + c2 + 1, 0.009, Z.oz + r2 + 1.5, 0, 1);
      }
      for (var r3 = 4; r3 < g.h - 3; r3 += 8) for (var c3 = 4; c3 < g.w - 3; c3 += 8) {
        if (!rect(c3, r3 - 1, 1, 2) || Math.abs(c3 - gc) < 2) continue;
        take(c3 - 1, r3 - 2, 3, 4);
        api.add('F_Drain', Z.ox + c3 + 0.5, 0.012, Z.oz + r3, 0, 1);
      }
      // the well bay: kick plates round the trees, a gap every few metres; the header over each row of trees
      var W = [];
      for (var r4 = 0; r4 < g.h; r4++) for (var c4 = 0; c4 < g.w; c4++) if (g.at(c4, r4) === 'W' && g.at(c4 - 1, r4) !== 'W' && g.at(c4, r4 - 1) !== 'W') W.push([c4, r4]);
      if (W.length) {
        var a0 = 1e9, a1 = -1e9, b0 = 1e9, b1 = -1e9;
        W.forEach(function (w) { a0 = Math.min(a0, w[0]); a1 = Math.max(a1, w[0] + 2); b0 = Math.min(b0, w[1]); b1 = Math.max(b1, w[1] + 2); });
        a0 -= 2; a1 += 1; b0 -= 2; b1 += 1;
        for (var c5 = a0; c5 <= a1; c5++) [b0, b1].forEach(function (rr, k) {
          if ((c5 - a0) % 6 === 3 || !free(c5, rr)) return;
          api.add('F_Kick', Z.ox + c5 + 0.5, 0, Z.oz + rr + (k ? 0.08 : 0.92), 0, 1);
        });
        for (var r5 = b0 + 1; r5 < b1; r5++) [a0, a1].forEach(function (cc, k) {
          if ((r5 - b0) % 6 === 3 || !free(cc, r5)) return;
          api.add('F_Kick', Z.ox + cc + (k ? 0.08 : 0.92), 0, Z.oz + r5 + 0.5, R90, 1);
        });
        W.forEach(function (w) {
          if (W.some(function (q) { return q[1] === w[1] && q[0] === w[0] + 6; })) api.add('Header', Z.ox + w[0] + 4, 0, Z.oz + w[1] + 1, 0, 1);
        });
      }
      // the laydown area under the crane's hook (the boom luffed over the deck, the slung load 21.5 m out)
      for (var r6 = 0; r6 < g.h; r6++) for (var c6 = 0; c6 < g.w; c6++) {
        if (g.at(c6, r6) !== 'K' || g.at(c6 - 1, r6) === 'K' || g.at(c6, r6 - 1) === 'K') continue;
        var dir = c6 + 2 > g.w / 2 ? -1 : 1, lx = c6 + 2 + dir * 22.5, lz = r6 + 2;
        if (rect(Math.round(lx - 3), Math.round(lz - 2), 6, 4)) api.add('F_Laydown', Z.ox + lx, 0.0175, Z.oz + lz, 0, 1);
      }
    });
  }

  // ---------------------------------------------------------------- pieces
  var OTHER = ['GateFrame', 'GateShutter', 'TrailWall', 'TrailWall_B', 'TrailWall_C', 'Hatch', 'Stand', 'RailFull', 'RailHalf', 'RailPost',
    'F_Tread', 'F_Drain', 'F_Kick', 'F_Laydown', 'Header'];
  var BORROWED = ['KIT_CARGOSHIP_Gull', 'KIT_CARGOSHIP_Sea_Glint'];
  // kit-oilrigfar: the sea, the jackets and bridges under the decks, the flare, the far rig and ship, the quarters block,
  // its escape stair and lifeboat davits
  ['Sea_A', 'Sea_B', 'Jacket_Leg', 'Jacket_Landing', 'Jacket_Bay', 'Bridge_Under', 'Hatch_Under', 'LQ_Block', 'Flare_Boom', 'Flare_Flame', 'Far_Rig',
    'Supply_Ship', 'LQ_Stair', 'LQ_Davit'].forEach(function (n) { BORROWED.push(KF + n); });
  var PIECES = WALLS.concat(OTHER);
  Object.keys(SYMBOLS).forEach(function (ch) {
    var d = SYMBOLS[ch];
    if (d.deck) return;
    var list = d.pieces.concat(d.full ? [d.full] : [], d.post ? [d.post] : []);
    if (d.with) Object.keys(d.with).forEach(function (n) { list = list.concat(d.with[n]); });
    list.forEach(function (n) { if (PIECES.indexOf(n) < 0) PIECES.push(n); });
  });

  IB.registerTheme({
    id: 'oilrig', name: 'Kestrel Bank Alpha', family: 'kit-oilrig', prefix: 'KIT_OILRIG_', families: ['kit-cargoship', 'kit-oilrigfar'],
    palette: ['#E8742A', '#F2C230', '#7E8A84', '#2C5E72'],
    // the low gold sun of a clearing storm: slate-blue cloud to a warm horizon, sea haze; far plane for the far rig
    env: {
      sky: ['#56738F', '#E8C7A0'], fog: { color: '#B9BDB0', near: 320, far: 1700, tierScale: true }, sun: [-0.55, 0.42, 0.5], sunColor: '#FFD9A8',
      clouds: { y: [46, 70], count: 5, scale: [1.8, 3.2], lanes: [40, 140], span: 520, speed: 1.2 }, far: 1800, ceiling: null
    },
    // dark steel deck plate welded in 1.5 x 3 m plates; the bridges are grating
    floor: {
      color: '#66726F', trail: '#6F7774', outside: '#66726F', checker: { every: 3, color: '#6E7A76' },
      lines: [{ dir: 'x', every: 1.5, width: 0.035, color: '#4E5957', y: 0.008 }, { dir: 'z', every: 3, width: 0.035, color: '#4E5957', y: 0.0105 }],
      trailLines: [{ dir: 'x', every: 0.25, width: 0.05, color: '#5E6662', y: 0.009 }, { dir: 'z', every: 1.0, width: 0.05, color: '#8C9590', y: 0.0105 }]
    },
    wall: { height: 3.0, roof: '#C4CACB', facing: 'open', choose: chooseWall },
    dataLayers: [0.02],
    symbols: SYMBOLS,
    gate: { frame: 'GateFrame', shutter: 'GateShutter', height: 3.6, shutterHeight: 3.05 },
    trail: { wall: 'TrailWall', variants: ['TrailWall', 'TrailWall_B', 'TrailWall', 'TrailWall_C'], height: 3.0 },
    hatch: 'Hatch', stand: 'Stand',
    backdrop: { build: buildRig },
    budget: { prop: 2500, landmark: 8000, total: 90000 },
    allPieces: function () { return PIECES.slice(); },
    borrowed: function () { return BORROWED.slice(); },
    levels: {
      oilrig: {
        name: 'Kestrel Bank Alpha',
        intro: 'The robots have seized an oil platform far out at sea. Fight across the drilling deck under the derrick, then over the bridge to the helideck and the quarters.',
        zones: [
          // the drilling and process deck: the derrick, the well bay, the walkway over the separators, the laydown
          { map: 'oilrig_1', label: 'The drilling deck', waves: [
            [['crawler', 24], ['gunner', 12], ['drone', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 15], ['drone', 6], ['gunner', 10], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['drone', 4], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['drone', 6], ['soldier', 9], ['blader', 4]]] },
          // the helideck and utilities deck: the helideck, the quarters, the turbines and the laydown
          { map: 'oilrig_2', label: 'The helideck', waves: [
            [['crawler', 18], ['gunner', 10], ['drone', 5], ['soldier', 6], ['blader', 1]],
            [['crawler', 16], ['drone', 8], ['gunner', 9], ['soldier', 7], ['blader', 5]],
            [['crawler', 16], ['gunner', 10], ['bomber', 2], ['soldier', 8], ['blader', 5]],
            [['crawler', 15], ['drone', 7], ['gunner', 9], ['soldier', 6], ['blader', 5]],
            [['crawler', 17], ['gunner', 10], ['bomber', 2], ['drone', 3], ['soldier', 3], ['blader', 4]]] }
        ]
      }
    }
  });
})(typeof window !== 'undefined' ? (window.IB = window.IB || {}) : (globalThis.IB = globalThis.IB || {}));
