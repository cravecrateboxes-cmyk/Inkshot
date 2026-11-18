// Inkbolt world exporter: runs the real map builder (src/game/zones.js with every theme's own code, rooftops.js,
// doors.js) in Node and writes what it built, plus the data tables it reads, for the Godot port.
//   node tools/world/export_world.js [--src /home/user/inkbolt_/Source] [--out game/data/inkbolt/world] [--plans a,b | --all] [--tables-only]
// Output (game/data/inkbolt/world):
//   plans.json    every level plan (zones, waves), the campaign order, level tables
//   themes.json   every theme definition, data only (functions are listed under "_fn": their results are in the level files)
//   zones.json    the ASCII zone maps
//   kits.json     per kit family: GLB file and every piece (vertices, triangles, bounds, _COL / _WCOL boxes)
//   index.json    which level files exist and the kit families each needs
//   levels/<plan>.json   one built level: collision boxes, ground heights, zones (gates, spawns, pickups, mounts, doors,
//                        lifts, moving lines), trails, hatch, the scene tree (which kit piece stands where, code-built
//                        geometry) and check values computed by Inkbolt's own nav / flow field / ray code.
// Numbers that must be bit-exact are base64 Float64 / Float32 blocks ("f64:" / "f32:" / "u8:" ... prefixes).
// Nothing is written inside the Inkbolt tree.
'use strict';
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const args = process.argv.slice(2);
function arg(n, d) { const i = args.indexOf('--' + n); return i < 0 ? d : (args[i + 1] === undefined || /^--/.test(args[i + 1]) ? true : args[i + 1]); }
const SRC = arg('src', '/home/user/inkbolt_/Source');
const OUT = path.resolve(arg('out', path.join(__dirname, '../../game/data/inkbolt/world')));
const IB = require('./ib_node.js').boot(SRC);
const THREE = globalThis.THREE, Z = IB.Zones;

const b64 = (ta) => Buffer.from(ta.buffer, ta.byteOffset, ta.byteLength).toString('base64');
const blk = (ta) => (ta instanceof Float64Array ? 'f64:' : ta instanceof Float32Array ? 'f32:' : ta instanceof Uint32Array ? 'u32:' : ta instanceof Int32Array ? 'i32:' :
  ta instanceof Uint16Array ? 'u16:' : ta instanceof Int16Array ? 'i16:' : ta instanceof Uint8Array ? 'u8:' : ta instanceof Int8Array ? 'i8:' : '?:') + b64(ta);
const sha = (ta) => crypto.createHash('sha256').update(Buffer.from(ta.buffer, ta.byteOffset, ta.byteLength)).digest('hex');

// ---------- data-only copies (functions listed, not written) ----------
function dataOnly(v, fns, key, depth) {
  if (typeof v === 'function') { if (fns) fns.push(key); return undefined; }
  if (v === null || typeof v !== 'object') return typeof v === 'number' && !isFinite(v) ? null : v;
  if (depth > 12) return undefined;
  if (ArrayBuffer.isView(v)) return blk(v);
  if (Array.isArray(v)) return v.map(function (x, i) { const y = dataOnly(x, fns, key + '[' + i + ']', depth + 1); return y === undefined ? null : y; });
  const o = {};
  Object.keys(v).forEach(function (k) { if (k[0] === '_') return; const y = dataOnly(v[k], fns, key ? key + '.' + k : k, depth + 1); if (y !== undefined) o[k] = y; });
  return o;
}
function write(rel, obj, pretty) {
  const f = path.join(OUT, rel); fs.mkdirSync(path.dirname(f), { recursive: true });
  const s = JSON.stringify(obj, null, pretty ? 1 : 0); fs.writeFileSync(f, s); return s.length;
}

