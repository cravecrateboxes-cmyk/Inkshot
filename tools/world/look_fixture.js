// Check values for game/scenes/bench/zones_look_tests.tscn, taken from the real game's look dump (look_dump.js).
//   node tools/world/look_fixture.js <dir with *.lookdump.json> [out = game/scenes/bench/zones_look_fixture.json]
// Per plan: the shared look uniforms (IB.Look.U), fog, ink widths, floor class, sky uniforms, the sun shadow set-up
// (map size, bias, matrix at the spawn point), light volume shape, SHA-256 of the light part of its float cells, the sky visibility bytes of its atlas,
// emitter count, decal / clutter counts.
'use strict';
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const DIR = process.argv[2], OUT = process.argv[3] || path.join(__dirname, '../../game/scenes/bench/zones_look_fixture.json');
if (!DIR) { console.log('usage: node look_fixture.js <dumpdir> [out.json]'); process.exit(2); }
const raw = (s) => Buffer.from(s.slice(s.indexOf(':') + 1), 'base64');
// the float cells are (r, g, b, sky) x cells: the light part (rgb, as little-endian float32) hashed on its own
function lightSha(s) { const b = raw(s), n = b.length / 16, o = Buffer.alloc(n * 12); for (let i = 0; i < n; i++) b.copy(o, i * 12, i * 16, i * 16 + 12); return crypto.createHash('sha256').update(o).digest('hex'); }
function skyBytes(s) { const b = raw(s), n = b.length / 4, o = Buffer.alloc(n); for (let i = 0; i < n; i++) o[i] = b[i * 4 + 3]; return 'u8:' + o.toString('base64'); }
const out = {};
fs.readdirSync(DIR).filter((f) => /\.lookdump\.json$/.test(f)).sort().forEach(function (f) {
  const d = JSON.parse(fs.readFileSync(path.join(DIR, f), 'utf8')), s = d.shadows;
  out[d.plan] = {
    themeId: d.themeId, U: d.U, fog: d.fog, ink: d.ink.world, inkHeight: d.ink.height, floor: d.floor, sky: { visible: d.sky.visible, top: d.sky.top, horizon: d.sky.horizon, clouds: d.sky.clouds, disc: d.sky.disc },
    shadows: { on: s.on, span: s.span, mapSize: s.mapSize[0], bias: s.bias, normalBias: s.normalBias, player: s.player, target: s.target, matrix: s.matrix, sunDir: s.sunDir, casters: s.casters },
    grid: { ox: d.grid.ox, oz: d.grid.oz, W: d.grid.W, H: d.grid.H, n: d.grid.n, lightSha: lightSha(d.grid.data), sky: skyBytes(d.grid.bytes) }, lights: d.lights.length,
    dress: d.dress.stats.map(function (st) { return { decals: st.floor + st.wall, clutter: st.clutter }; }), extras: { kind: d.extras.kind, cones: d.extras.cones ? d.extras.cones.lamps : 0 }
  };
});
fs.writeFileSync(OUT, JSON.stringify(out, null, 1));
console.log('wrote', OUT, Object.keys(out).join(', '));
