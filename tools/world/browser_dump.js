// Reads the REAL game (Source/dev.html in headless Chromium) for the map port's proof:
//   1. reference screenshots of each plan from fixed camera spots (HUD, viewmodel and robots off), cameras in shots.json
//   2. a numeric fixture per plan: the level rebuilt in the page by Inkbolt's own Zones.buildLevel, then its collision
//      boxes, zones, gates, trails, hatch, mesh statistics and the check values of checks.js (nav grids, flow fields,
//      floorAt, rays ...) computed by the page's own code.
//   node tools/world/browser_dump.js <outdir> [plan ...]      default plans: greybox mountains roboticslab
//   NOSHOTS=1 skips the screenshots. Nothing is written inside the Inkbolt tree.
'use strict';
const fs = require('fs'), path = require('path');
const { session, takeOverLoop } = require('../ref/lib.js');
const ibChecks = require('./checks.js');
const OUT = process.argv[2]; if (!OUT) { console.log('usage: node browser_dump.js <outdir> [plan ...]'); process.exit(2); }
const PLANS = process.argv.length > 3 ? process.argv.slice(3) : ['greybox', 'mountains', 'roboticslab'];

(async () => {
  const S = await session(OUT, { category: 'world', script: 'browser_dump.js', env: {} });
  const shotsFile = path.join(OUT, 'shots.json');
  let shots = []; try { shots = JSON.parse(fs.readFileSync(shotsFile, 'utf8')); } catch (e) { /* new */ }
  for (const plan of PLANS) {
    let pg;
    try {
      pg = await S.open({ plan });
      await pg.waitForTimeout(2000);
      await takeOverLoop(pg);
      if (!process.env.NOSHOTS) {
        await pg.evaluate(() => {
          const G = IB.Game, AI = IB.AI;
          AI.spawn = function () { return null; }; AI.robots.forEach(r => { r.on = false; r.state = 'off'; }); if (AI.clear) AI.clear(); if (IB.Projectiles.clear) IB.Projectiles.clear();
          G.level.zones.forEach(z => { if (z.queue) z.queue.length = 0; z.plan = Object.assign({}, z.plan, { waves: [[]] }); z.wave = 0; });
          G.run.started = false; G.run.introT = 1e9;
          ['hud', 'touch', 'menuBtn', 'pauseBtn'].forEach(id => { const el = document.getElementById(id); if (el) el.style.visibility = 'hidden'; });
          G.ws.hidden = true; if (IB.Render.vmScene) IB.Render.vmScene.visible = false;
          __step(90, false, true);
        });
        // spots: per zone the entry looking at the centre, the centre looking back, the centre looking at the exit gate,
        // a quarter point looking across, and a high view straight down the zone (layout check)
        const spots = await pg.evaluate(() => {
          const G = IB.Game, Z = IB.Zones, out = [], yawTo = (dx, dz) => Math.atan2(-dx, -dz);
          G.level.zones.forEach((z, zi) => {
            const open = (x, zz) => Z.isOpen(z, x, zz);
            const roomy = (x, zz) => open(x, zz) && open(x + 0.6, zz) && open(x - 0.6, zz) && open(x, zz + 0.6) && open(x, zz - 0.6);
            const near = (tx, tz) => { for (let r = 0; r < 18; r++) for (let a = 0; a < 16; a++) { const x = tx + Math.cos(a / 16 * 6.283) * r, zz = tz + Math.sin(a / 16 * 6.283) * r; if (roomy(x, zz)) return [x, zz]; } return [tx, tz]; };
            const m = near(z.ox + z.w / 2, z.oz + z.h / 2), e = near(z.entry.x, z.entry.z), q = near(z.ox + z.w * 0.25, z.oz + z.h * 0.7), g = z.exitGate;
            out.push({ name: 'z' + zi + '-entry', zone: zi, wx: e[0], wz: e[1], yaw: yawTo(m[0] - e[0], m[1] - e[1]), pitch: -0.04 });
            out.push({ name: 'z' + zi + '-back', zone: zi, wx: m[0], wz: m[1], yaw: yawTo(z.entry.x - m[0], z.entry.z - m[1]), pitch: -0.04 });
            out.push({ name: 'z' + zi + '-exit', zone: zi, wx: m[0], wz: m[1], yaw: yawTo(g.x - m[0], g.z - m[1]), pitch: 0.02 });
            out.push({ name: 'z' + zi + '-cross', zone: zi, wx: q[0], wz: q[1], yaw: yawTo(z.ox + z.w * 0.8 - q[0], z.oz + z.h * 0.3 - q[1]), pitch: -0.04 });
            out.push({ name: 'z' + zi + '-high', zone: zi, wx: z.ox + z.w / 2, wz: z.oz + z.h + 4, yaw: 0, pitch: -0.62, eye: 24 });
            out.push({ name: 'z' + zi + '-top', zone: zi, wx: z.ox + z.w / 2, wz: z.oz + z.h / 2, yaw: 0, pitch: -1.5607, eye: 38 });
          });
          return out;
        });
        let cur = -1;
        for (const s of spots) {
          if (s.zone !== cur) {
            cur = s.zone;
            await pg.evaluate(i => { __TEST__.teleport(i); __step(30, false, true); if (IB.LightGrid && IB.LightGrid.ready && IB.LightGrid.bakeZoneNow) IB.LightGrid.bakeZoneNow(i); }, cur);
          }
          const cam = await pg.evaluate((a) => {
            const G = IB.Game, p = G.player;
            const put = () => {
              p.protect = 1e9; G.trauma = 0; G.shake = 0;
              IB.Zones.setVisible(G.level, a.zone);
              p.x = a.wx; p.z = a.wz; p.vx = p.vz = p.vy = 0; p.yaw = a.yaw || 0; p.pitch = a.pitch || 0;
              p.y = IB.Zones.floorY ? (IB.Zones.floorY(a.wx, a.wz, 1.2) || 0) : 0;
              if (!IB.Player._eye0) IB.Player._eye0 = IB.Player.eyeY;
              IB.Player.eyeY = a.eye ? () => a.eye : IB.Player._eye0;
            };
            put(); __step(40, false, true); put(); __step(3);
            const c = IB.Render.camera;
            return { pos: c.position.toArray(), yaw: c.rotation.y, pitch: c.rotation.x, fov: c.fov, near: c.near, far: c.far, aspect: c.aspect,
              gates: G.level.zones.map(z => [z.exitGate.open, z.entryGate ? z.entryGate.open : -1]), visible: G.level.zones.map(z => z.group.visible ? 1 : 0) };
          }, s);
          await pg.waitForTimeout(300);
          await S.shot(pg, plan + '-' + s.name, { kind: 'world spot', spot: s.name });
          shots = shots.filter(x => !(x.plan === plan && x.name === s.name));
          shots.push({ plan: plan, name: s.name, file: plan + '-' + s.name + '.jpg', zone: s.zone, cam: cam });
          fs.writeFileSync(shotsFile, JSON.stringify(shots, null, 1));
        }
      }
      // ---- numeric fixture: a fresh level built by the page's own code ----
      const fx = await pg.evaluate((src) => {
        const Z = IB.Zones, G = IB.Game, keepWorld = Z.world;
        const b64 = (ta) => { const u = new Uint8Array(ta.buffer, ta.byteOffset, ta.byteLength); let s = ''; for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000)); return btoa(s); };
        const blk = (ta) => (ta instanceof Float64Array ? 'f64:' : ta instanceof Float32Array ? 'f32:' : ta instanceof Uint32Array ? 'u32:' : ta instanceof Int32Array ? 'i32:' : ta instanceof Uint16Array ? 'u16:' : ta instanceof Int16Array ? 'i16:' : ta instanceof Uint8Array ? 'u8:' : 'i8:') + b64(ta);
        const level = Z.buildLevel(G.plan, new THREE.Scene()), world = level.world;
        const ibChecks = new Function('return (' + src + ')')();
        const C = ibChecks(IB, level);
        (function walk(o) { if (!o || typeof o !== 'object') return; if (Array.isArray(o)) { o.forEach(walk); return; } Object.keys(o).forEach(k => { if (ArrayBuffer.isView(o[k])) o[k] = blk(o[k]); else walk(o[k]); }); })(C);
        const N = world.boxes.length, bf = new Float64Array(N * 6), kinds = [], bk = new Uint8Array(N), bz = new Int16Array(N), bfl = new Uint8Array(N), pieces = [];
        world.boxes.forEach((b, i) => { bf.set([b.x0, b.y0, b.z0, b.x1, b.y1, b.z1], i * 6); let k = kinds.indexOf(b.kind); if (k < 0) { k = kinds.length; kinds.push(b.kind); } bk[i] = k; bz[i] = b.zone;
          bfl[i] = (b.on ? 1 : 0) | (b.walk ? 2 : 0) | (b.noRay ? 4 : 0) | (b.door ? 8 : 0); pieces.push(b.piece || ''); });
        const gate = (g) => g ? { x: g.x, z: g.z, w: g.w, h: g.h, sy: g.sy, kind: g.kind, box: g.box.id, open: g.open, target: g.target } : null;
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
        const out = { id: G.plan.id, themeId: level.theme.id, source: 'browser (Source/dev.html, Zones.buildLevel in the page)',
          boxes: { n: N, f: blk(bf), kind: blk(bk), kinds: kinds, zone: blk(bz), flags: blk(bfl), pieces: pieces }, walkN: world.walkN,
          terrains: world.terrains.map(T => ({ ox: T.ox, oz: T.oz, w: T.w, h: T.h, hf: blk(T.hf) })), voids: (world.voids || []).map(V => ({ ox: V.ox, oz: V.oz, w: V.w, h: V.h, d: blk(V.d), floor: V.floor })),
          zones: level.zones.map(z => ({ idx: z.idx, ox: z.ox, oz: z.oz, w: z.w, h: z.h, map: z.plan.map, entry: z.entry, spawns: z.spawns, pickups: z.pickups,
            mounts: (z.mounts || []).map(m => ({ x: m.x, y: m.y, z: m.z, yaw: m.yaw, kind: m.kind, piece: m.piece, fill: m.fill })), doors: (z.doors || []).length, elevators: z.elevators.length, lines: (z.lines || []).length,
            exitGate: gate(z.exitGate), entryGate: gate(z.entryGate), tris: z.tris, wallMods: (z.wallMods || []).length })),
          trails: level.trails.map(t => ({ x: t.x, z0: t.z0, z1: t.z1, count: t.count, vertsPer: t.vertsPer })),
          hatch: { x: level.hatch.x, z: level.hatch.z, r: level.hatch.r, z0: level.hatch.z0 },
          gateTop: level.theme._gateTop === undefined ? null : level.theme._gateTop, tris: level.tris, nodes: nodes, checks: C };
        Z.world = keepWorld;
        return out;
      }, ibChecks.toString());
      fs.writeFileSync(path.join(OUT, plan + '.fixture.json'), JSON.stringify(fx));
      S.log(plan, 'fixture boxes', fx.boxes.n, 'nodes', fx.nodes.length, 'zones', fx.zones.length);
      if (pg.logs.length) console.log(plan, 'page errors:', pg.logs.slice(0, 6).join(' | '));
    } catch (e) { console.log(plan, 'FAIL', (e.stack || e.message).slice(0, 600)); }
    if (pg) await pg.context().close();
  }
  await S.close();
})();