function tables() {
  const plans = {};
  Object.keys(IB.LEVEL_PLANS).forEach(function (k) { plans[k] = dataOnly(IB.LEVEL_PLANS[k], null, '', 0); });
  write('plans.json', { plans: plans, campaign: IB.CAMPAIGN, campaignSlots: IB.CAMPAIGN_SLOTS, levels: dataOnly(IB.LEVELS, null, '', 0), themesInfo: dataOnly(IB.THEMES, null, '', 0),
    themeOrder: IB.THEME_ORDER, minLevel: IB.MIN_LEVEL, lateWaves: IB.LATE_WAVES, bossRotation: IB.BOSS_ROTATION, bossModifiers: IB.BOSS_MODIFIERS }, true);
  const themes = {};
  Object.keys(IB.THEME_DEFS).forEach(function (k) { const fns = []; const t = dataOnly(IB.THEME_DEFS[k], fns, '', 0); delete t.levels; t._fn = fns.filter(function (f) { return f.indexOf('levels.') !== 0; }); themes[k] = t; });
  write('themes.json', themes, true);
  write('zones.json', IB.ZONE_MAPS, true);
  console.log('tables: plans', Object.keys(plans).length, 'themes', Object.keys(themes).length, 'zone maps', Object.keys(IB.ZONE_MAPS).length);
}
function kits() {
  const A = IB.Assets, out = {};
  Object.keys(IB.ASSET_FILES).filter(function (f) { return f === 'common' || f.indexOf('kit-') === 0; }).forEach(function (fam) {
    A.loadFamily(fam);
    const P = {};
    Object.keys(A.family).filter(function (n) { return A.family[n] === fam; }).sort().forEach(function (n) {
      const g = A.geo[n], nd = A.node[n];
      if (!g) { if (!/_W?COL\d*$/.test(n)) P[n] = { empty: true, pos: nd.position.toArray(), scale: nd.scale.toArray(), quat: nd.quaternion.toArray() }; return; }
      const b = g.boundingBox, s = g.boundingSphere, e = { v: g.attributes.position.count, t: g.index.count / 3, min: b.min.toArray(), max: b.max.toArray(), c: s.center.toArray(), r: s.radius };
      const cols = Z.colsOf(n);
      if (cols) e.cols = cols.map(function (c) { return { x: c.x, y: c.y, z: c.z, hx: c.hx, hy: c.hy, hz: c.hz, walk: c.walk ? 1 : 0 }; });
      P[n] = e;
    });
    out[fam] = { file: IB.ASSET_FILES[fam], baked: A.BAKED[fam] !== undefined ? A.BAKED[fam] : 0.02, pieces: P };
  });
  write('kits.json', out, false);
  console.log('kits:', Object.keys(out).length, 'families');
}

