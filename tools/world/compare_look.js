// Node look export (export_look.js) against the real game in the browser (look_dump.js).
//   node tools/world/compare_look.js <dir with *.lookdump.json> <dir with look/*.json> [plan ...]
// Compares: light volume size and origin, every float cell and atlas byte, the emitters, every decal quad, the
// clutter fingerprints. Exit code 1 on a structural difference; numeric differences are printed with their size.
'use strict';
const fs = require('fs'), path = require('path');
const [DUMP, EXP] = process.argv.slice(2);
const plans = process.argv.length > 4 ? process.argv.slice(4) : fs.readdirSync(DUMP).filter((f) => /\.lookdump\.json$/.test(f)).map((f) => f.replace('.lookdump.json', ''));
const T = { f32: Float32Array, f64: Float64Array, u32: Uint32Array, u16: Uint16Array, u8: Uint8Array };
function dec(s) { const k = s.slice(0, s.indexOf(':')), b = Buffer.from(s.slice(k.length + 1), 'base64'), ab = b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength); return new T[k](ab); }
function diff(a, b) { if (a.length !== b.length) return { len: [a.length, b.length] }; let n = 0, mx = 0, at = -1; for (let i = 0; i < a.length; i++) { const d = Math.abs(a[i] - b[i]); if (d > 0) n++; if (d > mx) { mx = d; at = i; } } return { n: n, max: mx, at: at, of: a.length }; }
let bad = 0;
plans.forEach(function (p) {
  const D = JSON.parse(fs.readFileSync(path.join(DUMP, p + '.lookdump.json'), 'utf8')), E = JSON.parse(fs.readFileSync(path.join(EXP, 'look', p + '.json'), 'utf8'));
  const g = D.grid, h = E.grid, line = [p + ':'];
  if (g.W !== h.W || g.H !== h.H || g.n !== h.n || g.ox !== h.ox || g.oz !== h.oz) { bad++; line.push('GRID SHAPE DIFFERS', JSON.stringify([g.W, g.H, g.n, g.ox, g.oz]), JSON.stringify([h.W, h.H, h.n, h.ox, h.oz])); }
  else {
    const da = dec(g.data), db = dec(h.data), ba = dec(g.bytes), bb = dec(h.bytes);
    const rgb = { n: 0, max: 0 }, sky = { n: 0, max: 0, cells: [] };
    for (let i = 0; i < da.length; i++) { const d = Math.abs(da[i] - db[i]); if (i % 4 === 3) { if (d > 1e-6) { sky.n++; if (sky.cells.length < 6) sky.cells.push([(i >> 2) % g.W, ((i >> 2) / g.W | 0) % g.H, (i >> 2) / (g.W * g.H) | 0, da[i].toFixed(3), db[i].toFixed(3)]); } sky.max = Math.max(sky.max, d); } else { if (d > 1e-6) rgb.n++; rgb.max = Math.max(rgb.max, d); } }
    line.push('grid ' + g.W + 'x' + g.H + 'x' + g.n, 'light cells differing', rgb.n, 'max', rgb.max.toExponential(2), '| sky cells differing', sky.n, 'max', sky.max.toFixed(3), JSON.stringify(sky.cells), '| atlas bytes', JSON.stringify(diff(ba, bb)));
  }
  const la = D.lights, lb = E.lights;
  if (la.length !== lb.length) { bad++; line.push('LIGHT COUNT', la.length, lb.length); }
  else { let mx = 0; la.forEach(function (l, i) { ['x', 'y', 'z', 's', 'r', 'g', 'b', 'ny', 'lamp'].forEach(function (k, j) { mx = Math.max(mx, Math.abs(l[k] - lb[i][j])); }); }); line.push('| lights', la.length, 'max diff', mx.toExponential(2)); }
  D.dress.zones.forEach(function (z, i) {
    const e = E.zones[i];
    if (!!z.decals !== !!e.decals) { bad++; line.push('zone', i, 'DECALS PRESENT', !!z.decals, !!e.decals); }
    else if (z.decals) { const r = ['p', 'n', 'c', 'uv', 'idx'].map(function (k) { const d = diff(dec(z.decals[k]), dec(e.decals[k])); if (d.len) bad++; return k + ' ' + (d.len ? 'LEN ' + d.len : d.max.toExponential(1)); }); line.push('| zone ' + i + ' decals', dec(z.decals.idx).length / 6, r.join(', ')); }
    if (!!z.clutter !== !!e.clutter) { bad++; line.push('zone', i, 'CLUTTER PRESENT', !!z.clutter, !!e.clutter); }
    else if (z.clutter) { const s = z.clutter.sum.map(function (v, k) { return Math.abs(v - e.clutter.sum[k]); }); if (z.clutter.v !== e.clutter.v || z.clutter.t !== e.clutter.t) bad++; line.push('clutter v', z.clutter.v, e.clutter.v, 'sum diff', Math.max.apply(null, s).toExponential(1)); }
  });
  console.log(line.join(' '));
});
process.exit(bad ? 1 : 0);
