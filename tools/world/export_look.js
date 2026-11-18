// Inkbolt map-look exporter: runs the tactical look's level-start work (look.js Look.begin) on a level built by the
// real map builder, in Node, with Inkbolt's own unmodified code, and writes what it made for the Godot port:
//   dress.js      Dress.build(level, look): the decal quads of every zone (positions, normals, tint + strength, atlas UVs)
//                 and the clutter pieces (which fps-dress.glb piece stands where)
//   surface.js    S.pieceClass / S.hitClass: the surface class of every kit piece and of the walls (check values)
//   lightgrid.js  LightGrid.begin(level, look) + the whole bake: the emitters found in the map's own lamps and the
//                 light volume (float cells and the RGBA8 atlas the shaders sample), sky visibility included
//   node tools/world/export_look.js [--src /home/user/inkbolt_/Source] [--out game/data/inkbolt/world] [--plans a,b | --all] [--tier high] [--pre-zones n] [--pre-light-slices k]
// Output: <out>/look/<plan>.json (read by game/scripts/zones/zone_look.gd).
// The only stand-in: lightgrid.js reads the height of the topmost drawn surface from a top-down GPU depth render
// (sky visibility). Here a software rasterizer plays the WebGL renderer for that one call (same camera, same
// triangles: front faces of everything visible, outline shells thrown away, three's RGBA depth packing).
// tools/world/look_dump.js dumps the same data from the real game in a browser; compare_look.js compares the two.
// Nothing is written inside the Inkbolt tree.
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
const args = process.argv.slice(2);
function arg(n, d) { const i = args.indexOf('--' + n); return i < 0 ? d : (args[i + 1] === undefined || /^--/.test(args[i + 1]) ? true : args[i + 1]); }
const SRC = arg('src', '/home/user/inkbolt_/Source');
const OUT = path.resolve(arg('out', path.join(__dirname, '../../game/data/inkbolt/world')));
const TIER = arg('tier', 'high');
const IB = require('./ib_node.js').boot(SRC);
const THREE = globalThis.THREE, Z = IB.Zones;
const run = (rel) => vm.runInThisContext(fs.readFileSync(path.join(SRC, rel), 'utf8'), { filename: rel });
// the same order as dev.html
['src/data/surfaces.gen.js', 'src/data/decals.gen.js', 'src/game/look.js', 'src/game/surface.js', 'src/game/atmo.js', 'src/game/shadows.js', 'src/game/lightgrid.js', 'src/game/dress.js'].forEach(run);

const b64 = (ta) => Buffer.from(ta.buffer, ta.byteOffset, ta.byteLength).toString('base64');
const blk = (ta) => (ta instanceof Float64Array ? 'f64:' : ta instanceof Float32Array ? 'f32:' : ta instanceof Uint32Array ? 'u32:' : ta instanceof Uint16Array ? 'u16:' : ta instanceof Uint8Array ? 'u8:' : '?:') + b64(ta);