// ---------- one level ----------
function buildLevel(pid) {
  const plan = IB.LEVEL_PLANS[pid];
  if (!plan) throw new Error('no plan ' + pid);
  const fams = ['common'].concat(Z.themeFamilies(plan));
  IB.Assets.load(fams);
  const scene = new THREE.Scene();
  const level = Z.buildLevel(plan, scene);
  return { plan: plan, level: level, families: fams.filter(function (f, i) { return fams.indexOf(f) === i; }) };
}
function dumpLevel(pid, opts) {
  opts = opts || {};
  const B = buildLevel(pid), level = B.level, world = level.world, theme = level.theme, A = IB.Assets;
  const nodes = [], nodeId = new Map(), names = [], nameIx = {};
  const pix = function (n) { if (nameIx[n] === undefined) { nameIx[n] = names.length; names.push(n); } return nameIx[n]; };
  const roleOf = new Map();
  level.zones.forEach(function (z) { roleOf.set(z.group, ['zone', z.idx]); if (z.ground) roleOf.set(z.ground, ['ground', z.idx]); });
  level.trails.forEach(function (t, i) { roleOf.set(t.group, ['trail', i]); roleOf.set(t.arrows, ['arrows', i]); });
  if (level.hatch) roleOf.set(level.hatch.group, ['hatch', 0]);
  if (level.belowGroup) roleOf.set(level.belowGroup, ['below', 0]);
  (level.cloudMeshes || []).forEach(function (m, i) { roleOf.set(m, ['cloud', i]); });
  const lineParts = new Set();
  level.zones.forEach(function (z) { (z.lineMeshes || []).forEach(function (M, i) { roleOf.set(M.mesh, ['line', i]); M.parts.forEach(function (p) { lineParts.add(p); }); }); });

  function matOf(m) {
    if (!m) return null;
    if (m === Z.mat) return { k: 'ground' };
    if (m === Z.cloudMat) return { k: 'cloud', emissive: '#' + m.emissive.getHexString() };
    if (m.userData && m.userData.kind === 'toon') {
      const o = m.userData.toon, fam = m.userData.family || (o.map && o.map.family);
      return { k: m.userData.family ? 'kit' : 'toon', fam: fam || null, baked: o.baked === undefined ? null : o.baked, look: o.look || null };
    }
    if (m.isShaderMaterial) return { k: 'shader', name: m.name || '', transparent: !!m.transparent, uniforms: Object.keys(m.uniforms || {}) };
    if (m.isMeshBasicMaterial) return { k: m.vertexColors ? 'vcol' : 'unlit', fam: m.map && m.map.family || null, add: m.blending === THREE.AdditiveBlending, transparent: !!m.transparent,
      depthWrite: m.depthWrite !== false, double: m.side === THREE.DoubleSide, color: '#' + m.color.getHexString() };
    return { k: 'other', type: m.type };
  }
  function xfBlock(list) {
    // kind 0: [x, y, z, yaw] (a piece turned about Y, scale 1); kind 1: 3 basis columns + origin
    const kinds = new Uint8Array(list.length), a = [], e2 = new THREE.Euler(), q = new THREE.Quaternion(), p = new THREE.Vector3(), s = new THREE.Vector3(), chk = new THREE.Matrix4();
    list.forEach(function (P, i) {
      const e = P.m.elements;
      P.m.decompose(p, q, s); e2.setFromQuaternion(q, 'YXZ');
      const yaw = Math.atan2(e[8], e[0]);
      q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), yaw); chk.compose(p, q, new THREE.Vector3(1, 1, 1));
      let same = true; for (let k = 0; k < 16; k++) if (Math.abs(chk.elements[k] - e[k]) > 1e-12) { same = false; break; }
      if (same) a.push(e[12], e[13], e[14], yaw);
      else { kinds[i] = 1; a.push(e[0], e[1], e[2], e[4], e[5], e[6], e[8], e[9], e[10], e[12], e[13], e[14]); }
    });
    return { kinds: kinds, a: new Float64Array(a) };
  }
  // order-free fingerprint of a vertex array: the sums of x, y, z and of x^2 + y^2 + z^2 (Godot's importer reorders a piece's vertices)
  function sumOf(p) { let x = 0, y = 0, z = 0, q = 0; for (let i = 0; i < p.length; i += 3) { x += p[i]; y += p[i + 1]; z += p[i + 2]; q += p[i] * p[i] + p[i + 1] * p[i + 1] + p[i + 2] * p[i + 2]; } return [x, y, z, q]; }
  function sampleVerts(g, n) {
    const p = g.attributes.position.array, c = p.length / 3, out = [];
    for (let k = 0; k < n; k++) { const i = Math.floor((k + 0.5) / n * c); out.push(i, p[i * 3], p[i * 3 + 1], p[i * 3 + 2]); }
    return out;
  }
  function geoOf(o) {
    const g = o.geometry; if (!g) return null;
    if (g._ibSrc) return { k: 'piece', piece: pix(g._ibSrc) };
    const pos = g.attributes.position, bb = g.boundingBox || (g.computeBoundingBox(), g.boundingBox);
    const info = { v: pos.count, t: (g.index ? g.index.count : pos.count) / 3, min: bb.min.toArray(), max: bb.max.toArray(), sum: sumOf(pos.array) };
    if (g._ibPieces) {
      const X = xfBlock(g._ibPieces), paint = {};
      g._ibPieces.forEach(function (P, i) { if (P.paint) paint[i] = P.paint; });
      const out = Object.assign({ k: 'pieces', n: g._ibPieces.length, names: blk(new Uint16Array(g._ibPieces.map(function (P) { return pix(P.name); }))), kinds: blk(X.kinds), xf: blk(X.a) }, info);
      if (Object.keys(paint).length) out.paint = paint;
      if (opts.samples) out.samples = sampleVerts(g, 24);
      if (g.attributes.color && roleOf.get(o) && roleOf.get(o)[0] === 'arrows') out.arrows = true;
      return out;
    }
    if (o.isInstancedMesh) return Object.assign({ k: 'inst' }, info);   // moving-line atlases are rebuilt from the piece names
    // the city below a tower (zones.js buildCityBelow, its own shader) is large: left out unless --below
    if (o.material && o.material.isShaderMaterial && !opts.below && theme.below && pos.count > 20000) return Object.assign({ k: 'omitted', why: 'the city below a tower (zones.js buildCityBelow): export with --below' }, info);
    const at = {};
    Object.keys(g.attributes).forEach(function (k) {
      const a = g.attributes[k]; let arr = a.array, n = a.itemSize;
      if (!(arr instanceof Float32Array)) arr = new Float32Array(arr);
      let zero = true; for (let i = 0; i < arr.length; i++) if (arr[i] !== 0) { zero = false; break; }
      if (zero) return;   // e.g. aHull of geometry without outline shells
      if (k === 'color' && n === 3) { const c = new Float32Array(a.count * 4); for (let i = 0; i < a.count; i++) { c[i * 4] = arr[i * 3]; c[i * 4 + 1] = arr[i * 3 + 1]; c[i * 4 + 2] = arr[i * 3 + 2]; c[i * 4 + 3] = 1; } arr = c; n = 4; }
      at[k] = { n: n, d: blk(arr) };
    });
    return Object.assign({ k: 'raw', attr: at, index: g.index ? blk(g.index.array instanceof Uint32Array ? g.index.array : new Uint32Array(g.index.array)) : null }, info);
  }
  (function walk(o, parent) {
    if (lineParts.has(o)) return;
    const id = nodes.length, n = { id: id, p: parent, t: o.isInstancedMesh ? 'I' : o.isMesh ? 'M' : 'G' };
    nodeId.set(o, id); nodes.push(n);
    if (o.name) n.name = o.name;
    const role = roleOf.get(o); if (role) { n.role = role[0]; n.ri = role[1]; }
    if (o.position.lengthSq() > 0) n.pos = o.position.toArray();
    if (o.quaternion.x || o.quaternion.y || o.quaternion.z) n.quat = o.quaternion.toArray();
    if (o.scale.x !== 1 || o.scale.y !== 1 || o.scale.z !== 1) n.scl = o.scale.toArray();
    if (!o.visible) n.vis = 0;
    if (o.renderOrder) n.ro = o.renderOrder;
    if (o.isMesh) {
      n.mat = matOf(o.material); n.geo = geoOf(o);
      if (o.isInstancedMesh) n.count = o.count;
      const ud = {}; ['farDetail', 'staticMerge', 'yaw0', 'noShadow'].forEach(function (k) { if (o.userData[k] !== undefined) ud[k] = o.userData[k]; });
      if (Object.keys(ud).length) n.ud = ud;
    }
    o.children.forEach(function (c) { walk(c, id); });
  })(level.root, -1);

  // generic serializer for the gameplay records (zones, gates, lifts, doors, lines ...)
  const boxIds = new Map(); world.boxes.forEach(function (b) { boxIds.set(b, b.id); });
  const SKIP = { world: 1, grid: 1, nav: 1, lock: 1, rot: 1, queue: 1 };
  function ser(v, depth, stack) {
    if (typeof v === 'function' || v === undefined) return undefined;
    if (v === null || typeof v !== 'object') return typeof v === 'number' && !isFinite(v) ? (v > 0 ? 1e300 : v < 0 ? -1e300 : null) : v;
    if (boxIds.has(v)) return { box: boxIds.get(v) };
    if (nodeId.has(v)) return { node: nodeId.get(v) };
    if (v.isObject3D || v.isBufferGeometry || v.isMaterial) return undefined;
    if (v.isColor) return '#' + v.getHexString();
    if (v.isVector3) return v.toArray();
    if (v.isMatrix4) return { m4: v.elements.slice() };
    if (ArrayBuffer.isView(v)) return blk(v);
    if (stack.indexOf(v) >= 0 || depth > 9) return undefined;
    stack.push(v);
    let out;
    if (Array.isArray(v)) out = v.map(function (x) { const y = ser(x, depth + 1, stack); return y === undefined ? null : y; });
    else { out = {}; Object.keys(v).forEach(function (k) { if (SKIP[k] || k[0] === '_') return; const y = ser(v[k], depth + 1, stack); if (y !== undefined) out[k] = y; }); }
    stack.pop();
    return out;
  }
  const kinds = [], kindIx = {}, N = world.boxes.length;
  const bf = new Float64Array(N * 6), bk = new Uint8Array(N), bz = new Int16Array(N), bfl = new Uint8Array(N), bp = new Int32Array(N), extra = {};
  const STD = { id: 1, x0: 1, y0: 1, z0: 1, x1: 1, y1: 1, z1: 1, on: 1, kind: 1, zone: 1, walk: 1, noRay: 1, piece: 1, door: 1 };
  world.boxes.forEach(function (b, i) {
    bf.set([b.x0, b.y0, b.z0, b.x1, b.y1, b.z1], i * 6);
    if (kindIx[b.kind] === undefined) { kindIx[b.kind] = kinds.length; kinds.push(b.kind); }
    bk[i] = kindIx[b.kind]; bz[i] = b.zone; bfl[i] = (b.on ? 1 : 0) | (b.walk ? 2 : 0) | (b.noRay ? 4 : 0) | (b.door ? 8 : 0);
    bp[i] = b.piece ? pix(b.piece) : -1;
    Object.keys(b).forEach(function (k) { if (!STD[k]) { const y = ser(b[k], 0, []); if (y !== undefined) (extra[i] || (extra[i] = {}))[k] = y; } });
  });
  const zones = level.zones.map(function (z) {
    const o = ser(z, 0, []);
    o.map = z.plan.map;
    o.rows = z.grid.rows; o.layers = z.grid.layers.map(function (L) { return { y: L.y, rows: L.rows, data: Z.isDataLayer(theme, L) }; });
    o.doors = (z.doors || []).map(function (rec) { const d = ser(rec, 0, []); d.mounts = rec.mounts.map(function (m) { return z.mounts.indexOf(m); }); return d; });
    o.mounts = (z.mounts || []).map(function (m) { const d = ser(m, 0, []); d.lock = m.lock ? z.doors.indexOf(m.lock) : -1; return d; });
    o.elevators = z.elevators.map(function (L) { return level.elevators.indexOf(L); });
    o.lines = (z.lines || []).map(function (l) { const d = ser(l, 0, []); d.items = z.lineMeshes.indexOf(l.items); d.cleats = l.cleats ? z.lineMeshes.indexOf(l.cleats) : -1; return d; });
    o.lineMeshes = (z.lineMeshes || []).map(function (M) { return { node: nodeId.get(M.mesh), names: M.names.map(pix), count: M.mesh.count, split: M.parts.length > 0 }; });
    o.terrain = !!z.terrain;
    if (z.sunk) o.sunk = { w: z.sunk.w, h: z.sunk.h, d: blk(z.sunk.d), code: Array.from({ length: z.sunk.w * z.sunk.h }, function (_, i) { return z.sunk.code[i] || ''; }).join('|') };
    o.nav = { nx: z.nav.nx, nz: z.nav.nz, layers: z.nav.layers || 0 };
    return o;
  });
  const out = {
    format: 1, id: pid, themeId: theme.id, families: B.families, pieces: names,
    consts: { CELL: 2, NAV: 0.5, NAV_STEP: Z.NAV_STEP, NAV_LAYERS: 4, TRAIL_LEN: Z.TRAIL_LEN, BOUND_TOP: 400, MESH_TILE: Z.MESH_TILE, MESH_TILE_MIN: Z.MESH_TILE_MIN },
    theme: { showAllZones: !!theme.showAllZones, portal: !!Z.PORTAL_THEMES[theme.id], portalOver: Z.PORTAL_OVER[theme.id] || 0, portalFine: !!Z.PORTAL_FINE[theme.id], gateTop: theme._gateTop === undefined ? null : theme._gateTop,
      wallHeight: (theme.wall && theme.wall.height) || 3, gateHeight: (theme.gate && theme.gate.height) || 3.2, farDetail: !!theme.farDetail,
      below: theme.below ? { depth: theme.below.depth || 170, levels: theme.below.levels || null } : null },
    boxes: { n: N, f: blk(bf), kind: blk(bk), kinds: kinds, zone: blk(bz), flags: blk(bfl), piece: blk(bp), extra: extra },
    walkN: world.walkN, sunkFloor: !!world.sunkFloor, terrainTop: world.terrainTop || 0,
    terrains: world.terrains.map(function (T) { return { ox: T.ox, oz: T.oz, w: T.w, h: T.h, hf: blk(T.hf) }; }),
    voids: (world.voids || []).map(function (V) { return { ox: V.ox, oz: V.oz, w: V.w, h: V.h, d: blk(V.d), floor: V.floor }; }),
    zones: zones,
    trails: level.trails.map(function (t) { return ser(t, 0, []); }),
    hatch: ser(level.hatch, 0, []),
    elevators: level.elevators.map(function (L) { return ser(L, 0, []); }),
    glows: (level.glows || []).map(function (G) { return ser(G, 0, []); }),
    clouds: (level.clouds || []).map(function (c) { return ser(c, 0, []); }),
    ticks: (level.ticks || []).length,
    can: { hingeY: IB.CAN_SPLIT.CAN.hingeY, hingeZ: IB.CAN_SPLIT.CAN.hingeZ, open: IB.CAN_SPLIT.CAN.open, ready: IB.CAN_SPLIT.CAN.ready },
    extra: {},
    nodes: nodes
  };
  // anything else a module hung on the level (rooftops.js: roofZones, plugs ...)
  const LSTD = { world: 1, zones: 1, trails: 1, plan: 1, root: 1, theme: 1, tris: 1, elevators: 1, glows: 1, hatch: 1, clouds: 1, cloudMeshes: 1, ticks: 1, atlas: 1, zfight: 1, belowGroup: 1 };
  Object.keys(level).forEach(function (k) { if (!LSTD[k]) { const y = ser(level[k], 0, []); if (y !== undefined) out.extra[k] = y; } });
  out.checks = checks(level, opts.full);
  return { out: out, level: level };
}

