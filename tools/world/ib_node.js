// Runs the Inkbolt map code (data files, zones.js, rooftops.js, doors.js) inside Node, unmodified, so the exporter and
// the fixture dumper read the REAL builder's output. The page's three.js r128 is loaded as is; only the GLB loader
// (game/assets.js, which needs a browser) is replaced by glb_assets.js with the same IB.Assets interface.
//   const ib = require('./ib_node.js'); const IB = ib.boot('/home/user/inkbolt_/Source'); ib.loadFamilies([...]);
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');

function boot(SRC) {
  const g = globalThis;
  g.window = g; g.self = g;
  g.location = { search: '', href: 'http://localhost/dev.html', protocol: 'http:' };
  if (!g.navigator) g.navigator = { userAgent: 'node', maxTouchPoints: 0 };
  // a canvas whose 2D context accepts every call and draws nothing (themes paint sign / caustic textures: next stage)
  const ctx2d = () => new Proxy({}, { get(t, k) { if (k in t) return t[k]; if (k === 'canvas') return el(); if (k === 'getImageData' || k === 'createImageData') return (x, y, w, h) => ({ data: new Uint8ClampedArray(Math.max(1, (w || 1) * (h || 1) * 4)), width: w, height: h });
    if (k === 'measureText') return () => ({ width: 0 }); return () => ctx2d(); }, set(t, k, v) { t[k] = v; return true; } });
  const el = () => ({ style: {}, classList: { add() {}, remove() {}, toggle() {} }, appendChild() {}, addEventListener() {}, setAttribute() {},
    getContext(kind) { return kind === '2d' ? ctx2d() : null; }, width: 0, height: 0 });
  g.document = { getElementById: () => el(), createElement: () => el(), createElementNS: () => el(), addEventListener() {}, body: el(), head: el(), documentElement: el(), hidden: false };
  g.addEventListener = g.addEventListener || function () {};
  g.requestAnimationFrame = g.requestAnimationFrame || function () { return 0; };
  g.localStorage = g.localStorage || { getItem: () => null, setItem() {}, removeItem() {} };
  const run = (rel) => vm.runInThisContext(fs.readFileSync(path.join(SRC, rel), 'utf8'), { filename: rel });
  // three.js is a UMD bundle: without `module` / `exports` in scope it sets the global THREE, as in the page
  run('vendor/three.min.js');
  run('vendor/BufferGeometryUtils.js');
  ['src/core/rng.js', 'src/data/weapons.js', 'src/data/enemies.js', 'src/data/upgrades.js', 'src/data/skills.js', 'src/data/unlocks.js',
    'src/data/levels.js', 'src/data/themes.js', 'src/data/themes.gen.js', 'src/data/looks.js', 'src/data/levelplans.js', 'src/data/loot.js',
    'src/data/assets.js', 'src/data/assets.gen.js', 'src/data/zones.gen.js', 'src/core/levelgen.js', 'src/game/platform.js', 'src/game/render.js'].forEach(run);
  const IB = g.IB;
  // materials are never compiled here: a plain material per request, tagged with what it was asked for
  IB.Render.toonMaterial = function (opts) { const m = new g.THREE.MeshBasicMaterial(); m.userData.toon = Object.assign({}, opts || {}); m.userData.kind = 'toon'; return m; };
  // outline width uniforms exist once the renderer starts; the shader materials that read them are never compiled here
  ['worldOutline', 'robotOutline', 'vmOutline'].forEach(function (k) { if (!IB.Render[k]) IB.Render[k] = { uInk: { value: new g.THREE.Color(0x1F1D2B) }, uOutBase: { value: 0.012 }, uOutK: { value: 3.2 } }; });
  require('./glb_assets.js').install(IB, g.THREE, path.join(SRC, 'assets'));
  ['src/game/zones.js', 'src/game/rooftops.js', 'src/game/doors.js'].forEach(run);
  // ai.js splits the common kit's SpawnCan once into the body (what zones.js merges into each zone) and the hinged lid
  // (IB.Assets.geo.SpawnCan_Lid) before any level is built. ai.js itself needs the whole game; its splitCan() is
  // self-contained, so that function alone is taken from the source text and run on the loaded common kit.
  const ai = fs.readFileSync(path.join(SRC, 'src/game/ai.js'), 'utf8');
  const a = ai.indexOf('var CAN = AI.CAN = '), b = ai.indexOf('/* one lid per spawn can');
  if (a < 0 || b < a || ai.slice(a, b).indexOf('function splitCan()') < 0) throw new Error('ai.js: splitCan() not found where expected');
  IB.CAN_SPLIT = new Function('IB', 'THREE', 'var AI = {};\n' + ai.slice(a, b) + '\nreturn { CAN: CAN, split: splitCan };')(IB, g.THREE);
  const load0 = IB.Assets.loadFamily;
  IB.Assets.loadFamily = function (fam) { load0(fam); if (fam === 'common') { IB.CAN_SPLIT.split(); IB.Assets.geo.SpawnCan._ibSrc = 'SpawnCan'; IB.Assets.geo.SpawnCan_Lid._ibSrc = 'SpawnCan_Lid'; } };
  IB.Assets.load = function (families) { families.forEach(IB.Assets.loadFamily); return Promise.resolve(); };
  return IB;
}
module.exports = { boot };