// ---------- the stand-in renderer of lightgrid.js topHeights ----------
const R = IB.Render;
R.tier = TIER;
const raster = { calls: 0, tris: 0 };
R.renderer = (function () {
  let target = null, clear = new THREE.Color(0, 0, 0), clearA = 1;
  const bufs = new WeakMap();
  return {
    capabilities: { isWebGL2: true, getMaxAnisotropy: () => 16 }, shadowMap: { enabled: false },
    getRenderTarget: () => target, setRenderTarget: (t) => { target = t; },
    getClearColor: (c) => c.copy(clear), getClearAlpha: () => clearA, setClearColor: (c, a) => { clear.set(c); clearA = a === undefined ? 1 : a; },
    clear: function () { if (target) bufs.set(target, new Float32Array(target.width * target.height).fill(2)); },
    // orthographic, looking straight down (lightgrid.js skyCam): depth = (cam.y - y) / far, nearest wins
    render: function (scene, cam) {
      raster.calls++;
      const W = target.width, H = target.height, buf = bufs.get(target);
      scene.updateMatrixWorld(true); cam.updateMatrixWorld(true);
      const cx = cam.position.x, cz = cam.position.z, top = cam.position.y, far = cam.far, hw = (cam.right - cam.left) / 2, hh = (cam.top - cam.bottom) / 2;
      const sxk = W / (2 * hw), szk = H / (2 * hh), x0 = cx - hw, z0 = cz - hh;
      const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), M = new THREE.Matrix4(), IM = new THREE.Matrix4();
      function tri() {
        // front faces only (MeshDepthMaterial, FrontSide): counter-clockwise seen from above = world normal up
        const ax = (a.x - x0) * sxk, az = (a.z - z0) * szk, bx = (b.x - x0) * sxk, bz = (b.z - z0) * szk, qx = (c.x - x0) * sxk, qz = (c.z - z0) * szk;
        const area = (bz - az) * (qx - ax) - (bx - ax) * (qz - az);
        if (!(area > 0)) return false;
        const i0 = Math.max(0, Math.ceil(Math.min(ax, bx, qx) - 0.5)), i1 = Math.min(W - 1, Math.floor(Math.max(ax, bx, qx) - 0.5));
        const j0 = Math.max(0, Math.ceil(Math.min(az, bz, qz) - 0.5)), j1 = Math.min(H - 1, Math.floor(Math.max(az, bz, qz) - 0.5));
        for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
          const px = i + 0.5, pz = j + 0.5;
          const w0 = ((qz - bz) * (px - bx) - (qx - bx) * (pz - bz)) / area, w1 = ((az - qz) * (px - qx) - (ax - qx) * (pz - qz)) / area, w2 = 1 - w0 - w1;
          if (w0 < 0 || w1 < 0 || w2 < 0) continue;
          const y = a.y * w0 + b.y * w1 + c.y * w2, d = (top - y) / far;
          if (d < 0 || d > 1) continue;   // near / far clip
          const k = j * W + i; if (d < buf[k]) buf[k] = d;
        }
        return true;
      }
      (function walk(o, vis) {
        vis = vis && o.visible; if (!vis) return;
        if (o.isMesh && o.geometry && o.geometry.attributes.position && o.geometry.index) {
          const g = o.geometry, P = g.attributes.position.array, I = g.index.array, hull = g.attributes.aHull, Hh = hull ? hull.array : null;
          const n = o.isInstancedMesh ? o.count : 1;
          for (let q = 0; q < n; q++) {
            if (o.isInstancedMesh) { o.getMatrixAt(q, IM); M.multiplyMatrices(o.matrixWorld, IM); } else M.copy(o.matrixWorld);
            const flip = o.matrixWorld.determinant() < 0;
            for (let t = 0; t < I.length; t += 3) {
              const ia = I[t], ib = I[t + (flip ? 2 : 1)], ic = I[t + (flip ? 1 : 2)];
              // shadows.js depthMat: a vertex with an outline direction is thrown off-screen
              if (Hh && ((Hh[ia * 3] || Hh[ia * 3 + 1] || Hh[ia * 3 + 2]) || (Hh[ib * 3] || Hh[ib * 3 + 1] || Hh[ib * 3 + 2]) || (Hh[ic * 3] || Hh[ic * 3 + 1] || Hh[ic * 3 + 2]))) continue;
              a.set(P[ia * 3], P[ia * 3 + 1], P[ia * 3 + 2]).applyMatrix4(M); b.set(P[ib * 3], P[ib * 3 + 1], P[ib * 3 + 2]).applyMatrix4(M); c.set(P[ic * 3], P[ic * 3 + 1], P[ic * 3 + 2]).applyMatrix4(M);
              if (tri()) raster.tris++;
            }
          }
        }
        o.children.forEach(function (ch) { walk(ch, vis); });
      })(scene, true);
    },
    // rows bottom-up (y = 0 is the camera's bottom = the +z side); three's packDepthToRGBA of the float32 depth
    readRenderTargetPixels: function (t, x, y, W, H, px) {
      const buf = bufs.get(t);
      for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
        const d = buf[(H - 1 - j) * W + i], o = (j * W + i) * 4;
        if (d > 1) { px[o] = clear.r * 255; px[o + 1] = clear.g * 255; px[o + 2] = clear.b * 255; px[o + 3] = clearA * 255; continue; }
        const v = Math.fround(d), u = Math.min(4294967295, Math.floor(v * 4294967296));
        px[o + 3] = Math.floor(u / 16777216); px[o + 2] = Math.floor(u / 65536) % 256; px[o + 1] = Math.floor(u / 256) % 256; px[o] = u % 256;
      }
    }
  };
})();

function buildLevel(pid) {
  const plan = IB.LEVEL_PLANS[pid];
  if (!plan) throw new Error('no plan ' + pid);
  // game.js: common + (look on) dress + the theme's families
  const fams = ['common', 'dress'].concat(Z.themeFamilies(plan));
  IB.Assets.load(fams);
  const scene = new THREE.Scene();
  R.scene = scene;
  const level = Z.buildLevel(plan, scene);
  return { plan: plan, level: level, scene: scene };
}