// check values from Inkbolt's own runtime code (checks.js): big arrays become SHA-256 digests unless `full`
const ibChecks = require('./checks.js');
function checks(level, full) { return ibChecks.pack(ibChecks(IB, level), full, blk, sha); }

// ---------- main ----------
fs.mkdirSync(path.join(OUT, 'levels'), { recursive: true });
if (!arg('no-tables', false)) { tables(); kits(); }
if (arg('tables-only', false)) process.exit(0);
const FULL = [];
let list = arg('all', false) ? Object.keys(IB.LEVEL_PLANS) : (arg('plans', 'greybox,mountains,roboticslab') + '').split(',');
const index = fs.existsSync(path.join(OUT, 'index.json')) ? JSON.parse(fs.readFileSync(path.join(OUT, 'index.json'), 'utf8')) : { levels: {}, failed: {} };
index.failed = index.failed || {};
list.forEach(function (pid) {
  try {
    const t = Date.now(), D = dumpLevel(pid, { full: false, samples: true, below: !!arg('below', false) }), o = D.out;
    const bytes = write('levels/' + pid + '.json', o, false);
    index.levels[pid] = { file: 'levels/' + pid + '.json', themeId: o.themeId, families: o.families, zones: o.zones.length, boxes: o.boxes.n, nodes: o.nodes.length, ticks: o.ticks, bytes: bytes, full: FULL.indexOf(pid) >= 0,
      level: D.level.plan.level || null, name: D.level.plan.name || pid };
    delete index.failed[pid];
    console.log(pid, 'ok', (bytes / 1024 | 0) + ' KB', 'boxes', o.boxes.n, 'nodes', o.nodes.length, 'pieces', o.nodes.reduce(function (s, n) { return s + (n.geo && n.geo.k === 'pieces' ? n.geo.n : 0); }, 0), (Date.now() - t) + ' ms');
  } catch (e) { index.failed[pid] = String(e && e.message || e); console.log(pid, 'FAILED', e && e.stack || e); }
});
index.campaign = IB.CAMPAIGN;
write('index.json', index, true);
