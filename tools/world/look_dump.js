// The REAL game's map-look state, dumped from headless Chromium: the truth the Node look exporter (export_look.js)
// and the Godot port are checked against.
//   node tools/world/look_dump.js <outdir> [plan ...]          default plans: greybox mountains roboticslab
// Writes <outdir>/<plan>.lookdump.json: the light volume (bytes of the atlas texture and the float cells read back
// through LightGrid.sampleAt at every cell centre), the emitters, the decal mesh buffers and clutter fingerprints of
// dress.js, the sun shadow set-up of shadows.js, sky / fog / ink / floor-class values and the atmosphere extras.
// Nothing is written inside the Inkbolt checkout. Boot takes minutes in software GL.
'use strict';
const fs = require('fs'), path = require('path');
const { session } = require('../ref/lib.js');
const OUT = process.argv[2]; if (!OUT) { console.log('usage: node look_dump.js <outdir> [plan ...]'); process.exit(2); }
const PLANS = process.argv.length > 3 ? process.argv.slice(3) : ['greybox', 'mountains', 'roboticslab'];

(async () => {
  const S = await session(OUT, { category: 'lookdump', script: 'look_dump.js' });
  for (const plan of PLANS) {
    let pg;
    try {
      if (process.env.TOPS) {
        // tap WebGLRenderer.readRenderTargetPixels before the game boots (the page is opened here instead of S.open)
        const ctx = await S.browser.newContext({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
        await ctx.addInitScript(() => {
          // render.js does `var R = IB.Render = {...}` and later `R.init = function (canvas) {...}`: wrap init so the
          // renderer's read-back is tapped from its first use
          window.__topsCaught = []; window.IB = {};
          let R;
          Object.defineProperty(window.IB, 'Render', { configurable: true, enumerable: true, get() { return R; }, set(v) { R = v; let init;
            Object.defineProperty(v, 'init', { configurable: true, enumerable: true, get() { return init; }, set(f) { init = function () { const out = f.apply(this, arguments), r = v.renderer, read0 = r.readRenderTargetPixels;
              r.readRenderTargetPixels = function (rt, x, y, w, h, px) { read0.apply(r, arguments); window.__topsCaught.push({ W: w, H: h, px: new Uint8Array(px) }); }; return out; }; } }); } });
        });
        pg = await ctx.newPage(); pg.logs = [];
        pg.on('pageerror', (e) => pg.logs.push('pageerror: ' + e.message));
        await pg.goto(S.base + '?autotest=1&plan=' + plan, { timeout: 900000 });
        await pg.waitForFunction(() => window.__TEST__ && IB.Game.mode === 'play' && IB.Game.run && !document.getElementById('boot'), null, { timeout: 900000 });
        await pg.evaluate(() => { const G = IB.Game; G.guard.on = false; __TEST__.setTier('high'); });
      } else pg = await S.open({ plan });
      await pg.waitForTimeout(2000);
      const d = await pg.evaluate(() => {
        const G = IB.Game, R = IB.Render, LG = IB.LightGrid, U = IB.Look.U, level = G.level, Sh = IB.Shadows, D = IB.Dress, X = IB.Atmo.extras;
        const b64 = (ta) => { const u = new Uint8Array(ta.buffer, ta.byteOffset, ta.byteLength); let s = ''; for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000)); return btoa(s); };
        let guard = 0; while (!LG.idle() && guard++ < 1e5) LG.work(50);
        const out = { plan: G.plan.id, themeId: G.plan.themeId, tier: R.tier, look: JSON.parse(JSON.stringify(IB.Look.cur)) };
        // light volume
        const tex = U.uGrid.value, o = U.uGridO.value, y = U.uGridY.value, W = tex.image.width, n = y.z, H = tex.image.height / n;
        const data = new Float32Array(W * H * n * 4);
        for (let s = 0; s < n; s++) for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
          const v = LG.sampleAt(o.x + i + 0.5, y.x + s * y.y, o.y + j + 0.5), c = (s * W * H + j * W + i) * 4;
          data[c] = v.local[0]; data[c + 1] = v.local[1]; data[c + 2] = v.local[2]; data[c + 3] = v.sky;
        }
        out.grid = { ox: o.x, oz: o.y, W: W, H: H, n: n, y0: y.x, dy: y.y, uGridO: o.toArray(), uGridY: y.toArray(), uGridI: U.uGridI.value, bytes: 'u8:' + b64(tex.image.data), data: 'f32:' + b64(data), info: LG.info(), cellStats: LG.cellStats };
        out.lights = LG.lights();
        // TOPS=1: the raw top-down depth read-backs of lightgrid.js topHeights, caught while the level started
        if (window.__topsCaught) out.tops = window.__topsCaught.map((t) => ({ W: t.W, H: t.H, px: 'u8:' + b64(t.px) }));
        // dressing
        out.dress = { stats: D.stats, ms: D.ms, zones: level.zones.map((z) => {
          const e = { idx: z.idx };
          if (z.dress) { const g = z.dress.geometry; e.decals = { p: 'f32:' + b64(g.attributes.position.array), n: 'f32:' + b64(g.attributes.normal.array), c: 'f32:' + b64(g.attributes.color.array), uv: 'f32:' + b64(g.attributes.uv.array), idx: 'u32:' + b64(new Uint32Array(g.index.array)), ro: z.dress.renderOrder }; }
          if (z.clutter) { const p = z.clutter.geometry.attributes.position.array; let sx = 0, sy = 0, sz = 0, q = 0; for (let i = 0; i < p.length; i += 3) { sx += p[i]; sy += p[i + 1]; sz += p[i + 2]; q += p[i] * p[i] + p[i + 1] * p[i + 1] + p[i + 2] * p[i + 2]; }
            z.clutter.geometry.computeBoundingBox(); const bb = z.clutter.geometry.boundingBox; e.clutter = { v: p.length / 3, t: z.clutter.geometry.index.count / 3, sum: [sx, sy, sz, q], min: bb.min.toArray(), max: bb.max.toArray() }; }
          return e;
        }) };
        // sun shadows
        const s = R.sun.shadow;
        out.shadows = { on: Sh.on, span: Sh.span, renders: Sh.renders, type: R.renderer.shadowMap.type, mapSize: s.mapSize.toArray(), bias: s.bias, normalBias: s.normalBias, radius: s.radius,
          sunPos: R.sun.position.toArray(), target: R.sun.target.position.toArray(), sunColor: '#' + R.sun.color.getHexString(), sunI: R.sun.intensity, matrix: s.matrix.elements.slice(),
          cam: { left: s.camera.left, right: s.camera.right, top: s.camera.top, bottom: s.camera.bottom, near: s.camera.near, far: s.camera.far, mw: s.camera.matrixWorld.elements.slice() },
          proxyStats: Sh.proxyStats, uShEdge: U.uShEdge.value, player: [G.player.x, G.player.y, G.player.z], sunDir: IB.Look.sunDir.toArray() };
        let cast = 0, recv = 0, casters = [];
        level.root.traverse((m) => { if (!m.isMesh) return; if (m.receiveShadow) recv++; if (m.customDepthMaterial) { cast++; casters.push([m.name || '', m.geometry.attributes.position.count, !!m.userData.staticMerge, !!m.userData.farDetail, m.visible]); } });
        out.shadows.casters = cast; out.shadows.receivers = recv; out.shadows.casterList = casters;
        // sky, fog, ink, floors
        const su = R.sky.material.uniforms, f = R.scene.fog;
        out.sky = { visible: R.sky.visible, top: '#' + su.top.value.getHexString(), horizon: '#' + su.horizon.value.getHexString(), clouds: su.uClouds ? su.uClouds.value : null, disc: su.uDisc ? su.uDisc.value : null,
          sunDir: su.uSunDir ? su.uSunDir.value.toArray() : null, sunC: su.uSunC ? su.uSunC.value.toArray() : null, radius: R.sky.geometry.parameters };
        const cc = new THREE.Color(); R.renderer.getClearColor(cc);
        out.fog = { color: '#' + f.color.getHexString(), near: f.near, far: f.far, clear: '#' + cc.getHexString(), camFar: R.camera.far, camNear: R.camera.near };
        out.ink = { world: { ink: '#' + R.worldOutline.uInk.value.getHexString(), base: R.worldOutline.uOutBase.value, k: R.worldOutline.uOutK.value, px: R.worldOutline.px }, height: R.height, pixelRatio: R.pixelRatio };
        out.floor = IB.Zones.mat.userData.surfFlat ? IB.Zones.mat.userData.surfFlat.value.toArray() : null;
        out.extras = { kind: X.kind, dust: X.dust ? { n: X.dust.geometry.attributes.position.count, def: X.dustDef, uniforms: { uSize: X.dust.material.uniforms.uSize.value, uScale: X.dust.material.uniforms.uScale.value, uCol: X.dust.material.uniforms.uCol.value.toArray() } } : null,
          cones: X.cones ? { lamps: X.cones.list.length, count: X.cones.mesh.count } : null };
        out.detail = IB.Surface.detailInfo || null;
        const UU = {}; Object.keys(U).forEach((k) => { const v = U[k].value; if (typeof v === 'number') UU[k] = v; else if (v && v.toArray && v.toArray().length <= 4) UU[k] = v.toArray(); });
        out.U = UU;
        out.post = (function () { const P = IB.Post, q = { on: !!(P && P.on), mode: P && P.mode, w: P && P.w, h: P && P.h }; return q; })();
        out.zones = level.zones.map((z) => ({ ox: z.ox, oz: z.oz, w: z.w, h: z.h, groupVisible: z.group.visible, meshes: z.group.children.length }));
        out.cloudsVisible = (level.cloudMeshes || []).map((m) => m.visible);
        return out;
      });
      fs.writeFileSync(path.join(OUT, plan + '.lookdump.json'), JSON.stringify(d));
      S.log(plan, 'grid', d.grid.W, d.grid.H, d.grid.n, 'lights', d.lights.length, 'dress', JSON.stringify(d.dress.stats), 'shadows', d.shadows.on, d.shadows.casters);
      if (pg.logs.length) console.log(plan, 'page errors:', pg.logs.slice(0, 6).join(' | '));
    } catch (e) { console.log(plan, 'FAIL', e.message.slice(0, 400)); }
    if (pg) await pg.context().close();
  }
  await S.close();
})().catch((e) => { console.error(e); process.exit(1); });