function dumpLook(pid) {
  const B = buildLevel(pid), level = B.level, theme = level.theme || {}, env = theme.env || {};
  const L = IB.Look.cur = IB.LOOKS.resolve(theme.id, env);
  const names = [], nameIx = {};
  const pix = function (n) { if (nameIx[n] === undefined) { nameIx[n] = names.length; names.push(n); } return nameIx[n]; };
  // ---- Look.begin order: Dress.build, (Shadows.begin), LightGrid.begin + bake ----
  IB.Dress.build(level, L);
  const zones = level.zones.map(function (z, zi) {
    const e = { idx: z.idx, stat: IB.Dress.stats[zi] || null };
    if (z.dress) {
      const g = z.dress.geometry;
      e.decals = { v: g.attributes.position.count, t: g.index.count / 3, p: blk(new Float32Array(g.attributes.position.array)), n: blk(new Float32Array(g.attributes.normal.array)),
        c: blk(new Float32Array(g.attributes.color.array)), uv: blk(new Float32Array(g.attributes.uv.array)), idx: blk(new Uint32Array(g.index.array)), ro: z.dress.renderOrder };
    }
    if (z.clutter) {
      const g = z.clutter.geometry, P = g._ibPieces;
      if (!P) throw new Error('clutter mesh without its piece list');
      const xf = new Float64Array(P.length * 12), kinds = new Uint8Array(P.length).fill(1);
      P.forEach(function (p, i) { const m = p.m.elements; xf.set([m[0], m[1], m[2], m[4], m[5], m[6], m[8], m[9], m[10], m[12], m[13], m[14]], i * 12); });
      const pos = g.attributes.position.array; let sx = 0, sy = 0, sz = 0, q = 0;
      for (let i = 0; i < pos.length; i += 3) { sx += pos[i]; sy += pos[i + 1]; sz += pos[i + 2]; q += pos[i] * pos[i] + pos[i + 1] * pos[i + 1] + pos[i + 2] * pos[i + 2]; }
      e.clutter = { k: 'pieces', n: P.length, names: blk(new Uint16Array(P.map(function (p) { return pix(p.name); }))), kinds: blk(kinds), xf: blk(xf), v: pos.length / 3, t: g.index.count / 3, sum: [sx, sy, sz, q] };
    }
    return e;
  });
  const V = IB.LightGrid.begin(level, L);
  if (arg('debug-tops', false)) {   // --debug-tops x,z: the top heights and map symbols round a world point
    const q = (arg('debug-tops') + '').split(',').map(Number);
    level.zones.forEach(function (zn, zi) {
      const T = V.tops[zi]; if (!T || q[0] < zn.ox || q[0] >= zn.ox + zn.w || q[1] < zn.oz || q[1] >= zn.oz + zn.h) return;
      const ti = Math.floor((q[0] - zn.ox) * 2), tj = Math.floor((q[1] - zn.oz) * 2);
      console.log('zone', zi, 'cell', Math.floor(q[0] - zn.ox), Math.floor(q[1] - zn.oz));
      for (let j = tj - 5; j <= tj + 5; j++) { let r = ''; for (let i = ti - 5; i <= ti + 5; i++) r += (T.h[j * T.W + i] < -1e8 ? '   -  ' : T.h[j * T.W + i].toFixed(2).padStart(6)); console.log(r); }
      for (let r = Math.floor(q[1] - zn.oz) - 3; r <= Math.floor(q[1] - zn.oz) + 3; r++) console.log(zn.grid.rows[r].slice(Math.max(0, Math.floor(q[0] - zn.ox) - 5), Math.floor(q[0] - zn.ox) + 6));
    });
  }
  // look.js bakes the start zone at level build (the level as zones.js built it); the other zones bake a little every
  // frame afterwards, i.e. after game.js resetLevelState (entry gates of the later zones open, exit gates shut). How
  // far the bake gets before that reset depends on frame timing in the game; --pre-zones n bakes the first n zones
  // before it (default 1: the start zone only). Baked in very small time slices, because LightGrid.work would
  // otherwise run on into the next zone inside the same slice.
  const PRE = Math.max(1, Math.min(level.zones.length, +arg('pre-zones', 1) || 1));
  for (let zi = 0; zi < PRE; zi++) { let g0 = 0; while (!V.done[zi] && g0++ < 1e8) IB.LightGrid.work(0.02); if (!V.done[zi]) throw new Error('light volume: zone ' + zi + ' did not bake'); }
  // --pre-light-slices k: also the first k height slices of the NEXT zone's light pass (lightgrid.js step(): slices
  // outermost, rows north to south) before the reset. The game gets this far when the 50 ms slice that finishes the
  // start zone has time left; the browser session the reference screenshots and tools/world/look_dump.js come from
  // had baked exactly one slice of zone 1 on 'mountains'. Found by watching the cell writes.
  const PLS = Math.max(0, Math.min(V.n, +arg('pre-light-slices', 0) || 0));
  if (PLS > 0 && PRE < level.zones.length) {
    const zn = level.zones[PRE], i1 = Math.min(V.W, Math.ceil(zn.ox + zn.w - V.ox) + 2), j1 = Math.min(V.H, Math.ceil(zn.oz + zn.h - V.oz) + 2);
    const last = (((PLS - 1) * V.W * V.H + (j1 - 1) * V.W + (i1 - 1)) * 4) + 2, plain = V.data;
    let hit = false;
    V.data = new Proxy(plain, { get: function (t, k) { const v = t[k]; return typeof v === 'function' ? v.bind(t) : v; }, set: function (t, k, v) { t[k] = v; if (+k === last) hit = true; return true; } });
    let g1 = 0; while (!hit && !IB.LightGrid.idle() && g1++ < 1e8) IB.LightGrid.work(0.02);
    V.data = plain;
    if (!hit) throw new Error('light volume: --pre-light-slices never reached the end of slice ' + (PLS - 1) + ' of zone ' + PRE);
  }
  level.zones.forEach(function (z, i) { if (z.entryGate) Z.setGate(z.entryGate, i > 0, true); Z.setGate(z.exitGate, false, true); });
  let guard = 0; while (!IB.LightGrid.idle() && guard++ < 1e6) IB.LightGrid.work(1000);
  if (!IB.LightGrid.idle()) throw new Error('light volume bake did not finish');
  const out = {
    format: 1, id: pid, themeId: theme.id, tier: TIER, look: JSON.parse(JSON.stringify(L)), pieces: names,
    grid: { ox: V.ox, oz: V.oz, W: V.W, H: V.H, n: V.n, y0: V.y0, dy: 2.6, intensity: L.grid.intensity, preZones: PRE, preLightSlices: PLS, bytes: blk(V.bytes), data: blk(V.data), skyRenders: raster.calls },
    lights: V.lights.map(function (l) { return [l.x, l.y, l.z, l.s, l.r, l.g, l.b, l.ny, l.lamp]; }),
    // surface.js Stage 12 (impacts by material): the class of every loaded kit piece and of the level's walls, as
    // S.pieceClass / S.hitClass answer them (ZoneLook.piece_class / hit_class compute the same; the test compares)
    pieceClass: (function () { const o = {}; Object.keys(IB.Assets.geo).sort().forEach(function (n) { if (IB.Assets.family[n] && !/^(weapons|bots|troopers|gear)$/.test(IB.Assets.family[n])) o[n] = IB.Surface.pieceClass(n); }); return o; })(),
    wallClass: (function () { const g0 = IB.Game; IB.Game = { level: level }; const c = IB.Surface.hitClass({ kind: 'wall' }, 0); IB.Game = g0; return c; })(),
    zones: zones
  };
  if (arg('tops', false)) out.tops = V.tops.map(function (T) { return T ? { W: T.W, H: T.H, h: blk(T.h) } : null; });   // debug: the top-down height maps
  IB.LightGrid.end(); IB.Dress.end(); IB.Look.cur = null;
  return out;
}

fs.mkdirSync(path.join(OUT, 'look'), { recursive: true });
const list = arg('all', false) ? Object.keys(IB.LEVEL_PLANS) : (arg('plans', 'greybox,mountains,roboticslab') + '').split(',');
let failed = 0;
list.forEach(function (pid) {
  try {
    const t = Date.now(); raster.calls = 0; raster.tris = 0;
    const o = dumpLook(pid), s = JSON.stringify(o);
    fs.writeFileSync(path.join(OUT, 'look', pid + '.json'), s);
    console.log(pid, 'ok', (s.length / 1024 | 0) + ' KB', 'grid', o.grid.W + 'x' + o.grid.H + 'x' + o.grid.n, 'lights', o.lights.length, 'sky renders', o.grid.skyRenders, 'tris', raster.tris,
      'decals', o.zones.map(function (z) { return z.decals ? z.decals.t / 2 : 0; }).join('/'), 'clutter', o.zones.map(function (z) { return z.clutter ? z.clutter.n : 0; }).join('/'), (Date.now() - t) + ' ms');
  } catch (e) { failed++; console.log(pid, 'FAILED', e && e.stack || e); }
});
process.exit(failed ? 1 : 0);
