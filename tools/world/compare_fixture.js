// Proves the Node harness (ib_node.js) builds what the real game builds: compares a browser fixture written by
// browser_dump.js with the same level built here. Collision boxes, ground masks, zones, gates, trails, hatch, every
// mesh (vertex / triangle counts, bounds, 24 sampled vertices) and all check values must be equal (floats bit-equal).
//   node tools/world/compare_fixture.js <dir with <plan>.fixture.json> [plan ...]
'use strict';
const fs = require('fs'), path = require('path');
const DIR = process.argv[2], PLANS = process.argv.length > 3 ? process.argv.slice(3) : ['greybox', 'mountains', 'roboticslab'];
const IB = require('./ib_node.js').boot(process.env.SRC || '/home/user/inkbolt_/Source');
const ibChecks = require('./checks.js'), Z = IB.Zones, THREE = globalThis.THREE;
const b64 = (ta) => Buffer.from(ta.buffer, ta.byteOffset, ta.byteLength).toString('base64');
const blk = (ta) => (ta instanceof Float64Array ? 'f64:' : ta instanceof Float32Array ? 'f32:' : ta instanceof Uint32Array ? 'u32:' : ta instanceof Int32Array ? 'i32:' : ta instanceof Uint16Array ? 'u16:' : ta instanceof Int16Array ? 'i16:' : ta instanceof Uint8Array ? 'u8:' : 'i8:') + b64(ta);
let bad = 0, total = 0;
function eq(label, a, b) {
  total++;
  const sa = JSON.stringify(a), sb = JSON.stringify(b);
  if (sa === sb) return true;
  bad++;
  let i = 0; while (i < sa.length && sa[i] === sb[i]) i++;
  console.log('  DIFF', label, '| browser:', sa.slice(Math.max(0, i - 40), i + 60), '| node:', sb.slice(Math.max(0, i - 40), i + 60));
  return false;
}
for (const pid of PLANS) {
  const F = JSON.parse(fs.readFileSync(path.join(DIR, pid + '.fixture.json'), 'utf8')), plan = IB.LEVEL_PLANS[pid], bad0 = bad, total0 = total;
  IB.Assets.load(['common'].concat(Z.themeFamilies(plan)));
  const level = Z.buildLevel(plan, new THREE.Scene()), world = level.world;
  const C = ibChecks(IB, level);
  (function walk(o) { if (!o || typeof o !== 'object') return; if (Array.isArray(o)) { o.forEach(walk); return; } Object.keys(o).forEach(k => { if (ArrayBuffer.isView(o[k])) o[k] = blk(o[k]); else walk(o[k]); }); })(C);
  const N = world.boxes.length, bf = new Float64Array(N * 6), kinds = [], bk = new Uint8Array(N), bz = new Int16Array(N), bfl = new Uint8Array(N), pieces = [];
  world.boxes.forEach((b, i) => { bf.set([b.x0, b.y0, b.z0, b.x1, b.y1, b.z1], i * 6); let k = kinds.indexOf(b.kind); if (k < 0) { k = kinds.length; kinds.push(b.kind); } bk[i] = k; bz[i] = b.zone;
    bfl[i] = (b.on ? 1 : 0) | (b.walk ? 2 : 0) | (b.noRay ? 4 : 0) | (b.door ? 8 : 0); pieces.push(b.piece || ''); });
  eq('boxes.n', F.boxes.n, N); eq('boxes.f', F.boxes.f, blk(bf)); eq('boxes.kind', F.boxes.kind, blk(bk)); eq('boxes.kinds', F.boxes.kinds, kinds); eq('boxes.zone', F.boxes.zone, blk(bz));
  eq('boxes.flags', F.boxes.flags, blk(bfl)); eq('boxes.pieces', F.boxes.pieces, pieces); eq('walkN', F.walkN, world.walkN);
  eq('terrains', F.terrains, world.terrains.map(T => ({ ox: T.ox, oz: T.oz, w: T.w, h: T.h, hf: blk(T.hf) })));
  eq('voids', F.voids, (world.voids || []).map(V => ({ ox: V.ox, oz: V.oz, w: V.w, h: V.h, d: blk(V.d), floor: V.floor })));
  const gate = (g) => g ? { x: g.x, z: g.z, w: g.w, h: g.h, sy: g.sy, kind: g.kind, box: g.box.id, open: g.open, target: g.target } : null;
  level.zones.forEach((z, i) => {
    const B = F.zones[i];
    eq('zone' + i, B, JSON.parse(JSON.stringify({ idx: z.idx, ox: z.ox, oz: z.oz, w: z.w, h: z.h, map: z.plan.map, entry: z.entry, spawns: z.spawns, pickups: z.pickups,
      mounts: (z.mounts || []).map(m => ({ x: m.x, y: m.y, z: m.z, yaw: m.yaw, kind: m.kind, piece: m.piece, fill: m.fill })), doors: (z.doors || []).length, elevators: z.elevators.length, lines: (z.lines || []).length,
      exitGate: gate(z.exitGate), entryGate: gate(z.entryGate), tris: z.tris, wallMods: (z.wallMods || []).length })));
  });
  eq('trails', F.trails, level.trails.map(t => ({ x: t.x, z0: t.z0, z1: t.z1, count: t.count, vertsPer: t.vertsPer })));
  eq('hatch', F.hatch, { x: level.hatch.x, z: level.hatch.z, r: level.hatch.r, z0: level.hatch.z0 });
  eq('gateTop', F.gateTop, level.theme._gateTop === undefined ? null : level.theme._gateTop);
  eq('tris', F.tris, level.tris);
  const lineParts = new Set(); level.zones.forEach(z => (z.lineMeshes || []).forEach(M => M.parts.forEach(p => lineParts.add(p))));
  const nodes = [];
  (function walk(o) {
    if (lineParts.has(o)) return;
    const n = { t: o.isInstancedMesh ? 'I' : o.isMesh ? 'M' : 'G', c: o.children.length };
    if (o.isMesh) {
      const g = o.geometry, p = g.attributes.position; if (!g.boundingBox) g.computeBoundingBox();
      n.v = p.count; n.tr = (g.index ? g.index.count : p.count) / 3; n.min = g.boundingBox.min.toArray(); n.max = g.boundingBox.max.toArray();
      n.pos = o.position.toArray(); n.scl = o.scale.toArray(); n.rotY = o.rotation.y; n.vis = o.visible ? 1 : 0;
      n.s = []; for (let k = 0; k < 24; k++) { const i = Math.floor((k + 0.5) / 24 * p.count); n.s.push(i, p.array[i * 3], p.array[i * 3 + 1], p.array[i * 3 + 2]); }
            { let sx = 0, sy = 0, sz = 0, sq = 0; const pa = p.array; for (let i = 0; i < pa.length; i += 3) { sx += pa[i]; sy += pa[i + 1]; sz += pa[i + 2]; sq += pa[i] * pa[i] + pa[i + 1] * pa[i + 1] + pa[i + 2] * pa[i + 2]; } n.sum = [sx, sy, sz, sq]; }
    }
    nodes.push(n); o.children.forEach(walk);
  })(level.root);
  eq('nodes.length', F.nodes.length, nodes.length);
  let nb = 0; for (let i = 0; i < Math.min(nodes.length, F.nodes.length); i++) if (JSON.stringify(F.nodes[i]) !== JSON.stringify(nodes[i])) { if (nb++ < 4) eq('node' + i, F.nodes[i], nodes[i]); else { bad++; total++; } } else total++;
  Object.keys(C).forEach(k => { if (k === 'zones') C.zones.forEach((zc, i) => Object.keys(zc).forEach(kk => { if (kk === 'flow') zc.flow.forEach((f, fi) => Object.keys(f).forEach(fk => eq('checks.zone' + i + '.flow' + fi + '.' + fk, F.checks.zones[i].flow[fi][fk], f[fk]))); else eq('checks.zone' + i + '.' + kk, F.checks.zones[i][kk], zc[kk]); })); else eq('checks.' + k, F.checks[k], C[k]); });
  console.log(pid, bad === bad0 ? 'EQUAL' : 'DIFFERENT', (total - total0) + ' comparisons,', (bad - bad0) + ' differ');
}
process.exit(bad ? 1 : 0);
